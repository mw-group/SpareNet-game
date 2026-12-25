// Title, the calls, the table with the map, training, the wall of tracks, the neighbours and the snow days.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare, put, trace } from './art';
import { CALLS, corners, HY, open, plan, VX, type Call, type Node } from './city';
import { MapView } from './map';
import { EVENT, job, type Mode } from './play';
import { saltDone, wish, WISH } from './run';
import { helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { FRAME, keep, memory, points } from './store';
import { Panel } from './ui';
import { FIT } from './view';
import { langOf, TEXT } from './words';

const lay = (ctx: Ctx, bg: string): void => { prepare(ctx, [bg]); ctx.platform.mayLeave(true); ctx.audio.loop('garage', { volume: 0.45 }); ctx.world.spawn({ x: 0, y: 0, image: bg, layer: -20 }); };
const head = (ctx: Ctx, p: Panel, title: string, back: () => void, line = ''): void => { p.button(-566, 304, 108, 84, 'side', back, '←', 44); p.back = back; const t = p.text(-478, 304, title, 48, { font: 'title', align: 'left', fit: 460 }); p.plate(t.x, 304, t.width + 48, 80, 'slip', 1); if (line) { const l = p.text(612, 304, line, 30, { align: 'right', fit: 560 }); p.plate(l.x, 304, l.width + 40, 60, 'slip', 1); } };
export class Title {
  private panel: Panel; private over: Panel | null = null;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], m = memory(ctx); lay(ctx, 'poster'); const p = (this.panel = new Panel(ctx, 40, 0.2)), t = p.text(0, 226, w.title, lang === 'en' ? 132 : 124, { font: 'title', color: '#fff6e2', fit: 1060, outline: { color: PAL.black, width: 16 } }, 6); t.angle = 3; const s = p.text(6, 218, w.title, lang === 'en' ? 132 : 124, { font: 'title', color: PAL.red, fit: 1060, outline: { color: PAL.black, width: 16 } }, 5); s.angle = 3; const l = p.text(0, 116, w.line, 32, { fit: 1000 }); p.plate(0, 116, l.width + 50, 62, 'slip', 1);
    const first = !m.done && !m.tries.story0, go = (): void => { if (m.done < 12) ctx.goto('route', { mode: 'story', n: m.done }); else ctx.goto('calls'); }; p.button(first ? -90 : 0, -286, 400, 112, 'main', go, first ? w.start : w.go, 50); const help = (): void => { this.over = helpSheet(ctx, () => { this.over = null; }); }; p.button(first ? 250 : 360, -286, 260, 96, 'side', help, w.help, 36); if (!first) p.button(-360, -286, 260, 96, 'side', () => ctx.goto('calls'), w.calls, 32);
  }
  update(dt: number): void { if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
/** A name in one line if it fits, else in two. */
const name = (p: Panel, x: number, y: number, t: string, color: string): Actor => { const a = p.text(x, y, t, 31, { color }); if (a.width <= 176) return a; p.drop(a); const b = p.text(x, y, t, 26, { color, width: 180 }); if (b.height > 62) b.scaleX = b.scaleY = 62 / b.height; return b; };
const grid = (ctx: Ctx, p: Panel, done: (i: number) => string, open: (i: number) => boolean, now: number, go: (i: number) => void): void => { const w = TEXT[langOf(ctx)]; prepare(ctx, ['star', ...EVENT]); for (let i = 0; i < 12; i++) { const x = -459 + (i % 4) * 306, y = 172 - Math.floor(i / 4) * 142, on = open(i), k = i === now; if (!on) { p.plate(x, y, 290, 128, 'off', 2); p.text(x, y, `${i + 1}`, 44, { color: '#7d8078' }); continue; } const b = p.button(x, y, 290, 128, k ? 'main' : 'card', () => go(i)), c = k ? '#fffaf0' : PAL.black; b.parts.push(p.picture(x - 94, y, EVENT[i], 92, 92, 5), p.text(x + 46, y + 42, `${i + 1}`, 27, { color: c }), name(p, x + 46, y + 3, w.list[i][0], c)); const d = done(i); if (d) b.parts.push(p.text(x + 46, y - 44, d, 26, { color: k ? c : '#8a5f00', fit: 170 })); if (k) p.first = p.buttons.length - 1; } };
export class Calls {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)), n = points(m); lay(ctx, 'garage'); head(ctx, p, w.calls, () => ctx.goto('title')); grid(ctx, p, (i) => (m.best[i] ? `${Math.round(m.best[i].time)}s  ${Math.round(m.best[i].gold * 100)}%` : ''), (i) => i <= m.done, m.done, (i) => ctx.goto('route', { mode: 'story', n: i }));
    const no = (): void => { hear(ctx, 'no'); const t = p.text(150, -210, w.closed, 28, { fit: 900 }, 9); p.plate(150, -210, t.width + 36, 54, 'side', 8); }, free = m.done >= 12; p.button(-459, -290, 290, 96, n > 0 ? 'on' : 'side', () => ctx.goto('train'), n > 0 ? `${w.train}  +${n}` : w.train, 36); p.button(-153, -290, 290, 96, 'side', () => ctx.goto('wall'), w.wall, 34); p.button(153, -290, 290, 96, free ? 'side' : 'off', () => (free ? ctx.goto('wish') : no()), w.more, 34); p.button(459, -290, 290, 96, free ? 'side' : 'off', () => (free ? ctx.goto('snow') : no()), w.snow, 34);
  }
  update(dt: number): void { this.panel.update(dt); }
}
export class Snow {
  private panel: Panel;
  constructor(ctx: Ctx) { const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'office'); head(ctx, p, w.snow, () => ctx.goto('calls')); let now = 0; while (now < 12 && m.snow[now]) now++; grid(ctx, p, (i) => (m.snow[i] ? `${m.snow[i]}s` : ''), (i) => i <= now, now, (i) => ctx.goto('route', { mode: 'snow', n: i })); const l = p.text(0, -290, w.snowLine, 32, { fit: 1100 }); p.plate(0, -290, l.width + 50, 64, 'slip', 1); }
  update(dt: number): void { this.panel.update(dt); }
}
/** The table: the way is drawn from crossing to crossing, seats are taken, then the bell. */
export class Route {
  private panel: Panel; private over: Panel | null = null; private map: MapView; private route: Node[]; private call: Call; private info: Actor[] = []; private seats: Actor[] = []; private go: Actor | null = null; private task; private pen = false; private w; private seat: number;
  constructor(private ctx: Ctx, private set: { mode: Mode; n: number }) {
    const w = (this.w = TEXT[langOf(ctx)]), m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)), { mode, n } = set, j = job(mode, n), { call, task } = j; this.call = call; this.task = task; lay(ctx, 'office'); const ice = task === 'ice'; this.route = ice ? [[0, 0], ...line([0, 0], call.to)] : (mode === 'story' && n === 0) ? plan(call, 0) : [[0, 0]]; this.seat = task === 'swap' ? 2 : m.seat;
    const back = (): void => ctx.goto(mode === 'story' ? 'calls' : mode); p.button(-586, 304, 88, 84, 'side', back, '←', 44); p.back = back; this.map = new MapView(ctx, p, -226, 0, 1.3, call, this.route, task === 'salt' ? null : call.to, m.skill[0]); VX.forEach((_, i) => { const [x, y] = this.map.xy([i, 5]); p.text(x, y + 35, w.cols[i], 26, { color: '#1f4a43' }, 3.5); }); HY.forEach((_, k) => { const [x, y] = this.map.xy([0, k]); p.text(x - 33, y + 31, w.rows[k], 26, { color: '#1f4a43' }, 3.5); });
    const first = p.buttons.length; if (!ice) for (let i = 0; i < 5; i++) for (let k = 0; k < 6; k++) { const [x, y] = this.map.xy([i, k]), a = p.keep(ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: 11, color: PAL.black }, layer: 22.25 })), c = p.keep(ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: 7, color: PAL.cream }, layer: 22.26 })); p.spot(x, y, 96, 100, () => this.tap([i, k]), [a, c]); }
    const X = 356, title = mode === 'wish' ? w.tasks[task!][0] : w.list[n][0], talk = mode === 'wish' ? w.tasks[task!][1] : w.list[n][1], who = mode === 'wish' ? 3 : w.who[n]; prepare(ctx, [`who${who}`, j.event, 'who2', 'helm0', 'helm1', 'clock']); p.plate(X, 214, 516, 232, 'sheet', 1); p.text(X, 296, mode === 'wish' ? w.at(call.to[0], call.to[1]) : mode === 'snow' ? w.snowCall(n + 1) : w.call(n + 1), 27, { color: '#2f6b5d', fit: 470 }); p.text(X, 254, title, 42, { font: 'title', fit: 470 }); p.picture(X - 178, 160, `who${who}`, 112, 125); const s = p.text(X - 108, 164, talk, 29, { align: 'left', width: 345 }); if (s.height > 118) { const q = 118 / s.height; s.scaleX = s.scaleY = q; s.x = X - 108 + (s.width * q) / 2; }
    p.text(X, 22, w.seatHead, 27, { fit: 460 }); p.plate(X, 22, 300, 44, 'slip', 1); [0, 1, 2].forEach((i) => { const x = X + (i - 1) * 176, on = p.plate(x, -68, 174, 130, 'on', 1), b = p.button(x, -68, 162, 118, 'side', () => { if (task === 'swap') return; this.seat = m.seat = i; keep(ctx); this.sit(); }); b.parts.push(p.picture(x - 34, -46, i === 2 ? 'who2' : 'helm0', 54, i === 2 ? 60 : 54, 5), p.picture(x + 34, -46, i === 1 ? 'who2' : 'helm1', 54, i === 1 ? 60 : 54, 5), p.text(x, -100, w.seat[i], 26, { fit: 154 })); this.seats.push(on); }); this.sit();
    if (!ice && task !== 'salt') p.button(X - 160, -290, 196, 100, 'side', () => { this.route = plan(call, m.skill[0] < 2 ? 14 : 4); hear(ctx, 'pen'); this.renew(); }, w.sue, 32); const g = p.button(ice || task === 'salt' ? X : X + 104, -290, ice || task === 'salt' ? 440 : 308, 108, 'main', () => this.start(), w.roll, 46); this.go = g.parts[0]; p.first = mode === 'story' && n === 0 || ice ? p.buttons.length - 1 : first; this.renew();
  }
  private sit(): void { this.seats.forEach((a, i) => { a.visible = i === this.seat; }); }
  private get ready(): boolean { const e = this.route[this.route.length - 1], { to } = this.call; return this.task === 'salt' ? saltDone(this.route) : e[0] === to[0] && e[1] === to[1]; }
  private start(): void { const { ctx, w } = this; if (!this.ready) { hear(ctx, 'no'); this.renew(this.task === 'salt' ? w.saltLeft(6 - rows(this.route)) : w.not); return; } ctx.goto('ride', { mode: this.set.mode, n: this.set.n, route: this.route, seat: this.seat }); }
  /** A crossing: on the way already, the way is cut there; else it goes on in a straight line. */
  private tap(n: Node, slide = false): void {
    const { ctx } = this, r = this.route, at = r.findIndex((q) => q[0] === n[0] && q[1] === n[1]), last = r[r.length - 1]; if (last[0] === n[0] && last[1] === n[1]) return; if (at >= 0 && (this.task !== 'salt' || at === r.length - 2)) { this.route = r.slice(0, at + 1); hear(ctx, 'pen', { volume: 0.5 }); this.renew(); return; } let more: Node[] = []; if (last[0] === n[0] || last[1] === n[1]) more = line(last, n); else if (!slide) for (const m of [[last[0], n[1]], [n[0], last[1]]] as Node[]) { const l = [...line(last, m), ...line(m, n)]; if (this.free(last, l)) { more = l; break; } }
    if (!more.length || !this.free(last, more)) { if (!slide) hear(ctx, 'no'); return; } this.route = [...r, ...more]; hear(ctx, 'pen'); this.renew();
  }
  /** No fence on it, and never straight back. */
  private free(from: Node, l: Node[]): boolean { const ok = open(this.call), all = [...this.route, ...l]; void from; for (let k = this.route.length; k < all.length; k++) { if (!ok(all[k - 1], all[k])) return false; if (k > 1 && all[k][0] === all[k - 2][0] && all[k][1] === all[k - 2][1]) return false; } return true; }
  private renew(say = ''): void {
    const { panel: p, w, call, route: r, ctx } = this, m = memory(ctx); this.map.route(r, m.skill[0]); for (const a of this.info) p.drop(a); const c = corners(r), min = Math.min(...c.map((q) => q.w)), X = 356, ice = this.task === 'ice'; if (this.go) this.go.alpha = this.ready ? 1 : 0.55; const a = say || (ice ? w.straight : this.task === 'salt' ? w.saltLeft(6 - rows(r)) : !this.ready ? (call.yard ? w.drawYard : w.draw) : `${w.bends(c.length)}${c.length ? `　${w.narrow(min.toFixed(1))}` : ''}`), t = p.text(X, 58, a, 29, { fit: 484, color: say ? PAL.red : PAL.black }, 6); t.y = 66; this.info = [t, p.plate(X, 66, 516, 48, 'slip', 5)]; const l = call.limit ? w.limit(call.limit) : w.free; this.info.push(p.text(X, -162, l, 30, { fit: 480 }, 6), p.plate(X, -162, 516, 48, 'pale', 5)); const seen = [...new Set(c.map((q) => (q.w >= 9.4 ? 0 : q.w >= 7.75 - m.skill[0] * 0.15 + 0.55 ? 1 : 2)))].sort(); seen.forEach((k, i) => { const x = X + (i - (seen.length - 1) / 2) * 172; this.info.push(p.keep(ctx.world.spawn({ x, y: -210, shape: { kind: 'rect', width: 164, height: 38, color: [FIT.wide, FIT.swing, FIT.tight][k], radius: 8 }, layer: 25 })), p.text(x, -210, w.legend[k], 26, { fit: 150, color: k === 1 ? PAL.black : '#ffffff' }, 6)); });
  }
  update(dt: number): void {
    if (this.over) { this.over.update(dt); return; } const { input } = this.ctx, q = input.pointer; if (q.pressed) this.pen = Math.abs(q.x + 226) < 300; else if (!q.down) this.pen = false; if (this.pen && q.down && !q.pressed && this.task !== 'ice') for (let i = 0; i < 5; i++) for (let k = 0; k < 6; k++) { const [x, y] = this.map.xy([i, k]); if (Math.hypot(q.x - x, q.y - y) < 34) this.tap([i, k], true); } this.panel.update(dt);
  }
}
const line = (a: Node, b: Node): Node[] => { const l: Node[] = []; let [x, y] = a; while (x !== b[0] || y !== b[1]) { x += Math.sign(b[0] - x); if (a[0] === b[0]) y += Math.sign(b[1] - y); l.push([x, y]); if (l.length > 12) break; } return l; };
const rows = (r: Node[]): number => HY.filter((_, j) => r.some((n, k) => k > 0 && n[1] === j && r[k - 1][1] === j)).length;
export class Train {
  private panel: Panel;
  constructor(private ctx: Ctx) { lay(ctx, 'garage'); this.panel = this.build(0); }
  private build(at: number): Panel {
    const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 20, 0.2), n = points(m), icon = ['helm1', 'arrow', 'helm0'], again = (i: number): void => { keep(ctx); const k = p.mark >= 0; p.close(); this.panel = this.build(i); if (k) this.panel.mark = Math.min(i, this.panel.buttons.length - 1); }; prepare(ctx, [...icon, 'star', 'who1']); head(ctx, p, w.train, () => ctx.goto('calls'), w.points(n));
    w.skills.forEach(([t, s], i) => { const x = (i - 1) * 400, lv = m.skill[i]; p.plate(x, 34, 376, 420, 'sheet', 1); const a = p.picture(x, 168, icon[i], 100, i === 1 ? 84 : 100); if (i === 1) a.scaleX = -1; p.text(x, 86, t, 40, { font: 'title', fit: 330 }); const q = p.text(x, 22, s, 29, { width: 330 }); if (q.height > 84) q.scaleX = q.scaleY = 84 / q.height; for (let k = 0; k < 4; k++) p.keep(ctx.world.spawn({ x: x + (k - 1.5) * 52, y: -52, shape: { kind: 'circle', radius: 17, color: k < lv ? PAL.red : '#cfcab8' }, layer: 26 })); if (lv) p.button(x - 116, -126, 104, 88, 'side', () => { m.skill[i]--; hear(ctx, 'pen'); again(p.buttons.length > 0 ? 1 + i * 2 : 0); }, '−', 50); if (lv < 4) p.button(x + 60, -126, 216, 88, n > 0 ? 'main' : 'off', () => { if (n <= 0) { hear(ctx, 'no'); return; } m.skill[i]++; hear(ctx, 'lesson'); again(1 + i * 2); }, '+1', 44); else p.text(x + 60, -126, w.trainFull, 34, { color: '#2f6b5d', fit: 200 }); });
    const l = p.text(-250, -290, w.trainLine, 29, { fit: 600 }); p.plate(-250, -290, l.width + 46, 60, 'slip', 1); const k = Math.min(11, m.done); p.button(390, -290, 420, 100, 'main', () => (m.done >= 12 ? ctx.goto('calls') : ctx.goto('route', { mode: 'story', n: k })), m.done >= 12 ? w.calls : `${w.go}　${w.list[k][0]}`, 34); p.first = n > 0 ? Math.min(at || 1, p.buttons.length - 1) : p.buttons.length - 1; return p;
  }
  update(dt: number): void { this.panel.update(dt); }
}
export class Wall {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)), S = 0.39; lay(ctx, 'garage'); const n = CALLS.filter((_, i) => (m.best[i]?.gold ?? 0) >= FRAME).length; head(ctx, p, w.wall, () => ctx.goto('calls'), w.wallLine(n)); prepare(ctx, ['star']);
    CALLS.forEach((c, i) => { const x = -510 + (i % 6) * 204, y = 128 - Math.floor(i / 6) * 270, b = m.best[i], on = (b?.gold ?? 0) >= FRAME; if (on) p.plate(x, y, 200, 220, 'on', 0); if (!b) { p.plate(x, y, 184, 204, 'off', 1); p.text(x, y, `${i + 1}`, 44, { color: '#7d8078' }); return; } new MapView(ctx, p, x, y, S, c, [], null, 0, 1); const name = `trace${i}`; put(ctx, name, trace(b.track, 474 * S, 510 * S, (u, v) => [(u + 37) * S, (469 - v) * S], 1.15)); const a = p.picture(x, y, name, 474 * S, 510 * S, 4), t = p.text(x, y - 124, `${i + 1}   ${Math.round(b.gold * 100)}%`, 28, { fit: 180 }, 6); p.plate(x, y - 124, t.width + 26, 40, 'slip', 5); p.spot(x, y, 190, 230, () => ctx.goto('route', { mode: 'story', n: i }), [a]); if (on) p.picture(x + 84, y + 98, 'star', 46, 46, 6); }); const l = p.text(0, -318, w.how, 27, { fit: 1000 }); p.plate(0, -318, l.width + 40, 46, 'slip', 1); p.first = Math.min(1, p.buttons.length - 1);
  }
  update(dt: number): void { this.panel.update(dt); }
}
/** Thirty crossings, a wish at each. */
export class Wishes {
  private panel: Panel; private card: Actor[] = []; private at = -1; private go;
  constructor(private ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'office'); prepare(ctx, ['lamp', 'dark', ...new Set(WISH)]); const map = new MapView(ctx, p, -226, 0, 1.3, { to: [0, 0], shut: [], limit: 0 }, [], null); p.button(-586, 304, 88, 84, 'side', () => ctx.goto('calls'), '←', 44); p.back = () => ctx.goto('calls'); p.text(356, 304, w.more, 46, { font: 'title', fit: 480 }); p.plate(356, 304, 516, 76, 'slip', 1); const l = p.text(356, 236, w.lit(m.lit.length), 34, { fit: 480, color: '#8a5f00' }); p.plate(356, 236, l.width + 44, 54, 'slip', 1);
    WISH.forEach((_, k) => { const [x, y] = map.xy([k % 5, Math.floor(k / 5)]), on = m.lit.includes(k), a = p.picture(x, y + 8, on ? 'lamp' : 'dark', 66, 66, 6); p.spot(x, y, 100, 104, () => this.show(k), [a]); }); this.go = p.button(356, -286, 420, 108, 'main', () => { if (this.at >= 0) ctx.goto('route', { mode: 'wish', n: this.at }); }, w.go, 44); const next = WISH.findIndex((_, k) => !m.lit.includes(k)); this.show(next < 0 ? 0 : next); p.first = 1 + (next < 0 ? 0 : next);
  }
  private show(k: number): void { const { ctx, panel: p } = this, w = TEXT[langOf(ctx)], q = wish(k), done = memory(ctx).lit.includes(k); this.at = k; for (const a of this.card) p.drop(a); const s = p.text(356, -128, w.tasks[q.task][1], 31, { width: 450 }, 6); if (s.height > 110) s.scaleX = s.scaleY = 110 / s.height; this.card = [p.plate(356, -10, 516, 390, 'sheet', 1), p.picture(356, 96, q.task, 150, 150, 6), p.text(356, -2, w.tasks[q.task][0], 42, { font: 'title', fit: 460 }, 6), p.text(356, -48, `${w.at(q.call.to[0], q.call.to[1])}${done ? `　${w.done}` : ''}`, 27, { fit: 470, color: '#2f6b5d' }, 6), s]; void this.go; }
  update(dt: number): void { this.panel.update(dt); }
}
