// Drawing module on Cocos: one Graphics for the finished strokes, which only ever grows, and one for
// the strokes in progress, which is cleared and drawn again while they change.

import { Graphics, Node, UITransform } from 'cc';
import type { Sketch, SketchDef, Stroke } from '../api/sketch';
import { parseColor, registerModule, type Runtime } from './runtime';

/** A new point is taken when the finger has moved this far, in points of the game. */
const STEP = 2.5;
/** A stroke longer than this many points is finished and a new one begun, so that no single message grows large. */
const MAX_POINTS = 240;

function draw(g: Graphics, s: Stroke) {
  const p = s.p;
  if (p.length < 2) return;
  const color = parseColor(s.c, '#000000');
  if (p.length === 2 || (p.length === 4 && p[0] === p[2] && p[1] === p[3])) {
    // A tap leaves a dot.
    g.fillColor = color;
    g.circle(p[0], p[1], s.w / 2);
    g.fill();
    return;
  }
  g.strokeColor = color;
  g.lineWidth = s.w;
  g.moveTo(p[0], p[1]);
  for (let i = 2; i < p.length; i += 2) g.lineTo(p[i], p[i + 1]);
  g.stroke();
}

function create(rt: Runtime, def: SketchDef) {
  const host = rt.spawn({ x: def.x, y: def.y, layer: def.layer ?? 10 });
  const layerOf = (name: string): Graphics => {
    const n = new Node(name);
    n.layer = host.node.layer;
    n.addComponent(UITransform);
    host.node.addChild(n);
    const g = n.addComponent(Graphics);
    g.lineCap = Graphics.LineCap.ROUND;
    g.lineJoin = Graphics.LineJoin.ROUND;
    return g;
  };
  const hw = def.width / 2, hh = def.height / 2;
  if (def.paper) {
    const paper = layerOf('paper');
    paper.fillColor = parseColor(def.paper);
    paper.rect(-hw, -hh, def.width, def.height);
    paper.fill();
  }
  const ink = layerOf('ink'), now = layerOf('now');
  let strokes: Stroke[] = [];
  let live: Stroke | null = null;
  const others = new Map<number | string, Stroke>();
  let listeners: ((s: Stroke) => void)[] = [];
  let pen: { color: string; width: number } | null = null;
  let nowDirty = false;

  const redraw = () => { ink.clear(); for (const s of strokes) draw(ink, s); };
  const keep = (s: Stroke) => { strokes.push(s); draw(ink, s); };
  const finish = () => {
    if (!live) return;
    const s = live;
    live = null; nowDirty = true;
    keep(s);
    for (const fn of [...listeners]) fn(s);
  };
  const inside = (x: number, y: number) => Math.abs(x) <= hw && Math.abs(y) <= hh;
  const clean = (s: Stroke): Stroke => ({ c: String(s.c), w: Math.max(1, Math.min(80, Number(s.w) || 1)), p: Array.isArray(s.p) ? s.p.slice(0, MAX_POINTS * 2 + 2).map((v) => Math.round(Number(v) || 0)) : [] });

  const api: Sketch = {
    get pen() { return pen; },
    set pen(v) { pen = v ? { color: v.color, width: v.width } : null; if (!pen) finish(); },
    get strokes() { return strokes; },
    get live() { return live; },
    add(s) { keep(clean(s)); },
    set(list) { strokes = list.map(clean); redraw(); },
    preview(who, s) { if (s) others.set(who, clean(s)); else others.delete(who); nowDirty = true; },
    undo() { const s = strokes.pop(); if (s) redraw(); return s; },
    clear() { strokes = []; live = null; others.clear(); ink.clear(); nowDirty = true; },
    onStroke(fn) { listeners.push(fn); return () => { listeners = listeners.filter((f) => f !== fn); }; },
  };

  return {
    api,
    // With real time: drawing goes on while the game's clock stands still.
    frame() {
      if (!host.alive) return;
      const ptr = rt.ctx.input.pointer;
      const x = Math.round(ptr.x - host.x), y = Math.round(ptr.y - host.y);
      // A stroke begins on the board only; once begun it may touch the edge but not leave it.
      // A tap can come and go within one frame: it still leaves its dot.
      if (pen && ptr.pressed && !live && inside(x, y)) { live = { c: pen.color, w: pen.width, p: [x, y] }; nowDirty = true; }
      if (live && pen && ptr.down) {
        const cx = Math.max(-hw, Math.min(hw, x)), cy = Math.max(-hh, Math.min(hh, y));
        const n = live.p.length;
        if (Math.hypot(cx - live.p[n - 2], cy - live.p[n - 1]) >= STEP) {
          live.p.push(cx, cy); nowDirty = true;
          if (live.p.length >= MAX_POINTS * 2) { finish(); live = { c: pen.color, w: pen.width, p: [cx, cy] }; }
        }
      } else if (live) finish();
      if (nowDirty) {
        nowDirty = false;
        now.clear();
        for (const s of others.values()) draw(now, s);
        if (live) draw(now, live);
      }
    },
    end() { listeners = []; },
  };
}

registerModule('sketch', (rt, opts) => create(rt, opts as SketchDef));
