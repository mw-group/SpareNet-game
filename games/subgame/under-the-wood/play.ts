// The one screen of the game: the cut-open earth with eight roots above, ten places below and the net between them.
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, CREAM, EARTH, GOLD, GRAINS, HEART, rootEnd, SPOTS, treeX } from './art';
import { clamp, easeOut, Sheet, Stage } from './kit';
import { ahead, begin, cellPrice, cellsOf, cheapest, connect, copy, FIRST, flow, free, inSight, letGo, longer, pass, PLACE_AT, PLACES, price, raise, saplingPrice, threadTo, TREES, used, type Event, type Wood } from './rules';
import { hear } from './sounds';
import { BIRCH_HINT, NEWS, OAK_HINT, PLACE, say, SMALL, TALK, TREE, W } from './words';

/** What is kept: the wood, the clock of the last look, how far the first steps are, and what was already said. */
export interface Kept { w: Wood; clock: number; step: number; letters: number; told: string[]; onLength: number; lookLast: number; hintDay: number; ended: boolean }
export const kept = (ctx: Ctx): Kept | null => ctx.save.get<Kept | null>('net', null);
export const keep = (ctx: Ctx, k: Kept): void => ctx.save.set('net', k);
export const fresh = (dice: number): Kept => { const w = begin(dice); w.threads.push({ to: 0, grown: 1 }, { to: 10, grown: 0 }); return { w: w, clock: Date.now(), step: 0, letters: 0, told: [], onLength: 0, lookLast: 0, hintDay: 0, ended: false }; };
/** The first hours run faster than the clock, and slow down until they are real ones. */
const pace = (hour: number): number => (hour < 3 ? 1 / 45 : hour < 8 ? 1 / 90 : hour < FIRST ? 1 / 170 : 1 / 3600);
/** Away at most this long counts, so that a clock set forward does no harm. */
const MOST = 48;

const Z = { back: 0, veil: 1, ray: 2, root: 3, thread: 5, grain: 6, place: 7, dot: 8, label: 10, hud: 20, card: 24, top: 40, over: 100 } as const;
type P = [number, number];
const endOf = (to: number): P => (to < 10 ? [treeX(to), rootEnd(to) - 4] : [SPOTS[to - 10][0], SPOTS[to - 10][1] + 14]);
/** A thread is a bent line from the heart to its end. */
function way(to: number): P[] {
  const [x, y] = endOf(to), [a, b] = HEART, dx = x - a, dy = y - b, len = Math.hypot(dx, dy) || 1, bend = to === 18 ? 96 : to === 11 ? 12 : ((to * 37) % 5 - 2) * 13 + (to < 10 ? (to < 4 ? -14 : 14) : 0), mx = a + dx / 2 - (dy / len) * bend, my = b + dy / 2 + (dx / len) * bend, n = Math.max(3, Math.round(len / 23)), all: P[] = [];
  for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; all.push([u * u * a + 2 * u * t * mx + t * t * x, u * u * b + 2 * u * t * my + t * t * y]); }
  return all;
}
const at = (p: P[], t: number): P => { const q = clamp(t, 0, 1) * (p.length - 1), i = Math.min(p.length - 2, Math.floor(q)), k = q - i; return [p[i][0] + (p[i + 1][0] - p[i][0]) * k, p[i][1] + (p[i + 1][1] - p[i][1]) * k]; };

interface Node { to: number; x: number; y: number; face: Actor; pics: Actor[]; dots: Actor[]; label: Actor[]; worth: Actor | null; leaf: Actor | null; shown: boolean }
interface Line { to: number; path: P[]; segs: Actor[]; tip: Actor; next: number }
interface Grain { a: Actor; path: P[]; t: number; dir: 1 | -1; gold: boolean; to: number; speed: number }
interface Word { text: string; who?: string; icon?: string; next?: () => void }

export function woodScene(ctx: Ctx): void {
  const s = new Stage(ctx), L = s.lang, t = (line: string, ...v: (string | number)[]): string => say(line, L, ...v), base = s.sheet;
  const K = kept(ctx) ?? fresh(1 + Math.floor(ctx.random.next() * 1e6)), w = K.w, quiet = K.ended;
  clear(ctx, 'soil'); ctx.platform.mayLeave(true); ctx.audio.music(null, { fade: 1 }); ctx.audio.loop('earth', { volume: 0.22, rate: 0.7 });
  const nameOf = (to: number): string => t(to < 10 ? TREE[to] : PLACE[to - 10]), num = (v: number): string => String(Math.round(v * 10) / 10), whole = (v: number): string => String(Math.floor(v));
  const once = (key: string): boolean => { if (K.told.includes(key)) return false; K.told.push(key); return true; };

  // ───────── The picture ─────────

  const bg = s.pic('soil', 0, 0, Z.back); bg.onTap(() => { if (!grab && s.depth === 0 && s.calm <= 0 && sel >= 0) { sel = -1; show(); } });
  const rain = !quiet ? w.hour > FIRST && Math.floor(w.hour / 24) % 3 === 2 : Math.floor(Date.now() / 864e5) % 3 === 0;
  if (rain) { ctx.audio.loop('rain', { volume: 0.12, rate: 0.8 }); for (let i = 0; i < 8; i++) { const a = s.pic('drops', -270 + (i % 4) * 180, 400 + Math.floor(i / 4) * 300, Z.veil + 0.5); a.alpha = 0.5; ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { a.y -= dt * 300; if (a.y < 250) a.y += 600; } }); } }
  // Eight strips of dark over the trees; a living sapling takes its strip away.
  const dark = TREES.map((_x, i) => { const b = s.box(treeX(i), 522, 89, 238, '#070a08', Z.veil); return b; });
  const rays = TREES.map((_x, i) => s.pic('ray', treeX(i) + 6, 522, Z.ray)), small = TREES.map((_x, i) => s.pic(w.saplings[i] ? 'sapling' : 'shoot', treeX(i) + (i % 2 ? -26 : 27), EARTH + 32, Z.ray + 0.5, 1.1));
  const heart = s.pic('heart', HEART[0], HEART[1], Z.place, 1);

  const nodes: Node[] = [];
  const label = (x: number, y: number, rows: [string, string][], width: number): Actor[] => { const all: Actor[] = [s.plate('name', x, y, width, rows.length * 34 + 4, Z.label)]; rows.forEach(([icon, text], i) => { const yy = y + ((rows.length - 1) / 2 - i) * 33; all.push(s.pic(icon, x - width / 2 + 18, yy, Z.label + 1, icon === 'drop' ? 1.05 : 0.46)); all.push(s.text(x + 13, yy, text, 28, icon === 'drop' ? GOLD : CREAM, Z.label + 1, { width: width - 24, max: 1 }).actor); }); return all; };
  for (let i = 0; i < 8; i++) {
    const x = treeX(i), end = rootEnd(i), len = EARTH - end, pics = [s.pic('root' + i, x, EARTH - (len + 60) / 2 + 4, Z.root)], tag = label(x, end - 66, quiet ? [] : [['drop', num(price(w, i))], ['net', String(cellsOf(i))]], 86);
    if (quiet) tag[0].visible = false;
    const leaf = s.pic('leaf', x + 24, end + 30, Z.label + 2, 1.15); leaf.visible = false;
    const face = s.box(x, end - 12, 86, 172, '#1c110e', Z.root - 0.5); face.alpha = 0.02;
    nodes.push({ to: i, x: x, y: end, face: face, pics: pics, dots: [], label: tag, worth: tag[2] ?? null, leaf: leaf, shown: true });
  }
  SPOTS.forEach(([x, y], i) => {
    const pics = [s.pic('place' + i, x, y, Z.place, 1.16)], dots = GRAINS.map(([a, b]) => s.pic('bit', x + a * 1.16, y - b * 1.16, Z.dot, 1.2)), tag = quiet ? [] : label(x, y - 58, [['net', String(PLACES[i].cells)]], 76);
    const face = s.box(x, y - 8, 168, 122, '#1c110e', Z.place - 0.5); face.alpha = 0.02;
    nodes.push({ to: 10 + i, x: x, y: y, face: face, pics: pics, dots: dots, label: tag, worth: null, leaf: null, shown: true });
  });
  for (const n of nodes) for (const d of n.dots) d.state.k = d.scaleX;
  const node = (to: number): Node => nodes.find((n) => n.to === to)!;
  const ring = s.plate('lit', 0, 0, 176, 118, Z.root - 0.4); ring.visible = false;
  const finger = s.pic('finger', 0, 0, Z.top, 0.9); finger.visible = false;
  /** During the first steps only what is needed is there. */
  const sight = (to: number): boolean => quiet || (inSight(w, to) && (K.step >= 4 || to === 0 || to === 10 || (to === 1 && K.step >= 2) || (to === 11 && K.step >= 3)));
  const veilOf = (i: number): number => (w.saplings[i] ? 0 : sight(i) ? 0.5 : 0.76);
  const reveal = (n: Node, on: boolean, soft = true): void => {
    if (n.shown === on) return; n.shown = on; n.face.visible = on;
    const all = [...n.pics, ...n.dots, ...n.label]; for (const a of all) a.visible = on;
    if (on && soft) void s.run(0.9, (k) => { for (const a of [...n.pics, ...n.label]) a.alpha = k; }).then(() => paintNodes());
  };

  // ───────── What a look at the net tells ─────────

  let rate = { sugar: 0, taken: PLACES.map(() => 0), sold: TREES.map(() => 0) };
  const measure = (): void => { if (quiet) { rate = { sugar: 0, taken: PLACES.map(() => 9), sold: TREES.map(() => 11) }; return; } const c = copy(w), f = pass(c, 0.25, [], true); rate = { sugar: f.sugar * 4, taken: f.taken.map((v) => v * 4), sold: f.sold.map((v) => v * 4) }; };
  function paintNodes(view: Wood = w): void {
    for (const n of nodes) {
      if (!n.shown) continue;
      if (n.to < 10) {
        const h = quiet ? 0.2 : view.hunger[n.to], fat = 1.16 - 0.42 * h; n.pics[0].scaleX = fat; n.pics[0].alpha = 0.72 + 0.28 * (1 - h);
        if (n.worth) { const p = num(price(view, n.to)); if (n.worth.state.p !== p) { n.worth.state.p = p; n.worth.setText(p); } }
        if (n.leaf) n.leaf.visible = w.sick.some((q) => q.tree === n.to);
      } else { const k = quiet ? 1 : view.left[n.to - 10] / PLACES[n.to - 10].full; n.dots.forEach((d, i) => { const v = clamp(k * 12 - (11 - i), 0, 1); d.visible = v > 0.05; d.scaleX = d.scaleY = (d.state.k as number) * (0.5 + 0.5 * v); }); n.pics[0].alpha = 0.62 + 0.38 * Math.min(1, k * 2); }
    }
  }

  // ───────── Threads ─────────

  let lines: Line[] = [], grab: Line | null = null; const grains: Grain[] = [];
  const spin = (path: P[], i: number): number => { const [a, b] = path[i], [c, d] = path[i + 1]; return (Math.atan2(d - b, c - a) * 180) / Math.PI; };
  function weave(): void {
    const below = s.sheet; s.sheet = base;
    for (const th of w.threads) if (!lines.some((l) => l.to === th.to)) { const path = way(th.to), segs = path.slice(0, -1).map((p, i) => { const q = path[i + 1], a = s.pic('thread', (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, Z.thread); a.scaleX = a.scaleX * (Math.hypot(q[0] - p[0], q[1] - p[1]) / 27); a.angle = spin(path, i); a.visible = false; return a; }); lines.push({ to: th.to, path: path, segs: segs, tip: s.pic('tip', HEART[0], HEART[1], Z.top - 2), next: 0 }); }
    s.sheet = below;
    for (const l of lines.slice()) if (!threadTo(w, l.to)) { lines = lines.filter((x) => x !== l); l.tip.kill(); const n = l.segs.length; void s.run(0.45, (k) => l.segs.forEach((a, i) => { if (a.alive) a.visible = a.visible && i < n * (1 - k); })).then(() => l.segs.forEach((a) => a.alive && a.kill())); for (const g of grains.slice()) if (g.path === l.path) { g.a.kill(); grains.splice(grains.indexOf(g), 1); } if (grab === l) grab = null; }
    stretch();
  }
  function stretch(): void { for (const l of lines) { const th = threadTo(w, l.to)!, n = l.segs.length * th.grown; l.segs.forEach((a, i) => { a.visible = i < n; a.alpha = th.grown < 1 ? 0.75 : 1; }); l.tip.visible = th.grown < 1; const [x, y] = at(l.path, Math.max(0.12, th.grown)); l.tip.x = x; l.tip.y = y; } }
  const send = (l: Line, gold: boolean, dir: 1 | -1): void => { if (grains.length > 70) return; const [x, y] = at(l.path, dir > 0 ? 0 : 1), below = s.sheet; s.sheet = base; const a = s.pic(gold ? 'drop' : 'bit', x, y, Z.grain, gold ? 1.3 : 1.35); s.sheet = below; grains.push({ a: a, path: l.path, t: dir > 0 ? 0 : 1, dir: dir, gold: gold, to: l.to, speed: 118 / (l.path.length * 23) }); };
  let lastDrop = 0, lastBead = 0;
  function roll(dt: number): void {
    lastDrop += dt; lastBead += dt;
    for (const l of lines) { const th = threadTo(w, l.to)!; if (th.grown < 1 || K.step < 1) continue; const r = l.to < 10 ? rate.sold[l.to] : rate.taken[l.to - 10]; if (r < 0.4) continue; l.next -= dt; if (l.next > 0) continue; l.next = clamp(15 / r, 0.3, 3); send(l, false, l.to < 10 ? 1 : -1); }
    for (const g of grains.slice()) {
      g.t += g.dir * g.speed * dt; const [x, y] = at(g.path, g.t); g.a.x = x; g.a.y = y;
      if (g.t >= 0 && g.t <= 1) continue;
      g.a.kill(); grains.splice(grains.indexOf(g), 1); const l = lines.find((q) => q.path === g.path);
      if (g.dir > 0) { if (l) send(l, true, -1); if (lastBead > 0.5) { lastBead = 0; hear(ctx, 'bead', { volume: 0.12, rate: 0.9 + (g.to % 4) * 0.08 }); } }
      else if (g.gold) { beat = 1; if (lastDrop > 0.45) { lastDrop = 0; hear(ctx, 'drop', { volume: 0.26, rate: 0.62 + (quiet ? 1 + (g.to % 5) * 0.12 : price(w, g.to)) * 0.42 }); } if (K.step === 1) go(2); }
    }
  }

  // ───────── The first steps ─────────

  function go(step: number): void {
    if (K.step >= step) return; K.step = step;
    if (step === 2) sel = -1;
    refresh(); keep(ctx, K);
  }
  /** Where the hand points while there is something to learn. */
  function pointAt(): P | null {
    if (quiet || s.depth || queue.length) return null;
    if (K.step === 0) { const l = lines.find((q) => q.to === 10); return l && !grab ? [l.tip.x, l.tip.y] : null; }
    if (K.step === 2) return sel === 1 ? [232, -472] : [treeX(1), rootEnd(1) - 30];
    if (K.step === 3) return sel === 11 ? [232, -472] : SPOTS[1];
    if (K.step === 4 && w.sugar >= cellPrice(w)) return [-238, -600];
    return null;
  }

  // ───────── The card, the buttons, what is said ─────────

  let sel = -1, card = new Sheet(), row = new Sheet(), hud = new Sheet(), num1: Actor | null = null, num2: Actor | null = null, num3: Actor | null = null, num4: Actor | null = null, beat = 0;
  const queue: Word[] = [];
  const into = (sheet: Sheet, fn: () => void): Sheet => { const below = s.sheet; s.sheet = sheet; fn(); s.sheet = below; return sheet; };
  const tell = (text: string, o: Omit<Word, 'text'> = {}, now = false): void => { queue.push({ text: text, ...o }); if (now) sel = -1; show(); };
  const treeSays = (i: number, text: string): void => tell(t(text), { who: t(TREE[i]) });
  const hint = (): string => (quiet ? (once('listen') ? t(W.listenHint) : '') : K.step === 0 ? t(W.hold) : K.step === 1 ? t(W.rolls) : K.step === 2 ? t(W.tapHazel) : K.step === 3 ? t(W.tapHole) : K.step === 4 ? t(W.tapLonger) : '');
  const CY = -458;
  function show(): void {
    if (s.depth) return;
    const focus = s.where(); card.kill(); ring.visible = sel >= 0;
    if (sel >= 0) { const n = node(sel); ring.x = n.x; ring.y = sel < 10 ? n.y - 10 : n.y - 10; ring.scaleX = sel < 10 ? 0.53 : 1.02; ring.scaleY = sel < 10 ? 1.55 : 1.12; }
    card = into(new Sheet(), () => {
      if (sel >= 0 && !quiet) { nodeCard(sel); return; }
      const m = queue[0], line = m ? m.text : hint(); if (!line) return;
      const face = s.plate('card', 0, CY, 696, 148, Z.card), x = m?.icon ? 44 : 0, wide = m?.icon ? 540 : 630;
      if (m?.icon) s.pic(m.icon, -292, CY, Z.card + 1, 1.1);
      if (m?.who) s.print(x, CY + 48, m.who, 30, GOLD, Z.card + 1, 500);
      s.text(x, m?.who ? CY - 16 : CY, line, 30, CREAM, Z.card + 1, { width: wide, max: m?.who ? 2 : 3 });
      if (m) { s.pic('back', 318, CY - 48, Z.card + 1, 0.42).scaleX *= -1; s.press([face], 696, 148, 'word', () => { if (queue[0] !== m) return; queue.shift(); show(); m.next?.(); }, { first: true }); }
    });
    buttons(); if (focus) s.focus(focus);
  }
  function nodeCard(to: number): void {
    const th = threadTo(w, to), short = cellsOf(to) - free(w), tree = to < 10, ill = tree ? w.sick.find((q) => q.tree === to) : undefined;
    s.plate('card', 0, CY, 696, 148, Z.card);
    const text = tree ? (ill ? t(W.yellowNow, Math.ceil(TREES[to].buys * 10 - ill.fed), Math.max(1, Math.ceil(ill.until - w.hour))) : t(W.treeNow, num(price(w, to)), TREES[to].buys, t(w.hunger[to] > 0.66 ? W.hungry : w.hunger[to] > 0.3 ? W.so : W.full))) : t(to === 14 ? W.antler : W.placeNow, Math.round(w.left[to - 10]), PLACES[to - 10].full, num(flow(w, to - 10)), num(PLACES[to - 10].refill));
    s.print(-112, CY + 47, nameOf(to), 34, GOLD, Z.card + 1, 420); s.text(-112, CY - 20, K.step === 2 && to === 1 ? t(W.joinHazel) : text, 26, CREAM, Z.card + 1, { width: 430, max: 3 });
    if (th) s.button(230, CY, 210, 108, t(W.letGo), Z.card + 1, 'let-go', () => drop(to), { size: 34, first: true });
    else s.button(230, CY, 210, 108, short > 0 ? t(W.need, short) : t(W.connect), Z.card + 1, 'connect', () => join(to), { look: short > 0 ? 'dull' : 'primary', size: 34, first: true });
  }
  /** A button with what it costs. */
  const priced = (x: number, wide: number, line: string, cost: number, tag: string, fn: () => void): void => { const can = w.sugar >= cost, y = -588; s.button(x, y, wide, 98, '', Z.card, tag, fn, { look: can ? 'primary' : 'dull' }); s.print(x, y + 20, line, 29, can ? '#2a1810' : '#c9ab88', Z.card + 1, wide - 16); s.pic('drop', x - 36, y - 22, Z.card + 1, 1.1); s.text(x + 14, y - 22, String(cost), 29, can ? '#2a1810' : '#c9ab88', Z.card + 1, { width: 110, max: 1 }); };
  const young = (): boolean => w.hour >= 5 || w.cells >= 10;
  let sign = '';
  const signOf = (): string => [sel, w.sugar >= cellPrice(w), w.cells, sel >= 0 && sel < 8 ? w.sugar >= saplingPrice(w, sel) : 0, K.step, young(), queue.length].join();
  function buttons(): void {
    row.kill(); sign = signOf(); if (quiet) return;
    row = into(new Sheet(), () => {
      const tree = sel >= 0 && sel < 8 && !w.saplings[sel] && young() && K.step >= 5, seer = w.cells >= 7 && K.step >= 5;
      if (K.step >= 4) priced(tree || seer ? -238 : 0, tree || seer ? 216 : 440, t(W.longer), cellPrice(w), 'longer', grow);
      if (tree) priced(0, 240, t(W.raise), saplingPrice(w, sel), 'raise', () => feed(sel));
      if (seer) s.button(tree ? 238 : 122, -588, tree ? 216 : 440, 98, t(W.look), Z.card, 'look', peek, { look: 'blue', size: tree ? 28 : 34, icon: tree ? undefined : 'eye' });
    });
  }
  function head(): void {
    hud.kill(); hud = into(new Sheet(), () => {
      s.button(-310, 590, 84, 80, '', Z.hud, 'menu', menu, { icon: 'menu', back: true }); if (quiet) return;
      s.plate('name', -132, 590, 250, 76, Z.hud); s.pic('sugar', -228, 590, Z.hud + 1, 0.86); num1 = s.text(-158, 590, whole(w.sugar), 36, GOLD, Z.hud + 1, { width: 130, max: 1 }).actor; num2 = s.text(-50, 589, '', 25, '#d8b878', Z.hud + 1, { width: 104, max: 1 }).actor;
      num3 = num4 = null; if (K.step < 2) return;
      s.plate('name', 90, 590, 174, 76, Z.hud); s.pic('net', 34, 590, Z.hud + 1, 0.8); num3 = s.text(108, 590, used(w) + '/' + w.cells, 34, CREAM, Z.hud + 1, { width: 110, max: 1 }).actor;
      if (K.step < 5) return; s.plate('name', 266, 590, 164, 76, Z.hud); s.pic('phos', 214, 590, Z.hud + 1, 0.76); num4 = s.text(286, 590, whole(w.stock), 34, '#a8dcf6', Z.hud + 1, { width: 100, max: 1 }).actor;
    });
  }
  function count(): void {
    const put = (a: Actor | null, v: string): void => { if (a?.alive && a.state.v !== v) { a.state.v = v; a.setText(v); } };
    put(num1, whole(w.sugar)); put(num2, rate.sugar >= 0.5 ? '+' + Math.round(rate.sugar) + '/h' : ''); put(num3, used(w) + '/' + w.cells); put(num4, whole(w.stock));
    if (sign !== signOf() && s.depth === 0) buttons();
  }
  function refresh(): void {
    for (const n of nodes) reveal(n, sight(n.to));
    dark.forEach((d, i) => { const to = veilOf(i), from = d.alpha; if (Math.abs(to - from) > 0.01) void s.run(1.4, (k) => { d.alpha = from + (to - from) * k; }); });
    measure(); weave(); paintNodes(); head(); count(); show();
  }

  // ───────── Doing ─────────

  function join(to: number): void {
    if (threadTo(w, to)) return;
    if (!connect(w, to)) { hear(ctx, 'nope', { volume: 0.4 }); sel = -1; tell(t(W.noCells, cellsOf(to) - free(w)) + (once('letgo') ? '\n' + t(W.tapLetGo) : ''), {}, true); return; }
    hear(ctx, 'grow', { volume: 0.35 }); peekOff(); measure(); weave();
    if (K.step === 2 && to === 1) { sel = -1; go(3); } else if (K.step === 3 && to === 11) { sel = -1; go(4); } else { head(); show(); }
    keep(ctx, K);
  }
  function drop(to: number): void { letGo(w, to); hear(ctx, 'reel', { volume: 0.35 }); peekOff(); measure(); weave(); show(); keep(ctx, K); }
  function grow(): void {
    const k = cheapest(w), rich = k >= 0 && w.sugar >= saplingPrice(w, k), before = nodes.map((n) => sight(n.to));
    if (!longer(w)) { hear(ctx, 'nope', { volume: 0.4 }); tell(t(W.poor, Math.ceil(cellPrice(w) - w.sugar)), {}, true); return; }
    hear(ctx, 'rise', { volume: 0.4 }); beat = 1.6; if (K.step === 4) K.step = 5;
    const news = nodes.filter((n, i) => !before[i] && sight(n.to)); if (rich && ++K.onLength === 3) treeSays(7, OAK_HINT);
    refresh(); keep(ctx, K);
    if (news.length && w.cells > 5) { sel = -1; tell(t(W.newTree, news.map((n) => nameOf(n.to)).join(t(W.comma)))); for (const n of news) if (n.to < 10 && once('hello' + n.to)) treeSays(n.to, TALK[n.to].hello); }
  }
  function feed(i: number): void {
    if (!raise(w, i)) { hear(ctx, 'nope', { volume: 0.4 }); tell(t(W.poor, Math.ceil(saplingPrice(w, i) - w.sugar)), {}, true); return; }
    K.onLength = 0; hear(ctx, 'sapling', { volume: 0.5 }); sel = -1; lit(i, true); const n = w.saplings.filter(Boolean).length;
    ctx.platform.event('sapling', { tree: i, count: n, day: Math.floor(w.hour / 24) }); keep(ctx, K);
    refresh(); if (n === 8) { w.sick = []; K.ended = true; keep(ctx, K); void s.run(2.6, () => undefined).then(() => ctx.goto('end')); return; }
    tell(t(SMALL[n - 1]), { icon: 'sapling' }); treeSays(i, TALK[i].raised);
  }
  function lit(i: number, soft: boolean): void { small[i].setImage('sapling'); const up = (k: number): void => { rays[i].alpha = k; small[i].alpha = 0.5 + 0.5 * k; small[i].scaleY = Math.abs(small[i].scaleX) * (0.4 + 0.6 * k); }; if (soft) void s.run(1.6, (k) => up(easeOut(k))); else up(1); }
  let peeking = false; const peekOff = (): void => { if (peeking) { peeking = false; paintNodes(); } };
  function peek(): void {
    if (K.step < 5 || quiet || s.depth) return;
    const f = ahead(w, 6), v = Math.round(f.sugar), last = K.lookLast, empty = PLACES.map((_p, i) => i).filter((i) => threadTo(w, 10 + i) && f.wood.left[i] < PLACES[i].full * 0.2);
    K.lookLast = v; sel = -1; queue.length = 0; hear(ctx, 'page', { volume: 0.25 }); peeking = true; paintNodes(f.wood);
    tell(t(W.ahead, v) + (last && v - last >= 2 ? t(W.more, v - last) : last && last - v >= 2 ? t(W.less, last - v) : '') + (empty.length ? t(W.runsOut, empty.slice(0, 2).map((i) => nameOf(10 + i)).join(t(W.comma))) : ''), { icon: 'eye', next: peekOff });
  }
  function menu(): void {
    const close = s.open((shut) => {
      s.plate('veil', 0, 0, 724, 1284, Z.over); s.pic('moon', 0, 420, Z.over + 1, 1.5); s.print(0, 300, t(W.menu), 58, CREAM, Z.over + 1, 640);
      w.saplings.forEach((on, i) => { s.pic(on ? 'sapling' : 'shoot', treeX(i), 170, Z.over + 1, 1.2).alpha = on ? 1 : 0.6; });
      s.button(0, 20, 460, 108, t(W.resume), Z.over + 1, 'resume', shut, { look: 'primary', size: 42, first: true, back: true });
      s.button(0, -120, 460, 100, t(W.letters), Z.over + 1, 'letters', () => { keep(ctx, K); ctx.goto('letters', { from: 'wood' }); }, { icon: 'letter', size: 34 });
      s.button(0, -248, 460, 100, t(W.quit), Z.over + 1, 'quit', () => { keep(ctx, K); ctx.goto('title'); }, { icon: 'house', size: 34 });
    }, () => show()); void close;
  }

  // ───────── Time ─────────

  function hearAbout(events: Event[]): void {
    for (const e of events) {
      if (e.kind === 'yellow') { hear(ctx, 'leaf', { volume: 0.5 }); tell(t(e.trees.length > 1 ? W.yellow : W.yellowOne, nameOf(e.trees[0])), { icon: 'leaf' }, true); }
      else if (e.kind === 'saved') { hear(ctx, 'sapling', { volume: 0.4 }); tell(t(W.saved, nameOf(e.tree)), { icon: 'leaf' }); treeSays(e.tree, TALK[e.tree].saved); }
      else if (e.kind === 'lost') tell(t(W.lost, nameOf(e.tree)), { icon: 'leaf' });
      else if (e.kind === 'empty') tell(t(W.nearly, nameOf(10 + e.place)), { icon: 'phos' });
    }
  }
  function letters(): void {
    const due = Math.min(NEWS.length, w.hour < FIRST ? Math.floor(w.hour / 4) : 4 + Math.floor((w.hour - FIRST) / 24));
    if (due > K.letters) { K.letters = due; hear(ctx, 'page', { volume: 0.3 }); tell(t(NEWS[due - 1]), { icon: 'letter' }); }
  }
  /** What went on while nobody looked. */
  function away(hours: number): void {
    const was = w.left.slice(), ev: Event[] = [], f = pass(w, hours, ev), low = PLACES.map((_p, i) => i).filter((i) => threadTo(w, 10 + i) && w.left[i] < PLACES[i].full * 0.3), high = PLACES.map((_p, i) => i).filter((i) => inSight(w, 10 + i) && w.left[i] > PLACES[i].full * 0.9 && was[i] < PLACES[i].full * 0.8);
    queue.length = 0; sel = -1; const list = (a: number[]): string => a.slice(0, 3).map((i) => nameOf(10 + i)).join(t(W.comma));
    tell(t(W.back, Math.round(f.sugar)) + (low.length ? '\n' + t(W.backEmpty, list(low)) : high.length ? '\n' + t(W.backFull, list(high)) : ''), { icon: 'sugar' });
    hearAbout(ev.filter((e) => e.kind !== 'empty'));
  }
  let slowTick = 0, saving = 0, idle = 0;
  const tick = (dt: number): void => {
    const now = Date.now(), gap = Math.max(0, (now - K.clock) / 1000); K.clock = now;
    if (quiet) return;
    if (gap > 600 && K.step >= 5) { away(Math.min(MOST, gap / 3600)); refresh(); }
    else if (K.step >= 1) {
      const ev: Event[] = [], before = w.hour, hours = Math.min(gap, 600) * pace(w.hour); acc += hours; if (acc > 0.004) { pass(w, acc, ev, K.step < 5); acc = 0; }
      if (ev.length) { hearAbout(ev); refresh(); }
      if (before < FIRST && w.hour >= FIRST) tell(t(W.slow), { icon: 'moon' });
    }
    if (ctx.input.pointer.pressed || ctx.input.device !== 'touch') w.seen = w.hour;
    slowTick += dt; saving += dt; idle = queue.length || sel >= 0 || s.depth ? 0 : idle + dt;
    if (slowTick > 1) {
      slowTick = 0; measure(); if (!peeking) paintNodes(); if (sel >= 0 && K.step >= 5 && !s.where()) redraw(); if (K.step >= 5) letters();
      const day = Math.floor(w.hour / 24); if (day >= 2 && K.hintDay !== day && PLACES.filter((p, i) => threadTo(w, 10 + i) && w.left[i] < p.full * 0.2).length > 1) { K.hintDay = day; treeSays(0, BIRCH_HINT); }
      const mine = w.threads.filter((q) => q.to < 10); if (K.step >= 5 && mine.length > 2 && w.threads.every((q) => q.grown >= 1) && mine.every((q) => w.hunger[q.to] < 0.2) && !fed) { fed = true; tell(t(W.everyone)); }
      if (idle > 40 && K.step >= 5) { idle = 0; const all = TREES.map((_x, i) => i).filter((i) => sight(i) && !said.has(i)); if (all.length) { const i = all[Math.floor(ctx.random.next() * all.length)]; said.add(i); treeSays(i, TALK[i].chat); } }
    }
    if (saving > 5) { saving = 0; keep(ctx, K); }
  };
  let acc = 0, fed = false; const said = new Set<number>();
  /** The numbers of an open card move on by themselves. */
  let shownAt = ''; function redraw(): void { const now = sel < 10 ? num(price(w, sel)) : String(Math.round(w.left[sel - 10])); if (now !== shownAt) { shownAt = now; show(); } }

  // ───────── Fingers ─────────

  let from = -2, moved = false; const rope = Array.from({ length: 16 }, () => { const a = s.pic('sprout', 0, 0, Z.top - 3); a.visible = false; return a; });
  const near = (x: number, y: number): Node | undefined => nodes.filter((n) => n.shown).map((n) => ({ n: n, d: n.to < 10 ? Math.hypot((n.x - x) * 1.2, (n.y - 10 - y) * 0.8) : Math.hypot((n.x - x) * 0.8, n.y - y) })).filter((q) => q.d < 82).sort((a, b) => a.d - b.d)[0]?.n;
  const push = (l: Line, dt: number): void => { const th = threadTo(w, l.to); if (!th) return; const was = th.grown; th.grown = Math.min(1, th.grown + dt / (cellsOf(l.to) * 1.15)); if (Math.floor(was * 6) !== Math.floor(th.grown * 6)) hear(ctx, 'dig', { volume: 0.22, rate: 0.9 + th.grown * 0.3 }); stretch(); if (th.grown >= 1) { grab = null; hear(ctx, 'bead', { volume: 0.4 }); measure(); l.next = 0; if (K.step === 0) go(1); else show(); keep(ctx, K); } };
  const fingers = (dt: number): void => {
    const p = ctx.input.pointer, open = s.depth === 0;
    if (open && !quiet) {
      if (p.pressed) { grab = lines.filter((l) => l.tip.visible).map((l) => ({ l: l, d: Math.hypot(l.tip.x - p.x, l.tip.y - p.y) })).filter((q) => q.d < 80).sort((a, b) => a.d - b.d)[0]?.l ?? null; moved = false; from = -2; if (!grab && K.step >= 2 && p.y > -380) { if (Math.hypot(p.x - HEART[0], p.y - HEART[1]) < 58) from = -1; else { const n = near(p.x, p.y); if (n && threadTo(w, n.to)) from = n.to; } } }
      const first = lines.find((l) => l.tip.visible), held = ctx.input.down('push') && first ? first : p.down ? grab : null; if (held) push(held, dt);
      if (p.down && from > -2) { const [a, b] = from < 0 ? HEART : endOf(from); if (Math.hypot(p.x - a, p.y - b) > 50) moved = true; rope.forEach((r, i) => { const k = (i + 0.5) / 16; r.visible = moved; r.x = a + (p.x - a) * k; r.y = b + (p.y - b) * k; r.angle = (Math.atan2(p.y - b, p.x - a) * 180) / Math.PI; r.scaleX = Math.max(0.2, Math.hypot(p.x - a, p.y - b) / 16 / 30); }); }
      else if (from > -2) { rope.forEach((r) => { r.visible = false; }); if (moved) { if (from < 0) { const n = near(p.x, p.y); if (n) { sel = n.to; if (!threadTo(w, n.to)) join(n.to); else show(); } } else if (Math.hypot(p.x - HEART[0], p.y - HEART[1]) < 90) { sel = from; drop(from); } } from = -2; }
      if (!p.down && !ctx.input.down('push')) grab = null;
      if (ctx.input.pressed('look')) peek();
    }
    const h = pointAt(); finger.visible = !!h; if (h) { clock += dt; const k = (clock % 1.6) / 1.6, down = k < 0.35 ? k / 0.35 : k < 0.7 ? 1 : (1 - k) / 0.3; finger.x = h[0] + 26; finger.y = h[1] - 62 - (1 - easeOut(clamp(down, 0, 1))) * 26; }
    beat = Math.max(0, beat - dt * 2.2); heart.scaleX = heart.scaleY = 1 + 0.07 * beat;
  };
  let clock = 0;

  for (const n of nodes) { const wide = n.to < 10 ? 86 : 168; s.press([n.face], wide, n.to < 10 ? 172 : 122, (n.to < 10 ? 'tree-' : 'place-') + (n.to % 10), () => { if (moved) return; peekOff(); if (quiet) { if (n.to < 10) { const T = TALK[n.to], all = [T.chat, T.raised, T.hello, T.saved]; queue.length = 0; treeSays(n.to, all[Math.floor(ctx.random.next() * 4)]); } return; } if (sel === n.to && ctx.input.device !== 'touch') { if (threadTo(w, n.to)) drop(n.to); else join(n.to); return; } hear(ctx, 'tap', { volume: 0.3 }); sel = n.to; show(); }, { quiet: true }); }
  for (const n of nodes) reveal(n, sight(n.to), false);
  dark.forEach((d, i) => { d.alpha = veilOf(i); }); TREES.forEach((_x, i) => { if (w.saplings[i]) lit(i, false); else { rays[i].alpha = 0; small[i].alpha = 0.8; } });
  if (quiet) { w.threads = [...TREES.map((_x, i) => ({ to: i, grown: 1 })), ...PLACE_AT.map((_x, i) => ({ to: 10 + i, grown: 1 }))]; }
  ctx.platform.event('level_start', { level: 1 });
  refresh();
  ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { tick(dt); roll(dt); fingers(dt); count(); } });
}
