// A large surface with boxes and lines between them that can be dragged around and zoomed: the workbench of a
// game is drawn on it. It knows nothing about games; it gets boxes with a place and a size, and which are joined.
// On a narrow screen the same boxes are shown one under the other instead, because a canvas is no use on a phone.

import { Maximize, ZoomIn, ZoomOut } from 'lucide-react';
import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import { useT } from './i18n';
import { useBoards, type View } from './store/board';
import { IconButton, cx } from './ui';

export interface CanvasNode { id: string; x: number; y: number; w: number; h: number; content: ReactNode; tone?: 'wait' | 'now' | 'done' | 'bad' }
export interface CanvasEdge { from: string; to: string; tone?: 'wait' | 'now' | 'done' }

const MIN = 0.25, MAX = 1.5;
const BORDER = { wait: 'border-line', now: 'border-pri', done: 'border-ok/50', bad: 'border-err/60' };
const LINE = { wait: 'var(--line)', now: 'var(--pri)', done: 'var(--ok)' };

function useNarrow(): boolean {
  const query = '(max-width: 639px)';
  const [narrow, set] = useState(() => typeof matchMedia !== 'undefined' && matchMedia(query).matches);
  useEffect(() => {
    const m = matchMedia(query);
    const on = () => set(m.matches);
    m.addEventListener('change', on);
    return () => m.removeEventListener('change', on);
  }, []);
  return narrow;
}

export function Canvas({ id, nodes, edges, className }: { id: string; nodes: CanvasNode[]; edges: CanvasEdge[]; className?: string }) {
  const t = useT();
  const narrow = useNarrow();
  const box = useRef<HTMLDivElement>(null);
  const view = useBoards((s) => s.views[id]);
  const setView = useBoards((s) => s.setView);
  const drag = useRef<{ x: number; y: number; view: View } | null>(null);

  /** The view that shows every box, as large as fits. */
  const whole = useCallback((): View => {
    const el = box.current;
    if (!el || nodes.length === 0) return { x: 40, y: 40, k: 1 };
    const right = Math.max(...nodes.map((n) => n.x + n.w)), bottom = Math.max(...nodes.map((n) => n.y + n.h));
    const left = Math.min(...nodes.map((n) => n.x)), top = Math.min(...nodes.map((n) => n.y));
    const k = Math.max(MIN, Math.min(1, (el.clientWidth - 80) / (right - left), (el.clientHeight - 80) / (bottom - top)));
    return { x: 40 - left * k, y: 40 - top * k, k };
  }, [nodes]);

  const v = view ?? { x: 40, y: 40, k: 1 };
  // The first look at a canvas starts at its left end at full size: that is where the work begins.
  useEffect(() => { if (!view && !narrow) setView(id, { x: 40, y: 40, k: 1 }); }, [view, narrow, id, setView]);

  const zoom = useCallback((factor: number, cx0?: number, cy0?: number) => {
    const el = box.current;
    if (!el) return;
    const now = useBoards.getState().views[id] ?? { x: 40, y: 40, k: 1 };
    const k = Math.max(MIN, Math.min(MAX, now.k * factor));
    const px = cx0 ?? el.clientWidth / 2, py = cy0 ?? el.clientHeight / 2;
    // The point under the pointer stays where it is.
    setView(id, { k, x: px - ((px - now.x) / now.k) * k, y: py - ((py - now.y) / now.k) * k });
  }, [id, setView]);

  useEffect(() => {
    const el = box.current;
    if (!el || narrow) return;
    const wheel = (e: WheelEvent) => {
      // Inside a box that scrolls (a long text, a game) the wheel belongs to that box.
      if ((e.target as HTMLElement).closest('[data-canvas-own-wheel]')) return;
      e.preventDefault();
      const r = el.getBoundingClientRect();
      if (e.ctrlKey || e.metaKey) zoom(Math.exp(-e.deltaY * 0.01), e.clientX - r.left, e.clientY - r.top);
      else { const now = useBoards.getState().views[id] ?? { x: 40, y: 40, k: 1 }; setView(id, { ...now, x: now.x - e.deltaX, y: now.y - e.deltaY }); }
    };
    el.addEventListener('wheel', wheel, { passive: false });
    return () => el.removeEventListener('wheel', wheel);
  }, [id, narrow, zoom, setView]);

  if (narrow) {
    return <div className={cx('space-y-3', className)} data-canvas="list">{nodes.map((n) => <div key={n.id} data-node={n.id} className={cx('rounded-2xl border bg-card', BORDER[n.tone ?? 'wait'])}>{n.content}</div>)}</div>;
  }

  const at = new Map(nodes.map((n) => [n.id, n]));
  return (
    <div ref={box} data-canvas="free" className={cx('relative touch-none select-none overflow-hidden rounded-2xl border border-line bg-panel', className)}
      style={{ backgroundImage: 'radial-gradient(var(--line) 1px, transparent 1px)', backgroundSize: `${24 * v.k}px ${24 * v.k}px`, backgroundPosition: `${v.x}px ${v.y}px`, cursor: drag.current ? 'grabbing' : 'grab' }}
      onPointerDown={(e) => {
        if ((e.target as HTMLElement).closest('[data-node]') || (e.target as HTMLElement).closest('[data-canvas-tools]')) return;
        drag.current = { x: e.clientX, y: e.clientY, view: v };
        e.currentTarget.setPointerCapture(e.pointerId);
      }}
      onPointerMove={(e) => { const d = drag.current; if (d) setView(id, { ...d.view, x: d.view.x + e.clientX - d.x, y: d.view.y + e.clientY - d.y }); }}
      onPointerUp={() => { drag.current = null; }} onPointerCancel={() => { drag.current = null; }}>
      <div className="absolute left-0 top-0 origin-top-left" style={{ transform: `translate(${v.x}px, ${v.y}px) scale(${v.k})` }}>
        <svg className="pointer-events-none absolute left-0 top-0 overflow-visible" width="1" height="1">
          {edges.map((e) => {
            const a = at.get(e.from), b = at.get(e.to);
            if (!a || !b) return null;
            const x1 = a.x + a.w, y1 = a.y + a.h / 2, x2 = b.x, y2 = b.y + b.h / 2, bend = Math.max(40, Math.abs(x2 - x1) / 2);
            return <path key={e.from + '>' + e.to} d={`M ${x1} ${y1} C ${x1 + bend} ${y1}, ${x2 - bend} ${y2}, ${x2} ${y2}`} fill="none" stroke={LINE[e.tone ?? 'wait']} strokeWidth={2} strokeOpacity={e.tone === 'wait' || !e.tone ? 1 : 0.7} />;
          })}
        </svg>
        {nodes.map((n) => (
          <div key={n.id} data-node={n.id} className={cx('absolute cursor-default select-text overflow-hidden rounded-2xl border bg-card shadow-lg shadow-black/20 transition-colors duration-500', BORDER[n.tone ?? 'wait'])}
            style={{ left: n.x, top: n.y, width: n.w, height: n.h }}>
            {n.content}
          </div>
        ))}
      </div>
      <div data-canvas-tools className="absolute bottom-3 right-3 flex gap-1 rounded-xl border border-line bg-card p-1">
        <IconButton label={t('board.zoomOut')} onClick={() => zoom(1 / 1.25)}><ZoomOut size={17} /></IconButton>
        <IconButton label={t('board.zoomIn')} onClick={() => zoom(1.25)}><ZoomIn size={17} /></IconButton>
        <IconButton label={t('board.showAll')} onClick={() => setView(id, whole())}><Maximize size={17} /></IconButton>
      </div>
    </div>
  );
}
