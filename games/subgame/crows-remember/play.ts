// A day in the fields: the morning (dressing), noon (the birds come down) and the evening (the harvest).
import type { Actor, Ctx } from '../../../engine/api/core';
import { clear, INK, RED, THINGBOX } from './art';
import { Sheet, Stage } from './kit';
import { BARE, BIRDS, CHICKS, CROW, GOOSE, look, NEW, OWL, SPARROW, SPOONS, temper, THINGS, type Field, type Six, type Wear } from './rules';
import { hear } from './sounds';
import { away, canLend, child, drawer, fields, keep, kept, lend, pageOf, season, see, settle, sky, straw, tidy, today, under, type Day, type Kept } from './store';
import { ABOUT, BIRD, DING, GIFT, KIDS, LEAF, MEN, NAMES, NATURES, PAGES, say, SEASONS, SECOND, STORY, THING, W } from './words';

/** A press on a tile works at once; if the finger stays down, the thing follows it, and laid down in the wrong place it goes back. */
type Carry = (i: number, from: boolean, go: () => void) => void;
function dragging(s: Stage, back: (i: number) => void, lands: (x: number, y: number, from: boolean) => boolean): Carry {
  let hold: { i: number; from: boolean } | null = null, ghost: Actor | null = null, x0 = 0, y0 = 0; const ctx = s.ctx, drop = (): void => { ghost?.kill(); ghost = null; hold = null; };
  ctx.world.spawn({ x: 0, y: 0, update: () => {
    const p = ctx.input.pointer; if (p.pressed) { x0 = p.x; y0 = p.y; } if (!hold) return; if (s.depth) { drop(); return; }
    if (p.down) { if (!ghost && Math.hypot(p.x - x0, p.y - y0) > 22) { ghost = s.pic('t' + hold.i, p.x, p.y, 60, 0.9); ghost.alpha = 0.92; } if (ghost) { ghost.x = p.x; ghost.y = p.y + 24; } return; }
    const { i, from } = hold, wrong = !!ghost && !lands(p.x, p.y, from); drop(); if (wrong) back(i);
  } });
  return (i, from, go) => { go(); if (ctx.input.pointer.down) hold = { i: i, from: from }; };
}

/** Icons of the six natures, each as often as it counts. */
export function natures(s: Stage, list: readonly number[], x: number, y: number, size: number, layer: number, gap = 1): { x: number; n: number; k: number }[] {
  const all = list.map((n, k) => ({ n: n, k: k })).filter((v) => v.n > 0), w = all.reduce((a, v) => a + v.n * size, 0) + (all.length - 1) * size * 0.3 * gap, out: { x: number; n: number; k: number }[] = []; let at = x - w / 2;
  for (const v of all) { out.push({ x: at + (v.n * size) / 2, n: v.n, k: v.k }); for (let i = 0; i < v.n; i++) s.pic('n' + v.k, at + size * (i + 0.5), y, layer, size / 64); at += v.n * size + size * 0.3 * gap; } return out;
}
/** The village behind, the season's field, what was bought for the village. */
export function place(s: Stage, k: Kept, n: number): void {
  s.pic('land' + n, 0, 0, 0); const X = [-560, 180, -40, 60, -340, 600, 440, -250, 260, 530, -120, 380]; for (const i of k.decor) s.pic('d' + i, X[i], 74, 1, 0.62); if (k.decor.length) s.pic('b0-0', X[k.decor[0]] + 6, 122, 1.1, 0.3);
}
const shade = (s: Stage, layer: number): void => { s.box(0, 0, 1720, 1000, '#33313a', layer).alpha = 0.28; };
/** Where the scarecrows stand at noon. */
const spots = (n: number): number[] => (n === 1 ? [0] : n === 2 ? [-290, 290] : [-420, 0, 420]);

const MX = -205, MY = 70, MS = 0.9;
class FieldDay {
  readonly s: Stage; readonly k: Kept; readonly ctx: Ctx; private L: number; private at = 0; private part = new Sheet(); private morning: Wear[]; private carry: Carry; private point: Actor | null = null; private busy = false; private bars = new Map<string, number>(); private word = ''; /** What is only said at noon. */ private notes: Actor[] = [];
  constructor(ctx: Ctx) {
    this.ctx = ctx; const s = this.s = new Stage(ctx), k = this.k = kept(ctx), now = Date.now(), n = season(k.w); this.L = s.lang; s.menu = false; ctx.platform.mayLeave(true);
    if (k.seen && now - k.seen > 5 * 864e5) { k.w.used = BIRDS.map(() => NEW.slice() as Six); this.word = this.t('forgot'); } k.seen = now; tidy(k); keep(ctx, k); this.morning = k.wear.map((w) => w.slice() as Wear);
    clear(ctx, 'land' + n); ctx.audio.music('field', { volume: 0.4, fade: 1 }); place(s, k, n);
    this.carry = dragging(s, (i) => this.wear(i), (x, y, from) => { const on = x > -400 && x < 0 && y > -140; return from ? !on : on; });
    this.show(); ctx.world.spawn({ x: 0, y: 0, update: () => this.keys() }); hear(ctx, 'morning', { volume: 0.4 }); this.stories();
  }
  private t(key: string, ...v: (string | number)[]): string { return say(W[key], this.L, ...v); }

  // ───────── Talking in the morning ─────────

  private stories(): void {
    const { k } = this, list: [number, string][] = [], day = k.w.day, once = `d${k.w.year}-${day}`;
    if (!k.told.includes(once)) {
      k.told = [once]; if (k.helped) { k.helped = false; const i = canLend(k) ? lend(k) : -1; list.push([0, i >= 0 ? LEAF[0][this.L] + '\n' + this.t('lent', THING[i][this.L]) : LEAF[1][this.L]]); }
      for (const [who, x] of k.w.year === 1 ? STORY[day] ?? [] : k.w.year === 2 && day === 1 ? SECOND : []) list.push([who, x[this.L]]);
    }
    const talk = (): void => { const v = list.shift(); if (!v) { this.show(); this.aim(); return; } this.talk(v[0], v[1], talk); }, got = k.fed && k.gifts < GIFT.length ? k.gifts++ : -1;
    k.fed = false; keep(this.ctx, k); if (got >= 0) this.present(got, talk); else talk();
  }
  private talk(who: number, text: string, then: () => void): void {
    const s = this.s; s.open((close) => { const L = 40; shade(s, L); s.pic(['leaf', 'coat', 'ding'][who], -400, -150, L + 1, 1.35); s.plate('card', 90, -170, 720, 230, L + 2); s.text(90, -142, text, 32, INK, L + 3, { width: 650, max: 4 }); s.button(360, -262, 190, 84, '', L + 3, 'next', close, { look: 'primary', first: true, back: true, icon: 'tick' }); hear(this.ctx, 'page', { volume: 0.5 }); }, then);
  }
  private present(g: number, then: () => void): void {
    const s = this.s, name = NAMES[(g * 5) % NAMES.length][this.L]; s.open((close) => {
      const L = 40; shade(s, L); s.plate('card', 0, 10, 760, 500, L + 1); s.print(0, 206, this.t('gift'), 38, INK, L + 2, 660); s.pic('b1-0', 190, 70, L + 2, 1.15); const a = s.pic('g' + g, -110, 62, L + 3, 2.6); void s.run(0.5, (q) => { a.y = 62 + 80 * (1 - q) * (1 - q); });
      s.print(-110, -46, GIFT[g][0][this.L], 34, INK, L + 3, 380); s.pic('ding', -300, -130, L + 2, 0.5); s.text(40, -120, GIFT[g][1][this.L], 28, INK, L + 3, { width: 520, max: 2 }); s.text(40, -180, say(DING[g % 3], this.L, name), 24, '#777062', L + 3, { width: 520, max: 1 });
      s.button(210, -276, 300, 88, this.t('thanks'), L + 3, 'thanks', close, { look: 'primary', first: true, back: true }); s.button(-160, -276, 340, 88, this.t('sew'), L + 3, 'sew', () => this.ctx.goto('book', { tab: 1 }), {}); hear(this.ctx, 'gift', { volume: 0.7 }); hear(this.ctx, 'caw', { volume: 0.25 });
    }, then);
  }

  // ───────── Morning ─────────

  private keys(): void {
    const { s, ctx } = this; if (s.depth || s.calm > 0 || this.busy || s.menu) return; const { input } = ctx, n = fields(this.k);
    if (input.pressed('go')) this.begin(); else if (input.pressed('undo')) { this.k.wear = this.morning.map((w) => w.slice() as Wear); this.word = ''; this.changed(); } else if (n > 1 && input.pressed('next')) this.turn((this.at + 1) % n); else if (n > 1 && input.pressed('prev')) this.turn((this.at + n - 1) % n);
  }
  private turn(p: number): void { this.at = p; hear(this.ctx, 'page', { volume: 0.3 }); this.word = ''; this.bars.clear(); this.show(); }
  private changed(): void { keep(this.ctx, this.k); this.show(); }
  private speak(text: string): void { this.word = text; this.show(); }
  /** Puts a thing on the scarecrow in front, or takes it off. */
  private wear(i: number): void {
    const { k } = this, slot = THINGS[i].slot, w = k.wear[this.at]; if (away(k, i)) { hear(this.ctx, 'nope', { volume: 0.4 }); this.speak(this.t('gone')); return; } this.point?.kill(); this.point = null;
    if (w[slot] === i) { w[slot] = -1; hear(this.ctx, 'off', { volume: 0.5 }); } else { k.wear.forEach((v) => { if (v[slot] === i) v[slot] = -1; }); w[slot] = i; hear(this.ctx, 'wear', { volume: 0.5 }); }
    this.word = ''; if (see(k, this.at).all) hear(this.ctx, 'chirp', { volume: 0.25 }); this.changed();
  }
  /** What the field in front still lacks, in one line. */
  private verdict(f: Field): string {
    const q = f.right.findIndex((v) => !v); if (q < 0) return this.t('fine'); const b = f.birds[q], name = BIRD[b][this.L]; if (BIRDS[b].eats < 0) return this.t('over', name);
    return look({ ...this.k.w, used: BIRDS.map(() => NEW.slice() as Six) }, this.at, this.k.wear[this.at]).gone[q] ? this.t('tired') : this.t('short', name);
  }

  private show(): void {
    const { s, k } = this, at = s.where(), below = s.sheet; this.part.kill(); s.sheet = this.part = new Sheet(); const n = fields(k), p = this.at, w = k.wear[p], se = season(k.w), air = sky(k.w), far = sky(k.w, 1), f = see(k, p);
    // Above: the day, the weather, coins, the two pages.
    s.button(-590, 316, 78, 70, '', 6, 'menu', () => this.pause(), { icon: 'menu', back: true }); s.plate('chip', -352, 316, 370, 60, 5); s.print(-352, 316, (k.w.year > 1 ? this.t('year', k.w.year) + '  ' : '') + this.t('day', SEASONS[se][this.L], ((k.w.day - 1) % 28) + 1), 31, INK, 6, 350);
    s.plate('chip', 40, 316, 390, 60, 5); s.pic('w' + air, -122, 316, 6, 0.62); s.print(66, 316, air ? this.t('sky' + air) : far ? this.t('next', this.t('sky' + far)) : this.t('sky0'), 26, INK, 6, 320); s.plate('chip', 400, 316, 180, 60, 5); s.pic('coin', 350, 316, 6, 0.66); s.print(420, 316, String(k.coins), 32, INK, 6, 100); s.button(590, 316, 78, 70, '', 6, 'book', () => this.ctx.goto('book'), { icon: 'book' });
    // The scarecrow, and before it the front row of its field.
    straw(s, p, w, k.sewn[p], MX, MY, MS, 3); s.pic(`row${p}-${se}`, MX, -92, 4.2, 1); const body = s.box(MX, 80, 330, 400, '#ffffff', 2.9); body.alpha = 0.01;
    s.press([body], 330, 400, 'body', () => { const q = this.ctx.input.pointer, i = under(k.wear[p], (q.x - MX) / MS, (MY - q.y) / MS); if (i >= 0) this.carry(i, true, () => this.wear(i)); }, { quiet: true });
    if (n > 1) for (let i = 0; i < n; i++) { const y = 216 - i * 122, g = see(k, i), c = s.plate(i === p ? 'worn' : 'card', -545, y, 168, 116, 5); straw(s, i, k.wear[i], [], -590, y - 4, 0.24, 6); g.right.forEach((v, q) => { const yy = y + (g.right.length < 2 ? 0 : q ? -26 : 26); s.pic(`b${g.birds[q]}-0`, -524, yy, 6, 0.24); s.pic(v ? 'tick' : 'cross', -486, yy, 6, 0.42); }); s.press([c], 168, 116, 'field-' + i, () => { if (i !== this.at) this.turn(i); }); }
    // The birds of the day, on the fence.
    s.pic('fence', 340, 80, 2, 0.94); f.birds.forEach((b, q) => this.guest(f, q, f.birds.length > 1 ? (q ? 482 : 194) : 338, b)); this.wardrobe(n);
    s.plate('chip', MX, -128, 500, 46, 8); s.text(MX, -128, this.word || this.verdict(f), 26, INK, 9, { width: 484, max: 1 }); s.sheet = below; if (at) s.focus(at);
  }
  /** One bird with its card: what it does, the bar of fear with the line where it leaves, what it is afraid of and how used to that it is. */
  private guest(f: Field, q: number, x: number, b: number): void {
    const { s, k } = this, B = BIRDS[b], thief = B.eats > 0, right = f.right[q], fear = f.fear[q], kid = b === CROW ? f.chick : -1, mood = f.gone[q] ? 1 : thief && fear < 0.3 ? 3 : 0, face = s.pic(`b${b}-${mood}`, x, 158, 3, 0.86); if (kid >= 0) s.pic(`kid${kid}-${k.w.tame ? 3 : mood}`, x + 92, 134, 3.1, 0.52);
    const card = s.plate(right ? 'good' : 'bad', x, -30, 278, 206, 5); s.press([card, face], 278, 206, 'bird-' + q, () => this.about(b)); s.print(x, 46, BIRD[b][this.L], 31, INK, 6, 250); s.text(x, 14, thief ? `${this.t('off')} · ${this.t('chase', B.eats)}` : `${this.t('keep')} · ${this.t('stay', -B.eats)}`, 24, thief ? '#9c3526' : '#4c7028', 6, { width: 262, max: 1 });
    // The bar: the line stands at three fifths; the side where the bird should be is tinted.
    const w = 246, x0 = x - w / 2, mark = x0 + w * 0.6, key = this.at + '-' + b, old = this.bars.get(key) ?? 0, to = Math.min(1, fear * 0.6); this.bars.set(key, to); s.plate('bar', x, -20, w + 6, 32, 6); s.box(thief ? mark + w * 0.2 : x0 + w * 0.3, -20, thief ? w * 0.4 - 4 : w * 0.6 - 4, 24, '#cfe3a8', 6.1, 6);
    const fill = s.box(x0, -20, 10, 16, right ? '#6d9c3c' : RED, 6.2), set = (v: number): void => { const l = Math.max(1, w * v); fill.scaleX = l / 10; fill.x = x0 + l / 2; }; set(old); void s.run(0.25, (r) => { if (fill.alive) set(old + (to - old) * r); }); s.box(mark, -20, 5, 40, INK, 6.4, 2);
    const mind = temper(k.w.seed, k.w.year)[b], used = k.w.used[b], rowY = kid >= 0 ? -58 : -64;
    for (const g of natures(s, mind, x, rowY, 29, 6)) { const u = used[g.k], l = g.n * 29 - 6; if (u > 0.05) { s.box(g.x, rowY - 23, l, 8, '#b9ad93', 6, 3); s.box(g.x - (l * u) / 2, rowY - 23, l * (1 - u), 8, '#5f9ec4', 6.1, 3); if (u >= 0.3 && kid < 0) s.pic('yawn', g.x, rowY - 45, 6.2, 0.42); } }
    if (kid >= 0) { if (k.w.tame) s.text(x, -108, this.t('tame'), 24, '#4c7028', 6, { width: 256, max: 1 }); else { s.pic(`kid${kid}-0`, x - 84, -106, 6, 0.24); natures(s, CHICKS[kid], x + 22, -108, 27, 6); } }
  }
  private about(b: number): void {
    const { s, k } = this; s.open((close) => { const L = 40, kid = b === CROW && k.w.year > 1; shade(s, L); s.plate('card', 0, 0, 1000, 600, L + 1); birdPage(s, k, b, 0, 20, L + 2, this.L); if (kid) s.text(-330, -196, KIDS.map((v) => v[this.L]).join('\n'), 24, '#6b6456', L + 3, { width: 250, max: 4 }); s.button(110, -246, 260, 84, this.t('close'), L + 3, 'close', close, { look: 'primary', first: true, back: true }); hear(this.ctx, 'chirp', { volume: 0.3 }); });
  }

  private wardrobe(n: number): void {
    const { s, k } = this, list = drawer(k), big = list.length <= 7, p = this.at, rows = big ? [list] : [list.filter((i) => THINGS[i].slot < 2), list.filter((i) => THINGS[i].slot > 1)]; s.plate('drawer', 0, -330, 1720, 356, 7);
    rows.forEach((row, r) => {
      const h = big ? 178 : 94, m = Math.max(row.length, 1), w = Math.min(big ? 150 : 120, 1068 / m), y = big ? -256 : -207 - r * 100, x0 = big ? -96 - ((m - 1) / 2) * w : -632 + w / 2;
      row.forEach((i, q) => {
        const x = x0 + q * w, slot = THINGS[i].slot, on = k.wear[p][slot] === i, by = k.wear.findIndex((v, z) => z !== p && z < n && v[slot] === i), lost = away(k, i), c = s.plate(on ? 'worn' : by >= 0 || lost ? 'away' : 'card', x, y, w - 6, h - 6, 8), z = Math.min((w - 18) / THINGBOX[i][2], (big ? 96 : 58) / THINGBOX[i][3]), a = s.pic('t' + i, x, y + (big ? 32 : 12), 9, z);
        if (by >= 0 || lost) a.alpha = 0.4; natures(s, THINGS[i].is, x, y - h / 2 + (big ? 28 : 16), big ? 27 : Math.min(22, (w - 14) / 4.4), 9, 0.5); if (big) s.print(x, y - 34, THING[i][this.L], 24, INK, 9, w - 14); if (by >= 0) { s.plate('chip', x + w / 2 - 22, y + h / 2 - 22, 34, 34, 9); s.print(x + w / 2 - 22, y + h / 2 - 22, String(by + 1), 24, INK, 10, 28); } if (lost) s.pic('b4-0', x, y + 14, 10, big ? 0.6 : 0.36); if (k.lent?.i === i && !k.own.includes(i)) s.pic('house', x - w / 2 + 20, y + h / 2 - 20, 10, 0.4);
        s.press([c], w - 8, h - 8, 'wear-' + i, () => this.carry(i, k.wear[this.at][slot] === i, () => this.wear(i)), { quiet: true, first: !r && !q });
      });
    });
    const ok = Array.from({ length: n }, (_v, i) => see(k, i)).every((v) => v.all); s.button(545, -217, 178, 116, this.t('goShort'), 8, 'go', () => this.begin(), { look: ok ? 'primary' : undefined, icon: 'go', stack: true, size: 30 });
    if (n > 1) s.button(500, -317, 90, 72, '', 8, 'swap', () => { const a = this.at, b = (a + 1) % n; [k.wear[a], k.wear[b]] = [k.wear[b], k.wear[a]]; hear(this.ctx, 'wear', { volume: 0.5 }); this.word = `${this.t('swap')}: ${MEN[a][this.L]}, ${MEN[b][this.L]}`; this.changed(); }, { icon: 'swap' });
    s.button(n > 1 ? 592 : 545, -317, n > 1 ? 88 : 178, 72, n > 1 ? '' : this.t('bare'), 8, 'bare', () => { k.wear[this.at] = BARE.slice() as Wear; this.word = ''; hear(this.ctx, 'off', { volume: 0.5 }); this.changed(); }, { icon: n > 1 ? 'cross' : undefined, size: 26 });
  }
  /** The very first morning: the hand carries the spoons to the scarecrow. */
  private aim(): void {
    const { s, k } = this; if (today(k) !== 1 || k.wear[0][2] === SPOONS) return; this.speak(this.t('spoons')); const a = this.point = s.pic('point', 129, -300, 30, 1); let c = 0;
    this.ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { if (!a.alive || s.depth) return; c = (c + dt) % 2.8; const q = Math.min(1, Math.max(0, (c - 0.6) / 1.3)), e = q * q * (3 - 2 * q); a.x = 129 + (MX + 120 - 129) * e; a.y = -300 + 360 * e; a.alpha = c > 2.4 ? (2.8 - c) / 0.4 : 1; } });
  }

  private pause(): void {
    const { s, k } = this; if (s.depth) return; s.open((close) => {
      const L = 40, can = canLend(k); s.plate('veil', 0, 0, 1720, 1000, L); s.print(0, 250, this.t('pause'), 54, INK, L + 2, 700); s.text(0, 178, this.t('kept'), 28, '#6b6456', L + 2); s.button(0, 78, 520, 104, this.t('resume'), L + 2, 'on', close, { look: 'primary', size: 38, first: true, back: true });
      s.button(0, -44, 520, 96, this.t('ask'), L + 2, 'ask', () => { if (!can) { hear(this.ctx, 'nope', { volume: 0.4 }); return; } const i = lend(k); keep(this.ctx, k); close(); this.talk(0, i >= 0 ? this.t('lent', THING[i][this.L]) : LEAF[1][this.L], () => { this.word = ''; this.show(); }); }, { look: can ? undefined : 'dull', size: 32 }); s.text(0, -114, this.t('askLater'), 25, '#6b6456', L + 2); s.button(0, -200, 520, 96, this.t('quit'), L + 2, 'quit', () => this.ctx.goto('title'), { icon: 'house', size: 32 });
    });
  }

  // ───────── Noon ─────────

  private begin(): void {
    if (this.busy || this.s.depth) return; this.busy = true; this.s.steer = true; const { k, ctx } = this, se = season(k.w), kids = Array.from({ length: fields(k) }, (_v, p) => child(k, p)); ctx.platform.event('level_start', { level: today(k) });
    const tame = k.w.tame, day = settle(k); keep(ctx, k); this.part.kill(); this.point?.kill(); void this.noon(day, se, kids, tame).then(() => this.evening(day));
  }
  private async noon(day: Day, se: number, kids: number[], tame: boolean): Promise<void> {
    const { s, ctx } = this, n = day.fields.length, X = spots(n); s.sheet = this.part = new Sheet(); ctx.world.spawn({ x: 0, y: 0, update: () => { s.pace = this.busy && (ctx.input.pointer.down || ctx.input.down('use')) ? 3 : 1; } });
    for (let p = 0; p < n; p++) { straw(s, p, day.wear[p], this.k.sewn[p], X[p], 40, 0.9, 3); s.pic(`row${p}-${se}`, X[p], -128, 5, 0.92); } this.notes = [s.plate('chip', 0, 316, 330, 54, 6), s.text(0, 316, this.t('hurry'), 25, '#6b6456', 7).actor]; await s.fade(this.part.actors.slice(), 0.25);
    await Promise.all(day.fields.flatMap((f, p) => f.birds.map((b, q) => this.visit(day, f, p, q, b, X[p] + (q ? 128 : -128), q ? 1 : -1, p * 0.35 + q * 1.15 + 0.1, kids[p], tame)))); s.pace = 1;
  }
  /** One kind of bird: comes down, sees the scarecrow, and leaves or stays. Pictures look to the left: whoever comes from the left is turned round. */
  private async visit(day: Day, f: Field, p: number, q: number, b: number, x: number, side: number, wait: number, kid: number, tame: boolean): Promise<void> {
    const { s, ctx } = this, gone = f.gone[q], thief = BIRDS[b].eats > 0, page = pageOf(f.fear[q]), many = b === SPARROW || b === GOOSE ? 3 : 1, size = b === GOOSE ? 0.6 : 0.66, y = -64, sheet = s.sheet, group: { a: Actor; dx: number; dy: number; key: string; z: number }[] = [];
    const put = (g: { a: Actor; key: string; z: number }, pose: number, flip: number): void => { const n = s.pic(`${g.key}-${pose}`, g.a.x, g.a.y, 4.4, g.z); n.scaleX *= flip; g.a.kill(); g.a = n; };
    await s.run(0.01, () => undefined, wait); if (sheet.gone) return; hear(ctx, b === CROW ? 'caw' : 'chirp', { volume: 0.22, rate: b === GOOSE ? 0.6 : 0.9 + b * 0.04 });
    for (let i = 0; i < many; i++) group.push({ a: s.pic(`b${b}-2`, x + side * 640, 420, 4.4, size * (i ? 0.84 : 1)), dx: (i * 34 - (many > 1 ? 14 : 0)) * side, dy: i * 13, key: 'b' + b, z: size * (i ? 0.84 : 1) }); if (kid >= 0 && b === CROW) group.push({ a: s.pic(`kid${kid}-2`, x + side * 640, 420, 4.4, 0.5), dx: 62 * side, dy: -8, key: 'kid' + kid, z: 0.5 }); for (const g of group) g.a.scaleX *= side;
    await s.run(0.85, (r) => { const e = 1 - (1 - r) * (1 - r); for (const g of group) if (g.a.alive) { g.a.x = x + g.dx + side * 640 * (1 - e); g.a.y = y + g.dy + 480 * (1 - e) - Math.sin(e * Math.PI) * 40; } }); if (sheet.gone) return;
    group.forEach((g) => put(g, 0, side)); await s.run(0.55, () => undefined); if (sheet.gone) return;
    if (day.pages[p][q]) { const yy = -232 - q * 76, c = s.plate('chip', spots(day.fields.length)[p], yy, 380, 70, 8), d = s.text(spots(day.fields.length)[p], yy, PAGES[b][page][this.L], 25, INK, 9, { width: 360, max: 2 }).actor; this.notes.push(c, d); void s.fade([c, d], 0.2); }
    if (gone) {
      const m = s.pic('mark', x, y + 86, 6, 0.9); group.forEach((g) => put(g, 1, side)); hear(ctx, 'fly', { volume: 0.5 }); await s.run(0.42, () => undefined); if (sheet.gone) return; m.kill(); group.forEach((g) => put(g, 2, -side)); const from = group.map((g) => ({ x: g.a.x, y: g.a.y }));
      await s.run(0.9, (r) => { const e = r * r * 0.6 + r * 0.4; group.forEach((g, i) => { if (g.a.alive) { g.a.x = from[i].x + side * 720 * e; g.a.y = from[i].y + 460 * e; } }); }); for (const g of group) if (g.a.alive) g.a.kill(); if (!thief && !sheet.gone) s.pic('cross', x, y + 20, 8, 0.7); return;
    }
    if (page === 4 || b === OWL) { const g = group[0], tx = x - side * 40, fx = g.a.x, fy = g.a.y; put(g, 2, side); await s.run(0.4, (r) => { if (g.a.alive) { g.a.x = fx + (tx - fx) * r; g.a.y = fy + (124 - fy) * r + Math.sin(r * Math.PI) * 40; } }); if (sheet.gone) return; }
    group.forEach((g) => put(g, thief || b === OWL ? 3 : 0, side)); hear(ctx, thief ? 'eat' : b === OWL ? 'sleep' : 'chirp', { volume: 0.4 }); const eaten = b === CROW && tame && kid >= 0 ? 1 : BIRDS[b].eats; s.plate('chip', x + side * 20, y - 82, 100, 46, 8); s.pic('basket', x + side * 20 - 24, y - 82, 9, 0.52); s.print(x + side * 20 + 20, y - 82, eaten > 0 ? '−' + eaten : '+' + -eaten, 27, eaten > 0 ? RED : '#4c7028', 9, 50); await s.run(0.3, () => undefined);
  }

  // ───────── Evening ─────────

  private evening(day: Day): void {
    const { s, k, ctx } = this, X = spots(day.fields.length); if (this.part.gone) return; s.steer = false; s.menu = true; this.busy = false; for (const a of this.notes) if (a.alive) a.kill(); hear(ctx, 'harvest', { volume: 0.6 }); const dusk = s.box(0, 0, 1720, 1000, '#c9682f', 7); dusk.alpha = 0; void s.run(0.8, (r) => { if (dusk.alive) dusk.alpha = 0.2 * r; }); s.plate('drawer', 0, -330, 1720, 270, 9);
    day.fields.forEach((f, p) => { const x = X[p]; s.plate(f.all ? 'good' : 'card', x, -172, 250, 64, 10); s.pic('basket', x - 84, -172, 11, 0.8); s.print(x + 22, -172, this.t('harvest', f.baskets), 32, INK, 11, 150); if (f.all) { s.plate('chip', x, 316, 270, 54, 10); s.print(x, 316, this.t('perfect'), 26, '#4c7028', 11, 250); } });
    if (day.fields.every((f) => f.all)) hear(ctx, 'gift', { volume: 0.5 }); ctx.platform.event('level_end', { level: (day.year - 1) * 112 + day.day, success: day.fields.some((f) => f.all), score: day.baskets });
    let feed = false, part = new Sheet(); const outer = s.sheet, kids = k.w.year > 1 && !k.w.tame, ask = (day.year > 1 || day.day >= 6) && (k.gifts < GIFT.length || kids), next = k.stage;
    const draw = (): void => {
      const at = s.where(); part.kill(); s.sheet = part = new Sheet(); s.plate('card', -470, -290, 290, 96, 10); s.pic('basket', -574, -290, 11, 0.8); s.print(-520, -290, String(day.baskets), 34, INK, 11, 60); s.print(-474, -290, '=', 30, INK, 11, 40); s.pic('coin', -424, -290, 11, 0.8); s.print(-368, -290, `+${day.coins - (feed ? 1 : 0)}`, 36, INK, 11, 80);
      if (ask) {
        s.button(-90, -290, 440, 96, feed ? this.t('left') : this.t('crow'), 10, 'feed', () => { if (!feed && k.coins < 1) { hear(ctx, 'nope', { volume: 0.4 }); return; } feed = !feed; k.fed = feed && k.gifts < GIFT.length; k.coins += feed ? -1 : 1; if (kids) k.kids = Math.max(0, k.kids + (feed ? 1 : -1)); hear(ctx, feed ? 'caw' : 'off', { volume: 0.35 }); draw(); }, { look: feed ? 'sky' : undefined, icon: 'stamp', size: 28 });
        if (kids && feed) { s.plate('chip', -90, -226, 220, 42, 12); s.text(-90, -226, this.t('feedKids', Math.min(3, k.kids)), 24, INK, 13, { width: 210, max: 1 }); }
      }
      if (day.stolen >= 0) { s.plate('chip', 0, -120, 480, 46, 11); s.text(0, -120, this.t('gone'), 26, INK, 12, { width: 460, max: 1 }); }
      s.button(390, -290, 440, 104, next === 'market' ? this.t('market') : this.t('onward'), 10, 'next', () => { if (kids) { if (!feed) k.kids = 0; else if (k.kids >= 3) k.w.tame = true; } keep(ctx, k); ctx.goto(next === 'day' ? 'field' : next); }, { look: 'primary', icon: next === 'market' ? 'shop' : 'go', size: 34, first: true }); s.sheet = outer; if (at) s.focus(at);
    }; draw();
  }
}

/** What is known of a bird: how it is, what it fears, the five pages. */
export function birdPage(s: Stage, k: Kept, b: number, x: number, y: number, layer: number, L: number): void {
  const mind = temper(k.w.seed, k.w.year)[b], list = mind.map((v, i) => ({ v: v, i: i })).filter((v) => v.v > 0), cw = 580 / Math.max(3, list.length); s.pic(`b${b}-0`, x - 330, y + 130, layer, 1); s.print(x - 330, y + 6, BIRD[b][L], 36, INK, layer, 250); s.text(x - 330, y - 34, ABOUT[b][L], 24, '#6b6456', layer, { width: 240, top: true, max: 4 });
  s.print(x + 110, y + 236, W.fears[L], 28, INK, layer, 300); list.forEach((v, q) => { const cx = x + 110 + (q - (list.length - 1) / 2) * cw; s.plate('chip', cx, y + 172, cw - 8, 76, layer); natures(s, mind.map((m, i) => (i === v.i ? m : 0)), cx, y + 188, 32, layer + 1); s.text(cx, y + 153, NATURES[v.i][L], 24, INK, layer + 1, { width: cw - 10, max: 1 }); });
  PAGES[b].forEach((t, i) => { const yy = y + 104 - i * 54, on = k.book[b][i]; s.plate(on ? 'card' : 'away', x + 110, yy, 580, 48, layer); s.text(x + 110, yy, on ? t[L] : '· · ·', 24, on ? INK : '#8f8878', layer + 1, { width: 560, max: 1 }); });
}
export function fieldScene(ctx: Ctx): void { const k = kept(ctx); if (k.stage !== 'day') { ctx.goto(k.stage); return; } new FieldDay(ctx); }
