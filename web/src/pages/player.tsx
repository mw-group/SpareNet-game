// Player site: home, browse, rankings and the game page.

import {
  Bookmark, BookOpen, ChevronLeft, ChevronRight, Clock, Gamepad2, GitFork, Heart, History, Home, Link2, Maximize, Minimize, Play, RotateCcw, Settings, Share2, SlidersHorizontal, Sparkles, Star, Trash2, Trophy, Users, X,
} from 'lucide-react';
import { useEffect, useMemo, useRef, useState, type ReactNode, type CSSProperties } from 'react';
import { useSession } from '../account';
import { AdSlot } from '../ads';
import { CallPanel, InviteButton, useCall } from '../call';
import { usePeople } from '../store/people';
import { api, errorText, useApi, type ApiError } from '../api';
import { CATEGORIES, categoryName, inLang, ratingName, type Category, type Game } from '../data';
import { compact, useLang, useT } from '../i18n';
import { Link, navigate, useLocationKey } from '../router';
import { LiveButton, LiveList, WatchStrip, useShow } from '../live';
import { notePlayed, usePlayHistory } from '../history';
import { HomeShelves } from './discover';
import { ManualDialog } from './manual';
import { tagName } from '../tags';
import { PadGuideDialog } from './pad-guide';
import { BirthFields } from './profile';
import { Comments, RankCard } from './social';
import { Button, Card, Cover, coverUrl, Empty, IconButton, Modal, Pill, Place, Select, Slider, Switch, copyText, cx, toast } from '../ui';

/** The age mark on a cover: "15+". Games for everyone carry none. */
export function RatingMark({ game, className }: { game: Game; className?: string }) {
  const t = useT();
  if (!game.rating || game.rating === 'all') return null;
  return <span data-rating={game.rating} title={t('player.forAgesAndUp', { rating: game.rating })} className={cx('num z-[1] inline-flex h-7 items-center justify-center rounded-lg border border-white/25 bg-black/70 px-1.5 text-[13px] font-bold text-white', className)}>{game.rating}+</span>;
}

export function GameCard({ game, rank }: { game: Game; rank?: number }) {
  const t = useT();
  const card = useRef<HTMLDivElement>(null);
  // With a mouse the card leans toward the pointer and lifts off the page. Touch gets no tilt.
  const lean = (e: React.PointerEvent) => {
    const el = card.current;
    if (!el || e.pointerType !== 'mouse' || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width - 0.5;
    const y = (e.clientY - r.top) / r.height - 0.5;
    el.style.transform = `perspective(900px) rotateX(${(-y * 9).toFixed(2)}deg) rotateY(${(x * 11).toFixed(2)}deg) scale(1.05)`;
    el.style.setProperty('--shine-x', `${((x + 0.5) * 100).toFixed(1)}%`);
    el.style.setProperty('--shine-y', `${((y + 0.5) * 100).toFixed(1)}%`);
  };
  const rest = () => { if (card.current) card.current.style.transform = ''; };
  const share = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    copyText(location.origin + '/g/' + game.id, t('common.linkCopied'));
  };
  return (
    <Link to={'/g/' + game.id} className="group relative block min-w-0 hover:z-10">
      <div ref={card} onPointerMove={lean} onPointerLeave={rest}
        className="relative rounded-3xl border border-line bg-panel p-1.5 transition-[transform,box-shadow,border-color] duration-200 ease-out will-change-transform group-hover:border-pri group-hover:shadow-[0_0_0_2px_var(--pri),0_24px_60px_-12px_color-mix(in_srgb,var(--pri)_55%,transparent)]">
        <div className="relative overflow-hidden rounded-[18px]">
          <Cover id={game.id} colors={game.cover} title="" className="aspect-[5/4] w-full" />
          {/* A soft highlight that follows the pointer. */}
          <div className="pointer-events-none absolute inset-0 opacity-0 transition-opacity duration-200 group-hover:opacity-100"
            style={{ background: 'radial-gradient(45% 45% at var(--shine-x, 50%) var(--shine-y, 50%), rgba(255,255,255,.22), transparent 70%)' }} />
          <RatingMark game={game} className={cx('absolute top-2', rank !== undefined ? 'left-11' : 'left-2')} />
          {rank !== undefined && <span className="num absolute left-2 top-2 inline-flex h-7 min-w-7 items-center justify-center rounded-full bg-black/60 px-2 text-sm font-semibold text-white">{rank}</span>}
          <button type="button" onClick={share} aria-label={t('player.share')} title={t('player.share')}
            className="absolute right-2 top-2 hidden h-9 w-9 items-center justify-center rounded-full bg-black/60 text-white hover:bg-black/80 group-hover:inline-flex"><Share2 size={17} /></button>
          <span className="absolute bottom-2 left-2 inline-flex max-w-[calc(100%-1rem)] items-center gap-1.5 truncate rounded-full bg-black/55 px-2.5 py-1 text-xs text-white/90 backdrop-blur-sm">{categoryName(game.category, t)}</span>
        </div>
        <div className="px-2 pb-2 pt-2.5">
          <div className="truncate font-semibold">{game.title}</div>
          <p className="mt-0.5 line-clamp-2 min-h-[2.6em] text-[13px] leading-[1.3] text-dim">{game.blurb}</p>
          <div className="mt-2 flex items-center justify-between gap-2 text-[13px] text-dim">
            <span className="truncate rounded-full bg-soft px-2 py-0.5">{game.creator}</span>
            <span className="num flex shrink-0 items-center gap-2.5"><span className="flex items-center gap-1"><Users size={13} />{compact(game.plays)}</span><span className="flex items-center gap-1"><Heart size={13} />{compact(game.likes)}</span></span>
          </div>
        </div>
      </div>
    </Link>
  );
}

/**
 * Editors' picks on a big ring seen from outside: the middle card faces the visitor, its neighbours turn
 * away to both sides and fade. The ring is turned by dragging with the mouse or a finger, by a sideways trackpad stroke,
 * the arrow keys, the two arrow buttons or the dots, and always comes to rest with one card in the middle.
 */
function FeaturedRow({ games }: { games: Game[] }) {
  const t = useT();
  const n = games.length;
  const box = useRef<HTMLDivElement>(null);
  const [at, setAt] = useState(0);
  // Where the ring stands, in cards; whole numbers have a card in the middle. Kept outside React so a drag costs no render.
  const s = useRef({ pos: 0, target: 0, raf: 0, drag: null as null | { x: number; pos: number; moved: number; last: number; lastT: number; v: number }, wheel: 0 });
  // Cards are this many degrees apart. A few cards do not fill a ring, so they keep a comfortable distance.
  const step = Math.min(360 / Math.max(n, 1), 26);

  const draw = () => {
    const el = box.current;
    if (!el) return;
    const cards = el.querySelectorAll<HTMLElement>('[data-card]');
    const w = cards[0]?.offsetWidth ?? 0;
    const flat = matchMedia('(prefers-reduced-motion: reduce)').matches;
    // The radius that puts neighbouring cards side by side on the ring with a small gap between them.
    const radius = (w / 2 / Math.tan((step * Math.PI) / 360)) * 1.064;
    let best = 0, bestGap = Infinity;
    cards.forEach((card, i) => {
      // The shorter way round to this card.
      let d = (i - s.current.pos) % n;
      if (d > n / 2) d -= n; else if (d < -n / 2) d += n;
      const angle = d * step, away = Math.abs(angle);
      const shown = away < 88;
      card.style.visibility = shown ? 'visible' : 'hidden';
      if (shown) {
        card.style.transform = flat ? `translateX(${(d * 104).toFixed(1)}%)` : `translateZ(${(-radius).toFixed(1)}px) rotateY(${angle.toFixed(2)}deg) translateZ(${radius.toFixed(1)}px)`;
        card.style.opacity = Math.max(0, 1 - Math.pow(away / 80, 1.6)).toFixed(3);
        card.style.zIndex = String(1000 - Math.round(away * 10));
        card.style.filter = away < 1 ? '' : `brightness(${(1 - Math.min(0.55, away / 110)).toFixed(3)})`;
      }
      if (Math.abs(d) < bestGap) { bestGap = Math.abs(d); best = i; }
    });
    setAt(best);
  };

  const run = () => {
    cancelAnimationFrame(s.current.raf);
    const tick = () => {
      const st = s.current;
      const gap = st.target - st.pos;
      if (Math.abs(gap) < 0.002) { st.pos = st.target; draw(); return; }
      st.pos += gap * 0.16;
      draw();
      st.raf = requestAnimationFrame(tick);
    };
    s.current.raf = requestAnimationFrame(tick);
  };
  const go = (i: number) => { s.current.target = i; run(); };
  const by = (k: number) => go(Math.round(s.current.target) + k);
  /** Turn to card `i` the shorter way round. */
  const to = (i: number) => {
    let d = (i - s.current.target) % n;
    if (d > n / 2) d -= n; else if (d < -n / 2) d += n;
    go(Math.round(s.current.target + d));
  };

  useEffect(() => {
    s.current.pos = s.current.target = 0;
    draw();
    window.addEventListener('resize', draw);
    return () => { window.removeEventListener('resize', draw); cancelAnimationFrame(s.current.raf); window.clearTimeout(s.current.wheel); };
  }, [n]);

  // Sideways trackpad movement turns the ring; the mouse wheel (up and down) is left to the page.
  useEffect(() => {
    const el = box.current;
    if (!el || n < 2) return;
    const wheel = (e: WheelEvent) => {
      if (Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
      e.preventDefault();
      cancelAnimationFrame(s.current.raf);
      s.current.pos += e.deltaX / ((el.querySelector<HTMLElement>('[data-card]')?.offsetWidth ?? 600) * 0.7);
      draw();
      window.clearTimeout(s.current.wheel);
      s.current.wheel = window.setTimeout(() => go(Math.round(s.current.pos)), 90);
    };
    el.addEventListener('wheel', wheel, { passive: false });
    return () => el.removeEventListener('wheel', wheel);
  }, [n]);

  const cardWidth = () => box.current?.querySelector<HTMLElement>('[data-card]')?.offsetWidth ?? 600;
  const down = (e: React.PointerEvent) => {
    if (n < 2 || (e.pointerType === 'mouse' && e.button !== 0)) return;
    cancelAnimationFrame(s.current.raf);
    s.current.drag = { x: e.clientX, pos: s.current.pos, moved: 0, last: e.clientX, lastT: e.timeStamp, v: 0 };
  };
  const move = (e: React.PointerEvent) => {
    const d = s.current.drag;
    if (!d) return;
    const dx = e.clientX - d.x;
    d.moved = Math.max(d.moved, Math.abs(dx));
    // Only a real drag takes the pointer, so a plain click still reaches the card.
    if (d.moved > 6 && !e.currentTarget.hasPointerCapture(e.pointerId)) e.currentTarget.setPointerCapture(e.pointerId);
    const dt = e.timeStamp - d.lastT;
    if (dt > 0) { d.v = 0.7 * d.v + 0.3 * ((e.clientX - d.last) / dt); d.last = e.clientX; d.lastT = e.timeStamp; }
    s.current.pos = d.pos - dx / (cardWidth() * 0.62);
    draw();
  };
  const up = () => {
    const d = s.current.drag;
    if (!d) return;
    s.current.drag = null;
    if (d.moved <= 6) return;
    // A flick carries the ring on, at most two cards.
    const carry = Math.max(-2, Math.min(2, (-d.v * 220) / (cardWidth() * 0.62)));
    go(Math.round(s.current.pos + carry));
    // The click that ends a drag must not open a game.
    justDragged.current = true;
    window.setTimeout(() => { justDragged.current = false; }, 0);
  };
  const justDragged = useRef(false);

  return (
    <section className="relative -mx-4 select-none overflow-hidden lg:-mx-8" aria-label={t('player.editorsPicks')}>
      <div ref={box} tabIndex={0}
        onKeyDown={(e) => { if (e.key === 'ArrowRight') { e.preventDefault(); by(1); } else if (e.key === 'ArrowLeft') { e.preventDefault(); by(-1); } }}
        onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up}
        onDragStart={(e) => e.preventDefault()}
        className={cx('relative mx-auto py-4 outline-none [perspective:1500px] [touch-action:pan-y]', n > 1 && 'cursor-grab active:cursor-grabbing')}>
        {/* An unseen card of the same shape gives the ring its height. */}
        <div aria-hidden className="invisible mx-auto aspect-[16/10] w-[min(80vw,760px)] sm:aspect-[16/8]" />
        {games.map((x, i) => (
          <div key={x.id} data-card className="absolute left-1/2 top-4 -ml-[min(40vw,380px)] w-[min(80vw,760px)] will-change-transform">
            <a href={'/g/' + x.id} draggable={false}
              onClick={(e) => {
                // A card at the side comes to the middle first; the middle card opens the game.
                if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
                e.preventDefault();
                if (justDragged.current) return;
                if (i === at) navigate('/g/' + x.id); else to(i);
              }}
              className={cx('relative block overflow-hidden rounded-3xl border transition-[border-color,box-shadow] duration-200', i === at ? 'border-pri shadow-[0_24px_70px_-18px_color-mix(in_srgb,var(--pri)_60%,transparent)]' : 'border-line')}>
              <Cover id={x.id} colors={x.cover} title="" className="aspect-[16/10] w-full sm:aspect-[16/8]" />
              <div className="absolute inset-0 bg-gradient-to-t from-black/75 via-black/10 to-transparent" />
              <div className="absolute inset-x-0 bottom-0 p-4 sm:p-7">
                <Pill tone="pri"><Star size={12} />{t('player.editorsPick')}</Pill>
                <h2 className="mt-2 truncate text-2xl font-semibold tracking-tight text-white sm:text-4xl">{x.title}</h2>
                <p className="mt-1 line-clamp-2 max-w-xl text-sm text-white/80 sm:text-base">{x.blurb}</p>
                <span className={cx('mt-3 inline-flex h-11 items-center gap-2 rounded-full bg-pri px-5 font-medium text-pri-ink transition-opacity', i === at ? 'opacity-100' : 'opacity-0')}><Play size={17} />{t('player.playNow')}</span>
              </div>
            </a>
          </div>
        ))}
      </div>
      <div className={cx('pointer-events-none absolute inset-y-0 left-3 right-3 z-[1100] hidden items-center justify-between', n > 1 && 'sm:flex')}>
        <IconButton label={t('player.previous')} className="pointer-events-auto bg-black/55 text-white hover:bg-black/75" onClick={() => by(-1)}><ChevronLeft size={22} /></IconButton>
        <IconButton label={t('player.next')} className="pointer-events-auto bg-black/55 text-white hover:bg-black/75" onClick={() => by(1)}><ChevronRight size={22} /></IconButton>
      </div>
      <div className={cx('mt-1 justify-center gap-1.5', n > 1 ? 'flex' : 'hidden')}>
        {games.map((x, i) => (
          <button key={x.id} type="button" aria-label={x.title} onClick={() => to(i)} className={cx('h-1.5 rounded-full transition-all', i === at ? 'w-6 bg-pri' : 'w-1.5 bg-line hover:bg-mute')} />
        ))}
      </div>
    </section>
  );
}

type GameList = { games: Game[] };

/** Shows a list once it has arrived; says so plainly when it is loading, failed or empty. */
function Loaded({ from, empty, children }: { from: { data?: GameList; error?: ApiError; loading: boolean }; empty?: ReactNode; children: (games: Game[]) => ReactNode }) {
  const t = useT();
  if (from.data) return <>{from.data.games.length || !empty ? children(from.data.games) : <Empty>{empty}</Empty>}</>;
  if (from.error) return <Empty>{errorText(from.error, t)}</Empty>;
  return <div className="py-10 text-center text-dim">{t('common.loading')}</div>;
}

/** Where the studio picks up the sentence typed on the home page. */
export const IDEA_KEY = 'mw.idea';

/** Covers of the games here, faint and slowly passing, in the empty space on both sides of the idea box. */
function Backdrop({ games }: { games: Game[] }) {
  // A game without a cover picture yet is left out: an empty card says nothing here.
  const [missing, setMissing] = useState<string[]>([]);
  const miss = (id: string) => setMissing((all) => (all.includes(id) ? all : [...all, id]));
  const shown = games.filter((x) => !missing.includes(x.id));
  if (shown.length < 3) return null;
  const rows = [0, 1, 2].map((r) => shown.filter((_, i) => i % 3 === r)).map((row) => {
    // Long enough to cover a wide screen twice over, so that the band can run on without a gap.
    const long = Array.from({ length: Math.ceil(12 / row.length) }, () => row).flat();
    return [...long, ...long];
  });
  return (
    <div aria-hidden className="idea-back pointer-events-none absolute inset-0 hidden overflow-hidden md:block">
      <div className="absolute -inset-x-16 top-1/2 flex -translate-y-1/2 -rotate-6 flex-col gap-4">
        {rows.map((row, r) => (
          <div key={r} className={cx('idea-band flex w-max', r === 1 && 'idea-band-back')}>
            {row.map((x, i) => <img key={i} src={coverUrl(x.id)} alt="" decoding="async" draggable={false} onError={() => miss(x.id)} className="mr-4 h-36 w-56 shrink-0 rounded-2xl object-cover" />)}
          </div>
        ))}
      </div>
    </div>
  );
}

/**
 * The first thing on the home page: say what game you want. Someone who is not signed in is asked to sign in
 * or register first; what they typed is kept and waits for them in the studio.
 */
function IdeaBox({ games }: { games: Game[] }) {
  const t = useT();
  const { me, signIn } = useSession();
  const [idea, setIdea] = useState('');
  const [waiting, setWaiting] = useState(false);
  const send = (text = idea) => {
    const say = text.trim();
    if (!say) { toast(t('player.typeWhatGameYou')); return; }
    try { sessionStorage.setItem(IDEA_KEY, say); } catch { /* private mode: the studio simply starts empty */ }
    if (me) { navigate('/studio'); return; }
    setWaiting(true);
    signIn();
  };
  // Signed in after being asked: carry on to the studio.
  useEffect(() => { if (waiting && me) { setWaiting(false); navigate('/studio'); } }, [waiting, me]);
  // One idea at a time stands in the empty box as a hint; Tab writes it in.
  const hints = [
    t('player.aLittleFoxCarries'),
    t('player.aCatThatJumps'),
    t('player.aPuzzleWhereYou'),
    t('player.aSpaceShooterWith'),
  ];
  const [at, setAt] = useState(0);
  useEffect(() => {
    if (idea) return;
    const timer = window.setInterval(() => setAt((i) => (i + 1) % hints.length), 6000);
    return () => window.clearInterval(timer);
  }, [idea === '', hints.length]);
  return (
    <section className="relative -mx-4 -mt-5 mb-6 px-4 pt-7 text-center sm:pb-4 sm:pt-12 lg:-mx-8 lg:px-8">
      <Backdrop games={games} />
      <div className="relative mx-auto max-w-3xl">
      <h1 className="text-2xl font-semibold tracking-tight sm:text-4xl">{t('player.whatGameShallWe')}</h1>
      <p className="mt-2 text-dim">{t('player.describeItInOne')}</p>
      <form onSubmit={(e) => { e.preventDefault(); send(); }}
        className="mt-6 rounded-3xl border border-line bg-card p-3 text-left shadow-[0_18px_60px_-24px_color-mix(in_srgb,var(--pri)_55%,transparent)]">
        <textarea value={idea} onChange={(e) => setIdea(e.target.value)} rows={4} maxLength={2000}
          onKeyDown={(e) => {
            if (e.nativeEvent.isComposing) return;
            if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); }
            // Only in the empty box; otherwise Tab moves on as everywhere.
            if (e.key === 'Tab' && !e.shiftKey && !idea) { e.preventDefault(); setIdea(hints[at]); }
          }}
          aria-label={t('player.yourGameIdea')}
          placeholder={hints[at]}
          className="block min-h-[7rem] w-full resize-none bg-transparent px-2 py-1.5 text-[17px] leading-relaxed outline-none placeholder:text-mute" />
        <div className="flex items-center justify-between gap-3 pl-2">
          <span className={cx('hidden items-center gap-1.5 text-[13px] text-mute transition-opacity md:flex', idea && 'opacity-0')}>
            <kbd className="rounded-md border border-line bg-soft px-1.5 py-0.5 font-sans text-xs text-dim">Tab</kbd>{t('player.toUseThisIdea')}
          </span>
          <Button kind="primary" size="lg" type="submit" className="ml-auto"><Sparkles size={18} />{t('player.create')}</Button>
        </div>
      </form>
      {!me && <p className="mt-3 text-[13px] text-mute">{t('player.youWillBeAsked')}</p>}
      </div>
    </section>
  );
}

export function HomePage() {
  const t = useT();
  const all = useApi<GameList>('/games?sort=popular&limit=24');
  const featured = useApi<GameList>('/games?featured=1');
  return (
    <>
      <IdeaBox games={all.data?.games ?? []} />
      {!!featured.data?.games.length && <FeaturedRow games={featured.data.games.slice(0, FEATURED_MAX)} />}

      <HomeShelves />

      <section className="mt-10 overflow-hidden rounded-3xl border border-line bg-card">
        <div className="flex flex-col items-start gap-4 p-6 sm:flex-row sm:items-center sm:justify-between sm:p-8">
          <div>
            <h2 className="text-xl font-semibold">{t('player.makeYourOwnGame')}</h2>
            <p className="mt-1 text-dim">{t('player.theGameYouMake')}</p>
          </div>
          <Button kind="primary" size="lg" onClick={() => navigate('/studio')}>{t('player.openTheStudio')}</Button>
        </div>
      </section>
    </>
  );
}

const GRID = 'mt-5 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 2xl:grid-cols-7';

export function FavoritesPage() {
  const t = useT();
  const { me, signIn } = useSession();
  const list = useApi<GameList>(me ? '/favorites' : null);
  return (
    <>
      <h1 className="flex items-center gap-2 text-2xl font-semibold tracking-tight"><Bookmark size={24} className="text-pri" />{t('common.savedGames')}</h1>
      <div className="mt-5">
        {me === null
          ? <Empty>{t('player.signInToSee')} <button type="button" className="text-pri" onClick={signIn}>{t('common.signIn')}</button></Empty>
          : <Loaded from={list} empty={t('player.nothingSavedYetUse')}>
              {(games) => <div className={GRID.replace('mt-5 ', '')}>{games.map((x) => <GameCard key={x.id} game={x} />)}</div>}
            </Loaded>}
      </div>
    </>
  );
}

/** How long ago, in the words of the reader's language: "3 hours ago", "yesterday". */
function ago(iso: string, lang: string): string {
  const seconds = (new Date(iso).getTime() - Date.now()) / 1000;
  if (Number.isNaN(seconds)) return iso;
  const f = new Intl.RelativeTimeFormat(lang, { numeric: 'auto' });
  const steps: [number, Intl.RelativeTimeFormatUnit][] = [[60, 'second'], [60, 'minute'], [24, 'hour'], [30, 'day'], [12, 'month'], [Infinity, 'year']];
  let v = seconds;
  for (const [size, unit] of steps) { if (Math.abs(v) < size) return f.format(Math.round(v), unit); v /= size; }
  return iso;
}

export function HistoryPage() {
  const t = useT();
  const { signIn } = useSession();
  const list = usePlayHistory();
  const [clearing, setClearing] = useState(false);
  const lang = t('player.en');
  const forget = async (id?: string) => {
    try { await list.forget(id); if (!id) toast(t('player.historyCleared')); } catch (e) { toast(errorText(e, t), true); }
    setClearing(false);
  };
  const games = list.data?.games ?? [];
  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="flex items-center gap-2 text-2xl font-semibold tracking-tight"><History size={24} className="text-pri" />{t('common.playHistory')}</h1>
        {games.length > 0 && <Button size="sm" onClick={() => setClearing(true)} data-history-clear><Trash2 size={15} />{t('player.clearHistory')}</Button>}
      </div>
      <p className="mt-1 text-dim">{t('player.theGamesYouPlayed')}</p>
      {list.local && <p className="mt-1 text-[13px] text-mute" data-history-local>{t('player.keptOnThisDevice')} <button type="button" className="text-pri" onClick={signIn}>{t('common.signIn')}</button></p>}
      <div className="mt-5">
        <Loaded from={list} empty={t('player.nothingPlayedYetGames')}>
              {(rows) => (
                <Card className="divide-y divide-line">
                  {rows.map((g) => (
                    <div key={g.id} data-history={g.id} className="flex items-center gap-3 p-3 sm:gap-4 sm:p-4">
                      <Link to={'/g/' + g.id} className="block w-24 shrink-0 overflow-hidden rounded-lg sm:w-32"><Cover id={g.id} colors={g.cover} title="" className="aspect-[16/10]" /></Link>
                      <div className="min-w-0 flex-1">
                        <Link to={'/g/' + g.id} className="block truncate text-lg font-medium hover:text-pri">{g.title}</Link>
                        <div className="mt-0.5 flex flex-wrap items-center gap-x-4 gap-y-0.5 text-[13px] text-dim">
                          <span className="inline-flex items-center gap-1"><Clock size={14} />{g.lastPlayed ? ago(g.lastPlayed, lang) : ''}</span>
                          <span className="inline-flex items-center gap-1"><Gamepad2 size={14} />{t(g.timesPlayed === 1 ? 'player.playedOnce' : 'player.playedTimes', { n: g.timesPlayed ?? 0 })}</span>
                          {g.best != null && <span className="inline-flex items-center gap-1"><Trophy size={14} />{t('player.best')} <span className="num text-ink">{g.best.toLocaleString()}</span></span>}
                        </div>
                      </div>
                      <Button kind="primary" size="sm" className="shrink-0" onClick={() => navigate('/g/' + g.id)}><Play size={15} /><span className="hidden sm:inline">{t('player.playAgain')}</span></Button>
                      <IconButton label={t('player.removeFromHistory')} onClick={() => forget(g.id)}><X size={18} /></IconButton>
                    </div>
                  ))}
                </Card>
              )}
          </Loaded>
      </div>
      {clearing && (
        <Modal title={t('player.clearHistory')} onClose={() => setClearing(false)} onSubmit={() => forget()}
          footer={<><Button onClick={() => setClearing(false)}>{t('common.cancel')}</Button><Button kind="primary" type="submit" data-history-yes>{t('player.clear')}</Button></>}>
          <p>{t('player.yourWholePlayHistory')}</p>
        </Modal>
      )}
    </>
  );
}

export function RankPage() {
  const t = useT();
  const [by, setBy] = useState<'popular' | 'liked'>('popular');
  const list = useApi<GameList>(`/games?sort=${by}&limit=50`);
  const tabs = [
    { id: 'popular' as const, label: t('common.mostPlayed') },
    { id: 'liked' as const, label: t('common.mostLiked') },
  ];
  return (
    <>
      <h1 className="flex items-center gap-2 text-2xl font-semibold tracking-tight"><Trophy size={24} className="text-pri" />{t('common.rankings')}</h1>
      <div className="mt-4 inline-flex rounded-full border border-line bg-card p-1">
        {tabs.map((x) => (
          <button key={x.id} type="button" onClick={() => setBy(x.id)} className={cx('rounded-full px-4 py-1.5 text-[14px] font-medium', by === x.id ? 'bg-pri text-pri-ink' : 'text-dim hover:text-ink')}>{x.label}</button>
        ))}
      </div>
      <div className="mt-4">
        <Loaded from={list} empty={t('common.noGamesAreListed')}>
          {(games) => (
            <Card className="divide-y divide-line/60">
              {games.map((x, i) => (
                <Link key={x.id} to={'/g/' + x.id} className="flex items-center gap-3 p-3 transition hover:bg-soft sm:gap-4 sm:p-4">
                  <Place n={i + 1} size={44} className="text-lg" />
                  <Cover id={x.id} colors={x.cover} title="" className="h-14 w-20 shrink-0 rounded-xl" />
                  <span className="min-w-0 flex-1">
                    <span className="block truncate font-medium">{x.title}</span>
                    <span className="block truncate text-[13px] text-dim">{categoryName(x.category, t)} · {x.creator}</span>
                  </span>
                  <span className="num flex w-16 items-center justify-end gap-1 text-dim"><Heart size={14} />{compact(x.likes)}</span>
                  <span className="num flex w-16 items-center justify-end gap-1"><Users size={14} className="text-dim" />{compact(x.plays)}</span>
                </Link>
              ))}
            </Card>
          )}
        </Loaded>
      </div>
    </>
  );
}

// ───────── Game page ─────────

type BuildState = 'checking' | 'ready' | 'missing';

// Where built games are served. On this computer the development server serves them under /play;
// online they live on their own domain, given at build time as VITE_PLAY_ORIGIN.
const PLAY = ((import.meta.env.VITE_PLAY_ORIGIN as string | undefined) ?? '/play').replace(/\/+$/, '');

/** Forking a game comes in a late stage of the project; until then its button is not shown. */
const FORK_BUTTON: boolean = false;
/** The most games the home page's carousel turns through, however many are featured. */
const FEATURED_MAX = 10;
/** On a phone ten icon buttons share the player's bar in one row, so each is narrower there (text buttons keep their size). */
const BAR_PHONE = 'max-sm:[&_button[aria-label]]:h-9 max-sm:[&_button[aria-label]]:w-8';
const BAR_SMALL = 'disabled:opacity-40';
const BAR_BUTTON = 'inline-flex h-11 items-center justify-center rounded-full text-dim transition hover:bg-soft hover:text-ink disabled:opacity-40';

function Player({ game, onScore, onGate, onRoom, actions, watch, onWatch, onShow }: {
  game: Game; onScore: () => void; onGate: () => void; onRoom?: (code: string | null) => void; actions?: ReactNode;
  /** The id of somebody's live show: the frame then draws their play and the game itself does not run. */
  watch?: string; onWatch?: (state: 'waiting' | 'on' | 'end') => void; onShow?: (id: string) => void;
}) {
  const t = useT();
  const { me, signIn, reload: reloadMe } = useSession();
  const frame = useRef<HTMLIFrameElement>(null);
  const box = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<BuildState>('checking');
  const [started, setStarted] = useState(false);
  const [round, setRound] = useState(0);
  const src = `${PLAY}/${game.id}/`;
  // A game played over the network learns where its page is (for invite links) and which room the visitor was invited to.
  const page = location.origin + '/g/' + game.id;
  const invited = useMemo(() => (new URLSearchParams(location.search).get('room') ?? '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 8), [game.id]);
  const frameSrc = watch ? `${src}?watch=${watch}` : game.online ? `${src}?from=${encodeURIComponent(page)}${invited ? '&room=' + invited : ''}` : src;
  // The room the game is in, as the game tells it.
  const [room, setRoom] = useState<{ code: string; count: number; max: number } | null>(null);
  useEffect(() => {
    const on = (e: MessageEvent) => {
      if (e.source !== frame.current?.contentWindow || typeof e.data !== 'object' || !e.data || e.data.mw !== 'net_room') return;
      const d = e.data.data;
      setRoom(d && typeof d.code === 'string' ? { code: d.code.slice(0, 8), count: Number(d.count) || 1, max: Number(d.max) || 2 } : null);
    };
    window.addEventListener('message', on);
    return () => window.removeEventListener('message', on);
  }, []);
  useEffect(() => { setRoom(null); }, [round, started, game.id]);
  // The page around the player puts the room into the invitation to a call with friends.
  useEffect(() => { onRoom?.(room?.code ?? null); }, [room?.code]);

  useEffect(() => {
    setStarted(false);
    if (!game.playable) { setState('missing'); return; }
    let alive = true;
    setState('checking');
    fetch(src, { method: 'HEAD' }).then((r) => { if (alive) setState(r.ok ? 'ready' : 'missing'); }).catch(() => { if (alive) setState('missing'); });
    return () => { alive = false; };
  }, [game.id]);

  const start = () => {
    setStarted(true);
    // One play is counted each time someone presses Play. A failure here must never stop the game.
    api(`/games/${game.id}/play`, {}).catch(() => {});
    notePlayed(game.id);
  };

  // The game runs in its own frame and talks to the site only through messages.
  useEffect(() => {
    const on = (e: MessageEvent) => {
      if (e.source !== frame.current?.contentWindow || typeof e.data !== 'object' || !e.data) return;
      // Statistics of play are passed on as they are (engine/cocos/analytics.ts); the game's name is ours, not the
      // one in the message. Nothing is shown and a failure is not the player's matter.
      if (e.data.mw === 'track' && e.data.data && Array.isArray(e.data.data.events)) {
        api('/track', { ...e.data.data, game: game.id }).catch(() => {});
        return;
      }
      // The game cannot see who is signed in. It asks for a ticket at the start of a play and shows it to the
      // platform's gate once (engine/cocos/gate.ts). Nobody signed in, or no ticket to be had: it plays as a guest.
      if (e.data.mw === 'ticket_ask') {
        const to = new URL(src, location.href).origin;
        const answer = (ticket: string | null) => frame.current?.contentWindow?.postMessage({ mw: 'ticket', ticket }, to);
        if (!me) answer(null);
        else api<{ ticket: string }>(`/games/${game.id}/ticket`, {}).then((r) => answer(r.ticket), () => answer(null));
        return;
      }
      // The game asks whether advertising is off for this player (a subscriber). See engine/cocos/ads.ts.
      // That question is also the sign that the game has (re)started: a show that is on is handed to it again.
      // A game that is not listed yet is somebody's work being tried out (the studio's preview): no advertising there either.
      if (e.data.mw === 'ads_ask') { frame.current?.contentWindow?.postMessage({ mw: 'ads_off', on: !!me?.plus || game.status !== 'listed' }, '*'); showRef.current.again(); return; }
      // Showing live: the game says how many watch; a frame that watches says whether the picture is there.
      if (e.data.mw === 'live_state') { showRef.current.heard(Number(e.data.watching) || 0); return; }
      if (e.data.mw === 'live_watch') { if (e.data.state === 'waiting' || e.data.state === 'on' || e.data.state === 'end') onWatch?.(e.data.state); return; }
      // Messages look like { mw: 'rank_submit', data: { score, board } }. See engine/cocos/platform.ts.
      if (e.data.mw !== 'rank_submit') return;
      const score = Number(e.data.data?.score);
      if (!Number.isFinite(score)) return;
      if (!me) { toast(t('player.scoreSignInTo', { score })); return; }
      const board = typeof e.data.data?.board === 'string' ? e.data.data.board : undefined;
      api<{ best: number }>(`/games/${game.id}/score`, { score, board }).then(
        (r) => { toast(r.best > score ? t('player.scoreYourBestIs', { score, best: r.best }) : t('player.scoreIsOnThe', { score })); onScore(); },
        (err) => toast(errorText(err, t), true),
      );
    };
    window.addEventListener('message', on);
    return () => window.removeEventListener('message', on);
  }, [t, me, game.id, game.status]);

  const portrait = game.orientation === 'portrait';
  const playing = (started || (!!watch && !game.gate)) && state === 'ready';

  // Arranging the on-screen controls happens inside the game itself: this page only switches the mode.
  const [arranging, setArranging] = useState(false);
  const tell = (message: object) => frame.current?.contentWindow?.postMessage(message, '*');
  // The player's own live show of this game: off until they switch it on.
  const show = useShow(game.id, tell, playing && !watch);
  const showRef = useRef(show);
  showRef.current = show;
  useEffect(() => { onShow?.(show.id); }, [show.id]);
  const arrange = (on: boolean) => {
    if (on && !playing) { toast(t('player.startTheGameFirst')); return; }
    tell({ mw: 'controls_edit', on });
    setArranging(on);
  };
  useEffect(() => { setArranging(false); }, [round, started, game.id]);
  // Full screen is the player's choice. It shows the game and nothing else: no bar, no buttons.
  // Esc, the phone's back button, or a touch on the top edge of the screen brings a small strip with the way out.
  const [full, setFull] = useState(false);
  const [strip, setStrip] = useState(false);
  const [settings, setSettings] = useState(false);
  const stripTimer = useRef(0);
  const showStrip = (ms = 3000) => { setStrip(true); window.clearTimeout(stripTimer.current); stripTimer.current = window.setTimeout(() => setStrip(false), ms); };
  const enterFull = () => {
    setFull(true);
    showStrip(2500);
    // The game's own part of the page goes full screen, not the page: nothing but the game is on the screen, and the
    // browser's Esc leaves it whatever has the keyboard. Phones that cannot (iPhone) still get the whole window.
    const el = box.current as (HTMLDivElement & { webkitRequestFullscreen?: () => Promise<void> | void }) | null;
    try { void Promise.resolve((el?.requestFullscreen ?? el?.webkitRequestFullscreen)?.call(el)).catch(() => {}); } catch { /* the window is filled all the same */ }
  };
  const leaveFull = () => {
    setFull(false);
    const doc = document as Document & { webkitFullscreenElement?: Element | null; webkitExitFullscreen?: () => void };
    if (document.fullscreenElement) document.exitFullscreen?.().catch(() => {});
    else if (doc.webkitFullscreenElement) doc.webkitExitFullscreen?.();
  };
  useEffect(() => {
    if (!full) return;
    const before = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    const key = (e: KeyboardEvent) => { if (e.key === 'Escape' && !settings) leaveFull(); };
    // Leaving the browser's full screen with its own key or gesture leaves ours too.
    const change = () => { if (!document.fullscreenElement && !(document as { webkitFullscreenElement?: Element | null }).webkitFullscreenElement) setFull(false); };
    window.addEventListener('keydown', key);
    document.addEventListener('fullscreenchange', change);
    document.addEventListener('webkitfullscreenchange', change);
    return () => { document.body.style.overflow = before; window.removeEventListener('keydown', key); document.removeEventListener('fullscreenchange', change); document.removeEventListener('webkitfullscreenchange', change); window.clearTimeout(stripTimer.current); };
  }, [full, settings]);
  // Inside the phone app the shell around the site turns the screen and hides the system bars (see app/lib/bridge.dart).
  // The phone's back button comes here as an event, so leaving full screen stays this page's own doing.
  useEffect(() => {
    const shell = (window as { NendoryShell?: { postMessage(text: string): void } }).NendoryShell;
    if (!shell) return;
    shell.postMessage(JSON.stringify({ type: 'screen', full, orientation: game.orientation }));
    const back = () => leaveFull();
    window.addEventListener('nendory-back', back);
    return () => {
      window.removeEventListener('nendory-back', back);
      if (full) shell.postMessage(JSON.stringify({ type: 'screen', full: false }));
    };
  }, [full, game.orientation]);

  // The game stands still while its settings are open.
  const openSettings = () => {
    if (!playing) { toast(t('player.startTheGameFirst2')); return; }
    tell({ mw: 'pause', on: true });
    setSettings(true);
  };
  const closeSettings = () => { setSettings(false); tell({ mw: 'pause', on: false }); frame.current?.focus(); };
  useEffect(() => { setSettings(false); }, [round, started, game.id]);

  const sideAds = portrait && !full && !me?.plus && game.status === 'listed';
  // The frame has the game's own shape, so the game fills it and nothing is left beside it.
  const [gw, gh] = game.screen?.[0] > 0 && game.screen?.[1] > 0 ? game.screen : portrait ? [540, 960] : [960, 540];
  const home = <IconButton label={t('player.backToHome')} onClick={() => { leaveFull(); navigate('/'); }}><Home size={19} /></IconButton>;
  // The game stands still while its manual is open, too.
  const [manual, setManual] = useState(false);
  const openManual = () => { if (playing) tell({ mw: 'pause', on: true }); setManual(true); };
  const closeManual = () => { setManual(false); if (playing) { tell({ mw: 'pause', on: false }); frame.current?.focus(); } };
  const book = <IconButton label={t('common.manual')} onClick={openManual}><BookOpen size={19} /></IconButton>;
  const gear = <IconButton label={t('player.settings')} onClick={openSettings}><Settings size={19} /></IconButton>;
  // The guide to connecting a gamepad pauses the game like the manual does.
  const [padGuide, setPadGuide] = useState(false);
  const openPadGuide = () => { if (playing) tell({ mw: 'pause', on: true }); setPadGuide(true); };
  const closePadGuide = () => { setPadGuide(false); if (playing) { tell({ mw: 'pause', on: false }); frame.current?.focus(); } };
  const padButton = <IconButton label={t('pad.title')} onClick={openPadGuide} data-pad-button><Gamepad2 size={19} /></IconButton>;

  // In full screen the game stays clear of the camera cut-out and the rounded corners.
  return (
    <div ref={box} className={full ? 'safe-all fixed inset-0 z-50 flex flex-col bg-black' : 'overflow-hidden rounded-3xl border border-line bg-black'}>
      <div data-game-stage className={cx('relative mx-auto flex w-full items-stretch justify-center overflow-hidden [container-type:size]', full ? 'min-h-0 flex-1' : portrait ? '[aspect-ratio:var(--game-shape)] max-h-[74vh] lg:[aspect-ratio:auto] lg:h-[74vh]' : 'aspect-video max-h-[74vh]')}
        style={{ '--game-shape': `${gw} / ${gh}` } as CSSProperties}>
      {/* Where the screen is wider or taller than the game, its own cover lies there, blurred and dark, in place of plain black. */}
      <div aria-hidden className="pointer-events-none absolute inset-0" data-game-backdrop>
        <div className="absolute -inset-[12%] opacity-70 blur-3xl saturate-150"><Cover id={game.id} colors={game.cover} title="" className="h-full w-full" /></div>
        <div className="absolute inset-0 bg-black/45" />
      </div>
      {/* An upright game leaves room on both sides of a wide screen; that room is for advertising, never the game itself. */}
      {sideAds && <div className="relative hidden min-w-0 flex-1 items-center justify-center overflow-hidden p-3 lg:flex"><AdSlot place="game-left" size="160x600" className="max-h-full" /></div>}
      {/* The game stands in the middle in its own shape, as large as the room allows, with a soft shadow around it. */}
      <div data-game-frame className="relative shrink-0 self-center bg-black shadow-[0_0_48px_rgba(0,0,0,.55)] ring-1 ring-white/10"
        style={{ width: `min(100cqw, 100cqh * ${gw} / ${gh})`, height: `min(100cqh, 100cqw * ${gh} / ${gw})` }}>
        {playing
          ? <iframe key={round} ref={frame} data-game-frame src={frameSrc} title={game.title} allow="fullscreen; gamepad; autoplay" sandbox="allow-scripts allow-same-origin allow-pointer-lock" className="absolute inset-0 h-full w-full border-0" />
          : (
            <>
              <div className="absolute inset-0"><Cover id={game.id} colors={game.cover} title="" className="h-full w-full" /></div>
              <div className="absolute inset-0 flex flex-col items-center justify-center gap-4 bg-black/45 p-6 text-center">
                <div className="text-2xl font-semibold text-white sm:text-3xl">{game.title}</div>
                {state === 'ready' && !game.gate && game.online && invited && <div className="max-w-md rounded-2xl bg-black/70 px-4 py-2 text-sm text-white" data-invited={invited}>{t('player.invitedToRoom', { code: invited })}</div>}
                {state === 'ready' && !game.gate && <Button kind="primary" size="lg" onClick={start}><Play size={18} />{t('player.play')}</Button>}
                {/* A game with an age rating opens only for an account whose year of birth is old enough. */}
                {state === 'ready' && game.gate && (
                  <div className="max-w-md rounded-2xl bg-black/70 px-5 py-4 text-white" data-gate={game.gate}>
                    <div className="mb-2 flex items-center justify-center gap-2"><span className="num rounded-lg border border-white/30 px-1.5 py-0.5 text-sm font-bold">{game.rating}+</span><span className="font-semibold">{t('player.forAgesAndUp', { rating: game.rating })}</span></div>
                    {game.gate === 'sign_in' && <><p className="mb-3 text-sm text-white/85">{t('player.thisGameMayShow')}</p><Button kind="primary" onClick={signIn}>{t('player.signInOrRegister')}</Button></>}
                    {game.gate === 'age_missing' && <><p className="mb-3 text-sm text-white/85">{t('player.pleaseTellUsThe')}</p><div className="flex justify-center text-ink"><BirthFields onDone={async () => { await reloadMe(); onGate(); }} /></div></>}
                    {game.gate === 'too_young' && <p className="text-sm text-white/85">{t('player.thisGameIsFor')}</p>}
                  </div>
                )}
                {state === 'checking' && <div className="text-white/70">{t('common.loading')}</div>}
                {state === 'missing' && (
                  <div className="max-w-sm rounded-2xl bg-black/60 px-4 py-3 text-sm text-white/85">
                    {game.playable
                      ? t('player.thisGameHasNot')
                      : t('player.thisGameIsStill')}
                  </div>
                )}
              </div>
            </>
          )}
        {full && (
          <>
            {/* A thin unseen edge above the game: touching it or moving the mouse onto it shows the strip. */}
            <div className="absolute inset-x-0 top-0 z-10 h-3" onPointerEnter={() => showStrip()} onPointerDown={() => showStrip()} />
            <div className={cx('absolute left-1/2 top-2 z-20 flex -translate-x-1/2 items-center gap-1 rounded-full border border-white/15 bg-black/75 p-1 text-white backdrop-blur transition-opacity duration-200', strip || arranging ? 'opacity-100' : 'pointer-events-none opacity-0')}
              onPointerEnter={() => showStrip()}>
              {home}
              <IconButton label={t('player.restart')} disabled={!started} onClick={() => setRound(round + 1)}><RotateCcw size={19} /></IconButton>
              {gear}
              {book}
              {arranging && <Button size="sm" kind="primary" onClick={() => arrange(false)}>{t('common.done')}</Button>}
              <IconButton label={t('player.exitFullScreen')} onClick={leaveFull}><Minimize size={19} /></IconButton>
            </div>
          </>
        )}
      </div>
      {sideAds && <div className="relative hidden min-w-0 flex-1 items-center justify-center overflow-hidden p-3 lg:flex"><AdSlot place="game-right" size="160x600" className="max-h-full" /></div>}
      </div>
      {!full && (
        <div className={cx('flex items-center justify-between gap-2 border-t border-white/10 bg-panel px-2 py-1', BAR_PHONE)} data-game-bar>
          <div className="flex items-center">
            {home}
            <IconButton label={t('player.restart')} disabled={!started} onClick={() => setRound(round + 1)}><RotateCcw size={19} /></IconButton>
            {gear}
            {padButton}
            {book}
          </div>
          {arranging ? (
            <span className="flex min-w-0 items-center gap-2">
              <span className="truncate text-[13px] text-ink">{t('player.dragEachButtonTo')}</span>
              <Button size="sm" onClick={() => tell({ mw: 'controls_reset' })}>{t('player.reset')}</Button>
              <Button size="sm" kind="primary" onClick={() => arrange(false)}>{t('common.done')}</Button>
            </span>
          ) : room ? (
            <span className="flex min-w-0 items-center gap-2" data-room={room.code}>
              <span className="num truncate text-[13px] text-ink">{t('player.room', { code: room.code })} · {t('player.inRoom', { count: room.count, max: room.max })}</span>
              <Button size="sm" kind="primary" onClick={() => copyText(`${page}?room=${room.code}`, t('common.linkCopied'))}><Link2 size={15} />{t('player.copyInviteLink')}</Button>
              <Button size="sm" onClick={() => copyText(room.code, t('player.roomCodeCopied'))}>{t('player.copyRoomCode')}</Button>
            </span>
          ) : <span className="hidden truncate text-[13px] text-ink sm:inline" data-game-name>{game.title}</span>}
          <span className="flex shrink-0 items-center">
            {/* What a player does with the game itself (like, save, share, fork). On a phone a room's invite needs the width. */}
            {actions && !arranging && <span className={cx('items-center', room ? 'hidden sm:flex' : 'flex')} data-game-actions>{actions}</span>}
            {!arranging && !watch && <LiveButton show={show} />}
            <IconButton label={t('player.fullScreen')} onClick={enterFull}><Maximize size={19} /></IconButton>
          </span>
        </div>
      )}
      {manual && <ManualDialog id={game.id} own={game.manual} onClose={closeManual} />}
      {padGuide && <PadGuideDialog onClose={closePadGuide} />}
      {settings && <GameSettings frame={frame} tell={tell} onClose={closeSettings} onArrange={() => { closeSettings(); arrange(true); if (full) showStrip(600000); }} />}
    </div>
  );
}

interface ActionInfo { name: string; label: string; kind: 'button' | 'stick'; keys: string[] | string; pad: number; changed: boolean }
const PAD_NAMES = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'Back', 'Start', 'L3', 'R3', '↑', '↓', '←', '→', 'Home'];
/** A key as people know it: "KeyZ" is Z, "ArrowLeft" is ←. */
function keyName(code: string): string {
  if (/^Key[A-Z]$/.test(code)) return code.slice(3);
  if (/^Digit\d$/.test(code)) return code.slice(5);
  return ({ ArrowLeft: '←', ArrowRight: '→', ArrowUp: '↑', ArrowDown: '↓', Space: 'Space', Enter: 'Enter', ShiftLeft: 'Shift', ShiftRight: 'Shift', ControlLeft: 'Ctrl', ControlRight: 'Ctrl', Escape: 'Esc', Mouse0: 'Mouse L', Mouse1: 'Mouse M', Mouse2: 'Mouse R', WheelUp: 'Wheel ↑', WheelDown: 'Wheel ↓' } as Record<string, string>)[code] ?? code;
}

/** The game's own settings: how loud it is, whether the device may shake, its table of keys and gamepad buttons, and the touch buttons. The game itself keeps them. */
function GameSettings({ frame, tell, onClose, onArrange }: { frame: React.RefObject<HTMLIFrameElement | null>; tell: (m: object) => void; onClose: () => void; onArrange: () => void }) {
  const t = useT();
  const [info, setInfo] = useState<{ actions: ActionInfo[]; volume?: number; music?: number; sound?: number; vibrate?: boolean; canVibrate?: boolean; pad: string | null } | null>(null);
  // Loudness and vibration as the player sees them. Taken from the game once, then led by the sliders, so that
  // the game's answers to a drag never pull the slider back.
  const [sound, setSound] = useState<{ music: number; sound: number; vibrate: boolean } | null>(null);
  // A game built before music and sound effects were set apart knows one volume only.
  const old = !!info && typeof info.music !== 'number';
  const change = (part: { music?: number; sound?: number; vibrate?: boolean }) => {
    setSound((s) => s && { ...s, ...part });
    if (!old) tell({ mw: 'sound_set', ...part });
    else if (typeof (part.music ?? part.sound) === 'number') tell({ mw: 'volume_set', value: part.music ?? part.sound });
  };
  // Which action waits for a key or a gamepad button.
  const [wait, setWait] = useState<{ action: string; what: 'key' | 'pad' } | null>(null);
  const waiting = useRef(wait);
  waiting.current = wait;

  useEffect(() => {
    const on = (e: MessageEvent) => {
      if (e.source !== frame.current?.contentWindow || typeof e.data !== 'object' || !e.data) return;
      if (e.data.mw === 'settings') {
        const d = e.data.data ?? {};
        setInfo(d);
        setSound((s) => s ?? { music: Number(d.music ?? d.volume ?? 1), sound: Number(d.sound ?? d.volume ?? 1), vibrate: d.vibrate !== false });
      }
      else if (e.data.mw === 'pad_pressed' && waiting.current?.what === 'pad') {
        tell({ mw: 'pad_set', action: waiting.current.action, button: Number(e.data.data?.button) });
        setWait(null);
      }
    };
    window.addEventListener('message', on);
    tell({ mw: 'settings_get' });
    return () => { window.removeEventListener('message', on); tell({ mw: 'pad_listen', on: false }); };
  }, []);
  useEffect(() => {
    tell({ mw: 'pad_listen', on: wait?.what === 'pad' });
    if (wait?.what !== 'key') return;
    const key = (e: KeyboardEvent) => {
      e.preventDefault(); e.stopPropagation();
      if (e.code !== 'Escape') tell({ mw: 'keys_set', action: wait.action, keys: [e.code] });
      setWait(null);
    };
    window.addEventListener('keydown', key, true);
    return () => window.removeEventListener('keydown', key, true);
  }, [wait]);

  const chip = 'num inline-flex h-8 min-w-8 items-center justify-center rounded-lg border border-line bg-soft px-2 text-[13px]';
  return (
    <Modal title={t('player.gameSettings')} onClose={onClose} wide
      footer={<><Button onClick={() => tell({ mw: 'keys_reset' })}>{t('player.backToTheGame')}</Button><Button kind="primary" onClick={onClose}>{t('common.done')}</Button></>}>
      {!info ? <div className="py-8 text-center text-dim">{t('common.loading')}</div> : (
        <div className="space-y-6">
          {sound && (
            <section data-sound>
              <h3 className="mb-2 font-semibold">{t('player.sound')}</h3>
              <div className="space-y-1 rounded-2xl border border-line px-3 py-2">
                <Slider label={t('player.music')} value={sound.music} onChange={(v) => change({ music: v })} />
                <Slider label={t('player.soundEffects')} value={sound.sound} onChange={(v) => change({ sound: v })} />
                <div className="flex min-h-8 flex-wrap items-center gap-x-3 gap-y-1">
                  <span className="w-24 shrink-0 truncate font-medium">{t('player.vibration')}</span>
                  <Switch on={sound.vibrate && !!info.canVibrate} disabled={!info.canVibrate} onChange={(on) => change({ vibrate: on })} label={info.canVibrate ? '' : t('player.vibrationNotHere')} />
                </div>
              </div>
            </section>
          )}
          <section>
            <h3 className="mb-1 font-semibold">{t('player.keysAndGamepad')}</h3>
            <p className="mb-2 text-[13px] text-dim">{info.pad
              ? t('player.gamepadFound', { pad: info.pad })
              : t('player.noGamepadFoundConnect')}</p>
            {info.actions.length ? (
              <div className="divide-y divide-line rounded-2xl border border-line">
                {info.actions.map((a) => (
                  <div key={a.name} className="flex flex-wrap items-center gap-x-3 gap-y-2 px-3 py-2.5">
                    <span className="min-w-24 flex-1 truncate font-medium">{a.label}</span>
                    {a.kind === 'stick' ? (
                      <span className="flex flex-wrap items-center gap-1.5 text-[13px] text-dim">
                        {(a.keys === 'arrows' || a.keys === 'both') && <span className={chip}>← ↑ ↓ →</span>}
                        {(a.keys === 'wasd' || a.keys === 'both') && <span className={chip}>W A S D</span>}
                        <span className={chip}>{a.pad === 0 ? t('player.leftStick') : a.pad === 1 ? t('player.rightStick') : '—'}</span>
                      </span>
                    ) : (
                      <span className="flex flex-wrap items-center gap-1.5">
                        <button type="button" onClick={() => setWait(wait?.action === a.name && wait.what === 'key' ? null : { action: a.name, what: 'key' })}
                          className={cx(chip, 'hover:border-pri', wait?.action === a.name && wait.what === 'key' && 'border-pri text-pri')}>
                          {wait?.action === a.name && wait.what === 'key' ? t('player.pressAKey') : (a.keys as string[]).length ? (a.keys as string[]).map(keyName).join(' / ') : '—'}
                        </button>
                        <button type="button" onClick={() => setWait(wait?.action === a.name && wait.what === 'pad' ? null : { action: a.name, what: 'pad' })}
                          className={cx(chip, 'hover:border-pri', wait?.action === a.name && wait.what === 'pad' && 'border-pri text-pri')}>
                          <Gamepad2 size={14} className="mr-1.5" />
                          {wait?.action === a.name && wait.what === 'pad' ? t('player.pressAButton') : a.pad >= 0 ? PAD_NAMES[a.pad] ?? String(a.pad) : '—'}
                        </button>
                      </span>
                    )}
                  </div>
                ))}
              </div>
            ) : <div className="rounded-2xl border border-line px-3 py-4 text-[14px] text-dim">{t('player.thisGameIsPlayed')}</div>}
            <p className="mt-2 text-[13px] text-mute">{t('player.tapAKeyOr')}</p>
          </section>
          <section>
            <h3 className="mb-2 font-semibold">{t('player.touchButtons')}</h3>
            <div className="flex flex-wrap gap-2">
              <Button onClick={onArrange}><SlidersHorizontal size={16} />{t('player.arrangeOnScreen')}</Button>
              <Button onClick={() => { tell({ mw: 'controls_reset' }); toast(t('player.touchButtonsAreBack')); }}>{t('player.resetPositions')}</Button>
            </div>
          </section>
        </div>
      )}
    </Modal>
  );
}

export function GamePage({ id }: { id: string }) {
  const t = useT();
  const { lang } = useLang();
  const { me, signIn } = useSession();
  const page = useApi<{ game: Game }>('/games/' + encodeURIComponent(id));
  // Counts the scores the game sent, so that the leaderboard reads again.
  const [scored, setScored] = useState(0);
  const others = useApi<GameList>('/games?sort=popular&limit=24');
  // What the buttons show changes at once; the answer from the server then confirms or corrects it.
  const [mine, setMine] = useState<{ liked: boolean; favorite: boolean; likes: number } | null>(null);
  // A call with friends beside the game, and the room the game itself is in, for the invitation link.
  const call = useCall(id);
  // Watching somebody play this game live (?watch=<id>), and the visitor's own show of it.
  const watch = /[?&]watch=([0-9a-f]{20})(?:&|$)/.exec(useLocationKey())?.[1] ?? '';
  const [watchState, setWatchState] = useState<'waiting' | 'on' | 'end'>('waiting');
  const [myShow, setMyShow] = useState('');
  useEffect(() => { setWatchState('waiting'); }, [watch]);
  const [gameRoom, setGameRoom] = useState<string | null>(null);
  // Told to the server with each pulse, so that friends see what is played.
  useEffect(() => { usePeople.setState({ playing: id }); return () => usePeople.setState({ playing: '' }); }, [id]);
  useEffect(() => { if (page.data) setMine({ liked: !!page.data.game.liked, favorite: !!page.data.game.favorite, likes: page.data.game.likes }); }, [page.data]);

  if (!page.data) return page.error ? <Empty>{page.error.status === 404 ? t('player.thisGameWasNot') : errorText(page.error, t)}</Empty> : <div className="py-16 text-center text-dim">{t('common.loading')}</div>;
  const game = page.data.game;
  // The call stands beside the game it began on; a call that began on another game stays in the corner of the page.
  const beside = call.status === 'off' ? !!call.invited : call.game === id;
  const state = mine ?? { liked: false, favorite: false, likes: game.likes };
  const listed = game.status === 'listed';

  const toggle = async (what: 'like' | 'favorite') => {
    if (!me) { signIn(); return; }
    const on = what === 'like' ? !state.liked : !state.favorite;
    setMine(what === 'like' ? { ...state, liked: on, likes: state.likes + (on ? 1 : -1) } : { ...state, favorite: on });
    try {
      const r = await api<{ likes: number }>(`/games/${game.id}/${what}`, on ? {} : undefined, on ? 'POST' : 'DELETE');
      setMine((m) => (m ? { ...m, likes: r.likes } : m));
      if (what === 'favorite') toast(on ? t('player.saved') : t('player.removedFromSavedGames'));
    } catch (e) { setMine(state); toast(errorText(e, t), true); }
  };

  const rest = (others.data?.games ?? []).filter((x) => x.id !== game.id);
  const more = rest.filter((x) => x.category === game.category).concat(rest.filter((x) => x.category !== game.category)).slice(0, 4);
  // The four things a player does with a game sit in the player's own bar, beside the full-screen button.
  const actions = (
    <>
      <button type="button" disabled={!listed} aria-pressed={state.liked} aria-label={t('player.like')} title={t('player.like')} onClick={() => toggle('like')} data-action="like"
        className={cx(BAR_BUTTON, 'gap-1 sm:px-3', state.liked && 'text-pri hover:text-pri')}>
        <Heart size={19} fill={state.liked ? 'currentColor' : 'none'} /><span className="num hidden text-[13px] sm:inline" data-like-count>{compact(state.likes)}</span>
      </button>
      <IconButton label={state.favorite ? t('player.saved2') : t('player.save')} disabled={!listed} aria-pressed={state.favorite} onClick={() => toggle('favorite')} data-action="save"
        className={cx(BAR_SMALL, state.favorite && 'text-pri hover:text-pri')}><Bookmark size={19} fill={state.favorite ? 'currentColor' : 'none'} /></IconButton>
      <IconButton label={t('player.share2')} onClick={() => copyText(location.origin + '/g/' + game.id, t('common.linkCopied'))} data-action="share" className={BAR_SMALL}><Share2 size={19} /></IconButton>
      {listed && <InviteButton call={call} gameId={game.id} gameRoom={gameRoom} className={BAR_SMALL} />}
      {FORK_BUTTON && <IconButton label="Fork" onClick={() => toast(t('player.forkingOpensInA'))} data-action="fork" className={BAR_SMALL}><GitFork size={19} /></IconButton>}
    </>
  );
  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_320px]">
      <div className="min-w-0">
        {!listed && <div className="mb-3 rounded-2xl border border-warn/40 bg-warn/10 px-4 py-3 text-[14px] text-warn">{t('player.onlyYouAndThe')}</div>}
        {watch && <WatchStrip gameId={game.id} show={watch} state={watchState} />}
        <Player game={game} onScore={() => setScored((n) => n + 1)} onGate={page.reload} onRoom={setGameRoom} actions={actions} watch={watch} onWatch={setWatchState} onShow={setMyShow} />
        {listed && <div className="mt-3 hidden sm:block"><AdSlot place="game-below" size="728x90" /></div>}
        {listed && <div className="mt-3 sm:hidden"><AdSlot place="game-below" size="320x50" /></div>}
        <div className="mt-4 flex flex-wrap items-start justify-between gap-3">
          <div className="min-w-0">
            <h1 className="text-2xl font-semibold tracking-tight">{game.title}</h1>
            <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-[14px] text-dim">
              <span>{t('player.by')} <span className="text-ink">{game.creator}</span></span>
              <Link to={'/browse?c=' + game.category}><Pill>{categoryName(game.category, t)}</Pill></Link>
              <Pill tone={game.rating === 'all' ? 'neutral' : 'warn'}>{ratingName(game.rating, t)}</Pill>
              <span className="num flex items-center gap-1"><Users size={14} />{compact(game.plays)}</span>
              <span className="num flex items-center gap-1"><Clock size={14} />{t('common.min', { minutes: game.minutes })}</span>
              {game.players >= 2 && <Pill>{t('player.upToPlayers', { n: game.players })}</Pill>}
              {game.online && <Pill tone="ok">{t('player.online')}</Pill>}
            </div>
          </div>
        </div>
        <p className="mt-4 text-dim">{game.blurb}</p>
        {/* The description its creator confirmed, in the reader's language where it exists. */}
        {inLang(game.about, lang) && <div className="mt-3 max-w-3xl space-y-2 whitespace-pre-line text-[15px] leading-relaxed text-ink/90" data-game-about>{inLang(game.about, lang)}</div>}
        {!!game.tags?.length && (
          <div className="mt-3 flex flex-wrap gap-1.5" data-game-tags>
            {game.tags.map((tag) => <Link key={tag} to={'/browse?t=' + tag} className="rounded-full border border-line px-2.5 py-1 text-[13px] text-dim transition hover:border-pri hover:text-ink">{tagName(tag, t)}</Link>)}
          </div>
        )}
        <Comments gameId={game.id} open={listed} />
      </div>
      <aside className="min-w-0 space-y-6">
        {/* In a call, or invited to one, this side belongs to the friends: their pictures stand where the board and other games were. */}
        <LiveList gameId={game.id} mine={myShow} watching={watch} />
        {beside && <CallPanel call={call} gameId={game.id} gameRoom={gameRoom} />}
        {!beside && listed && <AdSlot place="game-aside" size="300x250" />}
        {!beside && <RankCard gameId={game.id} turn={scored} />}
        {!beside && !!more.length && (
          <div>
            <h2 className="mb-3 font-semibold">{t('player.moreGames')}</h2>
            <div className="grid grid-cols-2 gap-3">{more.map((x) => <GameCard key={x.id} game={x} />)}</div>
          </div>
        )}
      </aside>
    </div>
  );
}
