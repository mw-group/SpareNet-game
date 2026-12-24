// Which Stamp Went First, the title, the little book, the morning, and a sample of one's own.
import type { Actor, Ctx } from '../../../engine/api/core';
import { INKS, NIGHT, PAPER } from './art';
import { Desk } from './board';
import { easeBack, FAINT, L, Panel, Stage } from './kit';
import { ONLY, SAMPLES } from './levels';
import { music, showHelp, Who } from './pieces';
import { begin } from './play';
import { blots, count, load, next, open, store } from './progress';
import { fromCode, picture, shuffled, toCode, type Sample, type Stamp } from './rules';
import { hear } from './sounds';
import { CHAPTERS, ENDING, SEEN } from './words';

const pictureOf = (i: number): number[] => picture(SAMPLES[i].hand, SAMPLES[i].way);
const purse = (s: Stage): void => { s.sheet(274, 638, 144, 78, L.hud); s.pic('blot', 238, 638, L.hud + 1, 1.1); s.text(302, 639, String(blots(load(s.ctx))), 36, NIGHT, L.hud + 1); };

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx), to = next(p), begun = count(p) > 0;
  s.menu = true; s.first = 'start';
  music(ctx);
  s.pic('bg-title', 0, 0, L.back);
  const name = s.pic('name-' + s.lang, 0, 470, L.hud), sub = s.say('subtitle'), z = Math.min(36, 600 / s.wide(sub));
  void s.run(0.5, (k) => { name.scaleX = name.scaleY = easeBack(k); });
  s.sheet(0, 262, s.wide(sub) * z + 70, 70, L.hud, '#2a2349'); s.text(0, 263, sub, z, PAPER, L.hud + 1);
  // The four of the shop hop along the counter.
  const all = [0, 1, 2, 3].map((n) => new Who(s, n, (n - 1.5) * 172, -290, L.desk, 1.05));
  let t = 1.2, turn = 0;
  s.each((dt) => { t -= dt; if (t < 0) { t = 0.9; const w = all[turn++ % 4]; w.hop(0.9); void s.wait(0.33).then(() => { if (w.a.alive) s.fx.burst(PUFF(s), w.a.x, -362); }); } });
  s.button(0, -446, 440, 108, begun ? (to < 0 ? s.say(p.ended ? 'own' : 'book') : s.say('goOn')) : s.say('start'), 'red', L.hud, 'start', () => { if (to < 0) ctx.goto(p.ended ? 'own' : 'book'); else begin(ctx, to); });
  const more: [string, string][] = begun ? [['book', 'green'], ['help', 'dark'], ...(p.ended && to >= 0 ? [['own', 'blue'] as [string, string]] : [])] : [['help', 'dark']];
  more.forEach(([k, c], i) => { const last = i === 2 || more.length === 1; s.button(last ? 0 : (i - 0.5) * 320, i === 2 ? -652 : -554, last ? 440 : 300, 86, s.say(k), c, L.hud, k, () => { if (k === 'help') showHelp(s, () => { s.first = 'start'; }); else ctx.goto(k); }); });
}
const PUFF = (s: Stage): { image: string; count: number; speed: [number, number]; life: [number, number]; size: [number, number] } => ({ image: s.art.need('puff'), count: 5, speed: [40, 130], life: [0.2, 0.4], size: [14, 26] });

export function bookScene(ctx: Ctx, data?: { page?: number }): void {
  const s = new Stage(ctx), p = load(ctx), to = next(p), page = data?.page ?? (to < 0 ? 0 : Math.floor(to / 6)), chapter = CHAPTERS[page];
  s.menu = true; s.first = 'p' + (Math.floor(to / 6) === page ? to : page * 6);
  music(ctx);
  s.pic('bg-book', 0, 0, L.back);
  s.button(-300, 638, 92, 84, '', 'dark', L.hud, 'back', () => ctx.goto('title'), 'i-back');
  s.sheet(-22, 638, 420, 78, L.hud, '#2a2349'); s.text(-22, 639, s.say('book'), Math.min(38, 380 / s.wide(s.say('book'))), PAPER, L.hud + 1);
  purse(s);
  s.sheet(0, 30, 676, 1080, L.desk);
  s.text(0, 500, `${page + 1}  ${s.pick(chapter.name)}`, Math.min(52, 600 / s.wide(s.pick(chapter.name) + '1  ')), INKS[page % 3], L.desk + 1);
  s.text(0, 400, s.fold(s.pick(chapter.tale), 32, 580), 32, NIGHT, L.desk + 1);
  for (let k = 0; k < 6; k++) {
    const i = page * 6 + k, x = (k % 3 - 1) * 212, y = 210 - Math.floor(k / 3) * 300, done = !!p.done[i], can = open(p, i);
    const a = done ? ctx.world.spawn({ x: x + 5, y: y - 7, image: s.art.card('s' + i, pictureOf(i), 5), layer: L.desk + 2 }) : s.sheet(x, y, 176, 176, L.desk + 1, can ? '#fff6d8' : '#d9cbb0'), parts: Actor[] = [a];
    if (!done) parts.push(s.text(x, y, can ? '?' : '', 76, i === to ? INKS[0] : FAINT, L.desk + 2));
    if ((p.ways[i]?.length ?? 0) > 1) s.pic('lace', x, y, L.desk + 1);
    s.text(x, y - 124, String(i + 1), 32, i === to ? INKS[0] : NIGHT, L.desk + 1);
    if (done && p.done[i] > 3) s.pic('star', x + 48, y - 122, L.desk + 1, 1);
    if (can) s.tappable(parts, 'p' + i, 190, 190, () => { if (done) look(i); else begin(ctx, i); });
  }
  // Whoever spoke last about this page stands at its foot.
  let latest = -1; for (let k = 0; k < 6; k++) if (p.done[page * 6 + k]) latest = page * 6 + k;
  new Who(s, latest < 0 ? page : SEEN[latest][0], -240, -414, L.desk + 1);
  if (latest >= 0) s.text(64, -414, s.fold(s.pick(SEEN[latest][1]), 30, 410), 30, NIGHT, L.desk + 1);
  const turn = (d: number): void => { hear(ctx, 'page'); ctx.goto('book', { page: (page + d + 4) % 4 }); };
  s.button(-230, -596, 180, 100, '', 'blue', L.hud, 'prev', () => turn(-1), 'i-back'); s.button(230, -596, 180, 100, '', 'blue', L.hud, 'nextPage', () => turn(1), 'i-next');
  s.sheet(0, -596, 190, 84, L.hud); s.text(0, -595, `${page + 1} / 4`, 38, NIGHT, L.hud + 1);
  const look = (i: number): void => {
    const q = new Panel(s, 660, 980, ''), ways = p.ways[i]?.length ?? 0, [n, line] = SEEN[i];
    q.add(ctx.world.spawn({ x: 6, y: 246, image: s.art.card('s' + i, pictureOf(i), 12), layer: L.panel + 2 }));
    if (ways > 1) q.add(s.pic('lace', 0, 252, L.panel + 1, 2.36));
    const w = new Who(s, n, -232, -76, L.panel + 1); q.add(w.a); w.hop();
    const t = s.fold(s.pick(line), 32, 400); q.add(s.text(62, -76, t, 32, NIGHT, L.panel + 1));
    q.text(0, -214, ONLY[i] ? s.say('onlyWay') : ways > 1 ? s.say('twoWays') : s.say('moreWays'), 30, 'center', ways > 1 ? INKS[2] : FAINT);
    s.first = 'ok';
    q.button(-155, -340, 290, 100, s.say('again'), 'blue', 'again', () => begin(ctx, i)).button(155, -340, 290, 100, s.say('ok'), 'red', 'ok', () => { q.close(); s.first = 'p' + i; });
  };
}

export function endScene(ctx: Ctx): void {
  const s = new Stage(ctx), p = load(ctx);
  s.menu = true;
  music(ctx, 'dawn');
  p.ended = true; store(ctx, p);
  s.pic('bg-dawn', 0, 0, L.back);
  const all = [0, 1, 2, 3].map((n) => new Who(s, n, (n - 1.5) * 172, -290, L.desk, 1.05));
  // The finished pictures go up on the wall, one after the other.
  SAMPLES.forEach((_x, i) => { const a = ctx.world.spawn({ x: (i % 8 - 3.5) * 86, y: 330 - Math.floor(i / 8) * 90, image: s.art.card('s' + i, pictureOf(i), 5), layer: L.desk }); a.visible = false; void s.run(0.3, (k) => { a.visible = true; a.scaleX = a.scaleY = 0.42 * easeBack(k); a.angle = (i * 37) % 7 - 3; }, 0.6 + i * 0.09); });
  s.sheet(0, 540, 660, 220, L.hud);
  ENDING.forEach((l, i) => { const t = s.pick(l), a = s.text(0, 602 - i * 62, t, Math.min(38, 610 / s.wide(t)), i === 2 ? INKS[0] : NIGHT, L.hud + 1); a.alpha = 0; void s.run(0.8, (k) => { a.alpha = k; }, 1 + i * 1.6); });
  void s.wait(2.6).then(() => { hear(ctx, 'buy'); all.forEach((w, i) => { void s.wait(i * 0.12).then(() => w.hop(2)); }); });
  void s.wait(5.4).then(() => { s.first = 'end'; s.button(0, -500, 440, 112, s.say('close'), 'red', L.hud, 'end', () => { music(ctx); ctx.goto('title'); }); });
  ctx.platform.event('game_end', { pictures: count(p) });
}

// ── A sample of one's own: whatever is stamped can be stamped again ──
export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  let ink = 0, trick: Stamp | null = null;
  music(ctx);
  s.pic('bg-play', 0, 0, L.back);
  s.button(-300, 638, 92, 84, '', 'dark', L.hud, 'pause', () => ctx.goto('title'), 'i-back');
  const note = s.say('ownNote'); s.sheet(56, 638, 580, 78, L.hud); s.text(56, 639, note, Math.min(32, 540 / s.wide(note)), NIGHT, L.hud + 1);
  const palette = (): Stamp[] => Array.from({ length: 12 }, (_v, i) => ({ shape: i, color: ink }));
  const desk = new Desk(s, palette(), { reuse: true, place: (i) => [(i % 6 - 2.5) * 117, i < 6 ? -448 : -584, 0.8], can: () => { if (desk.placed.length < 9) return true; hear(ctx, 'nope'); return false; }, changed: () => bar() });
  let inks: Actor[] = [], more: Actor[] = [];
  const pots = (): void => { for (const a of inks) if (a.alive) a.kill(); inks = [0, 1, 2].flatMap((c) => { const x = c * 108 - 296, b = s.button(x, 534, 104, 100, '', c === ink ? 'lamp' : 'dark', L.hud, 'ink' + c, () => { ink = c; const k = desk.chosen; desk.deal(palette()); if (k >= 0) desk.choose(k); pots(); }); const d = s.pic('cell-' + c, x, 538, L.hud + 1, 0.76); return [...b, d]; }); };
  const bar = (): void => {
    for (const a of more) if (a.alive) a.kill();
    const n = desk.placed.length;
    more = [s.sheet(26, 534, 100, 84, L.hud, '#2a2349'), s.text(26, 535, `${n} / 9`, 32, PAPER, L.hud + 1), ...s.button(214, 534, 260, 92, s.say('peel'), n ? 'blue' : 'off', L.hud, 'peel', () => desk.peel(), 'i-turn'),
      ...s.button(-174, 418, 336, 88, trick ? s.say('trickOn') : s.say('trick'), n > 1 ? (trick ? 'lamp' : 'dark') : 'off', L.hud, 'trick', () => { if (n < 2) { hear(ctx, 'nope'); return; } trick = trick ? null : decoy(); hear(ctx, 'corner'); bar(); }),
      ...s.button(174, 418, 336, 88, s.say('enter'), 'green', L.hud, 'enter', () => enter()), ...s.button(0, 312, 684, 96, s.say('make'), n > 1 ? 'red' : 'off', L.hud, 'make', () => make())];
  };
  /** One that looks as if it might belong: a colour that is there, a shape that is not. */
  const decoy = (): Stamp => { const used = desk.placed.map((p) => p.st), free = Array.from({ length: 12 }, (_v, i) => i).filter((i) => !used.some((u) => u.shape === i)); return { shape: ctx.random.pick(free), color: ctx.random.pick(used).color }; };
  const made = (): Sample => shuffled([...desk.placed.map((p) => ({ st: p.st, x: p.x, y: p.y })), ...(trick ? [{ st: trick, x: 0, y: 0 }] : [])], desk.placed.length);
  const make = (): void => {
    if (desk.placed.length < 2) { hear(ctx, 'nope'); return; }
    const m = made(), code = toCode(m), q = new Panel(s, 660, 760, s.say('code')); s.first = 'ok'; hear(ctx, 'date');
    q.add(ctx.world.spawn({ x: 5, y: 100, image: s.art.card('own' + code, desk.picture, 9), layer: L.panel + 2 }));
    q.text(0, -138, (code.match(/.{1,4}/g) ?? []).join(' '), code.length > 12 ? 40 : 50, 'center', INKS[1]);
    q.button(-155, -270, 290, 100, s.say('play'), 'blue', 'play', () => ctx.goto('play', { friend: m })).button(155, -270, 290, 100, s.say('ok'), 'red', 'ok', () => q.close());
    ctx.platform.event('sample_made', { stamps: m.need, unused: !!trick });
  };
  const enter = (): void => {
    const q = new Panel(s, 660, 520, s.say('enter'), 120), bad = s.text(0, 72, '', 32, INKS[0], L.panel + 2); s.first = 'play'; q.add(bad);
    const field = ctx.ui.input({ anchor: 'center', dy: 176, width: 560, height: 96, size: 38, max: 30, placeholder: '', color: NIGHT, background: '#e2d3b4', onEnter: () => take() });
    const take = (): void => { const f = fromCode(field.value); if (!f) { hear(ctx, 'nope'); bad.setText(s.say('badCode')); return; } field.remove(); ctx.goto('play', { friend: f }); };
    q.button(-155, -44, 290, 96, s.say('back'), 'dark', 'ok', () => { field.remove(); q.close(); }).button(155, -44, 290, 96, s.say('play'), 'red', 'play', take);
  };
  pots(); bar();
}
