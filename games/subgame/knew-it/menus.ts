// The title, the regulars, the counter, the wall of portraits, the question after a passer-by, and the last page.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C } from './art';
import { Heap, L, PRICE, Scene, SET, TOOL_LIST } from './common';
import { GUESSES as GUESS_LIST, passer, PASSERS, PLAYS as PLAY_LIST } from './people';
import { sit } from './play';
import type { Guess, Play } from './rules';
import { hear } from './sounds';
import { ease, easeBack, easeOut } from './stage';
import { ENDING, GUESSES, PLAYS, SETS, TOOLS, VOICES } from './words';

const count = (all: boolean[]): number => all.filter(Boolean).length;
/** Two people at one table instead of one against the house. */
let two = false;
export function title(ctx: Ctx): void {
  const s = new Scene(ctx, 'lobby'), { art, kept } = s, run = kept.game, n = Math.min(14, count(kept.won)); s.pic(art.get('room'), 0, 0, L.sky, { width: 720, height: 1280 }); two = false;
  // Somebody writes, folds the slip over, and is delighted.
  const who = s.pic(art.get('f0-calm'), 0, 372, L.floor, { width: 330, height: 374 }); s.box(0, 130, 720, 218, C.coral, L.floor + 1); const cells: Actor[] = []; for (let i = 0; i < 9; i++) cells.push(s.pic(art.get(i % 2 ? 'cell-b' : 'cell'), (i % 3 - 1) * 112, -216 + (1 - Math.floor(i / 3)) * 112, L.mark, { width: 112, height: 112 }));
  const you = s.pic(art.get('you'), 0, -216, L.body, { width: 96, height: 96 }), slip = s.pic(art.get('slip'), 220, 190, L.air, { width: 106, height: 85 }), boom = s.pic(art.get('boom'), 0, -216, L.body - 1, { width: 190, height: 190 }); s.pic(art.get('they'), 112, -104, L.body, { width: 96, height: 96 }); s.pic(art.get('you'), -112, -328, L.body, { width: 96, height: 96 }); boom.alpha = 0; let t = 0, turned = false;
  s.each((dt) => { t = (t + dt) % 6; const a = Math.min(1, Math.max(0, (t - 1.2) / 0.3)), f = ease(Math.min(1, Math.max(0, (t - 2) / 0.5))), h = t > 3; you.alpha = t < 1.2 ? 0 : t > 5.6 ? (6 - t) / 0.4 : 1; you.scaleX = you.scaleY = 1.4 - 0.4 * a; if (h !== turned) { turned = h; you.setImage(art.get(h ? 'they' : 'you')); who.setImage(art.get(h ? 'f0-glad' : 'f0-calm')); } slip.x = 220 - 220 * f; slip.y = 190 - 406 * f + 60 * Math.sin(f * Math.PI); slip.alpha = h ? 0 : Math.min(1, t * 3); slip.scaleX = t < 2 ? 1 : Math.max(0.05, Math.abs(Math.cos(f * Math.PI))); const b = Math.min(1, Math.max(0, (t - 3) * 3)); boom.alpha = h && t < 4.2 ? Math.min(1, (4.2 - t) * 3) : 0; boom.scaleX = boom.scaleY = 0.4 + 0.6 * easeOut(b); });
  s.sign(0, 104, s.word('title'), s.lang === 'en' ? 104 : s.lang === 'ja' ? 98 : 112, C.sun, L.hud, { line: C.dark, width: 18 }); s.tag(0, -452, s.word('sub'), 26, L.hud, 'dark', 690);
  s.button({ x: kept.won[0] ? -120 : 0, y: -566, w: 440, h: 124, label: s.word(run ? 'goOn' : 'play'), size: 48, kind: 'main', layer: L.hud, tag: 'start', go: () => { if (run) ctx.goto('game'); else if (kept.ask >= 0) ctx.goto('habits'); else if (n < 14 || !kept.won[14]) sit(s, 'house', n); else ctx.goto(kept.ended ? 'wall' : 'end'); } });
  if (kept.won[0]) s.button({ x: 230, y: -566, w: 228, h: 124, label: s.word('hall'), size: 30, layer: L.hud, tag: 'hall', go: () => ctx.goto('hall') }); s.lead('start'); const f = run?.mode === 'pass' ? 100 + run.n : run?.mode === 'duo' ? 14 : run?.n ?? n; s.warm(['f0-glad', 'you', 'they', 'hall', 'pick', 'mine', 'cross', 'book', 'finger', 'bars', `f${f}-calm`, `f${f}-glad`, `f${f}-sour`, 'pip-you', 'pip-they', 'page', ...VOICES.slice(0, n).map((_, i) => `f${i}-calm`)]);
}

function head(s: Scene, text: string, to: string, cakes = true): Actor | null { const go = (): void => s.ctx.goto(to); s.pic(s.art.get('page'), 0, 0, L.sky, { width: 720, height: 1280 }); s.button({ x: -300, y: 578, w: 90, h: 84, icon: s.art.get('left'), iconSize: 48, layer: L.hud, tag: 'back', go: go }); s.sign(-232, 578, text, 56, C.ink, L.hud, { align: 'left' }); s.onBack = go; if (!cakes) return null; s.pic(s.art.get('bun'), 238, 578, L.hud, { width: 74, height: 74 }); return s.text(306, 578, String(s.kept.cakes), 40, C.ink, L.hud); }

export function hall(ctx: Ctx): void {
  const s = new Scene(ctx, 'lobby'), { art, kept } = s, open = count(kept.won); head(s, s.word(two ? 'tables' : 'hall'), 'title'); let lead = ''; const line = new Heap(), name = (i: number): void => { line.clear(); for (const a of s.tag(0, -432, s.line(VOICES[i].name) + (two ? '' : '\n' + s.line(VOICES[i].hello)), 28, L.hud, 'dark', 690)) line.add(a); };
  for (let i = 0; i < 15; i++) {
    const x = (i % 4 - 1.5) * 170, y = 416 - Math.floor(i / 4) * 212, can = i <= open, here = !two && kept.game?.mode === 'house' && kept.game.n === i; if (!can) { s.plate('blue', x, y, 152, 192, 10); s.pic(art.get('lock'), x, y, 11, { width: 60, height: 60 }); continue; } if (!kept.won[i] && !lead) lead = 'w' + i;
    const p = s.plate(here || !kept.won[i] ? 'main' : 'paper', x, y, 152, 192, 10), a = s.pic(art.get(`f${i}-${kept.won[i] ? 'glad' : 'calm'}`), x, y + 4, 11, { width: 146, height: 165 }); if (kept.clean[i]) s.pic(art.get('they'), x + 54, y - 72, 12, { width: 54, height: 54 }); else if (kept.won[i]) s.pic(art.get('tick'), x + 54, y - 72, 12, { width: 50, height: 50 });
    s.spot({ x: x, y: y, w: 156, h: 196, layer: 10, tag: 'w' + i, alive: () => p.alive, big: (k) => { p.scaleX = p.scaleY = a.scaleX = a.scaleY = 1 + 0.05 * k; }, focus: () => name(i), go: () => { hear(ctx, 'tap', { volume: 0.5 }); if (here) ctx.goto('game'); else sit(s, two ? 'duo' : 'house', i); } });
  }
  name(Math.min(14, lead ? +lead.slice(1) : 0)); const all: [string, string, () => void][] = [[s.word(two ? 'alone' : 'duo'), 'duo', () => { two = !two; ctx.goto('hall'); }], [s.word('shelf'), 'shelf', () => ctx.goto('shelf')]]; if (kept.ended) all.push([s.word('passers'), 'wall', () => ctx.goto('wall')]); const w = 690 / all.length; all.forEach(([t, tag, go], i) => s.button({ x: (i - (all.length - 1) / 2) * w, y: -566, w: w - 14, h: 104, label: t, size: 32, layer: L.hud, tag: tag, go: go })); s.lead(lead || 'w0');
}

export function shelf(ctx: Ctx): void {
  const s = new Scene(ctx, 'lobby'), { art, kept } = s, cakes = head(s, s.word('shelf'), 'hall')!, heap = new Heap(), note = new Heap(); const tell = (t: string): void => { note.clear(); for (const a of s.tag(0, -546, t, 29, L.hud, 'dark', 690)) note.add(a); };
  const pay = (n: number): boolean => { if (kept.cakes < n) { hear(ctx, 'nope', { volume: 0.5 }); tell(s.word('few')); return false; } kept.cakes -= n; cakes.setText(String(kept.cakes)); hear(ctx, 'buy', { volume: 0.5 }); return true; };
  const draw = (): void => {
    heap.clear(); TOOL_LIST.forEach((v, i) => { const x = (i - 1) * 226, own = kept.own.includes(v); heap.add(s.plate('paper', x, 366, 208, 230, 10)); heap.add(s.pic(art.get(v), x, 400, 11, { width: 140, height: 140 })); heap.add(s.button({ x: x, y: 226, w: 208, h: 104, kind: own ? 'blue' : 'main', label: s.word(own ? 'have' : 'price', PRICE[v]), note: s.line(TOOLS[v].name), size: 27, layer: 12, tag: 'b-' + v, go: () => { if (!own && pay(PRICE[v])) { kept.own.push(v); kept.tool = v; s.save(); draw(); s.lead('b-' + v); } if (own || kept.own.includes(v)) tell(s.line(TOOLS[v].text)); }, focus: () => tell(s.line(TOOLS[v].text)) })); });
    SETS.forEach((v, i) => { const x = i % 2 ? 172 : -172, y = i < 2 ? -22 : -334, own = kept.sets.includes(i), on = kept.set === i; heap.add(s.plate('paper', x, y + 34, 316, 210, 10)); heap.add(s.pic(art.get('set-' + i), x, y + 50, 11, { width: 138, height: 161 })); heap.add(s.button({ x: x, y: y - 92, w: 316, h: 100, kind: on ? 'main' : own ? 'blue' : 'button', label: s.word(on ? 'used' : own ? 'use' : 'price', SET), note: s.line(v), size: 28, layer: 12, tag: 's' + i, go: () => { if (!own) { if (!pay(SET)) return; kept.sets.push(i); kept.set = i; } else kept.set = on ? -1 : i; s.save(); draw(); s.lead('s' + i); } })); });
  };
  draw(); tell(s.word('shelfIs')); s.lead('b-more');
}

/** Three passers-by an evening; whoever has been read hangs on the wall. */
export function wall(ctx: Ctx): void {
  const s = new Scene(ctx, 'lobby'), { art, kept } = s; if (kept.tonight.length === 0 || kept.tonight.every((n) => kept.wall.includes(n))) { const rest = ctx.random.shuffle(Array.from({ length: PASSERS }, (_, i) => i).filter((i) => !kept.wall.includes(i))); kept.tonight = rest.slice(0, 3); s.save(); }
  head(s, s.word('passers'), 'hall', false); s.text(310, 578, s.word('portraits', kept.wall.length), 34, C.ink, L.hud, { align: 'right' }); if (kept.tonight.length) s.text(0, 490, s.word('tonight'), 32, C.ink, 11); let lead = 'back';
  kept.tonight.forEach((n, i) => { const x = (i - (kept.tonight.length - 1) / 2) * 226, y = 348, done = kept.wall.includes(n), p = s.plate(done ? 'paper' : 'main', x, y, 208, 236, 10), a = s.pic(art.get(`f${100 + n}-${done ? 'glad' : 'calm'}`), x, y + 2, 11, { width: 190, height: 215 }); if (done) { s.pic(art.get('tick'), x + 74, y - 84, 12, { width: 60, height: 60 }); return; } if (lead === 'back') lead = 'n' + i; s.spot({ x: x, y: y, w: 210, h: 240, layer: 10, tag: 'n' + i, alive: () => p.alive, big: (k) => { p.scaleX = p.scaleY = a.scaleX = a.scaleY = 1 + 0.05 * k; }, go: () => { hear(ctx, 'tap', { volume: 0.5 }); if (kept.game?.mode === 'pass' && kept.game.n === n) ctx.goto('game'); else sit(s, 'pass', n); } }); });
  for (let i = 0; i < PASSERS; i++) { const x = (i % 7 - 3) * 98, y = 144 - Math.floor(i / 7) * 110, n = kept.wall[i]; if (n === undefined) s.box(x, y, 84, 96, C.sky, 9, 6).alpha = 0.55; else { s.plate('paper', x, y, 88, 100, 9); s.pic(art.get(`f${100 + n}-calm`), x, y, 10, { width: 84, height: 95 }); } } s.tag(0, -558, s.word('wallIs'), 28, L.hud, 'dark', 690); s.lead(lead);
}
/** The person has lost: now say what he does. */
export function habits(ctx: Ctx): void {
  const s = new Scene(ctx, 'evening'), { art, kept } = s, n = kept.ask; if (n < 0) { ctx.goto('wall'); return; } const me = passer(n), face = s.pic(art.get('page'), 0, 0, L.sky, { width: 720, height: 1280 }) && s.pic(art.get(`f${100 + n}-calm`), -210, 494, 11, { width: 220, height: 249 }); s.sign(126, 500, s.wrapped(s.word('who'), 48, 340), 48, C.ink, 11); let a: Play | null = null, b: Guess | null = null; const heap = new Heap();
  const draw = (): void => {
    heap.clear(); heap.add(s.text(-168, 330, s.word('howPut'), 32, C.ink, 11)); heap.add(s.text(176, 330, s.word('howGuess'), 32, C.ink, 11)); PLAY_LIST.forEach((p, i) => heap.add(s.button({ x: -172, y: 254 - i * 98, w: 330, h: 86, kind: a === p ? 'main' : 'button', label: s.line(PLAYS[p]), size: 29, layer: 11, tag: 'p' + i, go: () => { a = p; draw(); s.lead(b ? 'sure' : 'g0'); } }))); GUESS_LIST.forEach((p, i) => heap.add(s.button({ x: 172, y: 254 - i * 98, w: 330, h: 86, kind: b === p ? 'main' : 'button', label: s.line(GUESSES[p]), size: 29, layer: 11, tag: 'g' + i, go: () => { b = p; draw(); s.lead(a ? 'sure' : 'p0'); } })));
    if (a && b) heap.add(s.button({ x: 0, y: -528, w: 440, h: 120, kind: 'main', label: s.word('sure'), size: 42, layer: 11, tag: 'sure', go: () => { const yes = me.play === a && me.guess === b; kept.ask = -1; if (yes) kept.wall.push(n); s.save(); heap.clear(); face.setImage(art.get(`f${100 + n}-${yes ? 'glad' : 'sour'}`)); hear(ctx, yes ? 'won' : 'lost', { volume: 0.5 }); s.tag(0, 60, s.word(yes ? 'right' : 'wrong'), 38, L.hud, yes ? 'main' : 'paper', 640); if (yes) void s.run(0.4, (k) => { face.scaleX = face.scaleY = 1 + 0.15 * easeBack(k); }); s.button({ x: 0, y: -400, w: 440, h: 120, kind: 'main', label: s.word('back'), size: 42, layer: 11, tag: 'next', go: () => ctx.goto('wall') }); s.lead('next'); } }));
  };
  draw(); s.lead('p0'); s.onBack = () => ctx.goto('title');
}

export async function end(ctx: Ctx): Promise<void> {
  const s = new Scene(ctx, 'lobby'), { art, kept } = s; s.pic(art.get('room'), 0, 0, L.sky, { width: 720, height: 1280 }); const she = s.pic(art.get('f14-calm'), 0, 408, L.floor, { width: 330, height: 374 }); s.box(0, 130, 720, 218, C.coral, L.floor + 1);
  const all = VOICES.slice(0, 14).map((_, i) => { const a = s.pic(art.get(`f${i}-glad`), (i % 5 - 2) * 132 + (i > 9 ? 66 : 0), 96 - Math.floor(i / 5) * 150, 10, { width: 128, height: 145 }); a.alpha = 0; return a; });
  const say = async (i: number): Promise<void> => { const h = new Heap(); for (const a of s.tag(0, -500, s.line(ENDING[i]), 32, L.tip, 'paper', 680)) h.add(a); await new Promise<void>((go) => { let t = 0, on = true; s.spot({ x: 0, y: 0, w: 1400, h: 1700, layer: L.tip, tag: 'talk', alive: () => on, go: () => { if (t > 0.4) { on = false; go(); } } }); s.each((dt) => { t += dt; }, () => on); }); h.clear(); };
  await s.wait(0.8); await say(0); await say(1); for (let i = 0; i < 14; i++) { hear(ctx, 'put', { volume: 0.4, rate: 0.9 + i * 0.03 }); void s.run(0.3, (k) => { all[i].alpha = easeOut(k); all[i].scaleX = all[i].scaleY = 0.7 + 0.3 * easeBack(k); }); await s.wait(0.16); } await say(2); she.setImage(art.get('f14-glad')); kept.ended = true; s.save(); ctx.platform.event('game_over', { won: true }); hear(ctx, 'won', { volume: 0.5 });
  s.sign(0, -366, s.word('end'), 64, C.sun, L.hud, { line: C.dark, width: 14 }); s.tag(0, -500, s.word('after'), 27, L.hud, 'paper', 690); s.button({ x: 0, y: -592, w: 420, h: 84, label: s.word('passers'), size: 38, kind: 'main', layer: L.hud, tag: 'passers', go: () => ctx.goto('wall') }); s.lead('passers');
}
