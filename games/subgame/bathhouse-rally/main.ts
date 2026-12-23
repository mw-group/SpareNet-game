// Bathhouse Rally. Table tennis with the people of an old hot-spring inn: alone against one of them, two at one device,
// or two over the network. One swipe is one stroke: its direction is the aim, its speed the force, down is a chop.
//
// ball.ts is the way of the ball, score.ts the score sheet, rally.ts a match without pictures, ai.ts the hands of the
// house, court.ts everything one sees in 3D, play.ts a match on the screen, lobby.ts the way to each other online,
// panel.ts the buttons, text.ts the words. check-*.mjs prove ball, rules and opponents.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import { Hand } from './ai';
import { TABLE, spot } from './ball';
import { Court, MODELS } from './court';
import { AIR } from './effects';
import { Lobby } from './lobby';
import { Panel, dress } from './panel';
import { Play, loadSaved, type Saved, type Setup } from './play';
import { Rally } from './rally';
import { Score } from './score';
import { FONTS, H, IMAGES, PAL, W } from './skin';
import { hear, MUSIC, SOUNDS } from './sounds';
import { TEXT, langOf } from './text';

let menu: Panel | null = null;
let play: Play | null = null;
let lobby: Lobby | null = null;
/** Where the frame of keys and gamepad stood before the choice was drawn anew. */
let kept = -1;
let court: Court | null = null;
/** The game without sound that goes on behind the title. */
let demo: { rally: Rally; hands: Hand[] } | null = null;
/** An invitation is followed once; who then goes home stays there. */
let asked = false;
/** What was chosen last. */
let choice: Saved | null = null;
const chosen = (ctx: Ctx): Saved => (choice ??= loadSaved(ctx));
const keep = (ctx: Ctx): void => { const { rally, wins, played } = loadSaved(ctx); ctx.save.set('bathhouse', { ...chosen(ctx), rally, wins, played }); };
const tap = (ctx: Ctx): void => hear(ctx, 'tap', { volume: 0.7 });
const calm = (ctx: Ctx): void => { if (MUSIC.lobby) ctx.audio.music('lobby', { volume: 0.42 }); };

function demoStep(dt: number): void {
  if (!demo || !court) return;
  const { rally: r, hands } = demo;
  for (const h of hands) h.update();
  r.update(Math.min(dt, 0.1));
  for (const e of r.news.splice(0)) {
    if (e.kind === 'toss') court.serve(e.side);
    else if (e.kind === 'swing' && r.path) { const high = spot(r.path, r.path.best).y - TABLE; court.swing(e.side, e.stroke.top < -0.25 ? 'chop' : high > 0.42 && e.stroke.pace > 0.55 ? 'smash' : r.men[e.side].fore ? 'fore' : 'back', e.in); }
    else if (e.kind === 'hit') court.struck(e.ball.top);
    else if (e.kind === 'point') { court.cheer(e.side, false); r.score.points = [0, 0]; }
  }
  const dead = r.phase === 'dead';
  court.show(dead ? r.after() : r.ball(), dead ? null : r.path, r.t);
  for (const s of [0, 1]) court.stand(s, r.men[s], true);
}
function menuStep(ctx: Ctx, dt: number): void {
  demoStep(dt);
  court?.update(dt);
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}
/** The two at the table first, then the two who watch. */
const four = (a: number, b: number): number[] => [a, b, ...[0, 1, 2, 3].filter((n) => n !== a && n !== b)];

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: IMAGES, models: MODELS, fonts: FONTS, sounds: SOUNDS, music: MUSIC },
  actions: {
    move: { kind: 'stick', label: '1', keys: 'wasd' }, hit: { kind: 'button', label: '1', keys: ['Space'] },
    move2: { kind: 'stick', label: '2', keys: 'arrows', player: 2 }, hit2: { kind: 'button', label: '2', keys: ['Enter'], player: 2 },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        if (net(ctx).invited && !asked) { asked = true; ctx.goto('online'); return; }
        const lang = langOf(ctx), w = TEXT[lang], c = chosen(ctx), saved = loadSaved(ctx), fire = dress(ctx, 20);
        court = new Court(ctx, c.place, four(c.who, c.foe));
        court.drift = true;
        const next = (): number => ctx.random.next(), rally = new Rally(new Score(3), next);
        demo = { rally, hands: [new Hand(rally, 0, c.who, 1, next), new Hand(rally, 1, c.foe, 1, next)] };
        fire.emitter(AIR[c.place], { x: 0, y: c.place === 1 ? 260 : 0, rate: 1.6, layer: 5 });
        calm(ctx);
        const m = (menu = new Panel(ctx)), go = (mode: Setup['mode']) => () => { tap(ctx); ctx.goto('setup', mode); };
        m.title(0, 350, w.title, lang === 'zh' ? 112 : lang === 'ja' ? 82 : 57, { outline: { color: PAL.mainInk, width: 10 } });
        m.board(0, 256, 420, 50, 'plaque'); m.text(0, 257, w.subtitle, 23, PAL.gold);
        const row = (i: number, icon: string, label: string, fn: () => void, kind = 'side'): void => {
          const y = -150 - i * 86, a = m.text(24, y + 1, label, 28, PAL.paper);
          m.button(0, y, 392, 78, kind, fn, '', 0); m.picture(-146, y, icon, 56, 6);
          a.scaleX = a.scaleY = Math.min(1, 270 / a.width);
        };
        row(0, 'ic-solo', w.solo, go('solo'), 'main');
        row(1, 'ic-two', w.local, go('local'), 'main');
        row(2, 'ic-net', w.online, () => { tap(ctx); ctx.goto('online'); });
        row(3, 'ic-cup', saved.rally ? `${w.rank}   ${w.longest.replace('n', String(saved.rally))}` : w.rank, () => { tap(ctx); ctx.platform.rank.show(); });
      },
      update: menuStep,
      leave() { court = null; menu = null; demo = null; },
    },

    /** Who plays whom, where, how strong and how long. */
    setup: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) {
        const mode = data as 'solo' | 'local', w = TEXT[langOf(ctx)], c = chosen(ctx), again = (): void => { tap(ctx); kept = menu?.spot ?? -1; ctx.goto('setup', mode); };
        dress(ctx, 20);
        calm(ctx);
        ctx.world.spawn({ x: 0, y: 0, image: 'hall' + c.place, size: { width: 1800, height: 1000 }, layer: -5 });
        const m = (menu = new Panel(ctx));
        m.button(-W / 2 + 56, H / 2 - 56, 84, 70, 'side', () => { tap(ctx); ctx.goto('title'); }, '←', 32);
        const step = (d: number) => () => { c.place = (c.place + d + 4) % 4; again(); };
        m.board(0, 326, 330, 62, 'plaque'); { const t = m.title(0, 327, w.halls[c.place], 28); t.scaleX = t.scaleY = Math.min(1, 280 / t.width); }
        m.button(-216, 326, 72, 66, 'side', step(-1), '‹', 40); m.button(216, 326, 72, 66, 'side', step(1), '›', 40);
        // The two at the table; a tap brings in somebody else.
        m.board(0, 86, 530, 392);
        m.text(0, 224, w.change, 18, PAL.dim);
        [c.who, c.foe].forEach((who, i) => {
          const x = i ? 126 : -126, turn = (): void => {
            let n = who;
            do n = (n + 1) % 4; while (n === (i ? c.who : c.foe));
            if (i) c.foe = n; else c.who = n;
            again();
          };
          m.text(x, 197, mode === 'solo' ? (i ? w.foe : w.who) : i ? w.second : w.first, 21, i ? PAL.back : PAL.top);
          m.button(x, 102, 168, 160, 'tile', turn); m.picture(x, 104, 'face' + who, 138, 5);
          m.text(x, 2, w.names[who], 25, PAL.paper);
          const t = m.text(x, -34, w.manner[who], 18, PAL.dim); t.scaleX = t.scaleY = Math.min(1, 212 / t.width);
        });
        m.title(0, 100, 'VS', 34, { font: 'number' });
        const line = (y: number, label: string, names: string[], at: number, set: (i: number) => void): void => {
          const t = m.text(-212, y, label, 22, PAL.paper, 'left'), wide = 318 / names.length;
          if (t.width > 104) { t.x -= (t.width - 104) / 2; t.scaleX = t.scaleY = 104 / t.width; }
          names.forEach((name, i) => { const b = m.button(-102 + wide * (i + 0.5), y, wide - 6, 62, i === at ? 'main' : 'side', () => { set(i); again(); }, name, 21), a = b.parts[1]; if (a.width > wide - 26) a.scaleX = a.scaleY = (wide - 26) / a.width; });
        };
        m.board(0, -208, 530, 216);
        if (mode === 'solo') line(-170, w.strength, w.levels, c.level, (i) => { c.level = i; });
        else line(-170, w.seats, [w.across, w.beside], c.seats === 'face' ? 0 : 1, (i) => { c.seats = i ? 'same' : 'face'; });
        line(-246, w.games, [w.one, w.three], c.best === 1 ? 0 : 1, (i) => { c.best = i ? 3 : 1; });
        const hint = m.text(0, -344, mode === 'local' && c.seats === 'same' ? w.twoHint : mode === 'local' ? w.faceHint : ctx.input.device === 'pad' ? w.padHint : w.hints[0], 20, PAL.dim);
        m.board(0, -345, 500, 44, 'plaque'); hint.scaleX = hint.scaleY = Math.min(1, 460 / hint.width);
        m.first = m.buttons.length;
        m.button(0, -H / 2 + 64, 400, 88, 'main', () => {
          tap(ctx); keep(ctx);
          ctx.goto('play', { mode, who: four(c.who, c.foe), me: 0, place: c.place, level: c.level, best: c.best, seats: c.seats } satisfies Setup);
        }, w.go, 38);
        m.resume(kept); kept = -1;
      },
      update: menuStep,
      leave() { menu = null; },
    },

    /** Finding each other over the network. */
    online: {
      controls: 'none',
      enter(ctx: Ctx) { const c = chosen(ctx); calm(ctx); lobby = new Lobby(ctx, c.place, c.who, c.best); },
      update(_ctx: Ctx, dt: number) { lobby?.update(dt); },
      leave(ctx: Ctx) { if (lobby) { lobby.leave(); const c = chosen(ctx); c.place = lobby.where; c.who = lobby.who; if (c.foe === c.who) c.foe = (c.who + 1) % 4; keep(ctx); } lobby = null; },
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { const setup = data as Setup; play = new Play(ctx, setup, setup.mode === 'online' ? net(ctx).room : null); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
