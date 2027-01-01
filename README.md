# jiglink

Jiglink is a deep linking service for iOS and Android apps: one link opens the right screen of your app, also when the app has to be installed first (deferred deep linking). This is the client of its API for a backend in Python.

**What you need:** a free project at [jiglink.com](https://jiglink.com/login). Test links work without a card for a project's first 200 clicks. Live links need a card on file, also in a month that costs $0: a month of up to 25,000 clicks costs $0, one of up to 300,000 costs $9 ([prices](https://jiglink.com/pricing)).

One class, `jiglink.Client`, with a method for each operation of `/v1`, and the helpers for a webhook's signature, a signed
link and a file import. Python 3.9 or newer; nothing beyond the standard library.

```sh
pip install jiglink
```

```python
import os
from jiglink import Client, JiglinkError

jiglink = Client(os.environ["JIGLINK_API_KEY"])  # jig_sk_test_… while you build

# The link opens this place in your app, also after an install.
link = jiglink.create_link({"data": {"$deeplink_path": "/event/42"}})
print(link["url"])

for one in jiglink.paginate("list_links", query={"limit": 100}):
    print(one["url"])

try:
    jiglink.create_link({"alias": "summer"})
except JiglinkError as error:
    if error.code == "link.alias_taken":
        ...
```

- **Methods** are the operations' names in snake case (`create_link`, `list_links`, `get_job`): path parameters first,
  then `query` or `body` (dictionaries), then by name `idempotency_key`, `dry_run`, and with an organization's key
  `environment_id`. A JSON answer is a dictionary, a file is bytes, a 204 is None.
- **Retries.** A GET, a PUT and every POST (each carries one idempotency key over its repeats) are tried again after a
  429 or a 503, waiting what `Retry-After` asks up to a minute. A 4xx never is.
- **Errors.** A refusal is a `JiglinkError` with `status`, `code` (`http.502` when something before the API answered),
  `problem`, `request_id` and `retry_after`. No answer at all is a `TransportError`.
- `jiglink.last_response` has the last answer's status and headers (`ratelimit-remaining`, `jiglink-dry-run`).

## Webhooks

```python
from jiglink import verify_webhook

ok = verify_webhook(request.body, request.headers.get("Jiglink-Signature"), os.environ["JIGLINK_WEBHOOK_SECRET"])
```

Give the raw body (bytes), before any JSON parsing.

Every delivery is also signed with Jiglink's own key (RFC 9421), which needs no secret of yours: useful at a gateway in
front of many endpoints. `verify_webhook_with_public_key` checks it against our key directory, which you fetch and keep
(up to an hour; fetch it again when a delivery is refused and your copy is older than a minute). It fetches nothing
itself, and its Ed25519 is written out in Python as RFC 8032 has it: nothing to install.

```python
from jiglink import KEY_DIRECTORY_URL, verify_webhook_with_public_key

ok = verify_webhook_with_public_key(
    "https://example.com/hooks/jiglink",  # the endpoint's address as you gave it to Jiglink
    request.headers,
    request.body,
    directory,  # the answer of KEY_DIRECTORY_URL, kept by you
)
```

It proves that the request is Jiglink's, not for which endpoint of yours: `verify_webhook` proves both.

## Signed links

```python
from jiglink import sign_link

url = sign_link("https://go.example.com/summer?campaign=launch", os.environ["JIGLINK_SIGNING_KEY_ID"], os.environ["JIGLINK_SIGNING_KEY"])
```

## Imports

```python
outcome = jiglink.run_import("links.csv", "create", dry_run=True)
print(outcome["job"]["state"], outcome["result"])
```

The client's version (`jiglink.VERSION`) is the version of the API's document it was written from.

## More

- [Start here](https://jiglink.com/developers/start-here): a key and the first link. [The guide to the clients](https://jiglink.com/developers/clients).
- [The reference](https://jiglink.com/developers/reference): every call, its fields and its errors. [Prices](https://jiglink.com/pricing).
- The app's side, which opens the links: the SDKs for [iOS](https://jiglink.com/developers/sdk-ios), [Android](https://jiglink.com/developers/sdk-android), [Flutter](https://jiglink.com/developers/sdk-flutter) and [React Native](https://jiglink.com/developers/sdk-react-native).
- [The source](https://github.com/jiglink/jiglink-python), under the MIT license. It is developed elsewhere and copied there at each release.
- Questions and bugs: hello@jiglink.com.
