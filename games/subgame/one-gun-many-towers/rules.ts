/** One Gun, Many Towers: the rules, with no drawing in them. Every move is a small piece of data. */
import type { Line } from './words';

export const W = 12, H = 8, CELLS = W * H, TICK = 1 / 60;
export const FIRST = 0.4, EVERY = 1.1, SPEED = 7, RANGE = 30, FORCE = 10, LIVES = 10, GAP = 3;
export type Face = 'n' | 'e' | 's' | 'w';
export const STEP: Record<Face, [number, number]> = { n: [0, -1], e: [1, 0], s: [0, 1], w: [-1, 0] };

/** What can stand on an empty square. 1 and 2 are the two ways a bend can lean: "/" and "\". */
export const NONE = 0, SLASH = 1, BACKSLASH = 2, HEAVY = 3, FROST = 4, FORK = 5, FIRE = 6, BACK = 7;
export type Kind = 'bend' | 'heavy' | 'frost' | 'fork' | 'fire' | 'back';
export const KINDS: Kind[] = ['bend', 'heavy', 'frost', 'fork', 'fire', 'back'];
export const CODE: Record<Kind, number> = { bend: SLASH, heavy: HEAVY, frost: FROST, fork: FORK, fire: FIRE, back: BACK };
export const kindOf = (code: number): Kind | null => code === NONE ? null : code <= BACKSLASH ? 'bend' : KINDS[code - 2];
export const PRICE: Record<Kind, number> = { bend: 15, heavy: 30, frost: 25, fork: 40, fire: 35, back: 20 };
/** The field on which a tower is seen for the first time. */
export const SINCE: Record<Kind, number> = { bend: 0, heavy: 1, frost: 3, fork: 5, fire: 8, back: 11 };
export const HEAVIER = [8, 4, 2, 1], SPLIT = 0.75, COLD = 0.45, COLD_FOR = 3, BURN = 6, BURN_FOR = 3;

export type Bug = 'w' | 'f' | 's' | 'b' | 'l';
export const BUGS: Record<Bug, { hp: number; speed: number; shell: number; cost: number }> = {
  w: { hp: 14, speed: 1, shell: 0, cost: 1 }, f: { hp: 9, speed: 1.8, shell: 0, cost: 1 }, s: { hp: 18, speed: 0.8, shell: 5, cost: 1 },
  b: { hp: 70, speed: 0.6, shell: 0, cost: 3 }, l: { hp: 220, speed: 0.45, shell: 3, cost: 3 } };

export interface Field { name: Line; times: number; face: Face; grid: string; lanes: [number, number][][]; waves: string[] }
/** "w5@2 f3@1.5": five walkers two seconds apart; the second group starts three seconds later. Lanes are the corners, one after another. */
export const FIELDS: Field[] = [
  { name: ['Field Edge', '畑のへり', '田埂'], times: 1.4, face: 's', grid: '.....G....../............/......####../......#..#../###...#..#../..#...#..###/..#...#...../..#####.....', lanes: [[[0,4],[2,4],[2,7],[6,7],[6,2],[9,2],[9,5],[11,5]]], waves: ['w5@2', 'w7@1.8', 'w9@1.5'] },
  { name: ['Two Turns', '曲がり角ふたつ', '拐两拐'], times: 1.2, face: 's', grid: '........G.../#####...###./....#...#.#./....#####.#./..........##/............/............/............', lanes: [[[0,1],[4,1],[4,3],[8,3],[8,1],[10,1],[10,4],[11,4]]], waves: ['w7@1.6', 'w9@1.4', 'w6@1.4 f3@2.5', 'w10@1.2 f3@2.5'] },
  { name: ['The Mill', '粉ひき小屋', '磨坊'], times: 1.2, face: 's', grid: '....G.####../####..#..#../...#..#..#../...####..###/............/............/............/............', lanes: [[[0,1],[3,1],[3,3],[6,3],[6,0],[9,0],[9,3],[11,3]]], waves: ['w8@1.5', 'f6@1.6', 'w8@1.3 f5@1.5', 'w12@1 f5@1.5'] },
  { name: ['Cold Channel', '冷たい水路', '冷水渠'], times: 1.05, face: 'e', grid: '......###.../......#.#.../......#.#.../...####.#.../...#....#.../####....####/G.........../............', lanes: [[[0,5],[3,5],[3,3],[6,3],[6,0],[8,0],[8,5],[11,5]]], waves: ['s3@2.5 w4@1.5', 'f8@1.3', 's5@2 w6@1.3', 's6@1.8 f6@1.4'] },
  { name: ['Orchard Wall', '果樹園の塀', '果园墙'], times: 1.05, face: 'e', grid: '............/G.........../#####......./....#......./....####..../.......#..../.......#..../.......#####', lanes: [[[0,2],[4,2],[4,4],[7,4],[7,7],[11,7]]], waves: ['w8@1.3', 's6@1.8', 'f10@1.1', 's6@1.6 w8@1.1', 's7@1.6 f6@1.2'] },
  { name: ['Forked Slope', '三つまたの坂', '三岔坡'], times: 1.3, face: 's', grid: '.....G....../............/............/............/#####.#####./....#.#...#./....#.#...#./....###...##', lanes: [[[0,4],[4,4],[4,7],[6,7],[6,4],[10,4],[10,7],[11,7]]], waves: ['b1@1 w5@1.5', 'w14@0.8', 'b2@6 f5@1.4', 'b2@5 w10@1', 'b3@5 s4@1.8'] },
  { name: ['Stony Ground', '石だらけの原', '石头地'], times: 0.8, face: 'n', grid: '......O.O.../####.....O../...#O......./...#......../...#.####.../...#.#..#.O./...###..####/..O.G.......', lanes: [[[0,1],[3,1],[3,6],[5,6],[5,4],[8,4],[8,6],[11,6]]], waves: ['f8@1.2', 'b2@5 w6@1.2', 's8@1.4', 'w12@0.9 f6@1.2', 'b3@4 s6@1.4'] },
  { name: ['Behind the Coop', '鶏小屋のうら', '鸡舍后面'], times: 0.8, face: 's', grid: '..O..G....../####......../...#......O./...#####.###/.......#.#../..O....###../...O......../.O...O......', lanes: [[[0,1],[3,1],[3,3],[7,3],[7,5],[9,5],[9,3],[11,3]]], waves: ['w16@0.7', 's6@1.6 f6@1.3', 'b3@5', 'w12@0.8 s6@1.5', 'b3@4 f10@1'] },
  { name: ['By the Kiln', 'かまどのそば', '炉子边'], times: 1.2, face: 'e', grid: '............/............/............/............/...#####..../...#...#..../####...#..../G......#####', lanes: [[[0,6],[3,6],[3,4],[7,4],[7,7],[11,7]]], waves: ['s8@1.4', 'f12@0.9', 'b3@4 w8@1', 's8@1.2 f8@1.1', 'b4@4 s6@1.4'] },
  { name: ['The Big One', '親分', '领头的'], times: 1, face: 's', grid: '..........G./....####..../....#..#..../#####..#..../.......#..../.......#..../.......#..../.......#####', lanes: [[[0,3],[4,3],[4,1],[7,1],[7,7],[11,7]]], waves: ['w12@0.9', 's8@1.3', 'b3@4 f8@1', 'f14@0.8 w8@1', 'l1@1', 'l1@1 w12@1'] },
  { name: ['In the Fog', '霧の中', '雾里'], times: 1, face: 'n', grid: '.........O../......OO..##/...O...O..#./#####.....#./....#.....#./....#.###.#./....#.#.#.#./.OG.###.###.', lanes: [[[0,3],[4,3],[4,7],[6,7],[6,5],[8,5],[8,7],[10,7],[10,1],[11,1]]], waves: ['s8@1.3 w6@1.2', 'b3@4 f6@1.2', 'w18@0.6', 's10@1.1 f8@1', 'b5@3.5', 'b4@3.5 w14@0.8'] },
  { name: ['Echo Valley', 'こだま谷', '回声谷'], times: 1.15, face: 'e', grid: '..........##/....####..#./....#..#..#./....#..#..#./#####..#..#./.......#..#./.......####./G...........', lanes: [[[0,4],[4,4],[4,1],[7,1],[7,6],[10,6],[10,0],[11,0]]], waves: ['f12@0.9', 'b3@4 s6@1.4', 'w20@0.6', 's12@1', 'b4@3.5 f10@1', 'b5@3 s8@1.2'] },
  { name: ['Two Roads', 'ふたつの道', '两条路'], times: 1.35, face: 'e', grid: '............/....########/G...#...#.../#####...###./....#...#.#./....#####.##/............/............', lanes: [[[0,3],[4,3],[4,1],[8,1],[8,3],[10,3],[10,5],[11,5]],[[0,3],[4,3],[4,5],[8,5],[8,1],[11,1]]], waves: ['w10@1', 's8@1.3', 'f12@0.9', 'b4@3.5 w8@1', 'w18@0.7 s6@1.4', 'b5@3 f8@1.1'] },
  { name: ['Bridge Piers', '橋げた', '桥墩'], times: 0.8, face: 'e', grid: '..O.O..####./.O.....#..#./...#####..##/..####....O./G.##.#.O..../####.####O##/####....#.#./....O.O.###.', lanes: [[[0,5],[2,5],[2,3],[5,3],[5,5],[8,5],[8,7],[10,7],[10,5],[11,5]],[[0,6],[3,6],[3,2],[7,2],[7,0],[10,0],[10,2],[11,2]]], waves: ['f12@0.9', 'w16@0.7', 'b4@3.5 s6@1.4', 's12@1', 'b4@3 f12@0.9', 'l1@1 w10@1'] },
  { name: ['Haystacks', 'わらの山', '麦垛'], times: 0.95, face: 'n', grid: '......###.../......#.#.../......#.####/..#####...../..#........./###........./............/.......G....', lanes: [[[0,5],[2,5],[2,3],[6,3],[6,0],[8,0],[8,2],[11,2]]], waves: ['w18@0.7', 'b4@3.5 f8@1', 's12@1', 'w14@0.8 f10@1', 'b6@3', 'b5@3 s10@1.1'] },
  { name: ['Two Roads, Many Rocks', 'ふたつの道と石', '两条路的石头地'], times: 1, face: 'e', grid: '....########/....#...##../#####.####O./..O.#.#O#.../....#O#.####/..O.###...../G..O......../...O....O...', lanes: [[[0,2],[4,2],[4,0],[8,0],[8,4],[11,4]],[[0,2],[4,2],[4,5],[6,5],[6,2],[9,2],[9,0],[11,0]]], waves: ['w12@0.9', 'f12@0.9', 'b4@3.5 w8@1', 's12@1', 'b5@3 f8@1.1', 'b5@3 w14@0.8'] },
  { name: ['Under the Windmill', '風車の下', '风车底下'], times: 0.6, face: 's', grid: '.G........../###...#####./..#...#...#./..#####...#./..........##/............/............/............', lanes: [[[0,1],[2,1],[2,3],[6,3],[6,1],[10,1],[10,4],[11,4]]], waves: ['s10@1.1', 'b4@3.5 f8@1', 'w22@0.5', 'l1@1 w8@1', 's12@1 f10@1', 'b6@2.8 s8@1.2'] },
  { name: ['The Great Ditch', '大きな溝', '大水沟'], times: 1, face: 'e', grid: '............/...O.....O../G..####...../..O####.O.../...#.##..###/####.#######/.OO..#####../..O..###O...', lanes: [[[0,5],[3,5],[3,3],[5,3],[5,7],[7,7],[7,5],[11,5]],[[0,5],[3,5],[3,2],[6,2],[6,6],[9,6],[9,4],[11,4]]], waves: ['f14@0.8', 'b5@3 w8@1', 's14@0.9', 'l1@1 f8@1.1', 'w24@0.5', 'b6@2.8 w14@0.8'] },
  { name: ['The Village Gate', '村の入り口', '村口'], times: 1.05, face: 'e', grid: '...O..######/####..##.O#./...#..##..#./...#O.##..#./...#####O.#./G..#####..#./.O...#O#..##/....O###O...', lanes: [[[0,1],[3,1],[3,5],[6,5],[6,0],[10,0],[10,6],[11,6]],[[0,1],[3,1],[3,4],[5,4],[5,7],[7,7],[7,0],[11,0]]], waves: ['w16@0.7', 's12@1 f8@1', 'b5@3 s6@1.4', 'l1@1 w12@0.9', 'f18@0.6 w10@1', 'b6@2.8 f12@0.9', 'l1@1 b3@4'] },
  { name: ['The Big Ones Return', '親分、ふたたび', '领头的又来了'], times: 1, face: 'e', grid: '...O.O....##/####..O...#./G..####...#./...####O..#./####..#####./......#.O.#./......#####./...O..OO..##', lanes: [[[0,4],[3,4],[3,2],[6,2],[6,4],[10,4],[10,7],[11,7]],[[0,1],[3,1],[3,3],[6,3],[6,6],[10,6],[10,0],[11,0]]], waves: ['s12@1', 'b5@3 f10@1', 'w24@0.5', 'l1@1 s8@1.2', 'b6@2.8 w12@0.9', 'f20@0.5 s8@1.2', 'l2@12 w14@0.9'] },
];
export const SCREWS = [6, 6, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13, 14, 14];

/** Mending: bought once with screws, kept for good. `after` is how many fields must be won. */
export interface Mend { id: string; after: number; cost: number; force?: number; money?: number }
export const MENDS: Mend[] = [
  { id: 'b1', after: 4, cost: 16, force: 1 }, { id: 'x1', after: 6, cost: 14, money: 15 }, { id: 'b2', after: 7, cost: 14, force: 1 }, { id: 'b3', after: 10, cost: 24, force: 1 },
  { id: 'b4', after: 13, cost: 28, force: 1 }, { id: 'x2', after: 14, cost: 16, money: 15 }, { id: 'b5', after: 16, cost: 24, force: 1 }];
export const COATS = [{ id: 'c1', cost: 10 }, { id: 'c2', cost: 12 }, { id: 'c3', cost: 14 }, { id: 'c4', cost: 14 }], COATS_AFTER = 16;
export const forceWith = (have: readonly string[]): number => MENDS.reduce((a, m) => a + (have.includes(m.id) ? m.force ?? 0 : 0), FORCE);
export const extraWith = (have: readonly string[]): number => MENDS.reduce((a, m) => a + (have.includes(m.id) ? m.money ?? 0 : 0), 0);
/** The third go on a field brings a little more money for each wave, the fifth the most. */
export const helpFor = (goes: number): number => Math.max(0, Math.min(3, goes - 2)) * 45;
export const purse = (wave: number, have: readonly string[], goes: number): number => 45 + 30 * wave + extraWith(have) + helpFor(goes);

// ───────── the ground ─────────

export interface Land { road: Uint8Array; rock: Uint8Array; gun: number; face: Face; lanes: [number, number][][] }
export const at = (x: number, y: number): number => y * W + x;
export function landOf(f: Field, gun?: number, face?: Face): Land {
  const road = new Uint8Array(CELLS), rock = new Uint8Array(CELLS), rows = f.grid.split('/'); let g = 0;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const c = rows[y][x]; if (c === '#') road[at(x, y)] = 1; else if (c === 'O') rock[at(x, y)] = 1; else if (c === 'G') g = at(x, y); }
  const lanes = f.lanes.map((l) => { const o: [number, number][] = [l[0]]; for (let i = 1; i < l.length; i++) { let [x, y] = o[o.length - 1]; const [tx, ty] = l[i]; while (x !== tx || y !== ty) { x += Math.sign(tx - x); y += Math.sign(ty - y); o.push([x, y]); } } return o; });
  return { road: road, rock: rock, gun: gun ?? g, face: face ?? f.face, lanes: lanes };
}
export type Plan = Uint8Array;
export const free = (l: Land, c: number): boolean => !l.road[c] && !l.rock[c] && l.gun !== c;
export const costOf = (p: Plan): number => { let a = 0; for (const c of p) { const k = kindOf(c); if (k) a += PRICE[k]; } return a; };

// ───────── one shot ─────────

export interface Ball {
  id: number; x: number; y: number; dx: number; dy: number; force: number; left: number; to: number;
  ice: boolean; fire: boolean; heavy: number; used: number[]; hit: number[];
}
export type Did = { t: 'shot' } | { t: 'tower'; kind: Kind; cell: number; ball: number } | { t: 'hit'; bug: number; lost: number; x: number; y: number }
  | { t: 'seed'; bug: number; kind: Bug; x: number; y: number } | { t: 'through'; bug: number; kind: Bug; lane: number } | { t: 'rock'; cell: number } | { t: 'gone'; x: number; y: number } | { t: 'out' };

const load = (l: Land, force: number, id: number): Ball => { const [dx, dy] = STEP[l.face]; return { id: id, x: l.gun % W, y: Math.floor(l.gun / W), dx: dx, dy: dy, force: force, left: RANGE, to: 1, ice: false, fire: false, heavy: 0, used: [], hit: [] }; };
/** The ball has come to the middle of a square. Gives false when it ends there; may push a second ball. */
function arrive(l: Land, p: Plan, b: Ball, balls: Ball[], next: () => number, did?: (d: Did) => void): boolean {
  b.x = Math.round(b.x); b.y = Math.round(b.y); b.to = 1; const c = at(b.x, b.y);
  if (b.x < 0 || b.y < 0 || b.x >= W || b.y >= H) { did?.({ t: 'out' }); return false; }
  if (l.rock[c]) { did?.({ t: 'rock', cell: c }); return false; }
  const code = p[c]; if (!code) return true; const kind = kindOf(code)!;
  // A bend works once for every direction the ball comes from.
  if (kind === 'bend') { const key = c * 10 + (b.dx > 0 ? 1 : b.dx < 0 ? 2 : b.dy > 0 ? 3 : 4); if (b.used.includes(key)) return true; b.used.push(key); const { dx, dy } = b; if (code === SLASH) { b.dx = -dy; b.dy = -dx; } else { b.dx = dy; b.dy = dx; } did?.({ t: 'tower', kind: kind, cell: c, ball: b.id }); return true; }
  const key = c * 10; if (b.used.includes(key)) { if (kind === 'back') { did?.({ t: 'gone', x: b.x, y: b.y }); return false; } return true; } b.used.push(key); did?.({ t: 'tower', kind: kind, cell: c, ball: b.id });
  if (kind === 'heavy') { b.force += HEAVIER[Math.min(b.heavy, 3)]; b.heavy++; } else if (kind === 'frost') b.ice = true; else if (kind === 'fire') b.fire = true;
  else if (kind === 'back') { b.dx = -b.dx; b.dy = -b.dy; }
  else { b.force *= SPLIT; b.left = RANGE; const { dx, dy } = b, o: Ball = { ...b, id: next(), used: [...b.used], hit: [...b.hit], dx: -dy || 0, dy: dx || 0 }; b.dx = dy || 0; b.dy = -dx || 0; balls.push(o); }
  return true;
}
export interface Leg { from: [number, number]; to: [number, number]; ice: boolean; fire: boolean; force: number }
/** Where a shot goes with nobody on the road: every step, and how many squares of road lie under it. */
export function trace(l: Land, p: Plan, force: number): { legs: Leg[]; road: number } {
  let n = 0, road = 0; const balls = [load(l, force, 0)], legs: Leg[] = [];
  for (let i = 0; i < balls.length; i++) {
    const b = balls[i];
    while (b.left > 0) {
      const from: [number, number] = [b.x, b.y]; b.x += b.dx; b.y += b.dy; b.left--; legs.push({ from: from, to: [b.x, b.y], ice: b.ice, fire: b.fire, force: b.force });
      if (b.x >= 0 && b.y >= 0 && b.x < W && b.y < H && l.road[at(b.x, b.y)]) road++; if (!arrive(l, p, b, balls, () => ++n)) break;
    }
  }
  return { legs: legs, road: road };
}

// ───────── a wave ─────────

export interface Walker { id: number; kind: Bug; lane: number; s: number; hp: number; max: number; cold: number; burn: number; x: number; y: number }
export interface Wave { t: number; shots: number; bugs: Walker[]; balls: Ball[]; due: { at: number; kind: Bug; lane: number }[]; ids: number; lost: number; through: number; over: boolean; reach: number }
export const roster = (text: string): { kind: Bug; n: number; gap: number }[] => text.split(' ').map((g) => { const m = /^(\w)(\d+)@([\d.]+)$/.exec(g)!; return { kind: m[1] as Bug, n: +m[2], gap: +m[3] }; });
export function wave(f: Field, n: number): Wave {
  const due: Wave['due'] = []; roster(f.waves[n]).forEach((g, i) => { for (let k = 0; k < g.n; k++) due.push({ at: i * GAP + k * g.gap, kind: g.kind, lane: k % f.lanes.length }); });
  return { t: 0, shots: 0, bugs: [], balls: [], due: due.sort((a, b) => a.at - b.at), ids: 0, lost: 0, through: 0, over: false, reach: 0 };
}
/** One sixtieth of a second. */
export function tick(l: Land, p: Plan, v: Wave, force: number, times: number, did?: (d: Did) => void): void {
  if (v.over) return; const next = (): number => ++v.ids; v.t += TICK;
  while (v.due.length && v.due[0].at <= v.t) { const d = v.due.shift()!, hp = BUGS[d.kind].hp * times, [x, y] = l.lanes[d.lane][0]; v.bugs.push({ id: next(), kind: d.kind, lane: d.lane, s: 0, hp: hp, max: hp, cold: 0, burn: 0, x: x, y: y }); }
  if (v.t >= FIRST + v.shots * EVERY) { v.shots++; v.balls.push(load(l, force, next())); did?.({ t: 'shot' }); }
  let dead = false;
  for (const b of v.bugs) {
    const lane = l.lanes[b.lane]; b.s += BUGS[b.kind].speed * (b.cold > 0 ? COLD : 1) * TICK; if (b.cold > 0) b.cold -= TICK;
    if (b.burn > 0) { b.burn -= TICK; b.hp -= BURN * TICK; if (b.hp <= 0) { dead = true; did?.({ t: 'seed', bug: b.id, kind: b.kind, x: b.x, y: b.y }); continue; } }
    if (b.s >= lane.length - 0.5) { v.lost += BUGS[b.kind].cost; v.through++; b.hp = 0; dead = true; did?.({ t: 'through', bug: b.id, kind: b.kind, lane: b.lane }); continue; }
    const i = Math.min(lane.length - 1, Math.floor(b.s)), j = Math.min(lane.length - 1, i + 1), k = b.s - i; b.x = lane[i][0] + (lane[j][0] - lane[i][0]) * k; b.y = lane[i][1] + (lane[j][1] - lane[i][1]) * k; if (i === j) b.x += k; v.reach = Math.max(v.reach, b.s / lane.length);
  }
  if (dead) { v.bugs = v.bugs.filter((b) => b.hp > 0); dead = false; }
  const step = SPEED * TICK; let gone = false;
  for (let i = 0; i < v.balls.length; i++) {
    const b = v.balls[i]; let go = step;
    while (go > 0 && b.force > 0) { const d = Math.min(go, b.to); b.x += b.dx * d; b.y += b.dy * d; b.to -= d; b.left -= d; go -= d; if (b.to <= 1e-6) { if (!arrive(l, p, b, v.balls, next, did)) { b.force = 0; break; } } if (b.left <= 1e-6) { did?.({ t: 'gone', x: b.x, y: b.y }); b.force = 0; } }
    // Half a square each way counts as "over it". The same one is not hit twice in one pass.
    if (b.force > 0) for (const w of v.bugs) {
      const dx = Math.abs(w.x - b.x), dy = Math.abs(w.y - b.y), near = dx < 0.5 && dy < 0.5; if (!near) { if (b.hit.length && (dx >= 1 || dy >= 1)) { const k = b.hit.indexOf(w.id); if (k >= 0) b.hit.splice(k, 1); } continue; }
      if (w.hp <= 0 || b.hit.includes(w.id)) continue; const shell = BUGS[w.kind].shell, lost = Math.min(w.hp, Math.max(1, b.force - shell)); w.hp -= lost; b.force -= lost + shell; b.hit.push(w.id); if (b.ice) w.cold = COLD_FOR; if (b.fire) w.burn = BURN_FOR; did?.({ t: 'hit', bug: w.id, lost: lost, x: w.x, y: w.y });
      if (w.hp <= 1e-6) { w.hp = 0; dead = true; did?.({ t: 'seed', bug: w.id, kind: w.kind, x: w.x, y: w.y }); } if (b.force <= 1e-6) { b.force = 0; did?.({ t: 'gone', x: b.x, y: b.y }); break; }
    }
    if (b.force <= 0) gone = true;
  }
  if (dead) v.bugs = v.bugs.filter((b) => b.hp > 0); if (gone) v.balls = v.balls.filter((b) => b.force > 0);
  if (!v.due.length && !v.bugs.length) v.over = true;
}
/** The whole wave at once: how many lives it costs, and how far the furthest one got. */
export function play(l: Land, p: Plan, f: Field, n: number, force: number): { lost: number; through: number; reach: number } { const v = wave(f, n); while (!v.over && v.t < 240) tick(l, p, v, force, f.times); return { lost: v.lost, through: v.through, reach: v.reach }; }
