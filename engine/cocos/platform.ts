// Platform functions (ads, payment, ranking, events).
// This is the empty implementation: it works without any platform page around the game.
// Every call is also posted to the parent window, which is where the real platform page
// (AdSense / Stripe on the web, a native bridge inside the apps) will answer later.

import type { Platform } from '../api/core';
import type { Runtime } from './runtime';

export interface PlatformLog { type: string; data?: unknown; at: number }

export function createPlatform(rt: Runtime): Platform {
  const log: PlatformLog[] = [];
  const emit = (type: string, data?: unknown) => {
    log.push({ type, data, at: Date.now() });
    try { if (typeof window !== 'undefined' && window.parent !== window) window.parent.postMessage({ mw: type, data }, '*'); } catch { /* not embedded */ }
  };
  (globalThis as { __mw?: unknown }).__mw = {
    log,
    get scene() { return rt.sceneName; },
    get actors() { return rt.actors.filter((a) => a.alive).map((a) => ({ tags: a.tags, x: Math.round(a.x), y: Math.round(a.y), width: a.width, height: a.height })); },
    controls: rt.controls,
    get loaded() { return rt.loaded; },
  };
  return {
    ads: {
      break: async () => { emit('ad_break'); },
      reward: async () => { emit('ad_reward'); return false; },
      rewardReady: false,
    },
    pay: {
      buy: async (productId) => { emit('buy', { productId }); return false; },
      owns: () => false,
    },
    rank: {
      submit: (score, board) => emit('rank_submit', { score, board }),
      show: (board) => emit('rank_show', { board }),
    },
    event: (name, data) => emit('event', { name, ...data }),
    lang: typeof navigator !== 'undefined' ? navigator.language.slice(0, 2) : 'en',
  };
}
