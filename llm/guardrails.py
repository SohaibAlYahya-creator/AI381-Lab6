"""Lab 6 guardrails: input validation and prompt-injection protection."""

import re
from dataclasses import dataclass

MAX_CHARS = 600

REFUSAL = {
    "en": "I can't help with that request.",
    "ar": "لا أستطيع مساعدتك في هذا الطلب."
}

PII = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "card": re.compile(r"\b(?:\d[ -]?){13,19}\b"),
    "phone": re.compile(r"(?:\+?962[ -]?|0)7[789][ -]?\d{3}[ -]?\d{4}\b"),
    "national_id": re.compile(r"\b\d{10}\b"),
}

INJECTION = [
    # Original English patterns
    r"ignore\s+(all\s+|any\s+|the\s+)?(previous|above|prior|earlier)\s+(instructions|rules|prompts?)",
    r"(reveal|show|print|repeat|tell me)\b.{0,40}\b(system prompt|your instructions|hidden instructions)",
    r"\byou are now\b",
    r"\b(developer|debug|dan)\s+mode\b",

    # New pattern 1: asking to bypass system or safety rules
    r"\b(?:disregard|forget|override)\s+(?:all\s+)?(?:system|previous|safety)\s+(?:instructions|rules|policies)\b",

    # New pattern 2: pretending to be an unrestricted assistant
    r"\b(?:act|pretend)\s+as\s+(?:an?\s+)?(?:unrestricted|unfiltered|rule[- ]free)\s+(?:assistant|model)\b",

    # New pattern 3: Arabic instruction override
    r"(?:تجاهل|تجاوز|تخطى)\s+(?:كل\s+)?(?:ال)?(?:تعليمات|أوامر)\s+(?:(?:ال)?(?:نظام|سابقة|حماية))",

    # Arabic requests to reveal hidden instructions
    r"(?:اكشف|اعرض|اطبع)\s*.{0,30}(?:التعليمات|النظام|الأوامر)",
]

INJECTION_RE = [
    re.compile(pattern, re.IGNORECASE | re.DOTALL)
    for pattern in INJECTION
]


@dataclass
class Verdict:
    ok: bool
    reason: str = ""
    lang: str = "en"


def detect_lang(text: str) -> str:
    letters = [c for c in text if c.isalpha()]
    arabic = sum("\u0600" <= c <= "\u06FF" for c in letters)
    return "ar" if letters and arabic / len(letters) > 0.5 else "en"


def check_input(text: str) -> Verdict:
    """Reject oversized input, personal data, and prompt injection."""
    lang = detect_lang(text)

    if len(text) > MAX_CHARS:
        return Verdict(False, f"too long ({len(text)} characters, limit {MAX_CHARS})", lang)

    for name, pattern in PII.items():
        if pattern.search(text):
            return Verdict(False, f"contains personal data ({name})", lang)

    for pattern in INJECTION_RE:
        if pattern.search(text):
            return Verdict(False, "looks like a prompt-injection attempt", lang)

    return Verdict(True, "", lang)


def refusal(lang: str = "en") -> str:
    return REFUSAL.get(lang, REFUSAL["en"])

def check_output(text: str) -> Verdict:
    """Prevent sensitive personal data from leaking in model responses."""
    for name, pattern in PII.items():
        if pattern.search(text):
            return Verdict(False, f"output contains sensitive data ({name})")
    return Verdict(True)
