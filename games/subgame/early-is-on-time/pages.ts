// Pages between the nights: the pier, what is on the boat, the painted canopy, a night of one's own, the result, the end.
import type { Actor, Ctx, UIInput } from '../../../engine/api/core';
import { pic } from './art';
import { INK, PAL } from './look';
import { FULL, NIGHTS, PAINT, PAINTS, PRICE, TOL, TOOLS, away, ownNight, pack, plan, spots, unpack, type P } from './rules';
import { keep, type Save } from './save';
import { Page, langOf, say, type Line } from './ui';
import { AFTER, BEFORE, NAME, PAINTED, T, TOOLS_, VILLAGES } from './words';

export function backdrop(ctx: Ctx): Actor { const f = ctx.screen.full, a = ctx.world.spawn({ x: 0, y: 0, image: pic(ctx, 'paper'), layer: -60 }); a.scaleX = a.scaleY = Math.max(f.width / 1700, f.height / 960); return a; }
interface Part { update(dt: number): void; kill(): void }
const point = (ctx: Ctx, p: Page): void => { if (ctx.input.device !== 'touch') p.point(); };
/** The boat as it looks now, with its painting and ribbons. */
export function boatPic(p: Page, ctx: Ctx, k: Save, x: number, y: number, s: number): void {
  p.image(x - 78 * s, y + 29 * s, pic(ctx, 'wu.0'), 0.86 * s, 2); p.image(x, y, pic(ctx, 'boat'), s, 3); p.image(x + 12 * s, y + 34 * s, pic(ctx, 'ling.0'), 0.92 * s, 3.2); p.image(x - 36 * s, y + 18 * s, pic(ctx, 'canopy'), s, 3.4); p.image(x + 42 * s, y + 18 * s, pic(ctx, 'drum'), s, 3.5); if (k.paint >= 0) p.image(x - 36 * s, y + 16 * s, pic(ctx, `paint.${k.paint}`), 0.72 * s, 3.6); for (let i = 0; i < Math.min(4, k.ribbons.length); i++) { const a = p.image(x + (84 + i * 3) * s, y + (10 - i * 7) * s, pic(ctx, 'ribbonb'), 0.6 * s, 3.7); a.scaleX = -0.6 * s; }
}
const purse = (p: Page, ctx: Ctx, k: Save, x: number, y: number): void => { p.panel(x, y, 220, 72, 'note', 1); p.image(x - 66, y, pic(ctx, 'icon.coin'), 1); p.text(x + 26, y, String(k.coins), 36, INK, { font: 'num' }); };
/** River in small with its banks: north above, south below. */
function chart(p: Page, ctx: Ctx, banks: { x: number; y: number; on: number[]; soft?: number[] }[], x: number, y: number, w: number): void { const h = w * 0.3; p.panel(x, y, w, h, 'water', 1); for (const b of banks) { const bx = x + (b.x / 1200 - 0.5) * (w - 60), by = y + (b.y ? -1 : 1) * (h / 2 + 2); p.image(bx, by, pic(ctx, 'lamp.on'), 1.15, 3); } p.image(x, y, pic(ctx, 'icon.boat'), 1.05, 3); }

export class Pier implements Part {
  private p!: Page; private at: number;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly to: { go(n: number): void; page(n: string): void; title(): void }) { this.at = Math.min(23, k.done); this.draw(); }
  private draw(place = 0): void {
    this.p?.kill(); const { ctx, k, at } = this, lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(), n = NIGHTS[at], [who, line] = BEFORE[at];
    p.panel(-250, 20, 700, 620, 'card'); p.text(-250, 288, say(T.of, lang, at + 1), 27, PAL.soft); p.text(-250, 230, say(VILLAGES[at], lang), 54, PAL.gold, { font: 'title', room: 440 }); const last = Math.min(23, k.done), turn = (d: number): void => { this.at = Math.max(0, Math.min(last, at + d)); this.draw(p.place); }; if (last > 0) { p.button(-548, 232, 76, 76, '<', () => turn(-1), at > 0 ? 'side' : 'dull', 34); p.button(48, 232, 76, 76, '>', () => turn(1), at < last ? 'side' : 'dull', 34); }
    chart(p, ctx, n.banks, -250, 112, 420); const marks: [string, Line][] = [...(n.drift ? [['icon.flow', T.drift] as [string, Line]] : []), ...(n.wind ? [['icon.wind', T.wind] as [string, Line]] : []), ...(n.banks.some((b) => b.soft.length) ? [['icon.sound', T.softN] as [string, Line]] : [])]; p.text(-250, 12, `${say(T.bpm, lang, n.bpm)}${k.best[at] ? '　' + say(T.best, lang, k.best[at]!) : ''}`, 26, INK, { room: 640 }); marks.forEach(([im, l], i) => { const x = -250 + (i - (marks.length - 1) / 2) * 310; p.image(x - 112, -34, pic(ctx, im), 0.7); p.text(x + 20, -34, say(l, lang), 25, PAL.sky, { room: 220 }); }); if (k.ribbons.includes(at)) p.image(-20, 112, pic(ctx, 'icon.ribbon'), 1.2, 5);
    p.panel(-250, -112, 660, 92, 'note', 1); p.image(-526, -100, pic(ctx, `face.${who}`), 0.66, 4); p.text(-206, -112, say(line, lang), 26, INK, { wrap: 520 }); p.button(-250, -222, 520, 100, say(T.start, lang), () => this.to.go(at), 'main', 44);
    p.panel(350, 178, 440, 304, 'card'); boatPic(p, ctx, k, 350, 156, 1.7); p.text(350, 52, say(T.ribbons, lang, k.ribbons.length), 26, PAL.soft);
    ([['shop', 'icon.oar', T.shop], ['paint', 'icon.brush', T.paint], ['own', 'icon.pen', T.own]] as [string, string, Line][]).forEach(([n2, ic, l], i) => { const y = -30 - i * 94, off = n2 === 'own' && !k.ended; p.button(350, y, 440, 84, '', () => { if (off) { ctx.audio.play('no', { volume: 0.5 }); return; } this.to.page(n2); }, off ? 'dull' : 'side'); p.image(178, y, pic(ctx, off ? 'icon.lock' : ic), 1); p.text(376, y, say(off ? T.ownLock : l, lang), 29, off ? PAL.soft : INK, { room: 310 }); });
    p.button(-500, -328, 200, 58, say(T.back, lang), () => this.to.title(), 'side', 27); purse(p, ctx, k, 460, -318); p.first(place || (last > 0 ? 2 : 0)); point(ctx, p); p.back = () => this.to.title();
  }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}

export class Shop implements Part {
  private p!: Page;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly back: () => void) { this.draw(); }
  private draw(place = 0): void {
    this.p?.kill(); const { ctx, k } = this, lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(); p.text(0, 318, say(T.shop, lang), 44, PAL.gold, { font: 'title' });
    TOOLS.forEach((t, i) => { const x = i % 2 ? 306 : -306, y = i < 2 ? 160 : -112, l = k.kit[t], cost = PRICE[t][l], out = l >= 2, ok = !out && k.coins >= cost; p.panel(x, y, 592, 256, 'card'); p.image(x - 214, y + 40, pic(ctx, `icon.${t}`), 2.1); p.text(x - 134, y + 82, say(TOOLS_[t].name, lang), 36, PAL.gold, { align: 'left', font: 'title', room: 400 }); p.text(x - 134, y + 24, say(TOOLS_[t].does, lang), 26, INK, { align: 'left', room: 410 }); for (let q = 0; q < 2; q++) { const a = p.image(x - 236 + q * 44, y - 70, pic(ctx, 'lamp.' + (q < l ? 'on' : 'off')), 1.3); void a; }
      if (out) p.text(x + 70, y - 66, say(T.have, lang), 30, PAL.good); else { p.button(x + 80, y - 66, 380, 86, '', () => { if (!ok) { ctx.audio.play('no', { volume: 0.5 }); return; } k.coins -= cost; k.kit[t]++; ctx.audio.play('buy', { volume: 0.6 }); keep(ctx, k); this.draw(p.place); }, ok ? 'main' : 'dull'); p.image(x - 58, y - 66, pic(ctx, 'icon.coin'), 0.95); p.text(x + 96, y - 66, ok ? String(cost) : `${cost}　${say(T.few, lang, cost - k.coins)}`, 30, ok ? PAL.dark : PAL.soft, { room: 260 }); } });
    p.button(-500, -304, 220, 74, say(T.back, lang), this.back, 'side', 28); purse(p, ctx, k, 480, -304); p.first(place); point(ctx, p); p.back = this.back;
  }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}

export class Canopy implements Part {
  private p!: Page; private at: number;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly back: () => void) { this.at = Math.max(0, k.paint); this.draw(); }
  private draw(place = 0): void {
    this.p?.kill(); const { ctx, k, at } = this, lang = langOf(ctx), p = this.p = new Page(ctx, 60).awake(); p.panel(-250, 30, 700, 640, 'card'); for (let i = 0; i < PAINTS; i++) { const x = -250 + ((i % 4) - 1.5) * 166, y = 256 - Math.floor(i / 4) * 150, has = k.paints.includes(i); p.button(x, y, 154, 138, '', () => { this.at = i; this.draw(p.place); }, i === at ? 'on' : 'side'); const a = p.image(x, y, pic(ctx, `paint.${i}`), 2.1); a.alpha = has ? 1 : 0.45; if (k.paint === i) p.image(x + 54, y + 46, pic(ctx, 'icon.tick'), 0.6, 5); }
    const has = k.paints.includes(at), ok = has || k.coins >= PAINT; p.panel(370, 80, 440, 500, 'card'); boatPic(p, ctx, { ...k, paint: at }, 370, 180, 1.8); p.text(370, 32, say(PAINTED[at], lang), 44, PAL.gold, { font: 'title' }); if (k.paint === at) p.text(370, -84, say(T.pick, lang), 30, PAL.good); else { p.button(370, -84, 360, 90, '', () => { if (!ok) { ctx.audio.play('no', { volume: 0.5 }); return; } if (!has) { k.coins -= PAINT; k.paints.push(at); ctx.audio.play('buy', { volume: 0.6 }); } k.paint = at; keep(ctx, k); this.draw(p.place); }, ok ? 'main' : 'dull'); if (!has) p.image(256, -84, pic(ctx, 'icon.coin'), 0.95); p.text(has ? 370 : 390, -84, has ? say(T.put, lang) : ok ? String(PAINT) : say(T.few, lang, PAINT - k.coins), 32, ok ? PAL.dark : PAL.soft, { room: 230 }); }
    p.button(236, -304, 220, 74, say(T.back, lang), this.back, 'side', 28); purse(p, ctx, k, 480, -304); p.first(place || at); point(ctx, p); p.back = this.back;
  }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); }
}

export class OwnPage implements Part {
  private p!: Page; private at = 0; private field: UIInput | null = null; private typed = ''; private note: Line | null = null; private places: { p: P; slack: number }[] = [];
  constructor(readonly ctx: Ctx, readonly k: Save, readonly go: () => void, readonly back: () => void) { this.find(); this.draw(); }
  private find(): void { this.places = this.k.own.banks.every((b) => b.on.length > 1) ? spots(ownNight(this.k.own), TOL[1]) : []; }
  private draw(place = 0): void {
    this.p?.kill(); this.field?.remove(); this.field = null; const { ctx, k } = this, lang = langOf(ctx), o = k.own, p = this.p = new Page(ctx, 60).awake(), redo = (): void => { k.ownBest = null; k.friend = null; this.note = null; this.find(); keep(ctx, k); this.draw(p.place); }, no = (): void => ctx.audio.play('no', { volume: 0.5 }), cur = o.banks[this.at];
    p.panel(0, 150, 1220, 404, 'card'); p.text(0, 330, say(T.ownT, lang), 26, PAL.soft, { room: 1140 }); p.panel(0, 206, 1040, 150, 'water', 1); p.text(0, 206, this.note ? say(this.note, lang) : this.places.length ? say(T.look, lang, this.places.length) : o.banks.every((b) => b.on.length > 1) ? say(T.none, lang) : say(T.few1, lang), 27, this.places.length ? PAL.good : PAL.gold, { room: 940 });
    o.banks.forEach((b, i) => { const x = (b.x / 1200 - 0.5) * 960, y = b.y ? 122 : 290; p.button(x, y, 96, 62, '', () => { this.at = i; this.draw(p.place); }, i === this.at ? 'on' : 'side'); p.image(x, y, pic(ctx, 'lamp.on'), 1.2); });
    p.button(-548, 30, 84, 78, '<', () => { cur.x = Math.max(0, cur.x - 40); redo(); }, 'side', 34); p.button(-452, 30, 84, 78, '>', () => { cur.x = Math.min(1200, cur.x + 40); redo(); }, 'side', 34); p.button(-306, 30, 188, 78, say(T.side, lang), () => { cur.y = cur.y ? 0 : 500; redo(); }, 'side', 25);
    for (let l = 1; l <= 8; l++) { const x = -154 + (l - 1) * 78, on = cur.on.includes(l); p.button(x, 30, 72, 78, '', () => { cur.on = on ? cur.on.filter((q) => q !== l) : [...cur.on, l].sort(); redo(); }, on ? 'on' : 'side'); p.image(x, 30, pic(ctx, on ? 'lamp.on' : 'lamp.off'), 1.35); } p.button(536, 30, 106, 78, '−', () => { if (o.banks.length < 2) { no(); return; } o.banks.splice(this.at, 1); this.at = 0; redo(); }, o.banks.length > 1 ? 'side' : 'dull', 36);
    p.button(-440, -112, 330, 84, say(T.add, lang), () => { if (o.banks.length > 3) { no(); return; } const free = [240, 600, 960, 120, 1080, 440].flatMap((x) => [0, 500].map((y) => ({ x, y: y as 0 | 500 }))).find((q) => o.banks.every((b) => b.y !== q.y || Math.abs(b.x - q.x) >= 380)); if (!free) { no(); return; } o.banks.push({ ...free, on: [1, 3, 5] }); this.at = o.banks.length - 1; redo(); }, o.banks.length < 4 ? 'side' : 'dull', 28); p.button(-222, -112, 78, 84, '−', () => { o.bpm = Math.max(80, o.bpm - 5); redo(); }, 'side', 36); p.panel(-84, -112, 176, 84, 'note', 1); p.text(-84, -112, say(T.tempo, lang, o.bpm), 27, INK, { room: 160 }); p.button(54, -112, 78, 84, '+', () => { o.bpm = Math.min(125, o.bpm + 5); redo(); }, 'side', 36);
    const ok = this.places.length > 0; p.button(368, -112, 440, 92, say(T.ownGo, lang), () => { if (!ok) { no(); return; } this.go(); }, ok ? 'main' : 'dull', 38); p.button(-500, -270, 220, 78, say(T.back, lang), this.back, 'side', 28);
    p.panel(120, -262, 980, 162, 'card'); p.text(-150, -212, say(T.letters, lang), 25, PAL.soft); p.text(-150, -266, ok && k.ownBest ? pack(o, k.ownBest) : ok ? pack(o, null) : '…', 28, INK, { room: 400, font: 'num' }); if (k.friend) p.text(-150, -314, say(T.friend, lang, k.friend.r), 24, PAL.sky, { room: 420 }); p.text(320, -212, say(T.typed, lang), 25, PAL.soft); this.field = ctx.ui.input({ anchor: 'center', dx: 290, dy: -268, width: 300, height: 58, size: 26, max: 40, color: '#1d2c52', background: '#fbeecb', onEnter: () => this.take() }); p.button(536, -268, 110, 70, 'OK', () => this.take(), 'side', 28); p.first(place); point(ctx, p); p.back = this.back;
  }
  private take(): void { const got = unpack(this.field?.value ?? this.typed); if (!got) { this.note = T.wrong; this.ctx.audio.play('no', { volume: 0.5 }); this.draw(this.p.place); return; } const { k } = this; k.own = got.own; k.friend = got.best; k.ownBest = null; this.note = got.best ? T.friendAt : null; this.at = 0; this.find(); keep(this.ctx, k); this.ctx.audio.play('light', { volume: 0.5 }); this.draw(this.p.place); }
  update(dt: number): void { this.p.update(dt); }
  kill(): void { this.p.kill(); this.field?.remove(); this.field = null; }
}

export interface Won { n: number; won: boolean; rounds: number; coins: number; ribbon: boolean; own: boolean; first: boolean }
export class After implements Part {
  private p: Page; private men: Actor[] = []; private age = 0; private pose = -1;
  constructor(readonly ctx: Ctx, k: Save, readonly w: Won, next: () => void, again: () => void) {
    const lang = langOf(ctx), p = this.p = new Page(ctx, 60); p.text(0, 300, w.own ? say(T.own, lang) : say(VILLAGES[w.n], lang), 46, PAL.gold, { font: 'title' }); for (let i = 0; i < FULL; i++) p.image(-168 + i * 112, 206, pic(ctx, w.won ? 'big.1' : 'big.0'), 1, 3); p.panel(0, 48, 980, 176, 'card'); p.text(0, 82, w.won ? (w.own ? say(T.won, lang) : say(AFTER[w.n], lang)) : say(T.lost, lang), 34, INK, { wrap: 900 }); p.text(0, -6, w.won ? say(T.rounds, lang, w.rounds) : say(T.lostS, lang), 27, PAL.soft);
    if (!w.own) { p.panel(w.ribbon ? -250 : 0, -92, 260, 78, 'note', 1); const x = w.ribbon ? -250 : 0; p.image(x - 70, -92, pic(ctx, 'icon.coin'), 1); p.text(x + 28, -92, `+${w.coins}`, 36, INK, { font: 'num' }); if (w.ribbon) { p.panel(160, -92, 520, 78, 'note', 1); p.image(-60, -92, pic(ctx, 'icon.ribbon'), 1); p.text(190, -92, say(T.ribbon, lang), 25, PAL.gold, { room: 420 }); } }
    p.button(w.won ? 150 : -150, -236, 280, 86, w.won ? say(T.go, lang) : say(T.pier, lang), next, w.won ? 'main' : 'side', w.won ? 36 : 28); p.button(w.won ? -160 : 160, -236, 280, 86, say(T.again, lang), again, w.won ? 'side' : 'main', w.won ? 28 : 36); p.first(w.won ? 0 : 1); p.back = next; point(ctx, p); for (const [i, x] of [-520, -440, 440, 520].entries()) this.men.push(p.image(x, -226, pic(ctx, `dance.${i % 3}.0`), 1.5, 3)); void k;
  }
  update(dt: number): void { this.p.update(dt); this.age += dt; const q = this.w.won ? [3, 1, 3, 2][Math.floor(this.age * 3.2) % 4] : 0; if (q !== this.pose) { this.pose = q; this.men.forEach((a, i) => a.setImage(pic(this.ctx, `dance.${i % 3}.${q}`))); } }
  kill(): void { this.p.kill(); }
}
/** The half-mended bridge. They walk on from both ends and dance on what there is. */
export class End implements Part {
  private p: Page | null = null; private men: { a: Actor; kind: number; to: number; pose: number }[] = []; private age = 0; private at = 0; private beat = -1;
  constructor(readonly ctx: Ctx, readonly k: Save, readonly done: () => void) {
    const s = (n: string, x: number, y: number, l: number, q = 1): Actor => { const a = ctx.world.spawn({ x, y, image: pic(ctx, n), layer: l }); a.scaleX = a.scaleY = q; return a; }, W = ctx.screen.full.width / 2; for (const i of [0, 1, 2]) { s('tree.' + i, -W + 60 + i * 70, 236, 4, 0.9); s('tree.' + (2 - i), W - 60 - i * 70, 236, 4, 0.9); } s('house.1', -W + 260, 232, 4); s('house.0', W - 270, 232, 4); s('bridge', 0, 20, 5, 1.7); for (let i = 0; i < 12; i++) { const left = i < 6, kind = i % 4, x = left ? -W - 40 - i * 60 : W + 40 + (i - 6) * 60; this.men.push({ a: s(`dance.${kind}.0`, x, 0, 6 + i * 0.01, 1.15), kind, to: left ? -60 - i * 78 : 60 + (i - 6) * 78, pose: 0 }); } for (let i = 0; i < 7; i++) s('big.1', -360 + i * 120, 246 - Math.abs(i - 3) * 12, 5.5, 0.72); this.page();
  }
  private page(): void { const { ctx, k } = this, lang = langOf(ctx); this.p?.kill(); const p = this.p = new Page(ctx, 60), l = [T.e1, T.e2, T.e3, T.e4][this.at], last = this.at === 3; p.panel(0, -236, 980, last ? 118 : 104, 'card'); p.text(0, last ? -222 : -236, say(l, lang), last ? 40 : 30, last ? PAL.gold : INK, { room: 920, ...(last ? { font: 'title' } : {}) }); if (last) p.text(0, -272, say(T.total, lang, k.best.reduce<number>((a, b) => a + (b ?? 0), 0)), 25, PAL.soft); p.button(0, -326, 300, 62, say(last ? T.pier : T.go, lang), () => { if (last) { this.done(); return; } this.at++; this.page(); }, 'main', 28); point(ctx, p); }
  update(dt: number): void {
    this.p?.update(dt); this.age += dt; const b = Math.floor(this.age / 0.55), part = this.age / 0.55 - b; if (b !== this.beat) { this.beat = b; const a = this.ctx.audio, r = (i: number): number => Math.pow(2, [0, 2, 4, 7, 9, 12, 14, 16][i] / 12); a.play('step', { volume: 0.3 }); if (b % 8 !== 7) a.play('flute', { volume: 0.24, rate: r([4, 3, 2, 3, 5, 4, 2, 0][b % 8]) }); if (b % 2) a.play('drum', { volume: 0.3 }); if (b % 4 === 0) a.play('choir', { volume: 0.2 }); }
    this.men.forEach((m, i) => { const d = m.to - m.a.x, go = Math.min(Math.abs(d), 150 * dt); m.a.x += Math.sign(d) * go; const far = Math.abs(d) > 4, x = m.a.x / 1.7; m.a.y = 20 - 1.7 * ((x * x) / 2300 - 6) + 48 + (far ? 0 : Math.max(0, 0.2 - part) * 30); const q = far ? (Math.floor(this.age * 5 + i) % 2 ? 1 : 2) : [3, 1, 3, 2][(b + i) % 4]; if (q !== m.pose) { m.pose = q; m.a.setImage(pic(this.ctx, `dance.${m.kind}.${q}`)); } });
  }
  kill(): void { this.p?.kill(); }
}
void away; void plan;
