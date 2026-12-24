// One shop: guests in front, the shelf below, and boxes that go into each other.
import type { Actor, Ctx } from '../../../engine/api/core';
import { boxSize, CREAM, FADED, forget, INK, nestled, PAPER, pasteOn, slotAt, TRAY } from './art';
import { clamp, easeBoth, easeOut, H, Stage, W as WIDE } from './kit';
import { LEVELS } from './levels';
import { begin, done, layers, moves, play, solve, wrong, type Level, type Move, type Shop } from './rules';
import { clack, hear } from './sounds';
import { ITEMS, LINES, NAMES, say, VISIT, W } from './words';

export const L = { back: -20, deco: -15, tray: -10, glow: -5, box: 0, front: 20, who: 21, card: 24, text: 30, panel: 36, panelText: 40, fly: 60, cat: 66, veil: 100, sheet: 110, sheetText: 120 };

export interface Order { id: string; level: Level; name: string; drawer: number }
export const orderOf = (ctx: Ctx, drawer: number): Order => { const lang = ({ ja: 1, zh: 2 } as Record<string, number>)[ctx.platform.lang.slice(0, 2)] ?? 0; return { id: 'n' + drawer, level: LEVELS[drawer], name: say(W.number, lang, drawer + 1), drawer: drawer }; };
/** Most tallies ever got in each shop, by its id. */
export const best = (ctx: Ctx): Record<string, number> => ctx.save.get<Record<string, number>>('best', {});
export const doneDrawers = (ctx: Ctx): number => { const b = best(ctx); return LEVELS.filter((_l, i) => b['n' + i]).length; };
/** Three drawers are always open beyond those that are done. */
export const isOpen = (ctx: Ctx, i: number): boolean => { const b = best(ctx); return !!b['n' + i] || LEVELS.slice(0, i).filter((_l, k) => !b['n' + k]).length < 3; };
export const decos = (ctx: Ctx): number[] => ctx.save.get<number[]>('decos', []);

/** A stack of boxes on the screen, moved as one. */
class Boxes {
  readonly all: Actor[] = [];
  /** Where each part lies below the middle, and how large it is against its picture. */
  private off: { y: number; k: number }[] = [];
  x = 0; y = 0; scale = 1;
  constructor(private s: Stage, readonly code: string, x: number, y: number, scale: number, readonly layer: number, seals = true) {
    let dy = 0;
    const list = layers(code);
    list.forEach((p, i) => {
      const n = Number(p[1]);
      if (i) dy -= nestled(Number(list[i - 1][1]), n);
      this.all.push(s.pic('box-' + p, 0, 0, layer + i * 0.2)); this.off.push({ y: dy, k: 1 });
      if (i && seals) { this.all.push(s.pic('seal', 0, 0, layer + i * 0.2 + 0.1)); this.off.push({ y: dy + boxSize(n)[1] / 2 + 9, k: 0.75 }); }
    });
    this.set(x, y, scale);
  }
  set(x: number, y: number, scale = this.scale): void {
    this.x = x; this.y = y; this.scale = scale;
    this.all.forEach((a, i) => { a.x = x; a.y = y + this.off[i].y * scale; a.scaleX = a.scaleY = scale * this.off[i].k; });
  }
  raise(layer: number): void { this.all.forEach((a, i) => { a.layer = layer + i * 0.1; }); }
  set alpha(v: number) { for (const a of this.all) a.alpha = v; }
  kill(): void { for (const a of this.all) if (a.alive) a.kill(); }
}

interface Kept { shop: Shop; torn: number; steps: number }

class Play {
  readonly s: Stage;
  readonly level: Level;
  private largest = 5;
  private zoom = 1;
  private now: Kept;
  private past: Kept[] = [];
  private views: (Boxes | null)[] = [];
  private guests: Actor[] = [];
  private wish: Boxes | null = null;
  private strip: Actor[] = [];
  private info: Actor[] = [];
  private glows: Actor[] = [];
  private chosen = -1;
  private busy = false;
  private over = false;
  private grab: { slot: number; x: number; y: number; moved: boolean } | null = null;
  private lit = false;
  private quiet = 0;
  private visits = 0;
  private catAt: Actor | null = null;
  private shown = 0;
  private hand: Actor | null = null;

  constructor(readonly ctx: Ctx, readonly order: Order) {
    const s = this.s = new Stage(ctx), l = this.level = order.level;
    s.menu = false;
    this.largest = Math.max(...[...l.shelf, ...l.asks.flatMap((a) => [a.want, ...a.then])].map((b) => Number(b[1])));
    this.zoom = this.largest > 4 ? 1 : this.largest > 3 ? 1.18 : 1.42;
    pasteOn(ctx, ctx.save.get('paper', 0));
    this.now = ctx.save.get<{ id: string; kept: Kept } | null>('at', null)?.id === order.id ? ctx.save.get<{ id: string; kept: Kept }>('at', { id: '', kept: this.fresh() }).kept : this.fresh();
    if (done(l, this.now.shop)) this.now = this.fresh();
    s.pic('shop', 0, 0, L.back);
    const own = decos(ctx);
    if (own.includes(0)) s.pic('curtain', 0, 566, L.deco, 1);
    if (own.includes(1)) s.pic('lantern', 300, 470, L.deco, 0.72);
    s.pic('tray' + l.slots, TRAY.x, TRAY.y - 3, L.tray);
    if (own.includes(2)) { s.pic('cushion', 296, TRAY.y - 262, L.deco + 1, 0.62); }
    // Title, and the ways back.
    s.button(-312, 594, 72, 66, '', L.panel, 'pause', () => this.pause(), { icon: 'menu', back: true });
    s.plate('dim', 0, 594, 380, 74, L.panel - 1);
    s.print(0, 609, order.name, 30, CREAM, L.panel, 350);
    s.plate('dim', 0, -580, 716, 112, L.panel - 1);
    const tools: [string, string, () => void][] = [['undo', 'undo', () => this.undo()]];
    if (order.drawer < 0 || order.drawer >= 6) tools.push(['last', 'last', () => this.toLast()]);
    if (order.drawer < 0 || order.drawer >= 15) tools.push(['lamp', 'lamp', () => this.light(!this.lit)]);
    tools.push(['again', 'again', () => this.again()]);
    tools.forEach(([icon, tag, go], i) => s.button((i - (tools.length - 1) / 2) * 168, -582, 148, 82, '', L.panel, tag, go, { icon: icon }));
    // The shelf and the guest for the frame of keys and gamepad.
    for (let i = 0; i < l.slots; i++) {
      const p = this.place(i), a = s.box(p.x, p.y, 200, 200, '#ffffff', L.glow); a.alpha = 0;
      s.press([a], 214, 230, 'slot-' + i, () => this.tap(i), { keys: true, first: i === 0 });
      ctx.world.spawn({ x: p.x, y: p.y, tags: ['slot', 'slot-' + i] });
    }
    const desk = s.box(-40, 446, 560, 180, '#ffffff', L.glow); desk.alpha = 0;
    s.press([desk], 690, 196, 'guest', () => this.tapGuest(), { keys: true });
    ctx.world.spawn({ x: -62, y: 446, tags: ['guest'] });
    ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => this.tick(dt) });
    this.draw();
    this.speakNow(true);
    ctx.audio.music('shop', { volume: 0.32, fade: 1 });
    ctx.platform.event('level_start', { level: order.id });
  }
  /** Where a place is, and how large boxes are drawn there: a shop without large boxes shows them larger. */
  private place(i: number): { x: number; y: number; scale: number } { const p = slotAt(this.level.slots, i); return { ...p, scale: p.scale * this.zoom }; }
  private fresh(): Kept { return { shop: begin(this.level), torn: 0, steps: 0 }; }
  private say(key: string, ...v: (string | number)[]): string { return say(W[key], this.s.lang, ...v); }
  private get wishScale(): number { return this.largest > 4 ? 0.76 : this.largest > 3 ? 0.9 : 1.1; }
  private keep(): void { this.ctx.save.set('at', { id: this.order.id, kept: this.now }); }

  // ───────── The screen ─────────

  private draw(): void {
    for (const v of this.views) v?.kill();
    this.views = this.now.shop.shelf.map((b, i) => { if (!b) return null; const p = this.place(i); return new Boxes(this.s, b, p.x, p.y, p.scale, L.box + i * 2); });
    this.drawGuests();
    this.drawInfo();
    if (this.lit) this.light(true);
  }
  private drawInfo(): void {
    const s = this.s, { torn, steps } = this.now;
    for (const a of this.info) a.kill();
    const keep = s.sheet.actors.length;
    s.text(0, 577, this.say('steps', steps, this.level.steps), 24, '#f0d9ae', L.panel, { width: 370, max: 1 });
    // What was torn lies at the side for everybody to see.
    for (let i = 0; i < Math.min(torn, 6); i++) s.pic('torn', 236 + (i % 3) * 42, 610 - Math.floor(i / 3) * 34, L.panel, 1.1);
    this.info = s.sheet.actors.slice(keep);
  }
  private faceOf(i: number): string {
    const v = this.order.drawer >= 0 ? VISIT[this.order.drawer] : null;
    if (v && v[1] === i) return 'who' + v[0];
    return 'guest' + ((Math.max(0, this.order.drawer) * 5 + i * (this.order.drawer < 0 ? 5 : 1) + this.order.level.steps) % 6);
  }
  private drawGuests(): void {
    const s = this.s, { asks } = this.level, at = this.now.shop.at;
    for (const a of this.guests) if (a.alive) a.kill();
    this.wish?.kill(); this.wish = null;
    const keep = s.sheet.actors.length;
    if (at < asks.length) {
      const a = asks[at];
      s.plate('now', 0, 446, 704, 200, L.front);
      s.pic(this.faceOf(at), -252, 443, L.who, 0.93);
      this.wish = new Boxes(s, a.want, -44, 446, this.wishScale, L.card, false);
      s.box(86, 446, 3, 150, '#d9bd8f', L.card);
      s.text(218, 520, this.say(a.then.length ? 'then' : 'nothing'), 24, FADED, L.text, { width: 240, max: 1 });
      a.then.forEach((b, i) => { const few = a.then.length < 3; s.pic('chip-' + b, 218 + (few ? (i - (a.then.length - 1) / 2) * 92 : (i % 2 - 0.5) * 92), 434 - (few ? 0 : Math.floor(i / 2) * 64 - 32), L.text, 1.6); });
    }
    const rest = asks.slice(at + 1);
    const many = rest.length, w = many > 3 ? 170 : many > 2 ? 228 : 344, k = many > 3 ? 0.87 : many > 2 ? 0.96 : 1.16;
    rest.forEach((a, i) => {
      const x = (i - (many - 1) / 2) * (w + 7), y = 262, wide = 48 * k, left = many > 2 ? x - w / 2 + wide / 2 + 3 : x - w / 2 + 128;
      s.plate('card', x, y, w, 124, L.front - 1);
      // Where there is room, the face as well.
      if (many < 3) s.pic(this.faceOf(at + 1 + i), x - w / 2 + 56, y + 5, L.front, 0.54);
      else if (a.want.length * wide / 2 + 60 < w) s.pic(this.faceOf(at + 1 + i), x + w / 2 - 32, y + 31, L.front, 0.28);
      layers(a.want).forEach((b, n) => s.pic('chip-' + b, left + n * wide * 0.98, y + 32, L.card, k));
      s.box(many > 2 ? x : x + 52, y + 4, many > 2 ? w - 24 : w - 130, 2, '#c9a875', L.card);
      if (a.then.length) s.print(left - wide * 0.24, y - 25, '+', 28, FADED, L.card, 40);
      a.then.forEach((b, n) => s.pic('chip-' + b, left + wide * 0.42 + n * wide * 0.86, y - 26, L.card, k * 0.85));
    });
    this.guests = s.sheet.actors.slice(keep).filter((a) => !this.wish?.all.includes(a));
  }

  /** The strip under the shelf: somebody speaks, or the chosen box lies there in its parts. */
  private clearStrip(): number { for (const a of this.strip) if (a.alive) a.kill(); return this.s.sheet.actors.length; }
  private speak(who: string, text: string, button?: [string, string, () => void]): void {
    const s = this.s, keep = this.clearStrip();
    s.plate('note', 0, -444, 704, 130, L.panel);
    s.pic(who, -276, -440, L.panelText, 0.6);
    s.text(70, button ? -418 : -442, text, 28, INK, L.panelText, { width: 530, max: button ? 1 : 3 });
    if (button) s.button(70, -470, 400, 62, button[0], L.panelText, button[1], button[2], { size: 26, look: 'primary' });
    this.strip = s.sheet.actors.slice(keep);
  }
  private speakNow(first = false): void {
    const { drawer } = this.order, at = this.now.shop.at;
    if (drawer >= 0) {
      const v = VISIT[drawer];
      if (v[1] === at) { this.speak('who' + v[0], say(LINES[drawer], this.s.lang)); if (v[0] === 4) hear(this.ctx, 'meow', { volume: 0.5 }); return; }
      const h = W['h' + drawer];
      if (h && (first || at === 0)) { this.speak('who9', say(h, this.s.lang)); return; }
      if (drawer === 2) { this.speak('who9', this.say('h2')); return; }
    }
    this.speak('who9', this.say('o' + ((Math.max(0, drawer) + at) % 4)));
  }
  /** The chosen box in its parts; between two parts a seal that can be torn. */
  private unfold(slot: number): void {
    const s = this.s, b = this.now.shop.shelf[slot] as string, list = layers(b), fits = b === this.level.asks[this.now.shop.at]?.want, keep = this.clearStrip();
    s.plate('note', 0, -444, 704, 130, L.panel);
    const k = this.largest > 4 ? 0.44 : this.largest > 3 ? 0.52 : 0.64, gap = list.length > 3 ? 66 : 84, room = fits ? 200 : 0, wide = list.reduce((n, p) => n + boxSize(Number(p[1]))[0] * k, 0) + gap * (list.length - 1);
    let x = -room / 2 - wide / 2;
    list.forEach((p, i) => {
      const w = boxSize(Number(p[1]))[0] * k;
      s.pic('box-' + p, x + w / 2, -444, L.panelText, k);
      x += w;
      if (i < list.length - 1) {
        const depth = i + 1, face = s.plate('card', x + gap / 2, -444, gap - 8, 100, L.panelText);
        s.press([face, s.pic('seal', x + gap / 2, -426, L.panelText + 1, 1.15), s.text(x + gap / 2, -472, this.say('tear'), 24, INK, L.panelText + 1, { width: gap + 14, max: 1 }).actor], gap - 8, 100, 'tear-' + depth, () => this.act({ kind: 'split', from: slot, depth: depth }), { quiet: true });
        x += gap;
      }
    });
    if (fits) s.button(244, -444, 188, 96, this.say('give'), L.panelText, 'give', () => this.act({ kind: 'give', from: slot }), { look: 'primary', size: 28 });
    this.strip = s.sheet.actors.slice(keep);
  }

  // ───────── Doing ─────────

  private choose(i: number): void {
    if (this.chosen >= 0) { const p = this.place(this.chosen); this.views[this.chosen]?.set(p.x, p.y, p.scale); this.views[this.chosen]?.raise(L.box + this.chosen * 2); }
    this.chosen = i;
    if (i < 0) return;
    const p = this.place(i);
    this.views[i]?.set(p.x, p.y + 7, p.scale * 1.035);
    hear(this.ctx, 'lift', { volume: 0.4 });
    this.unfold(i);
  }
  private tap(i: number): void {
    if (this.busy || this.over || i < 0) return;
    const b = this.now.shop.shelf[i], c = this.chosen;
    if (c < 0) { if (b) this.choose(i); return; }
    if (c === i || !b) { this.choose(-1); this.speakNow(); return; }
    if (!wrong(this.level, this.now.shop, { kind: 'pack', from: c, to: i })) this.act({ kind: 'pack', from: c, to: i });
    else this.choose(i);
  }
  private tapGuest(): void {
    if (this.busy || this.over) return;
    if (this.chosen >= 0) { this.act({ kind: 'give', from: this.chosen }); return; }
    // Without a chosen box: the one that is wanted, if it is ready.
    const i = this.now.shop.shelf.indexOf(this.level.asks[this.now.shop.at].want);
    if (i >= 0) this.choose(i); else this.light(true);
  }
  private refuse(why: string, slot: number): void {
    hear(this.ctx, 'nope', { volume: 0.5 });
    const p = this.place(slot);
    this.choose(-1);
    this.views[slot]?.set(p.x, p.y, p.scale);
    this.views[slot]?.raise(L.box + slot * 2);
    if (why !== 'bad') this.speak('who9', this.say(why));
  }
  private act(m: Move): void {
    if (this.busy || this.over) return;
    const { shop } = this.now, why = wrong(this.level, shop, m), v = this.views[m.from];
    if (why || !v) { this.refuse(why ?? 'bad', m.from); return; }
    this.busy = true; this.quiet = 0;
    this.past.push(this.now);
    const next = play(this.level, shop, m), n = this.level.slots;
    this.now = { shop: next, torn: this.now.torn + (m.kind === 'split' ? 1 : 0), steps: this.now.steps + 1 };
    this.chosen = -1; this.lit = false; this.dim();
    this.keep();
    this.catGoes();
    const s = this.s, x0 = v.x, y0 = v.y, z0 = v.scale;
    if (m.kind === 'pack') {
      const to = this.views[m.to] as Boxes, list = layers(to.code), into = Number(list[list.length - 1][1]), size = Number(v.code[1]), p = this.place(m.to);
      let dy = 0; for (let i = 1; i < list.length; i++) dy -= nestled(Number(list[i - 1][1]), Number(list[i][1]));
      dy -= nestled(into, size);
      v.raise(L.fly);
      void s.run(0.19, (k) => { const e = easeBoth(k); v.set(x0 + (p.x - x0) * e, y0 + (p.y + dy * p.scale - y0) * e + Math.sin(k * Math.PI) * 26, z0 + (p.scale - z0) * e + Math.sin(k * Math.PI) * 0.06); }).then(() => {
        layers(v.code).forEach((b, i) => { void s.run(0.01, () => clack(this.ctx, Number(b[1])), i * 0.07); });
        clack(this.ctx, into, 0.4);
        this.draw();
        const w = this.views[m.to];
        // It is pressed down once and stays.
        void s.run(0.16, (k) => { if (w && w === this.views[m.to]) w.set(p.x, p.y, p.scale * (1 - Math.sin(k * Math.PI) * 0.035)); }).then(() => this.after());
      });
      return;
    }
    if (m.kind === 'split') {
      hear(this.ctx, 'tear', { volume: 0.7 });
      const at = next.shelf.findIndex((b, i) => b && !shop.shelf[i]), all = layers(v.code);
      let dy = 0; for (let i = 1; i <= m.depth; i++) dy -= nestled(Number(all[i - 1][1]), Number(all[i][1]));
      const o = this.place(m.from), p = this.place(at);
      s.fx.burst('dust', o.x, o.y + dy + 40, { scale: 0.5, amount: 0.5, color: ['#d63d2a', '#ffd9c2'], glow: false });
      this.draw();
      const w = this.views[at] as Boxes;
      w.raise(L.fly);
      w.set(o.x, o.y + dy * o.scale);
      void s.run(0.26, (k) => { const e = easeBoth(k); if (this.views[at] === w) w.set(o.x + (p.x - o.x) * e, o.y + dy * o.scale + (p.y - o.y - dy * o.scale) * e + Math.sin(k * Math.PI) * 30); }).then(() => { w.raise(L.box + at * 2); clack(this.ctx, Number(w.code[1]), 0.5); this.after(); });
      return;
    }
    // The guest takes the box.
    v.raise(L.fly);
    hear(this.ctx, 'give', { volume: 0.55 });
    void s.run(0.3, (k) => { const e = easeBoth(k); v.set(x0 + (-44 - x0) * e, y0 + (446 - y0) * e, z0 + (this.wishScale - z0) * e); }).then(() => {
      s.fx.burst('pickup', -44, 450, { scale: 0.7, amount: 0.5, color: ['#ffe08a', PAPER], glow: false });
      hear(this.ctx, VISIT[Math.max(0, this.order.drawer)][0] === 4 && this.faceOf(shop.at) === 'who4' ? 'purr' : 'stick', { volume: 0.45 });
      return s.run(0.28, (k) => { v.alpha = 1 - k; });
    }).then(() => {
      v.kill();
      this.draw();
      const news: number[] = [];
      next.shelf.forEach((b, i) => { if (b && (!shop.shelf[i] || i === m.from)) news.push(i); });
      if (done(this.level, next)) { this.finish(); return; }
      const fresh = news.map((i) => ({ w: this.views[i] as Boxes, p: this.place(i) }));
      for (const f of fresh) f.w.alpha = 0;
      const last = fresh.map((f, i) => s.run(0.2, (k) => { f.w.alpha = Math.min(1, k * 3); f.w.set(f.p.x, f.p.y + 90 * (1 - easeOut(k)), f.p.scale); }, i * 0.1).then(() => hear(this.ctx, i % 2 ? 'drop2' : 'drop1', { volume: 0.5 })));
      void Promise.all(last).then(() => { this.speakNow(); this.after(true); });
    });
  }
  /** After every move: what is said now, and whether anything can still be done. */
  private after(spoken = false): void {
    this.busy = false;
    const { shop } = this.now;
    if (!moves(this.level, shop).length) { this.speak('who9', this.say('stuck'), [this.say('stuckGo'), 'stuck', () => this.toLast()]); return; }
    if (spoken) return;
    const ready = shop.shelf.indexOf(this.level.asks[shop.at].want);
    if (this.order.drawer === 0 && ready >= 0) this.speak('who9', this.say('h0give'));
    else if (ready >= 0) this.choose(ready); else this.speakNow();
  }

  private undo(): void {
    if (this.busy || this.over || !this.past.length) { hear(this.ctx, 'nope', { volume: 0.3 }); return; }
    this.restore(this.past.pop() as Kept);
  }
  private toLast(): void {
    if (this.busy || this.over) return;
    const at = this.now.shop.at;
    let to: Kept | null = null;
    while (this.past.length && this.past[this.past.length - 1].shop.at === at) to = this.past.pop() as Kept;
    if (!to && this.past.length) { const g = this.past[this.past.length - 1].shop.at; while (this.past.length && this.past[this.past.length - 1].shop.at === g) to = this.past.pop() as Kept; }
    if (to) this.restore(to); else if (at === 0) this.again();
  }
  private again(): void { if (this.busy || this.over) return; this.past = []; this.restore(this.fresh()); }
  private restore(k: Kept): void { this.now = k; this.chosen = -1; this.lit = false; this.dim(); this.catGoes(); hear(this.ctx, 'undo', { volume: 0.5 }); this.draw(); this.speakNow(); this.keep(); }

  /** The lamp: every box that belongs to the wish of the guest. */
  private light(on: boolean): void {
    if (this.over) return;
    this.dim();
    this.lit = on;
    if (!on) return;
    hear(this.ctx, 'lamp', { volume: 0.35 });
    const parts = layers(this.level.asks[this.now.shop.at]?.want ?? '');
    this.now.shop.shelf.forEach((b, i) => {
      if (!b || !layers(b).some((p) => parts.includes(p))) return;
      const p = this.place(i), [w, h] = boxSize(Number(b[1]));
      this.glows.push(this.s.box(p.x, p.y, (w + 22) * p.scale, (h + 22) * p.scale, '#ffe08a', L.glow, 30));
    });
    if (this.glows.length) this.speak('who9', this.say('lampOn'));
  }
  private dim(): void { for (const g of this.glows) g.kill(); this.glows = []; }

  /** Somebody who has not got on for three minutes is visited by the cat: it sits down next to the box to move. */
  private catComes(): void {
    const a = solve(this.level, this.now.shop, 1000, 9000);
    this.quiet = 0;
    if (!a?.first) { this.speak('who9', this.say('stuck'), [this.say('stuckGo'), 'stuck', () => this.toLast()]); return; }
    this.visits++;
    const p = this.place(a.first.from), c = this.catAt = this.s.pic('cat', 420, p.y - 70, L.cat, 0.72);
    hear(this.ctx, 'meow', { volume: 0.4 });
    void this.s.run(1.1, (k) => { if (c.alive) { c.x = 420 + (p.x + 84 - 420) * easeOut(k); c.y = p.y - 70 + Math.abs(Math.sin(k * Math.PI * 4)) * 6 * (1 - k); } });
    this.speak('who9', this.say('catSays'));
  }
  /** In the first shop a hand shows the next move, at most three times, and goes as soon as the player moves. */
  private point(): void {
    const m = solve(this.level, this.now.shop)?.first;
    if (!m) return;
    this.shown++;
    const a = this.place(m.from), b = m.kind === 'pack' ? this.place(m.to) : { x: -44, y: 446 }, h = this.hand = this.s.pic('hand', a.x + 12, a.y - 44, L.cat, 1.15);
    h.angle = 14; h.alpha = 0;
    void this.s.run(2.1, (k) => {
      if (!h.alive) return;
      const e = easeBoth(clamp((k - 0.22) / 0.5, 0, 1));
      h.x = a.x + 12 + (b.x - a.x) * e; h.y = a.y - 44 + (b.y - a.y) * e;
      h.scaleX = h.scaleY = 1.15 - 0.13 * clamp((k - 0.1) / 0.1, 0, 1) + 0.13 * clamp((k - 0.76) / 0.08, 0, 1);
      h.alpha = Math.min(1, k * 9, (1 - k) * 7);
    }).then(() => { if (h.alive) h.kill(); if (this.hand === h) this.hand = null; });
  }
  private catGoes(): void { const c = this.catAt; this.catAt = null; if (c) void this.s.run(0.5, (k) => { if (c.alive) { c.x += 9; c.alpha = 1 - k; } }).then(() => c.kill()); }

  // ───────── The end ─────────

  private finish(): void {
    this.over = true;
    const { ctx, s, order, level } = this, { torn, steps } = this.now, extra = torn - level.seals, got = extra <= 0 ? 3 : extra <= 2 ? 2 : 1, all = best(ctx), old = all[order.id] ?? 0, v = order.drawer >= 0 ? VISIT[order.drawer] : null;
    all[order.id] = Math.max(old, got);
    ctx.save.set('best', all);
    ctx.save.set('at', null);
    // The third visit leaves something behind.
    const third = v ? VISIT.slice(0, order.drawer).filter((x) => x[0] === v[0]).length === 2 : false;
    if (v && third) { const have = ctx.save.get<number[]>('items', []); if (!have.includes(v[0])) ctx.save.set('items', [...have, v[0]]); }
    ctx.platform.event('level_end', { level: order.id, won: true, tallies: got, steps: steps, torn: torn });
    ctx.platform.rank.submit(Object.values(all).reduce((n, x) => n + x, 0));
    for (const a of this.strip) a.kill();
    void s.run(0.01, () => undefined, 0.35).then(() => {
      hear(ctx, 'win', { volume: 0.7 });
      s.open(() => {
        const T = L.sheetText, code = v ? level.asks[v[1]].want : level.asks[level.asks.length - 1].want, list = layers(code);
        s.plate('veil', 0, 0, WIDE + 60, H + 200, L.veil);
        s.print(0, 548, this.say('done'), 50, CREAM, T, 660);
        s.pic('cloth', 0, 236, L.sheet, 1);
        // The box of the regular is opened, one after the other.
        const k = Math.min(1.05, (third ? 400 : 520) / list.reduce((n, p) => n + boxSize(Number(p[1]))[0] + 10, 0)), gap = 10, wide = list.reduce((n, p) => n + boxSize(Number(p[1]))[0] * k + gap, 0) + (third ? 96 : -gap);
        let x = -wide / 2;
        list.forEach((p, i) => {
          const w = boxSize(Number(p[1]))[0] * k, a = s.pic('box-' + p, x + w / 2, 236, T, k), to = a.x;
          x += w + gap;
          a.x = -wide / 2 + boxSize(Number(list[0][1]))[0] * k / 2; a.layer = T + i * 0.1;
          const from = a.x;
          void s.run(0.3, (q) => { if (a.alive) a.x = from + (to - from) * easeBoth(q); }, 0.5 + i * 0.32).then(() => { if (i) clack(ctx, Number(p[1]), 0.5); });
        });
        if (v && third) {
          const it = s.pic('item' + v[0], x + 44, 240, T + 2, 0.86);
          it.scaleX = it.scaleY = 0.01;
          void s.run(0.4, (q) => { if (it.alive) it.scaleX = it.scaleY = Math.max(0.01, easeOut(q)); }, 0.6 + list.length * 0.32).then(() => hear(ctx, 'star', { volume: 0.6 }));
        }
        if (v) s.pic('who' + v[0], -262, 6, T, 0.8);
        s.plate('note', v ? 74 : 0, 2, v ? 510 : 640, 134, L.sheet);
        const words = v ? (third ? say(ITEMS[v[0]], s.lang) : say(NAMES[v[0]], s.lang)) : order.name;
        if (v && third) s.text(74, 4, words, 28, INK, T, { width: 470, max: 3 });
        else { if (v) { s.text(74, 36, words, 26, '#a5432f', T, { width: 470, max: 1 }); s.text(74, -14, this.say('thanks' + (v[0] === 4 ? 'Cat' : order.drawer % 6)), 28, INK, T, { width: 470, max: 2 }); } else s.text(0, 4, words, 30, INK, T, { width: 600, max: 2 }); }
        // The tallies.
        for (let i = 0; i < 3; i++) {
          const a = s.pic(i < got ? 'tally' : 'notally', (i - 1) * 74, -146, T, 1.05);
          a.angle = (1 - i) * 6;
          if (i < got) { a.alpha = 0; void s.run(0.22, (q) => { if (a.alive) { a.alpha = q; a.y = -146 + 60 * (1 - easeOut(q)); } }, 1.1 + i * 0.22).then(() => hear(ctx, 'stick', { volume: 0.6, rate: 0.9 + i * 0.15 })); }
        }
        s.text(0, -240, torn === 0 ? this.say('none') : extra <= 0 ? this.say('clean') : this.say('more', torn, level.seals), 28, CREAM, T, { width: 640, max: 1 });
        s.text(0, -284, this.say('steps', steps, level.steps), 24, '#e0c493', T, { width: 640, max: 1 });
        const d = order.drawer;
        if (d >= 0) {
          const next = d < 29 ? d + 1 : -1;
          if (next > 0) s.button(0, -376, 430, 100, this.say('next'), T, 'next', () => { void ctx.platform.ads.break().then(() => ctx.goto('play', orderOf(ctx, next))); }, { look: 'primary', size: 38, first: true });
          else s.button(0, -376, 430, 100, this.say('things'), T, 'next', () => ctx.goto('things'), { look: 'primary', size: 38, first: true });
        } else s.button(0, -376, 430, 100, this.say('back'), T, 'next', () => ctx.goto(order.id === 'own' ? 'own' : 'daily'), { look: 'primary', size: 38, first: true });
        s.button(-150, -500, 280, 84, this.say('again'), T, 'again2', () => ctx.goto('play', order), { size: 27 });
        s.button(150, -500, 280, 84, this.say('toChest'), T, 'chest', () => ctx.goto('chest'), { size: 27, back: true });
      });
    });
  }

  private pause(): void {
    if (this.busy || this.over) return;
    const { s, ctx } = this;
    this.choose(-1);
    ctx.platform.mayLeave(true);
    s.open((close) => {
      const T = L.sheetText;
      s.plate('veil', 0, 0, WIDE + 60, H + 200, L.veil);
      s.pic('tea', 0, 300, T, 1.5);
      s.print(0, 150, this.say('pause'), 46, CREAM, T, 560);
      s.button(0, 20, 440, 100, this.say('resume'), T, 'resume', close, { look: 'primary', size: 36, first: true, back: true });
      s.button(0, -104, 440, 88, this.say('toChest'), T, 'chest', () => ctx.goto('chest'), { size: 30 });
    }, () => ctx.platform.mayLeave(false));
  }

  // ───────── Every frame ─────────

  private slotUnder(x: number, y: number): number { for (let i = 0; i < this.level.slots; i++) { const p = this.place(i); if (Math.abs(x - p.x) < 122 && Math.abs(y - p.y) < 128) return i; } return -1; }
  private tick(dt: number): void {
    const { s, ctx } = this, p = ctx.input.pointer;
    if (s.depth > 0 || this.over) { this.grab = null; return; }
    if (!this.busy) this.quiet += dt;
    if (this.quiet === 0 || this.busy) { this.hand?.kill(); this.hand = null; }
    if (this.order.drawer === 0 && !this.busy && !this.hand && this.shown < 3 && this.quiet > (this.shown ? 5 : 0.9)) { this.point(); this.quiet = 0.01; }
    if (this.quiet > 180 && this.visits < 3 && !this.catAt && !this.grab) this.catComes();
    if (ctx.input.pressed('undo')) this.undo();
    for (let d = 1; d < 4; d++) if (ctx.input.pressed('cut' + d) && this.chosen >= 0) { this.act({ kind: 'split', from: this.chosen, depth: d }); return; }
    if (ctx.input.pressed('try')) { const i = this.now.shop.shelf.indexOf(this.level.asks[this.now.shop.at]?.want); if (i >= 0) this.act({ kind: 'give', from: i }); return; }
    if (this.busy) { this.grab = null; return; }
    if (p.pressed && s.calm <= 0) {
      const i = this.slotUnder(p.x, p.y);
      this.quiet = 0;
      this.hand?.kill(); this.hand = null;
      if (i >= 0) this.grab = { slot: i, x: p.x, y: p.y, moved: false };
      else if (Math.abs(p.y - 446) < 100 && Math.abs(p.x) < 352) this.tapGuest();
      return;
    }
    const g = this.grab;
    if (!g) return;
    const v = this.views[g.slot], home = this.place(g.slot);
    if (p.down) {
      if (!g.moved && v && Math.hypot(p.x - g.x, p.y - g.y) > 14) { g.moved = true; if (this.chosen !== g.slot) this.choose(g.slot); v.raise(L.fly); }
      if (g.moved && v) {
        v.set(clamp(home.x + p.x - g.x, -330, 330), clamp(home.y + p.y - g.y, -500, 560), home.scale * 1.04);
        // What it hangs over answers by lifting a little.
        const t = this.slotUnder(p.x, p.y);
        this.views.forEach((w, i) => { if (!w || i === g.slot) return; const q = this.place(i), ok = i === t && !wrong(this.level, this.now.shop, { kind: 'pack', from: g.slot, to: i }); w.set(q.x, q.y, q.scale * (ok ? 1.04 : 1)); });
      }
      return;
    }
    this.grab = null;
    if (!g.moved || !v) { this.tap(g.slot); return; }
    const t = this.slotUnder(p.x, p.y);
    this.views.forEach((w, i) => { if (w && i !== g.slot) { const q = this.place(i); w.set(q.x, q.y, q.scale); } });
    if (p.y > 200) { this.act({ kind: 'give', from: g.slot }); return; }
    if (t >= 0 && t !== g.slot && this.now.shop.shelf[t]) { this.act({ kind: 'pack', from: g.slot, to: t }); return; }
    v.set(home.x, home.y, home.scale); v.raise(L.box + g.slot * 2);
    this.choose(g.slot);
  }
}

export function playScene(ctx: Ctx, data?: unknown): void {
  for (const n of ['title', 'chest']) forget(ctx, n);
  for (const n of [3, 4, 5]) if (n !== (data as Order | undefined)?.level.slots) forget(ctx, 'tray' + n);
  new Play(ctx, (data as Order | undefined) ?? orderOf(ctx, 0));
}
