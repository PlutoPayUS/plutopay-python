"""PlutoPay webhook signature verification."""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any, Dict


def verify_signature(raw_body: str, signature_header: str, secret: str, tolerance_seconds: int = 300) -> bool:
    """Verify a PlutoPay webhook signature.

    The ``PlutoPay-Signature`` header is ``t={timestamp},v1={signature}``, where
    ``signature = HMAC_SHA256(secret, "{timestamp}.{raw_body}")``. Always verify
    against the RAW request body, before any JSON parsing.
    """
    if not signature_header:
        return False

    parts: Dict[str, str] = {}
    for kv in signature_header.split(","):
        if "=" in kv:
            k, v = kv.split("=", 1)
            parts[k.strip()] = v.strip()

    timestamp = parts.get("t")
    provided = parts.get("v1")
    if not timestamp or not provided:
        return False

    try:
        if abs(time.time() - int(timestamp)) > tolerance_seconds:
            return False
    except ValueError:
        return False

    expected = hmac.new(secret.encode(), f"{timestamp}.{raw_body}".encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, provided)


def construct_event(raw_body: str, signature_header: str, secret: str, tolerance_seconds: int = 300) -> Dict[str, Any]:
    """Verify the signature and return the parsed event, or raise on failure."""
    if not verify_signature(raw_body, signature_header, secret, tolerance_seconds):
        raise ValueError("Invalid PlutoPay webhook signature")
    return json.loads(raw_body)
