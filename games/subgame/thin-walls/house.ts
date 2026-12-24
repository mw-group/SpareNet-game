// The page with the house: people are put into rooms, an hour can be looked at, the sun lets them live a month.
import type { Actor } from '../../../engine/api/core';
import { back, fold, type Btn, type Hot, type Stage } from './kit';
import { CHANGES, isRoom, PRICE, rooms, type Hour, type Kind } from './rules';
import { menuSheet, result, solvedSheet } from './sheets';
import { hear, music, quiet } from './sounds';
import { books, hasRug, hasShelf, load, month, moved, open, putIn, store, tip, waiting, walls, type Case, type Mode } from './state';
import { bar, BAR, HouseView } from './view';
import { HELLO, KINDS, NAMES, WARN } from './words';

const GROUND = -262, PAPER = '#fffaf0', RED = '#c23a2e';
export function house(s: Stage, data: unknown): void {
  const { ctx } = s, mode = (data ?? { kind: 'a' }) as Mode, saved = load(ctx), c: Case = open(saved, mode), { home } = c, people = c.people, H = c.month.house; store(ctx, saved); music(ctx, 'lobby', 0.3);
  const name = (p: number): string => NAMES[people[p].id][s.lang], L = (w: [string, string, string]): string => w[s.lang];
  // ── Street, house
  const skies = [0, 1, 2, 3].map((h) => s.pic('sky-' + h, 0, 0, -40 + h * 0.1, { alpha: h === 2 ? 1 : 0 })); s.pic('ground', 0, -430, -5);
  const view = new HouseView(s, H, people, { bottom: GROUND, room: 700, width: 680 });
  let hour: Hour = 2, sel = -1, drag = -1, tool: 'rug' | 'shelf' | null = null, living = false; let acc = books(c);
  // ── Top
  s.button({ x: -308, y: 592, w: 84, h: 80, icon: 'i-menu', kind: 'round', id: 'menu', size: 50, go: () => menuSheet(s, saved, mode) });
  let money: Actor | null = null; if (home) { s.face('tag', -170, 592, 168, 64, 20); s.pic('i-coin', -222, 592, 21, { w: 46 }); money = s.text('99999', -192, 592, 34, { align: 'left', layer: 21, color: '#ffd672' }); }
  s.face('tag', home ? 116 : 34, 592, home ? 372 : 520, 64, 20); const LX = home ? -56 : -212;
  s.sign(home ? s.say('month', home.month) : mode.kind === 'p' ? (/\d/.test(mode.id) ? `${s.say('number')} ${mode.id.slice(1)}` : s.say('p_' + mode.id)) : '', LX, 592, 32, { align: 'left', layer: 21, color: PAPER, fit: home ? 130 : 230 });
  let beans: Actor[] = [];
  const beanUp = (grudge = acc.grudge): void => {
    for (const a of beans) a.kill(); beans = []; const n = c.month.limit, show = Math.max(n, Math.min(9, grudge)), x1 = home ? 278 : 274, dx = Math.min(27, 176 / Math.max(1, show));
    if (grudge > 9 || !n) { beans.push(s.pic(grudge > n ? 'bean-bad' : 'bean', x1 - 128, 592, 21, { w: 32 }), s.text(s.say('of', grudge, n), x1 - 104, 592, 30, { align: 'left', layer: 21, color: grudge > n ? RED : undefined })); return; }
    for (let i = 0; i < show; i++) beans.push(s.pic(i >= grudge ? 'bean-none' : i < n ? 'bean' : 'bean-bad', x1 - (show - 1 - i) * dx, 592, 21, { w: 30 }));
  };
  s.face('card', home ? 194 : 190, 592, 200, 50, 20.5);
  let tipB: Btn | null = null; if (home && home.tries > 0 && !home.passed) tipB = s.button({ x: 330, y: 592, w: 56, h: 72, icon: 'i-tip', kind: 'on', id: 'tip', size: 54, go: () => { const t = tip(c), k = { swap: 'tipMove', to: 'tipTo', rug: 'tipRug', shelf: 'tipShelf', none: 'tipNone' }[t.kind]; pick(-1); say(s.say(k, t.a === undefined ? '' : name(t.a), t.b === undefined ? '' : name(t.b)), 'h-porter'); glow = t.a === undefined ? [] : [t.a, ...(t.b === undefined ? [] : [t.b])]; paintRooms(); } });
  let glow: number[] = [];

  // ── The slip of paper at the bottom
  let slip: Actor[] = [], news: [string, string][] = []; s.face('note', 0, -452, 696, 134, 20);
  const wipe = (): void => { for (const a of slip) a.kill(); slip = []; };
  function say(t: string, head = ''): void { wipe(); if (head) slip.push(s.pic(head, -286, -450, 21, { w: 98 })); slip.push(s.text(fold(t, 29, head ? 510 : 600), head ? -222 : 0, -450, 29, head ? { align: 'left', layer: 21 } : { layer: 21 })); }
  function about(p: number): void {
    wipe(); const t = people[p], at = Object.keys(c.plan).find((r) => c.plan[+r] === p); slip.push(s.pic('h-' + t.id, -290, -440, 21, { w: 92 }), s.sign(name(p), -232, -408, 31, { align: 'left', layer: 21, fit: 300 }));
    for (let h = 0; h < 4; h++) { const x = -214 + h * 88; slip.push(s.pic('i-h' + h, x, -454, 21, { w: 36 })); if (t.sleep.includes(h)) slip.push(s.pic('zz', x + 36, -454, 21, { w: 32 })); else slip.push(s.text(String(t.vol[h]), x + 36, -454, 30, { layer: 21, color: t.vol[h] >= 3 ? RED : undefined })); }
    if (t.kind !== 'none') slip.push(s.pic('k-' + t.kind, 124, -454, 21, { w: 42 }));
    slip.push(s.text(s.say('likes'), 176, -412, 25, { layer: 21, color: '#5a6480', align: 'left' })); t.likes.forEach((k, i) => slip.push(s.pic('k-' + k, 200 + i * 54, -454, 21, { w: 48 })));
    let line = at === undefined ? L(HELLO[t.id]) : s.say('quietHere'); if (at !== undefined) { const bad = acc.heard.filter((x) => x.to === p && x.grudge).sort((a, b) => b.grudge - a.grudge)[0], good = acc.heard.find((x) => x.to === p && x.how === 'like'); if (bad) line = `${s.say('h' + bad.hour)}　${s.say(bad.how === 'woken' ? 'wokenBy' : 'loudBy', name(bad.from))}`; else if (good) line = s.say('likeBy', name(good.from)); }
    slip.push(s.text(line, -232, -497, 25, { align: 'left', layer: 21, color: line === s.say('quietHere') || at === undefined ? '#5a6480' : acc.each[p]?.grudge ? RED : '#2f7f78', fit: 560 }));
  }
  const slipUp = (): void => { if (sel >= 0) about(sel); else if (tool) say(s.say(tool === 'rug' ? 'rugHow' : 'shelfHow', home!.spare[tool] ? s.say('own', home!.spare[tool]) : PRICE), tool === 'rug' ? 'i-rug' : 'i-shelf'); else if (news.length) say(news[0][0], news[0][1]); else if (waiting(c).length) say(s.say('wait'), 'h-' + people[waiting(c)[0]].id); else say(`${s.say('rent')} ${acc.rent}${home && moved(home) ? '　' + s.say('movers', moved(home)) : ''}`, 'h-porter'); };
  s.hot({ x: 0, y: -452, w: 696, h: 134, id: 'slip', bare: true, go: () => { if (news.length) { news.shift(); slipUp(); hear(ctx, 'note'); } } });

  // ── People at the door
  let door: Hot[] = [], doorPics: Actor[] = []; const doorAt: Record<number, [number, number]> = {};
  const doorUp = (): void => {
    for (const h of door) h.dead = true; for (const a of doorPics) a.kill(); door = []; doorPics = []; const w = waiting(c), many = w.length > 4, per = many ? Math.min(7, Math.ceil(w.length / (w.length > 7 ? 2 : 1))) : w.length;
    w.forEach((p, i) => { const r = Math.floor(i / per), n = Math.min(per, w.length - r * per), dx = many ? 96 : 168, x = (i % per - (n - 1) / 2) * dx, y = many ? (w.length > per ? -296 - r * 60 : -322) : -318; doorAt[p] = [x, y]; doorPics.push(many ? s.pic('h-' + people[p].id, x, y, 12, { w: w.length > per ? 68 : 90 }) : s.pic('t-' + people[p].id, x, y, 12, { w: 152 })); if (p === drag) doorPics[doorPics.length - 1].alpha = 0.3; if (p === sel) doorPics.push(s.face('glow', x, y, Math.round(dx - 8), many ? 62 : 112, 11)); door.push(s.hot({ x, y, w: dx - 6, h: many ? 62 : 112, id: 'd' + p, go: () => tapPerson(p) })); });
    const f = s.scope.at; if (f?.dead && f.id?.[0] === 'd') s.focus(w.includes(+f.id.slice(1)) ? f.id : w.length ? 'd' + w[0] : 'sun');
  };

  // ── Rooms
  let marks: Actor[] = [], wallHots: Hot[] = []; const memo = new Map<string, number>();
  const cost = (who: number, r: number): number => { const k = who + '.' + r; let v = memo.get(k); if (v === undefined) { v = books(c, putIn(c.plan, who, r)).grudge - acc.grudge; memo.set(k, v); } return v; };
  const mark = (x: number, y: number, d: number, on = false): void => { marks.push(s.face(d < 0 ? 'good' : d > 0 ? 'bad' : 'even', x, y, on ? 74 : 62, on ? 52 : 44, 30), s.text(d > 0 ? '+' + d : d < 0 ? '−' + -d : '0', x, y, on ? 34 : 29, { layer: 31, color: '#ffffff' })); };
  function paintRooms(): void {
    for (const a of marks) a.kill(); marks = []; for (const h of wallHots) h.dead = true; wallHots = [];
    view.show(c.plan, c.fit, hour, acc.heard, { treats: home?.treats, hide: drag, each: acc.each, fine: living });
    const who = drag >= 0 ? drag : sel; if (living) return;
    for (const r of rooms(H)) { const [x, y] = view.at(r), w = Math.round(view.cw - 7), h = Math.round(view.ch - 7); if (c.plan[r] === undefined) marks.push(s.face('empty', x, y, w, h, 4)); if ((c.plan[r] === who && who >= 0) || (c.plan[r] !== undefined && glow.includes(c.plan[r]))) marks.push(s.face('glow', x, y, w, h, 4.5)); }
    if (who >= 0) for (const r of rooms(H)) if (c.plan[r] !== who) { const [x, y] = view.at(r); mark(x, y - view.ch * 0.26, cost(who, r)); }
    if (tool === 'rug') for (const r of rooms(H)) { if (c.fit.rugs.includes(r)) continue; const d = books(c, c.plan, { ...c.fit, rugs: [...c.fit.rugs, r] }).grudge - acc.grudge, [x, y] = view.at(r); if (d < 0) mark(x, y - view.ch * 0.26, d); }
    if (tool === 'shelf') for (const r of walls(H)) { const [x, y] = view.at(r); wallHots.push(s.hot({ x: x + view.cw / 2, y, w: Math.min(80, view.cw * 0.5), h: view.ch - 6, id: 'w' + r, go: () => put('shelf', r) })); if (c.fit.shelves.includes(r)) continue; const d = books(c, c.plan, { ...c.fit, shelves: [...c.fit.shelves, r] }).grudge - acc.grudge; if (d < 0) mark(x + view.cw / 2, y - view.ch * 0.2, d); else marks.push(s.face('empty', x + view.cw / 2, y, 62, Math.round(view.ch * 0.8), 29)); }
  }
  const renew = (): void => { acc = books(c); memo.clear(); glow = []; if (home) { home.plan = c.plan; home.fit = c.fit; money!.setText(String(home.coins)); } else if (mode.kind === 'p') saved.plans[mode.id] = c.plan; store(ctx, saved); beanUp(); doorUp(); paintRooms(); slipUp(); toolUp(); sunB.enable(!waiting(c).length); guide(); };
  function pick(p: number): void { sel = p; tool = null; glow = []; paintRooms(); doorUp(); slipUp(); toolUp(); guide(); }
  function tapPerson(p: number): void { if (living) return; hear(ctx, 'lift'); pick(sel === p ? -1 : p); if (sel >= 0 && people[p].vol[hour]) bar(s, people, [p], hour, p); }
  function settle(p: number, r: number): void { c.plan = putIn(c.plan, p, r); sel = -1; drag = -1; if (news.length && home?.month === 1) news = []; hear(ctx, 'put'); const n = c.plan[r]; renew(); const a = view.sprite.get(n); if (a) { const w = a.y; void s.run(0.24, (k) => { if (a.alive) a.y = w + 14 * (1 - k); }, back); } }
  function tapRoom(r: number): void {
    if (living) return; if (tool === 'rug') return put('rug', r); const p = c.plan[r];
    if (sel >= 0 && p !== sel && (p === undefined || s.byKeys)) return settle(sel, r);
    if (p === undefined) { hear(ctx, 'nope'); return; } tapPerson(p);
  }
  function put(what: 'rug' | 'shelf', r: number): void {
    const list = what === 'rug' ? c.fit.rugs : c.fit.shelves, i = list.indexOf(r), h = home!; if (i >= 0) { list.splice(i, 1); h.spare[what]++; hear(ctx, 'lift'); renew(); return; }
    if (h.spare[what]) h.spare[what]--; else if (h.coins >= PRICE) { h.coins -= PRICE; hear(ctx, 'coin'); } else { hear(ctx, 'nope'); return; } list.push(r); hear(ctx, what); if (!h.spare[what]) tool = null; renew();
  }
  for (const r of rooms(H)) { const [x, y] = view.at(r); s.hot({ x, y, w: view.cw - 4, h: view.ch - 4, id: 'r' + r, go: () => tapRoom(r) }); }

  // ── Hours, things, sun
  let tabs: Btn[] = [], tools: Btn[] = []; const perHour: Actor[] = [];
  const things = (hasRug(c) ? 1 : 0) + (hasShelf(c) ? 1 : 0), tabW = things ? 88 : 108;
  const tabUp = (): void => { for (const b of tabs) b.remove(); for (const a of perHour.splice(0)) a.kill(); tabs = [0, 1, 2, 3].map((h) => { const x = -304 + h * (tabW + 4) + (tabW - 88) / 2; if (acc.perHour[h] && !living) perHour.push(s.face('bad', x + tabW / 2 - 16, -536, 38, 34, 45), s.text(String(acc.perHour[h]), x + tabW / 2 - 16, -536, 25, { layer: 46, color: '#ffffff' })); return s.button({ x, y: -580, w: tabW, h: 100, icon: 'i-h' + h, kind: hour === h ? 'on' : 'quiet', id: 'h' + h, size: 66, quiet: true, go: () => { if (living) return; look(h as Hour); hush = s.now + BAR + 0.3; quiet(ctx, 0.2); bar(s, people, Object.values(c.plan), hour); paintRooms(); s.focus('h' + h); } }); }); };
  let hush = 0;
  function look(h: Hour): void { const from = skies.map((a) => a.alpha); hour = h; void s.run(0.5, (k) => skies.forEach((a, i) => { a.alpha = i <= h ? Math.max(from[i], i === h ? k : from[i]) : from[i] * (1 - k); })); tabUp(); }
  const toolUp = (): void => {
    for (const b of tools) b.remove(); tools = []; tabUp(); if (living) return; const l: ['rug' | 'shelf', boolean][] = [['rug', hasRug(c)], ['shelf', hasShelf(c)]];
    l.filter((q) => q[1]).forEach(([w], i) => { tools.push(s.button({ x: 74 + i * 88, y: -580, w: 84, h: 100, icon: 'i-' + w, kind: tool === w ? 'on' : 'quiet', id: w, size: 62, go: () => { tool = tool === w ? null : w; sel = -1; paintRooms(); doorUp(); slipUp(); toolUp(); s.focus(w); } })); if (home!.spare[w]) perHour.push(s.face('good', 74 + i * 88 + 28, -536, 38, 34, 45), s.text(String(home!.spare[w]), 74 + i * 88 + 28, -536, 25, { layer: 46, color: '#ffffff' })); });
  };
  const sunX = things === 2 ? 282 : things ? 246 : 244, sunB = s.button({ x: sunX, y: -580, w: things === 2 ? 132 : things ? 190 : 200, h: 108, icon: 'sun', id: 'sun', size: 92, quiet: true, off: true, go: () => { if (!living) void live(); } });

  // ── One day, hour after hour
  async function live(): Promise<void> {
    living = true; sel = -1; tool = null; news = []; glow = []; quiet(ctx, 0.3); hear(ctx, 'moon'); hand?.kill(); hand = null; tipB?.show(false); for (const b of tools) b.remove(); tools = []; doorUp(); acc = books(c); sunB.show(false); let sum = 0; if (home) ctx.platform.event('level_start', { level: home.month }); s.focus('slip');
    for (let h = 0; h < 4; h++) {
      look(h as Hour); paintRooms(); const now = acc.heard.filter((x) => x.hour === h), woken = [...new Set(now.filter((x) => x.how === 'woken').map((x) => x.to))]; say(...tale(h)); skip = false;
      for (let b = 0; b < 2 && !skip; b++) { bar(s, people, Object.values(c.plan), h as Hour); if (!b) woken.slice(0, 3).forEach((_, i) => void s.wait(0.5 + i * 0.35).then(() => hear(ctx, 'hm', { rate: 0.9 + i * 0.12 }))); const until = s.now + BAR; await new Promise<void>((go) => { gone = go; stop = until; }); }
      sum += acc.perHour[h]; beanUp(sum);
    }
    living = false; if (home) { const o = month(c); store(ctx, saved); result(s, saved, c, o); } else solvedSheet(s, saved, c, acc, () => { sunB.show(true); renew(); music(ctx, 'lobby', 0.3); });
  }
  /** What is worth telling about an hour. */
  const tale = (h: number): [string, string] => { const now = acc.heard.filter((x) => x.hour === h), b = now.filter((x) => x.grudge).sort((x, y) => y.grudge - x.grudge)[0], g = now.find((x) => x.how === 'like'); const q = b ?? g; return q ? [`${s.say('h' + h)}　${name(q.to)}\n${s.say(q.how === 'like' ? 'likeBy' : q.how === 'woken' ? 'wokenBy' : 'loudBy', name(q.from))}`, 'h-' + people[q.to].id] : [`${s.say('h' + h)}\n${s.say('solved')}`, 'h-porter']; };
  let skip = false, stop = 0, gone: (() => void) | null = null;

  // ── Fingers that drag
  let from = -1, sx = 0, sy = 0, ghost: Actor | null = null, was = false, over = -2; const roomOf = (p: number): number => Number(Object.keys(c.plan).find((r) => c.plan[+r] === p) ?? -1);
  const find = (x: number, y: number): number => { const r = view.over(x, y); if (r >= 0) return c.plan[r] ?? -1; for (const p of waiting(c)) { const [a, b] = doorAt[p]; if (Math.abs(x - a) < 70 && Math.abs(y - b) < 56) return p; } return -1; };
  s.each((dt) => {
    view.tick(dt); if (hush && s.now > hush && !living) { hush = 0; music(ctx, 'lobby', 0.3); }
    const p = ctx.input.pointer; if (s.layers > 1) { ghost?.kill(); ghost = null; drag = from = -1; was = p.down; return; }
    if (living) { if (p.pressed || ctx.input.pressed('ok')) skip = true; if (gone && (skip || s.now >= stop)) { const g = gone; gone = null; g(); } was = p.down; return; }
    if (p.pressed) { from = tool ? -1 : find(p.x, p.y); sx = p.x; sy = p.y; }
    else if (p.down && from >= 0 && drag < 0 && Math.hypot(p.x - sx, p.y - sy) > 14) { drag = from; sel = -1; hear(ctx, 'lift'); ghost = s.pic('t-' + people[drag].id, p.x, p.y, 50, { w: Math.max(150, view.size * 1.06) }); paintRooms(); doorUp(); about(drag); hand?.kill(); hand = null; over = -2; }
    if (drag >= 0 && ghost) {
      ghost.x = p.x; ghost.y = p.y + (ctx.input.device === 'touch' ? 58 : 20); const r = view.over(ghost.x, ghost.y - 10); if (r !== over) { over = r; spot?.kill(); spot = null; if (r >= 0 && c.plan[r] !== drag) { const [x, y] = view.at(r); spot = s.face('glow', x, y, Math.round(view.cw - 7), Math.round(view.ch - 7), 4.6); } }
      if (!p.down) { const d = drag, q = over; ghost.kill(); ghost = null; spot?.kill(); spot = null; drag = from = -1; if (q >= 0 && q !== roomOf(d)) settle(d, q); else { sel = -1; renew(); } }
    } else if (!p.down && was) from = -1;
    was = p.down; if (hand) guideMove(dt);
    for (let h = 0; h < 4; h++) if (ctx.input.pressed('n' + (h + 1))) tabs[h].go();
    if (ctx.input.pressed('alt') && !sunB.off) void live();
  });
  let spot: Actor | null = null;

  // ── The first month shows it once: from the door into a room, then the sun
  let hand: Actor | null = null, aim: [number, number, number, number] = [0, 0, 0, 0], ht = 0;
  const guide = (): void => {
    if (mode.kind !== 'a' || home!.month > 1 || home!.tries) return; hand?.kill(); hand = null; const w = waiting(c); if (sel >= 0) return;
    if (w.length === 3) { const r = rooms(H).find((q) => c.plan[q] === undefined)!, [x, y] = view.at(r); aim = [...doorAt[w[0]], x, y]; } else if (!w.length) aim = [sunX, -560, sunX, -580]; else return; hand = s.pic('hand', aim[0], aim[1] - 50, 58, { w: 84 }); ht = 0;
  };
  const guideMove = (dt: number): void => { ht += dt; const k = Math.min(1, Math.max(0, (ht % 2.2) - 0.3) / 1.1), e = k * k * (3 - 2 * k); hand!.x = aim[0] + (aim[2] - aim[0]) * e + 10; hand!.y = aim[1] + (aim[3] - aim[1]) * e - 46; hand!.alpha = ht % 2.2 > 1.9 ? 0.3 : 1; };

  // ── What is said at the beginning of a month
  if (home) {
    const m = home.month, tell = (k: string, head = 'h-porter'): void => { if (saved.told.includes(mode.kind + k)) return; saved.told.push(mode.kind + k); news.push([s.say(k), head]); }, once = !saved.told.includes(mode.kind + 'm' + m);
    if (mode.kind === 'a') { if (m === 1) news.push([s.say('first'), 'h-porter']); if (m === 2) { tell('falls'); tell('window'); tell('swap'); tell('rugNew', 'i-rug'); } if (m === 3) tell('liking'); if (m === 4) tell('shelfNew', 'i-shelf'); }
    else { if (m === 1) tell('court'); if (c.month.feast !== 'none') news.push([s.say(c.month.feast), 'h-porter']); }
    if (home.tries > 3 && !home.passed) news.push([s.say('used'), 'h-porter']);
    if (once) { saved.told.push(mode.kind + 'm' + m); if (mode.kind === 'a') { if (m > 1) for (const p of waiting(c)) news.push([L(HELLO[people[p].id]), 'h-' + people[p].id]); for (const g of CHANGES) if (g.month === m + 1) news.push([L(WARN[g.id]), 'h-' + g.id]); } }
  } else news.push([s.say('pz'), 'h-porter']);
  renew(); s.focus(waiting(c).length ? 'd' + waiting(c)[0] : 'sun'); s.scope.back = () => menuSheet(s, saved, mode); void KINDS; void isRoom; void (0 as unknown as Kind);
}
