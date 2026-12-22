// Paper Duel, the battle scene. The rules answer every action with a list of happenings; this
// scene shows them one after the other and lets the player act in between.

import type { Actor, Ctx } from '../../../engine/api/core';
import { BLUE, clamp, CREAM, easeBack, easeOut, GOLD, GREEN, Group, INK, L, mix, RED, Stage, W } from './kit';
import { look, type Part } from './look';
import { battlesDone, BROWN, CARD_H, CARD_W, DARK_WOOD, deskTop, draw, follow, guards, makeCard, Panel, PLUM, road, showHelp, startMusic, stick, STRIP } from './pieces';
import { Battle, BREATH, cardOf, costOf, enemyOf, fightScore, FOLDS, HEART, offer, PLACES, ROAD, type Beast, type Card, type Happening, type Run, type Table } from './rules';
import { cardName, cardText, ENEMY_WORDS, planText, wrap } from './words';

const PLACE_X = [-230, 0, 230];
const PLACE_Y = 112;
const HAND_Y = -415;
const FOE = { x: -90, y: 474 };
const STRIP_Y = -92;

interface BeastView { card: Card; group: Group; str: Actor; might: Actor; creases: Group | null; count: number; tag: Actor }
interface HandView { card: Card; group: Group; x: number; y: number; toX: number; toY: number; scale: number }

export function fightScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const run = data as Run;
  const enemy = enemyOf(run.enemies[run.at]);
  const battle = new Battle(run.deck, enemy, run.heart, run.level, () => ctx.random.next());
  const sound = (name: string, volume = 1): void => ctx.audio.play(name, { volume: volume });
  const foeScale = enemy.tier === 4 ? 2 : 1.8;
  let table: Table = battle.table();
  let busy = true;
  let covered = false;
  let helped = false;

  // ── the room and the enemy ──
  deskTop(s, true);
  road(s, run);
  const number = battlesDone(run.at) + 1;
  s.text(FOE.x, 584, (enemy.tier === 4 ? s.say('last') : s.say('battle', number)) + '  ·  ' + s.pick(ENEMY_WORDS[enemy.id].name), 27, INK, L.hud);
  s.dot(FOE.x, 384, 92, '#00000018', L.desk).scaleY = 0.2;
  const foe = new Group(ctx, look(enemy.id), FOE.x, FOE.y, L.beast);
  foe.scale = foeScale;
  let foeDx = 0, foeDy = 0, foeHurt = 0;
  s.each((dt) => {
    foeHurt = Math.max(0, foeHurt - dt * 5);
    foe.angle = foeHurt * 5 * Math.sin(ctx.time.now * 25);
    foe.at(FOE.x + foeDx, FOE.y + foeDy + 3 * Math.sin(ctx.time.now * 1.2));
  });

  const bar = (x: number, y: number, w: number, h: number, color: string): ((k: number) => void) => {
    s.box(x, y, w + 8, h + 8, INK, L.hud, (h + 8) / 2);
    const fill = s.box(x, y, w, h, color, L.hud + 1, h / 2);
    let k = 1, to = 1;
    s.each((dt) => {
      k += (to - k) * Math.min(1, dt * 9);
      fill.visible = to > 0;
      fill.scaleX = Math.max(h / w, k);
      fill.x = x - (w * (1 - fill.scaleX)) / 2;
    });
    return (v) => { to = clamp(v, 0, 1); };
  };
  const badge = (x: number, y: number, r: number, color: string): { set: (text: string) => void; bump: () => void } => {
    const all = [s.box(x, y, r * 2 + 6, r * 2 + 6, INK, L.hud + 2, r * 0.7), s.box(x, y, r * 2, r * 2, color, L.hud + 2, r * 0.6), s.text(x, y, '', r * 1.05, '#ffffff', L.hud + 3)];
    return {
      set: (t) => { all[2].setText(t); for (const a of all) a.visible = t !== ''; },
      bump: () => { void s.run(0.2, (k) => { for (const a of all) a.scaleX = a.scaleY = 1 + 0.35 * Math.sin(k * Math.PI); }); },
    };
  };

  const setFoe = bar(FOE.x, 352, 300, 26, RED);
  const foeText = s.text(FOE.x, 352, '', 23, '#ffffff', L.hud + 2);
  const armour = badge(FOE.x - 182, 352, 24, BLUE);
  const anger = badge(FOE.x + 182, 352, 24, '#b5532a');
  // What the enemy means to do, in words.
  s.box(222, 480, 244, 150, INK, L.hud, 22);
  s.box(104, 464, 30, 30, INK, L.hud, 4, 45);
  s.box(222, 480, 236, 142, CREAM, L.hud, 19);
  const planLine = s.text(222, 480, '', s.lang === 'en' ? 24 : 27, INK, L.hud + 1);

  // ── the desk ──
  const labels = PLACE_X.map((x, i) => {
    s.box(x, PLACE_Y, 206, 256, '#a97547', L.desk, 18);
    s.box(x, PLACE_Y, 198, 248, '#c4915f', L.desk, 15);
    ctx.world.spawn({ x: x, y: PLACE_Y, tags: ['button', 'place-' + i] });
    return s.text(x, PLACE_Y, s.say('empty'), 24, BROWN, L.desk + 2);
  });
  const glow = PLACE_X.map((x) => { const a = s.box(x, PLACE_Y, 214, 264, GOLD, L.desk + 1, 20); a.alpha = 0; return a; });

  // ── the player's strip ──
  s.box(0, STRIP_Y, W, 104, BROWN, L.hud - 2);
  s.box(0, STRIP_Y, W, 96, '#a26c40', L.hud - 2);
  const setHeart = bar(-202, STRIP_Y, 200, 28, '#e0564a');
  const heartIcon = new Group(ctx, look('heart'), -322, STRIP_Y, L.hud + 3);
  heartIcon.scale = 0.62;
  heartIcon.refresh();
  const heartText = s.text(-202, STRIP_Y, '', 24, '#ffffff', L.hud + 2);
  const guard = badge(-62, STRIP_Y, 27, BLUE);
  const sheets = Array.from({ length: 6 }, () => s.box(0, STRIP_Y, 30, 30, CREAM, L.hud + 1, 4, 45));
  const showFolds = (n: number): void => {
    const total = clamp(n, FOLDS, sheets.length);
    sheets.forEach((a, i) => { a.visible = i < total; a.x = 55 + (i - (total - 1) / 2) * (total > 4 ? 26 : 44); a.alpha = i < n ? 1 : 0.25; });
  };
  const endParts = s.button(238, STRIP_Y, 214, 76, s.say('endTurn'), RED, L.hud + 1, 'end', () => { void endTurn(); });

  s.box(0, -206, 706, 106, INK, L.hud - 1, 16);
  s.box(0, -206, 698, 98, STRIP, L.hud - 1, 13);
  const info = s.text(0, -206, '', 24, INK, L.hud);
  const tell = (text: string): void => info.setText(wrap(text, 28));
  const deckText = s.text(-250, -638, '', 24, DARK_WOOD, L.hud);
  const usedText = s.text(-80, -638, '', 24, DARK_WOOD, L.hud);
  s.button(284, -634, 104, 60, '', PLUM, L.hud, 'pause', () => pause());
  for (const x of [275, 293]) s.box(x, -634, 8, 26, CREAM, L.hud + 1, 3);

  // ── the enemy's aim ──
  let aims: Group[] = [];
  const showPlan = (t: Table): void => {
    for (const g of aims) g.kill();
    aims = [];
    const p = t.plan;
    if (!p) return;
    planLine.setText(planText(p, t.power - t.stuck, s.lang));
    for (const place of p.at) {
      const x = PLACE_X[place], y = PLACE_Y + 138;
      const color = p.kind === 'cut' ? '#8a2f6b' : p.kind === 'blow' ? '#3a8f82' : RED;
      const g = new Group(ctx, [['r', 0, 0, 56, 56, INK, 10, 45], ['r', 0, 0, 48, 48, color, 8, 45]], x, y, L.hud);
      if (p.kind === 'blow') g.add(new Group(ctx, [-6, 8].reduce<Part[]>((all, dy) => all.concat([['r', -7, dy, 22, 7, '#ffffff', 3, 45], ['r', 7, dy, 22, 7, '#ffffff', 3, -45]]), []), x, y, L.hud));
      else stick(s, g, 0, 0, String(Math.max(0, p.n + t.power - t.stuck)), 30, '#ffffff', L.hud + 1);
      aims.push(g);
    }
  };
  s.each(() => { for (const g of aims) { g.scale = 1.02 + 0.02 * Math.sin(ctx.time.now * 2); g.refresh(); } });

  // ── animals ──
  const beasts: (BeastView | null)[] = [null, null, null];
  const makeBeast = (b: Beast, place: number): BeastView => {
    const x = PLACE_X[place], y = PLACE_Y;
    const g = new Group(ctx, [['r', 4, -5, 180, 230, '#00000030', 12], ['r', 0, 0, 180, 230, CREAM, 12]], x, y, L.beast);
    draw(s, g, b.card.id, 0, 22, 1.5, L.beast + 1);
    g.add(new Group(ctx, [['r', -46, -86, 78, 42, GREEN, 12], ['r', 46, -86, 78, 42, guards(b.card) ? BLUE : RED, 12]], x, y, L.beast + 2));
    const str = stick(s, g, -46, -86, '', 29, '#ffffff', L.beast + 3);
    const might = stick(s, g, 46, -86, '', 29, '#ffffff', L.beast + 3);
    return { card: b.card, group: g, str: str, might: might, creases: null, count: -1, tag: ctx.world.spawn({ x: x, y: y, tags: ['beast', 'b' + place, b.card.id] }) };
  };
  const dropBeast = (place: number): void => {
    const v = beasts[place];
    if (!v) return;
    v.group.kill();
    v.creases?.kill();
    v.tag.kill();
    beasts[place] = null;
  };
  const showDesk = (t: Table): void => {
    t.desk.forEach((b, i) => {
      labels[i].visible = !b;
      if (!b) { dropBeast(i); return; }
      if (beasts[i]?.card !== b.card) { dropBeast(i); beasts[i] = makeBeast(b, i); }
      const v = beasts[i]!;
      v.str.setText(String(b.str));
      v.might.setText(t.might[i] + (b.card.id === 'rabbit' ? '×2' : ''));
      if (v.count === b.creases) return;
      v.creases?.kill();
      v.count = b.creases;
      const shown = Math.min(6, b.creases);
      v.creases = shown ? new Group(ctx, Array.from({ length: shown }, (_, k): Part => ['r', (k - (shown - 1) / 2) * 24, 0, 17, 17, GOLD, 2, 45]), PLACE_X[i], PLACE_Y - 54, L.beast + 3) : null;
    });
  };
  s.each(() => { for (const v of beasts) if (v) v.group.refresh(); });

  // ── the hand ──
  let hand: HandView[] = [];
  let chosen: HandView | null = null;
  let drag: { x: number; y: number; moved: boolean; before: HandView | null } | null = null;
  const layHand = (): void => {
    const gap = Math.min(142, (W - CARD_W - 16) / Math.max(1, hand.length - 1));
    hand.forEach((v, i) => {
      const x = (i - (hand.length - 1) / 2) * gap;
      // The chosen card is larger and must stay inside the screen.
      v.toX = v === chosen ? clamp(x, -272, 272) : x;
      v.toY = HAND_Y + (v === chosen ? 26 : 0);
      v.group.layer = v === chosen ? L.lifted : L.card + i;
    });
  };
  const showHand = (t: Table): void => {
    const next = t.hand.map((c) => hand.filter((v) => v.card === c)[0] ?? { card: c, group: makeCard(s, c, -250, -640, L.card, ['card', c.id, c.up ? 'up' : 'plain']), x: -250, y: -640, toX: 0, toY: HAND_Y, scale: 0.3 });
    for (const v of hand) if (next.indexOf(v) < 0) v.group.kill();
    hand = next;
    if (chosen && hand.indexOf(chosen) < 0) chosen = null;
    layHand();
  };
  s.each((dt) => {
    const p = ctx.input.pointer;
    for (const v of hand) {
      const held = v === chosen && !!drag && drag.moved;
      const k = Math.min(1, dt * (held ? 30 : 13));
      v.x += ((held ? p.x : v.toX) - v.x) * k;
      v.y += ((held ? p.y + 60 : v.toY) - v.y) * k;
      v.scale += ((v === chosen ? (held ? 0.85 : 1.1) : 1) - v.scale) * k;
      const alpha = costOf(v.card) > table.folds ? 0.6 : 1;
      if (v.group.alpha !== alpha) v.group.fade(alpha);
      v.group.scale = v.scale;
      v.group.at(v.x, v.y);
    }
    const need = chosen ? cardOf(chosen.card.id).need : 'none';
    const pulse = 0.8 + 0.1 * Math.sin(ctx.time.now * 2);
    glow.forEach((a, i) => { a.alpha = !busy && chosen && costOf(chosen.card) <= table.folds && (need === 'place' || (need === 'animal' && table.desk[i])) ? pulse : 0; });
    endParts[1].alpha = busy ? 0.55 : 1;
  });

  const choose = (v: HandView | null): void => {
    chosen = v;
    layHand();
    if (!v) { tell(s.say('choose')); return; }
    const need = cardOf(v.card.id).need;
    const how = costOf(v.card) > table.folds ? 'poor' : need === 'place' ? 'toPlace' : need === 'none' ? 'toUse' : table.desk.some((b) => b) ? 'toAnimal' : 'noAnimal';
    tell(cardText(v.card, s.lang) + '\n' + s.say(how));
  };

  // ── showing what happened ──
  const show = (t: Table): void => {
    table = t;
    setFoe(t.foe / t.foeMax);
    foeText.setText(t.foe + ' / ' + t.foeMax);
    armour.set(t.armour ? String(t.armour) : '');
    anger.set(t.power ? '+' + t.power : '');
    setHeart(t.heart / HEART);
    heartText.setText(t.heart + ' / ' + HEART);
    guard.set(t.guard ? String(t.guard) : '');
    showFolds(t.folds);
    deckText.setText(s.say('deck', t.deck));
    usedText.setText(s.say('used', t.used));
    showDesk(t);
    showHand(t);
    showPlan(t);
  };
  const wait = (t: number): Promise<void> => s.run(t, () => undefined);
  const pop = (x: number, y: number, text: string, color: string, size = 44): void => s.shout(x, y, text, size, color, 0.25);
  const lunge = (x: number): Promise<void> => s.run(0.1, (k) => { foeDx = (x - FOE.x) * 0.2 * k; foeDy = 34 - 90 * k; });
  const [MINT, SKY] = ['#8fe0a8', '#a9c8ff'];
  let from = -1;

  const act = async (h: Happening): Promise<void> => {
    const place = h.place ?? -1;
    const px = place >= 0 ? PLACE_X[place] : 0;
    const n = h.n ?? 0;
    if (h.what === 'hitFoe' || h.what === 'block') {
      // A folded dart flies from the animal, or from the hand.
      const x0 = from >= 0 ? PLACE_X[from] : 0, y0 = from >= 0 ? PLACE_Y + 60 : -260;
      const dart = new Group(ctx, [['r', 0, 0, 36, 12, '#ffffff', 2], ['r', -9, 0, 16, 24, '#d9dee8', 2, 20]], x0, y0, L.fly);
      dart.angle = (Math.atan2(FOE.y - y0, FOE.x - x0) * 180) / Math.PI;
      await s.run(0.14, (k) => dart.at(mix(x0, FOE.x, k), mix(y0, FOE.y, k)));
      dart.kill();
    }
    if (h.what === 'hitHeart' || h.what === 'hitBeast') { sound(h.what === 'hitBeast' ? 'smash' : n ? 'hurt' : 'block'); await lunge(px); }
    const v = place >= 0 ? beasts[place] : null;
    if (h.what === 'act') {
      from = place;
      if (v) await s.run(0.13, (k) => { v.group.y = PLACE_Y + 34 * Math.sin(k * Math.PI); });
      return;
    }
    show(h.table);
    switch (h.what) {
      case 'turn':
        if (n > 1) { s.shout(0, 20, s.say('yourTurn'), 58, CREAM, 0.35); sound('turn'); }
        await wait(0.3);
        break;
      case 'draw': sound('draw', 0.6); await wait(0.07); break;
      case 'play': sound('play'); from = -1; await wait(0.05); break;
      case 'fold': {
        const b = beasts[place];
        sound(n ? 'crease' : 'fold');
        s.spark(px, PLACE_Y, n ? GOLD : '#ffffff', 10, 380, 400);
        if (n) pop(px, PLACE_Y + 70, s.say('crease') + ' +1', GOLD, 36);
        // It opens out of a thin strip, as if unfolded.
        await s.run(0.24, (k) => { if (b) b.group.squash = Math.max(0.1, easeBack(k)); });
        break;
      }
      case 'hitFoe':
        foeHurt = 1;
        sound('hit', clamp(0.5 + n / 14, 0.5, 1));
        s.spark(FOE.x, FOE.y, '#ffffff', 8, 420);
        pop(FOE.x + ctx.random.range(-60, 60), FOE.y + ctx.random.range(10, 70), String(n), '#ffffff', clamp(40 + n * 1.6, 42, 84));
        if (n >= 10) ctx.camera.shake(3, 0.12);
        await wait(0.1);
        break;
      case 'block': sound('block'); armour.bump(); pop(FOE.x, FOE.y + 40, s.say('blocked'), SKY, 38); await wait(0.1); break;
      case 'guard': sound('guard'); guard.bump(); pop(-62, -36, '+' + n, SKY, 38); await wait(0.14); break;
      case 'mend': sound('mend'); pop(px, PLACE_Y + 20, '+' + n, MINT, 40); await wait(0.14); break;
      case 'crease': sound('crease'); pop(px, PLACE_Y + 70, s.say('crease') + ' +' + n, GOLD, 34); await wait(0.16); break;
      case 'gone': sound('tear'); s.spark(px, PLACE_Y, '#fffaf0', 18, 420, 700); await wait(0.18); break;
      case 'folds': sound('mend'); pop(55, -36, '+' + n, GOLD, 40); await wait(0.14); break;
      case 'heal': sound('mend'); pop(-202, -36, '+' + n, MINT); await wait(0.2); break;
      case 'stick': sound('stick'); s.spark(FOE.x, FOE.y - 40, '#fff3dc', 10, 200, 0); await wait(0.2); break;
      case 'skip': pop(FOE.x, FOE.y, s.say('skipped'), CREAM, 48); await wait(0.6); break;
      case 'foeTurn': await s.run(0.2, (k) => { foeDy = 34 * easeOut(k); }); break;
      case 'hitBeast': {
        const b = beasts[place];
        s.spark(px, PLACE_Y + 20, '#fff3dc', 8, 360);
        pop(px, PLACE_Y + 30, '-' + n, '#ffb3a8', 48);
        await s.run(0.16, (k) => { if (b) b.group.x = px + 12 * Math.sin(k * 25) * (1 - k); });
        break;
      }
      case 'hitHeart':
        guard.bump();
        if (n) { ctx.camera.shake(clamp(n / 3, 2, 5), 0.18); pop(px, -30, '-' + n, '#ff8a7a', 62); s.spark(px, -60, RED, 12, 420); }
        else pop(px, -30, s.say('blocked'), SKY, 40);
        await wait(0.22);
        break;
      case 'cut': sound('cut'); void s.box(px, PLACE_Y, 230, 6, '#ffffff', L.effect, 2, 40).tween({ alpha: 0 }, 0.35); await wait(0.2); break;
      case 'blow': sound('blow'); s.spark(px, PLACE_Y, '#a7dcd2', 16, 480, 0); await wait(0.3); break;
      case 'grow': sound('grow'); anger.bump(); pop(FOE.x, FOE.y + 50, '+' + n, '#ffb35c', 56); await s.run(0.3, (k) => { foeDy = 24 * Math.sin(k * Math.PI); }); break;
      case 'soak': sound('soak'); pop(-80, -590, '+1', '#8fc4f0', 40); await wait(0.3); break;
      case 'shield': sound('guard'); armour.bump(); await wait(0.3); break;
      case 'foeHeal': sound('mend'); pop(FOE.x, FOE.y + 40, '+' + n, MINT, 46); await wait(0.25); break;
    }
    if (h.what === 'hitBeast' || h.what === 'hitHeart') foeDx = foeDy = 0;
  };

  const playOut = async (list: Happening[]): Promise<void> => {
    busy = true;
    for (const h of list) {
      while (covered) await wait(0.1);
      await act(h);
    }
    foeDx = foeDy = 0;
    show(battle.table());
    while (covered) await wait(0.1);
    if (battle.over === 'won') { void won(); return; }
    if (battle.over === 'lost') { void lost(); return; }
    busy = false;
    choose(chosen);
  };

  const use = (v: HandView, place: number): void => {
    const index = battle.hand.indexOf(v.card);
    const need = cardOf(v.card.id).need;
    if ((need !== 'none' && place < 0) || !battle.canPlay(index, place)) {
      sound('nope', 0.7);
      if (costOf(v.card) > table.folds) tell(s.say('poor'));
      else if (need === 'animal' && !table.desk.some((b) => b)) tell(s.say('noAnimal'));
      else if (v.card.id === 'carbon' && place >= 0 && table.desk[place]) tell(s.say('noRoom'));
      return;
    }
    chosen = null;
    void playOut(battle.play(index, place));
  };
  const endTurn = async (): Promise<void> => {
    if (busy || covered) return;
    choose(null);
    await playOut(battle.end());
  };

  // ── input ──
  const placeAt = (x: number, y: number): number => (y > PLACE_Y - 140 && y < PLACE_Y + 178 ? PLACE_X.findIndex((px) => Math.abs(px - x) < 112) : -1);
  const press = (x: number, y: number): void => {
    drag = null;
    if (Math.abs(y - HAND_Y - 14) < CARD_H / 2 + 26) {
      // Cards overlap: the chosen one lies on top, then the ones further right.
      const under = hand.filter((v) => Math.abs(x - v.toX) < CARD_W / 2);
      const hit = chosen && under.indexOf(chosen) >= 0 ? chosen : under[under.length - 1];
      const before = chosen;
      if (!hit) { choose(null); return; }
      drag = { x: x, y: y, moved: false, before: before };
      if (hit !== before) { sound('pick', 0.6); choose(hit); }
      return;
    }
    const place = placeAt(x, y);
    if (place >= 0 && chosen && cardOf(chosen.card.id).need !== 'none') { use(chosen, place); return; }
    const b = place >= 0 ? table.desk[place] : null;
    const colon = s.lang === 'en' ? ': ' : '：';
    if (b) {
      choose(null);
      tell(cardName(b.card, s.lang) + colon + cardText(b.card, s.lang) + '\n' + s.say('strength') + ' ' + b.str + '   ' + s.say('crease') + ' ' + b.creases);
    } else if (y > 330 && y < 600) {
      const w = ENEMY_WORDS[enemy.id];
      choose(null);
      tell(s.pick(w.name) + colon + s.pick(w.text));
    }
  };
  let wasDown = false;
  s.each(() => {
    const p = ctx.input.pointer;
    const released = !p.down && (wasDown || p.pressed);
    wasDown = p.down;
    if (busy || covered) { drag = null; return; }
    if (p.pressed) press(p.x, p.y);
    if (drag && p.down && Math.hypot(p.x - drag.x, p.y - drag.y) > 22) drag.moved = true;
    if (drag && released && chosen) {
      const d = drag;
      drag = null;
      const simple = cardOf(chosen.card.id).need === 'none';
      if (d.moved) { if (p.y > HAND_Y + CARD_H / 2 + 40) use(chosen, simple ? -1 : placeAt(p.x, p.y)); }
      else if (d.before === chosen && simple) use(chosen, -1);
      return;
    }
    // Keys: 1 to 8 choose a card, Q W E a place, Enter uses it, Space ends the turn.
    for (let i = 0; i < 8; i++) if (ctx.input.pressed('card' + (i + 1)) && hand[i]) { sound('pick', 0.6); choose(hand[i]); }
    for (let i = 0; i < PLACES; i++) if (chosen && ctx.input.pressed('place' + (i + 1))) { use(chosen, cardOf(chosen.card.id).need === 'none' ? -1 : i); return; }
    if (chosen && ctx.input.pressed('use')) { use(chosen, -1); return; }
    if (ctx.input.pressed('end')) void endTurn();
  });

  // ── panels ──
  const pause = (): void => {
    if (covered || battle.over) return;
    covered = true;
    const p = new Panel(s, 520, s.say('paused'), BLUE);
    p.button(0, 100, 420, 92, s.say('goOn'), RED, 'resume', () => { p.close(); covered = false; });
    p.button(0, -20, 420, 80, s.say('help'), PLUM, 'help', () => { p.close(); showHelp(s, () => { covered = false; }); });
    p.button(0, -130, 420, 80, s.say('toTitle'), PLUM, 'title', () => ctx.goto('title'));
  };

  const won = async (): Promise<void> => {
    sound('win');
    for (let i = 0; i < 4; i++) s.spark(FOE.x, FOE.y, i % 2 ? GOLD : '#ffffff', 14, 620, 500);
    void s.run(0.5, (k) => { foe.scale = Math.max(0.01, foeScale * (1 - k)); foeDy = -40 * k; });
    s.shout(0, 60, s.say('won'), 84, GOLD, 0.8);
    run.score += fightScore(battle, run.level);
    run.heart = Math.min(HEART, battle.heart + BREATH);
    ctx.platform.event('battle_end', { level: run.level, battle: number, enemy: enemy.id, won: true, turns: battle.turn });
    if (run.at < ROAD.length - 1) {
      run.offer = offer(run, () => ctx.random.next());
      // Saved at once: closing the page now does not lose the victory.
      ctx.save.set('run', run);
    } else run.at++;
    await wait(1.5);
    await ctx.platform.ads.break();
    follow(ctx, run);
  };

  const lost = async (): Promise<void> => {
    sound('lose');
    covered = true;
    await wait(0.8);
    const offered = !helped && ctx.platform.ads.rewardReady;
    const p = new Panel(s, offered ? 520 : 400, s.say('lost'), PLUM);
    p.text(offered ? 130 : 70, s.say('reached', number), 32);
    if (offered) {
      p.button(0, 20, 520, 92, s.say('more', 20), GREEN, 'more', () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (!seen) return;
          helped = true;
          p.close();
          covered = false;
          void playOut(battle.revive(20));
        });
      });
    }
    p.button(0, offered ? -110 : -70, 420, 92, s.say('goOn'), offered ? PLUM : RED, 'on', () => ctx.goto('over', { run: run, won: false }));
  };

  show(battle.table());
  void playOut(battle.begin());
}
