// Advertising inside a game: full-screen ads at a natural pause and ads a player chooses to watch
// for a reward. Who shows them is decided by the place the game is served from, not by the game:
// the play address offers a small file (config.json next to the game folders) that names the
// provider. Without that file, or with a provider this build does not know, nothing is shown and
// the game simply goes on. Known today: 'adsense' (Google's H5 Games Ads, Ad Placement API).
// Inside the Nendory app the app shows the ads itself (AdMob): the game asks it and waits for its word.
// There the game may also ask for a strip of advertising above or below its picture (a banner); on a web
// page the places around the game belong to the site, and the same call does nothing.

import { playConfig, type PlayConfig } from './config';

export interface AdsDriver {
  /** A full-screen ad if one is due. Resolves when the game may go on, shown or not. */
  break(): Promise<void>;
  /** An ad for a reward. Resolves to true only when it was watched to the end. */
  reward(): Promise<boolean>;
  /** Whether asking for a rewarded ad makes sense at all. */
  readonly rewardReady: boolean;
  /** A strip of advertising beside the game's picture, or 'none' to take it away. */
  banner(where: Strip): void;
}

export type Strip = 'top' | 'bottom' | 'none';

type AdsConfig = NonNullable<PlayConfig['ads']>;
/** What the provider's script understands; see https://developers.google.com/ad-placement/apis */
interface Placement {
  type?: 'start' | 'next' | 'reward' | 'pause' | 'browse';
  name?: string;
  beforeAd?(): void; afterAd?(): void;
  beforeReward?(show: () => void): void; adDismissed?(): void; adViewed?(): void;
  adBreakDone?(info: unknown): void;
  preloadAdBreaks?: 'on' | 'auto'; sound?: 'on' | 'off'; onReady?(): void;
}

/** If the provider says nothing within this time (its script was blocked, the line is down), the game goes on. */
const SILENCE = 2500;

const NONE: AdsDriver = { break: async () => {}, reward: async () => false, rewardReady: false, banner: () => {} };

// The page the game runs in says so when the player is a subscriber: no ad is shown, and a reward that an ad
// would have earned is given without one. The game asks at its start ('ads_ask') and the page answers ('ads_off').
let off = false;
/** Takes a strip that is up away again once the player turns out to be a subscriber. */
let clear: (() => void) | undefined;
export function adsOff(on: boolean): void { off = on; if (on) clear?.(); }

/** `hold(true)` must stop and silence the game while an ad covers it; `hold(false)` lets it go on. */
export function createAds(hold: (on: boolean) => void): AdsDriver {
  if (typeof window === 'undefined' || typeof document === 'undefined') return NONE;
  let driver: AdsDriver = NONE;
  const app = (window as { NendoryShell?: Shell }).NendoryShell;
  if (app) driver = inApp(app, hold);
  // The game does not wait for this: until the answer is there, no ads are shown.
  else void playConfig().then((c) => {
    if (c.ads?.provider === 'adsense' && /^ca-pub-\d{6,20}$/.test(c.ads.client ?? '')) driver = adsense(c.ads, hold);
  });
  clear = () => driver.banner('none');
  return {
    break: () => (off ? Promise.resolve() : driver.break()),
    reward: () => (off ? Promise.resolve(true) : driver.reward()),
    get rewardReady() { return off || driver.rewardReady; },
    banner: (where) => driver.banner(off ? 'none' : where),
  };
}

interface Shell { postMessage(text: string): void }

/** The app around the game shows the ads. Each request carries a number; the app answers by calling
 *  `window.__mwAd(id, state, ok)`: 'show' when the ad covers the screen, 'done' when the game may go on
 *  (ok: a reward was earned), and with id 0 'ready' (ok: a rewarded ad could start now). An app that does
 *  not know the question stays silent, and the game goes on. A strip is asked for with kind 'banner' and
 *  `where`; the app makes room for it beside the game and gives no answer. */
function inApp(app: Shell, hold: (on: boolean) => void): AdsDriver {
  let ready = false, next = 1;
  const waiting = new Map<number, (state: string, ok: boolean) => void>();
  (window as unknown as { __mwAd?: (id: number, state: string, ok?: boolean) => void }).__mwAd = (id, state, ok) => {
    if (state === 'ready') ready = !!ok;
    else waiting.get(id)?.(state, !!ok);
  };
  const say = (kind: string, id: number, more?: Record<string, string>): boolean => {
    try { app.postMessage(JSON.stringify({ mw: 'ad', data: { kind, id, ...more } })); return true; } catch { return false; }
  };
  let strip: Strip = 'none';
  const ask = (kind: 'break' | 'reward'): Promise<boolean> => new Promise<boolean>((done) => {
    const id = next++;
    let over = false, showing = false;
    const finish = (ok: boolean): void => { if (over) return; over = true; clearTimeout(silent); waiting.delete(id); if (showing) hold(false); done(ok); };
    const silent = setTimeout(() => { if (!showing) finish(false); }, SILENCE);
    waiting.set(id, (state, ok) => {
      if (state === 'show') { if (!showing) { showing = true; clearTimeout(silent); hold(true); } }
      else if (state === 'done') finish(ok);
    });
    if (!say(kind, id)) finish(false);
  });
  say('ask', 0);
  return {
    break: () => ask('break').then(() => undefined),
    reward: () => ask('reward'),
    get rewardReady() { return ready; },
    banner: (where) => { if (where !== strip) { strip = where; say('banner', 0, { where }); } },
  };
}

function adsense(c: AdsConfig, hold: (on: boolean) => void): AdsDriver {
  const w = window as unknown as { adsbygoogle?: unknown[] };
  w.adsbygoogle = w.adsbygoogle || [];
  // Looked up at every call: once the script has loaded it puts its own object in place of the waiting list.
  const push = (p: Placement): void => { w.adsbygoogle!.push(p); };
  let ready = false;
  const s = document.createElement('script');
  s.async = true;
  s.crossOrigin = 'anonymous';
  s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + c.client;
  s.dataset.adFrequencyHint = /^\d{1,4}s$/.test(c.frequency ?? '') ? c.frequency! : '120s';
  if (c.test) s.dataset.adbreakTest = 'on';
  if (/^ca-host-pub-\d{6,20}$/.test(c.host ?? '')) s.dataset.adHost = c.host!;
  s.onload = () => { ready = true; };
  document.head.appendChild(s);
  push({ preloadAdBreaks: 'on', sound: 'on' });

  /** One placement from asking to "the game may go on". */
  const place = <T>(p: Placement, result: () => T): Promise<T> => new Promise<T>((done) => {
    let over = false, showing = false;
    const finish = (): void => { if (over) return; over = true; if (showing) hold(false); done(result()); };
    const silent = setTimeout(() => { if (!showing) finish(); }, SILENCE);
    push({
      ...p,
      beforeAd: () => { showing = true; clearTimeout(silent); hold(true); },
      afterAd: () => { hold(false); showing = false; },
      adBreakDone: () => { clearTimeout(silent); finish(); },
    });
  });

  return {
    break: () => (ready ? place({ type: 'next', name: 'break' }, () => undefined) : Promise.resolve()),
    reward: () => {
      if (!ready) return Promise.resolve(false);
      let watched = false;
      // The game has already asked the player, so the ad starts as soon as there is one.
      return place({ type: 'reward', name: 'reward', beforeReward: (show) => show(), adViewed: () => { watched = true; }, adDismissed: () => { watched = false; } }, () => watched);
    },
    get rewardReady() { return ready; },
    // The places around a game on a web page are the site's.
    banner: () => {},
  };
}
