// Bramblepost, the game on the screen: hands, steps of the world, what every event looks and sounds like, who speaks, music.

import type { Ctx, Loop, SceneDef } from '../../../engine/api/core';
import { Eye } from './camera';
import { SORTS } from './foes';
import { still, STEP, type Wish } from './hero';
import { Hud, Talk } from './hud';
import { Screen } from './kit';
import { broken, chart, cover, help, onward, rest, smith } from './menu';
import { dark, Scene } from './scene';
import { hear } from './sounds';
import type { Line } from './words';
import { PADS } from './land';
import { LANDS, MODELS, needs } from './look';
import { hold, LANDS as SHAPES } from './regions';
import { region, SPOTS, type Spot, type Story } from './things';
import { fresh, World, type Deeds, type News } from './world';

const DEG = 180 / Math.PI;
/** What a finger finds on the screen during the walk. */
export const BUTTONS = ['move', 'jump', 'light', 'dodge', 'heavy', 'horn'];

export class Play {
  world: World; scene: Scene; eye: Eye; s: Screen; hud: Hud; ready = false;
  /** While a sheet of paper lies on the screen the land stands still. */
  open = false;
  private ctx: Ctx; private left = 0; private wish: Wish = still(); private dodgeFor = 0; private sprint = false; private talk: Talk | null = null; private wasCaught = false; private hinted = false;
  private saveT = 20; private downT = 0; private song = ''; private songT = 0; private air: Loop | null = null; private hits = 0; private moved = 0; private lastX = 0; private lastZ = 0; private endT = 0;
  constructor(ctx: Ctx, deeds: Deeds) {
    this.ctx = ctx; this.world = new World(deeds); this.scene = new Scene(ctx, this.world); this.eye = new Eye(this.world, this.scene.stage); this.s = new Screen(ctx); this.s.browse = false;
    this.hud = new Hud(this.s, this.world, this.scene.stage, () => this.map(), () => this.pause(), () => { if (!this.open) this.world.use(); });
    this.lastX = this.world.hero.x; this.lastZ = this.world.hero.z;
  }
  start(): void { this.ready = true; this.ctx.input.capture(true); this.eye.behind(); if (this.world.deeds.time < 5) this.hud.teach('try-move'); }
  save(): void { if (this.world.hero.state !== 'down') this.ctx.save.set('deeds', this.world.keep()); }

  // ───────── sheets of paper ─────────
  private halt(): void { this.open = true; this.s.browse = true; this.ctx.input.controls('none'); this.ctx.input.capture(false); this.wasCaught = false; if (this.air) this.air.volume = 0; }
  private go = (): void => { this.open = false; this.ctx.platform.mayLeave(false); this.s.browse = false; this.ctx.input.controls(BUTTONS); this.ctx.input.capture(true); this.wish = still(); };
  pause(): void { if (this.open || !this.ready || this.downT) return; this.halt(); this.save(); this.ctx.platform.mayLeave(true); rest(this.s, { resume: this.go, map: () => { this.open = false; this.ctx.platform.mayLeave(false); this.map(); }, title: () => { this.ctx.goto('title'); } }); }
  map(): void {
    if (this.open || !this.ready || this.downT) return; this.halt(); hear(this.ctx, 'page');
    chart(this.s, this.world, this.go, (id) => { this.world.post(id); this.eye.behind(); hear(this.ctx, 'page'); this.hud.tell(this.s.say(id)); this.save(); });
  }
  private speak(q: Spot): void {
    const w = this.world, h = w.hero, key = w.says(q.id), s = this.s; this.halt(); s.browse = false; this.scene.talker = q.id;
    // Both are seen from the side.
    h.yaw = Math.atan2(q.x - h.x, q.z - h.z) * DEG;
    this.eye.talk = { x: q.x, y: w.yOf(q), z: q.z, yaw: this.eye.side((q.x + h.x) / 2, w.yOf(q), (q.z + h.z) / 2, h.yaw) };
    const letter = w.deeds.bag.includes(q.id); if (letter) { hear(this.ctx, 'letter'); this.scene.burst('petal', q.x, w.yOf(q) + 1, q.z, 0.3, 1.1); }
    this.talk = new Talk(s, s.say(q.id), region().talk[key].map((l) => s.pick(l)), () => {
      this.talk = null; const got = w.talked(q.id); this.scene.talker = ''; this.eye.talk = null;
      if (got) { hear(this.ctx, 'stamp'); this.hud.tell(s.say('gotStamps', got)); }
      this.save();
      if (w.rules.smith?.(w, q.id)) { s.browse = true; smith(s, w, this.go, () => { hear(this.ctx, 'sharp'); this.hud.tell(s.say('sharpened')); this.save(); }); } else this.go();
      if (key === 'odila-1') this.hud.teach('try-sprint');
    });
  }

  /** Several people speak one after another; `turned` is told every page, `done` the end. */
  act(lines: [who: string, text: Line, name?: string][], turned: (i: number) => void, done: () => void): void {
    const s = this.s; this.halt(); s.browse = false;
    this.talk = new Talk(s, '', lines.map((l) => s.pick(l[1])), () => { this.talk = null; this.scene.talker = ''; this.eye.talk = null; done(); this.go(); }, lines.map(([who, , name]) => name ?? (who ? s.say(who) : '')), (i) => { this.scene.talker = lines[i][0]; turned(i); });
  }
  /** The last sheet of a land. */
  finish(): void { this.endT = 0.6; }

  // ───────── hands ─────────
  private hands(dt: number): void {
    const { input } = this.ctx, w = this.wish, s = input.stick('move'), a = this.eye.yaw / DEG, l = Math.hypot(s.x, s.y), k = l > 0.15 ? Math.min(1, l) / l : 0;
    w.x = (s.x * Math.cos(a) + s.y * Math.sin(a)) * k; w.z = (s.y * Math.cos(a) - s.x * Math.sin(a)) * k;
    // On a phone the blade becomes the hand when somebody or something is near.
    const light = input.pressed('light'), hand = light && input.device !== 'keys' && !!this.world.near;
    w.jump ||= input.pressed('jump'); w.hold = input.down('jump'); w.light ||= light && !hand; w.heavy ||= input.pressed('heavy'); w.heavyHold = input.down('heavy');
    if (input.pressed('horn')) { if (this.world.deeds.horn) w.horn = true; else this.hud.remind(); }
    if (input.pressed('dodge')) w.dodge = true;
    // The dodge button kept down goes on as a sprint, until one stands still.
    this.dodgeFor = input.down('dodge') ? this.dodgeFor + dt : 0; if (this.dodgeFor > 0.28) this.sprint = true; if (l < 0.3 || (this.world.hero.tired && !input.down('dodge'))) this.sprint = false; w.sprint = this.sprint;
    if (this.world.hero.sprinting) this.hud.learned('try-sprint');
    if (input.pressed('use') || hand) this.world.use();
    if (input.pressed('map')) this.map(); else if (input.pressed('menu')) this.pause();
    // Escape gives the mouse back to the browser first; that is a wish for a rest as well.
    if (input.captured) { this.wasCaught = true; this.hinted = true; } else if (this.wasCaught && !this.open) { this.wasCaught = false; this.pause(); } else if (!this.hinted && input.device === 'keys' && this.moved > 9) { this.hinted = true; this.hud.tell(this.s.say('click'), 5); }
  }

  private odd = false; private looked = 0;
  update(dt: number): void {
    if (!this.ready) return;
    const w = this.world, h = w.hero;
    if (this.talk) this.talk.update(dt);
    if (!this.open) {
      this.hands(dt);
      this.left = Math.min(0.1, this.left + dt);
      while (this.left >= STEP && !this.open) { this.left -= STEP; w.step(this.wish); const q = this.wish; q.jump = q.light = q.heavy = q.dodge = q.horn = false; for (const n of w.take()) this.tell(n); }
      this.learn();
      if ((this.saveT -= dt) <= 0) { this.saveT = 20; if (h.grounded && !w.foes.some((f) => f.awake)) this.save(); }
      if (this.downT > 0 && (this.downT -= dt) <= 0) { this.downT = 0; this.halt(); broken(this.s, () => { w.again(); this.eye.behind(); this.go(); this.save(); }); }
      if (this.endT > 0 && (this.endT -= dt) <= 0) { this.halt(); onward(this.s, w, this.go); }
    }
    this.eye.update(dt, this.open ? { x: 0, y: 0 } : this.ctx.input.look, this.ctx.input.device === 'touch');
    const e = this.eye.seen; this.scene.see(e.x, e.z, e.yaw, e.pitch, e.fov, this.ctx.screen.width / this.ctx.screen.height); this.scene.update(dt, w.stop > 0);
    // New scenery is built in every second frame.
    if ((this.odd = !this.odd)) this.scene.work(h.x, h.z, 105);
    this.hud.update(dt, e.yaw, !this.open);
    this.music(dt);
  }

  // ───────── first steps ─────────
  private learn(): void {
    const w = this.world, h = w.hero, u = this.hud; this.moved += Math.min(1, Math.hypot(h.x - this.lastX, h.z - this.lastZ)); this.lastX = h.x; this.lastZ = h.z;
    if (!w.did('try-move') && this.moved > 7) u.learned('try-move');
    // The straw men teach the blade, the board teaches the kite.
    const first = w.deeds.land === 1; if (h.state === 'glide' && h.clasp) u.teach('try-gust');
    if (first && !w.did('try-light') && Math.hypot(h.x + 124, h.z + 116.5) < 6.5) u.teach('try-light');
    if (first && !w.did('try-jump') && (Math.hypot(h.x + 113, h.z + 125) < 8 || (this.moved > 90 && w.did('try-move')))) u.teach('try-jump');
    // Brambles leave the courier in peace until the walk and the look around are learned and the hints about them are gone.
    if (!w.did('looked')) { const l = this.ctx.input.look; this.looked += Math.abs(l.x) + Math.abs(l.y); if (this.looked > 70 && this.moved > 25 && w.deeds.time > 14) w.mark('looked'); }
    if (h.state === 'glide') u.learned('try-jump');
    if (h.state === 'climb') u.learned('try-climb'); else if (first && h.x > -40 && h.x < 60 && h.z > 0 && h.z < 95 && h.y < 40 && !w.deeds.horn) u.teach('try-climb');
  }
  private music(dt: number): void {
    const w = this.world, h = w.hero, near = (p: string, r: number): boolean => Math.hypot(PADS[p].x - h.x, PADS[p].z - h.z) < r;
    const want = w.foes.some((f) => f.awake && f.state !== 'home' && Math.hypot(f.x - h.x, f.z - h.z) < 17) || w.rules.focus?.(w) ? 'fight' : w.rules.songs.find(([p, r]) => near(p, r))?.[2] ?? (dark(w.clock) ? 'night' : 'meadow');
    if (want === this.song) { this.songT = 0; return; }
    this.songT += dt; if (this.song && this.songT < (want === 'fight' ? 0.4 : this.song === 'fight' ? 4 : 2)) return;
    this.song = want; this.songT = 0; this.ctx.audio.music(want, { volume: want === 'fight' ? 0.75 : 0.62, fade: want === 'fight' ? 0.5 : 2 });
  }

  /** What an event sounds like at a distance. */
  sound(name: string, at?: { x: number; z: number }, volume = 1, rate = 1): void { const h = this.world.hero, d = at ? Math.hypot(at.x - h.x, at.z - h.z) : 0, v = volume * Math.max(0, 1 - d / 34); if (v > 0.03) hear(this.ctx, name, { volume: v, rate }); }
  private tell(n: News): void {
    const w = this.world, h = w.hero, s = this.scene, u = this.hud, say = (k: string, v: string | number = ''): string => this.s.say(k, v);
    switch (n.t) {
      // The courier
      case 'step': this.sound(h.built ? 'step-stone' : 'step-grass', undefined, 0.4); if (h.speed > 6.3 && !h.built) s.burst('dust', h.x, h.y + 0.1, h.z, 0.5, 0.4); break;
      case 'jump': case 'leap': case 'vault': this.sound('jump', undefined, 0.7); break;
      case 'land': { const hard = n.hard ?? 0; s.landed = hard > 9 ? 0.26 : 0; this.sound(hard > 15 ? 'thump' : 'land', undefined, 0.75); if (hard > 5) s.burst('dust', h.x, h.y + 0.1, h.z, Math.min(1.5, 0.5 + hard / 20), 0.45); break; }
      case 'grip': this.sound('grip', undefined, 0.6); break;
      case 'straw': { const o = n.spot, y = w.yOf(o) + 1; this.sound(n.heavy ? 'smash' : 'hit'); s.nudge(o.id); s.burst('spark', o.x, y, o.z, n.heavy ? 1.4 : 1, 0.32); s.burst('chips', o.x, y, o.z, 0.9, 0.5); if (++this.hits >= 3) u.learned('try-light'); break; }
      case 'open': u.learned('try-jump'); this.sound('open'); this.air ??= this.ctx.audio.loop('air', { volume: 0 }); this.air.volume = 0.5; break;
      case 'fold': this.sound('fold'); if (this.air) this.air.volume = 0; break;
      case 'splash': this.sound('splash'); if (this.air) this.air.volume = 0; s.ring('wave', h.x, w.place.sea + 0.05, h.z, 0, 2.4, 0.7); break;
      case 'stroke': this.sound('stroke', undefined, 0.7); s.ring('wave', h.x, w.place.sea + 0.05, h.z, 0, 1.3, 0.8); break;
      case 'dodge': this.sound('dodge'); u.learned('try-dodge'); s.burst('dust', h.x, h.y + 0.1, h.z, 0.9, 0.4); break;
      case 'full': this.sound('full'); s.ring('wave', h.x, h.y + 0.15, h.z, 0, 1.5, 0.3); break;
      case 'blow': s.swing(n.name); this.sound(n.name === 'whirl' || n.name === 'cleave' || n.name === 'plunge' ? 'great' : 'swing', undefined, 0.8); if (n.name === 'whirl') u.learned('try-heavy'); if (n.name === 'plunge') { s.ring('wave', h.x, h.y + 0.15, h.z, 0, 3.4, 0.35); s.burst('dust', h.x, h.y + 0.1, h.z, 1.8, 0.5); this.sound('slam', undefined, 0.6); } break;
      case 'horn': this.sound('horn'); for (let i = 0; i < 4; i++) s.ring('gust', h.x + Math.sin(h.yaw / DEG) * 0.8, h.y + 1.1, h.z + Math.cos(h.yaw / DEG) * 0.8, h.yaw, 1.5 + i * 0.35, 0.5, 0.12 + i * 0.09); break;
      case 'wound': this.sound('hurt'); u.wound(); break;
      case 'fine': this.sound('fine'); s.ring('wave', h.x, h.y + 0.9, h.z, 0, 3, 0.5); break;
      case 'died': this.sound('down'); this.downT = 1.7; break;
      case 'sank': u.wound(); break;
      // Brambles
      case 'notice': this.sound('notice', n.foe); u.teach('try-light'); break;
      case 'wind': this.sound(SORTS[n.foe.kind].heavy ? 'groan' : 'wind', n.foe); if (n.foe.act === 'throw') u.teach('try-parry'); else if (w.did('try-light')) u.teach('try-dodge'); break;
      case 'throw': this.sound('dodge', n.foe, 0.8, 1.5); break;
      case 'back': this.sound('crack', n, 0.9, 1.3); s.burst('spark', n.x, n.y, n.z, 1.5, 0.35); u.learned('try-parry'); break;
      case 'burnt': this.sound('bark', n, 0.5, 1.3); s.burst('spark', n.x, n.y, n.z, 1.1, 0.35); break;
      case 'gust': this.sound('open', undefined, 1, 1.25); this.sound('dodge', undefined, 0.8, 0.8); u.learned('try-gust'); for (let i = 0; i < 3; i++) s.ring('gust', h.x, h.y + 1, h.z, h.yaw + 180, 1.2 + i * 0.3, 0.45, i * 0.07); break;
      case 'pounce': this.sound('swing', n.foe, 0.6, 0.8); break;
      case 'sweep': this.sound('great', n.foe, 0.8, 0.8); break;
      case 'stomp': this.sound('slam', n.foe); s.ring('wave', n.foe.x, n.foe.y + 0.2, n.foe.z, 0, 4, 0.4, 0.05); s.burst('dust', n.foe.x, n.foe.y + 0.1, n.foe.z, 2.4, 0.6); break;
      case 'dive': this.sound('dodge', n.foe, 0.9, 1.2); break;
      case 'charge': this.sound('great', n.foe, 0.9, 0.7); break;
      case 'crash': this.sound('smash', n.foe); this.sound('crack', n.foe, 0.7); s.burst('chips', n.foe.x, n.foe.y + 1, n.foe.z, 1.8, 0.6); break;
      case 'thud': this.sound('land', n.foe, 0.6); break;
      case 'hit':
        s.burst(n.bark ? 'chips' : 'spark', n.x, n.y, n.z, n.heavy ? 1.5 : 1.05, 0.32); s.squash(n.foe, n.bark ? 0.4 : n.heavy ? 1.3 : 1); if (!n.bark && n.foe.hp > 0) s.burst('leaves', n.x, n.y, n.z, 0.8, 0.45);
        this.sound(n.bark ? 'bark' : n.heavy ? 'smash' : 'hit'); if (n.bark) u.teach('try-bark'); else { this.hits++; if (SORTS[n.foe.kind].heavy) u.learned('try-bark'); if (this.hits === 3) u.learned('try-light'); }
        break;
      case 'bark': this.sound('crack'); s.burst('chips', n.foe.x, n.foe.y + 1.1, n.foe.z, 2.4, 0.7); break;
      case 'killed': this.sound('fall', n.foe); s.burst('leaves', n.foe.x, n.foe.y + SORTS[n.foe.kind].tall * 0.5, n.foe.z, SORTS[n.foe.kind].heavy ? 2.4 : 1.6, 0.8); s.burst('paper', n.foe.x, n.foe.y + 0.8, n.foe.z, 1, 0.9); if (w.did('try-light') && w.did('try-dodge') && !w.foes.some((f) => f.awake)) u.teach('try-heavy'); break;
      // Things and people
      case 'near': break;
      case 'talk': this.speak(n.spot); break;
      case 'read': this.halt(); this.s.browse = false; hear(this.ctx, 'page'); this.talk = new Talk(this.s, say(n.spot.what ?? 'board'), (region().talk[n.spot.id] ?? []).map((l) => this.s.pick(l)), () => { this.talk = null; this.go(); }); break;
      case 'rested': this.sound('rest'); u.tell(say('rested')); s.ring('wave', h.x, h.y + 0.2, h.z, 0, 2.6, 0.7); this.save(); break;
      case 'found': this.sound('stamp'); u.tell(say('found') + '  ' + say(n.id)); break;
      case 'chest': this.sound('chest'); s.got = 1.5; s.burst('paper', n.spot.x, w.yOf(n.spot) + 0.8, n.spot.z, 1, 1); this.sound('find', undefined, 0.8); u.card(({ stamps: 'stamp', blade: 'do-heavy', post: 'letter' } as Record<string, string>)[n.what] ?? 'do-jump', say(n.what, n.n), say(n.what + (n.what === 'post' && w.deeds.land > 2 ? w.deeds.land : '') + 'Text', n.what === 'gust' ? this.s.key('dodge') : '')); this.save(); break;
      case 'gothorn': s.got = 1.8; this.sound('horn'); u.card('do-horn', say('gothorn'), say('gothornText', this.s.key('horn'))); this.save(); break;
      case 'bell': this.sound('bell', undefined, 1, 0.9 + n.n * 0.1); s.nudge(n.spot.id); s.ring('wave', n.spot.x, w.yOf(n.spot) + 1.4, n.spot.z, 0, 4, 0.7); u.tell(say('bells', n.n)); break;
      case 'bells-out': u.tell(say('bellsOut'), 3.5); break;
      case 'opened': this.sound(n.id === 'fog' ? 'healed' : 'gate'); if (n.id.startsWith('gate-')) { this.endT = 4.2; const g = SPOTS.find((q) => q.id === n.id)!; for (let i = -1; i < 2; i++) s.burst('petal', g.x + i * 8, w.yOf(g) + 3, g.z - 2, 1.2, 2); } else if (n.id.startsWith('door-')) u.tell(say('opened1'), 3.5); else u.tell(say('opened-' + n.id), 4.5); this.save(); break;
      case 'heart': s.nudge(n.spot.id); s.burst('leaves', n.spot.x, w.yOf(n.spot) + 1.2, n.spot.z, 1.4, 0.5); this.sound(n.left < 0 ? 'bark' : 'smash'); if (n.left < 0) u.tell(say('guarded')); break;
      case 'healed': this.sound('healed'); for (let i = 0; i < 3; i++) s.burst('petal', n.spot.x + (i - 1) * 3, w.yOf(n.spot) + 1, n.spot.z + (i % 2) * 3, 1 + i * 0.4, 1.8); u.tell(say('healed'), 3.5); this.save(); break;
      case 'flit': { const q = w.strays.find((x) => x.spot.id === n.id); this.sound('bird', q); break; }
      case 'caught': { const q = w.strays.find((x) => x.spot.id === n.id); if (q) s.burst('paper', q.x, q.y, q.z, 1.1, 0.8); this.sound('catch'); u.tell(this.s.say('stray', n.n, w.strayed)); this.save(); break; }
      case 'seal': this.sound('find'); u.card('seal', say('seal'), say(w.deeds.land === 1 ? 'sealText' : 'sealText2')); break;
      case 'own': s.view.tell?.(n, this); break;
      case 'leave': void this.travel(n.exit.to, n.exit.at); break;
    }
  }
  /** Over the border: what was done goes along, the other land is built behind the curtain. The platform opens the land ahead. */
  private async travel(to: number, at: { x: number; y: number; z: number; yaw: number }): Promise<void> {
    this.halt(); this.s.browse = false; hear(this.ctx, 'page');
    const land = this.world.deeds.land; if (to > land) await this.ctx.content.result('lands', land - 1, { won: true });
    this.ctx.save.set('deeds', { ...this.world.keep(), land: to, ...at }); this.ctx.goto('play');
  }
  help(): void { this.halt(); help(this.s, this.go); }
}

let play: Play | null = null;
export function playScene(): SceneDef {
  return {
    async enter(ctx, data) {
      play = null; const old = (data as { fresh?: boolean } | undefined)?.fresh ? null : ctx.save.get<Deeds | null>('deeds', null), curtain = new Screen(ctx); curtain.browse = false; const lid = cover(curtain);
      await ctx.time.wait(0.05);
      const deeds: Deeds = old ? { ...fresh(), ...old } : fresh();
      // A journey from before the platform kept the lands goes on in the furthest one that is open.
      const open = ctx.content.reached('lands') + 1; if (deeds.land > open) Object.assign(deeds, { land: open }, SHAPES[open].start);
      hold(deeds.land, await ctx.content.get<Story>('lands', deeds.land - 1));
      // The files of the other lands go, those of this one come.
      ctx.release(Object.entries(LANDS).filter(([id]) => +id !== deeds.land).flatMap(([, l]) => l).filter((k) => (MODELS[k] || /^sheet|^g-/.test(k)) && !LANDS[deeds.land].includes(k))); await ctx.load(needs(deeds.land));
      const p = new Play(ctx, deeds), h = p.world.hero; let n = 0;
      while (p.scene.work(h.x, h.z, 105)) if (++n % 3 === 0) await ctx.time.wait(0.001);
      p.start(); play = p; lid.lift();
    },
    update(_ctx, dt) { play?.update(dt); },
    leave() { play = null; },
  };
}
