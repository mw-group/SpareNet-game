// The Unfallen Snow: a fight, laid over the place where it happens. The rules are in rules.ts; here is only what is seen.

import type { Actor } from '../../../engine/api/core';
import * as FX from './effects';
import type { Move } from './foes';
import { GOODS } from './goods';
import { clamp, CREAM, easeOut, Figure, GOLD, Heap, HUE, INK, L, lengthOf, MOSS, SOFT, THREAD, wrap, type Stage } from './kit';
import { explain, forceOf } from './menu';
import { actOf, Battle, FOE, levelOf, MAX_KNOTS, vowOf, type Event, type Side } from './rules';
import { hear } from './sounds';
import { has, level, members, put, save, taste, things, type Game } from './state';
import { ARTS, NAMES, VOWS_TEXT } from './words';

export interface FightAsk { foes: string[]; cordless?: boolean }
type End = 'won' | 'calm' | 'title' | 'again';
/** Where the company and the foes stand. */
const OURS: [number, number][][] = [[[-330, -92]], [[-265, -60], [-405, -118]], [[-240, -48], [-350, -92], [-470, -130]], [[-225, -40], [-315, -80], [-420, -112], [-520, -138]]];
const THEIRS: [number, number][][] = [[[300, -100]], [[235, -62], [405, -112]], [[210, -50], [345, -92], [490, -128]], [[190, -40], [290, -80], [400, -108], [515, -134]]];
type Mode = 'top' | 'arts' | 'vows' | 'bag' | 'foe' | 'ally' | 'busy';
interface Bar { set(v: number): void }

export async function fight(s: Stage, g: Game, ask: FightAsk): Promise<'won' | 'calm' | 'title'> {
  for (;;) {
    const end = await new Fight(s, g, ask).play();
    if (end !== 'again') return end;
  }
}

class Fight {
  private s: Stage; private g: Game; private ask: FightAsk;
  private b: Battle;
  private stage = new Heap(); private panel = new Heap(); private over = new Heap(); private signs = new Heap(); private mark = new Heap();
  private ours: Figure[] = []; private theirs: Figure[] = [];
  private bars: Bar[] = []; private foeBars: Bar[] = [];
  private numbers: Actor[] = []; private foeNumbers: Actor[] = [];
  private cards: Actor[][] = [];
  private knots: Actor[] = []; private noKnots: Actor[] = [];
  private mode: Mode = 'busy';
  private who = 0;
  /** What waits for a target. */
  private wish: { kind: 'act' | 'vow' | 'item' | 'tell'; id: string } | null = null;
  private done!: (r: End) => void;
  private live = true;
  private infoText: Actor | null = null;

  constructor(s: Stage, g: Game, ask: FightAsk) {
    this.s = s; this.g = g; this.ask = ask;
    this.b = new Battle(members(g), ask.foes, { level: level(g), force: forceOf(g), has: (x) => has(g, x), cordless: ask.cordless });
  }

  async play(): Promise<End> {
    const { s, b } = this, was = { steer: s.steer, use: s.onUse, back: s.onBack, ground: s.onGround };
    s.deep++;
    s.steer = true;
    s.onUse = null;
    s.onGround = null;
    s.onBack = () => { if (this.mode !== 'top' && this.mode !== 'busy') this.top(); };
    s.pace = taste(s.ctx).fast;
    // The place stays where it is; a veil quietens it. The scene hides the figures of the walk.
    const veil = this.stage.add(s.box(0, 0, 1700, 1000, '#1b2a3470', L.fight));
    this.stage.add(s.box(0, -278, 1700, 210, '#1a242ce6', L.fight + 1));
    void s.run(0.3, (k) => { veil.alpha = k; });
    const size = OURS[b.heroes.length - 1], other = THEIRS[b.foes.length - 1];
    b.heroes.forEach((h, i) => {
      const f = new Figure(s, 'h-' + h.id, h.id === 'doran' ? 262 : h.id === 'pell' ? 268 : 236, L.fighter + 2 + i);
      f.x = size[i][0] - 260; f.y = size[i][1];
      this.ours.push(f);
      void s.run(0.45, (k) => { f.x = size[i][0] - 260 * (1 - easeOut(k)); f.going = 1 - k; }, i * 0.06);
      this.spot(f, () => this.touchHero(i), 'hero' + i);
    });
    b.foes.forEach((o, k) => {
      const f = new Figure(s, o.def.pic, o.def.tall, L.fighter + 2 + k);
      f.x = other[k][0]; f.y = other[k][1];
      f.lift = o.def.lift ?? 0;
      f.alpha = 0;
      this.theirs.push(f);
      void s.run(0.4, (t) => { f.alpha = t; }, 0.1 + k * 0.08);
      this.spot(f, () => this.touchFoe(k), 'foe' + k);
      // Life and name at its feet.
      this.stage.add(s.text(f.x, f.y - 14, s.line(o.def.name), 20, CREAM, L.fighter + 20));
      this.foeBars.push(this.stage.add(s.bar(f.x, f.y - 36, o.def.boss ? 210 : 130, 15, L.fighter + 20)));
      this.foeNumbers.push(this.stage.add(s.text(f.x, f.y - 37, String(o.hp), 16, CREAM, L.fighter + 23)));
      if (o.def.lift) s.each(() => { f.lift = o.def.lift! + Math.sin(s.ctx.time.now * 1.3 + k) * 5; }, () => f.alive);
    });
    if (!this.ask.cordless) this.cord();
    this.heroCards();
    hear(s.ctx, 'meet', { volume: 0.7 });
    const end = new Promise<End>((d) => { this.done = d; });
    void this.start();
    const r = await end;
    this.live = false;
    for (const f of [...this.ours, ...this.theirs]) f.kill();
    for (const h of [this.panel, this.stage, this.over, this.signs, this.mark]) h.clear();
    s.deep--;
    s.steer = was.steer; s.onUse = was.use; s.onBack = was.back; s.onGround = was.ground;
    s.pace = 1;
    return r;
  }

  private async start(): Promise<void> {
    const { s, b } = this;
    await s.wait(0.6);
    this.refresh();
    this.intents();
    await this.once('help:fight', 'helpFight');
    if (b.foes.length > 1 && !this.ask.cordless) await this.once('help:vow', 'helpVow');
    this.next();
  }
  private async once(flag: string, key: string): Promise<void> {
    if (has(this.g, flag)) return;
    this.g.flags[flag] = 1;
    await explain(this.s, this.s.say(key));
  }

  private spot(f: Figure, go: () => void, tag: string): void {
    const p = this.s.spot({ x: f.x, y: f.mid, w: Math.max(110, f.width * 0.8), h: Math.max(130, f.tall * 0.9), layer: L.fighter, go: go, tag: tag, alive: () => this.live && f.alive });
    this.s.each(() => { p.x = f.x; p.y = f.mid; }, () => this.live);
  }

  // ───────── the cord and the cards of the company ─────────

  private cord(): void {
    const s = this.s;
    this.stage.add(s.pic('cord', 0, 322, L.fighter + 20));
    for (let i = 0; i < MAX_KNOTS; i++) {
      const x = (i - (MAX_KNOTS - 1) / 2) * 84;
      this.noKnots.push(this.stage.add(s.pic('knot-empty', x, 322, L.fighter + 21, 0.62)));
      this.knots.push(this.stage.add(s.pic('knot', x, 322, L.fighter + 22)));
    }
    this.showKnots();
  }
  private showKnots(): void {
    this.knots.forEach((k, i) => {
      const on = i < this.b.knots;
      if (on && !k.visible) void this.s.run(0.25, (t) => { k.scaleX = k.scaleY = 0.5 + 0.5 * easeOut(t); });
      k.visible = on;
      this.noKnots[i].visible = !on;
    });
  }

  private heroCards(): void {
    const { s, b } = this;
    b.heroes.forEach((h, i) => {
      const x = -548 + i * 138, y = -284, name = s.line(NAMES[h.id]);
      const plate = this.stage.add(s.panel('ui-bubble', x, y, 130, 132, L.panel));
      const label = this.stage.add(s.text(x, y + 38, name, Math.min(25, 108 / Math.max(1, lengthOf(name, 1))), CREAM, L.panel + 2));
      this.stage.add(s.box(x, y + 14, 96, 5, HUE[h.id], L.panel + 2, 2));
      this.bars.push(this.stage.add(s.bar(x, y - 12, 106, 17, L.panel + 2)));
      this.numbers.push(this.stage.add(s.text(x, y - 40, `${h.hp} / ${h.max}`, 19, CREAM, L.panel + 4)));
      this.cards.push([plate, label]);
      s.spot({ x: x, y: y, w: 130, h: 132, layer: L.panel, go: () => this.touchHero(i), tag: 'card' + i, alive: () => this.live });
    });
  }

  private refresh(): void {
    const { b } = this;
    b.heroes.forEach((h, i) => {
      this.bars[i].set(h.hp / h.max);
      this.numbers[i].setText(`${h.hp} / ${h.max}` + (h.shield ? `  +${h.shield}` : ''));
      this.cards[i][0].alpha = this.mode !== 'busy' && !b.ready(i) ? 0.5 : 1;
      this.cards[i][1].alpha = h.hp > 0 ? 1 : 0.4;
      const f = this.ours[i];
      f.lean = h.hp > 0 ? 0 : -70;
      f.alpha = h.away ? 0 : h.hp > 0 ? 1 : 0.6;
    });
    b.foes.forEach((f, k) => {
      this.foeBars[k].set(f.hp / f.max);
      this.foeNumbers[k].setText(f.hp + (f.shield ? `  +${f.shield}` : ''));
    });
    if (!this.ask.cordless) this.showKnots();
  }

  // ───────── what the foes are about to do ─────────

  private intents(): void {
    const { s, b } = this, lay = L.fighter + 30;
    this.signs.clear();
    if (b.over) return;
    for (const k of b.standing()) {
      const f = b.foes[k], fig = this.theirs[k], y = Math.min(214, fig.y + fig.lift + fig.tall + 40), p = f.plan;
      const icon = (m: Move | null): string => !m || m.k === 'rest' ? 'i-rest' : m.k === 'hit' ? 'i-hit' : m.k === 'guard' ? 'i-shield' : m.k === 'mend' ? 'i-mend' : m.k === 'word' ? 'i-word' : 'i-snag';
      let label = '', color = '';
      if (f.fooled) label = s.say('fooled');
      else if (f.stunned) label = '…';
      else if (p?.k === 'hit') {
        const h = b.heroes[b.aim(k)];
        label = `${b.blow(k)}  ${p.at === 'all' ? '× ' + b.living().length : s.line(NAMES[h.id])}`;
        if (p.at !== 'all') color = HUE[h.id];
      } else if (p?.k === 'guard' || p?.k === 'mend' || p?.k === 'snag') label = String(p.n);
      const long = lengthOf(label, 23), w = 64 + long;
      this.signs.add(s.panel('ui-bubble', fig.x, y, w + 18, 50, lay));
      this.signs.add(s.pic(f.stunned ? 'i-rest' : icon(p), fig.x - w / 2 + 20, y, lay + 1, 0.72));
      if (label) this.signs.add(s.text(fig.x + 18, y + 2, label, 23, CREAM, lay + 1));
      // The colour of whom it is meant for.
      if (color) this.signs.add(s.box(fig.x + 18, y - 15, long, 4, color, lay + 2, 2));
      const marks = [f.open ? 'open' : '', f.held ? 'held' : '', f.mirrored ? 'mirrored' : '', b.joined ? 'joined' : ''].filter((m) => m);
      if (marks.length) this.signs.add(s.text(fig.x, y - 38, marks.map((m) => s.say(m)).join(' · '), 19, GOLD, lay + 1));
      if (f.word) {
        const rows = wrap(s.line(f.word.move.say), 23, 360).split('\n'), h = rows.length * 31 + 72, wy = 268 - h / 2, wx = clamp(fig.x, -200, 410);
        this.signs.add(s.panel('ui-paper', wx, wy, 430, h + 14, lay + 3));
        rows.forEach((r, i) => this.signs.add(s.text(wx, wy + h / 2 - 28 - i * 31, r, 23, INK, lay + 5)));
        this.signs.add(s.text(wx, wy - h / 2 + 31, `${s.say('within', f.word.left)}   ·   −${Math.max(0, f.word.move.want - f.word.hurt)}`, 23, THREAD, lay + 5));
      }
    }
    if (b.vow) {
      const words = s.line(VOWS_TEXT[b.vow.id][0]);
      this.signs.add(s.box(0, 274, lengthOf(words, 24) + 60, 40, HUE[b.heroes[b.vow.who].id], lay, 10));
      this.signs.add(s.text(0, 275, words, 24, CREAM, lay + 1));
    }
  }

  // ───────── choosing ─────────

  /** The next hero who can act, or the end of the round. */
  private next(): void {
    const { b } = this;
    this.refresh();
    this.intents();
    if (b.over) { void this.finish(); return; }
    if (!b.ready(this.who)) this.who = b.heroes.findIndex((_h, i) => b.ready(i));
    if (this.who < 0) { this.who = 0; void this.endRound(); return; }
    this.top();
  }

  /** Whose turn it is steps forward and has a bright card. */
  private frame(): void {
    this.mark.clear();
    this.ours.forEach((f, i) => {
      const from = f.x, to = OURS[this.b.heroes.length - 1][i][0] + (this.mode !== 'busy' && i === this.who ? 26 : 0);
      if (Math.abs(from - to) > 1) void this.s.run(0.14, (k) => { f.x = from + (to - from) * k; });
    });
    if (this.mode !== 'busy') this.mark.add(this.s.box(-548 + this.who * 138, -284, 140, 142, GOLD, L.panel - 1, 14));
  }

  private hint(text: string): void {
    const s = this.s;
    this.panel.add(s.box(0, -186, 1700, 40, '#141d26d8', L.panel - 2));
    this.panel.add(s.text(0, -186, text, Math.min(22, 1230 / Math.max(1, lengthOf(text, 1))), CREAM, L.panel));
  }
  /** One of up to eight keys, in one or two rows right of the cards. */
  private key(i: number, n: number, label: string, tag: string, go: () => void, more: { red?: boolean; off?: boolean } = {}): void {
    const left = -588 + this.b.heroes.length * 138, cols = n <= 3 ? n : Math.ceil(n / 2), w = Math.min(230, (626 - left - (cols - 1) * 10) / cols), one = n <= 3;
    const col = i % cols, row = Math.floor(i / cols);
    this.panel.add(this.s.button({ x: 626 - w / 2 - (cols - 1 - col) * (w + 10), y: one ? -284 : -246 - row * 74, w: w, h: one ? 84 : 68, label: label, tag: tag, layer: L.panel, go: go, red: more.red, off: more.off, size: 25 }));
  }
  private clean(): void { this.panel.clear(); this.infoText = null; }

  private top(): void {
    const { s, b } = this, i = this.who;
    this.mode = 'top';
    this.wish = null;
    this.clean();
    this.refresh();
    this.frame();
    const tell = b.standing().some((k) => b.memory(k)), vows = b.vows(i), fast = taste(s.ctx).fast;
    const keys: [string, string, () => void, { red?: boolean; off?: boolean }][] = [
      [s.line(ARTS.strike[0]), 'strike', () => this.want('act', 'strike'), {}],
      [s.line(ARTS.guard[0]), 'guard', () => this.want('act', 'guard'), {}],
    ];
    if (b.acts(i).some((a) => a.act.who !== 'any')) keys.push([s.say('arts'), 'arts', () => this.list('arts'), {}]);
    if (vows.length) keys.push([s.say('vow'), 'vow', () => this.list('vows'), { red: true, off: !vows.some((v) => v.ok) }]);
    if (tell) keys.push([s.say('tell'), 'tell', () => this.want('tell', ''), { red: true }]);
    if (things(this.g, 'use').length) keys.push([s.say('item'), 'item', () => this.list('bag'), {}]);
    keys.push([s.say('fast', fast), 'fast', () => {
      const t = taste(s.ctx);
      t.fast = s.pace = fast === 3 ? 1 : fast + 1;
      s.ctx.save.set('taste', t);
      this.top();
    }, {}]);
    this.hint(`${s.line(NAMES[b.heroes[i].id])}   ·   ${s.say('round', b.round)}`);
    keys.forEach((k, n) => this.key(n, keys.length, k[0], k[1], k[2], k[3]));
    if (s.ctx.input.device !== 'touch' && !s.at) s.lead('strike');
  }

  /** Everything of one kind with its explanation, so that nothing has to be tried out to know it. */
  private list(what: 'arts' | 'vows' | 'bag'): void {
    const { s, b } = this, i = this.who;
    this.mode = what;
    this.clean();
    const rows: { label: string; price: string; off: boolean; tag: string; go: () => void; info: string }[] = [];
    if (what === 'arts') for (const a of b.acts(i)) if (a.act.who !== 'any') {
      rows.push({ label: s.line(ARTS[a.act.id][0]), price: String(a.act.cost), off: !a.ok, tag: 'act-' + a.act.id, go: () => this.want('act', a.act.id), info: s.line(ARTS[a.act.id][1]).replace('#', String(this.amount(a.act.id))) });
    }
    if (what === 'vows') for (const v of b.vows(i)) rows.push({ label: s.line(VOWS_TEXT[v.vow.id][0]), price: v.vow.knots ? '+' + v.vow.knots : '0', off: !v.ok, tag: 'vow-' + v.vow.id, go: () => this.want('vow', v.vow.id), info: s.line(VOWS_TEXT[v.vow.id][1]) });
    if (what === 'bag') for (const n of things(this.g, 'use')) rows.push({ label: s.line(GOODS[n].name), price: '× ' + this.g.bag[n], off: false, tag: 'use-' + n, go: () => this.want('item', n), info: s.line(GOODS[n].note) });
    const tall = rows.length * 66 + 40, y0 = -158 + tall;
    this.panel.add(s.panel('ui-paper', 120, y0 - tall / 2, 1010, tall, L.panel + 6));
    rows.forEach((r, n) => {
      const y = y0 - 53 - n * 66;
      this.panel.add(s.button({ x: -208, y: y, w: 310, h: 58, label: r.label, tag: r.tag, layer: L.panel + 8, go: r.go, off: r.off, size: 24 }));
      if (what !== 'bag' && r.price !== '0') this.panel.add(s.pic('knot', -22, y, L.panel + 9, 0.55));
      this.panel.add(s.text(what === 'bag' ? -12 : 10, y, r.price, 24, THREAD, L.panel + 9));
      const lines = wrap(r.info, 20, 540).split('\n');
      lines.forEach((t, j) => this.panel.add(s.text(48, y + (lines.length - 1) * 12 - j * 24, t, 20, r.off ? SOFT : INK, L.panel + 9, 'left')));
    });
    this.key(0, 1, s.say('back'), 'back', () => this.top());
    if (s.ctx.input.device !== 'touch') s.lead(rows.filter((r) => !r.off)[0]?.tag ?? 'back');
  }
  private amount(id: string): number {
    const st = this.b.heroes[this.who].stats;
    return Math.round(id === 'stitch' ? 12 + st.power * 1.2 + st.mend : id === 'cover' ? st.guard * 1.6 : id === 'bridge' ? st.guard * 1.1 : id === 'mail' ? 8 + st.power + st.mend : st.guard);
  }

  /** Something was chosen: done at once, or a target is asked for. */
  private want(kind: 'act' | 'vow' | 'item' | 'tell', id: string): void {
    const { b, s } = this, use = kind === 'item' ? GOODS[id].use : undefined;
    this.wish = { kind: kind, id: id };
    const need = kind === 'act' ? actOf(id).need : kind === 'vow' ? vowOf(id).need : kind === 'tell' ? 'foe' : use && (use.heal || use.raise) ? 'ally' : 'none';
    const foes = kind === 'tell' ? b.standing().filter((k) => b.memory(k)) : b.standing();
    if (need === 'none') { this.act(this.who); return; }
    if (need === 'foe' && foes.length === 1) { this.act(FOE + foes[0]); return; }
    if (need === 'ally' && b.heroes.length === 1) { this.act(0); return; }
    this.mode = need;
    this.clean();
    this.hint(s.say(need === 'foe' ? 'chooseFoe' : 'chooseAlly'));
    this.key(0, 1, s.say('back'), 'back', () => this.top());
    // What a blow would do, over every foe.
    if (need === 'foe' && kind === 'act') for (const k of foes) { const n = b.force(this.who, id, k); if (n) this.panel.add(s.sign(this.theirs[k].x, this.theirs[k].mid, '−' + n, 38, CREAM, L.panel)); }
    if (s.ctx.input.device !== 'touch') s.lead(need === 'foe' ? 'foe' + foes[0] : 'hero' + this.who);
  }

  private touchFoe(k: number): void {
    if (this.b.standing().indexOf(k) < 0) return;
    if (this.mode === 'foe') this.act(FOE + k);
    // Pressed without choosing first: a plain blow.
    else if (this.mode === 'top') { this.wish = { kind: 'act', id: 'strike' }; this.act(FOE + k); }
  }
  private touchHero(i: number): void {
    if (this.mode === 'ally') this.act(i);
    else if (this.mode !== 'busy' && this.b.ready(i)) { this.who = i; hear(this.s.ctx, 'move', { volume: 0.5 }); this.top(); }
  }

  private act(to: Side): void {
    const { b, wish, g } = this, i = this.who;
    if (!wish || this.mode === 'busy') return;
    const e = wish.kind === 'act' ? b.do(i, wish.id, to) : wish.kind === 'vow' ? b.give(i, wish.id, to) : wish.kind === 'item' ? b.use(i, wish.id, to) : b.tell(i, to - FOE);
    if (!e) { hear(this.s.ctx, 'nope', { volume: 0.6 }); return; }
    if (wish.kind === 'item') put(g, wish.id, -1);
    this.mode = 'busy';
    this.wish = null;
    this.s.at = null;
    this.clean();
    this.frame();
    void this.show(e).then(() => this.next());
  }

  private async endRound(): Promise<void> {
    const { s, b } = this;
    this.mode = 'busy';
    this.clean();
    this.frame();
    await s.wait(0.2);
    await this.show(b.end());
    if (!b.over && b.foes.some((f) => f.word)) { this.intents(); await this.once('help:foevow', 'helpFoeVow'); }
    this.next();
  }

  // ───────── showing what happened ─────────

  private fig(w: Side): Figure { return w >= FOE ? this.theirs[w - FOE] : this.ours[w]; }
  private async lunge(w: Side, to: Side): Promise<void> {
    const f = this.fig(w), t = this.fig(to), home = f.x, dir = w >= FOE ? -1 : 1, go = (clamp(t.x - dir * 150, -560, 560) - home) * 0.62;
    await this.s.run(0.13, (k) => { f.x = home + go * easeOut(k); f.lean = 7 * k; f.going = 1; });
    void this.s.run(0.24, (k) => { f.x = home + go * (1 - k); f.lean = 7 * (1 - k); f.going = 1 - k; }, 0.1);
  }

  private async show(list: Event[]): Promise<void> {
    const { s, b } = this;
    /** The foe that has already leapt forward for the blows that follow. */
    let leapt = -1;
    for (const e of list) {
      if (e.t === 'act') {
        const f = this.fig(e.who);
        if (e.id !== 'strike' && e.id !== 'guard' && ARTS[e.id]) s.float(f.x, f.y + f.tall + 24, s.line(ARTS[e.id][0]), 28, CREAM, 0.6);
        if (e.id === 'tell') { const t = b.foes[e.to - FOE].def.told; if (t) await this.speech(s.line(t), HUE[b.heroes[e.who].id]); }
        else if (e.to >= FOE) await this.lunge(e.who, e.to);
        else await s.run(0.16, (k) => { f.lift = 10 * Math.sin(k * Math.PI); });
      } else if (e.t === 'hit') {
        const f = this.fig(e.to), foe = e.to >= FOE;
        if (e.from >= FOE && leapt !== e.from) { leapt = e.from; await this.lunge(e.from, e.to); }
        const x = f.x, dir = foe ? 1 : -1;
        hear(s.ctx, e.n ? (foe ? (e.strong ? 'smash' : 'hit') : 'hurt') : 'block', { volume: e.strong ? 0.9 : 0.7 });
        s.fx.burst(e.n ? (e.strong ? FX.heavy : FX.hit) : FX.block, x, f.mid);
        s.float(x + 14 * dir, f.mid + 34, String(e.n), e.strong ? 52 : 42, e.n ? (foe ? CREAM : '#ffb59c') : '#b9d3e0', 0.35);
        this.refresh();
        if (e.from !== e.to) void s.run(0.2, (k) => { f.x = x + dir * 16 * Math.sin(k * Math.PI); });
        await s.wait(0.24);
      } else if (e.t === 'miss') {
        await this.lunge(e.from, 0);
        s.float(this.fig(e.from).x, this.fig(e.from).mid + 50, s.say('miss'), 32, CREAM);
        await s.wait(0.35);
      } else if (e.t === 'heal' || e.t === 'shield') {
        const f = this.fig(e.to), heals = e.t === 'heal';
        if (e.n > 0) {
          hear(s.ctx, heals ? 'mend' : 'guard', { volume: 0.6 });
          s.fx.burst(heals ? FX.mend : FX.shield, f.x, f.mid);
          s.float(f.x, f.mid + 40, '+' + e.n, 38, heals ? '#bfe39a' : '#b9d3e0');
        }
        this.refresh();
        await s.wait(0.18);
      } else if (e.t === 'knots') { hear(s.ctx, e.n > 0 ? 'knot' : 'fray', { volume: 0.6 }); this.refresh(); await s.wait(e.n > 0 ? 0.25 : 0.1); }
      else if (e.t === 'down' || e.t === 'calm') await this.down(e.who);
      else if (e.t === 'vow') { hear(s.ctx, 'vow', { volume: 0.8 }); this.intents(); await this.speech(s.line(VOWS_TEXT[e.id][0]), HUE[b.heroes[e.who].id]); }
      else if (e.t === 'kept' || e.t === 'broken') {
        const f = this.fig(e.who), kept = e.t === 'kept';
        hear(s.ctx, e.t, { volume: 0.8 });
        if (kept) s.fx.burst(FX.kept, f.x, f.mid);
        s.float(0, 200, s.say(e.t), 44, kept ? GOLD : '#c9d2d6', 0.7);
        await s.wait(0.5);
      } else if (e.t === 'foevow') { const w = b.foes[e.who - FOE].word; hear(s.ctx, 'foevow', { volume: 0.8 }); if (w) await this.speech(s.line(w.move.say), '#54636c'); this.intents(); }
      else if (e.t === 'foekept') { const f = this.fig(e.who); s.float(f.x, f.mid + 90, s.say('foeKept'), 36, '#ffb59c', 0.6); s.fx.burst(FX.heavy, -300, 20); leapt = e.who; await s.wait(0.5); }
      else if (e.t === 'foebroken') { const f = this.fig(e.who); hear(s.ctx, 'kept', { volume: 0.7 }); s.fx.burst(FX.kept, f.x, f.mid); s.float(f.x, f.mid + 90, s.say('foeBroken'), 36, GOLD, 0.8); this.intents(); await s.wait(0.5); }
      else if (e.t === 'mark') { const f = this.fig(e.who); s.float(f.x, f.mid + 70, s.say(e.what === 'back' ? 'returns' : e.what), 30, CREAM, 0.5); this.refresh(); await s.wait(0.2); }
      else if (e.t === 'round') { this.refresh(); this.intents(); await s.wait(0.12); }
    }
  }

  /** Something said aloud, across the middle. */
  private async speech(text: string, color: string): Promise<void> {
    const s = this.s, h = new Heap(), rows = wrap(text, 32, 760).split('\n'), wide = Math.max(...rows.map((r) => lengthOf(r, 32))) + 90;
    const all = [h.add(s.box(0, 130, wide, rows.length * 44 + 34, color, L.effect + 12, 16)), ...rows.map((r, i) => h.add(s.text(0, 130 + ((rows.length - 1) / 2 - i) * 44, r, 32, CREAM, L.effect + 13)))];
    await s.run(0.12, (k) => { for (const a of all) a.alpha = k; });
    await s.wait(0.55 + text.length * (s.lang === 'en' ? 0.018 : 0.04));
    await s.run(0.12, (k) => { for (const a of all) a.alpha = 1 - k; });
    h.clear();
  }

  private async down(w: Side): Promise<void> {
    const s = this.s, f = this.fig(w);
    if (w < FOE) { hear(s.ctx, 'down', { volume: 0.7 }); this.refresh(); await s.wait(0.3); return; }
    const d = this.b.foes[w - FOE].def;
    hear(s.ctx, 'untie', { volume: 0.7 });
    s.fx.burst(FX.untie, f.x, f.mid);
    s.float(f.x, f.mid, s.line(d.promise), s.lang === 'en' ? 24 : 27, CREAM, d.boss ? 1.6 : 1.1);
    await s.run(d.boss ? 1.1 : 0.45, (k) => { f.alpha = 1 - k; f.scale = 1 + 0.05 * k; });
    f.visible = false;
  }

  private async finish(): Promise<void> {
    const { s, b, g } = this, h = this.over, lay = L.panel + 20, won = b.over === 'won', was = level(g);
    this.mode = 'busy';
    this.clean();
    this.mark.clear();
    this.signs.clear();
    await s.wait(0.5);
    s.ctx.platform.event('level_end', { fight: this.ask.foes.join('+'), won: won, rounds: b.round, level: was });
    if (won) {
      const xp = b.foes.reduce((n, f) => n + f.def.xp, 0), coins = b.foes.reduce((n, f) => n + f.def.coins, 0);
      g.xp += xp;
      g.coins += coins;
      const now = levelOf(g.xp), rows = [`${s.say('gain', xp)}     ${s.say('gotCoins', coins)}`];
      if (now > was) {
        rows.push(s.say('levelUp', now));
        for (const m of g.party) for (const id of Object.keys(ARTS)) { const a = actOf(id); if (a.who === m && a.level > was && a.level <= now) rows.push(s.say('newArt', `${s.line(ARTS[id][0])} (${s.line(NAMES[m])})`)); }
      }
      hear(s.ctx, now > was ? 'level' : 'won', { volume: 0.8 });
      const height = 200 + rows.length * 44, top = 40 + height / 2;
      h.add(s.panel('ui-paper', 0, 40, 660, height, lay));
      h.add(s.sign(0, top - 58, s.say('won'), 48, THREAD, lay + 2));
      rows.forEach((r, i) => h.add(s.text(0, top - 122 - i * 44, r, Math.min(28, 590 / Math.max(1, lengthOf(r, 1))), i === 1 ? MOSS : INK, lay + 2)));
      h.add(s.button({ x: 0, y: 40 - height / 2 + 56, w: 220, h: 68, label: s.say('ok'), red: true, tag: 'ok', layer: lay + 2, go: () => this.done(b.foes.some((f) => f.calmed) ? 'calm' : 'won') }));
    } else {
      hear(s.ctx, 'lost', { volume: 0.7 });
      h.add(s.panel('ui-paper', 0, 40, 700, 380, lay));
      h.add(s.sign(0, 168, s.say('lost'), 44, INK, lay + 2));
      h.add(s.button({ x: 0, y: 84, w: 420, h: 72, label: s.say('retry'), red: true, tag: 'ok', layer: lay + 2, go: () => this.done('again') }));
      if (g.force > 0) h.add(s.button({ x: 0, y: 2, w: 420, h: 72, label: s.say('easier'), tag: 'easier', layer: lay + 2, go: () => { g.force--; save(s.ctx, g); this.done('again'); } }));
      h.add(s.button({ x: 0, y: -80, w: 420, h: 72, label: s.say('toTitle'), tag: 'totitle', layer: lay + 2, go: () => this.done('title') }));
    }
    if (s.ctx.input.device !== 'touch') s.lead('ok');
  }
}
