// Lantern Drums. Lanterns slide down two ropes to the festival drum; a stroke in time lights them, and the dark lane
// grows bright. Left hand the skin, right hand the rim. Alone, or two side by side.
//
// judge.ts holds the rules without pictures, songs.ts the songs, content/charts.ts who strikes when (kept by the platform, not in the game), clock.ts the time of
// the song, stage.ts ropes and lanterns, play.ts a song on the screen, panel.ts the buttons, text.ts the words.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { Clock } from './clock';
import { AIR, FEAST } from './effects';
import { GREAT, type Round } from './judge';
import { Panel, dress, plates } from './panel';
import { Play, type Setup } from './play';
import { load, store } from './save';
import { FONTS, GILT, H, IMAGES, PAL, W } from './skin';
import { SONGS, lastOpen, sheetAt, type Sheet } from './songs';
import { MUSIC, SOUNDS } from './sounds';
import { Lane } from './stage';
import { TEXT, fill, langOf } from './text';

let menu: Panel | null = null;
let lane: Lane | null = null;
let play: Play | null = null;
/** Where the frame of keys and gamepad stood before a menu was drawn anew. */
let kept = -1;
/** How bright the lane stands behind the result. */
let shine = 0;
const calm = (ctx: Ctx): void => ctx.audio.music('evening', { volume: 0.5 });
/** To the choice of songs, beginning with one that can be played. */
const choose = (ctx: Ctx, players: number) => (): void => {
  const s = load(ctx), last = lastOpen(ctx.content.reached('charts'));
  if (s.song > last) { s.song = last; store(ctx, s); }
  ctx.goto('songs', players);
};
const signed = (n: number): string => (n > 0 ? '+' : '') + n;

/** The timing test: ticks so many seconds apart; the first taps only serve to get into the beat. */
const TICK = 0.6, TAPS = 12, WARM = 4;
let test: { clock: Clock; tap(off: number): void; failed(): void } | null = null;

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { images: IMAGES, fonts: FONTS, sounds: SOUNDS, music: { ...MUSIC, ...Object.fromEntries(SONGS.map((s) => [s.id, `sfx/${s.id}.mp3`])), metronome: 'sfx/metronome.wav' } },
  actions: {
    move: { kind: 'stick', label: '←→', keys: 'arrows' },
    // The order decides the gamepad: A, X, B for the first pad, A and X for the second.
    ok: { kind: 'button', label: 'OK', keys: ['Enter', 'Space'] },
    d: { kind: 'button', label: '1 L', keys: ['KeyD'] }, f: { kind: 'button', label: '1 R', keys: ['KeyF'] },
    k: { kind: 'button', label: '2 R', keys: ['KeyK'], player: 2 }, j: { kind: 'button', label: '2 L', keys: ['KeyJ'], player: 2 },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], fire = dress(ctx);
        lane = new Lane(ctx);
        fire.emitter(AIR, { x: 0, y: -40, rate: 2.5, layer: 1 });
        calm(ctx);
        const m = (menu = new Panel(ctx));
        m.picture(-320, -50, 'great-on', 190, 228, 1); m.picture(320, -50, 'great-on', 190, 228, 1);
        m.title(0, 172, w.title, 92, { outline: { color: PAL.mainInk, width: 9 } }, 860);
        m.board(0, 92, 330, 42, 'plaque'); m.text(0, 93, w.subtitle, 21, { color: PAL.gold }, 280);
        m.button(0, 18, 340, 72, 'main', w.solo, 28, choose(ctx, 1));
        m.button(0, -64, 340, 72, 'main', w.duo, 28, choose(ctx, 2));
        m.button(-88, -146, 166, 62, 'side', w.timing, 21, () => ctx.goto('timing'));
        m.button(88, -146, 166, 62, 'side', w.rank, 21, () => ctx.platform.rank.show());
      },
      update(_ctx: Ctx, dt: number) { lane?.update(dt, 0.75); menu?.update(dt); },
    },

    /** Which song, how hard, how fast the lanterns come. `data` is the number of players. */
    songs: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) {
        const duo = data === 2, lang = langOf(ctx), w = TEXT[lang], s = load(ctx), song = SONGS[s.song] ?? SONGS[0];
        const last = lastOpen(ctx.content.reached('charts')), shut = SONGS.indexOf(song) > last;
        const change = (fn: () => void) => () => { fn(); store(ctx, s); kept = menu?.spot ?? -1; ctx.goto('songs', data); };
        dress(ctx);
        lane = new Lane(ctx);
        calm(ctx);
        const m = (menu = new Panel(ctx));
        m.button(-416, 226, 92, 60, 'side', '←', 28, () => ctx.goto('title'));
        m.board(-238, -22, 400, 420); const art = m.picture(-238, 26, 'art-' + song.id, 268);
        if (shut) { art.alpha = 0.3; m.picture(-238, 26, 'great-off', 120, 144, 5); }
        m.title(-238, -144, song.name[lang], 34, {}, 330); m.text(-238, -184, song.mood[lang], 17, { color: PAL.dim }, 330);
        if (SONGS.length > 1) m.text(-238, 218, `${SONGS.indexOf(song) + 1} / ${SONGS.length}`, 26, { font: 'number', color: PAL.gold });
        if (SONGS.length > 1) for (const d of [-1, 1]) m.button(-238 + d * 168, 26, 52, 80, 'side', d < 0 ? '‹' : '›', 34, change(() => { s.song = (s.song + d + SONGS.length) % SONGS.length; }));
        m.board(214, 48, 470, 340);
        // A song that is not open yet says what opens it, and leads to the last one that is.
        if (shut) {
          m.text(214, 84, w.locked, 28, { color: PAL.gold }, 410);
          fill(w.howOpen, SONGS[SONGS.indexOf(song) - 1].name[lang]).split('\n').forEach((part, i) => m.text(214, 34 - i * 36, part, 24, {}, 410));
          m.first = m.count;
          m.button(214, -178, 400, 78, 'main', fill(w.goOpen, SONGS[last].name[lang]), 28, change(() => { s.song = last; }));
          m.resume(kept);
          kept = -1;
          return;
        }
        const row = (y: number, label: string, names: string[], at: number, set: (i: number) => void): void => {
          m.text(22, y + 45, label, 21, { color: PAL.dim, align: 'left' });
          names.forEach((name, i) => m.button(82 + i * 132, y, 126, 58, i === at ? 'main' : 'side', name, 21, change(() => set(i)), i === at ? '#ffffff' : PAL.dim));
        };
        if (duo) {
          row(134, w.first, w.levels, s.pair[0], (i) => { s.pair = [i, s.pair[1]]; });
          row(36, w.second, w.levels, s.pair[1], (i) => { s.pair = [s.pair[0], i]; });
        } else {
          const best = ctx.content.best('charts', sheetAt(SONGS.indexOf(song), s.level)), lit = best ? s.lit[song.id + '/' + s.level] ?? 0 : 0;
          row(146, '', w.levels, s.level, (i) => { s.level = i; });
          for (let i = 0; i < 3; i++) m.picture(48 + i * 50, 58, i < lit ? 'great-on' : 'great-off', 50, 60);
          m.text(200, 58, best ? fill(w.best, best.toLocaleString('en-US')) : w.never, 21, { align: 'left', color: best ? PAL.gold : PAL.dim }, 200);
        }
        row(-62, w.speed, w.speeds, s.speed, (i) => { s.speed = i; });
        m.first = m.count;
        m.button(214, -178, 400, 78, 'main', w.start, 32, () => {
          const at = SONGS.indexOf(song), levels = duo ? s.pair : [s.level];
          ctx.audio.play('choose');
          // The menu stays to be seen, but takes no more presses, until the sheets are there.
          menu = null;
          void Promise.all(levels.map((l) => ctx.content.get<Sheet>('charts', sheetAt(at, l)))).then((sheets) => ctx.goto('play', { song: at, levels, sheets } satisfies Setup));
        });
        m.resume(kept);
        kept = -1;
      },
      update(_ctx: Ctx, dt: number) { lane?.update(dt, 0.2); menu?.update(dt); },
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) {
        ctx.audio.music(null);
        play = new Play(ctx, data as Setup, load(ctx));
        plates().button({ x: 436, y: 232, width: 64, height: 56, label: 'II', layer: 45, onTap: () => void play?.pause() });
      },
      update(ctx: Ctx, dt: number) {
        play?.update(dt);
        if (play?.over) { const { setup, rounds } = play; ctx.goto('result', { setup, rounds }); }
      },
      leave() { play?.leave(); play = null; },
    },

    result: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) {
        const { setup, rounds } = data as { setup: Setup; rounds: Round[] }, lang = langOf(ctx), w = TEXT[lang], s = load(ctx), song = SONGS[setup.song], duo = rounds.length > 1, fire = dress(ctx);
        s.played++;
        if (!duo) {
          const key = song.id + '/' + rounds[0].level;
          s.lit = { ...s.lit, [key]: Math.max(rounds[0].greats, s.lit[key] ?? 0) };
        }
        store(ctx, s);
        ctx.platform.event('level_end', { song: song.id, players: rounds.length, level: rounds[0].level, light: rounds[0].light, score: rounds[0].score });
        lane = new Lane(ctx);
        shine = Math.max(...rounds.map((r) => r.light));
        const m = (menu = new Panel(ctx));
        m.title(0, 226, duo ? song.name[lang] : w.ends[rounds[0].greats], 44, {}, 860);
        let line: Actor | null = null;
        rounds.forEach((r, i) => {
          const x = duo ? (i ? 232 : -232) : 0, wide = duo ? 446 : 640, k = duo ? 0.84 : 1;
          m.board(x, 4, wide, 370);
          for (let g = 0; g < 3; g++) {
            const gx = x + (g - 1) * 128 * k, gy = 98;
            m.picture(gx, gy, 'great-off', 100 * k, 120 * k);
            if (g < r.greats) ctx.time.after(0.7 + g * 0.6 + i * 0.25, () => {
              const a: Actor = m.picture(gx, gy, 'great-on', 100 * k, 120 * k, 5);
              a.scaleX = a.scaleY = 0.7;
              void a.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'back');
              ctx.audio.play('lamp' + (g + 1));
              fire.burst('pickup', gx, gy, { layer: 58, scale: 1.3 });
              if (g === 2) fire.burst(FEAST, x, -100, { layer: 57 });
            });
          }
          m.title(x, 6, r.score.toLocaleString('en-US'), 44 * k, { font: 'number' });
          m.text(x, -38, `${fill(w.light, Math.round(r.light * 100))}　${w.levels[r.level]}`, 20, { color: PAL.gold }, wide - 80);
          const rows: [string, number, string][] = [[w.perfect, r.count.perfect, PAL.gold], [w.good, r.count.good, PAL.good], [w.miss, r.count.miss, PAL.dim], [w.most, r.best, PAL.paper]];
          rows.forEach(([name, n, color], c) => { const cx = x + (c - 1.5) * (wide / 4.6); m.text(cx, -76, name, 18, { color: PAL.dim }, wide / 4.9); m.text(cx, -106, String(n), 27, { font: 'number', color }); });
          const need = Math.max(1, Math.ceil(((GREAT[r.greats] ?? 1) - r.light) * 100));
          const closed = !duo && lastOpen(ctx.content.reached('charts')) === setup.song && setup.song < SONGS.length - 1;
          line = m.text(x, -141, r.greats >= 2 && r.level < 2 ? fill(w.harder, w.levels[r.level + 1]) : r.greats < 3 ? fill(r.greats ? w.further : closed ? w.toOpen : w.short, need) : '', 20, { color: PAL.paper }, wide - 90);
          if (duo && r.score >= rounds[1 - i].score) m.text(x, 164, r.score === rounds[1 - i].score ? w.tie : w.win, 22, { color: PAL.gold });
        });
        // Alone, the platform keeps the best of every sheet and adds them up for the ranking; the first great lantern opens the next song.
        if (!duo) {
          const [r] = rounds, c = ctx.content, at = sheetAt(setup.song, r.level), old = c.best('charts', at), last = lastOpen(c.reached('charts'));
          void c.result('charts', at, { won: r.greats > 0, score: r.score }).then((v) => {
            if (menu !== m || !v.ok) return;
            if (old && r.greats && r.score > old) m.text(226, 6, w.record, 26, { color: PAL.gold }, 150);
            const next = lastOpen(v.reached);
            if (next <= last) return;
            line?.kill();
            m.text(0, -141, fill(w.opened, SONGS[next].name[lang]), 23, { color: PAL.gold }, 550);
            // The way back leads straight to the new song.
            s.song = next;
            store(ctx, s);
          });
        }
        const on = (scene: string, to: unknown) => () => { void ctx.platform.ads.break().then(() => ctx.goto(scene, to)); };
        m.button(-170, -218, 300, 70, 'side', SONGS.length > 1 ? w.songs : w.change, 25, on('songs', rounds.length));
        m.button(170, -218, 300, 70, 'main', w.again, 27, on('play', setup));
        m.first = 1;
        ctx.audio.play('finish', { volume: 0.8 });
      },
      update(_ctx: Ctx, dt: number) { lane?.update(dt, shine); menu?.update(dt); },
    },

    /** Ticks to tap along with: the middle of the differences is how late this device's sound arrives. */
    timing: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], s = load(ctx), show = (): string => fill(w.now, signed(Math.round(s.offset * 1000)));
        ctx.audio.music(null);
        dress(ctx);
        lane = new Lane(ctx);
        const m = (menu = new Panel(ctx));
        m.button(-416, 226, 92, 60, 'side', '←', 28, () => ctx.goto('title'));
        m.title(0, 222, w.timing, 44, {}, 560);
        m.board(0, 24, 680, 300);
        m.text(0, 126, ctx.input.device === 'touch' ? w.timingHelp : w.timingKeys, 25, {}, 600); m.text(0, 86, w.timingWhy, 17, { color: PAL.dim }, 600);
        m.board(0, 2, 380, 110, 'plaque');
        const big = m.text(0, 16, show(), 38, GILT), count = ctx.input.device === 'touch' ? w.more : w.moreKeys, more = m.text(0, -28, fill(count, TAPS), 21, { color: PAL.gold });
        const put = (v: number): void => { s.offset = Math.max(-0.1, Math.min(0.5, v)); store(ctx, s); big.setText(show()); };
        m.button(-256, 2, 84, 70, 'side', '−', 32, () => put(s.offset - 0.01)); m.button(256, 2, 84, 70, 'side', '+', 32, () => put(s.offset + 0.01));
        m.button(-130, -192, 240, 70, 'side', w.reset, 24, () => put(0));
        m.first = m.count;
        m.button(130, -192, 240, 70, 'main', w.done, 26, () => ctx.goto('title'));
        let off: number[] = [], rest = false;
        // The answer stays for a while: whoever goes on tapping would wipe it away at once.
        const answer = (text: string): void => { more.setText(text); rest = true; ctx.time.after(2.5, () => { rest = false; }); };
        test = { clock: new Clock(ctx, 'metronome'), failed: () => more.setText(w.failed), tap(d) {
          if (rest) return;
          off.push(d);
          if (off.length < TAPS) { more.setText(fill(count, TAPS - off.length)); return; }
          const steady = off.slice(WARM).sort((a, b) => a - b);
          off = [];
          // Taps all over the place say nothing about the sound: ask for another round instead of setting a wrong value.
          if (steady[6] - steady[1] > 0.14) { answer(w.uneven); return; }
          put(Math.round(steady[steady.length >> 1] * 1000) / 1000);
          answer(w.found);
          big.scaleX = big.scaleY = 1.25;
          void big.tween({ scaleX: 1, scaleY: 1 }, 0.5, 'out');
        } };
      },
      update(ctx: Ctx, dt: number) {
        lane?.update(dt, 0.2);
        menu?.update(dt);
        if (!test) return;
        if (test.clock.failed) { test.failed(); return; }
        if (test.clock.over) test.clock = new Clock(ctx, 'metronome');
        const t = test.clock.time, { input } = ctx;
        if (t === null) return;
        if (!input.pointers.some((f) => f.pressed && Math.abs(f.x) < 200 && Math.abs(f.y - 10) < 130) && !['d', 'f', 'j', 'k'].some((a) => input.pressed(a))) return;
        // Late sound may be nearly half a second behind: a tap counts from a fifth of a tick early to four fifths late.
        const hit = ['d', 'f', 'j', 'k'].find((a) => input.pressed(a)), beat = Math.max(0, t - Math.min(input.age(hit), 0.2)) % TICK;
        test.tap(beat > TICK * 0.8 ? beat - TICK : beat);
      },
      leave() { test?.clock.stop(0.1); test = null; },
    },
  },
});
