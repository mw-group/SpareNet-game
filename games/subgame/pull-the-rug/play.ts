// One evening in one room: fingers and keys go in, rules.ts moves by sixtieths of a second, view.ts shows it.
import type { Actor } from '../../../engine/api/core';
import { back, look, out, type Stage } from './kit';
import { FAST, LATER, LATEST, LONG_NIGHT, Night, QUICK, ROOMS, TIP, WIND, type Guest, type RugId } from './rules';
import { helpSheet } from './sheets';
import { hear, waltz } from './sounds';
import { Hall, load, store, X, Y } from './view';
import { BYE, ROOMNAMES } from './words';

export interface PlayData { room: number }
const TICK = 1 / 60, WHITE = '#fff3da', PALE = '#f8dc96';
/** Seconds within which a room earns its silver bell. */
export const bellTime = (i: number): number => Math.round(ROOMS[i].clock * (ROOMS[i].doors.length < 2 ? 0.55 : QUICK));

export function play(s: Stage, data: unknown): void {
  const { ctx } = s, i = ((data ?? { room: 0 }) as PlayData).room, long = i === 10, saved = load(s), room = long ? LONG_NIGHT : ROOMS[i];
  const extra = long ? 0 : saved.late[i] ?? 0, kit: RugId[] = i < 2 ? ['runner', 'square', 'mat'] : saved.kit, n = new Night(room, kit, saved.gear, extra, Math.floor(ctx.random.next() * 1e6)), lesson = i === 0 && saved.done === 0;
  const hall = new Hall(s, room, n, i), song = waltz(ctx, 1), all = room.waves.flat().reduce((a, [, q]) => a + q, 0) || 1, device = (): 'touch' | 'pad' | 'keys' => ctx.input.device;
  ctx.platform.event('level_start', { level: i + 1 });
  let left = 0, over = false, stage = lesson ? 1 : 0, walked = 0, tick = 0, halted = false;

  // ── The sides: clock, glasses and pause on the left, waves, rugs and the one button on the right
  const L = -540, R = 540;
  s.face('round', L - 48, 304, 84, 84, 41); s.pic('i-pause', L - 48, 304, 42, { w: 46 }); const pauseAt = [L - 48, 304, 52] as const;
  s.pic('clock', L, 164, 40, { w: 172 }); const handA = s.pic('clock-hand', L, 164, 41); const secs = s.text('000', L, 48, 46, { font: 'sign', color: WHITE, layer: 41 });
  const glasses: Actor[] = []; for (let q = 0; q < n.glasses; q++) glasses.push(s.pic('glass', L - 57 + (q % 4) * 38, -20 - Math.floor(q / 4) * 54, 41));
  const zone = s.face('zone', L, -226, 176, 176, 40), knob = s.pic('halo', L, -226, 41, { w: 74, h: 42 }); zone.alpha = 0.85; knob.visible = false;
  s.face('tag', R, 304, 184, 66, 40); const waveT = s.text(long ? '000' : '0/0', R, 305, 32, { font: 'sign', color: PALE, layer: 41 });
  const cards = kit.map((id, q) => { const y = 212 - q * 98, on = s.face('on', R, y, 184, 90, 40), off = s.face('card', R, y, 176, 82, 40), pic = s.pic('card-' + id, R, y + 2, 41, { w: 136 }); return { y, on, off, pic }; });
  const act = s.face('act', R, -196, 196, 196, 41), actPic = s.pic('i-lay', R, -180, 42, { w: 112 }), actT = s.text(s.say('lay') + '     ', R, -248, 28, { font: 'sign', color: WHITE, layer: 43 }); actT.setText(s.say('lay')); let actIs = 'lay', actK = 1;
  if (device() !== 'touch') { zone.visible = false; s.text(s.say(device() === 'pad' ? 't5p' : 't5k'), L, -226, 24, { color: PALE, layer: 41, fit: 190 }); s.text(device() === 'pad' ? 'A' : s.say('t1k').replace(/^按|^Press /, ''), R, -318, 24, { color: PALE, layer: 41, fit: 190 }); }

  // ── Words, each on its own plate
  let plate: Actor[] = [], plateT = 0;
  const tell = (t: string, seconds = 3.4, y = 306, size = 32): void => {
    for (const a of plate) a.kill();
    const w = Math.min(820, Math.max(240, [...t].reduce((a, c) => a + (c.charCodeAt(0) > 0x2e00 ? 1 : 0.56), 0) * size + 70));
    plate = [s.face('tag', 0, y, Math.ceil(w / 20) * 20, 68, 46), s.text(t, 0, y + 1, size, { color: WHITE, layer: 47, fit: w - 40 })]; plateT = seconds;
    const p = plate; void s.run(0.16, (k) => { for (const a of p) if (a.alive) { a.alpha = k; a.scaleX = a.scaleY = 0.9 + 0.1 * k; } }, back);
  };
  let bye: Actor[] = [], byeT = 0;
  const say = (g: Guest, t: string, seconds = 1.7): void => {
    for (const a of bye) a.kill(); const [x, y] = hall.at(g), w = Math.min(330, [...t].reduce((a, c) => a + (c.charCodeAt(0) > 0x2e00 ? 1 : 0.56), 0) * 25 + 44), px = Math.max(-430 + w / 2, Math.min(430 - w / 2, x)), py = Math.min(300, y + 158);
    bye = [s.face('card', px, py, Math.ceil(w / 20) * 20, 52, 34), s.text(t, px, py + 1, 25, { layer: 35, fit: w - 16 })]; byeT = seconds;
  };
  /** A big word over the floor when many go at once. */
  const cheer = (t: string, y = 176): void => { const a = s.sign(t, 0, y, 62, { color: WHITE, outline: { color: '#6e1422', width: 9 }, layer: 48, fit: 780 }); void s.run(0.24, (k) => { a.scaleX = a.scaleY = 0.6 + 0.4 * k; a.alpha = Math.min(1, k * 2); }, back).then(() => s.wait(0.9)).then(() => s.run(0.3, (k) => { a.alpha = 1 - k; a.y = y + 24 * k; })).then(() => a.kill()); };

  const finger = lesson ? s.pic('hand', R + 62, -270, 60, { w: 88, angle: 24 }) : null; let fingerOn = !!finger; if (finger) finger.layer = 60;
  if (lesson) tell(s.say('t1') + (s.lang === 0 ? '. ' : s.lang === 1 ? '。' : '，') + s.say(device() === 'touch' ? 't1b' : device() === 'pad' ? 't1p' : 't1k'), 60);
  else if (long) tell(s.say('n10', WIND), 5); else if (i > 0 && !saved.seen.includes('n' + i)) { tell(s.say('n' + i), 5.5); saved.seen.push('n' + i); store(s, saved); }

  // ── What the player does
  const press = (): void => {
    if (over || halted) return; const before = n.doing; n.act(); if (before === 'free') actK = 0.86;
    if (stage === 1 && n.rugs.some((r) => r)) { stage = 2; fingerOn = false; tell(s.say('t2'), 30); }
  };
  const swap = (): void => { if (over) return; hear(ctx, n.turn() ? 'tap' : 'nope', { volume: 0.6 }); };
  const pick = (q: number): void => { if (over || q >= kit.length) return; hear(ctx, n.pick(q) ? 'tap' : 'nope', { volume: 0.6 }); };
  interface Finger { id: number; x: number; y: number; t: number; stick: boolean; far: number }
  let hands: Finger[] = [], ix = 0, iy = 0;
  const read = (dt: number): void => {
    ix = iy = 0;
    for (const f of ctx.input.pointers) {
      let h = hands.find((q) => q.id === f.id);
      if (f.pressed && !h) {
        if (Math.hypot(f.x - pauseAt[0], f.y - pauseAt[1]) < pauseAt[2]) { pause(); return; }
        const c = f.x > R - 100 ? cards.findIndex((q) => Math.abs(f.y - q.y) < 49) : -1;
        if (c >= 0) { pick(c); continue; }
        if (f.x > R - 110 && f.y < -80) { press(); continue; }
        h = { id: f.id, x: f.x, y: f.y, t: 0, stick: false, far: 0 }; hands.push(h);
      }
      if (!h) continue;
      if (f.down) { h.t += dt; const dx = f.x - h.x, dy = f.y - h.y, d = Math.hypot(dx, dy); h.far = Math.max(h.far, d); if (h.far > 16) h.stick = true;
        if (h.stick) { if (d > 78) { h.x += dx * (1 - 78 / d); h.y += dy * (1 - 78 / d); } ix = dx / 62; iy = -dy / 62; if (Math.hypot(ix, iy) < 0.16) ix = iy = 0; zone.x = h.x; zone.y = h.y; knob.visible = true; knob.x = f.x; knob.y = f.y; } }
      else { hands = hands.filter((q) => q !== h); if (!h.stick && h.t < 0.45) press(); zone.x = L; zone.y = -226; knob.visible = false; }
    }
    hands = hands.filter((h) => ctx.input.pointers.some((f) => f.id === h.id));
    const st = ctx.input.stick('nav'); if (Math.hypot(st.x, st.y) > 0.2) { ix = st.x; iy = -st.y; }
    if (ctx.input.pressed('ok')) press(); if (ctx.input.pressed('alt')) swap();
    for (let q = 0; q < 3; q++) if (ctx.input.pressed((['n1', 'n2', 'n3'] as const)[q])) pick(q);
  };
  s.scope.keys = () => true; s.scope.back = () => pause();

  // ── What the rules report
  const news = (): void => {
    for (const w of n.news) {
      if (w.kind === 'lay') hear(ctx, 'roll', { volume: 0.8, rate: 1 / Math.max(0.5, n.layTime(n.rugs[n.slot]!.kind)) * 0.85 });
      else if (w.kind === 'nope') hear(ctx, 'nope', { volume: 0.5 });
      else if (w.kind === 'pull') {
        hall.pulled(w.rug, w.way, w.n); hear(ctx, 'pull', { volume: w.n ? 1 : 0.55 }); if (w.n > 3) hear(ctx, 'pull-low', { volume: 1 });
        if (w.n) { hear(ctx, 'oh', { volume: 0.55 }); if (w.n > 2) void s.wait(0.09).then(() => hear(ctx, 'oh', { volume: 0.5 })); streaks(); }
        if (w.n > 3) cheer(w.n === 4 ? s.say('four') : w.n === 5 ? s.say('five') : w.n === 6 ? s.say('six') : s.say('more', w.n));
        if (stage === 3 && w.n) { stage = 4; tell(s.say('t4'), 5); fingerOn = false; } else if (stage === 2 && !w.n) { stage = 1; fingerOn = true; tell(s.say('t2'), 8); }
      } else if (w.kind === 'post' || w.kind === 'wall') { const [x, y] = hall.at(w.g); hear(ctx, w.kind, { volume: 0.8 }); bang(x + w.g.dx * 26, y - w.g.dy * 26 + 34, w.kind === 'post' ? 1.15 : 0.85); if (w.kind === 'post') s.fx.burst({ look: 'smoke', count: 6, life: 0.6, speed: [20, 70], angle: -90, spread: 120, gravity: 90, size: [10, 18], color: WHITE, alpha: [0.8, 0] }, x + w.g.dx * 30, y + 80); }
      else if (w.kind === 'bump') { hear(ctx, 'pin', { volume: 0.9 }); const [x, y] = hall.at(w.g); bang(x, y + 40, 0.6); }
      else if (w.kind === 'soft') hear(ctx, 'soft', { volume: 0.8 });
      else if (w.kind === 'sit') { const g = w.g; if (g.t === 0 && n.standing.length) hear(ctx, 'pin', { volume: 0.5 }); const v = g.kind === 'large' || g.kind === 'host' || g.kind === 'chair' ? 0.72 : 1; void s.wait(0.72 + ctx.random.next() * 0.25).then(() => { hear(ctx, 'hic', { volume: 0.7, rate: v * (0.94 + ctx.random.next() * 0.12) }); if (byeT <= 0 && ctx.random.next() < 0.5) say(g, BYE[Math.floor(ctx.random.next() * BYE.length)][s.lang]); }); }
      else if (w.kind === 'dance') { hear(ctx, 'smash', { volume: 0.9 }); const a = glasses[n.glasses]; if (a) { a.setImage(look(ctx, 'glass-off')); s.fx.burst({ look: 'shard', count: 10, life: 0.6, speed: [60, 170], gravity: 420, size: [12, 4], color: [WHITE, '#e3a83a'], pickColor: true, spin: [90, 300], alpha: [1, 0] }, a.x, a.y); } tell(s.say('mind'), 1.8); }
      else if (w.kind === 'host') { const g = n.guests.find((q) => q.kind === 'host' || q.kind === 'chair'); void s.wait(0.4).then(() => { const h = g ?? n.guests.find((q) => q.kind === 'host' || q.kind === 'chair'); if (h) say(h, s.say('host' + (w.n ?? 0)), 2.6); else tell(s.say('host' + (w.n ?? 0)), 2.6); }); }
      else if (w.kind === 'wind') { cheer(s.say('wind', WIND)); hear(ctx, 'bell', { volume: 0.6 }); }
      else if (w.kind === 'clear' || w.kind === 'midnight' || w.kind === 'dropped') { over = true; void finish(); }
    }
    n.news.length = 0;
  };
  const bang = (x: number, y: number, k: number): void => { const a = s.pic('bang', x, y, 31); void s.run(0.26, (t) => { a.scaleX = a.scaleY = k * (0.4 + 0.8 * t); a.alpha = t > 0.6 ? (1 - t) * 2.5 : 1; }, out).then(() => a.kill()); };
  /** Two pale lines on the floor where somebody has slid. */
  const streaks = (): void => { for (const g of n.guests.filter((q) => q.mood === 'slide')) { const x0 = g.x, y0 = g.y, a = s.pic('streak', X(x0), Y(y0), -12, { angle: (-Math.atan2(g.dy, g.dx) * 180) / Math.PI }); void s.run(0.5, () => { const d = Math.hypot(g.x - x0, g.y - y0); a.scaleX = Math.max(0.05, (d * 72) / 90); a.x = (X(x0) + X(g.x)) / 2; a.y = (Y(y0) + Y(g.y)) / 2; }).then(() => s.run(1.1, (k) => { a.alpha = 1 - k; })).then(() => a.kill()); } };

  let toll = 10, tread = 0;
  s.each((dt) => {
    dt = Math.min(dt, 0.1); song.tick(dt);
    if (s.layers > 1) return;
    if (plateT > 0 && (plateT -= dt) <= 0) { const p = plate; plate = []; void s.run(0.2, (k) => { for (const a of p) if (a.alive) a.alpha = 1 - k; }).then(() => p.forEach((a) => a.kill())); }
    if (byeT > 0 && (byeT -= dt) <= 0) { bye.forEach((a) => a.kill()); bye = []; }
    if (!over) read(dt); if (halted || s.layers > 1) return;
    left += dt; while (left >= TICK) {
      left -= TICK; const hold = lesson && stage === 1 && n.guests.some((g) => Math.hypot(g.x - n.x, g.y - n.y) < 3.6 && g.mood === 'walk');
      // The first time everybody waits politely until the rug is down.
      if (!hold) { n.step(TICK, over ? 0 : ix, over ? 0 : iy); tick++; } news();
    }
    if (stage === 2) { const e = n.edge(); if (e && n.riders(e.rug).length >= 2) { stage = 3; fingerOn = true; tell(s.say('t3'), 30); } }
    if (stage === 3) { const e = n.edge(); if (!e || !n.riders(e.rug).length) stage = 2; }
    if (stage === 4 && n.wave >= 1 && plateT < 1) { stage = 5; tell(s.say(device() === 'touch' ? 't5' : device() === 'pad' ? 't5p' : 't5k'), 6); }
    if (n.walking) { walked += dt; tread -= dt; if (tread <= 0) { tread = 0.27; hear(ctx, 'step', { volume: 0.28 }); } if (stage === 5 && walked > 1) { stage = 6; plateT = Math.min(plateT, 0.2); } }
    hall.still = stage === 1 && !n.guests.length; hall.draw(dt);
    if (finger) { finger.visible = fingerOn; finger.y = -300 + Math.sin(tick / 9) * 10; }
    // The sides
    const t = Math.ceil(n.left); secs.setText(String(t)); handA.angle = Math.min(1, n.left / Math.max(60, n.clock)) * 330; if (t <= 10 && t < toll && !over) { toll = t; hear(ctx, 'tap', { volume: 0.7, rate: 0.7 }); secs.scaleX = secs.scaleY = 1.35; } if (t > 10) toll = 11; secs.scaleX = secs.scaleY = secs.scaleX + (1 - secs.scaleX) * Math.min(1, dt * 7);
    waveT.setText(long ? String(n.sent) : s.say('waves', Math.max(1, Math.min(room.waves.length, n.wave + 1)), room.waves.length));
    const e = n.edge(), is = e ? 'pull' : 'lay'; if (is !== actIs) { actIs = is; actPic.setImage(look(ctx, 'i-' + is)); actT.setText(s.say(is)); } actK += (1 - actK) * Math.min(1, dt * 9); const none = !e && n.rugs.every((r) => r); act.scaleX = act.scaleY = actK; actPic.scaleX = actPic.scaleY = actK; act.alpha = actPic.alpha = actT.alpha = none ? 0.5 : 1;
    cards.forEach((c, q) => { const down = !!n.rugs[q]; c.on.visible = n.slot === q && !down; c.off.visible = !c.on.visible; c.off.alpha = down ? 0.35 : 0.8; c.pic.alpha = down ? 0.25 : 1; });
    song.crowd(over ? (n.end === 'clear' ? 0 : 0.05) : long ? Math.min(1, n.here.length / 6 + 0.1) : Math.max(0.02, 1 - n.sent / all));
  });

  function pause(): void {
    if (over || s.layers > 1) return; halted = true; hands = [];
    ctx.platform.mayLeave(true); const o = s.open({ w: 620, h: 560, back: () => shut() }), shut = (): void => { ctx.platform.mayLeave(false); o.close(); halted = false; };
    s.sign(s.say('pause'), 0, 210, 46, { color: PALE, fit: 540 });
    ([['resume', shut, 'main'], ['again', () => ctx.goto('play', { room: i }), 'quiet'], ['help', () => helpSheet(s), 'quiet'], ['leave', () => ctx.goto('map', { at: i }), 'quiet']] as [string, () => void, string][]).forEach(([w, f, kind], q) => s.button({ x: 0, y: 110 - q * 104, w: 420, h: 88, label: s.say(w), kind, id: w, size: 34, go: f })); s.focus('resume');
  }

  // ── Lights out, or midnight
  async function finish(): Promise<void> {
    const won = n.end === 'clear'; for (const a of [...plate, ...bye]) a.kill(); plate = []; bye = []; plateT = byeT = 0; if (finger) fingerOn = false;
    ctx.platform.event('level_end', { level: i + 1, won, how: n.end!, seconds: Math.round(n.t), most: n.most }); if (!won) ctx.platform.event('game_over', { level: i + 1, sent: n.sent });
    if (!won && n.end === 'midnight') { hear(ctx, 'strike'); void s.wait(1).then(() => hear(ctx, 'strike')); }
    await s.wait(won ? 1.3 : 1.2);
    if (won) hear(ctx, 'lamp', { volume: 0.9 });
    const dark = s.face('ink', 0, -36, 864, 720, 36); await s.run(0.5, (k) => { dark.alpha = (won ? 0.66 : 0.4) * k; });
    if (long) { const rec = n.sent > saved.longBest; saved.longBest = Math.max(saved.longBest, n.sent); saved.coins += Math.floor(n.sent / 4); store(s, saved); result(true, Math.floor(n.sent / 4), 0, rec); return; }
    if (won) {
      const fast = n.t <= bellTime(i), tip = TIP(i) + (fast ? FAST : 0), last = saved.done < 10 && i === 9; saved.coins += tip; if (fast) saved.bells[i] = 1; saved.best[i] = Math.max(saved.best[i] ?? 0, n.most); saved.done = Math.max(saved.done, i + 1); saved.late[i] = 0; saved.at = Math.min(9, i + 1); store(s, saved);
      if (last || (i === 9 && !saved.ended)) { await s.wait(1); ctx.goto('morning'); return; } result(true, tip, fast ? 1 : 0, false);
    } else { saved.late[i] = Math.min(LATEST, extra + LATER); store(s, saved); result(false, 0, 0, false); }
  }
  function result(won: boolean, tip: number, bell: number, rec: boolean): void {
    s.open({ w: 800, h: 500, y: 10, dim: 0.55 }); const say = s.say(long ? (n.end === 'dropped' ? 'dropped' : 'midnight') : n.end!); s.sign(say, 0, 206, 56, { color: PALE, fit: 700 });
    if (won) {
      const rows: [string, string][] = long ? [[s.say('longEnd', n.sent), rec ? s.say('record') : s.say('bestIs', saved.longBest)], [s.say('most'), s.say('people', n.most)]] : [[s.say('time'), s.say('secs', Math.round(n.t))], [s.say('most'), s.say('people', n.most)]];
      rows.forEach(([a, b], q) => { const y = 122 - q * 58; s.text(a, -300, y, 32, { align: 'left', color: WHITE, fit: 380 }); s.text(b, 300, y, 34, { align: 'right', font: 'sign', color: PALE, fit: 230 }); });
      s.pic('i-coin', -76, -6, 42, { w: 62 }); s.sign('+' + tip, 10, -6, 46, { color: WHITE }); hear(ctx, 'coin');
      if (!long) { const b = s.pic(bell ? 'bell' : 'bell-off', 200, -6, 42, { w: 84 }); s.text(bell ? s.say('silver') : s.say('bellHow', bellTime(i)), 0, -70, 26, { color: bell ? PALE : '#d9b8a8', fit: 700 }); if (bell) { b.scaleX = b.scaleY = 0; void s.wait(0.5).then(() => { hear(ctx, 'bell'); return s.run(0.35, (k) => { b.scaleX = b.scaleY = k; }, back); }); } }
    } else {
      s.pic(n.end === 'dropped' ? 'glass-off' : 'plain-0-h', -280, 60, 42, { w: n.end === 'dropped' ? 90 : 176 }); s.text(s.say('longEnd', n.sent), 80, 104, 32, { color: WHITE, fit: 480 }); s.text(s.say(extra >= LATEST ? 'still' : 'later', extra >= LATEST ? LATEST : LATER), 80, 18, 28, { color: PALE, fit: 500 });
    }
    const go: [string, () => void, string][] = [...(won && !long && i < 9 ? [['next', () => ctx.goto('map', { at: i + 1, open: true }), 'main'] as [string, () => void, string]] : []), ['again', () => ctx.goto('play', { room: i }), won && !long ? 'quiet' : 'main'], ['doors', () => ctx.goto('map', { at: won && !long ? Math.min(9, i + 1) : i }), 'quiet']];
    go.forEach(([w, f, kind], q) => s.button({ x: (q - (go.length - 1) / 2) * 244, y: -170, w: 228, h: 96, label: s.say(w), kind, id: w, size: 34, go: f })); s.focus(go[0][0]); void ROOMNAMES;
  }
}
