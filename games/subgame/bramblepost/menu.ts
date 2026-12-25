// Bramblepost, the title and every sheet of paper: rest, how to play, map, smith, broken seals, end of the first land.

import type { Actor, Ctx, SceneDef } from '../../../engine/api/core';
import type { ParticleDef } from '../../../engine/api/fx';
import { L, Panel, Screen } from './kit';
import { CREAM, DUST, GOLD, INK, needs, RED } from './look';
import { LANDS } from './regions';
import { SPOTS } from './things';
import { PRICE, type Deeds, type World } from './world';

const petals: ParticleDef = { look: 'paper', life: [7, 11], area: 700, speed: [18, 46], angle: 20, spread: 40, gravity: -3, size: [9, 13], color: ['#fff6e0', '#ffffff', '#ffd9a0'], pickColor: true, alpha: [0, 0.8, 0.7, 0], spin: [-60, 60] };

export function titleScene(): SceneDef {
  let s: Screen, bg: Actor, leaving = false, wind = 0;
  return {
    enter(ctx: Ctx) {
      s = new Screen(ctx); leaving = false; bg = s.pic('title', 0, 0, 0, 1.04);
      ctx.audio.music('title', { fade: 1.2 });
      const old = ctx.save.get<Deeds | null>('deeds', null), x = 372, words = s.sign(x, 236, s.say('title'), s.fit(s.say('title'), 92, 470), CREAM, 10), sub = s.text(x, 162, s.say('subtitle'), 29, GOLD, 10);
      for (const a of [words, sub]) { a.alpha = 0; void s.run(0.9, (k) => { a.alpha = k; }); }
      const go = (fresh: boolean): void => {
        if (leaving) return; leaving = true; s.browse = false;
        for (const b of ctx.world.find('button')) b.visible = false;
        const wait = s.text(x, -60, s.say('opening'), 28, CREAM, 10);
        void ctx.load(needs(fresh ? 1 : (old?.land ?? 1))).then(() => { if (wait.alive) ctx.goto('play', { fresh }); });
      };
      let y = 46; const put = (label: string, kind: 'red' | 'blue' | 'paper', tag: string, fn: () => void): void => { s.button(x, y, 330, 84, s.say(label), kind, tag, 10, fn); y -= 100; };
      if (old) { put('goOn', 'red', 'go', () => go(false)); put('fresh', 'blue', 'fresh', () => sure(s, () => go(true))); } else put('start', 'red', 'go', () => go(true));
      put('help', 'paper', 'help', () => help(s));
      void ctx.load(needs(old?.land ?? 1));
    },
    update(ctx, dt) {
      // The picture moves a little, as if one breathed.
      const t = ctx.time.now; bg.x = Math.sin(t * 0.12) * 14; bg.y = Math.sin(t * 0.09 + 1) * 7;
      wind += dt; if (wind > 0.5) { wind = 0; s.fx.burst(petals, -200, -60); }
    },
  };
}
function sure(s: Screen, yes: () => void): void {
  const p = new Panel(s, 640, 340, s.say('fresh'), () => p.close());
  p.text(0, 24, s.say('freshSure'), 28, INK, 520); p.button(-140, -84, 240, 80, s.say('back'), 'paper', 'back', () => p.close()); p.button(140, -84, 240, 80, s.say('start'), 'red', 'yes', () => { p.close(); yes(); });
}

export function help(s: Screen, done: () => void = () => undefined): void {
  const close = (): void => { p.close(); done(); }, p = new Panel(s, 1120, 660, s.say('help'), close);
  const list = [['hMove', 'move'], ['hLook', 'look'], ['hJump', 'jump'], ['hDodge', 'dodge'], ['hLight', 'light'], ['hHeavy', 'heavy'], ['hHorn', 'horn'], ['hUse', 'use'], ['hMap', 'map']];
  list.forEach(([w, k], i) => { const x = -470 + (i % 3) * 325, y = 172 - Math.floor(i / 3) * 74; p.left(x, y + 14, s.say(w), 25, RED, 310); p.left(x, y - 17, s.key(k), 23, DUST, 310); });
  ['help1', 'help2', 'help3', 'help4'].forEach((k, i) => { p.pic(['m-hero', 'm-goal', 'm-box', 'do-dodge'][i], -452, -66 - i * 44, i === 3 ? 0.38 : 0.56); p.left(-420, -66 - i * 44, s.say(k), s.fit(s.say(k), 24, 880), INK, 900); });
  p.button(0, -272, 260, 76, s.say('ok'), 'red', 'ok', close);
}

export function rest(s: Screen, to: { resume(): void; map(): void; title(): void }): Panel {
  const p = new Panel(s, 560, 600, s.say('break'), () => { p.close(); to.resume(); }), at = (i: number): number => 120 - i * 98;
  p.button(0, at(0), 360, 84, s.say('resume'), 'red', 'resume', () => { p.close(); to.resume(); });
  p.button(0, at(1), 360, 84, s.say('map'), 'blue', 'map', () => { p.close(); to.map(); });
  p.button(0, at(2), 360, 84, s.say('help'), 'paper', 'help', () => help(s));
  p.button(0, at(3), 360, 84, s.say('toTitle'), 'paper', 'title', () => { p.close(); to.title(); });
  p.text(0, -248, s.say('saved'), 22, DUST, 460);
  return p;
}

const SIDE = 580;
/** The land on paper: 400 metres are SIDE wide. */
export function chart(s: Screen, w: World, close: () => void, travel: (id: string) => void): Panel {
  const p = new Panel(s, 1200, 690, '', () => { p.close(); close(); }), mx = -268, k = SIDE / 400, h = w.hero, d = w.deeds, safe = !w.foes.some((f) => f.awake && Math.hypot(f.x - h.x, f.z - h.z) < 20);
  p.pic(d.land === 1 ? 'map' : 'map' + d.land, mx, 0, SIDE / 600);
  const at = (q: { x: number; z: number }): [number, number] => [mx + q.x * k, q.z * k], goal = w.goal, x = 330;
  for (const q of SPOTS) {
    if (w.hidden(q)) continue;
    const [px, py] = at(q);
    if (q.kind === 'letterbox' && d.seen.includes(q.id)) { const a = p.pic('m-box', px, py, 0.62, 2); if (safe) s.spot(a, 40, 40, () => { p.close(); close(); travel(q.id); }); const t = s.say(q.id); p.text(px, py - 29, t, 19, INK).alpha = 0.95; }
    if (q.kind === 'heart' && d.seen.includes(q.id)) p.pic(w.did(q.id) ? 'm-goal' : 'do-heavy', px, py, w.did(q.id) ? 0.3 : 0.3, 2);
    if (q.kind === 'person' && d.bag.includes(q.id)) p.pic('letter', px + 16, py + 10, 0.32, 3);
  }
  if (goal.spot) { const [px, py] = at(SPOTS.find((q) => q.id === goal.spot)!); p.pic('m-goal', px, py, 0.62, 4); }
  const [hx, hy] = at(h), me = p.pic('m-hero', hx, hy, 0.62, 5); me.angle = -h.yaw;
  p.sign(x, 268, s.say('map'), 44, INK);
  p.text(x, 204, s.say(goal.key), 25, RED, 400);
  const mine = w.rules.letters, ribbons = Object.keys(LANDS).filter((id) => id === '1' || w.did('land-' + id)).reduce((n, id) => n + (s.ctx.content.info('lands', +id - 1) as { ribbons: number }).ribbons, 0), letters = mine.filter((q) => w.did('letter-' + q)).length, all = SPOTS.filter((q) => q.kind === 'heart'), hearts = all.filter((q) => w.did(q.id)).length, minutes = Math.floor(d.time / 60);
  const rows: [string, string, string][] = [['letter', s.say('letters'), `${letters} / ${mine.length}`], ['bird', s.say('strays'), `${w.caught} / ${w.strayed}`], ['do-heavy', s.say('hearts'), `${hearts} / ${all.length}`], ['do-jump', s.say('ribbons'), `${d.ribbons} / ${ribbons}`], ['stamp', s.say('time'), `${Math.floor(minutes / 60)}:${String(minutes % 60).padStart(2, '0')}`]];
  rows[4][0] = 'm-box';
  rows.forEach(([icon, name, n], i) => { const y = 124 - i * 52; p.pic(icon, x - 184, y, icon === 'm-box' ? 0.6 : 0.44); p.left(x - 150, y, name, 26, INK, 230); p.sign(x + 150, y, n, 27, INK); });
  p.text(x, -172, s.say(safe ? 'mapHint' : 'mapFight'), 22, DUST, 400);
  p.button(x, -254, 260, 78, s.say('resume'), 'red', 'resume', () => { p.close(); close(); });
  return p;
}

export function smith(s: Screen, w: World, close: () => void, sharpened: () => void): void {
  const price = PRICE[w.deeds.blade], rich = price !== undefined && w.deeds.stamps >= price, end = (): void => { p.close(); close(); }, p = new Panel(s, 680, 380, s.say('smith'), end);
  p.pic('stamp', -36, 52, 0.5); p.sign(24, 52, String(w.deeds.stamps), 32, INK);
  p.text(0, -8, price === undefined ? s.say('smithDone') : s.say(rich ? 'smithText' : 'smithPoor', price), 26, INK, 540);
  if (rich) { p.button(-150, -108, 260, 80, s.say('later'), 'paper', 'later', end); p.button(150, -108, 260, 80, s.say('smith'), 'red', 'sharpen', () => { if (w.sharpen()) sharpened(); end(); }); } else p.button(0, -108, 260, 80, s.say('ok'), 'red', 'ok', end);
}

export function broken(s: Screen, up: () => void): void {
  const end = (): void => { p.close(); up(); }, p = new Panel(s, 680, 360, s.say('down'), end);
  p.text(0, 22, s.say('downText'), 27, INK, 540); p.button(0, -92, 280, 84, s.say('up'), 'red', 'up', end);
}

export function onward(s: Screen, w: World, close: () => void): void {
  const n = w.deeds.land === 1 ? '' : w.deeds.land, mine = w.rules.letters.length ? w.rules.letters : Object.values(LANDS).flatMap((r) => r.rules.letters), end = (): void => { p.close(); close(); }, p = new Panel(s, 860, 470, s.say('end' + n), end);
  p.text(0, 62, s.say('endText' + n), 28, INK, 720);
  p.pic('letter', -190, -62, 0.6); p.sign(-116, -62, `${mine.filter((q) => w.did('letter-' + q)).length} / ${mine.length}`, 30, INK); p.pic('bird', 90, -62, 0.6); p.sign(172, -62, `${w.caught} / ${w.strayed}`, 30, INK);
  p.button(0, -148, 300, 84, s.say('walkOn'), 'red', 'on', end);
}

/** Covers the land until it is built. */
export function cover(s: Screen): { lift(): void } {
  const parts = [s.pic('title', 0, 0, L.panel + 20, 1.04), s.text(372, -60, s.say('opening'), 28, CREAM, L.panel + 21)];
  return { lift() { void s.run(0.7, (k) => { for (const a of parts) if (a.alive) a.alpha = 1 - k; }).then(() => { for (const a of parts) if (a.alive) a.kill(); }); } };
}

