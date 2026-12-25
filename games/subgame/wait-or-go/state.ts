// What is kept between two runs.
import type { Ctx } from '../../../engine/api/core';
import { learn, NEED, PUZZLES, skyOf, STOPS, YEARNEED, type Day, type Gear, type Id, type Known, type Trip } from './rules';

export interface Run { score: number; fare: number; picked: number; home: number; late: number; left: number; wait: number; shake: number }
export interface Saved {
  week: number; day: number; eve: boolean; /** Friday evening is over, Monday not yet begun. */ rest: boolean; tries: number; hearts: number; fares: number; money: number; gears: Gear[]; shift: number[]; know: Partial<Record<Id, Known>>;
  friend: Partial<Record<Id, number>>; told: Id[]; said: Partial<Record<Id, number>>; missed: Id[]; ran: Id[]; dots: Partial<Record<Id, [number, number][]>>; seen: string[]; /** Minutes lost on each stretch this week, and in how many runs. */ legs: number[]; legRuns: number;
  morning: Run | null; grades: Record<string, number>; ended: boolean; solved: number[]; runs: number; years: number;
}
const NEW: Saved = { week: 1, day: 0, eve: false, rest: false, tries: 1, hearts: 0, fares: 0, money: 0, gears: [], shift: [], know: {}, friend: {}, told: [], said: {}, missed: [], ran: [], dots: {}, seen: [], legs: [], legRuns: 0, morning: null, grades: {}, ended: false, solved: [], runs: 0, years: 0 };
const copy = <T>(v: T): T => JSON.parse(JSON.stringify(v)) as T;
export const load = (ctx: Ctx): Saved => ({ ...copy(NEW), ...copy(ctx.save.get<Partial<Saved>>('line', {})) });
export const store = (ctx: Ctx, s: Saved): void => ctx.save.set('line', s);

/** Friendship is shown in five cells. */
export const CELLS = [4, 10, 18, 28, 40];
export const cells = (s: Saved, id: Id): number => CELLS.filter((c) => (s.friend[id] ?? 0) >= c).length;
export const needOf = (week: number): number => (week > 8 ? YEARNEED[week - 9] : NEED[week - 1]);
export const today = (s: Saved): Day => ({ week: s.week, day: s.day, eve: s.eve, sky: skyOf(s.week, s.day), gears: s.gears, shift: s.shift, know: s.know, seed: s.tries + s.years * 50 });

/** A day of one's own: a set one by its number, or people the player chose. */
export interface Own { n: number; who: Id[]; eve: boolean; sum: Run | null }
export function ownDay(s: Saved, o: Own): Day {
  const z = PUZZLES[o.n], know = Object.fromEntries(o.who.map((q) => [q, { am: 9, pm: 9, odd: 9, heard: true }])) as Day['know'];
  return { week: 8, day: z?.day ?? 1, eve: o.eve, sky: z?.sky ?? 'clear', gears: z ? z.gears : s.gears, shift: [], know, who: o.who, seed: 100 + Math.max(0, o.n) };
}
export const runOf = (t: Trip): Run => ({ score: t.score, fare: t.money, picked: t.counts.picked, home: t.counts.home, late: t.counts.late, left: t.counts.left + (t.d.who ? t.counts.unseen : 0), wait: t.counts.wait, shake: t.counts.shake });
export const both = (a: Run | null, b: Run): Run => (a ? { score: a.score + b.score, fare: a.fare + b.fare, picked: a.picked + b.picked, home: a.home + b.home, late: a.late + b.late, left: a.left + b.left, wait: a.wait + b.wait, shake: a.shake + b.shake } : b);
/** Whether a set day came out as asked. */
export function met(n: number, r: Run): boolean { const z = PUZZLES[n]; return !!z && r.left <= (z.left ?? 99) && r.late <= (z.late ?? 99) && r.score >= (z.score ?? -99); }

/** Books a run of the line; tells whose habits are new in the notebook. */
export function book(s: Saved, t: Trip): { run: Run; learnt: Id[]; kept: Run | null; week: number; day: number; eve: boolean } {
  const run = runOf(t), learnt = learn(t, s.know), was = { week: s.week, day: s.day, eve: s.eve, kept: s.morning }; if (s.tries > 1) run.fare /= 2;
  s.hearts += run.score; s.fares += run.fare; s.money += run.fare; s.runs++; s.missed = s.missed.filter((id) => !t.riders.some((q) => q.id === id && q.state === 'home')); s.ran = [];
  for (const q of t.riders) {
    if (q.state === 'missed') { if (!s.missed.includes(q.id)) s.missed.push(q.id); } else if (q.state === 'home') s.friend[q.id] = (s.friend[q.id] ?? 0) + (q.late <= q.ok ? 2 : 1);
    const l = (s.dots[q.id] ??= []); l.push([Math.round((q.at - t.sched[q.from]) * 10) / 10, s.eve ? 1 : 0]); if (l.length > 8) l.shift();
  }
  s.legRuns++; for (let k = 1; k < t.stops.length; k++) { const a = Math.min(STOPS.indexOf(t.stops[k]), STOPS.indexOf(t.stops[k - 1])), more = (t.lateAt[k] ?? 0) - Math.max(0, t.lateAt[k - 1] ?? 0); s.legs[a] = (s.legs[a] ?? 0) + Math.max(0, more); }
  if (!s.eve) { s.eve = true; s.morning = run; } else { s.eve = false; s.morning = null; s.day++; if (s.day > 4) { s.day = 4; s.rest = true; } }
  return { run, learnt, kept: was.kept, week: was.week, day: was.day, eve: was.eve };
}
export type Verdict = { passed: boolean; grade: number };
export const verdict = (s: Saved): Verdict => { const n = needOf(s.week); return { passed: s.hearts >= n, grade: s.hearts >= n * 1.4 ? 3 : s.hearts >= n * 1.2 ? 2 : s.hearts >= n ? 1 : 0 }; };
/** From Saturday to Monday. Tells whether the line has just been saved. */
export function monday(s: Saved): boolean {
  const v = verdict(s); s.rest = false; s.day = 0; s.eve = false; s.hearts = 0; s.fares = 0; s.legs = []; s.legRuns = 0; s.morning = null;
  if (!v.passed) { s.tries++; return false; }
  const key = 'w' + s.week; s.grades[key] = Math.max(s.grades[key] ?? 0, v.grade); s.tries = 1; s.week++; if (s.week === 9) { s.know = {}; s.dots = {}; s.shift = []; if (!s.ended) { s.ended = true; return true; } } if (s.week > 12) { s.week = 9; s.years++; s.know = {}; } return false;
}
