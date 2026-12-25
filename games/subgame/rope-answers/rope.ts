// The rope on the floor of one room: always taut, a chain of straight pieces that bends around the posts it was led around. No physics.
export interface Bend { x: number; y: number; turn: number; post: number }
interface Round { x: number; y: number; r: number }
const cross = (ax: number, ay: number, bx: number, by: number): number => ax * by - ay * bx;
const inside = (px: number, py: number, a: { x: number; y: number }, b: { x: number; y: number }, c: { x: number; y: number }): boolean => { const u = cross(b.x - a.x, b.y - a.y, px - a.x, py - a.y), v = cross(c.x - b.x, c.y - b.y, px - b.x, py - b.y), w = cross(a.x - c.x, a.y - c.y, px - c.x, py - c.y); return (u > 0 && v > 0 && w > 0) || (u < 0 && v < 0 && w < 0); };

/** Follows a walker from `was` to `now`. bends[0] is the way in and never goes. */
export function follow(bends: Bend[], was: { x: number; y: number }, now: { x: number; y: number }, posts: Round[]): void {
  for (let guard = 0; guard < 6; guard++) {
    const last = bends[bends.length - 1]; let hit = -1, near = 1e9;
    posts.forEach((p, i) => { if (i === last.post || !inside(p.x, p.y, last, was, now)) return; const far = Math.abs(cross(was.x - last.x, was.y - last.y, p.x - last.x, p.y - last.y)); if (far < near) { near = far; hit = i; } });
    if (hit < 0) break; const p = posts[hit], turn = Math.sign(cross(p.x - last.x, p.y - last.y, now.x - p.x, now.y - p.y)) || 1; bends.push({ x: p.x, y: p.y, turn, post: hit });
  }
  while (bends.length > 1) { const a = bends[bends.length - 1], b = bends[bends.length - 2]; if (Math.sign(cross(a.x - b.x, a.y - b.y, now.x - a.x, now.y - a.y)) === -a.turn) bends.pop(); else break; }
}
/** The line to draw: at a post the rope lies on the outer side of its foot. */
export function lay(bends: Bend[], end: { x: number; y: number }, posts: Round[]): number[] {
  const out: number[] = []; bends.forEach((b, i) => { if (b.post < 0) { out.push(b.x, b.y); return; } const prev = bends[i - 1], next = bends[i + 1] ?? end, ax = b.x - prev.x, ay = b.y - prev.y, bx = next.x - b.x, by = next.y - b.y, la = Math.hypot(ax, ay) || 1, lb = Math.hypot(bx, by) || 1; let nx = ax / la - bx / lb, ny = ay / la - by / lb; const l = Math.hypot(nx, ny); if (l < 0.05) { nx = (ay / la) * b.turn; ny = (-ax / la) * b.turn; } else { nx /= l; ny /= l; } const r = posts[b.post].r * 0.8; out.push(b.x + nx * r, b.y + ny * r * 0.6); }); out.push(end.x, end.y); return out;
}
