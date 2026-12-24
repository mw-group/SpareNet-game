// One book of the story: three pages, one sheet of paper, and Leaf who says what she wants to see.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare } from './art';
import { CX, Desk, Y0 } from './desk';
import { holds, paper, ready, seen, shuts, type Rule } from './fold';
import { lay, SHEET, STORY } from './pages-data';
import { endSheet, helpSheet } from './sheets-ui';
import { Sheet, Talk } from './side';
import { hear } from './sounds';
import { keep, memory, type Memory } from './store';
import { Panel, type Button } from './ui';
import { langOf, pick, TEXT, wishes, type Words } from './words';

export class Book {
  private ctx: Ctx;
  private w: Words;
  private mem: Memory;
  private book: number;
  private page = 0;
  private desk: Desk;
  private hud: Panel;
  private side: Panel;
  private over: Panel | null = null;
  private sheet: Sheet | null = null;
  private talk: Talk;
  private list: { text: string; rules: Rule[] }[] = [];
  private rows: Actor[] = [];
  private met: boolean[] = [];
  private ghosts: Record<number, { i: number; d: number; h: number }[]> = {};
  private main: { b: Button; go: () => void } | null = null;
  private done = false;
  private step = 0;
  private hand: Actor | null = null;
  private clock = 0;
  private jams = 0;
  private lead: 'first' | 'second' | 'third' | '' = '';
  private film: { at: number; t: number; n: number } | null = null;
  private stitches: Actor[] = [];
  private needle: Actor | null = null;
  private reading: boolean;
  constructor(ctx: Ctx, data: { book: number; read?: boolean }) {
    this.ctx = ctx; this.w = TEXT[langOf(ctx)]; this.mem = memory(ctx); this.book = data.book; this.reading = !!data.read; prepare(ctx, ['table', 'pause', 'updown', 'inout', 'done', 'turn', 'hand', 'needle', 'jia', 'grandpa']); ctx.world.spawn({ x: 0, y: 0, image: 'table', layer: -20 }); ctx.audio.loop('room', { volume: 0.8 }); ctx.platform.mayLeave(false); this.desk = new Desk(ctx); this.hud = new Panel(ctx, 40, 0.3); this.side = new Panel(ctx, 40, 0.3); this.talk = new Talk(ctx, this.hud); const h = this.hud; h.button(600, 318, 68, 64, 'side', () => this.pause()); h.picture(600, 320, 'pause', 36);
    this.desk.onChange = () => this.changed(); this.desk.onJam = () => { this.talk.say(this.w.jam[this.jams++ % 3], this.jams % 3 === 0 ? 'grandpa' : 'jia'); }; this.desk.onLost = () => { const s = this.w.tease[this.n]; if (s && !this.lookedAt.has(this.n)) { this.lookedAt.add(this.n); this.talk.say(s); } };
    if (!this.reading) { this.sheet = new Sheet(ctx, h, -522, 306, SHEET[this.book]); const y = this.sheet.bottom - 74; h.button(-522, y, 226, 76, 'side', () => this.desk.fold(), this.w.fold, 26); this.foldY = y; } const first = [0, 1, 2].find((k) => !this.pageDone(k)) ?? 2; ctx.platform.event('start', { book: this.book }); this.open(this.reading ? 0 : first);
  }
  private foldY = 0;
  private lookedAt = new Set<number>();
  private get n(): number { return this.book * 3 + this.page; }
  private at(k: number): [number, number][] { const n = this.book * 3 + k; if (this.reading) return this.mem.sewn[this.book]?.[k] ?? STORY[n].best; return this.mem.pages[n]?.at ?? STORY[n].start; }
  private pageDone(k: number): boolean { const n = this.book * 3 + k; return ready(lay(n, this.at(k)), STORY[n].rules); }
  private get used(): number { return [0, 1, 2].reduce((s, k) => { const n = this.book * 3 + k; return s + (k === this.page ? paper(this.desk.all) : this.mem.pages[n] ? paper(lay(n, this.mem.pages[n].at)) : 0); }, 0); }
  private open(k: number): void {
    this.page = k; const n = this.n, s = STORY[n], d = this.desk; d.edit = !this.reading; d.painted = this.reading; d.set(lay(n, this.at(k))); d.goal = []; d.angle = this.reading ? 8 : 40; d.goal = [90]; d.speed = this.reading ? 50 : 120; d.ghosts = this.ghosts[n] ?? []; const z = s.rules.find((r) => r.k === 'hide'); d.secret = z && z.k === 'hide' && !this.reading ? { i: z.i, lo: z.lo, hi: z.hi } : null; d.lost = -1; d.pose(); hear(this.ctx, 'page'); this.talk.line(this.w.story[n]); this.main = null; this.done = false; if (!this.reading && !this.mem.pages[n]) { this.mem.pages[n] = { at: s.start.map((q) => [...q] as [number, number]), told: 1, n: 0 }; keep(this.ctx); }
    this.list = [{ text: this.w.flat, rules: [] }, ...wishes(this.w, s)]; this.met = this.list.map(() => false); this.lead = n === 0 && !this.pageDone(0) && !this.reading ? 'first' : ''; this.hand?.kill(); this.hand = null; if (this.lead) { this.hand = this.ctx.world.spawn({ x: 0, y: 0, image: 'hand', layer: 48 }); this.hint(); } this.check(true); if (z && !this.reading && this.book === 1) this.talk.say(this.w.slow, 'jia', 6);
  }
  private hint(): void { if (this.lead) this.talk.line(pick(this.ctx, this.w[this.lead])); else this.talk.line(this.w.story[this.n]); }
  private changed(): void { const m = this.mem.pages[this.n]; if (!m) return; m.at = this.desk.all.map((p) => [p.d, p.h]); m.n++; if (this.lead) { const p = this.desk.all[0], next = p.h < 6 ? 'first' : p.d + p.h > 12 ? 'second' : 'third'; if (next !== this.lead) { this.lead = next; this.hint(); } } if (this.desk.angle > 80) hear; this.check(false); keep(this.ctx); }
  private okay(l: { rules: Rule[] }): boolean { return l.rules.length ? l.rules.every((r) => holds(this.desk.all, r)) : shuts(this.desk.all); }
  /** Looks at every wish, tells the next one when the ones before are met. */
  private check(quiet: boolean): void {
    if (this.reading) { this.build(); return; } const m = this.mem.pages[this.n], was = this.met; let told = Math.max(1, m.told); const ok = this.list.map((l) => this.okay(l)); while (told < this.list.length - 1 && ok.slice(1, told + 1).every(Boolean)) told++; const grown = told > m.told; m.told = told; this.met = ok; const all = ready(this.desk.all, STORY[this.n].rules); let fresh = -1; ok.forEach((v, i) => { if (v && !was[i] && i <= told) fresh = i; }); if (!quiet && all && !this.done) hear(this.ctx, 'yes'); else if (!quiet && fresh > 0) hear(this.ctx, 'hm', { rate: 0.95 + fresh * 0.03 }); this.done = all; if (all && this.lead) { this.lead = this.lead === 'first' || this.lead === 'second' ? 'third' : this.lead; this.hint(); } this.build(grown && !quiet ? told : -1); this.sheet!.show(this.used); if (!quiet && this.used > SHEET[this.book] && !this.warned) { this.warned = true; this.talk.say(this.w.tight, 'grandpa', 6); }
  }
  private warned = false;
  private build(fresh = -1): void {
    this.side.close(); const p = (this.side = new Panel(this.ctx, 40, 0)), w = this.w; this.main = null; if (this.reading) { for (let k = 0; k < 3; k++) p.button(500, 170 - k * 92, 210, 78, k === this.page ? 'now' : 'side', () => this.open(k), w.pages(k + 1), 28); p.button(500, -130, 210, 74, 'main', () => this.ctx.goto('shelf'), w.board, 27); this.hud.buttons.length = 1; return; }
    const m = this.mem.pages[this.n], all = this.desk.all, lang = langOf(this.ctx); let top = 284; for (let i = 0; i <= m.told; i++) { const l = this.list[i], ok = this.met[i], color = ok ? '#6b7268' : PAL.ink, most = l.rules[0]?.k === 'show' ? 204 : 222, size = lang === 'zh' ? 26 : 25; let t = p.text(368, 0, l.text, size, { color, align: 'left' }); /* Too long for one line: another line, never smaller letters. */ if (t.width > most) { p.drop(t); t = p.text(368, 0, lang === 'ja' && !l.text.includes('\n') ? l.text.replace(/([がは]) ?/, '$1\n') : l.text, size, { color, align: 'left', ...(lang === 'en' ? { width: most } : { fit: most }) }); } const H = Math.max(52, t.height + 10), y = top - H / 2, b = p.plate(498, y, 280, H, 'slip', 1); t.y = y; top -= H + 4; if (ok) p.picture(612, y + 1, 'done', 32); else { const r = l.rules[0]; if (r?.k === 'show') { const v = Math.min(...l.rules.map((q) => (q.k === 'show' ? seen(all, q.i) : 9))); p.text(630, y, `${Math.floor(v * 2) / 2}/${r.n}`, 24, { color: '#c8321c', align: 'right' }); } } if (i === fresh) for (const a of [t, b]) { const x = a.x; a.x += 40; void a.tween({ x }, 0.3, 'out'); } }
    for (let k = 0; k < 3; k++) { const open = !!this.mem.pages[this.book * 3 + k] || k === 0 || this.pageDone(k - 1), x = -598 + k * 76, y = this.foldY - 92; if (!open) { p.plate(x, y, 68, 76, 'tab', 1).alpha = 0.35; continue; } p.button(x, y, 68, 76, k === this.page ? 'now' : 'side', () => this.go(k), String(k + 1), 34); if (this.pageDone(k)) { p.plate(x + 24, y + 32, 32, 32, 'main', 6); p.picture(x + 24, y + 33, 'done', 22, 22, 7); } }
    const y = this.foldY - 184; if (m.n >= 12 && !this.done && y > -340) p.button(-522, y, 226, 76, 'side', () => this.pencil(), w.pencil, 25); const three = [0, 1, 2].every((k) => this.pageDone(k)); if (this.done) { const over = this.used > SHEET[this.book]; if (three && !over) this.big(p, w.sew, () => this.sew()); else if (three) this.big(p, w.pencil, () => this.waste()); else { const to = [0, 1, 2].find((k) => k > this.page && !this.pageDone(k)) ?? [0, 1, 2].find((k) => !this.pageDone(k))!; this.big(p, w.next, () => this.go(to)); } }
  }
  private big(p: Panel, label: string, go: () => void): void { this.main = { b: p.button(438, -276, 142, 96, 'main', go, label, 32), go }; }
  private go(k: number): void { if (k !== this.page) this.open(k); }
  private pencil(): void { const g = (this.ghosts[this.n] ??= []), best = STORY[this.n].best, i = this.desk.all.findIndex((p, k) => !g.some((q) => q.i === k) && (p.d !== best[k][0] || p.h !== best[k][1])); hear(this.ctx, 'pencil'); if (i < 0) this.talk.say(this.w.noPencil, 'grandpa'); else { g.push({ i, d: best[i][0], h: best[i][1] }); this.desk.sel = i; this.talk.say(this.w.pencilSaid[(g.length - 1) % 3], 'grandpa'); } this.desk.ghosts = g; this.desk.angle = 90; this.desk.goal = []; this.desk.pose(); }
  /** The page that uses most more than it needs. */
  private waste(): void { let at = 0, most = -1; for (let k = 0; k < 3; k++) { const n = this.book * 3 + k, v = paper(lay(n, this.at(k))) - paper(lay(n, STORY[n].best)); if (v > most) { most = v; at = k; } } this.go(at); this.pencil(); this.talk.say(this.w.waste(at + 1), 'grandpa', 5); }
  private sew(): void { hear(this.ctx, 'page'); this.side.close(); this.hud.open = false; this.desk.edit = false; this.desk.secret = null; this.desk.ghosts = []; this.desk.speed = 110; this.desk.goal = [0]; this.film = { at: 0, t: 0, n: 0 }; this.needle = this.ctx.world.spawn({ x: CX - 300, y: Y0 - 16, image: 'needle', layer: 46 }); this.needle.alpha = 0; this.hand?.kill(); this.hand = null; this.talk.line(this.w.story[this.n]); }
  private sewing(dt: number): void {
    const f = this.film!, d = this.desk; f.t += dt; if (d.turning) { f.t = 0; return; } if (f.at === 0) { this.needle!.alpha = 1; if (f.n < 3) { const x = CX - 200 + f.n * 200, k = Math.min(1, f.t / 0.75); this.needle!.x = x - 100 + k * 130; this.needle!.y = Y0 - 16 + Math.sin(k * Math.PI) * 16; if (f.t > 0.8) { hear(this.ctx, `stitch${f.n}`); this.stitches.push(this.ctx.world.spawn({ x, y: Y0 - 16, shape: { kind: 'rect', width: 110 - f.n * 12, height: 7, color: '#fff3d0', radius: 3 }, layer: 45 })); f.n++; f.t = 0; } } else if (f.t > 0.7) { this.needle!.kill(); f.at = 1; f.n = 0; f.t = 0; hear(this.ctx, 'done'); this.show(0); } return; }
    if (f.at === 1 && d.angle > 80 && f.t > 1.7) { d.speed = 110; d.goal = [0]; f.at = 2; f.t = 0; } else if (f.at === 2 && f.t > 0.25) { f.n++; if (f.n < 3) { f.at = 1; this.show(f.n); } else { f.at = 3; const fresh = !this.mem.sewn[this.book]; this.mem.sewn[this.book] = [0, 1, 2].map((k) => lay(this.book * 3 + k, this.at(k)).map((p) => [p.d, p.h] as [number, number])); for (let k = 0; k < 3; k++) delete this.mem.pages[this.book * 3 + k]; keep(this.ctx); this.ctx.platform.event('clear', { book: this.book }); this.over = endSheet(this.ctx, this.book, fresh); } }
  }
  private show(k: number): void { const n = this.book * 3 + k, d = this.desk; for (const s of this.stitches) s.kill(); this.stitches = []; this.page = k; d.painted = true; d.set(lay(n, this.at(k))); d.angle = 0; d.speed = 42; d.goal = [90]; d.pose(); this.talk.line(n === 11 ? this.w.last[1] : this.w.story[n]); }
  private pause(): void { const w = this.w, p = (this.over = new Panel(this.ctx, 80, 0.2)), shut = (): void => { p.close(); this.over = null; this.ctx.platform.mayLeave(false); }; this.ctx.platform.mayLeave(true); p.veil('#1c2c34a0'); p.plate(0, this.reading ? 52 : 0, 560, this.reading ? 496 : 600, 'sheet'); p.text(0, 236, w.pause, 46, { color: PAL.coral, fit: 460 }); const l: [string, () => void][] = [[w.resume, shut], [w.help, () => { p.close(); this.over = helpSheet(this.ctx, () => { this.over = null; }); }], ...(this.reading ? [] : [[w.clear, () => { delete this.mem.pages[this.n]; keep(this.ctx); this.ghosts[this.n] = []; shut(); this.open(this.page); }] as [string, () => void]]), [w.board, () => this.ctx.goto('shelf')]]; l.forEach(([t, fn], i) => p.button(0, 142 - i * 104, 400, 84, i ? 'side' : 'main', fn, t, 32)); p.back = shut; }
  hands(dt: number): void {
    const { input } = this.ctx; if (input.pressed('pause') || input.pressed('back')) { this.pause(); return; } if (input.pressed('ok')) { if (this.main) this.main.go(); else if (!this.desk.turning) this.desk.fold(); return; } for (const [k, a] of (['p1', 'p2', 'p3'] as const).entries()) if (input.pressed(a) && (this.reading || this.mem.pages[this.book * 3 + k])) { this.go(k); return; } if (input.pressed('help') && !this.reading && (this.mem.pages[this.n]?.n ?? 0) >= 12) this.pencil(); this.desk.keys(dt); const p = input.pointer; if (p.pressed && (this.side.press(p.x, p.y) || this.hud.press(p.x, p.y))) return; this.desk.pointer();
  }
  update(dt: number): void {
    this.clock += dt; this.talk.update(dt); this.desk.update(dt); if (this.film) { if (this.film.at < 3) this.sewing(dt); } if (this.over) { this.over.update(dt); return; } if (this.film) return; this.side.update0(dt); this.hud.update0(dt); this.hands(dt); const h = this.hand; if (h) { if (!this.lead) { h.kill(); this.hand = null; return; } const t = (this.clock % 2.2) / 2.2, k = Math.max(0, Math.min(1, (t - 0.2) / 0.55)), q = this.desk.all[0], x = this.desk.xOf(q); h.alpha = this.ctx.input.device === 'touch' || !this.ctx.input.device || this.ctx.input.pointer.x ? (t < 0.88 ? 1 : 0) : 0; if (this.lead === 'first') { h.x = x + 62; h.y = this.desk.topY(q) - 26 + k * 74; } else if (this.lead === 'second') { h.x = x - 30; h.y = this.desk.footY(q) - 68 + k * 74; } else { h.x = 338; h.y = 260 - k * 300; if (this.desk.angle < 60) { this.lead = ''; this.hint(); } } }
  }
}
