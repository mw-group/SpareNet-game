// You Cut, I Choose, two people with one phone: each has a secret taste, six cakes, the cards are turned at the end.
import type { Ctx } from '../../../engine/api/core';
import { CHERRY, KIND, MILK, PLUM } from './art';
import { Board } from './board';
import { sketch } from './cake';
import { L, Panel, Stage } from './kit';
import { People } from './play';
import { bake, bestCuts, counts, dice, eating, worth, type Cake, type Cut, type Taste } from './rules';
import { hear, music } from './sounds';

const CARD = [[9, 5, 2, 1, 0], [8, 6, 1, 3, 1], [9, 3, 3, 1, 1]], STEPS = [0, 1, 2, 3, 5, 7, 9], KINDS = [0, 1, 2, 3, 4];
export function duoScene(ctx: Ctx): void {
  const s = new Stage(ctx), seed = Math.floor(Math.random() * 1e6), r = dice(seed), name = ['red', 'blue'].map((k) => s.say(k)), tint = [CHERRY, '#4f86d0']; music(ctx);
  const deal = (): Taste => { const w = [...CARD[Math.floor(r() * CARD.length)]]; for (let i = 4; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [w[i], w[j]] = [w[j], w[i]]; } return { w: w, plain: 10 }; };
  const likes = [deal(), deal()]; for (let i = 0; i < 20 && likes[0].w.indexOf(Math.max(...likes[0].w)) === likes[1].w.indexOf(Math.max(...likes[1].w)); i++) likes[1] = deal();
  ctx.world.spawn({ x: 0, y: 0, layer: L.back, image: s.art.cloth(3) }); const crowd = new People(s, [4, 5]), board = new Board(s), log: { c: Cake; cuts: Cut[]; got: number[] }[] = []; let turn = 0, done = false; const wins = ctx.save.get<number[]>('duo', [0, 0]);
  s.sheet(-50, 640, 590, 100, L.hud); s.button(304, 642, 88, 88, '', 'dark', L.hud + 1, 'pause', () => pause(), 'i-pause'); const heads = tint.map((c) => s.sign(-50, 642, '', 50, c, L.hud + 1)), dots = Array.from({ length: 6 }, (_, i) => s.pic('cake-no', (i - 2.5) * 50, 562, L.hud, 0.85));
  const title = (text: string, w: number): void => { turn = w; heads.forEach((h, i) => { h.visible = i === w; h.setText(text); h.scaleX = h.scaleY = Math.min(1, 540 / (s.wide(text) * 50)); }); void crowd.nod(w); };
  ctx.platform.event('level_start', { duo: true });
  const pause = (): void => { if (done || s.covered) return; ctx.platform.mayLeave(true); const q = new Panel(s, 580, 460, s.say('pause')), old = s.first; s.first = 'resume'; q.button(0, 40, 470, 100, s.say('resume'), 'red', 'resume', () => { q.close(); s.first = old; ctx.platform.mayLeave(false); }); q.button(0, -90, 470, 100, s.say('leave'), 'dark', 'leave', () => { ctx.platform.mayLeave(false); ctx.goto('title'); }); };
  /** The own card, once the other one looks away. */
  const card = (w: number, edit: boolean): Promise<void> => new Promise((end) => {
    const a = new Panel(s, 620, 460), who = s.say('hand', name[w]); a.add(s.sign(0, 130, who, Math.min(54, 540 / s.wide(who)), tint[w], L.panel + 1)); const al = s.say('alone'); a.text(0, 40, al, Math.min(36, 540 / s.wide(al))); s.first = 'show';
    a.button(0, -100, 480, 108, s.say('show'), w ? 'blue' : 'red', 'show', () => { a.close(); const open = (): void => {
      const q = new Panel(s, 660, 900, name[w]); KINDS.forEach((k, i) => { const y = 270 - i * 116, all = [s.sheet(0, y, 560, 106, L.panel + 1, MILK), s.pic('bit-' + k, -190, y, L.panel + 2, 0.94), s.sign(-80, y, String(likes[w].w[k]), 62, tint[w], L.panel + 2)]; for (let h = 0; h < Math.ceil(likes[w].w[k] / 2); h++) all.push(s.pic('heart', 10 + h * 48, y, L.panel + 2, 0.7)); if (edit) q.add(...s.tappable(all, 'k' + k, 560, 106, () => { const at = STEPS.findIndex((v) => v >= likes[w].w[k]); likes[w].w[k] = STEPS[(at + 1) % STEPS.length]; if (!likes[w].w.some((v) => v > 0)) likes[w].w[k] = 1; s.first = 'k' + k; q.close(); open(); })); else q.add(...all); });
      if (edit) { const t = s.say('write'); q.text(0, -300, t, Math.min(30, 580 / s.wide(t))); } q.button(0, -374, 400, 100, s.say('hide'), w ? 'blue' : 'red', 'ok', () => { q.close(); hear(ctx, 'page'); end(); }); }; s.first = 'ok'; open(); });
  });
  const peek = (): void => { if (s.covered) return; board.rest = true; const old = s.first; void card(turn, false).then(() => s.wait(0.2)).then(() => { board.rest = false; s.first = old; }); };
  const cake = async (i: number): Promise<void> => {
    const c = bake({ kinds: KINDS, count: 14 + (i > 3 ? 2 : 0) }, seed + i * 17), a = i % 2, b = 1 - a; dots[i].setImage(s.art.need(a ? 'cake-they' : 'cake-you')); await board.show(c);
    const own = s.button(-260, -640, 170, 100, '', 'gold', L.hud, 'peek', peek, 'heart'); title(s.say('cuts', name[a]), a);
    const cuts = await board.cut(1, { label: (q) => counts(c, q).map((v) => String(v.reduce((x, y) => x + y, 0))) }); for (const o of own) o.kill(); title(s.say('takes', name[b]), b);
    const own2 = s.button(-260, -640, 170, 100, '', 'gold', L.hud, 'peek', peek, 'heart'), k = await board.choose([0, 1], ['1', '2']); for (const o of own2) o.kill(); const at = [0, 0]; at[b] = k; at[a] = 1 - k;
    await Promise.all([board.send(k, crowd.x[b], 128, 0.62), board.send(1 - k, crowd.x[a], 128, 0.62)]);
    log.push({ c: c, cuts: cuts, got: [0, 1].map((w) => worth(c, cuts, likes[w])[at[w]]) });
    await Promise.all([0, 1].map(async (w) => { await s.wait(w * 0.35); const { eat, leave } = eating(c, cuts, at[w], likes[w]); for (let z = 0; z < Math.min(5, eat.length); z++) { crowd.mood(w, z ? 'calm' : 'yum'); hear(ctx, 'bite' + (1 + z % 3), { volume: 0.5 }); await board.bite(at[w], eat[z], crowd.x[w], crowd.mouth()); if (!z) { s.fx.burst({ image: s.art.need('heart'), count: 4, speed: [90, 190], angle: 90, spread: 70, life: [0.6, 0.9], size: [44, 20], gravity: -120 }, crowd.x[w], crowd.mouth() + 40); await s.wait(0.6); } } if (leave.length) crowd.mood(w, 'meh'); await board.finish(at[w], leave, crowd.x[w], 132); }));
    await s.wait(0.6); crowd.mood(0, 'calm'); crowd.mood(1, 'calm'); board.clear();
  };
  const run = async (): Promise<void> => {
    await new Promise<void>((go) => { const q = new Panel(s, 640, 640, s.say('duo')); q.text(0, 60, s.fold(s.say('duoHow'), 38, 540), 38); s.first = 'ok'; q.button(0, -220, 400, 104, s.say('ok'), 'red', 'ok', () => { q.close(); go(); }); });
    await card(0, true); await card(1, true); for (let i = 0; i < 6; i++) await cake(i); done = true; result();
  };
  const result = (): void => {
    ctx.platform.mayLeave(true); hear(ctx, 'win'); const sum = [0, 1].map((w) => log.reduce((q, o) => q + o.got[w], 0) / 6), d = sum[0] - sum[1], win = Math.abs(d) < 0.5 ? -1 : d > 0 ? 0 : 1; if (win >= 0) { wins[win]++; ctx.save.set('duo', wins); crowd.mood(win, 'yum'); }
    ctx.platform.event('level_end', { duo: true, red: Math.round(sum[0]), blue: Math.round(sum[1]) }); const q = new Panel(s, 690, 1290, win < 0 ? s.say('even') : s.say('wins', name[win])), on = L.panel + 1;
    [0, 1].forEach((w) => { const x = w ? 165 : -165; q.add(s.pic(`who-${4 + w}-${win === 1 - w ? 'calm' : 'yum'}`, x - 70, 470, on, 0.42), s.sign(x + 50, 470, sum[w].toFixed(1), 66, tint[w], on)); });
    log.forEach((o, i) => { const x = (i % 3 - 1) * 214, y = 310 - Math.floor(i / 3) * 224, a = i % 2, best = bestCuts(o.c, likes[a], [likes[1 - a]], dice(7), 700).cuts, n = 'sketch-' + i, p = ctx.world.spawn({ x: x, y: y, layer: on, image: sketch(s.art, n, o.c, o.cuts, best, KIND) }); p.scaleX = p.scaleY = 0.9; q.add(p, s.sign(x - 40, y - 104, String(Math.round(o.got[0])), 38, tint[0], on), s.sign(x + 40, y - 104, String(Math.round(o.got[1])), 38, tint[1], on)); });
    const t = s.say('cards'); q.text(0, -190, t, 32); [0, 1].forEach((w) => { const y = -258 - w * 84; q.add(s.sheet(0, y, 630, 76, on, '#e9def2'), s.sign(-270, y, '●', 40, tint[w], on + 1)); KINDS.forEach((k, j) => { const x = -220 + (j + 0.5) * 108; q.add(s.pic('bit-' + k, x - 24, y, on + 1, 0.52), s.sign(x + 24, y, String(likes[w].w[k]), 40, tint[w], on + 1)); }); });
    q.text(0, -424, `${name[0]} ${wins[0]} : ${wins[1]} ${name[1]}`, 34); s.first = 'again'; q.button(-160, -540, 300, 104, s.say('back'), 'dark', 'back', () => ctx.goto('title')); q.button(160, -540, 300, 104, s.say('again'), 'red', 'again', () => ctx.goto('duo'));
  };
  void run();
}
