// What the visitor chose on this device: language, theme, rows per page, which groups of a console menu are open. Kept in the browser, never sent to the server.
// Server data (who is signed in, games, lists) does not belong here.

import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export type Lang = 'en' | 'ja' | 'zh';
export const THEME_IDS = ['dark', 'light', 'red', 'orange', 'yellow', 'green', 'blue', 'purple', 'pink'] as const;
export type Theme = (typeof THEME_IDS)[number];
/** Whether visitors may pick a theme. Off for now: only dark is finished, so everyone gets dark and the button is hidden. */
export const THEME_CHOICE: boolean = false;

interface Settings {
  lang: Lang;
  theme: Theme;
  pageSize: number;
  /** Groups of the console menus ("admin.users") that are open or were closed by hand. A group not listed was never opened. */
  menuOpen: Record<string, boolean>;
  setLang: (lang: Lang) => void;
  setTheme: (theme: Theme) => void;
  setPageSize: (pageSize: number) => void;
  setMenuOpen: (group: string, open: boolean) => void;
}

/** A value kept under one of the keys used before the store existed; read once so nobody loses a choice. */
function old(key: string): string | null {
  try { return localStorage.getItem(key); } catch { return null; }
}

/** The language chosen before, else the first one of the browser that the site has. */
function firstLang(): Lang {
  const saved = old('mw.lang');
  if (saved === 'en' || saved === 'ja' || saved === 'zh') return saved;
  const list = navigator.languages?.length ? navigator.languages : [navigator.language];
  for (const l of list) {
    if (l.startsWith('ja')) return 'ja';
    if (l.startsWith('zh')) return 'zh';
    if (l.startsWith('en')) return 'en';
  }
  return 'en';
}

function firstTheme(): Theme {
  const saved = old('mw.theme');
  return THEME_CHOICE && THEME_IDS.includes(saved as Theme) ? (saved as Theme) : 'dark';
}

export const useSettings = create<Settings>()(
  persist(
    (set) => ({
      lang: firstLang(),
      theme: firstTheme(),
      pageSize: Number(old('mw.pageSize')) || 10,
      menuOpen: {},
      setLang: (lang) => set({ lang }),
      setTheme: (theme) => set({ theme }),
      setPageSize: (pageSize) => set({ pageSize }),
      setMenuOpen: (group, open) => set((s) => (s.menuOpen[group] === open ? s : { menuOpen: { ...s.menuOpen, [group]: open } })),
    }),
    {
      name: 'nendory.settings',
      version: 1,
      partialize: (s) => ({ lang: s.lang, theme: s.theme, pageSize: s.pageSize, menuOpen: s.menuOpen }),
      // A stored value the site no longer knows falls back to the starting one.
      merge: (kept, now) => {
        const k = (kept ?? {}) as Partial<Settings>;
        return {
          ...now,
          lang: k.lang === 'en' || k.lang === 'ja' || k.lang === 'zh' ? k.lang : now.lang,
          theme: THEME_CHOICE && THEME_IDS.includes(k.theme as Theme) ? (k.theme as Theme) : now.theme,
          pageSize: Number(k.pageSize) > 0 ? Number(k.pageSize) : now.pageSize,
          menuOpen: k.menuOpen && typeof k.menuOpen === 'object' ? Object.fromEntries(Object.entries(k.menuOpen).filter(([, v]) => typeof v === 'boolean')) : now.menuOpen,
        };
      },
    },
  ),
);

// The page itself follows the store: language for the browser and screen readers, theme for the colours in app.css.
function show(s: Settings) {
  document.documentElement.lang = s.lang;
  document.documentElement.dataset.theme = s.theme;
}
show(useSettings.getState());
useSettings.subscribe(show);
