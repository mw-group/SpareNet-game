// A corner of the garden: a wish on a wooden board, one stream of water, and what lies ready to catch it.
// The same place serves today's wish and the free garden.

import type { Actor, Ctx } from '../../../engine/api/core';
import { forget, pic, SEASONS } from './art';
import { arrange, Board, paintAll, ways, type Tool } from './board';
import { AMBER, clamp, CREAM, GREEN, Heap, INK, lengthOf, SLATE, SOFT, Stage, wrap, Z, type Button } from './kit';
import { at, bowls, BOX, copy, daily, every, Flow, heard, SIZES, WAYS, WISHES, type Beat, type Tree, type Way } from './rules';
import { hear } from './sounds';
import { count, grow, has, load, rate, save, solve, TONES, toneOf } from './state';
import { CORNERS, KEEPER } from './words';

export interface Where { corner?: number; day?: number; free?: boolean }
const TOOLS: Tool[] = ['T', 'L', 'H', 'B'];
const picture = (k: Tool, c: number): string => (k === 'T' ? 'tube' + c : k === 'L' ? 'swing' + c : k === 'H' ? 'split' : 'bowl');

export function cornerScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), d = (data ?? {}) as Where, i = d.corner ?? -1, today = d.day !== undefined ? daily(d.day) : null;
  const wish: Beat[] = i >= 0 ? WISHES[i] : today?.wish ?? [], answer: Tree = i >= 0 ? WAYS[i] : today?.tree ?? null, box: Tool[] = i >= 0 ? [...BOX[i], 'B'] : TOOLS, snow = g.season === 'snow';
  ctx.platform.event('level_start', { level: i >= 0 ? i + 1 : d.free ? 'free' : 'day' });
  // Everything is saved as it happens, so the game may be left at any moment.
  ctx.platform.mayLeave(true);
  ctx.audio.loop(g.night ? 'night' : 'day', { volume: snow ? 0.22 : 0.4 });
  // The place is painted after the first frame, behind a calm cloth.
  const cloth = s.box(0, 0, 2400, 2400, '#1d2a22', Z.top + 5);
  void s.wait(0.05).then(() => {
    paintAll(s); pic(ctx, `place${(i < 0 ? 2 : i) % 3}-${g.season}`, 0, 0, Z.back);
    if (g.night) s.box(0, 0, 1200, 1800, '#0a1530', Z.back + 1).alpha = 0.5;
    begin();
    void s.run(0.5, (k) => { cloth.alpha = 1 - k; }).then(() => cloth.kill());
  });

  function begin(): void {
    // ───────── the wish ─────────
    const note = i >= 0 ? s.line(CORNERS[i].wish) : s.say(d.free ? (has(g, 'pipe') ? 'freeNote' : 'freeOne') : 'dayWish'), said = wrap(note, 28, 590), lines = said.split('\n').length, tall = 34 + lines * 36 + wish.length * 34 + (wish.length ? 10 : 0), top = 536;
    s.sign(0, 588, i >= 0 ? s.line(CORNERS[i].name) : s.say(d.free ? 'free' : 'day'), 38, CREAM, Z.hud);
    s.panel(0, top - tall / 2, 640, tall, Z.hud);
    s.text(0, top - 18 - lines * 18, said, 28, INK, Z.hud + 1);
    const marks: Actor[][] = [], span = wish.length ? Math.max(24, Math.max(...wish.map((b) => b.every)) * 2.1) : 1;
    wish.forEach((b, n) => {
      const y = top - 40 - lines * 36 - n * 34, x0 = -196, w = 290, m: Actor[] = [];
      s.box(x0 + w / 2, y, w, 2, '#a8946b', Z.hud + 1);
      for (let t = 0; t <= span; t += b.every) s.dot(x0 + (t / span) * w, y, Math.min(2.6 + b.m * 0.62, Math.max(2.2, ((b.every / span) * w) / 2 - 0.6)), '#5c4a30', Z.hud + 2);
      s.text(208, y + 1, `${s.say('wish', b.every)} · ${s.say('spoons', b.m)}`, 25, INK, Z.hud + 1);
      for (let k = 0; k < heard(b); k++) { s.dot(-294 + k * 24, y, 8, '#c9b88f', Z.hud + 1); const v = s.dot(-294 + k * 24, y, 7, '#7c9440', Z.hud + 2); v.visible = false; m.push(v); }
      marks.push(m);
    });

    // ───────── the water ─────────
    let pipe = 0, over = i >= 0 && g.done[i], idle = 0, tool: Tool = 'T', size = i === 0 ? 3 : 4, word: Heap | null = null, saying = '';
    const other = { flow: d.free && has(g, 'pipe') ? new Flow(copy(g.free[1])) : null, clock: 0 };
    const store = (): void => { if (d.free) g.free[pipe] = copy(board.tree); else if (i >= 0 && !g.done[i]) g.trees[i] = copy(board.tree); };
    const board: Board = new Board(s, { x: 0, w: 690, top: top - tall - (d.free && has(g, 'pipe') ? 122 : 44), bottom: -262, tree: i >= 0 ? g.trees[i] : d.free ? g.free[0] : null, wish: wish, sand: has(g, 'sand'), book: has(g, 'book'), snow: snow, changed: () => { store(); save(ctx); row(); idle = 0; line(''); showMarks(); }, tapped: tap, rang: check });
    function line(t: string, color = CREAM): void { if (t === saying) return; saying = t; word?.clear(); word = null; if (!t) return; const size = Math.min(29, 640 / Math.max(1, lengthOf(t, 1))), h = (word = new Heap()); h.add(s.panel(0, -326, Math.min(690, lengthOf(t, size) + 56), 54, Z.hud, SLATE)); h.add(s.text(0, -326, t, size, color, Z.hud + 1)); }
    function showMarks(): void { const p = board.progress(); marks.forEach((m, n) => m.forEach((v, k) => { v.visible = k < p[n]; })); }
    function tap(w: Way): void {
      if (at(board.tree, w)) { board.choose(board.chosen === w ? null : w); hear(ctx, 'tap', { volume: 0.4 }); row(); return; }
      board.choose(null);
      // At the very first corner the bowl is handed over by itself.
      if (board.place(w, tool, size) && i === 0 && tool === 'T' && !bowls(board.tree).length) tool = 'B';
      row(); tray();
    }
    function check(): void {
      showMarks();
      if (!over && wish.length && board.solved) { over = true; void won(); return; }
      const r = over ? null : board.remark();
      if (r) line(s.say(r.key), AMBER); else if (idle > 2) line('');
    }

    // ───────── what lies ready ─────────
    let chips: Button[] = [], cards: Heap[] = [];
    function row(): void {
      for (const c of chips) c.kill();
      chips = [];
      const way = board.chosen, p = way === null ? null : at(board.tree, way), notes = has(g, 'notes'), refresh = (): void => { const t = board.tree; store(); save(ctx); board.tree = t; row(); };
      const chip = (x: number, w: number, label: string, on: boolean, tag: string, go: () => void): void => { chips.push(s.button({ x: x, y: -462, w: w, h: 62, label: label, main: on, size: 29, layer: Z.hud, tag: tag, go: go })); };
      if (p?.k === 'B') {
        if (notes) TONES.forEach((_, n) => chip(-322 + n * 50, 47, String(n + 1), p.note === n, 'tone', () => { p.note = n; hear(ctx, 'bowl', { volume: 0.5, rate: toneOf(1, n, p.soft) }); refresh(); }));
        if (has(g, 'pad')) chip(notes ? 168 : -210, notes ? 110 : 220, s.say('pad'), !!p.soft, 'pad', () => { p.soft = !p.soft; hear(ctx, 'bowl', { volume: 0.5, rate: toneOf(4, p.note, p.soft) }); refresh(); });
      } else if (p ? p.c > 0 : tool === 'T' || tool === 'L') SIZES.forEach((c, n) => { if (i || (c > 2 && c < 6)) chip(-304 + n * 80, 72, String(c), (p ? p.c : size) === c, 'size' + c, () => { size = c; if (p && way !== null) board.size(way, c); row(); }); });
      if (p && way !== null) chip(294, 116, s.say('remove'), false, 'remove', () => board.remove(way)); else chip(294, 116, s.say('undo'), false, 'undo', () => { if (!board.undo()) hear(ctx, 'nope', { volume: 0.4 }); });
    }
    const grabs = new WeakMap<object, Tool>();
    function tray(): void {
      for (const c of cards) c.clear();
      cards = box.map((k, n) => {
        const w = 166, x = (n - (box.length - 1) / 2) * 172, y = -566, on = tool === k, h = new Heap(), edge = { radius: 12, edge: 5, shadow: { color: '#0a0f0b88', dy: -4, blur: 10 } };
        const face = h.add(s.panel(x, y, w, 118, Z.hud, on ? { ...edge, color: '#8a9c50', color2: '#66783a', edgeColor: '#3b4a20', gloss: 0.1, border: { color: '#cbd59a', width: 2 } } : { ...SLATE, ...edge, edgeColor: '#141b15' }));
        const a = h.add(pic(ctx, picture(k, 4), x, y - 14, Z.hud + 1, k === 'T' || k === 'L' ? 0.95 : 0.8));
        if (k === 'T') a.angle = 12; if (k === 'L') a.angle = 10;
        h.add(s.text(x, y + 38, s.say(k), 26, CREAM, Z.hud + 2));
        grabs.set(s.spot({ x: x, y: y, w: w, h: 118, layer: Z.hud, tag: 'tool' + k, grab: true, alive: () => face.alive, go: () => pickTool(k) }), k);
        return h;
      });
    }
    function pickTool(k: Tool): void {
      hear(ctx, 'tap', { volume: 0.5 }); tool = k;
      if (board.chosen !== null) board.turnInto(board.chosen, k, size);
      tray(); row(); line(s.say('t' + k));
    }

    // ───────── fingers: a tap, a drag, or holding the ground ─────────
    let held: { x: number; y: number; way?: Way; tool?: Tool; t: number; ghost?: Actor } | null = null;
    const near = (x: number, y: number, open: boolean): Way | null => {
      let best: Way | null = null, far = 90;
      for (const v of every(board.tree)) { const p = board.spot(v.way), n = p ? Math.hypot(p.x - x, p.y - y) : 1e9; if (n < far && !(open && v.part)) { far = n; best = v.way; } }
      return best;
    };
    /** True while empty ground is held. */
    function fingers(): boolean {
      const p = ctx.input.pointer, now = ctx.time.now;
      if (s.deep) { held?.ghost?.kill(); held = null; return false; }
      if (p.pressed) { const v = s.under(p.x, p.y); held = !v || v.grab ? { x: p.x, y: p.y, way: v ? ways.get(v) : undefined, tool: v ? grabs.get(v) : undefined, t: now } : null; }
      if (!held) return false;
      const part = held.way !== undefined ? at(board.tree, held.way) : null, kind = held.tool ?? part?.k, moved = Math.hypot(p.x - held.x, p.y - held.y);
      if (p.down) {
        if (kind && !held.ghost && moved > 26) { held.ghost = pic(ctx, picture(kind, held.tool ? size : part!.c), p.x, p.y, Z.top, 0.95); held.ghost.alpha = 0.85; hear(ctx, 'lift', { volume: 0.5 }); }
        if (held.ghost) { held.ghost.x = p.x; held.ghost.y = p.y + (ctx.input.device === 'touch' ? 46 : 0); }
        return held.way === undefined && !held.tool && now - held.t > 0.22;
      }
      const h = held; held = null;
      if (h.ghost) {
        const { x, y } = h.ghost; h.ghost.kill();
        if (h.tool) { const w = near(x, y, h.tool === 'B'); if (w !== null) { tool = h.tool; board.choose(null); board.place(w, h.tool, size); tray(); row(); } }
        else if (h.way !== undefined) { const w = near(x, y, true); if (w !== null && !w.startsWith(h.way)) board.carry(h.way, w); else if (Math.hypot(x - h.x, y - h.y) > 120) board.remove(h.way); }
      } else if (moved < 40) { if (h.tool) pickTool(h.tool); else if (h.way !== undefined) tap(h.way); else if (now - h.t < 0.22) { board.choose(null); row(); } }
      return false;
    }

    // ───────── every frame ─────────
    let pushed = 0;
    const quick = s.button({ x: -196, y: -388, w: 300, h: 60, label: s.say('hurry'), size: 30, layer: Z.hud, tag: 'hurry', go: () => { pushed = 1.5; } });
    s.button({ x: 196, y: -388, w: 300, h: 60, label: s.say('next'), size: 30, layer: Z.hud, tag: 'leap', go: () => { board.leap(); other.clock = 0; check(); } });
    const ten = s.text(-310, -326, '×10', 28, AMBER, Z.hud); ten.visible = false;
    s.each((dt) => {
      const ground = fingers(), { input } = ctx, p = input.pointer, onButton = p.down && !s.deep && Math.abs(p.x - quick.spot.x) < 150 && Math.abs(p.y - quick.spot.y) < 32;
      pushed = Math.max(0, pushed - dt); idle += dt;
      const fast = !s.deep && (ground || onButton || pushed > 0 || input.down('hurry'));
      ten.visible = fast; grow(ctx, g, dt); board.pass(dt, fast);
      if (other.flow) {
        other.clock += dt * (fast ? 10 : 1);
        while (other.clock >= 1) { other.clock--; for (const r of other.flow.tick()) { const b = at(other.flow.tree, r.way); if (r.k === 'ring') hear(ctx, 'bowl', { volume: 0.24, rate: toneOf(r.m, b?.note, b?.soft) }); else if (r.k === 'tip' && !fast) hear(ctx, 'knock', { volume: 0.12 }); } }
      }
      if (s.deep) return;
      TOOLS.forEach((k, n) => { if (input.pressed('tool' + (n + 1)) && box.includes(k)) pickTool(k); });
      const focus = s.at ? ways.get(s.at) ?? null : null, more = input.pressed('more') ? 1 : input.pressed('fewer') ? -1 : 0;
      if (more) { const v = board.chosen ?? focus ?? near(p.x, p.y, false), c = v !== null ? at(board.tree, v) : null, next = SIZES[clamp(SIZES.indexOf(c?.c || size) + more, i ? 0 : 1, i ? 5 : 3)]; size = next; if (c?.c && v !== null) board.size(v, next); row(); }
      if (input.pressed('remove')) { const w = board.chosen ?? focus; if (w !== null && at(board.tree, w)) board.remove(w); }
      if (input.pressed('undo')) board.undo();
      if (i === 0 && !over) { const r = board.remark(); line(s.say(!board.tree ? 'first' : !bowls(board.tree).length ? 'firstB' : r ? r.key : board.tree.c === 4 ? 'firstC' : 'tT'), r ? AMBER : CREAM); }
    });

    // ───────── the upper edge ─────────
    const leave = (): void => { store(); save(ctx); ctx.goto('garden'); };
    s.button({ x: -300, y: 588, w: 84, h: 64, label: '<', size: 34, layer: Z.hud, tag: 'back', go: leave });
    s.onBack = leave;
    if (answer) s.button({ x: 300, y: 588, w: 84, h: 64, label: '?', size: 34, layer: Z.hud, tag: 'hint', go: hints });
    else s.button({ x: 284, y: 588, w: 128, h: 64, label: s.say('leave'), size: 25, layer: Z.hud, tag: 'clear', go: () => { void s.ask(s.say('sure'), '', [s.say('yes'), s.say('no')]).then((n) => { if (!n) board.change(null); }); } });
    if (i >= 0 && has(g, 'plan')) s.button({ x: 204, y: 588, w: 92, h: 64, label: s.say('plans'), size: 24, layer: Z.hud, tag: 'plans', go: plans });
    if (d.free && has(g, 'pipe')) {
      let tabs: Button[] = [];
      const draw = (): void => {
        for (const t of tabs) t.kill();
        tabs = [0, 1].map((n) => s.button({ x: n ? 160 : -160, y: 418, w: 290, h: 60, label: s.say('pipe' + (n + 1)), main: pipe === n, size: 25, layer: Z.hud, tag: 'pipe', go: () => {
          if (pipe === n) return;
          store(); other.flow = board.flow; pipe = n; board.chosen = null; board.change(copy(g.free[n]), false); draw();
        } }));
      };
      draw();
    }

    /** Moss draws the answer in the sand, one piece after the other. */
    function hints(): void {
      const h = new Heap(), was = s.onBack, order = every(answer).filter((v) => v.part && v.part.k !== 'B'), shut = (): void => { h.clear(); s.deep--; s.onBack = was; };
      let n = Math.max(1, i >= 0 ? g.hints[i] : 1);
      s.deep++; s.onBack = shut;
      const draw = (): void => {
        h.clear(); if (i >= 0) { g.hints[i] = n; save(ctx); }
        h.add(s.box(0, 0, 2400, 2400, '#0b120da8', Z.shade)); h.add(s.panel(0, 20, 660, 860, Z.menu)); h.add(s.sign(0, 400, s.say('hint'), 36, INK, Z.menu + 1));
        h.add(s.text(0, 340, wrap(s.line(KEEPER[(Math.max(0, i) + n) % KEEPER.length]), 24, 580), 24, SOFT, Z.menu + 1));
        const { nodes, gap } = arrange(answer, 0, 590, 220, -210, 120), k = clamp(gap / 150, 0.45, 0.8), known = order.slice(0, n).map((q) => q.way);
        for (const v of nodes) {
          const p = v.part, z = Z.menu + 3, up = nodes.find((q) => q.way === v.way.slice(0, -1));
          if (v.way && up) { const l = h.add(s.box((up.x + v.x) / 2, (up.y + v.y) / 2, Math.hypot(up.x - v.x, up.y - v.y), 3, '#a8946b', Z.menu + 1)); l.angle = (Math.atan2(up.y - v.y, up.x - v.x) * 180) / Math.PI; }
          if (p && known.includes(p.k === 'B' ? v.way.slice(0, -1) : v.way)) {
            h.add(s.dot(v.x, v.y, 46 * k, '#d8cba6', Z.menu + 2)); h.add(pic(ctx, picture(p.k, p.c), v.x, v.y, z, k));
            if (p.c) { h.add(s.dot(v.x + 54 * k, v.y + 32 * k, 17, GREEN, z + 1)); h.add(s.text(v.x + 54 * k, v.y + 33 * k, String(p.c), 22, CREAM, z + 2, { dark: true })); }
          } else { h.add(s.dot(v.x, v.y, 22, '#cbbd96', Z.menu + 2)); h.add(s.text(v.x, v.y + 1, '?', 25, SOFT, z)); }
        }
        const more = n < order.length;
        h.add(s.text(0, -272, s.say(more ? 'hintText' : 'hintAll'), 25, SOFT, Z.menu + 1));
        if (more) h.add(s.button({ x: -160, y: -344, w: 290, h: 72, label: s.say('hintMore'), layer: Z.menu + 4, tag: 'more', go: () => { n++; hear(ctx, 'grow'); draw(); } }));
        h.add(s.button({ x: more ? 160 : 0, y: -344, w: 290, h: 72, label: s.say('shut'), main: true, layer: Z.menu + 4, tag: 'shut', go: shut }));
        s.lead('shut');
      };
      draw();
    }
    function plans(): void {
      const h = new Heap(), was = s.onBack, shut = (): void => { h.clear(); s.deep--; s.onBack = was; };
      s.deep++; s.onBack = shut;
      const draw = (): void => {
        h.clear(); h.add(s.box(0, 0, 2400, 2400, '#0b120da8', Z.shade)); h.add(s.panel(0, 0, 660, 640, Z.menu));
        [0, 1, 2].forEach((n) => {
          const y = 220 - n * 150, p = g.plans[i][n];
          h.add(s.sign(-210, y + 26, s.say('plan', n + 1), 30, INK, Z.menu + 1));
          h.add(s.text(-210, y - 18, p ? every(p).filter((v) => v.part?.c).map((v) => String(v.part!.c)).join(' - ') : s.say('blank'), 25, SOFT, Z.menu + 1));
          h.add(s.button({ x: 10, y: y, w: 190, h: 70, label: s.say('keep'), size: 26, layer: Z.menu + 2, tag: 'keep', go: () => { g.plans[i][n] = copy(board.tree); save(ctx); draw(); } }));
          h.add(s.button({ x: 212, y: y, w: 190, h: 70, label: s.say('put'), size: 26, main: !!p, off: !p, layer: Z.menu + 2, tag: 'put', go: () => { shut(); board.change(copy(p)); } }));
        });
        h.add(s.button({ x: 0, y: -250, w: 260, h: 72, label: s.say('shut'), layer: Z.menu + 2, tag: 'shut', go: shut }));
        s.lead('shut');
      };
      draw();
    }

    // ───────── done ─────────
    async function won(): Promise<void> {
      const first = i >= 0 ? solve(ctx, g, i, board.tree) : !g.days.includes(d.day!);
      if (i < 0 && first) { g.days.push(d.day!); g.moss += 20; save(ctx); }
      ctx.platform.event('level_end', { level: i >= 0 ? i + 1 : 'day', won: true, parts: every(board.tree).filter((v) => v.part && v.part.k !== 'B').length });
      line(''); board.choose(null); row();
      await s.wait(0.7);
      hear(ctx, 'solved', { volume: 0.7 }); hear(ctx, 'grow', { volume: 0.8 });
      // Moss spreads from every bowl.
      for (const w of bowls(board.tree)) { const p = board.spot(w); if (p) s.fx.burst({ look: 'leaf', count: 16, life: [0.9, 1.8], speed: [40, 150], gravity: 60, drag: 1.4, size: [15, 5], color: ['#9bb657', '#6d8a3d', '#c9d68c'], pickColor: true, alpha: [0, 0.9, 0], spin: [40, 160] }, p.x, p.y); }
      const y = -486, h = new Heap(), nextOne = g.done.findIndex((v) => !v), to = i >= 0 && nextOne >= 0;
      s.deep++;
      const sheet = h.add(s.box(0, y - 30, 1400, 330, '#17211ae6', Z.menu)); sheet.alpha = 0;
      await s.run(0.35, (k) => { sheet.alpha = k; });
      h.add(s.sign(0, y + 92, s.say('sound'), 46, CREAM, Z.menu + 1));
      h.add(s.text(0, y + 42, i >= 0 ? `${first ? s.say('moss', '+10') + ' · ' : ''}${s.say('perMin', Math.round(rate(g) * 60))}` : s.say('dayDone', g.days.length), 24, '#c9d68c', Z.menu + 1));
      const go = (on: boolean): void => { if (on) ctx.goto('corner', { corner: nextOne }); else ctx.goto('garden', { all: count(g) === 24 && first && i >= 0 }); };
      h.add(s.button({ x: to ? -168 : 0, y: y - 24, w: 312, h: 76, label: s.say(to ? 'onward' : 'garden'), main: true, layer: Z.menu + 1, tag: 'onward', go: () => go(to) }));
      if (to) h.add(s.button({ x: 168, y: y - 24, w: 312, h: 76, label: s.say('garden'), size: 25, layer: Z.menu + 1, tag: 'togarden', go: () => go(false) }));
      h.add(s.button({ x: 0, y: y - 112, w: 312, h: 66, label: s.say('stay'), size: 24, layer: Z.menu + 1, tag: 'stay', go: () => { h.clear(); s.deep--; } }));
      s.lead('onward');
    }
    tray(); row(); s.lead('hole');
  }
}
/** The places of other corners and seasons are given back when the garden is seen again. */
export function leaveCorner(ctx: Ctx): void { for (const k of [0, 1, 2]) for (const q of SEASONS) forget(ctx, `place${k}-${q}`); }
