// Being hit as a craft: three pieces of old clay armour, ten cells, and what every seam of gold has learnt. No drawing, no chance.
// The page shows exactly what `blow` works out; check.mjs walks the whole road with three kinds of players.

export type Kind = 'cut' | 'stab' | 'smash' | 'fire' | 'cold' | 'ring';
export const KINDS: Kind[] = ['cut', 'stab', 'smash', 'fire', 'cold', 'ring'];
export type Height = 'high' | 'mid' | 'low';
export interface Hit { h: Height; k: Kind; f: number }
export interface Foe { id: string; hits: Hit[]; shell: boolean; big: boolean }
const H: Record<string, Height> = { h: 'high', m: 'mid', l: 'low' }, K: Record<string, Kind> = { c: 'cut', s: 'stab', b: 'smash', f: 'fire', i: 'cold', r: 'ring' };
const foe = (id: string, hits: string, o: { shell?: boolean; big?: boolean } = {}): Foe => ({ id: id, hits: hits.split(' ').map((v) => ({ h: H[v[0]], k: K[v[1]], f: +v[2] })), shell: !!o.shell, big: !!o.big });
export const FOES: Record<string, Foe> = Object.fromEntries([
  foe('doll', 'mc2 lb2'), foe('skewer', 'hs2 ms2 mc3'), foe('roller', 'lb3 lb2'), foe('ember', 'mf2 hf3'), foe('cat', 'li3 mc2 li2'), foe('blades', 'hc3 lc3'), foe('bowl', 'hr3 hr2 mb3'), foe('needle', 'ms4 ms2'), foe('bear', 'hb4 mf3', { shell: true }), foe('frost', 'hi3 mi4', { shell: true }), foe('monk', 'mr4 lb3 hr3'), foe('snake', 'ls4 lf4 mi3', { shell: true }), foe('sparrow', 'hs3 hc4 hs4'), foe('mute', 'mr5 li4'),
  foe('lion', 'mb3 hb4 lb3', { big: true }), foe('idol', 'hf4 mf4 mr3 lb5', { big: true }), foe('needles', 'hs4 ls5 mi4 mc5', { big: true }), foe('great', 'mr5 hb5 li5 mf5 hs5 lc5', { big: true }),
].map((v) => [v.id, v]));
export interface Fight { foe: string; hp: number }
/** Twelve stations with three fights each; the last one has the bell twice. */
export const ROAD: Fight[][] = ['doll 19,doll 20,skewer 26', 'skewer 35,roller 27,doll 42', 'roller 26,ember 51,lion 37', 'ember 44,cat 42,blades 50', 'bowl 42,cat 47,blades 45', 'bowl 47,needle 49,idol 46', 'needle 47,bear 18,frost 24', 'bear 26,monk 47,frost 36', 'monk 59,snake 25,needles 55', 'snake 32,sparrow 51,mute 45', 'sparrow 62,mute 39,snake 34', 'sparrow 62,mute 39,great 39,great 80'].map((s) => s.split(',').map((v) => { const [f, n] = v.split(' '); return { foe: f, hp: +n }; }));
/** How much harder everything hits at a station. */
export const more = (station: number): number => station > 9 ? 2 : station > 4 ? 1 : 0;

export type Piece = 0 | 1 | 2;
export const PIECES = [3, 4, 3], CELLS = 10, HP = 20, ROUNDS = 12, BASE = 3, RING = 0.5;
export const pieceOf = (c: number): Piece => c < 3 ? 0 : c < 7 ? 1 : 2;
export const cellsOf = (p: number): number[] => p === 0 ? [0, 1, 2] : p === 1 ? [3, 4, 5, 6] : [7, 8, 9];
export const reaches = (p: number, h: Height): boolean => h === 'mid' || p === 1 || (h === 'high' ? p === 0 : p === 2);
/** Who taught it, and at which station. */
export interface Seam { k: Kind; by: string; at: number }
export interface Cell { gold: Seam[]; crack: Seam | null; loose: boolean }
export interface Armour { cells: Cell[]; lined: boolean[] }
export const bare = (): Armour => ({ cells: Array.from({ length: CELLS }, () => ({ gold: [], crack: null, loose: false })), lined: [false, false, false] });
export const copy = (a: Armour): Armour => ({ cells: a.cells.map((c) => ({ gold: [...c.gold], crack: c.crack, loose: c.loose })), lined: [...a.lined] });
export const thick = (a: Armour, c: number): number => 2 + a.cells[c].gold.length + (a.lined[pieceOf(c)] ? 1 : 0);

export interface War { foe: string; station: number; hp: number; full: number; me: number; round: number; fire: number; /** What the next blow is lighter by. */ chill: number; /** The piece that still hums from the last blow. */ hum: number; done: '' | 'won' | 'lost' | 'dark' }
export const begin = (f: Fight, station: number, losses = 0): War => { const hp = Math.max(Math.ceil(f.hp * 0.3), f.hp - Math.max(3, Math.round(f.hp * 0.1)) * losses); return { foe: f.foe, station: station, hp: hp, full: hp, me: HP, round: 0, fire: 0, chill: 0, hum: -1, done: '' }; };
/** The blow of a round, as strong as it will come (after what has been chilled already, for the present one). */
export const hitAt = (w: War, round = w.round): Hit => { const f = FOES[w.foe], h = f.hits[round % f.hits.length]; return { ...h, f: Math.max(0, h.f + more(w.station) - (round === w.round ? w.chill : 0)) }; };
export const can = (w: War, a: Armour, c: number): boolean => pieceOf(c) !== w.hum && !a.cells[c].loose && reaches(pieceOf(c), hitAt(w).h);

export interface Outcome { /** −1: nothing could take it. */ cell: number; hit: Hit; block: number; hurt: number; cracks: boolean; loosens: boolean; /** What goes back: bare hand, seams, fire. */ back: number; strike: number; burn: number; chill: number; /** Cells whose gold spoke up, and how strongly. */ spoke: { cell: number; k: Kind; half: boolean }[]; pierce: boolean; war: War; armour: Armour }
/** One round, worked out to the end. */
export function blow(w: War, a: Armour, c: number): Outcome {
  const hit = hitAt(w), next: War = { ...w, round: w.round + 1, chill: 0, hum: -1 }, armour = copy(a), spoke: Outcome['spoke'] = []; let extra = 0, block = 0, fire = 0, chill = 0, pierce = false;
  const speak = (at: number, k: Kind, by: number): void => { spoke.push({ cell: at, k: k, half: by < 1 }); if (k === 'cut') extra += 5 * by; if (k === 'stab') { extra += 3 * by; pierce = true; } if (k === 'smash') block += 2 * by; if (k === 'fire') fire += 3 * by; if (k === 'cold') chill += 2 * by; };
  if (c >= 0) {
    for (const s of a.cells[c].gold) { if (s.k !== 'ring') { speak(c, s.k, 1); continue; } spoke.push({ cell: c, k: 'ring', half: false }); for (const n of [c - 1, c + 1]) if (n >= 0 && n < CELLS && pieceOf(n) === pieceOf(c) && !a.cells[n].loose) for (const g of a.cells[n].gold) if (g.k !== 'ring') speak(n, g.k, RING); }
    block = Math.ceil(block) + thick(a, c) - (a.cells[c].crack ? 1 : 0);
  }
  const hurt = Math.max(0, hit.f - block), cell = c >= 0 ? armour.cells[c] : null, cracks = !!cell && !cell.crack && hit.f >= block, loosens = !!cell && !!cell.crack && hit.f > block;
  if (cracks) cell!.crack = { k: hit.k, by: w.foe, at: w.station }; if (loosens) cell!.loose = true;
  next.fire = w.fire + Math.ceil(fire); const burn = Math.min(9, next.fire), shell = FOES[w.foe].shell && !pierce ? 2 : 0, strike = Math.max(0, BASE + Math.ceil(extra) - shell), back = strike + burn; next.fire = Math.floor(next.fire / 2); next.me = Math.max(0, w.me - hurt); next.chill = Math.ceil(chill); if (hit.k === 'ring' && c >= 0) next.hum = pieceOf(c);
  if (!next.me) next.done = 'lost'; else { next.hp = Math.max(0, w.hp - back); next.done = !next.hp ? 'won' : next.round >= ROUNDS ? 'dark' : ''; }
  return { cell: c, hit: hit, block: block, hurt: hurt, cracks: cracks, loosens: loosens, back: back, strike: strike, burn: burn, chill: next.chill, spoke: spoke, pierce: pierce, war: next, armour: armour };
}

// ───────── gold dust ─────────

export const COST = { first: 8, second: 24, smooth: 1, line: 30, scrape: 5, neat: 3, lost: 1 };
export const reward = (station: number): number => Math.round(3 + 0.8 * station);
/** What closing the crack in a cell costs. A third seam finds no room: the crack is only smoothed over. */
export const price = (a: Armour, c: number): number => { const v = a.cells[c]; return !v.crack ? 0 : (v.gold.length > 1 ? COST.smooth : v.gold.length ? COST.second : COST.first); };
/** Only closed, not learnt from: the cheap way, for a cell that has to hold tomorrow. */
export function smooth(a: Armour, c: number): void { a.cells[c].crack = null; }
/** After a fight every plate that hung loose is tied on again. The crack stays. */
export function tie(a: Armour): void { for (const c of a.cells) c.loose = false; }
export function mend(a: Armour, c: number): void { const v = a.cells[c]; if (v.crack && v.gold.length < 2) v.gold.push(v.crack); v.crack = null; v.loose = false; }
export const seams = (a: Armour): Seam[] => a.cells.flatMap((c) => c.gold);

// ───────── six commissions: somebody else's old armour, one fight, a sum to reach ─────────

export interface Task { id: string; foe: string; up: number; gold: [cell: number, kinds: Kind[]][]; need: number }
const task = (id: string, f: string, up: number, gold: string, need: number): Task => ({ id: id, foe: f, up: up, gold: gold.split(' ').map((v) => [+v[0], [...v.slice(1)].map((c) => K[c])]), need: need });
export const TASKS: Task[] = [task('gate', 'lion', 0, '3b 4r 5c', 60), task('fisher', 'frost', 0, '7f 8f 9r', 30), task('twins', 'blades', 1, '0c 1r 2s', 54), task('cook', 'bear', 1, '3i 4if 6f', 62), task('post', 'sparrow', 1, '0r 1c 4r 5s 8b', 47), task('last', 'great', 1, '0cf 1r 3f 4rr 5c 8bi', 84)];
/** Its strength: only through the station that `more` reads. */
export function taskWar(t: Task): [War, Armour] { const a = bare(); for (const [c, k] of t.gold) a.cells[c].gold = k.map((v) => ({ k: v, by: t.foe, at: 0 })); return [{ foe: t.foe, station: t.up ? 8 : 0, hp: 999, full: 999, me: HP, round: 0, fire: 0, chill: 0, hum: -1, done: '' }, a]; }
