// The rules without any drawing: charts, what a sailor sees and says, how a boat moves, and which squares still fit.
// Every step a player can take is a small piece of data (Act). check.mjs plays with the same rules.

export type Dir = 'n' | 's' | 'e' | 'w';
export type Who = 'tide' | 'twins' | 'wave' | 'small' | 'reef' | 'mate' | 'sail' | 'cargo' | 'father' | 'guest';
/** What a sailor gets wrong, always in the same way. 'like' tells what a thing looks like, 'few' knows eight words, 'both' answers for the other side too. */
export type Quirk = 'depth' | 'ew' | 'dist' | 'like' | 'few' | 'both';
export const FIXES: Quirk[] = ['depth', 'ew', 'dist', 'like'];
export type Ask = Dir | 'depth' | 'bell';
export type Act = { ship: number; ask: Ask; tea?: boolean; pair?: boolean } | { ship: number; go: Dir; n: number; calm?: boolean };
export interface Seen { dir: Dir; what: string; far: number }
export interface Said { see?: Seen[]; depth?: 'deep' | 'mid' | 'low'; bell?: boolean; go?: 'ok' | 'land' | 'rock' | 'home'; light?: boolean }
export interface Entry { act: Act; said: Said }
export interface Ship { who: Who; name: number; quirks: Quirk[]; at: number; hull: number; state: 'sea' | 'home' | 'down'; log: Entry[]; fix: Quirk[] }
export interface Chart { w: number; h: number; cells: string[]; port: number; swell: boolean }
export interface Night { n: number; chart: Chart; ships: Ship[]; candle: number; left: number; seed: number; lamp: boolean; horns: number; tea: number; tide: number; mic: boolean; lines: number }
export interface Plan { crew: Who[]; rows: string; starts: string[]; swell: boolean; ticks: number; coin: number }
export type Tool = 'horn' | 'lamp' | 'tea' | 'tide' | 'mic';
export const TOOLS: [Tool, number][] = [['horn', 5], ['lamp', 6], ['tea', 6], ['tide', 7], ['mic', 8]];

export const QUIRKS: Record<Who, Quirk[]> = { tide: ['depth'], twins: ['both'], wave: [], small: [], reef: ['dist'], mate: ['like'], sail: ['ew'], cargo: ['few'], father: [], guest: [] };
const N = (crew: string, rows: string, starts: string, swell: number, ticks: number, coin = 3): Plan => ({ crew: crew.split(',') as Who[], rows: rows, starts: starts.split(' '), swell: !!swell, ticks: ticks, coin: coin });
export const NIGHTS: Plan[] = [
  N('tide', '~..~##/~.-钟-./.-~.#./-.-.../.-~~-塔/石..~P.', 'F3 C1 C4', 0, 8, 2),
  N('tide', '.-##../-.~-.#/.钟.鸟../.~---#/.~.-~~/P.石塔~~', 'E2 F6 A1', 0, 9),
  N('twins', '.~.~~#./~~~----/~~-钟~#./#~-.#.石/#.~-..-/鸟-~.#.~/.~.~塔-P', 'B2 E2 A7', 0, 10),
  N('reef', '~#石..~-/.#.~~~./.~~~~.-/-~.-塔-./..v#-../.-..#.^/P#.钟鸟..', 'F3 G5 C2', 0, 8, 2),
  N('reef', '~-~.#.-#/~~>-~~#钟/--~~~#-./~-.~~.#./#.塔-石-~~/~.-.-..#/#.~.~..~/~.P鸟#.~v', 'A1 H3 G1', 1, 10, 2),
  N('tide', '.~>#.~.-/-^.~..../钟~.-#.-./~#~.-.##/屋.~#^~--/~-~.~塔.#/~.#石~~-鸟/P~#-~.钟~', 'H2 D2 H5', 0, 12, 2),
  N('mate', '~~.--.~#/##...~~./..#.#~v-/<~..屋~~~/-塔.##~../.~#钟<#.~/.#..~.~鸟/#..-~石P-', 'B3 A1 A5', 1, 13, 2),
  N('twins', '~~.v石~.~./..钟-~.#~./..-#~.##>/-.~.#..##/.#~#鸟~#-#/#~v~钟..~~/.~~<-#屋--/-~.塔-~-~./~P..-~.~~', 'H2 D2 G4', 1, 19),
  N('tide,reef', '..#~#-.~-/>->-...#./-.#~##..~/~~-...~../.v~石钟##.#/....鸟---#/.--~#.-.</#~-屋<.#塔-/.-钟.P~##~', 'B4+G6 C8+H3 A6+I9', 0, 19),
  N('sail', '鸟<-..--~#/-~>~.~~<./..-.-#~##/..#~~.#../-.~^石~-.屋/.#塔..#-../~#-v塔-~-./#-###-..~/#..钟P.#~v', 'B3 E6 D4', 1, 14, 2),
  N('sail,mate', '#-~~.~#-.#/#-..-塔~.~~/-.塔#.~.~>./.#钟#^.#-.#/--#鸟~.#~~-/##石-屋..-v~/.~-.~钟~~~#/~v<.<-~#../~~~..-#-.~/~.~#---#P.', 'A3+G6 B10+J9 B7+J5', 1, 22),
  N('cargo', '..<..-~.##/<.#~~.~..-/-钟#~.~-.~~/~-.#~#-v.#/.v.>钟.#..#/--鸟.#~##-~/石.~-v-.#-#/-#塔.~~~.-~/.~.~~~.塔石-/P##屋v>###.', 'G1 F3 J2', 1, 20),
  N('wave,small', '~~v-###<v~/~-#--.#.#</.~#-鸟<#~.~/^.钟~.石##-./塔.~~~.屋^#./.#~.-.#.~./-.v塔~^..钟./~~-.-.#-#~/#.##.##.~~/#~P.石-..->', 'H2+I6 J1+H10 J8+D1', 1, 34),
  N('sail,father', '....~.-..钟/.--#^#<鸟-~/.钟--#.#.石</#.#~#<##~-/.--#..#-.#/.#-屋#<...#/~.>-.v.-^-/...~~....~/--~塔##..~./#塔.~#..-P#', 'E1+D4 C2+H1 A1+A5', 1, 35),
];

export const DXY: Record<Dir, [number, number]> = { n: [0, -1], s: [0, 1], e: [1, 0], w: [-1, 0] };
export const DIRS: Dir[] = ['n', 'e', 's', 'w'];
const FLIP: Record<Dir, Dir> = { n: 'n', s: 's', e: 'w', w: 'e' }, BACK: Record<Dir, Dir> = { n: 's', s: 'n', e: 'w', w: 'e' };
const RUN: Record<string, Dir> = { '>': 'e', '<': 'w', '^': 'n', v: 's' };
export const isRun = (c: string): boolean => c in RUN;
export const isMark = (c: string): boolean => '石塔鸟屋钟'.includes(c);
export const isWater = (c: string): boolean => c !== '#' && !isMark(c);

export function chartOf(rows: string, swell: boolean): Chart { const r = rows.split('/').map((v) => [...v]); return { w: r[0].length, h: r.length, cells: r.flat(), port: r.flat().indexOf('P'), swell: swell }; }
export const cellOf = (c: Chart, name: string): number => (Number(name.slice(1)) - 1) * c.w + name.charCodeAt(0) - 65;
const step = (c: Chart, at: number, d: Dir): number => { const x = at % c.w + DXY[d][0], y = Math.floor(at / c.w) + DXY[d][1]; return x < 0 || y < 0 || x >= c.w || y >= c.h ? -1 : y * c.w + x; };

/** The first thing in one direction within three squares. */
export function look(c: Chart, at: number, d: Dir): Seen { let p = at; for (let i = 1; i <= 3; i++) { p = step(c, p, d); const what = p < 0 ? 'land' : c.cells[p]; if (p < 0 || !isWater(what) || what === 'P') return { dir: d, what: what, far: i }; } return { dir: d, what: '', far: 0 }; }
const deep = (v: string): 'deep' | 'mid' | 'low' => v === '-' ? 'low' : v === '~' ? 'mid' : 'deep';
export function bell(c: Chart, at: number): boolean { const x = at % c.w, y = Math.floor(at / c.w); return c.cells.some((v, i) => { if (v !== '钟') return false; const a = Math.abs(i % c.w - x), b = Math.abs(Math.floor(i / c.w) - y); return a < 3 && b < 3 && a + b < 4; }); }
/** Nothing between the boat and the harbour light. */
export function light(c: Chart, at: number): boolean { return DIRS.some((d) => { let p = at; for (;;) { p = step(c, p, d); if (p < 0 || !isWater(c.cells[p])) return false; if (p === c.port) return true; } }); }

/** What is said over the radio by somebody at this square, habits and all. */
export function answer(c: Chart, at: number, ask: Ask, quirks: Quirk[]): Said {
  if (ask === 'bell') return { bell: bell(c, at) };
  if (ask === 'depth') { const d = deep(c.cells[at]); return { depth: quirks.includes('depth') ? d === 'deep' ? 'low' : d === 'low' ? 'deep' : d : d }; }
  const one = (d: Dir): Seen => { const v = look(c, at, quirks.includes('ew') ? FLIP[d] : d), mark = isMark(v.what); return { dir: d, what: mark && quirks.includes('few') ? '?' : mark && quirks.includes('like') ? '~' + v.what : v.what, far: v.what && quirks.includes('dist') ? v.far + 1 : v.far }; };
  return { see: quirks.includes('both') ? [one(ask), one(BACK[ask])] : [one(ask)] };
}
/** Where a boat ends when it goes this far. */
export function sail(c: Chart, at: number, d: Dir, n: number, calm = false): { at: number; go: 'ok' | 'land' | 'rock' | 'home' } {
  let p = at, go: 'ok' | 'land' | 'rock' = 'ok';
  for (let i = 0; i < n; i++) { const q = step(c, p, d); if (q < 0 || isMark(c.cells[q])) { go = 'land'; break; } if (c.cells[q] === '#') { go = 'rock'; break; } p = q; if (p === c.port) return { at: p, go: 'home' }; }
  const run = RUN[c.cells[p]]; if (run && !calm) { const q = step(c, p, run); if (q >= 0 && isWater(c.cells[q])) p = q; if (p === c.port) return { at: p, go: 'home' }; }
  return { at: p, go: go };
}
/** Everything that can come of one sentence, with how likely it is. */
export function outcomes(c: Chart, at: number, act: Act, quirks: Quirk[], lamp: boolean): { p: number; at: number; said: Said }[] {
  const lit = (s: Said, q: number): Said => lamp && s.go !== 'home' ? { ...s, light: light(c, q) } : s;
  if ('ask' in act) return [{ p: 1, at: at, said: lit(answer(c, at, act.ask, quirks), at) }];
  const d = quirks.includes('ew') ? FLIP[act.go] : act.go, full = sail(c, at, d, act.n, act.calm); if (!c.swell || act.n < 2) return [{ p: 1, at: full.at, said: lit({ go: full.go }, full.at) }];
  const less = sail(c, at, d, act.n - 1, act.calm); return [{ p: 2 / 3, at: full.at, said: lit({ go: full.go }, full.at) }, { p: 1 / 3, at: less.at, said: lit({ go: less.go }, less.at) }];
}
/** Whether what was said fits what this square would have said. A thing told by its looks fits any landmark as long as the player has not set that habit. */
export function same(a: Said, b: Said): boolean {
  if (a.go !== b.go || a.depth !== b.depth || a.bell !== b.bell || a.light !== b.light || (a.see?.length ?? 0) !== (b.see?.length ?? 0)) return false;
  return !a.see || a.see.every((v, i) => { const w = b.see![i]; return v.dir === w.dir && v.far === w.far && (v.what === w.what || v.what[0] === '~' && isMark(w.what) || w.what[0] === '~' && isMark(v.what)); });
}
export type Belief = Map<number, number>;
export const allSea = (c: Chart): Belief => { const b: Belief = new Map(); c.cells.forEach((v, i) => { if (isWater(v) && v !== 'P') b.set(i, 1); }); return b; };
export function norm(b: Belief): Belief { let t = 0; for (const v of b.values()) t += v; for (const [k, v] of b) b.set(k, v / t); return b; }
/** Which squares are still possible after one more sentence. */
export function after(c: Chart, b: Belief, act: Act, said: Said, quirks: Quirk[], lamp: boolean): Belief { const out: Belief = new Map(); for (const [at, w] of b) for (const o of outcomes(c, at, act, quirks, lamp)) if (same(said, o.said)) out.set(o.at, (out.get(o.at) ?? 0) + w * o.p); return norm(out); }
/** The habits the squares are worked out with: what everybody hears by themselves, and what the player has set. */
export const heard = (s: Ship): Quirk[] => [...s.quirks.filter((q) => q === 'both' || q === 'few'), ...s.fix];
/** The lit squares: everything that was said, taken with the habits the player has set. Empty when it cannot all be true. */
export function belief(n: Night, i: number): Belief { const s = n.ships[i], q = heard(s); let b = norm(allSea(n.chart)); for (const e of s.log) b = after(n.chart, b, e.act, e.said, q, n.lamp); return b; }

// ───────── a night ─────────

export interface Own { tools: Tool[]; late: number }
export function begin(n: number, plan: Plan, start: number, own: Own, seed: number, names: number[] = [], quirks?: Quirk[][]): Night {
  const c = chartOf(plan.rows, plan.swell), from = plan.starts[start % plan.starts.length].split('+'), has = (t: Tool): boolean => own.tools.includes(t), candle = plan.ticks + Math.min(18, own.late * 3);
  return { n: n, chart: c, candle: candle, left: candle, seed: seed, lamp: has('lamp'), horns: has('horn') ? 3 : 0, tea: has('tea') ? 1 : 0, tide: has('tide') ? 1 : 0, mic: has('mic'), lines: 0,
    ships: plan.crew.map((who, i) => ({ who: who, name: names[i] ?? 0, quirks: quirks ? quirks[i] : (n === 8 || n === 0) && who === 'tide' ? [] : [...QUIRKS[who]], at: cellOf(c, from[i]), hull: 3, state: 'sea', log: [], fix: [] })) };
}
export const nextSeed = (s: number): number => (Math.imul(s, 1103515245) + 12345) >>> 0;
export function can(n: Night, a: Act): boolean { const s = n.ships[a.ship]; return !!s && s.state === 'sea' && n.left > 0 && ('ask' in a ? !a.tea || n.tea > 0 : a.n >= 1 && a.n <= (n.horns > 0 ? 4 : 3) && (!a.calm || n.tide > 0)); }
export const over = (n: Night): 'home' | 'late' | '' => n.ships.every((s) => s.state === 'home') ? 'home' : n.left <= 0 || n.ships.some((s) => s.state === 'down') || !n.ships.some((s) => s.state === 'sea') ? 'late' : '';
/** One sentence. Changes the night and gives back what each boat answered. */
export function speak(n: Night, a: Act): { ship: number; said: Said }[] {
  const out: { ship: number; said: Said }[] = [], tell = (i: number): void => { const s = n.ships[i], all = outcomes(n.chart, s.at, a, s.quirks, n.lamp); let o = all[0]; if (all.length > 1) { n.seed = nextSeed(n.seed); if ((n.seed >>> 8) % 3 === 0) o = all[1]; } s.at = o.at; if (o.said.go === 'rock') { s.hull--; if (!s.hull) s.state = 'down'; } if (o.said.go === 'home') s.state = 'home'; s.log.push({ act: a, said: o.said }); out.push({ ship: i, said: o.said }); };
  if ('ask' in a) { if (a.tea) n.tea--; else n.left--; tell(a.ship); if (n.mic) n.ships.forEach((s, i) => { if (i !== a.ship && s.state === 'sea') tell(i); }); } else { n.left--; if (a.n > 3) n.horns--; if (a.calm) n.tide--; tell(a.ship); }
  n.lines++; return out;
}

// ───────── finding the way ─────────

/** How many sentences it takes from every square, never touching a rock. */
export function ways(c: Chart, most = 3): number[] {
  const far: number[] = c.cells.map((_, i) => i === c.port ? 0 : 99); let again = true;
  while (again) { again = false; c.cells.forEach((v, i) => { if (!isWater(v) || i === c.port) return; for (const d of DIRS) for (let k = 1; k <= most; k++) { const o = sail(c, i, d, k); if (o.go === 'rock') break; if (o.at !== i && far[o.at] + 1 < far[i]) { far[i] = far[o.at] + 1; again = true; } } }); } return far;
}
export const acts = (ship: number, most = 3): Act[] => [...(['n', 'e', 's', 'w', 'depth', 'bell'] as Ask[]).map((q) => ({ ship: ship, ask: q })), ...DIRS.flatMap((d) => Array.from({ length: most }, (_, i) => ({ ship: ship, go: d, n: i + 1 })))];
/** How good a sentence is: the sentences probably still needed after it. Lower is better. */
export function worth(c: Chart, b: Belief, act: Act, quirks: Quirk[], lamp: boolean, far: number[], hull = 3): number {
  const groups = new Map<string, Belief>(); let bad = 0; for (const [at, w] of b) for (const o of outcomes(c, at, act, quirks, lamp)) { if (o.said.go === 'rock') bad += w * o.p; const k = JSON.stringify(o.said); let g = groups.get(k); if (!g) groups.set(k, g = new Map()); g.set(o.at, (g.get(o.at) ?? 0) + w * o.p); }
  let v = 1 + bad * (hull < 2 ? 40 : 1.2); for (const [k, g] of groups) { if (k.includes('"home"')) continue; let t = 0, e = 0, d = 0; for (const w of g.values()) t += w; for (const [at, w] of g) { e -= w * Math.log2(w / t); d += w * Math.min(14, far[at]); } v += e * 0.62 + d; } return v;
}
export function best(n: Night, i: number, far: number[], quirks = n.ships[i].quirks, b = belief(n, i)): Act { let top: Act = { ship: i, ask: 'n' }, low = 1e9; for (const a of acts(i)) { const v = worth(n.chart, b, a, quirks, n.lamp, far, n.ships[i].hull); if (v < low - 1e-9) { low = v; top = a; } } return top; }

// ───────── ordinary foggy nights, after the story ─────────

/** Seven nights a week, four weeks: bigger charts, the swell from the third night, two boats on the seventh. */
export function invent(day: number, r: () => number): { plan: Plan; names: number[]; quirks: Quirk[][] } {
  const week = Math.min(3, Math.floor(day / 7)), d = day % 7, size = [7, 7, 8, 8, 9, 9, 10][d], two = d === 6, pick = <T>(a: T[]): T => a[Math.floor(r() * a.length)], ways4: Quirk[] = ['depth', 'ew', 'dist', 'like', 'both'];
  const names = two ? [day % 12, (day + 5) % 12] : [day % 12], quirks = names.map((v) => { const q = [ways4[v % 5]]; if (week >= 2 && v % 2) q.push(ways4[(v + 2) % 5]); return q; });
  for (let turn = 0; ; turn++) {
    const cells = Array.from({ length: size * size }, () => { const v = r(); return v < 0.17 ? '#' : v < 0.45 ? '~' : v < 0.66 ? '-' : v < 0.66 + 0.008 * size ? pick(['>', '<', '^', 'v']) : '.'; }), put = (v: string): void => { cells[Math.floor(r() * cells.length)] = v; };
    for (const v of ['石', '塔', '鸟', '屋', '钟']) if (r() < 0.55 + size * 0.045) put(v); put('钟'); const edge = Math.floor(r() * size); cells[size * (size - 1) + edge] = 'P';
    const rows = Array.from({ length: size }, (_, y) => cells.slice(y * size, y * size + size).join('')).join('/'), c = chartOf(rows, d >= 2); if (cells.filter((v) => v === 'P').length !== 1) continue; const far = ways(c), ok = cells.map((_, i) => i).filter((i) => far[i] < 99 && far[i] >= Math.min(4, 2 + turn % 3) && i !== c.port), sea = cells.filter((v, i) => isWater(v) && i !== c.port).length; if (ok.length < sea * 0.85) continue;
    const name = (i: number): string => String.fromCharCode(65 + i % size) + (Math.floor(i / size) + 1), start = (): string => names.map(() => name(pick(ok))).join('+'), plan: Plan = { crew: names.map(() => 'guest'), rows: rows, starts: [start(), start(), start()], swell: d >= 2, ticks: 99, coin: 3 };
    // A thinking player tries it out: the candle is as long as its slowest try and a little more.
    let most = 0, fine = true; for (const s of [0, 1, 2]) for (let k = 0; k < 4 && fine; k++) { const t = begin(20, plan, s, { tools: [], late: 0 }, Math.floor(r() * 1e9), names, quirks); t.ships.forEach((v) => { v.fix = v.quirks.filter((q) => FIXES.includes(q)); }); while (!over(t)) { const i = t.ships.findIndex((v) => v.state === 'sea'); speak(t, best(t, i, far)); if (t.lines > 45) break; } if (over(t) !== 'home') fine = false; most = Math.max(most, t.lines); }
    if (!fine) continue; plan.ticks = most + (week < 3 ? 2 : 1); return { plan: plan, names: names, quirks: quirks };
  }
}
