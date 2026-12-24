// One morning: look at the street as long as you like, the clock runs from the first knock. Everybody must be up when the bell rings.

import type { Ctx } from '../../../engine/api/core';
import { pic, ready } from './art';
import { Front } from './front';
import { clamp, easeOut, Heap, INK, lengthOf, PAPER, RED, SOFT, Stage, wrap, Z } from './kit';
import { Pole } from './pole';
import { best, coinsOf, fit, GOOD, HITS, LEVELS, Morning, NOISES, RATE, sleeper, type Level } from './rules';
import { band, hear, loop, PLAYS } from './sounds';
import { earlyLevel, folk, load, newTip, once, round, save, tipOf } from './state';
import { FOLK, HINTS, STREETS, TIPNOTES } from './words';

/** What comes in: a street of the twenty, the next one of the early round, or one's own. */
export type Way = { kind: 'street'; i: number } | { kind: 'early' } | { kind: 'mine' };

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), way = (data as Way | undefined) ?? { kind: 'street', i: Math.min(19, g.at) }, day = round(ctx, g), i = way.kind === 'street' ? way.i : way.kind === 'early' ? 40 + day.at : 60, l: Level = way.kind === 'street' ? LEVELS[i] : way.kind === 'early' ? earlyLevel(day) : (fit(g.mine!, HITS[4], NOISES[4], 1.12) ?? { street: g.mine!, hit: HITS[4], noise: NOISES[4], bell: 60, arm: 200, gold: 1 }), power = way.kind === 'street' ? i >> 2 : 4, look = way.kind === 'street' ? i >> 2 : way.kind === 'early' ? day.at : 3;
  pic(ctx, 'sky', 0, 0, Z.back); const light = pic(ctx, 'sky-d', 0, 0, Z.back + 1); light.alpha = 0; pic(ctx, 'street', 0, -302, Z.far); const tower = pic(ctx, 'tower', 552, -66, Z.far + 1, 0.86); void tower;
  const who = folk(l.street, i * 13 + (way.kind === 'early' ? day.day : 0)), front = new Front(s, l.street, who, -14, -232, 930, 532, look), pole = new Pole(s, g, tipOf(g, power), -300, -290, 0.92), play = band(ctx), snore = loop(ctx, 'snore', 0.12), name = way.kind === 'street' ? `${i + 1}  ${s.line(STREETS[i])}` : way.kind === 'early' ? s.say('today', day.at + 1) : s.say('mine');
  let m = new Morning(l.street, l.hit, l.noise), going = false, over = false, cool = 0, want = -1, held = -1, last = -1, tellT = 0, fails = way.kind === 'street' ? g.lost[i] : 0, rang = false; const plate = new Heap(), sheet = new Heap(), start = best(m, { ...GOOD, noise: 0 }, 120, () => 0), teach = way.kind === 'street' && i === 0 && !g.best[0];
  const quit = (to: string, d?: unknown): void => { play.stop(); snore.stop(); ctx.goto(to, d); }, home = (): void => quit(way.kind === 'mine' ? 'mine' : 'map');
  const tell = (t: string, hold = 0): void => { plate.clear(); const n = lengthOf(t, 30), z = Math.min(30, (30 * 760) / Math.max(1, n)); plate.add(s.panel(-14, 324, Math.min(820, n + 64), 58, Z.hud, PAPER)); plate.add(s.text(-14, 325, t, z, INK, Z.hud + 2)); tellT = hold; };
  // The left column: back, arms, the whistle.
  s.button({ x: -576, y: 318, w: 96, h: 68, label: '<', size: 38, layer: Z.hud, tag: 'back', go: home }); s.onBack = home; s.panel(-566, 128, 128, 196, Z.hud, PAPER); pic(ctx, 'fist', -566, 182, Z.hud + 2, 0.86); const arms = s.text(-566, 122, String(l.arm), 50, INK, Z.hud + 2, { room: 120 }), blow = pic(ctx, 'whistle', -594, 64, Z.hud + 2, 0.72), few = s.text(-544, 64, String(l.gold), 29, SOFT, Z.hud + 2, { room: 60 });
  const redo = s.button({ x: -566, y: -40, w: 128, h: 72, label: s.say('redo'), size: 30, layer: Z.hud, tag: 'redo', go: () => reset() }); const redoShow = (on: boolean): void => { for (const a of redo.all) a.visible = on; };
  // The clock in the tower: one turn is the whole morning.
  const fy = -28, hand = s.box(552, fy, 100, 9, INK, Z.hud, 4), pin = s.dot(552, fy, 9, RED, Z.hud + 1); void pin; s.panel(552, -148, 118, 74, Z.hud, PAPER); const secs = s.text(552, -147, String(l.bell), 48, INK, Z.hud + 2, { room: 110 }), hot = s.text(552, -147, '', 48, RED, Z.hud + 2, { room: 110 }), clock = (n: number): void => { secs.visible = n > 5; hot.visible = n <= 5; (n > 5 ? secs : hot).setText(String(n)); }; const point = (k: number): void => { const a = 90 - 360 * k; hand.angle = a; hand.scaleX = 0.52; hand.x = 552 + Math.cos((a * Math.PI) / 180) * 22; hand.y = fy + Math.sin((a * Math.PI) / 180) * 22; };
  let turn = 0; const windows = (): void => { const mine = ++turn; front.cells.forEach((q, j) => s.spot({ x: q.x, y: q.y, w: 126 * front.z, h: 130 * front.z, layer: Z.thing, tag: 'w' + j, alive: () => !over && mine === turn, grab: true, go: () => undefined })); };
  const finger = pic(ctx, 'pointer', 0, 0, Z.hud + 6, 0.8); finger.visible = false; const mark = (on: boolean): void => { finger.visible = on; };
  function counts(): number[] { const n = [0, 0, 0, 0, 0, 0]; m.awake.forEach((a, j) => { if (a && l.street.t[j] !== 'B') n[PLAYS[who[j]]]++; }); return n; }
  function numbers(): void { arms.setText(String(l.arm - m.taps)); blow.setImage(ready(ctx, m.taps > l.gold ? 'whistle-x' : 'whistle')); few.alpha = m.taps > l.gold ? 0.4 : 1; }
  function greet(): void { tell(`${name}`); const h = way.kind === 'street' ? s.line(HINTS[i]) : ''; if (teach) tell(s.say('tap')); else if (fails >= 2 && !g.best[Math.min(19, i)]) { tell(s.say('start1')); mark(true); return; } else if (h) void s.wait(1.6).then(() => { if (!going && !over && finger.alive) tell(h); }); mark(teach); }
  function reset(): void { if (going || over) ctx.platform.event('game_over', { level: i + 1, passed: false, reason: 'again' }); m = new Morning(l.street, l.hit, l.noise); going = over = rang = false; want = held = last = -1; cool = 0; s.fx.clear(); sheet.clear(); play.set([0, 0, 0, 0, 0, 0]); snore.loud(0.12); front.show(m, 0, 0); numbers(); clock(l.bell); redoShow(false); windows(); greet(); s.lead('w' + start); }
  function talk(j: number): void { const f = FOLK[who[j]]; if (!f) return; tell(`${s.line(f.name)}: ${s.line(f.say[(i + j + m.taps) % f.say.length])}`.replace(': ', s.lang === 'en' ? ': ' : '：'), 1.9); }
  function knock(j: number): void {
    const t = l.street.t[j]; if (m.awake[j]) return; const q = front.cells[j]; pole.aim(q.x + 45 * front.z, q.y - 12 * front.z);
    if (!sleeper(t)) { if (last !== j) { hear(ctx, 'nope', { volume: 0.5 }); tell(s.say(t === 'B' ? 'baby' : 'empty'), 1.5); } last = j; return; }
    if (m.taps >= l.arm) { if (last !== -2) { hear(ctx, 'nope', { volume: 0.5 }); tell(s.say('arms'), 2); } last = -2; return; }
    if (!going) { going = true; front.hush(); mark(false); redoShow(true); ctx.platform.event('level_start', { level: i + 1, kind: way.kind }); if (!teach) plate.clear(); }
    last = j; m.knock(j); pole.knock(); hear(ctx, g.ownTip ? 'knock4' : 'knock' + power, { volume: 0.55, rate: 0.94 + 0.3 * Math.min(1, m.v[j] / l.street.k[j]) }); const a = pic(ctx, l.street.t[j] === 'L' ? 'wave-l' : 'wave', q.x + 45 * front.z, q.y + 6 * front.z, Z.water + 3, 0.36); a.angle = 90; void s.run(0.22, (k) => { a.scaleX = a.scaleY = 0.5 + k; a.alpha = 0.8 * (1 - k); }).then(() => a.kill()); numbers();
    if (m.taps === l.arm) { tell(s.say('arms'), 2.5); }
  }
  function woke(j: number): void {
    if (l.street.t[j] === 'B') { hear(ctx, 'cry', { volume: 0.7 }); return; } const loud = l.street.t[j] === 'L', q = front.cells[j]; hear(ctx, loud ? 'wake-l' : 'wake', { volume: loud ? 0.6 : 0.5, rate: 0.9 + 0.35 * (1 - m.left / 32) }); q.who.scaleX = 0.8; void s.run(0.28, (k) => { if (q.who.alive) q.who.scaleX = 0.85 + 0.23 * easeOut(k) + 0.1 * Math.sin(k * Math.PI); });
    if (teach && once(ctx, g, 'up')) tell(s.say('up'), 3); else if (teach && m.left > 2 && once(ctx, g, 'hold')) tell(s.say('hold'), 2.6); else if (tellT <= 0 || loud) talk(j); play.set(counts()); snore.loud(0.12 * (m.left / m.v.length));
  }
  function finish(win: boolean): void {
    over = true; held = want = -1; redoShow(false); const left = m.left; ctx.platform.event('level_end', { level: i + 1, kind: way.kind, passed: win, knocks: m.taps, seconds: Math.round(m.time), cried: m.cried }); if (!win) ctx.platform.event('game_over', { level: i + 1, passed: false, reason: m.cried ? 'baby' : 'bell' }); snore.loud(0);
    if (win) { hear(ctx, 'win', { volume: 0.6 }); play.set([0, 0, 0, 0, 0, 0]); tell(s.say('win'), 99); front.show(m, 1, 0); void s.run(0.9, (k) => { light.alpha = Math.max(light.alpha, k); }); } else { play.set([0, 0, 0, 0, 0, 0]); if (!m.cried) hear(ctx, 'bell', { volume: 0.6 }); tell(m.cried ? s.say('cried') : left === 1 ? s.say('one') : s.say('some', left), 99); }
    if (win) result(); else fail();
  }
  function result(): void {
    const few2 = m.taps <= l.gold, all = coinsOf(l, m.own), firstTime = way.kind === 'street' && !g.best[i], got = way.kind === 'mine' ? 0 : firstTime || way.kind === 'early' ? all : Math.floor(all / 3); g.coins += got; let last5 = false, tipCoins = -1;
    if (way.kind === 'street') { g.best[i] = g.best[i] ? Math.min(g.best[i], m.taps) : m.taps; g.lost[i] = 0; if (g.at === i) g.at = Math.min(20, i + 1); if (firstTime) tipCoins = newTip(ctx, g); } else if (way.kind === 'early') { day.at++; day.taps += m.taps; if (day.at >= 5) { last5 = true; g.rounds++; } } save(ctx);
    // A coin from every window, two from those who woke by themselves.
    if (got) front.cells.forEach((q, j) => { if (!sleeper(l.street.t[j])) return; for (let n = 0; n < (m.hit[j] ? 1 : 2); n++) { const c = pic(ctx, 'coin', q.x + n * 16, q.y, Z.effect, 0.8), dx = ((j * 37) % 50) - 25; c.alpha = 0; void s.run(0.75, (k) => { c.alpha = 1; c.x = q.x + n * 16 + dx * k; c.y = q.y + 70 * Math.sin(k * Math.PI) - (q.y + 330) * k * k; }, 0.25 + ((j * 7) % 11) * 0.05 + n * 0.1).then(() => c.kill()); } });
    void s.wait(0.5).then(() => hear(ctx, 'coin', { volume: 0.5 })); void s.wait(1.15).then(() => {
      const y = -262, end = way.kind === 'street' && i === 19 && !g.ended; sheet.add(s.panel(0, y, 1180, 172, Z.menu, PAPER)); sheet.add(pic(ctx, few2 ? 'whistle' : 'whistle-x', -506, y + 6, Z.menu + 2, 1.55)); if (few2) hear(ctx, 'whistle', { volume: 0.35 });
      const a = few2 ? s.say('few') : s.say('whistleAt', l.gold); sheet.add(s.text(-440, y + 46, s.say('used', m.taps), 32, INK, Z.menu + 2, { align: 'left' })); sheet.add(s.text(-440, y + 4, a, Math.min(28, 400 / lengthOf(a, 1)), few2 ? RED : SOFT, Z.menu + 2, { align: 'left' })); sheet.add(s.text(-440, y - 38, s.say('own', m.own), 26, SOFT, Z.menu + 2, { align: 'left' }));
      if (got) { sheet.add(pic(ctx, 'coin', -14, y, Z.menu + 2, 1.2)); sheet.add(s.text(12, y, '+' + got, 38, INK, Z.menu + 2, { align: 'left' })); }
      const nextOne = async (): Promise<void> => { if (tipCoins >= 0) { const q = Math.min(4, g.at >> 2); hear(ctx, 'tip', { volume: 0.5 }); const big = pic(ctx, 'tip' + q, 0, 262, Z.top - 5, 3); await s.ask(s.say('newTip'), s.line(TIPNOTES[q]) + '\n' + s.say(tipCoins < [0, 45, 55, 65, 80][q] ? 'paid' : 'paidAll', tipCoins), [s.say('go')]); big.kill(); } if (end) quit('end'); else if (way.kind === 'mine') quit('mine'); else if (way.kind === 'early') quit(last5 ? 'map' : 'play', last5 ? { early: true } : { kind: 'early' }); else if (i === 19) quit('map'); else quit('play', { kind: 'street', i: i + 1 }); };
      sheet.add(s.button({ x: 430, y: y, w: 290, h: 96, label: s.say(way.kind === 'street' && i < 19 ? 'next' : 'go'), size: 36, main: true, layer: Z.menu + 2, tag: 'next', go: () => { void nextOne(); } })); if (way.kind !== 'early') sheet.add(s.button({ x: 208, y: y, w: 130, h: 80, label: s.say('redo'), size: 30, layer: Z.menu + 2, tag: 'more', go: reset })); s.lead('next');
    });
  }
  function fail(): void {
    if (way.kind === 'street') { g.lost[i]++; fails = g.lost[i]; } else if (way.kind === 'early') day.taps += m.taps; save(ctx); const run = m.cried ? null : pic(ctx, 'late', -760, -104, Z.menu + 6, 1.15); if (run) { hear(ctx, 'run', { volume: 0.5 }); void s.run(2.1, (k) => { run.x = -760 + 1540 * k; run.y = -108 + Math.abs(Math.sin(k * 22)) * 26; run.angle = Math.sin(k * 22) * 3; }).then(() => run.kill()); }
    void s.wait(0.55).then(() => { if (!over) return; const y = -262, t = m.cried ? s.say('cried') : m.left === 1 ? s.say('one') : s.say('some', m.left); plate.clear(); sheet.add(s.panel(0, y, 1000, 150, Z.menu, PAPER)); sheet.add(s.text(-220, y, wrap(t, 38, 460), 38, m.cried ? RED : INK, Z.menu + 2)); sheet.add(s.button({ x: 262, y: y, w: 420, h: 94, label: s.say('again'), size: 36, main: true, layer: Z.menu + 2, tag: 'next', go: reset })); s.lead('next'); });
  }
  s.each((dt) => {
    const p = ctx.input.pointer, now = ctx.time.now; if (ctx.input.pressed('again') && s.deep === 0 && (going || over) && !(over && !m.left && !m.cried)) { reset(); return; } pole.update(dt); if (tellT > 0) { tellT -= dt; if (tellT <= 0) plate.clear(); }
    if (finger.visible) { const q = front.cells[start]; finger.x = q.x + 4 * front.z; finger.y = q.y - (94 + 8 * Math.sin(now * 3.4)) * front.z; }
    if (!over) {
      if (p.pressed) { const j = front.hit(p.x, p.y); held = j; if (j >= 0) want = j; } else if (p.down) { const j = front.hit(p.x, p.y); if (j >= 0 && held !== j) { held = j; } } else held = -1;
      const at = s.at?.tag[0] === 'w' ? Number(s.at.tag.slice(1)) : -1; if (at >= 0 && ctx.input.pressed('hold')) want = at; const keep = p.down ? held : at >= 0 && ctx.input.down('hold') ? at : -1; if (!p.down && !ctx.input.down('hold') && last === -2) last = -1; cool = Math.max(0, cool - dt);
      if (cool <= 0) { const j = want >= 0 ? want : keep; want = -1; if (j >= 0 && !m.awake[j]) { const same = last === j; knock(j); cool = sleeper(l.street.t[j]) ? 1 / RATE : same ? 0 : 0.2; } }
      if (at >= 0 && !going) pole.aim(front.cells[at].x + 45 * front.z, front.cells[at].y - 12 * front.z);
    }
    if (going && !over) {
      let rest = Math.min(dt, 0.1); while (rest > 0 && !over) { const d = Math.min(0.05, rest); rest -= d; for (const j of m.step(d)) woke(j); if (m.cried) { front.show(m, dt, now); finish(false); } else if (!m.left) finish(true); else if (m.time >= l.bell) { front.show(m, dt, now); finish(false); } }
      const left = Math.max(0, Math.ceil(l.bell - m.time)); clock(left); if (left === 5 && !rang && !over) { rang = true; hear(ctx, 'chime', { volume: 0.4 }); } if (m.awake.length && l.street.t.some((t, j) => t === 'B' && !m.awake[j] && m.v[j] > 5) && (tellT <= 0 || last !== -3)) { if (last !== -3 && once(ctx, g, 'warn' + i)) { hear(ctx, 'chime', { volume: 0.5 }); tell(s.say('baby'), 1.6); } }
    } else if (!going && !over) front.snore(now);
    const k = clamp(m.time / l.bell, 0, 1); point(k); if (!over) light.alpha += (k * 0.8 - light.alpha) * Math.min(1, dt * 4); front.show(m, dt, now, over);
  });
  ctx.platform.mayLeave(true); reset();
}
