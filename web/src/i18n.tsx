// Three interface languages. Text is written inline at the place it is used:
//   const t = useT();  t('Home', 'ホーム', '首页')
// Game titles and descriptions are creators' content and are not translated.

import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';

export type Lang = 'en' | 'ja' | 'zh';
export const LANGS: { id: Lang; label: string }[] = [
  { id: 'en', label: 'English' },
  { id: 'ja', label: '日本語' },
  { id: 'zh', label: '中文' },
];

function initial(): Lang {
  const saved = localStorage.getItem('mw.lang');
  if (saved === 'en' || saved === 'ja' || saved === 'zh') return saved;
  const list = navigator.languages?.length ? navigator.languages : [navigator.language];
  for (const l of list) {
    if (l.startsWith('ja')) return 'ja';
    if (l.startsWith('zh')) return 'zh';
    if (l.startsWith('en')) return 'en';
  }
  return 'en';
}

const LangContext = createContext<{ lang: Lang; setLang: (l: Lang) => void }>({ lang: 'en', setLang: () => {} });

export function LangProvider({ children }: { children: ReactNode }) {
  const [lang, set] = useState<Lang>(initial);
  useEffect(() => { document.documentElement.lang = lang; }, [lang]);
  const setLang = (l: Lang) => { localStorage.setItem('mw.lang', l); set(l); };
  return <LangContext.Provider value={{ lang, setLang }}>{children}</LangContext.Provider>;
}

export function useLang() {
  return useContext(LangContext);
}

export type T = (en: string, ja: string, zh: string) => string;

export function useT(): T {
  const { lang } = useLang();
  return (en, ja, zh) => (lang === 'ja' ? ja : lang === 'zh' ? zh : en);
}

/** 12345 → "12.3K". Kept short so numbers fit on phone cards. */
export function compact(n: number): string {
  if (n >= 1e6) return (n / 1e6).toFixed(1).replace(/\.0$/, '') + 'M';
  if (n >= 1e3) return (n / 1e3).toFixed(1).replace(/\.0$/, '') + 'K';
  return String(n);
}
