// The Raft Comes Apart: six rivers, one way down, a raft of at most nine logs. Scenes outside of a landing.
// Files: rules.ts (water, raft, guests, the pilot that finds the best way), levels.ts (six rivers, made and proved by check-rivers.mjs), play.ts (a landing),
// raft.ts (the raft and the ride), map.ts (the river as a drawing), art.ts and wash.ts (watercolour), kit.ts, words.ts, sounds.ts.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { clear, FILES, FRUIT, H, INK, W as WIDE } from './art';
import { Sheet, Stage } from './kit';
import { RIVERS } from './levels';
import { isFree, marks, nextRiver, playScene, type Run } from './play';
import { Raft } from './raft';
import { begin } from './rules';
import { note, SOUNDS } from './sounds';
import { FOLK, RIVERNAMES, RIVERTEXT, say, W } from './words';

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), run = ctx.save.get<Run | null>('run', null), going = !!run && (run.trail.length > 0 || run.now.day > 0), any = going || Object.keys(marks(ctx)).length > 0;
  clear(ctx, 'title'); ctx.audio.music(null, { fade: 1 }); ctx.audio.loop('brook', { volume: 0.3 });
  s.pic('title', 0, 0, 0);
  const lines = t('title').split('\n'), size = [104, 150, 170][s.lang];
  lines.forEach((x, i) => { const y = 500 - i * size * 1.12, a = s.print(s.lang ? -70 + i * 120 : 0, y, x, size, INK, 5, 680, '#fbf6ea'); a.alpha = 0; void s.run(1, (k) => { a.alpha = k; a.x += (1 - k) * 0.4; }, i * 0.25); });
  s.plate('say', 0, 176, 600, 104, 4); s.text(0, 176, t('intro'), 27, INK, 5, { width: 570, max: 3 });
  const next = nextRiver(ctx);
  s.button(0, -462, 420, 124, t(going ? 'goOn' : 'start'), 6, 'start', () => { if (going) ctx.goto('play', { river: run!.river }); else if (!any) ctx.goto('play', { river: 0 }); else if (next >= 0) ctx.goto('play', { river: next }); else ctx.goto('rivers'); }, { look: 'primary', size: 54, first: true });
  if (any) { s.button(-160, -582, 300, 84, t('rivers'), 6, 'rivers', () => ctx.goto('rivers'), { size: 29 }); s.button(160, -582, 300, 84, t('rack'), 6, 'rack', () => ctx.goto('rack'), { size: 29 }); }
}

function riversScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), m = marks(ctx), next = nextRiver(ctx), run = ctx.save.get<Run | null>('run', null);
  clear(ctx, 'page'); ctx.audio.loop('brook', { volume: 0.22 });
  s.pic('page', 0, 0, 0); s.button(-300, 576, 92, 84, '', 5, 'back', () => ctx.goto('title'), { icon: 'back', back: true });
  s.print(20, 576, t('rivers'), 62, INK, 5, 440); s.button(300, 576, 92, 84, '', 5, 'rack', () => ctx.goto('rack'), { icon: 'bell' });
  RIVERS.forEach((r, k) => {
    const y = 424 - k * 176, free = isFree(ctx, k), a = s.pic('strip' + k, 0, y, 1), got = m[k]?.bells ?? 0; if (!free) a.alpha = 0.35;
    s.plate('say', -86, y, 420, 104, 2).alpha = free ? 1 : 0.7;
    s.print(-86, y + 24, say(RIVERNAMES[k], s.lang), 42, INK, 3, 390); s.text(-86, y - 24, free ? say(RIVERTEXT[k], s.lang) : t('locked', say(RIVERNAMES[k - 1], s.lang)), 24, '#6a6270', 3, { width: 404, max: 1 });
    if (free) { s.plate('say', 232, y, 158, 104, 2); s.pic(got >= r.goal ? 'flag' : 'noFlag', 186, y, 3, 0.86); s.text(262, y + 18, String(got), 40, got === r.best ? FRUIT : INK, 3, { width: 90, max: 1 }); s.text(262, y - 26, '/ ' + r.best, 25, '#6a6270', 3, { width: 90, max: 1 }); s.press([a], 660, 156, 'river-' + (k + 1), () => ctx.goto('play', { river: k, fresh: run?.river !== k }), { first: k === next || (next < 0 && k === 0) }); }
  });
}

/** The sea: every bell of this ride is rung, one after the other; what was not collected stays silent. */
function seaScene(ctx: Ctx, data: unknown): void {
  const s = new Stage(ctx), t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v), run = ctx.save.get<Run | null>('run', null), k = (data as { river?: number } | undefined)?.river ?? run?.river ?? 0, r = RIVERS[k], st = run && run.river === k && run.now.at === r.ways.length - 1 ? run.now : begin(), all = marks(ctx), before = nextRiver(ctx);
  if (run && st.at) { const old = all[k]; if (!old || st.bells > old.bells) all[k] = { bells: st.bells, rung: st.rung.slice() }; ctx.save.set('marks', all); ctx.save.set('run', null); ctx.save.set('restarts' + k, 0); ctx.platform.event('level_end', { level: k + 1, clear: true, bells: st.bells }); }
  clear(ctx, 'sea'); ctx.audio.loop('river', { volume: 0.12 }); ctx.platform.mayLeave(true);
  s.pic('sea', 0, 0, 0); s.print(0, 564, t('seaTitle'), 58, INK, 3, 660);
  const n = r.guests.length, per = n > 8 ? Math.ceil(n / 2) : n, bells = r.guests.map((_g, i) => {
    const row = Math.floor(i / per), cols = row ? n - per : per, x = (i % per - (cols - 1) / 2) * Math.min(88, 640 / per), y = 420 - row * 128, on = st.rung.includes(i), a = s.pic(on ? 'bell' : 'noBell', x, y, 3, on ? 1.2 : 0.9); a.alpha = on ? 1 : 0.55;
    if (on) s.press([a], 80, 90, 'bell-' + i, () => ring(i), { quiet: true }); return a;
  });
  for (let q = 0; q < Math.ceil(n / per); q++) s.box(0, 464 - q * 128, 680, 5, '#7a5a44', 2.8);
  const raft = new Raft(s, r, st, 0, -120, 4, 0.95); let c = 0; s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { const w = Math.sin(c) * 7; c += dt; const d = Math.sin(c) * 7 - w; for (const l of raft.logs) l.a.y += d; for (const f of raft.folk) f.a.y += d; } }));
  let owner = new Sheet();
  const ring = (i: number): void => { note(ctx, k, i); const a = bells[i]; void s.run(0.7, (e) => { a.angle = Math.sin(e * 9) * 17 * (1 - e); }); owner.kill(); const below = s.sheet; s.sheet = owner = new Sheet(); const q = FOLK[r.guests[i].who]; s.plate('say', 0, 168, 640, 96, 5); s.pic('guest' + r.guests[i].who, -266, 184, 6, 0.95); s.text(44, 168, say(q.name, s.lang) + (s.lang ? '：' : ': ') + say(q.thanks, s.lang), 26, INK, 6, { width: 520, max: 2 }); s.sheet = below; };
  const play = async (): Promise<void> => { for (let i = 0; i < n; i++) { if (st.rung.includes(i)) ring(i); await s.run(0.42, () => undefined); } };
  void s.run(0.8, () => undefined).then(play);
  const flag = st.bells >= r.goal, whole = st.bells === r.best, y = -372;
  s.plate(flag ? 'yes' : 'say', 0, y, 640, 130, 5); s.pic(flag ? 'flag' : 'noFlag', -262, y, 6, 1.2); s.text(40, y + 26, t('result', st.bells, r.best), 38, INK, 6, { width: 500, max: 1 }); s.text(40, y - 28, whole ? t('whole') : flag ? t('flag') : t('noFlag', r.goal), 26, INK, 6, { width: 510, max: 2 });
  const next = k + 1 < RIVERS.length ? k + 1 : -1, first = before === k && nextRiver(ctx) < 0;
  s.button(-226, -536, 206, 104, t('tryAgain'), 6, 'again', () => ctx.goto('play', { river: k, fresh: true }), { size: 28 });
  s.button(-6, -536, 206, 104, t('ringAgain'), 6, 'ring', () => { void play(); }, { size: 28 });
  s.button(226, -536, 230, 116, first || next < 0 ? t('rack') : t('nextRiver'), 6, 'next', () => { if (first || next < 0) ctx.goto('rack'); else ctx.goto('play', { river: next, fresh: true }); }, { look: 'primary', size: 36, first: true });
}

/** All bells ever collected, on one rack by the sea. */
function rackScene(ctx: Ctx): void {
  const s = new Stage(ctx), t = (key: string): string => say(W[key], s.lang), m = marks(ctx), sum = Object.values(m).reduce((n, q) => n + q.bells, 0), most = RIVERS.reduce((n, r) => n + r.best, 0);
  clear(ctx, 'sea'); ctx.audio.loop('river', { volume: 0.1 }); s.pic('sea', 0, 0, 0);
  s.button(-300, 576, 92, 84, '', 5, 'back', () => ctx.goto('title'), { icon: 'back', back: true });
  s.print(-20, 576, t('rack'), 54, INK, 5, 430); s.plate('say', 276, 576, 150, 70, 4); s.text(276, 576, sum + ' / ' + most, 27, INK, 5, { width: 140, max: 1 });
  let row = 0, owner = new Sheet(); const list: { k: number; g: number; a: Actor }[] = [];
  const speak = (text: string, who = -1): void => { owner.kill(); const below = s.sheet; s.sheet = owner = new Sheet(); s.plate('say', 0, -472, 690, 112, 8); if (who >= 0) s.pic('guest' + who, -288, -456, 9, 1); s.text(who >= 0 ? 50 : 0, -472, text, 27, INK, 9, { width: who >= 0 ? 560 : 640, max: 3 }); s.sheet = below; };
  const ring = (q: { k: number; g: number; a: Actor }, talk = true): void => { note(ctx, q.k, q.g); void s.run(0.7, (e) => { q.a.angle = Math.sin(e * 9) * 17 * (1 - e); }); const f = RIVERS[q.k].guests[q.g].who; if (talk) speak(say(FOLK[f].name, s.lang) + (s.lang ? '：' : ': ') + say(FOLK[f].thanks, s.lang), f); };
  s.box(-346, 72, 14, 890, '#7a5a44', 1, 6); s.box(346, 72, 14, 890, '#7a5a44', 1, 6);
  RIVERS.forEach((r, k) => {
    const n = r.guests.length, rows = Math.ceil(n / 8), per = Math.ceil(n / rows);
    for (let q = 0; q < rows; q++) { s.box(0, 488 - (row + q) * 88, 700, 6, '#8a6a4c', 1.5); }
    r.guests.forEach((_g, i) => { const q = Math.floor(i / per), cols = q === rows - 1 ? n - per * (rows - 1) : per, on = !!m[k]?.rung.includes(i), a = s.pic(on ? 'bell' : 'noBell', (i % per - (cols - 1) / 2) * 82, 454 - (row + q) * 88, 2, on ? 1 : 0.7); if (on) { const e = { k: k, g: i, a: a }; list.push(e); s.press([a], 78, 84, 'bell-' + k + '-' + i, () => ring(e), { quiet: true }); } else a.alpha = 0.45; });
    row += rows;
  });
  speak(t(sum === most ? 'rackDone' : 'rackText'));
  let playing = false;
  s.button(0, -584, 420, 92, t('rackAll'), 5, 'all', () => { if (playing) return; playing = true; void (async () => { for (const q of list) { ring(q, false); await s.run(0.3, () => undefined); } playing = false; })(); }, { look: 'primary', size: 34, first: true });
}

const key = (label: string, ...keys: string[]): { kind: 'button'; label: string; keys: string[] } => ({ kind: 'button', label: label, keys: keys });

export default defineGame({
  screen: { width: WIDE, height: H, orientation: 'portrait' },
  assets: {
    images: FILES, sounds: SOUNDS, music: {},
    fonts: { sign: { ja: 'sign-ja.ttf', en: 'sign-en.ttf', zh: 'sign-zh.ttf' }, body: { ja: 'body-ja.ttf', en: 'body-ja.ttf', zh: 'body-zh.ttf' } },
  },
  actions: {
    // The first four are A, X, B and Y of a gamepad.
    walk: { kind: 'stick', label: 'Choose', keys: 'both' },
    use: key('Press', 'Space'), undo: key('Take one back', 'Backspace', 'KeyZ'), back: key('Menu', 'Escape'), map: key('The whole river', 'KeyM'),
    try: key('Press', 'Enter'), cut: key('Cut the tree here', 'KeyC'), left: key('Look at the left way', 'KeyQ'), right: key('Look at the right way', 'KeyE'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
    rivers: { enter: riversScene, controls: 'none' },
    sea: { enter: seaScene, controls: 'none' },
    rack: { enter: rackScene, controls: 'none' },
  },
});
