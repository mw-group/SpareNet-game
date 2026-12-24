// Front page and the sheets: what a month brought, menu, help, empty houses, the concert at the end.
import { fold, wide, type Btn, type Stage } from './kit';
import { account, at, PUZZLES, solve, dice, type Account, type Hour, type House, type Plan } from './rules';
import { hear, music, quiet } from './sounds';
import { load, nextMonth, open, store, undo, type Case, type Mode, type Outcome, type Saved } from './state';
import { bar, BAR, HouseView } from './view';
import { HELP, LETTER, NAMES } from './words';

const SOFT = '#5a6480', RED = '#c23a2e', GREEN = '#2f7f78';

export function title(s: Stage): void {
  const { ctx } = s, saved = load(ctx); music(ctx, 'lobby', 0.42); s.pic('sky-2', 0, 0, -40); s.pic('ground', 0, -330, -5);
  // A little house that lives behind the name
  const h: House = { cols: 3, floors: 3 }, who = ['porter', 'girl', 'twins', 'cello', 'parrot', 'couple', 'voice', 'cricket', 'nurse'].map(at), c = open(saved, { kind: 'a' }), plan: Plan = solve(h, c.people, who, 9000, dice(12)).plan, v = new HouseView(s, h, c.people, { bottom: -166, room: 462, width: 640 });
  v.show(plan, { rugs: [], shelves: [] }, 2, account(h, c.people, plan).heard.filter((x) => !x.grudge)); s.each((dt) => v.tick(dt));
  const rows = s.say('title').split('\n'), size = rows.length > 1 ? 104 : s.lang === 1 ? 92 : 148; rows.forEach((r, i) => s.sign(r, 0, 566 - i * 98 - (rows.length > 1 ? 0 : 44), size, { layer: 40, color: '#fffaf0', outline: { color: '#c23a2e', width: 12 } }));
  const done = saved.a.done;
  s.button({ x: done ? -174 : 0, y: -356, w: done ? 336 : 440, h: 124, label: done ? s.say('house1') : s.say('go'), id: 'go', size: done ? 38 : 56, go: () => ctx.goto('house', { kind: 'a' }) });
  if (done) { s.button({ x: 174, y: -356, w: 336, h: 124, label: s.say('house2'), kind: 'sea', id: 'court', size: 34, go: () => ctx.goto('house', { kind: 'b' }) }); s.button({ x: 0, y: -478, w: 440, h: 92, label: s.say('puzzles'), kind: 'on', id: 'puzzles', size: 36, go: () => puzzleSheet(s) }); }
  s.button({ x: 0, y: done ? -584 : -484, w: 320, h: 86, label: s.say('help'), kind: 'quiet', id: 'help', size: 34, go: () => helpSheet(s) });
  if (!done) { s.face('tag', 0, -586, 560, 92, 38); s.text(s.say('sub'), 0, -586, 27, { layer: 40, color: '#ffe9b8' }); } s.focus('go');
}
export function helpSheet(s: Stage): void {
  const o = s.open({ w: 690, h: 1110, back: () => o.close() }); s.sign(s.say('help'), 0, 484, 50, { layer: 43 });
  HELP.forEach((l, i) => { const y = 352 - i * 170; s.face('card', 0, y, 630, 156, 2); s.pic(l.pic, -250, y, 43, { w: l.pic === 'arc-bad' ? 60 : l.pic === 'bean' ? 62 : 88 }); s.text(fold(l.w[s.lang], 27, 450), -186, y, 27, { align: 'left', layer: 43 }); });
  s.button({ x: 0, y: -484, w: 320, h: 92, label: s.say('close'), id: 'close', size: 38, go: () => o.close() }); s.focus('close');
}
export function menuSheet(s: Stage, saved: Saved, mode: Mode): void {
  const { ctx } = s, home = mode.kind === 'a' ? saved.a : mode.kind === 'b' ? saved.b : null, can = !!home?.prev, o = s.open({ w: 580, h: can ? 690 : 570, back: () => shut() }), shut = (): void => { ctx.platform.mayLeave(false); o.close(); }; ctx.platform.mayLeave(true);
  const l: [string, () => void, string][] = [['resume', shut, 'main'], ['help', () => helpSheet(s), 'quiet'], ...(can ? [['undo', () => sure(), 'quiet'] as [string, () => void, string]] : []), ['back', () => ctx.goto('title'), 'quiet']], top = can ? 262 : 206; s.sign(s.say('menu'), 0, top, 48, { layer: 43 });
  l.forEach(([w, f, k], i) => s.button({ x: 0, y: top - 114 - i * 122, w: 460, h: 102, label: s.say(w), kind: k, id: w, size: 38, go: f })); s.focus('resume');
  const sure = (): void => { const q = s.open({ w: 600, h: 400, back: () => q.close() }); s.text(fold(s.say('undoSure'), 32, 500), 0, 90, 32, { layer: 43 }); s.button({ x: -140, y: -100, w: 250, h: 96, label: s.say('no'), kind: 'quiet', id: 'no', size: 36, go: () => q.close() }); s.button({ x: 140, y: -100, w: 250, h: 96, label: s.say('yes'), id: 'yes', size: 36, go: () => { undo(saved, mode); store(ctx, saved); ctx.goto('house', mode); } }); s.focus('no'); };
}

/** The end of a month: rent through the door, and what was written on the slips. */
export function result(s: Stage, saved: Saved, c: Case, o: Outcome): void {
  const { ctx } = s, h = c.home!, name = (p: number): string => NAMES[c.people[p].id][s.lang], { acc } = o, bad = c.month.people.filter((p) => acc.each[p].grudge).sort((a, b) => acc.each[b].grudge - acc.each[a].grudge), letter = !o.ok && h.tries > 1 && acc.each[o.worst].grudge > 0; let y = 0;
  ctx.platform.event('level_end', { level: h.month, won: o.ok, grudge: acc.grudge }); const rank = (saved.a.month - 1) * 100 + saved.a.moons.length * 30 + (saved.b ? (saved.b.month - 1) * 100 + saved.b.moons.length * 30 : 0) + Object.keys(saved.best).length * 50; ctx.platform.rank.submit(rank);
  const stay = (): void => ctx.goto('house', c.mode); s.open({ w: 690, h: 1120, back: stay }); hear(ctx, o.ok ? 'pass' : 'fail');
  s.text(s.say('month', h.month), 0, 500, 28, { layer: 43, color: SOFT }); s.sign(fold(s.say(acc.grudge === 0 ? 'zero' : o.ok ? 'passed' : 'failed'), 44, 590), 0, 436, 44, { layer: 43, color: o.ok ? GREEN : RED });
  // Beans and money
  s.face('card', 0, 332, 620, 92, 2); s.pic(o.ok ? 'bean' : 'bean-bad', -272, 332, 43, { w: 46 }); s.sign(s.say('of', acc.grudge, c.month.limit), -240, 332, 40, { align: 'left', layer: 43, color: o.ok ? undefined : RED });
  s.pic('i-coin', -20, 332, 43, { w: 52 }); const sum = s.text('+999', 14, 332, 38, { align: 'left', layer: 43 }); void s.run(0.8, (k) => sum.setText('+' + Math.round(acc.rent * k))); if (o.moves) s.text(`${s.say('movers', o.moves)}　−${o.fee}`, 126, 332, 27, { align: 'left', layer: 43, color: SOFT, fit: 180 }); hear(ctx, 'coin');
  y = 268;
  const line = (pic: string, t: string, color?: string, tall = 84): void => { y -= tall / 2; s.face('note', 0, y, 620, tall - 8, 2); s.pic(pic, -264, y, 43, { w: 68 }); s.text(fold(t, 27, 500), -218, y, 27, { align: 'left', layer: 43, color }); y -= tall / 2 + 6; };
  if (o.moon) { line('moon', s.say('moon'), GREEN); hear(ctx, 'moon'); }
  for (const p of o.treats.slice(0, 2)) line('h-' + c.people[p].id, s.say('treat', name(p)), GREEN);
  if (letter) { const t = `${s.say('letter')}\n${LETTER[c.people[o.worst].id][s.lang]}`; line('h-' + c.people[o.worst].id, t.replace('\n', '：'), undefined, 60 + 34 * Math.ceil((wide(t) * 27) / 480)); }
  for (const p of bad.slice(0, letter ? 3 : 4)) { if (letter && p === o.worst) continue; if (y < -190) break; const x = acc.heard.filter((q) => q.to === p && q.grudge).sort((a, b) => b.grudge - a.grudge)[0]; line('h-' + c.people[p].id, `${name(p)}　${s.say('h' + x.hour)}\n${s.say(x.how === 'woken' ? 'wokenBy' : 'loudBy', name(x.from))}`, undefined, 92); }
  // A calm month still has something to tell: who enjoyed whom.
  const glad = acc.heard.filter((q) => q.how === 'like').sort((a, b) => b.loud - a.loud), told = new Set<number>(); for (const q of glad) { if (y < -120 || told.size > 2) break; if (told.has(q.to) || told.has(q.from)) continue; told.add(q.to); line('h-' + c.people[q.to].id, `${name(q.to)}　${s.say('h' + q.hour)}\n${s.say('likeBy', name(q.from))}`, GREEN, 92); }
  // On
  const end = h.month >= c.last, need = c.month.build - h.coins;
  if (h.passed && end) { s.button({ x: 0, y: -350, w: 480, h: 116, label: s.say('next').length && c.mode.kind === 'a' ? s.say('finale') : s.say('back'), id: 'on', size: 38, go: () => { const first = !h.done; h.done = true; store(ctx, saved); if (c.mode.kind === 'a' || first) ctx.goto('finale', c.mode); else ctx.goto('title'); } }); }
  else if (h.passed && need > 0) s.text(fold(s.say('save', need), 29, 580), 0, -340, 29, { layer: 43, color: RED });
  else if (h.passed) s.button({ x: 0, y: -350, w: 480, h: 116, label: c.month.build ? s.say('build', c.month.build) : s.say('next'), id: 'on', size: 40, go: () => { nextMonth(c); store(ctx, saved); hear(ctx, 'build'); ctx.goto('house', c.mode); } });
  s.button({ x: 0, y: -478, w: 400, h: 94, label: s.say('again'), kind: h.passed && need <= 0 ? 'quiet' : 'main', id: 'again', size: 36, go: stay }); s.focus(h.passed && (end || need <= 0) ? 'on' : 'again');
}

export function solvedSheet(s: Stage, saved: Saved, c: Case, acc: Account, go: () => void): void {
  const { ctx } = s, id = (c.mode as { id: string }).id, ok = acc.grudge === 0, was = saved.best[id]; if (ok) { saved.best[id] = Math.max(was ?? 0, acc.likes); if (id === 'n' + saved.number) saved.number++; store(ctx, saved); }
  ctx.platform.event('level_end', { level: id, won: ok }); hear(ctx, ok ? 'moon' : 'fail'); const o = s.open({ w: 640, h: 560, back: () => { o.close(); go(); } }); s.pic(ok ? 'moon' : 'bean-bad', 0, 180, 43, { w: ok ? 110 : 76 }); s.sign(fold(ok ? s.say('solved') : s.say('notYet', acc.grudge), 40, 540), 0, 70, 40, { layer: 43, color: ok ? GREEN : RED }); if (ok) s.text(s.say('most', acc.likes, saved.best[id]), 0, -10, 30, { layer: 43 });
  s.button({ x: 0, y: -100, w: 420, h: 100, label: s.say(ok ? 'puzzles' : 'again'), id: 'on', size: 38, go: () => { if (ok) ctx.goto('title', 'puzzles'); else { o.close(); go(); } } }); if (ok) s.button({ x: 0, y: -210, w: 340, h: 84, label: s.say('again'), kind: 'quiet', id: 'again', size: 34, go: () => { o.close(); go(); } }); s.focus('on');
}

export function puzzleSheet(s: Stage): void {
  const { ctx } = s, saved = load(ctx), o = s.open({ w: 690, h: 1180, back: () => o.close() }); s.sign(s.say('puzzles'), 0, 520, 48, { layer: 43 }); s.text(s.say('pz'), 0, 464, 26, { layer: 43, color: SOFT, fit: 620 });
  PUZZLES.forEach((p, i) => { const x = i % 2 ? 160 : -160, y = 368 - Math.floor(i / 2) * 128, b = saved.best[p.id]; s.button({ x, y, w: 306, h: 112, kind: b === undefined ? 'quiet' : 'on', id: p.id, go: () => ctx.goto('house', { kind: 'p', id: p.id }) }); s.sign(s.say('p_' + p.id), x - (b === undefined ? 0 : 24), y + 22, 31, { layer: 44, fit: 230 }); s.text(`${p.house.floors} × ${p.house.cols}　${p.who.length}`, x - (b === undefined ? 0 : 24), y - 22, 26, { layer: 44, color: SOFT }); if (b !== undefined) { s.pic('moon', x + 112, y + 12, 44, { w: 50 }); s.pic('flower', x + 98, y - 28, 44, { w: 26 }); s.text(String(b), x + 124, y - 28, 25, { layer: 44 }); } });
  // House numbers without end
  let n = saved.number; const row: Btn[] = []; s.face('card', 0, -290, 630, 330, 2); s.sign(s.say('number'), 0, -164, 38, { layer: 43 }); s.text(fold(s.say('numberSub'), 25, 580), 0, -208, 25, { layer: 43, color: SOFT }); const big = s.sign('00000', 0, -286, 76, { layer: 43 }), moon = s.pic('moon', 118, -286, 43, { w: 54 });
  const up = (): void => { big.setText(String(n)); moon.visible = saved.best['n' + n] !== undefined; }; ([[-10, -254, 'i-left', '10'], [-1, -160, 'i-left', ''], [1, 186, 'i-right', ''], [10, 270, 'i-right', '10']] as [number, number, string, string][]).forEach(([d, x, icon, t]) => { row.push(s.button({ x, y: -286, w: 82, h: 92, icon, kind: 'round', id: 'n' + d, size: t ? 34 : 50, go: () => { n = Math.max(1, Math.min(9999, n + d)); up(); } })); if (t) s.text(t, x, -314, 24, { layer: 45 }); }); up();
  s.button({ x: 0, y: -394, w: 360, h: 96, label: s.say('openIt'), id: 'open', size: 40, go: () => ctx.goto('house', { kind: 'p', id: 'n' + n }) });
  s.button({ x: 0, y: -520, w: 300, h: 84, label: s.say('close'), kind: 'quiet', id: 'close', size: 34, go: () => o.close() }); s.focus('open');
}

/** Everybody has a room. One evening, listened to for its own sake. */
export function finale(s: Stage, data: unknown): void {
  const { ctx } = s, saved = load(ctx), c = open(saved, (data ?? { kind: 'a' }) as Mode), acc = account(c.month.house, c.people, c.plan, c.fit, c.month.feast); quiet(ctx); ctx.platform.event('level_end', { level: 'finale', won: true });
  const skies = [2, 3].map((h, i) => s.pic('sky-' + h, 0, 0, -40 + i, { alpha: i ? 0 : 1 })); s.pic('ground', 0, -470, -5); const v = new HouseView(s, c.month.house, c.people, { bottom: -302, room: 640, width: 680 }); let hour: Hour = 2, next = 0.4, n = 0, over = false; const lit = (): void => v.show(c.plan, c.fit, hour, acc.heard.filter((x) => !x.grudge), { treats: c.home!.treats }); lit();
  s.each((dt) => { v.tick(dt); next -= dt; if (next <= 0 && !over) { next += BAR; if (n === 6) { hour = 3; lit(); void s.run(2.5, (k) => { skies[1].alpha = k; }); } if (n < 8) bar(s, c.people, Object.values(c.plan), hour); else { over = true; music(ctx, 'lobby', 0.4); } n++; } });
  s.face('tag', 0, 556, 660, 130, 38); s.sign(s.say('finale'), 0, 580, 46, { layer: 40, color: '#fffaf0', fit: 610 }); s.text(s.say('finaleSub'), 0, 526, 29, { layer: 40, color: '#ffe9b8' });
  s.face('note', 0, -440, 660, 110, 38); s.text(fold(s.say('open2'), 29, 600), 0, -440, 29, { layer: 40 }); s.button({ x: 0, y: -566, w: 380, h: 104, label: s.say('back'), id: 'on', size: 38, go: () => ctx.goto('title') }); s.focus('on'); void BAR;
}
