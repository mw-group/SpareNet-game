// One run: taps and keys go in, the street of rules.ts moves by sixtieths of a second, view.ts shows it.
import type { Actor } from '../../../engine/api/core';
import { back, fold, look, out, type Btn, type Stage } from './kit';
import { bellPay, gearOf, homeward, longStreet, NEED, PLAIN, Run, stampPay, STREETS, type Case, type Street } from './rules';
import { helpSheet } from './sheets';
import { hear, music } from './sounds';
import { allRung, homeRung, load, rung, store, Town, type Tape } from './view';
import { LESSON, STREET, TALK, type Line } from './words';

export interface PlayData { street: number; home?: boolean; endless?: boolean; replay?: boolean }
export const today = (): number => { const d = new Date(); return Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / 86400000); };
/** The footprints of the first street: where to tap, closer before the crate. */
export const PRINTS = [2, 4, 6, 8, 10, 12, 14, 16, 18, 19.8, 21.4, 23, 24.4];
const TICK = 1 / 60;
const FALLS: Record<string, string> = { box: 'crash', door: 'door', tub: 'tub', gate: 'gate' };

export function play(s: Stage, data: unknown): void {
  const { ctx } = s, d = (data ?? { street: 0 }) as PlayData, saved = load(ctx), i = d.street;
  const day = today(), base = STREETS[i], street: Street = d.endless ? longStreet(day) : d.home ? homeward(base) : base;
  const tape: Tape | null = d.replay ? saved.best[i] : null, box: Case = d.home ? saved.box : 'none';
  const gear = tape ? gearOf(tape.own, 'none', false) : d.endless || d.home || saved.own.length ? gearOf(saved.own, box, !!d.home) : PLAIN;
  const run = new Run(street, gear), first = !d.home && !d.endless && !d.replay && i === 0 && !rung(saved, 0);
  const town = new Town(s, street, d.endless ? day % 4 : Math.floor(i / 3), i === 0 && !d.home && !d.endless ? PRINTS : []);
  music(ctx, 'festival', i > 8 || d.endless ? 0.34 : 0.4);
  if (!d.replay) ctx.platform.event('level_start', { level: d.endless ? 200 : i + 1 + (d.home ? 100 : 0) });
  town.aim(run, 0, true); town.draw(run, 0);
  let tick = 0, left = 0, wait = d.replay ? 0.8 : first ? 0.9 : 0.45, over = false, halted = false;
  const log: Tape = { stand: [], jump: [], mend: [], own: [...saved.own], box, lead: 0 };

  // ── The frame of the page
  const head: Btn = s.button({ x: -584, y: 304, w: 84, h: 78, icon: d.replay ? 'i-back' : 'i-pause', kind: 'round', id: 'pause', go: () => (d.replay ? leave() : pause()) });
  void head;
  if (!d.replay) s.button({ x: 584, y: 304, w: 84, h: 78, icon: 'i-again', kind: 'round', id: 'again', go: () => again() });
  const mendB = saved.own.includes('hand') && !d.replay ? s.button({ x: -584, y: 206, w: 92, h: 86, icon: 'i-hand', kind: 'gold', id: 'mend', go: () => mend() }) : null;
  s.face('tag', 446, 304, 150, 62, 40); s.pic('sack', 400, 306, 41, { w: 54 });
  const count = s.text('', 468, 304, 36, { font: 'sign', color: '#f6ecd6', layer: 41 });
  // The rail: the whole street, Pim on it, the falling one behind her.
  const RX = -470, RW = 940, RY = -318, railAt = (x: number): number => (d.endless ? RX + RW - 40 - (run.x - x) * 22 : RX + 30 + Math.max(0, Math.min(1, x / street.long)) * (RW - 60));
  const rail = s.face('tag', 0, RY, RW, 34, 40); rail.alpha = 0.92;
  if (!d.endless) for (const t of street.things) { const a = s.ctx.world.spawn({ x: railAt(t.x), y: RY, layer: 41, shape: { kind: 'rect', width: t.kind in NEED ? 9 : 5, height: t.kind in NEED ? 18 : 10, color: '#8aa3b0', radius: 2 } }); s.keep(a); }
  if (!d.endless) s.pic('bell', railAt(street.long), RY + 4, 42, { w: 38 });
  const pimDot = s.pic('dot-pim', 0, RY + 4, 44, { w: 52 }), redDot = s.pic('dot-red', 0, RY + 2, 43, { w: 32 });
  const points = d.endless ? s.text('', 0, 304, 44, { font: 'sign', color: '#f6ecd6', outline: { color: '#22395a', width: 7 }, layer: 41 }) : null;

  // ── Words on their own plate, one line at a time
  let plate: Actor[] = [], plateT = 0;
  const tell = (t: string, seconds = 4, who = -1): void => {
    for (const a of plate) a.kill();
    const size = 30, w = Math.min(980, Math.max(300, t.length * size * (/[\u3040-\u9fff]/.test(t) ? 1.06 : 0.58) + (who < 0 ? 80 : 150)));
    plate = [s.face('tag', 0, 214, Math.ceil(w / 20) * 20, 66, 45), s.text(t, who < 0 ? 0 : 30, 214, size, { color: '#f6ecd6', layer: 46, fit: w - 50 })];
    if (who >= 0) plate.push(s.pic(who ? 'dot-red' : 'dot-pim', -w / 2 + 44, 216, 46, { w: who ? 30 : 50 }));
    plateT = seconds; const all = plate; void s.run(0.18, (k) => { for (const a of all) if (a.alive) a.alpha = k; });
  };
  const lessons = d.home || d.endless || d.replay ? [] : [...(LESSON[i + 1] ?? [])];
  if (d.endless) tell(s.say('longTip'), 2.6);
  if (d.endless && !saved.seen.includes('bag')) lessons.push(['bagTip', 34]);
  const device = (): 'touch' | 'pad' | 'keys' => ctx.input.device;

  // ── The finger that shows the first taps
  let finger: Actor | null = first && !tape ? s.pic('hand', 0, 0, 47, { w: 120 }) : null;
  if (first) tell(s.say(device() === 'touch' ? 'tapRight' : device() === 'pad' ? 'padRight' : 'keyRight'), 9);

  const stand = (): void => {
    if (over || halted || d.replay) return;
    log.stand.push(tick);
    if (run.left <= 0 && !run.arrived) hear(ctx, 'nope', { volume: 0.5 });
    run.stand();
  };
  const jump = (): void => { if (over || halted || d.replay) return; log.jump.push(tick); if (run.jump()) hear(ctx, 'tap', { volume: 0.4 }); };
  const mend = (): void => { if (over || halted || d.replay) return; const at = run.mend(); if (at < 0) { hear(ctx, 'nope'); return; } log.mend.push(tick); hear(ctx, 'stand'); mendB?.enable(false); const m = run.dominoes[at]; s.fx.burst({ look: 'dot', count: 10, life: 0.5, speed: [60, 160], angle: 90, spread: 160, size: [16, 6], color: ['#f4bd45', '#f6ecd6'], pickColor: true, alpha: [1, 0] }, town.X(m.x), town.Y(m.x) + 120); };

  // ── The step
  const news = (): void => {
    for (const n of run.news) {
      if (n.kind === 'stand') { hear(ctx, 'stand', { volume: 0.75, rate: 0.94 + run.dots(run.dominoes[n.i!].push) * 0.05 }); town.pim.placing = 1; if (finger && run.dominoes.length > 4) { finger.kill(); finger = null; } }
      else if (n.kind === 'jump') hear(ctx, 'jump', { volume: 0.7 });
      else if (n.kind === 'land') { hear(ctx, 'land', { volume: 0.6 }); s.fx.burst({ look: 'smoke', count: 5, life: 0.45, speed: [30, 90], angle: 90, spread: 150, size: [14, 30], color: '#f6ecd6', alpha: [0.8, 0] }, town.X(run.x), town.Y(run.x) + 6); }
      else if (n.kind === 'start') { town.push(); hear(ctx, 'fall'); if (!first && !d.replay && !plateT && ctx.random.next() < 0.4) tell(TALK.push[i > 0 ? Math.floor(ctx.random.next() * 2) : 0][1][s.lang], 1.6, 1); }
      else if (n.kind === 'fall') { const near = Math.max(0.12, Math.min(1, 1.25 - run.ahead / 5)); hear(ctx, 'fall', { volume: run.arrived ? 0.7 : near * 0.9, rate: 0.9 + run.dots(run.dominoes[n.i!].push) * 0.07 }); }
      else if (n.kind === 'push') { town.topple(n.thing!); const a = town.X(n.thing!.x), b = town.Y(n.thing!.x), far = Math.min(1, 1.2 - run.ahead / 9); hear(ctx, FALLS[n.thing!.kind], { volume: Math.max(0.35, far) }); void s.wait(0.36).then(() => s.fx.burst({ look: 'smoke', count: 9, life: [0.4, 0.7], speed: [50, 170], angle: 60, spread: 110, size: [18, 44], color: ['#f6ecd6', '#e6d3ae'], pickColor: true, alpha: [0.85, 0] }, a + 60, b + 10)); if (n.thing!.kind === 'tub') hear(ctx, 'water', { volume: 0.5 }); }
      else if (n.kind === 'bag') { hear(ctx, 'bag'); s.fx.burst({ look: 'paper', count: 10, life: 0.6, speed: [80, 200], angle: 90, spread: 160, gravity: 200, size: [14, 8], color: ['#f4bd45', '#f6ecd6'], pickColor: true, alpha: [1, 0] }, town.X(n.thing!.x), town.Y(n.thing!.x) + 60); }
    }
  };
  s.each((dt) => {
    if (s.layers > 1 && !over) return;
    dt = Math.min(dt, 0.1);
    if (plateT > 0 && (plateT -= dt) <= 0) { const all = plate; plate = []; void s.run(0.2, (k) => { for (const a of all) if (a.alive) a.alpha = 1 - k; }).then(() => all.forEach((a) => a.kill())); }
    if (wait > 0) { wait -= dt; }
    else if (!over || run.end === null) {
      read();
      left += dt;
      while (left >= TICK) {
        left -= TICK;
        if (tape) { for (const t of tape.stand) if (t === tick) run.stand(); for (const t of tape.jump) if (t === tick) run.jump(); for (const t of tape.mend) if (t === tick) run.mend(); }
        run.step(TICK); tick++; news();
        for (const l of [...lessons]) if (run.x >= l[1]) { lessons.splice(lessons.indexOf(l), 1); const key = l[0] === 'edgeTap' && device() !== 'touch' ? 'edge' : l[0]; tell(s.say(key), key === 'dots' ? 5 : 4); if (key === 'bagTip') { saved.seen.push('bag'); store(ctx, saved); } }
        if (run.end && !over) { over = true; void end(); }
      }
    }
    if (!halted) town.aim(run, dt);
    town.draw(run, dt);
    count.setText(String(run.left)); if (run.left < 10 && !run.arrived) count.scaleX = count.scaleY = 1.12;
    pimDot.x = railAt(run.x); redDot.visible = run.front >= 0; redDot.x = Math.max(RX + 16, railAt(run.frontX));
    const tight = run.front >= 0 && !run.arrived && run.ahead < 1; rail.scaleY += ((tight ? 1.7 : 1) - rail.scaleY) * Math.min(1, dt * 8);
    points?.setText(String(run.score));
    if (finger) { const beat = PRINTS.find((p) => p > run.x - 0.35) ?? 99, q = Math.max(0, 1 - Math.abs(beat - run.x) / 1); finger.x = 420; finger.y = -20 - 34 * q; finger.scaleX = finger.scaleY = 1.35 - 0.14 * q; }
  });
  // Every finger counts, so two thumbs can take turns.
  const read = (): void => {
    for (const f of ctx.input.pointers) {
      if (!f.pressed || s.scope.hots.some((h) => !h.dead && Math.abs(f.x - h.x) < h.w / 2 && Math.abs(f.y - h.y) < h.h / 2)) continue;
      if ((f.x < 0) !== saved.swap) jump(); else stand();
    }
    if (ctx.input.pressed('ok')) stand();
    if (ctx.input.pressed('hop')) jump();
    const y = device() === 'pad' ? ctx.input.stick('nav').y : 0; if (y > 0.5 && !held) jump(); held = y > 0.5;
    if (ctx.input.pressed('alt')) mend();
    if (device() === 'pad' && ctx.input.pressed('back')) jump();
    if (device() === 'pad' && ctx.input.pressed('more')) pause();
  };
  let held = false;
  s.scope.keys = () => true;
  s.scope.back = () => { if (d.replay) leave(); else if (device() !== 'pad') { if (run.t > 0 && !over) pause(); else leave(); } };

  const again = (): void => { ctx.goto('play', { ...d }); };
  const leave = (): void => { ctx.goto('map', { at: d.street, home: d.home }); };
  function pause(): void {
    if (over) return;
    const o = s.open({ w: 640, h: 600, back: () => shut() }), shut = (): void => { ctx.platform.mayLeave(false); o.close(); wait = 0.7; };
    ctx.platform.mayLeave(true);
    s.sign(s.say('paused'), 0, 232, 46, { layer: 43, fit: 560 });
    const swap = (): string => s.say(saved.swap ? 'swapOn' : 'swapOff');
    ([['resume', shut, 'main'], ['again', again, 'quiet'], ['help', () => helpSheet(s), 'quiet'], ['back', leave, 'quiet']] as [string, () => void, string][]).forEach(([w, f, kind], n) => s.button({ x: 0, y: 144 - n * 96, w: 440, h: 82, label: s.say(w), kind, id: w, size: 32, go: f }));
    const b = s.button({ x: 0, y: -236, w: 540, h: 70, label: swap(), kind: 'quiet', id: 'swap', size: 26, go: () => { saved.swap = !saved.swap; store(ctx, saved); b.set(swap()); } });
    if (s.byKeys || device() !== 'touch') s.focus('resume');
  }

  // ── The end of the run
  async function end(): Promise<void> {
    const won = run.end === 'rang';
    for (const a of plate) a.kill(); plate = []; plateT = 0; finger?.kill(); finger = null;
    if (d.replay) { if (won) { town.ring(); hear(ctx, 'bell'); } await s.wait(2.6); leave(); return; }
    ctx.platform.event('level_end', { level: d.endless ? 200 : i + 1 + (d.home ? 100 : 0), won, how: run.end!, x: Math.round(run.x) });
    if (won) { town.ring(); hear(ctx, 'bell'); s.fx.burst({ look: 'ring', count: 3, life: [0.9, 1.4], speed: 0, size: [60, 420], color: '#f4bd45', alpha: [0.8, 0] }, town.X(street.long), town.Y(street.long) + 380 * town.S / 64); s.fx.burst({ look: 'paper', count: 46, life: [1.6, 2.8], speed: [160, 420], angle: 90, spread: 150, gravity: 260, drag: 1.1, size: [15, 11], color: ['#f4bd45', '#f6ecd6', '#6d8fa1', '#2f5580'], pickColor: true, spin: [90, 400], alpha: [1, 1, 0] }, town.X(street.long) - 30, town.Y(street.long) + 330); await s.wait(2.1); wonSheet(); }
    else { hear(ctx, run.end === 'water' ? 'water' : run.end === 'cat' ? 'meow' : 'stop'); if (run.end === 'cat') town.swat(street.things.filter((t) => t.kind === 'cat').sort((a, b) => Math.abs(a.x - run.last.x) - Math.abs(b.x - run.last.x))[0]); town.bad = run.end === 'water' ? -1 : run.end === 'gap' && run.dominoes[run.endAt + 1] ? run.endAt + 1 : Math.max(0, run.endAt); await s.wait(0.55); d.endless ? farSheet() : lostSheet(); }
  }
  const why = (): string => {
    const e = run.end!, a = run.dominoes[run.endAt], b = run.dominoes[run.endAt + 1];
    if (e === 'gap' && !b) return s.say('lastWhy');
    if (e === 'gap') return s.say('gapWhy', ((b?.x ?? run.x) - a.x).toFixed(1), (run.limit(a.x) - a.x).toFixed(1));
    if (e === 'heavy') { const t = street.things.find((q) => q.kind in NEED && q.x > a.x)!; return s.say('heavyWhy', a.push.toFixed(1), run.need(t).toFixed(1)); }
    return s.say(e + 'Why');
  };
  function lostSheet(): void {
    const pay = Math.floor((run.dominoes.length - 1) / 10); saved.coins += pay; store(ctx, saved);
    s.open({ w: 1000, h: 262, y: 206, dim: 0 });
    s.sign(s.say(run.end!), -180, 278, 46, { layer: 43, fit: 570 });
    s.text(fold(why(), 27, 580), -180, 212, 27, { layer: 43, fit: 580 });
    const talk = TALK.lost[Math.floor(ctx.random.next() * TALK.lost.length)], line = fold(talk[1][s.lang], 24, 480);
    s.pic(talk[0] ? 'dot-red' : 'dot-pim', -438, 130, 43, { w: talk[0] ? 30 : 50 }); s.text(line, -398, 130, 24, { layer: 43, align: 'left', color: '#3b5674' });
    if (pay) { s.pic('i-coin', 60, 130, 43, { w: 40 }); s.text('+' + pay, 88, 130, 26, { layer: 43, align: 'left' }); }
    s.button({ x: 318, y: 238, w: 300, h: 112, label: s.say('again'), icon: undefined, id: 'again', size: 44, go: again });
    s.button({ x: 318, y: 130, w: 300, h: 74, label: s.say('back'), kind: 'quiet', id: 'back', size: 28, go: leave });
    s.scope.back = leave; s.focus('again');
  }
  function farSheet(): void {
    const score = run.score, best = score > saved.longBest; if (best) saved.longBest = score; saved.longDay = day; saved.coins += Math.floor(run.dominoes.length / 10); store(ctx, saved);
    ctx.platform.rank.submit(score); ctx.platform.event('game_over', { score });
    s.open({ w: 1000, h: 262, y: 206, dim: 0 });
    s.sign(String(score), -330, 238, 92, { layer: 43 }); if (best) s.text(s.say('record'), -330, 160, 26, { layer: 43, color: '#b8741c' });
    s.sign(s.say(run.end!), -20, 272, 36, { layer: 43, fit: 360 });
    s.text(fold(why(), 24, 350), -20, 212, 24, { layer: 43, fit: 350 }); s.text(s.say('score', Math.floor(run.x), run.close), -20, 132, 24, { layer: 43, fit: 370, color: '#3b5674' });
    s.button({ x: 332, y: 238, w: 280, h: 112, label: s.say('again'), id: 'again', size: 44, go: again });
    s.button({ x: 332, y: 130, w: 280, h: 74, label: s.say('back'), kind: 'quiet', id: 'back', size: 28, go: leave });
    s.scope.back = leave; s.focus('again');
  }
  function wonSheet(): void {
    const lead = Math.max(0, run.lead), n = i + 1; let pay = 0, done = false;
    const got = d.home ? [true] : [true, lead <= street.close + 0.0001, run.left >= street.spare], was = d.home ? [] : saved.stamps[i] ?? [];
    if (d.home) {
      const k = ['sunk', 'light', 'slow'].indexOf(box), had = saved.blue[i] ?? [], fresh = !had[k]; had[k] = true; saved.blue[i] = had; if (fresh) pay = bellPay(n);
      done = fresh && [...Array(12).keys()].every((q) => saved.blue[q]?.filter(Boolean).length === 3);
    } else {
      if (!was[0]) pay += bellPay(n); if (got[1] && !was[1]) pay += stampPay(n); if (got[2] && !was[2]) pay += stampPay(n); if (!pay) pay = 5;
      saved.stamps[i] = [0, 1, 2].map((k) => !!was[k] || got[k]);
      if (!saved.best[i] || lead < saved.best[i]!.lead) { log.lead = lead; saved.best[i] = log; }
    }
    saved.coins += pay; const finale = !saved.ended && !d.home && allRung(saved); if (finale) saved.ended = true;
    store(ctx, saved);
    ctx.platform.rank.submit(saved.longBest || saved.stamps.reduce((a, b) => a + (b ?? []).filter(Boolean).length, 0));
    s.open({ w: 1060, h: 610, dim: 0.55 });
    s.pic('emblem-' + i, -440, 240, 43, { w: 76 }); s.sign(STREET[i][s.lang], -384, 240, 44, { align: 'left', layer: 43, fit: 440 });
    s.pic('i-coin', 340, 240, 43, { w: 58 }); s.sign('+' + pay, 380, 240, 44, { align: 'left', layer: 43 });
    const slam = async (name: string, x: number, wait2: number): Promise<void> => { await s.wait(wait2); hear(ctx, 'stamp'); const a = s.pic(name, x, 92, 45, { w: 170 }); void s.run(0.2, (k) => { const z = 1.9 - 0.9 * k; if (a.alive) { a.scaleX = a.scaleY = z; a.alpha = Math.min(1, k * 1.6); } }, back); };
    if (d.home) (['sunk', 'light', 'slow'] as Case[]).forEach((c, k) => {
      const x = (k - 1) * 326, now = c === box; s.pic('stamp-none', x, 92, 43, { w: 156, alpha: 0.8 });
      if (now) void slam('blue-' + k, x, 0.25); else if (saved.blue[i]?.[k]) s.pic('blue-' + k, x, 92, 44, { w: 150 });
      s.sign(s.say(c), x, -26, 32, { layer: 43, fit: 300 });
      if (now) { s.text(s.say('lead', lead.toFixed(1)), x, -66, 26, { layer: 43, fit: 300 }); s.text(s.say('left', run.left), x, -100, 24, { layer: 43, fit: 300, color: '#3b5674' }); }
    });
    else [0, 1, 2].forEach((k) => {
      const x = (k - 1) * 326; s.pic('stamp-none', x, 92, 43, { w: 156, alpha: 0.8 });
      if (got[k]) void slam('stamp-' + k, x, 0.25 + k * 0.32); else if (was[k]) s.pic('stamp-' + k, x, 92, 44, { w: 156, alpha: 0.32 });
      s.sign(s.say(['rang', 'hair', 'spare'][k]), x, -26, 32, { layer: 43, fit: 300 });
      if (k) { s.text(k === 1 ? s.say('lead', lead.toFixed(1)) : s.say('left', run.left), x, -66, 26, { layer: 43, fit: 300 }); s.text(k === 1 ? s.say('leadGoal', street.close.toFixed(1)) : s.say('leftGoal', street.spare), x, -100, 24, { layer: 43, color: got[k] ? '#6d8fa1' : '#b8741c', fit: 300 }); }
    });
    const talk = TALK.won[(i + (d.home ? 1 : 0)) % TALK.won.length], t: Line = talk[1];
    s.text(fold(done ? s.say('fanDone') : i === 0 && !d.home ? s.say('whole') : t[s.lang], 26, 960), 0, -148, 26, { layer: 43, fit: 960, color: '#3b5674' });
    const next = d.home ? i - 1 : i + 1, more = d.home ? next >= 0 && !homeRung(saved, next) : next < 12;
    const go = finale ? (): void => ctx.goto('finale') : done || !more ? (): void => ctx.goto('map', { at: i, home: d.home, news: done ? 'fanDone' : '' }) : (): void => ctx.goto('play', { street: next, home: d.home });
    s.button({ x: 290, y: -232, w: 400, h: 104, label: s.say(finale ? 'onward' : more ? 'next' : 'back'), id: 'next', size: 38, go });
    s.button({ x: -30, y: -232, w: 200, h: 90, label: s.say('again'), kind: 'quiet', id: 'again', size: 30, go: again });
    s.button({ x: -290, y: -232, w: 280, h: 90, label: s.say('back'), kind: 'quiet', id: 'back', size: 28, go: leave });
    s.scope.back = leave; s.focus('next'); void out; void look;
  }
}
