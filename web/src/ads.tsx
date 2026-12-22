// Advertising places on the site. A place is the same component everywhere; who fills it is decided in one
// spot (AdSense on the web, AdMob inside the phone apps, nothing in an exported project).
// Until a provider is connected a place takes no room for visitors. While developing, and for the company's
// own accounts, it is drawn as a labelled box so the layout can be judged.

import { useSession } from './account';
import { useT } from './i18n';
import { cx } from './ui';

export type AdSize = '160x600' | '300x250' | '300x600' | '728x90' | '320x50' | '320x100';
/** Where on the site a place is. Reports and prices are kept per place. */
export type AdPlace = 'game-left' | 'game-right' | 'game-below' | 'game-aside' | 'home-row' | 'browse-row';

const PROVIDER = ((import.meta.env.VITE_AD_PROVIDER as string | undefined) ?? '').trim();
/** Inside the phone app the shell shows its own advertising, so the page shows none. */
const inApp = typeof window !== 'undefined' && 'NendoryShell' in window;

export function AdSlot({ place, size, className }: { place: AdPlace; size: AdSize; className?: string }) {
  const t = useT();
  const { me } = useSession();
  const [w, h] = size.split('x').map(Number);
  if (inApp) return null;
  if (PROVIDER) {
    // The provider's script looks for these boxes and fills them. Nothing of ours runs inside.
    return <div data-ad-place={place} data-ad-size={size} data-ad-provider={PROVIDER} className={cx('mx-auto overflow-hidden', className)} style={{ width: w, height: h, maxWidth: '100%' }} />;
  }
  const preview = import.meta.env.DEV || me?.role === 'admin';
  if (!preview) return null;
  return (
    <div data-ad-place={place} className={cx('mx-auto flex flex-col items-center justify-center gap-1 rounded-xl border border-dashed border-line bg-soft/40 text-center text-mute', className)} style={{ width: w, height: h, maxWidth: '100%' }}>
      <span className="text-[12px] uppercase tracking-wider">{t('Ad place', '広告枠', '广告位')}</span>
      <span className="num text-[13px]">{w} × {h}</span>
      <span className="px-2 text-[11px]">{t('Only shown here while developing', '開発中のみ表示', '仅开发时显示')}</span>
    </div>
  );
}
