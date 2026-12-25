// One hill from the first wave to the harvest: fingers, keys and gamepads, the numbers at the rim, and the menus over it.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import type { Bar } from '../../../engine/api/skin';
import type { Link } from './link';
import { BUG_LOOK, H, W } from './look';
import { Panel, dress } from './panel';
import { DEVICES, Game, LEVELS, LOST, STEP, price, type Bug, type Device, type MapDef, type News, type Order } from './rules';
import { PAL } from './skin';
import { hear } from './sounds';
import { View } from './view';
import { TEXT, langOf, pick, type Words } from './words';

export interface Setup { mode: 'one' | 'two' | 'online'; level: number }
/** Everybody plays this hardness; the others are for check-hills.mjs. */
export const HARD = 1;
/** A game with its hill, ready to begin. */
export interface Chosen extends Setup { map: MapDef }
/** What a star counts in the ranking, which the platform adds up from the best of all hills. */
const WORTH = 2;
export const starsOf = (ctx: Ctx, level: number): number => ctx.content.best('hills', level) / WORTH;
let opening = false;
/** Fetches a hill, counted from 0, and begins it alone or with two on one screen. */
export async function openHill(ctx: Ctx, { mode, level }: Setup): Promise<void> {
  if (opening) return;
  opening = true;
  try { ctx.goto('play', { mode, level, map: await ctx.content.get<MapDef>('hills', level) } satisfies Chosen); } finally { opening = false; }
}
/** Two people face a third more insects than one. */
export const newGame = (s: Chosen, seed: number, hard = HARD): Game => new Game(s.map, hard, s.mode === 'one' ? 1 : 1.35, seed);

/** One of up to two wardens at this device: a frame that walks over gates and stones, and the menu they have open. */
interface Hand { field: Panel; menu: Panel | null; pad: number; disc: Actor | null; chosen: Device | null }

export class Play {
  private view: View;
  private fire: Fx;
  private hud: Panel;
  private hands: Hand[] = [];
  private over: Panel | null = null;
  private w: Words;
  private credit = 0; private fast = false; private paused = false;
  private money!: Actor; private rice!: Bar; private wave!: Actor; private waveAt!: Actor; private call: ReturnType<Panel['button']> | null = null;
  private note: Actor | null = null; private plate: Actor; private noteLeft = 0; private noted = new Set<string>();
  private shown = { money: -1, rice: -1, wave: '', call: '' };
  private pointer: Actor | null = null; private pointAt = ''; private time = 0; private closing = -1;
  private quiet: Record<string, number> = {};
  private stale: Hand | null = null;

  constructor(private ctx: Ctx, readonly setup: Setup, readonly game: Game, private link: Link | null) {
    this.w = TEXT[langOf(ctx)];
    this.fire = dress(ctx, 26);
    this.view = new View(ctx, game, setup.level, this.fire);
    if (link) link.onNews = (what) => this.line(what);
    this.hud = this.numbers();
    this.plate = this.hud.board(0, -H / 2 + 40, 800, 52, 'plaque');
    this.plate.visible = false;
    for (let i = 0; i < (setup.mode === 'two' ? 2 : 1); i++) this.hands.push(this.hand(i));
    ctx.audio.music('calm', { volume: 0.45 });
    if (setup.mode === 'two') this.say(pick(ctx, this.w.twoHint), 9);
  }

  // ───────── What can be touched ─────────

  private hand(i: number): Hand {
    const { game, view, ctx } = this, field = new Panel(ctx, 30, 0.1), h: Hand = { field, menu: null, pad: -1, disc: null, chosen: null };
    field.bare = true; field.who = this.setup.mode === 'two' ? ((i + 1) as 1 | 2) : 0;
    const spot = (x: number, y: number, w: number, high: number, fn: () => void, on = true): void => { field.buttons.push({ x, y, w, h: high, parts: [], on, fn }); };
    for (const run of game.runs) if (run.gate) { const p = view.board(run); spot(p.x, p.y + 14, 76, 66, () => this.ask({ do: 'gate', run: run.i })); }
    game.map.pads.forEach((_, k) => { const p = view.pad(k); spot(p.x, p.y + 8, 78, 76, () => this.openPad(h, k)); });
    // The last one stands for the button that calls the next wave, for keys only.
    spot(0, H / 2 - 44, 260, 60, () => this.next(), false);
    return h;
  }
  private ask(o: Order): void {
    if (this.link) this.link.ask(o); else this.game.order(o);
    if (o.do !== 'gate') hear(this.ctx, 'tap', { volume: 0.5 });
  }
  private next(): void { if (this.game.rest > 0) this.ask({ do: 'call' }); }

  private shut(h: Hand): void { h.menu?.close(); h.menu = null; h.disc?.kill(); h.disc = null; h.pad = -1; h.chosen = null; }
  /** The menu of a stone: what to build there, or what to do with what stands there. */
  private openPad(h: Hand, pad: number, chosen: Device | null = null, quiet = false): void {
    const { ctx, game, w } = this, spot = h.menu?.spot ?? -1;
    this.shut(h);
    if (!quiet) hear(ctx, 'tap', { volume: 0.5 });
    const b = game.built[pad], p = this.view.pad(pad), list = game.map.devices, m = (h.menu = new Panel(ctx, 34, quiet ? 0 : 0.12));
    m.who = h.field.who; h.pad = pad; h.chosen = chosen;
    const what = chosen ?? list.find((d) => game.money >= price(d, 0)) ?? list[0];
    // As small as what is in it, beside the stone: on the outer side if there is room, so that the ditch stays free.
    const wide = b ? 392 : Math.max(364, list.length * 90 + 26), high = b ? 172 : 238, off = 54 + wide / 2, out = p.x < 0 ? -1 : 1;
    const x = Math.abs(p.x + out * off) + wide / 2 < W / 2 - 12 ? p.x + out * off : p.x - out * off, y = Math.max(-H / 2 + high / 2 + 12, Math.min(H / 2 - 104 - high / 2, p.y + 12)), top = y + high / 2;
    m.board(x, y, wide, high);
    if (b) {
      const [name, does] = w.devices[b.device], best = b.level + 1 >= LEVELS, cost = best ? 0 : price(b.device, b.level + 1), can = !best && game.money >= cost;
      m.text(x, top - 32, `${name}  ${b.level + 1}/${LEVELS}`, 25, PAL.gold);
      m.text(x, top - 70, does, 19, PAL.dim, 'center', wide - 36);
      const up = m.button(x - 76, top - 128, 214, 62, can ? 'main' : 'side', () => { if (best) return; if (game.money < cost) { this.poor(); return; } this.ask({ do: 'better', pad }); this.shut(h); }, best ? w.top : `${w.better} ${cost}`, 23);
      if (!can) for (const a of up.parts) a.alpha = 0.6;
      m.button(x + 112, top - 128, 142, 62, 'side', () => { this.ask({ do: 'sell', pad }); this.shut(h); }, `${w.sell} +${game.worth(b)}`, 19);
      h.disc = this.view.reach(pad, b.device, b.level);
    } else {
      const row = top - 76;
      list.forEach((d, i) => {
        const bx = x + (i - (list.length - 1) / 2) * 90, cost = price(d, 0), can = game.money >= cost;
        if (what === d) m.board(bx, row, 94, 118, 'mark', 1);
        const t = m.button(bx, row, 84, 108, 'tile', () => { if (what === d) this.build(h, pad, d); else this.openPad(h, pad, d); });
        const pic = m.keep(ctx.world.spawn({ x: bx, y: row + 17, sheet: { name: 'devices', anim: d === 'wheel' ? 'wheel0' : d === 'knocker' ? 'knocker1' : d }, size: { width: 80, height: 80 }, layer: m.base + 4 }));
        t.parts.push(pic, m.text(bx, row - 37, String(cost), 23, can ? PAL.ink : '#b0402a', 'center', undefined, { font: 'number', shadow: undefined }));
        if (!can) pic.alpha = 0.5;
        if (what === d) m.first = m.buttons.length - 1;
      });
      const [name, does] = w.devices[what], can = game.money >= price(what, 0), left = x - wide / 2 + 22;
      m.text(left, top - 152, name, 25, PAL.gold, 'left');
      m.text(left, top - 197, does, 19, PAL.dim, 'left', wide - 166);
      const go = m.button(x + wide / 2 - 72, top - 182, 112, 62, can ? 'main' : 'side', () => this.build(h, pad, what), w.build, 25);
      if (!can) for (const a of go.parts) a.alpha = 0.6;
      h.disc = this.view.reach(pad, what, 0);
    }
    if (spot >= 0) m.resume(spot);
  }
  private build(h: Hand, pad: number, device: Device): void {
    if (this.game.money < price(device, 0)) { this.poor(); return; }
    this.ask({ do: 'build', pad, device }); this.shut(h);
  }
  private poor(): void { hear(this.ctx, 'no', { volume: 0.5 }); this.say(this.w.poor, 2); this.money.scaleX = this.money.scaleY = 1.3; void this.money.tween({ scaleX: 1, scaleY: 1 }, 0.4, 'out'); }

  // ───────── The numbers ─────────

  private numbers(): Panel {
    const { ctx } = this, m = new Panel(ctx, 28, 0), left = -W / 2 + 16, top = H / 2 - 14;
    m.board(left + 128, top - 46, 256, 92, 'plaque');
    m.picture(left + 44, top - 27, 'ic-rice', 44);
    this.money = m.text(left + 136, top - 27, '0', 32, PAL.gold, 'center', undefined, { font: 'number' });
    this.rice = m.gauge(left + 128, top - 66, 224, PAL.bar, 1);
    // Below this mark the harvest is lost.
    m.plate(left + 28 + 200 * LOST, top - 66, 3, 20, PAL.bad, 1, 4);
    this.waveAt = m.board(left + 360, top - 30, 196, 50, 'plaque'); this.waveAt.visible = false;
    this.wave = m.text(left + 360, top - 29, ' ', 21, PAL.paper);
    m.button(W / 2 - 50, H / 2 - 48, 74, 66, 'side', () => this.pause(), 'II', 26);
    if (this.setup.mode !== 'online') {
      const b = m.button(W / 2 - 134, H / 2 - 48, 78, 66, 'side', () => { this.fast = !this.fast; hear(ctx, 'tap', { volume: 0.5 }); b.parts[1].setText(this.fast ? '×2' : '×1'); }, '×1', 26);
    }
    return m;
  }
  private refresh(): void {
    const { game, w, shown } = this;
    if (game.money !== shown.money) {
      if (shown.money >= 0 && game.money > shown.money) { this.money.scaleX = this.money.scaleY = 1.12; void this.money.tween({ scaleX: 1, scaleY: 1 }, 0.2, 'out'); }
      shown.money = game.money; this.money.setText(String(game.money));
      // What can be paid now is drawn anew in an open menu.
      for (const h of this.hands) if (h.menu && h.pad >= 0) this.stale = h;
    }
    const rice = Math.round(game.rice * 100);
    if (rice !== shown.rice) { shown.rice = rice; this.rice.value = game.rice; }
    const n = game.map.waves.length, wave = game.wave < 0 ? ' ' : game.wave + 1 >= n ? w.last : w.wave.replace('#', String(game.wave + 1)).replace('@', String(n));
    if (wave !== shown.wave) { shown.wave = wave; this.wave.kill(); this.wave = this.hud.text(-W / 2 + 376, H / 2 - 43, wave, 21, PAL.paper); this.waveAt.visible = wave !== ' '; }
    const call = game.result || game.rest <= 0 || game.wave + 1 >= n ? '' : game.wave < 0 ? w.begin : w.call.replace('#', String(Math.ceil(game.rest)));
    if (!call !== !shown.call) this.forecast(!!call);
    if (call === shown.call) return;
    if (this.call && call) this.call.parts[1].setText(call);
    else {
      if (this.call) { for (const a of this.call.parts) a.kill(); this.hud.buttons.splice(this.hud.buttons.indexOf(this.call), 1); this.call = null; }
      if (call) this.call = this.hud.button(0, H / 2 - 44, 260, 64, 'main', () => this.next(), call, 26);
      // Before the first wave the keys begin with the button that starts it, later with the first gate.
      for (const h of this.hands) { h.field.buttons[h.field.buttons.length - 1].on = !!call; h.field.first = game.wave < 0 ? h.field.buttons.length : 0; }
    }
    shown.call = call;
  }

  /** Under the button that calls the next wave: who will come. */
  private forecast(on: boolean): void {
    for (const a of this.coming.splice(0)) a.kill();
    if (!on) return;
    const { game, hud, ctx } = this, count = new Map<Bug, number>();
    for (const g of game.map.waves[game.wave + 1].groups) count.set(g.bug, (count.get(g.bug) ?? 0) + game.howMany(g));
    const list = [...count], wide = 104, y = H / 2 - 102;
    this.coming.push(hud.board(0, y, list.length * wide + 24, 48, 'plaque'));
    list.forEach(([bug, n], i) => {
      const x = (i - (list.length - 1) / 2) * wide, size = BUG_LOOK[bug][1] > 200 ? 78 : 60;
      this.coming.push(hud.keep(ctx.world.spawn({ x: x - 20, y, sheet: { name: 'bugs', anim: bug }, size: { width: size, height: size }, layer: 32 })));
      this.coming.push(hud.text(x + 20, y, '×' + n, 22, PAL.paper, 'center', undefined, { font: 'number' }));
    });
  }
  private coming: Actor[] = [];

  say(text: string, seconds: number): void {
    this.noteLeft = seconds;
    this.plate.visible = true;
    this.note = this.hud.swap(this.note, 0, -H / 2 + 41, text, 24, PAL.paper, 760);
  }
  /** Says something once in a game. */
  private once(key: string, text: string, seconds = 6): boolean { if (this.noted.has(key)) return false; this.noted.add(key); this.say(text, seconds); return true; }

  // ───────── Help that leaves when it is not needed ─────────

  /** The first hill is learned in three steps: one gate, then the gates of the fields, then the stones. */
  private lesson(): void {
    const { game, view } = this, first = this.setup.level === 0 && this.setup.mode === 'one';
    const now = !first ? 3 : game.wave < 0 ? 1 : game.wave === 0 && game.rest < 0 ? 1 : game.wave === 0 || (game.wave === 1 && game.rest < 0) ? 2 : 3;
    if (now === this.learned) return;
    this.learned = now;
    const gated = game.runs.filter((r) => r.gate);
    for (const h of this.hands) h.field.buttons.slice(0, -1).forEach((b, i) => { b.on = i < gated.length ? now > 1 || gated[i].to.def.kind === 'mouth' : now > 2; });
    for (const r of gated) view.offer(r, now > 1 || r.to.def.kind === 'mouth');
    if (first && now === 2) this.say(this.w.hints.sides, 9);
  }
  private learned = 0;

  private teach(): void {
    const { game, setup, w, ctx, view } = this, { hints } = w;
    let at = '', spot = { x: 0, y: 0 };
    if (setup.level === 0 && setup.mode === 'one') {
      const learnt = this.learned > 2;
      const main = game.runs.find((r) => r.to.def.kind === 'mouth')!, near = game.bugs.some((b) => b.run === main && b.at < main.length - 1.2);
      if (game.wave === 0 && near && !main.open && !game.washed) { at = 'gate'; spot = view.board(main); if (this.noteLeft <= 0.2) this.say(pick(ctx, hints.gate), 0.5); }
      else if (game.wave === 0 && main.open) this.once('wash', hints.wash, 7);
      else if (learnt && game.wave >= 0 && !game.built.some(Boolean) && game.money >= DEVICES.wheel.cost && !this.hands[0].menu) { at = 'pad'; spot = view.pad(0); if (this.noteLeft <= 0.2) this.say(pick(ctx, hints.pad), 0.5); }
    }
    if (setup.level === 1 && game.wave === 0) this.once('pond', hints.pond, 9);
    if (game.wave >= 0 && game.fields.some((f) => f.rice > 0 && f.water < f.cap * 0.03)) this.once('dry', hints.dry, 5);
    // Every kind of insect is introduced once, when it first comes.
    if (this.noteLeft <= 0) for (const b of game.bugs) { const [name, how] = w.bugs[b.bug]; if (this.once('bug' + b.bug, name + (langOf(ctx) === 'en' ? ': ' : '：') + how, 6)) break; }
    if (at !== this.pointAt) {
      this.pointAt = at; this.pointer?.kill(); this.pointer = null;
      if (at) this.pointer = ctx.world.spawn({ x: spot.x + 34, y: spot.y - 40, image: 'hand', size: { width: 92, height: 92 }, layer: 27 });
    }
    // A hand that presses slowly on the place; it does not blink.
    if (this.pointer) { const t = 6 + 6 * Math.sin(this.time * 2.6); this.pointer.x = spot.x + 34 + t; this.pointer.y = spot.y - 40 - t; }
  }

  // ───────── Every frame ─────────

  update(dt: number): void {
    const { ctx, game, link } = this, { input } = ctx;
    this.time += dt;
    if (this.stale && !input.pointer.down) { const h = this.stale; this.stale = null; if (h.menu) this.openPad(h, h.pad, h.chosen, true); }
    for (const h of this.hands) { h.field.update(dt); h.menu?.update(dt); }
    this.hud.update(dt); this.over?.update(dt);
    if (input.pressed('pause')) { if (this.hands.some((h) => h.menu)) this.hands.forEach((h) => this.shut(h)); else this.pause(); }
    this.lesson();
    this.touch();
    if (link) link.advance(dt, () => this.step());
    else if (!this.paused && !game.result) { this.credit += Math.min(dt, 0.1) * (this.fast ? 2 : 1); while (this.credit >= STEP && !game.result) { this.credit -= STEP; this.step(); } }
    this.view.update(this.paused && !link ? 0 : dt, link ? link.part : Math.min(1, this.credit / STEP));
    this.refresh();
    if (!game.result) this.teach(); else { this.pointer?.kill(); this.pointer = null; }
    if (this.noteLeft > 0 && (this.noteLeft -= dt) <= 0) { this.plate.visible = false; if (this.note) this.note.visible = false; }
    for (const k in this.quiet) this.quiet[k] -= dt;
    if (this.closing > 0 && (this.closing -= dt) <= 0) void this.result();
  }

  private press(x: number, y: number): void {
    const { hands } = this;
    if (this.over) { this.over.press(x, y); return; }
    for (const h of hands) if (h.menu?.press(x, y)) return;
    if (this.hud.press(x, y)) return;
    // The nearest thing under the finger, for they may stand close together.
    const h = hands.find((o) => !o.menu) ?? hands[0], list = h.field.buttons.slice(0, -1);
    let best: (typeof list)[number] | null = null, far = 1e9;
    for (const b of list) { if (!b.on) continue; const dx = Math.abs(x - b.x), dy = Math.abs(y - b.y); if (dx < b.w / 2 + 8 && dy < b.h / 2 + 8 && dx + dy < far) { far = dx + dy; best = b; } }
    // A gate may be moved while a menu is open; a finger on the grass closes the menus.
    if (best) best.fn(); else hands.forEach((o) => this.shut(o));
  }
  private touch(): void {
    const { ctx: { input } } = this, fingers = input.pointers.filter((f) => f.pressed);
    if (fingers.length) for (const f of fingers) this.press(f.x, f.y);
    else if (input.pointer.pressed) this.press(input.pointer.x, input.pointer.y);
    else if (this.over) this.over.keys();
    else for (const h of this.hands) (h.menu ?? h.field).keys();
    if (!this.over && input.pressed('call')) this.next();
  }

  private step(): void { this.game.step(); for (const n of this.game.take()) this.news(n); }
  /** Plays a sound, but not again within `gap` seconds. */
  private sound(name: string, gap: number, volume: number): void { if ((this.quiet[name] ?? 0) > 0) return; this.quiet[name] = gap; hear(this.ctx, name, { volume }); }
  private news(n: News): void {
    const { ctx, w, setup, game } = this;
    this.view.show(n);
    switch (n.what) {
      case 'gate': this.sound(game.runs[n.n!].open ? 'gateup' : 'gatedown', 0.05, 0.6); break;
      case 'jam': this.sound('jam', 0.3, 0.6); this.once('jam', w.hints.jam, 5); break;
      case 'splash': this.sound('splash', 0.12, 0.35); break;
      case 'shot': this.sound('shot', 0.1, 0.5); break;
      case 'knock': this.sound('knock', 0.1, 0.6); break;
      case 'bite': this.sound('quack', 1.2, 0.3); break;
      case 'washed': this.sound('washed', 0.1, 0.45); break;
      case 'beaten': case 'catch': this.sound('beaten', 0.1, 0.4); break;
      case 'eat': this.sound('eat', 0.4, 0.4); break;
      case 'build': case 'better': case 'sell': this.sound(n.what, 0.05, 0.6); break;
      case 'wither': this.sound('wither', 0.5, 0.6); break;
      case 'wave': this.hands.forEach((h) => this.shut(h)); hear(ctx, 'wave', { volume: 0.6 }); ctx.audio.music('busy', { volume: 0.45 }); break;
      case 'clear': if (game.wave + 1 < game.map.waves.length && (this.quiet.clear ?? 0) <= 0) { this.sound('clear', 1, 0.6); ctx.audio.music('calm', { volume: 0.45 }); this.say(w.calm, 3); } break;
      case 'won': case 'lost':
        hear(ctx, n.what, { volume: 0.7 }); ctx.audio.music(n.what === 'won' ? 'calm' : null, { volume: 0.4 });
        this.hands.forEach((h) => this.shut(h)); this.over?.close(); this.over = null; this.closing = 1.6;
        if (n.what === 'won') this.fire.burst('win', 0, -200, { scale: 1.2 });
    }
  }
  private gone = false;
  private line(what: 'gone' | 'down' | 'back' | 'lost'): void {
    const { w } = this;
    this.say(what === 'gone' ? w.left : what === 'down' ? w.broken : what === 'back' ? w.again : w.troubles.offline, what === 'down' ? 30 : 4);
    if (what === 'lost') { this.gone = true; this.ctx.goto('online'); }
  }

  // ───────── Menus over the hill ─────────

  private shade(): Panel { const m = new Panel(this.ctx, 50, 0.15); m.plate(0, 0, W * 2.4, H * 1.6, '#0d1f2888', 0, -1); return m; }
  private go(scene: string, data: unknown): () => void { return () => { hear(this.ctx, 'tap'); this.ctx.goto(scene, data); }; }
  /** Begins hill `level` in the same way as this one. */
  private start(level: number): () => void { return () => { hear(this.ctx, 'tap'); void openHill(this.ctx, { mode: this.setup.mode, level }); }; }
  private pause(): void {
    const { ctx, w, link, setup } = this;
    if (this.over || this.game.result) return;
    hear(ctx, 'tap', { volume: 0.5 });
    this.hands.forEach((h) => this.shut(h));
    this.paused = true; ctx.platform.mayLeave(true);
    const m = (this.over = this.shade());
    m.board(0, 0, 460, link ? 340 : 400);
    m.title(0, link ? 112 : 142, w.pause, 40);
    if (link) m.text(0, 62, w.goesOn, 20, PAL.dim);
    m.button(0, link ? 0 : 52, 340, 74, 'main', () => { hear(ctx, 'tap'); m.close(); this.over = null; this.paused = false; ctx.platform.mayLeave(false); }, w.resume, 28);
    if (link) { m.button(0, -90, 340, 74, 'side', () => { link.room.leave(); this.go('title', 'home')(); }, w.leave, 26); return; }
    m.button(0, -38, 340, 74, 'side', this.start(setup.level), w.retry, 26);
    m.button(0, -128, 340, 74, 'side', this.go('hills', setup), w.home, 26);
  }
  private async result(): Promise<void> {
    const { ctx, w, game, setup } = this, { content } = ctx, won = game.result === 'won', { stars } = game;
    // Two together open the next hill as well, but stars are for who does it alone. A friend may play a hill here that is
    // not open to them: then there is nothing to hand in.
    if (content.open('hills', setup.level)) await content.result('hills', setup.level, { won, score: won && setup.mode === 'one' ? stars * WORTH : 0 });
    // Meanwhile the line may have gone, and with it this scene; or a menu was opened.
    if (this.gone) return;
    this.hands.forEach((h) => this.shut(h));
    const m = (this.over = this.shade()), kept = Math.round(game.rice * 100);
    this.plate.visible = false; if (this.note) this.note.visible = false;
    ctx.platform.event('level_end', { level: setup.level + 1, won, stars });
    m.board(0, 0, 620, 500);
    m.title(0, 184, won ? w.won : w.lost, won ? 56 : 46);
    if (won) for (let i = 0; i < 3; i++) {
      const a = m.star((i - 1) * 104, 92 + (i === 1 ? 10 : 0), i === 1 ? 44 : 38, i < stars);
      a.scaleX = a.scaleY = 0.2;
      ctx.time.after(0.25 + i * 0.28, () => { if (!m.open) return; void a.tween({ scaleX: 1, scaleY: 1 }, 0.35, 'back'); if (i < stars) hear(ctx, 'star', { volume: 0.6, rate: 1 + i * 0.12 }); });
    } else m.text(0, 96, w.lostWhy, 24, PAL.dim, 'center', 520);
    m.text(-170, 16, w.kept, 22, PAL.dim); m.gauge(60, 16, 240, PAL.bar, game.rice); m.text(230, 17, kept + '%', 24, PAL.gold, 'center', undefined, { font: 'number' });
    m.text(0, -28, w.washed.replace('#', String(game.washed)).replace('@', String(game.beaten)), 21, PAL.paper);
    if (this.link) { m.button(0, -140, 380, 84, 'main', this.go('online', setup), w.toRoom, 30); return; }
    const last = setup.level + 1 >= content.count('hills'), more = won && !last && content.open('hills', setup.level + 1);
    if (won && last) m.text(0, -66, w.end, 24, PAL.gold);
    m.button(more ? 146 : 0, -114, more ? 270 : 300, 78, 'main', this.start(setup.level + (more ? 1 : 0)), more ? w.next : w.retry, 27);
    if (more) m.button(-146, -114, 270, 78, 'side', this.start(setup.level), w.retry, 27);
    m.button(0, -200, 300, 60, 'side', () => { hear(ctx, 'tap'); void ctx.platform.ads.break().then(() => ctx.goto('hills', setup)); }, w.home, 22);
  }
}
