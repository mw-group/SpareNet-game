// The Lost-Property Tower: the climb on the screen. Turns fingers, keys and a gamepad into steps, and shows what the rules say.

import type { Actor, Ctx } from '../../../engine/api/core';
import { Board, cost, TINTS, zoneName } from './board';
import * as FX from './effects';
import { clamp, easeBack, easeIn, easeOut, mix, Stage } from './kit';
import { BLUE, cellAt, cellX, cellY, CREAM, GOLD, GREEN, imagesOf, L } from './look';
import { bookPanel, flyPanel, type Kept, kept, menuPanel, savesPanel, talkPanel, traderPanel, type Desk } from './panels';
import { addZone, begin, beside, blade, bottle, CELLS, COLS, copy, type Event, fight, Game, gem, meets, nextHit, type State, TOWER, type What } from './rules';
import { hear, MUSIC } from './sounds';
import { Solver, type Search } from './solve';
import { talk } from './story';
import { NAMES, WORDS, type Line } from './words';
import { FLOORS, type Page, type Zone, zoneOf, ZONES } from './zones';

/** One earlier position and what was done in it. */
interface Back { s: State; did: Line }
const KEEP = 240;

const lordOf = (floor: number): string => ['stand', 'bear', 'index', 'clock', 'gloam'][zoneOf(floor)];

/** Fetches the zones up to this one, as far as they are not here yet. */
async function build(ctx: Ctx, zone: number): Promise<void> { while (ZONES.length <= zone) addZone(await ctx.content.get<Zone>('zones', ZONES.length)); }

/** What is taken back, in a word. */
function nameOf(w: What): Line {
  switch (w.kind) {
    case 'beast': return NAMES[w.beast.id];
    case 'folk': return NAMES[w.who];
    case 'key': return WORDS['key' + w.color];
    case 'door': return ['the door', '扉', '开门'];
    case 'gem': return WORDS[w.good];
    case 'bottle': return ['the bottle', '薬', '喝药'];
    case 'up': case 'down': return ['the stairs', '階段', '楼梯'];
    default: return ['the find', '拾い物', '捡东西'];
  }
}

class Play implements Desk {
  s: Stage;
  g: Game;
  board: Board;
  private ctx: Ctx;
  private hero: Actor;
  private shade: Actor;
  private face = 1;
  private back: Back[] = [];
  private path: number[] = [];
  /** Something is being shown: no new step yet. */
  private busy = 0;
  private held = 0;
  private hud: Record<string, Actor> = {};
  /** Where the numbers begin. */
  private from: Record<string, number> = { floor: -326 };
  private shown: Record<string, number> = {};
  private line: Actor | null = null;
  private lineTime = 0;
  /** What the bar says while nothing else is said, and the cell the hero looks at. */
  private rest: Actor | null = null;
  private resting = '';
  private aim = -1;
  /** The flying button, dim until the feather is found. */
  private wing: Actor[] = [];
  /** Hangs over the old king until he was spoken to. */
  private mark: Actor | null = null;
  private quick = false;
  // ── the look ahead: is there still a way to the lord of this zone? ──
  private look: Search | null = null;
  private solver: Solver | null = null;
  private tries = 0;
  private pause = 0;
  private safe: State | null = null;
  private asked = false;

  constructor(ctx: Ctx, from: State) {
    this.ctx = ctx;
    const s = (this.s = new Stage(ctx));
    this.g = new Game(copy(from));
    // The frame for the stick belongs to panels only; on the board the stick walks.
    s.idle = () => false;
    s.box(0, 0, 760, 1400, '#2c2432', L.back);
    this.board = new Board(s, this.g);
    this.board.show();
    this.shade = s.dot(0, 0, 25, '#120d0b', L.hero - 1); this.shade.scaleY = 0.34; this.shade.alpha = 0.36;
    this.hero = s.pic('hero', 0, 0, L.hero);
    this.stand();
    this.makeHud();
    this.music();
    s.each((dt) => this.frame(dt));
    this.think();
    this.ahead();
    if (!from.steps) this.tell(s.say('floor', from.floor + 1) + '  ' + s.say(zoneName(from.floor)), 4);
  }

  /** Fetches the pictures of the next zone while there is time. */
  private ahead(): void { const next = this.g.zone + 1; if (next < 5) this.ctx.time.after(4, () => void this.ctx.load(imagesOf(next))); }
  /** Every zone has a tune of its own. */
  private music(): void { const name = ['cellar', 'loft', 'books', 'clocks', 'hoard'][this.g.zone]; if (MUSIC[name]) this.ctx.audio.music(name, { volume: 0.4 }); }

  // ───────── the screen round the board ─────────

  private makeHud(): void {
    const { s } = this;
    s.skin('bar', 0, 632, 700, 74, L.hud - 1);
    s.skin('bar', 0, 551, 700, 78, L.hud - 1);
    (['brass', 'green', 'violet'] as const).forEach((k, i) => { s.pic('key-' + k, 122 + i * 82, 632, L.hud, 0.76); this.from['key' + i] = 146 + i * 82; });
    (['heart', 'ic-sword', 'ic-shield', 'coin', 'light'] as const).forEach((n, i) => {
      const x = [-318, -148, -18, 112, 236][i];
      s.pic(n, x, 551, L.hud, 0.94);
      const k = ['hp', 'atk', 'def', 'gold', 'light'][i];
      this.from[k] = x + 28;
    });
    s.skin('bar', 0, -478, 700, 104, L.hud - 1);
    const icons: [string, string, () => void][] = [
      ['b-undo', 'undo', () => this.undo()], ['b-book', 'book', () => bookPanel(this)], ['b-fly', 'fly', () => this.fly()], ['b-save', 'save', () => savesPanel(this)], ['b-menu', 'menu', () => menuPanel(this)],
    ];
    icons.forEach(([n, tag, go], i) => {
      const all = s.icon(n, -272 + i * 136, -588, 0.96, L.hud, tag, () => this.open(go));
      const word = s.text(-272 + i * 136, -652, s.say('tag' + tag), 21, CREAM, L.hud);
      if (tag === 'fly') this.wing = [...all, word];
    });
    this.update();
  }
  private open(fn: () => void): void { this.path = []; if (!this.busy && !this.s.depth) fn(); }

  /** Numbers begin at a fixed place. A text keeps the width it was made with, so a changed one is made anew. */
  private write(k: string, text: string): void {
    const y = k === 'floor' || k.startsWith('key') ? 634 : 553, size = k === 'floor' ? (this.s.lang === 'en' ? 23 : 27) : k === 'hp' ? (text.length > 4 ? 26 : text.length > 3 ? 30 : 34) : k.startsWith('key') ? 28 : 29;
    this.hud[k]?.kill();
    if (k === 'floor' && this.s.lang === 'ja') { this.hud[k] = this.s.text(this.from[k], y, text, 26, CREAM, L.hud, { align: 'left' }); return; }
    this.hud[k] = this.s.sign(this.from[k], y, text, /^(atk|def|gold|light)$/.test(k) && text.length > 2 ? 25 : size, k === 'hp' ? '#ffb4a8' : CREAM, L.hud, 'left');
  }
  private update(): void {
    const { s, g: { s: h } } = this;
    const put = (k: string, n: number): void => {
      const was = this.shown[k];
      if (was === n) return;
      this.write(k, String(n)); this.shown[k] = n;
      const a = this.hud[k];
      if (was !== undefined) void s.run(0.3, (v) => { if (a.alive) a.scaleX = a.scaleY = 1 + 0.28 * Math.sin(v * Math.PI); });
    };
    this.write('floor', s.say('floor', h.floor + 1) + '  ' + s.say(zoneName(h.floor)));
    for (const k of ['hp', 'atk', 'def', 'gold', 'light'] as const) put(k, h[k]);
    h.keys.forEach((n, i) => put('key' + i, n));
    for (const a of this.wing) a.alpha = h.feather ? 1 : 0.45;
    this.board.numbers();
  }

  /** A line of words under the board. */
  tell(text: string, seconds = 3.2): void {
    this.line?.kill();
    this.line = this.s.text(0, -478, text, this.s.lang === 'en' ? 25 : 27, CREAM, L.hud, { width: 630 });
    this.lineTime = seconds;
  }

  /** One thing beside the hero, in words. */
  private about(w: What): string {
    const { s, g } = this, z = g.zone, name = (who: string): string => s.pick(NAMES[who]);
    switch (w.kind) {
      case 'beast': {
        const f = fight(g.s, w.beast, g.s.level), t = w.beast.trait;
        const blow = s.say('blow', t === 'twice' ? f.hurt / 2 + '×2' : f.hurt);
        return name(w.beast.id) + (t && t !== 'twice' ? '  ·  ' + s.say(t) : '') + '\n' + blow + '  ·  ' + (f.loss === Infinity ? s.say('missing', nextHit(g.s, w.beast, g.s.level)) : f.loss ? s.say('costs', f.loss) : s.say('nocost'));
      }
      case 'folk': return name(w.who);
      case 'moth': case 'lantern': return name(w.kind) + '  ·  ' + s.say('trade');
      case 'key': return s.say('key' + w.color);
      case 'door': return !g.s.told.king && !g.s.keys[0] ? s.say('wave') : s.say('lock', g.s.keys[w.color]).replace('$', s.say('key' + w.color));
      case 'gem': return s.say(w.good) + ' +' + gem(z);
      case 'bottle': return s.say('hp') + ' +' + bottle(z, w.large);
      case 'sword': return s.say('atk') + ' +' + blade(z);
      case 'shield': return s.say('def') + ' +' + blade(z);
      case 'gate': return s.say('shut');
      case 'crack': return s.say('cracked');
      case 'up': case 'down': return s.say(w.kind);
      default: return '';
    }
  }
  /** What the bar shows by itself: the thing in front, or a monster at his side, or what waits further up. */
  private glance(): string {
    const { s, g } = this, { s: h } = g, near = beside(h.cell), at = near.includes(this.aim) ? this.about(g.here(this.aim)) : '';
    if (at) return at;
    const beast = near.map((c) => g.here(c)).find((w) => w.kind === 'beast');
    if (beast) return this.about(beast);
    if (!h.told.king && !h.floor) return s.say('wave');
    const other = near.map((c) => this.about(g.here(c))).find((t) => t);
    if (other) return other;
    const id = lordOf(h.floor);
    if (h.told[id]) return s.say(id === 'gloam' ? 'freed' : 'way');
    return s.say('lord') + s.pick([': ', '：', '：']) + this.about(meets({ kind: 'beast', beast: ZONES[g.zone].lord }, h.told));
  }
  private watch(): void {
    const { s, g } = this, waits = !g.s.floor && !g.s.told.king;
    if (waits && !this.mark) { const c = TOWER[0].plan.findIndex((w) => w.kind === 'folk'); this.mark = s.sign(cellX(c), cellY(c) + 56, '!', 40, GOLD, L.number); }
    if (this.mark) { if (waits) this.mark.y = cellY(TOWER[0].plan.findIndex((w) => w.kind === 'folk')) + 56 + 4 * Math.sin(this.ctx.time.now * 2.2); else { this.mark.kill(); this.mark = null; } }
    const quiet = !this.line || this.line.alpha <= 0, text = quiet ? this.glance() : '';
    if (text === this.resting) return;
    this.resting = text; this.rest?.kill(); this.rest = null;
    if (text) this.rest = s.text(0, -478, text, s.lang === 'en' ? 24 : 26, CREAM, L.hud, { width: 640 });
  }

  // ───────── the hero ─────────

  private stand(): void { const { s: h } = this.g; this.place(cellX(h.cell), cellY(h.cell)); }
  private place(x: number, y: number, up = 0): void {
    this.hero.x = x; this.hero.y = y + 6 + up;
    this.shade.x = x; this.shade.y = y - 28;
    this.hero.scaleX = this.face;
  }
  private turn(to: number): void { const d = (to % COLS) - (this.g.s.cell % COLS); if (d) this.face = Math.sign(d); }

  private frame(dt: number): void {
    const { ctx, s, g } = this, { input } = ctx;
    if (this.line && (this.lineTime -= dt) < 0) this.line.alpha = Math.max(0, this.line.alpha - dt * 2);
    g.s.time += dt;
    this.wonder(dt);
    if (!this.busy) this.watch();
    if (!this.busy && !this.path.length) { const k = Math.sin(ctx.time.now * 2); this.hero.scaleY = 1 + 0.02 * k; this.hero.scaleX = this.face * (1 - 0.012 * k); }
    if (s.depth) { this.path = []; this.held = 0.2; return; }
    if (this.busy) { if (input.pointer.pressed || input.pressed('use')) this.quick = true; return; }

    if (input.pointer.pressed) {
      const c = cellAt(input.pointer.x, input.pointer.y);
      if (c >= 0) this.goTo(c);
      else if (Math.abs(input.pointer.y - 551) < 40) this.tell(s.say('what' + ['hp', 'atk', 'def', 'gold', 'light'][[-175, -45, 85, 210].filter((x) => input.pointer.x > x).length]));
    }
    if (input.pressed('undo')) { this.undo(); return; }
    if (input.pressed('book')) { this.open(() => bookPanel(this)); return; }
    if (input.pressed('fly')) { this.open(() => this.fly()); return; }
    if (input.pressed('save')) { this.open(() => savesPanel(this)); return; }
    if (input.pressed('menu')) { this.open(() => menuPanel(this)); return; }
    const st = input.stick('walk'), push = Math.hypot(st.x, st.y) > 0.6;
    if (push) {
      this.path = [];
      // The first step comes at once, the next after a short rest, so that one push is one step.
      const first = this.held === 0;
      this.held += dt;
      if (first || this.held > 0.24) {
        const c = g.s.cell, x = c % COLS;
        const d = Math.abs(st.x) > Math.abs(st.y) ? (st.x > 0 ? (x < COLS - 1 ? 1 : 0) : x ? -1 : 0) : st.y > 0 ? (c >= COLS ? -COLS : 0) : c < CELLS - COLS ? COLS : 0;
        // Holding the stick walks; whatever costs something wants a push of its own.
        if (d && (first || g.here(c + d).kind === 'floor')) this.act(c + d);
      }
      return;
    }
    this.held = 0;
    if (input.pressed('use')) { const w = g.here(g.s.cell).kind; if (w === 'up' || w === 'down') this.act(g.s.cell); return; }
    if (this.path.length) this.act(this.path.shift()!);
  }

  private goTo(c: number): void {
    const { g } = this, w = g.here(c);
    this.path = [];
    if (w.kind === 'wall') return;
    if (c === g.s.cell) { if (w.kind === 'up' || w.kind === 'down') this.path = [c]; return; }
    const way = g.way(c);
    if (way) { this.path = way; this.s.fx.burst(FX.arrive, cellX(c), cellY(c), { scale: 0.5 }); }
    // Out of reach, but one may still ask what it is.
    else if (w.kind === 'beast') {
      const [n] = cost(g, w.beast);
      this.tell(this.s.pick(NAMES[w.beast.id]) + '  ·  ' + (n === '×' ? this.s.say('scratch', nextHit(g.s, w.beast, g.s.level)) : this.s.say('costs', n)));
    } else {
      hear(this.ctx, 'nope', { volume: 0.4 });
      this.tell(this.s.say('blocked'));
      // The doors he could walk up to swell a little: one of them may be the way.
      for (let d = 0; d < CELLS; d++) if (/^(door|gate)$/.test(g.here(d).kind) && g.way(d)) { const a = this.board.thing(d); if (a) void this.s.run(0.6, (k) => { if (a.alive) a.scaleX = a.scaleY = 1 + 0.12 * Math.sin(k * Math.PI); }); }
    }
  }

  /** Keeps the position before something that cannot be walked back. */
  private remember(did: Line): void {
    this.back.push({ s: copy(this.g.s), did: did });
    if (this.back.length > KEEP) this.back.shift();
  }

  private act(cell: number): void {
    const { s, g, ctx } = this, w = g.here(cell), from = g.s.cell, across = this.path.length > 0 && /^(up|down)$/.test(w.kind), counts = w.kind !== 'floor' && w.kind !== 'wall' && !across;
    // The zone above is fetched when its lord falls. If that came to nothing then, the stairs try again.
    if (w.kind === 'up' && !across && !TOWER[g.s.floor + 1] && g.s.floor + 1 < FLOORS) { this.path = []; void this.onward().then((there) => { if (there) this.act(cell); }); return; }
    this.turn(cell);
    this.aim = cell;
    if (counts) this.remember(nameOf(w));
    const e = g.go(cell, across);
    const done = /^(open|break|take|stairs)$/.test(e.kind) || (e.kind === 'fight' && e.won);
    if (done) this.think(); else if (counts) this.back.pop();
    switch (e.kind) {
      case 'step': this.walk(from, cell); this.aim = cell + cell - from; return;
      case 'take': this.walk(from, cell); this.took(cell, e); break;
      case 'need': case 'shut':
        this.path = []; this.nudge(cell); hear(ctx, 'locked', { volume: 0.7 });
        this.tell(s.say(e.kind === 'need' ? (g.s.told.king ? 'need' + e.color : 'king0') : w.kind === 'gate' ? 'shut' : 'walled'));
        return;
      case 'open': this.unlock(cell); break;
      case 'break': this.nudge(cell); hear(ctx, 'crumble'); this.board.lift(cell)?.kill(); s.fx.burst(FX.rubble, cellX(cell), cellY(cell)); this.tell(s.say('crack')); break;
      case 'stairs': this.path = []; hear(ctx, 'stairs', { volume: 0.8 }); void this.change(); return;
      case 'talk': this.path = []; this.nudge(cell); this.speak(e.who); return;
      case 'fight': this.path = []; void this.battle(e, from); return;
      default: this.path = []; return;
    }
    this.auto();
  }

  private walk(from: number, to: number): void {
    const { s } = this, x0 = cellX(from), y0 = cellY(from), x1 = cellX(to), y1 = cellY(to);
    this.busy++;
    hear(this.ctx, 'step', { volume: 0.28 });
    void s.run(0.115, (k) => { this.place(mix(x0, x1, k), mix(y0, y1, k), 7 * Math.sin(k * Math.PI)); this.hero.angle = -3 * this.face * Math.sin(k * Math.PI); })
      .then(() => { this.busy--; this.hero.angle = 0; s.fx.burst(FX.dust, x1, y1 - 28); });
  }
  /** Leans against something that does not give way. */
  private nudge(to: number): void {
    const { s: h } = this.g, x = cellX(h.cell), y = cellY(h.cell), dx = cellX(to) - x, dy = cellY(to) - y;
    this.busy++;
    void this.s.run(0.2, (k) => { const v = 0.22 * Math.sin(k * Math.PI); this.place(x + dx * v, y + dy * v); }).then(() => { this.busy--; });
  }

  private took(cell: number, e: Extract<Event, { kind: 'take' }>): void {
    const { s, ctx } = this, w = e.what, x = cellX(cell), y = cellY(cell), a = this.board.lift(cell)!;
    const name = w.kind === 'key' ? 'key' : w.kind === 'gem' ? (w.good === 'atk' ? 'gem-red' : 'gem-blue') : w.kind === 'bottle' ? (w.large ? 'potion-b' : 'potion-s') : '';
    s.fx.burst(FX.pickup(TINTS[name] ?? GOLD), x, y);
    a.layer = L.fly;
    // It hops up and goes to its number above. The numbers are made anew when they change, so only the place is kept.
    const number = w.kind === 'key' ? this.hud['key' + w.color] : w.kind === 'gem' ? this.hud[w.good] : w.kind === 'bottle' ? this.hud.hp : w.kind === 'sword' ? this.hud.atk : w.kind === 'shield' ? this.hud.def : null, goal = number && { x: number.x, y: number.y };
    void s.run(0.2, (k) => { a.y = y + 34 * easeOut(k); a.scaleX = a.scaleY = 1 + 0.2 * k; })
      .then(() => s.run(0.3, (k) => { const v = easeIn(k); if (goal) { a.x = mix(x, goal.x, v); a.y = mix(y + 34, goal.y, v); } else a.alpha = 1 - v; a.scaleX = a.scaleY = 1.2 - 0.7 * v; }, 0.06))
      .then(() => { a.kill(); this.update(); });
    const text = w.kind === 'gem' ? '+' + e.amount + ' ' + s.say(w.good) : w.kind === 'bottle' ? '+' + e.amount : w.kind === 'key' ? s.say('key' + w.color) : w.kind === 'sword' ? '+' + e.amount + ' ' + s.say('atk') : w.kind === 'shield' ? '+' + e.amount + ' ' + s.say('def') : '';
    if (text) this.rise(x, y + 56, text, w.kind === 'bottle' ? GREEN : w.kind === 'gem' ? (w.good === 'atk' ? '#ffab9e' : '#b5d2ff') : GOLD, 24);
    hear(ctx, w.kind === 'key' ? 'key' : w.kind === 'gem' ? 'gem' : w.kind === 'bottle' ? 'drink' : w.kind === 'letter' ? 'letter' : 'treasure', { volume: 0.8 });
    if (/^(sword|shield|button|feather)$/.test(w.kind)) { this.path = []; this.tell(w.kind === 'button' && e.amount >= 5 ? s.say('allbuttons') : s.say(w.kind) + (w.kind === 'button' ? '\n' + s.say('buttons', e.amount) : ''), 6); }
    if (w.kind === 'letter') { this.path = []; const pages = ZONES[this.g.zone].letters[this.g.s.floor]; if (pages) ctx.time.after(0.3, () => talkPanel(this, pages, () => undefined)); }
  }

  /** Small words that rise from the board and fade. */
  private rise(x: number, y: number, text: string, color: string, size: number): void {
    const a = this.s.sign(clamp(x, -270, 270), y, text, size, color, L.fly + 2);
    void this.s.run(0.16, (k) => { a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); }).then(() => this.s.run(0.7, (k) => { a.y = y + 34 * k; a.alpha = 1 - easeIn(k); }, 0.1)).then(() => a.kill());
  }

  private unlock(cell: number): void {
    const { s } = this, x = cellX(cell), y = cellY(cell);
    this.nudge(cell);
    hear(this.ctx, 'door');
    const a = this.board.lift(cell)!;
    this.busy++;
    void s.run(0.24, (k) => { a.scaleX = 1 - 0.98 * easeIn(k); a.x = x - 38 * easeIn(k); a.alpha = 1 - 0.4 * k; }, 0.08).then(() => { a.kill(); this.busy--; });
    s.fx.burst(FX.pickup(GOLD), x, y, { amount: 0.6 });
    this.update();
  }

  /** The fight: a few blows to and fro. Long fights are shown shortened, the numbers are always whole. */
  private async battle(e: Extract<Event, { kind: 'fight' }>, from: number): Promise<void> {
    const { s, ctx, g } = this, a = this.board.thing(e.cell)!, f = e.result, lord = !!e.beast.lord;
    const x0 = cellX(from), y0 = cellY(from), x1 = cellX(e.cell), y1 = cellY(e.cell);
    if (!e.won) {
      this.nudge(e.cell); hear(ctx, 'nope');
      this.tell(f.loss === Infinity ? s.say('scratch', nextHit(g.s, e.beast, g.s.level)) : s.pick(NAMES[e.beast.id]) + '  ·  ' + s.say('strong') + ' ' + s.say('costs', f.loss));
      return;
    }
    this.busy++; this.quick = false;
    const here = ZONES[g.zone], named = !!here.named && !!g.s.told.name;
    if (lord) await this.pages(named ? here.named!.before : [{ who: e.beast.id, text: here.words.before }]);
    this.board.busy.add(e.cell);
    const dx = x1 - x0, dy = y1 - y0, ax = a.x, ay = a.y;
    const shown = Math.min(f.blows, lord ? 7 : 3), backs = f.back ? Math.min(f.back, shown - 1 + (e.beast.trait === 'quick' ? 1 : 0)) : 0;
    let lost = 0, left = f.loss, backed = 0;
    const span = (t: number): number => (this.quick ? t * 0.3 : t);
    const struck = async (): Promise<void> => {
      const part = backed === backs - 1 ? left : Math.round(f.loss / backs);
      backed++; left -= part; lost += part;
      let hit = false;
      await s.run(span(0.2), (k) => {
        const v = Math.sin(k * Math.PI);
        a.x = ax - dx * 0.42 * v; a.y = ay - dy * 0.42 * v; a.angle = -8 * this.face * v;
        if (k > 0.45 && !hit) {
          hit = true; s.fx.burst(part ? FX.hurt : FX.block, x0, y0); hear(ctx, part ? 'ouch' : 'block', { volume: 0.7 });
          this.rise(x0, y0 + 40, part ? '-' + part : '0', part ? '#ff9a8a' : BLUE, 28); this.write('hp', String(g.s.hp + f.loss - lost));
        }
        if (hit) this.hero.x = x0 - dx * 0.1 * v;
      });
      this.place(x0, y0);
    };
    if (e.beast.trait === 'quick' && backs) await struck();
    for (let i = 0; i < shown; i++) {
      const last = i === shown - 1;
      let hit = false;
      this.hero.setImage('hero-hit');
      await s.run(span(last ? 0.24 : 0.19), (k) => {
        const v = Math.sin(k * Math.PI);
        this.place(x0 + dx * 0.46 * v, y0 + dy * 0.46 * v);
        if (k > 0.45 && !hit) { hit = true; s.fx.burst(FX.strike(last ? 1.6 : 1), mix(x0, x1, 0.8), mix(y0, y1, 0.8)); hear(ctx, last ? 'finish' : 'strike', { volume: 0.75 }); this.rise(x1, y1 + 44, String(f.hit * (last ? f.blows - i : 1)), CREAM, last ? 32 : 26); }
        if (hit) { a.x = ax + dx * 0.1 * v; a.y = ay + dy * 0.1 * v; }
      });
      this.hero.setImage('hero');
      this.place(x0, y0);
      if (!last && backed < backs) await struck();
    }
    this.board.lift(e.cell);
    hear(ctx, 'home', { volume: 0.8 });
    s.fx.burst(FX.home(lord ? 2.2 : 1), x1, y1);
    void s.run(lord ? 0.9 : 0.45, (k) => { a.y = ay + 46 * easeOut(k); a.alpha = 1 - easeIn(k); a.scaleX = a.scaleY = 1 + 0.1 * k; }).then(() => a.kill());
    this.rise(x1 - 14, y1 + 6, '+' + e.beast.gold, GOLD, 24);
    for (const c of e.gates) { this.board.lift(c)?.kill(); s.fx.burst(FX.splinters, cellX(c), cellY(c)); hear(ctx, 'door'); }
    this.shown.hp = -1;
    this.update();
    if (lord) { hear(ctx, 'victory'); await this.pages([{ who: e.beast.id, text: named ? here.named!.after : here.words.after }]); }
    this.busy--;
    this.auto();
    if (lord) void this.onward();
  }
  /** The lord of this zone is beaten: tells the platform and fetches the zone above. */
  private async onward(): Promise<boolean> {
    const { ctx, g } = this, { zone } = g;
    this.busy++;
    this.auto();
    if (ctx.content.reached('zones') <= zone || zone === 4) await ctx.content.result('zones', zone, { won: true });
    if (ctx.content.reached('zones') > zone) await build(ctx, zone + 1);
    this.busy--;
    return ZONES.length > zone + 1;
  }
  private pages(pages: Page[]): Promise<void> { return new Promise((done) => talkPanel(this, pages, done)); }

  private async change(): Promise<void> {
    const { s } = this;
    this.busy++;
    const veil = s.box(0, 30, 700, 860, '#17110f', L.frame - 1);
    await s.run(0.16, (k) => { veil.alpha = k; });
    await this.ctx.load(imagesOf(this.g.zone));
    this.board.show(); this.stand(); this.update(); this.music();
    const { s: h } = this.g;
    this.tell(s.say('floor', h.floor + 1) + '  ' + s.say(zoneName(h.floor)), 2.4);
    await s.run(0.24, (k) => { veil.alpha = 1 - k; });
    veil.kill();
    this.busy--;
    this.auto();
    this.ahead();
  }

  private speak(who: string): void {
    const { s, g } = this;
    if (who === 'moth' || who === 'lantern') { traderPanel(this, who); return; }
    const t = talk(who, g);
    if (!t.pages.length) return;
    talkPanel(this, t.pages, () => {
      if (!t.after) return;
      const { hp, atk, def } = g.s, k = g.s.keys[0], name = g.s.told.name;
      this.remember(NAMES[who]);
      t.after();
      if (g.s.hp > hp) this.rise(this.hero.x, this.hero.y + 50, '+' + (g.s.hp - hp), GREEN, 28);
      if (g.s.atk > atk) this.rise(this.hero.x, this.hero.y + 50, '+' + (g.s.atk - atk) + ' ' + s.say('atk'), '#ffab9e', 28);
      if (g.s.def > def) this.rise(this.hero.x, this.hero.y + 50, '+' + (g.s.def - def) + ' ' + s.say('def'), '#b5d2ff', 28);
      if (g.s.told.name !== name) { hear(this.ctx, 'treasure', { volume: 0.8 }); this.tell(s.say('named'), 6); }
      if (who === 'linnet') { this.auto(); this.ctx.goto('over', g.s); return; }
      if (g.s.keys[0] > k) { this.rise(this.hero.x, this.hero.y + 84, s.say('key0'), GOLD, 24); hear(this.ctx, 'key'); }
      this.changed();
    });
  }

  // ───────── what the panels do ─────────

  buy(from: 'moth' | 'lantern', good: 'atk' | 'def' | 'hp'): boolean {
    this.remember(NAMES[from]);
    if (!this.g.buy(from, good)) { this.back.pop(); hear(this.ctx, 'nope'); return false; }
    hear(this.ctx, 'buy');
    this.changed();
    return true;
  }
  private changed(): void { this.update(); this.think(); this.auto(); }
  private fly(): void { if (this.g.s.feather) flyPanel(this); else { hear(this.ctx, 'nope', { volume: 0.6 }); this.tell(this.s.say('nofeather')); } }
  flyTo(floor: number): void {
    if (floor === this.g.s.floor) return;
    this.remember(['the flight', '飛ぶ前', '飞行']);
    this.g.enter(floor, 'down');
    hear(this.ctx, 'fly');
    void this.change();
  }
  undo(): void {
    if (this.busy || this.s.depth) return;
    this.path = [];
    const b = this.back.pop();
    if (!b) { hear(this.ctx, 'nope', { volume: 0.6 }); this.tell(this.s.say('nothing')); return; }
    this.restore(b.s);
    hear(this.ctx, 'undo', { volume: 0.8 });
    this.tell(this.s.say('undone').replace('#', this.s.pick(b.did)));
  }
  /** Puts the climb back to an earlier position. The clock goes on. */
  private restore(to: State): void {
    this.g = new Game({ ...copy(to), time: Math.max(this.g.s.time, to.time) });
    this.board.swap(this.g);
    this.board.show(); this.stand(); this.update(); this.music(); this.think(); this.auto();
  }
  load(n: number): void {
    const k = kept(this.ctx, n);
    if (!k) return;
    // Its floor may need pictures that are not here yet, so the scene begins anew.
    this.ctx.goto('play', copy(k.s));
  }
  keep(n: number): void { this.ctx.save.set('place' + n, { s: copy(this.g.s) } satisfies Kept); hear(this.ctx, 'letter', { volume: 0.7 }); this.tell(this.s.say('savedit')); }
  private auto(): void { this.ctx.save.set('place0', { s: copy(this.g.s) } satisfies Kept); }
  leave(): void { this.auto(); this.ctx.goto('title'); }

  // ───────── is there still a way? ─────────

  private think(): void {
    this.look = null; this.tries = 0; this.pause = 0.8;
    this.solver = this.g.s.told[lordOf(this.g.s.floor)] ? null : new Solver(copy(this.g.s), 26);
  }
  /** A little of the search in every frame. When five ways of judging find nothing, the princess's bird says so, once. */
  private wonder(dt: number): void {
    if (!this.solver || this.busy) return;
    if (this.pause > 0) { this.pause -= dt; return; }
    this.look ??= this.solver.begin();
    this.solver.step(this.look, 6);
    if (this.look.best) { this.safe = this.solver.from; this.solver = null; this.asked = false; return; }
    if (!this.look.done) return;
    if (++this.tries < 5) { this.look = null; this.solver = new Solver(this.solver.from, 40, undefined, this.tries); return; }
    if (!this.asked && this.s.depth) { this.tries = 4; this.look = null; return; }
    this.solver = null;
    if (this.asked || !this.safe) return;
    this.asked = true;
    const to = this.safe;
    talkPanel(this, [{ who: 'letter', text: WORDS.stuck }], () => undefined, [[this.s.say('goback'), () => { this.remember(NAMES.letter); this.restore(to); }], [this.s.say('stay'), () => undefined]]);
  }
}

export const playScene = async (ctx: Ctx, data?: unknown): Promise<void> => {
  const old = data === 'new' ? null : ((data as State | undefined) ?? kept(ctx, 0)?.s);
  if (!old && data !== 'new') { ctx.goto('title'); return; }
  await Promise.all([ctx.load(imagesOf(old ? zoneOf(old.floor) : 0)), build(ctx, old ? zoneOf(old.top) : 0)]);
  const from = old ?? begin();
  new Play(ctx, from);
};
