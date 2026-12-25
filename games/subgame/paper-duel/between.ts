// Paper Duel, the scenes between battles: choosing a card, the quiet desk, the deck.

import type { Ctx } from '../../../engine/api/core';
import * as FX from './effects';
import { BLUE, CREAM, GOLD, Group, INK, L, PLUM, RED, Stage } from './kit';
import { look } from './look';
import { deskTop, follow, lookUp, makeCard, road, startMusic } from './pieces';
import { costOf, HEART, REST, type Run } from './rules';
import { hear } from './sounds';
import { cardName, cardText, wrap } from './words';

export function offerScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  s.menu = true;
  startMusic(ctx);
  const run = data as Run;
  deskTop(s);
  road(s, run);
  s.sign(0, 520, s.say('offer'), 54, CREAM, L.hud);
  s.text(0, 450, `${s.say('heart')} ${run.heart} / ${HEART}   ·   ${s.say('score', run.score)}`, 28, GOLD, L.hud);
  s.skin('note', 0, -190, 690, 168, L.hud);
  const info = s.text(0, -190, '', 26, INK, L.hud + 1);
  const cards = run.offer!;
  let chosen = 0, up = 0, gone = 0;
  const mark = (): void => info.setText(cardName(cards[chosen], s.lang) + '\n' + wrap(cardText(cards[chosen], s.lang), 25));
  const views = cards.map((c, i) => {
    const x = -226 + i * 226;
    const g = makeCard(s, c, x, 140, L.card, ['card', c.id, c.up ? 'up' : 'plain']);
    ctx.world.spawn({ x: x, y: 140, tags: ['button', 'pick-' + i] });
    const area = s.box(x, 140, 214, 340, '#ffffff', L.card + 1);
    area.alpha = 0.004;
    s.spot(area, () => { if (gone) return; hear(ctx, 'pick', { volume: 0.85 }); chosen = i; up = 0; mark(); }, { w: 0, enter: true, next: 'take' });
    return g;
  });
  const rings = cards.map((_, i) => s.box(-226 + i * 226, 150, 232, 340, GOLD, L.desk, 28));
  s.each((dt) => {
    views.forEach((g, i) => {
      g.scale += ((i === chosen ? 1.45 : 1.25) - g.scale) * Math.min(1, dt * 12);
      if (i === chosen) { up = Math.min(1, up + dt / 0.5); lookUp(g, up); } else lookUp(g, 0);
      // The card that is taken slides down into the deck.
      const k = i === chosen ? gone * gone : 0;
      if (k) g.scale = 1.45 - 1.1 * k;
      g.at((-226 + i * 226) * (1 - k), 145 + (i === chosen ? 5 : 0) + 2.5 * Math.sin(ctx.time.now * 1.1 + i * 1.4) - 860 * k);
      rings[i].alpha = i === chosen && !gone ? 0.85 : 0;
    });
  });
  mark();
  const go = (): void => { run.offer = null; run.at++; void follow(ctx, run); };
  s.button(0, -345, 440, 100, s.say('take'), RED, L.hud, 'take', () => {
    if (gone) return;
    gone = 0.01;
    hear(ctx, 'draw', { volume: 0.85 });
    views[chosen].layer = L.fly;
    void s.run(0.38, (k) => { gone = Math.max(0.01, k); }).then(() => { run.deck.push(cards[chosen]); go(); });
  });
  s.button(0, -465, 300, 80, s.say('skip'), PLUM, L.hud, 'skip', () => { if (!gone) { gone = 0.01; go(); } });
}

export function deskScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  s.menu = true;
  startMusic(ctx);
  const run = data as Run;
  deskTop(s);
  road(s, run);
  s.sign(0, 520, s.say('desk'), 56, CREAM, L.hud);
  s.text(0, 452, s.say('deskText'), 27, GOLD, L.hud);
  const heart = new Group(ctx, look('heart'), -104, 360, L.hud);
  let glad = 0, done = false;
  s.each((dt) => {
    glad = Math.max(0, glad - dt / 0.7);
    heart.scale = 0.9 + 0.025 * Math.sin(ctx.time.now * 2) + 0.35 * Math.sin(glad * Math.PI);
    heart.refresh();
  });
  const count = s.sign(34, 360, `${run.heart} / ${HEART}`, 42, CREAM, L.hud);
  const rest = (): void => {
    if (done) return;
    done = true;
    hear(ctx, 'mend', { volume: 0.85 });
    glad = 1;
    s.fx.burst(FX.mend, -104, 360, { layer: L.hud + 1 });
    const before = run.heart;
    run.heart = Math.min(HEART, run.heart + REST);
    run.at++;
    void s.run(0.6, (k) => count.setText(`${Math.round(before + (run.heart - before) * k)} / ${HEART}`)).then(() => s.run(0.3, () => undefined)).then(() => follow(ctx, run));
  };
  const rows: [string, string, string, string, () => void][] = [
    ['rest', 'heart', s.say('rest', Math.min(REST, HEART - run.heart)), RED, rest],
    ['improve', 'crease', s.say('improve'), BLUE, () => { if (!done) ctx.goto('cards', { run: run, what: 'improve' }); }],
    ['remove', 'unfold', s.say('remove'), PLUM, () => { if (!done) ctx.goto('cards', { run: run, what: 'remove' }); }],
  ];
  rows.forEach(([tag, icon, label, color, fn], i) => {
    const y = 180 - i * 172;
    s.button(62, y, 470, 116, label, color, L.hud, tag, fn);
    s.pic('title-sheet', -250, y, L.hud + 1, 0.24);
    const g = new Group(ctx, look(icon), -250, y, L.hud + 2);
    g.scale = 1;
    g.refresh();
  });
}

export function cardsScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  s.menu = true;
  const { run, what } = data as { run: Run; what: 'improve' | 'remove' };
  const better = what === 'improve';
  deskTop(s);
  s.sign(0, 625, s.say(better ? 'pickImprove' : 'pickRemove'), 44, CREAM, L.hud);
  const list = run.deck.filter((c) => !better || !c.up);
  let chosen = -1, up = 1, done = false;
  s.skin('note', 0, -430, 700, 160, L.hud);
  const info = s.text(0, -430, '', 25, INK, L.hud + 1);
  const mark = (): void => {
    const c = list[chosen];
    // An improved card is shown as it will be.
    const after = better ? { id: c.id, up: true } : c;
    const cheaper = costOf(after) < costOf(c) ? `   ${s.say('folds')} ${costOf(c)} > ${costOf(after)}` : '';
    info.setText(cardName(after, s.lang) + cheaper + '\n' + wrap(cardText(after, s.lang), 25));
  };
  const views = list.map((c, i) => {
    const x = -272 + (i % 5) * 136, y = 480 - Math.floor(i / 5) * 200;
    const g = makeCard(s, c, x, y, L.card, ['card', c.id, c.up ? 'up' : 'plain']);
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'pick-' + i] });
    const area = s.box(x, y, 130, 194, '#ffffff', L.card + 1);
    area.alpha = 0.004;
    s.spot(area, () => { if (done) return; hear(ctx, 'pick', { volume: 0.85 }); chosen = i; up = 0; mark(); }, { w: 0, enter: true, next: 'yes' });
    return g;
  });
  const ring = s.box(0, 0, 140, 204, GOLD, L.desk, 18);
  s.each((dt) => {
    ring.visible = chosen >= 0 && !done;
    up = Math.min(1, up + dt / 0.5);
    views.forEach((g, i) => {
      lookUp(g, i === chosen ? up : 0);
      g.scale += ((i === chosen ? (done ? 1.02 : 0.86) : 0.8) - g.scale) * Math.min(1, dt * 14);
      g.refresh();
      if (i === chosen) { ring.x = g.x; ring.y = g.y; }
    });
  });
  s.button(130, -590, 340, 92, s.say('yes'), RED, L.hud, 'yes', () => {
    if (done) return;
    if (chosen < 0) { hear(ctx, 'nope', { volume: 0.85 }); return; }
    done = true;
    const at = run.deck.indexOf(list[chosen]);
    if (better) run.deck[at] = { id: list[chosen].id, up: true };
    else run.deck.splice(at, 1);
    hear(ctx, better ? 'crease' : 'tear', { volume: 0.85 });
    run.at++;
    // Gold along the fold, or a sheet torn to pieces: seen before the road goes on.
    const g = views[chosen];
    s.fx.burst(better ? FX.crease : FX.torn, g.x, g.y, { layer: L.card + 2 });
    if (better) up = 0; else void s.run(0.15, (k) => g.fade(1 - k));
    void s.run(0.8, () => undefined).then(() => follow(ctx, run));
  });
  s.button(-190, -590, 240, 80, s.say('back'), PLUM, L.hud, 'back', () => { if (!done) ctx.goto('desk', run); });
}
