// One run: swipes, keys and the held finger go in, rules.ts moves by sixtieths of a second, view.ts shows it.
import type { Actor } from '../../../engine/api/core';
import { back, fold, wide, type Btn, type Stage } from './kit';
import { CAVES, gearOf, Run, wellFloor, type Cave as CaveData } from './rules';
import { hear, music, quiet } from './sounds';
import { Cave, isDone, laneX, lamps, load, store, type Trip } from './view';
import { helpSheet } from './village';
import { CAVE, NEIGHBOUR, TALK, type Line } from './words';

export interface PlayData { cave: number; well?: boolean }
export const today = (): number => { const d = new Date(); return Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 86400000); };
export const TINTS = ['#a8f58c', '#ffe9a0', '#dcb8ff'];
const TICK = 1 / 60;

export function play(s: Stage, data: unknown): void {
  const { ctx } = s, d = (data ?? { cave: 0 }) as PlayData, saved = load(ctx), i = d.cave, gear = gearOf(saved.own);
  const trip: Trip | null = d.well ? saved.trip ?? { day: today(), floor: 1, ore: 0, powder: 12 + gear.powder, hits: 0 } : null;
  const cave: CaveData = trip ? wellFloor(trip.day, trip.floor) : CAVES[i], n = cave.places.length;
  const run = new Run(cave, gear, trip?.powder, trip?.hits), first = !trip && i === 0 && !isDone(saved, 0), level = trip ? 100 + trip.floor : i + 1;
  const view = new Cave(s, run); view.tintName = 'grain-' + saved.tint; view.bright = saved.bright;
  music(ctx, 'cave', 0.4); ctx.platform.event('level_start', { level });
  // Whoever closes the page in the well has lost the floor, not the trip.
  if (trip) { saved.trip = trip; store(ctx, saved); }
  view.draw(0);
  const device = (): 'touch' | 'pad' | 'keys' => ctx.input.device;
  let left = 0, over = false, wait = 0.5;

  // ── The frame of the page
  s.button({ x: -300, y: 582, w: 88, h: 84, icon: 'i-menu', kind: 'round', id: 'pause', go: () => pause() });
  s.face('tag', 0, 582, 460, 78, 40); s.pic('i-ore', -188, 584, 41, { w: 58 }); s.pic('i-powder', 72, 584, 41, { w: 58 });
  const ore = s.text('888 / 88', -152, 582, 40, { font: 'body', align: 'left', layer: 41 }), pow = s.text('88', 108, 582, 40, { align: 'left', layer: 41, color: TINTS[saved.tint] });
  // The way as a row of dots at the edge: what is lit, what went wrong last time, where she is.
  const top = 430, low = -400, dotY = (p: number): number => low + (top - low) * p / (n + 1);
  s.keep(ctx.world.spawn({ x: 334, y: (top + low) / 2, layer: 38, shape: { kind: 'rect', width: 26, height: top - low + 34, color: '#071021', radius: 13 } })).alpha = 0.8;
  const board = (trip ? [] : saved.marks[i]) ?? [];
  cave.places.forEach((p, k) => { s.keep(ctx.world.spawn({ x: 334, y: dotY(k + 1), layer: 39, shape: { kind: 'circle', radius: p.trap ? 7 : 5, color: board.includes(k) ? '#ff7d5c' : '#5d88a5' } })); });
  const mark = (k: number, color: string): void => { s.keep(ctx.world.spawn({ x: 334, y: dotY(k + 1), layer: 39.5, shape: { kind: 'circle', radius: 9, color } })); };
  const me = s.keep(ctx.world.spawn({ x: 334, y: low, layer: 40, shape: { kind: 'circle', radius: 10, color: '#ffb648' } }));
  const pips = Array.from({ length: gear.hits }, (_, k) => s.keep(ctx.world.spawn({ x: 300 - k * 30, y: 584, layer: 41, shape: { kind: 'circle', radius: 10, color: '#ffb648' } })));
  let blow: Btn | null = null;

  // ── Words on their own plate, one at a time
  let plate: Actor[] = [], plateT = 0;
  const queue: [string, number, number?][] = [];
  const tell = (t: string, seconds = 3.6, y = 486): void => {
    for (const a of plate) a.kill();
    const f = fold(t, 31, 590), rows = f.split('\n').length, w = Math.ceil(Math.min(650, wide(f) * 31 + 70) / 20) * 20, h = 40 + rows * 42;
    plate = [s.face('tag', -14, y - (rows - 1) * 18, w, h, 45), s.text(f, -14, y - (rows - 1) * 18, 31, { layer: 46 })]; plateT = seconds;
    const all = plate; void s.run(0.18, (k) => { for (const a of all) if (a.alive) a.alpha = k; });
  };
  /** Things said at a place of the way in, one step ahead of what they are about. */
  const lines: [number, string][] = [];
  if (!trip) {
    const at = (kind: string): number => cave.places.findIndex((p) => p.trap === kind) - 0.8, fresh = !isDone(saved, i);
    if (i === 1 && fresh) lines.push([0.1, 'fewer']); if (i === 2 && fresh) lines.push([0.1, 'single']); if (i === 3 && fresh) lines.push([0.1, 'stones']);
    if (i > 3) for (const k of ['bridge', 'wind', 'loose']) if (at(k) >= -0.8 && (fresh || !saved.seen.includes(k))) lines.push([Math.max(0.05, at(k)), k]);
    if (i === 9 && fresh) lines.push([0.1, 'spare'], [cave.eyes, 'eyesTip']);
    if (gear.whistles && !saved.seen.includes('whistle')) lines.push([3.2, 'whistleTip']);
    if (!fresh || (i > 3 && !lines.length)) { const t = TALK.in[Math.floor(ctx.random.next() * 3)]; queue.push([t[1][s.lang], 2.6]); }
  } else queue.push([s.say('floor', trip.floor), 1.8]);

  // ── The hand that shows it once
  let hand: Actor | null = first ? s.pic('hand', 0, -470, 47, { w: 120 }) : null, lesson = first ? 1 : 0;
  if (first) tell(s.say(device() === 'touch' ? 'hold' : device() === 'pad' ? 'holdPad' : 'holdKey'), 99);

  // ── Fingers: down is pouring, sideways is a lane; both at once is allowed
  const fingers = new Map<number, { x: number; t: number; y: number }>();
  let pad = 0;
  const steer = (by: number): void => { if (s.layers > 1 || over) return; if (run.steer(by)) { hear(ctx, 'move', { volume: 0.5 }); if (lesson === 2) { lesson = 0; hand?.kill(); hand = null; plateT = Math.min(plateT, 0.6); } } };
  const read = (dt: number): void => {
    let hold = false;
    for (const f of ctx.input.pointers) {
      if (f.down && !fingers.has(f.id)) { if (!s.scope.hots.some((h) => !h.dead && Math.abs(f.x - h.x) < h.w / 2 && Math.abs(f.y - h.y) < h.h / 2)) fingers.set(f.id, { x: f.x, y: f.y, t: 0 }); }
      const q = fingers.get(f.id); if (!q) continue;
      if (!f.down) { fingers.delete(f.id); continue; }
      const dx = f.x - q.x; if (Math.abs(dx) > 52) { steer(Math.sign(dx)); q.x = f.x + Math.sign(dx) * 46; }
      q.t += dt; if (q.t > 0.16) hold = true;
    }
    if (ctx.input.down('ok')) hold = true;
    const w = Math.abs(ctx.input.stick('nav').x) > 0.5 && device() === 'pad' ? Math.sign(ctx.input.stick('nav').x) : 0; if (w && w !== pad) steer(w); pad = w;
    if (ctx.input.pressed('left')) steer(-1); if (ctx.input.pressed('right')) steer(1);
    if (ctx.input.pressed('blow') || ctx.input.pressed('alt')) whistle();
    if (device() === 'pad' && ctx.input.pressed('more')) pause();
    run.hold = hold && run.phase === 'in';
  };
  const whistle = (): void => { if (over || run.whistle() === -2) return; hear(ctx, 'whistle'); if (!run.whistles) { blow?.remove(); blow = null; } };
  s.scope.keys = () => true;
  s.scope.back = () => { if (!over) pause(); };

  let feet = 0, pourT = 0;
  const news = (): void => {
    for (const e of [...run.news]) {
      const x = view.X, y = view.RY;
      if (e.kind === 'pour') { hear(ctx, 'pour', { volume: 0.8 }); mark(e.at!, TINTS[saved.tint]); s.fx.burst({ look: 'soft', count: 12, life: [0.5, 0.9], speed: [20, 90], angle: 0, spread: 360, size: [22, 4], color: TINTS[saved.tint], alpha: [0.9, 0] }, x, y - 20); if (lesson === 1) { lesson = 2; for (const a of plate) a.kill(); plate = []; plateT = 0; queue.unshift([s.say(device() === 'touch' ? 'swipe' : 'swipeKey'), 99]); } }
      else if (e.kind === 'empty') { hear(ctx, 'empty', { volume: 0.5 }); if (!saved.seen.includes('empty') || i < 3) { queue.push([s.say('empty'), 2.8]); remember('empty'); } }
      else if (e.kind === 'pick') { hear(ctx, 'pick', { volume: 0.7 }); s.fx.burst({ look: 'spark', count: 9, life: 0.5, speed: [80, 200], angle: 90, spread: 200, size: [14, 5], color: ['#ffb648', '#fff0cf'], pickColor: true, alpha: [1, 0] }, x, y + 20); }
      else if (e.kind === 'hit') { hear(ctx, 'hit'); if (e.worth) { hear(ctx, 'spill', { volume: 0.7 }); s.fx.burst({ look: 'shard', count: Math.min(14, 3 + e.worth), life: [0.6, 1], speed: [120, 280], angle: 90, spread: 220, gravity: 500, size: [18, 10], color: ['#ffb648', '#e8892c'], pickColor: true, spin: [90, 300], alpha: [1, 1, 0] }, x, y); } mark(e.at! < 0 ? cave.eyes - 1 : e.at!, '#ff7d5c'); if (run.phase !== 'in') { const p = pips[gear.hits - run.hits]; if (p) p.alpha = 0.2; } if (lesson === 2) { lesson = 0; hand?.kill(); hand = null; plateT = 0.6; } }
      else if (e.kind === 'dark') { hear(ctx, 'dark'); quiet(ctx, 1.4); for (const a of plate) a.kill(); plate = []; queue.length = 0; plateT = 0; lesson = 0; hand?.kill(); hand = null; tell(trip ? s.say('atRisk', trip.ore + run.ore) : s.say('enough', run.ore, cave.need), 1.9); }
      else if (e.kind === 'turned') { if (i === 0 && !trip) queue.push([s.say('follow'), 3.2]); if (gear.whistles) blow = s.button({ x: 262, y: -540, w: 128, h: 120, icon: 'i-whistle', kind: 'round', id: 'blow', size: 78, quiet: true, go: whistle }); }
      else if (e.kind === 'safe') { hear(ctx, 'safe', { volume: 0.55 }); s.fx.burst({ look: 'soft', count: 8, life: 0.7, speed: [20, 80], angle: 90, spread: 180, size: [18, 3], color: TINTS[saved.tint], alpha: [0.8, 0] }, x, y - 30); }
      else if (e.kind === 'fork') queue.unshift([s.say('short'), 2.4]);
      else if (e.kind === 'home' || e.kind === 'carried') { over = true; void end(); }
    }
  };
  const remember = (k: string): void => { if (!saved.seen.includes(k)) { saved.seen.push(k); store(ctx, saved); } };
  let near = false, eyed = false;
  s.each((dt) => {
    if (s.layers > 1 && !over) return;
    dt = Math.min(dt, 0.1);
    if (plateT > 0 && (plateT -= dt) <= 0) { const all = plate; plate = []; void s.run(0.2, (k) => { for (const a of all) if (a.alive) a.alpha = 1 - k; }).then(() => all.forEach((a) => a.kill())); }
    if (plateT <= 0 && queue.length && !over) { const q = queue.shift()!; tell(q[0], q[1]); }
    if (wait > 0) { wait -= dt; fingers.clear(); }
    else if (!over) {
      read(dt); left += dt;
      while (left >= TICK && !over) {
        const was = run.pos; left -= TICK; run.step(TICK); news();
        if (run.phase === 'in') for (const l of [...lines]) if (run.pos >= l[0]) { lines.splice(lines.indexOf(l), 1); queue.push([s.say(l[1]), 3.4]); if (l[1] !== 'spare') remember(l[1]); }
        const f = Math.floor(run.pos * 5); if (f !== feet && was !== run.pos) { feet = f; hear(ctx, 'step', { volume: run.phase === 'in' ? 0.32 : 0.5, rate: 0.95 + (f % 3) * 0.04 }); }
        if (run.phase === 'in') { const b = run.cave.places[Math.round(run.pos - 0.66)]; if (b && was < Math.round(run.pos - 0.66) + 1.17 && run.pos >= Math.round(run.pos - 0.66) + 1.17) { if (b.trap === 'bridge') hear(ctx, 'bridge'); if (b.trap === 'loose') { hear(ctx, 'fall'); s.fx.burst({ look: 'smoke', count: 12, life: [0.5, 0.9], speed: [30, 120], angle: 90, spread: 220, size: [26, 60], color: '#5d88a5', alpha: [0.5, 0] }, laneX(1), view.RY - 60); } } }
        if (cave.eyes >= 0 && !eyed && run.phase === 'back' && run.pos < cave.eyes + 2.6 + 0.6) { eyed = true; queue.length = 0; tell(s.say('eyes'), 3); }
        if (run.phase === 'back' && !near && run.pos < 2.2) { near = true; music(ctx, 'cave', 0.45); }
      }
      if (run.hold && run.powder > 0) { pourT -= dt; if (pourT <= 0) { pourT = 0.05; s.fx.burst({ look: 'dot', count: 2, life: [0.3, 0.6], speed: [10, 50], angle: 270, spread: 80, size: [8, 3], color: TINTS[saved.tint], alpha: [1, 0] }, view.X + 30, view.RY - 6); } }
    }
    view.draw(dt);
    ore.setText(trip ? String(trip.ore + run.ore) : `${run.ore} / ${cave.need}`); pow.setText(String(run.powder)); me.y = dotY(run.pos);
    pips.forEach((p, k) => { if (run.phase === 'in') p.visible = false; else { p.visible = k < gear.hits; p.x = 194 - k * 22; p.y = 528; p.scaleX = p.scaleY = 0.8; } });
    if (hand) { if (lesson === 1) { hand.x = 0; hand.y = -500 + Math.max(0, Math.sin(s.now * 2.2)) * 22; } else { hand.x = -Math.cos(s.now * 2.6) * 120; hand.y = -500; } }
  });

  const again = (): void => { ctx.goto('play', { ...d }); };
  const leave = (): void => { ctx.goto('village', { at: i }); };
  function pause(): void {
    if (over) return;
    const o = s.open({ w: 600, h: 720, back: () => shut() }), shut = (): void => { ctx.platform.mayLeave(false); o.close(); wait = 0.7; };
    ctx.platform.mayLeave(true); s.sign(s.say('paused'), 0, 280, 54, { layer: 43, fit: 520 });
    const list: [string, () => void, string][] = [['resume', shut, 'main']]; if (!trip) list.push(['again', again, 'quiet']); list.push(['help', () => helpSheet(s), 'quiet'], ['leave', leave, 'quiet']);
    list.forEach(([w, f, kind], k) => s.button({ x: 0, y: 176 - k * 116, w: 470, h: 96, label: s.say(w), kind, id: w, size: 36, go: f }));
    const lab = (): string => s.say(saved.bright ? 'dashOn' : 'dashOff'), b = s.button({ x: 0, y: -292, w: 470, h: 80, label: lab(), kind: 'quiet', id: 'dash', size: 30, go: () => { saved.bright = !saved.bright; view.bright = saved.bright; store(ctx, saved); b.set(lab()); } });
    if (s.byKeys || device() !== 'touch') s.focus('resume');
  }

  // ── The end of the run
  async function end(): Promise<void> {
    for (const a of plate) a.kill(); plate = []; plateT = 0; blow?.remove();
    const home = run.phase === 'home'; if (!trip) { saved.marks[i] = [...new Set(run.hurt.filter((k) => k >= 0))]; }
    hear(ctx, home ? 'home' : 'carried'); if (home) { const g = s.pic('warm', view.X, view.RY - 60, 30, { w: 900, alpha: 0 }); await s.run(1.1, (k) => { g.alpha = k; }); } else await s.wait(1);
    if (trip) return wellSheet(home);
    const spareN = i >= 9 && home ? run.powder : 0, enough = home && run.ore >= cave.need, was = isDone(saved, i), before = lamps(saved);
    const pay = !enough ? Math.ceil(run.ore / (home ? 2 : 1)) : was ? Math.round((run.ore + spareN) / 2) : run.ore + spareN;
    ctx.platform.event('level_end', { level, won: enough, ore: run.ore, bumps: run.bumps });
    saved.coins += pay; saved.at = i;
    const clean = enough && !run.bumps, kept = enough && run.powder >= 3, wasClean = !!saved.clean[i], wasKept = !!saved.saved[i];
    if (enough) { saved.best[i] = Math.max(saved.best[i] ?? 0, run.ore); saved.clean[i] = wasClean || clean; saved.saved[i] = wasKept || kept; if (i < 14 && !was) saved.at = i + 1; }
    const ending = enough && i === 14 && !saved.ended; if (ending) saved.ended = true;
    store(ctx, saved); if (enough) ctx.platform.rank.submit(lamps(saved) + saved.clean.filter(Boolean).length + saved.saved.filter(Boolean).length + saved.wellBest * 5);
    s.open({ w: 660, h: 940, y: 10, dim: 0.75 });
    s.sign(s.say(enough ? 'won' : home ? 'lack' : 'carried'), 0, 400, 50, { layer: 43, fit: 590 });
    if (enough) {
      const b = s.pic('burrow-off', 0, 236, 43, { w: 250 }), l = s.pic(was ? 'lamp-on' : 'lamp-off', 130, 200, 44, { w: 84 }); if (was) b.setImage('art.burrow-on');
      const f = s.pic('folk-' + i, 0, 226, 44, { w: 104, alpha: was ? 1 : 0 });
      if (!was) void s.wait(0.6).then(() => { s.pic('burrow-on', 0, 236, 43.5, { w: 250 }); s.pic('lamp-on', 130, 200, 44.5, { w: 84 }); hear(ctx, 'lamp'); void s.run(0.4, (k) => { if (f.alive) { f.alpha = k; f.scaleX = f.scaleY = 0.7 + 0.3 * k; } }, back); void l; });
      s.text(fold(was ? talk('won') : NEIGHBOUR[i][s.lang], 28, 560), 0, 94, 28, { layer: 43, color: '#fff0cf' });
    } else { s.pic('front-oops', 0, 256, 44, { w: 150 }); s.text(fold(s.say(home ? 'lackSub' : 'carriedSub'), 30, 570), 0, 98, 30, { layer: 43 }); }
    // What came home, against what was asked
    s.pic('i-ore', -230, 8, 44, { w: 62 }); s.sign(`${run.ore}`, -180, 8, 58, { font: 'body', align: 'left', layer: 44, color: enough ? '#a8f58c' : '#ff7d5c' }); s.text(`/ ${cave.need}`, -80, 4, 36, { align: 'left', layer: 44, color: '#b9d3dd' });
    s.text(`${s.say('pay')} +${pay}`, 250, 8, 36, { align: 'right', layer: 44, color: '#ffb648' });
    const note = enough && was ? s.say('halfPay') : spareN ? s.say('extra', spareN) : !enough && run.hurt.length ? s.say('board') : '';
    if (note) s.text(fold(note, 27, 580), 0, -58, 27, { layer: 43, color: '#b9d3dd' });
    if (enough) ([['m-clean', 'clean', clean, wasClean], ['m-save', 'saved', kept, wasKept]] as [string, string, boolean, boolean][]).forEach(([pic, key, got, had], k) => {
      const x = k ? 150 : -150, a = s.pic(got || had ? pic : 'm-none', x, -146, 44, { w: 92, alpha: got || !had ? 1 : 0.5 }); if (got) void s.wait(0.9 + k * 0.3).then(() => s.run(0.3, (q) => { if (a.alive) a.scaleX = a.scaleY = 1.5 - 0.5 * q; }, back));
      s.text(s.say(key), x, -212, 27, { layer: 43, fit: 280, color: got || had ? '#fff0cf' : '#7fa7bd' });
    });
    else s.text(fold(talk('lost'), 28, 560), 0, -160, 28, { layer: 43, color: '#ffd277' });
    void before;
    if (ending) { s.button({ x: 0, y: -350, w: 420, h: 120, label: s.say('onward'), id: 'next', size: 48, go: () => ctx.goto('finale') }); s.focus('next'); s.scope.back = () => ctx.goto('finale'); return; }
    const next = enough && i < 14;
    s.button({ x: 0, y: -310, w: 420, h: 112, label: s.say(next ? 'next' : 'again'), id: 'next', size: 46, go: next ? () => ctx.goto('play', { cave: i + 1 }) : again });
    if (next) s.button({ x: -150, y: -416, w: 280, h: 82, label: s.say('again'), kind: 'quiet', id: 'again', size: 31, go: again });
    s.button({ x: next ? 150 : 0, y: -416, w: 280, h: 82, label: s.say('village'), kind: 'quiet', id: 'home', size: 31, go: leave });
    s.scope.back = leave; s.focus('next');
  }
  const talk = (k: 'won' | 'lost'): string => { const l: Line = TALK[k][Math.floor(ctx.random.next() * TALK[k].length)][1]; return l[s.lang]; };

  function wellSheet(home: boolean): void {
    const t = trip!, got = home ? t.ore + run.ore : Math.floor((t.ore + run.ore * 2) / 2), floors = home ? t.floor : t.floor - 1, best = floors > saved.wellBest || (floors === saved.wellBest && got > saved.wellOre);
    ctx.platform.event('level_end', { level, won: home, ore: run.ore });
    if (best) { saved.wellBest = floors; saved.wellOre = got; }
    const shard = home && [4, 7, 10].indexOf(t.floor) >= saved.shards; if (shard) saved.shards++;
    const after: Trip = { day: t.day, floor: t.floor + 1, ore: got, powder: Math.min(12 + gear.powder, run.powder + gear.refill), hits: run.hits };
    const cash = (): void => { saved.coins += got; saved.trip = null; store(ctx, saved); ctx.platform.rank.submit(lamps(saved) + saved.clean.filter(Boolean).length + saved.saved.filter(Boolean).length + saved.wellBest * 5); ctx.platform.event('game_over', { score: floors }); };
    if (home) { saved.trip = after; store(ctx, saved); } else cash();
    s.open({ w: 640, h: 860, y: 10, dim: 0.75 });
    s.sign(home ? s.say('floor', t.floor) : s.say('carried'), 0, 356, 56, { layer: 43, fit: 570 }); if (best && floors) s.text(s.say('record'), 0, 296, 30, { layer: 43, color: '#ffb648' });
    s.pic(home ? 'front-glad' : 'front-oops', -160, 150, 44, { w: 150 }); s.pic('i-ore', 40, 172, 44, { w: 80 }); s.text(String(got), 100, 172, 64, { align: 'left', layer: 44, color: '#ffb648' });
    if (home) { s.pic('i-powder', 40, 82, 44, { w: 70 }); s.text(String(after.powder), 100, 82, 46, { align: 'left', layer: 44, color: '#a8f58c' }); }
    s.text(fold(home ? s.say('bumpsLeft', gear.hits - run.hits) : s.say('carriedSub'), 30, 550), 0, -20, 30, { layer: 43 });
    if (shard) { s.pic('shard', -240, -110, 44, { w: 70 }); s.text(fold(s.say('shardGot'), 28, 420), -190, -110, 28, { align: 'left', layer: 44, color: '#ffe9a0' }); hear(ctx, 'lamp'); }
    if (home) {
      s.button({ x: 0, y: -230, w: 440, h: 112, label: s.say('down'), id: 'down', size: 44, go: () => ctx.goto('play', { cave: i, well: true }) });
      s.button({ x: 0, y: -350, w: 440, h: 96, label: s.say('up'), kind: 'quiet', id: 'up', size: 36, go: () => { cash(); hear(ctx, 'coin'); ctx.goto('village', { at: 14 }); } });
      s.focus('down'); s.scope.back = () => ctx.goto('village', { at: 14 });
    } else { s.button({ x: 0, y: -290, w: 420, h: 112, label: s.say('village'), id: 'up', size: 44, go: () => ctx.goto('village', { at: 14 }) }); s.focus('up'); s.scope.back = () => ctx.goto('village', { at: 14 }); }
  }
  void CAVE;
}
