// The hands of a person at this machine: choosing a circle and a way to throw, and the swipe itself, with a finger, mouse, keys or gamepad.

import type { Actor } from '../../../engine/api/core';
import { pic } from './art';
import { AT, grown, THUMB, type Court, type Swipe } from './court';
import { clamp, Heap, INK, lengthOf, LIT, PAPER, SOFT, Stage, Z } from './kit';
import { code, SPOTS, type Shot } from './rules';
import { hear } from './sounds';
import { STYLE } from './words';

export const fit = (t: string, size: number, wide: number): number => Math.min(size, wide / Math.max(1, lengthOf(t, 1)));
/** One line of words on its own plate; the next one takes its place. */
export class Plate { private h = new Heap(); constructor(readonly s: Stage, public y: number) {} say(t: string, face = PAPER, y = this.y): void { this.h.clear(); if (!t) return; const z = fit(t, 34, 620), wide = lengthOf(t, z) + 60; this.h.add(this.s.panel(0, y, wide, 60, Z.hud + 6, face)); this.h.add(this.s.text(0, y + 1, t, z, INK, Z.hud + 8)); } }

/** Tap a circle, then a way to throw; the circle in use stays lit. `only` limits both for the first lesson. */
export function choose(s: Stage, c: Court, at: number, o: { gone: boolean[]; fear?: number; only?: { spots: number[]; styles: number[] }; learned: boolean[]; title: string; stop?: () => boolean }): Promise<Shot> {
  return new Promise((done) => {
    const h = new Heap(), panel = new Heap(), { ctx } = s; let spot = at, over = false; const plate = new Plate(s, -372); plate.say(o.title); const fine = (q: number): boolean => !o.only || o.only.spots.includes(q); if (!fine(spot)) spot = o.only!.spots[0];
    const on = pic(ctx, 'spot-on', 0, 0, Z.back + 7); h.add(on); s.each(() => { on.alpha = 0.75 + 0.25 * Math.sin(ctx.time.now * 3); }, () => on.alive); const end = (style: number): void => { if (over) return; over = true; h.clear(); panel.clear(); plate.say(''); done({ spot: spot, style: style }); };
    const draw = (): void => { panel.clear(); const [x, y] = AT[spot]; on.x = x; on.y = y; on.scaleX = on.scaleY = 0.8 + grown(y) * 0.46; for (let i = 0; i < 6; i++) { const X = ((i % 3) - 1) * 232, Y = i < 3 ? -454 : -568, used = o.gone[code({ spot: spot, style: i })], shut = !!o.only && !o.only.styles.includes(i); if (shut) continue; const label = s.say(STYLE[i]), z = fit(label, 30, 120), b = s.button({ x: X, y: Y, w: 222, h: 104, label: '', layer: Z.hud, tag: 'style' + i, main: !used && i === o.fear, go: () => { if (used) { hear(ctx, 'nope', { volume: 0.5 }); plate.say(s.say('crossed')); return; } end(i); } }); panel.add(b); const ic = panel.add(pic(ctx, 'i' + i, X - 66, Y + 4, Z.hud + 2, 0.92)), t = panel.add(s.text(X + 42, Y + 4, label, z < 25 ? 26 : z, INK, Z.hud + 2, { width: 128 })); if (!o.learned[i]) panel.add(pic(ctx, 'lock', X + 92, Y + 34, Z.hud + 3, 0.62)); if (used) { ic.alpha = t.alpha = 0.35; panel.add(pic(ctx, 'stroke-r', X, Y, Z.hud + 4, 1)).angle = 62; } } };
    AT.forEach(([x, y], i) => { const n = o.gone.filter((g, k) => g && Math.floor(k / 6) === i).length; for (let k = 0; k < n; k++) h.add(pic(ctx, 'cross', x - 36 * grown(y) + k * 15 * grown(y) * 1.4, y + 30 * grown(y) * 1.2, Z.back + 8, 0.62)); if (!fine(i)) return; const mark = h.add(s.dot(x, y, 2, '#fbf5e6', Z.back + 1)); s.spot({ x: x, y: y, w: 104, h: 84, layer: 1, tag: 'spot' + i, alive: () => mark.alive, go: () => { spot = i; hear(ctx, 'move', { volume: 0.5 }); draw(); } }); });
    draw(); s.lead('style0'); s.each(() => { if (!over && o.stop?.()) { over = true; h.clear(); panel.clear(); plate.say(''); } }, () => !over);
  });
}

/** The swipe. Resolves when the ball leaves the hand; going back to the ball takes the swipe back. */
export function swipe(s: Stage, c: Court, i: 0 | 1, shot: Shot, o: { side: number; ball: number; teach: boolean; rope?: number; stop?: () => boolean }): Promise<{ w: Swipe; sway: number }> {
  return new Promise((done) => {
    const { ctx } = s, X = o.side * 190, big = pic(ctx, 'big' + o.ball, X, THUMB, Z.hud, 0.94), { spot, style } = shot; let sway = 0, t0 = Math.random() * 6, from: [number, number] | null = null, angle = 0, power = 0, alive = true, charge = false, aim: number | null = null; const arrows: Actor[] = [0, 1, 2].map((k) => { const a = s.text(X, THUMB + 116 + k * 34, '^', 46, '#fbf5e6', Z.hud - 1, { dark: true }); return a; }), finger = o.teach ? pic(ctx, 'pointer', X, THUMB, Z.hud + 4, 1.1) : null; let k = 0; c.ready(i, spot, style);
    if (style === 1) void s.run(0.5, (q) => { c.square.alpha = 0.6 * q; }); const [ra, rl] = c.right(spot, style, 0, o.rope);
    const read = (): Swipe => c.read(spot, style, angle, power, sway, o.rope), end = (): void => { if (!alive) return; alive = false; for (const a of [big, ...arrows, finger]) a?.kill(); c.square.alpha = 0; c.asked = null; done({ w: read(), sway: sway }); };
    s.each((dt) => {
      if (!alive) return; if (o.stop?.()) { alive = false; c.preview(spot, style, null); return; } if (s.deep) return; c.asked = { i: i, spot: spot, style: style, sway: sway }; const p = ctx.input.pointer, held = !!from || charge; if (!held && style === 2) { t0 += dt; sway = 17 * Math.sin(t0 * 2.5); c.ready(i, spot, style, sway); }
      k = (k + dt / 1.9) % 1; arrows.forEach((a, q) => { a.alpha = held ? 0 : 0.2 + 0.6 * Math.max(0, Math.sin((k - q * 0.12) * Math.PI * 2)); }); if (finger) { finger.visible = !held; const q = clamp(k / 0.7, 0, 1), r = (ra * Math.PI) / 180; finger.x = X + Math.sin(r) * rl * q + 10; finger.y = THUMB + Math.cos(r) * rl * q - 36; }
      if (p.pressed && !s.under(p.x, p.y) && p.y < AT[7][1] + 110) { from = [p.x, p.y]; aim = null; }
      if (from) { const dx = p.x - from[0], dy = p.y - from[1]; power = dy > 0 ? Math.hypot(dx, dy) : 0; angle = (Math.atan2(dx, Math.max(1, dy)) * 180) / Math.PI; big.x = X + dx * 0.5; big.y = THUMB + Math.max(-20, dy * 0.5); if (!p.down) { from = null; big.x = X; big.y = THUMB; if (power > 70) { end(); return; } power = 0; } }
      else { const st = ctx.input.stick('walk'); if (ctx.input.device !== 'touch' && (Math.abs(st.x) > 0.2 || aim !== null || ctx.input.down('hold'))) { aim = clamp((aim ?? 0) + st.x * dt * 26, -50, 50); angle = aim; } if (ctx.input.pressed('hold')) { charge = true; power = 60; } if (charge) { power += dt * 190; big.y = THUMB + power * 0.4; if (!ctx.input.down('hold')) { end(); return; } if (power > 520) { charge = false; power = 0; big.y = THUMB; } } }
      c.preview(spot, style, power > 70 ? read() : aim !== null ? { ...c.read(spot, style, angle, c.need(spot, style, o.rope) * 0.8, sway, o.rope) } : null, sway);
    }, () => alive); void SOFT; void LIT;
  });
}
/** What was wrong, in one word that everybody can see on the ball anyway. */
export const why = (s: Stage, style: number, w: Swipe): string => (style === 4 && w.power < -0.35 && Math.abs(w.power) > Math.abs(w.side) ? s.say('sheet') : Math.abs(w.side) > Math.abs(w.power) ? s.say(w.side < 0 ? 'left' : 'right') : s.say(w.power < 0 ? 'short' : 'long'));
void SPOTS;
