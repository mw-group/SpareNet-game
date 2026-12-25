// The climb as it is seen and steered: draws the room arena.ts works out, the slate with the question, hearts and map,
// opens the pages and carries the player from room to room and floor to floor.
import type { Actor, Color, Ctx } from '../../../engine/api/core';
import { Arena, DOORS, GAP, type Foe, type Gear, type Happening, type Thing } from './arena';
import { kindOf, ofGrade } from './asks';
import { BACK, buildFloor, Tutor, WEAPONS, type Floor, type FloorPlan, type Notes, type Way, type WeaponId } from './dungeon';
import { Formula } from './formula';
import { depth, ease, Fig, fold, H, has as IMG, HIDDEN, LAYER, Page, PAL, sfx, sk, sparks, W } from './kit';
import { dice } from './maths';
import { askSheet, bookSheet, explain, pauseSheet, prizeSheet, storySheet, write } from './sheets';
import { say, T, WEAPON_NAMES, type Lang } from './words';

/** A climb as it is kept between rooms. */
export interface Kept { gear: Gear; notes: Notes; seed: number; done: number[]; seen: number[]; at: number; from: Way | null; time: number; falls: number; told: number }
export interface Result { won: boolean; score: number; right: number; learnt: number; time: number; falls: number; grade: number; mode: string; /** The floor it ended on, from 0. */ floor: number }
export const RUN_KEY = 'sumlight.run';
export const yearName = (grade: number, lang: Lang): string => (grade < 7 ? say(T.yearP, lang, grade) : grade < 10 ? say(T.yearL, lang, grade - 6) : say(T.yearU, lang, grade - 9));

const SLATE = { y: 338, w: 524, h: 178 }, INKS = ['#6a4aa8', '#8a5ac8', '#4a2f7a'], LIGHT = ['#fff6df', '#ffcf6b', '#ff9a4a'];
const WALLS: Color[] = ['#5a4038', '#24474c', '#33513c', '#4a3036', '#2a2f5a'], TILES: [Color, Color][] = [['#8a6a50', '#94735a'], ['#3a6468', '#416e72'], ['#56785a', '#5e8262'], ['#5a4a50', '#645258'], ['#39407a', '#404886']];
const HAND: Record<WeaponId, number> = { pointer: 34, ruler: 48, chalk: 22, square: 24, fan: 34, compass: 52, abacus: 30, nib: 48 };

interface FoeView { fig: Fig; shade: Actor; bar: [Actor, Actor] | null; mark: Actor | null; tag: Fig | null }

export class Climb {
  private arena!: Arena; private floor!: Floor; private tutor: Tutor;
  private page: Page | null = null; private busy = 0.4; private clock = 0;
  /** Everything that belongs to the room and goes with it. */
  private room: { kill(): void }[] = [];
  private foes = new Map<number, FoeView>(); private shots = new Map<number, Fig>(); private bolts = new Map<number, Fig>(); private drops = new Map<number, Fig>(); private pots = new Map<number, Fig>(); private crates = new Map<number, Fig>(); private glows = new Map<number, { fig: Fig; light: Fig; k: number }>();
  private things = new Map<number, { fig: Fig; tag: Formula | null; plate: Actor | null; lit: boolean }>();
  private doors: { way: Way; fig: Fig; open: boolean }[] = [];
  private slate: { kill(): void }[] = []; private map: { kill(): void }[] = []; private rows: Fig[] = [];
  private hero: { body: Fig; back: Fig; legs: Fig[]; arms: Fig[]; tool: Fig; shade: Actor }; private stride = 0; private swing: { t: number; long: number; angle: number; dir: number } | null = null; private hop: { t: number; from: number; to: number; ok: boolean } | null = null;
  private hearts: { on: Fig; off: Fig; half: Actor }[] = []; private score: Actor; private shownScore = -1; private shownHp = -1; private shownFull = -1;
  private dark: Actor; private veil: Actor; private glow: Actor; private halo: Fig[]; private touch: Fig[]; private badge: { box: Actor; word: Actor }; private hint: Actor; private hintWait = 0; private ring: Actor;
  private pad: { id: number; x: number; y: number; t: number; far: boolean } | null = null; private base: Actor; private knob: Actor; private use = false;
  private rings: Actor[] = []; private aims: Actor[] = []; private streaks: { a: Actor; t: number; long: number }[] = [];

  constructor(private ctx: Ctx, private lang: Lang, readonly kept: Kept, private plan: FloorPlan, private finish: (r: Result) => void, private leave: () => void) {
    const w = ctx.world, disc = (radius: number, color: Color, layer: number): Actor => w.spawn({ x: HIDDEN, y: 0, shape: { kind: 'circle', radius, color }, layer });
    this.tutor = new Tutor(kept.notes, dice(kept.seed + kept.notes.asked * 31 + 7));
    this.halo = [new Fig(ctx, 'soft', LAYER.dark + 0.1, 1.25).alpha(0.34)];
    this.touch = [new Fig(ctx, 'soft', LAYER.dark + 0.12, 1), new Fig(ctx, 'soft', LAYER.air - 1, 1)];
    this.hero = { shade: disc(21, '#0e0b2266', LAYER.shadow), legs: [new Fig(ctx, 'heroLeg', 10), new Fig(ctx, 'heroLeg', 10)], body: new Fig(ctx, 'heroBody', 10), back: new Fig(ctx, 'heroBack', 10), arms: [new Fig(ctx, 'heroArm', 10), new Fig(ctx, 'heroArm', 10)], tool: new Fig(ctx, 'w-' + kept.gear.weapon, 10) };
    this.dark = w.spawn({ x: 0, y: -90, shape: { kind: 'rect', width: W * 1.1, height: 760, color: '#14102c' }, layer: LAYER.dark }); this.dark.alpha = 0;
    this.glow = disc(30, '#ffe9a0', LAYER.mark + 1); this.glow.visible = false;
    this.ring = disc(44, '#ffe08a66', LAYER.shadow + 0.2); this.ring.visible = false;
    this.veil = w.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 1.6, height: H * 1.4, color: '#0e0b22' }, layer: LAYER.shade - 1 });
    // What stays on the screen all the time.
    w.spawn({ x: 0, y: 366, shape: { kind: 'rect', width: W * 1.3, height: 240, color: '#1c1838' }, layer: LAYER.hud - 2 });
    w.spawn({ x: 0, y: -462, shape: { kind: 'rect', width: W * 1.3, height: 60, color: '#1c1838' }, layer: LAYER.hud - 2 });
    sk.panel({ x: 0, y: SLATE.y, width: SLATE.w, height: SLATE.h, style: 'slate', layer: LAYER.hud - 1 });
    this.score = w.spawn({ x: 180, y: 453, text: { text: '0', size: 20, color: PAL.gold, font: 'text', align: 'right', bold: true }, layer: LAYER.hud });
    const stop = sk.panel({ x: 240, y: 453, width: 48, height: 44, style: 'side', layer: LAYER.hud });
    for (const x of [-6, 6]) w.spawn({ x: 240 + x, y: 454, shape: { kind: 'rect', width: 5, height: 18, color: PAL.cream, radius: 2 }, layer: LAYER.hud + 1 });
    stop.onTap(() => this.rest());
    this.badge = { box: sk.panel({ x: HIDDEN, y: 0, width: 96, height: 36, style: 'pill', layer: LAYER.tag + 1 }), word: w.spawn({ x: HIDDEN, y: 0, text: { text: say(T.use, lang), size: 20, color: PAL.gold, font: 'text', bold: true }, layer: LAYER.tag + 2 }) };
    this.hint = w.spawn({ x: 0, y: -452, text: { text: ' ', size: 23, color: PAL.cream, font: 'text', align: 'center' }, layer: LAYER.hud });
    this.base = disc(52, '#ffffff1c', LAYER.top); this.knob = disc(24, '#ffffff40', LAYER.top + 1);
    for (let i = 0; i < 3; i++) this.rings.push(disc(100, '#8a5ac855', LAYER.shadow + 0.3));
    for (let i = 0; i < 4; i++) this.aims.push(w.spawn({ x: HIDDEN, y: 0, shape: { kind: 'rect', width: 100, height: 26, color: '#ff8a7a44', radius: 13 }, layer: LAYER.shadow + 0.3 }));
    this.enterFloor(false);
  }

  // ───────── Rooms ─────────

  private get gear(): Gear { return this.kept.gear; }
  private enterFloor(fresh: boolean): void {
    const { kept } = this;
    if (fresh) { kept.done = []; kept.seen = []; kept.at = 0; kept.from = null; }
    const owned = fresh || !kept.done.length ? [...this.gear.owned] : this.gear.owned.slice();
    if (fresh || !this.ownedAt) this.ownedAt = (this.ctx.save.get<WeaponId[] | null>('sumlight.owned', null) && !fresh ? this.ctx.save.get<WeaponId[]>('sumlight.owned', owned) : owned);
    this.ctx.save.set('sumlight.owned', this.ownedAt);
    // The same seed and the same tools at the foot of the stairs always give the same floor.
    this.floor = buildFloor(this.gear.floor, this.plan, kept.seed, this.ownedAt);
    this.ctx.audio.music('floor' + this.gear.floor, { volume: 0.45 });
    if (kept.told <= this.gear.floor) this.open(storySheet(this.ctx, this.lang, this.gear.floor, `${say(T.floorNo, this.lang, this.gear.floor + 1)}  ${say(T['floor' + this.gear.floor] as [string, string, string], this.lang)}`, () => { kept.told = this.gear.floor + 1; this.close(); }));
    this.enter();
  }
  private ownedAt: WeaponId[] | null = null;

  private enter(): void {
    const { ctx, kept, gear } = this, w = ctx.world, room = this.floor.rooms[kept.at], done = kept.done.includes(kept.at);
    for (const m of [this.foes, this.shots, this.bolts, this.drops, this.pots, this.crates, this.glows, this.things]) m.clear();
    for (const a of this.room) a.kill();
    this.room = []; this.doors = []; this.rows = [];
    if (!kept.seen.includes(kept.at)) kept.seen.push(kept.at);
    ctx.save.set(RUN_KEY, kept);
    if (room.kind === 'boss' && done) room.exits.up = -1;
    this.arena = new Arena(room, gear, this.tutor, kept.from, done);
    const keep = <A extends { kill(): void }>(a: A): A => { this.room.push(a); return a; }, f = gear.floor, tile = 'floor' + f;
    // Floor and walls.
    if (IMG(tile)) for (let i = -1; i <= 1; i++) for (let k = -1; k <= 1; k++) keep(new Fig(ctx, tile, LAYER.floor).put(i * 255, -96 + k * 255));
    else { keep(w.spawn({ x: 0, y: -96, shape: { kind: 'rect', width: W * 1.1, height: 720, color: TILES[f][0] }, layer: LAYER.floor })); for (let i = 0; i < 6; i++) for (let k = 0; k < 9; k++) if ((i + k) % 2) keep(w.spawn({ x: -205 + i * 82, y: 206 - k * 80, shape: { kind: 'rect', width: 80, height: 78, color: TILES[f][1], radius: 6 }, layer: LAYER.floor + 0.1 })); }
    keep(w.spawn({ x: -253, y: -96, shape: { kind: 'rect', width: 44, height: 720, color: WALLS[f] }, layer: LAYER.floor + 1 }));
    keep(w.spawn({ x: 253, y: -96, shape: { kind: 'rect', width: 44, height: 720, color: WALLS[f] }, layer: LAYER.floor + 1 }));
    if (IMG('wall')) for (const x of [-254, 254]) for (const y of [120, -136, -392]) keep(new Fig(ctx, 'wall', LAYER.floor + 1).put(x, y, 1, 1, 0.62, x < 0 ? -90 : 90));
    if (IMG('wall')) for (const x of [-256, 0, 256]) keep(new Fig(ctx, 'wall', LAYER.floor + 1).put(x, 232)); else keep(w.spawn({ x: 0, y: 236, shape: { kind: 'rect', width: W * 1.1, height: 56, color: WALLS[f] }, layer: LAYER.floor + 1 }));
    keep(w.spawn({ x: 0, y: -434, shape: { kind: 'rect', width: W * 1.1, height: 26, color: WALLS[f] }, layer: LAYER.wall }));
    if (room.kind !== 'bridge') { const d = dice(room.seed + 3); for (let i = 0; i < 3; i++) keep(new Fig(ctx, 'deco' + f, LAYER.floor + 0.5, 0.8 + d.next() * 0.5).put(d.int(-140, 140), 130 - i * 190 - d.int(0, 60), d.chance(0.5) ? 1 : -1).alpha(0.62)); }
    if (room.kind === 'bridge') {
      const y = (GAP.top + GAP.bottom) / 2, h = GAP.top - GAP.bottom;
      keep(w.spawn({ x: 0, y, shape: { kind: 'rect', width: 462, height: h, color: '#0e0b22' }, layer: LAYER.mark }));
      if (IMG('pit')) keep(new Fig(ctx, 'pit', LAYER.mark + 0.2).put(0, y)); else for (let i = 0; i < 5; i++) { const a = keep(w.spawn({ x: -180 + i * 90, y: y - 90 + (i % 3) * 80, shape: { kind: 'circle', radius: 26, color: '#3a2a6a' }, layer: LAYER.mark + 0.1 })); a.scaleY = 0.45; }
    }
    for (const [x, y, r] of this.arena.pillars) { const a = keep(w.spawn({ x, y: y - r * 0.5, shape: { kind: 'circle', radius: r * 1.15, color: '#0e0b2255' }, layer: LAYER.shadow })); a.scaleY = 0.6; keep(new Fig(ctx, 'pillar', depth(y), r / 36).put(x, y + r * 0.7)); }
    for (const way of Object.keys(room.exits) as Way[]) this.addDoor(way);
    this.stale = false;
    this.dark.alpha = this.arena.open ? 0 : room.kind === 'start' ? 0.6 : 0.4;
    if (room.kind === 'start') { this.lamp = keep(new Fig(ctx, 'soft', LAYER.dark + 0.2, 1).put(0, 6).alpha(0)); this.core = keep(new Fig(ctx, 'soft', LAYER.air - 1, 0.7).put(0, 0).alpha(0)); } this.warm = done ? 1 : -1;
    this.kept.from = null; this.goal = null;
    this.drawBoard(); this.drawMap(); this.dressHero();
    this.veil.alpha = 1; this.veil.visible = true; this.busy = 0.3;
    void this.veil.tween({ alpha: 0 }, 0.28);
    if (room.kind === 'boss' && !done) { sfx(ctx, 'bossIn'); ctx.audio.music('boss', { volume: 0.5 }); this.shout(say(T['boss' + f] as [string, string, string], this.lang), 0, -40, 50, 1.6); }
    const lamp = room.kind === 'start' && f === 0, { device } = ctx.input, of = (t: [string, string, string]): string => say(t, this.lang).split('|')[['touch', 'keys', 'pad'].indexOf(device)];
    this.teach = lamp && !done ? { walk: of(T.hintMove), pick: of(T.hintStone) } : null;
    this.tell(lamp ? done ? '' : of(T.hintMove) : f === 0 && room.kind === 'fight' && !done ? (kept.at === 1 ? say(T.hintFight, this.lang, say(WEAPON_NAMES[gear.weapon][0], this.lang)) : of(T.hintDodge)) : this.arena.board ? (kept.at < 3 ? of(T.hintUse) : say(T.hintStill, this.lang)) : '', 7);
  }
  private addDoor(way: Way): void {
    const d = DOORS[way], open = this.arena.open, side = way === 'left' || way === 'right', fig = new Fig(this.ctx, open ? 'doorOpen' : 'doorShut', way === 'down' ? LAYER.wall + 0.5 : LAYER.floor + 2);
    this.place(way, fig, d.x, d.y, side);
    this.doors.push({ way, fig, open });
    this.room.push({ kill: () => this.doors.forEach((q) => q.fig.kill()) });
  }
  private place(way: Way, fig: Fig, x: number, y: number, side: boolean): void { fig.put(side ? x + Math.sign(x) * 12 : x, way === 'up' ? y : way === 'down' ? y - 14 : y, 1, side ? 0.9 : 1, way === 'down' ? 0.45 : side ? 0.72 : 0.9, way === 'left' ? 90 : way === 'right' ? -90 : 0); }

  private drawMap(): void {
    const { ctx, kept } = this, w = ctx.world;
    for (const a of this.map) a.kill();
    this.map = [];
    if (this.arena.board) return;
    for (const a of this.slate) a.kill();
    this.slate = [];
    const { rooms } = this.floor, known = rooms.filter((r) => kept.seen.includes(r.id) || Object.values(r.exits).some((id) => id >= 0 && kept.seen.includes(id))), xs = known.map((r) => r.x), ys = known.map((r) => r.y), sx = 34, sy = 21, cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2, k = Math.min(1, 128 / ((Math.max(...ys) - Math.min(...ys)) * sy + 16));
    const at = (x: number, y: number): [number, number] => [160 + (x - cx) * sx * k, SLATE.y + (y - cy) * sy * k];
    const add = (x: number, y: number, width: number, height: number, color: Color, up: number): void => { this.map.push(w.spawn({ x, y, shape: { kind: 'rect', width: width * k, height: height * k, color, radius: 3 }, layer: LAYER.hud + up })); };
    for (const r of known) {
      const [x, y] = at(r.x, r.y), seen = kept.seen.includes(r.id), here = r.id === kept.at;
      for (const id of Object.values(r.exits)) { const o = rooms[id]; if (!o || o.id < r.id || !known.includes(o)) continue; const [ox, oy] = at(o.x, o.y); add((x + ox) / 2, (y + oy) / 2, Math.max(3, Math.abs(ox - x) / k), Math.max(3, Math.abs(oy - y) / k), '#8aa8a4', 0); }
      add(x, y, here ? 28 : 24, here ? 18 : 15, here ? PAL.gold : r.kind === 'boss' ? '#c2566a' : kept.done.includes(r.id) || ['start', 'spring'].includes(r.kind) && seen ? '#8fc4a0' : seen ? '#d8d0b8' : '#547a7c', 0.1);
      if (r.kind === 'chest' && !kept.done.includes(r.id)) add(x, y, 8, 7, '#a5713f', 0.2);
    }
    const name = (y: number, s: string, size: number, color: Color): void => { const a = w.spawn({ x: -110, y, text: { text: s, size, color, font: 'text', align: 'center', bold: true }, layer: LAYER.hud }); a.scaleX = a.scaleY = Math.min(1, 270 / a.width); this.map.push(a); };
    name(SLATE.y + 34, say(T.floorNo, this.lang, this.gear.floor + 1), 21, '#a8c8c0'); name(SLATE.y, say(T['floor' + this.gear.floor] as [string, string, string], this.lang), 30, PAL.cream);
    const room = rooms[kept.at], line = room.kind === 'chest' && !kept.done.includes(kept.at) ? say(T.nowChest, this.lang) : `${yearName(kept.notes.grade, this.lang)}  ${say(T[this.gear.mode], this.lang)}`;
    const a = w.spawn({ x: -110, y: SLATE.y - 44, text: { text: fold(line, 17, 286), size: 17, color: '#a8c8c0', font: 'text', align: 'center', width: 286 }, layer: LAYER.hud }); this.map.push(a);
  }
  /** Writes on the slate what this room asks. */
  private drawBoard(): void {
    for (const a of this.slate) a.kill();
    this.slate = [];
    const b = this.arena.board, { lang } = this;
    if (!b) { this.drawMap(); return; }
    for (const a of this.map) a.kill();
    this.map = [];
    const p = new Page(this.ctx, lang, LAYER.hud - LAYER.shade);
    this.slate.push(p);
    if (b.ask) { write(p, b.ask, 0, SLATE.y, SLATE.w - 60, SLATE.h - 34, PAL.cream); return; }
    const title = this.arena.room.kind === 'bridge' ? say(T.askBridge, lang, b.want!) : b.sort ? say(T.askLamps, lang) : say(T.askWeights, lang, b.want!);
    p.flow(0, SLATE.y + 36, title, 25, PAL.cream, 460, { bold: true });
    if (b.sort) p.formula('_<_<_<_', 0, SLATE.y - 30, 44, 460, 70, PAL.cream);
    else if (this.arena.room.kind === 'bridge') p.formula(`_=${b.want}`, 0, SLATE.y - 30, 54, 460, 70, PAL.cream);
    else { const on = (b.sum ?? '').split('|').filter(Boolean).map((f) => (/[-+*:]/.test(f) ? `(${f})` : f)); p.formula(`${[...on, '_'].join('+')}=${b.want}`, 0, SLATE.y - 32, 46, 460, 72, PAL.cream); }
  }

  // ───────── Pages over the game ─────────

  private open(p: Page): void { if (this.page !== p) this.page?.kill(); this.page = p; this.pad = null; }
  private stale = false;
  /** The first room says what to do until its lamp is lit. */
  private teach: { walk: string; pick: string } | null = null; private touched: unknown = null;
  private close(): void { this.page = null; this.ctx.platform.mayLeave(false); this.busy = 0.12; this.shownHp = -1; if (this.stale) { this.stale = false; this.drawBoard(); } }
  rest(): void {
    if (this.page || this.busy > 0.2) return;
    const book = (): void => this.open(bookSheet(this.ctx, this.lang, this.kept.notes, ofGrade(this.kept.notes.grade).map((k) => k.id), yearName(this.kept.notes.grade, this.lang), again));
    const again = (): void => this.open(pauseSheet(this.ctx, this.lang, this.gear, () => { this.dressHero(); again(); }, () => this.close(), book, () => this.leave()));
    again(); this.ctx.platform.mayLeave(true);
  }

  private shout(text: string, x: number, y: number, size: number, long = 1, color: Color = PAL.gold): void {
    const a = this.ctx.world.spawn({ x, y, text: { text, size, color, font: 'title', align: 'center', outline: { color: '#1c1838', width: Math.max(4, size * 0.16) } }, layer: LAYER.tag + 3 }), k = Math.min(1, 500 / a.width);
    this.room.push(a);
    a.scaleX = a.scaleY = k * 0.6;
    void a.tween({ scaleX: k, scaleY: k }, 0.18, 'back');
    this.ctx.time.after(long, () => { if (a.alive) void a.tween({ alpha: 0, y: a.y + 18 }, 0.35).then(() => a.kill()); });
  }
  private sign: Actor | null = null;
  private tell(text: string, long: number): void {
    // In the first room the words stand on a plate next to him, later in the strip below.
    this.sign?.kill(); this.sign = null; this.hint.kill();
    // Made anew, because the width of a changed text is known only a frame later.
    this.hint = this.ctx.world.spawn({ x: 0, y: this.teach ? -262 : -452, text: { text: text || ' ', size: 23, color: PAL.cream, font: 'text', align: 'center' }, layer: this.teach ? LAYER.tag + 3 : LAYER.hud }); this.hint.scaleX = this.hint.scaleY = Math.min(1, 510 / Math.max(1, this.hint.width)); this.hint.alpha = 1; this.hintWait = text ? long : 0;
    if (this.teach && text) this.sign = sk.panel({ x: 0, y: this.hint.y, width: Math.min(526, this.hint.width * this.hint.scaleX + 40), height: 50, style: 'pill', layer: LAYER.tag + 2 });
  }

  private react(h: Happening): void {
    const { ctx, lang, arena } = this;
    switch (h.e) {
      case 'swing': {
        const w = WEAPONS[h.weapon];
        this.swing = { t: 0, long: w.way === 'swing' ? 0.24 : 0.16, angle: h.angle, dir: this.swing && this.swing.dir > 0 ? -1 : 1 };
        sfx(ctx, w.way === 'swing' ? 'swing' : 'throw');
        if (w.way === 'swing') this.sweep(h.x, h.y + 6, h.angle, w.arc, w.reach);
        if (w.way === 'line') { const r = (h.angle * Math.PI) / 180, a = ctx.world.spawn({ x: h.x + (Math.cos(r) * w.reach) / 2, y: h.y + 6 + (Math.sin(r) * w.reach) / 2, shape: { kind: 'rect', width: w.reach, height: 12, color: '#ffe9a0', radius: 6 }, layer: LAYER.air }); a.angle = h.angle; this.streaks.push({ a, t: 0, long: 0.25 }); }
        break;
      }
      case 'hit': { sfx(ctx, 'hit'); sparks.burst('hit', h.x, h.y, { scale: 0.55, color: LIGHT, amount: 0.6 }); this.number(String(h.hurt), h.x, h.y + h.foe.r); break; }
      case 'clink': sfx(ctx, 'clink'); sparks.burst('sparks', h.x, h.y, { scale: 0.4, amount: 0.4, color: ['#ffffff', '#c9d0e0'] }); break;
      case 'die': sfx(ctx, h.foe.kind === 'boss' ? 'bossDown' : 'pop'); sparks.burst('splash', h.foe.x, h.foe.y, { color: INKS, scale: h.foe.kind === 'boss' ? 2.2 : 0.9, glow: false }); if (h.foe.kind === 'boss') sparks.burst('win', 0, 0, { color: LIGHT }); break;
      case 'spawn': sfx(ctx, 'spawn'); sparks.burst('smoke', h.foe.x, h.foe.y - h.foe.r * 0.5, { color: INKS, scale: 0.7, amount: 0.6, glow: false }); break;
      case 'land': sfx(ctx, 'land'); sparks.burst('dust', h.x, h.y - 10, { scale: h.r ? 1.5 : 0.8 }); break;
      case 'ouch': sfx(ctx, 'ouch'); sparks.burst('splash', h.x, h.y, { color: ['#e2574c', '#ff9a8a'], scale: 0.6, amount: 0.7, glow: false }); break;
      case 'down': this.fall(); break;
      case 'dodge': sfx(ctx, 'dodge'); sparks.burst('dust', arena.x, arena.y - 16, { scale: 0.7, amount: 0.7 }); break;
      case 'shoot': sfx(ctx, 'shoot'); break;
      case 'pot': sfx(ctx, 'pot'); sparks.burst('smoke', h.x, h.y, { color: ['#2f6a6a', '#5a9a94'], scale: 0.6, amount: 0.7, glow: false }); break;
      case 'take': sfx(ctx, h.kind === 'half' ? 'heal' : 'spark'); sparks.burst('pickup', h.x, h.y, { scale: 0.5, color: h.kind === 'half' ? ['#ff9a8a', '#ff6a5a'] : LIGHT }); break;
      // After a slip the old question stays on the slate until it is explained.
      case 'board': if (this.wait) this.stale = true; else this.drawBoard(); break;
      case 'glow': sfx(ctx, 'spark'); sparks.burst('pickup', h.x, h.y + 10, { scale: 0.35, amount: 0.5, color: LIGHT }); break;
      // The best moment of the game: warm light flows out of the great lamp and fills the room.
      case 'lamp': this.warm = 0; sfx(ctx, 'light'); sparks.burst('win', h.thing.x, h.thing.y + 30, { color: LIGHT, scale: 0.9 }); sparks.burst('magic', h.thing.x, h.thing.y + 20, { color: LIGHT, scale: 1.6 }); this.shout(say(T.lit, lang), 0, 128, 54, 1.5); break;
      case 'light': { sfx(ctx, 'light'); const v = this.things.get(h.thing.id), low = h.thing.kind === 'plank'; sparks.burst('magic', h.thing.x, h.thing.y + (low ? -8 : 14), { scale: low ? 0.25 : 0.6, amount: low ? 0.4 : 1, color: LIGHT }); if (v && h.thing.kind === 'plank') { this.rows.push(v.fig); v.fig.put(h.thing.x, h.thing.y); this.things.delete(h.thing.id); v.tag?.kill(); v.plate?.kill(); } break; }
      case 'right': if (!this.page && arena.room.kind === 'start') sfx(ctx, 'right'); else if (!this.page) { sfx(ctx, 'right'); this.shout(say(h.ask && this.slips ? T.rightAgain : T.right, lang), 0, 150, 48, 0.9); } this.slips = 0; if (h.thing) sparks.burst('magic', h.thing.x, h.thing.y + 10, { color: LIGHT, scale: 1.1 }); break;
      case 'wrong': {
        this.slips++;
        if (arena.gear && this.askOpen) break;
        sfx(ctx, 'wrong');
        const tip = h.ask ? say(kindOf(h.ask.kind).tip, lang) : say(h.tip === 'planks' ? T.askBridge : h.tip === 'lamps' ? T.askLamps : T.askWeights, lang, arena.board?.want ?? 0);
        this.wait = { t: h.tip === 'planks' ? 0.5 : 0.12, go: () => this.open(explain(ctx, lang, h.lines, tip, () => this.close())) };
        break;
      }
      case 'ask': {
        this.askOpen = true;
        const chest = h.for === 'chest';
        sfx(ctx, 'open');
        this.open(askSheet(ctx, lang, chest ? `${say(T.askChest, lang)}  ${'★'.repeat(h.stars)}` : say(T.askShield, lang), h.ask, this.gear.charms.includes('lens'), (i) => { const next = arena.answer(i); this.late.push(...arena.happened); arena.happened = []; return next; }, () => arena.leaveBook(), (p) => this.open(p), () => { this.askOpen = false; this.close(); const l = this.late; this.late = []; for (const e of l) if (e.e === 'wrong') this.slips++; else this.react(e); }));
        break;
      }
      case 'prize': { sfx(ctx, 'prize'); this.settle(); this.dressHero(); this.open(prizeSheet(ctx, lang, h.prize, () => this.close())); break; }
      case 'asleep': this.tell(say(T.asleep, lang), 5); break;
      case 'unshield': sparks.burst('explosion', h.foe.x, h.foe.y, { color: ['#ffd888', '#e2574c'], scale: 0.7 }); sfx(ctx, 'break'); break;
      case 'clear': {
        sfx(ctx, 'clear'); const { room } = arena;
        void this.dark.tween({ alpha: 0 }, room.kind === 'start' ? 1.8 : 0.8); this.settle();
        for (const g of arena.glows) g.lit = true;
        if (room.kind === 'fight') this.shout(say(T.waves, lang), 0, 60, 40, 0.8);
        if (room.kind === 'boss') { ctx.audio.music('floor' + this.gear.floor, { volume: 0.45 }); room.exits.up = -1; this.addDoor('up'); ctx.platform.event('level_end', { floor: this.gear.floor + 1 }); }
        this.tell(say(room.kind === 'boss' ? T.toStairs : T.opened, lang), 5);
        break;
      }
      case 'wave': break;
      case 'heal': sfx(ctx, 'heal'); sparks.burst('magic', arena.x, arena.y, { color: ['#ff9a8a', '#ffd888'], scale: 0.9 }); this.tell(say(arena.room.kind === 'spring' && !this.kept.done.includes(this.kept.at) ? T.spring : T.full, lang), 5); this.settle(); break;
      case 'write': sfx(ctx, 'write'); this.shout(say(T.askBoss, lang), 0, 40, 30, 1.8, PAL.cream); break;
      case 'beam': { sfx(ctx, 'beam'); const len = Math.hypot(h.foe.x - h.x, h.foe.y - h.y), a = ctx.world.spawn({ x: (h.x + h.foe.x) / 2, y: (h.y + h.foe.y) / 2, shape: { kind: 'rect', width: len, height: 18, color: '#ffe9a0', radius: 9 }, layer: LAYER.air }); a.angle = (Math.atan2(h.foe.y - h.y, h.foe.x - h.x) * 180) / Math.PI; this.streaks.push({ a, t: 0, long: 0.6 }); sparks.burst('explosion', h.foe.x, h.foe.y, { color: LIGHT }); break; }
      case 'hop': sfx(ctx, 'jump'); this.hop = { t: 0, from: h.from, to: h.to, ok: h.ok }; break;
      case 'split': sfx(ctx, 'split'); break;
      case 'exit': this.exit(h.way); break;
    }
  }
  private lamp: Fig | null = null; private core: Fig | null = null; private warm = -1; private slips = 0; private askOpen = false; private late: Happening[] = []; private wait: { t: number; go: () => void } | null = null;
  /** This room is done with; keep that at once. */
  private settle(): void { const { kept } = this; if (!kept.done.includes(kept.at)) kept.done.push(kept.at); this.drawMap(); this.ctx.save.set(RUN_KEY, { ...kept, from: kept.from }); }

  private exit(way: Way): void {
    if (this.busy > 0.05) return;
    const to = this.arena.room.exits[way]!;
    this.busy = 9; sfx(this.ctx, 'door');
    this.veil.visible = true; this.veil.alpha = 0;
    void this.veil.tween({ alpha: 1 }, 0.2).then(() => {
      if (to >= 0) { this.kept.at = to; this.kept.from = BACK[way]; this.enter(); return; }
      this.gear.floor++; this.gear.score += 100;
      this.gear.hp = Math.min(this.gear.full, this.gear.hp + 4);
      if (this.gear.floor > 4) { this.gear.floor = 4; this.end(true); return; }
      void this.upstairs();
    });
  }
  /** The floor below is done: the platform opens the next one. */
  private async upstairs(): Promise<void> {
    const { content } = this.ctx, n = this.gear.floor;
    await content.result('floors', n - 1, { won: true, score: Math.round(this.gear.score) });
    this.plan = await content.get<FloorPlan>('floors', n);
    this.enterFloor(true);
  }
  private fall(): void {
    const { ctx, lang, kept, gear } = this;
    sfx(ctx, 'fall'); this.busy = 9; kept.falls++;
    ctx.time.after(0.9, () => {
      if (gear.mode === 'brave') { this.end(false); return; }
      const p = new Page(ctx, lang);
      p.shade('d0'); p.panel(0, 0, 460, 300);
      p.text(0, 84, say(T.fell, lang), 36, PAL.ink, 400, { one: true, bold: true });
      p.flow(0, 20, say(T.fellLine, lang), 22, PAL.soft, 390);
      p.button(0, -84, 230, 64, say(T.again, lang), () => { p.kill(); gear.hp = gear.full; kept.at = 0; kept.from = null; this.close(); this.enter(); }, 'main');
      p.first(0);
      this.open(p);
    });
  }
  private end(won: boolean): void {
    const { book } = this.kept.notes, all = Object.values(book);
    this.ctx.save.set(RUN_KEY, null);
    this.finish({ won, score: Math.round(this.gear.score), right: all.reduce((a, b) => a + b[0], 0), learnt: all.filter((b) => b[1] > 0 && b[0] > 0).length, time: this.kept.time, falls: this.kept.falls, grade: this.kept.notes.grade, mode: this.gear.mode, floor: this.gear.floor });
  }

  // ───────── Every frame ─────────

  update(dt: number): void {
    const { ctx, arena } = this;
    this.clock += dt; this.busy = Math.max(0, this.busy - dt);
    // A hint waits until he has walked a little.
    if (this.hintWait > 0 && (this.hintWait > 3 || Math.hypot(arena.vx, arena.vy) > 20) && (this.hintWait -= dt) <= 0) void this.hint.tween({ alpha: 0 }, 0.4);
    if (this.wait && (this.wait.t -= dt) <= 0) { const { go } = this.wait; this.wait = null; go(); }
    if (this.page) { this.pad = null; this.page.update(dt); this.show(0); return; }
    if (ctx.input.pressed('menu')) { this.rest(); return; }
    if (this.busy > 0 || this.wait) { this.show(dt); return; }
    this.kept.time += dt;
    let v = this.steer(dt);
    if (Math.hypot(v.x, v.y) > 0.12) this.goal = null;
    if (ctx.input.pressed('use')) this.press();
    if (this.goal) v = this.follow(dt);
    arena.step(Math.min(dt, 0.05), { x: v.x, y: v.y, use: this.use });
    this.use = false;
    const list = arena.happened; arena.happened = [];
    for (const h of list) this.react(h);
    this.show(dt);
  }

  /** Where a tap sends him: to a thing, which he then uses, or through an open door. */
  private goal: { thing: Thing | Foe | null; x: number; y: number; t: number } | null = null;
  private wanted(): (Thing | Foe)[] {
    const { arena } = this, chosen = arena.things.some((t) => t.kind === 'chest' && t.lit);
    return [...arena.things.filter((t) => !t.gone && !(t.lit && t.kind !== 'weight' && t.kind !== 'start') && !(t.kind === 'chest' && chosen) && (t.kind !== 'start' || (t.lit && this.gear.hp < this.gear.full))), ...arena.foes.filter((f) => f.shield)];
  }
  /** A tap at a place: things and doors draw him there; on the bare floor it uses what is at hand, or dodges. */
  private tap(x: number, y: number): void {
    const { arena } = this;
    let best: Thing | Foe | null = null, least = 1;
    for (const t of this.wanted()) {
      const plate = 'face' in t && t.face ? this.face(t).y : t.y + 12, top = Math.max(t.y + 20, plate) + 36, low = Math.min(t.y - 16, plate) - 32, n = Math.max(Math.abs(x - t.x) / 74, Math.abs(y - (top + low) / 2) / ((top - low) / 2));
      if (n < least) { best = t; least = n; }
    }
    if (best) { this.goal = { thing: best, x: best.x, y: best.y, t: 0 }; return; }
    if (arena.open && !arena.near) for (const d of this.doors) { const q = DOORS[d.way]; if (Math.abs(x - q.x) < 62 && Math.abs(y - q.y) < 62) { this.goal = { thing: null, x: q.x, y: q.y, t: 0 }; return; } }
    this.press();
  }
  /** The one button: what is at hand or a step away is used; otherwise he dodges. */
  private press(): void {
    const { arena } = this;
    if (!arena.near && !arena.foes.some((f) => !f.shield) && !arena.shots.length) {
      const off = (t: Thing | Foe): number => Math.hypot(t.x - arena.x, t.y - arena.y), t = this.wanted().filter((o) => !('kind' in o && o.kind === 'plank') && off(o) < 112).sort((a, b) => off(a) - off(b))[0];
      if (t) { this.goal = { thing: t, x: t.x, y: t.y, t: 0 }; return; }
    }
    this.goal = null; this.use = true;
  }
  /** One step towards the goal, round what stands in between. */
  private follow(dt: number): { x: number; y: number } {
    const { arena } = this, g = this.goal!, t = g.thing, stay = { x: 0, y: 0 };
    if (t && !this.wanted().includes(t) || (g.t += dt) > 5) { this.goal = null; return stay; }
    if (t && arena.near === t) { this.goal = null; this.use = true; return stay; }
    if (t) { g.x = t.x; g.y = 'kind' in t && t.kind === 'plank' ? arena.y : t.y; }
    let x = g.x - arena.x, y = g.y - arena.y; const n = Math.hypot(x, y) || 1; x /= n; y /= n;
    const blocks = [...arena.pillars.map(([px, py, r]) => [px, py, r]), ...arena.crates.map((c) => [c.x, c.y, 25]), ...arena.things.filter((o) => o !== t && o.kind !== 'plank' && o.kind !== 'weight').map((o) => [o.x, o.y, o.kind === 'stone' ? 48 : 28])].sort((a, b) => Math.hypot(a[0] - arena.x, a[1] - arena.y) - Math.hypot(b[0] - arena.x, b[1] - arena.y));
    for (const [bx, by, r] of blocks) {
      const dx = bx - arena.x, dy = by - arena.y, along = dx * x + dy * y, side = dx * y - dy * x, need = r + 21, m = Math.hypot(dx, dy) || 1;
      if (along <= 0 || along > n || Math.abs(side) > need || (!t && Math.hypot(bx - g.x, by - g.y) < need)) continue;
      // Off along the tangent on the nearer side.
      const s = side > 0 ? 1 : -1, c = m > need ? need / m : 1, e = Math.sqrt(1 - c * c);
      return { x: (dx / m) * e - (s * dy * c) / m, y: (dy / m) * e + (s * dx * c) / m };
    }
    return { x, y };
  }
  /** Stick, keys, or a finger drawn over the screen; a short tap uses or dodges. */
  private steer(dt: number): { x: number; y: number } {
    const { input } = this.ctx, s = input.stick('move');
    for (const f of input.pointers) {
      if (f.pressed && !this.pad && !(f.x > 205 && f.y > 425)) this.pad = { id: f.id, x: f.x, y: f.y, t: 0, far: false };
      else if (f.pressed && this.pad && f.id !== this.pad.id) this.press();
      if (this.pad?.id !== f.id) continue;
      const p = this.pad, dx = f.x - p.x, dy = f.y - p.y, n = Math.hypot(dx, dy);
      if (n > 14) p.far = true;
      if (!f.down) { if (!p.far && p.t < 0.35) this.tap(p.x, p.y); this.pad = null; continue; }
      // The middle follows a finger that wanders off.
      if (n > 66) { p.x += (dx / n) * (n - 66); p.y += (dy / n) * (n - 66); }
      this.base.x = p.x; this.base.y = p.y; this.knob.x = f.x; this.knob.y = f.y; this.base.visible = this.knob.visible = p.far;
      if (p.far) return { x: Math.max(-1, Math.min(1, dx / 46)), y: Math.max(-1, Math.min(1, dy / 46)) };
    }
    if (this.pad) this.pad.t += dt;
    if (!this.pad) this.base.x = this.knob.x = HIDDEN;
    return s;
  }

  private show(dt: number): void {
    this.showHero(dt); this.showFoes(); this.showThings(); this.showHud();
    const { arena, ctx } = this;
    const sync = <I extends { id: number }>(list: I[], map: Map<number, Fig>, make: (i: I) => Fig, each: (i: I, f: Fig) => void): void => {
      for (const i of list) { let f = map.get(i.id); if (!f) { map.set(i.id, (f = make(i))); this.room.push(f); } each(i, f); }
      for (const [id, f] of map) if (!list.some((i) => i.id === id)) { f.kill(); map.delete(id); }
    };
    sync(arena.shots, this.shots, () => new Fig(ctx, 'shot', LAYER.air), (s, f) => f.put(s.x, s.y + 8));
    sync(arena.bolts, this.bolts, (b) => new Fig(ctx, b.way === 'beads' ? 'bead' : b.way === 'return' ? 'w-square' : 'w-chalk', LAYER.air, b.way === 'return' ? 0.9 : 1), (b, f) => f.put(b.x, b.y + 8, 1, 1, 1, b.way === 'return' ? b.age * 620 : (Math.atan2(b.vy, b.vx) * 180) / Math.PI));
    sync(arena.drops, this.drops, (d) => new Fig(ctx, d.kind === 'half' ? 'heart' : 'spark', LAYER.thing, d.kind === 'half' ? 0.85 : 0.9), (d, f) => { f.put(d.x, d.y + Math.abs(Math.sin(Math.min(d.age, 0.5) * 6.28)) * 16 + Math.sin(d.age * 3) * 2); f.order(depth(d.y)); });
    sync(arena.pots.filter((p) => p.whole), this.pots, () => new Fig(ctx, 'pot' + this.gear.floor, LAYER.thing), (p, f) => { f.put(p.x, p.y + 10); f.order(depth(p.y)); });
    sync(arena.crates, this.crates, () => new Fig(ctx, 'crate' + this.gear.floor, LAYER.thing), (c, f) => { f.put(c.x, c.y + 8); f.order(depth(c.y)); });
    for (const g of arena.glows) {
      let v = this.glows.get(g.id);
      if (!v) { v = { fig: new Fig(ctx, 'glow' + this.gear.floor, depth(g.y) - 0.01).put(g.x, g.y + 14), light: new Fig(ctx, 'soft', LAYER.dark + 0.15, 0.62), k: g.lit ? 1 : 0 }; this.glows.set(g.id, v); this.room.push(v.fig, v.light); }
      // The nearer to the middle the sooner, when a whole room lights up.
      v.k = Math.max(0, Math.min(1, v.k + (g.lit ? dt * 1.4 : 0)));
      v.fig.alpha(0.55 + 0.45 * v.k); v.light.put(g.x, g.y + 18, 1, 0.5 + 0.5 * ease(v.k), 0.5 + 0.5 * ease(v.k)).alpha(0.42 * v.k);
    }
    if (this.lamp && this.warm >= 0 && arena.room.kind === 'start') {
      this.warm = Math.min(1, this.warm + dt / 2.4);
      const q = ease(this.warm), r = 0.8 + q * 4.6; this.lamp.put(0, 10, 1, r, r).alpha(q < 0.35 ? q * 2.6 : 0.91 - (q - 0.35) * 0.6);
      // The flame itself: bright as it catches, then calm.
      this.core?.put(0, -2, 1, 1 + Math.sin(this.clock * 1.9) * 0.03, 1).alpha(Math.min(1, this.warm * 5) * (0.75 - 0.4 * q));
    }
    this.rings.forEach((a, i) => { const r = arena.rings[i]; a.visible = !!r; if (r) { a.x = r.x; a.y = r.y; a.scaleX = r.r / 100; a.scaleY = r.r / 100; a.alpha = 1 - r.r / r.max; } });
    for (const s of this.streaks) { s.t += dt; s.a.alpha = Math.max(0, 1 - s.t / s.long); s.a.scaleY = 0.3 + s.a.alpha * 0.7; if (s.t >= s.long) s.a.kill(); }
    this.streaks = this.streaks.filter((s) => s.a.alive);
  }

  /** The light a stroke leaves in the air. */
  private sweep(x: number, y: number, angle: number, arc: number, reach: number): void {
    const n = Math.max(5, Math.round(arc / 22)), r = Math.min(reach, 96);
    for (let i = 0; i <= n; i++) {
      const t = ((angle - arc / 2 + (arc * i) / n) * Math.PI) / 180, a = this.ctx.world.spawn({ x: x + Math.cos(t) * r * 0.86, y: y + Math.sin(t) * r * 0.86, shape: { kind: 'rect', width: 9 + 5 * Math.sin((i / n) * Math.PI), height: ((r * arc) / n) * 0.0185, color: '#fff3c8cc', radius: 5 }, layer: LAYER.air - 0.1 });
      a.angle = (t * 180) / Math.PI;
      this.streaks.push({ a, t: -i * 0.008, long: 0.2 });
    }
  }
  private number(text: string, x: number, y: number): void {
    const a = this.ctx.world.spawn({ x, y, text: { text, size: 22, color: '#fff6df', font: 'maths', bold: true, outline: { color: '#2a2142', width: 4 } }, layer: LAYER.tag });
    void a.tween({ y: y + 30, alpha: 0.2 }, 0.55, 'out').then(() => a.kill());
  }

  private dressHero(): void { this.hero.tool.kill(); this.hero.tool = new Fig(this.ctx, 'w-' + this.gear.weapon, 10); }
  private showHero(dt: number): void {
    const { arena: a, hero: h } = this, run = Math.hypot(a.vx, a.vy);
    if (run > 40 && a.dash <= 0 && !this.hop) { const before = this.stride; this.stride += dt * run * 0.052; if (Math.floor(this.stride / Math.PI) !== Math.floor(before / Math.PI)) sfx(this.ctx, 'step'); } else this.stride *= Math.max(0, 1 - dt * 10);
    let { x, y } = a, up = 0;
    if (this.hop) {
      // Over the gap, and back when the plank breaks.
      const k = (this.hop.t += dt) / 0.34;
      if (k >= 1 && (this.hop.ok || k >= 2)) this.hop = null;
      else { const q = k > 1 ? 2 - k : k; y = this.hop.from + (this.hop.to - this.hop.from) * ease(q); up = Math.sin(Math.min(1, k > 1 ? k - 1 : k) * Math.PI) * 34; }
    }
    const angle = this.swing ? this.swing.angle : a.face, rad = (angle * Math.PI) / 180, flip = Math.cos(rad) < -0.15 ? -1 : 1, back = Math.sin(rad) > 0.55, s = Math.sin(this.stride) * Math.min(1, run / 120), bob = Math.abs(Math.cos(this.stride)) * Math.min(1, run / 120) * 2.5, at = depth(y), breath = Math.sin(this.clock * 2.4) * 0.012;
    const alpha = a.down ? 0.35 : a.safe > 0 && a.dash <= 0 ? 0.62 : 1, lean = a.dash > 0 ? -flip * 14 : a.down ? 80 * flip : 0, fy = y + up;
    h.shade.x = x; h.shade.y = y - 19; h.shade.scaleY = 0.5; h.shade.scaleX = 1 - up * 0.006;
    this.halo.forEach((o) => { const k = 1.15 + Math.sin(this.clock * 1.7) * 0.02; o.put(x, y + 6, 1, k, k * 0.9); });
    h.legs.forEach((l, i) => { const q = i ? -s : s; l.put(x + (i ? 7 : -7) * (back ? 0.9 : 1) + q * 5 * flip, fy - 9 + Math.max(0, q) * 6, flip, 1, 1, q * 24 * flip + lean); l.order(at - 0.003 + i * 0.001); l.alpha(alpha); });
    const shown = back ? h.back : h.body; (back ? h.body : h.back).show(false); shown.show(true);
    shown.put(x, fy + 27 + bob, flip, 1 - breath, 1 + breath, lean); shown.order(at); shown.alpha(alpha);
    // The hand with the tool follows the stroke, the other one swings with the steps.
    let hand = flip > 0 ? -38 + s * 14 : 218 - s * 14, tool = flip > 0 ? 34 + s * 6 : 146 - s * 6, reach = 14;
    if (this.swing) {
      const { swing } = this, w = WEAPONS[this.gear.weapon], k = ease((swing.t += dt) / swing.long), arc = w.way === 'swing' ? Math.min(w.arc, 330) : 30;
      hand = tool = swing.angle + swing.dir * (arc / 2 - arc * k); reach = 20;
      if (swing.t >= swing.long + 0.08) this.swing = null;
    }
    const hr = (hand * Math.PI) / 180, tr = (tool * Math.PI) / 180, sx = x + flip * 11, sy = fy + 16 + bob, hx = sx + Math.cos(hr) * reach, hy = sy + Math.sin(hr) * reach, len = HAND[this.gear.weapon] * 0.92;
    const gone = this.gear.weapon === 'square' && a.bolts.length > 0;
    h.tool.show(!gone); if (!gone) h.tool.put(hx + Math.cos(tr) * len * 0.8, hy + Math.sin(tr) * len * 0.8, 1, 1, Math.cos(tr) < 0 ? -1 : 1, tool); h.tool.order(back ? at - 0.004 : at + 0.006); h.tool.alpha(alpha);
    h.arms[0].put(sx + Math.cos(hr) * reach * 0.45, sy + Math.sin(hr) * reach * 0.45, 1, 1, Math.cos(hr) < 0 ? -1 : 1, hand); h.arms[0].order(back ? at - 0.002 : at + 0.008); h.arms[0].alpha(alpha);
    const free = flip > 0 ? 232 - s * 26 : -52 + s * 26, fr = (free * Math.PI) / 180; h.arms[1].put(x - flip * 14 + Math.cos(fr) * 9, fy + 16 + bob + Math.sin(fr) * 9, 1, 1, Math.cos(fr) < 0 ? -1 : 1, free); h.arms[1].order(back ? at + 0.004 : at - 0.002); h.arms[1].alpha(alpha);
  }

  private showFoes(): void {
    const { arena, ctx } = this, w = ctx.world; let aim = 0;
    for (const f of arena.foes) {
      let v = this.foes.get(f.id);
      if (!v) {
        const name = f.kind === 'boss' ? 'boss' + this.gear.floor : f.kind, k = f.small ? 0.7 : 1, shade = w.spawn({ x: f.x, y: f.y, shape: { kind: 'circle', radius: f.r * 0.95, color: '#0e0b2255' }, layer: LAYER.shadow });
        shade.scaleY = 0.45;
        v = { fig: new Fig(ctx, name, LAYER.thing, k), shade, bar: null, mark: null, tag: null };
        if (f.kind === 'boss' || f.kind === 'seal') { const wide = f.kind === 'boss' ? 120 : 54; v.bar = [w.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: wide + 6, height: 11, color: '#1c1838dd', radius: 5 }, layer: LAYER.air }), w.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: wide, height: 6, color: '#ff8a7a', radius: 3 }, layer: LAYER.air + 0.1 })]; }
        if (f.kind === 'seal' || f.kind === 'boss') v.mark = w.spawn({ x: HIDDEN, y: 0, shape: { kind: 'circle', radius: f.r + (f.kind === 'boss' ? 26 : 13), color: f.kind === 'boss' ? '#8a5ac840' : '#ffd88844' }, layer: LAYER.air - 0.5 });
        this.foes.set(f.id, v);
        const all = v; this.room.push({ kill: () => { all.fig.kill(); all.shade.kill(); all.bar?.forEach((b) => b.kill()); all.mark?.kill(); } });
      }
      const flip = arena.x < f.x ? -1 : 1, k = Math.min(1, f.t / f.dur), grow = Math.min(1, 0.3 + f.age * 3.2), punch = f.hit / 0.16;
      let up = 0, sx = 1, sy = 1, tilt = 0;
      if ((f.kind === 'blot' || f.kind === 'twin') && f.act === 'walk') { up = Math.sin(k * Math.PI) * 24; sy = 1.08; sx = 0.94; } else if (f.act === 'rest') { const q = Math.sin(f.age * 5) * 0.045; sy = 1 + q; sx = 1 - q; }
      if (f.kind === 'quill') { up = 14 + Math.sin(f.age * 2.6) * 5; tilt = f.act === 'wind' ? flip * 22 * k : Math.sin(f.age * 2) * 5; }
      if (f.act === 'wind' && f.kind !== 'quill') { sx = 1 + 0.1 * k; sy = 1 - 0.14 * k; tilt = -flip * 7 * k; }
      if (f.act === 'dash') { sx = 1.14; sy = 0.92; }
      if (f.kind === 'seal' && f.act === 'walk') tilt = Math.sin(f.age * 7) * 6;
      if (f.act === 'leap') { up = Math.sin(k * Math.PI) * 170; sy = 1.06; }
      if (f.act === 'dizzy') tilt = Math.sin(f.age * 3) * 7;
      if (f.act === 'write' || f.act === 'spin') up = 10 + Math.sin(f.age * 2.4) * 6;
      if (f.kind === 'boss' && f.act === 'walk') tilt = Math.sin(f.age * 5) * 4;
      v.fig.put(f.x, f.y + up + f.r * 0.28, f.kind === 'smear' || f.kind === 'boss' ? flip : 1, sx * grow * (1 + punch * 0.1), sy * grow * (1 - punch * 0.1), tilt); v.fig.order(depth(f.y - (f.kind === 'boss' ? 20 : 0))); v.fig.alpha(f.act === 'dizzy' ? 0.82 : 1);
      v.shade.x = f.x; v.shade.y = f.y - f.r * 0.62; v.shade.scaleX = grow * (1 - up * 0.002); v.shade.scaleY = 0.45 * v.shade.scaleX;
      if (v.bar) { const y = f.y + f.r + (f.kind === 'boss' ? 34 : 22) + Math.min(up, 20), wide = f.kind === 'boss' ? 120 : 54, q = Math.max(0.01, f.hp / f.full); v.bar[0].x = f.x; v.bar[0].y = v.bar[1].y = y; v.bar[1].scaleX = q; v.bar[1].x = f.x - (wide * (1 - q)) / 2; }
      if (v.mark) { const on = !!f.shield || f.act === 'write'; v.mark.visible = on; v.mark.x = f.x; v.mark.y = f.y + 6 + up; const q = 1 + Math.sin(f.age * 2) * 0.03; v.mark.scaleX = v.mark.scaleY = q; }
      // Where a charge or a leap is going to end is shown before it starts.
      if ((f.act === 'wind' && f.kind !== 'quill') && aim < this.aims.length) { const a = this.aims[aim++], dx = f.tx - f.x, dy = f.ty - f.y, n = Math.hypot(dx, dy) || 1, len = 260; a.x = f.x + ((dx / n) * len) / 2; a.y = f.y + ((dy / n) * len) / 2; a.angle = (Math.atan2(dy, dx) * 180) / Math.PI; a.scaleX = len / 100; a.scaleY = (f.r * 1.5) / 26; a.alpha = 0.4 + 0.6 * k; }
      if (f.act === 'leap' && aim < this.aims.length) { const a = this.aims[aim++]; a.x = f.tx; a.y = f.ty; a.angle = 0; a.scaleX = 1.7; a.scaleY = 4.4; a.alpha = 0.4 + 0.6 * k; }
    }
    for (let i = aim; i < this.aims.length; i++) this.aims[i].x = HIDDEN;
    for (const [id, v] of this.foes) if (!arena.foes.some((f) => f.id === id)) { v.fig.kill(); v.shade.kill(); v.bar?.forEach((b) => b.kill()); v.mark?.kill(); this.foes.delete(id); }
  }

  private showThings(): void {
    const { arena, ctx, lang } = this, w = ctx.world;
    for (const t of arena.things) {
      let v = this.things.get(t.id);
      const name = t.kind === 'lamp' ? (t.lit ? 'lampOn' : 'lampOff') : t.kind === 'chest' ? (t.lit ? 'chestOpen' : 'chest' + t.worth) : t.kind === 'start' ? (t.lit ? 'brazier' : 'brazierOff') : t.kind;
      if (!v || v.lit !== t.lit) {
        const old = v, flat = t.kind === 'plank';
        old?.fig.kill();
        const fig = new Fig(ctx, name, flat ? LAYER.dark + 1 : depth(t.y));
        // The face: on the thing itself, or on a small plate for a lamp.
        let tag = old?.tag ?? null, plate = old?.plate ?? null;
        if (!old && t.face) {
          const at = this.face(t), size = t.kind === 'stone' ? 36 : 33, high = t.kind === 'lamp' || t.kind === 'weight';
          if (high) plate = sk.panel({ x: at.x, y: at.y, width: 122, height: at.h + 7, style: 'pill', layer: LAYER.tag });
          if (flat) plate = sk.panel({ x: at.x, y: at.y + 2, width: 118, height: 62, style: 'card', layer: LAYER.dark + 1.2 });
          const wide = t.kind === 'stone' && arena.things.length > 3;
          tag = new Formula(ctx, t.face, at.x, at.y, size, { w: wide ? 204 : at.w, h: at.h }, { color: high ? PAL.cream : PAL.ink, layer: flat ? LAYER.dark + 1.5 : high ? LAYER.tag + 0.5 : depth(t.y) + 0.004, lang });
          // A long answer gets a board of its own on the stone.
          if (t.kind === 'stone' && tag.w > 86) plate = sk.panel({ x: at.x, y: at.y, width: tag.w + 26, height: 70, style: 'card', layer: depth(t.y) + 0.003 });
        }
        v = { fig, tag, plate, lit: t.lit };
        this.things.set(t.id, v); this.room.push(fig); if (tag) this.room.push(tag); if (plate) this.room.push(plate);
        if (!old) sparks.burst('magic', t.x, t.y, { scale: 0.4, amount: 0.5, color: LIGHT });
      }
      const lift = arena.near === t ? 3 : 0, y = t.y + (t.kind === 'lamp' ? 26 : t.kind === 'plank' ? 0 : t.kind === 'start' ? 24 : 12);
      v.fig.put(t.x, y + lift + (t.kind === 'weight' && t.lit ? 12 : 0)); v.fig.alpha(t.gone ? 0.35 : 1);
      if (v.tag && !v.plate) { const at = this.face(t); if (v.tag.y !== at.y + lift + (t.kind === 'weight' && t.lit ? 12 : 0)) v.tag.move(at.x, at.y + lift + (t.kind === 'weight' && t.lit ? 12 : 0)); }
    }
    for (const [id, v] of this.things) if (!arena.things.some((t) => t.id === id)) { v.fig.kill(); v.tag?.kill(); v.plate?.kill(); this.things.delete(id); }
    // The thing at hand glows and says what a tap does.
    const n = this.page || this.busy > 0 ? null : arena.near, box = this.badge;
    this.ring.visible = !!n;
    if (n !== this.touched) {
      this.touched = n;
      if (n) { sfx(ctx, 'spark', 0.6); sparks.burst('magic', n.x, n.y + 14, { scale: 0.5, amount: 0.6, color: LIGHT }); }
      if (this.teach && arena.open) { this.teach = null; this.tell('', 0); } else if (this.teach && !this.page) this.tell(n ? this.teach.pick : this.teach.walk, 9999);
    }
    // What is at hand lights up.
    for (const f of this.touch) f.show(!!n);
    if (n) this.touch.forEach((f, i) => f.put(n.x, n.y + 12, 1, 1, i ? 0.62 : 0.9).alpha(i ? 0.1 : 0.8));
    if (n) {
      this.ring.x = n.x; this.ring.y = n.y - (('kind' in n && n.kind === 'plank') ? 0 : 10); this.ring.scaleX = 1.5; this.ring.scaleY = 0.9;
      const y = n.y + ('r' in n ? 78 : n.kind === 'lamp' ? 148 : n.kind === 'plank' ? 46 : n.kind === 'start' ? 98 : n.kind === 'weight' ? 74 : 70);
      box.box.x = box.word.x = n.x; box.box.y = y; box.word.y = y + 1;
    } else box.box.x = box.word.x = HIDDEN;
  }
  private face(t: Thing): { x: number; y: number; w: number; h: number } {
    if (t.kind === 'stone') return { x: t.x, y: t.y + 13, w: 84, h: 62 };
    if (t.kind === 'plank') return { x: t.x, y: t.y, w: 104, h: 52 };
    if (t.kind === 'weight') return { x: t.x, y: t.y - 52, w: 108, h: 47 };
    return { x: t.x, y: t.y + 100, w: 104, h: 53 };
  }

  private showHud(): void {
    const { gear, ctx } = this;
    if (gear.full !== this.shownFull) {
      for (const h of this.hearts) { h.on.kill(); h.off.kill(); h.half.kill(); }
      this.hearts = []; this.shownFull = gear.full; this.shownHp = -1;
      const n = gear.full / 2, step = Math.min(33, 300 / n);
      for (let i = 0; i < n; i++) { const x = -244 + i * step; this.hearts.push({ off: new Fig(ctx, 'heartOff', LAYER.hud).put(x, 453), on: new Fig(ctx, 'heart', LAYER.hud + 0.2).put(x, 453), half: ctx.world.spawn({ x: x + 8, y: 453, shape: { kind: 'rect', width: 16, height: 32, color: '#1c1838b0' }, layer: LAYER.hud + 0.5 }) }); }
    }
    if (gear.hp !== this.shownHp) { this.shownHp = gear.hp; this.hearts.forEach((h, i) => { h.on.show(gear.hp > i * 2); h.half.visible = gear.hp === i * 2 + 1; }); }
    if (gear.score !== this.shownScore) { this.shownScore = gear.score; this.score.kill(); this.score = ctx.world.spawn({ x: 0, y: 453, text: { text: `${say(T.score, this.lang)} ${Math.round(gear.score)}`, size: 20, color: PAL.gold, font: 'text', align: 'center', bold: true }, layer: LAYER.hud }); }
    this.score.x = 202 - this.score.width / 2;
    for (const d of this.doors) if (d.open !== this.arena.open) { d.open = this.arena.open; d.fig.kill(); d.fig = new Fig(ctx, 'doorOpen', d.way === 'down' ? LAYER.wall + 0.5 : LAYER.floor + 2); const q = DOORS[d.way]; this.place(d.way, d.fig, q.x, q.y, d.way === 'left' || d.way === 'right'); sparks.burst('dust', q.x * 0.9, Math.min(q.y, 220), { scale: 0.7 }); }
  }
}
