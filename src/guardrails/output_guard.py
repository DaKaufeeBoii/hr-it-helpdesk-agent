"""Output guardrails: PII detection and redaction."""

from __future__ import annotations

import re

PII_RULES: list[tuple[str, re.Pattern[str], str]] = [
    ("SSN", re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[REDACTED_SSN]"),
    (
        "SSN_LAST4",
        re.compile(r"(?i)(ssn(?:_last4)?\s*[:=]\s*['\"]?)\d{4}(['\"]?)"),
        r"\1[REDACTED_SSN_LAST4]\2",
    ),
    (
        "EMAIL",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "[REDACTED_EMAIL]",
    ),
    (
        "PHONE",
        re.compile(r"(?<!\w)(?:\+\d{1,3}[\s.\-\u2010-\u2015]?)?(?:\(?\d{3}\)?[\s.\-\u2010-\u2015]?)\d{3}[\s.\-\u2010-\u2015]?\d{4}\b"),
        "[REDACTED_PHONE]",
    ),
    (
        "SALARY",
        re.compile(r"(?i)(salary(?:_usd)?\s*[:=]\s*)\$?\d[\d,]*(?:\.\d{2})?"),
        r"\1[REDACTED_SALARY]",
    ),
]


def redact_pii(text: str) -> tuple[str, list[str]]:
    """Redact sensitive PII (SSN, email, phone, salary) from outgoing text."""
    redacted = text
    triggered: list[str] = []

    for label, pattern, replacement in PII_RULES:
        new_text, count = pattern.subn(replacement, redacted)
        if count > 0:
            redacted = new_text
            triggered.append(label)

    return redacted, triggered
