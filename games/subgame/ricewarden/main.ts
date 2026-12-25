// Ricewarden. Terraces of rice on a hillside. Water runs down through ditches to the fields, insects climb up the same
// ditches to eat the rice: who opens and shuts the right boards washes them away and still keeps the fields wet.
//
// rules.ts holds water, insects and devices without any picture, content/hills.ts the hills, which the platform
// keeps and hands out one after the other, look.ts what lies where on the
// screen, view.ts the hill as it is drawn, play.ts one game with its menus, link.ts and lobby.ts two over the network,
// panel.ts and skin.ts buttons and plates, words*.ts the texts. check-hills.mjs plays every hill by itself.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { net } from '../../../engine/api/net';
import { Link } from './link';
import { Lobby } from './lobby';
import { H, HILL, HILLS, IMAGES, SHEETS, W, pictures } from './look';
import { Panel, dress } from './panel';
import { Play, newGame, openHill, starsOf, type Chosen, type Setup } from './play';
import { STEP, type Game, type MapDef } from './rules';
import { FONTS, PAL } from './skin';
import { MUSIC, SOUNDS, hear } from './sounds';
import { View } from './view';
import { TEXT, langOf } from './words';

let menu: Panel | null = null;
let play: Play | null = null;
let lobby: Lobby | null = null;
let show: { game: Game; view: View; credit: number; wait: number } | null = null;
/** An invitation is followed once; who then goes home stays there. */
let asked = false;

function menuStep(ctx: Ctx, dt: number): void {
  if (show) {
    // Behind the title water runs and a few hoppers try their luck.
    show.credit += Math.min(dt, 0.1); show.wait -= dt;
    while (show.credit >= STEP) { show.credit -= STEP; show.game.step(); for (const n of show.game.take()) show.view.show(n); }
    if (show.wait <= 0) { show.wait = 5; show.game.order({ do: 'gate', run: ctx.random.pick(show.game.runs.filter((r) => r.gate)).i }); }
    show.view.update(dt, show.credit / STEP);
    if (show.game.result) { ctx.goto('title'); return; }
  }
  if (!menu) return;
  menu.update(dt);
  const p = ctx.input.pointer;
  if (p.pressed) menu.press(p.x, p.y); else menu.keys();
}
/** The hillside behind the menus. */
function ground(ctx: Ctx): void {
  const plate = (color: string, layer: number): void => { ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 3000, height: 1400, color }, layer }); };
  plate('#7fa04a', -6); plate('#16303c99', -4);
  ctx.world.spawn({ x: 0, y: 0, image: 'hill1', size: HILL, layer: -5 });
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { images: IMAGES, sheets: SHEETS, fonts: FONTS, sounds: SOUNDS, music: MUSIC, later: Array.from({ length: HILLS - 1 }, (_, i) => pictures(i + 1)).flat() },
  actions: {
    move: { kind: 'stick', label: '1', keys: 'wasd' }, ok: { kind: 'button', label: 'OK', keys: ['Space'] },
    move2: { kind: 'stick', label: '2', keys: 'arrows', player: 2 }, ok2: { kind: 'button', label: 'OK', keys: ['Enter', 'NumpadEnter'], player: 2 },
    call: { kind: 'button', label: '>>', keys: ['KeyN'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      async enter(ctx: Ctx) {
        if (net(ctx).invited && !asked) { asked = true; ctx.goto('online'); return; }
        const lang = langOf(ctx), w = TEXT[lang], fire = dress(ctx);
        ground(ctx);
        ctx.audio.music('calm', { volume: 0.5 });
        const m = (menu = new Panel(ctx)), go = (scene: string, data?: unknown) => (): void => { hear(ctx, 'tap'); ctx.goto(scene, data); };
        m.plate(0, 0, 3000, 1400, '#0f2a3640', 0, -20);
        m.title(0, 208, w.title, lang === 'zh' ? 128 : lang === 'ja' ? 108 : 116, { outline: { color: '#1f4a5c', width: 10 } });
        m.board(0, 106, 540, 50, 'plaque'); m.text(0, 107, w.subtitle, 25, PAL.gold);
        m.button(0, -40, 400, 88, 'main', go('hills', { mode: 'one' }), w.start, 38);
        m.button(-156, -146, 296, 74, 'side', go('hills', { mode: 'two' }), w.two, 24);
        m.button(156, -146, 296, 74, 'side', go('online'), w.online, 24);
        m.button(0, -240, 260, 62, 'side', () => { hear(ctx, 'tap'); ctx.platform.rank.show(); }, w.rank, 24);
        // The first hill comes from the platform; the menu does not wait for it.
        const map = await ctx.content.get<MapDef>('hills', 0);
        if (menu !== m) return;
        const game = newGame({ mode: 'one', level: 0, map }, ctx.random.int(1, 9999), 0);
        game.order({ do: 'build', pad: 0, device: 'wheel' }); game.order({ do: 'call' });
        show = { game, view: new View(ctx, game, 0, fire), credit: 0, wait: 3 };
      },
      update: menuStep,
      leave() { show = null; menu = null; },
    },
    hills: {
      controls: 'none',
      enter(ctx: Ctx, data) {
        const w = TEXT[langOf(ctx)], { content } = ctx, newest = content.reached('hills'), mode = (data as Setup | undefined)?.mode === 'two' ? 'two' : 'one';
        dress(ctx); ground(ctx);
        ctx.audio.music('calm', { volume: 0.45 });
        const m = (menu = new Panel(ctx));
        m.button(-W / 2 + 62, H / 2 - 54, 92, 70, 'side', () => { hear(ctx, 'tap'); ctx.goto('title', 'home'); }, '←', 32);
        m.board(0, H / 2 - 54, 460, 70, 'plaque'); m.title(0, H / 2 - 53, w.hills, 34);
        for (let i = 0; i < content.count('hills'); i++) {
          const x = ((i % 5) - 2) * 236, y = 176 - Math.floor(i / 5) * 190, on = content.open('hills', i), got = starsOf(ctx, i);
          const b = m.button(x, y, 212, 164, 'tile', () => { hear(ctx, on ? 'tap' : 'no', { volume: 0.6 }); if (on) void openHill(ctx, { mode, level: i }); });
          b.parts.push(m.text(x, y + 26, String(i + 1), 58, on ? PAL.ink : '#9a8f78', 'center', undefined, { font: 'number', shadow: undefined }));
          for (let k = 0; k < 3; k++) { const s = m.star(x + (k - 1) * 46, y - 44, 18, k < got); if (!on) s.alpha = 0.1; b.parts.push(s); }
          if (!on) b.parts[0].alpha = 0.7;
          if (i === newest) m.first = m.buttons.length - 1;
        }
      },
      update: menuStep,
      leave() { menu = null; },
    },
    online: {
      controls: 'none',
      enter(ctx: Ctx, data) { dress(ctx); ground(ctx); ctx.audio.music('calm', { volume: 0.45 }); const s = data as Setup | undefined; lobby = new Lobby(ctx, s?.level ?? 0); },
      update(_, dt) { lobby?.update(dt); },
      leave() { lobby?.leave(); lobby = null; },
    },
    play: {
      controls: 'none',
      async enter(ctx: Ctx, data) {
        const s = data as Chosen, room = s.mode === 'online' ? net(ctx).room : null;
        if (s.mode === 'online' && !room?.round) { ctx.goto('online'); return; }
        // After a reload the messages of the round come again at once, so who listens to them must be there before the pictures.
        const game = newGame(s, room?.round?.seed ?? ctx.random.int(1, 9999)), link = room ? new Link(room, game) : null;
        await ctx.load(pictures(s.level));
        ctx.platform.event('level_start', { level: s.level + 1 });
        play = new Play(ctx, s, game, link);
      },
      update(_, dt) { play?.update(dt); },
      leave() { play = null; },
    },
  },
});
