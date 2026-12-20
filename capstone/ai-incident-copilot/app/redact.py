"""Strip secrets from logs BEFORE they leave the cluster (DevSecOps: never send credentials to an LLM)."""
import re

# (name, pattern, replacement). Replacement may reference groups to keep the non-secret prefix.
_PATTERNS: list[tuple[str, re.Pattern[str], str]] = [
    ("PRIVATE_KEY", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]+?-----END [A-Z ]*PRIVATE KEY-----"), "[REDACTED:PRIVATE_KEY]"),
    ("AWS_ACCESS_KEY", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"), "[REDACTED:AWS_ACCESS_KEY]"),
    ("GITHUB_TOKEN", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"), "[REDACTED:GITHUB_TOKEN]"),
    ("ANTHROPIC_KEY", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}"), "[REDACTED:ANTHROPIC_KEY]"),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+"), "[REDACTED:JWT]"),
    ("URL_CREDENTIALS", re.compile(r"(://)[^/\s:@]+:[^/\s@]+@"), r"\1[REDACTED:URL_CREDENTIALS]@"),
    ("BEARER", re.compile(r"(?i)\b(bearer\s+)[A-Za-z0-9._\-]{16,}"), r"\1[REDACTED:BEARER]"),
    ("KV_SECRET", re.compile(r"(?i)\b(password|passwd|secret|token|api_key|apikey)(\s*[=:]\s*)[^\s,;\"']+"),
     r"\1\2[REDACTED:KV_SECRET]"),
]


def redact(text: str) -> tuple[str, dict[str, int]]:
    """Return (redacted_text, counts_by_type)."""
    counts: dict[str, int] = {}
    for name, pattern, replacement in _PATTERNS:
        text, n = pattern.subn(replacement, text)
        if n:
            counts[name] = n
    return text, counts
