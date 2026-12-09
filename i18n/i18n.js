/**
 * AgriWaste Exchange - Full-App Modular Localization (i18n) Engine
 * Supports Gujarati (gu), Hindi (hi), English (en) with extensible registry
 * for Marathi, Punjabi, Tamil, Telugu, Kannada, etc.
 * Translates both static [data-i18n] elements and dynamically rendered cards/modals/text nodes.
 */
(function (window) {
  const SUPPORTED_LANGUAGES = {
    en: { code: "en", label: "English", nativeLabel: "English" },
    gu: { code: "gu", label: "Gujarati", nativeLabel: "ગુજરાતી (Gujarati)" },
    hi: { code: "hi", label: "Hindi", nativeLabel: "हिन्दी (Hindi)" }
  };

  const dictionaries = { en: {}, gu: {}, hi: {} };
  let currentLang = localStorage.getItem("agriwaste_preferred_language") || "en";
  if (!SUPPORTED_LANGUAGES[currentLang]) currentLang = "en";

  let observer = null;
  let isApplying = false;
  let pendingRaf = null;

  async function loadLanguageFile(lang) {
    if (!SUPPORTED_LANGUAGES[lang]) return {};
    if (dictionaries[lang] && Object.keys(dictionaries[lang]).length > 0) {
      return dictionaries[lang];
    }
    try {
      const resp = await fetch(`i18n/${lang}.json?v=9`);
      if (resp.ok) {
        dictionaries[lang] = await resp.json();
        return dictionaries[lang];
      }
    } catch (e) {
      console.warn(`i18n fetch fallback for ${lang}:`, e);
    }
    return dictionaries[lang] || {};
  }

  function t(key, fallback) {
    const langDict = dictionaries[currentLang] || {};
    if (langDict[key] !== undefined) return langDict[key];
    const enDict = dictionaries["en"] || {};
    if (enDict[key] !== undefined) return enDict[key];
    return fallback !== undefined ? fallback : key;
  }

  function translateStatus(status) {
    if (!status) return "";
    const norm = String(status).toLowerCase().replace(/\s+/g, "_");
    return t(`status.${norm}`, status);
  }

  // Dynamic token replacements for mixed-data strings (numbers/units/labels)
  const DYNAMIC_TOKENS = {
    hi: [
      [/\bPayment History & Receipts\b/g, "भुगतान इतिहास और रसीदें"],
      [/\bRecorded Invoices\b/g, "दर्ज किए गए चालान"],
      [/\bFactory \/ Plant Address\b/g, "फैक्ट्री / प्लांट का पता"],
      [/\bPlant:/g, "प्लांट:"],
      [/\bDemand:/g, "मांग:"],
      [/\bRequired Date:/g, "आवश्यक तिथि:"],
      [/\bQuality Specs:/g, "गुणवत्ता विवरण:"],
      [/\bDelivery:/g, "डिलीवरी:"],
      [/\bRequirement\b/g, "आवश्यकता"],
      [/\bRem:/g, "शेष:"],
      [/\bopen\b/gi, "खुला"],
      [/\bavailable\b/g, "उपलब्ध"],
      [/\bProfile ID:/g, "प्रोफ़ाइल आईडी:"],
      [/\bAvailable:/g, "उपलब्ध:"],
      [/\bRate:/g, "दर:"],
      [/\bNeed:/g, "आवश्यकता:"],
      [/\bMax:/g, "अधिकतम:"],
      [/\bMax\b/g, "अधिकतम"],
      [/\bvs\b/g, "बनाम"],
      [/\be\.g\.\s*/gi, "उदा. "],
      [/\bStock:/g, "स्टॉक:"],
      [/\bStorage:/g, "भंडारण:"],
      [/\bMoisture:/g, "नमी:"],
      [/\bLocation:/g, "स्थान:"],
      [/\bForm:/g, "प्रकार:"],
      [/\bPayment Status:/g, "भुगतान स्थिति:"],
      [/\bPayment:/g, "भुगतान:"],
      [/\bFarmers\b/g, "किसान"],
      [/\bInvoices\b/g, "चालान"],
      [/\bReceipts\b/g, "रसीदें"],
      [/\bTrips\b/g, "ट्रिप"],
      [/\bSlips\b/g, "पर्चियां"],
      [/\bUsers\b/g, "उपयोगकर्ता"],
      [/\bOpen\b/g, "खुला"],
      [/\bNew\b/g, "नया"],
      [/\/T\b/g, "/टन"],
      [/(\d+(?:\.\d+)?)\s*T\b/g, "$1 टन"],
      [/\btonnes\b/gi, "टन"],
      [/\bTonne\b/g, "टन"],
      [/\bTonnes\b/g, "टन"],
      [/\bDry covered shed\b/gi, "सूखा ढका हुआ शेड"],
      [/\bDry\b/g, "सूखा"],
      [/\bRice Husk\b/gi, "धान की भूसी"],
      [/\bWheat Straw\b/gi, "गेहूं का भूसा"],
      [/\bCotton Stalks\b/gi, "कपास की डंठल"],
      [/\bSugarcane Bagasse\b/gi, "गन्ने की खोई"],
      [/\bGujarat\b/g, "गुजरात"],
      [/\bAhmedabad\b/g, "अहमदाबाद"],
      [/\bSurat\b/g, "सूरत"],
      [/\bVadodara\b/g, "वडोदरा"],
      [/\bRajkot\b/g, "राजकोट"],
      [/\bfarmers selected\b/gi, "किसान चयनित"],
      [/\bMatch\b/g, "मैच"]
    ],
    gu: [
      [/\bPayment History & Receipts\b/g, "ચુકવણી ઇતિહાસ અને રસીદો"],
      [/\bRecorded Invoices\b/g, "નોંધાયેલા બિલ"],
      [/\bFactory \/ Plant Address\b/g, "ફેક્ટરી / પ્લાન્ટનું સરનામું"],
      [/\bPlant:/g, "પ્લાન્ટ:"],
      [/\bDemand:/g, "માંગ:"],
      [/\bRequired Date:/g, "જરૂરી તારીખ:"],
      [/\bQuality Specs:/g, "ગુણવત્તા વિગતો:"],
      [/\bDelivery:/g, "ડિલિવરી:"],
      [/\bRequirement\b/g, "જરૂરિયાત"],
      [/\bRem:/g, "બાકી:"],
      [/\bopen\b/gi, "ખુલ્લું"],
      [/\bavailable\b/g, "ઉપલબ્ધ"],
      [/\bProfile ID:/g, "પ્રોફાઇલ આઈડી:"],
      [/\bAvailable:/g, "ઉપલબ્ધ:"],
      [/\bRate:/g, "ભાવ:"],
      [/\bNeed:/g, "જરૂરિયાત:"],
      [/\bMax:/g, "મહત્તમ:"],
      [/\bMax\b/g, "મહત્તમ"],
      [/\bvs\b/g, "વિ."],
      [/\be\.g\.\s*/gi, "દા.ત. "],
      [/\bStock:/g, "સ્ટોક:"],
      [/\bStorage:/g, "સંગ્રહ:"],
      [/\bMoisture:/g, "ભેજ:"],
      [/\bLocation:/g, "સ્થાન:"],
      [/\bForm:/g, "પ્રકાર:"],
      [/\bPayment Status:/g, "ચુકવણી સ્થિતિ:"],
      [/\bPayment:/g, "ચુકવણી:"],
      [/\bFarmers\b/g, "ખેડૂતો"],
      [/\bInvoices\b/g, "બિલ"],
      [/\bReceipts\b/g, "રસીદો"],
      [/\bTrips\b/g, "ટ્રિપ્સ"],
      [/\bSlips\b/g, "સ્લિપ"],
      [/\bUsers\b/g, "વપરાશકર્તાઓ"],
      [/\bOpen\b/g, "ખુલ્લું"],
      [/\bNew\b/g, "નવું"],
      [/\/T\b/g, "/ટન"],
      [/(\d+(?:\.\d+)?)\s*T\b/g, "$1 ટન"],
      [/\btonnes\b/gi, "ટન"],
      [/\bTonne\b/g, "ટન"],
      [/\bTonnes\b/g, "ટન"],
      [/\bDry covered shed\b/gi, "સૂકો ઢાંકેલો શેડ"],
      [/\bDry\b/g, "સૂકું"],
      [/\bRice Husk\b/gi, "ડાંગરની ભૂસી"],
      [/\bWheat Straw\b/gi, "ઘઉંનું ભૂસું"],
      [/\bCotton Stalks\b/gi, "કપાસની સાંઠી"],
      [/\bSugarcane Bagasse\b/gi, "શેરડીની બગાસ"],
      [/\bGujarat\b/g, "ગુજરાત"],
      [/\bAhmedabad\b/g, "અમદાવાદ"],
      [/\bSurat\b/g, "સુરત"],
      [/\bVadodara\b/g, "વડોદરા"],
      [/\bRajkot\b/g, "રાજકોટ"],
      [/\bfarmers selected\b/gi, "ખેડૂતો પસંદ કર્યા"],
      [/\bMatch\b/g, "મેચ"]
    ]
  };

  function translateTextString(origText) {
    if (!origText || currentLang === "en") return origText;
    const trimmed = origText.replace(/\s+/g, " ").trim();
    if (!trimmed) return origText;

    const phrases = (dictionaries[currentLang] && dictionaries[currentLang].phrases) || {};
    if (phrases[trimmed] !== undefined) {
      const leading = origText.match(/^\s*/)[0];
      const trailing = origText.match(/\s*$/)[0];
      return leading + phrases[trimmed] + trailing;
    }

    // Apply dynamic token replacements if no exact match
    const rules = DYNAMIC_TOKENS[currentLang];
    if (rules) {
      let out = origText;
      let changed = false;
      for (const [regex, repl] of rules) {
        if (regex.test(out)) {
          out = out.replace(regex, repl);
          changed = true;
        }
      }
      if (changed) return out;
    }
    return origText;
  }

  function applyTranslations(root = document.body) {
    if (!root || isApplying) return;
    isApplying = true;
    try {
      // 1. Explicit data-i18n attributes
      root.querySelectorAll("[data-i18n]").forEach((el) => {
        const key = el.getAttribute("data-i18n");
        const val = t(key, el._origText || el.textContent);
        if (!el._origText) el._origText = el.textContent;
        if (val && el.textContent !== val) el.textContent = val;
      });

      root.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
        const key = el.getAttribute("data-i18n-placeholder");
        if (el._origPlaceholder === undefined) el._origPlaceholder = el.getAttribute("placeholder") || "";
        const val = t(key, el._origPlaceholder);
        if (val && el.getAttribute("placeholder") !== val) el.setAttribute("placeholder", val);
      });

      root.querySelectorAll("[data-i18n-title]").forEach((el) => {
        const key = el.getAttribute("data-i18n-title");
        if (el._origTitle === undefined) el._origTitle = el.getAttribute("title") || "";
        const val = t(key, el._origTitle);
        if (val && el.getAttribute("title") !== val) el.setAttribute("title", val);
      });

      // 2. All placeholders without data-i18n-placeholder
      root.querySelectorAll("input[placeholder], textarea[placeholder]").forEach((el) => {
        if (el.hasAttribute("data-i18n-placeholder")) return;
        if (el._origPlaceholder === undefined) el._origPlaceholder = el.getAttribute("placeholder") || "";
        const translated = currentLang === "en" ? el._origPlaceholder : translateTextString(el._origPlaceholder);
        if (el.getAttribute("placeholder") !== translated) {
          el.setAttribute("placeholder", translated);
        }
      });

      // 3. Walk all text nodes (skipping SCRIPT, STYLE, and chat user messages)
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
        acceptNode(node) {
          const parent = node.parentElement;
          if (!parent) return NodeFilter.FILTER_REJECT;
          const tag = parent.tagName;
          if (tag === "SCRIPT" || tag === "STYLE" || tag === "NOSCRIPT") return NodeFilter.FILTER_REJECT;
          if (parent.closest && parent.closest("[data-i18n]")) return NodeFilter.FILTER_REJECT;
          if (parent.closest && parent.closest("#chat-messages-container")) return NodeFilter.FILTER_REJECT;
          if (parent.closest && parent.closest("[data-lang-selector]")) return NodeFilter.FILTER_REJECT;
          if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
          return NodeFilter.FILTER_ACCEPT;
        }
      });

      const nodesToUpdate = [];
      let n;
      while ((n = walker.nextNode())) {
        nodesToUpdate.push(n);
      }

      for (const textNode of nodesToUpdate) {
        if (textNode._origText === undefined) {
          textNode._origText = textNode.nodeValue;
        }
        const targetVal = currentLang === "en"
          ? textNode._origText
          : translateTextString(textNode._origText);
        if (textNode.nodeValue !== targetVal) {
          textNode.nodeValue = targetVal;
        }
      }

      // Sync all language selectors across the app
      document.querySelectorAll("[data-lang-selector]").forEach((sel) => {
        if (sel.value !== currentLang) sel.value = currentLang;
      });
    } finally {
      isApplying = false;
    }
  }

  function startObserver() {
    if (observer || !document.body) return;
    observer = new MutationObserver(() => {
      if (isApplying || currentLang === "en") return;
      if (pendingRaf) cancelAnimationFrame(pendingRaf);
      pendingRaf = requestAnimationFrame(() => {
        pendingRaf = null;
        applyTranslations(document.body);
      });
    });
    observer.observe(document.body, { childList: true, subtree: true, characterData: true });
  }

  async function initI18n() {
    await loadLanguageFile("en");
    if (currentLang !== "en") {
      await loadLanguageFile(currentLang);
    }
    document.documentElement.lang = currentLang;
    applyTranslations(document.body);
    startObserver();
  }

  async function setAppLanguage(lang, persistToBackend = true) {
    if (!SUPPORTED_LANGUAGES[lang]) lang = "en";
    currentLang = lang;
    localStorage.setItem("agriwaste_preferred_language", lang);
    document.documentElement.lang = lang;

    await loadLanguageFile("en");
    if (lang !== "en") {
      await loadLanguageFile(lang);
    }
    applyTranslations(document.body);
    startObserver();

    if (window.currentUser) {
      window.currentUser.preferred_language = lang;
      try {
        localStorage.setItem("agriwaste_current_user", JSON.stringify(window.currentUser));
      } catch (e) {}
    }

    if (persistToBackend && window.isBackendLive && window.authToken && typeof window.apiRequest === "function") {
      try {
        await window.apiRequest("/auth/language", "PATCH", { preferred_language: lang });
      } catch (e) {
        console.warn("Could not persist language to backend:", e);
      }
    }

    if (typeof window.showToast === "function" && persistToBackend) {
      window.showToast(t("profile.language_saved", "Language updated!"), "success");
    }
  }

  window.AgriI18n = {
    SUPPORTED_LANGUAGES,
    getLanguage: () => currentLang,
    t,
    translateStatus,
    applyTranslations,
    initI18n,
    setAppLanguage
  };
  window.t = t;
  window.translateStatus = translateStatus;
  window.setAppLanguage = setAppLanguage;
})(window);
