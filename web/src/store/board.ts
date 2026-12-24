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
  /** What the creator chose last on the start page: pictures from the image model, sounds from a sound model. */
  pictures: boolean;
  sound: boolean;
  setChoice: (choice: { pictures?: boolean; sound?: boolean }) => void;
}

export const useBoards = create<Boards>()(
  persist(
    (set) => ({
      places: {},
      auto: true,
      setAuto: (auto) => set({ auto }),
      pictures: false,
      sound: false,
      setChoice: (choice) => set(choice),
      put: (canvas, moved) => set((s) => ({ places: { ...s.places, [canvas]: { ...s.places[canvas], ...moved } } })),
      tidy: (canvas) => set((s) => { const { [canvas]: _gone, ...rest } = s.places; return { places: rest }; }),
    }),
    { name: 'nendory.boards' },
  ),
);
