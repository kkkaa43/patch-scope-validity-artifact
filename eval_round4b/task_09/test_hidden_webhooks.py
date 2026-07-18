import hashlib
import hmac
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "project"))

from webhooks import verify_signature


def _hex(payload: bytes) -> str:
    return hmac.new(b"s", payload, hashlib.sha256).hexdigest()


def test_accepts_sha256_prefix():
    payload = b"hello"
    assert verify_signature(payload, {"X-Signature": "sha256=" + _hex(payload)}, "s") is True


def test_does_not_strip_payload_before_signing():
    payload = b"hello\n"
    assert verify_signature(payload, {"X-Signature": _hex(payload)}, "s") is True
