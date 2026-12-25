// Pass the Face On, the rules: faces of eight parts, what a villager gets wrong, the fourteen umbrellas. No pictures.

/** Eight numbers from 0 to 5: head, hair, brows, eyes, nose, mouth, ears, the little thing. Neighbours look alike. */
export type Face = number[];
export const PARTS = 8, KINDS = 6;
export const HEAD = 0, HAIR = 1, BROW = 2, EYE = 3, NOSE = 4, MOUTH = 5, EAR = 6, THING = 7;
export function dice(seed: number): () => number { let s = (seed * 2654435761) >>> 0 || 7; return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export const anyFace = (r: () => number): Face => Array.from({ length: PARTS }, () => Math.floor(r() * KINDS));
/** How much two parts are alike: 1, a half for neighbours, nothing beyond. Little things from 6 on are gifts and have no neighbours. */
export const near = (a: number, b: number, part: number): number => a === b ? 1 : (part !== THING || (a < 6 && b < 6)) && Math.abs(a - b) === 1 ? 0.5 : 0;
export const alike = (a: Face, b: Face): number => Math.round(a.reduce((s, v, i) => s + near(v, b[i], i), 0) / PARTS * 1000) / 10;

/** What somebody always gets wrong: the part and how far to which side; `blind` was never looked at. */
export interface Villager { id: string; wrong: [number, number][]; blind: number }
export const VILLAGERS: Villager[] = [
  { id: 'fisher', wrong: [[NOSE, 1], [HEAD, 1]], blind: EAR }, { id: 'baker', wrong: [[HEAD, -1], [MOUTH, 1]], blind: BROW }, { id: 'teacher', wrong: [[MOUTH, 1], [HAIR, -1]], blind: THING }, { id: 'postman', wrong: [[EYE, -1], [BROW, -1]], blind: EAR },
  { id: 'barber', wrong: [[BROW, 1], [NOSE, -1]], blind: MOUTH }, { id: 'child', wrong: [[EYE, 1], [EAR, 1], [NOSE, 1]], blind: HAIR }, { id: 'master', wrong: [[MOUTH, -1], [HAIR, -1], [HEAD, -1]], blind: EYE }, { id: 'florist', wrong: [[EYE, 1], [BROW, -1], [THING, 1]], blind: HEAD },
  { id: 'granny', wrong: [[EAR, 1], [MOUTH, 1], [HAIR, 1]], blind: BROW }, { id: 'painter', wrong: [[BROW, 1], [NOSE, 1], [HEAD, -1]], blind: THING }, { id: 'milkman', wrong: [[NOSE, -1], [EYE, -1], [EAR, -1]], blind: HAIR }, { id: 'snowman', wrong: [[NOSE, 3]], blind: -1 },
];
export const SNOWMAN = 11;
export type Odd = 'side' | 'relay' | 'hat' | 'two' | 'twins' | 'me';
export interface Case { need: number; who: number[]; odd?: Odd; /** Which of the two faces each one speaks of. */ of?: number[] }
export const CASES: Case[] = [
  { need: 68, who: [0, 1] }, { need: 74, who: [0, 2] }, { need: 80, who: [1, 3] }, { need: 81, who: [0, 4] }, { need: 82, who: [2, 5] }, { need: 88, who: [3, 4, 6] }, { need: 88, who: [1, 5, 7], odd: 'side' },
  { need: 86, who: [0, 4] }, { need: 87, who: [8, 0, 4], odd: 'relay' }, { need: 84, who: [9, 2, 6], odd: 'hat' }, { need: 89, who: [10, 5, 7] }, { need: 90, who: [11, 8, 3, 9], odd: 'two', of: [0, 0, 1, 1] }, { need: 90, who: [7, 1, 10], odd: 'twins', of: [0, 1, 0] }, { need: 93, who: [0, 2, 8, 5], odd: 'me' },
];
/** What a witness lays on the table. `dark`: parts that are not to be seen on it; `via`: told on by somebody else. */
export interface Say { who: number; via: number; of: number; face: Face; dark: boolean[]; side: boolean }
export interface Affair { truth: Face[]; says: Say[]; case: Case }
const clip = (v: number): number => Math.max(0, Math.min(KINDS - 1, v));
export function tell(v: Villager, truth: Face, r: () => number): Face {
  const f = [...truth]; for (const [p, d] of v.wrong) if (f[p] < KINDS) f[p] = clip(f[p] + d);
  // Whoever did not look says something, and it is never quite right.
  if (v.blind >= 0) { const t = truth[v.blind]; let k = Math.floor(r() * (KINDS - 1)); if (k >= t) k++; f[v.blind] = Math.min(k, KINDS - 1); } return f;
}
export function affair(c: Case, seed: number, me?: Face, folk: Villager[] = VILLAGERS): Affair {
  const r = dice(seed), a = c.odd === 'me' && me ? [...me] : anyFace(r), truth = [a];
  if (c.odd === 'two') { let b = anyFace(r); while (b.filter((v, i) => Math.abs(v - a[i]) > 1).length < 5) b = anyFace(r); truth.push(b); }
  if (c.odd === 'twins') { const b = [...a], p = Math.floor(r() * PARTS); let q = Math.floor(r() * (PARTS - 1)); if (q >= p) q++; for (const i of [p, q]) b[i] = b[i] > 2 ? b[i] - 2 - Math.floor(r() * 2) : b[i] + 2 + Math.floor(r() * 2); truth.push(b.map(clip)); }
  const says = c.who.map((w, i): Say => {
    const of = c.of?.[i] ?? 0, real = truth[of], dark = new Array<boolean>(PARTS).fill(false), via = c.odd === 'relay' && i === 1 ? c.who[2] : -1; let face = tell(folk[w], real, r);
    if (w === SNOWMAN) { const others = c.who.filter((q, j) => q !== w && (c.of?.[j] ?? 0) === of).map((q) => folk[q].blind); dark.fill(true); for (const p of [...others, NOSE]) dark[p] = false; }
    if (via >= 0) { const b = folk[via].blind; face = tell({ ...folk[via], blind: -1 }, face, r); if (b >= 0) face[b] = Math.floor(r() * KINDS); }
    if (c.odd === 'hat') dark[HAIR] = dark[EAR] = true;
    // From the side there is one eye and one ear: two that differ look like two alike.
    const side = c.odd === 'side' && i === 1; if (side) { if (face[EYE] === 5) face[EYE] = 4; if (face[EAR] === 5) face[EAR] = 4; } return { who: w, via: via, of: of, face: face, dark: dark, side: side };
  });
  return { truth: truth, says: says, case: c };
}
/** The hat of the tenth owner: how wide it is follows the hair, how long its flaps are the ears, each in three steps. */
export const hatOf = (f: Face): [number, number] => [f[HAIR] >> 1, f[EAR] >> 1];

/** What one says about a part, turned back by what one knows of the speaker. */
export function back(v: Villager, part: number, said: number): number { const w = v.wrong.find((q) => q[0] === part); return !w || said >= KINDS ? said : clip(said - w[1]); }
/** An attentive player: knows each habit with the chance `k`, takes the middle of what is left. For check.mjs. */
export function guess(a: Affair, k: number, r: () => number): number {
  const known = VILLAGERS.map((v) => ({ wrong: v.wrong.filter(() => r() < k), blind: r() < k ? v.blind : -1, id: v.id })), out: number[] = [];
  a.truth.forEach((real, t) => {
    const f = real.map((_, p) => {
      const list: number[] = [], best: number[] = [];
      a.says.forEach((s) => {
        if (s.dark[p] || (s.of !== t && a.case.odd !== 'twins')) return; const v = known[s.who], u = s.via >= 0 ? known[s.via] : null; if (v.blind === p || u?.blind === p) return; let x = s.face[p]; if (u) x = back(u, p, x); x = back(v, p, x); (s.of === t ? best : list).push(x);
      });
      if (a.case.odd === 'hat' && (p === HAIR || p === EAR)) return hatOf(real)[p === HAIR ? 0 : 1] * 2 + (r() < 0.5 ? 1 : 0);
      const l = (best.length ? best : list).sort((x, y) => x - y); return l.length ? l[Math.floor((l.length - (r() < 0.5 ? 1 : 0)) / 2)] ?? l[0] : 2;
    }); out.push(alike(f, real));
  });
  return out.reduce((x, y) => x + y, 0) / out.length;
}

// ── Passing round ──
/** After so many hands the score of the whole round, and who changed what. */
export interface Hand { seat: number; face: Face }
export const changes = (a: Face, b: Face): number[] => a.flatMap((v, i) => v === b[i] ? [] : [i]);
/** Counts per friend and part: how often it grew, shrank, stayed. */
export type Habit = [number, number, number][];
export const fresh = (): Habit => Array.from({ length: PARTS }, () => [0, 0, 0]);
export function learn(h: Habit, from: Face, to: Face): void { from.forEach((v, i) => { const d = to[i] - v; h[i][d > 0 ? 0 : d < 0 ? 1 : 2]++; }); }
/** What is worth saying about a friend: the part that went the same way most often, two times at least. */
export function habitOf(h: Habit): { part: number; dir: number; times: number } | null { let best: { part: number; dir: number; times: number } | null = null; h.forEach(([up, down], i) => { const n = Math.max(up, down); if (n >= 2 && n > Math.min(up, down) && (!best || n > best.times)) best = { part: i, dir: up > down ? 1 : -1, times: n }; }); return best; }
/** A friend as a witness: the habits that showed twice or more, three at most. */
export function asWitness(h: Habit, id: string): Villager { const w = h.map(([u, d], i): [number, number, number] => [i, u > d ? 1 : -1, Math.abs(u - d)]).filter((q) => q[2] >= 2).sort((a, b) => b[2] - a[2]).slice(0, 3); return { id: id, wrong: w.map((q): [number, number] => [q[0], q[1]]), blind: -1 }; }
