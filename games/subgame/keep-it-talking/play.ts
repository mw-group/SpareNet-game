// One night: card, watch, dawn. The rules run in rules.ts, stage.ts shows them; here they get hands, voices and words.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic } from './art';
import { left, PLANS, right } from './house';
import { AMBER, clamp, easeOut, Heap, INK, lengthOf, LIT, NAVY, PAPER, SOFT, Stage, wrap, Z } from './kit';
import { coinsOf, HOUSES, HUSH, NIGHTS, skies, STEPS, THINGS, TURNS, usable, Watch, type Happening } from './rules';
import { choir, hear } from './sounds';
import { House, Tube } from './stage';
import { load, once, save, weekNight } from './state';
import { ABOUT, BACK, DAWN, HE, HINTS, KIDS, NAMES, WHO } from './words';

/** Which night: 0 to 23, or this week's house. */
export type Way = { i: number } | { week: true };
export interface Lost { by: 'empty' | 'furry'; way: Way; quiet: [number, number] }
const DX = 598, D0 = -246, DH = 472;

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), way = (data as Way | undefined) ?? { i: Math.min(23, g.at) }, week = 'week' in way, i = week ? 24 : way.i, n = week ? weekNight(ctx, g) : NIGHTS[i], list = usable(n), w = new Watch(n, g.people, g.kit), house = new House(s, n, list, g.wears, g.people), tube = new Tube(s, w), voices = choir(ctx), plate = new Heap(), h = n.house;
  let going = false, over = false, hold = false, chosen = 0, tellT = 0, chat = 14, talked = 0, first = !week && i === 0 && g.best[0] < 0, warnL = 0, warnH = 0;
  const dev = (): string => ctx.input.device, howTo = (): string => s.say(dev() === 'touch' ? 'work' : dev() === 'pad' ? 'workP' : 'workK'), quit = (to: string, d?: unknown): void => { voices.stop(); ctx.goto(to, d); };
  const tell = (t: string, keep = 3.2, hot = false): void => { plate.clear(); const size = 29, wide = Math.min(800, lengthOf(t, size) + 56), text = wrap(t, size, 744), rows = text.split('\n').length, x = left(h) + 30 + wide / 2, y = -340 + rows * 19 + 12; plate.add(s.panel(x, y, wide, rows * 38 + 22, Z.hud + 8, hot ? LIT : PAPER)); plate.add(s.text(x, y + 1, text, size, INK, Z.hud + 10)); tellT = keep; };
  const say = (who: number, line: string): void => { if (tellT <= 0.4) tell(`${s.line(WHO[who])}${s.lang === 'en' ? ': ' : '：'}${line}`, 3.6); };
  // Dial of the night on the right: the moon climbs to the sun, the weather stands where it will come.
  s.box(DX, -10, 12, 480, INK, Z.hud, 6); s.box(DX, -10, 5, DH, AMBER, Z.hud + 1, 2); pic(ctx, 'sun', DX, 262, Z.hud + 2, 0.9);
  for (const q of skies(n)) { const y = D0 + (DH * q.at) / n.secs; s.dot(DX, y, 27, INK, Z.hud + 1); s.dot(DX, y, 23, q.kind === 'snow' ? '#7e9fe0' : NAVY, Z.hud + 2); pic(ctx, q.kind, DX, y, Z.hud + 3, 0.72); }
  const moon = pic(ctx, 'moon', DX, D0, Z.hud + 5, 0.95); moon.state.watch = w; const paws: Actor[] = []; for (let k = 0; k < TURNS; k++) paws.push(pic(ctx, 'paw', left(h) + (h === 1 ? 170 : 170) + k * 42, PLANS[h].attic + 28, Z.far + 5, 0.68));
  const leave = (): void => { if (over || hold) return; if (!going) { quit('street'); return; } hold = true; s.busy = false; void s.ask(s.say('leave'), s.say('leaveT'), [s.say('stayB'), s.say('go')], 0).then((k) => { hold = false; s.busy = true; if (k === 1) { ctx.platform.event('game_over', { level: i + 1, passed: false, reason: 'left' }); quit('street'); } }); };
  s.button({ x: -580, y: 322, w: 92, h: 64, label: '<', size: 36, layer: Z.hud, tag: 'back', go: leave }); s.onBack = leave;
  const finger = pic(ctx, 'pointer', 0, 0, Z.hud + 12, 0.85); finger.visible = false;

  function tap(t: number): void {
    if (!going || over || hold) return; const p = w.people[chosen], q = THINGS[t], mine = p.busy === t, no = (k: string): void => { tell(s.say(k), 1.8); hear(ctx, 'nope', { volume: 0.5 }); };
    if (!mine && w.people.some((o) => o.busy === t)) { no('taken'); return; } if (mine && q.hold) { p.order.errand = null; return; } if (q.plug && w.dark > 0) { no('noPower'); return; }
    p.order.errand = { thing: t, off: w.on(t) }; hear(ctx, 'tap', { volume: 0.4 });
  }
  for (const t of list) { const q = house.things[t]; s.spot({ x: q.x, y: q.y + 40 * house.z, w: 78, h: 104 * house.z, layer: Z.thing, tag: 't-' + THINGS[t].id, alive: () => !over && q.a.alive, grab: true, go: () => tap(t) }); }
  if (g.people > 1) w.people.forEach((_, k) => { const a = house.kids[k].a, sp = s.spot({ x: 0, y: 0, w: 60, h: 100 * house.z, layer: Z.thing + 5, tag: 'kid' + k, alive: () => !over && a.alive, go: () => { chosen = k; hear(ctx, 'move', { volume: 0.5 }); } }); s.each(() => { sp.x = chosen === k ? -5000 : a.x; sp.y = a.y; }); });
  s.onGround = (x, y) => { if (!going || over || hold) return; const b = PLANS[h]; let f = -1; b.base.forEach((q, k) => { if (y > q - 14 && y < q + b.tall) f = k; }); if (f >= 0 && x > left(h) && x < right(h)) w.people[chosen].order.errand = { floor: f, x: clamp((x - b.x0) / b.m, 0, HOUSES[h].wide) }; };

  // The card before the night.
  const card = new Heap(), fresh = list.filter((t) => !week && THINGS[t].from === n.no && n.no > 1), name = week ? s.say('week') : s.say('night', i + 1); s.deep++;
  {
    const tall = fresh.length ? 500 : 390, y0 = 10 + tall / 2, sk = n.sky.length ? n.sky : (['clear'] as const); card.add(s.box(0, 0, 2400, 1600, '#0e173499', Z.shade)); card.add(s.panel(0, 10, 660, tall, Z.menu)); card.add(s.text(0, y0 - 50, name, 46, INK, Z.menu + 1, { font: 'title' })); card.add(s.text(0, y0 - 102, s.say('secs', n.secs), 30, SOFT, Z.menu + 1));
    sk.forEach((k, j) => { const x = (j - (sk.length - 1) / 2) * 196, q = s.say(k), z = Math.min(28, 128 / lengthOf(q, 1)), wide = 56 + lengthOf(q, z); card.add(pic(ctx, k, x - wide / 2 + 24, y0 - 160, Z.menu + 1, 0.95)); card.add(s.text(x - wide / 2 + 56 + lengthOf(q, z) / 2, y0 - 160, q, z, INK, Z.menu + 1)); });
    if (fresh.length) { const id = THINGS[fresh[0]].id, a = s.line(ABOUT[id]); card.add(s.panel(0, y0 - 256, 600, 116, Z.menu + 1, LIT)); card.add(pic(ctx, 't-' + id, -234, y0 - 252, Z.menu + 3, 0.98)); card.add(s.text(-164, y0 - 230, `${s.say('newOne')}  ·  ${s.line(NAMES[id])}`, Math.min(29, 430 / lengthOf(`${s.say('newOne')}  ·  ${s.line(NAMES[id])}`, 1)), INK, Z.menu + 3, { align: 'left' })); card.add(s.text(-164, y0 - 278, a, Math.min(27, 430 / lengthOf(a, 1)), INK, Z.menu + 3, { align: 'left' })); }
    const hint = week ? s.say(g.weekBest >= 0 ? 'weekN' : 'weekNew', g.weekBest) : i === 0 ? howTo() : g.people > 1 && dev() === 'touch' && !g.told.includes('touch') ? s.say('touch') : HINTS[i + 1] ? s.line(HINTS[i + 1]) : s.line(HE[i % HE.length]); card.add(s.text(0, y0 - (fresh.length ? 350 : 232), wrap(hint, 28, 590), 28, SOFT, Z.menu + 1));
    card.add(s.button({ x: 0, y: 10 - tall / 2 + 62, w: 400, h: 82, label: s.say('begin'), size: 38, main: true, layer: Z.menu + 2, tag: 'start', go: begin })); s.lead('start');
  }
  function begin(): void { card.clear(); s.deep--; s.busy = true; going = true; if (g.people > 1) once(ctx, g, 'touch'); ctx.platform.mayLeave(false); ctx.platform.event('level_start', { level: i + 1, people: g.people }); }

  const VOICE: Partial<Record<Happening['kind'], [string, number, string?, number?, boolean?]>> = { dark: ['dark', 0.7, 'darkN', 3, true], light: ['light', 0.6, 'lightN', 3], flash: ['move', 0.3, 'flashN', 2.4, true], thunder: ['thunder', 0.9], snow: ['snowfall', 0.5, 'snowN', 3.2], thaw: ['move', 0.3, 'thawN', 2.6], begun: ['begin', 0.4], off: ['stop', 0.6] };
  function heard(q: Happening): void {
    const v = VOICE[q.kind]; if (v) { hear(ctx, v[0], { volume: v[1] }); if (v[2]) tell(s.say(v[2]), v[3], v[4]); }
    if (q.kind === 'on') { hear(ctx, 'start', { volume: 0.4 }); if (first && q.thing === 0) { first = false; finger.visible = false; tell(s.say('keep'), 5); } else if (THINGS[q.thing].delay && once(ctx, g, 'early')) tell(s.say('early'), 4.5); else if (w.habit[q.thing] < 0.7 && once(ctx, g, 'tired')) tell(s.say('tired'), 4.5); }
    else if (q.kind === 'step') { hear(ctx, 'shoe', { volume: 0.35 + 0.045 * w.steps }); if (w.steps % 4 === 2) { hear(ctx, 'wipe', { volume: 0.6 }); say(0, s.line(HE[(w.steps >> 2) % HE.length])); } if (w.steps === 9) tell(s.say('low'), 2.4, true); }
    else if (q.kind === 'back') { hear(ctx, 'shoe', { volume: 0.3, rate: 0.9 }); if (w.steps % 3 === 0) say(0, s.line(BACK[w.steps % BACK.length])); }
    else if (q.kind === 'turn') { hear(ctx, 'turn', { volume: 0.8 }); house.roll(); paws[TURNS - w.turns].alpha = 0.25; tell(s.say(once(ctx, g, 'offN') ? 'offN' : 'high'), 3.4, true); }
    else if (q.kind === 'morning') dawn(); else if (q.kind === 'lost') lost();
  }
  function lost(): void { over = true; voices.stop(); plate.clear(); if (!week) g.lost[i]++; g.coins += 6; save(ctx); const by = w.over as 'empty' | 'furry'; ctx.platform.event('level_fail', { level: i + 1, passed: false, by: by, seconds: Math.round(w.t) }); hear(ctx, by === 'empty' ? 'empty' : 'awake', { volume: 0.7 }); void s.wait(1.4).then(() => quit('lost', { by: by, way: way, quiet: w.quiet() } satisfies Lost)); }

  s.each((dt) => {
    const now = ctx.time.now, near: number[] = []; if (tellT > 0 && (tellT -= dt) <= 0) plate.clear();
    if (going && !over && !hold) {
      w.people.forEach((p, k) => {
        const st = ctx.input.stick('walk' + k), o = p.order, down = ctx.input.down('use' + k), x = Math.abs(st.x) > 0.4 ? Math.sign(st.x) : 0; o.dx = x; o.press = down; o.off = ctx.input.pressed('off' + k);
        if (x || o.off || (down && o.errand && !('thing' in o.errand))) o.errand = null; else if (Math.abs(st.y) > 0.6 && !o.errand && p.to < 0) { const f = p.f + Math.sign(st.y); if (f >= 0 && f < HOUSES[h].floors) o.errand = { floor: f, x: HOUSES[h].stair }; }
        const e = o.errand; if (e && 'thing' in e) near.push(e.thing); else if (dev() !== 'touch') { const q = w.near(p); if (q >= 0) near.push(q); }
      });
      for (const q of w.step(Math.min(dt, 0.05))) heard(q);
      if (first) { const q = house.things[0], late = w.t > HUSH; finger.visible = late && w.people[0].busy < 0 && !w.people[0].order.errand; finger.x = q.x + 40; finger.y = q.y - 26 + Math.sin(now * 4) * 5; if (late && w.t < HUSH + 0.1) tell(howTo(), 20, true); }
      for (const t of list) if (w.wait[t] > 0 && THINGS[t].delay - w.wait[t] < 0.06 && w.loud < w.low) s.float(house.things[t].x, house.things[t].y + 104 * house.z, s.say('notYet'), 28, INK, 1.2);
      warnL = w.loud < w.low ? warnL + dt : 0; warnH = w.loud > w.high ? warnH + dt : 0; if (warnL > 3.2 && !first && tellT <= 0) tell(s.say('low'), 1.6, true); if (warnH > 0.7 && tellT <= 0) tell(s.say('high'), 1.6, true);
      chat -= dt; if (chat < 0 && tellT <= 0 && !first) { chat = 22; const q = KIDS[(i + talked++) % KIDS.length]; if (q[0] <= g.people || q[0] === 1) say(q[0], s.line(q[1])); }
      if (!over) voices.set(THINGS.map((_, t) => (w.left[t] > 0 ? w.voice(t) : 0)), w.snow > 0, w.list.find((t) => THINGS[t].end && w.left[t] > 0 && w.left[t] <= 7) ?? -1);
    }
    house.show(w, dt, now, near, dev() === 'pad' ? -1 : chosen); tube.show(w.loud, w.tension[0], w.tension[1], dt); moon.y = D0 + (DH * Math.min(w.t, n.secs)) / n.secs;
  });

  function dawn(): void {
    over = true; voices.stop(); plate.clear(); house.greet(); hear(ctx, 'morning', { volume: 0.7 }); const old = week ? g.weekBest : g.best[i], better = old < 0 || w.most < old, coins = coinsOf(w.steps, w.turns), newly = !week && g.at === i, tale = newly && (i === 7 || i === 15 || i === 23); g.coins += coins;
    if (week) { if (better) g.weekBest = w.most; g.weeks++; } else { if (better) g.best[i] = w.most; g.at = Math.max(g.at, i + 1); } save(ctx); ctx.platform.event('level_complete', { level: i + 1, passed: true, steps: w.steps, most: w.most, turns: w.turns, people: g.people }); ctx.platform.mayLeave(true);
    void s.wait(1.8).then(() => {
      const c = new Heap(), l = i === 0 ? s.say('morning') : s.line(DAWN[i % DAWN.length]), tw = w.turns === 0 ? s.say('turn0') : w.turns === 1 ? s.say('turn1') : s.say('turns', w.turns), up = s.say('stepsMost', w.most); s.busy = false; s.deep++; c.add(s.panel(0, 6, 700, 470, Z.menu)); c.add(s.text(0, 194, name, 44, INK, Z.menu + 1, { font: 'title' })); c.add(s.text(0, 138, l, Math.min(29, 620 / lengthOf(l, 1)), SOFT, Z.menu + 1));
      // Twelve steps with him where he stopped, three paws for its sleep.
      for (let k = 0; k < STEPS; k++) c.add(s.box(-290 + k * 28, -4 + (12 + k * 5) / 2, 25, 12 + k * 5, k < w.steps ? AMBER : '#c9b79c', Z.menu + 1, 3)); c.add(pic(ctx, 'gent-hello', w.steps ? -290 + (w.steps - 1) * 28 : -318, (w.steps ? 8 + (w.steps - 1) * 5 : -4) + 30, Z.menu + 2, 0.42)); c.add(s.text(-138, -34, up, Math.min(27, 330 / lengthOf(up, 1)), INK, Z.menu + 1));
      for (let k = 0; k < TURNS; k++) c.add(pic(ctx, 'paw', 130 + k * 62, 40, Z.menu + 1, 1.05)).alpha = k < TURNS - w.turns ? 1 : 0.22; c.add(s.text(190, -34, tw, Math.min(27, 270 / lengthOf(tw, 1)), INK, Z.menu + 1));
      c.add(pic(ctx, 'coin', -52, -90, Z.menu + 1, 1.05)); const num = c.add(s.text(24, -89, '+0', 42, INK, Z.menu + 1, { room: 110 })); void s.run(0.7, (k) => { if (num.alive) num.setText('+' + Math.round(coins * easeOut(k))); }, 0.2).then(() => hear(ctx, 'coin', { volume: 0.6 })); if (better && old >= 0) c.add(s.text(220, -89, s.say('best'), Math.min(26, 200 / lengthOf(s.say('best'), 1)), '#3f7a42', Z.menu + 1));
      const last = week || i >= 23, go = (): void => { if (tale) quit('tale', i + 1); else if (last) quit('street'); else quit('play', { i: i + 1 }); };
      c.add(s.button({ x: 172, y: -174, w: 300, h: 82, label: tale ? s.say('on') : s.say(last ? 'street' : 'next'), size: 34, main: true, layer: Z.menu + 2, tag: 'next', go: go })); if (!tale) c.add(s.button({ x: -172, y: -174, w: 300, h: 82, label: s.say('cupboard'), size: 32, layer: Z.menu + 2, tag: 'cupboard', go: () => quit('shop', last ? undefined : { i: i + 1 }) })); s.onBack = tale ? go : () => quit('street'); s.lead('next');
    });
  }
}
