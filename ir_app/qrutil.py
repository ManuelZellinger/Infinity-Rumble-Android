"""QR generate (parity with Apple Core Image QR)."""
from __future__ import annotations

import io
from pathlib import Path
from typing import Optional

try:
    import qrcode
    from qrcode.constants import ERROR_CORRECT_M
    HAS_QR = True
except ImportError:
    HAS_QR = False


def friend_payload(first: str, last: str) -> str:
    name = f"{first} {last}".strip()
    from urllib.parse import quote
    return f"infinity-rumble://friend?name={quote(name)}"


def parse_friend_payload(raw: str) -> Optional[str]:
    raw = (raw or "").strip()
    if not raw:
        return None
    if raw.startswith("infinity-rumble://"):
        from urllib.parse import urlparse, parse_qs, unquote
        q = parse_qs(urlparse(raw).query)
        vals = q.get("name") or []
        if vals:
            return unquote(vals[0]).strip() or None
        return None
    return raw


def make_qr_png_path(payload: str, dest: Path) -> Optional[Path]:
    if not HAS_QR or not payload:
        return None
    img = qrcode.make(payload, error_correction=ERROR_CORRECT_M, box_size=10, border=2)
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest)
    return dest


def make_qr_bytes(payload: str) -> Optional[bytes]:
    if not HAS_QR or not payload:
        return None
    img = qrcode.make(payload, error_correction=ERROR_CORRECT_M, box_size=10, border=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
