// Market Under the Wood: a net of threads sells phosphorus to trees for sugar and spends the sugar on saplings that cannot pay.
// Files: rules.ts (the market, hour by hour; proved by check-wood.mjs), play.ts (the one screen: net, trees, places, time passing while one is away), words.ts,
// art.ts and scratch.ts (everything scratched out of dark ground), kit.ts, sounds.ts.
import { defineGame, type Ctx } from '../../../engine/api/core';
import { clear, CREAM, FILES, GOLD, H, treeX, W as WIDE } from './art';
import { easeBoth, easeOut, Sheet, Stage } from './kit';
import { fresh, keep, kept, woodScene } from './play';
import { hear, SOUNDS } from './sounds';
import { NEWS, say, W } from './words';

const maker = (ctx: Ctx): { s: Stage; L: number; t: (line: string, ...v: (string | number)[]) => string } => { const s = new Stage(ctx), L = s.lang; return { s: s, L: L, t: (line, ...v) => say(line, L, ...v) }; };

function titleScene(ctx: Ctx): void {
  const { s, L, t } = maker(ctx), k = kept(ctx);
  clear(ctx, 'title'); ctx.audio.music(null, { fade: 1 }); s.pic('title', 0, 0, 0);
  const lines = t(W.title).split('\n'), size = [88, 118, 128][L];
  // The name lies in the earth between grass and net, and is there at once, and only brightens.
  lines.forEach((x, i) => { const a = s.print(0, 216 - i * size * 1.12, x, size, i ? GOLD : CREAM, 5, 680, '#1c110e'); a.alpha = 0.6; void s.run(0.4, (q) => { a.alpha = 0.6 + 0.4 * easeOut(q); }, i * 0.12); });
  s.plate('name', 0, -458, 640, 108, 5); s.text(0, -458, t(W.intro), 28, CREAM, 6, { width: 600, max: 3 });
  s.button(0, -572, 440, 104, t(k?.ended ? W.listen : k ? W.goOn : W.start), 6, 'start', () => { if (!kept(ctx)) keep(ctx, fresh(1 + Math.floor(ctx.random.next() * 1e6))); ctx.goto('wood'); }, { look: 'primary', size: 46, first: true });
  if (k && k.letters > 0) s.button(288, -572, 96, 104, '', 6, 'letters', () => ctx.goto('letters'), { icon: 'letter' });
}

/** The news that came so far, newest first, on paper. */
function lettersScene(ctx: Ctx, data: unknown): void {
  const { s, t } = maker(ctx), n = kept(ctx)?.letters ?? 0, at = (data as { page?: number } | undefined)?.page ?? 0, from = (data as { from?: string } | undefined)?.from, each = 5, pages = Math.max(1, Math.ceil(n / each));
  clear(ctx, 'soil'); s.pic('soil', 0, 0, 0);
  s.button(-300, 590, 92, 80, '', 5, 'back', () => ctx.goto(from === 'wood' ? 'wood' : 'title'), { icon: 'back', back: true }); s.plate('name', 40, 590, 500, 84, 5); s.print(40, 592, t(W.letters), 46, CREAM, 6, 470);
  if (!n) { s.plate('letter', 0, 100, 620, 160, 5); s.text(0, 100, t(W.none), 32, '#2a1810', 6, { width: 560 }); }
  for (let i = 0; i < each; i++) { const k = n - 1 - at * each - i; if (k < 0) break; const y = 430 - i * 186, x = i % 2 ? 14 : -14; s.plate('letter', x, y, 660, 170, 5); s.print(x - 282, y + 48, String(k + 1), 34, '#a8713f', 6, 70); s.text(x + 24, y, t(NEWS[k]), 29, '#2a1810', 6, { width: 540, max: 4 }); }
  const turn = (d: number): void => { hear(ctx, 'page', { volume: 0.3 }); ctx.goto('letters', { page: (at + d + pages) % pages, from: from }); };
  if (pages > 1) { s.button(-170, -580, 120, 96, '', 6, 'newer', () => turn(-1), { icon: 'back' }); s.plate('name', 0, -580, 170, 70, 5); s.text(0, -580, (at + 1) + ' / ' + pages, 34, CREAM, 6); const b = s.button(170, -580, 120, 96, '', 6, 'older', () => turn(1), { icon: 'back', first: true }); b[1].scaleX *= -1; }
}

/** The smallest one pays. Seen from very near: one thread, one drop. */
function endScene(ctx: Ctx): void {
  const { s, t } = maker(ctx), k = kept(ctx) ?? fresh(1), w = k.w; let page = 0;
  clear(ctx, 'soil'); ctx.audio.music(null, { fade: 1 }); ctx.audio.loop('earth', { volume: 0.18, rate: 0.7 }); s.pic('soil', 0, -400, 0, 1.7);
  const veil = s.box(0, 0, 724, 1284, '#0a0605', 1); veil.alpha = 0.55;
  const ray = s.pic('ray', 0, 450, 2, 3.4), one = s.pic('sapling', 0, 330, 4, 4.2); ray.alpha = 0; one.alpha = 0.35;
  const path = Array.from({ length: 22 }, (_v, i) => [Math.sin(i * 0.42) * 26, 176 - i * 17] as [number, number]); path.slice(0, -1).forEach((p, i) => { const q = path[i + 1], a = s.pic('thread', (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 3, 0.85); a.angle = (Math.atan2(q[1] - p[1], q[0] - p[0]) * 180) / Math.PI; });
  const heart = s.pic('heart', 0, -200, 5, 1.7), drop = s.pic('drop', path[0][0], path[0][1], 6, 2.4); drop.alpha = 0;
  let line = s.text(0, -400, '', 34, CREAM, 8);
  const write = (text: string): void => { line.actor.kill(); line = s.text(0, -400, text, 34, CREAM, 8, { width: 620 }); void s.fade([line.actor], 0.7); };
  const steps = [
    async () => { write(t(W.end1)); hear(ctx, 'rise', { volume: 0.4 }); await s.run(2.2, (q) => { ray.alpha = q; veil.alpha = 0.55 - 0.4 * q; one.alpha = 0.35 + 0.65 * q; }); },
    async () => { drop.alpha = 1; await s.run(3, (q) => { const e = easeBoth(q) * (path.length - 1), i = Math.min(path.length - 2, Math.floor(e)), f = e - i; drop.x = path[i][0] + (path[i + 1][0] - path[i][0]) * f; drop.y = path[i][1] + (path[i + 1][1] - path[i][1]) * f; }); drop.alpha = 0; hear(ctx, 'drop', { volume: 0.7, rate: 1.5 }); write(t(W.end2)); await s.run(1, (q) => { heart.scaleX = heart.scaleY = 1.7 * (1 + 0.16 * Math.sin(q * Math.PI)); }); },
    async () => { write(t(W.end3, Math.round(w.earned), w.saved, Math.max(1, Math.ceil(w.hour / 24)))); await s.run(0.5, () => undefined); },
    async () => { write(t(W.end4)); for (let i = 0; i < 8; i++) { const a = s.pic('sapling', treeX(i), -318, 7, 0.95); a.alpha = 0; void s.run(0.5, (q) => { a.alpha = q; }, i * 0.15); } await s.run(1.2, () => undefined); },
  ];
  const go = async (): Promise<void> => {
    await steps[page](); const last = page === steps.length - 1;
    const below = s.sheet, mine = new Sheet(); s.sheet = mine; s.button(0, -560, 440, 104, t(last ? W.stay : W.nextLine), 9, last ? 'stay' : 'next', () => { mine.kill(); if (last) ctx.goto('wood'); else { page++; void go(); } }, { look: 'primary', size: 42, first: true }); s.sheet = below;
  };
  ctx.platform.event('level_end', { level: 1, clear: true, days: Math.ceil(w.hour / 24), earned: Math.round(w.earned) }); void go();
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
    use: key('Connect or let go', 'Enter'), push: key('Push the bright tip', 'Space'), back: key('Menu', 'Escape'), look: key('Six hours ahead', 'Tab'),
    try: key('Press', 'KeyF'),
  },
  start: 'title',
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    wood: { enter: woodScene, controls: 'none' },
    letters: { enter: lettersScene, controls: 'none' },
    end: { enter: endScene, controls: 'none' },
  },
});
