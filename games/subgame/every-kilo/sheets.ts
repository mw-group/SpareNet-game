// Front page, help, guest book, the six summers, the last page of a summer.
import { C } from './art';
import { fold, type Btn, type Stage } from './kit';
import { ahead, clear, drawHut, lineOf, rect, type Made } from './play';
import { bedsOf, SEASONS, type Work } from './rules';
import { hear, music } from './sounds';
import { load, sceneOf, start, store, wipe, type Saved } from './state';
import { GUESTNAMES, HELP, JOBWORDS, SUMMERS, WORDS } from './words';

const DIM = '#5b7476', cross = (s: Stage, x: number, y: number, go: () => void): Btn => s.button({ x, y, w: 72, h: 66, icon: 'i-back', kind: 'round', id: 'x', go });

export function title(s: Stage): void {
  const { ctx } = s, saved = load(ctx), h = saved.h; music(ctx, 'title', 0.42); ctx.platform.mayLeave(true); s.pic('valley', 0, 0, -40);
  s.sign(s.say('title'), 372, 226, s.lang === 0 ? 118 : s.lang === 1 ? 76 : 112, { layer: 22, fit: 500, color: C.ink }); rect(s, 372, 150, 440, 6, C.orange, 21); s.text(fold(s.say('sub'), 29, 460), 372, 100, 29, { layer: 22, fit: 470 });
  // The hut is painted a moment later, so that the page is there at once.
  let t = 0.05, drawn = false; s.each((dt) => { t -= dt; if (t > 0 || drawn) return; drawn = true; const done: Work[] = h ? h.done : ['butt', 'solar', 'cellar', 'rope', 'privy', 'stove', 'bunk6'], l = drawHut(s, done, -228, -20, 760, -10); for (const a of l) { const y = a.y; void s.run(0.5, (k) => { a.alpha = k; a.y = y - 14 * (1 - k); }); } });
  const go = s.button({ x: 372, y: -14, w: 420, h: 100, label: s.say(h ? 'on' : 'go'), id: 'go', size: 42, go: () => { if (!h) { start(saved, 0); store(ctx, saved); } ctx.goto(sceneOf(saved)); } }); void go;
  s.button({ x: 264, y: -126, w: 204, h: 82, label: s.say('help'), kind: 'quiet', id: 'help', size: 28, go: () => helpSheet(s) }); s.button({ x: 480, y: -126, w: 204, h: 82, label: s.say('book'), kind: 'quiet', id: 'book', size: 28, go: () => bookSheet(s, saved) });
  s.button({ x: 372, y: -222, w: 420, h: 82, label: s.say('summers'), kind: saved.ended ? 'on' : 'quiet', id: 'summers', size: 30, go: () => { if (saved.ended) { summerSheet(s, saved); return; } hear(ctx, 'nope'); note(s, s.say('locked')); } });
  if (h) s.button({ x: 372, y: -308, w: 300, h: 64, label: s.say('fresh'), kind: 'quiet', id: 'fresh', size: 25, go: () => { const o = s.open({ w: 640, h: 400, back: () => o.close() }); s.text(fold(s.say('sure'), 30, 540), 0, 80, 30, { layer: 44 }); s.button({ x: -145, y: -110, w: 260, h: 88, label: s.say('no'), id: 'no', size: 32, go: () => o.close() }); s.button({ x: 145, y: -110, w: 260, h: 88, label: s.say('yes'), kind: 'quiet', id: 'yes', size: 30, go: () => { wipe(saved); store(ctx, saved); ctx.goto('morning'); } }); s.focus('no'); } });
  s.focus('go'); ahead(s, ['c-rice', 'c-gas', 'c-drink', 'ridge']);
}
function note(s: Stage, t: string): void { const l = [s.face('tag', 372, -300, 520, 70, 57), s.text(t, 372, -300, 26, { layer: 58, fit: 490, color: C.white })]; void s.wait(2.6).then(() => l.forEach((a) => a.alive && a.kill())); }

export function helpSheet(s: Stage): void {
  let page = 0; const o = s.open({ w: 1060, h: 620, back: () => o.close() }), made: Made = [], n = HELP.length + 1; s.sign(s.say('help'), 0, 254, 46, { layer: 44, fit: 600 }); cross(s, 470, 250, () => o.close()); const next = s.button({ x: 0, y: -248, w: 260, h: 84, label: `1 / ${n}`, id: 'next', size: 34, go: () => { if (page >= n - 1) { o.close(); return; } page++; draw(); } }), p = (a: string, x: number, y: number, w: number): void => { made.push(s.pic(a, x, y, 45, { w })); };
  const draw = (): void => { clear(made); next.set(`${page + 1} / ${n}`); const h = HELP[page]; if (!h) { made.push(s.text(WORDS.keys[s.lang], 0, 24, 29, { layer: 44 })); return; } made.push(s.text(fold(h[0][s.lang], 31, 500), 220, 24, 31, { layer: 44 })); const X = -290; if (h[1] === 'load') { p('c-rice', X, 60, 190); p('c-gas', X - 90, -90, 150); p('c-drink', X + 90, -90, 150); } if (h[1] === 'slate') { made.push(s.face('slate', X, 24, 320, 200, 44)); [['bowl', '6'], ['cup', '9'], ['flame', '5'], ['beer', '3']].forEach(([a, v], i) => { const x = X - 100 + (i % 2) * 150, y = 70 - Math.floor(i / 2) * 92; p(a, x, y, 64); made.push(s.text(v, x + 58, y, 42, { layer: 46, color: C.white })); }); } if (h[1] === 'sky') { p('sign-cap', X - 90, 100, 170); p('sign-low', X + 90, 100, 170); p('sign-halo', X - 90, -60, 170); p('sign-dew', X + 90, -60, 170); } if (h[1] === 'door') { p('h-butt', X - 210, -90, 780); p('bed', X, -110, 120); p('sky-r', X - 60, 160, 90); } if (h[1] === 'serve') { p('table', X, -10, 260); p('bowl', X - 60, 60, 70); p('bowl', X + 10, 40, 70); p('none', X + 80, 16, 70); } };
  draw(); s.focus('next');
}

/** Everybody writes one line on leaving. The newest first. */
export function bookSheet(s: Stage, saved: Saved): void {
  const o = s.open({ w: 1120, h: 660, back: () => o.close() }), made: Made = [], list = [...saved.book].reverse(), n = Math.max(1, Math.ceil(list.length / 5)); let page = 0; s.sign(s.say('book'), -40, 274, 46, { layer: 44, fit: 600 }); cross(s, 500, 270, () => o.close()); if (list.length) s.text(s.say('bookN', list.length), -40, 226, 26, { layer: 44, color: DIM }); else { s.pic('i-book', 0, 40, 44, { w: 120 }); s.text(s.say('bookNone'), 0, -60, 32, { layer: 44, color: DIM }); }
  const draw = (): void => { clear(made); list.slice(page * 5, page * 5 + 5).forEach((l, i) => { const y = 160 - i * 82, g = l[2] in GUESTNAMES; made.push(s.face(g ? 'on' : 'card', 0, y, 1010, 74, 43), s.text(s.say('day', l[1]), -484, y, 26, { layer: 45, align: 'left', color: DIM, fit: 110 }), s.text(lineOf(l)[s.lang], 60, y + (g ? 13 : 0), 27, { layer: 45, fit: 780 })); if (g) made.push(s.pic('b-' + l[2], -348, y, 45, { w: 68 }), s.text(GUESTNAMES[l[2] as keyof typeof GUESTNAMES][s.lang], 60, y - 19, 25, { layer: 45, color: DIM, fit: 700 })); }); older?.enable(page < n - 1); newer?.enable(page > 0); };
  const older = n > 1 ? s.button({ x: -150, y: -274, w: 260, h: 76, label: s.say('older'), id: 'older', size: 30, go: () => { if (page < n - 1) { page++; hear(s.ctx, 'page'); draw(); } } }) : null, newer = n > 1 ? s.button({ x: 150, y: -274, w: 260, h: 76, label: s.say('newer'), kind: 'quiet', id: 'newer', size: 30, go: () => { if (page > 0) { page--; hear(s.ctx, 'page'); draw(); } } }) : null; draw(); s.focus(older ? 'older' : 'x');
}

export function summerSheet(s: Stage, saved: Saved): void {
  const o = s.open({ w: 1140, h: 640, back: () => o.close() }), pics = ['h-butt', 'sky-c', 'j-steps', 's-child', 'j-screen', 'b-gaku']; s.sign(s.say('choose'), -40, 262, 46, { layer: 44, fit: 700 }); s.text(s.say('chooseSub'), -40, 210, 27, { layer: 44, color: DIM, fit: 860 }); cross(s, 508, 258, () => o.close());
  SEASONS.slice(1).forEach((q, i) => { const x = i < 3 ? -350 + i * 350 : -175 + (i - 3) * 350, y = i < 3 ? 80 : -154, [a, b] = SUMMERS[q.id], best = saved.best[q.id], f = s.face(best ? 'on' : 'card', x, y, 334, 218, 43); s.pic(pics[q.id], x - 118, y + 62, 45, { w: q.id === 3 ? 52 : 74 }); s.text(a[s.lang], x + 40, y + 68, 29, { layer: 45, fit: 216 }); s.text(fold(b[s.lang], 25, 280), x, y - 14, 25, { layer: 45, fit: 306, color: DIM }); if (best) { s.pic('heart', x - 40, y - 84, 45, { w: 32 }); s.text(String(best), x - 14, y - 84, 27, { layer: 45, align: 'left' }); } s.hot({ x, y, w: 334, h: 218, id: 's' + q.id, press: (on) => { f.scaleX = f.scaleY = on ? 0.97 : 1; }, go: () => { hear(s.ctx, 'bell'); start(saved, q.id); store(s.ctx, saved); s.ctx.goto(sceneOf(saved)); } }); }); s.focus('s1');
}

/** The last evening: the hut from the same corner as on the first day, and what the summer was. */
export function end(s: Stage): void {
  const { ctx } = s, saved = load(ctx), h = saved.h!, jobs = SEASONS[h.season].jobs, built = jobs.filter((q) => h.done.includes(q.id)), rep = Math.round(h.rep), good = h.nights.filter((r) => r.guests && r.warm === r.guests && r.drank === r.guests).length; music(ctx, 'title', 0.45); ctx.platform.mayLeave(true); hear(ctx, 'won'); ctx.platform.event('level_end', { level: h.season, rep, built: built.length }); if (!saved.seen.includes('end' + h.season + ':' + h.slept)) { saved.seen = saved.seen.filter((k) => !k.startsWith('end')); saved.seen.push('end' + h.season + ':' + h.slept); store(ctx, saved); if (!h.season) ctx.platform.rank.submit(rep * 1000 + Math.min(999, h.slept)); }
  s.pic('valley', 0, 0, -40); drawHut(s, h.done, -228, -10, 740, -10); s.face('sheet', 390, -4, 460, 656, 20); s.sign(s.say('end'), 390, 254, 46, { layer: 22, fit: 400 }); s.pic('heart', 334, 178, 22, { w: 66 }); s.sign(String(rep), 414, 178, 78, { layer: 22 }); s.text(fold(s.say(rep >= 82 ? 'end3' : rep >= 70 ? 'end2' : 'end1'), 28, 400), 390, 96, 28, { layer: 22, fit: 405 });
  const l = [s.say('endJobs', built.length, jobs.length), s.say('endGuests', h.slept), s.say('endGood', good), s.say('endBest', saved.best[String(h.season)] ?? rep)]; l.forEach((t, i) => { rect(s, 390, 28 - i * 46, 410, 41, i % 2 ? '#e8efe6' : '#e0ebe6', 21, 6); s.text(t, 390, 28 - i * 46, 26, { layer: 22, fit: 390 }); }); const at = (w: Work): number => { const k = h.done.indexOf(w); return k < 0 ? 99 : k; }; if (!h.season && at('bunk6') < at('butt') && bedsOf(h) > 10) s.text(fold(s.say('endFirst'), 25, 400), 390, -166, 25, { layer: 22, fit: 410, color: C.red }); else if (built.length) s.text(fold(built.slice(-2).map((q) => JOBWORDS[q.id][0][s.lang]).join(s.lang ? '、' : ', '), 25, 400), 390, -166, 25, { layer: 22, fit: 410, color: DIM });
  s.button({ x: 390, y: -224, w: 380, h: 76, label: s.say('again'), id: 'again', size: 32, go: () => summerSheet(s, saved) }); s.button({ x: 390, y: -292, w: 240, h: 54, label: s.say('leave'), kind: 'quiet', id: 'leave', size: 25, go: () => ctx.goto('title') }); s.focus('again');
}
