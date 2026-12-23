// Rooftop Encore. A dancer on a roof over the night city. Every bar brings a row of arrows: press them in order, then
// strike once on the fourth beat. The better the strikes, the richer she dances.
//
// judge.ts holds the rules without pictures, songs.ts and maps.ts the songs and their rows, clock.ts the time of the
// song, stage.ts roof, city and camera, dancer.ts which move comes next (dance/ makes the moves), play.ts a dance on the
// screen, panel.ts the buttons, text.ts the words.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { Clock } from './clock';
import { Dancer } from './dancer';
import { AIR, FEAST } from './effects';
import { STARS, type Dance } from './judge';
import { Panel, dress, plates } from './panel';
import { Play, type Setup } from './play';
import { load, store } from './save';
import { FONTS, GILT, H, IMAGES, PAL, W } from './skin';
import { SONGS } from './songs';
import { MUSIC, SOUNDS } from './sounds';
import { Roof } from './stage';
import { TEXT, fill, langOf } from './text';

let menu: Panel | null = null;
let roof: Roof | null = null;
let star: Dancer | null = null;
let play: Play | null = null;
let kept = -1;
/** Beats since the scene began: in the menus she dances for herself. */
let idle = 0;
let told = -1;
/** New rows for every dance. */
const deal = (): number => 1 + Math.floor(Math.random() * 99998);
const signed = (n: number): string => (n > 0 ? '+' : '') + n;

/** The roof behind a menu, with the dancer on it. */
function scenery(ctx: Ctx, x: number, a: number, d: number, h: number): void {
  roof = new Roof(ctx);
  roof.look = 1.0;
  roof.view(a, d, h, true);
  star = new Dancer(roof.stage, 'rin', x);
  idle = 0; told = -1;
}
/** `level` how richly she dances for herself. */
function breathe(dt: number, level: number): void {
  idle += dt * 1.9;
  const bar = Math.floor(idle / 4);
  if (bar !== told) { told = bar; star?.next(bar * 4, level && bar % 5 === 4 ? 0 : level, ['cool', 'small', 'wide'][bar >> 1 & 1]); }
  star?.update(idle);
  roof?.update(dt, null, 0.35);
  menu?.update(dt);
}

/** The timing test: ticks so many seconds apart; the first taps only serve to get into the beat. */
const TICK = 0.6, TAPS = 12, WARM = 4;
let test: { clock: Clock; tap(off: number): void; failed(): void } | null = null;

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { images: IMAGES, fonts: FONTS, sounds: SOUNDS, music: { ...MUSIC, metronome: 'sfx/metronome.wav' }, models: { rin: 'rin.glb' } },
  actions: {
    move: { kind: 'stick', label: '←→', keys: 'both' },
    // The order decides the gamepad: A strikes, X, B and Y are left, right and up as well.
    hit: { kind: 'button', label: 'OK', keys: ['Space', 'Enter'] },
    left: { kind: 'button', label: '←', keys: ['ArrowLeft', 'KeyA'] }, right: { kind: 'button', label: '→', keys: ['ArrowRight', 'KeyD'] },
    up: { kind: 'button', label: '↑', keys: ['ArrowUp', 'KeyW'] }, down: { kind: 'button', label: '↓', keys: ['ArrowDown', 'KeyS'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], fire = dress(ctx);
        scenery(ctx, 0.95, 6, 5.4, 1.25);
        fire.emitter(AIR, { x: 0, y: 0, rate: 1.6, layer: 1 });
        const m = (menu = new Panel(ctx));
        m.title(-214, 150, w.title, 72, {}, 470);
        m.text(-214, 92, w.subtitle, 19, { color: '#d9fbff', outline: { color: PAL.ink, width: 4 } }, 450);
        m.button(-214, 8, 300, 76, 'main', w.solo, 30, () => ctx.goto('songs'));
        m.button(-292, -80, 144, 58, 'side', w.timing, 19, () => ctx.goto('timing'));
        m.button(-136, -80, 144, 58, 'side', w.rank, 19, () => ctx.platform.rank.show());
      },
      update(_ctx: Ctx, dt: number) { breathe(dt, 1); },
    },

    /** Which song and how hard. */
    songs: {
      controls: 'none',
      enter(ctx: Ctx) {
        const lang = langOf(ctx), w = TEXT[lang], s = load(ctx), song = SONGS[s.song] ?? SONGS[0];
        const change = (fn: () => void) => () => { fn(); store(ctx, s); kept = menu?.spot ?? -1; ctx.goto('songs'); };
        dress(ctx);
        scenery(ctx, -1.55, 0, 6.0, 1.3);
        const m = (menu = new Panel(ctx)), x = 176, best = s.best[song.id + '/' + s.level];
        m.button(-420, 226, 84, 56, 'side', '←', 26, () => ctx.goto('title'));
        m.board(x, 16, 560, 420);
        m.picture(x - 168, 108, 'art-' + song.id, 168);
        m.title(x + 98, 158, song.name[lang], 38, {}, 300); m.text(x + 98, 116, song.mood[lang], 16, { color: PAL.dim }, 310);
        for (let i = 0; i < 3; i++) m.picture(x + 26 + i * 44, 64, best && i < best.stars ? 'star-on' : 'star-off', 40);
        m.text(x + 154, 64, best ? fill(w.best, best.score.toLocaleString('en-US')) : w.never, 18, { align: 'left', color: best ? PAL.gold : PAL.dim }, 104);
        w.levels.forEach((name, i) => m.button(x + (i - 1) * 172, -32, 162, 60, i === s.level ? 'main' : 'side', name, 20, change(() => { s.level = i; }), i === s.level ? '#ffffff' : PAL.dim));
        m.text(x, -84, w.levelHelp[s.level], 17, { color: PAL.paper }, 500);
        m.first = m.count;
        m.button(x, -144, 380, 72, 'main', w.start, 28, () => { ctx.audio.play('okay'); ctx.goto('play', { song: SONGS.indexOf(song), level: s.level, seed: deal() } satisfies Setup); });
        m.resume(kept);
        kept = -1;
      },
      update(_ctx: Ctx, dt: number) { breathe(dt, 1); },
    },

    play: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) {
        ctx.audio.music(null);
        const { song, level } = data as Setup;
        play = new Play(ctx, { song, level, seed: deal() }, load(ctx));
        plates().button({ x: 436, y: 232, width: 60, height: 52, label: 'II', layer: 45, onTap: () => void play?.pause() });
      },
      update(ctx: Ctx, dt: number) {
        play?.update(dt);
        if (play?.over) { const { setup, dance } = play; ctx.goto('result', { setup, dance }); }
      },
      leave() { play?.leave(); play = null; },
    },

    result: {
      controls: 'none',
      enter(ctx: Ctx, data?: unknown) {
        const { setup, dance: r } = data as { setup: Setup; dance: Dance }, lang = langOf(ctx), w = TEXT[lang], s = load(ctx), song = SONGS[setup.song], key = song.id + '/' + setup.level, old = s.best[key], fire = dress(ctx);
        const record = !!old && r.stars > 0 && r.score > old.score;
        s.played++;
        s.best = { ...s.best, [key]: { score: Math.max(r.score, old?.score ?? 0), stars: Math.max(r.stars, old?.stars ?? 0) } };
        store(ctx, s);
        ctx.platform.rank.submit(Object.values(s.best).reduce((sum, b) => sum + b.score, 0));
        ctx.platform.event('level_end', { song: song.id, level: setup.level, shine: r.shine, score: r.score });
        scenery(ctx, -1.65, 0, 6.0, 1.3);
        const m = (menu = new Panel(ctx)), x = 178;
        m.title(x, 226, w.ends[r.stars], 36, {}, 560);
        m.board(x, 26, 560, 330);
        for (let g = 0; g < 3; g++) {
          const gx = x + (g - 1) * 112, gy = 122;
          m.picture(gx, gy, 'star-off', 100);
          if (g < r.stars) ctx.time.after(0.6 + g * 0.55, () => {
            const a: Actor = m.picture(gx, gy, 'star-on', 100, 100, 5);
            a.scaleX = a.scaleY = 0.75;
            void a.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'back');
            ctx.audio.play('star', { rate: 1 + g * 0.12 });
            fire.burst('pickup', gx, gy, { layer: 58, color: ['#ffffff', '#ff4fae'] });
            if (g === 2) fire.burst(FEAST, x, -60, { layer: 57 });
          });
        }
        m.title(x, 42, r.score.toLocaleString('en-US'), 44, { font: 'number' });
        if (record) m.text(x + 206, 42, w.record, 22, { color: PAL.gold }, 110);
        m.text(x, 4, `${fill(w.shine, Math.floor(r.shine * 100))}　${w.levels[setup.level]}　${w.most} ${r.best}`, 18, { color: PAL.cyan }, 480);
        ([[w.perfect, r.count.perfect, PAL.gold], [w.good, r.count.good, PAL.good], [w.fair, r.count.fair, PAL.fair], [w.miss, r.count.miss, PAL.dim]] as const).forEach(([name, n, color], c) => { const cx = x + (c - 1.5) * 122; m.text(cx, -36, name, 17, { color: PAL.dim }, 116); m.text(cx, -66, String(n), 27, { font: 'number', color }); });
        const need = Math.max(1, Math.ceil(((STARS[r.stars] ?? 1) - r.shine) * 100));
        m.text(x, -108, r.stars === 3 ? (setup.level < 2 ? fill(w.harder, w.levels[setup.level + 1]) : w.top) : fill(r.stars ? w.further : w.short, need), 19, {}, 490);
        const on = (scene: string, to?: unknown) => () => { void ctx.platform.ads.break().then(() => ctx.goto(scene, to)); };
        m.button(x - 142, -190, 264, 68, 'side', w.change, 23, on('songs'));
        m.button(x + 142, -190, 264, 68, 'main', w.again, 25, on('play', setup));
        m.first = 1;
        ctx.audio.play('finish', { volume: 0.8 });
      },
      update(_ctx: Ctx, dt: number) { breathe(dt, 1); },
    },

    /** Ticks to tap along with: the middle of the differences is how late this device's sound arrives. */
    timing: {
      controls: 'none',
      enter(ctx: Ctx) {
        const w = TEXT[langOf(ctx)], s = load(ctx), show = (): string => fill(w.now, signed(Math.round(s.offset * 1000)));
        dress(ctx);
        scenery(ctx, 0, 0, 7, 1.3);
        const m = (menu = new Panel(ctx)), touch = ctx.input.device === 'touch';
        m.button(-420, 226, 84, 56, 'side', '←', 26, () => ctx.goto('title'));
        m.title(0, 222, w.timing, 40, {}, 560);
        m.board(0, 24, 680, 300);
        m.text(0, 126, touch ? w.timingHelp : w.timingKeys, 23, {}, 600); m.text(0, 88, w.timingWhy, 16, { color: PAL.dim }, 600);
        m.board(0, 2, 380, 110, 'plaque');
        const big = m.text(0, 16, show(), 36, { ...GILT, font: 'text' }), count = touch ? w.more : w.moreKeys, more = m.text(0, -28, fill(count, TAPS), 20, { color: PAL.gold });
        const put = (v: number): void => { s.offset = Math.max(-0.1, Math.min(0.5, v)); store(ctx, s); big.setText(show()); };
        m.button(-256, 2, 80, 68, 'side', '−', 30, () => put(s.offset - 0.01)); m.button(256, 2, 80, 68, 'side', '+', 30, () => put(s.offset + 0.01));
        m.button(-130, -192, 240, 68, 'side', w.reset, 22, () => put(0));
        m.button(130, -192, 240, 68, 'main', w.done, 24, () => ctx.goto('title'));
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
        } };
      },
      update(ctx: Ctx, dt: number) {
        // Space belongs to the ticks here as long as no button is marked.
        const { input } = ctx, marked = (menu?.spot ?? -1) >= 0, hit = input.pressed('hit') && !marked;
        star?.update((idle += dt * 1.6));
        roof?.update(dt, null, 0.2);
        if (!hit) menu?.update(dt);
        if (!test) return;
        if (test.clock.failed) { test.failed(); return; }
        if (test.clock.over) test.clock = new Clock(ctx, 'metronome');
        const t = test.clock.time;
        if (t === null) return;
        if (!hit && !input.pointers.some((f) => f.pressed && Math.abs(f.x) < 200 && Math.abs(f.y - 10) < 130)) return;
        const beat = Math.max(0, t - Math.min(input.age(hit ? 'hit' : undefined), 0.2)) % TICK;
        test.tap(beat > TICK * 0.8 ? beat - TICK : beat);
      },
      leave() { test?.clock.stop(0.1); test = null; },
    },
  },
});
