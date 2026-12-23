// Bluebreak, the bullet test: how many bullets does this device carry and stay smooth? Reached from the title.
// Everything runs that runs in a stage: flight, bending bullets, hits on the plane, 100 own shots against ten targets.
// What was measured with it: load.md.

import type { Actor, Ctx } from '../../../engine/api/core';
import { BEAD, Bullets, DROP, OWN, RING, SEED } from './bullets';
import { Stage } from './kit';
import { CREAM, GOLD, H, L, SKY, W } from './look';
import { Swarm } from './swarm';

declare const performance: { now(): number };
const STEPS = [250, 500, 1000, 2000, 4000];
/** Seconds to come to rest and seconds that count, for every number of bullets. */
const REST = 1.2, COUNT = 2.4;

export function loadScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), bullets = new Bullets(4100), shots = new Bullets(130), swarm = new Swarm(ctx, bullets, L.bullet), own = new Swarm(ctx, shots, L.shot, 0.8);
  s.box(0, 0, W + 40, H + 40, '#33506b', L.ground);
  const plane = s.pic('plane1', 0, -360, L.plane), targets: Actor[] = [];
  for (let i = 0; i < 10; i++) targets.push(s.pic('it-bomb', (i % 5 - 2) * 130, 420 + (i > 4 ? 90 : 0), L.foe, 1.2));
  let want = (data as { n?: number } | undefined)?.n ?? STEPS[0], turn = 0, touched = 0, clock = 0, shown = 0, owed = 0;
  // Frames as the player gets them: from one update to the next.
  let last = 0, frames: number[] = [];
  const line = (y: number, key: string): ((v: string) => void) => {
    s.text(-332, y, s.say(key), 26, CREAM, L.hud, { align: 'left' });
    const v = s.sign(-60, y, '0000', 28, GOLD, L.hud);
    return (t) => { v.setText(t); };
  };
  const nBox = line(640, 'bullets'), fBox = line(600, 'fps'), wBox = line(560, 'worst');
  const note = s.sign(0, 330, ' '.repeat(40), 30, SKY, L.hud);
  const set = (n: number): void => { want = Math.max(STEPS[0], Math.min(STEPS[STEPS.length - 1], n)); if (bullets.count > want) bullets.clear(); frames = []; };
  let auto = -1, since = 0;
  s.button(-262, -610, 150, 96, '−', 'blue', L.hud, 'less', () => { auto = -1; set(want / 2); });
  s.button(-96, -610, 150, 96, '+', 'blue', L.hud, 'more', () => { auto = -1; set(want * 2); });
  s.button(76, -610, 170, 96, s.say('auto'), 'orange', L.hud, 'auto', () => { auto = 0; since = 0; set(STEPS[0]); });
  s.button(256, -610, 170, 96, s.say('back'), 'navy', L.hud, 'back', () => ctx.goto('title'));

  const middle = (): [typical: number, slow: number] => { const f = [...frames].sort((a, b) => a - b); return f.length < 5 ? [0, 0] : [f[f.length >> 1], f[Math.floor(f.length * 0.95)]]; };
  /** Ends the measuring; `n` is the last number that was smooth. */
  const done = (n: number): void => { auto = -1; note.setText(n ? s.say('limit', n) : s.say('nolimit')); ctx.save.set('limit', n); set(n || STEPS[0]); };

  const step = (dt: number): void => {
    clock += dt; turn += dt * 0.9;
    // As many new ones as are missing, a few arms at a time, so that the number holds.
    for (let k = Math.min(want - bullets.count, Math.ceil(want / 40)); k > 0; k--) {
      const a = turn + k * 2.39996, look = [BEAD, RING, SEED, DROP][k & 3] + ((k >> 2) & 3);
      bullets.add(look, Math.cos(a) * 30, 180 + Math.sin(a) * 30, a, 60 + (k % 7) * 22, k & 1 ? { turn: k & 2 ? 0.35 : -0.35, turns: 3 } : undefined);
    }
    bullets.step(dt, W / 2 + 30, H / 2 + 30);
    while (shots.count < 100) shots.add(OWN, plane.x + ((shots.count % 9) - 4) * 9, plane.y + 30 + (shots.count % 13) * 60, Math.PI / 2, 900);
    shots.step(dt, W / 2 + 30, H / 2 + 30);
    for (let i = 0; i < shots.top; i++) if (shots.on[i]) for (const t of targets) { const dx = shots.x[i] - t.x, dy = shots.y[i] - t.y; if (dx * dx + dy * dy < 1200) { shots.drop(i); break; } }
    if (bullets.touch(plane.x, plane.y, 5, 30, () => { touched++; }) >= 0) touched++;
  };
  let wasDown = false, px = 0, py = 0;
  s.each((dt) => {
    const now = performance.now();
    if (last) frames.push(now - last);
    last = now;
    if (frames.length > 400) frames.shift();
    const st = ctx.input.stick('walk'), p = ctx.input.pointer;
    if (p.down && wasDown) { plane.x += p.x - px; plane.y += p.y - py; } else { plane.x += st.x * 420 * dt; plane.y += st.y * 420 * dt; }
    wasDown = p.down; px = p.x; py = p.y;
    plane.x = Math.max(-320, Math.min(320, plane.x)); plane.y = Math.max(-520, Math.min(500, plane.y));
    for (owed += dt; owed >= 1 / 60 - 1e-6; owed -= 1 / 60) step(1 / 60);
    swarm.show(owed); own.show(owed);
    if (auto >= 0) {
      const before = since; since += dt;
      if (before < REST && since >= REST) frames = [];
      if (since > REST + COUNT) {
        const [typical, slow] = middle(), good = typical < 17.6 && slow < 21;
        if (!good) done(auto ? STEPS[auto - 1] : 0); else if (++auto === STEPS.length) done(STEPS[auto - 1]); else { since = 0; set(STEPS[auto]); }
      }
    }
    if (clock - shown > 0.4) {
      shown = clock;
      const [typical, slow] = middle();
      nBox(String(bullets.count)); fBox(typical ? String(Math.round(1000 / typical)) : '…'); wBox(slow ? s.say('ms', slow.toFixed(1)) : '…');
      if (auto >= 0) note.setText(s.say('measuring', STEPS[auto]));
    }
  });
}
