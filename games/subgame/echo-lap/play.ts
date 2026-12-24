// Echo Lap, one race: the hand, the numbers above, what is said, the result.
import type { Actor, Ctx } from '../../../engine/api/core';
import { COAT, INK, KEY, RED, WHITE } from './art';
import { greyLap } from './driver';
import { clamp, easeBack, L, Panel, Stage } from './kit';
import { lapsPicture, plateAt, showHelp } from './pieces';
import { canBuy, clock, count, fines, kit, load, owned, slots, store, thick, thin } from './progress';
import { half, middle, Race, STEP, type News } from './rules';
import { band, hear, music } from './sounds';
import { TRACKS, YARD } from './tracks';
import { CHARM, GEAR, TRACK } from './words';
import { RoadView } from './view';

/** Seconds that a lap of the endless yard may take. */
export const par = (lap: number): number => Math.max(15.5, 20.7 - 0.2 * lap);

export function playScene(ctx: Ctx, data?: { track?: number; quick?: boolean }): void {
  const no = data?.track ?? 0, yard = no >= TRACKS.length, t = yard ? YARD : TRACKS[no], s = new Stage(ctx), p = load(ctx), first = !yard && !p.best[t.name], tries = p.lost[t.name] ?? 0;
  const guest = t.old ? greyLap(t, [0]) : t.keep ? thick(p.kept) : null;
  let r = new Race(t, kit(p), guest); music(ctx, '');
  const v = new RoadView(s, t, no), play = band(ctx), motor = ctx.audio.loop('motor', { volume: 0 });
  let off = 0, going = false, acc = 0, ended = false, taps = 0, lastX = 0, held = false, dragged = 0, rang = false;

  // ── Above: lap, time, what is enough, and the whole lap as a strip ──
  const top = 606; s.sheet(0, top, 700, 132, L.hud);
  const lapT = s.sign(-240, top + 20, '', 50, INK, L.hud + 1), timeT = s.sign(20, top + 20, '0.0', 64, RED, L.hud + 1);
  s.button(296, top + 14, 84, 80, '', 'dark', L.hud + 1, 'pause', () => pause(), 'i-pause');
  const bw = 640, bx = (q: number): number => -bw / 2 + q / t.long * bw, by = top - 44, low = (k: number): number => Math.min(3, k);
  ctx.world.spawn({ x: 0, y: by, layer: L.hud + 1, shape: { kind: 'rect', width: bw + 14, height: 18, color: INK, radius: 9 } });
  const gateMarks = (t.splits ?? []).map((q) => ctx.world.spawn({ x: bx(q.at + q.len / 2), y: by, layer: L.hud + 2, shape: { kind: 'rect', width: Math.max(26, q.len / t.long * bw), height: 14, color: KEY[low(q.key)], radius: 6 } }));
  const seconds = (t.splits ?? []).map((q) => { const a = s.sign(bx(q.at + q.len / 2), top - 96, '', 38, WHITE, L.hud + 2, KEY[low(q.key)]); a.visible = false; return a; });
  t.plates?.forEach((q) => s.pic('dot-' + low(q.key), bx(q.at), by + q.side * 5, L.hud + 3, 1));
  const dots: Actor[] = [], dot = (i: number, color: string): Actor => dots[i] ??= ctx.world.spawn({ x: 0, y: by, layer: L.hud + (i ? 4 : 6), shape: { kind: 'rect', width: i ? 20 : 28, height: i ? 20 : 28, color: color, radius: i ? 10 : 14 } });
  const goal = yard ? '' : s.say('limit', clock(t.limit)), pill = s.sheet(-214, top - 134, 250, 54, L.hud), goalT = s.text(-214, top - 134, goal, Math.min(30, 230 / Math.max(1, s.wide(goal))), INK, L.hud + 1); if (yard) pill.visible = goalT.visible = false;

  // ── One line of help below the car ──
  const strip = s.sheet(0, -588, 680, 78, L.hud), line = s.text(0, -588, '', 34, INK, L.hud + 1), told = new Set<string>(); strip.visible = false; let shy = 0;
  const say = (key: string, span = 3.4): void => { const w = s.say(key); line.setText(w); line.scaleX = line.scaleY = Math.min(1, 640 / (s.wide(w) * 34)); strip.visible = true; shy = span; };
  const once = (key: string, span?: number): void => { if (!told.has(key)) { told.add(key); say(key, span); } };
  const hand = s.pic('hand', 0, -500, L.held, 1.15), there = s.pic('hand', 0, 0, L.mark, 0.95); hand.visible = there.visible = false;
  const pop = (text: string, color: string, y = 330, size = 74, span = 1.1): void => { const a = s.sign(0, y, text, Math.min(size, 640 / s.wide(text)), color, L.held + 8, WHITE); void s.run(0.25, (k) => { a.scaleX = a.scaleY = easeBack(k); }).then(() => s.wait(span)).then(() => s.run(0.25, (k) => { a.alpha = 1 - k; })).then(() => a.kill()); };

  // ── The bell ──
  let bell: Actor[] = [];
  const ring = (): void => { if (!going || r.over || !r.has('bell') || !bell.length) return; if (r.ring()) { rang = true; hear(ctx, 'bell'); bell.forEach((a) => a.kill()); bell = []; } else hear(ctx, 'nope', { volume: 0.4 }); };
  const hang = (): void => { if (r.has('bell') && !bell.length) bell = [...s.button(282, -470, 112, 112, '', 'lamp', L.hud, 'bell', ring), s.pic('gear-3', 282, -466, L.hud + 1, 0.74)]; };

  const news = (n: News): void => {
    if (n.type === 'press') {
      hear(ctx, 'plate', { volume: n.no < 0 ? 0.9 : 0.6, rate: n.no < 0 ? 1 : 1.25 }); v.press(n.plate); const q = t.plates![n.plate];
      if (n.no < 0) { s.fx.burst({ image: s.art.need('spark'), count: 10, speed: [90, 260], life: [0.3, 0.6], size: [26, 6] }, r.x, v.base); there.visible = false; if (q.key === 9) { v.light(q.at + 126); hear(ctx, 'fine', { volume: 0.5 }); } }
    }
    if (n.type === 'open') { hear(ctx, 'gate', { volume: 0.8 }); if (no < 3 || no === 7) once('opened'); }
    if (n.type === 'through') { hear(ctx, 'fine', { volume: 0.7 }); pop('-' + n.saved.toFixed(1), KEY[low(t.splits![n.split].key)], -150, 60, 0.6); }
    if (n.type === 'wind' && n.on) hear(ctx, 'swing', { volume: 0.3, rate: 0.8 });
    if (n.type === 'pass') { hear(ctx, 'swing', { volume: 0.7 }); if (r.swing > 0) s.fx.burst({ image: s.art.need('streak'), count: 7, speed: [240, 420], angle: 270, spread: 24, life: [0.3, 0.5], size: [60, 20] }, r.x, v.base - 60); }
    if (n.type === 'bump') { hear(ctx, n.what === 'gate' ? 'shut' : n.no % 2 ? 'bump1' : 'bump2', { volume: 0.8 }); s.fx.burst({ image: s.art.need('puff'), count: 3, speed: [110, 200], life: [0.4, 0.6], size: [44, 14] }, r.x, v.base + 54); if (n.what === 'gate' && (no < 4 || no === 7)) say('shut', 2.6); if (n.what === 'echo' && no < 2) say('aside', 2.6); }
    if (n.type === 'splash') { hear(ctx, 'splash', { volume: 0.7 }); s.fx.burst({ image: s.art.need('water'), count: 16, speed: [140, 380], life: [0.3, 0.7], size: [26, 8] }, r.x, v.base + 30); }
    if (n.type === 'lap') {
      hear(ctx, 'lap', { volume: 0.8 });
      if (yard) { const late = n.time > par(r.lap); if (late) r.over = true; pop(n.time.toFixed(1), late ? RED : KEY[3], 380); }
      else if (!r.over) { pop(`${s.say('lap', r.lap + 1)}  ${clock(n.time)}`, COAT[r.lap], 380, 64); if (no === 0 && r.lap === 1 && first) once('wind', 5); }
    }
  };
  const map = (): void => ctx.goto('atlas', { at: Math.min(no, 14) }), again = (): void => ctx.goto('play', { track: no, quick: true });
  const finish = (): void => {
    ended = true; hand.visible = there.visible = strip.visible = line.visible = false; motor.stop();
    if (yard) { yardEnd(); return; }
    const time = r.time, ok = time <= t.limit + 1e-6, was = p.best[t.name] ?? 0, fine = ok && time <= t.fine, room = slots(p), pay = ok ? Math.round(t.pay * (was ? 0.6 : 1)) + (fine && !(was && was <= t.fine) ? 40 : 0) : Math.round(t.pay / 2); p.tickets += pay;
    if (ok) { if (!was) p.row = tries ? 0 : p.row + 1; p.best[t.name] = was ? Math.min(was, time) : time; p.lost[t.name] = 0; } else p.lost[t.name] = tries + 1;
    if (t.keep) p.kept = thin(r.laps.reduce((a, q) => q.time < a.time ? q : a));
    const l = r.laps.map((q) => q.time), won = [ok && !r.bumps, r.rides >= 20, t.name === 'yard' && new Set(r.forkWays.filter((q) => q !== undefined)).size === 3, l[0] - l[l.length - 1] >= 4, ok && no > 0 && !r.passes, ok && l[1] > l[0] && l[1] > l[2], t.name === 'doors' && r.opened.size === 4, r.passes >= 8, ok && no >= 9 && !r.kit.gear.length, ok && rang, p.row >= 3, fines(p) === TRACKS.length];
    const fresh = won.map((q, i) => q && !p.charms.includes(i) ? i : -1).filter((i) => i >= 0), last = ok && !p.ended && no === TRACKS.length - 1; p.charms.push(...fresh); store(ctx, p);
    ctx.platform.event(ok ? 'level_end' : 'level_fail', { track: no + 1, seconds: Math.round(time * 10) / 10, presses: r.presses, passes: r.passes, parts: count(p) });
    // The first press of the best plan that did not happen
    const miss = t.best.find(([lap, q]) => !r.laps[lap]?.press.some((o) => o[1] === q)) ?? null, extra = r.presses > t.best.length && !miss;
    void s.wait(0.7).then(() => {
      hear(ctx, ok ? 'win' : 'lost', { volume: 0.8 }); if (ok) for (let i = 0; i < 3; i++) s.fx.burst({ image: s.art.need('spark'), count: 9, speed: [150, 460], life: [0.5, 1.1], size: [40, 10], gravity: -500 }, (i - 1) * 200, 420);
      const q = new Panel(s, 670, 1240, s.say(ok ? 'passed' : 'failed')), on = L.panel + 1, body = (x: number, y: number, w: string, size: number, color = INK, wide = 600): void => { q.text(x, y, w, Math.min(size, wide / s.wide(w)), 'center', color); };
      q.add(s.sign(-150, 446, clock(time), 104, ok ? KEY[3] : RED, on)); body(150, 470, ok ? s.say('early', clock(t.limit - time)) : s.say('late', clock(Math.max(0.1, time - t.limit))), 34, INK, 290); body(150, 420, s.say(ok ? 'fine' : 'limit', clock(ok ? t.fine : t.limit)), 30, INK, 290);
      q.add(ctx.world.spawn({ x: 0, y: 212, layer: on, image: lapsPicture(s, r, miss) }));
      l.forEach((o, i) => { const x = (i - (l.length - 1) / 2) * Math.min(190, 600 / l.length), small = l.length > 3; q.add(s.sign(x + (small ? 16 : 20), 26, clock(o), small ? 30 : 38, INK, on), s.pic('car-' + (i === l.length - 1 ? 0 : 1 + i), x - (small ? 32 : 46), 26, on, small ? 0.36 : 0.44)); });
      if (miss) { const [x, y] = plateAt(t, miss[1]), h = s.pic('hand', x, 212 + y - 58, L.panel + 3, 0.8); q.add(h); s.each(() => { if (h.alive) h.y = 212 + y - 60 + 6 * Math.sin(ctx.time.now * 3); }); }
      const tip = s.fold(miss ? s.say('hint', miss[0] + 1) : extra && !ok ? s.say('hintNone') : r.saved > 0.05 ? s.say('saved', r.saved.toFixed(1)) : s.say('rode', r.rides.toFixed(0)), 34, 560); q.add(s.sheet(0, -62, 610, tip.includes('\n') ? 112 : 78, on, '#ffe28a')); q.add(s.text(0, -62, tip, 34, INK, on + 1));
      q.add(s.pic('ticket', -80, -164, on + 1, 1.25), s.sign(46, -164, '+' + pay, 58, KEY[0], on)); if (fine) q.add(s.pic('star', 196, -164, on + 1, 1));
      const note = fresh.length ? s.pick(CHARM[fresh[0]][0]) : slots(p) > room ? s.say('slots', slots(p)) : fine ? s.say('lovely') : ''; if (note) { if (fresh.length) q.add(s.pic('hang-' + fresh[0], -240, -200, on + 1, 0.8)); body(0, -236, note, 32, KEY[2], 420); }
      const shop = canBuy(p), onward = (): void => { if (last) ctx.goto('end'); else if (no + 1 < TRACKS.length) ctx.goto('play', { track: no + 1 }); else map(); };
      s.first = ok ? 'next' : 'again';
      if (ok) q.button(0, -326, 540, 104, s.say(last ? 'close' : no + 1 < TRACKS.length ? 'next' : 'leave'), 'red', 'next', onward); else q.button(0, -326, 540, 104, s.say('again'), 'red', 'again', again);
      if (shop) q.button(ok ? 140 : 0, -440, ok ? 270 : 420, 92, s.say('garage'), 'lamp', 'garage', () => ctx.goto('garage', { track: ok && no + 1 < TRACKS.length ? no + 1 : no }));
      if (ok) q.button(shop ? -140 : 0, -440, shop ? 270 : 420, 92, s.say('again'), 'plain', 'again', again);
      if (!last) q.button(0, ok || shop ? -546 : -440, 420, 88, s.say('map'), 'dark', 'map', map);
    });
  };
  const yardEnd = (): void => {
    const laps = r.lap - 1, best = laps > p.yard, pay = laps * 12, n = Math.min(7, r.laps.length); p.yard = Math.max(p.yard, laps); if (r.passes >= 8 && !p.charms.includes(7)) p.charms.push(7); p.tickets += pay; store(ctx, p); ctx.platform.event('level_end', { track: 99, laps: laps });
    void s.wait(0.7).then(() => {
      hear(ctx, best ? 'win' : 'lost', { volume: 0.8 }); const q = new Panel(s, 640, 860, s.pick(TRACK.yard7[0])), on = L.panel + 1, w = s.say('yardDone', laps);
      q.add(s.sign(0, 232, w, Math.min(54, 560 / s.wide(w)), RED, on)); q.text(0, 160, s.say('yardBest', p.yard), 34); for (let i = 0; i < n; i++) q.add(s.pic('car-' + (i === n - 1 ? 0 : 1 + i), (i - (n - 1) / 2) * 78, 40, on, 0.8));
      q.add(s.pic('ticket', -70, -84, on, 1.2), s.sign(40, -84, '+' + pay, 54, KEY[0], on)); s.first = 'again'; q.button(0, -210, 480, 104, s.say('again'), 'red', 'again', again); q.button(0, -334, 400, 92, s.say('map'), 'dark', 'map', map);
    });
  };

  // ── Every frame ──
  s.each((dt) => {
    const f = ctx.input.pointer, quiet = !going || s.covered || ended; v.prepare();
    if (f.pressed) { const now = ctx.time.now; if (now - taps < 0.3 && dragged < 14 && !quiet) ring(); taps = now; lastX = f.x; held = true; if (now > 0) dragged = told.has('moved') ? 0 : dragged; }
    if (!f.down) held = false;
    if (held && !quiet) { off += (f.x - lastX) * 1.25; dragged += Math.abs(f.x - lastX); } lastX = f.x;
    const k = ctx.input.stick('move').x; if (!quiet && Math.abs(k) > 0.15) { off += k * 540 * dt; dragged += Math.abs(k) * 540 * dt; }
    if (!quiet && ctx.input.pressed('ok')) ring();
    const lim = half(t, r.s) + 26; off = clamp(off, -lim, lim);
    if (going && !s.covered && !r.over) { acc += Math.min(dt, 0.05); while (acc >= STEP && !r.over) { acc -= STEP; for (const n of r.tick(middle(t, r.s + r.v * 0.2) + off)) news(n); } }
    if (r.over && !ended && going) finish();
    v.update(r, ended ? 0 : dt, quiet || r.over ? 0 : acc); play(r.echoes.filter((e) => e.no).length, r.draft > 0.1, dt, quiet); if (!ended) { motor.volume = quiet ? 0 : 0.05; motor.rate = 0.6 + r.v / 50; }
    // Numbers
    const lap = Math.min(t.laps, r.lap + 1); lapT.setText(yard ? String(lap) : `${lap}/${t.laps}`); timeT.setText(clock(yard ? r.step / 60 : r.time)); if (yard && going) { pill.visible = goalT.visible = true; goalT.setText(s.say('limit', par(lap).toFixed(1))); }
    dot(0, RED).x = bx(clamp(r.s, 0, t.long)); let di = 1; for (const e of r.echoes) if (e.on && di < 9) { const a = dot(di, COAT[e.no ? 1 + (e.no - 1) % 7 : 8]); a.visible = true; a.x = bx(Math.min(t.long, e.s)); di++; } for (; di < dots.length; di++) dots[di].visible = false;
    (t.splits ?? []).forEach((_, i) => { const left = r.until[i] - r.time, c = seconds[i]; gateMarks[i].alpha = r.free(i) ? 1 : 0.35; c.visible = left > 0 && !r.over && going; if (c.visible) c.setText(String(Math.ceil(left))); });
    if (shy > 0) { shy -= dt; if (shy <= 0) strip.visible = false; } line.visible = strip.visible;
    // Teaching by hand and by one line
    if (quiet || r.over) return;
    if (no === 0 && first) {
      if (!told.has('moved')) { const finger = ctx.input.device === 'touch'; if (dragged < 60 && r.lap === 0) { once(finger ? 'steer' : 'steerKeys', 99); hand.visible = finger; hand.x = Math.sin(ctx.time.now * 2.4) * 130; } else { told.add('moved'); hand.visible = false; say('first', 4); } }
      const e = r.echoes[0]; if (r.lap === 1 && e?.on && !e.passed && e.s > r.s && e.s - r.s < 17) once('aside', 4);
    }
    if (no === 1 && first && r.lap === 0) { const q = t.plates![0], d = q.at - r.s; there.visible = d < 70 && d > 14; if (there.visible) { once('plate', 4.5); there.x = middle(t, q.at) + q.side * 146; there.y = v.y(q.at) - 96 + 8 * Math.sin(ctx.time.now * 4); } }
    if (t.old && first && r.lap === 0 && r.s > 20) once('old', 4.5); if (t.keep && guest && r.lap === 0 && r.s > 20) once('kept', 4);
  });

  // ── Before the start ──
  const go = (): void => {
    r = new Race(t, kit(p), guest); hang(); ctx.platform.event('level_start', { track: no + 1, tries: tries, parts: count(p) }); let n = 3;
    const beat = (): void => { if (!n) { hear(ctx, 'go', { volume: 0.7 }); going = true; return; } hear(ctx, 'count', { volume: 0.6 }); const a = s.sign(0, 120, String(n), 190, [KEY[3], KEY[0], RED][n - 1], L.held + 8, WHITE); void s.run(0.42, (k) => { a.scaleX = a.scaleY = 1.25 - 0.25 * Math.min(1, k * 4); a.alpha = k > 0.75 ? (1 - k) * 4 : 1; }).then(() => { a.kill(); n--; beat(); }); };
    beat();
  };
  const card = (): void => {
    const room = slots(p), mine = owned(p), extra = room > 0 && mine.length > 0, h = extra ? 960 : 700, q = new Panel(s, 660, h), on = L.panel + 1, y = h / 2, name = s.pick(TRACK[t.name][0]);
    q.add(s.sign(0, y - 66, yard ? name : `${no + 1}. ${name}`, Math.min(58, 580 / s.wide(name + '12. ')), RED, on)); q.text(0, y - (yard ? 190 : 158), s.fold(yard ? s.say('yardHow') : s.pick(TRACK[t.name][1]), 34, 560), 34);
    if (yard) q.text(0, y - 300, s.say('yardBest', p.yard), 34); else { const a = s.say('limit', clock(t.limit)), b = p.best[t.name] ? s.say('best', clock(p.best[t.name])) : ''; q.add(s.sheet(0, y - 296, 580, 150, on, '#dff0ea'), s.sign(0, y - (b ? 270 : 296), a, Math.min(56, 540 / s.wide(a)), INK, on + 1)); if (b) q.add(s.text(0, y - 334, b, 32, INK, on + 1)); }
    if (extra) {
      const wear = p.gear.filter((g) => mine.includes(g)).slice(0, room); p.gear = wear; q.text(0, y - 416, `${s.say('gear')}  ${wear.length}/${room}`, 32);
      mine.forEach((g, n) => { const i = GEAR.findIndex((o) => o[0] === g), x = (n - (mine.length - 1) / 2) * 146, worn = wear.includes(g), face = s.sheet(x, y - 516, 132, 132, on, worn ? '#ffc21a' : '#ffffff'), a = s.pic('gear-' + i, x, y - 514, on + 1, 0.9); q.add(...s.tappable([face, a], 'gear-' + i, 132, 132, () => { if (worn) wear.splice(wear.indexOf(g), 1); else { if (wear.length >= room) wear.shift(); wear.push(g); } p.gear = wear; store(ctx, p); q.close(); card(); s.first = 'gear-' + i; })); });
      const now = GEAR.filter(([g]) => wear.includes(g)).map((g) => s.pick(g[2])); now.forEach((w, i) => q.text(0, y - 616 - i * 44, w, Math.min(30, 600 / s.wide(w))));
    }
    s.first = 'go'; q.button(0, -y + 196, 500, 108, s.say('start'), 'red', 'go', () => { q.close(); go(); }); q.button(0, -y + 76, 400, 88, s.say('map'), 'dark', 'back', map);
  };
  if (data?.quick) go(); else card();

  const pause = (): void => {
    if (ended || s.covered) return; ctx.platform.mayLeave(true);
    const q = new Panel(s, 580, 700, s.say('pause')), shut = (): void => { q.close(); ctx.platform.mayLeave(false); }; s.first = 'resume';
    ([['resume', 'red', shut], ['restart', 'lamp', () => { shut(); again(); }], ['help', 'green', () => { q.close(); showHelp(s, () => ctx.platform.mayLeave(false)); }], ['leave', 'dark', () => { shut(); map(); }]] as [string, string, () => void][]).forEach(([k, c, fn], i) => q.button(0, 150 - i * 122, 470, 100, s.say(k), c, k, fn));
  };
}
