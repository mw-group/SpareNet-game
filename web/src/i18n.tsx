// Three interface languages. The texts live in lang/en.ts, lang/ja.ts and lang/zh.ts; a page names a text by its key:
//   const t = useT();  t('common.home')  ·  t('ui.inTotal', { total })
// English comes with the page; the other languages are fetched when they are chosen.
// Game titles and descriptions are creators' content and are not translated.

import { en, type Key, type Texts } from './lang/en';
import { useSettings, type Lang } from './store/settings';

export type { Key } from './lang/en';
export type { Lang } from './store/settings';

export const LANGS: { id: Lang; label: string }[] = [
  { id: 'en', label: 'English' },
  { id: 'ja', label: '日本語' },
  { id: 'zh', label: '中文' },
];

const tables: Partial<Record<Lang, Texts>> = { en };
const loaders: Record<Lang, () => Promise<Texts>> = {
  en: async () => en,
  ja: () => import('./lang/ja').then((m) => m.ja),
  zh: () => import('./lang/zh').then((m) => m.zh),
};

/** Fetches the texts of a language once. When that fails the site stays readable in English. */
export async function loadLang(l: Lang): Promise<void> {
  if (tables[l]) return;
  try { tables[l] = await loaders[l](); } catch { /* English is used for the missing texts */ }
}

/** The language in use and the way to change it. */
export function useLang() {
  const lang = useSettings((s) => s.lang);
  // The words change only once the new texts are there, so the page never shows two languages at once.
  const setLang = (l: Lang) => { void loadLang(l).then(() => useSettings.getState().setLang(l)); };
  return { lang, setLang };
}

export type Vars = Record<string, string | number>;
export type T = (key: Key, vars?: Vars) => string;

/** Puts the values into the places written {name}. */
function fill(text: string, vars?: Vars): string {
  return vars ? text.replace(/\{(\w+)\}/g, (all, name: string) => (name in vars ? String(vars[name]) : all)) : text;
}

export function useT(): T {
  const { lang } = useLang();
  const table = tables[lang] ?? en;
  return (key, vars) => fill(table[key] ?? en[key], vars);
}

/** 12345 → "12.3K". Kept short so numbers fit on phone cards. */
export function compact(n: number): string {
  if (n >= 1e6) return (n / 1e6).toFixed(1).replace(/\.0$/, '') + 'M';
  if (n >= 1e3) return (n / 1e3).toFixed(1).replace(/\.0$/, '') + 'K';
  return String(n);
}
