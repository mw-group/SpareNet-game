// The Unfallen Snow: walking through places, meeting people, and playing the events of the story.

import type { Actor, Ctx } from '../../../engine/api/core';
import { holds, MEMORIES, PLACES, type Place, type Step, type Thing } from './chapters';
import * as FX from './effects';
import { fight } from './fight';
import { FOES } from './foes';
import { GOODS } from './goods';
import { hold, holdPics } from './hold';
import { clamp, CREAM, easeOut, Figure, GOLD, H, Heap, INK, L, lengthOf, Stage, THREAD, W } from './kit';
import { SIZES } from './look';
import { openMenu, openShop } from './menu';
import { newword } from './newword';
import type { HeroId } from './rules';
import { hear, MUSIC } from './sounds';
import { event, has, put, save, type Game } from './state';
import { chapterDone, nextChapter, placeName } from './store';
import { Talk } from './talk';
import { CHAPTER_NAMES, NAMES } from './words';

const SPEED = 250, TALL: Record<string, number> = { iori: 236, doran: 262, piri: 232, pell: 268 };
interface Body { x: number; z: number; fig: Figure }
interface Here extends Body { t: Thing; home: number; bare: boolean }

/** Every picture a place can need, its fights and faces included. */
function needs(p: Place, g: Game): string[] {
  const out = new Set<string>([p.pic]);
  if (p.over) out.add(p.over.pic);
  const scan = (steps: Step[] | undefined): void => {
    for (const s of steps ?? []) {
      if (Array.isArray(s)) { const [who, mood] = s[0].split(':'); out.add('p-' + who); if (mood) out.add(`p-${who}-${mood}`); }
      else if ('fight' in s) for (const f of s.fight) out.add(FOES[f].pic);
      else if ('ask' in s) s.then.forEach(scan);
      else if ('when' in s) { scan(s.then); scan(s.else); }
      else if ('join' in s) { out.add('h-' + s.join); out.add('boot-' + s.join); }
      else if ('thread' in s) out.add('wrist');
      else if ('hold' in s) holdPics(g).forEach((n) => out.add(n));
      else if ('newword' in s) { out.add('p-winter'); out.add('x-newknot'); }
    }
  };
  for (const t of p.things) { if (t.pic) { out.add(t.pic); out.add(t.pic.replace(/^h-/, 'boot-')); } scan(t.do); }
  for (const f of p.first ?? []) scan(f.do);
  for (const w of p.ways ?? []) { scan(w.no); scan(w.do); }
  for (const id of g.party) { out.add('h-' + id); out.add('boot-' + id); }
  return [...out].filter((n) => SIZES[n]);
}

export class Walk {
  private s: Stage;
  private ctx: Ctx;
  private g: Game;
  private talk: Talk;
  private place!: Place;
  private back: Heap = new Heap();
  private ground: Actor | null = null;
  private above: Actor | null = null;
  private here: Here[] = [];
  private me!: Body;
  private mates: Body[] = [];
  /** Where the leader has been, for those who follow. */
  private trail: { x: number; z: number }[] = [];
  private cam = 0;
  private aim: { x: number; z: number; thing?: Here } | null = null;
  private busy = true;
  private veil: Actor;
  private goalHeap = new Heap();
  private prompt = new Heap();
  private promptFor = '';
  private help: Heap | null = null;
  private walked = 0;
  private airWait = 0;
  /** The first snow, as an event lets it begin: 1 one flake, 2 a few, 3 it snows. */
  private snow = 0;
  private gone = false;
  private hud: { kill(): void; all: Actor[] };
  private signs = new Heap();

  constructor(s: Stage, g: Game) {
    this.s = s;
    this.ctx = s.ctx;
    this.g = g;
    this.talk = new Talk(s);
    this.talk.onLog = () => { void openMenu(s, g, this.talk, 'log').then((r) => { if (r) this.leave(); }); };
    this.veil = s.box(0, 0, 1800, 1100, '#0f161c', L.talk - 10);
    s.steer = false;
    s.onGround = (x, y) => this.toGround(x, y);
    s.onUse = () => { if (this.talk.busy) this.talk.go(); else if (!this.busy) { const n = this.nearest(); if (n) void this.use(n); } };
    s.onBack = () => { if (!this.busy) void this.menu(); };
    this.hud = s.button({ x: 556, y: 314, w: 138, h: 60, label: s.say('menu'), size: 25, layer: L.hud, tag: 'menu', go: () => { if (!this.busy) void this.menu(); } });
    // For the test scripts: at 0 while the player can walk, far away while something is told.
    const free = s.ctx.world.spawn({ x: 0, y: 9999, tags: ['button', 'free'] });
    s.each((dt) => { this.frame(dt); free.y = this.busy || s.deep ? 9999 : 0; }, () => !this.gone);
  }

  private async menu(): Promise<void> { if (await openMenu(this.s, this.g, this.talk)) this.leave(); }
  private leave(): void { this.gone = true; event.on = false; this.ctx.goto('title'); }

  async begin(): Promise<void> {
    await this.come(this.g.place, this.g.x);
    if (this.veil.alpha > 0.5 && !this.gone) void this.light(0.6);
  }

  // ───────── a place ─────────

  private async come(id: string, x: number): Promise<void> {
    const { s, g } = this;
    this.busy = true;
    if (this.place) await this.dark(0.3);
    if (!PLACES[id]) { await nextChapter(this.ctx, id); if (this.gone) return; }
    const p = PLACES[id];
    await this.ctx.load(needs(p, g));
    if (this.gone) return;
    this.place = p;
    this.snow = p.snowWhen && holds(p.snowWhen, (f) => has(g, f)) ? 3 : 0;
    g.place = id;
    g.x = x;
    this.back.clear();
    this.above = null;
    // No snow is carried into a house.
    s.fx.clear();
    this.signs.clear();
    for (const h of this.here) h.fig.kill();
    this.here = [];
    this.aim = null;
    const size = SIZES[p.pic];
    this.ground = this.back.add(s.pic(p.pic, 0, 0, L.back, p.width / size[0]));
    if (p.tint) this.back.add(s.box(0, 0, 1800, 1000, p.tint, L.tint));
    this.company(x);
    this.fill();
    // Where the ways lead, written at the edges.
    for (const w of p.ways ?? []) if (w.to !== id) {
      const at = w.side === 'left' ? 70 : p.width - 70, name = s.line(placeName(this.ctx, w.to)), long = lengthOf(name, 22) + 70;
      const plate = this.signs.add(s.panel('ui-bubble', 0, 0, long, 46, L.air + 1)), text = this.signs.add(s.text(0, 0, w.side === 'left' ? '◀  ' + name : name + '  ▶', 22, CREAM, L.air + 2));
      s.each(() => {
        const near = Math.abs(this.me.x - at) < 330 && !this.busy && holds(w.when, (f) => has(g, f)), sx = clamp(at - this.cam, -W / 2 + long / 2 + 8, W / 2 - long / 2 - 8);
        plate.visible = text.visible = near;
        plate.x = text.x = sx; plate.y = text.y = p.floor[0] + 60;
      }, () => plate.alive);
    }
    this.play(p.music ?? null);
    this.showGoal();
    const first = (p.first ?? []).filter((f) => !has(g, `f:${id}:${f.id}`) && holds(f.when, (n) => has(g, n)))[0];
    if (first) {
      const starts = first.do[0];
      if (!(typeof starts === 'object' && !Array.isArray(starts) && 'dark' in starts)) await this.light(0.35);
      await this.event(first.do, `f:${id}:${first.id}`);
    } else { await this.light(0.35); this.free(); }
  }

  /** The player and those who go along. */
  private company(x: number): void {
    const { s, g } = this;
    const old = this.me;
    if (old) old.fig.kill();
    for (const m of this.mates) m.fig.kill();
    const make = (id: string): Body => ({ x: x, z: 0.5, fig: new Figure(s, 'h-' + id, TALL[id], 1) });
    this.me = make('iori');
    this.me.fig.left = x > this.place.width / 2;
    this.mates = g.party.filter((id) => id !== 'iori').map(make);
    this.trail = [];
    const dir = this.me.fig.left ? 1 : -1;
    for (let i = 40; i >= 0; i--) this.trail.push({ x: x + dir * i * 11, z: 0.5 });
    this.mates.forEach((m, i) => { m.x = clamp(x + dir * 88 * (i + 1), 40, this.place.width - 40); m.fig.left = this.me.fig.left; });
    this.cam = this.camFor(x);
  }
  private camFor(x: number): number { return clamp(x, W / 2, this.place.width - W / 2); }

  /** Puts there what should be there now, and takes away what should not. */
  private fill(): void {
    const { s, g } = this;
    const o = this.place.over, hangs = !!o && holds(o.when, (f) => has(g, f)), up = this.above;
    if (o && hangs && !up) this.above = this.back.add(s.pic(o.pic, 0, o.y, L.air - 2, 1.06));
    else if (up && !hangs) { const y = up.y; this.above = null; void s.run(5, (k) => { if (up.alive) up.y = y + 420 * k * k; }); }
    const should = (t: Thing): boolean => holds(t.when, (f) => has(g, f)) && !((t.foe || t.near) && has(g, `d:${g.place}:${t.id}`) && (!!t.foe || !t.verb));
    this.here = this.here.filter((h) => { if (should(h.t)) return true; h.fig.kill(); return false; });
    for (const t of this.place.things) if (should(t) && !this.here.some((h) => h.t === t)) {
      const fig = new Figure(s, t.pic ?? 'none', t.tall ?? (t.pic ? TALL[t.pic.replace('h-', '')] : undefined) ?? 200, 1);
      fig.left = !!t.left;
      const h: Here = { t: t, x: t.x, z: t.z ?? 0.4, home: t.x, fig: fig, bare: !t.pic };
      if (h.bare) fig.visible = false;
      this.here.push(h);
      const spot = s.spot({ x: 0, y: 0, w: Math.max(110, fig.width), h: h.bare ? 230 : fig.tall + 20, layer: 1, tag: 'thing-' + t.id, alive: () => fig.alive, go: () => { if (this.busy) return; if (t.do) this.aim = { x: h.x, z: h.z, thing: h }; else this.toGround(fig.x, fig.y); } });
      s.each(() => { spot.x = fig.x; spot.y = h.bare ? fig.y + 90 : fig.mid; }, () => fig.alive);
      // A small light on what can be looked at in the picture.
      if (h.bare && t.do) {
        const dot = s.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 7, color: GOLD }, layer: L.air });
        s.each(() => { if (!fig.alive) { dot.kill(); return; } dot.x = fig.x; dot.y = fig.y + 120 + Math.sin(s.ctx.time.now * 1.6) * 4; dot.visible = !this.busy && this.promptFor !== t.id; }, () => dot.alive);
      }
    }
  }

  // ───────── every frame ─────────

  private frame(dt: number): void {
    if (!this.place || !this.me) return;
    const { s, place: p, me } = this;
    if (!this.busy && !s.deep) this.steer(dt);
    else if (this.busy) this.settle(me, dt);
    // The others go where the leader went.
    const last = this.trail[this.trail.length - 1];
    if (!last || Math.hypot(last.x - me.x, (last.z - me.z) * 90) > 10) { this.trail.push({ x: me.x, z: me.z }); if (this.trail.length > 60) this.trail.shift(); }
    this.mates.forEach((m, i) => {
      if (this.moving.has(m)) return;
      const to = this.trail[Math.max(0, this.trail.length - 1 - 9 * (i + 1))], dx = to.x - m.x, far = Math.abs(dx);
      if (far > 14) { m.x += Math.sign(dx) * Math.min(far, dt * Math.min(SPEED * 1.25, far * 5)); m.fig.left = dx < 0; m.fig.going = Math.min(1, m.fig.going + dt * 6); } else m.fig.going = Math.max(0, m.fig.going - dt * 6);
      m.z += (to.z - m.z) * Math.min(1, dt * 4);
    });
    for (const h of this.here) if (h.t.foe && !this.busy && !this.moving.has(h)) {
      const lift = FOES[h.t.foe[0]].lift ?? 0, a = s.ctx.time.now * 0.5 + h.home;
      h.x = h.home + Math.sin(a) * 46;
      h.fig.left = Math.cos(a) > 0;
      h.fig.lift = lift ? lift + Math.sin(a * 2.6) * 5 : 0;
    }
    const to = this.camFor(me.x);
    this.cam += (to - this.cam) * Math.min(1, dt * 5);
    if (this.ground) this.ground.x = p.width / 2 - this.cam;
    for (const b of [me, ...this.mates, ...this.here]) {
      const f = b.fig, k = (p.scale ?? 1) * (0.88 + 0.16 * b.z), layer = 2 + Math.round(b.z * 40);
      f.x = b.x - this.cam;
      f.y = p.floor[0] + (p.floor[1] - p.floor[0]) * b.z;
      f.scale = k;
      if (f.body.layer !== layer) f.layer = layer;
    }
    this.drift(dt);
    if (!this.busy && !s.deep) this.watch();
    else if (this.promptFor) { this.promptFor = ''; this.prompt.clear(); }
    for (const a of this.hud.all) a.visible = !this.busy;
  }
  private settle(b: Body, dt: number): void { if (!this.moving.has(b)) b.fig.going = Math.max(0, b.fig.going - dt * 6); }

  private steer(dt: number): void {
    const { me, place: p } = this, st = this.ctx.input.stick('walk');
    let dx = st.x, dz = -st.y;
    if (Math.hypot(dx, dz) > 0.25) this.aim = null;
    else {
      dx = dz = 0;
      const ptr = this.ctx.input.pointer, a = this.aim;
      // A finger held down keeps leading.
      if (a && !a.thing && ptr.down) { a.x = clamp(ptr.x + this.cam, 0, p.width); a.z = this.depth(ptr.y); }
      if (a) {
        const stop = a.thing ? (a.thing.bare ? 24 : 96) : 8, x = a.x - me.x, z = (a.z - me.z) * 150;
        if (a.thing) a.x = a.thing.x;
        if (Math.abs(x) > stop || (!a.thing && Math.abs(z) > 8)) { const far = Math.hypot(x, z); dx = x / far; dz = z / far; }
        else { this.aim = null; if (a.thing) { void this.use(a.thing); return; } }
      }
    }
    const go = Math.min(1, Math.hypot(dx, dz)), f = me.fig;
    if (go > 0.2) {
      const was = me.x;
      me.x = clamp(me.x + dx * SPEED * dt, 10, p.width - 10);
      me.z = clamp(me.z + (dz * SPEED * 0.62 * dt) / Math.abs(p.floor[1] - p.floor[0]), 0, 1);
      for (const h of this.here) if (h.t.wall && Math.abs(me.x - h.x) < 90) me.x = was;
      if (Math.abs(dx) > 0.15) f.left = dx < 0;
      f.going = Math.min(1, f.going + dt * 7);
      this.walked += Math.abs(me.x - was);
    } else f.going = Math.max(0, f.going - dt * 7);
    if (me.x <= 24 && dx < 0) void this.out('left');
    else if (me.x >= p.width - 24 && dx > 0) void this.out('right');
  }
  private depth(y: number): number { const f = this.place.floor; return clamp((y - f[0]) / (f[1] - f[0]), 0, 1); }
  private toGround(x: number, y: number): void { if (!this.busy && !this.s.deep) this.aim = { x: clamp(x + this.cam, 12, this.place.width - 12), z: this.depth(y) }; }

  private async out(side: 'left' | 'right'): Promise<void> {
    const w = (this.place.ways ?? []).filter((x) => x.side === side)[0];
    this.aim = null;
    if (!w) return;
    if (!holds(w.when, (f) => has(this.g, f))) {
      if (w.no) { await this.event(w.no); this.me.x += side === 'left' ? 60 : -60; }
      return;
    }
    if (w.do) { await this.event(w.do); return; }
    await this.come(w.to, w.at);
  }

  private nearest(): Here | null {
    let best: Here | null = null, far = 1e9;
    for (const h of this.here) if (h.t.do && !h.t.foe) {
      const d = Math.abs(h.x - this.me.x);
      if (d < 135 && d < far) { far = d; best = h; }
    }
    return best;
  }

  /** What happens by coming near, and the word over what can be used. */
  private watch(): void {
    const { s, g, me } = this;
    for (const h of this.here) if (h.t.near && h.t.do && Math.abs(h.x - me.x) < h.t.near && !has(g, `d:${g.place}:${h.t.id}`)) { void this.use(h, true); return; }
    const n = this.nearest(), id = n ? n.t.id : '';
    if (id !== this.promptFor) {
      this.promptFor = id;
      this.prompt.clear();
      if (n) {
        const label = s.say(n.t.verb ?? 'look'), w = lengthOf(label, 25) + 56;
        const plate = this.prompt.add(s.panel('ui-bubble', 0, 0, w, 52, L.air + 3)), text = this.prompt.add(s.text(0, 0, label, 25, CREAM, L.air + 4));
        s.each(() => { plate.x = text.x = n.fig.x; plate.y = text.y = n.bare ? n.fig.y + 296 * (this.place.scale ?? 1) : n.fig.y + n.fig.tall * n.fig.scale + 34; }, () => plate.alive);
      }
    }
    // The first steps are explained until they have been taken.
    if (!has(g, 'walked')) {
      const d = this.ctx.input.device, words = s.say(d === 'touch' ? 'helpWalk' : d === 'pad' ? 'helpWalkPad' : 'helpWalkKeys');
      if (!this.help) { this.help = new Heap(); this.help.add(s.box(0, 246, lengthOf(words, 27) + 56, 54, '#1a242ce6', L.hud, 16)); this.help.add(s.text(0, 247, words, 27, CREAM, L.hud + 1)); }
      if (this.walked > 260) { g.flags.walked = 1; this.help.clear(); this.help = null; }
    }
  }

  private drift(dt: number): void {
    const air = this.snow > 1 ? 'snow' : this.place.air;
    if (!air || !FX.air[air]) return;
    this.airWait -= dt;
    if (this.airWait > 0) return;
    this.airWait = air === 'mist' ? 1.6 : air === 'snow' ? (this.snow === 2 ? 0.45 : this.snow === 3 ? 0.07 : 0.18) : 0.8;
    const r = this.ctx.random;
    this.s.fx.burst(FX.air[air], r.range(-600, 640), air === 'snow' || air === 'leaves' ? r.range(60, 350) : r.range(-160, 240), { layer: L.air });
  }

  // ───────── events ─────────

  private async use(h: Here, near = false): Promise<void> {
    if (this.busy || !h.t.do) return;
    this.aim = null;
    if (Math.abs(h.x - this.me.x) > 4 && !h.bare) { this.me.fig.left = h.x < this.me.x; if (h.t.pic && h.t.verb === 'talk') h.fig.left = h.x > this.me.x; }
    await this.event(h.t.do, near || h.t.foe ? `d:${this.g.place}:${h.t.id}` : undefined);
  }

  /** Plays the steps; `flag` is set at the end, so that a thing happens once. */
  private async event(steps: Step[], flag?: string): Promise<void> {
    this.busy = true;
    event.on = true;
    if (flag) this.g.flags[flag] = 1;
    // A new place entered in the event has already freed the player itself.
    if (await this.steps(steps) || this.gone) return;
    this.talk.end();
    this.fill();
    this.free();
  }
  private free(): void {
    if (this.gone) return;
    event.on = false;
    this.busy = false;
    this.g.x = this.me.x;
    save(this.ctx, this.g);
  }

  /** True when the event left for another place: nothing after that is played. */
  private async steps(list: Step[]): Promise<boolean> {
    for (const x of list) if (this.gone || await this.step(x)) return true;
    return false;
  }

  private async step(x: Step): Promise<boolean | void> {
    const { s, g, talk } = this, f = (n: string): boolean => has(g, n);
    if (Array.isArray(x)) {
      const who = x[0].split(':')[0], h = this.whose(who);
      if (h && h !== this.me && Math.abs(h.x - this.me.x) > 30 && !h.fig.left !== h.x < this.me.x) h.fig.left = h.x > this.me.x;
      await talk.say(x[0], [x[1], x[2], x[3]]);
      return;
    }
    if ('set' in x) { g.flags[x.set] = 1; this.fill(); return; }
    if ('ask' in x) { const n = await talk.ask(x.ask); return this.steps(x.then[n]); }
    if ('when' in x) { return this.steps(holds(x.when, f) ? x.then : x.else ?? []); }
    if ('memory' in x) { g.flags[x.memory] = 1; await this.note(s.say('memory', s.line(MEMORIES[x.memory][0])), 'memory', THREAD); return; }
    if ('give' in x) { put(g, x.give, x.n ?? 1); await this.note(s.say('got', s.line(GOODS[x.give].name)) + ((x.n ?? 1) > 1 ? ` × ${x.n}` : ''), 'got'); return; }
    if ('coins' in x) { g.coins += x.coins; await this.note(s.say('gotCoins', x.coins), 'coin'); return; }
    // Everything below is seen in the place, so the sheet with the words is put away.
    const skipping = talk.skipping;
    talk.end();
    talk.skipping = skipping;
    if ('wait' in x) { if (!skipping) await s.wait(x.wait); }
    else if ('dark' in x) await this.dark(x.dark);
    else if ('light' in x) await this.light(x.light);
    else if ('sound' in x) hear(this.ctx, x.sound, { volume: 0.85 });
    else if ('music' in x && !('fight' in x)) this.play(x.music ?? null);
    else if ('snow' in x) { this.snow = x.snow; this.airWait = 0; if (x.snow === 1) void this.flake(); }
    else if ('face' in x) { const b = this.whose(x.face); if (b) b.fig.left = x.left; }
    else if ('walk' in x) await this.go(x.walk, x.to);
    else if ('goal' in x) { g.goal = x.goal; this.showGoal(true); }
    else if ('join' in x) {
      const id = x.join as HeroId;
      if (g.party.indexOf(id) < 0) g.party.push(id);
      for (const n of [g.gear[id].weapon, g.gear[id].coat]) if (n && (g.bag[n] ?? 0) < g.party.filter((o) => g.gear[o].weapon === n || g.gear[o].coat === n).length) put(g, n);
      const was = this.whose(id);
      if (!this.mates.some((m) => m.fig.body.alive && m === was)) this.mates.push({ x: was?.x ?? this.me.x - 90, z: was?.z ?? 0.5, fig: new Figure(s, 'h-' + id, TALL[id], 1) });
      for (const h of this.here) if (h.t.pic === 'h-' + id) h.fig.visible = false;
      await this.note(s.say('joins', s.line(NAMES[id])), 'join');
    } else if ('part' in x) { g.party = g.party.filter((id) => id !== x.part); this.company(this.me.x); }
    else if ('shop' in x) await openShop(s, g, x.shop);
    else if ('hold' in x) { this.play('last'); this.hide(true); await hold(s, g, () => this.leave()); this.hide(false); this.play(null); }
    else if ('newword' in x) await newword(s, () => this.leave());
    else if ('chapter' in x) await this.title(x.chapter);
    else if ('thread' in x) await this.thread();
    else if ('fight' in x) {
      const was = this.place.music ?? null;
      this.play(x.music ?? 'fight');
      this.hide(true);
      // The fighters stand higher than the walkway: the place rises, so that they have its ground under their feet.
      const land = this.ground, rise = -40 - this.place.floor[0];
      if (land) void s.run(0.4, (k) => { land.y = rise * easeOut(k); });
      const r = await fight(s, g, { foes: x.fight, cordless: x.cordless });
      if (land) void s.run(0.4, (k) => { if (land.alive) land.y = rise * (1 - easeOut(k)); });
      this.hide(false);
      if (r === 'title') { this.leave(); return; }
      if (r === 'calm' && x.calm) g.flags[x.calm] = 1;
      this.play(was);
      // What was beaten is gone at once, even while its event still goes on.
      for (const h of this.here) if (h.t.foe && has(g, `d:${g.place}:${h.t.id}`)) h.fig.visible = false;
    } else if ('go' in x) { event.on = false; await this.come(x.go, x.at ?? 100); return true; }
    else if ('end' in x) { await this.theEnd(); return true; }
  }

  private whose(id: string): Body | null {
    if (id === 'iori') return this.me;
    const i = this.g.party.filter((p) => (p as string) === id).length ? this.g.party.filter((p) => p !== 'iori').findIndex((p) => p === id) : -1;
    if (i >= 0 && this.mates[i]) return this.mates[i];
    return this.here.filter((h) => h.t.id === id || h.t.pic === 'n-' + id || h.t.pic === 'h-' + id)[0] ?? null;
  }
  private moving = new Set<Body>();
  private async go(id: string, to: number): Promise<void> {
    const b = this.whose(id);
    if (!b) return;
    const from = b.x, far = Math.abs(to - from);
    if (far < 4) return;
    this.moving.add(b);
    b.fig.left = to < from;
    await this.s.run(far / (SPEED * 0.95), (k) => { b.x = from + (to - from) * k; b.fig.going = 1; });
    b.fig.going = 0;
    this.moving.delete(b);
  }
  private hide(on: boolean): void {
    for (const b of [this.me, ...this.mates, ...this.here]) b.fig.visible = !on && !(b as Here).bare;
    this.goalHeap.clear();
    if (!on) this.showGoal();
  }

  private async flake(): Promise<void> {
    const { s } = this, a = this.back.add(s.ctx.world.spawn({ x: 0, y: 400, shape: { kind: 'circle', radius: 6, color: '#ffffff' }, layer: L.air + 1 })), end = this.place.floor[0] - 60;
    await s.run(6, (k) => { if (a.alive) { a.y = 372 + (end - 372) * k; a.x = -30 + Math.sin(k * 7) * 34; } });
    await s.run(1.2, (k) => { if (a.alive) a.alpha = 1 - k; });
    if (a.alive) a.kill();
  }

  private play(name: string | null): void {
    if (name && !MUSIC[name]) return;
    // Silence comes at once: in the story a bell rings into it.
    this.ctx.audio.music(name, name ? { volume: 0.55, fade: 1.2 } : undefined);
  }
  private dark(t: number): Promise<void> { const from = this.veil.visible ? this.veil.alpha : 0; this.veil.visible = true; return this.s.run(t, (k) => { this.veil.alpha = from + (1 - from) * k; }); }
  private async light(t: number): Promise<void> { const from = this.veil.alpha; await this.s.run(t, (k) => { this.veil.alpha = from * (1 - k); }); this.veil.visible = false; }

  private showGoal(fresh = false): void {
    const { s, g } = this;
    this.goalHeap.clear();
    if (!g.goal) return;
    const words = s.line(g.goal), w = lengthOf(words, 23) + 74, x = -W / 2 + 14 + w / 2, y = H / 2 - 44;
    const all = [this.goalHeap.add(s.panel('ui-bubble', x, y, w, 52, L.hud)), this.goalHeap.add(s.pic('knot', x - w / 2 + 28, y, L.hud + 1, 0.5)), this.goalHeap.add(s.text(x + 14, y, words, 23, CREAM, L.hud + 1))];
    if (fresh) void s.run(0.4, (k) => { for (const a of all) if (a.alive) a.alpha = k; });
  }
  /** Something was given: one line in the middle, gone by itself or with a press. */
  private async note(words: string, sound: string, color = INK): Promise<void> {
    const { s } = this, h = new Heap(), w = lengthOf(words, 30) + 130;
    hear(this.ctx, sound, { volume: 0.75 });
    const all = [h.add(s.panel('ui-paper', 0, 110, Math.max(360, w), 100, L.talk + 30)), h.add(s.text(0, 110, words, 30, color, L.talk + 31))];
    let over = false;
    s.spot({ x: 0, y: 0, w: 1400, h: 800, layer: L.talk + 29, tag: 'note', alive: () => !over, go: () => { over = true; } });
    await s.run(0.15, (k) => { for (const a of all) a.alpha = k; });
    for (let t = 0; t < 14 && !over; t++) await s.wait(0.1);
    over = true;
    await s.run(0.15, (k) => { for (const a of all) a.alpha = 1 - k; });
    h.clear();
  }

  private async title(n: number): Promise<void> {
    const { s, g } = this, h = new Heap();
    g.chapter = n;
    if (!this.veil.visible || this.veil.alpha < 1) await this.dark(0.6);
    hear(this.ctx, 'chapter', { volume: 0.8 });
    const a = [h.add(s.text(0, 66, n < CHAPTER_NAMES.length ? s.say('chapter', n) : '', 30, GOLD, L.talk)), h.add(s.sign(0, 4, s.line(CHAPTER_NAMES[n - 1]), 60, CREAM, L.talk)), h.add(s.box(0, -56, 420, 3, THREAD, L.talk))];
    await s.run(0.7, (k) => { a.forEach((v) => { v.alpha = k; }); a[2].scaleX = Math.max(0.01, easeOut(k)); });
    await s.wait(1.5);
    await s.run(0.5, (k) => a.forEach((v) => { v.alpha = 1 - k; }));
    h.clear();
  }

  private async thread(): Promise<void> {
    const { s } = this, h = new Heap();
    const dim = h.add(s.box(0, 0, 1800, 1100, '#0f161cd0', L.talk - 9)), pic = h.add(s.pic('wrist', 0, 90, L.talk - 8));
    hear(this.ctx, 'thread', { volume: 0.8 });
    await s.run(0.8, (k) => { dim.alpha = pic.alpha = k; pic.y = 80 + 10 * k; });
    // It stays while the next lines are read, and goes with the end of the event.
    s.each(() => { if (!this.busy && pic.alive) { h.clear(); } }, () => pic.alive);
    void s.run(0.8, (k) => { if (pic.alive) dim.alpha = pic.alpha = 1 - k; }, 7).then(() => h.clear());
    await s.wait(0.5);
  }

  /** The end of the story, or as far as it goes for now. */
  private async theEnd(): Promise<void> {
    const { s, g } = this;
    g.x = this.place.width - 200;
    event.on = false;
    save(this.ctx, g);
    const h = new Heap(), fin = has(g, 'fin');
    if (fin) await chapterDone(this.ctx, g.chapter - 1);
    await this.dark(fin ? 2.4 : 0.8);
    if (fin) {
      const a = [h.add(s.sign(0, 96, s.say('title'), 76, CREAM, L.talk)), h.add(s.box(0, 24, 420, 3, THREAD, L.talk)), h.add(s.text(0, -24, s.say('fin'), 30, CREAM, L.talk))];
      await s.run(1.6, (k) => a.forEach((v) => { v.alpha = k; }));
      await s.wait(2);
    } else {
      h.add(s.sign(0, 70, s.say('toBe'), 56, CREAM, L.talk));
      h.add(s.text(0, -6, s.say('toBeText'), 28, CREAM, L.talk));
    }
    s.ctx.platform.event('game_over', { chapter: g.chapter, level: g.xp });
    s.deep++;
    await new Promise<void>((done) => { h.add(s.button({ x: 0, y: -120, w: 340, h: 76, label: s.say('toTitle'), red: true, tag: 'totitle', layer: L.talk, go: () => done() })); });
    this.leave();
  }
}
