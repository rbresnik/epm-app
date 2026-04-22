import { computed, ref } from "vue";

const STORAGE_KEY = "ep-app-language";
const allowedLanguages = new Set(["en", "es"]);

const language = ref("");
const isLanguageReady = ref(false);

function initializeLanguage() {
  if (isLanguageReady.value) {
    return;
  }

  let savedLanguage = "";
  if (typeof window !== "undefined") {
    try {
      savedLanguage = window.localStorage.getItem(STORAGE_KEY) || "";
    } catch (error) {
      savedLanguage = "";
    }
  }

  language.value = allowedLanguages.has(savedLanguage) ? savedLanguage : "";
  isLanguageReady.value = true;
}

function setLanguage(nextLanguage) {
  if (!allowedLanguages.has(nextLanguage)) {
    return;
  }

  language.value = nextLanguage;
  if (typeof window !== "undefined") {
    window.localStorage.setItem(STORAGE_KEY, nextLanguage);
  }
}

const isSpanish = computed(() => language.value === "es");
const hasLanguageSelection = computed(() => allowedLanguages.has(language.value));

function t(englishText, spanishText) {
  return isSpanish.value ? spanishText : englishText;
}

export function useLanguage() {
  initializeLanguage();

  return {
    language,
    isLanguageReady,
    isSpanish,
    hasLanguageSelection,
    setLanguage,
    t
  };
}
