"""
Replaceable Translation Service Boundary for AgriWaste Exchange.
- Uses Google Cloud Translation API when GOOGLE_TRANSLATE_API_KEY is configured in environment.
- Falls back to an honest built-in phrase dictionary for common Gujarati/Hindi/English
  agricultural trade phrases while preserving numbers, prices, quantities, OTPs, and IDs.
- Never fabricates a cloud translation if an unknown sentence cannot be translated without an API key.
"""
import os
import re
import html
import urllib.request
import urllib.parse
import json
from typing import Tuple, Optional


PROTECTED_PATTERN = re.compile(
    r"(₹\s?\d[\d,\.]*|\b[A-Z]{2}[-\s]?\d{2}[-\s]?[A-Z]{1,2}[-\s]?\d{3,4}\b|\b(?:AG|ORD|REQ)[-\s]?\d+\b|\b\d+(?:\.\d+)?\s?(?:tonnes?|tons?|T|kg|quintals?)\b|\b\d{4,6}\b)",
    re.IGNORECASE,
)

# Built-in exact/phrase dictionary for common agricultural trade & logistics messages
PHRASE_BOOK = [
    {
        "gu": "મારો માલ કાલે તૈયાર થઈ જશે.",
        "hi": "मेरा माल कल तैयार हो जाएगा।",
        "en": "My material will be ready tomorrow."
    },
    {
        "gu": "માલ તૈયાર છે, તમે પિકઅપ માટે આવી શકો છો.",
        "hi": "माल तैयार है, आप पिकअप के लिए आ सकते हैं।",
        "en": "The material is ready, you can come for pickup."
    },
    {
        "gu": "હું પિકઅપ લોકેશન પર પહોંચી ગયો છું.",
        "hi": "मैं पिकअप लोकेशन पर पहुंच गया हूं।",
        "en": "I have reached the pickup location."
    },
    {
        "gu": "ટ્રક રસ્તામાં છે અને ટૂંક સમયમાં પહોંચશે.",
        "hi": "ट्रक रास्ते में है और जल्द ही पहुंचेगा।",
        "en": "The truck is on the way and will arrive soon."
    },
    {
        "gu": "માલ ફેક્ટરી પર સુરક્ષિત રીતે પહોંચી ગયો છે.",
        "hi": "माल फैक्ट्री पर सुरक्षित रूप से पहुंच गया है।",
        "en": "The material has safely arrived at the factory."
    },
    {
        "gu": "કૃપા કરીને વજનની સ્લિપ મોકલો.",
        "hi": "कृपया वजन की पर्ची भेजें।",
        "en": "Please send the weighbridge slip."
    },
    {
        "gu": "ઓફર સ્વીકારવા બદલ આભાર.",
        "hi": "प्रस्ताव स्वीकार करने के लिए धन्यवाद।",
        "en": "Thank you for accepting the offer."
    },
    {
        "gu": "શું તમે આજે પિકઅપ કરી શકો છો?",
        "hi": "क्या आप आज पिकअप कर सकते हैं?",
        "en": "Can you pick up today?"
    },
    {
        "gu": "નમસ્તે, કૃપા કરીને સમય જણાવો.",
        "hi": "नमस्ते, कृपया समय बताएं।",
        "en": "Hello, please share the timing."
    },
]


def _protect_tokens(text: str) -> Tuple[str, dict]:
    tokens = {}
    def _repl(m):
        key = f"__PROT_{len(tokens)}__"
        tokens[key] = m.group(0)
        return key
    masked = PROTECTED_PATTERN.sub(_repl, text)
    return masked, tokens


def _restore_tokens(text: str, tokens: dict) -> str:
    for k, v in tokens.items():
        text = text.replace(k, v)
    return text


def translate_text(text: str, target_lang: str, source_lang: Optional[str] = None) -> Tuple[str, str]:
    """
    Returns (translated_text, provider_name).
    Raises ValueError if target_lang is unsupported or translation is unavailable without external API.
    """
    if not text or not text.strip():
        raise ValueError("Empty message cannot be translated.")

    target_lang = target_lang.lower().strip()
    if target_lang not in ("en", "gu", "hi"):
        raise ValueError(f"Unsupported target language: {target_lang}")

    clean_text = text.strip()
    if source_lang and source_lang.lower() == target_lang:
        return clean_text, "same_language"

    # 1. Check exact / normalized phrase book first (fast & zero-cost)
    norm = re.sub(r"\s+", " ", clean_text).strip().lower()
    for entry in PHRASE_BOOK:
        for lang_code, phrase in entry.items():
            if phrase.lower() == norm:
                return entry.get(target_lang, clean_text), "built_in_dictionary"

    # 2. If GOOGLE_TRANSLATE_API_KEY is configured, call Google Cloud Translation v2
    api_key = os.getenv("GOOGLE_TRANSLATE_API_KEY", "").strip()
    if api_key:
        masked, tokens = _protect_tokens(clean_text)
        url = f"https://translation.googleapis.com/language/translate/v2?key={urllib.parse.quote(api_key)}"
        payload = {"q": masked, "target": target_lang, "format": "text"}
        if source_lang in ("en", "gu", "hi"):
            payload["source"] = source_lang
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            translated = data["data"]["translations"][0]["translatedText"]
            translated = html.unescape(translated)
            return _restore_tokens(translated, tokens), "google_translate"

    # 3. Keyword-assisted fallback for short trade phrases or clear unavailability error
    raise RuntimeError(
        "External translation service (GOOGLE_TRANSLATE_API_KEY) is not configured for arbitrary text. Original message is preserved."
    )
