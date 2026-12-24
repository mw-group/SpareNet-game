// One Thing Apart, a parade walks down the street and plays: one bar for everybody, and one thing changes from bar to bar.

import type { Actor } from '../../../engine/api/core';
import { NAVY } from './art';
import { clamp, easeBack, L, type Stage } from './kit';
import type { Figure } from './men';
import { differ } from './rules';
import { hear, music } from './sounds';
import { BAR, bar, BEAT, keyOf, Player } from './tune';

const STEP = 132;
/** Resolves when the last bar is over. `men` are in order, the leader first; in a ring the leader plays once more. */
export async function march(s: Stage, men: Figure[], ring: boolean, street: number, number: number): Promise<void> {
  const { ctx } = s, player = new Player(ctx), order = ring ? [...men, men[0]] : men, key = keyOf(number);
  music(ctx, false);
  // Everybody who lives here stands at the kerb.
  const crowd = [0, 1, 2, 3, 4, 5, 6].map((i) => { const a = s.pic('keeper-' + ((i + street + 4) % 7), (i - 3) * 196, -540, L.held + 2 + (i % 2), 1.02 + (i === 3 ? 0.12 : 0)); void s.run(0.5, (k) => { if (a.alive) a.y = -540 + 276 * easeBack(k) - (i % 2) * 24; }, 0.1 + i * 0.06); return a; });
  const plate = s.sheet(0, 338, 700, 68, L.hud), words = s.text(24, 338, '', 34, NAVY, L.hud + 1);
  let icon: Actor | null = null, done = false, hurry = false;
  const skip = s.button(590, 338, 180, 76, s.say('skip'), 'dark', L.hud, 'skip', () => { hurry = true; });
  const tell = (thing: number): void => {
    icon?.kill(); icon = null;
    const t = thing < 0 ? s.say('march') : s.say('same' + thing);
    words.setText(t); words.scaleX = words.scaleY = Math.min(1, 580 / (s.wide(t) * 34)); words.x = thing < 0 ? 0 : 28;
    if (thing >= 0) icon = s.pic('link-' + thing, -s.wide(t) * 17 * words.scaleX - 14, 338, L.hud + 1, 0.95);
  };
  men.forEach((f, i) => { f.ring(''); f.feel(''); f.change(false); f.y = f.ty = 18; f.tk = 1.08; f.x = f.tx = i * STEP + 800; });
  let at = -1, t = -1.1, pos = -5.4;
  tell(-1);
  await new Promise<void>((over) => {
    s.each((dt) => {
      if (done) return;
      t += dt;
      const bars = t / BAR, now = Math.floor(bars), want = clamp(bars, -1, order.length - 1);
      pos += (want - pos) * (1 - Math.exp(-dt * 5));
      men.forEach((f, i) => { let x = (i - pos) * STEP - 40; if (ring) { const u = x + men.length * STEP; if (x < -800 && u < 900) x = u; } f.x = f.tx = x; });
      if (now !== at && now >= 0 && now < order.length) {
        at = now;
        const f = order[now], before = now ? order[now - 1] : null;
        if (before?.m.then !== undefined) before.change(true);
        player.start(bar(f.m, now, street, key));
        tell(before ? differ(before.m, f.m)[0] : -1);
        for (const g of men) g.feel('');
        f.feel('-glad');
      }
      if (at >= 0 && now < order.length) for (const n of player.tick(t - at * BAR)) if (/drum|flute|squeeze/.test(n.name)) {
        const f = order[at]; f.hop = 0.26;
        s.fx.burst({ image: s.art.need(Math.round(n.rate * 100) % 2 ? 'note' : 'note-2'), count: 1, life: [0.9, 1.3], speed: [90, 150], angle: 80, spread: 60, size: [40, 30], alpha: [1, 0] }, f.x + 26, f.y + 170);
      }
      // All keep in step with the beat.
      const beat = t / BEAT, foot = Math.abs(Math.sin(beat * Math.PI));
      men.forEach((f, i) => { if (f !== order[at]) f.lift = 7 * foot * (i % 2 ? 1 : 0.8); });
      crowd.forEach((a, i) => { if (a.alive) a.angle = 3 * Math.sin(beat * Math.PI / 2 + i); });
      if (t > order.length * BAR + 0.15 || hurry) { done = true; over(); }
    });
  });
  // The last chord together, paper from every window.
  for (const [n, up, v] of [['n-drum', 0, 0.5], ['n-flute', 4, 0.4], ['n-squeeze', 7, 0.35], ['n-bass', 0, 0.6], ['n-snare', 0, 0.5]] as [string, number, number][]) ctx.audio.play(n, { rate: 2 ** ((key + up) / 12), volume: v });
  hear(ctx, 'cheer', { volume: 0.7 });
  for (const f of men) { f.feel('-glad'); f.hop = 0.28; }
  for (let i = 0; i < 5; i++) s.fx.burst({ image: s.art.need('confetti-' + i), count: 16, life: [1.4, 2.4], speed: [60, 260], angle: 90, spread: 360, gravity: 260, size: [22, 18] }, (i - 2) * 280, 250);
  (icon as Actor | null)?.kill(); words.kill(); plate.kill();
  for (const a of skip) if (a.alive) a.kill();
  await s.wait(1.2);
  music(ctx);
}
