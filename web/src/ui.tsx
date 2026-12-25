// Shared interface parts: buttons, pills, cards, the searchable select, the modal,
// the pager and toasts. No browser-native select, confirm or alert is used anywhere.

import { Check, ChevronDown, ChevronLeft, ChevronRight, Search, X } from 'lucide-react';
import { useEffect, useMemo, useRef, useState, useSyncExternalStore, type FormEvent, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import { useT } from './i18n';
import { useSettings } from './store/settings';
import { useToasts } from './store/toasts';

export function cx(...parts: (string | false | null | undefined)[]): string {
  return parts.filter(Boolean).join(' ');
}

// ───────── Buttons ─────────

type ButtonKind = 'primary' | 'soft' | 'ghost' | 'danger';
const BUTTON: Record<ButtonKind, string> = {
  primary: 'bg-pri text-pri-ink hover:brightness-110',
  soft: 'bg-soft text-ink hover:bg-line',
  ghost: 'text-dim hover:text-ink hover:bg-soft',
  danger: 'bg-err/15 text-err hover:bg-err/25',
};

export function Button({ kind = 'soft', size = 'md', className, children, ...rest }: {
  kind?: ButtonKind; size?: 'sm' | 'md' | 'lg'; className?: string; children: ReactNode;
} & React.ButtonHTMLAttributes<HTMLButtonElement>) {
  const pad = size === 'sm' ? 'h-8 px-3 text-[13px]' : size === 'lg' ? 'h-12 px-6 text-base' : 'h-10 px-4';
  return (
    <button type="button" {...rest}
      className={cx('inline-flex items-center justify-center gap-2 rounded-full font-medium whitespace-nowrap transition disabled:opacity-50 disabled:cursor-not-allowed', pad, BUTTON[kind], className)}>
      {children}
    </button>
  );
}

/** A 44 px round button that holds one icon. */
export function IconButton({ label, className, children, ...rest }: {
  label: string; className?: string; children: ReactNode;
} & React.ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button type="button" aria-label={label} title={label} {...rest}
      className={cx('inline-flex h-11 w-11 items-center justify-center rounded-full text-dim transition hover:bg-soft hover:text-ink', className)}>
      {children}
    </button>
  );
}

// ───────── Small pieces ─────────

type Tone = 'neutral' | 'pri' | 'ok' | 'warn' | 'err';
const TONE: Record<Tone, string> = {
  neutral: 'bg-soft text-dim',
  pri: 'bg-pri-s text-pri',
  ok: 'bg-ok/15 text-ok',
  warn: 'bg-warn/15 text-warn',
  err: 'bg-err/15 text-err',
};

export function Pill({ tone = 'neutral', children }: { tone?: Tone; children: ReactNode }) {
  return <span className={cx('inline-flex h-6 items-center gap-1 rounded-full px-2.5 text-xs font-medium whitespace-nowrap', TONE[tone])}>{children}</span>;
}

/** The mark of a subscriber, beside a name. */
export function PlusMark() {
  return <span className="inline-flex h-5 shrink-0 items-center rounded-full bg-pri px-2 text-[11px] font-semibold tracking-wide text-pri-ink" data-plus-mark>Plus</span>;
}

/** An on/off switch with its name beside it. */
export function Switch({ on, onChange, label, disabled, title }: { on: boolean; onChange: (on: boolean) => void; label: string; disabled?: boolean; title?: string }) {
  return (
    <button type="button" role="switch" aria-checked={on} disabled={disabled} title={title} onClick={() => onChange(!on)} className="inline-flex items-center gap-2 text-left text-[13px] text-dim disabled:opacity-50">
      <span className={cx('relative h-5 w-9 shrink-0 rounded-full transition-colors duration-300', on ? 'bg-pri' : 'bg-line')}>
        <span className={cx('absolute top-0.5 h-4 w-4 rounded-full bg-white transition-all duration-300', on ? 'left-[18px]' : 'left-0.5')} />
      </span>
      {label}
    </button>
  );
}

/** A slider from 0 to 1 with its name before it and the value in percent after it. */
export function Slider({ label, value, onChange, disabled }: { label: string; value: number; onChange: (value: number) => void; disabled?: boolean }) {
  const percent = Math.round(Math.max(0, Math.min(1, value)) * 100);
  return (
    <label className="flex items-center gap-3">
      <span className="w-24 shrink-0 truncate font-medium">{label}</span>
      <input type="range" min={0} max={100} step={1} value={percent} disabled={disabled} aria-label={label}
        onChange={(e) => onChange(Number(e.target.value) / 100)} className="h-8 min-w-0 flex-1 cursor-pointer accent-pri disabled:opacity-50" />
      <span className="num w-10 shrink-0 text-right text-[13px] text-dim">{percent}</span>
    </label>
  );
}

/**
 * While something lies over the page (a dialog, a drawer), the page behind it stays where it is: the mouse wheel and
 * a finger move only what is on top. Several at once are counted; the page moves again when the last one is gone.
 * The width the scroll bar took is kept free, so nothing jumps sideways.
 */
let scrollLocks = 0;
export function useScrollLock(on = true) {
  useEffect(() => {
    if (!on) return;
    const page = document.documentElement;
    if (scrollLocks++ === 0) {
      const bar = window.innerWidth - page.clientWidth;
      page.style.overflow = 'hidden';
      if (bar > 0) page.style.paddingRight = bar + 'px';
    }
    return () => {
      if (--scrollLocks === 0) { page.style.overflow = ''; page.style.paddingRight = ''; }
    };
  }, [on]);
}

/** A bar that shows how far something is, 0 to 1. It moves slowly on purpose: no jumps, no flashing. */
export function Meter({ value, className }: { value: number; className?: string }) {
  const part = Math.max(0, Math.min(1, value));
  return (
    <div role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(part * 100)} className={cx('h-1.5 overflow-hidden rounded-full bg-line', className)}>
      <div className="h-full w-full origin-left rounded-full bg-pri transition-transform duration-1000 ease-linear motion-reduce:transition-none" style={{ transform: `scaleX(${part})` }} />
    </div>
  );
}

export function Card({ className, children }: { className?: string; children: ReactNode }) {
  return <div className={cx('rounded-2xl border border-line bg-card', className)}>{children}</div>;
}

export function PageHead({ title, sub, children }: { title: string; sub?: string; children?: ReactNode }) {
  return (
    <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
      <div className="min-w-0">
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        {sub && <p className="mt-1 text-dim">{sub}</p>}
      </div>
      {children && <div className="flex flex-wrap items-center gap-2">{children}</div>}
    </div>
  );
}

export function Empty({ children }: { children: ReactNode }) {
  return <div className="rounded-2xl border border-dashed border-line px-6 py-12 text-center text-dim">{children}</div>;
}

export function Stat({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return (
    <Card className="p-4">
      <div className="text-[13px] text-dim">{label}</div>
      <div className="num mt-1 text-2xl font-semibold">{value}</div>
      {hint && <div className="mt-1 text-xs text-mute">{hint}</div>}
    </Card>
  );
}

// Built games live under /play on this machine; online they have their own domain (VITE_PLAY_ORIGIN).
const PLAY = ((import.meta.env.VITE_PLAY_ORIGIN as string | undefined) ?? '/play').replace(/\/+$/, '');

/** Where a game's cover picture lives; not every game has one. */
export const coverUrl = (id: string) => `${PLAY}/${id}/cover.png`;

/** The address of a file of a built game. */
export const playUrl = (id: string, file: string) => `${PLAY}/${id}/${file}`;

/**
 * A game's cover. The two colours always draw first; when the built game has a cover picture (cover.png next to it),
 * the picture is laid over them, and a game without one simply keeps the colours.
 */
export function Cover({ id, colors, title, className, big }: { id?: string; colors: [string, string]; title: string; className?: string; big?: boolean }) {
  const [picture, setPicture] = useState<'wait' | 'ok' | 'none'>('wait');
  return (
    <div className={cx('relative overflow-hidden', className)}
      style={{ background: `radial-gradient(120% 120% at 20% 10%, ${colors[0]} 0%, ${colors[1]} 70%)` }}>
      <div className="absolute inset-0 opacity-30" style={{ background: 'radial-gradient(60% 60% at 80% 90%, #ffffff55 0%, transparent 70%)' }} />
      {id && picture !== 'none' && (
        <img src={coverUrl(id)} alt="" loading="lazy" decoding="async" draggable={false}
          onLoad={() => setPicture('ok')} onError={() => setPicture('none')}
          className={cx('absolute inset-0 h-full w-full object-cover transition-opacity duration-300', picture === 'ok' ? 'opacity-100' : 'opacity-0')} />
      )}
      {/* Words lie over the lower part of a cover; a picture gets a shade there so they stay readable. */}
      {picture === 'ok' && <div className="absolute inset-0 bg-gradient-to-t from-black/75 via-black/20 to-transparent" />}
      <div className={cx('absolute inset-x-0 bottom-0 p-3 font-semibold leading-tight text-white drop-shadow', big ? 'text-3xl sm:text-4xl p-6' : 'text-sm')}>{!big && title}</div>
    </div>
  );
}

/** A table that scrolls sideways inside its card instead of stretching the page on phones. */
export function Table({ head, children }: { head: ReactNode; children: ReactNode }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[640px] border-collapse text-left">
        <thead className="text-[13px] text-dim [&_th]:border-b [&_th]:border-line [&_th]:px-4 [&_th]:py-3 [&_th]:font-medium">{head}</thead>
        <tbody className="[&_td]:border-b [&_td]:border-line/60 [&_td]:px-4 [&_td]:py-3 [&_tr:last-child_td]:border-0">{children}</tbody>
      </table>
    </div>
  );
}

// ───────── Select ─────────

export interface Option { value: string; label: string }

/** A dropdown with a search box. Arrow keys move, Enter picks, Esc closes. */
export function Select({ value, options, onChange, label, up, className }: {
  value: string; options: Option[]; onChange: (value: string) => void; label?: string; up?: boolean; className?: string;
}) {
  const t = useT();
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [cursor, setCursor] = useState(0);
  const box = useRef<HTMLDivElement>(null);
  const current = options.find((o) => o.value === value);
  const shown = useMemo(() => {
    const q = query.trim().toLowerCase();
    return (q ? options.filter((o) => o.label.toLowerCase().includes(q)) : options).slice(0, 50);
  }, [options, query]);

  useEffect(() => {
    if (!open) return;
    const away = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) setOpen(false); };
    document.addEventListener('pointerdown', away);
    return () => document.removeEventListener('pointerdown', away);
  }, [open]);

  const pick = (o: Option) => { onChange(o.value); setOpen(false); };
  const toggle = () => { setQuery(''); setCursor(Math.max(0, options.findIndex((o) => o.value === value))); setOpen(!open); };
  const key = (e: React.KeyboardEvent) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); setCursor((c) => Math.min(shown.length - 1, c + 1)); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setCursor((c) => Math.max(0, c - 1)); }
    else if (e.key === 'Enter') { e.preventDefault(); if (shown[cursor]) pick(shown[cursor]); }
    else if (e.key === 'Escape') setOpen(false);
  };

  return (
    <div ref={box} className={cx('relative inline-block', className)}>
      <button type="button" onClick={toggle} aria-haspopup="listbox" aria-expanded={open}
        className="inline-flex h-10 w-full items-center justify-between gap-2 rounded-[10px] border border-line bg-panel px-3 text-left hover:border-mute">
        <span className="truncate">{label && <span className="mr-1.5 text-mute">{label}</span>}{current?.label ?? ''}</span>
        <ChevronDown size={16} className={cx('text-mute transition', open && 'rotate-180')} />
      </button>
      {open && (
        <div className={cx('absolute z-40 min-w-full w-max max-w-[80vw] overflow-hidden rounded-xl border border-line bg-panel shadow-[0_16px_48px_rgba(0,0,0,.45)]', up ? 'bottom-full mb-1' : 'top-full mt-1')}>
          <div className="flex items-center gap-2 border-b border-line px-3">
            <Search size={15} className="text-mute" />
            <input autoFocus value={query} onChange={(e) => { setQuery(e.target.value); setCursor(0); }} onKeyDown={key}
              placeholder={t('ui.search')} className="h-10 w-full min-w-28 bg-transparent outline-none placeholder:text-mute" />
          </div>
          <ul role="listbox" className="max-h-64 overflow-y-auto p-1">
            {shown.map((o, i) => (
              <li key={o.value} role="option" aria-selected={o.value === value}
                onPointerEnter={() => setCursor(i)} onClick={() => pick(o)}
                className={cx('flex cursor-pointer items-center justify-between gap-6 rounded-lg px-3 py-2', i === cursor && 'bg-soft')}>
                <span className="truncate">{o.label}</span>
                {o.value === value && <Check size={16} className="text-pri" />}
              </li>
            ))}
            {!shown.length && <li className="px-3 py-3 text-mute">{t('ui.nothingFound')}</li>}
          </ul>
        </div>
      )}
    </div>
  );
}

// ───────── Modal ─────────

/**
 * Where dialogs and toasts are put. While one part of the page fills the screen (a game in full screen), the browser
 * shows nothing outside that part, so they go inside it; otherwise at the end of the page.
 */
const fullScreenPart = (): Element | null => document.fullscreenElement ?? (document as { webkitFullscreenElement?: Element | null }).webkitFullscreenElement ?? null;
function watchFullScreen(changed: () => void): () => void {
  document.addEventListener('fullscreenchange', changed);
  document.addEventListener('webkitfullscreenchange', changed);
  return () => { document.removeEventListener('fullscreenchange', changed); document.removeEventListener('webkitfullscreenchange', changed); };
}
function usePortalRoot(): Element {
  return useSyncExternalStore(watchFullScreen, fullScreenPart) ?? document.body;
}

/** A dialog that is also a form: Enter submits, Esc or a click on the backdrop closes. */
export function Modal({ title, onClose, onSubmit, children, footer, wide }: {
  title: string; onClose: () => void; onSubmit?: () => void; children: ReactNode; footer?: ReactNode; wide?: boolean;
}) {
  const t = useT();
  const downOnBackdrop = useRef(false);
  const root = usePortalRoot();
  useScrollLock();
  useEffect(() => {
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', esc);
    return () => document.removeEventListener('keydown', esc);
  }, [onClose]);
  const submit = (e: FormEvent) => { e.preventDefault(); onSubmit?.(); };
  return createPortal(
    <div className="fade-in safe-dialog fixed inset-0 z-50 flex items-end justify-center bg-black/60 backdrop-blur-[2px] sm:items-center"
      // Close only when both press and release happen on the backdrop, so a drag out of a field does not close it.
      onPointerDown={(e) => { downOnBackdrop.current = e.target === e.currentTarget; }}
      onPointerUp={(e) => { if (downOnBackdrop.current && e.target === e.currentTarget) onClose(); }}>
      <form onSubmit={submit} role="dialog" aria-modal="true" aria-label={title}
        className={cx('pop-in flex max-h-[92vh] w-full flex-col rounded-t-2xl border border-line bg-panel shadow-[0_24px_70px_rgba(0,0,0,.6)] sm:rounded-2xl', wide ? 'sm:max-w-2xl' : 'sm:max-w-md')}>
        <div className="flex items-center justify-between gap-3 border-b border-line py-2 pl-5 pr-2">
          <h2 className="truncate text-lg font-semibold">{title}</h2>
          <IconButton label={t('common.close')} onClick={onClose}><X size={20} /></IconButton>
        </div>
        <div className="overflow-y-auto overscroll-contain p-5">{children}</div>
        {footer && <div className="flex flex-wrap justify-end gap-2 border-t border-line p-4">{footer}</div>}
      </form>
    </div>,
    root,
  );
}

// ───────── Pager ─────────

const SIZES = [10, 20, 50, 100];

/** Page state shared by every list: the chosen page size is remembered across lists. */
export function usePaged<R>(rows: R[]) {
  const size = useSettings((s) => s.pageSize);
  const [page, setPage] = useState(1);
  const pages = Math.max(1, Math.ceil(rows.length / size));
  const at = Math.min(page, pages);
  const setSize = (n: number) => { useSettings.getState().setPageSize(n); setPage(1); };
  return { rows: rows.slice((at - 1) * size, at * size), total: rows.length, page: at, pages, size, setPage, setSize };
}

export function Pager({ total, page, pages, size, setPage, setSize }: {
  total: number; page: number; pages: number; size: number; setPage: (p: number) => void; setSize: (n: number) => void;
}) {
  const t = useT();
  // At most seven page buttons; the rest collapse into gaps.
  const list: (number | null)[] = [];
  for (let p = 1; p <= pages; p++) {
    if (p === 1 || p === pages || Math.abs(p - page) <= 1 || pages <= 7) list.push(p);
    else if (list[list.length - 1] !== null) list.push(null);
  }
  const cell = 'inline-flex h-8 min-w-8 items-center justify-center rounded-lg px-2 text-[13px]';
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 px-4 py-3 text-[13px] text-dim">
      <div className="flex items-center gap-2">
        <span>{t('ui.inTotal', { total })}</span>
        <span className="flex overflow-hidden rounded-lg border border-line">
          {SIZES.map((n) => (
            <button key={n} type="button" onClick={() => setSize(n)} className={cx('h-8 px-2.5', n === size ? 'bg-soft text-ink' : 'hover:bg-soft')}>{n}</button>
          ))}
        </span>
      </div>
      <div className="flex items-center gap-1">
        <button type="button" disabled={page <= 1} onClick={() => setPage(page - 1)} aria-label={t('ui.previous')} className={cx(cell, 'hover:bg-soft disabled:opacity-40')}><ChevronLeft size={16} /></button>
        {list.map((p, i) => p === null
          ? <span key={'gap' + i} className={cx(cell, 'text-mute')}>…</span>
          : <button key={p} type="button" onClick={() => setPage(p)} className={cx(cell, 'num', p === page ? 'bg-pri text-pri-ink' : 'hover:bg-soft')}>{p}</button>)}
        <button type="button" disabled={page >= pages} onClick={() => setPage(page + 1)} aria-label={t('ui.next')} className={cx(cell, 'hover:bg-soft disabled:opacity-40')}><ChevronRight size={16} /></button>
      </div>
    </div>
  );
}

// ───────── Toast ─────────

/** Put a text on the clipboard and say so. */
export function copyText(text: string, said: string) {
  navigator.clipboard?.writeText(text).catch(() => {});
  toast(said);
}

/** Show a short floating notice. Errors stay longer. */
export function toast(text: string, bad = false) {
  useToasts.getState().push(text, bad);
}

export function ToastHost() {
  const items = useToasts((s) => s.items);
  const drop = useToasts((s) => s.drop);
  const root = usePortalRoot();
  return createPortal(
    <div className="safe-top-4 pointer-events-none fixed inset-x-0 z-[60] flex flex-col items-center gap-2 px-4">
      {items.map((x) => (
        <button key={x.id} type="button" onClick={() => drop(x.id)}
          className={cx('pointer-events-auto max-w-md rounded-full border px-4 py-2 text-sm shadow-[0_12px_32px_rgba(0,0,0,.45)]', x.bad ? 'border-err/40 bg-err/15 text-err' : 'border-line bg-panel text-ink')}>
          {x.text}
        </button>
      ))}
    </div>,
    root,
  );
}

// ───────── Fields ─────────

export function Field({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) {
  return (
    <label className="mb-4 block last:mb-0">
      <span className="mb-1.5 block text-[13px] text-dim">{label}</span>
      {children}
      {hint && <span className="mt-1.5 block text-xs text-mute">{hint}</span>}
    </label>
  );
}

export const inputClass = 'h-10 w-full rounded-[10px] border border-line bg-panel px-3 outline-none placeholder:text-mute focus:border-pri';

// ───────── DragRow ─────────

/**
 * A row that scrolls sideways. Fingers and trackpads scroll it by themselves; this adds the mouse (hold the left
 * button and pull; a pull is not a click, so the card under the pointer does not open) and the feel of a phone:
 * a pull that is let go glides on and comes to rest on a card, and at either end the row gives a little and
 * springs back. iPhones and iPads do the giving by themselves, so there it is left to them.
 */
export function DragRow({ className, children }: { className?: string; children: ReactNode }) {
  const box = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; left: number; moved: boolean; lastX: number; lastT: number; speed: number } | null>(null);
  const pulled = useRef(false);
  const [grabbing, setGrabbing] = useState(false);
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const own = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    const calm = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false;
    // `over`: how far the cards stand past an end, in pixels (positive: pulled to the right at the left end).
    // `vel`: its speed. `held`: a hand holds the row, so the spring waits. `goal`: where a glide comes to rest.
    let over = 0, vel = 0, held = false, frame = 0, shown = 0;
    let goal: { left: number; bounce: number } | null = null;
    let touch: { x: number; y: number; raw: number } | null = null;
    const max = () => el.scrollWidth - el.clientWidth;
    // The further the pull, the less the row follows, as on a phone.
    const rubber = (d: number) => (calm ? 0 : Math.sign(d) * (1 - 1 / (Math.abs(d) * 0.55 / el.clientWidth + 1)) * el.clientWidth);
    const show = () => {
      const px = Math.round(over * 10) / 10;
      if (px === shown) return;
      shown = px;
      if (px) free(true);
      // The cards move, not the row, so nothing reaches outside the row's own frame.
      for (const c of el.children as HTMLCollectionOf<HTMLElement>) { c.style.translate = px ? px + 'px 0' : ''; c.style.transition = px ? 'none' : ''; }
    };
    // Snapping would pull the row back under the hand, and it would follow the cards while they stand past an end.
    let freed = false;
    const free = (on: boolean) => { if (on === freed) return; freed = on; el.style.scrollSnapType = on ? 'none' : ''; el.style.scrollBehavior = on ? 'auto' : ''; };
    /** The resting place nearest to `left`: the start of a card, or an end of the row. */
    const rest = (left: number) => {
      const m = max(), pad = parseFloat(getComputedStyle(el).scrollPaddingLeft) || 0;
      let best = Math.max(0, Math.min(m, left));
      if (best <= 0 || best >= m) return best;
      let gap = Infinity;
      const from = el.getBoundingClientRect().left - el.scrollLeft + pad;
      for (const c of el.children) { const at = Math.min(m, Math.max(0, c.getBoundingClientRect().left - from)); if (Math.abs(at - left) < gap) { gap = Math.abs(at - left); best = at; } }
      return best;
    };
    const tick = () => {
      frame = 0;
      const dt = 1 / 60;
      if (goal) {
        const d = goal.left - el.scrollLeft;
        if (Math.abs(d) < 1) { el.scrollLeft = goal.left; vel += goal.bounce; goal = null; }
        // Never less than a pixel a turn: a browser that keeps whole pixels would stand still just short of the goal.
        else el.scrollLeft += Math.abs(d * 0.14) < 1 ? Math.sign(d) : d * 0.14;
      }
      if (!held && (over || vel)) {
        // A spring that comes home without swinging to and fro.
        vel += (-180 * over - 27 * vel) * dt;
        over += vel * dt;
        if (Math.abs(over) < 0.3 && Math.abs(vel) < 6) { over = 0; vel = 0; }
        show();
      }
      if (goal || (!held && (over || vel))) frame = requestAnimationFrame(tick);
      else if (!held) free(false);
    };
    const run = () => { if (!frame) frame = requestAnimationFrame(tick); };
    const push = (speed: number) => { vel = calm ? 0 : Math.max(-1600, Math.min(1600, vel + speed)); };

    const move = (e: MouseEvent) => {
      const d = drag.current;
      if (!d) return;
      const dx = e.clientX - d.x;
      if (!d.moved && Math.abs(dx) < 6) return;
      if (!d.moved) { d.moved = true; setGrabbing(true); goal = null; free(true); }
      const now = performance.now(), dt = now - d.lastT;
      if (dt > 0) { d.speed = 0.7 * (-(e.clientX - d.lastX) / dt * 1000) + 0.3 * d.speed; d.lastX = e.clientX; d.lastT = now; }
      const want = d.left - dx, m = max();
      el.scrollLeft = Math.max(0, Math.min(m, want));
      held = true; vel = 0;
      over = want < 0 ? rubber(-want) : want > m ? -rubber(want - m) : 0;
      show();
    };
    const up = () => {
      const d = drag.current;
      if (!d) return;
      pulled.current = d.moved;
      drag.current = null;
      setGrabbing(false);
      // The click that ends a pull comes right after this; forget the pull once it has passed.
      setTimeout(() => { pulled.current = false; }, 0);
      if (!d.moved) return;
      held = false;
      // A hand that stopped before letting go throws nothing.
      const speed = performance.now() - d.lastT > 80 ? 0 : d.speed;
      const far = el.scrollLeft + speed * 0.3, m = max();
      goal = far < 0 || far > m ? { left: far < 0 ? 0 : m, bounce: over ? 0 : -speed * 0.5 } : { left: rest(far), bounce: 0 };
      if (calm) goal.bounce = 0;
      run();
    };
    // A trackpad that keeps pushing at an end: each push gives the cards a shove, and the spring brings them back.
    const wheel = (e: WheelEvent) => {
      if (calm || Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
      const out = (el.scrollLeft <= 0 && e.deltaX < 0) || (el.scrollLeft >= max() - 1 && e.deltaX > 0);
      if (!out && !over) return;
      e.preventDefault();
      push(-e.deltaX * 14 * (1 - Math.min(1, Math.abs(over) / 110)));
      run();
    };
    const touchStart = (e: TouchEvent) => { touch = { x: e.touches[0].clientX, y: e.touches[0].clientY, raw: 0 }; };
    const touchMove = (e: TouchEvent) => {
      if (!touch) return;
      const x = e.touches[0].clientX, y = e.touches[0].clientY, d = x - touch.x;
      const sideways = Math.abs(d) > Math.abs(y - touch.y);
      touch.x = x; touch.y = y;
      if (!touch.raw && !(sideways && ((el.scrollLeft <= 0 && d > 0) || (el.scrollLeft >= max() - 1 && d < 0)))) return;
      const was = touch.raw;
      touch.raw += d;
      if (was && Math.sign(was) !== Math.sign(touch.raw)) touch.raw = 0;
      held = !!touch.raw; vel = 0;
      over = rubber(touch.raw);
      show();
    };
    const touchEnd = () => { touch = null; held = false; run(); };

    window.addEventListener('mousemove', move);
    window.addEventListener('mouseup', up);
    el.addEventListener('wheel', wheel, { passive: false });
    if (!own) {
      el.addEventListener('touchstart', touchStart, { passive: true });
      el.addEventListener('touchmove', touchMove, { passive: true });
      el.addEventListener('touchend', touchEnd);
      el.addEventListener('touchcancel', touchEnd);
    }
    return () => {
      window.removeEventListener('mousemove', move); window.removeEventListener('mouseup', up);
      el.removeEventListener('wheel', wheel);
      el.removeEventListener('touchstart', touchStart); el.removeEventListener('touchmove', touchMove);
      el.removeEventListener('touchend', touchEnd); el.removeEventListener('touchcancel', touchEnd);
      cancelAnimationFrame(frame);
      over = 0; show(); free(false);
    };
  }, []);
  return (
    <div ref={box} data-drag-row className={cx(className, grabbing ? 'cursor-grabbing select-none' : 'cursor-grab')}
      onMouseDown={(e) => { if (e.button === 0 && box.current) drag.current = { x: e.clientX, left: box.current.scrollLeft, moved: false, lastX: e.clientX, lastT: performance.now(), speed: 0 }; }}
      onDragStart={(e) => e.preventDefault()}
      onClickCapture={(e) => { if (pulled.current) { e.preventDefault(); e.stopPropagation(); } }}>
      {children}
    </div>
  );
}

// ───────── Place ─────────

const MEDALS = ['gold', 'silver', 'bronze'];
// Whether the medal pictures exist is found out once: null = not known yet.
let medalsThere: boolean | null = null;

/**
 * A place in a ranking: a medal picture for the first three (web/public/medals), the number for the rest,
 * and the number also for the first three as long as the pictures are missing.
 */
export function Place({ n, size = 28, className }: { n: number; size?: number; className?: string }) {
  const [there, setThere] = useState(medalsThere);
  const number = <span className={cx('num text-center font-semibold', n <= 3 ? 'text-pri' : 'text-mute', className)} style={{ minWidth: size }}>{n}</span>;
  if (n > 3 || there === false) return number;
  return (
    <span className="relative inline-flex shrink-0 items-center justify-center" style={{ width: size, height: size }} data-medal={MEDALS[n - 1]}>
      {there === null && number}
      <img src={`/medals/${MEDALS[n - 1]}.png`} alt={String(n)} width={size} height={size} draggable={false}
        className={cx('absolute inset-0 h-full w-full object-contain', there === null && 'opacity-0')}
        onLoad={() => { medalsThere = true; setThere(true); }} onError={() => { medalsThere = false; setThere(false); }} />
    </span>
  );
}
