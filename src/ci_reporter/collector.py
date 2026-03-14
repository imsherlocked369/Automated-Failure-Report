import re
from pathlib import Path


SECRET_PATTERNS = [
    re.compile(r"(api[_-]?key\s*[=:]\s*)([A-Za-z0-9_\-]{8,})", re.IGNORECASE),
    re.compile(r"(token\s*[=:]\s*)([A-Za-z0-9_\-]{8,})", re.IGNORECASE),
    re.compile(r"(secret\s*[=:]\s*)([A-Za-z0-9_\-]{8,})", re.IGNORECASE),
    re.compile(r"(password\s*[=:]\s*)([^\s]+)", re.IGNORECASE),
    re.compile(r"(bearer\s+)([A-Za-z0-9._\-]+)", re.IGNORECASE),
]


def redact_secrets(text: str) -> str:
    redacted = text
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(r"\1[REDACTED]", redacted)
    return redacted


def read_text_file(path: str) -> str:
    return Path(path).read_text(encoding="utf-8", errors="replace")


def read_log_excerpt(log_path: str, max_chars: int = 8000) -> str:
    text = read_text_file(log_path)
    text = redact_secrets(text)
    if len(text) <= max_chars:
        return text
    return text[-max_chars:]
