// Platform functions (ads, payment, ranking, events).
// Payment and ranking are the empty implementation: they work without any platform page around the game.
// Advertising is in ads.ts: shown when the place the game is served from names a provider, nothing otherwise.
// Every call is also posted to the parent window, which is where the real platform page
// (AdSense / Stripe on the web, a native bridge inside the apps) will answer later.

import type { Platform } from '../api/core';
import type { Runtime } from './runtime';
import { createAds } from './ads';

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
    get gate() { return rt.gate.state; },
  };
  const ads = createAds((on) => rt.holdForAd(on));
  return {
    ads: {
      break: async () => { emit('ad_break'); await ads.break(); },
      reward: async () => { emit('ad_reward'); return ads.reward(); },
      get rewardReady() { return ads.rewardReady; },
      banner: (where) => { if (where !== 'top' && where !== 'bottom' && where !== 'none') throw new Error(`[mw] ads.banner: "${String(where)}" is not 'top', 'bottom' or 'none'`); ads.banner(where); },
    },
    pay: {
      buy: async (productId) => { emit('buy', { productId }); return false; },
      owns: () => false,
    },
    rank: {
      // A game whose results the platform decides hands its score in with the result (ctx.content.result, `rank`).
      submit: (score, board) => { if (rt.gate.level === 'medium' || rt.gate.level === 'strong') console.warn('[mw] rank.submit does nothing in this game: pass `rank` to ctx.content.result instead'); else emit('rank_submit', { score, board }); },
      show: (board) => emit('rank_show', { board }),
    },
    event: (name, data) => { emit('event', { name, ...data }); rt.analytics.event(name, data); },
    mayLeave: (on) => { rt.leaveAsked = !!on; },
    photo: async (opts) => {
      const blob = await rt.snapshot(opts?.rect);
      if (!blob) return false;
      const name = (opts?.name ?? 'picture').replace(/[^\p{L}\p{N}_ -]/gu, '').trim().slice(0, 60) || 'picture';
      emit('photo', { name });
      const file = new File([blob], name + '.png', { type: 'image/png' });
      // Phones offer their share sheet (save to photos, send to someone); everywhere else the picture is downloaded.
      const nav = navigator as Navigator & { canShare?: (d: { files: File[] }) => boolean };
      if (rt.controls.enabled && nav.canShare?.({ files: [file] })) {
        try { await nav.share({ files: [file] }); return true; }
        catch (e) { if ((e as { name?: string }).name === 'AbortError') return false; /* not allowed here: download instead */ }
      }
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url; a.download = file.name; a.style.display = 'none';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 30_000);
      return true;
    },
    lang: typeof navigator !== 'undefined' ? navigator.language.slice(0, 2) : 'en',
  };
}
