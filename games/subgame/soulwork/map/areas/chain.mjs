// The Chain (docs/CHAIN.md), where it hangs once the scale has moved twice: the floor of the low pan is at y -40 then, and it is let into this
// one by a porch (berth.mjs), because the pan itself is written down eighty metres lower. Nobody has to come here.
//
// Seven links, each turned a quarter against the one below. A link is a bent bar of iron, hollow, twelve metres thick: a long room at the bottom,
// two towers at its ends, a closed bow on top. One tower holds the stairs, the other a home. The bottom room of the next link goes through the
// hole of this one, right under its bow; there the iron of both touches, and there a door leads from the stairs into the next room.
//
//   link  1     2     3      4     5      6      7
//   y     5     28.8  52.6   76.4  100.2  124    147.8    and the broken place y 164.85, west of the last tower
import { existsSync } from 'node:fs';
import { area } from '../build.mjs';
import { berth, line } from './berth.mjs';

const t = area('chain', ['low', 'street']);
const { pad, slope, wall, block, foe, item, sign, sight, door, ladder, lift, prop } = t;
/** Whether the picture of a part is there already. */
const made = (part) => !!process.env.ALL || existsSync(new URL(`../../assets/parts/${part}.glb`, import.meta.url));
/** The railing here is of iron, and one sees through it. */
const low = (x0, z0, x1, z1, y, more = {}) => wall(x0, z0, x1, z1, y - 0.2, 1.2, { t: 0.2, look: 'rail', ...more });
/** Something soft is laid out of many pieces, each brought by somebody: as many as go in, `long` by `wide` metres, a little apart. */
const laid = (what, long, wide, x0, z0, x1, z1, y) => {
  const fit = (l, w) => [Math.max(1, Math.floor((x1 - x0 + 0.05) / (l + 0.05))), Math.max(1, Math.floor((z1 - z0 + 0.05) / (w + 0.05)))], one = fit(long, wide), two = fit(wide, long), across = two[0] * two[1] > one[0] * one[1], [n, m] = across ? two : one;
  for (let i = 0; i < n; i++) for (let k = 0; k < m; k++) prop(what, x0 + (i + 0.5) * (x1 - x0) / n, y, z0 + (k + 0.5) * (z1 - z0) / m, (across ? 90 : 0) + ((i + k) % 2) * 180 + ((i * 3 + k * 5) % 5 - 2) * 0.8);
};
t.data.when = [2, 3]; t.data.sees = []; t.data.airs = [];
const CX = 300, UP = 23.8, RISE = UP / 8, HIGH = 5.4, OUT = 18.5, IN = 6.5, W = 6;
const IRON = { look: 'iron', t: 0.5 }, base = (k) => 5 + UP * (k - 1);
/** On which side of its link the stairs are. */
const SIDE = [0, 1, 1, -1, -1, 1, 1, -1];

/** A link in its own measures: `a` along it, positive towards its stairs, `b` across. Even ones lie north and south. */
const link = (k) => {
  const s = SIDE[k], y = base(k), at = (a, b) => (k % 2 ? [CX + s * a, b] : [CX + b, s * a]), yaw = (deg) => { const r = deg / 57.29578, [x, z] = at(Math.sin(r), Math.cos(r)); return (Math.round(Math.atan2(x - CX, z) * 57.29578) + 360) % 360; };
  const box = (f) => (a0, b0, a1, b1, ...more) => { const [x, z] = at(a0, b0), [X, Z] = at(a1, b1); return f(Math.min(x, X), Math.min(z, Z), Math.max(x, X), Math.max(z, Z), ...more); };
  return {
    s, y, at, yaw, pad: box((x, z, X, Z, h, look, more) => pad(x, z, X, Z, y + h, look, more)), block: box((x, z, X, Z, h, high, look) => block(x, z, X, Z, y + h, high, look)),
    /** A wall from a0, b0 to a1, b1; `gaps` are measured from its first end. */
    wall: (a0, b0, a1, b1, h, high, more) => wall(...at(a0, b0), ...at(a1, b1), y + h, high, more), low: (a0, b0, a1, b1, h, more) => low(...at(a0, b0), ...at(a1, b1), y + h, more),
    rail: (a0, b0, a1, b1, h0, h1) => t.rail(...at(a0, b0), ...at(a1, b1), y + h0, y + h1, 'unseen'), // the railing that is seen belongs to the stairs
    /** A flight of stairs over the box, h0 at its end p (a or b, whichever `along` says) and h1 at the other. */
    stairs: (a0, b0, a1, b1, along, h0, h1) => t.floor([[a0, b0], [a1, b0], [a1, b1], [a0, b1]].map(([a, b]) => [...at(a, b), y + ((along === 'a' ? a === a0 : b === b0) ? h0 : h1)]), 'ironstairs', { thick: 0.3 }),
    p: (a, b, h = 0) => { const [x, z] = at(a, b); return [x, y + h, z]; },
    /** Something soft on the iron: here one is not heard. */
    soft: box((x, z, X, Z, look = 'felt') => { pad(x, z, X, Z, y + 0.02, look, { thick: 0.04 }); if (look === 'straw') laid('p-strawmat', 1.9, 0.8, x, z, X, Z, y + 0.012); else laid('p-felt', 2, 1.4, x, z, X, Z, y + 0.012); }),
    /** A bed nothing soft is left on, 2 by 0.9, its middle at a, b. */
    bare: (a, b) => { const [x, z] = at(a, b); prop('p-bareboards', x, y, z, k % 2 ? 0 : 90); const l = k % 2 ? 1 : 0.45, w = k % 2 ? 0.45 : 1; block(x - l, z - w, x + l, z + w, y, 0.5, 'unseen'); },
  };
};
const FLIGHTS = [[3, -6, 9, -3, 'a', 0], [9, -3, 12, 3, 'b', 0], [3, 3, 9, 6, 'a', 1], [0, -3, 3, 3, 'b', 1]], CORNERS = [[0, -6], [9, -6], [9, 3], [0, 3]], links = [null];
/** Builds one. `flights`: how many of the eight there are. `gone`: one that has broken off. `outer`: openings in the outer wall of the stairs, `side`: in its wall at b 6, `home`: in the far wall of the home. All [from, to, y, height]. */
const build = (k, { flights = 8, gone = -1, outer = [], side = [], home = [], floor = 'iron' } = {}) => {
  // Where the link lets the day in: a lying oval behind the home, a round one beside the foot of the stairs. Nobody and nothing gets through. Not where one listens at that wall, nor where there is a door.
  const oval = [4, 5, 7].includes(k) && made('oval'), round = k > 1 && k < 7 && made('round');
  const q = links[k] = link(k), T = (a) => IN + a;
  q.pad(-OUT, -W, OUT, W, 0, floor, { thick: 0.6 }); q.pad(-OUT, -W, IN, W, HIGH + 0.3, 'roof', { thick: 0.3 });
  /** The wall behind such an opening: whole from corner to corner, or the iron at the corners lies double; the sill stands in the gap by itself. */
  const window = (a, b0, b1, high, h1, part, yaw) => { q.wall(a, -W, a, side.length ? b1 : W, 0, h1, { ...IRON, gaps: [[b0 + W, b1 + W, 0.7 + high]] }); if (side.length) q.wall(a, b1, a, W, 0, h1, IRON); /* beside a door out of the long side the corner stands by itself, or both walls end in one plane */ q.wall(a, b0, a, b1, 0, 0.7, { ...IRON, t: 0.44 }); q.wall(a, b0, a, b1, 0.7, high, { t: 0.5, look: 'unseen' }); prop(part, ...q.p(a, (b0 + b1) / 2, 0.7), q.yaw(yaw)); };
  /** A wall with openings that begin at any height: between two of them it is cut into storeys. */
  const holed = (a0, b0, a1, b1, h0, h1, holes) => { let h = h0; for (const [from, to, y, high] of [...holes].sort((m, n) => m[2] - n[2])) { if (y > h) q.wall(a0, b0, a1, b1, h, y - h, IRON); q.wall(a0, b0, a1, b1, y, high + 0.6, { ...IRON, gaps: [[from, to, high]] }); h = y + high + 0.6; } if (h1 > h) q.wall(a0, b0, a1, b1, h, h1 - h, IRON); };
  // The room: its long walls between the towers. On one of them, from the second link on, is the door one comes in by.
  const from = k > 1 ? SIDE[k - 1] : 0;
  for (const b of [-W - 0.25, W + 0.25]) { const world = k % 2 ? b : b, mine = k > 1 && Math.sign(world) === from; q.wall(-IN, b, IN, b, 0, HIGH, { ...IRON, gaps: mine ? [doorway(k)] : [] }); }
  // The home: a room as wide as the tower, and above it nothing but iron.
  q.wall(-OUT, -W, -IN, -W, 0, HIGH, IRON); q.wall(-OUT, W, -IN, W, 0, HIGH, IRON); if (oval) window(-OUT, -5, 5, 4.1, HIGH, 'p-oval', 90); else holed(-OUT, -W, -OUT, W, 0, HIGH, home); q.block(-OUT, -W, -IN, W, HIGH + 0.3, UP + 6.1, 'iron');
  // The bow on top: it lies on the next room.
  q.block(-IN, -W, IN, W, UP + 6, 5.8, 'iron');
  // The stairs, twice round an open shaft.
  const top = UP + 11.6; if (round) window(OUT, side.length ? 0 : 0.6, side.length ? 4.8 : 5.4, 4.2, top, 'p-round', 270); else holed(T(12), -W, T(12), W, 0, top, outer); q.wall(IN, -W, OUT, -W, 0, top, IRON); holed(IN, W, OUT, W, 0, top, side); q.pad(IN, -W, OUT, W, top + 0.3, 'roof', { thick: 0.3 });
  if (flights === 8) { q.pad(IN - 0.5, -6, IN, -3, UP, 'ironstairs', { thick: 0.3 }); /* the sill of the door into the next room */ q.wall(IN, -W, IN, W, HIGH, UP - HIGH, { ...IRON }); q.wall(IN, -W, IN, W, UP, 11.6, { ...IRON, gaps: [[0.2, 2.8, 3.2]] }); } else q.wall(IN, -W, IN, W, HIGH, top - HIGH, IRON);
  for (let i = 0; i < flights; i++) {
    const [a0, b0, a1, b1, along, back] = FLIGHTS[i % 4], h = RISE * i; if (i > 0) { const [a, b] = CORNERS[i % 4]; q.pad(T(a), b, T(a + 3), b + 3, h, 'ironstairs', { thick: 0.3 }); }
    if (i === gone) { const [m, n] = CORNERS[i % 4], [u, v] = CORNERS[(i + 1) % 4]; if (along === 'b') { q.low(T(m), b1 - 0.1, T(m + 3), b1 - 0.1, h); q.low(T(u), b0 + 0.1, T(u + 3), b0 + 0.1, h + RISE, { gaps: [[1.9, 3]] }); /* What is left of it, at either end. */ prop('p-brokensteps-low', ...q.p(T(m) + 1.5, b1 - 1.7, h), q.yaw(0)); prop('p-brokensteps-high', ...q.p(T(u) + 1.05, b0 + 1.5, h + RISE - 1.8), q.yaw(0)); } continue; }
    q.stairs(T(a0), b0, T(a1), b1, along, back ? h + RISE : h, back ? h : h + RISE);
    if (i > 0) { const e = [[3, -2.8, 9, -2.8], [8.8, -3, 8.8, 3], [9, 2.8, 3, 2.8], [3.2, 3, 3.2, -3]][i % 4]; q.rail(T(e[0]), e[1], T(e[2]), e[3], h, h + RISE); } else q.rail(T(3), -2.8, T(9), -2.8, 0, RISE);
  }
  const [a, b] = CORNERS[flights % 4]; q.pad(T(a), b, T(a + 3), b + 3, RISE * flights, 'ironstairs', { thick: 0.3 }); if (flights === 8) q.low(T(3.1), -6, T(3.1), -3, UP); else q.low(T(8.9), 3, T(8.9), 6, RISE * flights);
  return q;
};
/** Where the door from the stairs below comes into the long wall of a room, measured along that wall. */
function doorway(k) { const below = SIDE[k - 1], mine = SIDE[k], c = -4.5 * mine; return [c + IN - 1.3, c + IN + 1.3, 3.2]; }

// ───── 1. Out of the dark of the first ladder: a window, and in it all of the low pan underfoot. Nobody. Overhead something is dragged along.
const dx = 251.5, dy = 65, dz = 2.5, a = build(1, { floor: 'wood', home: [[4.5, 7.5, 0, 3.2]], outer: [[7.6, 10, 0, 2.5]] });
berth(t, dx, dy, dz, 'e'); door('way', 281.5, -1.4, 281.5, 1.4, 5, 3.1, null);
sign('board-count', ...a.p(-16, -5.4), a.yaw(0)); item('night-notes', 'night-notes', ...a.p(-2, 5)); sign('look-joint1', ...a.p(3.1, 4.7), a.yaw(180)); a.block(-14, 3.6, -11.4, 5.4, 0, 0.8, 'table');
// Outside, under the stairs, a landing: here the basket from the third link comes down.
a.pad(OUT, 0, 24, 5, 0, 'wood', { thick: 0.3 }); /* boards like the room behind it, which no other landing has: who comes down in the basket knows where he is */ a.low(OUT, 0, 24, 0, 0); a.low(24, 0, 24, 5, 0); a.low(OUT, 5, 24, 5, 0);

// Under the stairs stands what they carried out: whoever moved away left the bed, a board without anything soft.
a.bare(13.9, -5.2);
// What he took off with the bedding: it is no use to one who wants to be light.
item('lead-tongue', 'lead-tongue', ...a.p(15.7, -4.9));
// ───── 2. Iron and felt, for the first time. At the far end one who listens; at the door scraps of lead to throw.
const b = build(2); item('crumbs-1', 'crumb', ...b.p(-4.2, -4.2 * 1), { count: 5 }); b.soft(-6, -5.6, -1, -2); b.soft(-10, 1.6, -5, 4.6, 'straw'); b.soft(-14.4, -3, -11, 0.4); b.soft(1, -1.6, 5.4, 2); foe('listen-1', 'listener', ...b.p(-18.15, 0), b.yaw(90));
sign('look-understairs', 295, 28.8, 15.4, 180); sign('board-noise', ...b.p(2, 5.2), b.yaw(180)); item('crumbs-2', 'crumb', ...b.p(-17, 4.6), { count: 4 });

b.bare(13.9, -5.2); b.block(15.4, -5.6, 16.9, -4.7, 0, 0.8, 'table');
// ───── 3. The gallery outside, and the wind. The first scraper. From the end of it a basket goes back down to the first link.
const c = build(3, { home: [[4.6, 7.4, 0, 3.2]] }); c.soft(-5, 1, -1, 5); c.pad(-24, -6, -OUT, 6, 0, 'ironstairs', { thick: 0.3 }); c.pad(-24, 6, -8, 9, 0, 'ironstairs', { thick: 0.3 }); c.pad(-24, -9, -8, -6, 0, 'ironstairs', { thick: 0.3 });
c.low(-24, -9, -24, 9, 0); c.low(-24, 9, -8, 9, 0); c.low(-24, -9, -8, -9, 0); c.low(-8, 6.3, -8, 9, 0); c.low(-8, -9, -8, -6.3, 0);
foe('scrape-1', 'scraper', ...c.p(-21, 4), c.yaw(180)); prop('p-scrapings', ...c.p(-19.3, 4.9), 40); item('flask-more', 'flask-more', ...c.p(-9, 7.6)); item('rust-knife', 'rust-knife', ...c.p(-9, -7.6)); sign('look-joint3', ...c.p(-0.5, 4.7), c.yaw(180));
lift('basket', [CX + 21.6, 5, 2.4], [CX + 21.6, base(3), 2.4], 90, { first: 'high' });

// ───── 4. The one that is most like a home. A bed that is a board, a flower, a lamp.
const d = build(4, { floor: 'wood' }); t.rest('link', ...d.p(-8.4, 2), d.yaw(90), [...d.p(-8.6, 3.6), d.yaw(120)]); d.bare(-16.8, -4.6); sign('look-bareboards', ...d.p(-14.8, -3.6), d.yaw(270)); d.block(-18, 1.6, -17.2, 4, 0, 1, 'counter'); prop('p-flower', ...d.p(-17.55, 2.6, 1.04), d.yaw(90)); sign('look-flower', ...d.p(-16.4, 2.6), d.yaw(270)); item('flask-better', 'flask-better', ...d.p(-16.4, 4.8));
d.block(-12.6, 3.8, -10.8, 5.2, 0, 0.8, 'table'); item('escort-order', 'escort-order', ...d.p(-11.7, 3.2));
// They sleep on straw here, each where it is least cold; what was soft has gone up between the iron.
for (const [u, v, yaw] of [[-10.9, -3.9, 97], [-5.2, -4.6, 6], [-3.1, 3.7, 74]]) prop('p-strawmat', ...d.p(u, v, 0.012), d.yaw(yaw));

// ───── 5. A flight has broken off. Outside, along the wall; or, for the light, up in the hands of those who hold on to each other.
const e = build(5, { gone: 3, side: [[0.3, 2.7, RISE * 3, 3.2], [9.3, 11.7, RISE * 6, 3.2]] }); e.soft(-6, -5, -2, -1.4); e.soft(2, 1.6, 5.8, 5); e.soft(8, 3.4, 11, 5.6);
e.pad(IN, 6, OUT, 9, RISE * 3, 'ironstairs', { thick: 0.3 }); e.low(IN, 9, OUT, 9, RISE * 3); e.low(IN, 6.3, IN, 9, RISE * 3); e.low(OUT, 6.3, OUT, 9, RISE * 3);
e.pad(IN + 9, 6, OUT, 9, RISE * 6, 'ironstairs', { thick: 0.3 }); e.low(IN + 9, 9, OUT, 9, RISE * 6); e.low(OUT, 6.3, OUT, 9, RISE * 6); e.block(IN + 8.4, 6.3, IN + 9, 8.8, RISE * 3, RISE * 3, 'iron');
{ const [x, z] = e.at(IN + 7.9, 7.5), [X, Z] = e.at(IN + 10.2, 7.5); ladder('outside', [x, e.y + RISE * 3, z], [X, e.y + RISE * 6, Z], e.yaw(90)); }
// What is left of the flight hangs in the middle of nothing: no way leads up to it but the hands of the four who hang from the bar. From it one lets down a
// ladder that somebody drew up after them, and so has gone round the outside way for good.
e.pad(IN, -3, IN + 3, 0.6, RISE * 3, 'wood', { thick: 0.3 }); e.low(IN, 0.5, IN + 3, 0.5, RISE * 3); e.block(IN + 3, -0.15, IN + 12, 0.15, 8.86, 0.3, 'iron'); e.block(IN + 0.02, -3.3, IN + 2.98, -3.02, RISE * 3, RISE - 0.3, 'iron');
{ const u = e.at(IN + 2.45, -2.5), v = e.at(IN + 2.45, -3.75); ladder('drawn', [u[0], e.y + RISE * 3, u[1]], [v[0], e.y + RISE * 4, v[1]], e.yaw(180), { first: 'low' }); }
 foe('linked-1', 'linked', ...e.p(IN + 6, 0), e.yaw(270), { carry: e.p(IN + 1.4, -0.8, RISE * 3) }); item('ear-tube', 'ear-tube', ...e.p(IN + 0.6, -0.6, RISE * 3)); item('quilt', 'quilt', ...e.p(IN + 0.6, -1.8, RISE * 3));
foe('scrape-2', 'scraper', ...e.p(-12, 2), e.yaw(90)); prop('p-scrapings', ...e.p(-12.6, 5.1), 200); prop('p-grips', ...e.p(IN + 6, 0, 8.85), e.yaw(0)); sign('look-joint5', ...e.p(3.1, -4.7), e.yaw(0));

// The sill where a flower stood in the last home; here nothing stands on it, and it is wiped.
e.block(-18.1, -2.4, -17.3, 0, 0, 1, 'counter'); e.bare(-16.8, 3.1);
// ───── 6. Nobody lives here any more. All of them together: iron to stand on, a little felt, and one who drives you off it.
const f = build(6); f.soft(-3.4, -1.6, 0, 1.6); f.soft(-12, 2.4, -8.6, 5.4, 'straw'); f.soft(3, -5.4, 6, -2.4); foe('listen-2', 'listener', ...f.p(-18.15, 1), f.yaw(90)); foe('scrape-3', 'scraper', ...f.p(-9, -3), f.yaw(90)); foe('scrape-4', 'scraper', ...f.p(4.6, 3.6), f.yaw(270)); foe('linked-2', 'linked', ...f.p(IN + 6, 0), f.yaw(270), { carry: f.p(IN + 1.5, 4.5, RISE * 3) }); f.block(IN, -0.15, IN + 12, 0.15, 8.86, 0.3, 'iron'); prop('p-grips', ...f.p(IN + 6, 0, 8.85), f.yaw(0)); prop('p-scrapings', ...f.p(-8, -5.1), 70); prop('p-scrapings', ...f.p(5.5, 5.1), 300);
item('first-creak', 'first-creak', ...f.p(-17.4, -4.6)); item('crumbs-3', 'crumb', ...f.p(-13, -5), { count: 8 });

// ───── 7. The broken place (docs/PEOPLE.md, part thirteen). Its other end has gone: where the outer wall opens, there is a floor, and in the floor a hole.
const g = build(7, { flights: 6, outer: [[9.2, 11.8, RISE * 6, 3.4]] }); g.soft(-4, -3, 0, 1); item('crumbs-4', 'crumb', ...g.p(-16, 0), { count: 6 });
{
  // x 267..281, z -2.5..6.5; the hole round 274, 2, 3.2 across; he comes in at the east end, one step for every hand of 0.8 m.
  const top = base(7) + RISE * 6, y = Math.round((top - 0.8) * 1000) / 1000, X = 274, Z = 2, R = 1.6, r = R * Math.tan(Math.PI / 8), IR = { thick: 0.5 };
  pad(280, 2.8, 281.5, 6.2, top, 'iron', IR); slope(277.8, 2.8, 280, 6.2, y, top, 'e', 'ironstairs', IR); block(277.8, 2.3, 281.4, 2.7, y, 0.5, 'iron');
  pad(267, Z + R, 277.8, 6.5, y, 'iron', IR); pad(267, -2.5, 281, Z - R, y, 'iron', IR); pad(267, Z - R, X - R, Z + R, y, 'iron', IR); pad(X + R, Z - R, 277.8, Z + R, y, 'iron', IR); pad(277.8, Z - R, 281, 2.4, y, 'iron', IR);
  for (const [u, v] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) t.floor([[X + u * R, Z + v * r, y], [X + u * R, Z + v * R, y], [X + u * r, Z + v * R, y]], 'iron', IR);
  // A railing round it, all but where one sits down to talk to them.
  low(X - 1.95, Z - 1.95, X + 1.95, Z - 1.95, y); low(X - 1.95, Z + 1.95, X + 1.95, Z + 1.95, y); low(X - 1.95, Z - 1.95, X - 1.95, Z + 1.95, y); low(X + 1.95, Z - 1.95, X + 1.95, Z + 1.95, y, { gaps: [[1.35, 2.55]] });
  low(267, -2.5, 281, -2.5, y); low(267, 6.5, 281.4, 6.5, y); for (const [x, z] of [[267.2, -2.4], [267.2, 6], [280.6, -2.4]]) block(x, z, x + 0.4, z + 0.3, y, 9, 'iron');
  // The fourth is worn as thin as a wrist where one stands before it, and bright.
  for (const [w, h0, h1, look] of [[0.2, 0, 0.9, 'iron'], [0.12, 0.9, 1.15, 'iron'], [0.04, 1.15, 1.95, 'bright'], [0.12, 1.95, 2.2, 'iron'], [0.2, 2.2, 9, 'iron']]) block(272 - w, 6.45 - w * 0.75, 272 + w, 6.45 + w * 0.75, y + h0, h1 - h0, look);
  pad(266.6, -3, 281.2, 7, y + 9.4, 'roof', { thick: 0.4 }); wall(281.3, -2.6, 281.3, 2.6, y, 9, IRON); wall(281.2, 6.2, 281.2, 6.6, y, 9, IRON);
  // The little chain between the two, straight down through the hole on the side of the gap (C), where a short blade reaches it, until it is cut or slips. He reaches it through the gap; and south of the
  // hole the iron is trodden bright and thin: who stands there heavy bends it, and the chain slides off its edge.
  const C = 274.9;  // drawn by chain-link.ts, from six metres below the floor up to the roof
  t.floor([[X - 0.7, Z + 2.25, y + 0.015], [X + 0.62, Z + 2.2, y + 0.015], [X + 0.74, Z + 3.1, y + 0.015], [X - 0.1, Z + 3.4, y + 0.015], [X - 0.76, Z + 3, y + 0.015]], 'bright', { thick: 0.03 });
  // A lip of iron across the gap: the step that goes with a blow would carry him into the hole.
  wall(275.75, 1.2, 275.75, 2.8, y, 0.3, { t: 0.2, look: 'low' });
  t.data.ropes = [{ id: 'chain-cut', at: [C, y, Z], high: 3.5, iron: { ground: 'grinder-chain', blows: 3, slips: 'chain-pulled', at: [X, y, Z + 2.8], r: 1, needs: 3, secs: 4 } }];
  t.person('pair', 'pair', 276.4, y, 1.2, 270); sign('look-thin', 272, y, 5.6, 90); sight([280.4, top + 1.7, 4.4], [C, y + 3.5, Z], 'the one who floats, from the steps'); sight([276.1, y + 1.7, 2.2], [C - 0.4, y - 3, 2.6], 'the one below, from the edge');
  // The room of the inspectors, the hatch to the beam, and a chair that slides.
  pad(258, -2.5, 267, 6.5, y, 'wood', IR); wall(267, -2.5, 267, 6.5, y, 4, { ...IRON, gaps: [[0.4, 3, 3.2]] }); wall(258, 6.5, 267, 6.5, y, 4, IRON); wall(258, -2.5, 267, -2.5, y, 4, IRON); wall(258, -2.5, 258, 6.5, y, 4, { ...IRON, gaps: [[2.8, 6.2, 3.4]] }); low(258, 0.3, 258, 3.7, y); pad(257.6, -2.9, 266.7, 6.9, y + 4.3, 'roof', { thick: 0.3 });
  block(265, 5, 266.4, 6.2, y, 0.8, 'table'); /* Three studs for whoever goes to the end of the rooms (docs/NUMBERS.md 18). */ item('rivet-1', 'rivet', 282.5, 52.6, -5); item('rivet-2', 'rivet', 295, 76.4, -14.5); item('rivet-3', 'rivet', 282.5, 147.8, -5);
item('check-book', 'check-book', 264.2, y, 5.4); sign('look-hatch', 264.6, y, -1.4, 180); block(263.8, -2.2, 265.6, -1.9, y, 3.4, 'iron'); prop('p-hatch', 264.7, y + 0.5, -1.81); prop('p-hatchleaf', 265.32, y + 0.5, -1.84);
  lift('cable', [40, 56, 3.4], [258.9, y, 2], 270, { first: 'high', one: true, to: 'street', when: [2, 3] });
}
// What they stuffed in where iron rubs on iron, right over the heads of those below: rags, work clothes, coats, a quilt, a dress. In the last link there is nothing.
for (const [k, what, tint] of [[2, 'a', '#b5ab95'], [3, 'b', '#8f8b82'], [4, 'b', '#96826c'], [5, 'c', '#cbbfa6'], [6, 'a', '#b5ab95']]) for (const q of [-1, 1]) for (let i = 0; i < 6; i++) {
  const n = (i * 7 + k * 3 + (q > 0 ? 2 : 0)) % 5; if (!n && i % 2) continue; const l = links[k];
  prop('p-pad-' + (n === 1 ? 'a' : what), ...l.p(q * 5.8, -4.9 + i * 1.95 + n * 0.07, 5.08 - n * 0.012), l.yaw(q > 0 ? 90 : 270) + (n - 2) * 5); t.data.props.at(-1).tint = tint;
}
// And three of these joints within reach, at the foot of a wall, where one reads of them: iron along the wall, iron across it (JOINTS in models.ts), and what lies between.
for (const [q, A, d, high, soft] of [[a, 4.4, 1, 1.4, [['a', -0.5, 0.4, 0.86, 12], ['a', 0.5, 0.41, 0.82, -14], ['a', 0, 0.44, 0.9, 3]]], [c, 0.8, 1, 1.9, [['b', 0, 0.42, 1.15, 2], ['b', 0.03, 0.66, 0.98, -4], ['b', -0.02, 0.86, 0.8, 5], ['b', 0.02, 1.03, 0.62, -3]]], [e, 4.4, -1, 1.4, [['c', -0.4, 0.36, 1.25, 8], ['c', 0.42, 0.36, 1.2, -9]]]]) {
  q.block(A - 1.3, d > 0 ? 5.5 : -6, A + 1.3, d > 0 ? 6 : -5.5, 0, high, 'unseen'); for (const [n, u, h, size, yaw] of soft) { prop('p-pad-' + n, ...q.p(A + u, d * 5.62, h), q.yaw(d > 0 ? 180 : 0) + yaw, size); t.data.props.at(-1).tint = { a: ['#e9dcc3', '#d9cbb0', '#f3e9d6'], b: ['#cdc0ab', '#a5a09a', '#bfb3a1', '#e2dacb'], c: ['#fff8ec', '#fff8ec'] }[n][soft.findIndex((s) => s[1] === u)]; }
}
// What one is to hear (sound/README.md): the joint one walks over, dull where somebody has put something in it, shrill in the last one.
for (const q of [a, b, c, d, e, f]) t.data.airs.push({ air: 'joint-padded', at: q.p(3, 0, 1), r: 4 });
t.data.airs.push({ air: 'joint-bare', at: g.p(3, 0, 1), r: 4 }, { air: 'air-gap', at: [274, base(7) + RISE * 6, 2], r: 9 });
t.data.seams = [{ to: 'low', ...line(dx, dy, dz), y1: dy - 56.6 }];
t.data.joins = [{ id: 'chain-porch', to: 'low', at: 'low-porch', ...line(dx, dy, dz), when: [2, 3] }];
t.soffits();
export default t.data;
