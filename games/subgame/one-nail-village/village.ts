// The rules of the village, without a picture: what hangs where, who is where at which time of day, how far every beam leans.
// check.mjs runs the same rules with stand-ins and proves the twelve villages of other people.

export type Kind = 'hut' | 'bread' | 'water' | 'garden' | 'hen' | 'tailor' | 'tea' | 'school' | 'post' | 'bell' | 'mill' | 'bath' | 'stage' | 'light';
/** Weight in jin, price in coppers, coppers a day. */
export const HOUSE: Record<Kind, { w: number; price: number; earn: number }> = {
  hut: { w: 4, price: 30, earn: 0 }, bread: { w: 6, price: 60, earn: 18 }, water: { w: 5, price: 40, earn: 12 }, garden: { w: 5, price: 50, earn: 14 }, hen: { w: 3, price: 45, earn: 12 }, tailor: { w: 5, price: 80, earn: 24 }, tea: { w: 7, price: 110, earn: 34 },
  school: { w: 8, price: 130, earn: 20 }, post: { w: 5, price: 150, earn: 36 }, bell: { w: 9, price: 160, earn: 30 }, mill: { w: 10, price: 220, earn: 60 }, bath: { w: 11, price: 260, earn: 74 }, stage: { w: 12, price: 300, earn: 90 }, light: { w: 14, price: 400, earn: 100 },
};
export const KINDS = Object.keys(HOUSE) as Kind[];
/** Things are named by kind and number: 'hut3', 'bread', 'garden2'; a stone is 's2-1' (weight 2, first of them), a charm 'c07'. */
export const kindOf = (id: string): Kind => id.replace(/\d+$/, '') as Kind;
export const isStone = (id: string): boolean => /^s\d-/.test(id);
export const isCharm = (id: string): boolean => /^c\d\d$/.test(id);
export const stoneWeight = (id: string): number => Number(id[1]);
export const charmWeight = (id: string): number => (Number(id.slice(1)) % 3 === 0 ? 1 : 0.5);
export const STONES: Record<number, number> = { 1: 5, 2: 8, 3: 10 };

export type Folk = 'bun' | 'jing' | 'qing' | 'gugu' | 'xian' | 're' | 'si' | 'sir' | 'bean' | 'xin' | 'zhong' | 'feng' | 'wu' | 'xiao' | 'cai' | 'lan' | 'keeper' | 'wei';
/** Weight with what they carry, and where they are in the morning, at noon and on an ordinary evening; 0 is at home. */
export const FOLK: Record<Folk, { w: number; day: [string | 0, string | 0, string | 0] }> = {
  bun: { w: 2, day: ['bread', 'bread', 0] }, jing: { w: 1, day: ['water', 'bread', 0] }, qing: { w: 1, day: ['garden', 'garden', 0] }, gugu: { w: 1, day: ['hen', 'garden', 0] }, xian: { w: 1, day: ['tailor', 'tailor', 0] }, re: { w: 2, day: ['tea', 'tea', 'tea'] }, si: { w: 1, day: ['bread', 'tea', 0] },
  sir: { w: 1, day: ['school', 'school', 0] }, bean: { w: 1, day: ['school', 'garden', 0] }, xin: { w: 1, day: ['post', 'tea', 0] }, zhong: { w: 1, day: ['bell', 'bell', 0] }, feng: { w: 3, day: ['mill', 'mill', 'tea'] }, wu: { w: 3, day: ['bath', 'bath', 'bath'] }, xiao: { w: 4, day: ['stage', 'stage', 'stage'] },
  cai: { w: 3, day: ['post', 'stage', 'stage'] }, lan: { w: 1, day: ['garden2', 'hen2', 'stage'] }, keeper: { w: 1, day: ['light', 'light', 'light'] }, wei: { w: 3, day: ['light', 'post', 0] },
};
export const FOLKS = Object.keys(FOLK) as Folk[];
/** Everybody who has an evening free goes to the teahouse, once there is one. */
const EVENING = new Set<Folk>(['bun', 'jing', 'qing', 'gugu', 'xian', 'si', 'sir', 'bean', 'xin', 'zhong']);

/** What every step brings: houses, people, and what else the bridge offers for the first time. */
export interface Step { houses: string[]; folk: Folk[]; beam?: boolean; nail?: boolean; guest?: number }
export const STEPS: readonly Step[] = [
  { houses: ['hut1', 'bread'], folk: ['bun'] }, { houses: ['water', 'hut2'], folk: ['jing'], nail: true }, { houses: ['garden'], folk: ['qing'], beam: true, nail: true }, { houses: ['hen', 'hut3'], folk: ['gugu'], nail: true, guest: 10 },
  { houses: ['tailor'], folk: ['xian'] }, { houses: ['tea', 'hut4'], folk: ['re', 'si'], beam: true, nail: true }, { houses: ['school'], folk: ['sir', 'bean'], nail: true }, { houses: ['post', 'hut5'], folk: ['xin'] },
  { houses: ['bell'], folk: ['zhong'], beam: true, nail: true, guest: 21 }, { houses: ['mill', 'hut6'], folk: ['feng'], nail: true }, { houses: ['bath'], folk: ['wu'], beam: true, nail: true }, { houses: ['stage', 'hut7'], folk: ['xiao', 'cai'], nail: true, guest: 32 },
  { houses: ['garden2', 'hen2'], folk: ['lan'], beam: true }, { houses: ['light'], folk: ['keeper', 'wei'] },
];
export const NAIL = [20, 30, 42, 56, 72, 90, 110, 132, 156, 196], NAIL_PRICE = [0, 40, 60, 110, 180, 270, 390, 540, 720, 940], BEAM_PRICE = [0, 60, 110, 180, 270, 380];
export const START = 150, OVER = 12, SLIP = 20, FINE = 5;

export interface Spot { beam: number; hook: number }
/** Hooks run from -2 to 2; `cols[beam][hook + 2]` lists what hangs there from top to bottom. */
export interface Town { cols: string[][][]; /** The hook of the main beam that carries beam k; [0] is unused. */ where: number[]; home: Partial<Record<Folk, number>>; /** One charm per hook, 'beam:hook'. */ charm: Record<string, string> }
export interface Day { rain?: boolean; snow?: boolean; wind?: boolean; show?: boolean; /** Weight of a basket of guests on the outermost right hook, morning and noon. */ guest?: number; /** The time of day at which the bell was rung: everybody stays through the next. */ rung?: number }
export const empty = (beams = 1): Town => ({ cols: Array.from({ length: beams }, () => [[], [], [], [], []]), where: [0, -2, 2, -1, 1, 0].slice(0, beams), home: {}, charm: {} });
export const copy = (t: Town): Town => ({ cols: t.cols.map((b) => b.map((c) => [...c])), where: [...t.where], home: { ...t.home }, charm: { ...t.charm } });
export const hung = (t: Town): string[] => t.cols.flat(2);
export function find(t: Town, id: string): { beam: number; hook: number; at: number } | null { for (let b = 0; b < t.cols.length; b++) for (let h = 0; h < 5; h++) { const at = t.cols[b][h].indexOf(id); if (at >= 0) return { beam: b, hook: h - 2, at }; } return null; }
export const beamAt = (t: Town, hook: number): number => t.where.findIndex((w, k) => k > 0 && w === hook);
/** Three things under one hook; on the main beam two, because a small beam may hang below them. */
export const room = (t: Town, beam: number, hook: number): boolean => t.cols[beam][hook + 2].length < (beam === 0 ? 2 : 3);
export function take(t: Town, id: string): void { for (const b of t.cols) for (const c of b) { const i = c.indexOf(id); if (i >= 0) c.splice(i, 1); } for (const k in t.charm) if (t.charm[k] === id) delete t.charm[k]; }

/** Where somebody is at a time of day: 0 morning, 1 noon, 2 evening, 3 night. */
export function whereabouts(t: Town, f: Folk, p: number, day: Day): string | null {
  if (day.rung !== undefined && p === day.rung + 1) return whereabouts(t, f, p - 1, { ...day, rung: undefined });
  const home = t.home[f] ? 'hut' + t.home[f] : null; if (p === 3) return home;
  let to: string | 0 = FOLK[f].day[p]; if (p === 2) { if (day.show && find(t, 'stage')) to = 'stage'; else if (!to && EVENING.has(f) && find(t, 'tea')) to = 'tea'; }
  return to && find(t, to) ? to : home;
}
export function weight(id: string, p: number, day: Day): number {
  if (isStone(id)) return stoneWeight(id); if (isCharm(id)) return charmWeight(id);
  const k = kindOf(id); return HOUSE[k].w + (k === 'bath' && p === 0 ? 4 : 0) + (k === 'water' && p === 1 && day.rain ? 2 : 0) + (day.snow && (p === 0 || p === 3) && k !== 'garden' && k !== 'water' ? 0.5 : 0);
}
export interface Lean { /** Degrees, right side down is positive, one per beam. */ tilt: number[]; left: number[]; right: number[]; total: number[]; /** Weight of every thing with the people in it. */ at: Record<string, number> }
export function lean(t: Town, p: number, day: Day = {}): Lean {
  const at: Record<string, number> = {}, n = t.cols.length, left = new Array(n).fill(0), right = new Array(n).fill(0), total = new Array(n).fill(2), add = (b: number, h: number, w: number): void => { total[b] += w; if (h < 0) left[b] -= w * h; else right[b] += w * h; };
  for (const id of hung(t)) at[id] = weight(id, p, day);
  for (const f of FOLKS) { const w = t.home[f] === undefined ? null : whereabouts(t, f, p, day); if (w && w in at) at[w] += FOLK[f].w; }
  for (let b = n - 1; b >= 0; b--) { for (let h = -2; h <= 2; h++) { for (const id of t.cols[b][h + 2]) add(b, h, at[id]); const c = t.charm[`${b}:${h}`]; if (c) add(b, h, charmWeight(c)); } if (b > 0) add(0, t.where[b], total[b]); }
  // The guests' basket has a rope of its own: it leans the beam but does not pull at the nail.
  const own = total[0]; if (day.guest && p < 2) add(0, 2, day.guest);
  const tilt = total.map((w, b) => (50 * (right[b] - left[b])) / (w + 10)); total[0] = own;
  return { tilt, left, right, total, at };
}
export const worst = (l: Lean): number => Math.max(...l.tilt.map(Math.abs));
export const dayLean = (t: Town, day: Day = {}): number[] => [0, 1, 2, 3].map((p) => worst(lean(t, p, day)));
/** The heaviest moment of an ordinary day; snow and guests do not count. */
export const load = (t: Town): number => Math.max(...[0, 1, 2, 3].map((p) => lean(t, p, { rain: true }).total[0]));

/** What a house brings on this day. `lean` is the worst of its own beam, `all` the worst of the whole village. */
export function earns(t: Town, id: string, day: Day): number {
  const k = kindOf(id), s = find(t, id); if (!s) return 0; const col = t.cols[s.beam][s.hook + 2]; let e = HOUSE[k].earn;
  if (k === 'garden' && s.at > 0) return 0;
  if (k === 'bread' && s.at > 0 && kindOf(col[s.at - 1]) === 'hut') e += 6;
  if (k === 'hen' && [-1, 1].some((d) => (t.cols[s.beam][s.hook + 2 + d] ?? []).some((q) => kindOf(q) === 'hut'))) e += 5;
  if (k === 'tailor' && [0, 1, 2].some((p) => Math.abs(lean(t, p, day).tilt[s.beam]) > FINE)) return 0;
  if (k === 'post' && Math.abs(s.hook) === 2) e /= 2;
  if (k === 'mill' && day.wind) e *= 1.5;
  if (k === 'stage' && !day.show) e *= 0.6;
  return Math.round(e);
}
export const share = (w: number): number => (w <= FINE ? 1 : w <= OVER ? 0.8 : 0.5);
export const people = (t: Town): number => FOLKS.filter((f) => t.home[f] !== undefined).length;
export function income(t: Town, day: Day, lost: string[] = []): number { const w = Math.max(...dayLean(t, day)); let e = people(t) * 6; for (const id of hung(t)) if (!isStone(id) && !lost.includes(id)) e += earns(t, id, day); return Math.round(e * share(w)) + (w <= FINE ? 10 : 0); }
/** The house that slides into the net when a beam leans too far at this time of day. */
export function slipping(t: Town, p: number, day: Day): string | null {
  const l = lean(t, p, day); for (let b = t.cols.length - 1; b >= 0; b--) if (Math.abs(l.tilt[b]) > SLIP) { const s = Math.sign(l.tilt[b]); for (const h of [2 * s, s]) { const c = t.cols[b][h + 2]; if (c.length) return c[c.length - 1]; } } return null;
}

/** Every resident's wish: true when the village as it hangs fulfils it on an ordinary day. */
export function wish(t: Town, f: Folk, days: { quiet: number } = { quiet: 0 }): boolean {
  const at = (id: string) => find(t, id), hut = at('hut' + t.home[f]), same = (a: string, b: string): boolean => { const p = at(a), q = at(b); return !!p && !!q && p.beam === q.beam; }, gap = (a: string, b: string): number => Math.abs((at(a)?.hook ?? 0) - (at(b)?.hook ?? 0)), out = (id: string): boolean => Math.abs(at(id)?.hook ?? 0) === 2, all = (...ids: string[]): boolean => ids.every((i) => at(i));
  switch (f) {
    case 'bun': return all('bread') && out('bread');
    case 'jing': { const w = at('water'); return !!w && w.beam > 0 && w.at === t.cols[w.beam][w.hook + 2].length - 1; }
    case 'qing': return all('garden', 'hen') && (!same('garden', 'hen') || gap('garden', 'hen') >= 2);
    case 'gugu': { const h = at('hen'); return !!h && !!hut && h.beam === hut.beam && Math.abs(h.hook - hut.hook) <= 1; }
    case 'xian': { const s = at('tailor'); return !!s && [0, 1, 2, 3].every((p) => Math.abs(lean(t, p, {}).tilt[s.beam]) <= 3); }
    case 're': { const s = at('tea'); return !!s && [-1, 1].every((d) => (t.cols[s.beam][s.hook + 2 + d] ?? []).some((q) => kindOf(q) === 'hut')); }
    case 'si': return all('tea', 'bread') && !same('tea', 'bread');
    case 'sir': return all('school', 'mill') && !same('school', 'mill');
    case 'bean': return !!hut && Math.abs(hut.hook) === 2;
    case 'xin': { const s = at('post'); return !!s && s.beam === 0 && s.hook === 0; }
    case 'zhong': return all('bell') && days.quiet >= 3;
    case 'feng': return all('mill') && out('mill');
    case 'wu': return all('bath', 'water') && !same('bath', 'water');
    case 'xiao': { const a = at('stage'), b = at('tea'); return !!a && !!b && a.beam === b.beam && a.hook === -b.hook && a.hook !== 0; }
    case 'cai': return all('stage') && worst(lean(t, 2, { show: true })) <= 8;
    case 'lan': { const a = at('garden'), b = at('garden2'); return !!a && !!b && a.beam > 0 && a.beam === b.beam && Math.abs(a.hook - b.hook) >= 2; }
    case 'keeper': return at('light')?.at === 0;
    case 'wei': { const s = at('light'); return !!s && !!hut && s.beam !== hut.beam; }
  }
}

/** A move that a hand can make; used by the stand-ins of check.mjs and by nobody else. */
export function shuffle(t: Town, r: () => number): Town {
  const q = copy(t), things = hung(q), n = q.cols.length, u = r();
  if (u < 0.12 && n > 1) { const k = 1 + Math.floor(r() * (n - 1)), to = Math.floor(r() * 5) - 2, other = beamAt(q, to); if (other > 0) q.where[other] = q.where[k]; q.where[k] = to; return q; }
  if (u < 0.3) { const f = FOLKS.filter((x) => q.home[x] !== undefined), a = f[Math.floor(r() * f.length)], b = f[Math.floor(r() * f.length)]; if (!a) return t; const huts = things.filter((x) => kindOf(x) === 'hut').map((x) => Number(x.slice(3))), to = huts[Math.floor(r() * huts.length)]; if (to && f.filter((x) => q.home[x] === to).length < 3) q.home[a] = to; else [q.home[a], q.home[b]] = [q.home[b], q.home[a]]; return q; }
  const id = things[Math.floor(r() * things.length)]; if (!id) return t;
  if (u < 0.55) { const o = things[Math.floor(r() * things.length)], a = find(q, id)!, b = find(q, o)!; q.cols[a.beam][a.hook + 2][a.at] = o; q.cols[b.beam][b.hook + 2][b.at] = id; return q; }
  take(q, id); const b = Math.floor(r() * n), h = Math.floor(r() * 5) - 2; if (!room(q, b, h)) return t; const c = q.cols[b][h + 2]; c.splice(Math.floor(r() * (c.length + 1)), 0, id); return q;
}

/** A village as a short line of letters, to be sent to a friend. */
const CODE = [...['bread', 'water', 'garden', 'garden2', 'hen', 'hen2', 'tailor', 'tea', 'school', 'post', 'bell', 'mill', 'bath', 'stage', 'light'], ...[1, 2, 3, 4, 5, 6, 7].map((i) => 'hut' + i)], AZ = 'abcdefghijklmnopqrstuvwxyz';
export function pack(t: Town): string {
  let stone = 0; void stone; const cols = t.cols.map((b, k) => (k ? 'ABCDE'[t.where[k] + 2] : '') + b.map((c) => c.map((id) => (isStone(id) ? stoneWeight(id) : AZ[CODE.indexOf(id)] ?? '')).join('')).join('.')).join('-');
  return `V1${cols}_${FOLKS.map((f) => t.home[f] ?? 0).join('')}`;
}
export function unpack(s: string): Town | null {
  const m = /^V1([A-Ea-z1-3.\-]+)_([0-7]{18})$/.exec(s.trim()); if (!m) return null; const beams = m[1].split('-'); if (beams.length > 6) return null; const t = empty(beams.length), seen = new Set<string>(); let n = 0;
  for (let k = 0; k < beams.length; k++) { let b = beams[k]; if (k) { const w = 'ABCDE'.indexOf(b[0]); if (w < 0) return null; t.where[k] = w - 2; b = b.slice(1); } const cols = b.split('.'); if (cols.length !== 5) return null; for (let h = 0; h < 5; h++) for (const ch of cols[h]) { const id = /\d/.test(ch) ? `s${ch}-${++n}` : CODE[AZ.indexOf(ch)]; if (!id || seen.has(id) || t.cols[k][h].length >= (k ? 3 : 2)) return null; seen.add(id); t.cols[k][h].push(id); } }
  if (new Set(t.where.slice(1)).size !== t.where.length - 1) return null;
  FOLKS.forEach((f, i) => { const h = Number(m[2][i]); if (h && seen.has('hut' + h)) t.home[f] = h; }); return t;
}

/** Weather by the day, the same for everybody: two days in five, once the village is old enough to know it. */
export function weather(n: number, step: number, showFrom: number): Day {
  const r = ((Math.imul(n + 11, 2654435761) >>> 0) % 1000) / 1000, slot = n % 5, d: Day = {}; if (slot === 1 || slot === 3) { const kinds = step >= 12 ? ['rain', 'wind', 'snow'] : step >= 9 ? ['rain', 'wind'] : step >= 6 ? ['rain'] : []; const k = kinds[Math.floor(r * kinds.length)]; if (k) (d as Record<string, boolean>)[k] = true; }
  if (showFrom >= 0 && n >= showFrom && (n - showFrom) % 3 === 1) d.show = true; return d;
}
