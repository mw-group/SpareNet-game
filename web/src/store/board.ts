// Where the creator put the cards of each workbench canvas, by the name of the canvas, and how they like a
// generation to run. Kept on this device, so a canvas looks the same on the next visit. Cards nobody moved are not in here: they follow the automatic layout.

import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export interface Place { x: number; y: number }

interface Boards {
  places: Record<string, Record<string, Place>>;
  put: (canvas: string, moved: Record<string, Place>) => void;
  tidy: (canvas: string) => void;
  /** Whether a generation goes from step to step by itself. Off: the creator confirms each step. */
  auto: boolean;
  setAuto: (auto: boolean) => void;
  /** Whether the list of requests stands open beside the canvas. */
  chat: boolean;
  setChat: (chat: boolean) => void;
  /** What the panel beside the canvas shows: the requests, or the list of the project's files. */
  tab: 'chat' | 'files';
  setTab: (tab: 'chat' | 'files') => void;
  /** The screen the game is tried on in the workbench (an id of DEVICES), and whether it is turned from the game's own way up. */
  device: string;
  turned: boolean;
  setDevice: (device: string, turned?: boolean) => void;
}

export const useBoards = create<Boards>()(
  persist(
    (set) => ({
      places: {},
      auto: true,
      setAuto: (auto) => set({ auto }),
      chat: true,
      setChat: (chat) => set({ chat }),
      tab: 'chat',
      setTab: (tab) => set({ tab }),
      device: 'own',
      turned: false,
      setDevice: (device, turned = false) => set({ device, turned }),
      put: (canvas, moved) => set((s) => ({ places: { ...s.places, [canvas]: { ...s.places[canvas], ...moved } } })),
      tidy: (canvas) => set((s) => { const { [canvas]: _gone, ...rest } = s.places; return { places: rest }; }),
    }),
    { name: 'nendory.boards' },
  ),
);
