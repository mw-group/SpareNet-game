// One way to read the play history, whoever is looking: the server's list for a signed-in player,
// the list kept in this browser for everybody else. The history page and the home page both use it.

import { useMemo } from 'react';
import { api, useApi, type ApiError } from './api';
import type { Game } from './data';
import { useSession, useSessionStore } from './store/session';
import { useLocalHistory } from './store/history';

type GameList = { games: Game[] };

export interface PlayHistory {
  data?: GameList;
  error?: ApiError;
  loading: boolean;
  /** True when the list is the one kept in this browser. */
  local: boolean;
  /** Forgets one game, or everything when no id is given. */
  forget: (id?: string) => Promise<void>;
}

/** Called when a game starts. The server counts the play itself; this only remembers it for visitors. */
export function notePlayed(id: string) {
  if (!useSessionStore.getState().site?.user) useLocalHistory.getState().record(id);
}

export function usePlayHistory(): PlayHistory {
  const { me } = useSession();
  const played = useLocalHistory((s) => s.played);
  const visitor = me === null;
  const server = useApi<GameList>(me ? '/history' : null);
  // The browser keeps ids only; titles and covers come from the list of games, so a game taken down drops out by itself.
  const listed = useApi<GameList>(visitor && played.length ? '/games?sort=popular&limit=100' : null);
  const mine = useMemo<GameList | undefined>(() => {
    if (!played.length) return { games: [] };
    if (!listed.data) return undefined;
    const byId = new Map(listed.data.games.map((g) => [g.id, g]));
    return { games: played.flatMap((p) => { const g = byId.get(p.id); return g ? [{ ...g, lastPlayed: p.last, timesPlayed: p.times }] : []; }) };
  }, [played, listed.data]);

  if (me === undefined) return { loading: true, local: false, forget: async () => {} };
  if (visitor) {
    const forget = async (id?: string) => { if (id) useLocalHistory.getState().remove(id); else useLocalHistory.getState().clear(); };
    return { data: mine, error: mine ? undefined : listed.error, loading: !mine && !listed.error, local: true, forget };
  }
  const forget = async (id?: string) => { await api('/history' + (id ? '/' + id : ''), undefined, 'DELETE'); server.reload(); };
  return { data: server.data, error: server.error, loading: server.loading, local: false, forget };
}
