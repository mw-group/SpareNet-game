// The title, the house of sixteen windows, the endings, the pantry, and the last page.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, SUITS } from './art';
import { Heap, L, PRICE, Scene, SUIT, type Mode } from './common';
import { set } from './play';
import { hear } from './sounds';
import { ease, easeOut } from './stage';
import { ENDING, PEOPLE, SUIT_WORDS, THINGS, type Word } from './words';
import { ENDINGS } from './yards';

const count = (all: boolean[]): number => all.filter(Boolean).length;
export function title(ctx: Ctx): void {
  const s = new Scene(ctx, 'street'), { art, kept } = s, run = kept.game; s.pic(art.get('doors'), 0, 0, L.sky, { width: 720, height: 1280 });
  // Two guests who bow to each other, one after the other, and nobody goes.
  const pair = [s.pic(art.get('m1'), -84, -292, 10, { width: 198, height: 234 }), s.pic(art.get('g0'), 96, -296, 10, { width: 198, height: 234 })]; let t = 0; s.each((dt) => { t += dt; pair.forEach((a, i) => { const q = (t + i * 2.2) % 4.4, b = q < 1.6 ? Math.sin(q / 1.6 * Math.PI) : 0; a.angle = (i ? 1 : -1) * 15 * ease(b); a.scaleY = 1 - 0.05 * b; }); });
  s.sign(0, 452, s.word('title'), s.lang === 'en' ? 98 : s.lang === 'ja' ? 122 : 158, C.must, L.hud, { line: C.night, width: 16 }); s.tag(0, s.lang === 'zh' ? 296 : 262, s.word('sub'), 25, L.hud, 'dark', 690);
  const n = Math.min(15, count(kept.won)); s.button({ x: 0, y: -478, w: 460, h: 132, label: s.word(run ? 'goOn' : 'play'), size: 48, kind: 'main', layer: L.hud, tag: 'start', go: () => { if (run) ctx.goto('game'); else if (kept.won[15]) ctx.goto('street'); else set(s, 'house', n); } });
  if (kept.won[0]) { s.button({ x: -136, y: -592, w: 258, h: 84, label: s.word('street'), size: 27, layer: L.hud, tag: 'street', go: () => ctx.goto('street') }); s.button({ x: 136, y: -592, w: 258, h: 84, label: s.word('pantry'), size: 27, layer: L.hud, tag: 'pantry', go: () => ctx.goto('pantry') }); }
  s.lead('start'); s.warm(['lane', 'tile-0', 'tile-1', 'ask', 'spot', 'finger', 'gate', ...[0, 1, 2, 3].flatMap((i) => ['m' + i, 'g' + i]), 'shoe', 'lost', 'scarf', 'hat', 'who-' + n, 'win-1', 'bars', 'house', 'win-0', 'win-x']);
}

function head(s: Scene, text: string, to: string): Actor { const go = (): void => s.ctx.goto(to); s.button({ x: -304, y: 582, w: 88, h: 84, icon: s.art.get('left'), iconSize: 46, layer: L.hud + 1, tag: 'back', go: go }); s.sign(-240, 582, text, 46, C.cream, L.hud + 1, { align: 'left' }); s.onBack = go; s.pic(s.art.get('sweet'), 246, 584, L.hud + 1, { width: 68, height: 68 }); return s.text(306, 582, String(s.kept.cakes), 38, C.cream, L.hud + 1); }

/** Which way the house is played: against the neighbours, they first, or two people. */
let way: Mode = 'house';
export function street(ctx: Ctx): void {
  const s = new Scene(ctx, 'street'), { art, kept } = s, open = count(kept.won); s.pic(art.get('house'), 0, 0, L.sky, { width: 720, height: 1280 }); if (way === 'second' && !kept.ended || way === 'end') way = 'house'; head(s, s.word('street'), 'title'); let lead = '';
  for (let i = 0; i < 16; i++) {
    const x = (i % 4 - 1.5) * 172, y = 334 - Math.floor(i / 4) * 234, can = i <= open, done = way === 'second' ? kept.second[i] : way === 'house' && kept.won[i], here = kept.game?.n === i && kept.game.mode === way; if (!can) { s.pic(art.get('win-x'), x, y, 10, { width: 150, height: 188 }); continue; } if (!done && !lead) lead = 'w' + i;
    const a = s.pic(art.get(done ? 'win-0' : 'win-1'), x, y, 10, { width: 150, height: 188 }), b = s.pic(art.get(`who-${i}${done ? '-sleep' : ''}`), x, y - 12, 11, { width: 128, height: 145 }); if (here) { const r = s.box(x, y, 166, 204, C.cream, 9, 4); r.alpha = 0.9; } if (kept.bells[i]) s.pic(art.get('bell'), x + 54, y - 70, 12, { width: 60, height: 60 });
    s.spot({ x: x, y: y, w: 160, h: 200, layer: 10, tag: 'w' + i, alive: () => a.alive, big: (k) => { a.scaleX = a.scaleY = b.scaleX = b.scaleY = 1 + 0.05 * k; }, focus: () => name(i), go: () => { hear(ctx, 'tap', { volume: 0.5 }); if (here) ctx.goto('game'); else set(s, way, i); } });
  }
  const line = new Heap(), name = (i: number): void => { line.clear(); for (const a of s.tag(0, 470, `${s.line(PEOPLE[i].name)}: ${s.line(PEOPLE[i].yard)}`, 28, L.hud, 'dark', 690)) line.add(a); }; name(Math.min(15, lead ? +lead.slice(1) : 0));
  const ways: [Mode, Word][] = [...(kept.ended ? [[way === 'second' ? 'house' : 'second', way === 'second' ? 'firstPass' : 'second'] as [Mode, Word]] : []), [way === 'duo' ? 'house' : 'duo', way === 'duo' ? 'back' : 'duo']], w = ways.length + 1 + (open > 2 ? 1 : 0), wide = 700 / w, all: { t: string; tag: string; go: () => void; on: boolean }[] = ways.map(([m, t]) => ({ t: s.word(t), tag: 'way-' + m, on: false, go: () => { way = m; ctx.goto('street'); } }));
  if (open > 2) all.push({ t: s.word('ends'), tag: 'ends', on: false, go: () => ctx.goto('ends') }); all.push({ t: s.word('pantry'), tag: 'pantry', on: false, go: () => ctx.goto('pantry') }); all.forEach((v, i) => s.button({ x: (i - (w - 1) / 2) * wide, y: -582, w: wide - 12, h: 92, label: v.t, size: 27, layer: L.hud, tag: v.tag, go: v.go })); s.lead(lead || 'w0');
}

export function ends(ctx: Ctx): void {
  const s = new Scene(ctx, 'street'), { art, kept } = s, open = count(kept.ends); s.pic(art.get('lane'), 0, 0, L.sky, { width: 720, height: 1280 }); head(s, s.word('ends'), 'street'); s.pic(art.get('who-15'), -232, 412, 10, { width: 190, height: 216 }); const t = s.wrapped(s.word('endIs'), 34, 380); s.plate('paper', 96, 410, 470, 150, 10); s.text(96, 410, t, 34, C.ink, 11); let lead = 'e0';
  for (let i = 0; i < ENDINGS; i++) { const x = (i % 3 - 1) * 224, y = 206 - Math.floor(i / 3) * 206, can = i <= open + 1; if (!can) { s.plate('none', x, y, 204, 180, 10).alpha = 0.6; s.pic(art.get('lock'), x, y, 11, { width: 64, height: 64 }); continue; } if (!kept.ends[i] && lead === 'e0' && kept.ends[0]) lead = 'e' + i; s.button({ x: x, y: y, w: 204, h: 180, kind: kept.ends[i] ? 'main' : 'button', layer: 10, tag: 'e' + i, go: () => set(s, 'end', i) }); s.sign(x, y + (kept.ends[i] ? 22 : 0), String(i + 1), 84, C.ink, 12); if (kept.ends[i]) s.pic(art.get('sweet'), x, y - 52, 12, { width: 60, height: 60 }); } s.lead(lead);
}

export function pantry(ctx: Ctx): void {
  const s = new Scene(ctx, 'street'), { art, kept } = s, back = kept.won[0] ? 'street' : 'title'; s.pic(art.get('pantry'), 0, 0, L.sky, { width: 720, height: 1280 }); const cakes = head(s, s.word('pantry'), back), heap = new Heap(), note = new Heap(); const tell = (t: string): void => { note.clear(); for (const a of s.tag(0, -556, t, 29, L.hud, 'dark', 690)) note.add(a); };
  const pay = (n: number): boolean => { if (kept.cakes < n) { hear(ctx, 'nope', { volume: 0.5 }); tell(s.word('few')); return false; } kept.cakes -= n; cakes.setText(String(kept.cakes)); hear(ctx, 'buy', { volume: 0.5 }); return true; };
  const draw = (): void => {
    heap.clear(); ['quick', 'tea', 'own'].forEach((t, i) => { const x = (i - 1) * 226, own = kept.own.includes(t); heap.add(s.pic(art.get(t), x, 384, 11, { width: 146, height: 146 })); heap.add(s.button({ x: x, y: 226, w: 206, h: 104, kind: own ? 'paper' : 'main', label: s.word(own ? 'have' : 'price', PRICE[t]), note: s.line(THINGS[t].name), size: 27, layer: 12, tag: 'b-' + t, go: () => { if (!own && pay(PRICE[t])) { kept.own.push(t); kept.thing = t; s.save(); draw(); s.lead('b-' + t); } if (own || kept.own.includes(t)) tell(s.line(THINGS[t].text)); }, focus: () => tell(s.line(THINGS[t].text)) })); });
    SUITS.forEach((v, i) => { const x = i % 2 ? 176 : -176, y = i < 2 ? 0 : -330, own = kept.suits.includes(i), on = kept.suit === i; for (const j of [0, 1]) heap.add(s.pic(art.get(`m${(i + j * 2) % 4}-${v}`), x - 52 + j * 104, y + 58, 11, { width: 118, height: 140 })); heap.add(s.button({ x: x, y: y - 104, w: 320, h: 104, kind: on ? 'main' : own ? 'paper' : 'button', label: s.word(on ? 'used' : own ? 'use' : 'price', SUIT), note: s.line(SUIT_WORDS[i]), size: 28, layer: 12, tag: 's' + i, go: () => { if (!own) { if (!pay(SUIT)) return; kept.suits.push(i); kept.suit = i; } else kept.suit = on ? -1 : i; s.save(); draw(); s.lead('s' + i); } })); });
  };
  draw(); tell(s.word('pantryIs')); s.lead('b-quick');
}

/** Sixteen dark windows. Then somebody knocks. */
export async function end(ctx: Ctx): Promise<void> {
  const s = new Scene(ctx, 'street'), { art, kept } = s; s.pic(art.get('house'), 0, 0, L.sky, { width: 720, height: 1280 }); const all = PEOPLE.map((_, i) => { const x = (i % 4 - 1.5) * 172, y = 334 - Math.floor(i / 4) * 234; return [s.pic(art.get('win-1'), x, y, 10, { width: 150, height: 188 }), s.pic(art.get('who-' + i), x, y - 12, 11, { width: 128, height: 145 })]; });
  await s.wait(0.8); for (let i = 0; i < 16; i++) { hear(ctx, 'lamp', { volume: 0.3, rate: 1.2 - i * 0.03 }); all[i][0].setImage(art.get('win-0')); all[i][1].setImage(art.get(`who-${i}-sleep`)); await s.wait(0.3 - i * 0.008); }
  const say = async (i: number): Promise<void> => { const h = new Heap(); for (const a of s.tag(0, -540, s.line(ENDING[i]), 32, L.tip, 'paper', 680)) h.add(a); await new Promise<void>((go) => { let t = 0, on = true; s.spot({ x: 0, y: 0, w: 1400, h: 1700, layer: L.tip, tag: 'talk', alive: () => on, go: () => { if (t > 0.4) { on = false; go(); } } }); s.each((dt) => { t += dt; }, () => on); }); h.clear(); };
  await s.wait(0.5); await say(0); await say(1); const v = s.veil(0); await s.run(0.8, (q) => { v.alpha = ease(q); }); s.pic(art.get('dark'), 0, 0, L.veil + 1, { width: 720, height: 1280 }).layer = L.veil - 1; await s.run(0.8, (q) => { v.alpha = 1 - ease(q); }); await say(2);
  hear(ctx, 'bell', { volume: 0.5 }); await s.wait(0.7); const u = s.pic(art.get('umbrella'), 96, -240, L.air, { width: 108, height: 180 }), w = s.pic(art.get('who-15'), 0, -196, L.air - 1, { width: 150, height: 170 }); await s.run(0.6, (q) => { u.alpha = w.alpha = easeOut(q); }); kept.ended = true; way = 'second'; s.save(); ctx.platform.event('game_over', { won: true });
  s.sign(0, 330, s.word('end'), s.lang === 'en' ? 62 : 92, C.must, L.hud, { line: C.night, width: 14 }); s.tag(0, 200, s.word('after'), 30, L.hud, 'paper', 660); s.button({ x: 0, y: -520, w: 460, h: 124, label: s.word('second'), size: 42, kind: 'main', layer: L.hud, tag: 'second', go: () => ctx.goto('street') }); s.lead('second');
}
