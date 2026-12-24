// A song in the air: the wind hums a line, the kite hums it back. What was flown stays in the sky.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, ready } from './art';
import { AMBER, clamp, easeOut, Heap, INK, PAPER, SLATE, SOFT, Stage, wrap, Z } from './kit';
import { Flight, groupOf, heightAt, Judge, KITES, noteAt, ownPhrases, paperFor, phrases, SONGS, SPEEDS, starsOf, unitsOf, type Own, type Phrase } from './rules';
import { Aloft, cloth, homeOf, INKS, LEFT, outdoors, Picture, STEP, Trace, warm, WIDE, Y } from './sky';
import { hear, rateOf } from './sounds';
import { load, once, open, pack, save } from './state';
import { AMAN, NAME_A, NAME_B, SONG } from './words';

export interface What { song?: number; own?: Own; evening?: boolean }
const HINT: Record<string, string> = { slope: 'hold', quilt: 'breath', brook: 'ring', school: 'slide', paddy: 'heavy', frogs: 'leap', well: 'two', peaks: 'other', geese: 'geese', snow: 'shadow', pair: 'pair', villages: 'mixed' };

export function flyScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), w = (data ?? { song: 0 }) as What, i = w.song ?? -1, song = SONGS[i], own = w.own, season = song ? song.season : own ? own.season : 2, speed = song ? song.speed : own ? SPEEDS[own.speed] : 1.5;
  const list: Phrase[] = song ? phrases(i) : own ? ownPhrases(own) : [], id = song?.id ?? '', twin = id === 'pair', hidden = id === 'snow', kite = KITES.find((k) => k.id === g.kite)!;
  s.flying = true; ctx.platform.event('level_start', { level: song ? i + 1 : own ? 'own' : 'evening', kite: g.kite }); ctx.platform.mayLeave(!!w.evening);
  cloth(s, () => {
    // ───────── the place ─────────
    const place = outdoors(s, season), aman = pic(ctx, 'aman-wait' + season, -486, -112, Z.water, 0.82); warm(ctx, ['aman-pull' + season, 'aman-glad' + season, 'glow', 'leaf', 'dot', 'star', 'star-off']);
    const picture = song ? new Picture(s, i, Z.far, 0.1) : null, hand = (): { x: number; y: number } => (ended ? { x: -478, y: -150 } : { x: -438, y: -106 + (held() ? 22 : 0) }), color = INKS[g.kite], color2 = '#4f86a8';
    const flights = [new Flight(kite, season === 1, g.tail)]; if (twin) flights.push(new Flight(kite, false, g.tail)); const kites = [new Aloft(s, g.kite, g.tail, hand)]; if (twin) { kites.push(new Aloft(s, 'swallow', null, hand, 0.8)); flights[1].h = 1; }
    const voice = flights.map(() => ctx.audio.loop('voice', { volume: 0 })), wind = ctx.audio.loop('wind', { volume: 0 }), far = id === 'peaks' || id === 'villages' || w.evening ? ctx.audio.loop('far', { volume: 0 }) : null;
    const guides = Array.from({ length: 8 }, (_, k) => { const a = s.box(LEFT + WIDE / 2, Y(k + 1), WIDE + 40, 2, '#8b8592', Z.far + 1); a.alpha = 0.32; a.visible = g.steps; return a; });
    const shade = hidden ? pic(ctx, 'shade', 0, 0, Z.water, 1) : null, other = far && !w.evening ? pic(ctx, 'k-carp', 430, 40, Z.far + 2, 0.34) : null; if (other) other.alpha = 0;

    // ───────── what is told ─────────
    s.panel(-486, -262, 172, 26, Z.hud, PAPER); const power = s.box(-486, -262, 156, 12, '#7fae72', Z.hud + 1, 6);
    s.button({ x: 586, y: 312, w: 84, h: 62, label: 'II', size: 27, layer: Z.hud, tag: 'pause', go: rest }); s.onBack = rest;
    s.button({ x: 470, y: 312, w: 128, h: 62, label: '1–8', size: 25, layer: Z.hud, tag: 'steps', go: () => { g.steps = !g.steps; save(ctx); for (const a of guides) a.visible = g.steps; } });
    const chip = new Heap(); let chipText = ''; function tell(t: string, warmth = false): void { if (t === chipText) return; chipText = t; chip.clear(); if (!t) return; const n = [...t].reduce((a, c) => a + (c >= '\u2e80' ? 1 : 0.56), 0) * 32 + 60; chip.add(s.panel(0, 312, n, 62, Z.hud, warmth ? { ...PAPER, color: '#f3917c', color2: '#e0705a', border: { color: '#8a3a2c', width: 2 } } : SLATE)); chip.add(s.text(0, 312, t, 32, warmth ? '#fffaf0' : INK, Z.hud + 2)); }
    const tip = new Heap(); let tipLeft = 0; function hint(t: string, stay = 5): void { tip.clear(); tipLeft = stay; const v = wrap(t, 29, 780), n = v.split('\n').length, long = Math.max(...v.split('\n').map((q) => [...q].reduce((a, c) => a + (c >= '\u2e80' ? 1 : 0.56), 0))) * 29; tip.add(s.panel(80, -300, long + 70, 26 + n * 36, Z.hud, PAPER)); tip.add(s.text(80, -300, v, 29, INK, Z.hud + 2)); }
    const ticks: { a: Actor; u: number; on: boolean }[] = [];
    function marks(p: Phrase): void { clearMarks(); const n = p.options[0], T = unitsOf(n); let at = 0; for (const v of n) { const x = LEFT + (at / T) * WIDE, wide = v.units > 1 ? ((v.units - 0.35) / T) * WIDE : 10, a = s.box(x + wide / 2, -176, wide, 10, '#ffffff', Z.water + 1, 5); a.alpha = 0.75; ticks.push({ a: a, u: at, on: false }); at += v.units; } }
    function clearMarks(): void { for (const t of ticks) t.a.kill(); ticks.length = 0; }

    // ───────── the hands ─────────
    interface Grip { id: number; y0: number; x0: number; h0: number; hand: number; side: number; path: { x: number; y: number; t: number }[]; spin: number; last: number }
    let grips: Grip[] = [], keyHand = 3, keyHeld = false, spread = 2, repeat = 0, now = 0, paused = false; const hands = [3, 1];
    function held(): boolean { return keyHeld || grips.length > 0; }
    let rings = 0, ringing = 0, slides = 0;
    function reach(dt: number): void {
      const I = ctx.input; if (s.deep) { grips = []; keyHeld = false; return; }
      for (const f of I.pointers) {
        const q = grips.find((v) => v.id === f.id);
        if (f.pressed && !s.under(f.x, f.y)) { const side = twin && grips.length ? 1 - grips[0].side : 0; grips.push({ id: f.id, y0: f.y, x0: f.x, h0: flights[side].h, hand: flights[side].h, side: side, path: [], spin: 0, last: 0 }); }
        else if (q && !f.down) grips = grips.filter((v) => v !== q);
        else if (q) { q.hand = q.h0 + (f.y - q.y0) / STEP; if (q.hand > 8.4) { q.y0 = f.y - (8.4 - q.h0) * STEP; q.hand = 8.4; } if (q.hand < 0.6) { q.y0 = f.y - (0.6 - q.h0) * STEP; q.hand = 0.6; } circle(q, f.x, f.y); if (twin && grips.length === 1) spread = clamp(2 + (f.x - q.x0) / 130, 0, 5); }
      }
      const was = keyHeld; keyHeld = I.down('pull'); if (keyHeld && !was) { keyHand = Math.round(flights[0].h); repeat = 0; }
      const st = I.stick('walk'); repeat -= dt;
      if (Math.abs(st.y) > 0.5) { if (repeat <= 0) { keyHand = clamp(keyHand + Math.sign(st.y), 1, 8); repeat = repeat < -0.5 ? 0.26 : 0.15; } } else if (Math.abs(st.x) > 0.5) { if (repeat <= 0) { if (twin) spread = clamp(spread - Math.sign(st.x), 0, 5); else flower(1); repeat = 0.5; } } else repeat = Math.min(repeat, -0.6);
      if (keyHeld) { hands[0] = keyHand; hands[1] = keyHand - spread; } for (const q of grips) hands[q.side] = q.hand; if (twin && grips.length === 1) hands[1 - grips[0].side] = grips[0].hand + (grips[0].side ? spread : -spread);
    }
    /** A small ring drawn with the finger: what counts is its middle, not its edge. */
    function circle(q: Grip, x: number, y: number): void {
      q.path.push({ x: x, y: y, t: now }); while (q.path.length && now - q.path[0].t > 0.7) q.path.shift();
      if (q.path.length < 6) return; const mx = q.path.reduce((a, p) => a + p.x, 0) / q.path.length, my = q.path.reduce((a, p) => a + p.y, 0) / q.path.length, r = Math.hypot(x - mx, y - my) / STEP, a = Math.atan2(y - my, x - mx); let d = a - q.last; d -= Math.round(d / 6.283) * 6.283; q.last = a;
      if (r > 0.16 && r <= kite.ring + 0.1 && Math.abs(d) < 1.6 && Math.max(...q.path.map((p) => p.x)) - Math.min(...q.path.map((p) => p.x)) > STEP * 0.28) q.spin = Math.sign(d) === Math.sign(q.spin) || !q.spin ? q.spin + d : d; else q.spin *= 0.8;
      if (Math.abs(q.spin) > 1.7) { ringing = 0.14; q.hand = q.h0 + (my - q.y0) / STEP; } if (Math.abs(q.spin) > 6) { q.spin = 0; flower(0); }
    }
    let onLong = -1; function flower(byKey: number): void { if (kind !== 'fly' || onLong < 0) return; if (byKey) { if (onLong === lastRing) return; lastRing = onLong; } rings++; kites[0].loop = 1; hear(ctx, 'ring', { volume: 0.7 }); s.float(kites[0].x, kites[0].y + 74, '+1', 28, AMBER, 0.3); s.fx.burst({ look: 'soft', count: 8, life: [0.5, 0.9], speed: [50, 120], size: [13, 4], color: ['#fff3c4', '#ffffff'], pickColor: true, alpha: [1, 0] }, kites[0].x, kites[0].y); }
    let lastRing = -1;

    // ───────── one after another ─────────
    let kind: 'intro' | 'listen' | 'gap' | 'fly' | 'after' | 'end' | 'evening' = w.evening ? 'evening' : 'intro', t = 0, n = 0, inGroup = 0, start = 0, trace: Trace | null = null, mine: Trace[] = [], judge: Judge[] = [], samples: number[] = [], run = 0, geese: { a: Actor; x: number; dy: number }[] = [], hums: Trace[] = [], ended = false, idle = 0, sung = false;
    const fits: boolean[] = [], lines: string[] = [], group = song ? groupOf(i) : 1, gapTime = Math.max(0.75, 1.4 / speed), learning = id === 'thaw' ? [0, 1] : null; let lesson = 0;
    const name = song ? s.line(SONG[i]) : own ? `${s.line(NAME_A[own.name >> 4])}${s.lang === 'en' ? ' ' : ''}${s.line(NAME_B[own.name & 15])}` : '';
    if (!w.evening) { const a = s.sign(80, 40, name, s.lang === 'en' ? 78 : 92, INK, Z.hud + 3); a.alpha = 0; void s.run(0.7, (k) => { a.alpha = k; }, 0.3).then(() => s.run(0.7, (k) => { a.alpha = 1 - k; }, 1)).then(() => a.kill()); } else { hint(s.say('evenNote'), 6); aman.setImage(ready(ctx, 'aman-wait2')); }

    async function rest(): Promise<void> {
      if (paused || ended) return; paused = true; quiet(); ctx.platform.mayLeave(true); hear(ctx, 'back');
      const a = await s.ask(s.say('pause'), name, [s.say('go'), s.say('again'), s.say('leave')], 0);
      if (a === 1) { ctx.goto('fly', w); return; } if (a === 2) { ctx.goto(song ? 'songs' : own ? 'write' : 'title'); return; }
      ctx.platform.mayLeave(!!w.evening); paused = false; grips = []; if (kind === 'fly' || kind === 'listen') again();
    }
    /** After a pause the line begins once more. */
    function again(): void { for (const m of mine) m.kill(); mine = []; trace?.kill(); trace = null; if (kind === 'fly') { t = -gapTime; begin(); kind = 'gap'; } else listen(); }
    function quiet(): void { wind.volume = 0; for (const v of voice) v.volume = 0; if (far) far.volume = 0; }
    const T = (p: Phrase): number => unitsOf(p.options[0]) / speed;
    function listen(): void {
      kind = 'listen'; t = -0.25; const p = learning && lesson < 2 ? list[learning[lesson]] : list[n], how = p.how;
      if (how === 'known' && !(learning && lesson < 2)) { gap(); return; }
      tell(s.say('listen')); if (how === 'half') hint(s.say('half'), 3.4); if (how === 'up') hint(s.say('up'), 3.4); if (how === 'back') { hint(s.say('backward'), 3.4); }
      trace = new Trace(s, '#4c5a78', 8, Z.water, 1); if (how !== 'back') marks(p);
    }
    function gap(): void { kind = 'gap'; t = -gapTime; tell(s.say('turn'), true); begin(); }
    function begin(): void { const p = list[n]; marks(p); judge = flights.map((_, k) => new Judge(p.options, speed, k * 2)); samples = []; mine = flights.map((_, k) => new Trace(s, k ? color2 : color, 9, hidden ? Z.back - 5 : Z.tree - 2)); geese = []; if (id === 'geese' && n % 2) for (let k = 0; k < 5; k++) geese.push({ a: pic(ctx, k % 2 ? 'goose' : 'goose2', -900, 0, Z.tree + 2, 0.8), x: -760 - k * 84, dy: -Math.abs(k - 2) * 22 }); lastRing = -1; }
    function finishLine(): void {
      const good = judge.length > 1 ? judge.every((j) => j.share >= 0.6) && judge.reduce((a, j) => a + j.share, 0) / 2 >= 0.7 : judge[0].closed, k = n; fits[k] = good; lines[k] = pack(samples); run = good ? run + 1 : 0;
      if (good) { hear(ctx, 'closed', { volume: 0.55 }); if (g.tail === 'rings') hear(ctx, 'chime', { rate: [1, 1.1225, 1.2599, 1.4983, 1.6818, 2][Math.min(5, run - 1)], volume: 0.6 }); s.float(80, Y(8) + 26, s.say('closed'), 34, AMBER, 0.5); aman.setImage(ready(ctx, 'aman-glad' + season)); if (g.kite === 'centipede' && list[k].options[0].some((v) => v.from !== v.to)) slides += 2; } else { hear(ctx, 'open', { volume: 0.5 }); s.float(80, Y(8) + 26, s.say('open'), 30, SOFT, 0.5); }
      const all = mine; mine = []; const mid = samples.reduce((a, v) => a + Y(v), 0) / Math.max(1, samples.length); all.forEach((m, q) => { if (hidden) for (const b of m.bits) b.a.layer = Z.water; if (!good) m.dashed(); if (q) m.fade(0, 1.2); else if (picture) { m.bend(homeOf(i, k, mid), 1.3, 0.55); picture.traces.push(m); if (!good) void s.wait(1.3).then(() => m.bits.forEach((b) => { b.a.alpha = 0.6; })); } else { const y = 230 - (k % 8) * 44, x = -40 + Math.floor(k / 8) * 320; m.bend((a, b) => [x + ((a - LEFT) / WIDE - 0.5) * 290, y + (b - mid) * 0.12], 1.3, 0.5); } });
      picture?.show(k, good ? 0.62 : 0.2, 1.4); for (const h of hums) h.fade(0); hums = []; clearMarks(); for (const q of geese) q.a.kill(); geese = [];
    }
    function follow(): void { n++; inGroup++; if (inGroup < group && n < list.length) { gap(); return; } inGroup = 0; start = n; if (n >= list.length) { finale(); return; } listen(); }

    s.each((dt) => {
      if (tipLeft > 0 && (tipLeft -= dt) <= 0) tip.clear();
      if (paused) return; now += dt; ringing = Math.max(0, ringing - dt); reach(dt); const h = held();
      if (kind === 'intro') { t += dt; if (t > 2.6) { if (HINT[id] && id !== 'slope') hint(s.say(twin && ctx.input.device !== 'touch' ? 'pairOne' : HINT[id]), 7); listen(); } }
      else if (kind === 'listen') {
        t += dt; const lead = !!(learning && lesson < 2), p = lead ? list[learning![lesson]] : list[n], len = T(p), notes = p.options[0], u = t * speed, stop = p.how === 'half' ? unitsOf(notes.slice(0, -3)) : p.how === 'up' ? notes[0].units : 1e9, sings = t >= 0 && t < len && u < stop;
        // Backwards: the line just flown is run through from its end, only as a line, without a voice.
        if (p.how === 'back') { if (t >= 0 && t < 1.1) { const q = list[n - 1].options[0]; trace!.to(LEFT + WIDE * (1 - t / 1.1), Y(heightAt(q, unitsOf(q) * (1 - t / 1.1)))); } if (t > 1.3) { trace!.fade(0, 0.5); trace = null; gap(); } }
        else {
          if (sings) { const v = heightAt(notes, u), k = noteAt(notes, u), from = unitsOf(notes.slice(0, k)), age = (u - from) / speed, left = (from + notes[k].units - u) / speed; wind.rate = rateOf(v); wind.volume = 0.6 * clamp(age / 0.05, 0.12, 1) * clamp(left / 0.05, 0.2, 1); trace!.to(LEFT + (t / len) * WIDE, Y(v)); if (g.tail === 'feather') kites[0].learn = Y(v); step(u, 0.35); } else wind.volume = 0;
          if (t >= Math.min(len, stop / speed) + 0.12) {
            wind.volume = 0; kites[0].learn = null; hums.push(trace!); trace = null; clearMarks();
            if (lead) { lesson++; for (const q of hums) q.fade(0, 1.2); hums = []; if (lesson < 2) listen(); else { hint(s.say('known'), 5); gap(); } }
            else if (group > 1 && inGroup < group - 1 && n + 1 < list.length) { hums.forEach((q) => q.fade(0, 0.6)); hums = []; n++; inGroup++; listen(); }
            else { if (group > 1) { n = start; inGroup = 0; } if (!(i === 0 && n < 2 && !g.stars[0])) { hums.forEach((q) => q.fade(0, 0.7)); hums = []; } else hums.forEach((q) => q.fade(0.55, 0.7)); gap(); }
          }
        }
        flights.forEach((f) => f.rest(dt));
      } else if (kind === 'gap') { const waits = i === 0 && n === 0 && !h && !g.stars[0]; if (waits && idle < 12) { idle += dt; hint(s.say('hold'), 1); } else t += dt; flights.forEach((f) => f.rest(dt)); if (t >= 0) { t = 0; kind = 'fly'; } }
      else if (kind === 'fly') {
        const p = list[n], len = T(p); t += dt; const u = t * speed; step(u, 0.5);
        const k = noteAt(p.options[0], u); onLong = p.options[0][k].units > 1 && p.options[0][k].from === p.options[0][k].to ? k : -1;
        let clash = false; for (const q of geese) { const x = q.x + (t / len) * 1900; q.a.x = x; q.a.y = Y(7.7) + q.dy + Math.sin(now * 9 + q.dy) * 5; q.a.setImage(ready(ctx, Math.sin(now * 9 + q.dy) > 0 ? 'goose' : 'goose2')); if (Math.abs(x - kites[0].x) < 80 && flights[0].h > 6.4) clash = true; } if (geese.length && Math.abs(geese[2].x + (t / len) * 1900 + 300) < 14) hear(ctx, 'geese', { volume: 0.5 });
        judge.forEach((j, q) => j.add(t, dt, ringing > 0 && q === 0 && Math.abs(flights[0].h - j.target(0, t)) < 1.1 ? j.target(0, t) : flights[q].h, h && !clash)); if (clash) flights[0].power = Math.max(0, flights[0].power - 40 * dt);
        if (h) { flights.forEach((f, q) => mine[q]?.to(LEFT + (t / len) * WIDE, Y(f.h), 7)); } else for (const m of mine) m.lift(); while (samples.length < Math.floor((t / len) * 72) && samples.length < 72) samples.push(flights[0].h);
        if (g.tail === 'bell' && onLong >= 0 && h && Math.abs(flights[0].h - judge[0].target(0, t)) > 0.5 && Math.floor(now * 4) !== Math.floor((now - dt) * 4)) hear(ctx, 'bell', { volume: 0.5 });
        if (other && far && n > 1) { const q = list[n - 1].options[0], hh = heightAt(q, (u * unitsOf(q)) / unitsOf(p.options[0])); far.volume = 0.26; far.rate = rateOf(hh); other.alpha = Math.min(0.8, other.alpha + dt * 2); other.y = 60 + hh * 13; }
        if (t >= len) { kind = 'after'; t = 0; onLong = -1; if (far) far.volume = 0; finishLine(); }
      } else if (kind === 'after') { t += dt; flights.forEach((f) => f.rest(dt)); if (t > 1.15) { aman.setImage(ready(ctx, 'aman-wait' + season)); follow(); } }
      else if (kind === 'end') { t += dt; if (h) { sung = true; idle = 0; } else idle += dt; if (!ended && ((sung && idle > 1.1) || idle > 5.5)) result(); }
      else if (kind === 'evening') { if (far && Math.sin(now * 0.21) > 0.55) { const v = 4 + 3 * Math.sin(now * 0.7); far.volume = 0.1; far.rate = rateOf(Math.round(v)); } else if (far) far.volume = 0; if (h) { mine[0] ??= new Trace(s, color, 7, Z.tree - 2, 0.95); mine[0].to(kites[0].x, Y(flights[0].h), 8); for (const b of mine[0].bits) { b.x0 -= dt * 70; b.x1 -= dt * 70; b.a.x -= dt * 70; b.a.alpha = clamp((b.a.x + 520) / 200, 0, 0.9); } while (mine[0].bits.length && mine[0].bits[0].a.x < -540) mine[0].bits.shift()!.a.kill(); } else mine[0]?.lift(); }

      // ───────── the kite ─────────
      const free = kind !== 'fly', high = kind === 'end' || kind === 'evening';
      flights.forEach((f, q) => {
        if (high) f.power = 100; const was = f.power; f.step(dt, h, hands[q]); if (free) f.power = Math.max(was, f.power);
        const len = kind === 'fly' ? t / T(list[n]) : 0, to = kind === 'fly' ? LEFT + len * WIDE : high ? 60 : LEFT, K = kites[q], x = kind === 'fly' ? to : K.x + (to - K.x) * Math.min(1, dt * 3.2); K.set(x + q * 0, Y(f.h), dt, h, f.power);
        voice[q].rate = rateOf(f.h); voice[q].volume += ((h && !paused ? (kind === 'listen' ? 0.12 : q ? 0.3 : 0.46) : 0) - voice[q].volume) * Math.min(1, dt * 16);
        if (hidden) { const a = kind === 'fly' ? 0 : kind === 'gap' ? Math.max(0, -t / gapTime) * 0.9 : 1; K.veil(Math.min(1, a), a * 0.8 + 0.12); }
      });
      if (shade) { shade.x = kites[0].x; shade.y = -224 + flights[0].h * 9; shade.scaleX = shade.scaleY = 1.35 - flights[0].h * 0.08; }
      if (!h && wasHeld && kind === 'fly') hear(ctx, g.tail === 'whistle' ? 'whistle' : 'breath', { volume: 0.6 });
      if (h !== wasHeld && kind !== 'after' && kind !== 'end') aman.setImage(ready(ctx, (h ? 'aman-pull' : 'aman-wait') + season)); wasHeld = h;
      const p0 = Math.min(...flights.map((f) => f.power)); power.scaleX = Math.max(0.01, p0 / 100); power.x = -564 + 78 * (p0 / 100); lowBar.x = power.x; lowBar.scaleX = power.scaleX; lowBar.visible = p0 < 25; if (p0 < 22 && kind === 'fly' && i !== 0 && once(ctx, g, 'breath')) hint(s.say('breath'), 5);
      // The first line is shown with a finger beside the kite.
      if (finger) { finger.visible = i === 0 && n < 2 && !g.stars[0] && (kind === 'gap' || kind === 'fly'); if (finger.visible) { finger.x = 540; const v = heightAt(list[n].options[0], Math.max(0, t) * speed); finger.y = kind === 'gap' && !h ? Y(2) + 26 * Math.sin(now * 3) : Y(v) - 20; } }
    });
    let wasHeld = false; const lowBar = s.box(-486, -262, 156, 12, '#d9583f', Z.hud + 2, 6), finger = i === 0 ? pic(ctx, 'finger', 540, 0, Z.hud, 1.25) : null; if (finger) finger.visible = false;
    /** The pluck under each step of the tune, and the marks in the grass that light up. */
    function step(u: number, vol: number): void { const k = Math.floor(u); if (k !== beat) { beat = k; hear(ctx, 'pluck', { volume: vol * (k % 2 ? 0.45 : 0.8), rate: [0.6674, 1, 0.8909, 1][k & 3] }); } for (const m of ticks) if (!m.on && u >= m.u) { m.on = true; const a = m.a; a.alpha = 1; void s.run(0.4, (q) => { if (a.alive) { a.scaleY = 1 + 1.2 * Math.sin(q * Math.PI); a.alpha = 1 - 0.5 * q; } }); } }
    let beat = -1;

    // ───────── the end of a song ─────────
    function finale(): void {
      kind = 'end'; t = 0; idle = 0; sung = false; tell(''); hint(s.say('end'), 6); clearMarks();
      fits.forEach((f, k) => { if (picture) picture.show(k, f ? 1 : 0.3, 3); }); const land = place.land, y0 = land.y, a0 = aman.y; void s.run(4, (k) => { const q = easeOut(k); land.y = y0 - 36 * q; aman.y = a0 - 36 * q; }); aman.setImage(ready(ctx, 'aman-glad' + season));
    }
    function result(): void {
      ended = true; quiet(); s.flying = false; tip.clear(); const good = fits.filter(Boolean).length, stars = starsOf(good, list.length), before = song ? g.stars[i] : 3, add = song ? paperFor(good, rings, stars, before) + slides : 0; g.paper += add; const needs = song && i < 15 ? open(g, i + 1) : false;
      if (song) { const d = g.drawn[i]; if (!d || good >= d.fits.filter(Boolean).length) g.drawn[i] = { fits: [...fits], lines: [...lines] }; g.stars[i] = Math.max(before, stars); } save(ctx);
      ctx.platform.event('level_end', { level: song ? i + 1 : 'own', stars: stars, fits: good, of: list.length }); ctx.platform.mayLeave(true); if (own) ctx.platform.event('own_song', { fits: good }); hear(ctx, 'end', { volume: 0.6 });
      const y0 = -520, y1 = -226, all: Actor[] = [], put = <A extends Actor>(a: A): A => { all.push(a); return a; }; aman.kill();
      put(s.panel(0, y0, 1210, 226, Z.hud + 4, PAPER)); put(pic(ctx, 'aman-glad' + season, -520, y0 + 32, Z.hud + 5, 0.86)); const said = wrap(s.line(AMAN[g.said++ % AMAN.length]), 27, 330); put(s.text(-270, y0 + 50, said, 27, INK, Z.hud + 5));
      put(s.text(-270, y0 - 62, s.say('lines', good).replace('@', String(list.length)), 25, SOFT, Z.hud + 5)); for (let k = 0; k < 3; k++) { const a = put(pic(ctx, k < stars ? 'star' : 'star-off', 24 + k * 74, y0 + 46, Z.hud + 5, 1.15)); if (k < stars) void s.wait(0.9 + k * 0.3).then(() => { hear(ctx, 'buy', { volume: 0.5, rate: 1 + k * 0.12 }); void s.run(0.4, (q) => { a.scaleX = a.scaleY = 1 + 0.5 * Math.sin(q * Math.PI); }); }); }
      if (song) { put(pic(ctx, 'sheet', 48, y0 - 52, Z.hud + 5, 1)); put(s.text(84, y0 - 52, `+${add}`, 34, INK, Z.hud + 5, { align: 'left', font: 'title' })); }
      const from = all.map((a) => a.y); void s.run(0.6, (k) => { const q = easeOut(k); all.forEach((a, m) => { a.y = from[m] + (y1 - y0) * q; }); }).then(() => {
        const last = i === 15 && stars > 0 && !g.ended, next = song && i < 15 && open(g, i + 1);
        s.button({ x: next || last ? 330 : 440, y: y1 + 48, w: next || last ? 210 : 280, h: 80, label: s.say('again'), main: !next && !last, size: 28, layer: Z.hud + 6, tag: 'again', go: () => ctx.goto('fly', w) });
        if (next || last) s.button({ x: 494, y: y1 - 48, w: 200, h: 84, label: s.say('next'), main: true, size: 30, layer: Z.hud + 6, tag: 'next', go: () => { if (last) { g.ended = true; save(ctx); ctx.goto('done'); } else ctx.goto('fly', { song: i + 1 }); } });
        s.button({ x: next || last ? 290 : 440, y: y1 - 48, w: next || last ? 180 : 280, h: 80, label: s.say(song ? 'songs' : 'back'), size: 25, layer: Z.hud + 6, tag: 'songs', go: () => ctx.goto(song ? 'songs' : 'write') }); if (next || last) s.button({ x: 510, y: y1 + 48, w: 136, h: 80, label: s.say('kites').split(' ')[0], size: 24, layer: Z.hud + 6, tag: 'kites', go: () => ctx.goto('kites') });
        s.onBack = () => ctx.goto(song ? 'songs' : 'write'); s.lead(next || last ? 'next' : 'again'); if (song && i < 15 && !needs && next) s.float(494, y1 + 130, s.line(SONG[i + 1]), 28, AMBER, 2);
      });
    }
    // Only so that an automatic playtest can follow the tune.
    ctx.world.spawn({ x: 0, y: 0, tags: ['flight'] }).state.see = () => ({ kind: kind, t: t, n: n, speed: speed, notes: list[n]?.options[0], h: flights.map((f) => f.h), power: flights[0].power, share: judge.map((j) => j.share), fits: fits });
  });
}
