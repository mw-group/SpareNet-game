// Where each workbench canvas is looked at: its shift and zoom, by the name of the canvas. Only for this visit.

import { create } from 'zustand';

export interface View { x: number; y: number; k: number }

interface Boards {
  views: Record<string, View>;
  setView: (id: string, view: View) => void;
}

export const useBoards = create<Boards>((set) => ({
  views: {},
  setView: (id, view) => set((s) => ({ views: { ...s.views, [id]: view } })),
}));
