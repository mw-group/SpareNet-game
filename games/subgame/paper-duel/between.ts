// Paper Duel, the scenes between battles: choosing a card, the quiet desk, the deck.

import type { Ctx } from '../../../engine/api/core';
import { BLUE, CREAM, GOLD, Group, INK, L, RED, Stage } from './kit';
import { look } from './look';
import { BROWN, DARK_WOOD, deskTop, follow, makeCard, PLUM, road, startMusic, STRIP } from './pieces';
import { costOf, HEART, REST, type Run } from './rules';
import { cardName, cardText, wrap } from './words';

export function offerScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const run = data as Run;
  deskTop(s);
  road(s, run);
  s.text(0, 520, s.say('offer'), 52, CREAM, L.hud);
  s.text(0, 450, `${s.say('heart')} ${run.heart} / ${HEART}   ·   ${s.say('score', run.score)}`, 28, DARK_WOOD, L.hud);
  s.box(0, -190, 666, 156, INK, L.hud, 18);
  s.box(0, -190, 658, 148, STRIP, L.hud, 15);
  const info = s.text(0, -190, '', 26, INK, L.hud + 1);
  const cards = run.offer!;
  let chosen = 0;
  const mark = (): void => info.setText(cardName(cards[chosen], s.lang) + '\n' + wrap(cardText(cards[chosen], s.lang), 25));
  const views = cards.map((c, i) => {
    const x = -226 + i * 226;
    const g = makeCard(s, c, x, 140, L.card, ['card', c.id, c.up ? 'up' : 'plain']);
    ctx.world.spawn({ x: x, y: 140, tags: ['button', 'pick-' + i] });
    const area = s.box(x, 140, 214, 340, '#ffffff', L.card + 1);
    area.alpha = 0.004;
    area.onTap(() => { ctx.audio.play('pick'); chosen = i; mark(); });
    return g;
  });
  const rings = cards.map((_, i) => s.box(-226 + i * 226, 150, 238, 352, GOLD, L.desk, 24));
  s.each((dt) => {
    views.forEach((g, i) => {
      g.scale += ((i === chosen ? 1.45 : 1.25) - g.scale) * Math.min(1, dt * 12);
      g.at(-226 + i * 226, 145 + (i === chosen ? 5 : 0));
      rings[i].alpha = i === chosen ? 0.85 + 0.08 * Math.sin(ctx.time.now * 1.5) : 0;
    });
  });
  mark();
  const go = (): void => { run.offer = null; run.at++; follow(ctx, run); };
  s.button(0, -345, 440, 100, s.say('take'), RED, L.hud, 'take', () => { run.deck.push(cards[chosen]); go(); });
  s.button(0, -465, 300, 80, s.say('skip'), PLUM, L.hud, 'skip', go);
}

export function deskScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const run = data as Run;
  deskTop(s);
  road(s, run);
  // A lamp's light on the wood.
  s.dot(0, 60, 350, '#ffe7ae', L.back + 1).alpha = 0.22;
  s.dot(0, 60, 250, '#ffe7ae', L.back + 1).alpha = 0.22;
  s.text(0, 520, s.say('desk'), 54, CREAM, L.hud);
  s.text(0, 452, s.say('deskText'), 27, DARK_WOOD, L.hud);
  const heart = new Group(ctx, look('heart'), -90, 360, L.hud);
  heart.scale = 0.9;
  heart.refresh();
  s.text(30, 360, `${run.heart} / ${HEART}`, 42, CREAM, L.hud);
  const rest = (): void => { ctx.audio.play('mend'); run.heart = Math.min(HEART, run.heart + REST); run.at++; follow(ctx, run); };
  const rows: [string, string, string, string, () => void][] = [
    ['rest', 'heart', s.say('rest', Math.min(REST, HEART - run.heart)), RED, rest],
    ['improve', 'crease', s.say('improve'), BLUE, () => ctx.goto('cards', { run: run, what: 'improve' })],
    ['remove', 'unfold', s.say('remove'), PLUM, () => ctx.goto('cards', { run: run, what: 'remove' })],
  ];
  rows.forEach(([tag, icon, label, color, fn], i) => {
    const y = 180 - i * 172;
    s.button(50, y, 480, 124, label, color, L.hud, tag, fn);
    s.dot(-250, y, 70, BROWN, L.hud + 1);
    s.dot(-250, y, 64, CREAM, L.hud + 1);
    const g = new Group(ctx, look(icon), -250, y, L.hud + 2);
    g.scale = 0.9;
    g.refresh();
  });
}

export function cardsScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  const { run, what } = data as { run: Run; what: 'improve' | 'remove' };
  const better = what === 'improve';
  deskTop(s);
  s.text(0, 625, s.say(better ? 'pickImprove' : 'pickRemove'), 44, CREAM, L.hud);
  const list = run.deck.filter((c) => !better || !c.up);
  let chosen = -1;
  s.box(0, -430, 686, 146, INK, L.hud, 18);
  s.box(0, -430, 678, 138, STRIP, L.hud, 15);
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
    area.onTap(() => { ctx.audio.play('pick'); chosen = i; mark(); });
    return g;
  });
  const ring = s.box(0, 0, 140, 204, GOLD, L.desk, 18);
  s.each((dt) => {
    ring.visible = chosen >= 0;
    views.forEach((g, i) => {
      g.scale += ((i === chosen ? 0.86 : 0.8) - g.scale) * Math.min(1, dt * 14);
      g.refresh();
      if (i === chosen) { ring.x = g.x; ring.y = g.y; }
    });
  });
  s.button(130, -590, 340, 92, s.say('yes'), RED, L.hud, 'yes', () => {
    if (chosen < 0) { ctx.audio.play('nope'); return; }
    const at = run.deck.indexOf(list[chosen]);
    if (better) run.deck[at] = { id: list[chosen].id, up: true };
    else run.deck.splice(at, 1);
    ctx.audio.play(better ? 'crease' : 'tear');
    run.at++;
    follow(ctx, run);
  });
  s.button(-190, -590, 240, 80, s.say('back'), PLUM, L.hud, 'back', () => ctx.goto('desk', run));
}
