// The salt pans without any picture: seven pans, six gates, sun, rain, gypsum, bitterness, the price of salt. One day is one step.
// check-pans.mjs plays six ways of keeping the pans and compares them with the table of the prompt.

export const PANS = 7, DAYS = 21, YEAR = 84, SEA = 3.5, FULL = 12;
/** Where the brine of each pan begins, what a good keeper sets the gates to, what the last keeper left. */
export const BEGIN = [3.5, 5, 8, 12, 17, 23, 26], GOOD = [4.5, 6.5, 9.5, 14, 19, 22], LEFT = [4, 6, 9, 13, 18, 19];
/** The lowest and the highest a gate can be set. */
export const LOW = [3.5, 4.5, 6.5, 9.5, 14, 18], HIGH = [8, 11, 15, 20, 24, 25.5];
export const SEASON = [0.8, 1, 1.2, 1], RAIN = [0.18, 0.12, 0.1, 0.28], FALL = [1.2, 2.4, 4.2], SURE = 0.85;
export const GRADES = [0.85, 0.6], PRICE = [12, 5, 2], CROP = 0.6, KEPT = 1.2;
/** What can be bought. */
export const TILE = 12, SHORT = 20, LONG = 60, STORE = 60, TOFU = 90, LAMP = 60, TOFUPAY = 5;

export interface Pan { w: number; d: number }
export interface Field {
  pans: Pan[]; gates: number[]; /** Salt that has grown in the last pan and not been raked. */ salt: number; grey: number; bitter: number;
  /** How many pans, counted from the last, have a black floor. */ black: number; /** How many pans the roofs can cover, counted from the last. */ roof: number;
}
export const field = (gates = LEFT): Field => ({ pans: BEGIN.map((d) => ({ w: 10, d: d })), gates: gates.slice(), salt: 0, grey: 0, bitter: 0, black: 0, roof: 1 });

/** In spring the pans are filled again with the brine that stood in the covered cellar all winter; gates, floors and roofs stay. */
export function spring(f: Field): void { f.pans = field().pans; f.salt = 0; f.grey = 0; f.bitter = 0; }

/** The weather is given by the number of the year, so the same year has the same days. */
export function dice(seed: number): () => number { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export interface Day { sun: number; /** Water that falls, 0 on a dry day. */ rain: number; /** What the knee says. */ says: boolean }
/** Four seasons of days. In a wet year it rains half as often again. */
export function weather(seed: number, wet = false): Day[] { const r = dice(seed * 7919 + 13), l: Day[] = []; for (let i = 0; i < YEAR; i++) { const rain = r() < RAIN[Math.floor(i / DAYS)] * (wet ? 1.5 : 1), a = r(), b = r(), right = r() < SURE; l.push({ sun: [0.8, 1, 1.2][Math.floor(a * 3)], rain: rain ? FALL[Math.floor(b * 3)] : 0, says: right ? rain : !rain }); } return l; }

export interface Told { /** Water that moved through each gate. */ through: number[]; grown: number; lost: number; /** Gates whose brine is ready but whose next pan is full; pans still waiting for the sun. */ full: boolean[]; thin: boolean[] }
/** One day of sun, rain and gates. `cover`: the roofs are shut. */
export function pass(f: Field, day: Day, season: number, cover: boolean): Told {
  const told: Told = { through: [0, 0, 0, 0, 0, 0], grown: 0, lost: 0, full: [], thin: [] }, shut = (i: number): boolean => cover && i >= PANS - f.roof;
  f.pans.forEach((p, i) => {
    if (shut(i)) return; const salt = p.w * p.d;
    if (day.rain) { p.w += day.rain; p.d = (salt + (i === 6 ? f.salt * 100 : 0)) / p.w; if (i === 6 && f.salt) { told.lost = f.salt; f.bitter = Math.max(0, f.bitter - f.salt); f.salt = 0; } }
    else { const dry = 0.9 * day.sun * SEASON[season] * (1 - 0.014 * p.d) * (i >= PANS - f.black ? 1.25 : 1); p.w = Math.max(0.4, p.w - dry); p.d = salt / p.w; }
  });
  for (let i = 5; i >= 0; i--) {
    const a = f.pans[i], b = f.pans[i + 1], ready = a.d >= f.gates[i]; told.thin[i] = !ready; told.full[i] = ready && b.w >= 9; if (!ready || b.w >= 9) continue;
    const m = Math.min(a.w * 0.6, FULL - b.w); if (m <= 0) continue; b.d = (b.w * b.d + m * a.d) / (b.w + m); b.w += m; a.w -= m; told.through[i] = m; 
    // The gate opens as soon as its number is reached, so the number on the tag decides how much gypsum runs along.
    if (i === 5) f.grey = f.grey * 0.5 + 0.05 * Math.max(0, 23 - f.gates[5]);
  }
  const first = f.pans[0]; if (first.w < 10) { const m = FULL - first.w; first.d = (first.w * first.d + m * SEA) / FULL; first.w = FULL; }
  // Above twenty-six degrees the sea gives the salt back.
  const last = f.pans[6]; if (last.d > 26) { const g = (last.w * (last.d - 26)) / 100; last.d = 26; f.salt += g; f.bitter += g; told.grown = g; }
  return told;
}
export const clean = (f: Field): number => (1 - f.grey) * (f.bitter < 1.6 ? 1 : Math.max(0.2, 1 - 0.35 * (f.bitter - 1.6)));
export const grade = (c: number): number => (c >= GRADES[0] ? 0 : c >= GRADES[1] ? 1 : 2);
export interface Crop { kg: number; grade: number }
/** Rakes the salt together. */
export function rake(f: Field): Crop | null { if (f.salt < 0.02) return null; const c = { kg: f.salt, grade: grade(clean(f)) }; f.salt = 0; return c; }
/** Lets the bitter water go; what is left is a thin rest. */
export function dump(f: Field): void { f.pans[6].w = Math.min(f.pans[6].w, KEPT); f.grey = 0; f.bitter = 0; }
