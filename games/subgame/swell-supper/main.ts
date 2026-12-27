// Swell Supper. Two to four cook together in the galley of an old ferry: cut, boil, fry, wash, serve. The ship leans, and
// what lies on a smooth counter slides: to the others, into the pot, or to the floor. Alone with a helper, two to four at
// one device, or over the network.
//
// rules.ts is the galley as numbers, content/levels.ts the fifteen maps, which the platform keeps, helper.ts the computer's cook, kitchen.ts everything one
// sees in 3D, hud.ts what is written on it, play.ts a round, link.ts and lobby.ts the network, text.ts the words.
// check-galley.mjs lets helpers cook every map.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import { MODELS } from './kitchen';
import { Lobby } from './lobby';
import { Panel, dress } from './panel';
import { cook, Play, loadSaved, type Setup } from './play';
import { FONTS, H, IMAGES, PAL, PRINT, W } from './skin';
import { hear, MUSIC, SOUNDS } from './sounds';
import { TEXT, langOf } from './text';

let menu: Panel | null = null;
let play: Play | null = null;
let lobby: Lobby | null = null;
let kept = -1;
/** Gamepads that were there when the list of galleys was drawn for one device, -1 elsewhere. */
let pads = -1;
/** An invitation is followed once; who then goes home stays there. */
let asked = false;
const choice = { people: 2, place: -1, look: 0 };

function step(ctx: Ctx, dt: number): void {
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}
const tap = (ctx: Ctx): void => hear(ctx, 'tap', { volume: 0.7 });

/** The models come while the title is being looked at; a round waits for them. */
const stock = (ctx: Ctx): Promise<void> => ctx.load(Object.keys(MODELS));
let round = 0;

export default defineGame({
  musicFade: true,
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { images: IMAGES, models: MODELS, fonts: FONTS, sounds: SOUNDS, music: MUSIC, later: Object.keys(MODELS) },
  actions: {
    move: { kind: 'stick', label: 'WASD', keys: 'wasd', player: 1 }, move2: { kind: 'stick', label: '← →', keys: 'arrows', player: 2 },
    act: { kind: 'button', label: 'OK', keys: ['Space', 'KeyF'], player: 1 }, act2: { kind: 'button', label: 'OK', keys: ['Enter', 'ShiftRight', 'Slash'], player: 2 },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'], player: 1 },
    // The third and the fourth cook at one computer have a gamepad each.
    move3: { kind: 'stick', label: '', keys: 'none', player: 3 }, act3: { kind: 'button', label: 'OK', player: 3 },
    move4: { kind: 'stick', label: '', keys: 'none', player: 4 }, act4: { kind: 'button', label: 'OK', player: 4 },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        stock(ctx).catch(() => undefined);
        if (net(ctx).invited && !asked) { asked = true; ctx.goto('online'); return; }
        const lang = langOf(ctx), w = TEXT[lang];
        dress(ctx, 20);
        ctx.world.spawn({ x: 0, y: 0, image: 'harbour', size: { width: 1280, height: 720 }, layer: -5 });
        if (MUSIC.lobby) ctx.audio.music('lobby', { volume: 0.45 });
        const m = (menu = new Panel(ctx)), x = -238;
        m.title(x, 186, w.title, lang === 'en' ? 64 : 78, { outline: { color: PAL.ink, width: 10 } });
        m.board(x, 118, 400, 44, 'plaque'); const s = m.text(x, 118, w.subtitle, 19, PAL.print, 'center', undefined, { shadow: undefined }); s.scaleX = s.scaleY = Math.min(1, 360 / s.width);
        const row = (i: number, icon: string, label: string, fn: () => void, kind = 'side'): void => {
          const y = 50 - i * 76, a = m.text(x + 24, y + 1, label, 25, PAL.paper);
          m.button(x, y, 350, 70, kind, fn, '', 0); m.picture(x - 126, y, icon, 50, 6);
          a.scaleX = a.scaleY = Math.min(1, 230 / a.width);
        };
        row(0, 'ic-solo', w.solo, () => { tap(ctx); ctx.goto('setup', 'solo'); }, 'main');
        row(1, 'ic-group', w.local, () => { tap(ctx); ctx.goto('setup', 'local'); });
        row(2, 'ic-net', w.online, () => { tap(ctx); ctx.goto('online'); });
        row(3, 'ic-cup', w.rank, () => { tap(ctx); ctx.platform.rank.show(); });
      },
      update: step,
      leave() { menu = null; },
    },

    /** Which galley, and at one device how many cooks. */
    setup: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) {
        const mode = data as 'solo' | 'local', w = TEXT[langOf(ctx)], saved = loadSaved(ctx), touch = ctx.input.device === 'touch', again = (): void => { tap(ctx); kept = menu?.spot ?? -1; ctx.goto('setup', mode); };
        const reached = ctx.content.reached('levels');
        choice.place = Math.min(reached, choice.place < 0 ? saved.last : choice.place);
        const most = touch ? 4 : Math.max(2, ctx.input.pads);
        pads = mode === 'local' && !touch ? ctx.input.pads : -1;
        choice.people = Math.min(most, Math.max(2, choice.people));
        dress(ctx, 20);
        ctx.world.spawn({ x: 0, y: 0, image: 'harbour', size: { width: 1280, height: 720 }, layer: -5 });
        const m = (menu = new Panel(ctx));
        m.button(-W / 2 + 54, H / 2 - 44, 80, 62, 'side', () => { tap(ctx); ctx.goto('title'); }, '←', 30);
        m.title(mode === 'local' && most > 2 ? -170 : 0, H / 2 - 44, w.pick, 32);
        if (mode === 'local' && most > 2) { m.text(130, H / 2 - 44, w.people, 21, PAL.paper, 'center', undefined, { outline: { color: PAL.ink, width: 5 } }); [2, 3, 4].slice(0, most - 1).forEach((n, i) => m.button(222 + i * 84, H / 2 - 44, 78, 58, n === choice.people ? 'main' : 'side', () => { choice.people = n; again(); }, String(n), 26)); }
        m.first = m.buttons.length;
        for (let i = 0; i < ctx.content.count('levels'); i++) {
          const x = -368 + (i % 5) * 184, y = 118 - Math.floor(i / 5) * 124, on = ctx.content.open('levels', i);
          m.button(x, y, 176, 114, on ? 'tile' : 'strip', () => {
            tap(ctx);
            if (!on) return;
            choice.place = i;
            const kinds: Setup['kinds'] = mode === 'solo' ? ['me', 'cpu'] : Array.from({ length: choice.people }, () => 'me' as const);
            void cook(ctx, { mode, level: i, looks: kinds.map((_k, n) => n), kinds });
          });
          if (i === choice.place) m.first = m.buttons.length - 1;
          m.text(x, y + 26, String(i + 1), 34, on ? PAL.main : PAL.faint, 'center', undefined, { font: 'number', ...(on ? PRINT : {}) });
          const name = m.text(x, y - 6, w.kitchens[i], 18, on ? PAL.ink : PAL.faint, 'center', undefined, on ? PRINT : {});
          name.scaleX = name.scaleY = Math.min(1, 150 / name.width);
          for (let k = 0; k < 3; k++) m.picture(x + (k - 1) * 30, y - 34, ctx.content.won('levels', i) && k < (saved.stars[i] ?? 0) ? 'ic-star' : 'ic-star0', 26);
        }
        m.board(0, -H / 2 + 26, 880, 44, 'plaque');
        const device = ctx.input.device, help = device === 'touch' ? (mode === 'local' ? w.keys.many : w.keys.touch) : mode === 'local' ? w.keys.keys + w.keys.more : device === 'pad' ? w.keys.pad : w.keys.solo, t = m.text(0, -H / 2 + 26, help, 18, PAL.print, 'center', undefined, { shadow: undefined });
        t.scaleX = t.scaleY = Math.min(1, 840 / t.width);
        m.resume(kept); kept = -1;
      },
      update(ctx: Ctx, dt: number) {
        step(ctx, dt);
        // Another gamepad has come: more cooks can be chosen.
        if (menu && pads >= 0 && ctx.input.pads !== pads) { pads = ctx.input.pads; kept = menu.spot; ctx.goto('setup', 'local'); }
      },
      leave() { menu = null; },
    },

    online: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) { const over = (data as { over?: number } | undefined)?.over; if (over !== undefined) Lobby.over = over; lobby = new Lobby(ctx, choice.place < 0 ? loadSaved(ctx).last : choice.place, choice.look); },
      update(_ctx: Ctx, dt: number) { lobby?.update(dt); },
      leave() { if (lobby) { lobby.leave(); choice.place = lobby.where; choice.look = lobby.animal; } lobby = null; },
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) {
        const setup = data as Setup, mine = ++round, w = TEXT[langOf(ctx)];
        choice.place = setup.level;
        const line = ctx.world.spawn({ x: 0, y: 0, text: { text: w.loading, size: 26, font: 'text', color: PAL.paper } });
        const go = (): void => { if (mine !== round) return; line.kill(); play = new Play(ctx, setup, setup.mode === 'online' ? net(ctx).room : null); };
        // Without a line it is tried again every two seconds.
        const fetch = (): void => { stock(ctx).then(go, () => { if (mine === round) ctx.time.after(2, fetch); }); };
        fetch();
      },
      update(_ctx: Ctx, dt: number) { play?.update(dt); },
      leave() { round++; play = null; },
    },
  },
});
