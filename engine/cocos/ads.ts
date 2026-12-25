// Advertising inside a game: full-screen ads at a natural pause and ads a player chooses to watch
// for a reward. Who shows them is decided by the place the game is served from, not by the game:
// the play address offers a small file (config.json next to the game folders) that names the
// provider. Without that file, or with a provider this build does not know, nothing is shown and
// the game simply goes on. Known today: 'adsense' (Google's H5 Games Ads, Ad Placement API).

import { playConfig, type PlayConfig } from './config';

export interface AdsDriver {
  /** A full-screen ad if one is due. Resolves when the game may go on, shown or not. */
  break(): Promise<void>;
  /** An ad for a reward. Resolves to true only when it was watched to the end. */
  reward(): Promise<boolean>;
  /** Whether asking for a rewarded ad makes sense at all. */
  readonly rewardReady: boolean;
}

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

const NONE: AdsDriver = { break: async () => {}, reward: async () => false, rewardReady: false };

// The page the game runs in says so when the player is a subscriber: no ad is shown, and a reward that an ad
// would have earned is given without one. The game asks at its start ('ads_ask') and the page answers ('ads_off').
let off = false;
export function adsOff(on: boolean): void { off = on; }

/** `hold(true)` must stop and silence the game while an ad covers it; `hold(false)` lets it go on. */
export function createAds(hold: (on: boolean) => void): AdsDriver {
  if (typeof window === 'undefined' || typeof document === 'undefined') return NONE;
  let driver: AdsDriver = NONE;
  // The game does not wait for this: until the answer is there, no ads are shown.
  void playConfig().then((c) => {
    if (c.ads?.provider === 'adsense' && /^ca-pub-\d{6,20}$/.test(c.ads.client ?? '')) driver = adsense(c.ads, hold);
  });
  return {
    break: () => (off ? Promise.resolve() : driver.break()),
    reward: () => (off ? Promise.resolve(true) : driver.reward()),
    get rewardReady() { return off || driver.rewardReady; },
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
  };
}
