// The title, the diary and its pages, the Lost Property shop, arriving, missing the last tram, and the last door.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C } from './art';
import { EARLY, Heap, L, PATCHES, Scene, TOOL_PRICE } from './common';
import { chapterOf, fresh, replay, together } from './play';
import { clock, TOOLS } from './rules';
import { hear } from './sounds';
import { ease, Stage } from './stage';
import { BACKS, DIARY, DOOR, FAVOURS, FOLK, PLACES, say, WORDS } from './words';

const reached = (s: Scene): number => s.kept.done.filter(Boolean).length, GREY = '#4b4d56';
const walk = (s: Scene, n: number, back = false): void => { s.kept.run = fresh(n === 7 && !back && !s.kept.lesson ? -1 : n, back); s.save(); s.ctx.goto('day'); };
const start = (s: Scene): void => { const n = reached(s); if (s.kept.run?.acts.length) s.ctx.goto('day'); else if (n < 12) walk(s, n); else s.ctx.goto(s.kept.ended ? 'diary' : 'end'); };

export function title(ctx: Ctx): void {
  Stage.back2 = 'undo'; const s = new Scene(ctx, 'seat'), { art, kept } = s, n = reached(s); s.pic(art.get('title'), 0, 0, L.sky); s.pic(art.get('big-umb' + (kept.patch < 0 ? '' : kept.patch)), 150, -92, L.folk, { width: 146, height: 369 }).angle = -7;
  s.sign(0, 442, s.word('title'), s.lang === 'en' ? 92 : 104, C.white, L.hud, { line: C.ink, width: 12 }); s.tag(-104, 40, s.word('sub'), 29, L.hud, 'main', 440);
  const drops = Array.from({ length: 34 }, () => { const a = s.pic(art.get('drop'), -300 + ctx.random.next() * 600, -110 + ctx.random.next() * 540, L.ground, { width: 14, height: 52 }); a.alpha = 0.6; return { a: a, v: 420 + ctx.random.next() * 220 }; }); s.each((dt) => { for (const d of drops) { d.a.y -= d.v * dt; d.a.x -= d.v * dt * 0.16; if (d.a.y < -110) { d.a.y = 430; d.a.x = -240 + ctx.random.next() * 540; } } });
  s.button({ x: 0, y: -404, w: 460, h: 118, label: s.word(kept.run?.acts.length ? 'goOn' : 'play'), size: 46, kind: 'main', layer: L.hud, tag: 'start', go: () => start(s) }); if (n) { s.button({ x: -120, y: -524, w: 220, h: 92, label: s.word('diary'), size: 34, layer: L.hud, tag: 'diary', go: () => ctx.goto('diary') }); s.button({ x: 120, y: -524, w: 220, h: 92, label: s.word('shop'), icon: art.get('spool'), size: 30, layer: L.hud, tag: 'shop', go: () => ctx.goto('shop') }); } s.lead('start');
  s.warm(['town-' + Math.min(11, n), 'title', 'porch', 'page']);
}

function head(s: Scene, text: string, go: () => void, thread = true): Actor | null { s.pic(s.art.get('page'), 0, 0, L.sky); s.button({ x: -290, y: 572, w: 84, h: 78, icon: s.art.get('left'), iconSize: 44, layer: L.hud, tag: 'back', go: go }); s.sign(-226, 572, text, 56, C.ink, L.hud, { align: 'left' }); s.onBack = go; if (!thread) return null; s.pic(s.art.get('spool'), 222, 572, L.hud, { width: 62, height: 62 }); return s.text(282, 572, String(s.kept.thread), 40, C.ink, L.hud); }

export function diary(ctx: Ctx): void {
  const s = new Scene(ctx, 'seat'), { art, kept } = s, n = reached(s); head(s, s.word('diary'), () => ctx.goto('title')); let lead = 'd' + Math.min(11, n);
  for (let i = 0; i < 12; i++) {
    const x = i % 2 ? 164 : -156, y = 434 - Math.floor(i / 2) * 160, can = i <= n; if (!can) { s.plate('soft', x, y, 304, 142, L.hud).alpha = 0.6; s.pic(art.get('lock'), x, y, L.hud + 1, { width: 52, height: 52 }); continue; }
    s.button({ x: x, y: y, w: 304, h: 142, kind: i === n ? 'main' : 'paper', layer: L.hud, tag: 'd' + i, go: () => { kept.page = i; s.save(); ctx.goto('leaf'); } }); s.text(x, y + 42, s.word('day', i + 1), 25, GREY, L.hud + 2); s.text(x, y + 6, s.line(PLACES[i]), s.lang === 'en' ? 28 : 32, C.ink, L.hud + 2);
    const marks: [string, boolean][] = [['tick', !!kept.done[i]], ...(chapterOf(i, false).favour >= 0 ? [['heart', !!kept.fav[i]] as [string, boolean]] : []), ['stamp', !!kept.stamp[i]], ...(kept.ended ? [['back', !!kept.back[i]] as [string, boolean]] : [])]; marks.forEach(([m, on], k) => { s.pic(art.get(m), x + (k - (marks.length - 1) / 2) * 56, y - 42, L.hud + 2, { width: 42, height: 42 }).alpha = on ? 1 : 0.18; });
  }
  s.button({ x: 0, y: -540, w: 420, h: 92, label: s.word('shop'), icon: art.get('spool'), size: 34, layer: L.hud, tag: 'shop', go: () => ctx.goto('shop') }); s.lead(lead); lead = '';
}

export function leaf(ctx: Ctx): void {
  const s = new Scene(ctx, 'seat'), { art, kept } = s, n = kept.page, c = chapterOf(n, false); head(s, s.word('day', n + 1), () => ctx.goto('diary'), false); s.text(0, 478, s.line(PLACES[n]), 40, C.ink, L.hud); let y = 418;
  const para = (t: string, color = C.ink): void => { const w = s.wrapped(t, 29, 570), h = w.split('\n').length * 29 * 1.36; s.text(-286, y - h / 2, w, 29, color, L.hud, { align: 'left' }); y -= h + 24; };
  para(kept.done[n] ? s.line(DIARY[n]) : s.word('unwritten'), kept.done[n] ? C.ink : GREY); if (kept.stamp[n]) { s.pic(art.get('stamp'), 262, 470, L.hud + 1, { width: 92, height: 92 }).angle = 9; }
  if (c.favour >= 0) { const who = c.walkers[c.favour].who, f = FAVOURS[n]!; s.pic(art.get('big-' + who), -226, y - 74, L.hud, { width: 132, height: 132 }); const w = s.wrapped(kept.fav[n] ? s.line(f) : s.word('favour', s.line(FOLK[who][0])), 27, 420); s.text(-146, y - 74, w, 27, kept.fav[n] ? C.ink : GREY, L.hud, { align: 'left' }); y -= Math.max(160, w.split('\n').length * 37 + 24); }
  if (kept.ended) { s.text(-286, y - 14, s.word('sheHeld'), 25, GREY, L.hud, { align: 'left' }); y -= 40; para(kept.back[n] ? s.line(BACKS[n]) : s.word('unwritten'), kept.back[n] ? C.ink : GREY); }
  if (kept.done[n]) s.text(0, -392, kept.stamp[n] ? s.word('stamp', clock(EARLY[n])) : s.word('couldBe', clock(EARLY[n])), 27, GREY, L.hud);
  s.button({ x: 0, y: -462, w: 520, h: 96, kind: 'main', label: s.word('go'), size: 36, layer: L.hud, tag: 'go', go: () => walk(s, n) }); if (kept.ended) s.button({ x: 0, y: -560, w: 520, h: 84, label: s.word('goBack'), icon: art.get('back'), size: 31, layer: L.hud, tag: 'goBack', go: () => walk(s, n, true) }); s.lead('go');
}

export function shop(ctx: Ctx): void {
  const s = new Scene(ctx, 'seat'), { art, kept } = s, purse = head(s, s.word('shop'), () => ctx.goto('title'))!, heap = new Heap(), note = new Heap();
  const tell = (t: string): void => { note.clear(); const w = s.wrapped(t, 28, 560); note.add(s.text(0, 474, w, 28, GREY, L.hud)); };
  const pay = (n: number): boolean => { if (kept.thread < n) { hear(ctx, 'nope', { volume: 0.5 }); tell(s.word('few')); return false; } kept.thread -= n; purse.setText(String(kept.thread)); hear(ctx, 'sew', { volume: 0.6 }); return true; };
  const draw = (): void => {
    heap.clear(); TOOLS.forEach((t, i) => { const y = 344 - i * 158, own = kept.tools.includes(t); heap.add(s.plate('main', 0, y, 620, 144, L.hud)); heap.add(s.pic(art.get(t), -244, y, L.hud + 1, { width: 96, height: 96 })); heap.add(s.text(-186, y + 40, s.word(t), 32, C.ink, L.hud + 1, { align: 'left' })); heap.add(s.text(-186, y - 24, s.wrapped(s.word(t === 'bell' ? 'bellIs' : t === 'cord' ? 'cordIs' : 'waxIs'), 25, 330), 25, GREY, L.hud + 1, { align: 'left' })); if (own) heap.add(s.text(230, y, s.word('owned'), 27, GREY, L.hud + 1)); else heap.add(s.button({ x: 230, y: y, w: 128, h: 84, label: String(TOOL_PRICE), icon: art.get('spool'), iconSize: 50, size: 34, layer: L.hud + 2, tag: 'b-' + t, go: () => { if (!pay(TOOL_PRICE)) return; kept.tools.push(t); s.save(); tell(s.word('sewn')); draw(); s.lead('b-' + t); } })); });
    heap.add(s.text(0, -84, s.word('patches'), 30, C.ink, L.hud)); for (let i = 0; i < PATCHES; i++) { const x = i < 4 ? (i - 1.5) * 152 : (i - 5) * 152, y = i < 4 ? -190 : -390, own = kept.patches.includes(i), on = kept.patch === i; heap.add(s.pic(art.get('patch-' + i), x, y + 20, L.hud, { width: 104, height: 104 })); heap.add(s.button({ x: x, y: y - 66, w: 138, h: 60, kind: on ? 'main' : 'button', label: own ? s.word(on ? 'worn' : 'put') : '1', icon: own ? undefined : art.get('spool'), iconSize: 38, size: 26, layer: L.hud + 1, tag: 'p' + i, go: () => { if (!own) { if (!pay(1)) return; kept.patches.push(i); tell(s.word('sewn')); } kept.patch = on ? -1 : i; s.save(); draw(); s.lead('p' + i); } })); }
  };
  tell(s.word('shopIs')); draw(); s.button({ x: 0, y: -556, w: 400, h: 84, label: s.word(reached(s) < 12 ? 'play' : 'diary'), size: 32, kind: 'main', layer: L.hud, tag: 'on', go: () => start(s) }); s.lead('on');
}

/** Hung on the handle of a door. */
export function arrive(ctx: Ctx): void {
  const s = new Scene(ctx, 'seat'), { art, kept } = s, r = kept.run; if (!r) { ctx.goto('title'); return; } const n = r.n, all = replay(r), last = all[all.length - 1], t = last.t - 1, tools = r.acts.some((a) => a.tool), rain = together(r) > 1, first = n >= 0 && (r.back ? !kept.back[n] : !kept.done[n]); let gain = 0, friend = false, mark = false;
  if (n < 0) kept.lesson = true; else if (r.back) kept.back[n] = true; else { if (first) { kept.done[n] = true; gain++; } if (rain && !tools && !kept.fav[n]) { kept.fav[n] = true; friend = true; gain++; } if (!tools && t === EARLY[n]) { mark = !kept.stamp[n]; kept.stamp[n] = true; } } kept.thread += gain; kept.page = Math.max(0, n); kept.run = null; s.save(); ctx.platform.event('level_end', { level: n + 1, won: true, back: r.back });
  s.pic(art.get('porch'), 0, 0, L.sky); const u = s.pic(art.get('umb' + (kept.patch < 0 ? '' : kept.patch)), 34, -2, L.folk, { width: 86, height: 184 }); s.each(() => { u.angle = 4 * Math.sin(ctx.time.now * 1.6) * Math.exp(-(ctx.time.now % 1e6) * 0.02); }); hear(ctx, 'home', { volume: 0.5 });
  s.sign(0, 560, s.word('arrived', clock(t)), 74, C.ink, L.hud); s.tag(0, 470, s.word('hung'), 28, L.hud, 'paper', 640); let y = -118;
  const panel = (text: string, face?: string, tone = 'paper'): void => { const w = s.wrapped(text, 27, face ? 480 : 610), h = Math.max(face ? 132 : 0, w.split('\n').length * 27 * 1.36 + 32); s.plate(tone, 0, y - h / 2, 680, h, L.hud); if (face) s.pic(art.get(face), -262, y - h / 2, L.hud + 1, { width: 122, height: 122 }); s.text(face ? -188 : -308, y - h / 2, w, 27, C.ink, L.hud + 2, { align: 'left' }); y -= h + 10; };
  if (n >= 0) { if (r.back) panel(s.line(BACKS[n]), 'big-' + ['apprentice', 'dyer', 'boots', 'fish', 'patient', 'boatman', 'boots2', 'singer', 'couple', 'mover', 'boots3', 'boots3'][n]); else { if (first || !friend) panel(s.line(DIARY[n])); if (friend) panel(s.line(FAVOURS[n]!), 'big-' + chapterOf(n, false).walkers[chapterOf(n, false).favour].who, 'main'); else if (rain && tools && !kept.fav[n]) panel(s.word('withTool')); } }
  if (gain) { s.pic(art.get('spool'), -276, 366, L.hud + 1, { width: 74, height: 74 }); s.text(-276, 306, '+' + gain, 34, C.ink, L.hud + 1); } if (mark) { const a = s.pic(art.get('stamp'), 266, 356, L.hud + 1, { width: 120, height: 120 }); a.angle = 9; a.alpha = 0; void s.run(0.25, (k) => { a.alpha = k; a.scaleX = a.scaleY = 1.5 - 0.5 * ease(k); }, 0.8).then(() => hear(ctx, 'stamp', { volume: 0.5 })); } if (n >= 0 && !r.back && !tools && t > EARLY[n] && !first) s.tag(0, 396, s.word('couldBe', clock(EARLY[n])), 26, L.hud, 'paper', 420);
  const next = n < 0 ? () => walk(s, 7) : n === 11 && !kept.ended ? () => ctx.goto('end') : first && !r.back ? () => walk(s, reached(s)) : () => ctx.goto('diary'), small = n >= 0 && !(n === 11 && !kept.ended); s.button({ x: small ? 150 : 0, y: -566, w: 380, h: 104, kind: 'main', label: s.word(n === 11 && !kept.ended ? 'opens' : first && !r.back || n < 0 ? 'next' : 'diary'), size: 38, layer: L.hud, tag: 'next', go: next }); if (small) { const buy = kept.tools.length < 3 && kept.thread >= TOOL_PRICE; s.button({ x: -196, y: -566, w: 292, h: 104, label: s.word(buy ? 'shop' : 'again'), icon: buy ? art.get('spool') : undefined, size: 28, layer: L.hud, tag: buy ? 'shop' : 'again', go: () => buy ? ctx.goto('shop') : walk(s, n, r.back) }); }
  s.lead('next'); s.onBack = () => ctx.goto('title'); if (n < 11) s.warm(['town-' + (n + 1)]);
}

export function lost(ctx: Ctx): void {
  const s = new Scene(ctx, 'seat'), { art, kept } = s, r = kept.run; if (!r) { ctx.goto('title'); return; } ctx.platform.event('level_end', { level: r.n + 1, won: false }); s.pic(art.get('title'), 0, 0, L.sky); s.pic(art.get('big-umb' + (kept.patch < 0 ? '' : kept.patch)), 0, -84, L.folk, { width: 146, height: 369 }).angle = -5; s.sign(0, 470, s.word('lastGone'), 64, C.white, L.hud, { line: C.ink, width: 10 }); s.tag(0, 268, s.word('lost'), 32, L.hud, 'main', 600);
  s.button({ x: 0, y: -400, w: 500, h: 108, kind: 'main', label: s.word('undo'), icon: art.get('back'), size: 36, layer: L.hud, tag: 'undo', go: () => { r.acts.pop(); s.save(); ctx.goto('day'); } }); s.button({ x: 0, y: -520, w: 500, h: 92, label: s.word('morning'), size: 34, layer: L.hud, tag: 'morning', go: () => { kept.run = fresh(r.n, r.back); s.save(); ctx.goto('day'); } }); s.lead('undo'); s.onBack = () => ctx.goto('title');
}

/** Two silent seconds, then the door. */
export async function end(ctx: Ctx): Promise<void> {
  const s = new Scene(ctx, ''), { art, kept } = s, shut = s.pic(art.get('porch'), 0, 0, L.sky + 1), wide = s.pic(art.get('home'), 0, 0, L.sky), man = s.pic(art.get('grown'), 0, -70, L.folk, { width: 330, height: 420 }), u = s.pic(art.get('umb' + (kept.patch < 0 ? '' : kept.patch)), 34, -2, L.folk + 2, { width: 86, height: 184 }); man.visible = false; void wide; const firstTime = !kept.ended; s.onBack = () => undefined; ctx.audio.music(null, { fade: 0.6 }); await s.wait(2.4);
  hear(ctx, 'door', { volume: 0.6 }); man.visible = true; man.alpha = 0; await s.run(0.9, (k) => { shut.alpha = 1 - k; man.alpha = k; u.x = 34 + 64 * ease(k); u.y = -2 - 60 * ease(k); }); let tap: (() => void) | null = null, on = false; s.spot({ x: 0, y: 0, w: 1400, h: 1700, layer: 1, tag: 'talk', alive: () => !on, go: () => { const f = tap; tap = null; f?.(); } });
  for (const [who, l] of DOOR) { const h = new Heap(); for (const a of s.tag(who === 'him' ? 0 : 60, who === 'him' ? 330 : -330, s.line(l), 40, L.hud, who === 'him' ? 'main' : 'paper', 620)) h.add(a); await Promise.race([new Promise<void>((ok) => { tap = ok; }), s.wait(4.5)]); h.clear(); }
  on = true; kept.ended = true; s.save(); if (firstTime) ctx.platform.event('game_over', { won: true }); s.play('seat'); hear(ctx, 'home', { volume: 0.5 }); s.sign(0, 500, say(WORDS.twelve, s.lang), 62, C.ink, L.hud); s.tag(0, -390, s.word('after'), 28, L.hud, 'paper', 660); s.button({ x: 0, y: -530, w: 460, h: 104, kind: 'main', label: s.word('backwards'), size: 38, layer: L.hud, tag: 'diary', go: () => ctx.goto('diary') }); s.lead('diary'); s.onBack = () => ctx.goto('title');
}
