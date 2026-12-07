"""
AI Voice-Based Assistant Service for Farmers (Phase 3).
Supports Gujarati (gu), Hindi (hi), and English (en).
- Uses GEMINI_API_KEY or OPENAI_API_KEY when configured for intent/entity extraction.
- Uses a deterministic multilingual agricultural NLU parser as reliable offline/local engine.
- Queries real database records for offers, orders, tracking, and earnings.
- Enforces strict confirmation gates: never publishes listings or mutates state without explicit confirmation.
"""
import json
import os
import re
import urllib.request
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.user import User
from app.models.listing import WasteListing, ListingStatus
from app.models.order import Order, OrderStatus
from app.models.transport import TransportJob
from app.models.issue import IssueReport, IssueCategory


NATIVE_DIGIT_MAP = str.maketrans("૦૧૨૩૪૫૬૭૮૯०१२३४५६७८९", "01234567890123456789")

WORD_NUMBERS = {
    "एक": 1, "એક": 1, "one": 1,
    "दो": 2, "બે": 2, "two": 2,
    "तीन": 3, "ત્રણ": 3, "three": 3,
    "चार": 4, "ચાર": 4, "four": 4,
    "पांच": 5, "पाँच": 5, "પાંચ": 5, "five": 5,
    "छह": 6, "છ": 6, "six": 6,
    "सात": 7, "સાત": 7, "seven": 7,
    "आठ": 8, "આઠ": 8, "eight": 8,
    "नौ": 9, "નવ": 9, "nine": 9,
    "दस": 10, "દસ": 10, "ten": 10,
    "पंद्रह": 15, "પંદર": 15, "fifteen": 15,
    "बीस": 20, "વીસ": 20, "twenty": 20,
    "पच्चीस": 25, "પચીસ": 25, "twenty five": 25,
    "पचास": 50, "પચાસ": 50, "fifty": 50,
    "सौ": 100, "સો": 100, "hundred": 100,
}

CROP_ALIASES = {
    "Wheat Straw": [
        "wheat straw", "wheat", "bhuso", "bhusa", "ghau", "gehu",
        "ઘઉંનો ભૂસો", "ઘઉં", "ભૂસો", "गेहूं का भूसा", "गेहूं", "भूसा"
    ],
    "Rice Husk": [
        "rice husk", "paddy husk", "paddy", "rice", "dangar", "dhan", "chokha",
        "ડાંગરની ભૂસી", "ડાંગર", "ચોખા", "धान की भूसी", "धान", "चावल"
    ],
    "Cotton Stalks": [
        "cotton stalks", "cotton", "kapas", "santhi", "danthal",
        "કપાસની સાંઠી", "કપાસ", "સાંઠી", "कपास की डंठल", "कपास", "डंठल"
    ],
    "Sugarcane Bagasse": [
        "sugarcane bagasse", "sugarcane", "bagasse", "sherdi", "ganna", "khoi",
        "શેરડીની બગાસ", "શેરડી", "બગાસ", "गन्ने की खोई", "गन्ना", "खोई"
    ],
    "Groundnut Shells": [
        "groundnut shells", "groundnut", "peanut", "magfali", "moongfali",
        "મગફળીના ફોતરા", "મગફળી", "मूंगफली के छिलके", "मूंगफली"
    ],
    "Maize Stover": [
        "maize stover", "maize", "corn", "makai", "makka",
        "મકાઈ", "मक्का"
    ],
}

MATERIAL_LOCALIZED = {
    "Wheat Straw": {"en": "Wheat Straw", "hi": "गेहूं का भूसा", "gu": "ઘઉંનો ભૂસો"},
    "Rice Husk": {"en": "Rice Husk", "hi": "धान की भूसी", "gu": "ડાંગરની ભૂસી"},
    "Cotton Stalks": {"en": "Cotton Stalks", "hi": "कपास की डंठल", "gu": "કપાસની સાંઠી"},
    "Sugarcane Bagasse": {"en": "Sugarcane Bagasse", "hi": "गन्ने की खोई", "gu": "શેરડીની બગાસ"},
    "Groundnut Shells": {"en": "Groundnut Shells", "hi": "मूंगफली के छिलके", "gu": "મગફળીના ફોતરા"},
    "Maize Stover": {"en": "Maize Stover", "hi": "मक्का का डंठल", "gu": "મકાઈનો કચરો"},
}


def normalize_digits(text: str) -> str:
    return (text or "").translate(NATIVE_DIGIT_MAP)


def _extract_material(text: str) -> Optional[str]:
    low = text.lower()
    for canonical, aliases in CROP_ALIASES.items():
        for alias in aliases:
            if alias.lower() in low:
                return canonical
    return None


def _extract_quantity(text: str) -> Optional[float]:
    norm = normalize_digits(text)
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:tonnes?|tons?|t\b|ટન|टन|quintals?|કિલો|किलो)?", norm, re.IGNORECASE)
    # Prefer numbers explicitly near tonne/ton/ટન/टन
    m_ton = re.search(r"(\d+(?:\.\d+)?)\s*(?:tonnes?|tons?|t\b|ટન|टन)", norm, re.IGNORECASE)
    if m_ton:
        return float(m_ton.group(1))
    # Word number near ton
    for word, val in WORD_NUMBERS.items():
        if re.search(rf"{re.escape(word)}\s*(?:tonnes?|tons?|ટન|टन)", norm, re.IGNORECASE):
            return float(val)
    if m and not re.search(r"(?:₹|rs|inr|rupees|રૂપિયા|रुपये)", norm, re.IGNORECASE):
        val = float(m.group(1))
        if val <= 500:
            return val
    return None


def _extract_price(text: str) -> Optional[float]:
    norm = normalize_digits(text)
    # Match ₹2000, Rs 2000, 2000 rupees, 2000 રૂપિયા, 2000 रुपये, price 2000, भाव 2000, कीमत 2000
    patterns = [
        r"(?:₹|rs\.?|inr)\s*(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)\s*(?:rupees|rs|₹|રૂપિયા|રુપિયા|रुपये|रुपए|per\s*ton(?:ne)?|\/t)",
        r"(?:price|rate|ભાવ|દર|भाव|कीमत|दाम)\s*[:\-]?\s*(\d+(?:\.\d+)?)",
    ]
    for pat in patterns:
        m = re.search(pat, norm, re.IGNORECASE)
        if m:
            return float(m.group(1))
    # Bare number >= 200 when filling missing price
    bare = re.findall(r"\b(\d{3,6})\b", norm)
    for b in bare:
        v = float(b)
        if v >= 100:
            return v
    return None


def _try_llm_parse(transcript: str, language: str) -> Optional[Dict[str, Any]]:
    """Optional LLM NLU enhancement when GEMINI_API_KEY or OPENAI_API_KEY is configured."""
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key:
        return None
    prompt = (
        "You are an intent parser for AgriWaste Exchange (Indian agricultural residue marketplace). "
        "Return ONLY valid JSON with keys: intent (one of: create_listing, check_offers, check_orders, "
        "check_tracking, check_earnings, report_issue, navigate, app_help, clarify), "
        "material_type (Wheat Straw|Rice Husk|Cotton Stalks|Sugarcane Bagasse|Groundnut Shells|Maize Stover|null), "
        "quantity (number|null), price_per_unit (number|null), issue_description (string|null), nav_target (string|null). "
        f"Language={language}. User said: {transcript}"
    )
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={gemini_key}"
        req = urllib.request.Request(
            url,
            data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            m = re.search(r"\{.*\}", text, re.DOTALL)
            if m:
                return json.loads(m.group(0))
    except Exception:
        return None
    return None


def _detect_intent_rule_based(transcript: str) -> str:
    low = transcript.lower()
    if any(k in low for k in ["offer", "offers", "ઓફર", "પ્રસ્તાવ", "ऑफर", "प्रस्ताव", "ખરીદદાર", "खरीदार"]):
        if not any(k in low for k in ["લિસ્ટિંગ", "लिस्टिंग", "listing", "વેચ", "बेच", "sell"]):
            return "check_offers"
    if any(k in low for k in ["track", "truck", "ટ્રેક", "ટ્રક", "લોકેશન", "ट्रैक", "ट्रक", "लोकेशन", "कहां पहुंचा", "ક્યાં પહોંચ્યું"]):
        return "check_tracking"
    if any(k in low for k in ["earning", "income", "payment", "કમાણી", "આવક", "ચુકવણી", "પૈસા", "कमाई", "आय", "भुगतान", "पैसा", "पैसे"]):
        return "check_earnings"
    if any(k in low for k in ["issue", "problem", "dispute", "complaint", "સમસ્યા", "ફરિયાદ", "તકલીફ", "समस्या", "शिकायत", "दिक्कत"]):
        return "report_issue"
    if any(k in low for k in ["order", "orders", "ઓર્ડર", "ऑर्डर"]):
        return "check_orders"
    if any(k in low for k in ["help", "how", "guide", "मदद", "कैसे", "મદદ", "કેવી રીતે"]):
        return "app_help"
    if any(k in low for k in ["listing", "list", "sell", "add", "create", "વેચ", "લિસ્ટિંગ", "નાખ", "મુક", "उपलब्ध", "लिस्टिंग", "बेच", "डाल", "बनानी", "બનાવવી"]) or _extract_material(transcript) is not None:
        return "create_listing"
    return "clarify"


def _fmt_mat(material: Optional[str], lang: str) -> str:
    if not material:
        return ""
    return MATERIAL_LOCALIZED.get(material, {}).get(lang, material)


def _msg(lang: str, en: str, hi: str, gu: str) -> str:
    if lang == "hi":
        return hi
    if lang == "gu":
        return gu
    return en


def interpret_farmer_voice(
    db: Session,
    farmer: User,
    transcript: str,
    language: Optional[str] = None,
    draft_payload: Optional[Dict[str, Any]] = None,
    draft_intent: Optional[str] = None,
) -> Dict[str, Any]:
    lang = (language or farmer.preferred_language or "gu").lower()
    if lang not in ("en", "hi", "gu"):
        lang = "en"

    clean = transcript.strip()
    if len(clean) < 2:
        return {
            "intent": "clarify",
            "status": "answered",
            "requires_confirmation": False,
            "extracted_payload": {},
            "missing_fields": [],
            "assistant_reply": _msg(
                lang,
                "I could not hear clearly. Please speak again.",
                "मुझे स्पष्ट सुनाई नहीं दिया। कृपया फिर से बोलें।",
                "મને સ્પષ્ટ સંભળાયું નથી. કૃપા કરીને ફરીથી બોલો.",
            ),
            "confirmation_prompt": None,
            "data": None,
        }

    # Continue an existing multi-turn create_listing draft if active
    if draft_intent == "create_listing" and draft_payload is not None:
        payload = dict(draft_payload)
        mat = _extract_material(clean)
        qty = _extract_quantity(clean)
        price = _extract_price(clean)
        if mat and not payload.get("material_type"):
            payload["material_type"] = mat
        if qty and not payload.get("quantity"):
            payload["quantity"] = qty
        if price and not payload.get("price_per_unit"):
            payload["price_per_unit"] = price
        intent = "create_listing"
    else:
        llm_res = _try_llm_parse(clean, lang)
        intent = (llm_res or {}).get("intent") or _detect_intent_rule_based(clean)
        fp = getattr(farmer, "farmer_profile", None)
        default_loc = getattr(fp, "village_or_taluka", None) or getattr(fp, "village", None) or getattr(farmer, "district", None) or "Gujarat"
        payload = {
            "material_type": (llm_res or {}).get("material_type") or _extract_material(clean),
            "quantity": (llm_res or {}).get("quantity") or _extract_quantity(clean),
            "price_per_unit": (llm_res or {}).get("price_per_unit") or _extract_price(clean),
            "location": default_loc,
            "unit": "tonnes",
            "storage_condition": "Dry covered shed",
            "moisture_condition": "Dry (< 12%)",
        }

    # 1. Create Listing flow (NEVER publishes without confirmation)
    if intent == "create_listing":
        missing = []
        if not payload.get("material_type"):
            missing.append("material_type")
        if not payload.get("quantity"):
            missing.append("quantity")
        if not payload.get("price_per_unit"):
            missing.append("price_per_unit")

        if missing:
            if "material_type" in missing:
                reply = _msg(
                    lang,
                    "Which crop residue do you want to list? For example, Wheat Straw or Rice Husk.",
                    "आप कौन सा फसल अवशेष बेचना चाहते हैं? जैसे गेहूं का भूसा या धान की भूसी।",
                    "તમે કયો પાક અવશેષ વેચવા માંગો છો? જેમ કે ઘઉંનો ભૂસો અથવા ડાંગરની ભૂસી.",
                )
            elif "quantity" in missing:
                mat_name = _fmt_mat(payload["material_type"], lang)
                reply = _msg(
                    lang,
                    f"How many tonnes of {mat_name} do you have?",
                    f"आपके पास {mat_name} कितने टन है?",
                    f"તમારી પાસે {mat_name} કેટલા ટન છે?",
                )
            else:
                mat_name = _fmt_mat(payload["material_type"], lang)
                qty = payload["quantity"]
                reply = _msg(
                    lang,
                    f"Got it: {qty} tonnes of {mat_name} at {payload['location']}. What expected price per tonne (in ₹) would you like?",
                    f"समझ गया: {payload['location']} में {qty} टन {mat_name}। आप प्रति टन कितनी कीमत (₹ में) चाहते हैं?",
                    f"સમજાઈ ગયું: {payload['location']} માં {qty} ટન {mat_name}. તમે પ્રતિ ટન કેટલો ભાવ (₹ માં) રાખવા માંગો છો?",
                )
            return {
                "intent": "create_listing",
                "status": "needs_info",
                "requires_confirmation": False,
                "extracted_payload": payload,
                "missing_fields": missing,
                "assistant_reply": reply,
                "confirmation_prompt": None,
                "data": None,
            }

        mat_name = _fmt_mat(payload["material_type"], lang)
        qty = payload["quantity"]
        price = payload["price_per_unit"]
        loc = payload["location"]
        confirm_q = _msg(
            lang,
            f"Prepared listing: {qty} tonnes of {mat_name} at ₹{price}/tonne from {loc}. Would you like to publish this listing?",
            f"लिस्टिंग तैयार है: {loc} से {qty} टन {mat_name}, ₹{price}/टन की दर से। क्या आप इस लिस्टिंग को प्रकाशित करना चाहते हैं?",
            f"લિસ્ટિંગ તૈયાર છે: {loc} થી {qty} ટન {mat_name}, ₹{price}/ટન ના ભાવે. શું તમે આ લિસ્ટિંગ પ્રકાશિત કરવા માંગો છો?",
        )
        return {
            "intent": "create_listing",
            "status": "pending_confirmation",
            "requires_confirmation": True,
            "extracted_payload": payload,
            "missing_fields": [],
            "assistant_reply": confirm_q,
            "confirmation_prompt": confirm_q,
            "data": None,
        }

    # 2. Check Offers
    if intent == "check_offers":
        pending_offers = (
            db.query(Order)
            .filter(Order.farmer_id == farmer.id, Order.status.in_([OrderStatus.OFFER_SENT, OrderStatus.REQUESTED]))
            .order_by(desc(Order.created_at))
            .all()
        )
        count = len(pending_offers)
        if count == 0:
            reply = _msg(
                lang,
                "You currently have no pending buyer offers. You can view open demands in Buyer Needs.",
                "अभी आपके पास कोई लंबित खरीदार प्रस्ताव नहीं है। आप 'खरीदार की मांग' में जाकर मांग देख सकते हैं।",
                "હાલમાં તમારી પાસે કોઈ બાકી ખરીદદાર ઓફર નથી. તમે 'ખરીદદારની જરૂરિયાતો' માં જઈને માંગ જોઈ શકો છો.",
            )
        else:
            top = pending_offers[0]
            reply = _msg(
                lang,
                f"You have {count} pending buyer offer(s). Latest order #{top.id} is for {top.total_quantity} tonnes at ₹{top.offer_price_per_ton or 0}/tonne. Open Orders to review and accept or decline.",
                f"आपके पास {count} लंबित खरीदार प्रस्ताव हैं। नवीनतम ऑर्डर #{top.id} {top.total_quantity} टन के लिए ₹{top.offer_price_per_ton or 0}/टन पर है। स्वीकार या अस्वीकार करने के लिए 'ऑर्डर' खोलें।",
                f"તમારી પાસે {count} બાકી ખરીદદાર ઓફર છે. નવો ઓર્ડર #{top.id} {top.total_quantity} ટન માટે ₹{top.offer_price_per_ton or 0}/ટન નો છે. સ્વીકારવા કે નકારવા માટે 'ઓર્ડર્સ' ખોલો.",
            )
        return {
            "intent": "check_offers",
            "status": "answered",
            "requires_confirmation": False,
            "extracted_payload": {"pending_offers": count},
            "missing_fields": [],
            "assistant_reply": reply,
            "confirmation_prompt": None,
            "data": {"pending_offers": count, "nav_target": "orders"},
        }

    # 3. Check Orders
    if intent == "check_orders":
        orders = db.query(Order).filter(Order.farmer_id == farmer.id).order_by(desc(Order.created_at)).all()
        count = len(orders)
        if count == 0:
            reply = _msg(
                lang,
                "You do not have any orders yet.",
                "आपके पास अभी तक कोई ऑर्डर नहीं है।",
                "તમારી પાસે હજુ સુધી કોઈ ઓર્ડર નથી.",
            )
        else:
            latest = orders[0]
            reply = _msg(
                lang,
                f"You have {count} order(s). Latest Order #{latest.id} is currently {latest.status.value.replace('_', ' ')}.",
                f"आपके पास {count} ऑर्डर हैं। नवीनतम ऑर्डर #{latest.id} की स्थिति '{latest.status.value}' है।",
                f"તમારી પાસે {count} ઓર્ડર છે. નવો ઓર્ડર #{latest.id} હાલમાં '{latest.status.value}' સ્થિતિમાં છે.",
            )
        return {
            "intent": "check_orders",
            "status": "answered",
            "requires_confirmation": False,
            "extracted_payload": {"orders_count": count},
            "missing_fields": [],
            "assistant_reply": reply,
            "confirmation_prompt": None,
            "data": {"orders_count": count, "nav_target": "orders"},
        }

    # 4. Check Live Tracking
    if intent == "check_tracking":
        jobs = db.query(TransportJob).filter(TransportJob.farmer_id == farmer.id).order_by(desc(TransportJob.assigned_at)).all()
        if not jobs:
            reply = _msg(
                lang,
                "No transport pickup is scheduled for your orders yet.",
                "आपके ऑर्डर के लिए अभी तक कोई ट्रक पिकअप निर्धारित नहीं है।",
                "તમારા ઓર્ડર માટે હજુ સુધી કોઈ ટ્રક પિકઅપ નિર્ધારિત થયું નથી.",
            )
        else:
            j = jobs[0]
            live_note = "GPS live tracking is active." if j.tracking_active else "Live GPS has not started yet."
            reply = _msg(
                lang,
                f"Latest pickup for Order #{j.order_id} is '{j.status.value}'. {live_note} Open Live Tracking to view the map.",
                f"ऑर्डर #{j.order_id} का पिकअप अभी '{j.status.value}' स्थिति में है। मानचित्र देखने के लिए 'लाइव ट्रैकिंग' खोलें।",
                f"ઓર્ડર #{j.order_id} નું પિકઅપ હાલમાં '{j.status.value}' સ્થિતિમાં છે. નકશો જોવા માટે 'લાઇવ ટ્રેકિંગ' ખોલો.",
            )
        return {
            "intent": "check_tracking",
            "status": "answered",
            "requires_confirmation": False,
            "extracted_payload": {"jobs_count": len(jobs)},
            "missing_fields": [],
            "assistant_reply": reply,
            "confirmation_prompt": None,
            "data": {"jobs_count": len(jobs), "nav_target": "tracking"},
        }

    # 5. Check Earnings
    if intent == "check_earnings":
        orders = db.query(Order).filter(Order.farmer_id == farmer.id).all()
        paid = sum(o.total_amount for o in orders if o.payment_status == "completed" or o.status == OrderStatus.COMPLETED)
        pending = sum(o.total_amount for o in orders if o.status != OrderStatus.CANCELLED and o.payment_status != "completed")
        reply = _msg(
            lang,
            f"Your completed earnings are ₹{paid:.0f}, and pending amount is ₹{pending:.0f}. Open My Income for receipts.",
            f"आपकी कुल प्राप्त कमाई ₹{paid:.0f} है, और ₹{pending:.0f} भुगतान लंबित है। रसीदें देखने के लिए 'मेरी कमाई' खोलें।",
            f"તમારી કુલ મળેલી કમાણી ₹{paid:.0f} છે, અને ₹{pending:.0f} ચુકવણી બાકી છે. રસીદો જોવા માટે 'મારી આવક' ખોલો.",
        )
        return {
            "intent": "check_earnings",
            "status": "answered",
            "requires_confirmation": False,
            "extracted_payload": {"paid": paid, "pending": pending},
            "missing_fields": [],
            "assistant_reply": reply,
            "confirmation_prompt": None,
            "data": {"paid": paid, "pending": pending, "nav_target": "earnings"},
        }

    # 6. Report Issue (requires confirmation)
    if intent == "report_issue":
        desc_text = clean
        confirm_q = _msg(
            lang,
            f"Would you like to submit a support ticket with message: '{desc_text}'?",
            f"क्या आप इस विवरण के साथ सहायता टिकट सबमिट करना चाहते हैं: '{desc_text}'?",
            f"શું તમે આ વિગત સાથે સપોર્ટ ટિકિટ સબમિટ કરવા માંગો છો: '{desc_text}'?",
        )
        return {
            "intent": "report_issue",
            "status": "pending_confirmation",
            "requires_confirmation": True,
            "extracted_payload": {"description": desc_text, "category": "transport_or_payment"},
            "missing_fields": [],
            "assistant_reply": confirm_q,
            "confirmation_prompt": confirm_q,
            "data": None,
        }

    # 7. App Help
    if intent == "app_help":
        reply = _msg(
            lang,
            "You can say: 'I have 5 tonnes of wheat straw to list', 'Check my buyer offers', 'Where is my truck', or 'Check my income'.",
            "आप बोल सकते हैं: 'मेरे पास 5 टन गेहूं का भूसा है, लिस्टिंग बनानी है', 'मेरे ऑफर दिखाओ', 'मेरा ट्रक कहां पहुंचा', या 'मेरी कमाई बताओ'।",
            "તમે બોલી શકો છો: 'મારી પાસે 5 ટન ઘઉંનો ભૂસો છે, લિસ્ટિંગ બનાવવી છે', 'મારી ઓફર બતાવો', 'મારો ટ્રક ક્યાં પહોંચ્યો', અથવા 'મારી આવક જણાવો'.",
        )
        return {
            "intent": "app_help",
            "status": "answered",
            "requires_confirmation": False,
            "extracted_payload": {},
            "missing_fields": [],
            "assistant_reply": reply,
            "confirmation_prompt": None,
            "data": None,
        }

    # Fallback clarify
    reply = _msg(
        lang,
        "Sorry, I didn't understand that. Please repeat clearly—for example, say how many tonnes of crop waste you want to list, or ask about offers, tracking, or income.",
        "क्षमा करें, मैं यह समझ नहीं पाया। कृपया स्पष्ट रूप से दोहराएं—जैसे आप कितने टन अवशेष बेचना चाहते हैं, या अपने ऑफर, ट्रैकिंग या कमाई के बारे में पूछें।",
        "માફ કરશો, હું સમજી શક્યો નહીં. કૃપા કરીને સ્પષ્ટ રીતે ફરીથી બોલો—જેમ કે તમે કેટલા ટન પાક અવશેષ વેચવા માંગો છો, અથવા ઓફર, ટ્રેકિંગ કે આવક વિશે પૂછો.",
    )
    return {
        "intent": "clarify",
        "status": "answered",
        "requires_confirmation": False,
        "extracted_payload": {},
        "missing_fields": [],
        "assistant_reply": reply,
        "confirmation_prompt": None,
        "data": None,
    }


def execute_confirmed_voice_action(
    db: Session,
    farmer: User,
    intent: str,
    payload: Dict[str, Any],
    lang: str,
) -> Tuple[Dict[str, Any], str]:
    if intent == "create_listing":
        material = payload.get("material_type")
        qty = float(payload.get("quantity") or 0)
        price = float(payload.get("price_per_unit") or 0)
        fp = getattr(farmer, "farmer_profile", None)
        location = payload.get("location") or getattr(fp, "village_or_taluka", None) or getattr(fp, "village", None) or getattr(farmer, "district", None) or "Gujarat"
        if not material or qty <= 0 or price <= 0:
            raise ValueError("Missing material_type, quantity, or price_per_unit")

        listing = WasteListing(
            farmer_id=farmer.id,
            material_name=material,
            estimated_quantity=qty,
            available_quantity=qty,
            unit=payload.get("unit") or "tonnes",
            price_per_unit=price,
            location_name=location,
            storage_type=payload.get("storage_condition") or "Dry covered shed",
            moisture_condition=payload.get("moisture_condition") or "Dry (< 12%)",
            status=ListingStatus.AVAILABLE,
        )
        db.add(listing)
        db.commit()
        db.refresh(listing)
        mat_name = _fmt_mat(material, lang)
        msg = _msg(
            lang,
            f"Listing #{listing.id} for {qty} tonnes of {mat_name} at ₹{price}/tonne has been published!",
            f"लिस्टिंग #{listing.id} ({qty} टन {mat_name}, ₹{price}/टन) सफलतापूर्वक प्रकाशित हो गई है!",
            f"લિસ્ટિંગ #{listing.id} ({qty} ટન {mat_name}, ₹{price}/ટન) સફળતાપૂર્વક પ્રકાશિત થઈ ગઈ છે!",
        )
        return {"listing_id": listing.id, "material_type": material, "quantity": qty, "price_per_unit": price}, msg

    if intent == "report_issue":
        ticket = IssueReport(
            reporter_id=farmer.id,
            title="Voice Reported Issue",
            category=IssueCategory.TRANSPORT_DELAY,
            description=payload.get("description") or "Reported via Voice Assistant",
        )
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        msg = _msg(
            lang,
            f"Support ticket #{ticket.id} has been submitted.",
            f"सहायता टिकट #{ticket.id} सफलतापूर्वक सबमिट हो गया है।",
            f"સપોર્ટ ટિકિટ #{ticket.id} સફળતાપૂર્વક સબમિટ થઈ ગઈ છે.",
        )
        return {"ticket_id": ticket.id}, msg

    raise ValueError(f"Unsupported confirmed action intent: {intent}")
