// Front page, the mountain with its six roads, packing, tea house, the gates, falling down, album, shelf, help, the top.
import type { Actor } from '../../../engine/api/core';
import { back, fold, inOut, look, out, wide, type Btn, type Stage } from './kit';
import { BEAST_IDS, CHARM_PRICE, CHARMS, has, owed, priceNow, RICE_FROM, RICES, ROADS, shelf, take, type CharmId, type Walk } from './rules';
import { hear, music } from './sounds';
import { CUP_PRICE, CUPS, load, store, type Saved } from './state';
import { BEASTNAMES, CHARMNAMES, FATNAMES, HELP, HELPKEYS, MONK, RICENAMES, ROADNAMES } from './words';

const CREAM = '#fdf3dc', RED = '#b2402f', SOFT = '#5d6785', GOLD = '#ffd772';
type Made = (Actor | Btn)[];
const wipe = (l: Made): void => { for (const a of l) if ('remove' in a) a.remove(); else a.kill(); l.length = 0; };
/** Paints pictures ahead of time, one now and then, so that the first clearing is there at once. */
function ahead(s: Stage, names: string[]): void { let t = 0.8; const l = [...names]; s.each((dt) => { t -= dt; if (t > 0 || !l.length) return; t = 0.12; look(s.ctx, l.shift()!); }); }
const SOON = ['field-0', 'child-a', 'child-b', 'lump-0-a', 'lump-0-o', 'lump-0-go', 'lump-0-sit', 'mallet', 'spot', 'shade', 'child-up', 'bang', 'puff', 'i-heart', 'i-heart-off', 'i-horn'];

export function title(s: Stage): void {
  const { ctx } = s, saved = load(ctx); music(ctx, 'walk', 0.32); s.pic('hill', 0, 0, -30); ahead(s, SOON);
  const rows = s.say('title').split('\n'), size = rows.length > 1 ? (s.lang === 1 ? 128 : 150) : 142; rows.forEach((r, i) => s.sign(r, 0, (rows.length > 1 ? 520 : 470) - i * 140, size, { color: CREAM, outline: { color: '#b2402f', width: 15 }, layer: 40, fit: 680 }));
  s.face('tag', 0, rows.length > 1 ? 286 : 350, 660, 66, 38); s.text(s.say('sub'), 0, rows.length > 1 ? 286 : 350, 31, { color: GOLD, layer: 40, fit: 620 });
  // It eats, it grows, it is hit, it laughs: again and again
  const g = -218, b = s.pic('bear-0-a', 70, g + 118, 6), sh = s.pic('shade', 70, g, 5), c = s.pic('child-a', -200, g + 46, 8, { scale: 1.35 }), m = s.pic('mallet', -236, g + 70, 7.5, { scale: 1.3 }), r = s.pic('rice-plum', 0, 0, 9, { w: 80 }), horns: Actor[] = [...Array(9).keys()].map(() => s.pic('i-horn', 0, 900, 10, { w: 56 })); let t = 0, was = -1;
  s.each((dt) => {
    t = (t + dt) % 8.4; const fed = [0.7, 1.7, 2.7], n = fed.filter((q) => t > q + 0.35).length, fat = t > 7.7 ? 0 : n, hit = t > 4, down = t > 5.7, k = fed.findIndex((q) => t > q && t < q + 0.35); if (fat !== was) { was = fat; }
    r.visible = k >= 0; if (k >= 0) { const q = (t - fed[k]) / 0.35; r.x = -170 + 240 * q; r.y = g + 90 + Math.sin(q * Math.PI) * 130 + 70 * q; r.angle = q * -260; c.setImage(look(ctx, 'child-up')); }
    const blows = [4.1, 4.75, 5.4], blow = blows.findIndex((q) => t > q && t < q + 0.55), pose = down ? 'sit' : n < 3 && t > fed[Math.min(2, n)] - 0.5 ? 'o' : 'a'; b.setImage(look(ctx, `bear-${fat}-${pose}`)); const since = Math.min(...fed.map((q) => (t > q + 0.35 ? t - q - 0.35 : 9)), ...blows.map((q) => (t > q + 0.27 ? t - q - 0.27 : 9))), sq = since < 0.5 ? Math.sin(since * 22) * (0.5 - since) * 0.22 : down ? Math.sin(t * 13) * 0.02 : Math.sin(t * 2.4) * 0.015; b.scaleX = 1.15 + sq; b.scaleY = 1.15 - sq; b.y = g + 118 * b.scaleY; sh.scaleX = 1.3 + fat * 0.35; sh.scaleY = 1.2;
    const near = Math.min(1, Math.max(0, (t - 3.3) / 0.6)) * (t > 6.9 ? Math.max(0, 1 - (t - 6.9) / 0.6) : 1); c.x = -232 + 76 * near; c.scaleX = 1.35; c.scaleY = 1.35; c.y = g + 62 + (near > 0 && near < 1 ? Math.abs(Math.sin(t * 18)) * 6 : down && t < 6.9 ? Math.abs(Math.sin(t * 7)) * 12 : 0); if (k < 0) c.setImage(look(ctx, blow >= 0 && t - blows[blow] < 0.27 ? 'child-up' : down && t < 6.9 ? 'child-glad' : near > 0 && near < 1 && Math.floor(t * 8) % 2 ? 'child-b' : 'child-a'));
    if (blow >= 0) { const q = Math.min(1, (t - blows[blow]) / 0.27), a = -88 + 128 * (1 - q ** 3), rad = ((a + 90) * Math.PI) / 180; m.angle = a; m.x = c.x + Math.cos(rad) * 66; m.y = c.y + 12 + Math.sin(rad) * 66; m.layer = 9; } else { m.angle = 48; m.x = c.x - 42; m.y = c.y + 20; m.layer = 7.5; }
    horns.forEach((a, i) => { const q = Math.min(1, Math.max(0, (t - 5.7) / 0.7)), away = t > 7.1 + i * 0.05; a.visible = q > 0 && !away; const e = out(q), x1 = 70 + Math.cos(i * 0.7 + 0.4) * (150 + (i % 3) * 34) * (i % 2 ? 1 : 0.92), y1 = g - 44 + Math.sin(i * 1.7) * 34; a.x = 70 + (x1 - 70) * e; a.y = g + 120 + (y1 - g - 120) * e + Math.sin(q * Math.PI) * 130; a.angle = i * 70 * e; }); void hit;
  });
  const fresh = !saved.done && !saved.met.length; s.button({ x: 0, y: -420, w: 440, h: 132, label: s.say(saved.run ? 'on' : fresh ? 'go' : 'map'), id: 'go', size: 54, go: () => (saved.run ? ctx.goto('walk', { resume: true }) : fresh ? ctx.goto('walk', { road: 0 }) : ctx.goto('map')) });
  if (saved.run) { s.button({ x: -134, y: -556, w: 256, h: 92, label: s.say('map'), kind: 'quiet', id: 'map', size: 32, go: () => ctx.goto('map') }); s.button({ x: 134, y: -556, w: 256, h: 92, label: s.say('help'), kind: 'quiet', id: 'help', size: 32, go: () => helpSheet(s) }); } else s.button({ x: 0, y: -556, w: 320, h: 92, label: s.say('help'), kind: 'quiet', id: 'help', size: 34, go: () => helpSheet(s) }); s.focus('go');
}

// ───────── The mountain ─────────
const SPOTS: [number, number][] = [[-150, -424], [150, -250], [-140, -80], [160, 98], [-140, 280], [40, 452]];
export function map(s: Stage, data: unknown): void {
  const { ctx } = s, saved = load(ctx), d = (data ?? {}) as { at?: number }; music(ctx, 'walk', 0.32); s.pic('path', 0, 0, -30); ahead(s, SOON);
  s.button({ x: -308, y: 590, w: 84, h: 84, icon: 'i-back', kind: 'round', id: 'back', go: () => ctx.goto('title') }); s.face('tag', 254, 590, 196, 72, 40); s.pic('i-horns', 194, 590, 41, { w: 60 }); s.text(String(saved.bank), 272, 590, 38, { font: 'sign', color: GOLD, layer: 41 }); s.scope.back = () => ctx.goto('title');
  SPOTS.forEach(([x, y], i) => {
    const open = i <= saved.done, won = i < saved.done, t = s.pic('torii', x, y + 20, 5, { w: 172 }); if (!open) t.alpha = 0.45; s.face(open ? (won ? 'on' : 'main') : 'tag', x, y - 62, 236, 62, 6); s.text(ROADNAMES[i][s.lang], x, y - 60, 28, { font: 'sign', color: open ? (won ? '#22304f' : CREAM) : '#8fa3cc', layer: 7, fit: 216 });
    if (won) s.pic('monk-1', x, y - 2, 4, { w: 62 }); else if (open) { const h = s.pic('shine', x, y + 12, 3, { w: 250 }); s.each(() => { h.alpha = 0.65 + 0.25 * Math.sin(s.now * 3); }); } if (!open) s.pic('i-lock', x, y + 2, 7, { w: 56 }); if (saved.hungry[i]) s.pic('i-hungry', x + 92, y + 66, 8, { w: 62 });
    s.hot({ x, y: y - 6, w: 240, h: 176, id: 'r' + i, go: () => { if (!open) { hear(ctx, 'nope'); note(s, s.say('locked')); return; } hear(ctx, 'tap'); packSheet(s, i, saved); } });
  });
  if (saved.dex.length) s.button({ x: saved.done > 0 ? -174 : 0, y: -574, w: 320, h: 98, label: s.say('album'), icon: 'i-book', kind: 'quiet', id: 'album', size: 36, go: () => albumSheet(s, saved) }); if (saved.done > 0) s.button({ x: 174, y: -574, w: 320, h: 98, label: s.say('cups'), icon: 'i-cup', kind: 'quiet', id: 'cups', size: 36, go: () => cupSheet(s, saved) });
  s.focus('r' + Math.min(5, d.at ?? saved.done));
}
let noted: Actor[] = [];
export function note(s: Stage, t: string, y = 420): void { for (const a of noted) if (a.alive) a.kill(); const q = fold(t, 31, 580), rows = q.split('\n').length, all = (noted = [s.face('tag', 0, y, Math.min(690, Math.ceil((wide(q) * 31 + 70) / 20) * 20), 32 + rows * 40, 56), s.text(q, 0, y + 1, 31, { layer: 57, color: GOLD })]); void s.wait(2.6).then(() => all.forEach((a) => a.alive && a.kill())); }

/** Before setting out: which rice ball, and from the fifth walk on one charm. */
function packSheet(s: Stage, i: number, saved: Saved): void {
  const { ctx } = s, kinds = RICES.filter((k) => saved.done >= RICE_FROM[k]), charms = saved.done >= 4 && i < 5, r = ROADS[i], extra = saved.fails[i] ?? 0, H = charms ? 1080 : kinds.length > 1 ? 820 : 560, top = H / 2, o = s.open({ w: 690, h: H, back: () => o.close() }); let kind = kinds.includes(saved.kind) ? saved.kind : 'plum', charm: CharmId | null = charms ? saved.take : null; if (charm && saved.bank < CHARM_PRICE) charm = null;
  s.sign(ROADNAMES[i][s.lang], 0, top - 74, 54, { fit: 520 }); s.button({ x: 290, y: top - 62, w: 76, h: 76, icon: 'i-back', kind: 'round', id: 'x', go: () => o.close() }); s.text(s.say('roadNo', r.n, r.gate), 0, top - 134, 30, { color: SOFT, fit: 600 });
  r.beasts.forEach((b, q) => s.pic(b + '-1-a', (q - r.beasts.length / 2) * 112, top - 206, 43, { w: 152 })); s.pic('king-1-a', (r.beasts.length / 2) * 112, top - 210, 42, { w: 146 });
  let y = top - 318; const made: Made = []; const y0 = y;
  const draw = (at?: string): void => {
    wipe(made); y = y0; if (kinds.length > 1) { made.push(s.text(s.say('whichRice'), 0, y, 30, { font: 'sign', color: RED })); y -= 84; kinds.forEach((k, q) => { const x = (q - (kinds.length - 1) / 2) * 156; made.push(s.button({ x, y, w: 146, h: 116, icon: 'rice-' + k, kind: k === kind ? 'on' : 'card', id: 'k' + k, size: 92, go: () => { kind = k; draw('k' + k); } })); }); y -= 90; made.push(s.text(`${RICENAMES[kind][0][s.lang]}${s.lang ? '：' : ': '}${RICENAMES[kind][1][s.lang]}`, 0, y, 27, { fit: 620 })); y -= 58; }
    if (charms) { made.push(s.text(s.say('whichCharm') + `  (${CHARM_PRICE})`, 0, y, 30, { font: 'sign', color: RED })); y -= 66; CHARMS.forEach((c, q) => { const x = ((q % 5) - 2) * 124, yy = y - Math.floor(q / 5) * 100; made.push(s.button({ x, y: yy, w: 116, h: 92, icon: 'c-' + c, kind: c === charm ? 'on' : 'card', id: 'c' + c, size: 74, go: () => { if (saved.bank < CHARM_PRICE) { hear(ctx, 'nope'); note(s, s.say('poor')); return; } charm = charm === c ? null : c; draw('c' + c); } })); }); y -= 178; made.push(s.text(charm ? `${CHARMNAMES[charm][0][s.lang]}${s.lang ? '：' : ': '}${CHARMNAMES[charm][1][s.lang]}` : s.say('noCharm'), 0, y, 27, { fit: 630 })); } else if (i === 5) made.push(s.text(s.say('alone'), 0, y, 27, { color: SOFT, fit: 620 }));
    if (at) s.focus(at);
  };
  draw(); if (extra) s.text(s.say('extra', extra), 0, -top + 176, 27, { color: RED, fit: 620 }); else if (saved.done >= 6 && !saved.hungry[i]) s.text(s.say('hungryHow'), 0, -top + 176, 26, { color: SOFT, fit: 630 });
  s.button({ x: 0, y: -top + 92, w: 380, h: 112, label: s.say('start'), id: 'start', size: 48, go: () => { saved.kind = kind; saved.take = charm; saved.run = null; saved.at = i; store(ctx, saved); ctx.goto('walk', { road: i }); } }); s.focus('start');
}

// ───────── On the way ─────────
export function pauseSheet(s: Stage, saved: Saved): void {
  const { ctx } = s, o = s.open({ w: 580, h: 660, back: () => shut() }), shut = (): void => { ctx.platform.mayLeave(false); o.close(); }; ctx.platform.mayLeave(true); s.sign(s.say('pause'), 0, 254, 50);
  ([['resume', shut, 'main'], ['help', () => helpSheet(s), 'quiet'], ['keep', () => ctx.goto('title'), 'quiet'], ['quit', () => { saved.run = null; store(ctx, saved); ctx.goto('map', { at: saved.at }); }, 'quiet']] as [string, () => void, string][]).forEach(([w, f, k], i) => s.button({ x: 0, y: 140 - i * 116, w: 480, h: 98, label: s.say(w), kind: k, id: w, size: 36, go: f })); s.text(s.say('quitNote'), 0, -276, 24, { color: SOFT, fit: 500 }); s.focus('resume');
}
/** Rest, rice, and one charm out of three. */
export function teaSheet(s: Stage, w: Walk, got: { hearts: number; rice: number }): Promise<void> {
  const { ctx } = s; hear(ctx, 'won', { volume: 0.4 }); return new Promise((done) => {
    const o = s.open({ w: 696, h: 1120 }), leave = (): void => { o.close(); done(); }; s.pic('house', 0, 420, 43, { w: 330 }); s.sign(s.say('tea'), 0, 286, 56); s.text(s.say('teaSub'), 0, 234, 29, { color: SOFT });
    s.pic('i-heart', -190, 172, 43, { w: 52 }); s.text('+' + got.hearts, -138, 172, 36, { font: 'sign' }); s.text(`(${w.hearts}/${w.most})`, -58, 171, 28, { color: SOFT }); s.pic('rice-' + w.kind, 80, 172, 43, { w: 62 }); s.text('+' + got.rice, 138, 172, 36, { font: 'sign' }); s.text(`(${w.rice})`, 206, 171, 28, { color: SOFT });
    const price = priceNow(w), lack = owed(w) - w.horns; s.text(s.say('buyOne'), 0, 104, 30, { font: 'sign', color: RED, fit: 620 });
    shelf(w).forEach((c, i) => { const y = 14 - i * 134, poor = w.horns < price; s.button({ x: 0, y, w: 620, h: 122, kind: 'card', id: c, quiet: true, go: () => { if (poor) { hear(ctx, 'nope'); note(s, s.say('poor'), 0); return; } w.horns -= price; take(w, c); hear(ctx, 'buy'); leave(); } }); s.pic('c-' + c, -244, y, 44, { w: 92 }); const about = fold(CHARMNAMES[c][1][s.lang], 25, 340), two = about.includes('\n'); s.text(CHARMNAMES[c][0][s.lang], -180, y + (two ? 34 : 24), 32, { align: 'left', font: 'sign', layer: 44, fit: 300 }); s.text(about, -180, y - 20, 25, { align: 'left', layer: 44, color: SOFT, lineHeight: 1.08 } as object); s.face(poor ? 'quiet' : 'gold', 232, y, 116, 76, 44); s.pic('i-horn', 204, y + 2, 45, { w: 44 }); s.text(String(price), 252, y + 3, 34, { font: 'sign', color: poor ? CREAM : '#5b2d12', layer: 45 }); });
    s.pic('i-horns', -230, -372, 43, { w: 60 }); s.text(`${w.horns}`, -172, -372, 36, { font: 'sign' }); s.text(lack > 0 ? s.say('stillNeed', lack) : s.say('enough'), 70, -372, 29, { color: lack > 0 ? RED : '#2f7d5c', fit: 390 }); s.button({ x: 0, y: -470, w: 420, h: 104, label: s.say('skip'), id: 'skip', size: 40, go: leave }); s.focus('skip');
  });
}
/** The old monk counts, one horn after the other. True when there are enough. */
export function gateSheet(s: Stage, w: Walk, toll: boolean, saved: Saved): Promise<boolean> {
  const { ctx } = s, r = ROADS[w.road], want = toll ? r.toll!.n : owed(w), have = w.horns, ok = have >= want; hear(ctx, 'gate', { volume: 0.7 }); return new Promise((done) => {
    const o = s.open({ w: 690, h: 1000 }); s.sign(s.say(toll ? 'toll' : 'gate'), 0, 424, 56); const gate = s.pic('torii', 0, 188, 42, { w: 450 }); gate.alpha = 0.95; const m = s.pic('monk-0', 0, 158, 43, { w: 250 }), line = MONK[w.road * 2 + (toll ? 1 : saved.done > w.road ? 1 : 0)][s.lang]; s.pic('box', 0, 6, 44, { w: 380 });
    s.face('card', 0, -124, 610, 92, 2); s.text(fold(line, 28, 570), 0, -122, 28, { layer: 43 }); const n = s.text('00 / 00', 0, -214, 58, { font: 'sign' }); let c = 0; n.setText(`0 / ${want}`); if (toll) s.text(s.say('tollAsk', want), 0, -274, 26, { color: SOFT, fit: 600 });
    const drop = async (): Promise<void> => {
      await s.wait(0.7); for (let i = 0; i < Math.min(have, want); i++) { const a = s.pic('i-horn', (ctx.random.next() - 0.5) * 420, 330, 45, { w: 56 }), x = a.x; void s.run(0.34, (k) => { a.x = x * (1 - k * 0.8); a.y = 330 - 300 * k * k; a.angle = k * 200; }, (t) => t).then(() => { a.kill(); c++; n.setText(`${c} / ${want}`); hear(ctx, 'drop', { volume: 0.55, rate: 0.9 + (c / want) * 0.4 }); m.scaleY = m.scaleX * 0.98; }); await s.wait(Math.max(0.05, 0.2 - i * 0.008)); }
      await s.wait(0.7); m.setImage(look(ctx, ok ? 'monk-1' : 'monk-2')); hear(ctx, ok ? 'won' : 'nope');
      if (!ok) { s.sign(s.say('short', want - have), 0, -320, 50, { color: RED, fit: 620 }); s.button({ x: 0, y: -422, w: 340, h: 100, label: s.say('next'), id: 'next', size: 40, go: () => { o.close(); done(false); } }); s.focus('next'); return; }
      w.horns -= want; if (toll) w.paid = want; s.text(s.say('pass'), 0, toll ? -330 : -300, 36, { font: 'sign', color: '#2f7d5c', fit: 620 });
      if (!toll) finish(s, w, saved);
      s.button({ x: 0, y: -430, w: 340, h: 96, label: s.say('next'), id: 'next', size: 40, go: () => { if (toll) { o.close(); done(true); } else if (w.road === 5 && !saved.ended) ctx.goto('top'); else ctx.goto('map', { at: Math.min(5, w.road + 1) }); } }); s.focus('next');
    }; void drop();
  });
}
function finish(s: Stage, w: Walk, saved: Saved): void {
  const { ctx } = s, i = w.road, first = saved.done <= i, new2: string[] = []; ctx.platform.event('level_end', { level: i + 1, won: true, horns: w.horns, eaten: w.ate }); if (w.horns) new2.push(s.say('left', w.horns)); saved.bank += w.horns; saved.done = Math.max(saved.done, i + 1); saved.fails[i] = 0; saved.run = null; saved.at = Math.min(5, i + 1);
  if (first) { for (const k of RICES) if (RICE_FROM[k] === i + 1) { new2.push(s.say('unlockRice', RICENAMES[k][0][s.lang])); saved.kind = k; } if (i === 3) new2.push(s.say('unlockCharm')); if (i === 5) new2.push(s.say('unlockHungry')); }
  if (w.ate === 0 && saved.done >= 6 && !saved.hungry[i] && !first) { saved.hungry[i] = 1; new2.push(s.say('hungry')); s.pic('i-hungry', 250, 60, 46, { w: 110 }); } store(ctx, saved); ctx.platform.rank.submit(saved.done * 1000 + saved.dex.length * 20 + saved.hungry.filter(Boolean).length * 100 + w.horns);
  if (new2.length) s.text(new2.slice(0, 2).map((t) => fold(t, 26, 620)).join('\n'), 0, -346, 26, { color: SOFT, lineHeight: 1.3 } as object);
}
/** Asleep at the foot of the mountain. Only facts. `short` is set when the horns were not enough. */
export function fallen(s: Stage, w: Walk, saved: Saved, short: number | null): void {
  const { ctx } = s, o = s.open({ w: 670, h: 780 }), n = saved.fails[w.road] ?? 0; void o; s.pic('fail', 0, 226, 43, { w: 360 }); s.sign(short === null ? s.say('down', w.at + 1) : s.say('short', short), 0, 68, 42, { fit: 610 });
  s.text(s.say('had', w.rice), 0, 0, 31, { color: RED, fit: 610 }); s.pic('i-horn', -58, -70, 43, { w: 52 }); s.text(String(w.horns), 10, -70, 36, { font: 'sign' }); const next = s.say(n >= 4 ? 'moreMost' : 'more', n); s.pic('rice-' + w.kind, -wide(next) * 14 - 16, -148, 43, { w: 58 }); s.text(next, 26, -148, 28, { color: SOFT, fit: 520 });
  s.button({ x: -160, y: -278, w: 296, h: 112, label: s.say('again'), id: 'again', size: 40, go: () => ctx.goto('walk', { road: w.road }) }); s.button({ x: 160, y: -278, w: 296, h: 112, label: s.say('toMap'), kind: 'quiet', id: 'map', size: 36, go: () => ctx.goto('map', { at: w.road }) }); s.focus('again');
}

// ───────── Album, shelf, help ─────────
function albumSheet(s: Stage, saved: Saved): void {
  const o = s.open({ w: 704, h: 1230, back: () => o.close() }); s.sign(s.say('album'), 0, 556, 52); s.text(s.say('albumSub', saved.dex.length), 0, 504, 28, { color: SOFT }); s.button({ x: 296, y: 552, w: 76, h: 76, icon: 'i-back', kind: 'round', id: 'x', go: () => o.close() }); FATNAMES.forEach((l, f) => s.text(l[s.lang], -142 + f * 134, 458, 26, { font: 'sign', color: RED }));
  BEAST_IDS.forEach((b, i) => { const y = 360 - i * 166; s.face('card', 0, y, 668, 158, 2); s.text(fold(BEASTNAMES[b][s.lang], 24, 92), -266, y, 24, { layer: 44, font: 'sign' }); for (let f = 0; f < 4; f++) { const x = -142 + f * 134; if (saved.dex.includes(b + f)) s.pic(`${b}-${f}-sit`, x, y + 2, 43, { w: 146 }); else s.text('?', x, y, 54, { font: 'sign', color: '#cbbd98', layer: 43 }); } }); s.focus('x');
}
function cupSheet(s: Stage, saved: Saved): void {
  const { ctx } = s, o = s.open({ w: 690, h: 1000, back: () => ctx.goto('map', { at: saved.at }) }); void o; s.sign(s.say('cups'), 0, 432, 52); s.button({ x: 290, y: 436, w: 76, h: 76, icon: 'i-back', kind: 'round', id: 'x', go: () => ctx.goto('map', { at: saved.at }) }); s.text(fold(s.say('cupsSub'), 27, 610), 0, 366, 27, { color: SOFT });
  for (let r = 0; r < 3; r++) s.face('gold', 0, 126 - r * 178, 610, 30, 2); const cups: Actor[] = [], put = (i: number): Actor => s.pic('cup-' + i, -222 + (i % 4) * 148, 186 - Math.floor(i / 4) * 178, 43, { w: 112 }); for (let i = 0; i < saved.cups; i++) cups.push(put(i));
  s.pic('i-horns', -250, -346, 43, { w: 64 }); const b0 = s.text(String(saved.bank) + '   ', -176, -346, 38, { font: 'sign' }); b0.setText(String(saved.bank)); if (saved.cups >= CUPS) { s.text(s.say('cupsAll'), 100, -346, 32, { font: 'sign', color: RED, fit: 360 }); s.focus('x'); return; }
  const b = s.button({ x: 110, y: -346, w: 330, h: 108, label: String(CUP_PRICE), icon: 'i-cup', kind: 'gold', id: 'buy', size: 44, quiet: true, go: () => { if (saved.bank < CUP_PRICE) { hear(ctx, 'nope'); note(s, s.say('poor'), -230); return; } saved.bank -= CUP_PRICE; const a = put(saved.cups++); store(ctx, saved); b0.setText(String(saved.bank)); hear(ctx, 'buy'); void s.run(0.35, (k) => { if (a.alive) a.scaleX = a.scaleY = (112 / 72) * k; }, back); if (saved.cups >= CUPS) { b.remove(); s.text(s.say('cupsAll'), 100, -346, 32, { font: 'sign', color: RED, fit: 360 }); s.focus('x'); } } }); s.focus('buy');
}
export function helpSheet(s: Stage): void {
  let page = 0; const o = s.open({ w: 680, h: 880, back: () => o.close() }), made: Made = [], n = HELP.length + 1; s.sign(s.say('help'), 0, 366, 50); s.button({ x: 284, y: 376, w: 76, h: 76, icon: 'i-back', kind: 'round', id: 'x', go: () => o.close() });
  const next = s.button({ x: 0, y: -352, w: 300, h: 100, label: '1 / 6', id: 'next', size: 40, go: () => { if (page >= n - 1) { o.close(); return; } page++; draw(); } });
  const draw = (): void => {
    wipe(made); next.set(`${page + 1} / ${n}`); const kind = page < HELP.length ? HELP[page][1] : 'keys'; made.push(s.text(fold(page < HELP.length ? HELP[page][0][s.lang] : HELPKEYS[s.lang], 32, 580), 0, -146, 32)); const p = (a: string, x: number, y: number, w: number, l = 43): void => { made.push(s.pic(a, x, y, l, { w })); };
    if (kind === 'horn') { p('goat-0-a', -190, 170, 300); p('goat-3-a', 90, 180, 340); p('i-horn', -190, 24, 56); for (let i = 0; i < 6; i++) p('i-horn', 0 + i * 38, 24 + (i % 2) * 12, 56); } if (kind === 'feed') { p('child-up', -220, 130, 190); p('rice-plum', -90, 220, 90); p('lump-1-o', 100, 160, 370); } if (kind === 'tell') { p('spot', -90, 80, 260, 42); p('bear-1-go', 130, 190, 330); p('child-b', -230, 100, 150); }
    if (kind === 'rice') { p('child-eat', -120, 150, 230); p('i-heart', 60, 200, 90); p('i-heart', 150, 200, 90); p('rice-salmon', 100, 100, 100); } if (kind === 'tea') { p('house', -80, 160, 360); p('c-coat', 190, 220, 100); p('c-pestle', 190, 110, 100); } if (kind === 'keys') { p('hand', -140, 160, 150); p('mallet', 120, 160, 150); }
  }; draw(); s.focus('next');
}

// ───────── The top ─────────
/** The bell everybody rings once; six beasts come running. */
export function top(s: Stage): void {
  const { ctx } = s, saved = load(ctx); music(ctx, 'walk', 0.22); s.pic('hill', 0, 0, -30); s.pic('torii', 0, 190, 2, { w: 620 }); const bell = s.pic('bell', 0, 150, 3, { w: 270 }), m = s.pic('monk-0', -236, -120, 6, { w: 250 }), c = s.pic('child-a', 80, -150, 7, { w: 150 }); let words: Actor[] = [], swing = 0; s.each((dt) => { swing = Math.max(0, swing - dt * 0.35); bell.angle = Math.sin(s.now * 3.4) * 9 * swing; });
  const tell = (t: string): void => { for (const a of words) a.kill(); const q = fold(t, 33, 600), rows = q.split('\n').length; words = [s.face('tag', 0, -390, 670, 50 + rows * 44, 50), s.text(q, 0, -389, 33, { color: CREAM, layer: 51 })]; };
  const press = (label: string, icon?: string): Promise<void> => new Promise((done) => { const b = s.button({ x: 0, y: -540, w: 340, h: 116, label, icon, id: 'go', size: 46, quiet: true, go: () => { b.remove(); done(); } }); s.focus('go'); });
  s.scope.back = () => ctx.goto('map');
  void (async () => {
    await s.wait(0.7); tell(s.say('e1')); await press(s.say('next')); hear(ctx, 'tap'); m.setImage(look(ctx, 'monk-1')); tell(s.say('e2')); await press(s.say('ring')); c.setImage(look(ctx, 'child-up')); await s.wait(0.25); hear(ctx, 'bell'); swing = 1; bell.angle = 8; const h = s.pic('shine', 0, 150, 2.5, { w: 300 }); void s.run(1.6, (k) => { h.scaleX = h.scaleY = 1 + 4 * k; h.alpha = 1 - k; }, out).then(() => h.kill()); c.setImage(look(ctx, 'child-glad')); await s.wait(1.5);
    void s.run(0.5, (k) => { m.x = -236 - 20 * k; }); BEAST_IDS.forEach((b, i) => { const x1 = -270 + i * 108, a = s.pic(b + '-3-a', i < 3 ? -560 : 560, -250 + (i % 2) * 46, 9 + (i % 2 ? 0 : 1), { w: 210 }), x0 = a.x, y0 = a.y; void s.wait(i * 0.16).then(() => s.run(1.1, (k) => { a.x = x0 + (x1 - x0) * k; a.y = y0 + Math.abs(Math.sin(k * 14)) * 26; }, inOut)).then(() => { a.setImage(look(ctx, b + '-3-o')); hear(ctx, 'laugh', { volume: 0.6, rate: 0.7 + i * 0.09 }); const t0 = s.now; s.each(() => { if (a.alive) { const q = Math.sin((s.now - t0) * 7 + i) * 0.02; a.scaleX = (210 / 320) * (1 + q); a.scaleY = (210 / 320) * (1 - q); } }); }); });
    await s.wait(1.8); tell(s.say('e3')); s.fx.burst({ look: 'paper', count: 50, life: [1.8, 3], speed: [140, 420], angle: 90, spread: 140, gravity: 220, drag: 1, size: [16, 11], color: ['#ffd772', '#fdf3dc', '#e2543f', '#6fb7dc'], pickColor: true, spin: [60, 300], alpha: [1, 1, 0] }, 0, -80); saved.ended = true; store(ctx, saved); await press(s.say('end')); ctx.goto('map', { at: 5 });
  })();
}
export { has };
