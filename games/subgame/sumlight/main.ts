// Sumlight. A small dungeon adventure in which every lock is a formula.
//
// maths.ts reads and works out formulas, asks*.ts make the questions of twelve school years, check-asks.mjs proves them.
// dungeon.ts holds the floors, tools and foes, arena.ts plays one room without drawing it, check-fights.mjs plays them all.
// formula.ts sets formulas, kit.ts is the look, sheets.ts the pages over the game, climb.ts the climb, words.ts every word.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { newGear, type Mode } from './arena';
import { ofGrade } from './asks';
import { Climb, RUN_KEY, yearName, type Kept, type Result } from './climb';
import { newNotes, type Notes } from './dungeon';
import { dress, Fig, FONTS, has, IMAGES, langOf, LAYER, Page, PAL, sfx, sparks, tick } from './kit';
import { bookSheet, storySheet } from './sheets';
import { MUSIC, SOUNDS } from './sounds';
import { say, T } from './words';

const YEAR_KEY = 'sumlight.year', BEST_KEY = 'sumlight.best', BOOK_KEY = 'sumlight.book';
let page: Page | null = null, climb: Climb | null = null;

/** The dark tower hall behind the menus. */
function backdrop(ctx: Ctx, name: 'title' | 'ending'): void {
  if (has(name)) new Fig(ctx, name, LAYER.floor).put(0, 0);
  else {
    const w = ctx.world;
    w.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 700, height: 1100, color: '#1c1838' }, layer: LAYER.floor });
    [230, 160, 96].forEach((radius, i) => w.spawn({ x: 0, y: 10, shape: { kind: 'circle', radius, color: ['#ffcf6b10', '#ffcf6b18', '#ffcf6b28'][i] }, layer: LAYER.floor + 1 + i * 0.1 }));
    new Fig(ctx, 'brazier', LAYER.floor + 2, 1.5).put(0, 10);
  }
  sparks.emitter('magic', { x: 0, y: -260, rate: 2, scale: 0.5, color: ['#fff6df', '#ffcf6b'], layer: LAYER.floor + 5 });
}
const book = (ctx: Ctx, grade: number): Notes['book'] => ctx.save.get<Record<string, Notes['book']>>(BOOK_KEY, {})[grade] ?? {};

function home(ctx: Ctx): void {
  const lang = langOf(ctx), p = (page = new Page(ctx, lang)), kept = ctx.save.get<Kept | null>(RUN_KEY, null), grade = ctx.save.get<number>(YEAR_KEY, 0), best = ctx.save.get<Record<string, number>>(BEST_KEY, {})[grade] ?? 0;
  const head = p.text(0, 330, say(T.title, lang), lang === 'en' ? 92 : 104, PAL.gold, 500, { one: true, font: 'title', gradient: ['#fff6df', '#ffc04a'], outline: { color: '#2a1c3a', width: 9 }, shadow: { color: '#0e0b22', dy: -5, blur: 10 } });
  p.text(0, 246, say(T.subtitle, lang), 24, PAL.cream, 480, { one: true, outline: { color: '#1c1838', width: 4 } });
  head.alpha = 0; void head.tween({ alpha: 1 }, 0.4);
  const go = (scene: string, data?: unknown) => (): void => { p.kill(); ctx.goto(scene, data); };
  let y = -136;
  if (kept) { p.button(0, y, 330, 72, `${say(T.goOn, lang)}  ${yearName(kept.notes.grade, lang)}`, go('play', kept), 'main', 28); y -= 84; }
  p.button(0, y, 330, kept ? 62 : 72, say(kept ? T.start : T.goFresh, lang), () => { p.kill(); years(ctx); }, kept ? 'side' : 'main', kept ? 25 : 30); y -= kept ? 74 : 84;
  p.button(-86, y, 158, 58, say(T.notebook, lang), () => { p.kill(); const g = grade || 1; page = bookSheet(ctx, lang, { ...newNotes(g), book: book(ctx, g) }, ofGrade(g).map((k) => k.id), yearName(g, lang), () => home(ctx)); }, 'side', 23);
  p.button(86, y, 158, 58, say(T.rank, lang), () => ctx.platform.rank.show('year' + (grade || 1)), 'side', 23);
  if (best) p.text(0, y - 52, `${yearName(grade, lang)}  ${say(T.best, lang, best)}`, 20, PAL.cream, 420, { one: true, outline: { color: '#1c1838', width: 4 } });
  p.first(0);
}

/** Which questions, by school year. */
function years(ctx: Ctx): void {
  const lang = langOf(ctx), p = (page = new Page(ctx, lang)), last = ctx.save.get<number>(YEAR_KEY, 0);
  p.shade('a0'); p.panel(0, 0, 506, 830);
  p.flow(0, 354, say(T.pickYear, lang), 27, PAL.ink, 430, { bold: true });
  const row = (y: number, first: number, n: number): void => { for (let i = 0; i < n; i++) { const g = first + i; p.button(((i % 3) - 1) * 150, y - Math.floor(i / 3) * 80, 138, 68, yearName(g, lang), () => { p.kill(); ctx.save.set(YEAR_KEY, g); modes(ctx, g); }, g === last ? 'main' : 'side', 27); } };
  p.text(0, 288, say(T.primary, lang), 22, PAL.soft, 400, { one: true, bold: true }); row(234, 1, 6);
  p.text(0, 88, say(T.lower, lang), 22, PAL.soft, 400, { one: true, bold: true }); row(34, 7, 3);
  p.text(0, -32, say(T.upper, lang), 22, PAL.soft, 400, { one: true, bold: true }); row(-86, 10, 3);
  // What is waiting there: one question of the year chosen last, or of the first.
  p.button(0, -350, 190, 58, say(T.back, lang), () => { p.kill(); home(ctx); }, 'card', 24);
  const names = ofGrade(last || 1).slice(0, 6).map((k) => say(k.name, lang)).join(lang === 'en' ? ', ' : '、');
  p.text(0, -168, yearName(last || 1, lang), 20, PAL.ink, 420, { one: true, bold: true }); p.flow(0, -226, names, 19, PAL.soft, 430);
  p.first(last ? last - 1 : 0);
}

function modes(ctx: Ctx, grade: number): void {
  const lang = langOf(ctx), p = (page = new Page(ctx, lang));
  p.shade('a0'); p.panel(0, 10, 500, 640);
  p.flow(0, 268, say(T.pickMode, lang), 28, PAL.ink, 420, { bold: true });
  (['calm', 'usual', 'brave'] as Mode[]).forEach((m, i) => {
    const y = 170 - i * 116;
    p.button(0, y, 420, 100, '', () => { p.kill(); begin(ctx, grade, m); }, i ? 'card' : 'good');
    p.text(0, y + 18, say(T[m], lang), 28, PAL.ink, 380, { one: true, bold: true });
    p.text(0, y - 20, say(T[m + 'Line'], lang), 19, PAL.soft, 384, { one: true });
  });
  p.flow(0, -156, say(T.sameAsk, lang), 19, PAL.soft, 420);
  p.button(0, -240, 190, 58, say(T.back, lang), () => { p.kill(); years(ctx); }, 'side', 24);
  p.first(0);
}
function begin(ctx: Ctx, grade: number, mode: Mode): void {
  const notes = newNotes(grade);
  ctx.save.set('sumlight.owned', null);
  const kept: Kept = { gear: newGear(mode), notes, seed: ctx.random.int(1, 1e8), done: [], seen: [], at: 0, from: null, time: 0, falls: 0, told: 0 };
  ctx.platform.event('level_start', { grade, mode });
  ctx.goto('play', kept);
}
/** What this climb taught goes into the notebook for good. */
function remember(ctx: Ctx, grade: number, run: Notes['book']): void {
  const all = ctx.save.get<Record<string, Notes['book']>>(BOOK_KEY, {}), mine = (all[grade] ??= {});
  for (const [k, [a, b]] of Object.entries(run)) { const m = (mine[k] ??= [0, 0]); m[0] += a; m[1] += b; }
  ctx.save.set(BOOK_KEY, all);
}

export default defineGame({
  screen: { width: 540, height: 960, orientation: 'portrait' },
  assets: { images: IMAGES, fonts: FONTS, sounds: SOUNDS, music: MUSIC },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    use: { kind: 'button', label: 'Use', keys: ['Space', 'Enter', 'KeyJ'] },
    menu: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) { dress(ctx); backdrop(ctx, 'title'); ctx.audio.music('title', { volume: 0.5 }); home(ctx); },
      update(_ctx, dt) { tick(dt); page?.update(dt); },
      leave() { page = null; },
    },
    play: {
      controls: 'none',
      enter(ctx, data) {
        dress(ctx);
        const kept = data as Kept;
        climb = new Climb(ctx, langOf(ctx), kept, (r) => { remember(ctx, r.grade, kept.notes.book); ctx.goto('result', r); }, () => ctx.goto('title'));
      },
      update(_ctx, dt) { tick(dt); climb?.update(dt); },
      leave() { climb = null; },
    },
    result: {
      controls: 'none',
      async enter(ctx, data) {
        dress(ctx);
        const r = data as Result, lang = langOf(ctx), all = ctx.save.get<Record<string, number>>(BEST_KEY, {}), before = all[r.grade] ?? 0;
        backdrop(ctx, r.won ? 'ending' : 'title');
        ctx.audio.music(r.won ? 'ending' : 'title', { volume: 0.5 });
        if (r.score > before) { all[r.grade] = r.score; ctx.save.set(BEST_KEY, all); }
        ctx.platform.rank.submit(r.score, 'year' + r.grade);
        ctx.platform.event('game_over', { ...r });
        const sum = (): void => {
          const p = (page = new Page(ctx, lang)), min = Math.floor(r.time / 60), sec = ('0' + Math.floor(r.time % 60)).slice(-2);
          p.panel(0, -30, 480, 590);
          p.text(0, 206, say(r.won ? T.won : T.over, lang), 36, PAL.ink, 410, { one: true, bold: true });
          p.text(0, 160, `${yearName(r.grade, lang)}  ${say(T[r.mode], lang)}`, 21, PAL.soft, 410, { one: true });
          const score = p.text(0, 96, '0', 66, '#b8682a', 400, { one: true, font: 'maths', bold: true });
          p.text(0, 44, r.score > before ? say(T.newBest, lang) : say(T.best, lang, before), 22, PAL.soft, 400, { one: true });
          ([[T.solved, r.right], [T.learnt, r.learnt], [T.time, `${min}:${sec}`]] as const).forEach(([n, v], i) => { p.text((i - 1) * 146, -20, say(n, lang), 18, PAL.soft, 138, { one: true }); p.text((i - 1) * 146, -58, String(v), 31, PAL.ink, 138, { one: true, font: 'maths', bold: true }); });
          let shown = 0;
          const stop = ctx.time.every(0.04, () => { shown = Math.min(r.score, shown + Math.ceil(r.score / 24)); if (score.alive) score.setText(String(shown)); if (shown >= r.score) stop(); });
          p.button(0, -132, 320, 66, say(T.again, lang), () => { p.kill(); modes(ctx, r.grade); }, 'main', 28);
          if (r.won && r.grade < 12) p.button(0, -210, 320, 60, say(T.nextYear, lang, yearName(r.grade + 1, lang)), () => { p.kill(); ctx.save.set(YEAR_KEY, r.grade + 1); modes(ctx, r.grade + 1); }, 'side', 24);
          p.button(-82, -282, 154, 54, say(T.rank, lang), () => ctx.platform.rank.show('year' + r.grade), 'side', 21);
          p.button(82, -282, 154, 54, say(T.quit, lang), () => { p.kill(); ctx.goto('title'); }, 'side', 21);
          p.first(0);
        };
        await ctx.platform.ads.break();
        if (r.won) { sfx(ctx, 'win'); page = storySheet(ctx, lang, 5, say(T.won, lang), sum, false); } else sum();
      },
      update(_ctx, dt) { tick(dt); page?.update(dt); },
      leave() { page = null; },
    },
  },
});
