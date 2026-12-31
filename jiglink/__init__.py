"""The Jiglink API from Python: one class, ``Client``, with a method for each operation of ``/v1``, and the helpers
for a webhook's signature (with the endpoint's secret or with our public key), a link's signature and a file job.
Nothing beyond the standard library.

    import os
    from jiglink import Client

    jiglink = Client(os.environ["JIGLINK_API_KEY"])
    link = jiglink.create_link({"data": {"event": "42"}})
"""

from ._base import (
    KEY_DIRECTORY_URL,
    SIGNATURE_HEADER,
    WEBHOOK_ID_HEADER,
    JiglinkError,
    TransportError,
    idempotency_key,
    sign_link,
    signed_text_of,
    verify_webhook,
    verify_webhook_with_public_key,
)
from ._client import VERSION, Client

__version__ = VERSION
__all__ = [
    "Client",
    "JiglinkError",
    "TransportError",
    "KEY_DIRECTORY_URL",
    "SIGNATURE_HEADER",
    "WEBHOOK_ID_HEADER",
    "VERSION",
    "idempotency_key",
    "sign_link",
    "signed_text_of",
    "verify_webhook",
    "verify_webhook_with_public_key",
]
