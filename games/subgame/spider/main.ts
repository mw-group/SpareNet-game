// Spider: the title, the menus, and the way between them and the table.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { known, openDeals } from './deals';
import { Game, LOOK, type Look, type Saved } from './game';
import { begun, records, solved, type Result } from './record';
import { MUSIC, SOUNDS } from './sounds';
import { Solver } from './solve';
import { KIT_IMAGES, SHEETS, Table } from './table';
import { LAYER, PAL, Page, clock, dress, langOf, type Line } from './ui';
import { T, say } from './words';

/** The kinds of the game: how many suits, and its name. */
const KINDS: [number, Line][] = [[1, T.one], [2, T.two2], [4, T.four4]];
const kindOf = (suits: number): Line => (KINDS.find((k) => k[0] === suits) ?? KINDS[0])[1];
const look = (ctx: Ctx): Look => ({ ...LOOK, ...ctx.save.get<Partial<Look>>('spider.look', {}) });
const kept = (ctx: Ctx): Saved | null => ctx.save.get<Saved | null>('spider.now', null);

let page: Page | null = null;
let game: Game | null = null;

/** Opens a page in the place of the one before. */
function open(ctx: Ctx): Page { page?.kill(); return (page = new Page(ctx)); }

let dealing = false;
/** A new deal by the present settings. The game left behind counts as lost once a card was moved in it. */
async function fresh(ctx: Ctx): Promise<void> {
  if (dealing) return;
  dealing = true;
  const { count } = await openDeals(ctx).finally(() => { dealing = false; });
  const { suits, sure } = look(ctx);
  let n = ctx.random.int(1, count);
  while (sure && known(n, suits) !== 'yes') n = (n % count) + 1;
  start(ctx, { n, suits, moves: [], time: 0 });
}
function start(ctx: Ctx, saved: Saved): void { ctx.save.set('spider.now', null); ctx.platform.event('level_start', { deal: saved.n, suits: saved.suits }); ctx.goto('play', { saved, fresh: true }); }

// ───────── Pages ─────────

function home(ctx: Ctx): void {
  const p = open(ctx), lang = langOf(ctx), l = look(ctx), old = kept(ctx), x = -262;
  p.text(x, 176, say(T.title, lang), lang === 'en' ? 74 : lang === 'ja' ? 58 : 74, PAL.cream, { font: 'title', room: 400, gradient: ['#fff9e6', '#f3cd7c'], shadow: { color: '#04120ccc', dy: -4, blur: 5 } });
  p.text(x, 118, say(T.under, lang), 21, PAL.cream, { room: 380, shadow: { color: '#04120ccc', dy: -2, blur: 3 } });
  let y = 48;
  if (old?.moves.length) { p.button(x, y, 320, 64, `${say(T.goOn, lang)}  ${clock(old.time)}`, () => ctx.goto('play', { saved: old, fresh: false }), 'main', 27); y -= 72; }
  p.button(x, y, 320, old?.moves.length ? 56 : 64, say(T.fresh, lang), () => void fresh(ctx), old?.moves.length ? 'side' : 'main', 27); y -= 62;
  p.choice(x, y, 324, KINDS.map((k) => say(k[1], lang)), KINDS.findIndex((k) => k[0] === l.suits), (i) => { ctx.save.set('spider.look', { ...l, suits: KINDS[i][0] }); home(ctx); }); y -= 58;
  p.button(x - 82, y, 156, 48, say(T.stats, lang), () => stats(ctx, () => home(ctx)), 'side', 20);
  p.button(x + 82, y, 156, 48, say(T.options, lang), () => options(ctx, () => home(ctx)), 'side', 20); y -= 56;
  p.button(x, y, 320, 48, say(T.help, lang), () => help(ctx, () => home(ctx)), 'side', 20);
}

function stats(ctx: Ctx, back: () => void): void {
  const p = open(ctx), lang = langOf(ctx), all = records(ctx);
  p.shade(); p.panel(0, 0, 780, 470);
  p.text(0, 190, say(T.stats, lang), 34, PAL.ink, { font: 'title' });
  KINDS.forEach(([suits, name], i) => {
    const r = all[suits], x = 20 + i * 138;
    p.text(x, 138, say(name, lang), 21, '#8a5a1c', { room: 130 });
    const values = [r.played, r.won, r.played ? Math.round((100 * r.won) / r.played) + '%' : '–', r.time ? clock(r.time) : '–', r.moves || '–', `${r.row} (${r.bestRow})`];
    values.forEach((v, k) => p.text(x, 98 - k * 40, String(v), 24, PAL.ink, { room: 130 }));
  });
  [T.played, T.wins, T.rate, T.bestTime, T.least, T.row].forEach((l, k) => p.text(-350, 98 - k * 40, say(l, lang), 21, PAL.soft, { align: 'left', room: 290 }));
  p.button(0, -186, 220, 54, say(T.back, lang), back, 'main'); p.back = back;
}

function options(ctx: Ctx, back: () => void, at = -1): void {
  const p = open(ctx), lang = langOf(ctx), l = look(ctx);
  p.shade(); p.panel(0, 0, 800, 500);
  p.text(0, 212, say(T.options, lang), 32, PAL.ink, { font: 'title' });
  const rows: [Line, Line[], number, (i: number) => Partial<Look>][] = [
    [T.oKind, KINDS.map((k) => k[1]), KINDS.findIndex((k) => k[0] === l.suits), (i) => ({ suits: KINDS[i][0] })],
    [T.oSure, [T.sure, T.any], l.sure ? 0 : 1, (i) => ({ sure: !i })],
    [T.oSide, [T.left, T.right], l.right ? 1 : 0, (i) => ({ right: !!i })],
    [T.oSuits, [T.two, T.four], l.four ? 1 : 0, (i) => ({ four: !!i })],
    [T.oBack, [T.back0, T.back1, T.back2], l.back, (i) => ({ back: i })],
    [T.oFelt, [T.felt0, T.felt1, T.felt2], l.felt, (i) => ({ felt: i })],
  ];
  rows.forEach(([name, list, now, to], k) => {
    const y = 156 - k * 55;
    p.text(-364, y, say(name, lang), 20, PAL.soft, { align: 'left', room: 270 });
    p.choice(140, y, 460, list.map((w) => say(w, lang)), now, (i) => { ctx.save.set('spider.look', { ...l, ...to(i) }); options(ctx, back, p.pointed ? p.place : -1); }, 46);
  });
  p.button(0, -206, 220, 52, say(T.back, lang), back, 'main'); p.back = back;
  if (at >= 0) { p.first(at); p.point(); } else p.first(rows.reduce((n, r) => n + r[1].length, 0));
}

function help(ctx: Ctx, back: () => void): void {
  const p = open(ctx), lang = langOf(ctx), device = ctx.input.device;
  p.shade(); p.panel(0, 0, 820, 500);
  p.text(0, 208, say(T.help, lang), 32, PAL.ink, { font: 'title' });
  const lines = [T.goal, T.help1, T.help2, T.help3, device === 'touch' ? T.touch : device === 'pad' ? T.pad : T.keys, T.help4];
  let y = 172;
  for (const l of lines) { const a = p.text(0, 0, say(l, lang), 19.5, l === T.goal ? PAL.ink : PAL.soft, { align: 'left', wrap: 710 }); a.y = y - a.height / 2; y -= a.height + 8; }
  p.button(0, -204, 220, 52, say(T.back, lang), back, 'main'); p.back = back;
}

/** The menu during a game. */
function pause(ctx: Ctx): void {
  const g = game;
  if (!g) return;
  g.leave();
  const p = open(ctx), lang = langOf(ctx), again = (): void => pause(ctx);
  ctx.platform.mayLeave(true);
  // Changed cards or table: lay the same game out anew.
  const go = (): void => { if (JSON.stringify(look(ctx)) !== shown) { g.leave(); ctx.goto('play', { saved: g.saved, fresh: false }); } else { page?.kill(); page = null; ctx.platform.mayLeave(false); } };
  p.shade(); p.panel(0, 20, 600, 448);
  p.text(0, 196, say(T.paused, lang), 32, PAL.ink, { font: 'title' });
  const fact = p.text(0, 156, `${say(T.deal, lang, g.saved.n)}  ·  ${say(kindOf(g.saved.suits), lang)}  ·  ${say(T[`known_${g.verdict}`], lang)}`, 19, PAL.soft, { room: 540 });
  p.button(0, 102, 380, 60, say(T.resume, lang), go, 'main', 27);
  let asked = false;
  p.button(0, 38, 380, 50, say(T.ask, lang), () => {
    if (asked) return;
    asked = true; fact.setText(say(T.asking, lang));
    const s = new Solver(g.state, [12, 60, 250, 600]);
    let left = 5;
    p.tick = (dt) => {
      const until = Date.now() + 9;
      while (!s.verdict && Date.now() < until) s.run(20);
      left -= dt;
      if (!s.verdict && left > 0) return;
      p.tick = null; asked = false;
      fact.setText(say(T[`still_${s.verdict ?? 'unknown'}`], lang)); fact.scaleX = fact.scaleY = Math.min(1, 540 / fact.width);
    };
  }, 'side', 21);
  p.button(-97, -22, 186, 50, say(T.fresh, lang), () => void fresh(ctx), 'side', 21);
  p.button(97, -22, 186, 50, say(T.same, lang), () => start(ctx, { n: g.saved.n, suits: g.saved.suits, moves: [], time: 0 }), 'side', 21);
  p.button(-97, -80, 186, 50, say(T.options, lang), () => options(ctx, again), 'side', 21);
  p.button(97, -80, 186, 50, say(T.stats, lang), () => stats(ctx, again), 'side', 21);
  p.button(-97, -138, 186, 50, say(T.help, lang), () => help(ctx, again), 'side', 21);
  p.button(97, -138, 186, 50, say(T.home, lang), () => { g.leave(); ctx.goto('title'); }, 'side', 21);
  p.back = go;
}
/** The look the present table was laid out with. */
let shown = '';

function result(ctx: Ctx, r: Result): void {
  const p = open(ctx), lang = langOf(ctx), s = (game as Game).saved;
  p.panel(0, 0, 520, 316);
  p.text(0, 112, say(T.won, lang), 42, '#9a5b12', { font: 'title', room: 440 });
  p.text(0, 70, `${say(T.deal, lang, s.n)}  ·  ${say(kindOf(s.suits), lang)}`, 18, PAL.soft, { room: 440 });
  ([[T.time, clock(r.time), r.newTime, clock(r.bestTime)], [T.movesName, String(r.moves), r.newMoves, String(r.bestMoves)]] as const).forEach(([name, v, isNew, best], i) => {
    const x = i ? 118 : -118;
    p.text(x, 38, say(name, lang), 18, PAL.soft); p.text(x, 5, v, 38, PAL.ink);
    p.text(x, -27, isNew ? say(T.newBest, lang) : `${say(T.best, lang)} ${best}`, 18, isNew ? '#b3541a' : PAL.soft, { room: 210 });
  });
  if (r.row > 1) p.text(0, -56, say(T.streak, lang, r.row), 18, '#8a5a1c', { room: 440 });
  p.button(-84, -104, 260, 60, say(T.next, lang), () => { void ctx.platform.ads.break().then(() => fresh(ctx)); }, 'main', 26);
  p.button(134, -104, 156, 54, say(T.home, lang), () => ctx.goto('title'), 'side', 20);
}

// ───────── The game ─────────

export default defineGame({
  screen: { width: 960, height: 540, orientation: 'landscape' },
  assets: {
    images: { ...KIT_IMAGES, title: 'img/title.png', felt0: 'img/felt0.png', felt1: 'img/felt1.png', felt2: 'img/felt2.png' },
    sheets: SHEETS, sounds: SOUNDS, music: MUSIC,
    fonts: { title: { ja: 'fonts/title.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: 'fonts/text.ttf' },
    later: ['cards4', 'felt0', 'felt1', 'felt2'],
  },
  // In this order a gamepad has them on A, X, B, Y and the right shoulder.
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter'] },
    draw: { kind: 'button', label: 'Stock', keys: ['Space'] },
    back: { kind: 'button', label: 'Back', keys: ['Backspace'] },
    undo: { kind: 'button', label: 'Undo', keys: ['KeyZ', 'KeyU'] },
    hint: { kind: 'button', label: 'Hint', keys: ['KeyH'] },
    finish: { kind: 'button', label: 'Finish', keys: ['KeyF'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        dress(ctx);
        ctx.world.spawn({ x: 0, y: 0, image: 'title', size: { width: 960, height: 540 }, layer: LAYER.back });
        // A row of spades from the real pack lies fanned on the table.
        const t = new Table(ctx, [12, 11, 10, 9, 8], { size: 1.5, back: 0, four: false });
        t.views.forEach((v, i) => { const a = 26 - i * 13, r = (a * Math.PI) / 180; t.drop(v, { x: 196 - Math.sin(r) * 330, y: -330 + Math.cos(r) * 330, z: i, up: true }); v.actor.angle = a; });
        ctx.audio.music('lamplight', { volume: 0.4 });
        home(ctx);
      },
      update(_ctx, dt) { page?.update(dt); },
      leave() { page?.kill(); page = null; },
    },
    play: {
      controls: 'none',
      async enter(ctx, data) {
        const { saved, fresh: isNew } = data as { saved: Saved; fresh: boolean }, l = look(ctx);
        dress(ctx);
        await openDeals(ctx);
        await ctx.load(['felt' + l.felt, ...(l.four ? ['cards4'] : [])]);
        shown = JSON.stringify(l);
        ctx.audio.music('lamplight', { volume: 0.4 });
        game = new Game(ctx, saved, l, isNew, () => pause(ctx), () => {
          const r = solved(ctx, saved);
          ctx.platform.event('level_end', { deal: saved.n, suits: saved.suits, won: true, ...r });
          ctx.platform.event('game_over', { won: true, time: r.time, moves: r.moves });
          result(ctx, r);
        });
      },
      update(ctx, dt) {
        const closed = !page;
        page?.update(dt);
        game?.update(dt, closed && !page);
        if (game?.saved.moves.length && !game.saved.counted) begun(ctx, game.saved);
      },
      leave() { game?.leave(); page?.kill(); page = null; game = null; },
    },
  },
});
