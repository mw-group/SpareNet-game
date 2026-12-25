// Pages between the houses: the desk, tools and repairs, the box, the house of the week, one's own plans, results, the end.
import type { Actor, Ctx, UIInput } from '../../../engine/api/core';
import { HOME_AT, pic } from './art';
import { INK, PAL } from './look';
import { BARE, HOUSES, boardsOf, lightOf, measureCost, seeded, shape, type Kit, type Plan } from './rules';
import { keep, type Save, type Stay } from './save';
import { Page, langOf, say, type Lang } from './ui';
import { CALLS, HOMES, REPAIRS, T, TOOLS } from './words';

export function backdrop(ctx: Ctx): Actor { const f = ctx.screen.full, a = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'backdrop'), layer: -60 }); a.scaleX = a.scaleY = Math.max(f.width / 1700, f.height / 960); return a; }
export const weekNow = (): number => Math.floor((Date.now() / 864e5 + 3) / 7) - 2900;
export const WEEK_KIT: Kit = { ...BARE, lamp: 1, ear: true };
/** The house of a week: the same for everybody. */
export function weekPlan(n: number): Plan {
  const r = seeded(n * 31 + 5), int = (a: number, b: number): number => a + Math.floor(r() * (b - a + 1)), a = int(4, 6), b = int(4, 6), row = Array.from({ length: a }, () => int(3, 8)), other = Array.from({ length: b }, () => int(3, 8)); const sum = (q: number[]): number => q.reduce((x, y) => x + y, 0);
  for (let i = 0; sum(other) !== sum(row) && i < 200; i++) { const k = i % b, d = Math.sign(sum(row) - sum(other)); if (other[k] + d >= 3 && other[k] + d <= 9) other[k] += d; } for (let i = 0; sum(other) !== sum(row) && i < 200; i++) { const k = i % a, d = Math.sign(sum(other) - sum(row)); if (row[k] + d >= 3 && row[k] + d <= 9) row[k] += d; }
  const many = r() < 0.4 ? 2 : 1, take = r() < 0.35 ? 1 : 2, move = r() < 0.3 ? 2 : 1; return { rows: [row, other], take: take as 1 | 2, many, move, light: 26 + (many - 1) * 3, boards: 2 + many * 2, days: 4 + (many - 1) };
}
// ── A drawn house as letters ──
const ABC = '0123456789abcdefghijklmnopqrstuvwxyz'; type Own = Save['own'];
export function pack(o: Own): string { const d = [o.rows.length, o.take, o.move, ...o.rows.flatMap((r) => [r.length, ...r]), o.at.length, ...o.at.flatMap((w) => [w])], sum = d.reduce((a, b, i) => (a + b * (i * 3 + 7)) % 1296, 11); return [...d, Math.floor(sum / 36), sum % 36].map((v) => ABC[v]).join(''); }
export function unpack(code: string): Own | null {
  const d = [...code.toLowerCase().replace(/[^0-9a-z]/g, '')].map((c) => ABC.indexOf(c)); if (d.length < 9) return null; const sum = d.pop()! + 36 * d.pop()!; if (d.reduce((a, b, i) => (a + b * (i * 3 + 7)) % 1296, 11) !== sum) return null; let i = 0; const next = (): number => d[i++] ?? -1, n = next(), take = next(), move = next(); if (n < 1 || n > 2 || take < 1 || take > 2 || move < 1 || move > 2) return null; const rows: number[][] = []; for (let r = 0; r < n; r++) { const c = next(); if (c < 3 || c > 6) return null; rows.push(Array.from({ length: c }, next)); if (rows[r].some((v) => v < 3 || v > 9)) return null; } const m = next(), at = Array.from({ length: Math.max(0, m) }, next), walls = rows.reduce((a, b) => a + b.length + 1, 0); if (m < 1 || m > 2 || at.some((w) => w < 0 || w >= walls) || new Set(at).size !== m || i !== d.length) return null; return { rows, take: take as 1 | 2, move, at };
}
/** Light and boards for a drawn house: every room can be measured on the first day from one of its neighbours. */
export function ownPlan(o: Own): Plan { const p: Plan = { rows: o.rows, take: o.take, many: o.at.length, move: o.move, light: 0, boards: 2 + o.at.length * 2, days: 4 + o.at.length }, s = shape(p), need = Math.max(...s.rooms.map((r) => Math.min(...s.rooms.filter((q) => q.id !== r.id).map((q) => measureCost(s, q.id, r.id, BARE))))); return { ...p, light: Math.max(24 + o.at.length * 3, need + 6) }; }

interface P { update(dt: number): void; kill(): void }
/** One's own house as a picture, with everything that is repaired. */
function house(p: Page, ctx: Ctx, k: Save, x: number, y: number, scale: number): void { p.panel(x, y, 580 * scale, 400 * scale, 'sheet', 1); p.image(x, y, pic(ctx, 'house'), scale, 2); HOME_AT.forEach(([a, b], i) => { if (k.home[i]) p.image(x + a * scale, y + (i === 0 || i === 3 || i === 5 ? 0 : 0) - 0 + fix(i, a, b)[1] * scale, pic(ctx, `fix.${i}`), scale, 3 + (i === 0 ? 1 : 0)).x = x + fix(i, a, b)[0] * scale; }); }
/** Where the repaired parts lie on the photograph, y up. */
const fix = (i: number, _a: number, _b: number): [number, number] => ([[30, -86], [96, -6], [-20, 8], [30, -146], [126, 196], [30, -106]] as [number, number][])[i];

export class Desk implements P {
  private p!: Page; private at: number;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly to: { go(n: number): void; page(name: string): void; title(): void }) { this.at = Math.min(11, k.done); this.draw(); }
  private draw(place = 0): void {
    this.p?.kill(); const { ctx, k } = this, lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(), h = HOMES[this.at], q = HOUSES[this.at], stay = k.stay && k.stay.kind === 'house' && k.stay.n === this.at; p.panel(-300, 40, 620, 580, 'card'); p.text(-300, 278, k.ended ? say(T.all12, lang) : `${say(T.next, lang)}　${this.at + 1}/12`, 27, PAL.soft); p.text(-300, 212, say(h.name, lang), 50, PAL.title, { font: 'title', room: 400 });
    if (k.ended) { const turn = (d: number): void => { this.at = (this.at + d + 12) % 12; this.draw(p.place); }; p.button(-550, 212, 76, 76, '<', () => turn(-1), 'side', 34); p.button(-50, 212, 76, 76, '>', () => turn(1), 'side', 34); }
    // The plan in small, only its lines.
    const total = Math.max(...q.rows.map((r) => r.reduce((a, b) => a + b, 0))), u = Math.min(30, 520 / total); q.rows.forEach((r, i) => { let x = -300 - (total * u) / 2; r.forEach((w) => { const y = q.rows.length > 1 ? 104 - i * 98 : 58; p.panel(x + (w * u) / 2, y, w * u - 5, 76, 'room', 1); p.text(x + (w * u) / 2, y, String(w), Math.min(32, w * u - 6), INK, { font: 'title' }); x += w * u; }); });
    p.text(-300, -76, `${say(T.over, lang, `${q.days}`).replace(/^第 |^Day /, lang === 0 ? 'Days: ' : '')}`, 1, INK).alpha = 0; if (k.best[this.at]) p.text(-300, -76, say(T.best, lang, k.best[this.at]!), 27, PAL.good); p.button(-300, -164, 480, 108, say(stay ? T.resume : T.start, lang), () => this.to.go(this.at), 'main', 40);
    house(p, ctx, k, 330, 108, 0.98); const cells: [string, string, string][] = [['shop', 'icon.lamp', say(T.shop, lang)], ['box', 'icon.box', say(T.box, lang)], ['week', 'icon.week', say(T.week, lang)], ['own', 'icon.plan', say(T.own, lang)]]; cells.forEach(([n, ic, t], i) => { const x = 128 + (i % 2) * 306 + 50, y = -150 - Math.floor(i / 2) * 104, off = (n === 'week' && k.done < 3) || (n === 'own' && !k.ended); p.button(x, y, 294, 92, '', () => { if (off) { ctx.audio.play('no', { volume: 0.5 }); return; } this.to.page(n); }, off ? 'dull' : 'side'); p.image(x - 108, y, pic(ctx, off ? 'icon.lock' : ic), 0.95); p.text(x + 28, y, off ? say(n === 'week' ? T.locked : T.lockedOwn, lang) : t, off ? 24 : 28, off ? '#6a5e50' : INK, { room: 200 }); });
    p.button(-500, -306, 220, 76, say(T.back, lang), () => this.to.title(), 'side', 28); p.panel(-210, -306, 300, 76, 'note', 1); p.image(-300, -306, pic(ctx, 'icon.coin'), 0.95); p.text(-180, -305, String(k.money), 36, INK, { font: 'title' }); p.first(place || (k.ended ? 2 : 0)); if (ctx.input.device !== 'touch') p.point(); p.back = () => this.to.title();
  }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}

export class Shop implements P {
  private p!: Page;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly back: () => void) { this.draw(); }
  private draw(place = 0): void {
    this.p?.kill(); const { ctx, k } = this, lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(); p.panel(-306, 40, 640, 610, 'card'); p.text(-306, 306, say(T.shop, lang), 36, PAL.title, { font: 'title' }); const kit = k.kit, level = (key: string): number => { const v = kit[key as keyof Kit]; return typeof v === 'number' ? v : v ? 1 : 0; }, no = (): void => ctx.audio.play('no', { volume: 0.5 }), done = (): void => { ctx.audio.play('buy', { volume: 0.6 }); keep(ctx, k); this.draw(p.place); };
    TOOLS.forEach((t, i) => { const y = 226 - i * 108, l = level(t.key), out = l >= t.cost.length, c = t.cost[l], ok = !out && k.money >= c; p.panel(-306, y, 604, 98, 'room', 1); p.image(-562, y, pic(ctx, t.pic), 1.1); p.text(-514, y + 22, say(t.name, lang) + (t.cost.length > 1 ? `　${l}/${t.cost.length}` : ''), 28, INK, { align: 'left', room: 360 }); p.text(-514, y - 20, say(t.does, lang), 24, PAL.soft, { align: 'left', room: 366 }); if (out) p.text(-78, y, say(T.have, lang), 27, PAL.good, { room: 130 }); else { p.button(-78, y, 134, 76, '', () => { if (!ok) { no(); return; } k.money -= c; if (t.key === 'lamp' || t.key === 'boards') kit[t.key]++; else kit[t.key] = true; done(); }, ok ? 'main' : 'dull'); p.image(-114, y, pic(ctx, 'icon.coin'), 0.62); p.text(-60, y, String(c), 32, ok ? '#f8eeda' : '#6a5e50'); } });
    house(p, ctx, k, 330, 154, 0.88); p.text(330, -52, say(T.home, lang), 30, PAL.cream, { font: 'title' }); REPAIRS.forEach((r, i) => { const x = 154 + (i % 3) * 178, y = -114 - Math.floor(i / 2 / 1.5) * 90, has = k.home[i], ok = !has && k.money >= 40; p.button(x, y, 168, 80, '', () => { if (!ok) { if (!has) no(); return; } k.money -= 40; k.home[i] = true; done(); }, has ? 'on' : ok ? 'side' : 'dull'); p.text(x, y + 15, say(r, lang), 25, has || ok ? INK : '#6a5e50', { room: 150 }); if (has) p.image(x, y - 18, pic(ctx, 'icon.tick'), 0.5); else { p.image(x - 22, y - 18, pic(ctx, 'icon.coin'), 0.4); p.text(x + 12, y - 18, '40', 24, ok ? INK : '#6a5e50'); } });
    p.button(-500, -312, 220, 74, say(T.back, lang), this.back, 'side', 28); p.panel(420, -312, 260, 74, 'note', 1); p.image(344, -312, pic(ctx, 'icon.coin'), 0.95); p.text(446, -311, String(k.money), 36, INK, { font: 'title' }); p.first(place); if (ctx.input.device !== 'touch') p.point(); p.back = this.back;
  }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}

export class Box implements P {
  private p!: Page; private at = -1;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly back: () => void) { this.at = k.done - 1; this.draw(); }
  private draw(place = 0): void {
    this.p?.kill(); const { ctx, k } = this, lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(), n = k.done; p.panel(0, 34, 1200, 620, 'card'); p.text(0, 306, say(T.box, lang), 36, PAL.title, { font: 'title' });
    for (let i = 0; i < 12; i++) { const x = -500 + (i % 6) * 200, y = 196 - Math.floor(i / 6) * 176, has = i < n; if (has) { p.button(x, y, 184, 164, '', () => { this.at = i; this.draw(p.place); }, i === this.at ? 'gold' : 'side'); p.image(x, y, pic(ctx, `item.${i}`), 1); } else p.panel(x, y, 184, 164, 'floor', 1); }
    if (this.at >= 0) { const h = HOMES[this.at]; p.text(0, -106, say(h.item, lang), 34, PAL.title, { font: 'title', room: 1100 }); p.text(0, -164, say(h.note, lang), 28, INK, { wrap: 1080 }); p.text(0, -222, say(h.name, lang), 25, PAL.soft); } p.button(0, -318, 240, 70, say(T.back, lang), this.back, 'main', 28); p.first(place); if (ctx.input.device !== 'touch') p.point(); p.back = this.back;
  }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}

export class Weeks implements P {
  private p: Page;
  constructor(ctx: Ctx, k: Save, go: (n: number) => void, back: () => void) {
    const lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(), now = weekNow(); p.panel(0, 20, 1180, 640, 'card'); p.text(0, 284, say(T.week, lang), 42, PAL.title, { font: 'title' }); p.text(0, 226, say(T.weekText, lang), 27, INK, { wrap: 1060 }); const q = weekPlan(now), total = q.rows[0].reduce((a, b) => a + b, 0), u = Math.min(24, 640 / total); q.rows.forEach((r, i) => { let x = -270 - (total * u) / 2 + 40; r.forEach((w) => { p.panel(x + (w * u) / 2, 122 - i * 80, w * u - 4, 66, 'room', 1); p.text(x + (w * u) / 2, 122 - i * 80, String(w), 28, INK, { font: 'title' }); x += w * u; }); });
    const best = k.weeks[now]; p.button(350, 82, 400, 130, '', () => go(now), 'main'); p.text(350, 104, say(k.stay?.kind === 'week' && k.stay.n === now ? T.resume : T.start, lang), 36, '#f8eeda', { room: 370 }); p.text(350, 56, best ? say(T.best, lang, best) : say(T.weekN, lang, now), 25, '#f0dcc0');
    for (let i = 1; i <= 10; i++) { const n = now - i, x = -460 + ((i - 1) % 5) * 230, y = -72 - Math.floor((i - 1) / 5) * 104, b = k.weeks[n]; p.button(x, y, 214, 92, '', () => go(n), b ? 'on' : 'side'); p.text(x, y + 18, say(T.weekN, lang, n), 26, INK, { room: 194 }); p.text(x, y - 20, b ? say(T.best, lang, b) : `${weekPlan(n).rows.map((r) => r.length).join(' + ')}`, 24, PAL.soft, { room: 194 }); }
    p.button(0, -266, 260, 70, say(T.back, lang), back, 'side', 28); if (ctx.input.device !== 'touch') p.point(); p.back = back;
  }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}

export class Draw implements P {
  private p!: Page; private room = -1; private field: UIInput | null = null; private note = ''; private lang: Lang;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly go: () => void, readonly back: () => void) { this.lang = langOf(ctx); this.draw(); }
  private draw(place = 0): void {
    this.p?.kill(); const { ctx, k, lang } = this, o = k.own, p = this.p = new Page(ctx, 60).awake(), s = shape({ rows: o.rows, take: 2, many: 1, move: 1, light: 0, boards: 0, days: 0 }), total = Math.max(...o.rows.map((r) => r.reduce((a, b) => a + b, 0))), u = Math.min(46, 1100 / total), x0 = (-total * u) / 2, change = (fn: () => void): (() => void) => () => { fn(); this.note = ''; keep(ctx, k); this.draw(p.place); }; p.panel(0, 102, 1210, 484, 'sheet'); p.text(0, 320, this.note || say(T.ownTip, lang), 26, this.note ? PAL.red : INK, { room: 1140 });
    for (const r of s.rooms) { const x = x0 + r.mid * u, y = r.row ? 50 : 188, a = p.panel(x, y, r.wide * u - 8, 104, this.room === r.id ? 'roomOn' : 'room', 2); p.text(x, y, String(r.wide), 46, INK, { font: 'title' }); p.spot(x, y, r.wide * u - 10, 104, () => { this.room = this.room === r.id ? -1 : r.id; this.draw(p.place); }, a); }
    for (let w = 0; w < s.walls; w++) { const [a, b] = s.side[w], x = x0 + (b >= 0 ? s.rooms[b].from : s.rooms[a].from + s.rooms[a].wide) * u, y = s.rowOf[w] ? 50 : 188, py = s.rowOf[w] ? y - 84 : y + 84, on = o.at.includes(w); p.panel(x, y, 9, 110, 'wall', 3); const pin = p.image(x, py, pic(ctx, 'pin'), 1.02, 5); if (on) p.image(x, py, pic(ctx, 'icon.hollow'), 0.74, 7); p.spot(x, py, 62, 62, change(() => { if (on) o.at = o.at.filter((q) => q !== w); else o.at = [...o.at, w].slice(-2); }), pin); }
    // The chosen room, or the row as a whole.
    const y1 = -104; if (this.room >= 0 && s.rooms[this.room]) { const r = s.rooms[this.room], row = o.rows[r.row]; p.button(-430, y1, 84, 62, '−', change(() => { row[r.i] = Math.max(3, row[r.i] - 1); }), row[r.i] > 3 ? 'side' : 'dull', 40); p.text(-346, y1, String(row[r.i]), 40, INK, { font: 'title' }); p.button(-262, y1, 84, 62, '+', change(() => { row[r.i] = Math.min(9, row[r.i] + 1); }), row[r.i] < 9 ? 'side' : 'dull', 40); p.button(-60, y1, 280, 62, say(T.ownAdd, lang), change(() => { if (row.length < 6) { row.splice(r.i + 1, 0, 5); o.at = []; } }), row.length < 6 ? 'side' : 'dull', 27); p.button(240, y1, 280, 62, say(T.ownDel, lang), change(() => { if (row.length > 3) { row.splice(r.i, 1); o.at = []; this.room = -1; } }), row.length > 3 ? 'side' : 'dull', 27); }
    else { p.button(-190, y1, 340, 62, say(T.ownTake, lang, o.take), change(() => { o.take = o.take === 2 ? 1 : 2; }), 'side', 27); p.button(190, y1, 340, 62, say(T.ownMove, lang, o.move), change(() => { o.move = o.move === 2 ? 1 : 2; }), 'side', 27); }
    const ok = o.at.length > 0; p.button(-420, -214, 340, 96, say(T.ownTry, lang), () => { if (!ok) { ctx.audio.play('no', { volume: 0.5 }); this.note = say(T.ownNone, lang); this.draw(p.place); return; } this.go(); }, ok ? 'main' : 'dull', 32); p.button(-420, -314, 340, 70, say(T.back, lang), this.back, 'side', 28); p.panel(180, -262, 780, 168, 'card'); p.text(-10, -206, say(T.ownCode, lang), 25, PAL.soft); p.text(-10, -250, ok ? pack(o) : '…', 27, INK, { room: 370 }); p.text(372, -206, say(T.ownType, lang), 25, PAL.soft, { room: 370 });
    this.field ??= ctx.ui.input({ anchor: 'center', dx: 372, dy: -254, width: 350, height: 54, size: 26, max: 40, color: INK, background: '#fffaf0', onEnter: () => this.read() }); p.button(372, -312, 200, 52, 'OK', () => this.read(), 'side', 26); p.first(place); if (ctx.input.device !== 'touch') p.point(); p.back = this.back;
  }
  private read(): void { const o = unpack(this.field?.value ?? ''); if (o) { this.k.own = o; keep(this.ctx, this.k); this.note = ''; this.room = -1; this.ctx.audio.play('buy', { volume: 0.5 }); } else { this.note = say(T.ownBad, this.lang); this.ctx.audio.play('no', { volume: 0.5 }); } this.draw(); }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}

export interface Won { stay: Stay; days: number; wage: number; early: number; first: boolean }
export class After implements P {
  private p!: Page;
  constructor(readonly ctx: Ctx, k: Save, readonly w: Won, readonly to: () => void) {
    const lang = langOf(ctx), { stay } = w, p = this.p = new Page(ctx, 60).awake(), home = stay.kind === 'house', h = home ? HOMES[stay.n] : null; p.panel(0, 40, 1120, 590, 'card'); p.text(0, 284, h ? say(h.name, lang) : say(stay.kind === 'week' ? T.week : T.own, lang), 42, PAL.title, { font: 'title', room: 1000 });
    if (h) { p.panel(-300, 66, 330, 330, 'sheet', 1); const a = p.image(-300, 70, pic(ctx, `item.${stay.n}`), 0.4); void a.tween({ scaleX: 1.9, scaleY: 1.9 }, 0.6, 'back'); p.text(210, 204, say(T.fell, lang), 25, PAL.soft); p.text(210, 154, say(h.item, lang), 38, INK, { font: 'title', room: 620 }); p.text(210, 76, say(h.note, lang), 28, INK, { wrap: 600 }); p.text(210, -28, `${say(T.days, lang, w.days)}${w.early > 0 ? '　' + say(T.early, lang, w.early) : ''}`, 28, w.early > 0 ? PAL.good : PAL.soft, { room: 600 }); if (w.wage) { p.image(120, -86, pic(ctx, 'icon.coin'), 0.8); p.text(240, -85, say(T.wage, lang, w.wage), 32, INK, { room: 300 }); } }
    else { p.text(0, 120, say(T.ownDone, lang, w.days), 48, INK, { font: 'title', room: 1000 }); p.image(0, 0, pic(ctx, 'icon.tick'), 1.8); const b = stay.kind === 'week' ? k.weeks[stay.n] : 0; if (b) p.text(0, -90, say(T.best, lang, b), 30, PAL.good); }
    const call = home && w.first ? CALLS[stay.n] : undefined; p.button(0, -196, 420, 92, say(T.go, lang), () => { if (call) { this.call(k, say(call, lang)); return; } this.to(); }, 'main', 36); if (ctx.input.device !== 'touch') p.point();
  }
  private call(_k: Save, text: string): void { this.p.kill(); const { ctx } = this, lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(); ctx.audio.play('phone', { volume: 0.5 }); p.panel(0, 20, 1000, 400, 'card'); p.image(-350, 30, pic(ctx, 'face.s'), 1.2); p.text(110, 158, say(T.whoS, lang), 30, PAL.title, { font: 'title' }); p.image(-10 - 80, 158, pic(ctx, 'icon.phone'), 0.7); p.text(110, 44, text, 32, INK, { wrap: 620 }); p.button(110, -110, 320, 84, say(T.go, lang), this.to, 'main', 32); if (ctx.input.device !== 'touch') p.point(); }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}
export class Out implements P {
  private p: Page;
  constructor(ctx: Ctx, fare: number, again: () => void, away: () => void) { const lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(); p.panel(0, 20, 940, 480, 'card'); for (let i = 0; i < 3; i++) p.image((i - 1) * 90, 190, pic(ctx, 'icon.spent'), 1.4); p.text(0, 100, say(T.out, lang), 44, PAL.title, { font: 'title', room: 860 }); p.text(0, 6, say(T.outText, lang, fare), 29, INK, { wrap: 800 }); p.button(-170, -140, 320, 92, say(T.retry, lang), again, 'main', 34); p.button(190, -140, 280, 84, say(T.desk, lang), away, 'side', 28); if (ctx.input.device !== 'touch') p.point(); }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}
export class End implements P {
  private p!: Page; private at = 0;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly to: () => void) { this.draw(); }
  private draw(): void {
    this.p?.kill(); const { ctx, k } = this, lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(), next = (): void => { this.at++; if (this.at > 3) this.to(); else this.draw(); }, lines = [T.end1, T.end2, T.end3, T.end4];
    if (this.at < 2) house(p, ctx, k, 0, 96, 1); else { p.panel(0, 100, 380, 440, 'sheet', 1); p.image(0, 100, pic(ctx, 'item.11'), 2.7, 2); } p.panel(0, -200, 1120, 130, 'card'); p.text(0, -200, say(lines[this.at], lang), this.at < 2 ? 40 : 30, INK, { font: this.at < 2 ? 'title' : 'text', wrap: 1050 }); if (this.at === 3) p.text(0, 336, say(T.total, lang, 12, k.nights), 26, PAL.cream); p.button(0, -312, 300, 74, say(this.at === 3 ? T.desk : T.go, lang), next, 'main', 32); if (ctx.input.device !== 'touch') p.point();
  }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}
void lightOf; void boardsOf;
