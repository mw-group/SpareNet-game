// Where a metre of the road lies on the picture: the road climbs in long terraces, one above the other, and turns at both ends.
export const PXM = 8, PITCH = 150, HALF = 470, RISE = 44, RX = 78;
const RY = (PITCH - RISE) / 2, STEPS = 40, pts: [number, number, number][] = [];
/** One terrace to the right, from (0) to the foot of the next: x, y and the length so far, in points. */
{ let len = 0, px = -HALF, py = 0; const add = (x: number, y: number): void => { len += Math.hypot(x - px, y - py); pts.push([x, y, len]); px = x; py = y; }; for (let i = 0; i <= 60; i++) { const u = i / 60; add(-HALF + 2 * HALF * u, RISE * u + Math.sin(u * Math.PI * 2) * 5); } for (let i = 1; i <= STEPS; i++) { const a = -Math.PI / 2 + (Math.PI * i) / STEPS; add(HALF + Math.cos(a) * RX, RISE + RY + Math.sin(a) * RY); } }
export const TERRACE = pts[pts.length - 1][2] / PXM;
export interface Place { x: number; y: number; /** direction of climbing */ dx: number; dy: number; floor: number }
export function place(m: number): Place { const floor = Math.max(0, Math.floor(m / TERRACE)), s = (m - floor * TERRACE) * PXM, side = floor % 2 ? -1 : 1; if (m < 0) return { x: -HALF + m * PXM, y: 0, dx: 1, dy: 0, floor: 0 }; let lo = 0, hi = pts.length - 1; while (hi - lo > 1) { const q = (lo + hi) >> 1; if (pts[q][2] <= s) lo = q; else hi = q; } const [ax, ay, al] = pts[lo], [bx, by, bl] = pts[hi], u = Math.max(0, Math.min(1, (s - al) / (bl - al || 1))), n = Math.hypot(bx - ax, by - ay) || 1; return { x: side * (ax + (bx - ax) * u), y: floor * PITCH + ay + (by - ay) * u, dx: (side * (bx - ax)) / n, dy: (by - ay) / n, floor }; }
/** The terrace to the right as points, for the painter. */
export const LINE = pts.map(([x, y]) => [x, y] as [number, number]);
/** The metre of the road nearest to a point of the picture, or -1 when none is near. */
export function nearest(x: number, y: number, most: number, reach = 46): number { let best = -1, far = reach; for (let m = 0; m <= most; m += 2) { const p = place(m), d = Math.hypot(p.x - x, p.y - y); if (d < far) { far = d; best = m; } } return best; }
/** Galleries in the rock: lights go out of sight there. No bay lies in one. */
export const GALLERY = 28;
export const CAVES = [106, 236, 366, 470, 596, 672, 838, 920, 1048, 1160, 1200, 1376];
export const inCave = (m: number, by = 0): boolean => CAVES.some((c) => Math.abs(m - c) < GALLERY / 2 + by);
