// Who is signed in. The server is the source of truth: this store only holds its last answer and is never kept in the browser.

import { create } from 'zustand';
import { api, refreshAll } from '../api';

/** `level` and `parts` are set for company accounts: their kind, and the parts of the admin they may open. */
export interface Me { id: string; email: string; name: string; role: 'player' | 'creator' | 'admin'; level: 'super' | 'ops' | 'finance' | null; parts: string[]; creditMicro: number; rights?: { upload: boolean; sell: boolean }; bio: string; birth: string | null; age: number | null; avatar: string | null;
  /** A subscriber (Nendory Plus), and whether the games played are kept from other players. */
  plus: boolean; hidePlays: boolean;
  /** False until the account has agreed to the current terms of use. Company accounts are not asked. */
  agreed: boolean }
/** `terms` is the version of the terms of use in force. */
export interface Site { user: Me | null; devLogin: boolean; accounts: { url: string; key: string } | null; terms: string }

interface SessionState {
  site: Site | null;
  /** The server could not be asked; the visitor is treated as signed out. */
  failed: boolean;
  /** The sign-in dialog is open. */
  asking: boolean;
  reload: () => Promise<void>;
  signIn: () => void;
  closeSignIn: () => void;
  signOut: () => Promise<void>;
}

export const useSessionStore = create<SessionState>()((set, get) => ({
  site: null,
  failed: false,
  asking: false,
  reload: async () => {
    try { set({ site: await api<Site>('/me'), failed: false }); } catch { set({ failed: true }); }
  },
  signIn: () => set({ asking: true }),
  closeSignIn: () => set({ asking: false }),
  signOut: async () => {
    try { await api('/auth/logout', {}); } catch { /* the cookie is cleared on the next answer anyway */ }
    await get().reload();
    refreshAll();
  },
}));

/** What pages need to know about the visitor. `me` is undefined while the first answer is on its way. */
export function useSession() {
  const site = useSessionStore((s) => s.site);
  const failed = useSessionStore((s) => s.failed);
  const reload = useSessionStore((s) => s.reload);
  const signIn = useSessionStore((s) => s.signIn);
  const signOut = useSessionStore((s) => s.signOut);
  const me: Me | null | undefined = site ? site.user : failed ? null : undefined;
  return { me, site, reload, signIn, signOut };
}
