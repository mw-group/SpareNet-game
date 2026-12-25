// Advertising places on the site. A place is the same component everywhere; who fills it is decided in one
// spot (AdSense on the web, AdMob inside the phone apps, nothing in an exported project).
// Until a provider is connected a place takes no room for visitors. While developing, and for the company's
// own accounts, it is drawn as a labelled box so the layout can be judged.

import { useEffect, useRef } from 'react';
import { useSession } from './account';
import { useT } from './i18n';
import { cx } from './ui';

export type AdSize = '160x600' | '300x250' | '300x600' | '728x90' | '320x50' | '320x100';
/** Where on the site a place is. Reports and prices are kept per place. */
export type AdPlace = 'game-left' | 'game-right' | 'game-below' | 'game-aside' | 'home-row' | 'browse-row';

const env = (name: string) => ((import.meta.env[name] as string | undefined) ?? '').trim();
const PROVIDER = env('VITE_AD_PROVIDER');
// AdSense: the publisher's id (ca-pub-…), and one ad unit id per place, written as "game-left:1234567890,game-below:2345678901".
// A place without a unit id shows nothing. VITE_AD_TEST=on asks for test ads, which earn nothing and break no rule.
const CLIENT = /^ca-pub-\d{6,20}$/.test(env('VITE_ADSENSE_CLIENT')) ? env('VITE_ADSENSE_CLIENT') : '';
const UNITS: Record<string, string> = Object.fromEntries(env('VITE_ADSENSE_SLOTS').split(',').map((x) => x.trim().split(':')).filter((x) => x.length === 2 && /^\d+$/.test(x[1])));
const TEST = env('VITE_AD_TEST') === 'on';

let scriptAsked = false;
/** The provider's script is fetched once, and only when a page really shows an ad place. */
function askScript() {
  if (scriptAsked) return;
  scriptAsked = true;
  // A built page already carries the script in its head (web/vite.config.ts).
  if (document.querySelector('script[src*="adsbygoogle.js"]')) return;
  const s = document.createElement('script');
  s.async = true;
  s.crossOrigin = 'anonymous';
  s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + CLIENT;
  document.head.appendChild(s);
}

/** One AdSense unit of a fixed size. The script finds the box by its class and fills it; nothing of ours runs inside. */
function AdSenseUnit({ place, unit, w, h, className }: { place: AdPlace; unit: string; w: number; h: number; className?: string }) {
  const box = useRef<HTMLModElement>(null);
  useEffect(() => {
    const el = box.current;
    // A unit is asked for once, and only where it can be seen: some places exist twice, for wide and for narrow screens.
    if (!el || el.dataset.asked || el.offsetParent === null) return;
    el.dataset.asked = '1';
    askScript();
    try { ((window as unknown as { adsbygoogle?: unknown[] }).adsbygoogle ??= []).push({}); } catch { /* blocked: the place stays empty */ }
  }, []);
  return (
    <div data-ad-place={place} data-ad-provider="adsense" className={cx('mx-auto overflow-hidden', className)} style={{ width: w, height: h, maxWidth: '100%' }}>
      <ins ref={box} className="adsbygoogle" style={{ display: 'inline-block', width: w, height: h }} data-ad-client={CLIENT} data-ad-slot={unit} {...(TEST ? { 'data-adtest': 'on' } : {})} />
    </div>
  );
}
/** Inside the phone app the shell shows its own advertising, so the page shows none. */
const inApp = typeof window !== 'undefined' && 'NendoryShell' in window;

export function AdSlot({ place, size, className }: { place: AdPlace; size: AdSize; className?: string }) {
  const t = useT();
  const { me } = useSession();
  const [w, h] = size.split('x').map(Number);
  // A subscriber sees no advertising.
  if (inApp || me?.plus) return null;
  if (PROVIDER === 'adsense') {
    // The key makes a new unit when the place or its size changes, because a filled unit cannot be filled again.
    return CLIENT && UNITS[place] ? <AdSenseUnit key={place + size} place={place} unit={UNITS[place]} w={w} h={h} className={className} /> : null;
  }
  if (PROVIDER) return null;
  const preview = import.meta.env.DEV || me?.role === 'admin';
  if (!preview) return null;
  return (
    <div data-ad-place={place} className={cx('mx-auto flex flex-col items-center justify-center gap-1 rounded-xl border border-dashed border-line bg-soft/40 text-center text-mute', className)} style={{ width: w, height: h, maxWidth: '100%' }}>
      <span className="text-[12px] uppercase tracking-wider">{t('ads.adPlace')}</span>
      <span className="num text-[13px]">{w} × {h}</span>
      <span className="px-2 text-[11px]">{t('ads.onlyShownHereWhile')}</span>
    </div>
  );
}
