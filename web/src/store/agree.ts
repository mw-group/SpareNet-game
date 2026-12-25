// Agreeing to the terms of use on the way into an account.
// `ticked` is kept in the browser, because signing up leaves the page (to Google, LINE or the mailbox) and comes back;
// `waiting` lives only as long as the page.

import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface AgreeState {
  /** The version of the terms the person ticked on the sign-up form. Used once, at the next sign-in. */
  ticked: string | null;
  /** The token of an account the site does not know yet. It is let in once its owner has agreed. */
  waiting: string | null;
  setTicked: (ticked: string | null) => void;
  setWaiting: (waiting: string | null) => void;
}

export const useAgree = create<AgreeState>()(
  persist(
    (set) => ({
      ticked: null,
      waiting: null,
      setTicked: (ticked) => set({ ticked }),
      setWaiting: (waiting) => set({ waiting }),
    }),
    { name: 'nendory.agree', version: 1, partialize: (s) => ({ ticked: s.ticked }) },
  ),
);
