// Borrowed Holds: one wall, two climbers, one step each. A hold carries only one of them.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { PICTURES, pic, room } from './art';
import { Body, View } from './body';
import { INK, PAL } from './look';
import { Match, type Setup } from './match';
import { Duo, Hall, Own, Puzzles, after, face, settle, type DuoState } from './pages';
import { PUZZLES } from './puzzles';
import { POWER, RIVALS, better, build, climber, copy, game, ownWall, type Game } from './rules';
import { keep, open, type Save } from './save';
import { SOUNDS } from './sounds';
import { Page, dress, langOf, say, type Line } from './ui';
import { SEEDS } from './walls';
import { T, TALK } from './words';

interface Part { update(dt: number): void; kill(): void }
let part: Part | null = null, sheet: Page | null = null, wall: Match | null = null, k: Save, age = 0, duo: DuoState | null = null, cast: { b: Body; h: [number, number][]; next: number }[] = [], v = new View(), bell: Actor | null = null, wide: Actor[] = [];
const shut = (): void => { part?.kill(); part = null; sheet?.kill(); sheet = null; wall?.kill(); wall = null; cast = []; bell = null; wide = []; };
const base = (ctx: Ctx): void => { dress(ctx); room(ctx); age = 0; k = open(ctx); };

function how(ctx: Ctx, back: () => void): Page {
  const p = new Page(ctx, 220), lang = langOf(ctx), d = ctx.input.device; p.shade(0.6); p.panel(0, 10, 690, 1060); p.text(0, 482, say(T.how, lang), 44, INK, { font: 'title' }); let y = 430;
  ([[T.r1, 'ring', 0.8], [T.r2, 'fist.2', 1.4], [T.r3, 'steam', 1.4], [T.r4, 'icon.breath', 1], [T.r5, 'mat', 0.13]] as [Line, string, number][]).forEach(([l, im, s]) => { const a = p.text(56, 0, say(l, lang), 28, INK, { align: 'left', wrap: 500 }), h = Math.max(a.height, 96); a.y = y - h / 2; if (im === 'icon.breath' || im === 'steam') p.panel(-272, a.y, 92, 86, 'dark', 1); p.image(-272, a.y, pic(ctx, im), s); y -= h + 24; });
  const q = p.text(0, 0, say(d === 'touch' ? T.kT : d === 'pad' ? T.kP : T.kK, lang), 25, PAL.soft, { wrap: 620 }); q.y = y - q.height / 2 - 6; p.button(0, -454, 300, 82, say(T.back, lang), back, 'main', 32); p.back = back; if (d !== 'touch') p.point(); return p;
}
const close = (): void => { sheet?.kill(); sheet = null; };
function pause(ctx: Ctx, leave: () => void): void { const lang = langOf(ctx), p = new Page(ctx, 200), go = (): void => { close(); ctx.platform.mayLeave(false); }; sheet = p; ctx.platform.mayLeave(true); p.shade(0.5); p.panel(0, 0, 560, 480); p.text(0, 170, say(T.paused, lang), 44, INK, { font: 'title' }); p.button(0, 62, 420, 92, say(T.resume, lang), go, 'main', 36); p.button(0, -48, 420, 82, say(T.how, lang), () => { close(); sheet = how(ctx, () => { close(); pause(ctx, leave); }); }, 'side', 30); p.button(0, -150, 420, 82, say(T.quit, lang), leave, 'side', 30); p.back = go; p.point(); }

/** Puts a climb on the wall and says what follows. */
function climb(ctx: Ctx, s: Setup, over: (won: boolean, m: Match) => void, leave: () => void): Match { const m: Match = new Match(ctx, s, { pause: () => pause(ctx, leave), keep: (g, undo, back) => { if (s.rival && !s.practice && s.level !== undefined) { k.run = { n: s.level, k: k.played[s.level] % 3, g: copy(g), undo, back: back.map(copy) }; keep(ctx, k); } }, over: (won) => over(won, m) }); wall = m; return m; }
function rival(ctx: Ctx, n: number, from?: { g: Game; undo: number; back: Game[] }, practice = false, mark?: number): void {
  wall?.kill(); const lang = langOf(ctx), R = RIVALS[n], g = from?.g ?? game(build(n, SEEDS[n][k.played[n] % 3]), climber(0, POWER(k.lv), k.tricks), climber(1, R.power, R.tricks, R.way), n === 0 ? 0 : ((k.played[n] % 2) as 0 | 1), n === 0); if (n === 0 && !from && k.beaten === 0) { g.who[0].max = 20; g.who[0].power = 15; }
  const m = climb(ctx, { g, who: [0, n + 1], name: [say(T.me, lang), say(TALK[n].name, lang)], rival: R, talk: n, first: n === 0 && k.beaten === 0, practice, undo: from?.undo ?? 3, back: from?.back, seen: k.seen, mark, level: practice ? undefined : n }, (won, q) => {
    const go = (name: string, data?: object): void => { ctx.goto(name, data); }; if (practice) { sheet = after(ctx, { won, n, practice, gain: 0, learned: null, what: null, long: false, again: () => go('wall', { n }), hall: () => go('hall'), next: null }); return; } k.slips += q.g.who[0].slips; const first = won && k.beaten === n, { gain, learned } = settle(k, n, won); if (won && n === 11 && !k.ended) k.ended = true; keep(ctx, k); ctx.platform.event('level_end', { level: n, won: won ? 1 : 0 }); if (!won) ctx.audio.play('lost', { volume: 0.55 }); if (learned) ctx.time.after(0.5, () => ctx.audio.play('learn', { volume: 0.5 }));
    const b = won || n === 0 ? null : better(q.snaps), rest = (fn: () => void): void => { if (k.climbs % 4 === 0) void ctx.platform.ads.break().then(fn); else fn(); }; sheet = after(ctx, { won, n, practice, gain, learned, long: q.g.round >= 60, what: b ? () => go('wall', { n, what: { g: q.snaps[b.at].g, to: b.to } }) : null, again: () => rest(() => go('wall', { n })), hall: () => go('hall'), next: first && n === 11 ? () => go('end') : first ? () => rest(() => go('wall', { n: n + 1 })) : won ? () => go('hall') : null });
  }, () => ctx.goto('hall')); void m; if (!from) ctx.platform.event('level_start', { level: n }); if (n && !practice) m.say(1, say(TALK[n].hi, lang), 6); void INK;
}

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait', fill: true },
  assets: { images: PICTURES, sounds: SOUNDS, fonts: { title: { ja: 'fonts/title-ja.ttf', en: 'fonts/title.ttf', zh: 'fonts/title-zh.ttf' }, text: { ja: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text.ttf' } } },
  // In this order a gamepad has them on A, X, B, Y, RB, LB.
  actions: { move: { kind: 'stick', label: 'Choose', keys: 'both' }, ok: { kind: 'button', label: 'Grab', keys: ['Enter', 'NumpadEnter'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] }, rest: { kind: 'button', label: 'Breathe', keys: ['Space'] }, hand: { kind: 'button', label: 'Hand', keys: ['KeyQ', 'Tab'] }, whole: { kind: 'button', label: 'Wall', keys: ['KeyV', 'WheelUp', 'WheelDown'] }, undo: { kind: 'button', label: 'Undo', keys: ['KeyU'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, t1: { kind: 'button', label: '1', keys: ['Digit1'] }, t2: { kind: 'button', label: '2', keys: ['Digit2'] }, t3: { kind: 'button', label: '3', keys: ['Digit3'] }, t4: { kind: 'button', label: '4', keys: ['Digit4'] } },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx) {
        base(ctx); ctx.audio.loop('hall', { volume: 0.3 }); const lang = langOf(ctx), f = ctx.screen.full, H: [number, number, number][] = [[-1.5, 1.2, 0], [-0.55, 1.85, 1], [-1.3, 2.5, 2], [-0.35, 2.95, 3], [0.55, 1.35, 3], [1.5, 1.75, 0], [0.65, 2.5, 1], [1.45, 3.0, 2]]; v = new View(); v.cam = 2.2; v.mid = 40; for (let y = -3; y < 8; y += 2) wide.push(ctx.world.spawn({ x: 0, y: v.to(0, y)[1], image: pic(ctx, 'wall.0'), layer: -30 })); for (const [x, y, n] of H) { const a = ctx.world.spawn({ x: v.to(x, y)[0], y: v.to(x, y)[1], image: pic(ctx, `hold.${n}`), layer: 1 }); a.scaleX = a.scaleY = 0.88; }
        bell = ctx.world.spawn({ x: 0, y: f.height / 2 - 84, image: pic(ctx, 'bell'), layer: 4 }); cast = [{ b: new Body(ctx, 0, [[-1.3, 2.5], [-0.35, 2.95]], 10), h: [[-1.3, 2.5], [-0.35, 2.95], [-0.55, 1.85]], next: 2.4 }, { b: new Body(ctx, 2, [[0.65, 2.5], [1.5, 1.75]], 5, 2), h: [[0.65, 2.5], [1.5, 1.75], [1.45, 3]], next: 1.2 }]; for (const c of cast) c.b.update(0, v);
        const p = new Page(ctx, 60).awake(), top = Math.min(f.height / 2 - 190, 500); p.text(0, top, say(T.title, lang), lang === 0 ? 96 : lang === 1 ? 74 : 118, lang === 1 ? '#fff6e0' : '#fff6e0', { font: 'title', room: 680, outline: { color: '#4a2f22', width: 16 } }); p.panel(0, top - 112, 560, lang === 1 ? 84 : 56, 'note', 1); p.text(0, top - 112, say(T.under, lang), 27, INK, { room: 530 }); p.button(0, -372, 460, 116, say(T.start, lang), () => { const now = k.begun; k.begun = true; keep(ctx, k); ctx.goto(now && k.beaten ? 'hall' : 'wall', { n: 0 }); }, 'main', 46); p.button(-122, -496, 226, 88, say(T.how, lang), () => { sheet = how(ctx, close); }, 'side', 28); p.button(122, -496, 226, 88, say(T.face, lang), () => { duo = null; ctx.goto('duo'); }, 'side', 28); p.point(); part = p;
      },
      update(ctx, dt) { age += dt; for (const c of cast) { c.next -= dt; if (c.next <= 0) { c.next = 2.6; const i = ctx.random.int(0, 1) as 0 | 1, o = c.b.hand[i ? 0 : 1], l = c.h.filter((q) => Math.hypot(q[0] - o[0], q[1] - o[1]) > 0.2 && Math.hypot(q[0] - c.b.hand[i][0], q[1] - c.b.hand[i][1]) > 0.2); if (l.length) { const q = ctx.random.pick(l); c.b.grab(i, q[0], q[1], 0.6); } } c.b.look = c === cast[0] ? [0, 5] : c.next > 1.4 ? [-0.4, 2.9] : [0.3, 1]; c.b.update(dt, v); } if (bell) bell.angle = Math.sin(age * 1.4) * 4; if (sheet) sheet.update(dt); else part?.update(dt); }, leave: shut,
    },
    hall: { controls: 'none', enter(ctx) { base(ctx); ctx.audio.loop('hall', { volume: 0.25 }); part = new Hall(ctx, k, { climb: (n) => ctx.goto('wall', { n }), puzzles: () => ctx.goto('puzzles'), duo: () => { duo = null; ctx.goto('duo'); }, own: () => ctx.goto('own', { i: 0 }), title: () => ctx.goto('title') }); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    wall: {
      controls: 'none',
      enter(ctx, data) { base(ctx); const d = (data ?? { n: 0 }) as { n: number; what?: { g: Game; to: number } }, r = k.run; if (d.what) { rival(ctx, d.n, { g: copy(d.what.g), undo: 0, back: [] }, true, d.what.to); return; } if (r && r.n === d.n) { rival(ctx, r.n, { g: r.g, undo: r.undo, back: r.back }); return; } k.run = null; rival(ctx, d.n); }, update: tick, leave: shut,
    },
    puzzles: { controls: 'none', enter(ctx) { base(ctx); ctx.audio.loop('hall', { volume: 0.25 }); part = new Puzzles(ctx, k, (i) => ctx.goto('puzzle', { i }), () => ctx.goto('hall')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    puzzle: {
      controls: 'none',
      enter(ctx, data) { base(ctx); const i = (data as { i: number }).i, z = PUZZLES[i], lang = langOf(ctx); const set = (): void => { wall?.kill(); const g = game(build(z.n, z.seed), climber(0, 40), climber(1, 40), 0); g.still = true; g.who[0].at = [...z.me]; g.who[1].at = [...z.him]; g.who[0].power = z.power; g.warm = [z.warm, 1]; const m = climb(ctx, { g, who: [0, z.n + 1], name: [say(T.me, lang), say(TALK[z.n].name, lang)], rival: null, talk: 0, puzzle: i, undo: 0, seen: k.seen }, () => { const win = m.steps <= 3; if (win) { k.solved[i] = true; keep(ctx, k); } sheet = done(ctx, win, i); }, () => ctx.goto('puzzles')); m.restart = () => ctx.goto('puzzle', { i }); m.redraw(); }; set(); },
      update(ctx, dt) { tick(ctx, dt); const m = wall; if (m && !sheet && m.steps >= 3 && m.resting) { ctx.audio.play('nearly' in SOUNDS ? 'nearly' : 'lost', { volume: 0.4 }); sheet = done(ctx, false, -1); } }, leave: shut,
    },
    duo: { controls: 'none', enter(ctx) { base(ctx); ctx.audio.loop('hall', { volume: 0.25 }); duo ??= { tricks: [['match', 'leg'], ['match', 'leg']], score: [0, 0], picker: 0, walls: [] }; part = new Duo(ctx, k, duo, (n, seed) => ctx.goto('versus', { n, seed }), () => ctx.goto(k.beaten ? 'hall' : 'title')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    versus: {
      controls: 'none',
      enter(ctx, data) {
        base(ctx); const { n, seed } = data as { n: number; seed: number }, d = duo!, lang = langOf(ctx), first = ((d.score[0] + d.score[1]) % 2 ? (d.picker ? 0 : 1) : 0) as 0 | 1, g = game(build(n, seed), climber(0, 40, [...d.tricks[0]]), climber(1, 40, [...d.tricks[1]]), first);
        climb(ctx, { g, who: [0, 1], name: [say(T.orange, lang), say(T.teal, lang)], rival: null, talk: 0, duo: true, undo: 0, seen: [...k.seen], clock: k.clock ? 20 : undefined, score: say(T.score, lang, d.score[0], d.score[1]) }, (won) => {
          const w = won ? 0 : 1; d.score[w]++; d.picker = w ? 0 : 1; d.walls = []; const p = new Page(ctx, 200), end = d.score[w] > 1; sheet = p; p.shade(0.5); p.panel(0, 0, 640, 520); face(ctx, p, w, 0, 150, 1.5, 0, 2); p.text(0, 30, say(T.wins, lang, say(w ? T.teal : T.orange, lang)), 48, w ? PAL.teal : '#c25f14', { font: 'title', room: 580 }); p.text(0, -48, say(T.score, lang, d.score[0], d.score[1]), 54, INK, { font: 'title' }); p.button(0, -160, 400, 96, say(end ? T.again : T.next, lang), () => { if (end) { d.score = [0, 0]; d.picker = 0; } ctx.goto('duo'); }, 'main', 36); if (ctx.input.device !== 'touch') p.point();
        }, () => { duo = null; ctx.goto('duo'); });
      }, update: tick, leave: shut,
    },
    own: { controls: 'none', enter(ctx, data) { base(ctx); part = new Own(ctx, k, ((data ?? { i: 0 }) as { i: number }).i, (i, vs) => ctx.goto('ownwall', { i, vs }), () => ctx.goto('hall')); }, update(_ctx, dt) { part?.update(dt); }, leave: shut },
    ownwall: {
      controls: 'none',
      enter(ctx, data) { base(ctx); const { i, vs } = data as { i: number; vs: boolean }, lang = langOf(ctx), n = Math.max(1, Math.min(11, k.beaten - 1)), R = RIVALS[n], g = game(ownWall(k.own[i].holds), climber(0, Math.max(40, POWER(k.lv)), k.tricks), climber(1, R.power, R.tricks, R.way === 'mover' ? undefined : R.way), 0, !vs), m = climb(ctx, { g, who: [0, n + 1], name: [say(T.me, lang), vs ? say(TALK[n].name, lang) : say(T.slot, lang, i + 1)], rival: vs ? R : null, talk: vs ? n : 0, undo: vs ? 3 : 0, seen: k.seen }, (won) => { if (!vs && won) { k.own[i].ok = true; keep(ctx, k); } sheet = after(ctx, { won, n: vs ? n : -1, practice: true, gain: 0, learned: null, what: null, long: false, again: () => ctx.goto('ownwall', { i, vs }), hall: () => ctx.goto('own', { i }), next: null }); }, () => ctx.goto('own', { i })); m.restart = () => ctx.goto('ownwall', { i, vs }); m.redraw(); }, update: tick, leave: shut,
    },
    end: {
      controls: 'none',
      enter(ctx) {
        base(ctx); ctx.audio.loop('hall', { volume: 0.25 }); ctx.audio.play('bell', { volume: 0.8 }); ctx.platform.event('game_over', { ended: 1 }); const lang = langOf(ctx); for (let y = -1; y < 9; y += 2) ctx.world.spawn({ x: 0, y: (y - 3.6) * 170, image: pic(ctx, 'wall.0'), layer: -30 }); bell = ctx.world.spawn({ x: 0, y: 250, image: pic(ctx, 'bigbell'), layer: 4 }); bell.scaleX = bell.scaleY = 3.6; v = new View(); v.cam = 0; cast = [{ b: new Body(ctx, 0, [[-0.9, 0.1], [-0.3, 0.45]], 10), h: [], next: 9 }]; cast[0].b.glad = true; const p = new Page(ctx, 60); for (let i = 1; i < 12; i++) { const a = i - 1, x = ((a % 6) - 2.5 + (a > 5 ? 0.5 : 0)) * 112, y = -250 - Math.floor(a / 6) * 104; face(ctx, p, i + 1, x, y, 0.85, 0, 4); }
        p.panel(0, 560, 690, 78, 'card'); p.text(0, 561, say(T.end, lang), 29, INK, { room: 650 }); p.panel(190, -40, 320, 100, 'note', 1); p.text(190, -40, say(T.endSay, lang, k.climbs, k.slips), 26, INK, { wrap: 290 }); p.button(0, -500, 380, 92, say(T.hall, lang), () => ctx.goto('hall'), 'main', 34); if (ctx.input.device !== 'touch') p.point(); part = p;
      }, update(ctx, dt) { age += dt; if (bell) bell.angle = Math.sin(age * 3) * 9; for (const c of cast) { c.b.look = [0, 1.5]; c.b.update(dt, v); } if (Math.floor(age / 4) !== Math.floor((age - dt) / 4) && age < 14) ctx.audio.play('bell', { volume: 0.4 }); part?.update(dt); }, leave: shut,
    },
  },
});
function done(ctx: Ctx, win: boolean, i: number): Page { const lang = langOf(ctx), p = new Page(ctx, 200), at = (wall?.s.puzzle ?? 0); void i; p.shade(0.45); p.panel(0, 0, 620, 420); p.text(0, 116, say(win ? T.solved : T.tryAgain, lang), win ? 58 : 32, win ? PAL.good : INK, { font: win ? 'title' : 'text', room: 570 }); const nx = k.solved.findIndex((s, j) => !s && j > at && j < Math.ceil((40 / 11) * (k.beaten - 1))); p.button(0, 0, 420, 92, say(win ? (nx >= 0 ? T.next : T.back) : T.again, lang), () => { if (!win) ctx.goto('puzzle', { i: at }); else if (nx >= 0) ctx.goto('puzzle', { i: nx }); else ctx.goto('puzzles'); }, 'main', 34); p.button(0, -112, 420, 80, say(T.puzzles, lang), () => ctx.goto('puzzles'), 'side', 28); if (ctx.input.device !== 'touch') p.point(); return p; }
function tick(ctx: Ctx, dt: number): void { age += dt; if (sheet) { sheet.update(dt); return; } if (ctx.input.pressed('pause') && wall) { const m = wall; pause(ctx, () => { ctx.goto(m.s.duo ? 'duo' : m.s.puzzle !== undefined ? 'puzzles' : m.s.level !== undefined || m.s.practice ? 'hall' : 'own', m.s.duo ? undefined : { i: 0 }); }); return; } wall?.update(dt); }
