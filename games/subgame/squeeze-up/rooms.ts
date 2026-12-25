// Everything that is not an evening: the title, indoors (table, shelf, birds, winters), the thaw, the spring, one's own winter.

import type { Actor, Ctx } from '../../../engine/api/core';
import { pic, ready } from './art';
import { CREAM, easeOut, Heap, INK, lengthOf, LIT, NIGHT, PAPER, SOFT, Stage, Z } from './kit';
import { BOX, BUDS, FLOWER, night, SHOP, TABLE, type Sky } from './rules';
import { hear, hum } from './sounds';
import { begin, buds, buy, load, mayNext, purse, save, WANTS, type Saved } from './state';
import { GOODS, ITEMS, NAMES } from './words';
import { tree } from './play';

const fit = (t: string, size: number, wide: number): number => Math.min(size, wide / Math.max(1, lengthOf(t, 1)));
const back = (s: Stage, go: () => void): void => { s.onBack = go; s.button({ x: -574, y: 312, w: 100, h: 70, label: '<', size: 40, layer: Z.hud, tag: 'back', go: go }); };
const songs = (s: Stage, g: Saved): Actor => { s.panel(520, 312, 190, 62, Z.hud, PAPER); pic(s.ctx, 'note', 462, 312, Z.hud + 2, 0.86); return s.text(540, 313, String(purse(g)), 32, INK, Z.hud + 2, { room: 110 }); };
const head = (s: Stage, t: string): void => { const z = fit(t, 44, 560), wide = lengthOf(t, z) * (s.lang === 'en' ? 1.15 : 1) + 90; s.panel(0, 312, wide, 72, Z.hud, NIGHT); s.text(0, 314, t, z, CREAM, Z.hud + 2, { font: 'title' }); };
const flakes = (s: Stage, many: number): void => { const all = Array.from({ length: many }, (_, i) => pic(s.ctx, 'flake', ((i * 331) % 1700) - 850, ((i * 173) % 700) - 350, Z.back + 6, 0.6 + (i % 4) * 0.25)); s.each((dt) => { all.forEach((f, i) => { f.y -= dt * (30 + (i % 5) * 9); f.x += dt * 10 * Math.sin(s.ctx.time.now + i); if (f.y < -370) f.y = 370; }); }); };
/** A bird that only sits there and breathes. */
const sit = (s: Stage, id: number, x: number, y: number, scale: number, asleep = false, layer = Z.thing + 2): Actor => { const a = pic(s.ctx, (asleep ? 'z' : 'b') + id, x, y, layer, scale); pic(s.ctx, 'cheeks', x, y, layer + 0.4, scale).alpha = 0.8; s.each(() => { a.scaleY = 1 + 0.018 * Math.sin(s.ctx.time.now * 1.9 + id * 1.3); }, () => a.alive); return a; };

export function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx); ctx.platform.mayLeave(true); pic(ctx, 'dusk', 0, 0, Z.back); flakes(s, 26); const w = { ...night(0, 9), event: '' as const }; tree(s, w, false); pic(ctx, 'shine', 530, -200, Z.far + 2); pic(ctx, 'window', 528, -214, Z.far + 3, 0.92);
  // One bird after the other moves up; when the branch is full they fall asleep, then it begins again.
  const row = [0, 2, 7, 1, 4, 9, 5, 3], all = row.map((id, k) => { const a = sit(s, id, 900 + k * 90, 89, 0.94); return { a: a, z: pic(ctx, 'z' + id, 0, 89, Z.thing + 2.2, 0.94) }; }), cheeks = 0; void cheeks; let t = 0; s.each((dt) => { t = (t + dt) % 15; all.forEach((q, k) => { const v = easeOut(Math.max(0, Math.min(1, (t - 0.2 - k * 0.75) / 0.8))), out = Math.max(0, Math.min(1, (t - 13.6 - k * 0.04) / 0.9)), x = 860 + (-98 + k * 66 - 860) * v - 0; q.a.x = q.z.x = x; q.a.y = q.z.y = 89 + 260 * (1 - v) + Math.abs(Math.sin(v * 14)) * 12 * (1 - v) + out * 300; const shut = Math.max(0, Math.min(1, (t - 7.6 - k * 0.15) / 0.8)) * (1 - out); q.z.alpha = shut; q.a.scaleX = q.z.scaleX = 1 - 0.1 * Math.max(0, 1 - Math.abs(t - 0.2 - k * 0.75 - 0.95) * 4); }); });
  for (const [i, id] of [6, 8, 10].entries()) sit(s, id, -222 - i * 66, 4, 0.94, true);
  const name = s.say('title'), wide = s.lang === 'en' ? 1.15 : 1, size = fit(name, 116, 900 / wide); s.text(0, 262, name, size, CREAM, Z.hud + 3, { font: 'title' }); const line = s.say('tagline'); s.panel(0, 262 - size / 2 - 40, lengthOf(line, 32) + 70, 58, Z.hud, PAPER); s.text(0, 263 - size / 2 - 40, line, 32, INK, Z.hud + 3);
  const amb = hum(ctx, ['amb-dusk']), go = (): void => { amb.stop(); ctx.goto(g.thawed ? (g.winter === 2 && buds(g) >= 12 && !g.ended ? 'spring' : 'thaw') : 'play'); }; s.button({ x: 0, y: -262, w: 440, h: 104, label: s.say(g.songs || g.n > 1 ? 'again' : 'start'), size: 42, main: true, layer: Z.hud + 4, tag: 'start', go: go }); s.lead('start');
}

// ───────── indoors ─────────
export function homeScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx), g = load(ctx), tab = (data as { tab?: string } | undefined)?.tab ?? (g.owns.length || purse(g) >= 14 ? 'shelf' : 'table'), amb = hum(ctx, ['amb-room']), out = (to: string, d?: unknown): void => { amb.stop(); ctx.goto(to, d); }; ctx.platform.mayLeave(true); back(s, () => out(g.thawed ? 'thaw' : 'play')); pic(ctx, 'room', 0, 0, Z.back); head(s, s.say('home')); const purseText = songs(s, g);
  const tabs: [string, string][] = [['shelf', s.lang === 'ja' ? '棚' : s.lang === 'zh' ? '架子' : 'Shelf'], ['table', s.lang === 'ja' ? 'テーブル' : s.lang === 'zh' ? '桌子' : 'Table'], ['birds', s.say('birds')]]; tabs.forEach(([k, l], i) => s.button({ x: -250 + i * 250, y: -306, w: 230, h: 76, label: l, size: 32, main: tab === k, layer: Z.hud, tag: 'tab-' + k, go: () => { if (tab !== k) out('home', { tab: k }); } }));
  if (tab === 'shelf') {
    SHOP.forEach((it, i) => {
      const row = i < 4 ? 0 : 1, n = row ? 3 : 4, x = ((row ? i - 4 : i) - (n - 1) / 2) * 304, y = 128 - row * 252, have = g.owns.includes(it.id), [name, what] = GOODS[it.id]; s.panel(x, y, 290, 240, Z.thing, have ? LIT : PAPER); pic(ctx, 'g-' + it.id, x - 84, y + 62, Z.thing + 2, 0.86); const nm = s.line(name), nz = fit(nm, 30, 150); s.text(x + 52, y + 84, nm, nz, INK, Z.thing + 3); const t = s.line(what); s.text(x, y - 40, t, s.lang === 'en' ? 25 : 25, INK, Z.thing + 3, { width: 256 });
      if (have) s.text(x + 52, y + 42, s.say('have'), 28, SOFT, Z.thing + 3); else { const lack = it.cost - purse(g); s.button({ x: x + 52, y: y + 38, w: 150, h: 58, label: String(it.cost), size: 30, main: lack <= 0, off: false, layer: Z.thing + 4, tag: 'buy-' + it.id, go: () => { if (lack > 0) { hear(ctx, 'nope', { volume: 0.5 }); s.float(x, y - 96, s.say('lack', lack), 28, INK, 1.2); return; } if (buy(ctx, g, i)) { hear(ctx, 'buy', { volume: 0.6 }); purseText.setText(String(purse(g))); void s.wait(0.45).then(() => out('home', { tab: 'shelf' })); } } }); pic(ctx, 'note', x + 0, y + 40, Z.thing + 6, 0.6); }
    });
  } else if (tab === 'table') {
    const have = Math.min(TABLE, g.visits), t = have ? s.say('table', have) : s.say('nobody'); s.panel(0, 226, lengthOf(t, 30) + 70, 60, Z.thing, PAPER); s.text(0, 227, t, 30, INK, Z.thing + 2);
    for (let i = 0; i < TABLE; i++) { const x = (i % 6) * 190 - 475, y = i < 6 ? 14 : 128; if (i >= 6 && have <= 6) break; if (i < have) { pic(ctx, 'k' + i, x, y, Z.thing + 1, 1.05); const nm = s.line(ITEMS[i]); s.text(x, i < 6 ? -112 : 62, nm, 25, i < 6 ? CREAM : INK, Z.thing + 3, { width: 176 }); } else { const d = s.dot(x, y - 6, 30, '#f7fafc', Z.thing); d.alpha = 0.16; } } if (have > 6) { s.box(0, 88, 1180, 16, '#7a4f3a', Z.far + 2, 6); s.box(0, 94, 1180, 5, '#a9785a', Z.far + 3, 2); }
  } else {
    const tags = g.owns.includes('tags'), many = Math.max(12, g.had); for (let i = 0; i < Math.min(14, many); i++) { const x = (i % 7) * 168 - 504, y = i < 7 ? 158 : -72, met = i < g.had || g.most > 0; if (!met) { const d = s.dot(x, y, 34, '#f7fafc', Z.thing); d.alpha = 0.16; continue; } sit(s, i, x, y, 1.25); if (tags) { const nm = s.line(NAMES[i]), z = fit(nm, 27, 140); s.panel(x, y - 94, 156, 84, Z.thing + 4, LIT); s.text(x, y - 76, nm, z, INK, Z.thing + 6); const e = s.say('edges', g.edges[i]); s.text(x, y - 110, e, fit(e, 25, 140), SOFT, Z.thing + 6); } }
    if (!tags) { const t = s.say('noTags'); s.panel(0, -216, lengthOf(t, 28) + 60, 56, Z.thing + 6, PAPER); s.text(0, -215, t, 28, INK, Z.thing + 8); }
  }
}

// ───────── a winter is over ─────────
export function thawScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), own = g.winter === 3; ctx.platform.mayLeave(true); g.thawed = true; const w = Math.min(2, g.winter), gave = !own && g.cold <= FLOWER[w]; if (gave) g.flowers[w] = true; save(ctx); hear(ctx, 'thaw', { volume: 0.5 }); pic(ctx, 'dawn', 0, 0, Z.back); back(s, () => ctx.goto('title')); songs(s, g); head(s, s.say('thaw')); tree(s, { ...night(0, 9), event: '' }, false).pieces.length;
  const ids = Array.from({ length: Math.min(14, g.had || 12) }, (_, i) => i); ids.forEach((id, k) => { if (k < 8) sit(s, id, -98 + k * 66, 84, 0.94); else if (k < 13) sit(s, id, -222 - (k - 8) * 66, 0, 0.94); else sit(s, id, -98, -102, 0.94); });
  const t = g.cold ? s.say('thawN', g.cold) : s.say('thaw0'), z = fit(t, 32, 640); s.panel(150, 212, lengthOf(t, z) + 70, 62, Z.hud, PAPER); s.text(150, 213, t, z, INK, Z.hud + 2);
  if (!own) { s.panel(300, -78, 600, 120, Z.hud, NIGHT); [0, 1, 2].forEach((i) => { const f = pic(ctx, 'flower', 60 + i * 84, -78, Z.hud + 2, 0.9); f.alpha = g.flowers[i] ? 1 : 0.25; if (gave && i === w) void s.run(1.4, (k) => { f.scaleX = f.scaleY = 0.4 + 0.6 * easeOut(k); }, 0.6); }); const q = gave ? s.say('flower') : s.say('flowerN', FLOWER[w]); s.text(438, -78, q, 26, CREAM, Z.hud + 2, { width: 290 }); }
  if (own) { s.button({ x: 0, y: -290, w: 380, h: 88, label: s.say('ownW'), size: 34, main: true, layer: Z.hud, tag: 'own', go: () => ctx.goto('own') }); s.button({ x: -420, y: -290, w: 300, h: 88, label: s.say('spring'), size: 32, layer: Z.hud, tag: 'spring', go: () => ctx.goto('spring') }); s.button({ x: 420, y: -290, w: 260, h: 88, label: s.say('home'), size: 32, layer: Z.hud, tag: 'home', go: () => ctx.goto('home') }); s.lead('own'); return; }
  const may = mayNext(g, w); if (w < 2) { const want = WANTS[w], miss = `${s.say('needBud', want.buds)} ${s.line(GOODS[want.thing][0])}`; if (!may) { const mz = fit(miss, 28, 620); s.panel(290, -196, lengthOf(miss, mz) + 60, 54, Z.hud, LIT); s.text(290, -195, miss, mz, INK, Z.hud + 2); } if (may) s.button({ x: 290, y: -290, w: 420, h: 92, label: s.say('nextW'), size: 38, main: true, layer: Z.hud, tag: 'next', go: () => { begin(ctx, g, w + 1); ctx.goto('play'); } }); }
  else if (may || g.ended) s.button({ x: 290, y: -290, w: 420, h: 92, label: s.say('spring'), size: 38, main: true, layer: Z.hud, tag: 'next', go: () => ctx.goto('spring') }); else { const miss = s.say('budsN', buds(g)); s.panel(290, -196, lengthOf(miss, 28) + 60, 54, Z.hud, LIT); s.text(290, -195, miss, 28, INK, Z.hud + 2); }
  const can = (w < 2 && may) || (w === 2 && (may || g.ended)); s.button({ x: can ? -110 : 270, y: -290, w: can ? 340 : 440, h: 88, label: s.say('sameW'), size: 32, main: !can, layer: Z.hud, tag: 'same', go: () => { begin(ctx, g, w); ctx.goto('play'); } }); s.button({ x: -470, y: -290, w: 260, h: 88, label: s.say('home'), size: 32, layer: Z.hud, tag: 'home', go: () => ctx.goto('home') }); s.lead(can ? 'next' : 'home');
}

// ───────── spring ─────────
export function springScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx); ctx.platform.mayLeave(true); pic(ctx, 'spring', 0, 0, Z.back); tree(s, { ...night(0, 9), event: '' }, false, true); pic(ctx, 'window', 528, -196, Z.far + 3, 0.92); hear(ctx, 'spring', { volume: 0.55 }); BUDS.forEach((_, i) => { const b = i % 3, x = b === 0 ? -520 + Math.floor(i / 3) * 74 : -30 + Math.floor(i / 3) * (b === 1 ? 128 : 92); pic(ctx, i % 2 ? 'bud' : 'bud-o', x + 24, [-44, 40, -146][b] - 22, Z.far + 4, 0.9).scaleY = -1; }); const first = !g.ended;
  const slot = (i: number): [number, number] => (i < 5 ? [-226 - i * 76, 14] : i < 9 ? [-70 + (i - 5) * 108, 98] : [-70 + (i - 9) * 108, -88]);
  const show = (): void => {
    back(s, () => ctx.goto('title')); const purseText = songs(s, g); head(s, s.say('spring')); const nestT = s.say('nestN'), z = fit(nestT, 30, 760); s.panel(-120, -222, lengthOf(nestT, z) + 70, 56, Z.hud, PAPER); s.text(-120, -221, nestT, z, INK, Z.hud + 2);
    for (let i = 0; i < 12; i++) { const [x, y] = slot(i), h = new Heap(); const draw = (): void => { h.clear(); if (g.nests[i]) { h.add(pic(ctx, 'box', x, y + 10, Z.thing + 1, 0.92)); h.add(sit(s, i, x, y - 2, 0.6)); } else h.add(sit(s, i, x, y - 14, 0.94)); }; draw(); s.spot({ x: x, y: y, w: 76, h: 92, layer: Z.thing + 5, tag: 'nest' + i, alive: () => true, go: () => { if (g.nests[i]) { hear(ctx, 'n' + i, { volume: 0.5 }); const nm = s.line(NAMES[i]); s.float(x, y + 60, nm, 28, INK, 0.9); return; } if (purse(g) < BOX) { hear(ctx, 'nope', { volume: 0.5 }); s.float(x, y + 60, s.say('lack', BOX - purse(g)), 28, INK, 1.2); return; } g.spent += BOX; g.nests[i] = true; save(ctx); hear(ctx, 'buy', { volume: 0.6 }); purseText.setText(String(purse(g))); void s.wait(0.01).then(() => ctx.goto('spring')); } }); }
    s.button({ x: 330, y: -300, w: 380, h: 88, label: s.say('ownW'), size: 34, main: true, layer: Z.hud, tag: 'own', go: () => ctx.goto('own') }); s.button({ x: -90, y: -300, w: 400, h: 84, label: s.say('winter' + (g.most + 1)), size: 28, layer: Z.hud, tag: 'same', go: () => { begin(ctx, g, g.most); ctx.goto('play'); } }); s.button({ x: -470, y: -300, w: 260, h: 84, label: s.say('home'), size: 32, layer: Z.hud, tag: 'home', go: () => ctx.goto('home') }); s.lead('own');
  };
  if (!first) { show(); return; } const words = ['end1', 'end2', 'end3', 'made'].map((k) => s.say(k)); g.ended = true; save(ctx); ctx.platform.event('game_complete', { songs: g.songs }); for (let i = 0; i < 12; i++) { const [x, y] = slot(i), a = sit(s, i, x, 500, 0.94); void s.run(0.9, (k) => { a.y = 500 + (y - 14 - 500) * easeOut(k); }, 0.3 + i * 0.22); }
  void (async (): Promise<void> => { const h = new Heap(); for (const t of words) { const z = fit(t, 36, 980); h.add(s.panel(0, -250, lengthOf(t, z) + 90, 84, Z.hud, PAPER)); h.add(s.text(0, -248, t, z, INK, Z.hud + 2)); let on = true; s.onGround = () => { on = false; }; for (let k = 0; k < 90 && on; k++) await s.wait(0.05); h.clear(); hear(ctx, 'tap', { volume: 0.3 }); } s.onGround = null; ctx.goto('spring'); })();
}

// ───────── one's own winter ─────────
export function ownScene(ctx: Ctx): void {
  const s = new Stage(ctx), g = load(ctx), o = g.own; ctx.platform.mayLeave(true); pic(ctx, 'dusk', 0, 0, Z.back); flakes(s, 18); back(s, () => ctx.goto('spring')); head(s, s.say('ownW'));
  const rows: [string, () => string, (d: number) => void][] = [['ownB', () => String(o.birds), (d) => { o.birds = Math.max(5, Math.min(14, o.birds + d)); }], ['ownO', () => (o.owl >= 99 ? s.say('none') : o.owl + '+'), (d) => { const q = [5, 6, 7, 8, 99], k = Math.max(0, Math.min(4, q.indexOf(o.owl) + d)); o.owl = q[k] ?? 7; }], ['ownC', () => String(o.cool), (d) => { o.cool = Math.max(1, Math.min(4, o.cool + d)); }], ['ownE', () => String(o.end), (d) => { o.end = Math.max(2, Math.min(6, o.end + d)); }]];
  rows.forEach(([k, v, turn], i) => { const x = i % 2 ? 310 : -310, y = i < 2 ? 190 : 74; s.panel(x, y, 590, 100, Z.thing, PAPER); const l = s.say(k); s.text(x - 190, y + 1, l, fit(l, 34, 170), INK, Z.thing + 2); const val = s.text(x + 90, y + 1, v(), fit('8888', 40, 110), INK, Z.thing + 2, { room: 130 }); const step = (d: number): void => { turn(d); val.setText(v()); save(ctx); }; s.button({ x: x - 20, y: y, w: 84, h: 76, label: '−', size: 42, layer: Z.thing + 2, tag: 'less' + i, go: () => step(-1) }); s.button({ x: x + 210, y: y, w: 84, h: 76, label: '+', size: 42, layer: Z.thing + 2, tag: 'more' + i, go: () => step(1) }); });
  const t = s.say('ownS'); s.panel(0, -22, lengthOf(t, 30) + 70, 58, Z.thing, PAPER); s.text(0, -21, t, 30, INK, Z.thing + 2); const kinds: Sky[] = ['clear', 'snow', 'wind'];
  for (let i = 0; i < 7; i++) { const x = (i - 3) * 160; let sign: Actor; s.panel(x, -118, 88, 88, Z.thing + 2, NIGHT); s.button({ x: x, y: -122, w: 142, h: 112, label: '', layer: Z.thing, tag: 'sky' + i, go: () => { o.sky[i] = kinds[(kinds.indexOf(o.sky[i]) + 1) % 3]; sign.setImage(ready(ctx, 's-' + o.sky[i])); save(ctx); } }); sign = pic(ctx, 's-' + o.sky[i], x, -118, Z.thing + 3, 1.25); }
  s.button({ x: 0, y: -274, w: 420, h: 100, label: s.say('go'), size: 40, main: true, layer: Z.hud, tag: 'go', go: () => { begin(ctx, g, 3); ctx.goto('play'); } }); s.lead('go');
}
