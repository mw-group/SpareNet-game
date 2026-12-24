// The title, the map of the lakes with the tools, and the river at the end.

import type { Actor, Ctx } from '../../../engine/api/core';
import { C, PLACES, SURFACE, WATERS, WINDOWS } from './art';
import { L, py, Scene, STEP } from './common';
import { LAKES } from './lakes';
import { FLAG_PRICE, FLAGS, oil, passed, poles, TOOLS, type ToolId, type Water } from './rules';
import { hear } from './sounds';
import { clamp, easeOut, Heap } from './stage';
import { TOOL_NAMES, TOOL_TEXTS, WATER_LIES, WATER_NAMES } from './words';

const kinds = Object.keys(WATERS) as Water[], seven = [0, 1, 2, 3, 4, 5, 6];
const pictures = (): string[] => ['map', 'medal', 'drop', 'lock', ...kinds.map((w) => 'spot-' + w), 'post', ...seven.flatMap((i) => ['lit-' + i, 'lamp-' + i]), 'glint', 'fish', 'tip', 'flame', 'clear'];

/** The boat with the girl, and the flag she has chosen. */
function crew(s: Scene, x: number): { x: number } {
  const c = { x: x }, all = [s.pic(s.art.get('girl'), 0, 0, L.girl), s.pic(s.art.get('boat'), 0, 0, L.boat), s.pic(s.art.get('arm'), 0, 0, L.held)];
  if (s.kept.flag) { all.push(s.box(0, 0, 3, 76, '#6b4c34', L.girl - 1), s.pic(s.art.get('flag-' + s.kept.flag), 0, 0, L.girl)); all[4].scaleX = -1; }
  all[2].angle = -48;
  let t = 0;
  s.each((dt) => { t += dt; const y = SURFACE + STEP + Math.sin(t * 1.1) * 1.4; [[-27, 15], [0, 0], [-13, 7], [-128, 12], [-153, 32]].forEach(([a, b], i) => { const o = all[i]; if (o) { o.x = c.x + a; o.y = y + b; } }); });
  return c;
}
function burning(s: Scene, x: number, y: number, kind: number): Actor[] {
  const g = s.pic(s.art.get('glow'), x, y, L.glow), b = s.pic(s.art.get('lit-' + kind), x, y, L.lamp), p = s.pic(s.art.get('post'), x, y - 166, L.post);
  p.alpha = 0.6; g.alpha = 0.6;
  return [g, b, p];
}

export function title(ctx: Ctx): void {
  const s = new Scene(ctx, 'lake'), far = passed(s.kept);
  s.pic(s.art.get('lake-clear'), 0, 0, L.back);
  const at: [number, number, number][] = [[-500, -120, 0], [-392, -262, 3], [-252, -212, 1], [372, -150, 4], [486, -258, 2], [560, -92, 5]];
  at.forEach(([x, y, k], i) => { const o = burning(s, x, y, k); s.each(() => { o[0].alpha = 0.55 + 0.06 * Math.sin(ctx.time.now * 1.1 + i); }); s.pic(s.art.get('window'), WINDOWS[i][0], WINDOWS[i][1], L.far + 1); });
  const c = crew(s, -330);
  s.each((dt) => { c.x = Math.min(430, c.x + 5 * dt); });
  // The title lies like everything in the water: pale where it seems to be, bright a little lower where it is.
  const size = s.lang === 'en' ? 96 : s.lang === 'ja' ? 88 : 108, ghost = s.sign(0, 34, s.word('title'), size, '#e4efe6', L.hud), real = s.sign(0, 34, s.word('title'), size, C.cream, L.hud + 1, { line: '#24414a', width: 5 });
  ghost.alpha = 0;
  void s.run(1.4, (k) => { real.y = 34 - 62 * easeOut(k); ghost.alpha = 0.3 * k; }, 0.5);
  s.text(0, -104, s.word('sub'), 25, C.cream, L.hud, { line: '#24414a', width: 3 });
  s.button({ x: 0, y: -190, w: 330, h: 88, label: s.word(far ? 'on' : 'start'), kind: 'main', color: C.cream, layer: L.hud, tag: 'start', size: 32, go: () => far >= LAKES.length ? ctx.goto('map') : ctx.goto('lake', { n: far }) });
  if (far) s.button({ x: s.kept.ended ? -150 : 0, y: -286, w: 270, h: 72, label: s.word('lakes'), layer: L.hud, tag: 'lakes', go: () => ctx.goto('map') });
  if (s.kept.ended) s.button({ x: 150, y: -286, w: 270, h: 72, label: s.word('river'), layer: L.hud, tag: 'river', go: () => ctx.goto('river') });
  s.lead('start');
  s.warm([...pictures(), 'lake-sugar', 'lake-moon', 'lake-hollow']);
}

export function map(ctx: Ctx, data?: unknown): void {
  const s = new Scene(ctx, 'lake'), { art, kept } = s, open = Math.min(LAKES.length - 1, passed(kept));
  let n = clamp((data as { n?: number } | undefined)?.n ?? open, 0, open);
  s.pic(art.get('map'), 0, 0, L.back);
  s.sign(-160, 322, s.word('lakes'), 36, C.pencil, L.hud);
  s.button({ x: -590, y: 316, w: 68, h: 62, icon: art.get('back'), iconSize: 34, layer: L.hud, tag: 'back', go: () => ctx.goto('title') });
  s.pic(art.get('drop'), -510, 318, L.hud, { width: 44, height: 44 });
  const drops = s.sign(-478, 317, String(oil(kept)), 32, C.pencil, L.hud, { align: 'left' }), card = new Heap(), rows = new Heap();
  const shine = s.pic(art.get('halo'), 0, 0, L.glow, { width: 150, height: 130 }), here = s.pic(art.get('boat'), 0, 0, L.lamp + 3, { width: 84, height: 37 });
  PLACES.forEach(([x, y], i) => {
    const lake = LAKES[i], shut = i > open, p = s.pic(art.get('spot-' + lake.water), x, y, L.lamp);
    p.alpha = shut ? 0.42 : 1;
    if (shut) s.pic(art.get('lock'), x, y, L.lamp + 1, { width: 26, height: 26 }); else s.sign(x, y + 1, String(i + 1), 25, C.cream, L.lamp + 1, { line: C.pencil, width: 3 });
    if (kept.best[i]) s.pic(art.get(kept.best[i] <= lake.least ? 'medal' : 'lit-' + i % 7), x + 28, y - 18, L.lamp + 2, { width: 32, height: 33 });
    s.spot({ x: x, y: y, w: 92, h: 78, layer: L.lamp, tag: 'lake-' + (i + 1), alive: () => p.alive, big: (k) => { p.scaleX = p.scaleY = 1 + 0.06 * k; }, go: () => {
      if (shut) { hear(ctx, 'nope', { volume: 0.6 }); return; }
      if (n === i) { ctx.goto('lake', { n: i }); return; }
      hear(ctx, 'tap', { volume: 0.7 }); n = i; show();
    } });
  });
  let words: Actor | null = null;
  const colon = s.lang === 'en' ? ': ' : '：', tell = (text: string): void => { if (words?.alive) words.kill(); words = s.text(432, -200, s.wrapped(text, 18, 330), 18, C.slate, L.hud + 2); }, tale = (id: ToolId): string => s.line(TOOL_NAMES[id]) + colon + s.line(TOOL_TEXTS[id]);
  /** Asks to be told again only after something changed, so that the choice stays where it is. */
  const redo = (tag: string): void => { drops.setText(String(oil(kept))); hearths(); show(); if (ctx.input.device !== 'touch') s.lead(tag); };
  const hearths = (): void => {
    rows.clear();
    rows.add(s.text(432, -40, s.word('take'), 20, C.slate, L.hud + 2));
    TOOLS.forEach((t, i) => {
      const own = kept.tools.includes(t.id), ripe = own || passed(kept) >= t.after, x = 318 + i * 114;
      const told = (): void => tell(own ? tale(t.id) : ripe ? `${tale(t.id)} ${s.word('costs', t.price)}` : s.word('shut', t.after));
      const b = rows.add(s.button({ x: x, y: -108, w: 102, h: 96, icon: art.get(!ripe ? 'lock' : t.id === 'flame' ? 'bigflame' : t.id), iconSize: ripe ? 58 : 34, kind: own && kept.tool === t.id ? 'on' : 'button', layer: L.hud + 1, tag: 'tool-' + t.id, focus: told, go: () => {
        if (own) kept.tool = kept.tool === t.id ? '' : t.id;
        else if (!ripe) { hear(ctx, 'nope', { volume: 0.6 }); told(); return; }
        else if (oil(kept) >= t.price) { kept.tools.push(t.id); kept.tool = t.id; hear(ctx, 'keep', { volume: 0.7 }); }
        else { tell(s.word('poor')); return; }
        s.save(); redo('tool-' + t.id); tell(tale(t.id));
      } }));
      if (!own && ripe) { b.all[1].alpha = 0.55; rows.add(s.pic(art.get('drop'), x + 12, -143, L.hud + 4, { width: 24, height: 24 })); rows.add(s.sign(x + 34, -143, String(t.price), 20, C.pencil, L.hud + 4)); }
    });
    // Flags for the boat, once the last tool is in reach.
    const y = -290, ripe = passed(kept) >= 12;
    rows.add(s.text(-596, -232, s.word(ripe ? 'flags' : 'flagsShut'), 20, C.slate, L.hud, { align: 'left' }));
    if (ripe) FLAGS.forEach((f, i) => {
      const own = kept.flags.includes(f), x = -548 + i * 100;
      const b = rows.add(s.button({ x: x, y: y, w: 92, h: 86, icon: art.get('flag-' + f), iconSize: 52, kind: kept.flag === f ? 'on' : 'button', layer: L.hud, tag: 'flag-' + f, go: () => {
        if (own) kept.flag = kept.flag === f ? '' : f;
        else if (oil(kept) >= FLAG_PRICE) { kept.flags.push(f); kept.flag = f; hear(ctx, 'keep', { volume: 0.7 }); }
        else { tell(s.word('poor')); return; }
        s.save(); redo('flag-' + f);
      } }));
      if (!own) { b.all[1].alpha = 0.5; rows.add(s.pic(art.get('drop'), x + 14, y - 32, L.hud + 4, { width: 22, height: 22 })); rows.add(s.sign(x + 32, y - 32, String(FLAG_PRICE), 18, C.pencil, L.hud + 4)); }
    });
  };
  const show = (): void => {
    const lake = LAKES[n], [x, y] = PLACES[n], had = kept.best[n], count = lake.lamps.length, wide = Math.min(44, 300 / count), p = poles(lake, kept.failed[n], kept.tool);
    here.x = shine.x = x; here.y = y + 36; shine.y = y;
    card.clear();
    card.add(s.plate('sheet', 432, -84, 392, 540, L.hud - 1));
    card.add(s.sign(432, 146, `${n + 1}  ${s.line(lake.name)}`, s.lang === 'en' ? 25 : 30, C.pencil, L.hud + 1));
    card.add(s.text(432, 110, `${s.line(WATER_NAMES[lake.water])} · ${s.line(WATER_LIES[lake.water])}`, s.lang === 'en' ? 16.5 : 18, C.slate, L.hud + 1));
    for (let i = 0; i < count; i++) card.add(s.pic(art.get((kept.lit[n] >> i & 1 ? 'lit-' : 'lamp-') + (i * 3 + n * 2) % 7), 432 + (i - (count - 1) / 2) * wide, 64, L.hud + 1, { width: 47, height: 50 }));
    for (let i = 0; i < p; i++) card.add(s.pic(art.get('polebit'), 432 + (i - (p - 1) / 2) * 24 - (had ? 34 : 0), 6, L.hud + 1, { width: 18, height: 50 }));
    if (had) card.add(s.pic(art.get(had <= lake.least ? 'medal' : 'blank'), 432 + p * 12 + 14, 6, L.hud + 1, { width: 52, height: 52 }));
    card.add(s.button({ x: had ? 486 : 432, y: -290, w: had ? 232 : 300, h: 86, label: s.word('sail'), kind: 'main', color: C.cream, layer: L.hud + 1, tag: 'sail', size: 30, go: () => ctx.goto('lake', { n: n }) }));
    if (had) card.add(s.button({ x: 312, y: -290, w: 98, h: 82, icon: art.get('drain'), iconSize: 56, layer: L.hud + 1, tag: 'drain', go: () => ctx.goto('lake', { n: n, look: true }) }));
  };
  hearths(); show();
  if (kept.tool) tell(tale(kept.tool));
  const ripe = TOOLS.find((t) => passed(kept) === t.after && !kept.tools.includes(t.id));
  if (ripe) tell(`${tale(ripe.id)} ${s.word('costs', ripe.price)}`);
  s.onBack = () => ctx.goto('title');
  s.lead('sail');
  s.warm(['lake-' + LAKES[n].water, 'girl', 'arm', 'tip', 'flame', 'clear', 'post', 'glow', 'glint', 'fish', 'cross', 'neighbour', 'window']);
}

/** All lakes in one, drifting past with their lamps burning. */
export function river(ctx: Ctx): void {
  const s = new Scene(ctx, 'river'), { art } = s, LONG = 620, SPEED = 46, c = crew(s, -300);
  const backs = kinds.map((w, i) => { const p = s.pic(art.get('lake-' + w), 0, 0, L.back + i); p.alpha = i ? 0 : 1; return p; });
  for (const [x, y] of WINDOWS) s.pic(art.get('window'), x, y, L.far + 1);
  let way = 0, pace = 1, made = 0, done = false;
  let past: { x: number; all: Actor[] }[] = [];
  const hint = s.text(0, -334, s.word('faster'), 21, C.cream, L.hud, { line: C.pencil, width: 3 }), head = s.sign(0, 322, s.word('end1'), 32, C.cream, L.hud, { line: C.pencil });
  void s.run(1.2, (k) => { head.alpha = hint.alpha = k; }).then(() => s.run(1.2, (k) => { head.alpha = hint.alpha = 1 - k; }, 6));
  const end = LAKES.length * LONG + 700;
  s.each((dt) => {
    const { input } = ctx, fast = input.pointer.down || input.down('use') || input.stick('move').x > 0.4;
    pace += ((done ? 0 : fast ? 6 : 1.4) - pace) * Math.min(1, dt * 2);
    way = Math.min(end, way + SPEED * pace * dt);
    c.x = -300 + 330 * (way / end);
    while (made < LAKES.length && way + 760 > made * LONG + 340) {
      const k = LAKES[made], x0 = made * LONG + 340;
      k.lamps.forEach(([x, d], i) => past.push({ x: x0 + x / 24 * LONG, all: burning(s, 9999, py(d), (i * 3 + made * 2) % 7) }));
      const t = s.text(9999, SURFACE - 26, s.line(k.name), 19, C.cream, L.lamp); t.alpha = 0.75; past.push({ x: x0 + LONG / 2, all: [t] });
      made++;
    }
    past = past.filter((p) => { const x = p.x - way; for (const a of p.all) { if (x < -900) a.kill(); else a.x = x; } return x >= -900; });
    // The water takes on the colour of the lake the boat is in.
    const w = kinds.indexOf(LAKES[clamp(Math.floor((way + c.x - 340) / LONG), 0, LAKES.length - 1)].water);
    backs.forEach((b, i) => { if (i) b.alpha = clamp(b.alpha + (i === w ? dt : -dt) * 0.7, 0, 1); });
    if (way < end || done) return;
    done = true; s.kept.ended = true; s.save(); ctx.platform.event('game_over', { won: true });
    void s.wait(0.8).then(() => {
      const a = s.text(0, 0, s.word('end2'), 27, C.cream, L.hud, { line: C.pencil, width: 4 }), b = s.sign(0, -66, s.word('end3'), s.lang === 'en' ? 30 : 34, C.cream, L.hud, { line: C.pencil, width: 4 });
      a.alpha = b.alpha = 0;
      void s.run(1.2, (k) => { a.alpha = k; }).then(() => s.run(1.4, (k) => { b.alpha = k; }, 1)).then(() => { s.button({ x: 0, y: -200, w: 300, h: 84, label: s.word('home'), kind: 'main', color: C.cream, layer: L.hud, tag: 'home', go: () => ctx.goto('title') }); s.lead('home'); });
    });
  });
  s.onBack = () => ctx.goto('title');
}
