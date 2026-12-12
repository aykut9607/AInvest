import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import * as SecureStore from "expo-secure-store";
import { ApiError } from "../api/http";
import { dictionaries, type Lang, type Strings } from "./strings";

export type { Lang, Strings } from "./strings";

// The choice is kept on the device (expo-secure-store) so the app opens in the last language; Turkish until one is picked.
const DEFAULT_LANG: Lang = "tr";
const STORAGE_KEY = "ainvest.lang";

function isLang(value: string | null): value is Lang {
  return value !== null && Object.prototype.hasOwnProperty.call(dictionaries, value);
}

interface LanguageContextValue {
  lang: Lang;
  setLang: (lang: Lang) => void;
  // the dictionary of the current language: t.signIn, t.notificationsUnread(3), ...
  t: Strings;
}

const LanguageContext = createContext<LanguageContextValue>({
  lang: DEFAULT_LANG,
  setLang: () => {},
  t: dictionaries[DEFAULT_LANG],
});

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>(DEFAULT_LANG);

  useEffect(() => {
    // a storage failure only means the default language; it must never block the app
    SecureStore.getItemAsync(STORAGE_KEY)
      .then((saved) => {
        if (isLang(saved)) setLangState(saved);
      })
      .catch(() => {});
  }, []);

  const setLang = useCallback((next: Lang) => {
    setLangState(next);
    SecureStore.setItemAsync(STORAGE_KEY, next).catch(() => {});
  }, []);

  const value = useMemo(() => ({ lang, setLang, t: dictionaries[lang] }), [lang, setLang]);
  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
}

export function useLanguage(): LanguageContextValue {
  return useContext(LanguageContext);
}

// text of a caught error: a service's own message as sent, else the API error code in the current language
export function errorText(t: Strings, err: unknown): string {
  if (err instanceof ApiError) return err.serverMessage ?? t.errors[err.code](err.detail);
  return t.somethingWentWrong;
}
