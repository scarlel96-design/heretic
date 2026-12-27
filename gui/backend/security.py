"""Security utilities for Heretic Studio local backend.

Uses Python standard library (`secrets`, `hashlib`, `os`, `pathlib`, `re`) only—
no custom/home-rolled ciphers. Symmetric encryption lives in `vault.py` using the
audited `cryptography` package.
"""

from __future__ import annotations

import hashlib
import os
import re
import secrets
import tempfile
from pathlib import Path
from typing import Callable

from fastapi import Header, HTTPException, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

DEFAULT_CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://cdn.tailwindcss.com https://cdn.jsdelivr.net https://unpkg.com; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data: blob:; "
    "font-src 'self' data:; "
    "connect-src 'self' http://127.0.0.1:* http://localhost:*; "
    "frame-ancestors 'none'; "
    "object-src 'none'; "
    "base-uri 'self'"
)

ALLOWED_HOSTS = frozenset({"127.0.0.1", "localhost", "testserver"})

_SECRET_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"hf_[A-Za-z0-9]{10,}"), "hf_[REDACTED]"),
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "ghp_[REDACTED]"),
    (re.compile(r"github_pat_[A-Za-z0-9_]{20,}"), "github_pat_[REDACTED]"),
    (re.compile(r"(?i)(authorization\s*:\s*bearer\s+)[^\s,;]+"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(bearer\s+)[A-Za-z0-9\-._~+/]+=*"), r"\1[REDACTED]"),
]


def generate_session_token() -> str:
    return secrets.token_urlsafe(32)


def verify_bearer_token(provided: str | None, expected: str) -> bool:
    if not provided or not expected:
        return False
    return secrets.compare_digest(provided.encode("utf-8"), expected.encode("utf-8"))


SESSION_TOKEN: str = os.environ.get("HERETIC_STUDIO_TOKEN") or generate_session_token()


def require_auth(authorization: str | None = Header(default=None)) -> None:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Bearer token.")
    token = authorization[7:].strip()
    if not verify_bearer_token(token, SESSION_TOKEN):
        raise HTTPException(status_code=401, detail="Unauthorized.")


def redact_secrets(text: str) -> str:
    if not text:
        return text
    sanitized = text
    for pattern, replacement in _SECRET_PATTERNS:
        sanitized = pattern.sub(replacement, sanitized)
    return sanitized


def resolve_safe_path(base_dir: Path, candidate: str | Path) -> Path:
    base_resolved = base_dir.resolve()
    target = Path(candidate)
    resolved = target.resolve() if target.is_absolute() else (base_resolved / target).resolve()
    if not resolved.is_relative_to(base_resolved):
        raise ValueError("Path escapes the allowed workspace directory.")
    return resolved


def atomic_write_restricted(target: Path, data: bytes, mode: int = 0o600) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(target.parent), prefix=".tmp_heretic_")
    try:
        if os.name == "posix":
            os.fchmod(fd, mode)
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, target)
    except Exception:
        if os.path.exists(tmp_name):
            try:
                os.remove(tmp_name)
            except OSError:
                pass
        raise


def verify_sha256_digest(data: bytes, expected_hex: str) -> bool:
    cleaned = expected_hex.strip().lower()
    if len(cleaned) != 64 or not all(c in "0123456789abcdef" for c in cleaned):
        return False
    actual = hashlib.sha256(data).hexdigest().lower()
    return secrets.compare_digest(actual, cleaned)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        response.headers.setdefault("Content-Security-Policy", DEFAULT_CSP)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        return response


class HostValidationMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        host_header = request.headers.get("host", "").strip().lower()
        hostname = host_header.split(":")[0].strip("[]")
        if hostname not in ALLOWED_HOSTS:
            return Response(
                content='{"detail":"Invalid Host header"}',
                status_code=400,
                media_type="application/json",
            )
        return await call_next(request)
