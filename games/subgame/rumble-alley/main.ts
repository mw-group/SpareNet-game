// Rumble Alley. Ten-pin bowling with the animals of a slightly crazy old club, alone, against the club, two to four on
// one device or over the network. One swipe throws: its direction is the aim, its speed the force, its bend the curve.
//
// pins.ts is the solver for ball and pins (the same throw always ends the same), rules.ts the score sheet, match.ts a
// game without pictures, ai.ts the hands of the club, alley.ts everything one sees in 3D, play.ts a game on the
// screen, panel.ts the buttons, text.ts the words. check-*.mjs prove solver, scoring and club.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { Alley, MODELS } from './alley';
import { AIR } from './effects';
import { net } from '../../../engine/api/net';
import { Lobby } from './lobby';
import type { Seat } from './match';
import { Panel, dress } from './panel';
import { Play, loadSaved, type Setup } from './play';
import { FONTS, H, IMAGES, PAL, W } from './skin';
import { hear, MUSIC, SOUNDS } from './sounds';
import { TEXT, langOf } from './text';

let menu: Panel | null = null;
let play: Play | null = null;
let lobby: Lobby | null = null;
/** An invitation is followed once; who then goes home stays there. */
let asked = false;
let hall: Alley | null = null;
/** What was chosen last, kept while the page is open. */
const choice = { people: 2, level: 1, place: -1, animals: [0, 1, 2, 3] };

function menuStep(ctx: Ctx, dt: number): void {
  hall?.update(dt);
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}
/** Somebody who sits out comes in for number `i`; with four at the lane two change places. */
function swap(i: number, many: number): void {
  const a = choice.animals;
  if (many > 3) [a[i], a[(i + 1) % 4]] = [a[(i + 1) % 4], a[i]];
  else { const [old] = a.splice(i, 1, a[many]); a.splice(many, 1); a.push(old); }
}
const tap = (ctx: Ctx): void => hear(ctx, 'tap', { volume: 0.7 });

/** An empty evening at the club behind the menus. */
function evening(ctx: Ctx, place: number, animals: number[]): void {
  const fire = dress(ctx, 20);
  hall = new Alley(ctx, place, animals);
  hall.drift = true;
  hall.club.forEach((b, i) => { b.at([-0.98, 0.98, -1.2, 1.24][i], [0.5, 0.8, 3.4, 3.7][i]); b.face([168, 194, 158, 200][i], true); b.play(['cheer', 'clap', 'idle', 'idle'][i]); });
  fire.emitter(AIR[place], { x: 0, y: place === 1 ? 260 : 0, rate: 1.6, layer: 5 });
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: { images: IMAGES, models: MODELS, fonts: FONTS, sounds: SOUNDS, music: MUSIC },
  actions: {
    left: { kind: 'button', label: '←', keys: ['ArrowLeft'] }, right: { kind: 'button', label: '→', keys: ['ArrowRight'] },
    up: { kind: 'button', label: '↑', keys: ['ArrowUp'] }, down: { kind: 'button', label: '↓', keys: ['ArrowDown'] },
    ok: { kind: 'button', label: 'OK', keys: ['Space', 'Enter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
    aimLeft: { kind: 'button', label: '<', keys: ['KeyA'] }, aimRight: { kind: 'button', label: '>', keys: ['KeyD'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        if (net(ctx).invited && !asked) { asked = true; ctx.goto('online'); return; }
        const lang = langOf(ctx), w = TEXT[lang], saved = loadSaved(ctx);
        if (choice.place < 0) choice.place = saved.place;
        evening(ctx, choice.place, choice.animals);
        ctx.audio.music('lobby', { volume: 0.45 });
        const m = (menu = new Panel(ctx)), go = (mode: Setup['mode']) => () => { tap(ctx); ctx.goto('setup', mode); };
        m.title(0, 346, w.title, lang === 'zh' ? 116 : lang === 'ja' ? 76 : 80, { outline: { color: PAL.mainInk, width: 10 } });
        m.board(0, 250, 420, 50, 'plaque'); m.text(0, 251, w.subtitle, 24, PAL.gold);
        const row = (i: number, icon: string, label: string, fn: () => void, kind = 'side'): void => {
          const y = -106 - i * 80, a = m.text(24, y + 1, label, 27, PAL.paper);
          m.button(0, y, 384, 74, kind, fn, '', 0); m.picture(-142, y, icon, 54, 6);
          a.scaleX = a.scaleY = Math.min(1, 262 / a.width);
        };
        row(0, 'ic-solo', w.solo, go('solo'), 'main');
        row(1, 'ic-ball', w.versus, go('club'), 'main');
        row(2, 'ic-group', w.local, go('local'));
        row(3, 'ic-net', w.online, () => { tap(ctx); ctx.goto('online'); });
        row(4, 'ic-cup', saved.best ? `${w.rank}   ${w.best} ${saved.best}` : w.rank, () => { tap(ctx); ctx.platform.rank.show(); });
      },
      update: menuStep,
      leave() { hall = null; menu = null; },
    },

    /** Who bowls, where, and how good the club is. */
    setup: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) {
        const mode = data as Setup['mode'], w = TEXT[langOf(ctx)], many = mode === 'solo' ? 1 : choice.people, again = (): void => { tap(ctx); ctx.goto('setup', mode); };
        dress(ctx, 20);
        ctx.audio.music('lobby', { volume: 0.45 });
        ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 4, height: H * 2, color: '#2a1a16' }, layer: -6 });
        ctx.world.spawn({ x: 0, y: 176, image: 'alley' + choice.place, size: { width: 1152, height: 640 }, layer: -5 });
        ctx.world.spawn({ x: 0, y: -330, shape: { kind: 'rect', width: W * 4, height: 420, color: '#2a1a16' }, layer: -4 });
        const m = (menu = new Panel(ctx));
        m.button(-W / 2 + 56, H / 2 - 56, 84, 70, 'side', () => { tap(ctx); ctx.goto('title'); }, '←', 32);
        // Where: big picture behind, arrows beside its name.
        const step = (d: number) => () => { choice.place = (choice.place + d + 4) % 4; again(); };
        m.board(0, 322, 330, 62, 'plaque'); m.title(0, 323, w.alleys[choice.place], 30);
        m.button(-216, 322, 72, 66, 'side', step(-1), '‹', 40); m.button(216, 322, 72, 66, 'side', step(1), '›', 40);
        // Who: the faces, one tap brings in somebody else.
        m.board(0, -14, 520, 262);
        m.text(0, 82, mode === 'solo' ? w.who : `${w.who}?   ${w.change}`, 21, PAL.dim);
        for (let i = 0; i < many; i++) {
          const x = (i - (many - 1) / 2) * 122, a = choice.animals[i];
          m.button(x, 0, 114, 118, 'tile', () => { swap(i, many); again(); });
          m.picture(x, 4, 'face' + a, 98, 5);
          const label = mode === 'solo' ? w.names[a] : mode === 'club' ? (i ? w.names[a] : w.you) : w.player.replace('n', String(i + 1));
          m.text(x, -78, label, 22, i === 0 && mode === 'club' ? PAL.gold : PAL.paper);
        }
        let y = -196;
        if (mode !== 'solo') {
          m.text(-236, y, w.people, 23, PAL.paper, 'left');
          [2, 3, 4].forEach((n, i) => m.button(-20 + i * 108, y, 100, 64, n === many ? 'main' : 'side', () => { choice.people = n; again(); }, String(n), 28));
          y -= 78;
        }
        if (mode === 'club') {
          m.text(-236, y, w.strength, 23, PAL.paper, 'left');
          w.levels.forEach((t, i) => m.button(-34 + i * 122, y, 116, 64, i === choice.level ? 'main' : 'side', () => { choice.level = i; again(); }, t, 22));
          y -= 78;
        }
        m.first = m.buttons.length;
        m.button(0, -H / 2 + 74, 400, 92, 'main', () => {
          tap(ctx);
          const seats: Seat[] = Array.from({ length: many }, (_, i) => ({ animal: choice.animals[i], kind: mode === 'club' && i ? 'cpu' : 'me', level: choice.level, name: mode === 'club' && !i ? w.you : mode === 'local' ? `${w.player.replace('n', String(i + 1))} ${w.names[choice.animals[i]]}` : '' }));
          const saved = loadSaved(ctx);
          saved.place = choice.place; ctx.save.set('club', saved);
          ctx.goto('play', { mode, seats, place: choice.place } satisfies Setup);
        }, w.go, 38);
      },
      update: menuStep,
      leave() { menu = null; },
    },

    /** Finding each other over the network. */
    online: {
      controls: 'none',
      enter(ctx: Ctx) { if (choice.place < 0) choice.place = loadSaved(ctx).place; lobby = new Lobby(ctx, choice.place, choice.animals[0]); },
      update(_ctx: Ctx, dt: number) { lobby?.update(dt); },
      leave() { if (lobby) { lobby.leave(); choice.place = lobby.where; } lobby = null; },
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { const setup = data as Setup; play = new Play(ctx, setup, setup.mode === 'online' ? net(ctx).room : null); },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
