// The berths of the low pan (docs/SCALE.md, part two): one porch, built the same at every place the pan comes to lie, and once in the pan itself.
// Half and half of one passage: here a door, a bend, the line across the middle, a bend, there a door. Whoever steps over the line goes on
// in the other one.
const THICK = { thick: 1 };

/** Where the one at the broken quay stands, once the pan has come up that far. */
export const QUAY = [194, 20, 48.5];

/** dx, dy, dz: how far it stands from the one at the foot of the pillar. `open`: the end where its door is. `when`: at which steps of the scale it is there. */
export function berth(t, dx, dy, dz, open, when) {
  const from = [t.data.floors.length, t.data.walls.length], { pad, wall } = t;
  const X = (x) => x + dx, Y = -60 + dy, Z = (z) => z + dz, H = 3.4, w = (a, b, c, d) => wall(X(a), Z(b), X(c), Z(d), Y, H, { look: 'berth', t: 0.6 });
  pad(X(14), Z(-14), X(20), Z(-11), Y, 'planks', THICK); pad(X(17), Z(-11), X(20), Z(-4), Y, 'planks', THICK); pad(X(17), Z(-4), X(30), Z(-1), Y, 'planks', THICK);
  w(14, -14.3, 20.3, -14.3); w(14, -10.7, 17.01, -10.7); w(16.7, -10.7, 16.7, -0.7); w(20.3, -14.3, 20.3, -3.99); w(20.3, -4.3, 30, -4.3); w(16.7, -0.7, 30, -0.7);
  if (open === 'e') w(14, -14.3, 14, -10.7); else w(30, -4.3, 30, -0.7);
  pad(X(13.8), Z(-14.6), X(20.6), Z(-0.4), Y + H, 'roof'); pad(X(20.6), Z(-4.6), X(30.2), Z(-0.4), Y + H, 'roof');
  if (when) for (const q of [...t.data.floors.slice(from[0]), ...t.data.walls.slice(from[1])]) q.when = when;
}
/** The two ends of the line across the middle of a berth. */
export const line = (dx, dy, dz) => ({ a: [17 + dx, -7.5 + dz], b: [20 + dx, -7.5 + dz], y0: -60 + dy });
