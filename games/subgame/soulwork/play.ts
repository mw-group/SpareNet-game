// The game on the screen: hands, steps of the world, what every event looks and sounds like, dying, saving, fetching what lies ahead.

import type { Ctx, SceneDef } from '../../../engine/api/core';
import { aim, closest, Eye, type Look } from './camera';
import * as gear from './gear/gear';
import { Hud } from './hud';
import { Hold, Last, type Spot3 } from './last';
import { H, L, PAPER, Screen, W } from './kit';
import { Fetching, UI_LATER } from './slips';
import { holds, mended, unkept } from './keep';
import * as menu from './menu';
import { parts, type Tables } from './parts';
import { probe, type Probe } from './probe';
import type { Cut } from './puppet';
import { due, ending } from './ending';
import { flatGround, needs, Scene } from './scene';
import { asOf, differs, nowOf, renew, type Now } from './borders';
import { movesOf } from './figure';
import { Grasp, roped } from './grasp';
import { ALWAYS, LATER } from './models';
import { held as offered, pay, sill, Voices } from './street';
import { weigh } from './weigh';
import { first } from './near';
import { fell, Guide, laid, lucky, present, roll, stand, turned, waits, type GuideWords } from './guide';
import { Ear, PLAIN, VOICED } from './sound/ear';
import { SOFT, turnsAside } from './fight/index';
import { chips, drives, feel, gives } from './fight/weight';
import { hear, soundless } from './sounds';
import { Shots, type End } from './sound/shots';
import { LiftDown } from './lift-down';
import { Midway } from './midway';
import { Folk, type People } from './talk';
import { DEG, STEP, type Area, type Body, type Deeds, type Link, type News, type Spot, type Wish } from './types';
import { fresh, still, World } from './world';

/** What a finger finds on the screen. */
export const BUTTONS = ['move', 'use', 'drink', 'roll', 'light', 'guard', 'heavy', 'lock'];
/** After so many seconds before an empty sheet he is told what he waits for. */
const PATIENCE = 1.5;
/** Held longer than this, the roll button means running. */
const TAP = 0.2;
/** Where he comes to himself the lamp stands at his back, just where the eye would be: it begins so many degrees to the side. */
const ASIDE = 35;
/** Seconds the plumb falls (its sound in sound/ear.ts is made for that), and how long one looks at it lying there. */
const SINK = 4, REST = 1.2;
/** Metres the eye stands beside its way. */
const SIDE = 2.9;
/** From one look to another: the eye on a straight line, the direction by the shortest way. */
function between(a: Look, b: Look, k: number): Look {
  const m = (p: number, q: number): number => p + (q - p) * k, way = (l: Look): number[] => { const x = l.at.x - l.eye.x, y = l.at.y - l.eye.y, z = l.at.z - l.eye.z, n = Math.hypot(x, y, z); return [x / n, y / n, z / n]; }, p = way(a), q = way(b), eye = { x: m(a.eye.x, b.eye.x), y: m(a.eye.y, b.eye.y), z: m(a.eye.z, b.eye.z) };
  return { eye, at: { x: eye.x + m(p[0], q[0]) * 4, y: eye.y + m(p[1], q[1]) * 4, z: eye.z + m(p[2], q[2]) * 4 }, fov: m(a.fov, b.fov) };
}
/** Which of the endings each of the three deeds leads to. */
const LEADS: Record<Spot3, End> = { release: 'given', lastpin: 'cut', ahead: 'stood' };
/** What is known of an area before it is fetched. */
export interface Known { id: string; next: string[]; rests: string[] }

const cutOf = (b: Body): Cut | null => (b.stance === 'act' ? ((b.fight as { mv: Cut | null } | undefined)?.mv ?? null) : null);

export class Play {
  world: World; scene: Scene; eye = new Eye(); s: Screen; hud: Hud; ready = false;
  /** While a sheet lies on the screen the world stands still. */
  open = false; target: Body | null = null;
  private ctx: Ctx; private t: menu.Texts; private known: Known[];
  private left = 0; private wish: Wish = still(); private rollFor = 0; private caught = false; private saveT = 15; private blind = 0; private flick = 0; private flickT = 0;
  private waking = false; private lid; private lidTo = 0; private moved = 0; private looked = 0; private swings = 0; private tending = false; private later = 0; private unmade = new Set<string>(); private ear: Ear;

  /** Lines still to be said by whoever the hero talks with; null while he talks with nobody. */
  private talk: string[] | null = null; /** Keeps so many lines for the next time, when something breaks in. */ private broken: ((left: number) => void) | null = null; private folk: Folk; private cries: { who: Body; at: number; text: string }[] = [];

  /** The lamplighter: her words come and go by themselves, and nobody has to wait for them. */
  private guide: Guide;
  private aside(lines: [string, string, string][]): void { const l = lines.map((q) => this.s.pick(q)); this.hud.aside(l); if (l.length) this.scene.guide.says(l.length * 3.5); }
  /** While she speaks, the eye goes over to her: she is seen from near, a little to the side. */
  private sit = 0; private face: Look | null = null;
  private facing(rest: string): Look | null {
    const w = this.world, r = w.areas.flatMap((a) => a.rests).find((q) => q.id === rest), h = w.hero; if (!r) return null; const [x, y, z, yaw] = stand(r), fov = 36, far = 2.9, his = ((Math.atan2(h.x - x, h.z - z) * DEG - yaw) % 360 + 540) % 360 - 180, near = Math.max(-60, Math.min(60, his)), head = { x, y: y + 1.45, z };
    const wide = Math.atan(0.16 * Math.tan(fov / 2 / DEG) * Math.max(1, (this.s.edge.r - this.s.edge.l) / (this.s.edge.t - this.s.edge.b)));
    // She does not turn to him, so the eye goes where her face is seen, and no farther round than it has to. Nothing may stand between, neither the lamp nor he himself, and the lamp does not fill the picture if there is a better place.
    const free = (e: Spot, room: number): boolean => w.ground.ray(head, e, 0.2) >= 1 && [{ x: h.x, z: h.z, room: 0.55 }, { x: r.at[0], z: r.at[2], room }].every((o) => { const dx = x - e.x, dz = z - e.z, k = Math.max(0, Math.min(1, ((o.x - e.x) * dx + (o.z - e.z) * dz) / (dx * dx + dz * dz))); return Math.hypot(e.x + dx * k - o.x, e.z + dz * k - o.z) > o.room; });
    const turns = [15, -15, 28, -28, 40, -40, 55, -55, 70, -70, 85, -85].sort((p, q) => Math.abs(p - near) - Math.abs(q - near));
    for (const room of [1.1, 0.6]) for (const turn of turns) {
      const a = (yaw + turn) / DEG, eye = { x: x + Math.sin(a) * far, y: y + 1.5, z: z + Math.cos(a) * far }; if (!free(eye, room)) continue;
      const b = Math.atan2(x - eye.x, z - eye.z) - wide; return { eye, at: { x: eye.x + Math.sin(b) * 4, y: eye.y - 0.28, z: eye.z + Math.cos(b) * 4 }, fov };
    }
    return null;
  }

  /** Where the weight comes to lie when he falls: near him, on even ground, where the eye sees it and neither he nor a slip hides it. Else at his feet. */
  private lay(): Spot {
    const g = this.world.ground, h = this.world.hero, { eye, at, fov } = this.eye.look, { full } = this.ctx.screen, n = Math.hypot(at.x - eye.x, at.y - eye.y, at.z - eye.z) || 1, f = { x: (at.x - eye.x) / n, y: (at.y - eye.y) / n, z: (at.z - eye.z) / n };
    const flat = Math.hypot(f.x, f.z) || 1e-6, side = { x: -f.z / flat, z: f.x / flat }, up = { x: -f.y * f.x / flat, y: flat, z: -f.y * f.z / flat }, tan = Math.tan(fov / 2 / DEG);
    // From -1 to 1 across the picture and up it.
    const seen = (q: Spot, high: number): { x: number; y: number } | null => { const x = q.x - eye.x, y = q.y + high - eye.y, z = q.z - eye.z, d = x * f.x + y * f.y + z * f.z; return d < 0.5 ? null : { x: (x * side.x + z * side.z) / d / tan / (full.width / full.height), y: (x * up.x + y * up.y + z * up.z) / d / tan }; };
    const even = (x: number, z: number): number | null => { const y = g.floorAt(x, z, h.y + 0.4); if (y === null || Math.abs(y - h.y) > 0.5) return null; for (let i = 0; i < 8; i++) { const q = g.floorAt(x + Math.sin(i * 0.785) * 0.45, z + Math.cos(i * 0.785) * 0.45, y + 0.3); if (q === null || Math.abs(q - y) > 0.2) return null; } return y; };
    const him = seen(h, 0.5)?.x ?? 0; let best: Spot | null = null, most = -9;
    for (const far of [1.4, 1.1, 0.8, 0.5]) for (let i = 0; i < 24; i++) {
      const a = i * Math.PI / 12, x = h.x + Math.sin(a) * far, z = h.z + Math.cos(a) * far, y = even(x, z); if (y === null) continue; const q = { x, y, z }, low = seen(q, 0), top = seen(q, 0.55); if (!low || !top) continue;
      if (Math.abs(low.x) > 0.5 || low.y < -0.85 || top.y > (Math.abs(low.x) < 0.34 ? -0.2 : 0.4)) continue;
      if (g.ray({ x: h.x, y: h.y + 0.7, z: h.z }, { x, y: y + 0.4, z }, 0.25) < 1 || g.ray(eye, { x, y: y + 0.35, z }, 0.05) < 1) continue;
      const mark = Math.min(0.3, Math.abs(low.x - him)) * 4 + far * 0.4 - Math.abs(low.x) * 0.4; if (mark > most) { most = mark; best = q; }
    }
    return best ?? { x: h.x, y: g.floorAt(h.x, h.z, h.y + 0.4) ?? h.y, z: h.z };
  }

  /** He comes to the first lamp and has not touched it yet; or she has something to remind him of. */
  private meets(): void {
    const w = this.world, h = w.hero, met = w.deeds.done.includes('guide-met'); if ((met && (!this.guide.ships(w.deeds) || this.hud.unsaid.length)) || !present(w.deeds) || h.way !== 'ground' || w.foes.some((f) => w.parts.awake(f))) return;
    for (const a of w.areas) for (const r of a.rests) if (waits(a, r, w.deeds)) { const [x, y, z] = stand(r); if (Math.hypot(h.x - x, h.z - z) < 5 && Math.abs(h.y - y) < 1.5) { this.aside(met ? this.guide.ship(w.deeds) : this.guide.meet(w.deeds)); return; } }
  }

  constructor(ctx: Ctx, world: World, t: menu.Texts, known: Known[], folk: Folk, guide: Guide, raw: Area[], now: Now) {
    for (const a of raw) this.raw.set(a.id, a); this.now = now;
    this.folk = world.folk = folk; folk.rested(world.deeds); this.guide = guide;
    this.ear = new Ear(ctx, world);
    this.ctx = ctx; this.world = world; world.lays = () => this.lay(); this.t = t; this.known = world.known = known; this.s = new Screen(ctx); this.scene = new Scene(ctx, world, cutOf);
    this.hud = new Hud(this.s, world, ctx.save.get<string[]>('learned', []), () => this.pause(), ctx.save.get<unknown>('read', null));
    this.lid = this.s.box(0, 0, W * 2, H * 2, PAPER, L.big - 2); this.eye.behind(world.hero, world.deeds.rest && !world.deeds.at ? this.beside() : 0);
  }
  private probe: Probe | null = null;
  /** For the time of a picture all that moves stands between two steps of the rules. */
  private midway = new Midway();
  stop(): void { this.watch(false); this.probe?.stop(); this.probe = null; this.ready = false; this.s.over = true; this.ear.stop(); this.hold?.kill(); this.last?.stop(); this.scene.stop(); }
  start(): void { this.scene.grasp = this.grasp; this.ctx.save.set('page', this.page); this.probe = probe?.on({ play: this, ctx: this.ctx, world: this.world, scene: this.scene, hud: this.hud, s: this.s, known: this.known, halt: () => this.halt(), go: this.go, changed: () => this.changed(''), travel: (id) => { void this.travel(id); }, busy: () => this.open || !this.ready || !!this.world.dead }) ?? null; this.ready = true; this.watch(true); if (this.world.deeds.lit.length) this.world.handFlask(); const d = this.world.deeds; if (!d.rest && !d.deaths && !d.done.length) this.scene.shows('wake'); this.ctx.input.controls(this.buttons()); this.ctx.input.capture(true); this.hud.teach('try-move'); this.hud.teach('try-look'); }
  /** The page is hidden or closed: what he has just thrown or taken is kept now, not at the next quiet moment. Before the platform's own last word, which sends what was kept: hence `capture`. */
  private leaving = (e: Event): void => { if ((e.type === 'pagehide' || document.visibilityState === 'hidden') && this.ready && !this.waking && !this.last && !this.sinks) this.save(); };
  private watch(on: boolean): void {
    if (typeof document === 'undefined' || !document.addEventListener) return; const of = on ? 'addEventListener' : 'removeEventListener';
    globalThis[of]('pagehide', this.leaving, { capture: true }); document[of]('visibilitychange', this.leaving, { capture: true });
  }
  save(): void { if (this.elsewhere()) return; this.marks(); this.ctx.save.set('deeds', this.world.keep()); this.ctx.save.set('read', this.hud.read); }
  /** The same journey is open in a second page: only the one that was opened last writes, or an old one would undo what was done in the new one. */
  private page = Math.random().toString(36).slice(2); private asked = 0; private away = false;
  private elsewhere(): boolean {
    if (!this.away && this.ready && this.ctx.save.get('page', this.page) !== this.page) this.away = true; return this.away;
  }
  /** Asked now and then. The older page says so and stands still; from its slip one goes on here, from where the other one stands. */
  private second(dt: number): void {
    if (this.open || this.waking || (this.asked -= dt) > 0) return; this.asked = 2; if (!this.elsewhere()) return;
    this.halt(); menu.reading(this.s, this.s.say('elsewhere'), () => this.ctx.goto('play'));
  }
  /** What people talk about later: the first weapon that is improved so far. Saves from before get it as soon as they are kept again. */
  private marks(): void { const d = this.world.deeds, most = Math.max(0, ...Object.values(d.up)); for (const n of [3, 4]) if (most >= n && !d.done.includes('up-' + n)) d.done.push('up-' + n); }

  // ───────── Sheets ─────────
  private halt(): void { this.open = true; this.hud.aside([]); this.hud.quiet(); this.ctx.input.controls('none'); this.ctx.input.capture(false); this.caught = false; }
  private go = (): void => { this.open = false; this.ctx.platform.mayLeave(false); this.ctx.input.controls(this.buttons()); this.caught = false; this.ctx.input.capture(true); this.wish = still(); this.rollFor = 0; this.held = true; this.world.free(); this.save(); };
  /** The button that has closed a sheet is still down: on a gamepad the one for going back is the one for rolling. */
  private held = false;
  private changed = (sound = 'gear'): void => { if (sound) hear(this.ctx, sound); for (const n of this.world.take()) this.tell(n); };
  private doings(): menu.Doings { return { resume: this.go, changed: this.changed, cries: (turn) => { const { save } = this.ctx; if (turn) save.set('cries', !save.get('cries', true)); return save.get('cries', true); }, leave: () => { this.save(); this.ctx.platform.mayLeave(false); this.ctx.goto('title'); }, travel: (id) => { void this.travel(id); } }; }
  pause(): void { if (this.open || !this.ready || this.world.dead) return; this.halt(); this.save(); this.ctx.platform.mayLeave(true); menu.pause(this.s, this.world, this.t, this.doings()); }

  // ───────── Talking ─────────
  /** The world goes on; the hero stands and listens. One line for each press. */
  private listen(who: string): void {
    const bag = this.world.deeds.bag, has = (): number => Object.values(bag).reduce((n, c) => n + c, 0), before = has();
    const w = this.world, lamp = this.scene.guide.lamp; if (who === 'guide' && lamp) this.face = this.facing(lamp.id);
    const rest = who === 'guide' ? this.hud.unsaid : []; this.broken = rest.length ? null : who === 'guide' ? (n) => this.guide.broke(w.deeds, n) : (n) => this.folk.broke(who, w.deeds, n); this.talk = rest.length ? rest : (who === 'guide' ? this.guide.speak(w.deeds, { at: lamp?.id ?? '', area: w.here, load: w.hero.load }) : this.folk.speak(who, w.deeds)).map((l) => this.s.pick(l)); this.scene.speaker = who; if (has() < before) this.scene.took(who); this.world.changed(); this.hud.quiet(); this.ctx.input.controls('none'); this.further();
  }
  /** She hands him the flask, after her greeting if they have not met: 'holds' while she says the first line about it, 'given' from then on. He gets it even if something breaks in. */
  private gift: '' | 'holds' | 'given' = '';
  private receives(rest: string): void {
    if (!present(this.world.deeds)) { this.world.handFlask(); this.hud.big('lit', 2.8, 170); this.hud.teach('try-drink'); return; }
    const first = this.guide.meet(this.world.deeds); this.said = -first.length; this.gift = 'holds'; this.face = this.facing(rest); this.scene.speaker = 'guide'; this.talk = [...first, ...this.guide.hands()].map((l) => this.s.pick(l)); this.hud.quiet(); this.ctx.input.controls('none'); this.further();
  }
  /** He has something for the flask: the eye stays with her, and the sheet lies below her face. */
  private gives(): void {
    this.broken = null; this.talk = []; this.hud.speech(''); this.halt(); const w = this.world, most = gear.tables().flask.most;
    menu.give(this.s, w, this.t, this.doings(), (of) => this.guide.takes(w.deeds, of, (gear.flask(w.deeds)?.[of] ?? 0) >= most).map((l) => this.s.pick(l)), () => { this.hush(); this.scene.ended('guide'); this.go(); });
  }
  private said = 0;
  private further = (): void => {
    if (this.gift === 'holds' && this.said++ > 0) { this.gift = 'given'; this.world.handFlask(); } const text = this.talk?.shift(); if (text) { this.hud.speech(text, this.ctx.input.device === 'touch' ? this.further : null, this.low()); return; }
    const who = this.scene.speaker; if (who === 'guide' && !this.gift && menu.offers(this.world.deeds)) { this.gives(); return; } this.broken = null; this.hush(); this.scene.ended(who); this.save();
  };
  /** How low on the screen whoever speaks is seen, at the height of the breast of one who sits: the paper must not lie over that. */
  private low(): number { const p = this.world.areas.flatMap((a) => a.people ?? []).find((q) => q.who === this.scene.speaker), q = p && this.scene.stage.toScreen(p.at[0], p.at[1] + 0.8, p.at[2]); return q ? q.y : 0; }
  private hush(): void {
    // The line on the paper may not have been read either.
    if (!this.talk) return; this.broken?.(this.talk.length + 1); this.broken = null; const gift = this.gift; this.gift = ''; this.said = 0; this.still();
    // What a lamp that burns is greeted with has waited, so that it does not lie over her face.
    if (gift) { this.world.handFlask(); this.hud.big('lit', 2.8, 170); this.hud.teach('try-drink'); this.aside(this.guide.lit(this.world.deeds)); this.save(); }
  }
  private still(): void { this.talk = null; this.scene.speaker = ''; this.hud.speech(''); this.world.free(); this.ctx.input.controls(this.buttons()); this.wish = still(); this.rollFor = 0; }
  private hears(): void { const { input } = this.ctx; this.wish = still(); const away = this.caught && !input.captured; this.caught = input.captured; if (away || input.pressed('menu')) { this.hush(); this.pause(); } else if (input.pressed('use') || input.pressed('light')) this.further(); else if (this.scene.speaker === 'guide' && !this.gift && this.sit >= 1 && Math.hypot(input.stick('move').x, input.stick('move').y) > 0.6) this.hush(); }
  /** The words of a foe come up half a second before its blow falls. */
  private cryOut(dt: number): void {
    this.cries = this.cries.filter((c) => { if (c.who.stance !== 'act') return false; if (c.who.t < c.at) return true; this.hud.cry(c.who, c.text); return false; });
    this.hud.hover(dt, (b) => { const p = this.scene.stage.toScreen(b.x, b.y + this.scene.high(b) + b.tall + 0.35, b.z); return p && Math.abs(p.x) < 620 && Math.abs(p.y) < 350 && Math.hypot(b.x - this.world.hero.x, b.z - this.world.hero.z) < 16 ? p : null; });
  }

  // ───────── Hands ─────────
  private grasp = new Grasp();
  private hands(dt: number): void {
    const { input } = this.ctx, w = this.wish, h = this.world.hero, st = input.stick('move'), a = this.eye.yaw / DEG, l = Math.hypot(st.x, st.y), k = l > 0.15 ? Math.min(1, l) / l : 0;
    w.x = (st.x * Math.cos(a) + st.y * Math.sin(a)) * k; w.z = (st.y * Math.cos(a) - st.x * Math.sin(a)) * k;
    const strong = input.down('mod'), light = input.pressed('light');
    w.light ||= light && !strong; w.heavy ||= input.pressed('heavy') || (light && strong); w.heavyHold = input.down('heavy') || (strong && input.down('light'));
    w.guardPress ||= input.pressed('guard'); w.guard = input.down('guard'); w.drink ||= input.pressed('drink'); w.use ||= input.pressed('use');
    // A gamepad has no button left for throwing: it is the one for laying down while the guard is up.
    const both = input.device === 'pad' && input.down('guard') && input.pressed('lay');
    const toss = this.tosses(); this.hud.tossing(toss); if ((both || input.pressed('toss')) && toss) { w.toss = toss; w.aim = toss === 'crumb' ? this.ahead() : null; }
    this.held &&= input.down('roll'); if (input.down('roll') && !this.held) this.rollFor += dt; else { if (this.rollFor > 0 && this.rollFor <= TAP) w.roll = true; this.rollFor = 0; }
    w.run = this.rollFor > TAP && l > 0.3;
    if (input.pressed('lock')) this.lock();
    this.keepLock(dt); w.target = this.target;
    if (input.pressed('menu')) this.pause();
    else if (!both && input.pressed('lay') && this.world.deeds.weight && h.way === 'ground' && h.stance === 'idle') { this.halt(); menu.lay(this.s, this.world, (done) => { if (done) this.changed(); this.go(); }); }
    // Escape gives the mouse back to the browser first; that is a wish for a pause as well.
    if (input.captured) this.caught = true; else if (this.caught && !this.open) { this.caught = false; this.pause(); }
  }
  /** Where the eye looks at the ground, no nearer than a few steps: there one throws who has nobody in view. */
  private ahead(): Spot { const h = this.world.hero, a = this.eye.yaw / DEG, far = Math.max(4, Math.min(14, 11 - this.eye.pitch * 0.3)); return { x: h.x + Math.sin(a) * far, y: h.y, z: h.z + Math.cos(a) * far }; }
  /** What he would throw now. At an open edge with a floor so far below that he would be hurt it is the pillow, which he means to land on; else lead scrap. Nobody has to choose, and the bag beside the drinks shows it. */
  private tosses(): 'crumb' | 'pillow' | '' {
    const b = this.world.deeds.bag, h = this.world.hero, g = this.world.ground, a = h.face / DEG; if (!b.pillow) return b.crumb ? 'crumb' : '';
    if (!b.crumb) return 'pillow'; if (this.target) return 'crumb';
    const at = (d: number, up: number): Spot => ({ x: h.x + Math.sin(a) * d, y: h.y + up, z: h.z + Math.cos(a) * d }); if ([0.5, 1].some((up) => g.ray(at(0, up), at(2, up), 0.1) < 1)) return 'crumb';
    // What sticks out on the way down catches it, and there one cannot lie: so all the way to the floor has to be open, wherever it may come down.
    let deep = false;
    for (const d of [1.4, 1.9, 2.4]) { const p = at(d, 1.4), y = g.floorAt(p.x, p.z, h.y + 0.2), low = y !== null && h.y - y > SOFT[h.load]; deep ||= low; if (g.ray(p, { ...p, y: low ? y + 0.3 : h.y - SOFT[h.load] }, 0.3) < 1) return 'crumb'; }
    return deep ? 'pillow' : 'crumb';
  }
  /** The round buttons, only what he can do: the flask once she has given it, the throw once he has something to throw. */
  private buttons(): string[] { const d = this.world.deeds, l = gear.flask(d) ? BUTTONS : BUTTONS.filter((b) => b !== 'drink'); return d.bag.crumb || d.bag.pillow ? [...l, 'toss'] : l; }
  private dived = 0;
  private lock(): void {
    if (this.target) { this.target = null; return; }
    const w = this.world, h = w.hero, up = w.foes.filter((f) => w.parts.awake(f) && !f.hidden);
    this.target = aim(h, w.foes.filter((f) => !f.hidden), w.ground, this.eye.yaw) ?? closest(h, up, w.ground);
    if (this.target) { hear(this.ctx, 'lock'); this.hud.learned('try-lock'); }
  }
  private keepLock(dt: number): void {
    const w = this.world, h = w.hero, o = this.target; if (!o) return;
    if (o.stance === 'dead') { if (o.t > 0.5) { const up = w.foes.filter((f) => w.parts.awake(f) && !f.hidden); this.target = aim(h, up, w.ground, this.eye.yaw) ?? closest(h, up, w.ground); } return; }
    // One that dives is kept for a second: it may only have changed its place.
    this.dived = o.hidden ? this.dived + dt : 0; if (this.dived > 1) { this.target = null; this.dived = 0; return; }
    const seen = w.ground.ray({ x: h.x, y: h.y + 1.5, z: h.z }, { x: o.x, y: o.y + o.tall * 0.7, z: o.z }) >= 1; this.blind = seen ? 0 : this.blind + dt;
    if (this.blind > 2.5 || Math.hypot(o.x - h.x, o.z - h.z) > 22 || !w.foes.includes(o)) { this.target = null; this.blind = 0; return; }
    // A quick push to the side goes over to the next one; a stick has little way to go, so less of it is enough.
    this.flickT -= dt; this.flick = this.flick * Math.exp(-9 * dt) + this.ctx.input.look.x;
    if (this.flickT <= 0 && Math.abs(this.flick) > (this.ctx.input.device === 'pad' ? 8 : 16)) { const n = aim(h, w.foes.filter((f) => !f.hidden), w.ground, this.eye.yaw, o, Math.sign(this.flick)); this.flick = 0; this.flickT = 0.45; if (n) { this.target = n; hear(this.ctx, 'lock'); } }
  }

  /** The window he stands before, and how often he has come to it. */
  private shop = ''; private came = new Map<string, number>(); /** Seconds since he bought something and let go of the key: a second press right after the first buys nothing. */ private sold = 1; voices = new Voices();
  /** What a piece of clothing in a window would change for him if he put it on. */
  private would(id: string): string { const d = this.world.deeds, slot = gear.slotOf(id); return slot ? weigh(this.s, d, gear.wear(d, slot === 'ring1' && d.worn.ring1 && !d.worn.ring2 ? 'ring2' : slot, id), { walk: true }) : ''; }
  private trade(dt: number): void {
    const w = this.world, h = w.hero, shops = gear.tables().shops ?? {}, calm = h.way === 'ground' && h.stance !== 'dead' && !this.talk && !w.near, id = calm ? sill(w.areas, h, this.shop) : '';
    if (id !== this.shop) { if (id) this.came.set(id, (this.came.get(id) ?? -1) + 1); this.shop = id; }
    const g = id ? offered(shops, id, w.deeds, this.came.get(id)!) : null, t = g && this.t.items[g.item]; if (!g) { this.hud.offer(null); return; }
    this.hud.offer({ id: g.item, name: menu.named(this.s, this.t, g.item) + (g.count ? ' × ' + g.count : ''), use: t?.use ? this.s.pick(t.use) : '', price: g.price, can: w.deeds.weight >= g.price, tells: this.would(g.item) });
    if (this.sold < 0.4) { this.sold = this.wish.use || w.wantUse || this.ctx.input.down('use') ? 0 : this.sold + dt; this.wish.use = w.wantUse = false; return; }
    if (!this.wish.use && !w.wantUse) return; this.wish.use = w.wantUse = false;
    if (!pay(shops, id, g, w.deeds)) { this.hud.refuse(); return; } this.sold = 0; w.changed(); this.tell({ t: 'found', item: g.item, count: g.count ?? 1 }); this.save();
  }
  private overhear(dt: number): void {
    const w = this.world, v = this.talk || w.foes.some((f) => w.parts.awake(f)) ? null : this.voices.update(dt, w.areas, w.hero, w.deeds), p = v && this.scene.stage.toScreen(...v.at);
    this.hud.voice(v?.id ?? '', v ? this.s.pick(v.words) : '', p);
  }

  /** What falls alone down a shaft the first time: meanwhile the world stands still, and the eye looks down after it from under the upper floor. */
  private sinks: { link: Link; t: number } | null = null;
  private sink(dt: number): void {
    const q = this.sinks!, { input } = this.ctx, [x, y, z] = q.link.high, low = q.link.low[1]; q.t += dt;
    if (q.t > 0.4 && ['use', 'roll', 'light', 'menu'].some((k) => input.pressed(k))) q.t = SINK + REST;
    if (input.captured) this.caught = true;
    const v = Math.max(0, Math.min(1, (q.t - 0.7) / (SINK - 1.2))), k = v * v * (3 - 2 * v);
    // It falls as things fall, and is down at the moment that is heard.
    this.scene.plumb(q.link.id, 1 - Math.min(1, q.t / SINK) ** 2); this.eye.update(dt, this.world.hero, this.world.ground, null, { x: 0, y: 0 }, false);
    // A little to the side, behind the way he looks when he rides: so nothing is between the eye and the place it falls to, and straight down would be no direction.
    const a = q.link.yaw / DEG; this.view = { eye: { x: x - Math.sin(a) * SIDE, y: y - 3, z: z - Math.cos(a) * SIDE }, at: { x, y: low, z }, fov: 50 - 42 * k };
    if (q.t >= SINK + REST) { this.scene.plumb('', 0); this.sinks = null; this.view = null; }
  }
  private view: Look | null = null;
  // ───────── The end of the journey (last.ts) ─────────
  /** The pan is empty: what can be done at three places by holding, once he has read or heard there what it is. */
  private read = new Set<string>(); private shots: Shots | null = null; private hold: Hold | null = null; private last: Last | null = null;
  private spot(): Spot3 | '' {
    const w = this.world, h = w.hero; if (!w.did('beam-shadow') || w.here !== 'beam' || w.room || h.way !== 'ground' || h.stance !== 'idle') return '';
    const by = (at: readonly number[], far: number): boolean => Math.hypot(at[0] - h.x, at[2] - h.z) < far && Math.abs(at[1] - h.y) < 1.6;
    for (const a of w.areas) { for (const k of ['release', 'lastpin'] as const) if (this.read.has('look-' + k) && a.signs?.some((q) => q.id === 'look-' + k && by(q.at, 1.8))) return k; if (w.did('ahead-beam-first') && a.people.some((p) => p.who === 'ahead-beam' && w.there(p) && by(p.at, 2.2))) return 'ahead'; }
    return '';
  }
  private at: Spot3 | '' = '';
  private ends(dt: number): void {
    const w = this.world, at = this.at = this.spot(); if (!at && !this.hold) return;
    if (at && !this.hold) void this.ctx.load(['end-hold']).catch(() => undefined);
    this.hold ??= new Hold(this.s, () => (this.shots ??= new Shots(this.ctx)).hold()); if (at) this.wish.use = w.wantUse = false; const r = this.hold.update(dt, at, this.ctx.input.down('use'));
    if (r === 'again') { if (at === 'ahead') this.listen('ahead-beam'); else this.tell({ t: 'read', id: 'look-' + at }); } else if (r === 'done') void this.finish(LEADS[at as Spot3]);
  }
  /** Kept as one who wakes at his last lamp: the pan stays empty, and the other endings are still to be had. */
  private async finish(end: End): Promise<void> {
    const { ctx, s, world, scene, folk } = this; this.halt(); this.target = null; while (this.tending) await ctx.time.wait(0.05); if (!this.ready) return; this.ear.stop(); this.hud.leave();
    const bring = async (id: string, marks: string[]): Promise<boolean> => { const was = this.now; this.now = { step: was.step, done: [...was.done.filter((d) => !marks.includes('!' + d)), ...marks.filter((m) => m[0] !== '!')] }; try { return await this.bring(id); } finally { this.now = was; } };
    this.last = new Last({ ctx, s, world, scene, bring, part: (id) => this.part(id), ends: folk.all.ends }, end, folk.all, () => { if (this.elsewhere()) return; this.marks(); ctx.save.set('deeds', { ...world.keep(), at: null }); }, () => ctx.goto('title')); this.hold?.kill(); this.hold = null;
  }

  /** He has just taken up what he lost when he died. */
  private took = false; private again = false; /** This death has been kept. */ private lost = false;
  private lighter(): void { if (this.again) { this.again = false; this.hud.learned('now-lay'); } }

  update(dt: number): void {
    this.midway.back(); this.probe?.tick(dt); if (!this.ready) return;
    if (this.last) { if (this.lid.alpha) this.lid.alpha = Math.max(0, this.lid.alpha - dt * 1.4); this.last.update(dt); this.s.update(dt); return; }
    const w = this.world, h = w.hero;
    if (this.sinks && !this.open) this.sink(dt);
    else if (!this.open) {
      if (this.s.pulled()) { this.hush(); this.pause(); }
      if (this.talk) { this.hears(); } else { this.hands(dt); this.ends(dt); this.trade(dt); } this.overhear(dt); this.left = Math.min(0.1, this.left + dt);
      while (this.left >= STEP && !this.open) { this.left -= STEP; this.grasp.before(w, this.wish); this.midway.before(w); w.step(this.wish); this.midway.after(w); this.grasp.after(this.wish); const q = this.wish; q.light = q.heavy = q.guardPress = q.roll = q.drink = q.use = false; q.toss = ''; for (const n of w.take()) this.tell(n); }
      this.learn(dt); this.meets();
      if ((this.saveT -= dt) <= 0 && h.way === 'ground' && !w.dead && !w.foes.some((f) => w.parts.awake(f))) { this.saveT = 15; this.save(); if (unkept() && !told) { told = true; this.hud.aside([this.s.say('unsaved')]); } }
      // A page that is closed while he lies there does not give him back what he has lost.
      if (!w.dead) this.lost = false; else if (!this.lost && w.dead > STEP) { this.lost = true; this.save(); }
      this.second(dt);
      if (w.dead > 3.4) void this.wake();
    }
    const down = this.scene.lift; if (down && !this.open && down.step(dt)) { w.released(down.it); this.scene.lift = null; } if (this.at) w.near = null;
    if ((this.later -= dt) <= 0 && !this.tending && !this.waking) void this.tend();
    const held = this.target && this.target.stance !== 'dead' ? this.target : null, { input } = this.ctx;
    const f = feel(w.deeds.worn.right);
    this.midway.show(w, this.left / STEP);
    if (!this.view) this.eye.update(dt, h, w.ground, held, this.open ? { x: 0, y: 0 } : input.look, input.device === 'touch', held ? this.scene.high(held) : 0, w.boss && w.boss.stance !== 'dead' && w.parts.phase(w.boss) ? 1 : 0, w.walk.ride);
    this.ear.update(dt, this.open); this.sit = Math.max(0, Math.min(1, this.sit + (this.talk && this.scene.speaker === 'guide' ? dt : -dt) / 0.9));
    const k = this.sit * this.sit * (3 - 2 * this.sit), sight = this.view ?? (k && this.face ? between(this.eye.look, this.face, k) : this.eye.look);
    if (w.rope?.drawn) this.scene.drag(true); // on a rope his feet go over the ground
    this.scene.update(this.open || this.sinks ? 0 : dt, sight, this.eye.room, held, w.deeds.worn, dt); this.cryOut(this.open ? 0 : dt);
    this.hud.burden = gear.burden(w.deeds); const grade = menu.gradeOf(w.deeds);
    if (this.hud.graded(grade)) { if (grade >= 2) this.hud.teach('try-lay'); else this.lighter(); }
    // Whoever takes up what he lost and is laden by it is told once more that weight can be laid down.
    if (this.took) { this.took = false; if (grade >= 2 && this.hud.lessons.includes('try-lay')) { this.again = true; this.hud.teach('now-lay'); } }
    // Whoever has sat down is not fought any more: no name and no stroke of blood.
    this.hud.update(dt, w.boss && w.boss.stance !== 'dead' && !w.parts.lain?.(w.boss) ? { body: w.boss, name: menu.placed(this.s, this.t, 'foe-' + w.boss.sort) } : null, !this.open && !w.dead && !this.talk && !this.view, this.open || !!this.talk);
    this.midway.back(); this.s.update(dt); const a = this.lid.alpha, d = this.lidTo - a; this.lid.alpha = a + Math.sign(d) * Math.min(Math.abs(d), dt * 1.4);
    // Whoever looks at nothing for longer than this is told what he waits for.
    if (this.lidTo && a > 0.95 && !w.dead) this.shut += dt; else if (!this.lidTo) this.shut = 0;
    if (this.shut > PATIENCE) this.note ??= new Fetching(this.s, 0); else if (this.note) { this.note.gone(); this.note = null; }
  }
  private shut = 0; private note: Fetching | null = null;
  // ───────── The land comes and goes ─────────
  /** First what lies far behind goes, then what lies ahead is fetched, one area at a time. */
  private async tend(): Promise<void> {
    const w = this.world; this.later = 0.25;
    for (const id of w.stale()) this.part(id);
    const id = w.wanted().find((q) => !this.unmade.has(q)); if (id) await this.bring(id);
  }
  private part(id: string): void { if (this.target && !this.world.foes.includes(this.target)) this.target = null; this.world.remove(id); this.scene.drop(id); }
  /** Seen first, then there to be stepped on. False if it could not be fetched: later it is tried again. */
  private async bring(id: string): Promise<boolean> {
    const i = this.known.findIndex((q) => q.id === id); if (i < 0) { this.unmade.add(id); return false; }
    this.tending = true;
    try {
      const a = await this.ctx.content.get<Area>('areas', i, { quiet: true }).catch(() => null); if (!a) { this.later = 4; return false; }
      this.raw.set(id, a); const as = asOf(a, this.now); if (this.ready && !(await this.scene.bring(as))) { this.later = 4; return false; } if (this.ready) this.world.add([as]); return true;
    } finally { this.tending = false; }
  }
  /** The areas as they were fetched, and what decided how they look now. */
  private raw = new Map<string, Area>(); private now: Now;
  /** What has to look otherwise since he last rested goes, and its names come back. */
  private shifts(slow: boolean): string[] {
    const was = this.now, now = this.now = nowOf(this.world.deeds); this.scene.turn(now.step, slow);
    for (const a of this.world.areas) { const f = this.raw.get(a.id); if (f) renew(a, f, now); }
    return this.world.areas.map((a) => a.id).filter((id) => { const a = this.raw.get(id); return !!a && differs(a, was, now); });
  }
  /** He sits down, and the world stands still: in the dark the areas are built as they are from now on. */
  private async settle(then: () => void): Promise<void> {
    while (this.tending) await this.ctx.time.wait(0.05); const ids = this.ready ? this.shifts(true) : []; if (!ids.length) { if (this.ready) then(); return; }
    this.waking = true; this.lidTo = 1; await this.ctx.time.wait(0.8);
    for (const id of ids) { if (this.ready) this.part(id); while (this.ready && !this.world.has(id)) if (!(await this.bring(id))) await this.ctx.time.wait(2); }
    if (!this.ready) return; this.lidTo = 0; this.waking = false; then();
  }
  /** To which side of the lamp the eye begins: where the lamplighter is not between it and him. */
  private beside(): number {
    const w = this.world, h = w.hero, r = w.areas.flatMap((a) => a.rests).find((q) => q.id === w.deeds.rest); if (!r || !present(w.deeds)) return ASIDE;
    const [x, , z] = stand(r), clear = (turn: number): number => { const a = (h.face + turn) / DEG, k = Math.max(0, Math.min(5, (h.x - x) * Math.sin(a) + (h.z - z) * Math.cos(a))); return Math.hypot(h.x - Math.sin(a) * k - x, h.z - Math.cos(a) * k - z); };
    return clear(-ASIDE) > clear(ASIDE) ? -ASIDE : ASIDE;
  }
  /** Along the cord to another lamp that burns: the picture goes dark, the land there is fetched, and he stands beside it as after a rest. */
  private async travel(id: string): Promise<void> {
    const w = this.world, wait = (s: number): Promise<void> => this.ctx.time.wait(s); if (this.waking || !w.travel(id)) { this.go(); return; }
    this.waking = true; this.lidTo = 1; this.changed(''); await wait(0.8); while (this.tending) await wait(0.05); if (!this.ready) return;
    this.target = null; roll(w.deeds); turned(w.deeds); for (const q of new Set([...w.stale(true), ...this.shifts(false)])) this.part(q);
    while (this.ready && !w.has(w.deeds.restArea)) if (!(await this.bring(w.deeds.restArea))) await wait(2);
    if (!this.ready) return; w.arrive(); for (const q of w.stale(true)) this.part(q); this.eye.behind(w.hero, this.beside()); this.changed(''); this.go();
    await this.scene.near.settle(); this.lidTo = 0; this.waking = false;
  }
  private async wake(): Promise<void> {
    if (this.waking) return; this.waking = true; this.hud.shut = true; this.lidTo = 1; await this.ctx.time.wait(0.8);
    const w = this.world, home = w.deeds.restArea || this.known[0].id; while (this.tending) await this.ctx.time.wait(0.05); if (!this.ready) return;
    for (const id of this.shifts(false)) this.part(id);
    while (this.ready && !w.has(home)) if (this.tending || !(await this.bring(home))) await this.ctx.time.wait(this.tending ? 0.05 : 2);
    if (!this.ready) return;
    this.target = null; roll(w.deeds); turned(w.deeds); w.wake(); for (const id of w.stale(true)) this.part(id); this.eye.behind(this.world.hero, this.beside()); this.save(); await this.scene.near.settle(); this.lidTo = 0; this.waking = false; this.hud.shut = false; this.scene.guide.does('raise');
  }

  // ───────── First steps ─────────
  private knew = -1;
  private learn(dt: number): void {
    const w = this.world, h = w.hero, u = this.hud, l = this.ctx.input.look;
    this.moved += Math.hypot(h.vx, h.vz) * dt; if (this.moved > 5) u.learned('try-move'); this.looked += Math.abs(l.x) + Math.abs(l.y); if (this.looked > 90) u.learned('try-look');
    if (w.deeds.worn.right && w.foes.some((f) => f.stance !== 'dead' && w.parts.awake(f))) { u.teach('try-light'); u.teach('try-lock'); }
    if (h.hp < h.hpMax * 0.6 && h.drinks) u.teach('try-drink');
    if (u.lessons.length !== this.knew) { this.knew = u.lessons.length; this.ctx.save.set('learned', u.lessons); } w.eager = this.guide.tells(w.deeds);
  }

  // ───────── What happens ─────────
  private tell(n: News): void {
    this.ear.tell(n);
    const w = this.world, h = w.hero, s = this.scene, u = this.hud, f = feel(w.deeds.worn.right), say = (k: string, v: string | number = ''): string => this.s.say(k, v), name = (id: string): string => menu.named(this.s, this.t, id);
    const chest = (b: Body): Spot => ({ x: b.x, y: b.y + b.tall * 0.55, z: b.z }), feet = (b: Body, ahead = 0): Spot => ({ x: b.x + Math.sin(b.face / DEG) * ahead, y: b.y + 0.1, z: b.z + Math.cos(b.face / DEG) * ahead });
    switch (n.t) {
      case 'roll': s.burst('dust', feet(h), h.load >= 2 ? 5 : 3, 0.8, 0.45); u.learned('try-roll'); break;
      case 'drank': u.learned('try-drink'); s.burst('lead', chest(h), 6, 1, 0.5, 0.6); break;
      case 'windup': { const c = this.ctx.save.get('cries', true) && n.who !== h ? this.folk.cry(n.who.sort, n.move, w.deeds) : null; if (c) this.cries.push({ who: n.who, at: Math.max(0, (cutOf(n.who)?.hit ?? 0.5) - 0.5), text: this.s.pick(c) }); break; }
      case 'swing': {
        { const p = this.scene.guide.place, h = w.hero; if (n.who === h && p && Math.hypot(p.x - h.x, p.z - h.z) < 2.6 && Math.abs(p.y - h.y) < 1.5 && Math.cos(Math.atan2(p.x - h.x, p.z - h.z) - h.face / DEG) > 0.35) this.scene.guide.does('sway'); }
        const c = cutOf(n.who), force = c?.force ?? 1, ring = c?.shape === 'burst';
        if (n.who === h) { u.learned('try-move'); u.learned('try-look'); ++this.swings; u.learned('try-light'); if (n.move === 'heavy') u.learned('try-heavy'); else if (this.swings === 6) u.teach('try-heavy'); }
        if (ring || force >= 3) s.burst('dust', feet(n.who, ring ? 0 : (c?.reach ?? 1) * 0.8), 7, 1.6, 0.6, 1.3);
        break;
      }
      case 'hit':
        if (n.who === h) { this.hush(); this.hud.aside([]); }
        if (n.by === null) break;
        // The finishing thrust has its own picture, see 'riposte'.
        if (n.by === h && (h.move === 'kill' || h.move === 'backstab')) break;
        s.flash(n.at, n.heavy ? 1.5 : 1);
        if (n.by === h) {
          const c = cutOf(h) as (Cut & { force?: number; path?: readonly number[]; shape?: string }) | null, more = (c?.force ?? 1) >= 2 && h.move !== 'light1' && h.move !== 'light2' ? 1.35 : 1, to = drives(h, n.who, c?.shape === 'sweep' ? c.path : undefined);
          const q = chips(h, n.who, n.at, to); s.burst('chip', q.at, Math.min(12, Math.round(f.chips * more)), f.speed * more, f.long, f.size, q.to, f.fan * q.fan); if (f.dust) s.burst('dust', feet(n.who), f.dust, 1.5, 0.5);
          // Open or down it already moves with its whole body.
          if (!['open', 'dead', 'down'].includes(n.who.stance)) s.nudge(n.who, to, f.lean * more * gives(n.who), f.back);
          break;
        }
        s.burst(n.who === h ? 'ink' : 'chip', n.at, n.heavy ? 9 : 5, n.heavy ? 4 : 2.8, 0.4);
        if (!['hurt', 'open', 'dead', 'down'].includes(n.who.stance)) s.nudge(n.who, Math.atan2(n.who.x - n.by.x, n.who.z - n.by.z) * DEG, n.who.sort === 'tethered' ? 20 : 12);
        if (n.who === h) { u.teach('try-roll'); if (h.hp < h.hpMax * 0.8) u.teach('try-guard'); }
        break;
      case 'guarded': s.burst('spark', n.at, 4, 2.4, 0.3); u.learned('try-guard'); if (turnsAside(h)) u.teach('try-parry'); break;
      case 'guard-broken': break;
      case 'thrown': w.spent(n.what); u.learned('try-toss'); u.counted(); if (!this.buttons().includes('toss')) this.ctx.input.controls(this.buttons()); break;
      case 'poured': s.burst('lead', n.at, 8, 1.6, 0.5, 0.8); break;
      case 'cracked': s.burst('lead', feet(n.who), 9, 1.8, 0.6, 0.7); break;
      case 'stuck': s.burst('chip', n.at, 3, 1.4, 0.3, 0.7); break;
      case 'skimmed': s.burst('lead', n.at, 3, 1.4, 0.6, 0.7); break;
      case 'planted': s.burst('chip', n.at, 9, 3, 0.6, 1.2); s.burst('dust', n.at, 4, 1.6, 0.7, 1.4); break;
      case 'pulled': s.burst('chip', n.at, 5, 2, 0.5); s.burst('dust', n.at, 2, 1, 0.6); break;
      case 'post-hit': s.burst('chip', { ...n.at, y: n.at.y + 1.2 }, 5, 2.6, 0.4, 0.8); break;
      case 'toppled': s.burst('dust', n.at, 5, 1.8, 0.8, 1.6); break;
      case 'robbed': case 'repaid': s.burst('lead', chest(n.who), Math.min(10, 2 + n.count), 1.4, 0.7, 0.8); break;
      case 'lead-fell': s.burst('chip', n.at, 5, 1.8, 0.4); break;
      case 'crashed': s.burst('chip', n.at, 11, 5, 0.9, 2.2); s.burst('dust', n.at, 5, 3, 0.9, 2.4); break;
      case 'carried-off': u.tell(say('carried-off'), 3); break;
      case 'set-down': s.burst('lead', chest(n.who), 7, 1.6, 0.6, 0.8); break;
      case 'parried': s.flash(n.at, 2.2); s.burst('spark', n.at, 12, 5, 0.4, 0.6, drives(h, n.by), 150); s.nudge(n.by, drives(h, n.by), f.turned * gives(n.by), 7); u.learned('try-guard'); u.learned('try-parry'); break;
      case 'riposte': case 'backstab': { const q = chips(h, n.who, n.at, drives(h, n.who)); s.flash(q.at, 2); s.burst('chip', q.at, f.end.chips, f.speed, 0.6, f.size, q.to, f.fan * q.fan); } if (f.dust) s.burst('dust', feet(n.who), f.dust, 1.6, 0.6); if (n.who.stance !== 'dead') s.nudge(n.who, drives(h, n.who), f.end.lean * gives(n.who), f.back); break;
      case 'opened-up': s.burst('spark', chest(n.who), 8, 3, 0.5); break;
      // A wall answers in ink and dust, not in light: whoever strikes along a wall would see it glitter at every blow.
      case 'scraped': s.burst('chip', n.at, 5, 2.4, 0.4, 1.1); s.burst('dust', n.at, 2, 0.5, 0.5, 1); break;
      // Who climbed out without the hook has no other weapon and does not know that it lies there.
      case 'no-weapon': { const none = w.here === 'gate' && !w.did('gate-hook') && !Object.keys(w.deeds.bag).some((k) => w.deeds.bag[k] && gear.slotOf(k) === 'right'); u.tell(say(none ? 'no-weapon-pit' : 'no-weapon'), none ? 3.4 : 2.2); break; }
      case 'clang': if (n.at) { s.burst('chip', n.at, 7, 3, 0.45, 1.3); s.burst('dust', n.at, 3, 0.6, 0.6, 1.2); } break;
      case 'bounced': if (n.at) s.burst('spark', n.at, 4, 3, 0.3); break;
      case 'shed': s.burst('lead', chest(n.who), 10, 3, 0.9, 1.4); break;
      case 'died':
        if (n.who === h) { u.big('dead', 3.6, 20, 0.3); this.target = null; fell(w.deeds, n.by?.sort ?? 'fall'); } else if (n.who.sort !== 'shadow') { s.burst('dust', feet(n.who), 6, 1.4, 0.8, 1.4); }
        if (n.who !== h && !w.dead) this.save();
        break;
      case 'landed': if (n.deep > 2) s.landed(n.who); s.burst('dust', feet(n.who), 5, 1.4, 0.5); break;
      case 'weight': s.burst('lead', chest(h), 4, 0.8, 0.5, 0.6); if (u.learned('first-weight') && w.deeds.lit.length < 2) u.tell(say('first-weight'), 3.6); break;
      case 'dropped': this.scene.drops(); break;
      case 'lost-weight': u.tell(say('lost', n.count), 3.2); break;
      case 'picked-up': this.took = true; u.tell(say('regained'), 2.6); s.burst('lead', chest(h), 12, 1.8, 0.8); s.shows('take'); this.save(); break;
      case 'laid-down': this.grasp.lays(); s.shows('lay'); laid(w.deeds, n.count, gear.levelPrice(w.deeds)); u.learned('try-lay'); this.lighter(); u.tell(say('laid', n.count)); this.save(); break;
      case 'passed': this.eye.pass(n.from, n.at, n.turn); this.target = null; break;
      case 'lit': this.grasp.lights(n.rest); s.shows('kindle'); lucky(w.deeds); if (!gear.flask(w.deeds)) { this.receives(n.rest); this.save(); } else { u.big('lit', 2.8, 170); this.aside(this.guide.lit(w.deeds)); this.save(); } break;
      case 'flask-given': s.guide.does('raise'); if (w.guest) this.grasp.faces({ x: w.guest[0], y: w.guest[1], z: w.guest[2] }); s.shows('receive', 0, true); u.got('flask', name('flask')); this.ctx.input.controls(this.buttons()); break;
      case 'flask-raised': s.guide.does('nod'); s.burst('lead', chest(h), 6, 1, 0.6, 0.6); break;
      case 'arrived': s.guide.does('raise'); break;
      case 'caught': s.drag(n.by.sort === 'hookarm' || n.by.sort === 'unsettled'); break;
      case 'woke': s.shows('wake'); this.aside([...this.guide.woke(w.deeds), ...(w.deeds.drop && u.learned('first-heap') ? [this.guide.lies] : [])]); this.save(); break;
      case 'rested': s.seat(); s.guide.does('nod'); this.target = null; this.halt(); roll(w.deeds); this.save(); { const rest = (): void => menu.rest(this.s, w, this.t, this.doings()); void this.settle(() => { const lands = this.known.map((q) => q.id); if (due(w.deeds, lands)) ending(this.s, w.deeds, lands, () => { this.save(); rest(); }); else rest(); }); } break;
      case 'opened': { const l = w.areas.flatMap((a) => a.links).find((q) => q.id === n.id); if (l?.alone) { this.sinks = { link: l, t: 0 }; this.target = null; this.save(); break; } } const door = w.areas.flatMap((a) => a.doors).find((d) => d.id === n.id); if (door) s.shows(door.side ? 'push' : 'shove'); this.save(); break;
      case 'locked': { s.shows('try'); const key = w.areas.flatMap((a) => a.doors).find((d) => d.id === n.id)?.key; u.tell(key ? `${say('locked')}  ${say('key', name(key))}` : say('locked')); break; }
      case 'slow': s.shows('push'); break;
      case 'other-side': { const l = w.areas.flatMap((a) => a.links).find((q) => q.id === n.id); if (!l) s.shows('try'); u.tell(say(l ? `other-${l.kind}` : n.t)); break; }
      case 'moved': { const l = w.areas.flatMap((a) => a.links).find((q) => q.id === n.id); if (l && h.way === 'ground' && roped(l)) s.shows('haul'); break; }
      case 'too-light': case 'too-heavy': u.tell(say(n.t)); break;
      case 'sunk-in': { const h = this.world.hero; for (const [x, z] of [[2.5, 1], [-2, 2.5], [-1.5, -3], [3, -2.5], [0, 5], [-5, 0]]) { const at = { x: h.x + x, y: h.y, z: h.z + z }; s.burst('chip', at, 5, 3.4, 1, 2); s.burst('dust', at, 2, 1.6, 0.9, 2.2); } break; }
      case 'broke': s.burst('chip', n.at, 11, 3, 0.8, 1.6); s.burst('dust', n.at, 5, 1.6, 0.7, 1.4); break;
      case 'beat': s.burst('lead', chest(h), 2 + n.row, 1.4, 0.4, 0.5); break;
      case 'shattered': s.burst('spark', n.at, 10, 5, 0.5, 0.7); break;
      case 'burst': s.burst('dust', n.at, 5, 1.8, 0.9, 1.3); break;
      case 'found': {
        { const up = this.grasp.took(w); s.shows(up === null ? 'receive' : 'take', up ?? 0); }
        if (n.item === 'crumb' || n.item === 'pillow') { if (n.item === 'crumb') u.teach('try-toss'); u.counted(); this.ctx.input.controls(this.buttons()); }
        u.got(n.item, name(n.item) + (n.count > 1 ? ' × ' + n.count : ''));
        // An empty hand takes it at once.
        const slot = gear.slotOf(n.item), both = gear.tables().weapons[w.deeds.worn.right ?? '']?.both;
        if (slot && !w.deeds.worn[slot] && !(slot === 'left' && both)) { w.deeds = gear.wear(w.deeds, slot, n.item); w.changed(); if (slot === 'left' && gear.tables().shields[n.item] && u.learned('first-shield')) u.after(say('first-shield'), 3.6); }
        this.save(); break;
      }
      case 'sat': this.save(); break;
      case 'lifted': s.lift = new LiftDown(w.hero, n.who); this.target = null; u.quiet(); break;
      case 'read': { this.read.add(n.id); const p = this.t.places[n.id]?.text; if (p) { this.halt(); menu.reading(this.s, this.s.pick(p), this.go); } break; }
      case 'talk': this.listen(n.who); break;
      case 'room': this.target ??= n.boss; break;
      case 'won': lucky(w.deeds); if (n.boss.sort !== 'shadow') u.big('won', 4, 150); this.target = null; this.save(); break;
      case 'area': { const place = menu.placed(this.s, this.t, 'area-' + n.id); if (place) u.enter(n.id, place); break; }
      default: break;
    }
  }
}

/** While the title is up: what the play begins with is sent for, so that it is there when the button is pressed. Nothing waits for it, and what does not come is fetched again by the play itself. */
export async function ahead(ctx: Ctx, there: () => boolean, anew = false, far: (share: number) => void = () => undefined): Promise<void> {
  try {
    const c = ctx.content, kept = anew ? null : ctx.save.get<Deeds | null>('deeds', null), old = kept && typeof kept === 'object' && (!kept.at || Array.isArray(kept.at)) ? kept : null, place = old ? (old.at ? old.area : old.restArea) : '', i = Math.max(0, Array.from({ length: c.count('areas') }, (_, n) => c.info<Known>('areas', n)?.id).indexOf(place));
    const a = asOf(await c.get<Area>('areas', i), nowOf({ ...fresh(''), ...old })), rest = a.rests.find((r) => r.id === old?.rest) ?? a.rests[0], at = old ? old.at ?? rest?.at : a.start ?? rest?.at; if (!there()) return;
    const { worn } = old ?? (await c.get<gear.GearTables>('gear')).start;
    const files = [...new Set([...ALWAYS, ...needs(a, flatGround(ctx)).filter(soundless), ...(at ? first([a], { x: at[0], y: at[1], z: at[2] }, worn) : []), ...movesOf(worn.right)])];
    // How much of it is there, by a rough guess at how large each file is: he himself is by far the largest.
    const size = (n: string): number => (n === 'hero' ? 160 : /^p-|-far$/.test(n) ? 1 : 12), all = files.reduce((n, f) => n + size(f), 0); let got = 0;
    await Promise.all(files.map((n) => ctx.load([n]).then(() => { got += size(n); far(got / all); })));
  } catch (e) { console.warn('ahead', e); /* without the net the play says so */ }
}

let play: Play | null = null;
/** He has been told that this browser keeps nothing. */
let told = false;
export function playScene(): SceneDef {
  return {
    async enter(ctx, data) {
      probe?.save(ctx); holds(ctx); play = null; const c = ctx.content;
      const all = parts({ gear: await c.get<gear.GearTables>('gear'), blows: await c.get<gear.BlowTables>('blows'), foes: await c.get<Tables['foes']>('foes') });
      const old = (data as { fresh?: boolean } | undefined)?.fresh ? null : mended(ctx.save.get<unknown>('deeds', null)); // After the numbers of the gear are known.
      const texts = { items: await c.get<menu.Texts['items']>('items'), places: await c.get<menu.Texts['places']>('places') };
      const people = await c.get<People>('people'), folk = new Folk(people), guide = new Guide(await c.get<GuideWords>('guide'));
      const known = Array.from({ length: c.count('areas') }, (_, i): Known => c.info<Known>('areas', i) ?? { id: '', next: [], rests: [] });
      const deeds: Deeds = old ?? { ...fresh(''), ...gear.freshGear(), flask: null };
      // What is swung with both hands now was carried with a shield in older games.
      if (gear.tables().weapons[deeds.worn.right ?? '']?.both && deeds.worn.left) { deeds.worn = { ...deeds.worn }; delete deeds.worn.left; }
      // The one he stands in and the one he would wake in.
      const need = new Set([deeds.at ? deeds.area : deeds.restArea, deeds.restArea].map((id) => Math.max(0, known.findIndex((q) => q.id === id)))), raw: Area[] = [], now = nowOf(deeds);
      for (const i of need) raw.push(await c.get<Area>('areas', i)); const areas = raw.map((a) => asOf(a, now));
      // What an earlier play has left behind goes first.
      const world = new World(all, areas, deeds), files = [...ALWAYS, ...areas.flatMap((q) => needs(q, flatGround(ctx))), ...first(areas, world.hero, deeds.worn), ...movesOf(deeds.worn.right)], heard = files.filter((n) => !soundless(n)); ctx.release([...LATER, ...VOICED, ...Object.keys(UI_LATER)].filter((n) => !files.includes(n))); await ctx.load(files.filter(soundless));
      play = new Play(ctx, world, texts, known, folk, guide, raw, now); play.voices = new Voices(people.voices, people.later); play.start(); { const { scene } = play; void ctx.load(heard).then(() => ctx.load(PLAIN)).then(() => scene.learn()); }
    },
    update(_ctx, dt) { play?.update(dt); },
    leave() { play?.stop(); play = null; },
  };
}
