// The Air Went Upstairs: a sunken ferry, a few pockets of air, and doors to be opened in the right order. Scenes outside of a dive.
// Files: rules.ts (air, water, breath, the solver), levels.ts (24 ships, made and proved by check-ships.mjs), ship.ts (the ship on the screen), play.ts (one dive),
// art.ts and pix.ts (pixels), kit.ts, words.ts, sounds.ts.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { CREAM, FILES, forget, H, INK, ORANGE, W as WIDE } from './art';
import { easeOut, Sheet, Stage } from './kit';
import { SHIPS } from './levels';
import { done, have, isFree, marks, nextShip, playScene, purse } from './play';
import { L } from './ship';
import { hear, MUSIC, SOUNDS } from './sounds';
import { DECKS, NAMES, say, THINGS, W } from './words';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), n = done(ctx), next = nextShip(ctx);
  for (let i = 0; i < SHIPS.length; i++) forget(ctx, 'ship' + i);
  for (const x of ['sea', 'coast', 'shed']) forget(ctx, x);
  ctx.audio.music('quay', { volume: 0.45, fade: 1 });
  s.pic('title', 0, 0, L.back);
  if (have(ctx).includes('lights')) s.pic('lights', 0, 336, L.ship);
  // Letters rise like air.
  t('title').split('\n').forEach((x, i) => { const y = 222 - i * 138, a = s.print(-300, y, x, s.lang === 0 ? 112 : 144, CREAM, L.text, 600, '#0a2436'); a.alpha = 0; void s.run(0.9, (k) => { a.alpha = Math.min(1, k * 2); a.y = y - 60 * (1 - easeOut(k)); }, 0.3 - i * 0.2 > 0 ? 0.3 - i * 0.2 : 0); });
  s.plate('dark', -300, -72, 600, 104, L.hud);
  s.text(-300, -72, t('intro'), 27, CREAM, L.text, { width: 570, max: 3 });
  s.button(-300, -204, 440, 112, n && next >= 0 ? t('goOn', next + 1) : t(n ? 'ships' : 'start'), L.hud, 'start', () => { if (next < 0) ctx.goto('ships'); else ctx.goto('play', { ship: next }); }, { look: 'primary', size: 44, first: true });
  if (n && next >= 0) s.button(-414, -312, 212, 78, t('ships'), L.hud, 'ships', () => ctx.goto('ships'), { size: 28 });
  if (n) { s.button(next < 0 ? -300 : -186, -312, next < 0 ? 440 : 212, 78, t('shed'), L.hud, 'shed', () => ctx.goto('shed'), { size: 28 }); }
  // Bubbles from the wreck.
  for (let i = 0; i < 7; i++) { const a = s.pic('airBubble', 0, 0, L.ship, 0.6 + (i % 3) * 0.4), x = 180 + i * 62; let c = i * 1.3; s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_q, dt) => { c = (c + dt * 0.55) % 9; a.x = x + Math.sin(c * 2 + i) * 12; a.y = -120 + c * 34; a.visible = a.y < 140; } })); }
}

function head(s: Stage, title: string): { set: () => void } {
  s.button(-570, 306, 112, 84, '', L.hud, 'back', () => s.ctx.goto('title'), { icon: 'back', back: true });
  s.plate('dark', -330, 306, 330, 70, L.hud); s.print(-330, 306, title, 42, CREAM, L.text, 300);
  s.plate('dark', 550, 306, 150, 70, L.hud); s.pic('bead', 508, 306, L.text);
  const n = s.print(576, 306, String(purse(s.ctx)), 40, CREAM, L.text, 80);
  return { set: () => n.setText(String(purse(s.ctx))) };
}

/** The ferry with its eight parts, three dives in each. */
function shipsScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), m = marks(ctx), next = nextShip(ctx), all = next < 0;
  for (let i = 0; i < SHIPS.length; i++) forget(ctx, 'ship' + i);
  for (const x of ['title', 'coast', 'shed']) forget(ctx, x);
  ctx.audio.music('quay', { volume: 0.45, fade: 1 });
  s.pic('sea', 0, 0, L.back);
  head(s, t('here'));
  // The ferry from the side: funnel, upper deck, hull.
  s.box(150, 268, 90, 80, ORANGE, L.ship); s.box(150, 284, 90, 16, CREAM, L.ship + 0.1);
  s.box(0, 4, 1236, 458, '#1c1e2a', L.ship); s.box(0, 236, 1262, 14, CREAM, L.ship + 0.1); s.box(0, -240, 1180, 40, '#a83a2c', L.ship); s.box(0, -270, 1120, 30, '#7a2a2a', L.ship);
  for (let d = 0; d < 8; d++) {
    const x = (d % 4 - 1.5) * 304, y = d < 4 ? 116 : -108, free = isFree(ctx, d * 3), lit = [0, 1, 2].filter((k) => m[d * 3 + k]).length;
    s.box(x, y, 294, 214, free ? '#e8a25c' : '#164a5a', L.ship + 1); s.box(x, y - 80, 294, 54, free ? '#c87c44' : '#103c4a', L.ship + 1.1);
    if (free && lit < 3) { const w = s.box(x, y - 107 + (214 - lit * 60) / 2, 294, 214 - lit * 60, '#0f4a5c', L.ship + 1.2); w.alpha = 0.72; s.box(x, y - 107 + (214 - lit * 60), 294, 5, '#a6f0dc', L.ship + 1.3); }
    s.text(x, y + 82, say(DECKS[d], s.lang), 28, CREAM, L.text, { width: 270, max: 1 });
    for (let k = 0; k < 3; k++) {
      const i = d * 3 + k, px = x + (k - 1) * 94, py = y - 6, open = isFree(ctx, i), face = s.box(px, py, 86, 96, open ? (i === next ? '#ff6a2b' : '#fff3d4') : '#0c3444', L.hud);
      if (m[i]) { s.pic('thing' + i, px, py + 8, L.text, 0.86); for (let q = 0; q < 3; q++) s.pic(q < (m[i].star ? 3 : 2) ? 'bead' : 'noBead', px + (q - 1) * 27, py - 62, L.text, 0.46); }
      else if (open) s.print(px, py, String(i + 1), 50, i === next ? CREAM : INK, L.text, 80);
      else s.box(px, py, 30, 6, '#2a6474', L.text);
      if (open) s.press([face], 86, 96, 'ship-' + (i + 1), () => ctx.goto('play', { ship: i }), { first: i === next || (all && i === 0) });
    }
  }
  if (done(ctx)) s.button(400, 306, 124, 74, '', L.hud, 'shed', () => ctx.goto('shed'), { icon: 'shedSign' });
  s.plate('say', 0, -326, 900, 58, L.hud); s.text(0, -326, t(all ? 'allDone2' : 'intro'), 26, INK, L.text, { width: 880, max: 1 });
}

// ───────── The shed on the pier ─────────

const SHELF = [8, 8, 8, 6];
const TOOLS: [string, number, string][] = [['gauge', 6, 'gaugeSign'], ['lamp', 8, 'lampSign'], ['think', 6, 'eye'], ['lights', 7, 'lightsSign']];
function shedScene(ctx: Ctx, data: unknown): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), own = have(ctx), m = marks(ctx), given = data as { end?: boolean; note?: string } | undefined;
  for (let i = 0; i < SHIPS.length; i++) forget(ctx, 'ship' + i);
  for (const x of ['title', 'sea']) forget(ctx, x);
  ctx.audio.music('quay', { volume: 0.45, fade: 1 });
  s.pic('shed', 0, 0, L.back);
  if (own.includes('lights')) s.pic('lights', 0, 344, L.back + 1);
  const top = head(s, t('shed'));
  let words = new Sheet();
  const note = (text: string, who = -1): void => { words.kill(); const below = s.sheet; words = s.sheet = new Sheet(); s.plate('say', 0, -308, 1230, 84, L.hud); if (who >= 0) s.pic('glad' + who, -560, -290, L.text, 1); s.text(who >= 0 ? 40 : 0, -308, text, 29, INK, L.text, { width: who >= 0 ? 1080 : 1190, max: 2 }); s.sheet = below; };
  const pay = (id: string, price: number, then: string): void => {
    if (purse(ctx) < price) { hear(ctx, 'nope', { volume: 0.5 }); note(t('poor')); return; }
    ctx.save.set('spent', ctx.save.get('spent', 0) + price); ctx.save.set('have', [...own, id]); hear(ctx, 'shell', { volume: 0.8 }); top.set(); ctx.goto('shed', { note: then });
  };
  for (let r = 0; r < 4; r++) {
    const y = 200 - r * 122, got = own.includes('shelf' + r), x0 = -270;
    s.plate('shelf', x0, y - 50, 730, 20, L.ship);
    if (got) for (let k = 0; k < 6; k++) {
      const i = r * 6 + k, x = x0 - 300 + k * 120;
      if (!m[i]) { s.box(x, y - 34, 44, 8, '#4a2814', L.ship + 1); continue; }
      const a = s.pic('thing' + i, x, y + 6, L.thing), yy = a.y;
      s.press([a], 112, 100, 'thing-' + (i + 1), () => { note(say(NAMES[THINGS[i].who], s.lang) + ' · ' + say(THINGS[i].name, s.lang) + (s.lang === 0 ? ': ' : '：') + say(THINGS[i].thanks, s.lang), THINGS[i].who); hear(ctx, i === 5 ? 'bell' : i === 2 || i === 10 ? 'gull' : i === 0 || i === 13 ? 'reed' : 'got', { volume: 0.6, rate: 0.9 + (i % 5) * 0.06 }); void s.run(0.4, (k) => { a.y = yy + 18 * Math.sin(k * 3.14); }); }, { quiet: true, first: i === 0 });
    } else {
      const face = s.plate('dark', x0, y + 8, 700, 92, L.hud);
      s.text(x0 - 90, y + 8, t('shelfText'), 28, CREAM, L.text, { width: 460, max: 1 }); s.pic('bead', x0 + 220, y + 8, L.text); s.print(x0 + 284, y + 8, String(SHELF[r]), 42, CREAM, L.text, 80);
      s.press([face], 700, 92, 'shelf-' + r, () => pay('shelf' + r, SHELF[r], 'shedText'), {});
    }
  }
  TOOLS.forEach(([id, price, pic], i) => {
    const y = 196 - i * 122, got = own.includes(id), face = s.plate('say', 390, y, 480, 114, L.hud);
    s.box(196, y, 76, 80, '#0f4a5c', L.hud + 1); s.pic(pic, 196, y, L.text, 1.05);
    s.text(246, y + 28, t(id), 29, INK, L.text, { width: 250, align: 'left', max: 1 }); s.text(246, y - 20, t(id + 'Text'), 24, '#3a5a66', L.text, { width: got ? 370 : 300, align: 'left', max: 2 });
    if (got) s.pic('tick', 590, y + 26, L.text, 0.8); else { s.pic('bead', 582, y + 22, L.text, 0.9); s.print(584, y - 26, String(price), 38, INK, L.text, 70); s.press([face], 480, 114, 'buy-' + id, () => pay(id, price, id + 'Text'), {}); }
  });
  note(t(given?.note ?? 'shedText'));
  if (given?.end) s.open((close) => {
    const z = L.over;
    hear(ctx, 'bell', { volume: 0.8 });
    s.plate('veil', 0, 0, WIDE, H, z);
    for (let i = 0; i < 12; i++) s.pic('glad' + i, -522 + i * 95, 150, z + 1, 0.92);
    s.text(0, -10, t('allDone'), 36, CREAM, z + 1, { width: 1040, max: 3 }); s.text(0, -130, t('allDone2'), 28, '#a6f0dc', z + 1, { width: 1040, max: 2 });
    s.button(0, -254, 420, 100, t('resume'), z + 1, 'close', close, { look: 'primary', size: 38, first: true, back: true });
  });
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'landscape' },
  assets: {
    images: FILES, sounds: SOUNDS, music: MUSIC,
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-ja.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    // The first four are A, X, B and Y of a gamepad.
    walk: { kind: 'stick', label: 'Move', keys: 'both' },
    use: key('Pail (gamepad: hold for doors)', 'Space'), pail: key('Pail', 'KeyP'), back: key('Menu (gamepad: take back)', 'Escape'), look: key('Hold to look ahead', 'KeyX'),
    door: key('Hold for doors', 'ShiftLeft', 'ShiftRight'), undo: key('Take one back', 'KeyZ', 'Backspace'), again: key('Start over', 'KeyR'), rope: key('Pull the rope', 'KeyH'), try: key('OK', 'Enter'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
    ships: { enter: shipsScene, controls: 'none' },
    shed: { enter: shedScene, controls: 'none' },
  },
});
