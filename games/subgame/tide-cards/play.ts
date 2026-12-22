// Tide Solitaire, one level: taking cards, the tide, and what comes after.

import type { Ctx } from '../../../engine/api/core';
import { Card } from './cards';
import { DEALS } from './deals';
import { BLUE, CREAM, easeBack, easeOut, GOLD, GREEN, Group, INK, L, mix, PLUM, RED, Stage, W } from './kit';
import { LAYOUTS } from './layouts';
import { CARD_H, CARD_W, look, suit, type Part } from './look';
import { beach, Panel, progress, sea, showHelp, startMusic, total } from './pieces';
import { bail, canTake, CHAIN, covers, deal, dry, EXTRA, free, isRed, MOST_BUCKETS, PEARL, pointsOf, startOf, starsOf, stockLeft, stuck, take, topRow, turn, type State } from './rules';

const HUD_Y = 622;
/** Distance between two rows and between two columns of the beach. */
const ROW = 70;
const COL = 105;
const PILE = { x: 0, y: -330 };
const STOCK = { x: -236, y: -330 };
const PAIL = { x: 236, y: -330 };
const TRAY = -130;
const BIG = 1.35;
const UNDOS = 3;

export function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const level = (data as { level: number }).level;
  const d = deal(LAYOUTS[DEALS[level - 1][0]], DEALS[level - 1][1]);
  const cover = covers(d.layout);
  const saved = progress(ctx);
  const sound = (name: string, volume = 1, rate = 1): void => ctx.audio.play(name, { volume: volume, rate: rate });
  let state = startOf(d);
  let past: State[] = [];
  let undos = UNDOS;
  let blocked = false;
  let helped = false;
  let calm = 0;

  // ── places ──
  const rows = topRow(d.layout);
  const right = d.layout.places.reduce((m, p) => Math.max(m, p.x), 0), left = d.layout.places.reduce((m, p) => Math.min(m, p.x), 99);
  const baseY = 176 - (rows * ROW) / 2;
  const placeX = (i: number): number => (d.layout.places[i].x - (left + right) / 2) * COL;
  const placeY = (i: number): number => baseY + d.layout.places[i].row * ROW;
  /** The edge of the water stands just under the lowest dry row. */
  const edgeAt = (water: number): number => baseY + water * ROW - CARD_H / 2 - 8;

  beach(s);
  new Group(ctx, look('starfish'), 316, 486, L.floor);
  let edge = edgeAt(state.water);
  sea(s, L.water, TRAY - 20, () => edge);
  s.each((dt) => { edge += (edgeAt(state.water) - edge) * Math.min(1, dt * 7); });

  // ── the tray ──
  s.box(0, (TRAY - 700) / 2, W + 40, 700 + TRAY, '#d9a45f', L.tray);
  s.box(0, TRAY - 5, W + 40, 14, '#b77f3d', L.tray);
  for (const y of [-300, -470, -640]) s.box(0, y, W + 40, 4, '#c79250', L.tray);
  for (const p of [STOCK, PILE]) s.box(p.x, p.y, CARD_W * BIG + 14, CARD_H * BIG + 14, '#b77f3d', L.tray, 20);
  // The two kinds of cards and what they do to the water.
  const arrow = (x: number, up: boolean): Part[] => [['r', x - 7, 0, 21, 7, '#ffffff', 3, up ? 45 : -45], ['r', x + 7, 0, 21, 7, '#ffffff', 3, up ? -45 : 45]];
  for (const [x, up] of [[-172, true], [172, false]] as [number, boolean][]) {
    s.box(x, -178, 326, 52, CREAM, L.tray + 1, 26);
    s.box(x + 112, -178, 86, 40, BLUE, L.tray + 1, 20);
    new Group(ctx, [...suit(up ? 0 : 1, -128, 0, 0.8), ...suit(up ? 2 : 3, -94, 0, 0.8), ...arrow(112, up)], x, -178, L.tray + 1);
    s.text(x - 4, -178, s.say(up ? 'up' : 'down'), s.lang === 'en' ? 25 : 24, INK, L.tray + 1);
  }

  // ── head-up display ──
  s.box(0, HUD_Y + 8, W + 40, 132, BLUE, L.hud - 2);
  s.box(0, HUD_Y - 58, W + 40, 6, '#14719c', L.hud - 2);
  s.text(-250, HUD_Y + 6, s.say('level', level), 32, CREAM, L.hud);
  const leftText = s.text(0, HUD_Y + 6, '', 34, '#ffffff', L.hud);
  s.button(296, HUD_Y + 6, 92, 64, '', '#14719c', L.hud, 'pause', () => pause());
  for (const x of [287, 305]) s.box(x, HUD_Y + 6, 8, 28, CREAM, L.hud + 1, 3);
  s.text(-96, 520, s.say('inRow'), 25, '#7a6238', L.floor);
  const pips = Array.from({ length: CHAIN }, (_, i) => { s.dot(16 + i * 34, 520, 13, '#dcbf85', L.floor); const p = s.dot(16 + i * 34, 520, 13, GOLD, L.floor); return p; });
  const tip = level <= 2 ? 'tipA' : level <= 5 ? 'tipB' : d.stock.includes(PEARL) && level < 12 ? 'tipC' : 'tipD';
  s.text(0, -632, s.say(tip), 25, '#6b4a1f', L.tray + 1);

  // ── stock, bucket, undo ──
  const stockArt = [0, 1, 2].map((i) => { const g = new Group(ctx, look('back'), STOCK.x + 4 - i * 4, STOCK.y - 4 + i * 5, L.tray + 1); g.scale = BIG; g.refresh(); return g; });
  const stockText = s.text(STOCK.x, STOCK.y - 124, '', 32, '#ffffff', L.tray + 1);
  const pail = new Group(ctx, look('bucket'), PAIL.x, PAIL.y + 6, L.tray + 1);
  const pailText = s.text(PAIL.x, PAIL.y - 90, '', 30, '#ffffff', L.tray + 1);
  s.each(() => { pail.scale = state.buckets && state.water ? 1.5 + 0.02 * Math.sin(ctx.time.now * 2) : 1.4; pail.refresh(); });
  ctx.world.spawn({ x: STOCK.x, y: STOCK.y, tags: ['button', 'stock'] });
  ctx.world.spawn({ x: PAIL.x, y: PAIL.y, tags: ['button', 'pail'] });
  s.button(0, -520, 250, 72, '', PLUM, L.tray + 1, 'undo', () => undo());
  const undoText = s.text(0, -520, '', 29, '#ffffff', L.tray + 3);

  // ── cards ──
  let cards: (Card | null)[] = [];
  let pile: Card[] = [];
  const dealt = d.cards.map((c, i) => new Card(s, c, placeX(i), placeY(i), L.card + d.layout.places[i].row, ['place', 'p' + i]));
  cards = dealt;
  const show = (): void => {
    cards.forEach((c, i) => c?.mark(!free(state, i, cover), !dry(d, state, i)));
    leftText.setText(s.say('left', state.left));
    const n = stockLeft(d, state);
    stockText.setText(String(n));
    stockArt.forEach((g, i) => g.fade(n > i * 5 ? 1 : 0));
    pailText.setText(`${state.buckets} / ${MOST_BUCKETS}`);
    pail.fade(state.buckets ? 1 : 0.45);
    undoText.setText(s.say('undo', undos));
    const full = state.chain % CHAIN;
    pips.forEach((p, i) => { p.alpha = i < full ? 1 : 0; });
  };
  const onPile = (c: number): Card => { const g = new Card(s, c, PILE.x, PILE.y, L.tray + 1); g.scale = BIG; g.refresh(); return g; };
  pile = [onPile(state.open)];
  show();
  // The cards slide in from the side, row by row.
  dealt.forEach((c, i) => {
    const x = c.x, y = c.y;
    c.at(900, y);
    void s.run(0.3, (k) => c.at(mix(900, x, easeOut(k)), y), 0.05 * d.layout.places[i].row + 0.02 * d.layout.places[i].x);
  });

  /** A card flies to the open pile and the one below it goes away. */
  const fly = (g: Card, spin: number): void => {
    const x = g.x, y = g.y, k0 = g.scale;
    g.layer = L.fly;
    pile.push(g);
    void s.run(0.24, (k) => {
      const e = easeOut(k);
      g.angle = spin * (1 - e);
      g.scale = mix(k0, BIG, e);
      g.at(mix(x, PILE.x, e), mix(y, PILE.y, e) + 70 * Math.sin(k * Math.PI));
    }).then(() => {
      const n = pile.indexOf(g);
      if (n < 0) return;
      for (const old of pile.splice(0, n)) old.kill();
      g.layer = L.tray + 1;
    });
  };
  const flood = (before: number, x: number): void => {
    if (state.water === before) return;
    const up = state.water > before;
    sound(up ? 'up' : 'down', 0.8);
    for (let i = 0; i < 4; i++) s.spark(x - 240 + i * 160, edgeAt(state.water), '#ffffff', 2, 180, 500);
  };
  const remember = (): void => { past.push(state); calm = 0; };

  const pickCard = (i: number): void => {
    const c = cards[i];
    if (!c || !free(state, i, cover)) return;
    if (!canTake(d, state, i, cover)) {
      const wet = !dry(d, state, i);
      sound(wet ? 'splash' : 'nope', 0.8);
      if (wet) { s.spark(c.x, c.y - 30, '#8bd6f2', 8, 260, 700); s.shout(c.x, c.y + 40, s.say('wet'), 30, '#bfeaff', 0.2); }
      const x = placeX(i);
      void s.run(0.25, (k) => { if (cards[i] === c) c.at(x + 9 * Math.sin(k * Math.PI * 4) * (1 - k), c.y); });
      return;
    }
    remember();
    const before = state.water;
    state = take(d, state, i);
    cards[i] = null;
    sound('take', 1, 1 + 0.06 * Math.min(10, state.chain - 1));
    s.spark(c.x, c.y, isRed(d.cards[i]) ? '#ff9ba0' : '#ffffff', 7, 260, 500);
    if (state.chain > 1) s.shout(c.x, c.y + 40, '+' + 10 * Math.min(state.chain, 10), 32, GOLD, 0.15);
    c.mark(false, false);
    fly(c, c.x > 0 ? -25 : 25);
    if (state.chain % CHAIN === 0) {
      sound('bucket');
      s.shout(PAIL.x - 30, PAIL.y + 90, s.say('gotBucket'), 38, GOLD);
      s.spark(PAIL.x, PAIL.y, GOLD, 14, 380, 600);
    }
    flood(before, c.x);
    show();
    check();
  };
  const turnCard = (): void => {
    if (!stockLeft(d, state)) { sound('nope'); return; }
    remember();
    const before = state.water;
    state = turn(d, state);
    sound('turn');
    const g = new Card(s, state.open, STOCK.x, STOCK.y, L.fly);
    g.scale = BIG;
    fly(g, 0);
    flood(before, 0);
    show();
    check();
  };
  const useBucket = (): void => {
    if (!state.buckets || !state.water) { sound('nope'); return; }
    remember();
    const before = state.water;
    state = bail(state);
    sound('splash');
    s.spark(PAIL.x, PAIL.y + 40, '#43b4e4', 16, 420, 900);
    flood(before, 0);
    show();
    check();
  };
  const undo = (): void => {
    if (blocked) return;
    if (!undos || !past.length) { sound('nope'); return; }
    undos--;
    state = past.pop() as State;
    sound('undo');
    for (const g of pile) g.kill();
    pile = [onPile(state.open)];
    cards = d.cards.map((c, i) => {
      if (state.taken[i]) return null;
      if (cards[i]) return cards[i];
      return new Card(s, c, placeX(i), placeY(i), L.card + d.layout.places[i].row, ['place', 'p' + i]);
    });
    calm = 0;
    show();
  };
  const check = (): void => {
    if (!state.left) { blocked = true; void won(); } else if (stuck(d, state, cover)) { blocked = true; void lost(); }
  };

  // ── input ──
  let chosen = -1;
  const ring = s.box(5000, 0, CARD_W + 12, CARD_H + 12, GOLD, L.card - 1, 16);
  const able = (): number[] => d.cards.map((_, i) => i).filter((i) => canTake(d, state, i, cover)).sort((a, b) => placeX(a) - placeX(b));
  const near = (p: { x: number; y: number }, q: { x: number; y: number }, w: number, h: number): boolean => Math.abs(p.x - q.x) < w && Math.abs(p.y - q.y) < h;
  s.each((dt) => {
    ring.x = 5000;
    if (blocked) return;
    calm += dt;
    const p = ctx.input.pointer, key = ctx.input;
    if (p.pressed) {
      chosen = -1;
      if (near(p, STOCK, 90, 125)) turnCard();
      else if (near(p, PAIL, 100, 115)) useBucket();
      else {
        // The highest row lies on top.
        const hit = d.cards.map((_, i) => i).filter((i) => cards[i] && near(p, { x: placeX(i), y: placeY(i) }, COL / 2, CARD_H / 2)).sort((a, b) => placeY(b) - placeY(a));
        if (hit.length) pickCard(hit[0]);
      }
      return;
    }
    if (key.pressed('turn')) { turnCard(); return; }
    if (key.pressed('bucket')) { useBucket(); return; }
    if (key.pressed('undo')) { undo(); return; }
    const list = able();
    const step = (key.pressed('right') ? 1 : 0) - (key.pressed('left') ? 1 : 0);
    if (step && list.length) { const at = list.indexOf(chosen); chosen = list[at < 0 ? (step > 0 ? 0 : list.length - 1) : (at + step + list.length) % list.length]; }
    if (chosen >= 0 && !list.includes(chosen)) chosen = -1;
    if (chosen >= 0) {
      ring.x = placeX(chosen); ring.y = placeY(chosen); ring.layer = L.card + d.layout.places[chosen].row - 1;
      if (key.pressed('take')) pickCard(chosen);
      return;
    }
    // After a while without a move one possible card nods, or the stock does.
    if (calm > 7) {
      calm = 3.5;
      const g = list.length ? cards[list[0]] : stockLeft(d, state) ? stockArt[2] : null;
      if (g) void s.run(0.6, (k) => { if (g.parts.length && !blocked) { g.angle = 5 * Math.sin(k * Math.PI * 4) * (1 - k); g.refresh(); } });
    }
  });

  // ── panels ──
  const go = (n: number): void => { ctx.platform.event('level_start', { level: n }); ctx.goto('play', { level: n }); };
  const pause = (): void => {
    if (blocked) return;
    blocked = true;
    const p = new Panel(s, 640, s.say('paused'), BLUE);
    p.button(0, 170, 420, 92, s.say('goOn'), RED, 'resume', () => { p.close(); blocked = false; });
    p.button(0, 50, 420, 80, s.say('help'), GREEN, 'help', () => { p.close(); showHelp(s, () => { blocked = false; }); });
    p.button(0, -60, 420, 80, s.say('again'), GREEN, 'again', () => go(level));
    p.button(0, -170, 420, 80, s.say('toLevels'), GREEN, 'levels', () => ctx.goto('levels'));
  };

  const won = async (): Promise<void> => {
    // Cards from an advertisement help to win but give no stars and no points.
    const end = helped ? { ...state, next: d.stock.length } : state;
    const stars = starsOf(d, end), points = pointsOf(d, end), rest = stockLeft(d, end);
    const old = saved.best[level - 1] || 0;
    saved.best[level - 1] = Math.max(old, points);
    saved.stars[level - 1] = Math.max(saved.stars[level - 1] || 0, stars);
    saved.open = Math.max(saved.open, Math.min(DEALS.length, level + 1));
    for (let i = 0; i < saved.open; i++) { saved.best[i] = saved.best[i] || 0; saved.stars[i] = saved.stars[i] || 0; }
    ctx.save.set('progress', saved);
    ctx.platform.rank.submit(total(saved));
    ctx.platform.event('level_end', { level: level, won: true, score: points, stars: stars, rest: rest });
    // A crab walks over the empty beach.
    const crab = new Group(ctx, look('crab'), -500, 200, L.effect);
    void s.run(2.2, (k) => crab.at(mix(-480, 480, k), 190 + 8 * Math.abs(Math.sin(k * 40))));
    await s.run(0.9, () => undefined);
    sound('win');
    const last = level === DEALS.length;
    const p = new Panel(s, 700, s.say('won'), RED);
    for (let i = 0; i < 3; i++) {
      const x = (i - 1) * 140, y = 206 + (i === 1 ? 24 : 0);
      p.art(look('nostar'), x, y, 1.9);
      if (i < stars) void s.run(0.25 + i * 0.28, () => undefined).then(() => {
        const g = p.art(look('star'), x, y, 0.01);
        sound('star', 1, 1 + i * 0.12);
        s.spark(x, y, GOLD, 10, 420, 500);
        return s.run(0.25, (k) => { g.scale = Math.max(0.01, 1.9 * easeBack(k)); g.refresh(); });
      });
    }
    p.text(0, 100, s.say('saved', rest), 32, '#6c7a92');
    p.text(0, 42, last ? s.say('all') : s.say('score', points) + (points > old && old ? '   ' + s.say('record') : ''), last ? 36 : 40);
    p.button(0, -68, 440, 100, last ? s.say('toLevels') : s.say('next'), RED, 'next', () => {
      void ctx.platform.ads.break().then(() => { if (last) ctx.goto('levels'); else go(level + 1); });
    });
    p.button(-112, -200, 212, 80, s.say('again'), GREEN, 'again', () => go(level));
    p.button(112, -200, 212, 80, s.say(last ? 'toTitle' : 'toLevels'), GREEN, 'levels', () => ctx.goto(last ? 'title' : 'levels'));
  };

  const lost = async (): Promise<void> => {
    await s.run(0.6, () => undefined);
    sound('lose');
    const offered = !helped && ctx.platform.ads.rewardReady;
    const canUndo = undos > 0 && past.length > 0;
    const lines = [offered, canUndo, true, true].filter(Boolean).length;
    const p = new Panel(s, 190 + lines * 118, s.say('lost'), PLUM);
    const give = (): void => ctx.platform.event('level_end', { level: level, won: false, score: 0, left: state.left });
    let y = (190 + lines * 118) / 2 - 134;
    if (offered) {
      p.button(0, y, 540, 92, s.say('more', EXTRA), GOLD, 'more', () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (!seen) return;
          helped = true;
          d.stock.push(...d.spare);
          p.close();
          blocked = false;
          show();
        });
      });
      y -= 118;
    }
    if (canUndo) { p.button(0, y, 420, 84, s.say('undo', undos), PLUM, 'back', () => { p.close(); blocked = false; undo(); }); y -= 118; }
    p.button(0, y, 420, 92, s.say('again'), RED, 'again', () => { give(); void ctx.platform.ads.break().then(() => go(level)); });
    p.button(0, y - 112, 420, 80, s.say('toLevels'), GREEN, 'levels', () => { give(); ctx.goto('levels'); });
  };

  if (level === 1 && !saved.seen) {
    blocked = true;
    showHelp(s, () => { blocked = false; saved.seen = true; ctx.save.set('progress', saved); });
  }
}
