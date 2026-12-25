// One Notch Round: the day. Towers are taken from the shelf and seated, seats are swapped, all grow stronger.
// The same page sets the seats for somebody else.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, FAINT, GOLD, INK, NIGHT, PAPER, RED } from './art';
import { easeBack, L, Stage } from './kit';
import { KINDS, NIGHTS, SEATS, type Thief, type Tower } from './night';
import { CX, CY, RING } from './place';
import { area, ground, PIC, Ring, type Duo, type Go } from './play';
import { forceCost, LEVELS, load, price, store, type Seats } from './progress';
import { hear, music } from './sounds';
import { DAY, M_NAME, M_WHAT, PEOPLE, PLACES, T_NAME, T_WHAT } from './words';

type Hand = { tower: Tower; from: number };
export function dayScene(ctx: Ctx, data?: Go): void {
  const s = new Stage(ctx), p = load(ctx), duo: Duo | null = data?.duo ?? null, k = duo ? duo.k : data?.k ?? Math.min(19, p.done), room = duo ? SEATS : Math.max(NIGHTS[k].seats, p.seats.filter(Boolean).length); s.menu = true; s.first = 'go'; music(ctx, 'day', 0.35);
  let now: Seats = duo ? Array(SEATS).fill(null) as Seats : [...p.seats], hand: Hand | null = null, info: Actor[] = [], glow: Actor[] = [], drag: { x: number; y: number; hand: Hand; ghost: Actor | null } | null = null, dropped = -9; const before = [...p.seats];
  ground(s, 'day-' + area(k), L.back); const ring = new Ring(s, now, 10, false);
  // Empty seats that may be taken are marked.
  let marks: Actor[] = []; const cost = (): number => duo ? 0 : price(before, now), purse = (): number => p.wood - cost();
  // ── Above: where, tonight's guests, the wood ──
  s.button(-300, 642, 92, 88, '', 'wood', L.hud, 'back', () => ctx.goto(duo ? 'others' : 'title'), 'i-back'); const head = duo ? s.say(duo.seats.length ? 'build2' : 'build1') : `${s.say('night', k + 1)}  ${s.pick(PLACES[k])}`, room2 = duo ? 540 : 350, hw = s.fold(head, 30, room2); s.sheet(duo ? 60 : -30, 642, duo ? 580 : 400, 88, L.hud - 1, NIGHT); s.sign(duo ? 60 : -30, 642, hw, hw.includes('\n') ? 29 : Math.min(36, room2 / s.wide(head)), CREAM, L.hud);
  const wood = duo ? null : (s.sheet(268, 642, 164, 88, L.hud - 1), s.pic('wood', 222, 642, L.hud, 0.86), s.sign(292, 643, String(p.wood), 36, INK, L.hud));
  const come = NIGHTS[k].come, fresh = come.filter((c) => !NIGHTS.slice(0, k).some((n) => n.come.includes(c))), cw = Math.max(300, 176 + come.length * 96); s.sheet(0, 540, cw, 92, L.plate, NIGHT); const tw = s.say('tonight'); s.text(-cw / 2 + 84, 540, s.fold(tw, 25, 130), Math.min(25, 260 / s.wide(tw)), GOLD, L.plate + 1);
  const tell = (w: string, pic = '', z = 0.8, kind = '#ffffff'): void => { for (const a of info) if (a.alive) a.kill(); const text = s.fold(w, 28, pic ? 470 : 580); info = [s.sheet(0, -166, 656, 124, L.plate, kind), s.text(pic ? 66 : 0, -166, text, 28, INK, L.plate + 1)]; if (pic) info.push(s.pic(pic, -254, -168, L.plate + 1, z)); };
  come.forEach((c: Thief, i) => { const x = -cw / 2 + 196 + i * 96, a = s.pic(`m-${c}-0`, x, 540, L.plate + 1, PIC[c] * (c === 'boss' ? 0.66 : 0.9)), all = [a]; if (fresh.includes(c)) s.each(() => { a.y = 540 + Math.abs(Math.sin(ctx.time.now * 3)) * 9; }); s.tappable(all, 'm' + i, 92, 90, () => tell(`${s.pick(M_NAME[c])}${s.lang === 'en' ? ': ' : '：'}${s.pick(M_WHAT[c])}`, `m-${c}-0`, c === 'boss' ? 0.62 : 0.9)); });
  // ── The seats ──
  const count = (): number => now.filter(Boolean).length;
  const paintSeats = (): void => { for (const a of marks) if (a.alive) a.kill(); marks = []; for (let i = 0; i < SEATS; i++) if (!now[i] && (count() < room || hand && hand.from >= 0)) { const [x, y] = ring.place(i), a = s.pic('seat', x, y, 11, 0.86); marks.push(a); } if (wood) { wood.setText(String(purse())); } go(); };
  const light = (): void => { for (const a of glow) if (a.alive) a.kill(); glow = []; if (!hand) { for (const c of cards) c.scaleX = c.scaleY = 1; return; } if (hand.from >= 0) { const [x, y] = ring.place(hand.from); glow.push(s.pic('select', x, y, 16, 0.8)); } else { const i = KINDS.indexOf(hand.tower); glow.push(s.pic('select', shelfX(i) - 64, shelfY(i), L.plate + 3, 0.86)); } };
  const take = (h: Hand | null): void => { if (drag?.ghost) return; if (h && hand && h.from === hand.from && h.tower === hand.tower) h = null; hand = h; light(); paintSeats(); if (h) tell(`${s.pick(T_WHAT[h.tower])}\n${s.say(h.from < 0 ? 'where' : 'swap')}`, 't-' + h.tower, 0.9); };
  const no = (w: string): void => { hear(ctx, 'nope'); tell(w, '', 0, '#ffd9cf'); };
  const put = (i: number, h: Hand): void => {
    const old = [...now]; if (h.from === i) { take(null); return; }
    if (h.from >= 0) { now[h.from] = now[i]; now[i] = h.tower; }
    else { if (now[i] === h.tower) { take(null); return; } if (!now[i] && count() >= room) { no(s.say('full')); return; } const next = [...now]; next[i] = h.tower; if (next.filter((t) => t === h.tower).length > 2) { no(s.say('two')); return; } now = next; if (!duo && purse() < 0) { const lack = -purse(); now = old; no(s.say('short', lack)); return; } }
    hear(ctx, 'turn', { volume: 0.7 }); ring.set(now); hand = null; light(); paintSeats(); const a = ring.towers[i]; if (a) void s.run(0.3, (e) => { if (a.alive) a.scaleX = a.scaleY = 0.84 * (0.7 + 0.3 * easeBack(e)); }); tell(duo ? s.say('count', count()) : cost() ? s.say('pay', cost()) : s.pick(T_WHAT[h.tower]), 't-' + h.tower, 0.9);
  };
  const seatAt = (x: number, y: number): number => { for (let i = 0; i < SEATS; i++) { const [u, v] = ring.place(i); if (Math.hypot(x - u, y - v) < 48) return i; } return -1; };
  for (let i = 0; i < SEATS; i++) { const [x, y] = ring.place(i), spot = ctx.world.spawn({ x: x, y: y, layer: 17, shape: { kind: 'circle', radius: 46, color: '#ffffff' } }); spot.alpha = 0.001; s.tappable([spot], 's' + i, 90, 90, () => { if (ctx.time.now - dropped < 0.4 || drag?.ghost) return; if (hand) put(i, hand); else if (now[i]) take({ tower: now[i] as Tower, from: i }); else tell(s.say(count() < room ? 'seat' : 'full')); }); }
  // ── The shelf ──
  const shelf = duo !== null || k >= 1, shelfX = (i: number): number => (i % 3 - 1) * 224, shelfY = (i: number): number => -304 - Math.floor(i / 3) * 134, cards: Actor[] = [];
  if (shelf) KINDS.forEach((t, i) => { const x = shelfX(i), y = shelfY(i), w = s.pick(T_NAME[t]), all = [s.sheet(x, y, 212, 116, L.plate, PAPER), s.pic('t-' + t, x - 62, y, L.plate + 1, 0.84), s.sign(x + 44, y, w, Math.min(32, 112 / s.wide(w)), INK, L.plate + 1)]; cards.push(all[0]); s.tappable(all, 'k' + i, 212, 116, () => { if (ctx.time.now - dropped < 0.4) return; take({ tower: t, from: -1 }); }); });
  // ── Below: stronger, and the night ──
  let foot: Actor[] = []; const start = (): void => { if (duo) { if (count() < SEATS) { no(s.say('eight')); return; } const next: Duo = { ...duo, seats: [...duo.seats, now] }; if (next.seats.length < 2) ctx.goto('day', { k: k, duo: next, mode: 'duo' }); else { next.seats.reverse(); ctx.goto('score', { duo: next }); } return; } if (!count()) { no(s.say('none')); return; } p.wood -= cost(); p.seats = now; store(ctx, p); ctx.goto('night', { k: k, mode: data?.mode }); };
  const grow = (): void => { const c = forceCost(p.level); if (p.level >= LEVELS) { no(s.say('max')); return; } if (purse() < c) { no(s.say('short', c - purse())); return; } p.wood -= c; p.level++; store(ctx, p); hear(ctx, 'buy'); ctx.platform.event('upgrade', { level: p.level }); paintSeats(); tell(s.say('strong'), 'i-force', 1.3, '#dff0d8'); ring.towers.forEach((a) => { if (a) void s.run(0.4, (e) => { if (a.alive) a.scaleX = a.scaleY = 0.84 * (1 + 0.25 * Math.sin(e * Math.PI)); }); }); };
  let sign = ''; function go(): void { const c = forceCost(p.level), can = purse() >= c && p.level < LEVELS, is = `${can}${p.level}${duo ? count() : ''}`; if (is === sign) return; sign = is; for (const a of foot) if (a.alive) a.kill(); foot = []; if (duo) { foot = s.button(0, -608, 480, 118, s.say('ready'), count() < SEATS ? 'off' : 'red', L.hud, 'go', start); return; } if (shelf) { foot.push(...s.button(-190, -608, 264, 118, '', can ? 'green' : 'off', L.hud, 'force', grow)); const w = s.say('force'); foot.push(s.sign(-190, -584, w, Math.min(36, 220 / s.wide(w)), CREAM, L.hud + 1), s.pic('wood', -232, -632, L.hud + 1, 0.62), s.sign(-172, -632, p.level < LEVELS ? String(c) : '–', 32, CREAM, L.hud + 1)); } foot.push(...s.button(shelf ? 136 : 0, -608, shelf ? 368 : 480, 118, s.say('start'), 'red', L.hud, 'go', start)); }
  paintSeats(); const more = !duo && count() < NIGHTS[k].seats; if (duo) tell(s.say('count', 0)); else tell(s.pick(DAY[k][1]), 'p-' + PEOPLE[DAY[k][0]], 0.62);
  if (more) void s.wait(3.4).then(() => { if (!hand && now.every((t, i) => t === before[i])) tell(s.say('new'), 'seat', 0.9, '#ffe9a6'); }); else if (!duo && k === 1) void s.wait(3.4).then(() => { if (!hand) tell(s.say('change'), 'wood', 1.1, '#ffe9a6'); });
  s.each(() => {
    if (s.covered) return; if (ctx.input.pressed('go')) start(); if (ctx.input.pressed('force') && shelf && !duo) grow();
    const q = ctx.input.pointers[0]; if (!q) return;
    if (q.pressed) { const i = seatAt(q.x, q.y); let h: Hand | null = i >= 0 && now[i] ? { tower: now[i] as Tower, from: i } : null; if (shelf) KINDS.forEach((t, j) => { if (Math.abs(q.x - shelfX(j)) < 106 && Math.abs(q.y - shelfY(j)) < 58) h = { tower: t, from: -1 }; }); drag = h ? { x: q.x, y: q.y, hand: h, ghost: null } : null; }
    else if (drag && q.down) { if (!drag.ghost && Math.hypot(q.x - drag.x, q.y - drag.y) > 26) { hand = drag.hand; light(); paintSeats(); drag.ghost = s.pic('t-' + drag.hand.tower, q.x, q.y, L.held, 1); hear(ctx, 'page'); } if (drag.ghost) { drag.ghost.x = q.x; drag.ghost.y = q.y + (ctx.input.device === 'touch' ? 40 : 0); } }
    else if (drag) { const h = drag.hand, g = drag.ghost; drag = null; if (g) { const x = g.x, y = g.y; g.kill(); dropped = ctx.time.now; const i = seatAt(x, y) >= 0 ? seatAt(x, y) : seatAt(q.x, q.y); if (i >= 0) put(i, h); else { hand = null; light(); paintSeats(); } } }
  });
  void CX; void CY; void RING; void RED; void FAINT;
}
