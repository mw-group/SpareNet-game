// A stay in one house: the plan, walking, writing, knocking, nailing, the nights.
import type { Actor, Ctx } from '../../../engine/api/core';
import { pic } from './art';
import { INK, PAL } from './look';
import { BARE, beside, boardsOf, goes, hears, hide, knockCost, lightOf, lost, measureCost, nailCost, real, sealed, shape, share, shutBits, splits, type Kit, type Plan, type Rand, type Shape } from './rules';
import { PACE, RoomView, type Look } from './scene';
import type { Day, Save, Stay } from './save';
import { Page, langOf, say, sk, write, type Lang, type Line } from './ui';
import { HOMES, T } from './words';

const blank = (): Day => ({ nums: {}, knocks: {}, slept: -1, heard: [], lost: false });
export function newStay(kind: Stay['kind'], n: number, plan: Plan, kit: Kit, rand: Rand, more: Partial<Stay> = {}, not: number[] = []): Stay {
  const s = shape(plan), at = more.at ?? hide(s, plan, rand, not); return { kind, n, plan, at, sp: share(s, plan, at, rand), boards: Array(s.walls).fill(0) as number[], left: boardsOf(plan, kit), candles: 3 + (kit.candle ? 1 : 0), light: lightOf(plan, kit), room: -1, day: 1, noisy: false, log: [blank()], marks: Array(s.walls).fill(0) as number[], tries: 1, before: 0, morning: false, kit: { ...kit }, quiet: 0, ...more };
}
/** Names and furniture for rooms, also for houses that somebody drew. */
const KINDS = ['parlour', 'bed', 'kitchen', 'study', 'child', 'store', 'dining', 'medicine', 'piano', 'studio', 'wash', 'dress'];
export function names(st: Stay): { name: Line; kind: string }[] { if (st.kind === 'house') return HOMES[st.n].rooms; let i = 0; return st.plan.rows.flatMap((r, q) => r.map((_, x) => { const c = 'ABCDEF'[x] + (st.plan.rows.length > 1 ? String(q + 1) : ''); return { name: [c, c, c] as Line, kind: KINDS[(st.n * 5 + i++ * 7) % KINDS.length] }; })); }
const looks = (st: Stay): [number, number] => (st.kind === 'house' ? [HOMES[st.n].paper, HOMES[st.n].floor] : [Math.abs(st.n * 7) % 6, 0]);

export interface Hooks { pause(): void; keep(): void; won(room: number): void; out(): void }
interface Pick { room?: number; wall?: number }

export class Game {
  private s: Shape; private view: RoomView | null = null; private page: Page | null = null; private lang: Lang; private mode: 'plan' | 'walk' | 'write' | 'act' | 'night' | 'card' = 'plan'; private pick: Pick | null = null; private seen = 0; private note = ''; private queue: [number, () => void][] = []; private clock = 0; private hint: Actor[] = []; private cap: Actor[] = []; private capFor = 0; private pauseBtn: Page | null = null; private drag: number | null = null; private nightAt = 0; private room = 0; over = false; private first: boolean;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly st: Stay, readonly to: Hooks) {
    this.lang = langOf(ctx); this.s = shape(st.plan); this.seen = st.day - 1; this.first = st.kind === 'house' && st.n === 0 && st.tries === 1;
    this.look(st.room < 0 ? 0 : st.room); if (st.morning) this.morning(); else if (st.day === 1 && st.tries === 1 && !this.k.told.includes('in' + st.kind + st.n) && st.kind === 'house') this.intro(); else this.plan();
  }
  private get today(): Day { return this.st.log[this.st.day - 1]; }
  private name(room: number): string { return say(names(this.st)[room].name, this.lang); }
  private after(sec: number, fn: () => void): void { this.queue.push([this.clock + sec, fn]); }
  private clear(): void { this.page?.kill(); this.page = null; this.pauseBtn?.kill(); this.pauseBtn = null; for (const a of [...this.hint, ...this.cap]) a.kill(); this.hint = []; this.cap = []; }
  private look(room: number, more: Partial<Look> = {}): RoomView {
    this.view?.kill(); const { st, s } = this, r = s.rooms[room], [paper, floor] = looks(st); this.room = room;
    return (this.view = new RoomView(this.ctx, { wide: real(s, st.plan, st.at, st.sp, room), plan: r.wide, kind: names(st)[room].kind, paper, floor, boards: [!!(st.boards[r.l] & 2), !!(st.boards[r.r] & 1)], light: Math.max(0, st.light / lightOf(st.plan, st.kit)), dots: this.k.dots, home: st.kind === 'house' && st.n === 11 ? this.k.home : undefined, room, ...more }, st.kit.tape ? 1.25 : 1));
  }
  private caption(text: string, sec = 3, y = 250): void { for (const a of this.cap) a.kill(); const t = write(this.ctx, 0, y, text, 30, INK, 91, { room: 1000 }); this.cap = [t, sk.panel({ x: 0, y, width: Math.min(1060, t.width * t.scaleX + 72), height: t.height + 34, style: 'note', layer: 90 })]; this.capFor = sec; }
  private corner(): void { this.pauseBtn = new Page(this.ctx, 95).awake(); const x = this.ctx.screen.full.width / 2 - 64, a = this.pauseBtn.button(x, 312, 88, 78, '', () => this.to.pause()); void a; this.pauseBtn.image(x, 312, pic(this.ctx, 'icon.pause'), 0.95); }

  /** A card that waits for one press. */
  private card(title: string, text: string, face: string | null, then: () => void, button = say(T.ok, this.lang)): void {
    this.clear(); this.mode = 'card'; const p = this.page = new Page(this.ctx, 120).awake(); p.shade(0.45); const tx = face ? 96 : 0, a = p.text(tx, 0, text, 29, INK, { wrap: face ? 640 : 820 }), h = Math.max(face ? 330 : 250, a.height + 210); a.y = 14 + (title ? -14 : 12); p.panel(0, 0, 960, h); if (title) p.text(tx, h / 2 - 50, title, 38, PAL.title, { font: 'title', room: face ? 660 : 860 }); if (face) p.image(-352, 24, pic(this.ctx, face), face.startsWith('icon') ? 2.4 : 1.05); p.button(tx, -h / 2 + 58, 320, 80, button, then, 'main', 32); if (this.ctx.input.device !== 'touch') p.point();
  }
  private intro(): void {
    const { st, k, lang } = this, h = HOMES[st.n], extra: Record<number, Line> = { 3: T.lessonKnock, 5: T.lessonThin, 6: T.lessonFast, 7: T.lessonTwo, 10: T.lessonBoth }; this.card(say(h.name, lang), say(h.says, lang), 'face.k', () => { k.told.push('in' + st.kind + st.n); this.to.keep(); const e = extra[st.n]; if (e) this.card('', say(e, lang), null, () => this.plan()); else this.plan(); });
  }

  // ── The plan ──
  private plan(place = 0): void {
    this.clear(); this.mode = 'plan'; const { ctx, st, s, lang, pick } = this, p = this.page = new Page(ctx, 60).awake(), now = this.seen === st.day - 1, d = st.log[this.seen], rowsN = st.plan.rows.length, total = Math.max(...st.plan.rows.map((r) => r.reduce((a, b) => a + b, 0))), u = Math.min(64, 1130 / total), x0 = (-total * u) / 2, rh = rowsN > 1 ? 118 : 160, Y = rowsN > 1 ? [66, -96] : [4], home = st.kind === 'house' ? say(HOMES[st.n].name, lang) : say(st.kind === 'week' ? T.week : T.own, lang), touch = ctx.input.device === 'touch';
    // Top: day, light, candles, boards.
    p.panel(-452, 312, 344, 78, 'note', 1); p.text(-452, 312, st.day <= st.plan.days ? say(T.day, lang, st.day, st.plan.days) : say(T.over, lang, st.day), 27, INK, { room: 320 }); p.panel(-84, 312, 360, 78, 'note', 1); p.image(-228, 312, pic(ctx, 'icon.sun'), 0.86); const full = lightOf(st.plan, st.kit), t = p.text(-60, 322, say(T.light, lang, Math.max(0, Math.floor(st.light))), 25, st.light < 5 ? PAL.red : INK, { room: 274 }); void t; p.panel(-60, 290, 268, 14, 'floor', 4); const bw = Math.max(3, 264 * (st.light / full)); p.panel(-60 - 132 + bw / 2, 290, bw, 10, 'gold', 5);
    p.panel(296, 312, 366, 78, 'note', 1); const most = 3 + (st.kit.candle ? 1 : 0); for (let i = 0; i < most; i++) p.image(150 + i * 42, 312, pic(ctx, i < st.candles ? 'icon.candle' : 'icon.spent'), 0.88); p.image(376, 312, pic(ctx, 'icon.board'), 0.9); p.text(436, 312, '×' + st.left, 30, INK);
    p.panel(0, -46, 1210, 610, 'sheet'); p.text(-570, 216, home, 34, PAL.title, { font: 'title', align: 'left', room: 660 });
    if (st.day > 1) { const turn = (q: number): void => { this.seen = Math.max(0, Math.min(st.day - 1, this.seen + q)); this.pick = null; this.note = ''; this.plan(); }; p.text(424, 227, say(T.over, lang, this.seen + 1), 28, now ? INK : PAL.red, { room: 150 }); p.button(302, 227, 74, 54, '<', () => turn(-1), this.seen > 0 ? 'side' : 'dull', 32); p.button(546, 227, 74, 54, '>', () => turn(1), now ? 'dull' : 'side', 32); }
    if (rowsN > 1) p.panel(0, -15, total * u, 44, 'floor', 1); const spots0 = p.size, want = this.first && st.day === 1 && !Object.keys(d.nums).length;
    for (const r of s.rooms) {
      const cx = x0 + r.mid * u, y = Y[r.row], w = r.wide * u, on = pick?.room === r.id, a = p.panel(cx, y, w - 8, rh, on ? 'roomOn' : now && st.room === r.id ? 'here' : 'room', 2), nm = names(st)[r.id].name, got = d.nums[r.id], small = w < 150;
      p.text(cx, y + rh / 2 - 23, say(nm, lang), 25, on ? INK : PAL.soft, { room: w - 20 }); const short = got !== undefined && got < r.wide; p.text(got === undefined ? cx : cx - (small ? 25 : 36), y - 10, String(r.wide), small ? 36 : 44, got === undefined ? INK : PAL.soft, { font: 'title' }); if (got !== undefined) { p.text(cx + (small ? 25 : 36), y - 10, String(got), small ? 40 : 50, short ? PAL.red : PAL.blue, { font: 'title' }); p.image(cx, y - 10, pic(ctx, 'icon.pencil'), 0.36); }
      if (now && st.room === r.id) p.image(cx - w / 2 + 30, y - rh / 2 + 20, pic(ctx, 'me'), 0.7); const bed = this.seen > 0 ? st.log[this.seen - 1] : null; if (bed && bed.slept === r.id) { p.image(cx + w / 2 - 32, y - rh / 2 + 18, pic(ctx, 'icon.bed'), 0.62); [...new Set(bed.heard)].forEach((h, i) => p.text(h === 'left' ? cx - w / 2 + 20 : h === 'right' ? cx + w / 2 - 18 : cx + i * 10, h === 'across' ? y + (r.row === 0 ? -rh / 2 + 15 : rh / 2 - 48) : y + 12, h === 'left' ? '←' : h === 'right' ? '→' : r.row === 0 ? '↓' : '↑', 32, PAL.red)); }
      p.spot(cx, y, w - 10, rh, () => { this.pick = { room: r.id }; this.note = ''; this.plan(p.place); }, a);
      if (want && r.id === 0 && !on) { const m = p.panel(cx, y, w + 8, rh + 14, 'pick', 6); void m.tween({ alpha: 0.35 }, 0.7, 'in-out').then(() => { if (m.alive) void m.tween({ alpha: 1 }, 0.7, 'in-out'); }); }
    }
    const pins = !want && !(this.first && !this.k.told.includes('l2'));
    for (let w = 0; w < s.walls; w++) {
      const [a, b] = s.side[w], row = s.rowOf[w], x = x0 + (b >= 0 ? s.rooms[b].from : s.rooms[a].from + s.rooms[a].wide) * u, y = Y[row], py = rowsN > 1 && row === 1 ? y - rh / 2 - 36 : y + rh / 2 + 36, bits = st.boards[w]; p.panel(x, y, 9, rh + 6, 'wall', 3); if (bits & 1) { p.panel(x - 12, y, 13, rh * 0.62, 'main', 4); } if (bits & 2) p.panel(x + 12, y, 13, rh * 0.62, 'main', 4); if (!pins) continue;
      p.panel(x, (py + y + Math.sign(py - y) * (rh / 2)) / 2, 4, 30, 'wall', 2); const pin = p.image(x, py, pic(ctx, 'pin'), 1.1, 5); if (pick?.wall === w) p.panel(x, py, 72, 72, 'pick', 6); const kn = d.knocks[w], mk = st.marks[w]; if (kn !== undefined) p.image(x, py, pic(ctx, kn ? 'icon.hollow' : 'icon.solid'), 0.72, 7); else if (now && mk) p.image(x, py, pic(ctx, mk === 1 ? 'icon.ask' : 'icon.cross'), 0.72, 7); p.spot(x, py, 66, 66, () => { this.pick = { wall: w }; this.note = ''; this.plan(p.place); }, pin);
    }
    // What can be done with it.
    const pickAt = p.size; let info = this.note || (want ? say(T.pickRoom, lang) : st.light < 5 ? say(T.dusk, lang) : say(T.pick, lang)); const act: { text: string; icon: string; cost?: number; fn: () => void; style: string }[] = [], can = (c: number, fn: () => void, no?: Line): { fn: () => void; style: string } => (no || c > st.light ? { fn: () => { this.note = say(no ?? T.noLight, lang); ctx.audio.play('no', { volume: 0.5 }); this.plan(p.place); }, style: 'dull' } : { fn, style: 'side' });
    if (now && pick?.room !== undefined) { const r = pick.room, c = measureCost(s, st.room, r, st.kit), got = d.nums[r]; if (!this.note) info = `${this.name(r)}　${got === undefined ? '' : got < s.rooms[r].wide ? say(T.less, lang, this.name(r), s.rooms[r].wide, got) : say(got === s.rooms[r].wide ? T.full : T.tooMany, lang, this.name(r), got)}`.replace(/^(.*)　(.+)$/, '$2').trim(); const m = can(c, () => this.measure(r, c)); act.push({ text: say(got === undefined ? T.measure : T.again, lang), icon: 'icon.walk', cost: c, fn: m.fn, style: m.style === 'side' ? 'main' : m.style }); if (got !== undefined && !st.kit.tape) act.push({ text: say(T.change, lang), icon: 'icon.pencil', fn: () => { this.look(r); this.ask(r); }, style: 'side' }); if (!want) act.push({ text: say(T.sleep, lang), icon: 'icon.bed', fn: () => this.sleep(r), style: st.light < 5 ? 'main' : 'side' }); }
    if (now && pick?.wall !== undefined) { const w = pick.wall; if (!this.note) info = d.knocks[w] === undefined ? (this.k.told.includes('l4') ? say(T.pick, lang) : say(T.lesson4, lang)) : say(d.knocks[w] ? T.hollow : T.solid, lang); if ((st.kind !== 'house' || st.n >= 3) && !(st.boards[w] === shutBits(s, w))) { const c = knockCost(s, st.room, w, st.kit), m = can(c, () => this.knock(w, c)); act.push({ text: say(T.knock, lang), icon: 'icon.knock', cost: c, ...m }); } s.side[w].forEach((r, i) => { if (r < 0) return; const bit = i ? 2 : 1, c = nailCost(s, st.room, r), m = can(c, () => this.nail(w, r, c), st.boards[w] & bit ? T.has : st.left < 1 ? T.noBoard : undefined); act.push({ text: say(T.nail, lang, this.name(r)), icon: 'icon.board', cost: c, ...m }); }); act.push({ text: say(T.mark, lang), icon: 'icon.pencil', fn: () => { st.marks[w] = (st.marks[w] + 1) % 3; this.to.keep(); this.plan(p.place); }, style: 'side' }); }
    const n = act.length, bwid = Math.min(400, (1170 - (n - 1) * 14) / Math.max(1, n)); p.text(0, n ? -243 : -270, info, 26, this.note ? PAL.red : INK, { room: 1160 });
    act.forEach((q, i) => { const x = (i - (n - 1) / 2) * (bwid + 14); p.button(x, -300, bwid, 78, '', q.fn, q.style); const c = q.style === 'main' ? '#f8eeda' : q.style === 'dull' ? '#8a7d6e' : INK; p.image(x - bwid / 2 + 38, -300, pic(ctx, q.icon), 0.72); const wide = q.cost ? bwid - 148 : bwid - 88; p.text(x + (q.cost ? -6 : 24), -299, q.text, 26, c, { room: wide }); if (q.cost) p.text(x + bwid / 2 - 38, -299, say(T.paces, lang, q.cost), 27, c, { room: 62 }); });
    this.corner(); if (!touch) { p.first(place && pick && n && !this.note ? pickAt : place || spots0); p.point(); } p.back = () => { if (this.pick) { this.pick = null; this.note = ''; this.plan(); } else this.to.pause(); };
  }

  // ── Day ──
  private spend(c: number): void { this.st.light = Math.max(0, this.st.light - c); }
  private measure(room: number, cost: number): void {
    this.spend(cost); this.st.room = room; this.pick = null; this.note = ''; this.to.keep(); this.clear(); this.look(room); this.mode = 'walk'; this.corner(); const d = this.ctx.input.device, text = say(d === 'touch' ? T.walkT : d === 'pad' ? T.walkP : T.walkK, this.lang); this.caption(this.k.nights < 3 ? text : this.name(room), 60); this.ctx.audio.play('door', { volume: 0.35 });
  }
  private ask(room: number): void {
    this.clear(); this.mode = 'write'; const { ctx, lang } = this, p = this.page = new Page(ctx, 80).awake(), most = Math.max(9, this.s.rooms[room].wide); p.panel(0, -238, 1150, 220, 'sheet'); p.text(0, -160, `${this.name(room)}　${say(T.many, lang)}`, 32, INK, { room: 1000 }); const w = Math.min(108, 1080 / most); for (let i = 1; i <= most; i++) p.button((i - (most + 1) / 2) * (w + 12), -262, w, 104, String(i), () => this.wrote(room, i), 'side', 44); p.first(this.s.rooms[room].wide - 1); if (ctx.input.device !== 'touch') p.point(); this.corner();
  }
  private wrote(room: number, n: number): void {
    const { st, s, lang, k } = this, plan = s.rooms[room].wide; this.today.nums[room] = n; this.ctx.audio.play('write', { volume: 0.7 }); this.to.keep(); this.ctx.platform.event('measured', { house: st.n, day: st.day });
    if (n < plan) { this.after(0.5, () => this.ctx.audio.play('in.near', { volume: 0.25 })); if (this.first && !k.told.includes('l2')) { k.told.push('l2'); this.to.keep(); this.card(say(T.less, lang, this.name(room), plan, n), say(T.lesson2, lang), null, () => { this.pick = null; this.plan(); }); return; } }
    this.pick = { room }; this.plan();
  }
  private act(room: number, right: boolean, gap?: number): RoomView { this.clear(); this.mode = 'act'; this.st.room = room; this.pick = null; this.note = ''; const v = this.look(room); v.stand(right, gap); return v; }
  private knock(wall: number, cost: number): void {
    const { st, s, lang } = this, room = beside(s, st.room, wall), right = s.rooms[room].r === wall; this.spend(cost); const hit = st.at.includes(wall); this.today.knocks[wall] = hit ? 1 : 0; if (!st.kit.ear) st.noisy = true; this.to.keep(); const v = this.act(room, right);
    for (let i = 0; i < 3; i++) this.after(0.6 + i * 0.42, () => { v.tapWall(); this.ctx.audio.play(hit ? 'knock.hollow' : 'knock.solid', { volume: 0.8 }); }); this.after(1.9, () => this.caption(say(hit ? T.hollow : T.solid, lang), 9)); if (hit && !st.kit.ear) this.after(3, () => this.ctx.audio.play('reply', { volume: 0.6 })); if (!st.kit.ear) this.after(3.5, () => this.caption(say(T.knows, lang), 9)); this.after(st.kit.ear ? 3.4 : 5.2, () => { this.pick = { wall }; this.plan(); });
  }
  private nail(wall: number, room: number, cost: number): void {
    const { st, s, lang, k } = this, right = s.rooms[room].r === wall; this.spend(cost); const v = this.act(room, right, 136); st.boards[wall] |= right ? 1 : 2; st.left--; const shut = sealed(s, st.boards, wall), hit = st.at.includes(wall), all = st.at.every((w) => sealed(s, st.boards, w)); if (!k.told.includes('l4')) k.told.push('l4'); if (all) this.over = true; this.to.keep(); v.hold('hammer');
    for (let i = 0; i < 4; i++) this.after(0.5 + i * 0.36, () => { if (i === 0) v.board(right); v.tapWall(); this.ctx.audio.play('nail', { volume: 0.75, rate: 0.96 + (i % 2) * 0.07 }); });
    if (!shut) { this.after(2.2, () => this.caption(say(T.one, lang), 9)); this.after(4, () => this.plan()); return; } if (!hit) { this.after(2.3, () => this.caption(say(T.wrong, lang), 9)); this.after(4.8, () => this.plan()); return; }
    st.quiet++; this.after(2.5, () => { this.ctx.audio.play('sits', { volume: 0.7 }); this.caption(say(T.right, lang), 9); }); if (!all) { this.after(5, () => this.caption(say(T.still, lang), 9)); this.after(7.2, () => this.plan()); return; }
    this.after(4.8, () => { v.open(); this.ctx.audio.play('won', { volume: 0.7 }); const room0 = s.rooms[room].wide; this.caption(st.kind === 'house' ? say(HOMES[st.n].seal, lang, room0) : say(HOMES[0].seal, lang, room0), 20); }); this.after(8.4, () => this.to.won(room));
  }

  // ── Night ──
  private sleep(room: number): void {
    if (this.first && !this.k.told.includes('l3')) { this.k.told.push('l3'); this.to.keep(); this.card('', say(T.lesson3, this.lang), 'icon.candle', () => { this.pick = { room }; this.plan(); }); return; }
    const { st, s } = this, day = this.today, far = st.plan.move + (st.noisy ? 1 : 0); day.slept = room; st.room = room;
    st.at.forEach((_, i) => { st.at[i] = goes(s, st.boards, st.at[i], room, far, st.at.filter((__, j) => j !== i)); }); const loud = st.at.filter((w) => !sealed(s, st.boards, w)); day.heard = loud.map((w) => hears(s, w, room).side); const near = loud.filter((w) => lost(s, w, room)); day.lost = near.length > 0; if (day.lost) st.candles--;
    st.noisy = false; this.k.nights++; if (st.candles > 0) { st.day++; st.light = lightOf(st.plan, st.kit); if (st.left < 2) st.left++; st.log.push(blank()); } st.morning = true; this.pick = null; this.note = ''; this.seen = st.day - 1; this.to.keep();
    // It is all decided; now one hears it.
    this.clear(); const v = this.look(room, { night: true, light: 0 }); this.mode = 'night'; this.nightAt = this.clock; this.ctx.audio.play('bed', { volume: 0.5 }); this.caption(say(T.hush, this.lang), 2.6); let at = 2.2;
    loud.forEach((w) => { const side = hears(s, w, room).side; this.after(at, () => { this.ctx.audio.play('in.' + side, { volume: near.includes(w) ? 1 : 0.62 }); if (this.k.marks) { const a = v.seam(side); void a.tween({ alpha: 0.75 }, 0.9).then(() => { if (a.alive) void a.tween({ alpha: 0 }, 2.4); }); } if (this.drag === null) v.look(side === 'left' ? Math.min(v.w / 2, 420) : side === 'right' ? Math.max(v.w / 2, v.w - 420) : v.w / 2); }); at += 4; });
    if (day.lost) { const right = near[0] === s.rooms[room].r; this.after(at, () => { v.bulge(right); this.ctx.audio.play('creak', { volume: 0.7 }); v.look(right ? Math.max(v.w / 2, v.w - 380) : Math.min(v.w / 2, 380)); }); this.after(at + 3.4, () => { v.snuff(); this.ctx.audio.play('snuff', { volume: 0.6 }); }); at += 6; } this.after(at, () => this.morning()); void PACE;
  }
  private morning(): void {
    this.queue = []; const { st, lang } = this, was = st.log[st.candles > 0 ? st.day - 2 : st.day - 1]; st.morning = false; if (st.candles <= 0) { st.morning = true; this.over = true; this.to.out(); return; } this.look(st.room); const said = [...new Set(was.heard)].map((h) => say(h === 'left' ? T.left : h === 'right' ? T.rightS : T.across, lang)); if (!said.length) said.push(say(T.none, lang)); said.push(was.lost ? `${say(T.gone, lang)}　${say(T.candles, lang, st.candles)}` : say(T.safe, lang)); if (st.left <= 2 && st.left - 1 < 2 && this.used()) said.push(say(T.came, lang)); this.ctx.audio.play('dawn', { volume: 0.4 });
    this.card(say(T.over, lang, st.day), said.join('\n'), was.lost ? 'icon.spent' : 'icon.candle', () => { this.to.keep(); this.plan(); }, say(T.go, lang));
  }
  /** Whether a board was brought this morning: more on the walls and in hand than one began with. */
  private used(): boolean { const n = this.st.boards.reduce((a, b) => a + (b & 1) + (b >> 1), 0); return n + this.st.left > boardsOf(this.st.plan, this.st.kit); }

  update(dt: number): void {
    this.clock += dt; const { input } = this.ctx; for (let i = 0; i < this.queue.length; i++) if (this.queue[i][0] <= this.clock) { const [q] = this.queue.splice(i, 1); i--; q[1](); } if (this.capFor > 0 && (this.capFor -= dt) <= 0) { for (const a of this.cap) a.kill(); this.cap = []; }
    const v = this.view; if (this.mode === 'walk' && v) {
      const st = input.stick('move'), l = input.stick('look'), go = (input.pointer.down && !(input.pointer.y > 262 && input.pointer.x > this.ctx.screen.full.width / 2 - 120)) || st.x > 0.35 || l.x > 0.35 || input.down('ok') || input.down('go'), r = v.walk(dt, go); if (r) { this.ctx.audio.play(looks(this.st)[1] ? 'step.tile' : 'step.wood', { volume: 0.85, rate: v.steps % 2 ? 1 : 0.96 }); if (v.steps === 1 && this.k.nights >= 3) this.capFor = Math.min(this.capFor, 1); }
      if (r === 'wall') { this.mode = 'act'; this.ctx.audio.play('wall', { volume: 0.55 }); const room = this.room; this.after(0.85, () => { if (this.st.kit.tape) this.wrote(room, v.real); else this.ask(room); }); } if (input.pressed('pause') || input.pressed('back')) this.to.pause();
    } else if (this.mode === 'night' && v) {
      const p = input.pointer; if (p.down) { if (this.drag !== null) { v.cam = Math.max(0, Math.min(v.w, v.cam - (p.x - this.drag))); v.look(v.cam); } this.drag = p.x; } else this.drag = this.drag === null ? null : null; const l = input.stick('move'); if (Math.abs(l.x) > 0.3) { v.cam = Math.max(0, Math.min(v.w, v.cam + l.x * 500 * dt)); v.look(v.cam); }
      if (this.clock - this.nightAt > 2.4 && !this.page) { const q = this.page = new Page(this.ctx, 80).awake(); q.button(this.ctx.screen.full.width / 2 - 180, -306, 280, 72, say(T.skip, this.lang), () => this.morning(), 'side', 28); if (input.device !== 'touch') q.point(); } if (input.pressed('pause')) this.to.pause();
    }
    if (this.mode === 'write') for (let i = 1; i <= 9; i++) if (input.pressed('n' + i)) { this.wrote(this.room, i); break; } this.view?.update(dt); this.page?.update(dt); if ((this.mode === 'write' || this.mode === 'card' || this.mode === 'act') && input.pressed('pause')) this.to.pause();
  }
  kill(): void { this.clear(); this.view?.kill(); this.queue = []; }
}
void BARE; void splits;
