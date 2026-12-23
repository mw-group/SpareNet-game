// Games played in this browser by a visitor who is not signed in. Kept on the device only.
// A signed-in player's history is kept by the server instead (see history.ts).

import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export interface Played { id: string; last: string; times: number }

interface Local {
  /** Newest first. */
  played: Played[];
  record: (id: string) => void;
  remove: (id: string) => void;
  clear: () => void;
}

const MOST = 100;

export const useLocalHistory = create<Local>()(
  persist(
    (set) => ({
      played: [],
      record: (id) => set((s) => {
        const before = s.played.find((x) => x.id === id);
        const entry = { id, last: new Date().toISOString(), times: (before?.times ?? 0) + 1 };
        return { played: [entry, ...s.played.filter((x) => x.id !== id)].slice(0, MOST) };
      }),
      remove: (id) => set((s) => ({ played: s.played.filter((x) => x.id !== id) })),
      clear: () => set({ played: [] }),
    }),
    { name: 'nendory.history', version: 1 },
  ),
);
