// Small Weather, the small things one does together: the walk, the music box, stroking, leaving it alone.
import type { Actor } from '../../../engine/api/core';
import type { Cloud } from './cloud';
import * as FX from './effects';
import { clamp, CREAM, easeOut, Heap, INK, L, W, type Stage } from './kit';
import { DRIFT, type MoteId, type PlaceId, type TuneId } from './rules';
import { hear, MUSIC } from './sounds';
import { pick, WORDS } from './words';

let strip: Actor[] = [];
/** Takes the strip with the help away. */
export function hush(): void { for (const a of strip) if (a.alive) a.kill(); strip = []; }
/** A line of help on a strip of paper, gone after a while. There is never more than one. */
export function hint(s: Stage, text: string, y: number, layer: number, hold = 4.5): void {
  const size = 27, lines = s.wrapped(text, size, 560), n = lines.split('\n').length;
  const all: Actor[] = [s.panel('ui-paper', 0, y, 640, 56 + n * 36, layer), s.text(0, y, lines, size, INK, layer + 1)];
  hush();
  strip = all;
  const fade = (alpha: number): void => { for (const a of all) if (a.alive) a.alpha = alpha; };
  void s.run(0.3, fade).then(() => s.run(0.5, (k) => fade(1 - k), hold)).then(() => { for (const a of all) if (a.alive) a.kill(); });
}

const WALK = 14;
/** The walk: things drift by, and the cloud eats what it touches. Resolves to what it has eaten. */
export async function drift(s: Stage, c: Cloud, place: PlaceId, name: string, help: boolean): Promise<Partial<Record<MoteId, number>>> {
  const { ctx } = s, got: Partial<Record<MoteId, number>> = {}, h = new Heap(), rnd = ctx.random;
  await ctx.load(['bg-' + place]);
  const veil = h.add(s.box(0, 0, 1700, 1700, CREAM, L.trip + 30));
  await s.run(0.35, (k) => { veil.alpha = k; });
  if (MUSIC.walk) ctx.audio.music('walk', { volume: 0.5, fade: 0.6 });
  const far = h.add(s.pic('bg-' + place, 0, 0, L.trip, 1.12));
  c.depth = L.tripCloud; c.jump(-60, -40); c.size *= 0.62; c.open = false; c.haste = 5;
  void s.run(0.5, (k) => { veil.alpha = 1 - k; });
  const share = DRIFT[place], kinds = (Object.keys(share) as MoteId[]).reduce<MoteId[]>((all, m) => { for (let i = 0; i < (share[m] ?? 0); i++) all.push(m); return all; }, []);
  // Every kind comes in its fair share, in an order that is never the same.
  const bag: MoteId[] = [];
  const next = (): MoteId => { if (!bag.length) for (const m of kinds) bag.splice(Math.floor(rnd.next() * (bag.length + 1)), 0, m); return bag.pop()!; };
  const motes: { a: Actor; id: MoteId; y: number; v: number; t: number; up: number }[] = [];
  const bar = h.add(s.bar(0, 590, 420, 16, L.tripHud, 0));
  if (help) hint(s, pick(WORDS[ctx.input.device === 'touch' ? 'walkHelp' : 'walkKeys'], s.lang).split('*').join(name), -520, L.tripHud);
  let t = 0, wait = 0.5, lane = 0, row = 0;
  s.steer = false;
  await new Promise<void>((done) => {
    s.each((dt) => {
      t += dt;
      far.x = 40 - 80 * Math.min(1, t / WALK);
      bar.set(t / WALK);
      const st = ctx.input.stick('walk'), p = ctx.input.pointer;
      if (Math.hypot(st.x, st.y) > 0.2) { c.tx = clamp(c.tx + st.x * 620 * dt, -300, 300); c.ty = clamp(c.ty + st.y * 620 * dt, -400, 480); }
      else if (p.down || p.pressed) { c.tx = clamp(p.x, -300, 300); c.ty = clamp(p.y + (ctx.input.device === 'touch' ? 70 : 0), -400, 480); }
      if ((wait -= dt) < 0 && t < WALK - 2.4) {
        wait = 0.52;
        // Lanes far from the last one, so that one cannot have everything.
        lane = (lane + 2 + Math.floor(rnd.next() * 3)) % 6;
        const id = next(), y = -330 + lane * 145 + rnd.next() * 50;
        motes.push({ a: s.pic('k-' + id, W / 2 + 70, y, L.tripThing), id: id, y: y, v: 170 + rnd.next() * 90, t: rnd.next() * 6, up: 0 });
      }
      for (let i = motes.length - 1; i >= 0; i--) {
        const m = motes[i];
        m.t += dt;
        if (m.up) {
          m.up += dt * 5;
          m.a.x += (c.x - m.a.x) * Math.min(1, dt * 14); m.a.y += (c.y - m.a.y) * Math.min(1, dt * 14);
          m.a.scaleX = m.a.scaleY = Math.max(0.01, 1 - m.up);
          if (m.up >= 1) { m.a.kill(); motes.splice(i, 1); }
          continue;
        }
        m.a.x -= m.v * dt; m.a.y = m.y + Math.sin(m.t * 1.5) * 16; m.a.angle = Math.sin(m.t * 1.1) * 10;
        if (Math.hypot((m.a.x - c.x) / (c.wide + 22), (m.a.y - c.y) / 88) < 1) {
          m.up = 0.01; m.a.layer = L.tripCloud + 5;
          got[m.id] = (got[m.id] ?? 0) + 1;
          hear(ctx, 'catch', { volume: 0.6, rate: 1 + Math.min(8, row++) * 0.03 });
          s.fx.burst(FX.CRUMBS, m.a.x, m.a.y, { layer: L.tripHud - 2 });
          c.push(1.1); c.feel('joy', 0.7);
        } else if (m.a.x < -W / 2 - 80) { m.a.kill(); motes.splice(i, 1); row = 0; }
      }
      if (t >= WALK) done();
    }, () => t < WALK);
  });
  s.steer = true;
  if (MUSIC.home) ctx.audio.music('home', { volume: 0.5, fade: 1.5 });
  await s.run(0.4, (k) => { veil.alpha = k; });
  for (const m of motes) m.a.kill();
  h.clear();
  const off = s.box(0, 0, 1700, 1700, CREAM, L.trip + 30);
  c.depth = L.cloud; c.size /= 0.62; c.haste = 2.4; c.jump(0, 190); c.open = true;
  void s.run(0.5, (k) => { off.alpha = 1 - k; }).then(() => off.kill());
  return got;
}

/** Steps from the first note, and how long each lasts in beats. The melodies are our own. */
const TUNES: Record<TuneId, { beat: number; notes: [number, number][] }> = {
  lull: { beat: 0.62, notes: [[7, 2], [4, 1], [5, 2], [2, 1], [4, 1], [2, 1], [-1, 1], [0, 2]] },
  march: { beat: 0.44, notes: [[0, 1], [0, 1], [4, 1], [7, 2], [4, 1], [5, 1], [9, 1], [7, 2], [12, 1]] },
  waltz: { beat: 0.46, notes: [[4, 2], [7, 1], [12, 2], [11, 1], [9, 2], [5, 1], [7, 2], [4, 1], [0, 2]] },
};
/** The music box. Resolves to the share of notes struck in time; the melody is heard either way. */
export async function tune(s: Stage, c: Cloud, id: TuneId, help: boolean): Promise<number> {
  const { ctx } = s, h = new Heap(), song = TUNES[id], comb = -210, y = -350, speed = 250;
  if (MUSIC.home) ctx.audio.music(null, { fade: 0.4 });
  h.add(s.panel('ui-paper', 0, y, 670, 170, L.hud));
  h.add(s.box(comb, y, 10, 112, '#c9a469', L.hud + 1, 5));
  const ring = h.add(s.ctx.world.spawn({ x: comb, y: y, shape: { kind: 'circle', radius: 44, color: '#f0bd4f55' }, layer: L.hud + 1 }));
  h.add(s.pic('i-music', comb, y + 125, L.hud + 2, 0.8));
  if (help) hint(s, s.say('musicHelp'), -520, L.hud, 5);
  let at = 2.1;
  const notes = song.notes.map(([step, beats]) => { const n = { a: h.add(s.pic('k-note', 900, y, L.hud + 3, 0.8)), at: at, step: step, state: 0, up: 0 }; at += beats * song.beat; return n; });
  const end = at + 0.7;
  let t = 0, hits = 0;
  s.steer = false; c.open = false;
  await new Promise<void>((done) => s.each((dt) => {
    t += dt;
    if (ctx.input.pointer.pressed || ctx.input.pressed('use')) {
      const n = notes.filter((v) => !v.state && Math.abs(v.at - t) < 0.2).sort((a, b) => Math.abs(a.at - t) - Math.abs(b.at - t))[0];
      if (n) {
        n.state = 1; hits++;
        hear(ctx, 'pling', { volume: 0.9, rate: Math.pow(2, n.step / 12) });
        s.fx.burst(FX.CRUMBS, comb, y, { layer: L.hud + 5 });
        c.push(hits % 2 ? 2 : -1.6); c.feel('joy', 0.8); c.tx = hits % 2 ? 46 : -46;
      }
    }
    for (const n of notes) {
      if (n.state === 1) { n.up += dt * 2.4; n.a.y = y + 90 * easeOut(Math.min(1, n.up)); n.a.alpha = Math.max(0, 1 - n.up); continue; }
      n.a.x = comb + (n.at - t) * speed;
      n.a.visible = n.a.x < 290;
      // A missed note sounds by itself, softly.
      if (!n.state && t > n.at + 0.2) { n.state = 2; hear(ctx, 'pling', { volume: 0.28, rate: Math.pow(2, n.step / 12) }); }
      if (n.state === 2) n.a.alpha = clamp((n.a.x + 300) / 60, 0, 0.5);
    }
    ring.scaleX = ring.scaleY = 1;
    if (t >= end) done();
  }, () => t < end));
  h.clear(); s.steer = true; c.open = true; c.tx = 0;
  if (MUSIC.home) ctx.audio.music('home', { volume: 0.5, fade: 1.5 });
  return hits / notes.length;
}

/** Stroking: with the finger over it, or left and right in turn. */
export async function caress(s: Stage, c: Cloud, name: string, help: boolean): Promise<void> {
  const h = new Heap(), keys = s.ctx.input.device !== 'touch';
  let far = 0, side = 0, idle = 0;
  c.tx = 0; c.ty = 120;
  const bar = h.add(s.bar(0, -190, 320, 20, L.hud, 0));
  if (help) hint(s, s.say(keys ? 'strokeKeys' : 'strokeHelp').split('*').join(name), -400, L.hud, 6);
  c.onStroke = (d) => { far += d; idle = 0; };
  s.steer = false;
  await new Promise<void>((done) => s.each((dt) => {
    const x = s.ctx.input.stick('walk').x, now = Math.abs(x) > 0.5 ? Math.sign(x) : 0;
    if (now && now !== side) { side = now; c.rub(150); c.tx = now * 24; }
    // Whoever does not know how is not kept waiting.
    if ((idle += dt) > 9) far += 500 * dt;
    bar.set(far / 1500);
    if (far >= 1500) done();
  }, () => far < 1500));
  c.onStroke = null; s.steer = true; c.tx = 0;
  h.clear();
}

/** Left alone it does something of its own. */
export async function solo(s: Stage, c: Cloud, way: number): Promise<void> {
  c.open = false;
  if (way === 0) { c.mood = 'sleep'; c.ty = 40; c.tx = 90; await s.wait(4.2); c.feel('glad', 1.5); }
  else if (way === 1) {
    // Out over the roofs for a moment, small and far away.
    const size = c.size;
    c.haste = 1.3; c.tx = 170; c.ty = 60; c.size = size * 0.26;
    await s.wait(1.9);
    c.tx = -170; c.ty = 120; await s.wait(2);
    c.haste = 2; c.size = size; c.tx = 0; c.ty = 150; c.feel('joy', 1.6); await s.wait(1);
    c.haste = 2.4;
  } else {
    for (let i = 0; i < 4; i++) { c.tx = [-190, 60, 190, 0][i]; c.ty = [250, 330, 190, 150][i]; c.feel(i % 2 ? 'oh' : 'plain', 1.1); s.fx.burst(FX.SWIRL, c.x, c.y, { layer: L.cloud - 1, scale: 0.6 }); await s.wait(1.05); }
  }
  c.mood = 'plain'; c.tx = 0; c.ty = 150; c.open = true;
}
