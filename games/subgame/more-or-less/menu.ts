// The menus: title, rules of a game at one device, how to play.

import type { Ctx, SceneDef, UIInput } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import { sketch, type Sketch, type Stroke } from '../../../engine/api/sketch';
import { CATS } from './cast';
import { deal, fetched, MIX, type Mix } from './deck';
import { drawings, strokes, type Drawing } from './doodles';
import { COLORS, has } from './look';
import type { Seat, Setup } from './match';
import { langOf, LIGHT, Page, rect, type Lang } from './ui';
import { HOW, TEXT, TONGUES, type Tongue } from './words';

let page: Page | null = null;
/** The door of the fridge behind everything. */
export function door(ctx: Ctx): void {
  if (has('back')) ctx.world.spawn({ x: 0, y: 0, image: 'back', size: { width: 540, height: 960 }, layer: 0 });
  else rect(ctx, 0, 0, 540, 960, COLORS.mint, 0);
}

/** One tap opens one game, also while its words are still on their way. */
let opening = false;
let demo: { board: Sketch; list: { drawing: Drawing; strokes: Stroke[] }[]; at: number; n: number; p: number; rest: number; label: ReturnType<Page['text']> | null } | null = null;
export const title: SceneDef = {
  controls: 'none',
  enter(ctx) {
    const l = langOf(ctx), p = (page = new Page(ctx)); door(ctx);
    ctx.audio.music('kitchen', { volume: 0.45 });
    p.text(0, l === 'en' ? 398 : 410, TEXT.title[l], l === 'en' ? 62 : l === 'ja' ? 74 : 92, { font: 'title', color: COLORS.cream, outline: { color: '#1f4a45', width: 11 }, shadow: { color: '#0a2d2866', dy: -5, blur: 4 } });
    p.text(0, 316, TEXT.sub[l], 20, { ...LIGHT, font: 'text' });
    p.plate(0, 126, 432, 332, 'paper', -20);
    if (has('mag_fish')) p.picture(0, 290, 'mag_fish', 56, 44, 8);
    CATS.forEach((_, i) => { const a = p.cat(-228 + (i % 2) * 456, 220 - Math.floor(i / 2) * 78, i, 74, 3); a.angle = i % 2 ? -7 : 7; });
    p.button(0, -104, 400, 76, TEXT.online[l], () => ctx.goto('lobby'), 'primary');
    p.button(0, -194, 400, 68, TEXT.table[l], () => ctx.goto('setup'));
    p.button(0, -276, 400, 68, TEXT.solo[l], () => ctx.goto('alone'));
    p.button(0, -354, 260, 56, TEXT.help[l], () => ctx.goto('help'), 'small');
    p.focus.start(0);
    if (net(ctx).invited && !net(ctx).room) { ctx.time.after(0.05, () => ctx.goto('lobby')); return; }
    // A few pictures are drawn as an example: the cat comes first.
    const some = 4 * Math.floor(ctx.random.next() * Math.floor(ctx.content.count('doodles') / 4)), which = [...new Set([0, 1, 2, 3, some, some + 1, some + 2, some + 3])];
    void drawings(ctx, which).then((list) => {
      if (page !== p) return;
      demo = { board: sketch(ctx, { x: 0, y: 136, width: 360, height: 280, layer: 95 }), list: list.map((d) => ({ drawing: d, strokes: strokes(d, 340) })), at: 0, n: 0, p: 0, rest: 0.4, label: null };
    });
  },
  update(ctx, dt) {
    page?.focus.update();
    const d = demo; if (!d || !page) return;
    if ((d.rest -= dt) > 0) return;
    const now = d.list[d.at % d.list.length], s = now.strokes[d.n];
    if (!s) { if (!d.label) { d.label = page.text(0, 0, `${now.drawing.entry[langOf(ctx)][0]}!`, 26, { color: COLORS.red }); d.rest = 1.8; } else { d.label.kill(); d.label = null; d.board.clear(); d.at++; d.n = 0; d.p = 0; d.rest = 0.3; } return; }
    d.p += dt * 42; const k = Math.floor(d.p) * 2;
    if (k >= s.p.length) { d.board.preview('hand', null); d.board.add(s); d.n++; d.p = 0; d.rest = 0.12; } else if (k >= 4) d.board.preview('hand', { ...s, p: s.p.slice(0, k) });
  },
  leave() { page = null; demo = null; },
};

export interface Rules { tongue: Tongue; mix: Mix; laps: number; seconds: number }
export const rulesOf = (ctx: Ctx): Rules => ({ ...ctx.save.get<Rules>('mol.rules', { tongue: langOf(ctx), mix: MIX, laps: 1, seconds: 80 }), mix: MIX });
/** The rows of keys for the rules; without `set` they can only be read. */
export function knobs(p: Page, y: number, step: number, r: Rules, l: Lang, set: ((r: Rules) => void) | null): void {
  const row = <T,>(i: number, name: string, list: [T, string][], now: T, change: (v: T) => Partial<Rules>): void => {
    const at = y - i * step; p.text(-238, at, name, 18, { align: 'left', width: 130 });
    if (set) p.keys(66, at, 108, list, now, (v) => set({ ...r, ...change(v) }), 44); else { p.plate(66, at, 336, 40, 'rowOn', 3); p.text(66, at, list.find(([v]) => v === now)![1], 19, { font: 'device' }); }
  };
  row(0, TEXT.tongue[l], TONGUES, r.tongue, (tongue) => ({ tongue }));
  row(1, TEXT.laps[l], [[1, '1'], [2, '2'], [3, '3']], r.laps, (laps) => ({ laps }));
  row(2, TEXT.time[l], [[60, '60'], [80, '80'], [120, '120']], r.seconds, (seconds) => ({ seconds }));
}

/** One device for all: how many, and the rules. */
export const setup: SceneDef = {
  controls: 'none',
  enter(ctx) {
    door(ctx); ctx.audio.music('kitchen', { volume: 0.45 });
    const l = langOf(ctx), p = (page = new Page(ctx));
    let n = ctx.save.get<number>('mol.people', 4), rules = rulesOf(ctx), field: UIInput | null = null;
    // Who plays: a cat and, if they like, a name of their own. It stays on this device.
    const crew = ctx.save.get<Seat[]>('mol.crew', CATS.map((_, i) => ({ seat: i, cat: i })));
    const name = (s: Seat): { text: string; font: string } => (s.name ? { text: s.name, font: 'device' } : { text: CATS[s.cat].name[l], font: 'sign' });
    const edit = (i: number, keep?: { at: number; used: boolean }): void => {
      const me = crew[i], q = name(me); p.clear(); field?.remove();
      const end = (): void => { field?.remove(); field = null; ctx.save.set('mol.crew', crew); draw(); };
      p.plate(0, 60, 516, 620);
      p.cat(0, 240, me.cat, 170); p.text(0, 134, q.text, 24, { font: q.font });
      field = ctx.ui.input({ anchor: 'center', dx: 0, dy: 74, width: 340, height: 52, size: 22, max: 10, value: me.name ?? '', placeholder: TEXT.name[l], color: COLORS.ink, background: '#fffdf8', onEnter: end, onChange: (t) => { me.name = t.trim() || undefined; } });
      CATS.forEach((_, c) => {
        const x = ((c % 4) - 1.5) * 112, y = -20 - Math.floor(c / 4) * 100;
        // A cat that somebody else has changes places with this one.
        p.button(x, y, 98, 90, '', () => { const other = crew.find((o) => o.cat === c)!; other.cat = me.cat; me.cat = c; edit(i, p.focus.state); }, c === me.cat ? 'keyOn' : 'bare'); p.cat(x, y, c, 78, 8);
      });
      p.button(0, -206, 240, 62, TEXT.done[l], end, 'primary');
      p.focus.start(keep?.at ?? me.cat, keep?.used);
    };
    const begin = async (): Promise<void> => {
      if (opening) return;
      opening = true;
      try {
        const seed = 1 + Math.floor(ctx.random.next() * 1e6), words = await fetched(ctx, rules.mix);
        if (page === p) ctx.goto('play', { ...rules, ...deal(words, seed, n * rules.laps, rules.mix), way: 'table', seed, seats: crew.slice(0, n) } satisfies Setup);
      } finally { opening = false; }
    };
    const draw = (): void => {
      const s = p.focus.state; p.clear();
      p.text(0, 424, TEXT.table[l], 32, LIGHT);
      p.plate(0, 40, 516, 660);
      p.text(0, 336, TEXT.people[l], 22); p.keys(0, 290, 62, [3, 4, 5, 6, 7, 8].map((q) => [q, String(q)]), n, (q) => { n = q; ctx.save.set('mol.people', q); draw(); }, 48);
      for (let i = 0; i < n; i++) { const row = Math.floor(i / 4), inRow = Math.min(4, n - row * 4), x = ((i % 4) - (inRow - 1) / 2) * 112, y = (n > 4 ? 206 : 160) - row * 110; const q = name(crew[i]); p.button(x, y - 8, 106, 106, '', () => edit(i), 'bare'); p.cat(x, y, crew[i].cat, 82, 8); p.text(x, y - 50, q.text, 16, { font: q.font, width: 108 }); }
      p.text(0, n > 4 ? 28 : 78, TEXT.rename[l], 14, { font: 'text', color: COLORS.pale });
      knobs(p, -40, 74, rules, l, (r) => { rules = r; ctx.save.set('mol.rules', r); draw(); });
      const go = p.items.length;
      p.button(84, -358, 320, 72, TEXT.start[l], () => void begin(), 'primary');
      p.button(-172, -358, 140, 60, TEXT.back[l], () => ctx.goto('title'), 'small');
      p.focus.start(s.used ? s.at : go, s.used);
    };
    draw();
  },
  update() { page?.focus.update(); },
  leave() { page = null; },
};

/** Alone: eight pictures of the computer. */
export const alone: SceneDef = {
  controls: 'none',
  async enter(ctx) {
    const seen = ctx.save.get<number[]>('mol.drawn', []), all = ctx.random.shuffle(Array.from({ length: ctx.content.count('doodles') }, (_, i) => i)), which = [...all.filter((w) => !seen.includes(w)), ...all.filter((w) => seen.includes(w))].slice(0, 8);
    const pictures = await drawings(ctx, which), deck = pictures.map((d) => d.entry);
    ctx.save.set('mol.drawn', [...which, ...seen].slice(0, 36));
    ctx.goto('play', { way: 'solo', tongue: langOf(ctx), mix: MIX, laps: 1, seconds: 45, seed: 1 + Math.floor(ctx.random.next() * 1e6), seats: [{ seat: 0, cat: 0 }], deck, offers: deck.map((e) => [e.id]), pictures } satisfies Setup);
  },
};

export const help: SceneDef = {
  controls: 'none',
  enter(ctx) {
    door(ctx); const l = langOf(ctx), p = (page = new Page(ctx));
    p.text(0, 424, TEXT.help[l], 34, LIGHT);
    HOW.forEach((h, i) => { const y = 288 - i * 178; p.plate(0, y, 516, 166); p.cat(-196, y, [0, 1, 5, 7][i], 92); p.text(-138, y + 50, h.head[l], 24, { align: 'left', width: 360, color: COLORS.red }); p.text(-138, y - 18, h.text[l], 16, { align: 'left', width: 372, font: 'text' }); });
    p.button(0, -412, 220, 62, TEXT.back[l], () => ctx.goto('title'), 'primary'); p.focus.start(0);
  },
  update() { page?.focus.update(); },
  leave() { page = null; },
};
