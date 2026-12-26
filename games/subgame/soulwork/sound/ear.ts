// What the game sounds like: hears the news of a step, looks at the bodies, and plays. play.ts only calls tell() and update().
// Which name means what stands in README.md; the sounds themselves are made by fight.py and world.py.
//
// The news of a blow comes when it lands, but its air is heard before: blows are put on the clock of the body
// that strikes, so that a frozen or a quickened body stays in time with its sound.

import type { Ctx, Loop } from '../../../../engine/api/core';
import { hear, MUSIC, SOUNDS } from '../sounds';
import type { Area, Body, Deeds, Field, News, Spot } from '../types';

/** What of the world is looked at. World in world.ts has all of it. */
export interface Heard extends Field { areas: Area[]; deeds: Deeds; boss: Body | null; lifts: Map<string, number>; /** The area the hero is in. */ here?: string }
/** A place inside an area that sounds of its own: an air, 'doors' (they knock when a gust passes) or 'home' (a room without walls). */
export interface Air { air: string; at: [number, number, number]; r: number }
interface Mv { hit: number; reach: number; force?: number }
interface Due { b: Body; move: string; at: number; name: string; volume: number; rate: number }

const mvOf = (b: Body): Mv | null => (b.fight as { mv?: Mv | null } | undefined)?.mv ?? null;
/** What is heard of a foe's move: name, how long before the blow it begins, volume, rate. 9 is: with the move itself. */
export const SAYS: Record<string, [name: string, before: number, volume?: number, rate?: number][]> = {
  stonefall: [['tied-windup', 0.69], ['tied-stone', 0.04]], ropewhirl: [['tied-drag', 0.44], ['tied-stone', -0.02, 0.6]],
  haul: [['laden-windup', 1.0], ['laden-blow', 0.02]], heave: [['heave-knees', 9], ['laden-windup', 1.0], ['laden-blow', 0.02]], backfall: [['laden-windup', 9, 0.8, 1.25], ['laden-blow', 0.02]],
  topple: [['laden-topple', 9, 1, 1.2]], shove: [['shove-windup', 0.44], ['swing-heavy', 0.15, 0.8]],
  cast: [['hook-windup', 0.88], ['hook-throw', 0.12]], reap: [['reap-windup', 0.49], ['hook-throw', 0.12, 1, 0.85]], rake: [['rake-windup', 0.35], ['hook-throw', 0.12, 0.8, 1.15]], rake2: [['rake-windup', 0.35], ['hook-throw', 0.12, 0.8, 1.2]],
  bellyfall: [['belly-windup', 1.29], ['gate-slam', 0.03]], stamp: [['stamp-windup', 0.64], ['gate-slam', 0.03, 0.8, 1.15]], armsweep: [['gate-swipe', 0.33]], armback: [['gate-swipe', 0.33]],
  spew: [['spew-windup', 1.29], ['gate-spill', 0.02, 0.8]], gulp: [['gulp-windup', 1.09]], retch: [['laden-windup', 9, 1, 0.75], ['gate-spill', 2.6], ['gate-spill', 1.2]],
  swoop: [['swoop-windup', 0.74], ['slap', 0.1, 1, 0.8]], drop: [['drop-windup', 1.39], ['gate-slam', 0.03, 0.9, 1.1]], billow: [['billow-windup', 0.79], ['slap', 0.1, 1, 0.75]],
  slap: [['slap-windup', 0.44], ['slap', 0.1]], slap2: [['slap-windup', 0.44], ['slap', 0.1]], slap3: [['slap-last', 0.79], ['slap', 0.1, 1, 0.9]],
};
/** How the hero's weapon is heard when it bites: a plain blow, a strong one, then the pitch of a turned blow and of the finishing thrust. */
const BITES: Record<string, { plain: [name: string, volume: number, rate: number]; strong: [name: string, volume: number, rate: number]; ring: number; end: number }> = {
  sword: { plain: ['hit', 1, 1], strong: ['hit-heavy', 0.9, 1.08], ring: 1, end: 1 },
  maul: { plain: ['hit-heavy', 0.8, 0.95], strong: ['hit-heavy', 1, 0.86], ring: 0.92, end: 0.92 },
  pole: { plain: ['hit', 0.85, 1.1], strong: ['hit', 1, 1.02], ring: 1.05, end: 1.05 },
};
/** Kills and finishing thrusts have a sound of their own. */
const MUTE = new Set(['kill', 'backstab']);
const DIES: Record<string, string> = { tethered: 'tied-dies', leadback: 'laden-dies', hookarm: 'hook-dies', swallower: 'gate-dies' };
/** What only this kind of foe is heard with: its area fetches it and lets it go again. All other sounds are always there. */
export const VOICES: Record<string, string[]> = {
  tethered: ['tied-near', 'tied-windup', 'tied-stone', 'tied-drag', 'tied-dies'],
  leadback: ['laden-step', 'laden-windup', 'laden-blow', 'heave-knees', 'shove-windup', 'laden-dies'],
  hookarm: ['hook-windup', 'hook-throw', 'hook-caught', 'hook-dies', 'reap-windup', 'rake-windup'],
  swallower: ['gate-voice', 'gate-step', 'gate-slam', 'gate-swipe', 'gate-spill', 'gate-drift', 'gate-dies', 'gulp-windup', 'laden-windup', 'swoop-windup', 'drop-windup', 'billow-windup', 'slap-windup', 'slap', 'slap-last', 'stamp-windup', 'belly-windup', 'spew-windup'],
  // Borrowed until it has its own.
  shutin: ['gulp-windup'],
};
/** The files of a kind of foe, with all their variants. */
export function voices(kind: string): string[] { const of = VOICES[kind] ?? []; return Object.keys(SOUNDS).filter((n) => of.includes(n) || of.includes(n.replace(/\d+$/, ''))); }
/** The long ones, by far the biggest: each is fetched when it begins and let go RESTS seconds after it was last heard. */
const LONG = [...Object.keys(MUSIC), ...Object.keys(SOUNDS).filter((n) => n.startsWith('air-') || n === 'lift')], RESTS = 10;
/** What is only heard in one area: fetched when the area comes, let go when it goes. */
const PLACES: Record<string, string[]> = { field: ['gust', 'gust-doors', 'home-in', 'home-out', 'drop-loose', 'drop-fall', 'drop-wardrobe', 'drop-bed', 'drop-chairs', 'drop-mattress', 'drop-clock', 'junk-breaks', 'step-junk', 'bolt-soft'] };
const local = (id: string): string[] => { const of = PLACES[id] ?? []; return Object.keys(SOUNDS).filter((n) => of.includes(n) || of.includes(n.replace(/\d+$/, ''))); };
/** What is not fetched at the start of the game. */
export const VOICED = [...new Set(Object.keys(VOICES).flatMap(voices))], LATER_HEARD = [...LONG, ...VOICED, ...Object.keys(PLACES).flatMap(local)];
/** What a thing that comes down sounds like: by the name of its place, else always the same one for the same place. */
const DOWN = ['drop-wardrobe', 'drop-bed', 'drop-chairs'], WHISTLE = 1.2;
/** Of what a floor is made; everything else is stone. */
const UNDER: Record<string, string> = { mud: 'earth', earth: 'earth', planks: 'wood', wood: 'wood', crate: 'wood', roof: 'wood', junk: 'junk', pan: 'iron', rail: 'iron', iron: 'iron', water: 'water' };
/** How far a kind of place is heard, and how loud. */
const AIR: Record<string, number> = { 'air-pit': 0.55, 'air-gate': 0.5, 'air-hall': 0.55, 'air-cliff': 0.6, 'air-field': 0.5, 'air-heap-top': 0.6, 'air-heap-in': 0.5, 'air-below-pan': 0.5 };
/** The stronger sound swallows the weaker one of the same moment. */
const OVER: Record<string, string[]> = { parry: ['block', 'block-heavy', 'hit-iron'], 'guard-break': ['block', 'block-heavy'], riposte: ['hit', 'hit-heavy'] };

export class Ear {
  private ctx: Ctx; private w: Heard;
  private due: Due[] = []; private now = new Map<string, { volume: number; rate: number }>(); private later: { in: number; name: string; volume: number }[] = [];
  private air = ''; private airNext = ''; private airFor = 0; private airT = 0; private wind: Loop | null = null; private old: { l: Loop; v: number; name: string }[] = [];
  private flame: Loop | null = null; private lift: Loop | null = null; private liftT = 0; private liftAt = '';
  private song = ''; private resting = false; private steps = 0; private sip = false; private creaks = false; private load = -1;
  private walks = new Map<number, { x: number; z: number; far: number; t: number }>();
  private got = new Set<string>(); private home = false; private gustT = 9; private gusts = 0; private doorsIn = -1;
  /** Seconds since the last gust began, for the grass and the cloth; it is upon the hero at 2.5 and gone at 6. */
  gust = 99;
  private coming = new Map<string, number>();
  private farT = 25; private ropeT = 12; private voiceT = 3;

  /** Seconds since each long one was last heard; one that has been let go is not on it. */
  private idle = new Map<string, number>(LONG.map((n) => [n, 0])); private idleT = 0;

  /** The song of the title ends here. */
  constructor(ctx: Ctx, w: Heard) { this.ctx = ctx; this.w = w; ctx.audio.music(null); }

  /** Everything running ends: the scene is left. */
  stop(): void { for (const l of [this.wind, this.flame, this.lift]) l?.stop(0.4); for (const o of this.old) o.l.stop(0.2); this.wind = this.flame = this.lift = null; this.old = []; this.due = []; this.later = []; this.music('', 0.8); }

  // ───────── One moment ─────────
  private loud(at: Spot, far = 26): number { const h = this.w.hero, d = Math.hypot(at.x - h.x, (at.y - h.y) * 1.6, at.z - h.z); return Math.max(0, 1 - d / far) ** 1.4; }
  /** `at` says from where; without it, it is close to the body. The same name sounds once in a moment, as loud as its loudest. */
  play(name: string, at: Spot | null = null, volume = 1, rate = 1, far = 26): void {
    const v = volume * (at ? this.loud(at, far) : 1); if (v < 0.03) return;
    const old = this.now.get(name); if (!old || old.volume < v) this.now.set(name, { volume: v, rate });
  }
  private after(seconds: number, name: string, volume = 1): void { this.later.push({ in: seconds, name, volume }); }
  private music(name: string, fade: number, volume = 0.5): void { if (this.song === name) return; this.song = name; if (name) this.idle.set(name, 0); this.ctx.audio.music(name || null, { volume, fade }); }
  private get bite(): (typeof BITES)[string] { return BITES[this.w.deeds.worn.right ?? ''] ?? BITES.sword; }
  private floor(b: Body): string { const u = this.w.ground.under?.(b.x, b.z, b.y + 0.1); return u ? UNDER[u.floor.look] ?? 'stone' : 'stone'; }

  tell(n: News): void {
    const w = this.w, h = w.hero;
    switch (n.t) {
      case 'step': this.play('step-' + this.floor(h), null, h.running ? 0.6 : 0.38); if (h.load >= 2 && ++this.steps % 2) this.play('gear', null, h.running ? 0.5 : 0.35); break;
      case 'roll': this.play(h.load >= 2 ? 'roll-heavy' : 'roll', null, 0.9); break;
      case 'tired': this.play('spent'); break;
      case 'empty': this.play('empty'); break;
      case 'spilled': this.play('empty', null, 0.8, 0.85); break;
      case 'windup': this.begins(n.who, n.move); break;
      case 'hit':
        if (n.who === h) { this.play('hurt', null, n.heavy ? 1 : 0.85, n.heavy ? 0.92 : 1); break; }
        // What is thrown or falls has no weight of a weapon.
        if (n.by !== h || h.stance !== 'act' || !mvOf(h)) { this.play(n.heavy ? 'hit-heavy' : 'hit', n.at); break; }
        { const [name, volume, rate] = this.bite[n.heavy || h.move === 'heavy' ? 'strong' : 'plain']; this.play(name, n.at, volume, rate); } break;
      case 'guarded': this.play((mvOf(n.by)?.force ?? 1) >= 3 ? 'block-heavy' : 'block', n.at); break;
      case 'guard-broken': this.play('guard-break'); break;
      case 'parried': this.play('parry', n.at, 1, this.bite.ring); break;
      case 'riposte': case 'backstab': this.play('riposte', n.at, 1, this.bite.end); break;
      case 'caught': if (n.by.sort === 'hookarm') this.play('hook-caught'); break;
      case 'clang': this.play('hit-stone', n.at ?? n.who); break;
      case 'bounced': this.play('hit-iron', n.at ?? n.who); break;
      case 'opened-up': if (n.who !== h) this.play('opened', n.who); break;
      case 'staggered': this.play('stagger', n.who === h ? null : n.at, 0.9); break;
      case 'thrown': this.play('thrown-lead', n.who); break;
      case 'lost-weight': this.after(2.6, 'weight-lost', 0.9); break;
      case 'shed': this.play('gate-spill', n.who); break;
      case 'notice': if (n.who.sort !== 'swallower') this.play('notice', n.who, 0.8, n.who.sort === 'tethered' ? 1.15 : n.who.sort === 'leadback' ? 0.8 : 1); break;
      case 'died':
        this.due = this.due.filter((d) => d.b !== n.who);
        if (n.who === h) { this.due = []; this.play('death'); this.music('', 1.5); } else { const name = DIES[n.who.sort] ?? 'foe-down'; if (h.move === 'kill' || h.move === 'backstab') this.after(0.6 / this.bite.end, name, this.loud(n.who)); else this.play(name, n.who); }
        break;
      case 'landed': if (n.deep < 30) this.play('land', n.who === h ? null : n.who, Math.min(1, 0.4 + n.deep * 0.12)); break;
      case 'weight': this.after(0.6, 'weight'); break;
      case 'dropped': this.after(1.5, 'weight-left', 0.8); break;
      case 'laid-down': this.play('weight-left'); break;
      case 'picked-up': this.play('weight-back'); break;
      case 'lit': this.play('lamp-lit'); break;
      case 'rested': this.after(this.now.has('lamp-lit') ? 1.6 : 0, 'rest', 0.9); this.resting = true; this.music('lamp', 2.5, 0.5); break;
      case 'woke': this.play('wake'); this.walks.clear(); break;
      case 'opened': { const d = w.areas.flatMap((a) => a.doors).find((q) => q.id === n.id); this.play(d && !d.side ? 'door' : 'bar'); if (d?.side) this.after(0.9, 'door', 0.8); break; }
      case 'locked': case 'other-side': this.play('door-shut'); break;
      case 'too-light': this.play('too-light'); break;
      case 'too-heavy': this.play('too-heavy'); break;
      case 'moved': if (w.areas.some((a) => a.links.some((l) => l.id === n.id && l.kind === 'lift'))) this.liftAt = n.id; break;
      case 'found': this.after(this.now.has('gate-dies') ? 4.6 : 0, 'found', 0.8); break;
      case 'read': this.play('paper', null, 0.8); break;
      case 'crashed': this.play(this.what(n.at), n.at, 1, 1, 60); break;
      case 'carried-off': this.play('weight-back', n.who, 0.7, 0.8); break;
      case 'set-down': this.play('weight-left', n.who); break;
      case 'broke': if (this.got.has('field')) this.play('junk-breaks'); else this.play('laden-topple', null, 0.9, 1.5); break;
      case 'beat': this.play('beat' + Math.max(1, Math.min(3, n.row)), null, 0.8); break;
      case 'shattered': this.play('shattered'); break;
      case 'burst': this.play('burst'); break;
      case 'room': this.play('mist'); this.voiceT = 2; this.music('boss1', 1.2, 0.55); for (const n of ['boss2', 'boss3']) this.idle.set(n, 0); void this.ctx.load(['boss2', 'boss3']); break;
      case 'won': this.music('', 2.5); this.after(7.5, 'scale-moves'); break;
      default: break;
    }
  }

  /** A move begins: everything one will hear of it, by the clock of the body. */
  private begins(b: Body, move: string): void {
    this.due = this.due.filter((d) => d.b !== b); const mv = mvOf(b); if (!mv || MUTE.has(move)) return;
    const put = (name: string, before: number, volume = 1, rate = 1): void => { this.due.push({ b, move, at: before === 9 ? 0 : Math.max(0, mv.hit - before / rate), name, volume, rate }); };
    if (b !== this.w.hero && SAYS[move]) for (const s of SAYS[move]) put(...s);
    else if (mv.reach > 0) (mv.force ?? 1) >= 2 ? put('swing-heavy', 0.15) : put('swing', 0.07, 0.9);
  }

  // ───────── All the time ─────────
  /** Once a frame, after the news. `still`: a sheet lies on the screen and the world stands. */
  update(dt: number, still: boolean): void {
    const w = this.w, h = w.hero;
    for (const l of this.later) if ((l.in -= dt) <= 0) this.play(l.name, null, l.volume); this.later = this.later.filter((l) => l.in > 0);
    if (!still) {
      if (this.resting) { this.resting = false; this.music('', 3); }
      for (const d of this.due) if (d.b.move !== d.move || d.b.stance !== 'act') d.at = -1; else if (d.b.t >= d.at) { this.play(d.name, d.b === h ? null : d.b, d.volume, d.rate); d.at = -1; }
      this.due = this.due.filter((d) => d.at >= 0);
      // The swallow comes 0.45 s after the stopper, and the life with it.
      const sips = h.stance === 'act' && h.move === 'drink'; if (sips && !this.sip && h.t >= 0.17) { this.sip = true; this.play('drink'); } else if (!sips) this.sip = false;
      const u = h.way === 'ground' ? w.ground.under?.(h.x, h.z, h.y) : null, creaks = !!u && u.floor.bears !== undefined && h.load > u.floor.bears; if (creaks && !this.creaks) this.play('too-heavy'); this.creaks = creaks;
      // The mark of the beam he stands at; a load lost by dying needs no word more.
      if (h.load !== this.load) { if (this.load >= 0 && h.stance !== 'dead') this.after(0.9, h.load > this.load ? 'heavier' : 'lighter'); this.load = h.load; }
      this.goes(dt); this.fight(dt); this.lifts(dt); this.far(dt);
    }
    this.place(dt); this.fetch(); this.above(); this.blows(dt, still); this.rests(dt);
    for (const [name, weak] of Object.entries(OVER)) if (this.now.has(name)) for (const q of weak) this.now.delete(q);
    for (const [name, o] of this.now) hear(this.ctx, name, o); this.now.clear();
  }

  /** The feet of the foes: heavy ones are heard at every step, light ones hardly ever. */
  private goes(dt: number): void {
    for (const f of this.w.foes) {
      let q = this.walks.get(f.id); if (!q) this.walks.set(f.id, q = { x: f.x, z: f.z, far: 0, t: 1 + (f.id % 5) });
      const d = Math.hypot(f.x - q.x, f.z - q.z); q.x = f.x; q.z = f.z; if (f.stance === 'dead' || d > 1) continue; q.t -= dt;
      if (f.sort === 'tethered') { if (q.t <= 0) { q.t = 4 + Math.random() * 4; if (f.stance === 'idle') this.play('tied-near', f, 0.9); } continue; }
      if (f.stance !== 'idle') continue; q.far += d;
      const big = f.sort === 'swallower'; if (big && f.lift > 0.3) { if (q.far > 6) { q.far = 0; this.play('gate-drift', f, 0.6); } continue; }
      if (q.far > (big ? 1.7 : f.sort === 'leadback' ? 0.95 : 1.3)) { q.far = 0; big ? this.play('gate-step', f) : f.sort === 'leadback' ? this.play('laden-step', f, 0.9) : this.play('step-' + this.floor(f), f, 0.7); }
    }
  }
  /** The music of the great fight gets lighter as he does; in between he mumbles. */
  private fight(dt: number): void {
    const b = this.w.boss; if (!b || b.stance === 'dead' || !this.song.startsWith('boss')) return;
    const left = b.hp / b.hpMax; this.music(b.lift > 0.3 || left < 0.45 ? 'boss3' : left < 0.68 ? 'boss2' : 'boss1', 1.2, 0.55);
    if ((this.voiceT -= dt) <= 0) { this.voiceT = 7 + Math.random() * 6; if (b.stance === 'idle') this.play('gate-voice', b, 0.9, b.lift > 0.3 ? 1.12 : 1); }
  }
  private lifts(dt: number): void {
    const id = this.liftAt; if (!id) return;
    const at = this.w.lifts.get(id) ?? 0, on = at > 0.001 && at < 0.999; this.liftT += dt;
    if (on && !this.lift) { this.idle.set('lift', 0); this.lift = this.ctx.audio.loop('lift', { volume: 0.8 }); }
    if (!on && (this.lift || this.liftT > 1)) { if (this.lift) this.play('lift-stop'); this.lift?.stop(0.15); this.lift = null; this.liftAt = ''; this.liftT = 0; }
  }

  /** Lets the long ones go that nobody hears any more. */
  private rests(dt: number): void {
    if ((this.idleT += dt) < 1) return;
    const used = new Set([this.song, this.wind ? this.air : '', this.lift ? 'lift' : '', ...this.old.map((o) => o.name)]);
    // All three songs of a great fight stay to its end.
    for (const n of this.idle.keys()) if (used.has(n) || (n.startsWith('boss') && this.song.startsWith('boss'))) this.idle.set(n, 0);
    for (const [n, t] of this.idle) if (t < RESTS) this.idle.set(n, t + this.idleT); else { this.idle.delete(n); this.ctx.release([n]); }
    this.idleT = 0;
  }

  // ───────── The open land ─────────
  /** The sounds of an area come and go with it. */
  private fetch(): void {
    for (const id of Object.keys(PLACES)) {
      const there = this.w.areas.some((a) => a.id === id); if (there === this.got.has(id)) continue;
      if (there) { this.got.add(id); void this.ctx.load(local(id)); } else { this.got.delete(id); this.ctx.release(local(id)); }
    }
  }
  private what(at: Spot): string {
    const f = this.w.areas.flatMap((a) => a.falls ?? []).find((q) => q.at[0] === at.x && q.at[2] === at.z), id = f?.id ?? '';
    if (id.includes('mattress')) return 'drop-mattress'; if (id.includes('clock')) return 'drop-clock';
    return DOWN[Math.abs(Math.round(at.x * 7 + at.z * 13)) % DOWN.length];
  }
  /** Three seconds before something lands it comes loose, a little over one second before it is heard falling. */
  private above(): void {
    const w = this.w, h = w.hero, here = new Set<string>();
    for (const q of w.falls ?? []) {
      const key = q.x + ' ' + q.z, left = q.at - w.now, stage = this.coming.get(key) ?? 0, at = { x: q.x, y: h.y, z: q.z }; here.add(key);
      if (stage < 1) { this.coming.set(key, 1); this.play('drop-loose', at, 1, 1, 40); }
      if (stage < 2 && left <= WHISTLE) { this.coming.set(key, 2); this.play('drop-fall', at, 0.9, 1, 45); }
    }
    for (const k of this.coming.keys()) if (!here.has(k)) this.coming.delete(k);
  }
  /** The place inside the area he stands in, if it has one of its own. */
  private spot(what: (air: string) => boolean): Air | undefined {
    const h = this.w.hero; return this.w.areas.flatMap((a) => (a as { airs?: Air[] }).airs ?? []).find((q) => what(q.air) && Math.hypot(h.x - q.at[0], h.z - q.at[2]) < q.r && Math.abs(h.y - q.at[1]) < 4);
  }
  /** Wind comes in gusts and really stops in between; in a room without walls one is indoors. */
  private blows(dt: number, still: boolean): void {
    this.gust += dt; const open = this.air === 'air-field' || this.air === 'air-heap-top';
    const home = open && !!this.spot((a) => a === 'home'); if (home !== this.home) { this.home = home; if (!still) this.play(home ? 'home-in' : 'home-out', null, 0.8); }
    if (this.doorsIn >= 0 && (this.doorsIn -= dt) < 0) this.play('gust-doors', null, 0.8);
    if (!open || still || home || this.song || (this.gustT -= dt) > 0) return;
    this.gustT = 15 + Math.random() * 25; this.gust = 0; this.play('gust', null, 0.8);
    if (this.gusts++ % 2 === 0 && this.spot((a) => a === 'doors')) this.doorsIn = 0.4;
  }

  // ───────── The place ─────────
  /** Told by the ground itself, so that every new area sounds by its shape: a roof, an abyss beside one, walls all round. */
  private shape(): string {
    const { ground: g, hero: h } = this.w, eye = { x: h.x, y: h.y + 1.6, z: h.z };
    const own = this.spot((a) => a.startsWith('air-')); if (own) return own.air;
    const field = this.w.here === 'field', roof = g.ray(eye, { x: h.x, y: h.y + 16, z: h.z }) < 1;
    if (field) return roof ? 'air-heap-in' : g.under?.(h.x, h.z, h.y + 0.1)?.floor.look === 'junk' ? 'air-heap-top' : 'air-field';
    if (roof) return 'air-hall';
    let shut = 0, open = 0;
    for (let k = 0; k < 8; k++) {
      const x = Math.sin(k * Math.PI / 4), z = Math.cos(k * Math.PI / 4), r = g.ray(eye, { x: h.x + x * 18, y: eye.y, z: h.z + z * 18 }); if (r < 1) shut++;
      if (r * 18 > 6) { const y = g.floorAt(h.x + x * 6, h.z + z * 6, h.y); if (y === null || h.y - y > 12) open++; }
    }
    return shut === 8 ? 'air-pit' : open >= 2 ? 'air-cliff' : 'air-gate';
  }
  private place(dt: number): void {
    if ((this.airT -= dt) <= 0) {
      this.airT = 0.7; const s = this.shape();
      // Only a place one stays in changes the air.
      this.airFor = s === this.airNext ? this.airFor + 1 : 0; this.airNext = s;
      if (s !== this.air && (this.airFor >= 2 && !this.song.startsWith('boss') || !this.air)) { if (this.wind) this.old.push({ l: this.wind, v: this.wind.volume, name: this.air }); this.air = s; this.idle.set(s, 0); this.wind = this.ctx.audio.loop(s, { volume: 0 }); }
    }
    const quiet = this.song === '' ? 1 : this.song === 'lamp' ? 0.5 : 0.35, to = (AIR[this.air] ?? 0.5) * quiet * (this.home ? 0.2 : 1);
    if (this.wind) this.wind.volume += (to - this.wind.volume) * Math.min(1, dt * 0.9);
    for (const o of this.old) { o.v -= dt * 0.25; if (o.v <= 0) o.l.stop(0.1); else o.l.volume = o.v; } this.old = this.old.filter((o) => o.v > 0);
    let near = 0; for (const a of this.w.areas) for (const l of a.lamps) near = Math.max(near, this.loud({ x: l.at[0], y: l.at[1] - 1.7, z: l.at[2] }, 14));
    const v = near * 0.8; if (v > 0.02) { this.flame ??= this.ctx.audio.loop('lamp-near', { volume: 0 }); this.flame.volume = v; } else if (this.flame) { this.flame.stop(0.2); this.flame = null; }
  }
  /** Single sounds from far away, when nothing else happens. */
  private far(dt: number): void {
    if (this.song || this.w.foes.some((f) => f.stance === 'act')) return;
    const one = (of: string[]): string => of[Math.floor(Math.random() * of.length)], inside = this.air === 'air-hall';
    if ((this.farT -= dt) <= 0) { this.farT = 55 + Math.random() * 65; this.play(inside ? 'far-chain' : one(['far-chain', 'far-chain', 'far-fall']), null, inside ? 0.4 : 0.75); }
    if (this.got.has('field') && this.w.here === 'field') return;
    if ((this.ropeT -= dt) <= 0) { this.ropeT = 18 + Math.random() * 28; this.play(this.air === 'air-pit' ? 'far-rope' : inside ? one(['far-rope', 'far-rope', 'paper', 'scale-small']) : one(['far-rope', 'paper']), null, 0.55); }
  }
}
