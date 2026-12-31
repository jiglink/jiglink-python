"""What every call of ``Client`` shares: the key, retries, idempotency keys, pages, errors, and the helpers for a
webhook's signature, a link's signature and a file job.

Written by hand; ``Client`` (one method for each operation) is written out by a script from the
route table. Python 3.9 and its own library, nothing else.
"""

from __future__ import annotations

import base64
import collections.abc
import hashlib
import hmac
import json
import os
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any, Callable, Dict, Iterator, List, Mapping, Optional, Sequence, Tuple, Union

from . import _ed25519

DEFAULT_BASE_URL = "https://api.jiglink.com"
SIGNATURE_HEADER = "Jiglink-Signature"
WEBHOOK_ID_HEADER = "Jiglink-Webhook-Id"
#: Where our public keys are listed in production. Dev's are at ``https://jiglink.dev/.well-known/…`` of the same path.
KEY_DIRECTORY_URL = "https://jiglink.com/.well-known/http-message-signatures-directory"

_SECRET_KEY = re.compile(r"^jig_(?:org|sk_(?:live|test))_[A-Za-z0-9_-]{46}\Z")
_HEX_MAC = re.compile(r"^[0-9a-f]{64}\Z")
_SECONDS = re.compile(r"^[0-9]{1,12}\Z")
_ADDRESS = re.compile(r"^(https?://)([^/?#]*)([^?#]*)(?:\?([^#]*))?(#.*)?\Z", re.IGNORECASE | re.DOTALL)
_KEY_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}\Z")
_MAX_WAIT_SECONDS = 60
#: What our own signature must cover: the method, the address in its parts, the body, the event, where our keys are.
_COVERED = (
    '"@method"',
    '"@authority"',
    '"@path"',
    '"@query"',
    '"content-digest"',
    '"jiglink-webhook-id"',
    '"signature-agent";key="jiglink"',
)
#: How far behind ours a receiver's clock may be.
_CLOCK_SECONDS = 60
_INPUT = re.compile(r"(?:^|,)\s*jiglink=\(([^)]*)\)([^,]*)")
_SIGNATURE = re.compile(r"(?:^|,)\s*jiglink=:([A-Za-z0-9+/]+={0,2}):")
_PARAMETER = re.compile(r';([a-z][a-z0-9_.*-]*)=(?:"([^"]*)"|([^;]*))')
_MAX_DELAY_SECONDS = 8.0

#: ``transport(method, url, headers, body, timeout) -> (status, headers with lower-case names, body)``; raises
#: ``TransportError`` when there is no answer at all.
Transport = Callable[[str, str, Dict[str, str], Optional[bytes], float], Tuple[int, Dict[str, str], bytes]]


class TransportError(Exception):
    """No answer at all: the connection failed or an attempt ran out of time. A GET, a PUT or a POST is repeated first."""


class JiglinkError(Exception):
    """A refusal of the API (RFC 9457). Branch on ``code`` (``link.alias_taken``), never on the message; ``http.502``
    when something before the API answered."""

    def __init__(
        self,
        status: int,
        code: str,
        problem: Optional[Dict[str, Any]],
        request_id: Optional[str],
        retry_after: Optional[int],
    ) -> None:
        title = problem.get("title") if isinstance(problem, dict) else None
        super().__init__(f"{code}: {title}" if isinstance(title, str) else f"The Jiglink API answered {status}")
        self.status = status
        self.code = code
        #: The problem as the API wrote it, or None when the answer was no problem.
        self.problem = problem
        #: Say it when you write to us.
        self.request_id = request_id
        #: How long the API asks you to wait; None when it does not.
        self.retry_after = retry_after

    @classmethod
    def from_answer(cls, status: int, headers: Dict[str, str], body: bytes) -> "JiglinkError":
        try:
            decoded = json.loads(body.decode("utf-8"))
        except ValueError:
            decoded = None
        problem = (
            decoded
            if isinstance(decoded, dict) and isinstance(decoded.get("code"), str) and isinstance(decoded.get("title"), str)
            else None
        )
        request_id = problem.get("requestId") if problem is not None else None
        return cls(
            status,
            problem["code"] if problem is not None else f"http.{status}",
            problem,
            request_id if isinstance(request_id, str) else headers.get("x-request-id"),
            retry_after_seconds(headers),
        )


def retry_after_seconds(headers: Dict[str, str]) -> Optional[int]:
    """Seconds, as the API writes them; None when it does not ask."""
    value = headers.get("retry-after", "").strip()
    return int(value) if re.match(r"^[0-9]{1,6}\Z", value) else None


def idempotency_key() -> str:
    """A new one for each intended POST. Keep it while you repeat that one: the API then answers as the first time."""
    return f"sdk_{uuid.uuid4()}"


_new_idempotency_key = idempotency_key


def verify_webhook(
    body: Union[str, bytes],
    header: Optional[str],
    secrets: Union[str, Sequence[str]],
    tolerance_seconds: int = 300,
    now: Optional[float] = None,
) -> bool:
    """Whether a webhook really came from Jiglink.

    Give it the body exactly as it arrived (bytes, before any JSON parsing), the ``Jiglink-Signature`` header and your
    endpoint's secret (``whsec_…``); while you change secrets on your side, both. ``now`` is your clock in seconds,
    ``time.time()`` by default.
    """
    if not isinstance(header, str):
        return False
    times: List[str] = []
    given: List[str] = []
    for part in header.split(","):
        name, equals, value = part.partition("=")
        if not equals:
            continue
        name, value = name.strip(), value.strip()
        if name == "t":
            times.append(value)
        elif name == "v1" and _HEX_MAC.match(value):
            given.append(value)
    if len(times) != 1 or not _SECONDS.match(times[0]):
        return False
    seconds = int(times[0])
    if abs(int(time.time() if now is None else now) - seconds) > tolerance_seconds:
        return False
    raw = body.encode("utf-8") if isinstance(body, str) else bytes(body)
    signed = f"{seconds}.".encode("ascii") + raw
    matched = False
    for secret in [secrets] if isinstance(secrets, str) else secrets:
        expected = hmac.new(secret.encode("utf-8"), signed, hashlib.sha256).hexdigest()
        # Every candidate is compared, so the time taken says nothing about which one matched.
        for value in given:
            matched = hmac.compare_digest(expected, value) or matched
    return matched


def verify_webhook_with_public_key(
    url: str,
    headers: Mapping[str, Union[str, Sequence[str]]],
    body: Union[str, bytes],
    directory: Union[str, bytes, Mapping[str, Any]],
    now: Optional[float] = None,
    directory_url: str = KEY_DIRECTORY_URL,
    method: str = "POST",
) -> bool:
    """Whether Jiglink's own key signed a delivery (RFC 9421, in the form of Web Bot Auth): the check with our public
    key, which needs no secret.

    ``url`` is the endpoint's address as you gave it to Jiglink (from your configuration, never from the request),
    ``headers`` the request's (names in any case), ``body`` exactly as it arrived, and ``directory`` the answer of
    ``KEY_DIRECTORY_URL``, as text or decoded. It fetches nothing: keep the directory up to an hour, and when a delivery
    is refused and your copy is older than a minute, fetch it again and ask once more. ``now`` is your clock in seconds.
    It says who sent the request, not for which endpoint of yours: ``verify_webhook`` with the endpoint's secret proves
    both.
    """
    lower: Dict[str, str] = {}
    for name, value in headers.items():
        if value is not None:
            lower[name.lower()] = value if isinstance(value, str) else ", ".join(value)
    found = _INPUT.search(lower.get("signature-input", ""))
    signature = _SIGNATURE.search(lower.get("signature", ""))
    if found is None or signature is None:
        return False
    covered, rest = found.group(1), found.group(2)
    parameters: Dict[str, str] = {}
    for match in _PARAMETER.finditer(rest):
        quoted = match.group(2)
        parameters.setdefault(match.group(1), quoted if quoted is not None else match.group(3).strip())
    created, expires = parameters.get("created", ""), parameters.get("expires", "")
    clock = time.time() if now is None else now
    if not _SECONDS.match(created) or not _SECONDS.match(expires):
        return False
    if not (int(created) <= clock + _CLOCK_SECONDS and clock <= int(expires)):
        return False
    if parameters.get("tag") != "web-bot-auth":
        return False
    raw = body.encode("utf-8") if isinstance(body, str) else bytes(body)
    digest = "sha-256=:" + base64.b64encode(hashlib.sha256(raw).digest()).decode("ascii") + ":"
    if lower.get("content-digest") != digest or lower.get("signature-agent") != f'jiglink="{directory_url}"':
        return False
    names = covered.split(" ")
    if any(name not in names for name in _COVERED):
        return False
    parts = urllib.parse.urlsplit(url)
    try:
        port = parts.port
    except ValueError:
        return False
    host = parts.hostname
    if not parts.scheme or not host:
        return False
    usual = {"https": 443, "http": 80}.get(parts.scheme.lower())
    authority = (f"[{host}]" if ":" in host else host) + ("" if port is None or port == usual else f":{port}")
    # The lines that were signed, from what you know of the request.
    known: Dict[str, Optional[str]] = {
        '"@method"': method,
        '"@authority"': authority,
        '"@path"': parts.path or "/",
        '"@query"': "?" + parts.query,
        '"content-digest"': digest,
        '"jiglink-webhook-id"': lower.get("jiglink-webhook-id"),
        '"signature-agent";key="jiglink"': f'"{directory_url}"',
    }
    lines: List[str] = []
    for name in names:
        value = known[name] if name in known else lower.get(name[1:-1])
        if value is None:
            return False
        lines.append(f"{name}: {value}")
    lines.append(f'"@signature-params": ({covered}){rest.rstrip()}')
    try:
        signed = base64.b64decode(signature.group(1), validate=True)
    except ValueError:
        return False
    key = _public_key_of(directory, parameters.get("keyid", ""))
    return key is not None and _ed25519.verify(key, "\n".join(lines).encode("utf-8"), signed)


def _public_key_of(directory: Union[str, bytes, Mapping[str, Any]], key_id: str) -> Optional[bytes]:
    """The raw public key of the directory's Ed25519 key with this id."""
    try:
        listed = json.loads(directory) if isinstance(directory, (str, bytes)) else directory
    except ValueError:
        return None
    keys = listed.get("keys") if isinstance(listed, collections.abc.Mapping) else None
    for one in keys if isinstance(keys, list) else []:
        if (
            isinstance(one, collections.abc.Mapping)
            and one.get("kid") == key_id
            and one.get("kty") == "OKP"
            and one.get("crv") == "Ed25519"
            and isinstance(one.get("x"), str)
        ):
            try:
                key = base64.urlsafe_b64decode(one["x"] + "=" * (-len(one["x"]) % 4))
            except ValueError:
                return None
            return key if len(key) == 32 else None
    return None


def _parts_of(url: str) -> Tuple[str, str, str, Optional[str], str]:
    match = _ADDRESS.match(url)
    if match is None:
        raise ValueError("A link to sign is an http:// or https:// address")
    scheme, authority, path, query, fragment = match.groups()
    return scheme, authority, path, query, fragment or ""


def signed_text_of(url: str) -> str:
    """What is signed for an address: ``<host in lower case><path without a trailing slash>?<query as written>``."""
    _, authority, path, query, _ = _parts_of(url)
    host = authority[authority.rfind("@") + 1 :]
    start = host.find("]") + 1 if host.startswith("[") else 0
    colon = host.find(":", start)
    host = host if colon == -1 else host[:colon]
    return f"{host.lower()}{path.rstrip('/')}?{query or ''}"


def sign_link(url: str, key_id: str, secret: str) -> str:
    """The link with its signature as its last parameter (``$sig=v1.<key id>.<signature>``).

    Sign the link as you will send it: a parameter changed, added or encoded otherwise afterwards makes the signature
    fail. ``secret`` is the signing key, ``jig_sign_…``: for servers only.
    """
    scheme, authority, path, query, fragment = _parts_of(url)
    if not _KEY_ID.match(key_id):
        raise ValueError("A signing key id is letters, digits, - and _")
    if not secret.startswith("jig_sign_"):
        raise ValueError("A signing key looks like jig_sign_…")
    if query is not None and re.search(r"(?:^|&)\$sig=", query):
        raise ValueError("The link is signed already")
    digest = hmac.new(secret.encode("utf-8"), signed_text_of(url).encode("utf-8"), hashlib.sha256).digest()
    mac = base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")
    joiner = "?" if query is None else ("" if query == "" else "&")
    head = f"{scheme}{authority}{path}" + ("" if query is None else f"?{query}")
    return f"{head}{joiner}$sig=v1.{key_id}.{mac}{fragment}"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:  # type: ignore[override]
        return None


_opener = urllib.request.build_opener(_NoRedirect)


def urllib_transport(
    method: str, url: str, headers: Dict[str, str], body: Optional[bytes], timeout: float
) -> Tuple[int, Dict[str, str], bytes]:
    """The default transport: ``urllib``, no redirect followed."""
    request = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with _opener.open(request, timeout=timeout) as answer:
            return answer.status, {k.lower(): v for k, v in answer.headers.items()}, answer.read()
    except urllib.error.HTTPError as error:
        return error.code, {k.lower(): v for k, v in error.headers.items()}, error.read()
    except (urllib.error.URLError, OSError) as error:
        raise TransportError(f"No answer from the Jiglink API: {error}") from None


FileInput = Union[str, "os.PathLike[str]", bytes]


class BaseClient:
    """See ``Client``."""

    #: The version of the API's document this client was written from.
    VERSION = ""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        retries: int = 2,
        timeout: float = 30.0,
        retry_delay: float = 0.5,
        environment_id: Optional[str] = None,
        transport: Optional[Transport] = None,
        sleep: Optional[Callable[[float], None]] = None,
    ) -> None:
        """``api_key`` is ``jig_org_…``, or a project's ``jig_sk_live_…`` or ``jig_sk_test_…``: for servers only.
        ``retries`` after the first attempt, ``timeout`` of one attempt and ``retry_delay`` before the first repeat, in
        seconds. ``environment_id``: with an organization's key, the environment's id that calls about a project's
        environment are sent for (``Jiglink-Environment``)."""
        # Without the value: an exception's message is logged.
        if not isinstance(api_key, str) or not _SECRET_KEY.match(api_key):
            raise ValueError("A key looks like jig_org_…, jig_sk_live_… or jig_sk_test_…")
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._retries = retries
        self._timeout = timeout
        self._retry_delay = retry_delay
        self._environment_id = environment_id
        self._transport: Transport = transport or urllib_transport
        self._sleep: Callable[[float], None] = sleep or time.sleep
        #: The status and headers (lower-case names) of the last answer: ``ratelimit-remaining``, ``jiglink-dry-run``.
        self.last_response: Optional[Dict[str, Any]] = None

    verify_webhook = staticmethod(verify_webhook)
    sign_link = staticmethod(sign_link)
    signed_text_of = staticmethod(signed_text_of)
    idempotency_key = staticmethod(idempotency_key)

    def paginate(self, operation: Union[str, Callable[..., Any]], *args: Any, **kwargs: Any) -> Iterator[Dict[str, Any]]:
        """Every item of a list, page after page::

        for link in jiglink.paginate("list_links", query={"limit": 100}): ...
        """
        method = getattr(self, operation) if isinstance(operation, str) else operation
        query = dict(kwargs.pop("query", None) or {})
        while True:
            page = method(*args, query=query, **kwargs)
            yield from page["data"]
            if page.get("nextCursor") is None:
                return
            query["cursor"] = page["nextCursor"]

    def run_import(
        self,
        file: FileInput,
        action: str,
        *,
        file_name: Optional[str] = None,
        format: Optional[str] = None,
        dry_run: Optional[bool] = None,
        template_id: Optional[str] = None,
        environment_id: Optional[str] = None,
        poll_interval: float = 1.0,
        timeout: float = 600.0,
    ) -> Dict[str, Any]:
        """Imports a file of links as a job (``create_import``), waits for it to end (``get_job``) and reads its result
        (``get_job_result``). The upload carries one idempotency key, so a repeat after a lost answer starts no second
        job.

        ``file`` is a path or the file's bytes. Gives ``{"job": …, "result": …}``: the job as it ended (``done``,
        ``failed``, ``cancelled``) and its result file's text, a line for each row refused, or None when it has none.
        """
        fields: Dict[str, str] = {"action": action}
        if format is not None:
            fields["format"] = format
        if dry_run is not None:
            fields["dryRun"] = "true" if dry_run else "false"
        if template_id is not None:
            fields["templateId"] = template_id
        job = self._call("POST", "/v1/imports", {}, None, None, "json", environment_id=environment_id, upload=(fields, file, file_name))
        end = time.monotonic() + timeout
        while job["state"] not in ("done", "failed", "cancelled"):
            if time.monotonic() > end:
                raise TimeoutError(f"The job {job['id']} has not ended in time; ask get_job about it later")
            self._sleep(poll_interval)
            job = self._call("GET", "/v1/jobs/{jobId}", {"jobId": job["id"]}, None, None, "json", environment_id=environment_id)
        result = None
        if job.get("result") is not None:
            raw = self._call("GET", "/v1/jobs/{jobId}/result", {"jobId": job["id"]}, None, None, "file", environment_id=environment_id)
            result = raw.decode("utf-8")
        return {"job": job, "result": result}

    def _call(
        self,
        method: str,
        template: str,
        path: Dict[str, Any],
        query: Optional[Dict[str, Any]],
        body: Any,
        answer: str,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
        upload: Optional[Tuple[Dict[str, str], FileInput, Optional[str]]] = None,
    ) -> Any:
        url = self._base_url + re.sub(
            r"\{(\w+)\}", lambda match: urllib.parse.quote(str(path[match.group(1)]), safe=""), template
        )
        pairs = []
        for name, value in {**(query or {}), **({"dryRun": True} if dry_run else {})}.items():
            if value is None:
                continue
            if isinstance(value, bool):
                value = "true" if value else "false"
            elif isinstance(value, (list, tuple)):
                value = ",".join(str(one) for one in value)
            pairs.append(f"{urllib.parse.quote(str(name), safe='')}={urllib.parse.quote(str(value), safe='')}")
        if pairs:
            url += "?" + "&".join(pairs)
        headers = {
            "authorization": f"Bearer {self._api_key}",
            "accept": "application/json",
            "user-agent": f"jiglink-python/{self.VERSION}",
        }
        environment_id = environment_id if environment_id is not None else self._environment_id
        if environment_id is not None:
            headers["jiglink-environment"] = environment_id
        if method == "POST":
            # One key for every attempt of this call: a repeat is answered as the first try.
            headers["idempotency-key"] = idempotency_key or _new_idempotency_key()
        payload: Optional[bytes] = None
        if upload is not None:
            headers["content-type"], payload = _multipart(*upload)
        elif body is not None:
            headers["content-type"] = "application/json"
            payload = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        status, answer_headers, text = self._send(method, url, headers, payload)
        self.last_response = {"status": status, "headers": answer_headers}
        if status >= 400:
            raise JiglinkError.from_answer(status, answer_headers, text)
        if answer == "none":
            return None
        if answer == "file":
            return text
        return json.loads(text.decode("utf-8"))

    def _send(self, method: str, url: str, headers: Dict[str, str], payload: Optional[bytes]) -> Tuple[int, Dict[str, str], bytes]:
        """Repeats a GET, a PUT or a POST with its idempotency key after a 429, a 503, no answer at all, and the 409 of a
        first try that is still running. A 4xx is never repeated."""
        repeatable = method in ("GET", "PUT") or "idempotency-key" in headers
        attempts = self._retries if repeatable else 0
        attempt = 0
        while True:
            is_last = attempt >= attempts
            try:
                status, answer_headers, text = self._transport(method, url, headers, payload, self._timeout)
            except TransportError:
                if is_last:
                    raise
                self._sleep(self._delay(attempt))
                attempt += 1
                continue
            asked = retry_after_seconds(answer_headers)
            asks_to_repeat = status in (429, 503) or (status == 409 and asked is not None)
            if is_last or not asks_to_repeat or (asked or 0) > _MAX_WAIT_SECONDS:
                return status, answer_headers, text
            self._sleep(self._delay(attempt) if asked is None else float(asked))
            attempt += 1

    def _delay(self, attempt: int) -> float:
        return min(_MAX_DELAY_SECONDS, self._retry_delay * 2**attempt) * (0.5 + random.random() / 2)


def _multipart(fields: Dict[str, str], file: FileInput, file_name: Optional[str]) -> Tuple[str, bytes]:
    """The text fields first, then the file: the API reads them in that order."""
    if isinstance(file, (bytes, bytearray)):
        content = bytes(file)
        name = file_name or "import.csv"
    else:
        with open(file, "rb") as handle:
            content = handle.read()
        name = file_name or os.path.basename(os.fspath(file))
    boundary = f"jiglink-{uuid.uuid4().hex}"
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"\r\n\r\n{value}\r\n'.encode("utf-8")
        for field, value in fields.items()
    ]
    safe = re.sub(r'["\r\n]', "_", name)
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{safe}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n".encode("utf-8")
        + content
        + f"\r\n--{boundary}--\r\n".encode("utf-8")
    )
    return f"multipart/form-data; boundary={boundary}", b"".join(parts)
