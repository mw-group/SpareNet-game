// Paper Duel, the battle scene. The rules answer every action with a list of happenings; this
// scene shows them one after the other and lets the player act in between.

import type { Actor, Ctx } from '../../../engine/api/core';
import * as FX from './effects';
import { BLUE, BROWN, clamp, CREAM, easeBack, easeOut, GOLD, GREEN, Group, H, INK, L, mix, PLUM, RED, Stage, W } from './kit';
import { look } from './look';
import { battlesDone, CARD_H, CARD_W, deskTop, draw, follow, guards, lookUp, makeCard, moveArt, Panel, road, showHelp, startMusic, stick } from './pieces';
import { Battle, BREATH, cardOf, costOf, enemyOf, fightScore, FOLDS, HEART, offer, PLACES, ROAD, type Beast, type Card, type Happening, type Run, type Table } from './rules';
import { hear } from './sounds';
import { cardName, cardText, ENEMY_WORDS, planText, wrap } from './words';

const PLACE_X = [-230, 0, 230];
const PLACE_Y = 112;
const HAND_Y = -415;
const FOE = { x: -90, y: 466 };
const STRIP_Y = -92;

interface BeastView { card: Card; group: Group; str: Actor; might: Actor; creases: Group | null; count: number; tag: Actor;
  /** These run from 1 to 0: a leap at the enemy, a hop, a blow taken. */
  leap: number; hop: number; hurt: number; fear: number }
interface HandView { card: Card; group: Group; /** The drawing looks up when the card is chosen, 0 to 1. */ up: number; x: number; y: number; toX: number; toY: number; scale: number }

export function fightScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  const run = data as Run;
  const enemy = enemyOf(run.enemies[run.at]);
  const battle = new Battle(run.deck, enemy, run.heart, run.level, () => ctx.random.next());
  const sound = (name: string, volume = 0.95): void => hear(ctx, name, { volume: volume });
  const foeScale = enemy.tier === 4 ? 1.9 : 1.7;
  let table: Table = battle.table();
  let busy = true;
  let covered = false;
  let helped = false;

  // ── the room and the enemy ──
  deskTop(s, true);
  road(s, run);
  const number = battlesDone(run.at) + 1;
  s.sign(FOE.x, 586, (enemy.tier === 4 ? s.say('last') : s.say('battle', number)) + '  ·  ' + s.pick(ENEMY_WORDS[enemy.id].name), 28, CREAM, L.hud);
  s.dot(FOE.x, 388, 92, '#00000048', L.desk).scaleY = 0.17;
  const foe = new Group(ctx, look(enemy.id), FOE.x, FOE.y, L.beast);
  foe.scale = foeScale;
  let foeDx = 0, foeDy = 0, foeHurt = 0, foeHard = 1, foeFrom = 0, foeHop = 0, foeLean = 0, foeBig = foeScale, beaten = false;
  s.each((dt) => {
    // A hit pushes it back once and it settles again.
    foeHurt = Math.max(0, foeHurt - dt * 3.5);
    const push = Math.sin(foeHurt * Math.PI);
    foeHop = Math.max(0, foeHop - dt / 0.6);
    const hop = Math.sin(foeHop * Math.PI), weak = table.foe < table.foeMax * 0.3;
    // It leans over the place it means to hit, hangs its head when it is nearly beaten, and swells with anger.
    const at = table.plan ? table.plan.at : [];
    const over = at.length ? at.reduce((sum, i) => sum + PLACE_X[i], 0) / at.length - FOE.x : 0;
    foeLean += ((busy ? 0 : -over * 0.016) - foeLean) * Math.min(1, dt * 2.5);
    foeBig += (foeScale * (1 + 0.025 * Math.min(6, table.power)) - foeBig) * Math.min(1, dt * 4);
    if (!beaten) foe.scale = foeBig;
    foe.squash = (weak ? 0.95 : 1) + (weak ? 0.012 : 0.022) * Math.sin(ctx.time.now * (weak ? 0.9 : 1.4)) - 0.1 * foeHard * push + 0.06 * hop;
    foe.angle = foeLean + foeFrom * 5 * foeHard * push + 4 * Math.sin(foeHop * Math.PI * 2);
    foe.at(FOE.x + foeDx + foeFrom * -16 * foeHard * push, FOE.y + foeDy + 8 * foeHard * push + 22 * hop + 50 * foe.scale * (foe.squash - 1));
  });

  const badge = (x: number, y: number, name: string): { set: (text: string) => void; bump: () => void } => {
    const all = [s.pic(name, x, y, L.hud + 2), s.sign(x, y - 1, '', 27, CREAM, L.hud + 3)];
    return {
      set: (t) => { all[1].setText(t); for (const a of all) a.visible = t !== ''; },
      bump: () => { void s.run(0.24, (k) => { for (const a of all) a.scaleX = a.scaleY = 1 + 0.22 * Math.sin(k * Math.PI); }); },
    };
  };

  const setFoe = s.bar(FOE.x, 352, 308, 34, L.hud);
  const foeText = s.sign(FOE.x, 353, '', 23, CREAM, L.hud + 2);
  const armour = badge(FOE.x - 184, 354, 'shield');
  const anger = badge(FOE.x + 184, 354, 'anger');
  // What the enemy means to do, in words.
  s.pic('bubble', 222, 478, L.hud);
  const planLine = s.text(228, 482, '', s.lang === 'en' ? 24 : 27, INK, L.hud + 1);

  // ── the desk ──
  const labels = PLACE_X.map((x, i) => {
    s.pic('slot', x, PLACE_Y, L.desk);
    ctx.world.spawn({ x: x, y: PLACE_Y, tags: ['button', 'place-' + i] });
    return s.text(x, PLACE_Y, s.say('empty'), 25, CREAM, L.desk + 2);
  });
  const glow = PLACE_X.map((x) => { const a = s.box(x, PLACE_Y, 200, 250, GOLD, L.desk + 1, 20); a.alpha = 0; return a; });

  // ── the player's strip ──
  s.pic('ruler', 0, STRIP_Y, L.hud - 2);
  const setHeart = s.bar(-196, STRIP_Y, 212, 38, L.hud);
  const heartIcon = new Group(ctx, look('heart'), -314, STRIP_Y, L.hud + 3);
  let heartHit = 0;
  s.each((dt) => {
    // A slow beat, a little stronger when little is left.
    heartHit = Math.max(0, heartHit - dt / 0.6);
    heartIcon.scale = 0.7 + (table.heart < HEART * 0.3 ? 0.05 : 0.02) * Math.sin(ctx.time.now * 2) - 0.16 * Math.sin(heartHit * Math.PI);
    heartIcon.refresh();
  });
  const heartText = s.sign(-190, STRIP_Y + 1, '', 25, CREAM, L.hud + 3);
  const guard = badge(-58, STRIP_Y, 'shield');
  s.box(55, STRIP_Y, 152, 56, '#4a2a16', L.hud - 1, 28).alpha = 0.75;
  const sheets = Array.from({ length: 6 }, () => s.pic('fold', 0, STRIP_Y, L.hud + 1));
  let lastFolds = 0;
  const nudgeFolds = (from: number, to: number, up = 0.3): void => { void s.run(0.35, (k) => sheets.forEach((a, i) => { if (i >= from && i < to) a.scaleX = a.scaleY = 1 + up * Math.sin(k * Math.PI); })); };
  const showFolds = (n: number): void => {
    // Folds that are spent or won give a sign of themselves.
    if (n !== lastFolds) nudgeFolds(Math.min(n, lastFolds), Math.max(n, lastFolds));
    lastFolds = n;
    const total = clamp(n, FOLDS, sheets.length);
    sheets.forEach((a, i) => { a.visible = i < total; a.x = 55 + (i - (total - 1) / 2) * (total > 4 ? 26 : 44); a.alpha = i < n ? 1 : 0.3; });
  };
  const endParts = s.button(238, STRIP_Y, 214, 76, s.say('endTurn'), RED, L.hud + 1, 'end', () => { void endTurn(); });

  s.skin('note', 0, -204, 716, 118, L.hud - 1);
  const info = s.text(0, -204, '', 24, INK, L.hud);
  const tell = (text: string): void => info.setText(wrap(text, 28));
  // The two piles: cards to come and cards that were played.
  for (const [x, alpha] of [[-318, 1], [-112, 0.5]]) for (const d of [4, 0]) s.pic('card-back', x + d, -622 - d, L.hud - 1, 0.32).alpha = alpha;
  const deckText = s.text(-230, -622, '', 24, CREAM, L.hud);
  const usedText = s.text(-24, -622, '', 24, CREAM, L.hud);
  s.icon('btn-pause', 306, -622, 1, L.hud, 'pause', () => pause());

  // ── the enemy's aim ──
  let aims: Group[] = [], lastPlan = '';
  /** The marks jump up once, so that one sees where it will hit. */
  const stirAims = (from = 1): void => {
    const now = aims;
    void s.run(0.4, (k) => { for (const g of now) if (g.parts.length) { g.scale = from < 1 ? Math.max(0.01, mix(from, 1, easeBack(k))) : 1 + 0.25 * Math.sin(k * Math.PI); g.refresh(); } });
  };
  const showPlan = (t: Table): void => {
    const key = t.plan ? [t.plan.kind, t.plan.at.join(), t.plan.n, t.power, t.stuck].join() : '';
    if (key === lastPlan) return;
    lastPlan = key;
    for (const g of aims) g.kill();
    aims = [];
    const p = t.plan;
    if (!p) return;
    planLine.setText(planText(p, t.power - t.stuck, s.lang));
    for (const place of p.at) {
      const x = PLACE_X[place], y = PLACE_Y + 138;
      const g = new Group(ctx, look(p.kind === 'cut' ? 'aim-cut' : p.kind === 'blow' ? 'aim-blow' : 'aim-hit'), x, y, L.hud);
      if (p.kind !== 'blow') stick(s, g, 0, 0, String(Math.max(0, p.n + t.power - t.stuck)), 30, CREAM, L.hud + 1);
      g.refresh();
      aims.push(g);
    }
    stirAims(0.4);
  };

  // ── animals ──
  const beasts: (BeastView | null)[] = [null, null, null];
  const makeBeast = (b: Beast, place: number): BeastView => {
    const x = PLACE_X[place], y = PLACE_Y;
    const g = new Group(ctx, [['r', 5, -7, 176, 226, '#00000050', 16], ['i', 'card-green', 0, 0, 180, 232]], x, y, L.beast);
    draw(s, g, b.card.id, 0, 22, 1.42, L.beast + 1);
    g.add(new Group(ctx, [['i', 'tag-green', -42, -84, 82, 44], ['i', guards(b.card) ? 'tag-blue' : 'tag-red', 42, -84, 82, 44], ['i', 'heart', -64, -84, 32, 32], ['i', guards(b.card) ? 'shield' : 'dart', 21, -84, guards(b.card) ? 29 : 36, guards(b.card) ? 31 : 20]], x, y, L.beast + 2));
    const str = stick(s, g, -28, -83, '', 30, CREAM, L.beast + 3);
    const might = stick(s, g, 58, -83, '', b.card.id === 'rabbit' ? 24 : 30, CREAM, L.beast + 3);
    return { card: b.card, group: g, str: str, might: might, creases: null, count: -1, tag: ctx.world.spawn({ x: x, y: y, tags: ['beast', 'b' + place, b.card.id] }), leap: 0, hop: 0, hurt: 0, fear: 0 };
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
      v.creases = shown ? new Group(ctx, Array.from({ length: shown }, (_, k) => ['i', 'gold', (k - (shown - 1) / 2) * 24, 0, 30, 30] as ['i', string, number, number, number, number]), PLACE_X[i], PLACE_Y - 54, L.beast + 3) : null;
    });
  };
  s.each((dt) => {
    beasts.forEach((v, i) => {
      if (!v) return;
      const p = table.plan, b = table.desk[i];
      // Will the next blow tear it? Then it ducks, which is also a hint to protect it.
      const afraid = !busy && !!p && !!b && (p.kind === 'hit' || p.kind === 'cut') && p.at.indexOf(i) >= 0 && Math.max(0, p.n + table.power - table.stuck) >= (p.kind === 'cut' ? Math.floor(b.str / 2) : b.str);
      v.fear += ((afraid ? 1 : 0) - v.fear) * Math.min(1, dt * 4);
      v.leap = Math.max(0, v.leap - dt / 0.42);
      v.hop = Math.max(0, v.hop - dt / 0.6);
      v.hurt = Math.max(0, v.hurt - dt / 0.45);
      const t = ctx.time.now * 1.3 + i * 1.7, leap = Math.sin(v.leap * Math.PI), hop = Math.sin(v.hop * Math.PI), hurt = Math.sin(v.hurt * Math.PI);
      const breath = 1 + 0.02 * Math.sin(t);
      moveArt(v.group, 22 + 2.5 * Math.sin(t) + 74 * leap + 18 * hop - 9 * v.fear, 1.42 * (breath + 0.24 * leap + 0.05 * hop - 0.09 * v.fear),
        1.5 * Math.sin(t * 0.5) + ((PLACE_X[i] - FOE.x) * 0.045) * leap - 5 * Math.sin(v.hop * Math.PI * 2));
      // A blow presses the whole sheet down.
      v.group.angle = (i - 1 || 0.6) * -5 * hurt;
      v.group.refresh();
    });
  });

  // ── the hand ──
  let hand: HandView[] = [];
  /** The card that is being played and where it goes; every other card that leaves the hand goes to the used pile. */
  let sent: { card: Card; x: number; y: number } | null = null;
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
    const next = t.hand.map((c) => hand.filter((v) => v.card === c)[0] ?? { card: c, group: makeCard(s, c, -250, -640, L.card, ['card', c.id, c.up ? 'up' : 'plain']), up: 1, x: -250, y: -640, toX: 0, toY: HAND_Y, scale: 0.3 });
    let nth = 0;
    for (const v of hand) if (next.indexOf(v) < 0) {
      const own = sent && sent.card === v.card, x = own ? sent!.x : -108, y = own ? sent!.y : -622, x0 = v.x, y0 = v.y, size = v.scale;
      v.group.layer = own ? L.fly : L.lifted;
      void s.run(own ? 0.26 : 0.3, (k) => {
        const e = easeOut(k);
        v.group.scale = mix(size, own ? 0.7 : 0.32, e);
        v.group.fade(Math.min(1, (1 - k) * 3));
        v.group.at(mix(x0, x, e), mix(y0, y, e));
      }, own ? 0 : nth++ * 0.05).then(() => v.group.kill());
    }
    sent = null;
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
      v.up = Math.min(1, v.up + dt / 0.5);
      lookUp(v.group, v.up);
      v.group.scale = v.scale;
      v.group.at(v.x, v.y);
    }
    const need = chosen ? cardOf(chosen.card.id).need : 'none';
    const pulse = 0.5 + 0.08 * Math.sin(ctx.time.now * 1.6);
    glow.forEach((a, i) => { a.alpha = !busy && chosen && costOf(chosen.card) <= table.folds && (need === 'place' || (need === 'animal' && table.desk[i])) ? pulse : 0; });
    endParts[0].alpha = endParts[1].alpha = busy ? 0.55 : 1;
  });

  const choose = (v: HandView | null): void => {
    if (v && v !== chosen) v.up = 0;
    chosen = v;
    layHand();
    if (!v) { tell(s.hint('choose')); return; }
    const need = cardOf(v.card.id).need;
    const how = costOf(v.card) > table.folds ? 'poor' : need === 'place' ? 'toPlace' : need === 'none' ? 'toUse' : table.desk.some((b) => b) ? 'toAnimal' : 'noAnimal';
    tell(cardText(v.card, s.lang) + '\n' + s.hint(how));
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
  // Losing heart: the edges of the desk redden for a moment, nothing shakes.
  const blush = s.box(0, 0, W + 40, H + 40, '#d9301f', L.hud - 3);
  blush.alpha = 0;
  const redden = (): Promise<void> => s.run(0.5, (k) => { blush.alpha = 0.22 * Math.sin(k * Math.PI); });

  const act = async (h: Happening): Promise<void> => {
    const place = h.place ?? -1;
    const px = place >= 0 ? PLACE_X[place] : 0;
    const n = h.n ?? 0;
    if (h.what === 'hitFoe' || h.what === 'block') {
      // A folded dart flies from the animal, or from the hand.
      const x0 = from >= 0 ? PLACE_X[from] : 0, y0 = from >= 0 ? PLACE_Y + 60 : -260;
      const dart = new Group(ctx, look('dart'), x0, y0, L.fly);
      s.fx.trail(dart.parts[0].a, { effect: FX.flight, rate: 70, layer: L.fly - 1 });
      dart.angle = (Math.atan2(FOE.y - y0, FOE.x - x0) * 180) / Math.PI;
      await s.run(0.2, (k) => dart.at(mix(x0, FOE.x, k), mix(y0, FOE.y, k)));
      dart.kill();
    }
    if (h.what === 'hitHeart' || h.what === 'hitBeast') { sound(h.what === 'hitBeast' ? 'smash' : n ? 'hurt' : 'block'); await lunge(px); }
    const v = place >= 0 ? beasts[place] : null;
    if (h.what === 'act') {
      from = place;
      // The animal leaps out of its sheet towards the enemy; the dart flies when it is highest.
      if (v) { v.leap = 1; await wait(0.17); }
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
        s.fx.burst(n ? FX.crease : FX.unfold, px, PLACE_Y);
        if (n) pop(px, PLACE_Y + 70, s.say('crease') + ' +1', GOLD, 36);
        // It opens out of a thin strip, as if unfolded.
        await s.run(0.24, (k) => { if (b) b.group.squash = Math.max(0.1, easeBack(k)); });
        break;
      }
      case 'hitFoe':
        foeHurt = 1; foeHard = clamp(0.7 + n / 16, 0.7, 1.6); foeFrom = from >= 0 ? Math.sign(PLACE_X[from] - FOE.x) * 0.8 : 0;
        sound('hit', clamp(0.7 + n / 40, 0.7, 1));
        s.fx.burst(FX.blow(clamp(0.9 + n / 14, 1, 2)), FOE.x, FOE.y);
        pop(FOE.x + ctx.random.range(-60, 60), FOE.y + ctx.random.range(10, 70), String(n), '#ffffff', clamp(40 + n * 1.6, 42, 84));
        await wait(0.1);
        break;
      case 'block': sound('block'); armour.bump(); s.fx.burst(FX.stopped, FOE.x, FOE.y); pop(FOE.x, FOE.y + 40, s.say('blocked'), SKY, 38); await wait(0.1); break;
      case 'guard': sound('guard'); guard.bump(); s.fx.burst(FX.guard, -58, STRIP_Y, { layer: L.hud + 1 }); pop(-62, -36, '+' + n, SKY, 38); await wait(0.14); break;
      case 'mend': if (beasts[place]) beasts[place]!.hop = 1; sound('mend'); s.fx.burst(FX.mend, px, PLACE_Y - 30); pop(px, PLACE_Y + 20, '+' + n, MINT, 40); await wait(0.14); break;
      case 'crease': if (beasts[place]) beasts[place]!.hop = 1; sound('crease'); s.fx.burst(FX.crease, px, PLACE_Y); pop(px, PLACE_Y + 70, s.say('crease') + ' +' + n, GOLD, 34); await wait(0.16); break;
      case 'gone': sound('tear'); s.fx.burst(FX.torn, px, PLACE_Y); await wait(0.18); break;
      case 'folds': sound('mend'); pop(55, -36, '+' + n, GOLD, 40); await wait(0.14); break;
      case 'heal': sound('mend'); s.fx.burst(FX.mend, -196, STRIP_Y, { layer: L.hud + 2 }); pop(-202, -36, '+' + n, MINT); await wait(0.2); break;
      case 'stick': sound('stick'); s.fx.burst(FX.glue, FOE.x, FOE.y - 20); await wait(0.2); break;
      case 'skip': pop(FOE.x, FOE.y, s.say('skipped'), CREAM, 48); await wait(0.6); break;
      case 'foeTurn': await s.run(0.2, (k) => { foeDy = 34 * easeOut(k); }); break;
      case 'hitBeast': {
        const b = beasts[place];
        s.fx.burst(FX.scraps(['#fffaf0', '#f1e6cf'], 9), px, PLACE_Y + 20);
        pop(px, PLACE_Y + 30, '-' + n, '#ffb3a8', 48);
        if (b) b.hurt = 1;
        await s.run(0.16, (k) => { if (b) b.group.y = PLACE_Y - 14 * Math.sin(k * Math.PI); });
        break;
      }
      case 'hitHeart':
        guard.bump();
        if (n) { heartHit = 1; pop(px, -30, '-' + n, '#ff8a7a', 62); s.fx.burst(FX.hurt, -314, STRIP_Y, { layer: L.hud + 4 }); void redden(); }
        else pop(px, -30, s.say('blocked'), SKY, 40);
        await wait(0.22);
        break;
      case 'cut': sound('cut'); s.fx.burst(FX.slash, px, PLACE_Y); await wait(0.2); break;
      case 'blow': sound('blow'); s.fx.burst(FX.wind, px, PLACE_Y + 60); await wait(0.3); break;
      case 'grow': sound('grow'); s.fx.burst(FX.heat, FOE.x, FOE.y - 40); anger.bump(); pop(FOE.x, FOE.y + 50, '+' + n, '#ffb35c', 56); await s.run(0.3, (k) => { foeDy = 24 * Math.sin(k * Math.PI); }); break;
      case 'soak': sound('soak'); s.fx.burst(FX.soak, -112, -590, { layer: L.fly }); pop(-80, -590, '+1', '#8fc4f0', 40); await wait(0.3); break;
      case 'shield': sound('guard'); s.fx.burst(FX.guard, FOE.x, FOE.y); armour.bump(); await wait(0.3); break;
      case 'foeHeal': sound('mend'); s.fx.burst(FX.mend, FOE.x, FOE.y); pop(FOE.x, FOE.y + 40, '+' + n, MINT, 46); await wait(0.25); break;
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
      // What is missing gives a sign: the folds, or the empty places.
      if (costOf(v.card) > table.folds) { tell(s.say('poor')); nudgeFolds(0, sheets.length); }
      else if (need === 'animal' && !table.desk.some((b) => b)) { tell(s.say('noAnimal')); void s.run(0.4, (k) => { for (const a of labels) a.scaleX = a.scaleY = 1 + 0.2 * Math.sin(k * Math.PI); }); }
      else if (v.card.id === 'carbon' && place >= 0 && table.desk[place]) tell(s.say('noRoom'));
      return;
    }
    chosen = null;
    const def = cardOf(v.card.id), own = place >= 0 || /^(hat|unfold|letter|carbon|parade|press)$/.test(v.card.id);
    sent = { card: v.card, x: place >= 0 ? PLACE_X[place] : own ? 0 : FOE.x, y: place >= 0 ? PLACE_Y : own ? (def.need === 'none' ? PLACE_Y - 60 : STRIP_Y) : FOE.y - 110 };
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
      const v = beasts[place];
      if (v && !v.hop) { v.hop = 1; sound('fold', 0.4); }
      tell(cardName(b.card, s.lang) + colon + cardText(b.card, s.lang) + '\n' + s.say('strength') + ' ' + b.str + '   ' + s.say('crease') + ' ' + b.creases);
    } else if (y > 330 && y < 600) {
      const w = ENEMY_WORDS[enemy.id];
      choose(null);
      if (!foeHop) foeHop = 1;
      stirAims();
      sound('pick', 0.5);
      tell(s.pick(w.name) + colon + s.pick(w.text));
    }
  };
  // For the stick: the hand, the places and the enemy. A card says what it does as soon as the frame is on it.
  s.idle = () => !busy && !covered;
  s.moving = () => [
    ...hand.map((v) => ({
      key: v, x: v.x, y: v.y, w: CARD_W * v.scale, h: CARD_H * v.scale, layer: v === chosen ? L.lifted - 0.5 : L.card - 0.5, deep: 0,
      enter: () => { if (v !== chosen) choose(v); },
      go: () => {
        if (v !== chosen) choose(v);
        const i = battle.hand.indexOf(v.card), to = PLACE_X.findIndex((_, k) => battle.canPlay(i, k));
        if (cardOf(v.card.id).need !== 'none' && to >= 0) { s.lead(PLACE_X[to], PLACE_Y); return; }
        use(v, -1);
        if (!chosen) s.lead(v.toX, HAND_Y);
      },
    })),
    ...PLACE_X.map((x, i) => {
      const aims = (): boolean => !!chosen && cardOf(chosen.card.id).need !== 'none';
      return {
        key: 'place' + i, x: x, y: PLACE_Y, w: 212, h: 262, layer: L.desk - 0.5, deep: 0,
        enter: () => { if (!aims()) press(x, PLACE_Y); },
        go: () => { const v = chosen; press(x, PLACE_Y); if (v && !chosen && busy) s.lead(v.toX, HAND_Y); },
      };
    }),
    { key: 'foe', x: FOE.x, y: FOE.y, w: 0, h: 0, layer: L.desk, deep: 0, enter: () => press(FOE.x, FOE.y), go: () => press(FOE.x, FOE.y) },
  ];
  let wasDown = false;
  s.each(() => {
    if (!covered && ctx.input.pressed('menu')) { pause(); return; }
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
    if (s.pad) {
      if (chosen && ctx.input.pressed('back')) s.lead(chosen.toX, HAND_Y);
    } else for (let i = 0; i < 8; i++) if (ctx.input.pressed('card' + (i + 1)) && hand[i]) { sound('pick', 0.6); choose(hand[i]); }
    if (!s.pad) for (let i = 0; i < PLACES; i++) if (chosen && ctx.input.pressed('place' + (i + 1))) { use(chosen, cardOf(chosen.card.id).need === 'none' ? -1 : i); return; }
    if (chosen && !s.led && !s.pad && ctx.input.pressed('use')) { use(chosen, -1); return; }
    if (ctx.input.pressed('end')) void endTurn();
  });

  // ── panels ──
  const pause = (): void => {
    if (covered || battle.over) return;
    covered = true; ctx.platform.mayLeave(true);
    const p = new Panel(s, 520, s.say('paused'));
    p.button(0, 100, 420, 92, s.say('goOn'), RED, 'resume', () => { p.close(); covered = false; ctx.platform.mayLeave(false); });
    p.button(0, -20, 420, 80, s.say('help'), PLUM, 'help', () => { p.close(); showHelp(s, () => { covered = false; ctx.platform.mayLeave(false); }); });
    p.button(0, -130, 420, 80, s.say('toTitle'), PLUM, 'title', () => ctx.goto('title', 'home'));
  };

  const won = async (): Promise<void> => {
    sound('win');
    beaten = true;
    beasts.forEach((v, i) => { if (v) ctx.time.after(0.2 + i * 0.15, () => { v.hop = 1; }); });
    s.fx.burst(FX.torn, FOE.x, FOE.y);
    for (let i = 0; i < 3; i++) ctx.time.after(0.15 + i * 0.35, () => s.fx.burst(FX.confetti, [-200, 200, 0][i], 330, { layer: L.fly }));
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
    const p = new Panel(s, offered ? 520 : 400, s.say('lost'));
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
