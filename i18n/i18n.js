/**
 * AgriWaste Exchange - Modular Localization (i18n) Engine
 * Supports Gujarati (gu), Hindi (hi), English (en) with extensible registry
 * for Marathi, Punjabi, Tamil, Telugu, Kannada, etc.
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

  async function loadLanguageFile(lang) {
    if (!SUPPORTED_LANGUAGES[lang]) return {};
    if (dictionaries[lang] && Object.keys(dictionaries[lang]).length > 0) {
      return dictionaries[lang];
    }
    try {
      const resp = await fetch(`i18n/${lang}.json?v=1`);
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

  function applyTranslations(root = document) {
    root.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      const val = t(key, el.textContent);
      if (val) el.textContent = val;
    });
    root.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      const val = t(key, el.getAttribute("placeholder") || "");
      if (val) el.setAttribute("placeholder", val);
    });
    root.querySelectorAll("[data-i18n-title]").forEach((el) => {
      const key = el.getAttribute("data-i18n-title");
      const val = t(key, el.getAttribute("title") || "");
      if (val) el.setAttribute("title", val);
    });
    // Sync all language selectors across the app
    root.querySelectorAll("[data-lang-selector]").forEach((sel) => {
      if (sel.value !== currentLang) sel.value = currentLang;
    });
  }

  async function initI18n() {
    await loadLanguageFile("en");
    if (currentLang !== "en") {
      await loadLanguageFile(currentLang);
    }
    document.documentElement.lang = currentLang;
    applyTranslations();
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
    applyTranslations();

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
