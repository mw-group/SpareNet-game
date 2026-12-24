// The title, the ten streets, the teacher's stall, the twelve riddles, and the last page.
import type { Actor, Ctx } from '../../../engine/api/core';
import { Art, C, cardName } from './art';
import { CLOTH, Heap, L, Scene } from './common';
import { setRiddle, walk } from './play';
import { deck, RIDDLES, shuffled, STREETS, TEACH, WAYS } from './rules';
import { hear } from './sounds';
import { ease, easeOut } from './stage';
import { CLOTH_NAMES, ENDING, STREET_NAMES, VOICES, WAY_WORDS } from './words';

const done = (s: Scene): number => s.kept.lamps.filter(Boolean).length;

export function title(ctx: Ctx): void {
  const s = new Scene(ctx, 'stall'), { art, kept } = s, n = done(s); s.pic(art.get('street-' + Math.min(9, n)), 0, 0, L.sky, Art.size('street-0')); s.pic(art.get('p12-glad'), 0, 122, L.guest, { width: 288, height: 360 }); s.pic(art.get('cloth-' + kept.cloth), 0, -480, L.ground, Art.size('cloth-0'));
  s.sign(0, 452, s.word('title'), s.lang === 'en' ? 66 : s.lang === 'ja' ? 84 : 170, C.cream, L.hud, { line: C.pink, width: 16 }); s.tag(0, -326, s.word('sub'), 28, L.hud, 'dark', 640);
  // A real shuffle, over and over: whoever watches knows the rule before the first evening.
  let row = deck().slice(0, 6); const cards = new Map<number, Actor>(row.map((c) => [c.id, s.pic(art.get(cardName(c)), 0, 0, L.card, { width: 108, height: 150 })])); let next = shuffled(row, { way: 'riffle', k: 3, first: 0 }), t = 0; const at = (i: number): number => (i - 2.5) * 114;
  s.each((dt) => { t += dt; if (t > 4) { t = 0; row = next; next = shuffled(row, { way: 'riffle', k: 3, first: 0 }); } row.forEach((c, i) => { const a = cards.get(c.id)!, to = next.indexOf(c), up = ease(Math.min(1, Math.max(0, (t - 1) / 0.5))), fall = easeOut(Math.min(1, Math.max(0, (t - 1.8 - to * 0.17) / 0.32))), x0 = at(i), x1 = i < 3 ? -190 + i * 34 : 122 + (i - 3) * 34, x = x0 + (x1 - x0) * up; a.x = x + (at(to) - x) * fall; a.y = -158 + 74 * up * (1 - fall); a.angle = (i < 3 ? 7 : -7) * up * (1 - fall); a.layer = L.card + (fall > 0.5 ? to : 20 - i); }); });
  const run = !!kept.run?.begun; s.button({ x: n ? -120 : 0, y: -474, w: 440, h: 128, label: s.word(run ? 'goOn' : 'play'), size: 46, kind: 'main', color: C.black, layer: L.hud, tag: 'start', go: () => { if (run) ctx.goto('street'); else if (n > 9 && !kept.ended) ctx.goto('end'); else if (n > 9) ctx.goto('streets'); else walk(s, n); } }); if (n) s.button({ x: 230, y: -474, w: 228, h: 128, label: s.word('streets'), size: 32, layer: L.hud, tag: 'streets', go: () => ctx.goto('streets') }); s.lead('start');
}

function head(s: Scene, text: string, to: string, back: number, coins = true): Actor | null { const go = (): void => s.ctx.goto(to); s.pic(s.art.get('street-' + back), 0, 0, L.sky, Art.size('street-0')); s.box(0, 0, 1900, 1900, C.black, L.sky + 1).alpha = 0.62; s.button({ x: -300, y: 580, w: 90, h: 84, icon: s.art.get('left'), iconSize: 46, layer: L.hud, tag: 'back', go: go }); s.sign(-232, 580, text, 58, C.lamp, L.hud, { align: 'left' }); s.onBack = go; if (!coins) return null; s.pic(s.art.get('coin'), 236, 580, L.hud, { width: 60, height: 60 }); return s.text(304, 580, String(s.kept.coins), 40, C.cream, L.hud); }

export function streets(ctx: Ctx): void {
  const s = new Scene(ctx, 'stall'), { art, kept } = s, open = done(s); head(s, s.word('streets'), 'title', Math.min(9, open)); let lead = 's0';
  for (let i = 0; i < 10; i++) {
    const x = i % 2 ? 174 : -174, y = 420 - Math.floor(i / 2) * 178, can = i <= open, here = kept.run?.street === i && kept.run.begun, won = kept.lamps[i] ?? 0; if (!can) { s.plate('soft', x, y, 332, 158, L.hud); s.pic(art.get('lock'), x, y, L.hud + 1, { width: 54, height: 60 }); continue; } if (!won || here) lead = 's' + i;
    s.button({ x: x, y: y, w: 332, h: 158, kind: here || !won ? 'main' : kept.gold[i] ? 'gold' : 'wood', layer: L.hud, tag: 's' + i, go: () => { if (here) ctx.goto('street'); else walk(s, i); } }); s.text(x, y + 38, s.line(STREET_NAMES[i]), s.lang === 'en' ? 32 : 38, here || !won ? C.black : C.lamp, L.hud + 2); if (won) for (let k = 0; k < 3; k++) s.pic(art.get(k < won ? 'lamp-1' : 'lamp-0'), x + (k - 1) * 62, y - 34, L.hud + 2, { width: 47, height: 61 }); else STREETS[i].guests.slice(0, 5).forEach((g, k, all) => s.pic(art.get(`p${g}-calm`), x + (k - (all.length - 1) / 2) * 60, y - 34, L.hud + 2, { width: 58, height: 72 }));
  }
  const w = kept.ended ? 340 : 480; s.button({ x: kept.ended ? -176 : 0, y: -540, w: w, h: 116, label: s.word('teacher'), size: 36, layer: L.hud, tag: 'teacher', go: () => ctx.goto('teacher') }); if (kept.ended) s.button({ x: 176, y: -540, w: w, h: 116, label: s.word('riddles'), size: 36, layer: L.hud, tag: 'riddles', go: () => ctx.goto('riddles') }); s.lead(lead);
}

export function teacher(ctx: Ctx): void {
  const s = new Scene(ctx, 'stall'), { art, kept } = s, purse = head(s, s.word('teacher'), 'streets', 0)!, heap = new Heap(), note = new Heap(), who = s.pic(art.get('p12-calm'), -236, 414, L.hud, { width: 192, height: 240 }); let shown = 0;
  const tell = (t: string): void => { note.clear(); const w = s.wrapped(t, 30, 400); note.add(s.plate('paper', 104, 414, 470, 170, L.hud)); note.add(s.text(104, 414, w, 30, C.black, L.hud + 1)); };
  const pay = (n: number): boolean => { if (kept.coins < n) { hear(ctx, 'nope', { volume: 0.5 }); tell(s.word('few')); return false; } kept.coins -= n; purse.setText(String(kept.coins)); hear(ctx, 'learn', { volume: 0.55 }); who.setImage(art.get('p12-glad')); const me = ++shown; void s.wait(1.6).then(() => { if (me === shown) who.setImage(art.get('p12-calm')); }); return true; };
  const draw = (): void => {
    heap.clear(); WAYS.slice(1).forEach((v, i) => { const y = 218 - i * 166, own = kept.ways.includes(v), t = TEACH[v]!, ready = (kept.lamps[t.after] ?? 0) > 0; heap.add(s.plate('dark', 0, y, 696, 152, L.hud)); heap.add(s.pic(art.get('way-' + v), -270, y, L.hud + 1, { width: 122, height: 108 })); heap.add(s.text(-196, y + 40, s.line(WAY_WORDS[v].name), 34, C.lamp, L.hud + 1, { align: 'left' })); heap.add(s.text(-196, y - 24, s.wrapped(s.line(WAY_WORDS[v].text), 26, 330), 26, C.cream, L.hud + 1, { align: 'left' })); if (own) { heap.add(s.pic(art.get('tick'), 252, y, L.hud + 1, { width: 88, height: 72 })); return; } heap.add(s.button({ x: 250, y: y, w: 172, h: 104, kind: ready ? 'main' : 'soft', color: ready ? C.black : C.lilac, label: s.word('price', t.price), size: 30, layer: L.hud + 2, tag: 'w-' + v, go: () => { if (!ready) { hear(ctx, 'nope', { volume: 0.5 }); tell(s.word('notYet', t.after + 1)); return; } if (pay(t.price)) { kept.ways.push(v); s.save(); tell(s.line(WAY_WORDS[v].text)); draw(); } } })); });
    heap.add(s.text(0, -224, s.word('cloths'), 30, C.lamp, L.hud + 1)); CLOTH_NAMES.forEach((v, i) => { const x = (i - 2) * 140, own = kept.cloths.includes(i), on = kept.cloth === i; heap.add(s.box(x, -330, 130, 160, on ? C.lamp : C.black, L.hud)); heap.add(s.pic(art.get('cloth-' + i), x, -330, L.hud + 1, { width: 120, height: 150 })); heap.add(s.button({ x: x, y: -464, w: 132, h: 92, kind: on ? 'main' : own ? 'button' : 'soft', color: on ? C.black : C.cream, label: s.word(on ? 'used' : own ? 'use' : 'price', CLOTH), size: 27, layer: L.hud + 1, tag: 'c' + i, go: () => { if (!own) { if (!pay(CLOTH)) return; kept.cloths.push(i); } kept.cloth = i; s.save(); tell(s.line(v)); draw(); s.lead('c' + i); } })); });
  };
  tell(s.word('teacherIs')); draw(); s.lead('c' + kept.cloth);
}

export function riddles(ctx: Ctx): void {
  const s = new Scene(ctx, 'stall'), { art, kept } = s; head(s, s.word('riddles'), 'streets', 7, false); let lead = '';
  RIDDLES.forEach((q, i) => { const x = (i % 3 - 1) * 230, y = 412 - Math.floor(i / 3) * 214, ok = !!kept.solved[i]; if (!ok && !lead) lead = 'r' + i; s.button({ x: x, y: y, w: 214, h: 196, kind: ok ? 'gold' : 'button', layer: L.hud, tag: 'r' + i, go: () => { setRiddle(i); ctx.goto('riddle'); } }); s.text(x - 72, y + 64, String(i + 1), 34, C.lamp, L.hud + 2); if (ok) s.pic(art.get('tick'), x + 66, y + 64, L.hud + 2, { width: 55, height: 45 }); q.want.forEach(([k, v], j) => s.pic(art.get(cardName({ id: 0, s: k, n: v, mark: '' })), x + (j - (q.want.length - 1) / 2) * (q.want.length > 3 ? 48 : 62), y - 28, L.hud + 2, { width: q.want.length > 3 ? 54 : 65, height: q.want.length > 3 ? 75 : 90 })); });
  s.tag(0, -470, s.word(kept.sign ? 'sign' : 'riddlesIs'), 28, L.hud, 'dark', 690); s.lead(lead || 'r0');
}

/** The rival takes his sign down, the teacher sits down, the noodles get cold. */
export async function end(ctx: Ctx): Promise<void> {
  const s = new Scene(ctx, 'stall'), { art, kept } = s, pic = (n: number): Actor => { const a = s.pic(art.get(`p${n}-calm`), 0, 130, L.guest, { width: 336, height: 420 }); a.alpha = 0; return a; }; s.pic(art.get('street-9'), 0, 0, L.sky, Art.size('street-0')); s.pic(art.get('cloth-' + kept.cloth), 0, -500, L.ground, Art.size('cloth-0')); const both = new Map([11, 12].map((n) => [n, pic(n)])), first = !kept.ended; both.get(11)!.x = -150; both.get(12)!.x = 160;
  if (first) { kept.ended = true; s.save(); ctx.platform.event('game_over', { won: true }); } let on = false, tap: (() => void) | null = null; s.spot({ x: 0, y: 0, w: 1400, h: 1700, layer: 1, tag: 'talk', alive: () => !on, go: () => { const f = tap; tap = null; f?.(); } }); s.onBack = () => ctx.goto('title');
  for (const [w, t] of ENDING) { const a = both.get(w)!; if (a.alpha < 1) await s.run(0.4, (k) => { a.alpha = k; }); a.setImage(art.get(`p${w}-glad`)); hear(ctx, 'happy', { volume: 0.4 }); const h = new Heap(); h.add(s.text(0, -132, s.line(VOICES[w]?.name ?? ['Teacher', '師匠', '师父']), 28, C.lamp, L.hud + 1)); for (const b of s.tag(0, -214, s.line(t), 36, L.hud, 'dark', 680)) h.add(b); await Promise.race([new Promise<void>((ok) => { tap = ok; }), s.wait(5)]); h.clear(); a.setImage(art.get(`p${w}-calm`)); }
  on = true; for (const a of both.values()) a.setImage(art.get(a === both.get(12) ? 'p12-glad' : 'p11-glad')); hear(ctx, 'won', { volume: 0.55 }); const t = s.sign(0, 468, s.word('end'), s.lang === 'en' ? 84 : 116, C.cream, L.hud, { line: C.pink, width: 14 }); void s.run(0.6, (k) => { t.alpha = k; }); s.tag(0, -220, s.word('after'), 30, L.hud, 'dark', 680);
  s.button({ x: 0, y: -390, w: 480, h: 124, label: s.word('riddles'), size: 44, kind: 'main', color: C.black, layer: L.hud, tag: 'riddles', go: () => ctx.goto('riddles') }); s.button({ x: 0, y: -516, w: 400, h: 92, label: s.word('home'), size: 30, layer: L.hud, tag: 'home', go: () => ctx.goto('streets') }); s.lead('riddles'); void ease;
}
