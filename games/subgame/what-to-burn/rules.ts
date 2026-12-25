// The winter as numbers: forty things, what a day can do, what a night needs, who knocks. No drawing here.
export type Room = 'kitchen' | 'hall' | 'bedroom' | 'guest' | 'attic';
export const ROOMS: Room[] = ['kitchen', 'hall', 'bedroom', 'guest', 'attic'];
export type Kind = 'sit' | 'hold' | 'word' | 'sound' | 'out' | 'house';
export type Who = 'seat' | 'letter' | 'ear' | 'count' | 'person';
export interface Thing { id: string; heat: number; kind: Kind; room: Room }
const T = (room: Room, kind: Kind, list: string): Thing[] => list.split(' ').map((v) => { const [id, heat] = v.split(':'); return { id, heat: +heat, kind, room }; });
export const THINGS: Thing[] = [
  ...T('hall', 'sit', 'chair1:20 chair2:20 chair3:20 chair4:20'), ...T('kitchen', 'sit', 'stool:20'), ...T('bedroom', 'sit', 'rocker:55 bed:110 bunk:60'), ...T('attic', 'sit', 'cradle:50'),
  ...T('kitchen', 'hold', 'table:90 tub:30 bucket:35'), ...T('bedroom', 'hold', 'wardrobe:120 pills:20'), ...T('hall', 'hold', 'shelf:85'), ...T('guest', 'hold', 'chest:45 cage:14'),
  ...T('bedroom', 'word', 'diary:30'), ...T('guest', 'word', 'album:14 letters:16 family:10'), ...T('kitchen', 'word', 'recipes:12'), ...T('hall', 'word', 'frame:15 shrine:25'),
  ...T('hall', 'sound', 'violin:18 clock:65 abacus:8'), ...T('bedroom', 'sound', 'puppet:10'), ...T('attic', 'sound', 'kite:6'), ...T('guest', 'sound', 'loom:95'),
  ...T('attic', 'out', 'sled:45 rod:8 skates:10'), ...T('hall', 'out', 'ladder:40'), ...T('bedroom', 'out', 'cane:12'),
  ...T('kitchen', 'house', 'pantry:70'), ...T('attic', 'house', 'hatch:70'), ...T('hall', 'house', 'rail:60 shutter:40'), ...T('guest', 'house', 'floor:100'),
];
export const THING: Record<string, Thing> = Object.fromEntries(THINGS.map((t) => [t.id, t]));
export const ASKS: Record<Who, Kind | null> = { seat: 'sit', letter: 'word', ear: 'sound', count: 'hold', person: null };
export const NIGHTS = 30, STORMS = [6, 13, 20, 27], LENGTH = 150, PLANK = 24, PLANKS = 60, WOOD = 14;

/** Who comes, night by night. The first one leaves the prints that can be read in the morning. */
const PLAN = 's l s e l s e l c s,e l,c e,s s,l c,e l,s e,c s,l c,s e,l s,e,c l,s,e c,l,s e,e,l s,c,l l,e,c s,l,e p,c,s p,e,l p,s,c p,s,l,e,c'.split(' '), LETTER: Record<string, Who> = { s: 'seat', l: 'letter', e: 'ear', c: 'count', p: 'person' };
export function dice(seed: number): () => number { let a = (seed * 2654435761) >>> 0 || 1; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function callers(night: number, winter: number): Who[] {
  const list = PLAN[night - 1].split(',').map((c) => LETTER[c]); if (winter < 2 || night >= 27) return night === 30 ? list.slice(0, 4) : list;
  const d = dice(winter * 97 + night), four: Who[] = ['seat', 'letter', 'ear', 'count']; let last: Who | null = null; return list.map(() => { const left = four.filter((w) => w !== last && (night > 4 || w !== 'count')); last = left[Math.floor(d() * left.length)]; return last; });
}
/** The thing a caller names. The same night always asks for the same one. */
export function asked(night: number, winter: number, at: number, who: Who): string {
  if (night === 1) return 'chair1'; const kind = ASKS[who]; if (!kind) return ''; const all = THINGS.filter((t) => t.kind === kind), d = dice(night * 31 + winter * 577 + at * 7); return all[Math.floor(d() * all.length)].id;
}

export type Job = 'tracks' | 'seal1' | 'flue' | 'seal2' | 'sledge' | 'grind' | 'bench' | 'wall' | 'shadow';
export interface JobDef { id: Job; half: number; from: number; once: boolean }
/** Day work, counted in half hours. */
export const JOBS: JobDef[] = [
  { id: 'tracks', half: 2, from: 2, once: false }, { id: 'seal1', half: 4, from: 1, once: true }, { id: 'flue', half: 6, from: 2, once: true }, { id: 'seal2', half: 4, from: 7, once: true }, { id: 'sledge', half: 6, from: 10, once: true }, { id: 'grind', half: 4, from: 14, once: true }, { id: 'bench', half: 8, from: 17, once: true }, { id: 'wall', half: 8, from: 21, once: true }, { id: 'shadow', half: 4, from: 27, once: false },
];
export interface Winter {
  winter: number; night: number; wood: number; burnt: { id: string; night: number }[]; planks: number; done: Job[]; carried: string[]; tracks: boolean; shut: Room[]; shadow: boolean; quiet: number[]; lies: { who: Who; night: number }[]; lied: boolean; looked: boolean; dreams: number; memory: number; time: number;
}
export const newWinter = (winter: number): Winter => ({ winter, night: 1, wood: 0, burnt: [], planks: 0, done: [], carried: [], tracks: false, shut: [], shadow: false, quiet: [], lies: [], lied: false, looked: false, dreams: 0, memory: 0, time: 0 });
export const has = (w: Winter, id: string): boolean => !w.burnt.some((b) => b.id === id);
export const left = (w: Winter): Thing[] => THINGS.filter((t) => has(w, t.id));
export const count = (w: Winter, kind: Kind): number => left(w).filter((t) => t.kind === kind).length;
export const storm = (night: number): boolean => STORMS.includes(night);
/** Rooms nobody can walk into tonight. */
export const lost = (w: Winter, room: Room): boolean => (room === 'attic' && !has(w, 'ladder')) || (room === 'guest' && w.done.includes('wall'));

/** Half hours of daylight that can be used. */
export function daylight(w: Winter): number { let h = 12; if (!has(w, 'rocker')) h -= 1; if (w.night === 7) h -= 1; if (w.night === 24) h -= 2; return h; }
export function jobTime(w: Winter, id: Job): number { const j = JOBS.find((v) => v.id === id)!; return j.half + (id === 'tracks' && !has(w, 'cane') ? 1 : 0) + (id === 'sledge' && !has(w, 'sled') ? 2 : 0); }
export const jobsOn = (w: Winter): Job[] => JOBS.filter((j) => w.night >= j.from && (!j.once || !w.done.includes(j.id)) && (j.id !== 'seal2' || w.done.includes('seal1')) && (j.id !== 'shadow' || w.shadow)).map((j) => j.id);
/** Wood from some half hours of chopping. */
export function chop(w: Winter, half: number): number { const coat = has(w, 'wardrobe') || has(w, 'chest') ? 0 : WOOD; return Math.max(0, (half / 2) * WOOD * Math.pow(0.985, w.night) * (w.done.includes('sledge') ? 1.22 : 1) * (w.done.includes('grind') ? 1.14 : 1) - (half > 0 ? coat : 0)); }
/** How much more a piece of wood warms than on the first day. */
export const stove = (w: Winter): number => (w.done.includes('flue') ? 1.14 : 1) * (w.done.includes('bench') ? 1.15 : 1);
export const house = (w: Winter): number => (w.done.includes('seal1') ? 0.94 : 1) * (w.done.includes('seal2') ? 0.93 : 1) * (w.done.includes('wall') ? 0.92 : 1) * (1 + 0.004 * w.planks);
/** The first number is the cold of the whole winter: check-winter.mjs shows what it does. */
const COLD = 1.08, STORM = 1.45;
export const cold = (night: number): number => COLD * (64 + 2.2 * night) * (storm(night) ? STORM : 1);
/** Heat this night asks for, with two rooms open beside the kitchen. */
export const need = (w: Winter): number => cold(w.night) * house(w) + (w.night === 17 && !has(w, 'pills') ? 20 : 0);
export const toll = (night: number): number => 8 + 0.5 * night;
export const openRooms = (w: Winter): number => ROOMS.filter((r) => r !== 'kitchen' && !w.shut.includes(r) && !lost(w, r) && !(storm(w.night) && r !== 'bedroom')).length;
export const canShut = (w: Winter, room: Room): boolean => room !== 'kitchen' && !(room === 'attic' && !has(w, 'hatch')) && !(room === 'hall' && !has(w, 'pantry'));
/** In a big storm only the kitchen and the bedroom can be entered at night. */
export const frozen = (w: Winter, room: Room): boolean => storm(w.night) && room !== 'kitchen' && room !== 'bedroom';

export const CARRY = 5;
/** The end of the day: what was planned happens. */
export function workDay(w: Winter, jobs: Job[]): number {
  let free = daylight(w); for (const j of jobs) free -= jobTime(w, j); const wood = chop(w, Math.max(0, free)); w.wood += wood; if (w.night === 15 && has(w, 'ladder')) w.wood += 40; w.tracks = jobs.includes('tracks'); if (w.tracks) w.looked = true; if (jobs.includes('shadow')) w.shadow = false;
  for (const j of jobs) if (j !== 'tracks' && j !== 'shadow') w.done.push(j); w.carried = []; return wood;
}
export function burn(w: Winter, id: string): void { if (has(w, id)) w.burnt.push({ id, night: w.night }); w.carried = w.carried.filter((c) => c !== id); if (id === 'hatch') w.shut = w.shut.filter((r) => r !== 'attic'); if (id === 'pantry') w.shut = w.shut.filter((r) => r !== 'hall'); }
export type End = 'all' | 'known' | 'people';
export const ending = (w: Winter): End => { const n = left(w).length; return n >= 12 ? 'all' : n >= 4 ? 'known' : 'people'; };
/** Five rules a player can set for a winter. */
export const VOWS = ['words', 'truth', 'planks', 'tracks', 'ten'] as const;
export type Vow = (typeof VOWS)[number];
export const kept = (w: Winter, v: Vow): boolean => (v === 'words' ? count(w, 'word') === 7 : v === 'truth' ? !w.lied : v === 'planks' ? w.planks === 0 : v === 'tracks' ? !w.looked : w.burnt.length <= 10);
