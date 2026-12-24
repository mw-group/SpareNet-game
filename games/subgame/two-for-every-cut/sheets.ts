// The front page, the street with its 24 windows, the shed, and the walls players build themselves.
import type { Actor } from '../../../engine/api/core';
import { back, fold, type Stage } from './kit';
import { WALLS } from './levels';
import { fromCode, SHAPES, solving, toCode, type Wall } from './rules';
import { hear, music } from './sounds';
import { houseDone, isOpen, load, nextWall, PRICE, store, TOOLS, WallView } from './view';
import type { Line } from './words';

const HOW: Line[] = [
  ['The vine grows by itself, straight on. You hold the scissors.', '枝はひとりでに、まっすぐ伸びる。こちらにあるのは、はさみだけ。', '藤自己会一直往前长，你手里只有剪刀。'],
  ['Cut a shoot and two come out, one a little left, one a little right.', '枝先を切ると二本出る。すこし左と、すこし右。', '剪掉一个枝头，冒出两枝，一枝偏左，一枝偏右。'],
  ['It has only so much strength a turn. More shoots, slower shoots.', '一回に伸びる力は決まっている。枝がふえると、一本ずつは遅くなる。', '每轮的力气是固定的，枝越多，每枝越慢。'],
  ['Reach every pot in time. Do not cover a window.', '回数のあるうちに、鉢ぜんぶへ。窓はふさがない。', '在轮数用完前碰到所有花盆，别盖住窗。'],
  ['The shoot with the drop grows next. Hold the big button to look ahead.', 'しずくの付いた枝が次に伸びる。大きいボタンを押したままで、先が見える。', '挂水滴的那枝下一个长。按住大按钮，可以先看看以后。'],
];
export function helpSheet(s: Stage): void {
  const o = s.open({ w: 640, h: 860, back: () => o.close() });
  s.sign(s.say('help'), 0, 366, 48, { layer: 43 });
  const ic = ['leaf', 'scissors', 'drop', 'pot-0', 'dot-end'];
  HOW.forEach((l, i) => {
    const y = 268 - i * 122;
    s.pic(ic[i], -248, y, 43, { w: [70, 66, 40, 78, 44][i] });
    s.text(fold(l[s.lang], 27, 470), -196, y, 27, { align: 'left', layer: 43 });
  });
  s.button({ x: 0, y: -354, w: 300, h: 88, label: s.say('close'), id: 'close', go: () => o.close() });
}

export function title(s: Stage): void {
  const { ctx } = s, saved = load(ctx);
  music(ctx, 'street');
  s.pic('bg-title', 0, 0, -5);
  // Vines round the name, a cat on the wall, a window with somebody in it.
  const leaves: Actor[] = [];
  for (let i = 0; i < 46; i++) {
    const t = i / 45, side = i % 2 ? 1 : -1, x = -330 + t * 660, y = 206 + Math.sin(t * 9) * 16;
    leaves.push(s.pic(i % 3 ? 'leaf' : 'leaf-young', x, y + side * 12, 4, { w: 50 + (i * 7) % 16, angle: side * (40 + (i * 23) % 50) }));
  }
  for (let i = 0; i < 26; i++) { const q = i < 13 ? -1 : 1, t = (i % 13) / 12; leaves.push(s.pic(i % 4 ? 'leaf' : 'leaf-young', q * (322 - Math.sin(t * 7) * 14), 180 - t * 700, 4, { w: 54, angle: -90 + (i % 2 ? 50 : -50) })); }
  [[-300, 190, 0], [-160, 226, 1], [170, 216, 2], [306, 176, 4], [-316, -120, 5], [312, -210, 0], [-300, -430, 2]].forEach(([x, y, n]) => s.pic('flower-' + n, x, y, 5, { w: 66 }));
  s.each(() => leaves.forEach((l, i) => { l.angle += Math.sin(s.now * 1.1 + i) * 0.04; }));
  const cat = s.pic('cat', 206, 268, 6, { w: 120 }); s.each(() => { cat.scaleY = 1 + Math.sin(s.now * 1.6) * 0.012; });
  const name = s.sign(s.say('title'), 0, 430, 104, { fit: 640, color: '#4f6b34', outline: { color: '#fffaf0', width: 8 }, layer: 10 });
  void s.run(0.6, (k) => { name.scaleX = name.scaleY = 0.8 + 0.2 * k; name.alpha = Math.min(1, k * 1.5); }, back);
  s.text(s.say('sub'), 0, 336, 28, { fit: 600, layer: 10, outline: { color: '#fffaf0', width: 5 } });
  s.pic('pane-lit', -96, 60, 5, { w: 190 }); s.pic('head-0', -96, 44, 6, { w: 124 });
  s.pic('pane', 112, 60, 5, { w: 190 }); const st = s.pic('head-1', 112, 10, 6, { w: 124, alpha: 0 });
  void s.wait(1.4).then(() => { s.pic('pane-lit', 112, 60, 5, { w: 190 }); return s.run(0.5, (k) => { st.alpha = k; st.y = 10 + 34 * k; }); });
  const n = nextWall(saved), fin = WALLS.every((_, i) => saved.best[i]);
  s.button({ x: 0, y: -150, w: 440, h: 118, label: s.say(fin ? 'again24' : 'play', n + 1), icon: 'i-cut', id: 'start', size: 44, layer: 12, go: () => (fin ? ctx.goto('street') : ctx.goto('play', { wall: n })) });
  s.button({ x: 0, y: -280, w: 380, h: 88, label: s.say('street'), kind: 'quiet', id: 'street', layer: 12, go: () => ctx.goto('street') });
  s.button({ x: -98, y: -388, w: 184, h: 84, label: s.say('own'), kind: 'quiet', id: 'own', size: s.lang === 0 ? 24 : 28, layer: 12, go: () => ctx.goto('own') });
  s.button({ x: 98, y: -388, w: 184, h: 84, label: s.say('help'), kind: 'quiet', id: 'help', size: 28, layer: 12, go: () => helpSheet(s) });
  s.pic('petal', -30, -482, 12, { w: 44 }); s.sign(String(saved.petals), 24, -482, 34, { layer: 12, outline: { color: '#fffaf0', width: 5 } });
}

export function street(s: Stage, data: unknown): void {
  const { ctx } = s, saved = load(ctx), at = nextWall(saved);
  music(ctx, 'street');
  s.pic('bg-day', 0, 0, -5);
  s.sign(s.say('street'), 0, 588, 50, { layer: 10 });
  s.pic('petal', 248, 588, 10, { w: 44 }); s.sign(String(saved.petals), 302, 588, 34, { layer: 10 });
  for (let h = 0; h < 8; h++) {
    const hx = h % 2 ? 177 : -177, hy = 424 - Math.floor(h / 2) * 258, open = isOpen(saved, h * 3);
    const f = s.pic('house-' + h, hx, hy, 1); if (!open) f.alpha = 0.72;
    for (let j = 0; j < 3; j++) {
      const i = h * 3 + j, x = hx + (j - 1) * 100, y = hy - 14, best = saved.best[i];
      const p = s.pic(!open ? 'shutter' : best ? 'pane-lit' : 'pane', x, y, 3, { w: 92 });
      if (saved.watered[i]) s.pic('head-' + i, x, y - 6, 4, { w: 62 });
      if (best) s.pic('flower-' + (i % 6), x - 26, y - 46, 5, { w: 40 });
      s.text(String(i + 1), x + (best ? 6 : 0), y - 62, 27, { layer: 6, outline: { color: '#fff6e4', width: 5 } });
      if (best) s.text('·' + best, x + 40, y - 62, 24, { layer: 6, outline: { color: '#fff6e4', width: 5 }, color: best <= WALLS[i].best + 1 ? '#4f7540' : '#8c746a' });
      s.hot({ x, y: y - 14, w: 98, h: 122, id: 'wall-' + (i + 1), off: !open, press: (on) => { p.scaleX = p.scaleY = on ? 0.93 : 1; }, go: () => { hear(ctx, 'tap'); ctx.goto('play', { wall: i }); } });
      ctx.world.spawn({ x, y, tags: ['button', 'wall-' + (i + 1)] });
      if (i === at && open && !best) { const m = s.pic('i-cut', x, y + 4, 7, { w: 58 }); s.each(() => { m.y = y + 4 + Math.sin(s.now * 3) * 5; }); }
    }
    if (!open) s.pic('i-lock', hx, hy + 66, 6, { w: 50 });
  }
  s.button({ x: -236, y: -566, w: 210, h: 88, label: s.say('toTitle'), kind: 'quiet', id: 'title', size: 28, go: () => ctx.goto('title') });
  s.button({ x: 0, y: -566, w: 230, h: 88, label: s.say('shed'), id: 'shed', size: 32, go: () => shed(s) });
  s.button({ x: 236, y: -566, w: 210, h: 88, label: s.say('own'), kind: 'quiet', id: 'own', size: s.lang === 0 ? 24 : 28, go: () => ctx.goto('own') });
  s.scope.back = () => ctx.goto('title');
  s.scope.at = s.scope.hots[at] ?? null;
  if ((data as { finale?: boolean } | undefined)?.finale) void finale(s, saved.watered.filter(Boolean).length);
}

async function finale(s: Stage, n: number): Promise<void> {
  for (let i = 0; i < 5; i++) { s.fx.burst('leaves', -240 + i * 120, 420 - (i % 3) * 200, { scale: 1.2 }); s.fx.burst({ look: 'leaf', count: 16, life: [1.4, 2.4], speed: [60, 240], spread: 360, gravity: 80, size: [24, 16], color: ['#e98a9b', '#f7c4c8', '#fbdc9c'], pickColor: true, spin: [60, 200] }, 240 - i * 120, 300 - (i % 2) * 300); hear(s.ctx, 'bloom'); await s.wait(0.35); }
  const o = s.open({ w: 640, h: 620, back: () => o.close() });
  s.pic('head-0', -150, 150, 43, { w: 200 }); s.pic('head-1', 30, 140, 43, { w: 170 }); s.pic('cat', 190, 136, 43, { w: 150 });
  s.sign(s.say('end1'), 0, 8, 38, { fit: 560, layer: 43, color: '#4f7540' });
  s.text(fold(s.say('end2'), 26, 540), 0, -64, 26, { layer: 43, fit: 560 });
  s.text(fold(s.say(n >= 24 ? 'endAll' : 'end3', n), 25, 540), 0, -138, 25, { layer: 43, fit: 560, color: '#8c746a' });
  s.button({ x: 0, y: -236, w: 300, h: 88, label: s.say('close'), id: 'close', go: () => o.close() });
}

function shed(s: Stage): void {
  const { ctx } = s, saved = load(ctx);
  const o = s.open({ w: 660, h: 980, back: () => o.close() });
  const again = (): void => { store(ctx, saved); o.close(); shed(s); };
  s.sign(s.say('shed'), -40, 428, 48, { layer: 43 });
  s.pic('petal', 206, 428, 43, { w: 46 }); s.sign(String(saved.petals), 262, 428, 36, { layer: 43 });
  s.text(fold(s.say('oneTool'), 24, 590), 0, 366, 24, { layer: 43, color: '#8c746a' });
  TOOLS.forEach((t, i) => {
    const y = 252 - i * 158, has = saved.tools.includes(t);
    s.face('tile', 0, y, 600, 150, 2);
    s.pic('i-' + t, -238, y, 43, { w: 84 });
    s.text(s.say(t), -180, y + 44, 30, { align: 'left', layer: 43 });
    s.text(fold(s.say(t + 'Do'), 24, 306), -180, y - 20, 24, { align: 'left', layer: 43 });
    if (has) s.button({ x: 208, y, w: 140, h: 76, label: s.say(saved.with === t ? 'brought' : 'bring'), kind: saved.with === t ? 'quiet' : 'main', id: t, size: 26, go: () => { saved.with = t; again(); } });
    else { s.button({ x: 208, y: y - 16, w: 140, h: 76, label: s.say('buy'), id: t, size: 28, off: saved.petals < PRICE[t], quiet: true, go: () => { saved.petals -= PRICE[t]; saved.tools.push(t); saved.with = t; hear(ctx, 'gift'); again(); } }); s.pic('petal', 186, y + 42, 43, { w: 30 }); s.text(String(PRICE[t]), 222, y + 42, 25, { layer: 43 }); }
  });
  s.text(s.say('glaze'), 0, -178, 27, { layer: 43 });
  for (let i = 0; i < 6; i++) {
    const x = -240 + i * 96, y = -258, has = saved.glazes.includes(i), can = has || saved.petals >= 5;
    const p = s.pic('pot-' + i, x, y, 43, { w: 82, alpha: can ? 1 : 0.4 });
    if (saved.glaze === i) s.pic('pick', x, y, 42, { w: 108 });
    if (!has) { s.pic('petal', x - 12, y - 62, 43, { w: 24 }); s.text('5', x + 14, y - 62, 22, { layer: 43 }); }
    s.hot({ x, y, w: 92, h: 112, id: 'glaze-' + i, off: !can, press: (on) => { p.scaleX = p.scaleY = on ? 0.92 : 1; }, go: () => { if (!has) { saved.petals -= 5; saved.glazes.push(i); hear(ctx, 'gift'); } else hear(ctx, 'tap'); saved.glaze = i; again(); } });
  }
  s.button({ x: 0, y: -410, w: 300, h: 88, label: s.say('close'), kind: 'quiet', id: 'close', go: () => { o.close(); ctx.goto('street'); } });
}

/** Twelve places for walls of one's own. */
export function ownStreet(s: Stage): void {
  const { ctx } = s, saved = load(ctx), open = houseDone(saved, 2);
  music(ctx, 'street');
  s.pic('bg-day', 0, 0, -5);
  s.sign(s.say('own'), 0, 584, 48, { layer: 10 });
  for (let i = 0; i < 12; i++) {
    const x = -226 + (i % 3) * 226, y = 444 - Math.floor(i / 3) * 196, w = saved.own[i], l = w && fromCode(w.code);
    s.face('tile', x, y, 208, 182, 1);
    if (!l) { s.text(s.say('empty'), x, y, 24, { layer: 3, color: '#b9a594' }); continue; }
    const c = Math.min(150 / l.w, 124 / l.h);
    const dot = (q: number, name: string, k: number): void => { s.pic(name, x + ((q % l.w) - (l.w - 1) / 2) * c, y + 18 + (Math.floor(q / l.w) - (l.h - 1) / 2) * c, 3, { w: c * k }); };
    for (const q of l.stones) dot(q, 'stone', 1.5); for (const q of l.windows) dot(q, 'pane', 1.6); for (const q of l.pots) dot(q, 'flower-' + (q % 6), 2);
    s.text(`${i + 1}　${w.best ? w.best + ' / ' : ''}${l.best}`, x, y - 68, 24, { layer: 4 });
    s.hot({ x, y, w: 208, h: 182, id: 'own-' + i, go: () => { hear(ctx, 'page'); wallSheet(i, l); } });
  }
  const wallSheet = (i: number, l: Wall): void => {
    const o = s.open({ w: 560, h: 520, back: () => o.close() });
    s.sign(s.say('mine', i + 1), 0, 200, 42, { layer: 43 });
    s.text(s.say('codeOf'), 0, 134, 23, { layer: 43, color: '#8c746a' });
    const code = ctx.ui.input({ anchor: 'center', dx: 0, dy: 88, width: 480, height: 56, size: 22, value: toCode(l), max: 80, background: '#fffaf0', color: '#54403a' });
    const shut = (): void => { code.remove(); o.close(); };
    s.scope.back = shut;
    s.button({ x: 0, y: -20, w: 380, h: 92, label: s.say('go'), id: 'go', go: () => { code.remove(); ctx.goto('play', { own: i }); } });
    s.button({ x: -104, y: -136, w: 196, h: 80, label: s.say('takeDown'), kind: 'red', id: 'down', size: 27, go: () => { saved.own.splice(i, 1); store(ctx, saved); code.remove(); ctx.goto('own'); } });
    s.button({ x: 104, y: -136, w: 196, h: 80, label: s.say('close'), kind: 'quiet', id: 'close', size: 27, go: shut });
  };
  s.button({ x: -236, y: -566, w: 210, h: 88, label: s.say('toTitle'), kind: 'quiet', id: 'title', size: 28, go: () => ctx.goto('title') });
  if (!open) { s.pic('i-lock', 50, -470, 10, { w: 54 }); s.text(s.say('ownLater'), 90, -470, 25, { layer: 10, align: 'left' }); }
  s.button({ x: 116, y: -566, w: 440, h: 92, label: s.say('build'), id: 'build', off: !open, go: () => (saved.own.length >= 12 ? toast(s, s.say('ownFull')) : ctx.goto('build')) });
  if (open) {
    s.text(s.say('code'), -60, -402, 22, { layer: 10, fit: 500 });
    const f = ctx.ui.input({ anchor: 'center', dx: -70, dy: -458, width: 480, height: 58, size: 22, max: 90, placeholder: 'ABCD…', background: '#fffaf0', color: '#54403a' });
    s.button({ x: 256, y: -458, w: 140, h: 72, label: 'OK', id: 'code', go: () => {
      const l = fromCode(f.value);
      if (!l) { hear(ctx, 'nope'); toast(s, s.say('badCode')); return; }
      if (saved.own.length >= 12) { toast(s, s.say('ownFull')); return; }
      saved.own.push({ code: toCode(l), best: 0 }); store(ctx, saved); hear(ctx, 'gift'); f.remove(); ctx.goto('own');
    } });
  }
  s.scope.back = () => ctx.goto('title');
}

export function toast(s: Stage, t: string): void {
  const a = s.face('tile', 0, -300, 520, 90, 50), b = s.text(fold(t, 25, 470), 0, -300, 25, { layer: 51, fit: 490 });
  void s.wait(2.2).then(() => s.run(0.3, (k) => { if (a.alive) a.alpha = b.alpha = 1 - k; })).then(() => { a.kill(); b.kill(); });
}

type Brush = 'pot' | 'pane' | 'stone' | 'rub';
export function build(s: Stage, data: unknown): void {
  const { ctx } = s, saved = load(ctx), kudzuOk = houseDone(saved, 4);
  const l: Wall = (data as { wall?: Wall } | undefined)?.wall ?? { w: 9, h: 9, power: 2, turns: 0, best: 0, pots: [], windows: [], stones: [], kudzu: '', way: '' };
  music(ctx, 'street');
  s.pic('bg-day', 0, 0, -5);
  s.sign(s.say('build'), 0, 590, 42, { layer: 10 });
  const v = new WallView(s, l.w, l.h, 134, 620, 620), k = v.cell / 100;
  SHAPES.forEach(([w, h, p], i) => s.button({ x: -200 + i * 200, y: 516, w: 180, h: 72, label: `${w}×${h}`, kind: l.w === w ? 'main' : 'quiet', id: 'size-' + i, size: 30, go: () => { const keep = (a: number[]): number[] => a.filter((c) => c % l.w < w && Math.floor(c / l.w) < h).map((c) => (c % l.w) + Math.floor(c / l.w) * w); ctx.goto('build', { wall: { ...l, w, h, power: p, pots: keep(l.pots), windows: keep(l.windows), stones: keep(l.stones) } }); } }));
  const things = new Map<number, Actor>(), glaze = 'pot-' + saved.glaze;
  let kud: Actor | null = null;
  const root = l.w >> 1, [rx, ry] = v.xy(root, 0);
  s.pic('root', rx, ry - v.cell * 0.4, 9, { w: 130 * k }); s.pic('tip', rx, ry + v.cell * 0.2, 9, { w: 58 * k, angle: 90 });
  const put = (c: number, name: string): void => { const [x, y] = v.at(c); things.set(c, s.pic(name, x, y, 12, { w: (name === 'stone' ? 100 : name === 'pane' ? 104 : 92) * k })); };
  l.pots.forEach((c) => put(c, glaze)); l.windows.forEach((c) => put(c, 'pane')); l.stones.forEach((c) => put(c, 'stone'));
  const showKudzu = (): void => { kud?.kill(); kud = null; if (l.kudzu) { const c = l.kudzu === 'L' ? 0 : l.w - 1, [x, y] = v.at(c); kud = s.pic('leaf-kudzu', x, y, 12, { w: 70 * k, angle: l.kudzu === 'L' ? 45 : 135 }); } };
  showKudzu();
  let brush: Brush = 'pot', cur = root + 2 * l.w, found = 0;
  const cursor = s.pic('pick', 0, 0, 20, { w: 96 * k }); cursor.visible = false;
  const note = s.text('', 0, -250, 26, { layer: 20 });
  const corner = (c: number): boolean => c === root || (l.kudzu === 'L' && c === 0) || (l.kudzu === 'R' && c === l.w - 1);
  const dab = (c: number): void => {
    if (c < 0 || corner(c)) return;
    const lists: Record<string, number[]> = { pot: l.pots, pane: l.windows, stone: l.stones }, old = Object.keys(lists).find((n) => lists[n].includes(c));
    if (old) { lists[old].splice(lists[old].indexOf(c), 1); things.get(c)?.kill(); things.delete(c); }
    if (brush !== 'rub' && old !== brush) {
      if (lists[brush].length >= 6) { note.setText(s.say('tooMany')); hear(ctx, 'nope'); return; }
      lists[brush].push(c); put(c, brush === 'pot' ? glaze : brush); things.get(c)!.scaleX = 1; hear(ctx, 'place');
    } else if (old) hear(ctx, 'rustle');
    found = 0; note.setText(''); keepB.enable(false);
  };
  const tools: [string, string][] = [['pot', 'i-pot'], ['pane', 'i-pane'], ['stone', 'i-stone'], ['rub', 'i-rub']];
  const mark = s.pic('pick', 0, -354, 44, { w: 124 });
  const choose = (b: Brush): void => { brush = b; mark.x = -270 + tools.findIndex((t) => t[0] === b) * 112; };
  tools.forEach(([n, icon], i) => s.button({ x: -270 + i * 112, y: -354, w: 100, h: 100, icon, kind: 'bare', id: n, size: 66, go: () => choose(n as Brush) }));
  choose('pot');
  s.button({ x: 236, y: -354, w: 150, h: 100, icon: kudzuOk ? 'i-kudzu' : 'i-lock', kind: 'bare', id: 'kudzu', size: 62, go: () => {
    if (!kudzuOk) { toast(s, s.say('kudzuLater')); return; }
    l.kudzu = l.kudzu === '' ? 'L' : l.kudzu === 'L' ? 'R' : ''; const c = l.kudzu === 'L' ? 0 : l.w - 1;
    if (l.kudzu) for (const a of [l.pots, l.windows, l.stones]) if (a.includes(c)) { a.splice(a.indexOf(c), 1); things.get(c)?.kill(); things.delete(c); }
    showKudzu(); found = 0; keepB.enable(false);
  } });
  s.button({ x: -278, y: -540, w: 110, h: 92, icon: 'i-back', kind: 'quiet', id: 'back', go: () => ctx.goto('own') });
  const tryB = s.button({ x: -70, y: -540, w: 270, h: 96, label: s.say('try'), kind: 'quiet', id: 'try', size: 30, go: () => {
    if (!l.pots.length) { note.setText(s.say('noPot')); hear(ctx, 'nope'); return; }
    note.setText(s.say('trying')); tryB.enable(false);
    const job = solving({ ...l }, 24, 80); let over = false;
    s.each(() => {
      if (over) return;
      const t0 = Date.now();
      while (Date.now() - t0 < 9) { const r = job.next(); if (r.done) { over = true; tryB.enable(true); if (r.value) { l.best = found = r.value.length; l.turns = found + 3; l.way = r.value; note.setText(s.say('canDo', found)); hear(ctx, 'win'); keepB.enable(true); } else { note.setText(s.say('cannot')); hear(ctx, 'nope'); } return; } }
    });
  } });
  const keepB = s.button({ x: 208, y: -540, w: 270, h: 96, label: s.say('keep'), id: 'keep', size: 30, off: true, go: () => { if (!found) return; saved.own.push({ code: toCode(l), best: 0 }); store(ctx, saved); hear(ctx, 'gift'); ctx.goto('own'); } });
  let inRow = false;
  s.scope.free = (kind, x, y) => { if (kind === 'down') { cursor.visible = false; dab(v.cellAt(x, y)); } };
  s.scope.keys = (dx, dy, ok) => {
    if (inRow) { if (dy > 0 && s.scope.at && s.scope.at.y > -400 && s.scope.at.y < 300) { inRow = false; cursor.visible = true; return true; } return false; }
    if (dy < 0 && cur < l.w) { inRow = true; cursor.visible = false; s.focus('pot'); return false; }
    if (dy > 0 && cur >= l.w * (l.h - 1)) { inRow = true; cursor.visible = false; s.focus('size-1'); return false; }
    if (dx) cur = Math.floor(cur / l.w) * l.w + ((cur % l.w) + dx + l.w) % l.w; else if (dy) cur += dy * l.w;
    const [x, y] = v.at(cur); cursor.x = x; cursor.y = y; cursor.visible = true;
    if (ok) dab(cur);
    return true;
  };
  s.scope.back = () => ctx.goto('own');
}
