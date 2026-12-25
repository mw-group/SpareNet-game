// The people of the procession, drawn from the side, walking to the right. Everybody is put together from body, head, arm and lamp, so that only few pictures are needed.
import { box, brush, fill, glow, INK, LAMP, line, mix, OCHRE, PALE, PAPER, type Path, type Pen, ring, SLATE, smooth, solid, TAU, wash, wave } from './ink';

export type Who = 'me' | 'umbrella' | 'elder' | 'drum' | 'kids' | 'jar' | 'shoes' | 'plain' | 'long' | 'short' | 'asker';
export interface Look { tall: number; wide: number; coat: string; hat: 'cone' | 'umbrella' | 'none' | 'scarf' }
export const LOOK: Record<Who, Look> = {
  me: { tall: 0.94, wide: 0.9, coat: '#c08a4e', hat: 'cone' }, umbrella: { tall: 1.06, wide: 0.88, coat: '#3c434c', hat: 'umbrella' }, elder: { tall: 0.92, wide: 1.06, coat: '#8d99a3', hat: 'cone' }, drum: { tall: 0.98, wide: 1.1, coat: '#6b5a49', hat: 'cone' }, kids: { tall: 0.66, wide: 0.9, coat: '#7f8f9c', hat: 'cone' }, jar: { tall: 0.96, wide: 1.12, coat: '#a39c8c', hat: 'cone' }, shoes: { tall: 1, wide: 0.92, coat: '#75838f', hat: 'cone' }, plain: { tall: 1, wide: 1, coat: '#58646f', hat: 'cone' }, long: { tall: 1.1, wide: 0.86, coat: '#9aa5ad', hat: 'cone' }, short: { tall: 0.86, wide: 1.16, coat: '#4a4f55', hat: 'scarf' }, asker: { tall: 1.12, wide: 1, coat: '#2f353c', hat: 'none' },
};
export type Step = 'a' | 'b' | 's' | 'bow' | 'sit';
/** Size of the body picture and where its feet are. */
export const BODY = { w: 300, h: 320, x: 120, y: 306 };
/** Neck and shoulder of a body, measured from the feet, y up; tilt of the head in degrees. */
export function joints(who: Who, step: Step): { neck: [number, number]; arm: [number, number]; tilt: number } {
  const { tall: k } = LOOK[who], old = who === 'elder' ? 12 : 0;
  if (step === 'bow') return { neck: [92 * k, 112 * k], arm: [62 * k, 116 * k], tilt: -74 }; if (step === 'sit') return { neck: [8 * k, 158 * k], arm: [16 * k, 128 * k], tilt: 0 };
  const up = step === 's' ? 0 : -3; return { neck: [6 + old, 208 * k + up - old * 0.5], arm: [16 + old * 0.6, 172 * k + up], tilt: old ? -6 : 0 };
}
const clog = (c: Pen, x: number, y: number, lift: number, color: string): void => { c.save(); c.translate(x, y); c.rotate(-lift); fill(c, smooth([-17, -8, 2, -13, 19, -8, 19, -4, -17, -4], 5, true), color); line(c, [-10, -4, -10, 1], 5, INK); line(c, [9, -4, 9, 1], 5, INK); brush(c, [-6, -12, 3, -15, 10, -9], 3.4, { color: INK }); c.restore(); };

/** One body without head, arm and lamp; the pen stands at the feet, y down. */
export function body(c: Pen, who: Who, step: Step): void {
  if (who === 'kids') { for (const [dx, s, col] of [[-62, 0.8, '#a9b3ba'], [-30, 0.9, '#5e6b77'], [6, 1, LOOK.kids.coat]] as [number, number, string][]) { c.save(); c.translate(dx, 0); c.scale(s, s); one(c, { ...LOOK.kids, coat: col }, step === 'a' && dx === -30 ? 'b' : step, who); if (dx < 0) { const j = joints('kids', step); c.save(); c.translate(j.neck[0], -j.neck[1]); c.rotate((-j.tilt * Math.PI) / 180); hat(c, 'cone', 0.8, wave(dx) > 0.5 ? '#b89a68' : '#a88a58'); c.restore(); } c.restore(); } brush(c, [-50, -78, -20, -70, 10, -80], 4, { color: OCHRE }); return; }
  one(c, LOOK[who], step, who);
}
function one(c: Pen, l: Look, step: Step, who: Who): void {
  const k = l.tall, w = l.wide, shoe = who === 'shoes' ? '#c0552f' : who === 'me' ? '#7a5a38' : '#5d5347';
  if (step === 'sit') { fill(c, box(-34, -58, 68, 9), '#7b6244'); line(c, [-28, -50, -30, 0], 6, INK); line(c, [26, -50, 28, 0], 6, INK); clog(c, 44, 0, 0, shoe); const p: Path = [-34 * w, -62, -30 * w, -130 * k, -8, -160 * k, 22 * w, -140 * k, 34 * w, -92, 62, -74, 58, -14, 30, -14, 26, -56]; solid(c, p, l.coat); brush(c, [-34 * w, -60, -32 * w, -120 * k, -6, -160 * k], 6); brush(c, [30 * w, -92, 62, -76, 58, -14], 5); return; }
  const far = step === 'a' ? 26 : step === 'b' ? -22 : -9, near = step === 'a' ? -24 : step === 'b' ? 25 : 12, up = step === 'a' ? 0.3 : step === 'b' ? 0 : 0;
  line(c, [far * 0.55, -48, far, -10], 10, mix(l.coat, INK, 0.55)); clog(c, far, 0, step === 'b' ? 0.32 : 0, mix(shoe, INK, 0.35)); line(c, [near * 0.55, -48, near, -10], 10, mix(l.coat, INK, 0.35)); clog(c, near, 0, up, shoe);
  if (step === 'bow') {
    // Bent down to the waist: the back is a level line.
    const p: Path = [-34 * w, -30, -38 * w, -84 * k, -30 * w, -122 * k, 10, -140 * k, 60 * k, -134 * k, 86 * k, -112 * k, 62 * k, -92 * k, 34 * w, -78 * k, 34 * w, -30, 0, -24]; solid(c, p, l.coat);
    brush(c, [-34 * w, -30, -40 * w, -84 * k, -28 * w, -124 * k, 10, -142 * k, 62 * k, -136 * k, 88 * k, -112 * k], 9, { dry: 1 }); brush(c, [86 * k, -108 * k, 60 * k, -90 * k, 33 * w, -76 * k, 35 * w, -28], 4.5); brush(c, [-32 * w, -29, 2, -22, 35 * w, -29], 5); brush(c, [-6, -118 * k, 2, -70 * k, -4, -34], 2.6, { alpha: 0.5 }); belt(c, l, [-36 * w, -86 * k, 0, -76 * k, 34 * w, -80 * k]);
  } else {
    const s = step === 'a' ? 8 : step === 'b' ? -5 : 0, lean = who === 'elder' ? 12 : 0, p: Path = [-40 * w - s, -30, -33 * w, -96 * k, -24 * w + lean * 0.4, -168 * k, -8 + lean, -204 * k, 16 + lean, -200 * k, 28 * w + lean, -166 * k, 30 * w, -96 * k, 38 * w + s, -32, 0, -24]; solid(c, p, l.coat);
    brush(c, [-6 + lean, -204 * k, -25 * w + lean * 0.4, -168 * k, -34 * w, -96 * k, -42 * w - s, -29], 8, { dry: 1 }); brush(c, [16 + lean, -200 * k, 29 * w + lean, -164 * k, 30 * w, -96 * k, 39 * w + s, -31], 5.5); brush(c, [-40 * w - s, -29, 0, -22, 39 * w + s, -31], 5); brush(c, [10 + lean, -196 * k, -4 + lean * 0.5, -150 * k, 2, -108 * k], 3, { alpha: 0.7 }); brush(c, [4, -90 * k, s * 0.6, -60 * k, 6 + s, -32], 2.4, { alpha: 0.5 }); brush(c, [-18, -84 * k, -20 - s * 0.5, -52 * k, -22 - s, -34], 2, { alpha: 0.4 }); belt(c, l, [-34 * w, -108 * k, 0, -100 * k, 30 * w, -108 * k]);
  }
  const bent = step === 'bow';
  if (who === 'me') { const q: Path = bent ? [66, -130, 84, -112, 74, -92, 52, -104] : [-12, -200, 18, -204, 26, -186, -18, -182]; wash(c, q, '#b24a34', 0.9, 2); brush(c, bent ? [60, -104, 46, -84, 50, -62] : [-14, -188, -34, -172, -42, -146], 9, { color: '#a8442f', to: 0.5 }); }
  if (who === 'drum') { c.save(); c.translate(bent ? 0 : -50, bent ? -166 : -140); if (bent) c.rotate(1.2); solid(c, ring(0, 0, 30, 34), '#8a4a34'); fill(c, ring(-13, 0, 19, 32), PALE); line(c, [...ring(-13, 0, 19, 32), 6, 0], 4, INK); for (let i = 0; i < 5; i++) fill(c, ring(10 + Math.cos(i) * 2, -22 + i * 11, 2.4, 2.4, 6), INK); c.restore(); if (!bent) { brush(c, [-28, -168, 0, -150, 22, -120], 5, { color: OCHRE }); } }
  if (who === 'jar') { const x = bent ? 40 : 34, y = bent ? -52 : -118; solid(c, [x - 14, y - 26, x + 14, y - 26, x + 26, y - 4, x + 18, y + 24, x - 18, y + 24, x - 26, y - 4], '#5c4a3c'); brush(c, [x - 13, y - 28, x, y - 32, x + 13, y - 28], 6); brush(c, [x - 16, y - 8, x - 10, y + 10, x - 12, y + 20], 3, { color: PALE, alpha: 0.4 }); wash(c, [x - 12, y - 6, x + 12, y - 6, x + 11, y + 12, x - 11, y + 12], '#b24a34', 0.7, 1, false); }
  if (who === 'long') brush(c, bent ? [20, -140, 24, -100, 18, -60] : [-20, -196, -30, -150, -34, -98], 10, { color: '#5b6670', alpha: 0.7, to: 0.6 });
  if (who === 'plain') for (let i = 0; i < 3; i++) brush(c, [-28 + i * 20, -56, -26 + i * 20, -44, -30 + i * 20, -34], 3, { color: PALE, alpha: 0.35 });
  if (who === 'asker') { brush(c, [20, -170, 24, -120, 20, -60], 7, { color: '#a8442f' }); fill(c, box(30, -150, 40, 54), PALE); line(c, [30, -150, 70, -150, 70, -96, 30, -96, 30, -150], 3, INK); for (let i = 0; i < 4; i++) line(c, [37 + i * 9, -142, 37 + i * 9, -108 - wave(i) * 14], 2, INK, 0.7); }
}
const belt = (c: Pen, l: Look, p: Path): void => brush(c, p, 7, { color: mix(l.coat, INK, 0.6), from: 0.9, to: 0.7 });

/** Hat round the neck point. Under it there is only darkness. */
export function hat(c: Pen, kind: Look['hat'], k: number, straw = '#c9a970'): void {
  c.save(); c.scale(k, k);
  if (kind === 'umbrella') { fill(c, smooth([-15, 2, -20, -22, -12, -42, 6, -44, 16, -28, 14, 0], 6, true), '#17191c'); brush(c, [-14, -40, -22, -14, -20, 10], 7, { color: '#17191c', to: 0.3 }); }
  else if (kind === 'scarf') { fill(c, smooth([-20, 6, -26, -22, -10, -46, 14, -42, 24, -20, 16, 6], 6, true), '#7d8a94'); fill(c, smooth([4, -30, 20, -26, 20, -6, 4, -4], 6, true), '#17191c'); brush(c, [-22, 8, -28, -22, -10, -48, 14, -43, 25, -20], 6); brush(c, [-20, 2, -34, 14, -40, 30], 9, { color: '#7d8a94', to: 0.4 }); }
  else { if (kind === 'none') { fill(c, smooth([-18, 4, -22, -30, 0, -48, 20, -32, 16, 4], 6, true), '#17191c'); fill(c, smooth([-26, -34, 0, -74, 26, -34], 6, true), '#2a2f35'); brush(c, [-34, -32, 0, -38, 36, -32], 7); }
    else { fill(c, smooth([-17, 4, -20, -20, 0, -30, 18, -20, 14, 4], 6, true), '#17191c'); const p: Path = [-58, -13, -30, -34, 2, -62, 32, -36, 60, -14, 30, -5, 0, -2, -30, -5]; fill(c, smooth(p, 6, true), straw); wash(c, p, OCHRE, 0.28, 3); brush(c, [-60, -12, -28, -36, 2, -64, 32, -37, 62, -13], 6); brush(c, [-58, -12, 0, 0, 60, -13], 5); for (let i = -3; i <= 3; i++) line(c, [2 + i * 2, -56, i * 15, -6], 1.1, INK, 0.35); } }
  c.restore();
}
/** The face, turned to the player behind: calm, few strokes, as if not finished. turn 1: half, 2: whole. */
export function visage(c: Pen, who: Who, turn: 1 | 2): void {
  const k = who === 'kids' ? 0.8 : 1; c.save(); c.scale(k, k); c.translate(turn === 2 ? -4 : 2, 0); const w = turn === 2 ? 20 : 15;
  fill(c, smooth([-w, -18, -w + 2, 6, -4, 22, 8, 18, w, 2, w - 2, -18], 7, true), '#fbf6ea'); wash(c, [-w, -14, -w + 3, 6, -4, 20, -8, 0], SLATE, 0.24, 2); brush(c, [-w, -14, -w + 1, 6, -4, 23, 9, 18, w, 2], 2.6, { alpha: 0.7 });
  if (turn === 2) { brush(c, [-14, -3, -9, -5, -4, -3], 3); brush(c, [5, -3, 9, -5, 13, -3], 3); brush(c, [-1, 0, -3, 7, 0, 8], 1.4, { alpha: 0.4 }); brush(c, [-5, 13, 0, 14, 5, 12.5], 2.2); } else { brush(c, [-12, -3, -8, -5, -4, -3], 2.8); brush(c, [-9, 12, -5, 13.5, -1, 12], 2); }
  if (who === 'elder') { brush(c, [-4, 18, -8, 34, -4, 48], 8, { color: '#e8e8e4', to: 0.2 }); brush(c, [2, 18, 1, 30, 4, 40], 4, { color: '#cfd2d2', to: 0.2 }); }
  c.restore();
}
/** A sleeve with a stick, drawn level, turned in the shoulder. */
export function sleeve(c: Pen, coat: string): void { const p: Path = [0, -12, 30, -11, 52, -9, 56, 12, 40, 18, 0, 13]; solid(c, p, coat); brush(c, [0, -13, 30, -12, 54, -9], 5); brush(c, [2, 14, 38, 19, 57, 11, 54, -9], 4); fill(c, ring(60, 1, 7, 6), '#e9d9bd'); line(c, [...ring(60, 1, 7, 6), 67, 1], 2, INK); brush(c, [54, 3, 74, -2, 92, -4], 4.5, { from: 0.8, to: 0.7 }); }
export function lamp(c: Pen, kind: 'warm' | 'mine' | 'back'): void {
  const paper = kind === 'mine' ? '#ffd873' : kind === 'warm' ? '#f6a94e' : '#9db4c4', edge = kind === 'mine' ? '#e08a2a' : kind === 'warm' ? '#c9622a' : '#546b7e'; line(c, [0, 0, 0, 14], 2.4);
  fill(c, smooth([-13, 16, 13, 16, 24, 38, 13, 62, -13, 62, -24, 38], 6, true), paper); wash(c, [-13, 17, -8, 40, -13, 61, -23, 39], edge, 0.6, 2); wash(c, [13, 17, 10, 40, 13, 61, 23, 39], edge, 0.4, 2); if (kind !== 'back') glow(c, 0, 42, 20, '#fff6d8', 0.9); for (const y of [27, 39, 51]) line(c, [-20 + Math.abs(y - 39) * 0.3, y, 0, y + 2.5, 20 - Math.abs(y - 39) * 0.3, y], 1.1, edge, 0.8);
  fill(c, box(-12, 12, 24, 6), INK); fill(c, box(-12, 60, 24, 5), INK); line(c, [0, 64, 0, 76], 2, kind === 'back' ? SLATE : '#a8442f'); if (kind === 'back') { fill(c, ring(0, 40, 9, 9), PALE); fill(c, ring(4, 38, 8, 8), paper); } if (kind === 'mine') brush(c, [-6, 33, 0, 46, 7, 32], 3, { color: '#b24a34' });
}
export function parasol(c: Pen): void { line(c, [0, 0, 0, 104], 5, '#4a3a2c'); const p: Path = [-88, 34, -62, 4, 0, -20, 62, 4, 88, 34, 44, 26, 0, 32, -44, 26]; fill(c, smooth(p, 6, true), '#a33b2c'); wash(c, p, '#5e2018', 0.4, 4); brush(c, [-90, 35, -62, 3, 0, -22, 62, 3, 90, 35], 7, { dry: 1 }); brush(c, [-88, 35, -44, 27, 0, 34, 44, 27, 88, 35], 4); for (const x of [-44, 0, 44]) line(c, [x * 0.12, -18, x, 28], 1.4, INK, 0.5); line(c, [0, -22, 0, -32], 5); }
void PAPER; void LAMP; void TAU;
