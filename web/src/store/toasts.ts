// Short floating notices. Any code may add one, also outside of components.

import { create } from 'zustand';

export interface ToastItem { id: number; text: string; bad: boolean }

interface Toasts {
  items: ToastItem[];
  push: (text: string, bad?: boolean) => void;
  drop: (id: number) => void;
}

let next = 1;

export const useToasts = create<Toasts>()((set, get) => ({
  items: [],
  push: (text, bad = false) => {
    const id = next++;
    set((s) => ({ items: [...s.items, { id, text, bad }] }));
    // Errors stay longer.
    setTimeout(() => get().drop(id), bad ? 7000 : 3000);
  },
  drop: (id) => set((s) => ({ items: s.items.filter((x) => x.id !== id) })),
}));
