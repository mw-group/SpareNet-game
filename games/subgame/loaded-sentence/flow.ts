// What comes after what: a book from page to page, bookmarks, ink, the book without an end, the eight small tasks.
import type { Ctx } from '../../../engine/api/core';
import { blocksOf, type Fight, type Setup } from './fight';
import { clamp, type Hand, keep, type Run, type Saved } from './kit';
import { beltTask, bookPay, type Card, dice, endless, FIRST_WORDS, BOOKS, hearts, HAND, inkOf, isMark, LIMITS, offer, offers, pagePay, type Plan, read, type Rule, RULES, slotsOn, TASKS } from './rules';

export const rulesOf = (run: Run): Rule[] => RULES.filter((r) => run.rules.includes(r.id));
export function slotsFor(save: Saved, run: Run): number { if (run.kind === 'limit') return LIMITS[run.book].slots; if (run.kind === 'endless') return clamp(7 + save.own.slots + (run.page >= 7 ? 1 : 0), 5, 10); return slotsOn(save.own, run.page); }
/** Round and square cards allowed in the belt; fewer than places only under the rule of the quiet marks. */
export const roundsFor = (save: Saved, run: Run): number => slotsFor(save, run) + (run.rules.includes('free') ? -2 : 0);
export const fullLife = (save: Saved, run: Run): number => hearts(save.own, run.kind === 'book' ? run.book : 7);
export const oddOf = (run: Run): Rule['odd'] => rulesOf(run).reduce<NonNullable<Rule['odd']>>((a, r) => ({ ...a, ...r.odd }), {});
export const planOf = (run: Run): Plan => read(run.belt, oddOf(run));
export const strength = (save: Saved, run: Run): number => inkOf(save.own) * rulesOf(run).reduce((a, r) => a * (r.hit ?? 1), 1);

export function setupOf(save: Saved, run: Run): Setup {
  const base = { belt: run.belt, page: run.page, hearts: fullLife(save, run), life: run.life, ink: inkOf(save.own), seed: run.seed, rules: rulesOf(run) };
  if (run.kind === 'book') return { ...base, gentle: run.book === 0 && run.page === 0, book: run.book, crowd: run.page < 6 ? BOOKS[run.book].pages[run.page] : null, boss: run.page < 6 ? -1 : run.book, need: BOOKS[run.book].need, blocks: blocksOf(run.book, run.page) };
  if (run.kind === 'limit') { const l = LIMITS[run.book]; return { ...base, book: run.book, page: 5, crowd: l.crowd, boss: -1, need: l.need, ink: 1, hearts: 6, life: 6, blocks: blocksOf(run.book, 3) }; }
  const e = endless(run.page), book = e.boss >= 0 ? e.boss : (run.page * 3 + run.seed) % 8; return { ...base, book, page: e.boss >= 0 ? 6 : 1 + (run.page % 5), crowd: e.crowd, boss: e.boss, need: e.need, blocks: blocksOf(book, e.boss >= 0 ? 6 : run.page % 6) };
}

/** Fits a belt to its number of places; what does not fit goes to the margin, what lies there fills empty places. */
export function fitBelt(h: Hand, slots: number, fill = false): void { while (h.belt.length < slots) h.belt.push(null); while (h.belt.length > slots) { const c = h.belt.pop(); if (c) h.bench.unshift(c); } if (fill) for (let i = 0; i < h.belt.length && h.bench.length; i++) if (!h.belt[i]) h.belt[i] = h.bench.shift()!; }
export function newRun(save: Saved, kind: Run['kind'], book: number, bookmark = false): Run {
  save.salt = (save.salt * 7 + 13) % 9973; const seed = save.salt, d = dice(seed + 5), m = kind === 'book' && bookmark ? save.marks[book] : null, run: Run = { kind, book, page: 0, life: 0, stage: 'page', offer: [], rules: [], seed, told: false, belt: ['stone', 'comma', 'stone'], bench: [] };
  if (m) { run.page = m.page; run.belt = [...m.belt]; run.bench = [...m.bench]; run.stage = 'desk'; run.told = true; } else if (kind === 'limit') { run.belt = [...LIMITS[book].words]; run.stage = 'desk'; run.told = true; } else { const all: Card[] = kind === 'book' ? [...save.pins[book]] : []; for (let i = 0; i < save.own.mark + (kind === 'endless' ? 5 : 0); i++) all.push(offer(kind === 'book' ? book : 7, [...run.belt.filter((c): c is Card => !!c), ...all], 1, d)[0]); run.bench = all; if (all.length) run.stage = 'desk'; if (kind === 'endless') run.told = true; }
  fitBelt(run, slotsFor(save, run), kind === 'limit' ? false : !m); run.life = fullLife(save, run); save.run = run; return run;
}
/** Where a run goes on. */
export const goOn = (ctx: Ctx, save: Saved): void => { const r = save.run; if (!r) { ctx.goto('shelf'); return; } if (r.kind === 'book' && !r.told) { ctx.goto('talk', { kind: 'open', book: r.book }); return; } ctx.goto(r.stage === 'page' ? 'page' : r.stage === 'rule' ? 'rule' : 'desk'); };
export interface Ended { won: boolean; kind: Run['kind']; book: number; page: number; belt: (Card | null)[]; bench: Card[]; ink: number; tasks: Card[]; time: number; mark: boolean; record: boolean }

/** After a page: pays, checks the tasks of the album, offers new words or closes the book. */
export function afterPage(ctx: Ctx, save: Saved, run: Run, f: Fight): void {
  const won = f.done === 'won', done: Card[] = []; if (won) for (const c of new Set(run.belt.filter((v): v is Card => !!v))) if (!save.tasks.includes(c) && (TASKS[c](f.marks, f.plans[0]) || beltTask(c, run.belt, f.plans[0]))) { save.tasks.push(c); done.push(c); }
  const out: Ended = { won, kind: run.kind, book: run.book, page: run.page, belt: [...run.belt], bench: [...run.bench], ink: 0, tasks: done, time: f.t, mark: false, record: false }; ctx.platform.event('level_end', { kind: run.kind, book: run.book + 1, page: run.page + 1, won, seconds: Math.round(f.t) });
  if (run.kind === 'limit') { save.run = null; if (won && (!save.times[run.book] || f.t < save.times[run.book])) { save.times[run.book] = Math.round(f.t * 10) / 10; out.record = true; } keep(ctx, save); ctx.goto('over', out); return; }
  if (!won) { save.run = null; out.mark = run.kind === 'book' && !!save.marks[run.book]; if (run.kind === 'endless') { out.record = run.page > save.best; save.best = Math.max(save.best, run.page); ctx.platform.rank.submit(save.best); } keep(ctx, save); ctx.goto('over', out); return; }
  const heal = rulesOf(run).reduce((a, r) => a + (r.heal ?? 0), 0); run.life = run.kind === 'book' && run.book === 0 && run.page === 0 ? fullLife(save, run) : Math.min(fullLife(save, run), f.hearts + 1 + heal);
  if (run.kind === 'book') {
    const key = run.book * 10 + run.page; if (!save.paid.includes(key)) { save.paid.push(key); out.ink = pagePay(run.book); }
    if (run.page === 6) { const new1 = save.open <= run.book; if (new1) out.ink += bookPay(run.book); save.ink += out.ink; save.open = Math.max(save.open, run.book + 1); save.marks[run.book] = null; save.pins[run.book] = []; save.lines.push({ belt: run.belt.filter((c): c is Card => !!c), book: run.book, name: save.lines.length % 12 }); if (save.lines.length > 24) save.lines.shift(); out.record = new1; save.run = null; keep(ctx, save); ctx.goto('over', out); return; }
    save.ink += out.ink;
  } else { save.ink += 6; save.best = Math.max(save.best, run.page + 1); }
  run.page++; const wasBoss = run.kind === 'endless' && run.page % 7 === 0; if (wasBoss && run.rules.length < RULES.length) run.stage = 'rule'; else run.stage = 'offer'; const slots = slotsFor(save, run); fitBelt(run, slots); run.offer = nextOffer(save, run);
  if (run.kind === 'book' && (run.page === 3 || run.page === 6)) save.marks[run.book] = { page: run.page, belt: [...run.belt], bench: [...run.bench] }; keep(ctx, save); ctx.goto(run.stage === 'rule' ? 'rule' : 'desk', { tasks: done });
}
export function nextOffer(save: Saved, run: Run): Card[] {
  if (run.kind === 'book' && run.book === 0 && run.page === 1 && !save.seen.includes('heavy')) return ['heavy']; const hand = [...run.belt, ...run.bench].filter((c): c is Card => !!c), n = offers(save.own) + rulesOf(run).reduce((a, r) => a + (r.offers ?? 0), 0); if (hand.length >= HAND) return [];
  return offer(run.kind === 'book' ? run.book : 7, hand, Math.max(2, n), dice(run.seed * 31 + run.page * 7 + 1), run.kind === 'book' && run.book === 0 && run.page < 3 ? FIRST_WORDS.filter((c) => c !== 'bang') : undefined);
}
/** A word put into the book for the next try. */
export function pin(save: Saved, book: number, c: Card): void { if (save.pins[book].length >= 4) return; save.pins[book].push(c); const m = save.marks[book]; if (m && m.belt.filter(Boolean).length + m.bench.length < HAND) m.bench.push(c); }
export const roundsIn = (belt: (Card | null)[]): number => belt.filter((c) => c && !isMark(c)).length;
