// A round in one galley: whose hands do what, by keys, gamepad, fingers, a helper or the network. rules.ts knows what
// a press does, kitchen.ts shows it, link.ts carries it, hud.ts tells the rest.
import type { Actor, Ctx, Loop } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import type { Room } from '../../../engine/api/net';
import { Helper, Rooms, type Other } from './helper';
import { Hud, Thumb, type Wish } from './hud';
import { Cook, Kitchen } from './kitchen';
import { Link, pack, type Body } from './link';
import { Panel, dress } from './panel';
import { CRATES, DT, Galley, lean, type Event, type Level, type Pose, type World, type Lean } from './rules';
import { CREW, H, PAL, W } from './skin';
import { hear, MUSIC } from './sounds';
import { TEXT, langOf, type Words } from './text';

/** `looks`: who cooks at each seat; `kinds`: a player here, the computer, or somebody far away. */
export interface Setup { mode: 'solo' | 'local' | 'online'; level: number; kitchen: Level; looks: number[]; kinds: ('me' | 'cpu' | 'far')[] }
/** The stars shown in the list, and the kitchen to go on with. How far the player got and the best points are kept by the platform. */
export interface Saved { stars: number[]; last: number }
export const loadSaved = (ctx: Ctx): Saved => ctx.save.get<Saved>('galley', { stars: [], last: 0 });

let coming = false;
/** Fetches the kitchen from the platform and begins the round. */
export async function cook(ctx: Ctx, setup: Omit<Setup, 'kitchen'>): Promise<void> {
  if (coming) return;
  coming = true;
  try { const kitchen = await ctx.content.get<Level>('levels', setup.level); ctx.goto('play', { ...setup, kitchen } satisfies Setup); } finally { coming = false; }
}

/** One pair of feet and hands. */
class Mate {
  x: number; z: number; dx = 0; dz = -1;
  moving = false;
  helper: Helper | null = null;
  /** Tells this player the next step while the first dish is taught. */
  coach: Helper | null = null;
  tip = '';
  /** Until when the arms are up. */
  glad = 0;
  /** Where a far cook was last seen, and going. */
  to: Body | null = null;
  constructor(readonly seat: number, public kind: 'me' | 'cpu' | 'far', g: Galley) { const s = g.at(g.starts[seat]); this.x = s.x; this.z = s.z; }
}

/** After so many seconds without a player the helper waits. */
const REST = 12;
const copy = (w: World): World => JSON.parse(JSON.stringify(w)) as World;

export class Play {
  readonly g: Galley;
  w: World;
  readonly mates: Mate[];
  private kitchen: Kitchen;
  private hud: Hud;
  private fire: Fx;
  private words: Words;
  private link: Link | null = null;
  private menu: Panel | null = null;
  private thumbs: (Thumb | null)[] = [];
  private rooms: Rooms;
  private spare = 0;
  private seen = 0;
  /** What this page has already shown of its own presses, so that the leader's word does not say it twice. */
  private own: { what: string; at: number; until: number }[] = [];
  private time = 0;
  private wait = 0;
  private count: Actor | null = null;
  private shownCount = -1;
  private note: { p: Panel; left: number; then: [string, number] | null } | null = null;
  /** Seconds since a player here did anything. */
  private quiet = 0;
  /** The kinds of counter that have been named. */
  private met = '';
  private nameWait = 0;
  over = false;
  private ended = 0;

  constructor(private ctx: Ctx, readonly setup: Setup, private room: Room | null = null) {
    const level = setup.kitchen, many = setup.kinds.length;
    this.words = TEXT[langOf(ctx)];
    this.fire = dress(ctx, 34);
    this.g = new Galley(level, many);
    this.rooms = new Rooms(this.g);
    this.w = this.g.fresh(room ? room.round!.seed : Math.floor(ctx.random.next() * 1e9));
    this.mates = setup.kinds.map((k, i) => new Mate(i, k, this.g));
    this.kitchen = new Kitchen(ctx, this.g);
    this.hud = new Hud(ctx, this.g, this.kitchen, this.words, () => this.pause());
    const humans = this.mates.filter((m) => m.kind === 'me');
    this.mates.forEach((m, i) => {
      this.kitchen.cooks[i] = new Cook(this.kitchen.stage, this.kitchen.ship, setup.looks[i]);
      if (m.kind === 'cpu') this.hire(m); else if (m.kind === 'me' && level.lesson) m.coach = new Helper(this.g, this.rooms, i, 1);
      if (many > 1) this.tag(m);
    });
    // Fingers: one player has the whole glass, two a half each, more a quarter each.
    const n = humans.length;
    humans.forEach((m, i) => {
      const left = n === 1 || i % 2 === 0, right = n === 1 || i % 2 === 1, up = n < 3 || i < 2, low = n < 3 || i > 1;
      this.thumbs[m.seat] = new Thumb(ctx, { x0: left ? -W : 0, x1: right ? W : 0, y0: low ? -H : 0, y1: up ? H / 2 - 70 : 0 }, n === 1, CREW[setup.looks[m.seat]], this.words.grab);
    });
    this.wait = 3;
    if (setup.level > 2) this.met = ctx.save.get<string>('met', '');
    if (room) this.online(room);
    if (!level.lesson) this.say(this.words.tips[setup.level], 7);
    this.kitchen.update(this.w, lean(level, 0), [], 0.016);
    if (MUSIC.cook) ctx.audio.music('cook', { volume: 0.35 });
    ctx.platform.event('level_start', { level: setup.level + 1, mode: setup.mode });
  }
  private get judge(): boolean { return !this.link || this.link.lead; }
  private hire(m: Mate): void { m.kind = 'cpu'; m.helper = new Helper(this.g, this.rooms, m.seat, this.setup.mode === 'solo' ? 0.8 : 0.9, { x: m.x, z: m.z }); m.helper.humble = this.setup.mode === 'solo' && this.g.level.lesson === 'calm'; }
  private tag(m: Mate): void {
    const w = this.words, many = this.setup.mode === 'local';
    this.hud.name(m.seat, this.setup.looks[m.seat], m.kind === 'cpu' ? w.helper : many ? w.cook.replace('n', String(m.seat + 1)) : m.kind === 'me' ? w.you : w.cook.replace('n', String(m.seat + 1)));
  }

  // ───────── The network ─────────
  private online(room: Room): void {
    const link = (this.link = new Link(room));
    link.onBody = (seat, b) => { const m = this.mates[seat]; if (!m || m.kind === 'me') return; if (!m.to) { m.x = b[0]; m.z = b[1]; } m.to = b; };
    link.onWorld = () => {
      this.w = copy(link.truth!);
      for (const p of link.open()) this.g.act(this.w, link.me, p.cell);
    };
    link.onGone = (seat) => { const m = this.mates[seat]; if (!m || m.kind !== 'far') return; this.hire(m); this.tag(m); this.say(this.words.left.replace('n', this.words.cook.replace('n', String(seat + 1))), 3); };
    room.onFinish(() => { if (!this.over) this.ctx.goto('online'); });
  }

  // ───────── A frame ─────────
  update(dt: number): void {
    const { ctx, g } = this;
    this.time += dt;
    this.menu?.update(dt);
    if (this.note && (this.note.left -= dt) <= 0) { const { then } = this.note; this.note.p.close(); this.note = null; if (then) this.say(...then); }
    if (this.menu) { if (ctx.input.pointer.pressed) this.menu.press(ctx.input.pointer.x, ctx.input.pointer.y); else this.menu.keys(); if (!this.link) { this.draw(0.0001); return; } } else {
      if (ctx.input.pressed('pause')) { this.pause(); return; }
      if (ctx.input.pointer.pressed && this.hud.top.press(ctx.input.pointer.x, ctx.input.pointer.y)) return;
    }
    if (this.link?.cut === 'lost' && !this.over) { void this.finish(true); return; }
    this.begin(dt);
    const going = this.wait <= 0 && !this.over;
    if (going) this.hands(dt);
    this.spare = Math.min(0.25, this.spare + (going ? dt : 0));
    while (this.spare >= DT) { this.spare -= DT; if (this.judge && this.w.left > 0) this.step(); }
    this.far(dt);
    if (this.link) {
      const me = this.mates[this.link.me], front = g.aim(me.x, me.z, me.dx, me.dz);
      const took = this.link.update(dt, () => pack(me.x, me.z, me.dx, me.dz, front, !me.moving, me.moving), this.w, () => Object.fromEntries(this.mates.filter((m) => m.helper).map((m) => { const p = m.helper!.pose; return [m.seat, pack(p.x, p.z, m.dx, m.dz, p.at, p.busy, m.moving)]; })));
      if (took) {
        // This page goes on from what the others last agreed on.
        if (this.link.truth) this.w = copy(this.link.truth);
        this.mates.forEach((m) => { if (m.kind === 'cpu') this.hire(m); });
      }
    }
    if (going) { this.teach(dt); this.names(dt); }
    this.news();
    this.draw(dt);
    if (this.w.left <= 0 && !this.over && this.wait <= 0 && (this.ended += dt) > 0.6) void this.finish(false);
  }
  /** Three, two, one. */
  private begin(dt: number): void {
    if (this.wait <= 0 && !this.count) return;
    this.wait = this.link ? this.link.wait : this.wait - dt;
    const n = Math.ceil(this.wait);
    if (n === this.shownCount) return;
    this.shownCount = n; this.count?.kill(); this.count = null;
    if (n <= 0) hear(this.ctx, 'start', { volume: 0.6 });
    if (n <= 0 || n > 3) return;
    const a = (this.count = this.ctx.world.spawn({ x: 0, y: -10, text: { text: String(n), size: 130, font: 'number', color: PAL.paper, outline: { color: PAL.ink, width: 10 } }, layer: 45 }));
    a.scaleX = a.scaleY = 1.25; void a.tween({ scaleX: 1, scaleY: 1 }, 0.4, 'out');
    hear(this.ctx, 'count', { volume: 0.6 });
  }
  private wish(m: Mate, dt: number): Wish {
    const { input } = this.ctx, mine = this.mates.filter((q) => q.kind === 'me'), k = mine.indexOf(m), out: Wish = this.thumbs[m.seat]?.read(this.ctx, dt) ?? { x: 0, y: 0, act: false };
    for (const [i, s, b] of [[0, 'move', 'act'], [1, 'move2', 'act2'], [2, 'move3', 'act3'], [3, 'move4', 'act4']] as const) if (mine.length === 1 || k === i) { const v = input.stick(s); out.x += v.x; out.y += v.y; out.act ||= input.pressed(b); }
    return out;
  }
  /** The players at this page. */
  private hands(dt: number): void {
    const { g, w } = this, was = this.quiet;
    this.quiet += dt;
    for (const m of this.mates) {
      if (m.kind !== 'me') continue;
      const v = this.menu ? { x: 0, y: 0, act: false } : this.wish(m, dt), n = Math.hypot(v.x, v.y);
      m.moving = n > 0.15;
      if (m.moving || v.act || this.works(m, g.aim(m.x, m.z, m.dx, m.dz))) this.quiet = 0;
      if (m.moving) { m.dx = v.x / n; m.dz = -v.y / n; g.walk(w, m, v.x, v.y, dt); }
      // Two bodies do not stand in one place; one's own gives way.
      for (const o of this.mates) { const ex = m.x - o.x, ez = m.z - o.z, d = Math.hypot(ex, ez); if (o !== m && d < 0.55 && d > 0.01) g.walk(w, m, ex / d, -ez / d, dt, 1.5 * (1 - d / 0.55) + 0.3); }
      if (v.act) this.press(m, g.aim(m.x, m.z, m.dx, m.dz));
    }
    if (this.setup.mode !== 'solo' || g.lesson(w)) return;
    // The helper helps; alone the helper does not cook.
    if (was < REST && this.quiet >= REST) this.say(this.words.rest, 5);
    for (const m of this.mates) if (m.helper) m.helper.rest = this.quiet >= REST;
    if (this.ctx.input.device === 'keys' && this.ctx.input.pointer.pressed) this.say(this.words.keys.solo, 5);
  }
  private press(m: Mate, cell: number): void {
    const { g, w, link } = this, before = w.n;
    if (cell < 0 || !g.can(w, m.seat, cell)) { if (cell >= 0) hear(this.ctx, 'no', { volume: 0.5 }); return; }
    if (link) { const n = link.press(cell); if (link.lead) w.ack[m.seat] = n; }
    g.act(w, m.seat, cell);
    if (!this.judge) for (const e of w.events) if (e.n > before) { this.happen(e); this.own.push({ what: e.what, at: e.at, until: this.time + 2 }); }
  }
  private poses(): (Pose | null)[] {
    return this.mates.map((m) => (m.helper ? m.helper.pose : m.kind === 'far' ? (m.to ? { x: m.to[0], z: m.to[1], at: m.to[4], busy: m.to[5] === 1 } : null) : { x: m.x, z: m.z, at: this.g.aim(m.x, m.z, m.dx, m.dz), busy: !m.moving }));
  }
  /** The leader's step of the world, helpers included. */
  private step(): void {
    const { g, w } = this, poses = this.poses();
    this.link?.settle(g, w);
    g.step(w, poses);
    // The very first dish is the player's own.
    if (g.level.lesson === 'calm' && g.lesson(w) && this.mates.some((m) => m.coach)) return;
    this.mates.forEach((m) => {
      const h = m.helper; if (!h) return;
      h.update(DT, w, this.mates.flatMap((o) => (o !== m && poses[o.seat] ? [{ pose: poses[o.seat]!, goal: o.helper?.goal ?? null, person: o.helper ? 0 : o.seat + 1 }] : [])), (c) => g.act(w, m.seat, c));
    });
  }
  /** Those who are moved by others glide to where they are. */
  private far(dt: number): void {
    for (const m of this.mates) {
      if (m.kind === 'me') continue;
      const h = this.judge ? m.helper : null, b = m.to;
      if (h) { const k = 1 - Math.exp(-dt * 18); m.x += (h.x - m.x) * k; m.z += (h.z - m.z) * k; m.dx = h.dx; m.dz = h.dz; m.moving = h.moving; }
      else if (b) { const k = 1 - Math.exp(-dt * 12), ahead = b[6] ? 0.09 * Galley.SPEED : 0; m.x += (b[0] + b[2] * ahead - m.x) * k; m.z += (b[1] + b[3] * ahead - m.z) * k; m.dx = b[2]; m.dz = b[3]; m.moving = b[6] === 1; }
    }
  }

  /** The arrow over the next step and a word for it, as long as the first dish is not served. */
  private lessonWait = 0;
  private teach(dt: number): void {
    const { g, w } = this, coached = this.mates.filter((m) => m.coach);
    if (!coached.length) return;
    if (!g.lesson(w)) { for (const m of coached) { m.coach = null; this.kitchen.point(this.setup.looks[m.seat], -1); } this.hud.light(''); if (g.level.lesson === 'sea') this.say(this.words.tips[this.setup.level], 8); else if (this.setup.mode === 'solo') this.say(this.words.yours, 6, [this.words.sea, 7]); else this.say(this.words.sea, 8); return; }
    if ((this.lessonWait -= dt) > 0) return;
    this.lessonWait = 0.2;
    const poses = this.poses();
    let line = '';
    for (const m of coached) {
      const others: Other[] = this.mates.flatMap((o) => (o !== m && poses[o.seat] ? [{ pose: poses[o.seat]!, goal: o.coach?.goal ?? o.helper?.goal ?? null }] : []));
      const a = m.coach!.advice(w, m, others), it = w.hands[m.seat], sign = a ? g.sign(a.cell) : '', step = this.words.steps, what = !a || it ? '' : sign === 'R' ? 'plate' : CRATES[sign] ?? w.spots[a.cell]?.i.c.split('.')[0] ?? '';
      const tip = !a ? (w.orders.length && g.level.lesson === 'sea' ? step.wait : '') : a.work ? step.cut : a.aside ? step.aside : it ? (sign === 'H' ? step.serve : sign === 'B' ? step.board : w.spots[a.cell] ? step.onto : sign === '=' && g.level.lesson === 'sea' ? step.send : step.put) : w.ids < 2 ? step.first : sign === 'R' ? step.plate : CRATES[sign] ? step.take : step.pick;
      m.tip = this.how(tip).replace('{it}', this.words.things[what] ?? '');
      if (m === coached[0]) this.hud.light(w.hands[m.seat]?.c.split('.')[0] ?? what);
      this.kitchen.point(this.setup.looks[m.seat], a ? a.cell : -1);
      line ||= m.tip;
    }
    if (line && line !== this.told) { this.told = line; this.say(line, 99); }
  }
  private told = '';
  /** Puts in which key or finger does it. */
  private how(text: string): string {
    const { walk, act } = this.words.how, by = this.setup.mode === 'local' ? 'many' : this.ctx.input.device, t = text.replace('{walk}', walk[by]).replace('{act}', act[by]);
    return t.charAt(0).toUpperCase() + t.slice(1);
  }
  /** The first time somebody stands before a kind of counter, a word says what it is. */
  private names(dt: number): void {
    if ((this.nameWait -= dt) > 0) return;
    for (const m of this.mates) {
      if (m.kind !== 'me') continue;
      const c = this.g.aim(m.x, m.z, m.dx, m.dz), sign = c < 0 ? '' : this.g.sign(c), word = this.words.places[sign];
      if (!word || this.met.includes(sign)) continue;
      this.met += sign; this.nameWait = 1.4;
      this.ctx.save.set('met', [...new Set(this.ctx.save.get<string>('met', '') + this.met)].join(''));
      const p = this.kitchen.screen(c); this.pop(Math.max(-W / 2 + 110, Math.min(W / 2 - 110, p.x)), p.y - 8, word, PAL.paper, 22, 2);
      return;
    }
  }

  // ───────── What one sees and hears ─────────
  private news(): void {
    for (const e of this.w.events) {
      if (e.n <= this.seen) continue;
      const i = this.own.findIndex((o) => o.what === e.what && o.at === e.at);
      if (i >= 0) this.own.splice(i, 1); else if (!this.link || this.judge || this.seen) this.happen(e);
    }
    const last = this.w.events[this.w.events.length - 1];
    // Before the leader has answered, the own presses are numbered provisionally.
    if (last) this.seen = this.judge ? last.n : Math.max(this.seen, this.link!.truth?.n ?? 0);
    this.own = this.own.filter((o) => o.until > this.time);
  }
  private happen(e: Event): void {
    const { ctx, words: w, kitchen, g } = this, p = e.at >= 0 ? kitchen.screen(e.at) : { x: 0, y: 0 };
    hear(ctx, e.what, { volume: 0.7 });
    if (e.what === 'serve') { for (const m of this.mates) if (g.aim(m.x, m.z, m.dx, m.dz) === e.at) m.glad = this.time + 0.9; this.pop(p.x, p.y, '+' + e.x, PAL.gold, 34); this.fire.burst('pickup', p.x, p.y, { scale: 1.1 }); if (this.w.combo > 1) this.say(w.combo.replace('n', String(this.w.combo)), 1.6); }
    else if (e.what === 'done') this.fire.burst('dust', p.x, p.y, { scale: 0.7, color: '#ffffff' });
    else if (e.what === 'cut' || e.what === 'clean') this.fire.burst('pickup', p.x, p.y, { scale: 0.6 });
    else if (e.what === 'chop' || e.what === 'scrub') this.fire.burst(e.what === 'scrub' ? 'splash' : 'dust', p.x, p.y - 8, { scale: 0.35 });
    else if (e.what === 'burnt') { this.fire.burst('smoke', p.x, p.y, { scale: 0.8 }); this.pop(p.x, p.y, w.burnt, '#ffb08a', 24); }
    else if (e.what === 'fall') { this.fire.burst('splash', p.x, p.y - 30, { scale: 0.8 }); this.pop(p.x, p.y, w.fell, '#ffb08a', 24); }
    else if (e.what === 'catch') this.pop(p.x, p.y + 20, w.caught, '#8ff0a0', 26);
    else if (e.what === 'missed') { this.pop(Math.max(-W / 2 + 120, this.hud.lost(this.w)), H / 2 - 150, w.gone + '  -10', '#ffb08a', 22, 1.4); }
  }
  private pop(x: number, y: number, text: string, color: string, size: number, stay = 0): void {
    const a = this.ctx.world.spawn({ x, y: y + 14, text: { text, size, color, font: 'text', bold: true, outline: { color: PAL.ink, width: 5 } }, layer: 44 });
    void a.tween({ y: y + 58 }, 0.9, 'out').then(() => { if (a.alive && stay) return a.tween({ alpha: 1 }, stay); }).then(() => { if (a.alive) return a.tween({ alpha: 0 }, 0.25); }).then(() => { if (a.alive) a.kill(); });
  }
  /** One line at the lower edge, and one that may follow it. */
  private say(text: string, seconds: number, then: [string, number] | null = null): void {
    this.note?.p.close();
    const p = new Panel(this.ctx, 40, 0), a = p.text(0, -H / 2 + 26, text, 21, PAL.paper), k = Math.min(1, 880 / a.width);
    a.scaleX = a.scaleY = k; p.board(0, -H / 2 + 26, a.width * k + 60, 42, 'strip');
    this.note = { p, left: seconds, then };
  }
  private draw(dt: number): void {
    const { g, w, kitchen, hud } = this, now = lean(g.level, w.sea);
    const front = this.mates.map((m) => { if (m.kind !== 'me') return -1; const c = g.aim(m.x, m.z, m.dx, m.dz); return c >= 0 && (g.can(w, m.seat, c) || this.works(m, c)) ? c : -1; }), marks = [-1, -1, -1, -1];
    this.mates.forEach((m, i) => {
      const p = kitchen.place(m.x, m.z), at = m.kind === 'far' && m.to ? m.to[4] : g.aim(m.x, m.z, m.dx, m.dz);
      kitchen.turns[i] = Math.atan2(m.dx, -m.dz);
      marks[this.setup.looks[i]] = front[i];
      kitchen.cooks[i]!.update(p.x, p.z, m.dx, -m.dz, m.moving, w.hands[i] ? 'carry' : m.glad > this.time ? 'glad' : !m.moving && this.works(m, at) ? (g.sign(at) === 'S' ? 'scrub' : 'chop') : '', dt);
      const t = hud.tags[i]; if (t) { const s = kitchen.over(m.x, m.z, 1.75); t.x = s.x; t.y = s.y; t.visible = this.time < 7; }
    });
    kitchen.update(w, now, marks, dt);
    this.sounds(now);
    hud.update(w, now, dt);
    hud.work(w);
  }
  private leaning = false;
  private hurry = false;
  private hum: Record<string, Loop> = {};
  /** The groan of the hull when she begins to lean, what boils and fries, and faster music near the end. */
  private sounds(now: Lean): void {
    const { ctx, w, g } = this, off = !!this.menu || this.wait > 0, much = Math.abs(now.x) + Math.abs(now.z);
    if (much > 0.02 !== this.leaning) { this.leaning = !this.leaning; if (this.leaning && !off) hear(ctx, 'lean', { volume: 0.55 }); }
    for (const [name, sign] of [['pot', 'O'], ['pan', 'A']]) {
      let n = 0;
      if (!off) for (const c in w.spots) if (g.sign(+c) === sign) n++;
      if (n && !this.hum[name]) this.hum[name] = ctx.audio.loop(name, { volume: 0 });
      const l = this.hum[name];
      if (l) l.volume += (Math.min(1, n * 0.45) - l.volume) * 0.1;
    }
    if (!this.hurry && !this.over && w.left > 0 && w.left < 40) { this.hurry = true; ctx.audio.music('late', { volume: 0.35 }); }
  }
  /** Is there something here to be cut or washed by a free hand? */
  private works(m: Mate, c: number): boolean {
    const s = this.w.spots[c], sign = this.g.sign(c);
    return !!s && !this.w.hands[m.seat] && ((sign === 'B' && !!this.g.turns('B', s.i.c)) || (sign === 'S' && s.i.c === 'dirty'));
  }

  // ───────── Pause and the end ─────────
  private tap(): void { hear(this.ctx, 'tap', { volume: 0.7 }); }
  private pause(): void {
    if (this.menu || this.over) return;
    this.tap();
    const { ctx, words: w } = this, m = (this.menu = new Panel(ctx, 60)), device = ctx.input.device, local = this.setup.mode === 'local';
    m.plate(0, 0, W * 2, H * 2, '#0c1c2a90', 0, -1);
    m.board(0, 0, 560, 420);
    ctx.platform.mayLeave(true);
    m.title(0, 150, w.pause, 40);
    m.text(0, 82, device === 'touch' ? (local ? w.keys.many : w.keys.touch) : device === 'pad' ? w.keys.pad : local ? w.keys.keys : w.keys.solo, 20, PAL.dim, 'center', 470);
    const close = (): void => { this.tap(); m.close(); this.menu = null; ctx.platform.mayLeave(false); };
    m.button(0, 10, 330, 70, 'main', close, w.resume, 28);
    if (!this.link) m.button(0, -70, 330, 66, 'side', () => { this.tap(); ctx.goto('play', this.setup); }, w.again, 25);
    m.button(0, this.link ? -70 : -146, 330, 66, 'side', () => { this.tap(); if (this.link) { this.room!.leave(); ctx.goto('title'); } else ctx.goto('setup', this.setup.mode); }, this.link ? w.home : w.list, 25);
  }
  private async finish(broken: boolean): Promise<void> {
    this.over = true;
    this.menu?.close(); this.ctx.platform.mayLeave(false); this.note?.p.close(); this.note = null;
    const { ctx, words: w, g, setup } = this, { score, served, missed, lost } = this.w, stars = g.stars(score), saved = loadSaved(ctx), n = setup.level, content = ctx.content, before = content.best('levels', n);
    let record = false;
    if (!broken) {
      // In a friend's ship one may cook where one has not got to alone yet; that round is for the fun of it.
      if (content.open('levels', n) && (await content.result('levels', n, { won: stars > 0, score })).ok) {
        record = stars > 0 && score > before;
        for (let i = 0; i < content.count('levels'); i++) saved.stars[i] ??= 0;
        saved.stars[n] = Math.max(saved.stars[n], stars); saved.last = Math.min(stars ? n + 1 : n, content.reached('levels'));
        ctx.save.set('galley', saved);
      }
      ctx.platform.event('level_end', { level: n + 1, stars, score });
    }
    ctx.audio.music(null, { fade: 0.5 });
    for (const n in this.hum) this.hum[n].volume = 0;
    hear(ctx, stars ? 'win' : 'end');
    const m = (this.menu = new Panel(ctx, 60, 0.5));
    m.plate(0, 0, W * 2, H * 2, '#0c1c2a90', 0, -1);
    m.board(0, 0, 620, 470);
    m.title(0, 186, broken ? w.lostLine : stars ? w.time : w.short, 38);
    for (let i = 0; i < 3; i++) {
      const on = i < stars, x = (i - 1) * 122, y = i === 1 ? 104 : 94, a = m.picture(x, y, on ? 'ic-star' : 'ic-star0', i === 1 ? 104 : 88);
      if (on) { const k = a.scaleX; a.scaleX = a.scaleY = 0.01; ctx.time.after(0.35 + i * 0.35, () => { if (!a.alive) return; hear(ctx, 'star', { rate: 1 + i * 0.12 }); void a.tween({ scaleX: k, scaleY: k }, 0.35, 'back'); this.fire.burst('pickup', x, y, { layer: 70 }); }); }
      m.text(x, i === 1 ? 40 : 38, String(g.goal(i)), 18, PAL.dim);
    }
    m.text(0, 0, String(score), 50, PAL.gold, 'center', undefined, { font: 'number' });
    m.text(0, -42, record ? w.record : `${w.best} ${content.best('levels', n)}`, 20, record ? '#8ff0a0' : PAL.dim);
    m.text(0, -80, `${w.served} ${served}     ${w.missed} ${missed}     ${w.lost} ${lost}`, 21, PAL.paper);
    if (!stars) m.text(0, -112, w.need.replace('n', String(g.goal(0) - score)), 19, '#ffb08a');
    if (this.link) {
      m.button(0, -174, 380, 74, 'main', () => { this.tap(); if (broken) ctx.goto('title'); else ctx.goto('online', { over: this.link!.round.seed }); }, broken ? w.home : w.list, 28);
      return;
    }
    const next = stars > 0 && n < content.reached('levels');
    m.button(next ? -190 : -100, -174, 180, 70, 'side', () => { this.tap(); ctx.goto('setup', setup.mode); }, w.list, 22);
    m.button(next ? 0 : 100, -174, 180, 70, next ? 'side' : 'main', () => { this.tap(); ctx.goto('play', setup); }, w.again, 22);
    if (next) m.button(190, -174, 180, 70, 'main', () => { this.tap(); void cook(ctx, { ...setup, level: n + 1 }); }, w.next, 22);
    m.first = next ? 2 : 1;
  }
}
