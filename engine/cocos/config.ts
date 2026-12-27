// What the place a game is served from says about itself: a small file, config.json, next to the game
// folders. It names who shows advertising and where statistics go. Without that file every part that
// asks simply gets nothing and stays quiet. The file is asked for once, whoever asks first.

export interface PlayConfig {
  ads?: { provider?: string; client?: string; test?: boolean; frequency?: string; host?: string };
  /** Where a game that runs on its own (no page and no app around it) sends its statistics. */
  analytics?: { url?: string };
  /** Where a running game asks the platform (engine/cocos/gate.ts). Without it games ask nobody. */
  gate?: { url?: string };
  /** Playing together: `socket: false` keeps the games on plain HTTP instead of a WebSocket (engine/cocos/netline.ts). */
  net?: { socket?: boolean };
}

let asked: Promise<PlayConfig> | null = null;

export function playConfig(): Promise<PlayConfig> {
  if (asked) return asked;
  if (typeof window === 'undefined' || typeof fetch === 'undefined') return (asked = Promise.resolve({}));
  asked = fetch(new URL('../config.json', location.href).href)
    .then((r) => (r.ok ? r.json() : {}))
    .then((c: unknown) => (c && typeof c === 'object' ? (c as PlayConfig) : {}))
    .catch(() => ({}));
  return asked;
}
