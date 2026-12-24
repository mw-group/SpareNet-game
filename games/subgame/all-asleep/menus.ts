// The title, the nights to choose from, the pillows, and the morning at home.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, KINDS, PILLOWS } from './art';
import { Heap, L, Scene } from './common';
import { NIGHTS, PILLOW } from './nights';
import { setOut } from './play';
import type { Kind } from './rules';
import { hear } from './sounds';
import { ease, easeBack, easeOut } from './stage';
import { ENDING, KIND_NAMES, NIGHT_NAMES } from './words';

/** Who stands for each night. */
const NEW: Kind[] = ['hare', 'tanuki', 'deer', 'sheep', 'hog', 'owl', 'bear', 'hare'];
export function title(ctx: Ctx): void {
  const s = new Scene(ctx, 'home'), { art, kept } = s, run = kept.run, n = run?.night ?? Math.min(15, kept.done.filter(Boolean).length); s.pic(art.get('wood-0'), 0, 0, L.sky, { width: 720, height: 1280 });
  // One after another they nod off, and wake again.
  const all: [Kind, number, number, number][] = [['deer', -190, 66, 1.4], ['bear', 184, 66, 1.5], ['sheep', 0, 40, 1.3], ['tanuki', -118, -96, 1.5], ['hog', 126, -96, 1.4], ['hare', 4, -150, 1.5]];
  all.forEach(([k, x, y, z], i) => { const a = s.pic(art.get(k), x, y, 10 + (200 - y) / 50, { width: 124 * z, height: 124 * z }); let t = i * 1.3, pose = ''; s.each((dt) => { t += dt; const q = t % 11, p = q < 4 ? '' : q < 4.7 ? '-yawn' : '-sleep'; if (p !== pose) { pose = p; a.setImage(art.get(k + p)); } a.scaleY = 1 + Math.sin(t * 1.8) * 0.018; }); });
  s.sign(0, 474, s.word('title'), s.lang === 'en' ? 104 : s.lang === 'ja' ? 98 : 136, C.moon, L.hud, { line: C.night, width: 18 }); s.tag(0, 246, s.word('sub'), 27, L.hud, 'dark', 670);
  s.button({ x: 0, y: -352, w: 440, h: 132, label: s.word(run ? 'goOn' : 'play'), size: 50, kind: 'main', layer: L.hud, tag: 'start', go: () => { if (!run) { if (n === 8 && !kept.ended) { ctx.goto('end'); return; } if (kept.done[15]) { ctx.goto('nights'); return; } setOut(s, n); } ctx.goto('night'); } });
  if (kept.done[0]) { s.button({ x: -112, y: -486, w: 212, h: 92, label: s.word('nights'), size: 30, layer: L.hud, tag: 'nights', go: () => ctx.goto('nights') }); s.button({ x: 112, y: -486, w: 212, h: 92, label: s.word('pillows'), size: 30, layer: L.hud, tag: 'pillows', go: () => ctx.goto('pillows') }); }
  s.lead('start'); s.warm(['wood-' + n, 'moss-0', 'moss-1', 'moss-2', ...NIGHTS[n % 8].flatMap((c) => c.who), 'finger', 'cell', 'bead', 'ring', 'badge', 'badge-low']);
}

function head(s: Scene, text: string, to: string): Actor { const go = (): void => s.ctx.goto(to); s.plate('dark', 0, 580, 704, 104, L.hud); s.button({ x: -296, y: 580, w: 88, h: 80, icon: s.art.get('left'), iconSize: 44, layer: L.hud + 1, tag: 'back', go: go }); s.sign(-10, 580, text, 46, C.moon, L.hud + 1); s.onBack = go; s.pic(s.art.get('sweet'), 252, 580, L.hud + 1, { width: 60, height: 60 }); return s.text(308, 580, String(s.kept.sweets), 36, C.cream, L.hud + 1); }

export function nights(ctx: Ctx): void {
  const s = new Scene(ctx, 'home'), { art, kept } = s; if (!kept.done[7]) kept.cold = false; const off = kept.cold ? 8 : 0, open = kept.done.filter(Boolean).length; s.pic(art.get('wood-0'), 0, 0, L.sky, { width: 720, height: 1280 }); s.box(0, 0, 1900, 1900, '#0b1030', L.floor).alpha = 0.6; head(s, s.word(kept.cold ? 'cold' : 'nights'), 'title');
  let lead = 'n' + off; for (let i = 0; i < 8; i++) {
    const n = off + i, x = i % 2 ? 176 : -176, y = 408 - Math.floor(i / 2) * 226, can = n <= open && (n < 8 || kept.ended), here = kept.run?.night === n; if (!can) { s.plate('dark', x, y, 328, 206, 10); s.pic(art.get('lock'), x, y, 12, { width: 64, height: 64 }); continue; } lead = 'n' + n;
    s.button({ x: x, y: y, w: 328, h: 206, kind: here ? 'main' : 'card', layer: 10, tag: 'n' + n, go: () => { if (!here) setOut(s, n); ctx.goto('night'); } }); s.pic(art.get(NEW[i] + (kept.done[n] ? '-sleep' : '')), x - 82, y + 22, 12, { width: 136, height: 136 }); s.text(x + 62, y + 30, String(i + 1), 76, C.ink, 12); s.text(x, y - 72, s.line(NIGHT_NAMES[i]), 27, C.ink, 12); if (kept.quiet[n]) s.pic(art.get('stamp'), x + 126, y + 66, 13, { width: 72, height: 72 });
  }
  if (kept.run && (kept.run.night > 7) === kept.cold) lead = 'n' + kept.run.night; s.lead(lead); if (kept.ended) s.button({ x: -150, y: -496, w: 280, h: 100, label: s.word(kept.cold ? 'warm' : 'cold'), size: 30, layer: L.hud, tag: 'cold', go: () => { kept.cold = !kept.cold; s.save(); ctx.goto('nights'); } }); s.button({ x: kept.ended ? 150 : 0, y: -496, w: 280, h: 100, label: s.word('pillows'), size: 30, layer: L.hud, tag: 'pillows', go: () => ctx.goto('pillows') }); s.warm(['wood-' + Math.min(15, kept.run?.night ?? open)]);
}

export function pillows(ctx: Ctx): void {
  const s = new Scene(ctx, 'home'), { art, kept } = s, met = KINDS.filter((k) => k === 'hare' || kept.told.includes('is-' + k)); s.pic(art.get('wood-7'), 0, 0, L.sky, { width: 720, height: 1280 }); const count = head(s, s.word('pillows'), 'nights'), under = new Map<Kind, Actor>(), heap = new Heap(), note = new Heap(); let chosen = met[0];
  const spots = met.map((_, i): [number, number] => { const top = met.length > 4 ? 4 : met.length, row = i < top ? 0 : 1, n = row ? met.length - top : top; return [(i - row * top - (n - 1) / 2) * (n > 3 ? 172 : 206), met.length > 4 ? 304 - row * 220 : 190]; });
  const lay = (k: Kind): void => { under.get(k)?.kill(); under.delete(k); const p = kept.under[k], [x, y] = spots[met.indexOf(k)]; if (p !== undefined) under.set(k, s.pic(art.get('pillow-' + p), x - 30, y - 62, 11, { width: 142, height: 70 })); };
  const mark = s.pic(art.get('ring'), 0, 0, 9, { width: 200, height: 200 }); met.forEach((k, i) => { const [x, y] = spots[i], a = s.pic(art.get(k + '-sleep'), x, y, 12, { width: 172, height: 172 }); s.each(() => { a.scaleY = 1 + Math.sin(ctx.time.now * 1.5 + i) * 0.02; }); lay(k); s.spot({ x: x, y: y - 14, w: 166, h: 190, layer: 12, tag: 'k-' + k, alive: () => a.alive, go: () => { chosen = k; hear(ctx, 'tap', { volume: 0.5 }); draw(); s.lead('p0'); } }); });
  const tell = (w: 'few' | 'pillowIs'): void => { note.clear(); for (const a of s.tag(0, -522, s.word(w), 28, L.hud, 'dark', 660)) note.add(a); };
  const press = (i: number, j: number): void => { if (kept.own.includes(i)) { if (kept.under[chosen] === i) delete kept.under[chosen]; else kept.under[chosen] = i; } else { if (kept.sweets < PILLOW) { hear(ctx, 'nope', { volume: 0.5 }); tell('few'); return; } kept.sweets -= PILLOW; kept.own.push(i); kept.under[chosen] = i; hear(ctx, 'buy', { volume: 0.5 }); } s.save(); lay(chosen); draw(); s.lead('p' + j); };
  const draw = (): void => {
    heap.clear(); count.setText(String(kept.sweets)); const [mx, my] = spots[met.indexOf(chosen)]; mark.x = mx; mark.y = my - 20; heap.add(s.plate('paper', 0, -296, 690, 330, 20)); heap.add(s.text(0, -164, s.line(KIND_NAMES[chosen]), 34, C.ink, 21));
    PILLOWS.map((p, i) => ({ who: p[0], i: i })).filter((v) => v.who === chosen).forEach(({ i }, j) => { const x = j ? 166 : -166, own = kept.own.includes(i), on = kept.under[chosen] === i; heap.add(s.button({ x: x, y: -322, w: 310, h: 236, kind: on ? 'main' : 'button', layer: 21, tag: 'p' + j, go: () => press(i, j) })); heap.add(s.pic(art.get('pillow-' + i), x, -288, 23, { width: 220, height: 108 })); heap.add(s.text(x, -392, s.word(own ? on ? 'used' : 'use' : 'price'), 29, C.ink, 23)); });
  };
  draw(); tell('pillowIs'); s.lead('p0');
}

/** Home. Moss sleeps, and the visitors are careful. */
export async function end(ctx: Ctx): Promise<void> {
  const s = new Scene(ctx, 'home'), { art, kept } = s; s.pic(art.get('room'), 0, 0, L.sky, { width: 720, height: 1280 }); s.pic(art.get('bed'), 0, -262, 10, { width: 520, height: 272 }); const quilt = s.pic(art.get('quilt'), 0, -560, 12, { width: 860, height: 460 });
  const say = async (i: number): Promise<void> => { const [who, line] = ENDING[i], h = new Heap(); for (const a of s.speak(who, s.line(line), 10, L.tip, 32)) h.add(a); await new Promise<void>((go) => { let t = 0, on = true; s.spot({ x: 0, y: 0, w: 1400, h: 1700, layer: L.tip, tag: 'talk', alive: () => on, go: () => { if (t > 0.4) { on = false; go(); } } }); s.each((dt) => { t += dt; }, () => on); }); h.clear(); };
  await s.wait(0.8); await say(0); const all: Actor[] = KINDS.map((k, i) => { const w = k === 'bear' ? 116 : 100, a = s.pic(art.get(k), -228 + i * 76, 176, 5 + i * 0.1, { width: w, height: w }); a.scaleX = a.scaleY = 0; void s.run(0.35, (q) => { a.scaleX = a.scaleY = easeBack(q); }, i * 0.22).then(() => hear(ctx, 'land', { volume: 0.2, rate: 1.3 - i * 0.08 })); return a; }); await s.wait(2.1); await say(1);
  // The bear pulls the quilt up a little.
  const bear = all[6], x0 = bear.x; await s.run(0.9, (q) => { bear.x = x0 + (236 - x0) * ease(q); bear.y = 176 - 426 * ease(q) + 110 * Math.sin(q * Math.PI); bear.scaleX = bear.scaleY = 1 + 0.9 * q; }); bear.layer = 11; hear(ctx, 'step1', { volume: 0.4 }); await s.wait(0.3); await s.run(1.2, (q) => { quilt.y = -560 + 62 * ease(q); }); hear(ctx, 'all', { volume: 0.5 }); await s.wait(0.5); await say(2); all.forEach((a, i) => { a.setImage(art.get(KINDS[i] + '-yawn')); });
  kept.ended = true; kept.cold = true; s.save(); ctx.platform.event('game_over', { won: true }); const t = s.sign(0, 56, s.word('end'), 88, C.moon, L.hud, { line: C.night, width: 14 }); void s.run(0.5, (q) => { t.alpha = easeOut(q); }); s.tag(0, -44, s.word('after'), 30, L.hud, 'dark', 640); s.button({ x: 0, y: -520, w: 440, h: 120, label: s.word('cold'), size: 42, kind: 'main', layer: L.hud, tag: 'cold', go: () => ctx.goto('nights') }); s.lead('cold');
}
