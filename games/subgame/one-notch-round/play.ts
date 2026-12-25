// One Notch Round: one night, from the first steps on the road to the first light.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, GOLD, INK, M_COLOR, NIGHT, T_COLOR } from './art';
import { dawn } from './dawn';
import { clamp, easeInOut, easeOut, L, Panel, Stage } from './kit';
import { CAKES, NIGHTS, Night, ROAD, SEATS, THIEVES, TURN, type Man, type Tower } from './night';
import { CX, CY, RING, way } from './place';
import { GUESTS, load, seedOf, type Seats } from './progress';
import { hear, music } from './sounds';

export interface Duo { k: number; seats: Seats[]; left: number[] }
export interface Go { k: number; mode?: 'again' | 'guest' | 'duo'; guest?: number; duo?: Duo }
export const area = (k: number): number => Math.min(4, Math.floor(k / 4));

export const ground = (s: Stage, name: string, layer: number): Actor[] => [s.pic(name, 0, 0, layer)];

export function pauseSheet(s: Stage, again: (() => void) | null, leave: () => void, hold: (on: boolean) => void): void {
  const { platform } = s.ctx; platform.mayLeave(true); hold(true); const was = s.first; s.first = 'resume'; const q = new Panel(s, 580, again ? 560 : 440, s.say('pause')), end = (): void => { q.close(); s.first = was; platform.mayLeave(false); hold(false); }, y = again ? 90 : 40;
  q.button(0, y, 460, 116, s.say('resume'), 'red', 'resume', end); if (again) q.button(0, y - 130, 460, 100, s.say('restart'), 'wood', 'again', () => { end(); again(); }); q.button(0, y - (again ? 250 : 135), 460, 100, s.say('leave'), 'wood', 'leave', () => { end(); leave(); });
}
/** The ring with its towers and cakes, for the night, the day and the title. */
export class Ring {
  readonly ring: Actor; readonly towers: (Actor | null)[] = []; readonly cakes: Actor[] = []; readonly num: Actor | null = null; private s: Stage; private seats: Seats; kick: number[] = Array(SEATS).fill(0); angle = 0;
  constructor(s: Stage, seats: Seats, cakes = CAKES, count = true) { this.s = s; this.seats = seats; this.ring = s.pic('ring', CX, CY, 6); s.pic('plate', CX, CY, 13); for (let i = 0; i < CAKES; i++) { const a = Math.PI / 2 - i * Math.PI / 5, c = s.pic('cake', CX + Math.cos(a) * 45, CY + Math.sin(a) * 45, 14 - Math.sin(a) * 0.1, 0.92); c.visible = i < cakes; this.cakes.push(c); } if (count) this.num = s.sign(CX, CY, String(cakes), 44, INK, 15); this.set(seats); }
  set(seats: Seats): void { this.seats = seats; for (const a of this.towers) if (a?.alive) a.kill(); this.towers.length = 0; for (const t of seats) this.towers.push(t ? this.s.pic('t-' + t, 0, 0, 12) : null); this.turn(this.angle); }
  /** `r` is how many notches the ring stands off the first place. */
  turn(r: number, dt = 0): void { this.angle = r; this.ring.angle = -r * 45; this.towers.forEach((a, i) => { this.kick[i] = Math.max(0, this.kick[i] - dt * 5); if (!a) return; const w = Math.PI / 2 - (i + r) * Math.PI / 4, k = this.kick[i], out = 113 + (this.seats[i] === 'hammer' ? 26 : -9) * Math.sin(k * Math.PI); a.x = CX + Math.cos(w) * out; a.y = CY + Math.sin(w) * out; a.angle = -(i + r) * 45; a.scaleX = 0.84 * (1 + 0.1 * k); a.scaleY = 0.84 * (1 - 0.06 * k); }); }
  place(i: number, r = this.angle): [number, number] { const w = Math.PI / 2 - (i + r) * Math.PI / 4; return [CX + Math.cos(w) * 113, CY + Math.sin(w) * 113]; }
  left(n: number): void { this.cakes.forEach((c, i) => { c.visible = i < n; }); this.num?.setText(String(n)); }
}
export const PIC: Record<string, number> = { runner: 0.84, shell: 0.82, swarm: 0.92, boss: 0.84, jumper: 0.86 };

export function nightScene(ctx: Ctx, data?: Go): void {
  const s = new Stage(ctx), p = load(ctx), go: Go = data ?? { k: Math.min(19, p.done) }, k = go.k, guest = go.mode === 'guest' ? GUESTS[go.guest ?? 0] : null, duo = go.mode === 'duo' ? go.duo ?? null : null;
  const seats: Seats = guest ? guest.seats : duo ? duo.seats[duo.left.length] : p.seats, n = new Night(NIGHTS[k], seats, guest ? guest.level : duo ? Math.max(4, k) : p.level, k, seedOf(k)), solo = !guest && !duo;
  music(ctx, 'night', 0.5); ctx.platform.event('level_start', { level: k + 1, mode: go.mode ?? 'story' });
  const lesson = solo && k === 0 && p.done === 0; if (lesson) n.list[0].road = 1;
  ground(s, 'night-' + area(k), L.back); const ring = new Ring(s, seats), lamps = Array.from({ length: SEATS }, (_, i) => { const [x, y, h] = way(i, 0.42), a = s.pic('lamp', x, y, 7, 0.86); a.angle = h * 57.2958 - 90; a.alpha = 0; return a; });
  s.art.need('fluff'); let held = false, over = false, want = 0, stop = lesson, hintT = 0;
  // ── The bar above and the two large buttons below ──
  s.button(-300, 642, 92, 88, '', 'wood', L.hud, 'pause', () => { if (!over) pauseSheet(s, () => ctx.goto('night', go), () => ctx.goto(guest || duo ? 'others' : 'title'), (on) => { held = on; }); }, 'i-pause');
  const name = duo ? s.say('player', duo.left.length + 1) : s.say('night', k + 1); s.sheet(60, 642, 560, 84, L.hud - 1, NIGHT); s.sign(-130, 643, name, Math.min(34, 150 / s.wide(name)), GOLD, L.hud); const back = ctx.world.spawn({ x: 130, y: 642, layer: L.hud, shape: { kind: 'rect', width: 340, height: 22, color: '#141a3c', radius: 11 } }), bar = ctx.world.spawn({ x: 130, y: 642, layer: L.hud + 1, shape: { kind: 'rect', width: 340, height: 22, color: '#f4cd57', radius: 11 } }); void back;
  const push = (d: number): void => { if (held || over) return; want = clamp(want + d, -2, 2); };
  const arrows = [-1, 1].map((d) => s.button(d * 182, -560, 336, 200, '', 'blue', L.hud, d < 0 ? 'left' : 'right', () => undefined).concat(s.pic(d < 0 ? 'i-left' : 'i-right', d * 182, -578, L.hud + 1, 1.6)));
  let hint: Actor[] = []; const say = (w: string, span = 0): void => { for (const a of hint) if (a.alive) a.kill(); hint = []; hintT = span; if (!w) return; const z = Math.min(32, 600 / s.wide(w)); hint = [s.sheet(0, -412, 660, 70, L.hud, NIGHT), s.text(0, -412, w, z, CREAM, L.hud + 1)]; };
  const hand = lesson ? s.pic('finger', 230, -600, L.hud + 3, 1.3) : null; if (hand) hand.visible = false;
  // ── The thieves ──
  interface Look { a: Actor; bar: Actor | null; arrow: Actor | null; wet: Actor | null; x: number; y: number; hop: number; fx: number; fy: number; foot: number; step: number; m: Man }
  const looks = new Map<number, Look>(), shots: { a: Actor; t: number; span: number; x0: number; y0: number; id: number; x1: number; y1: number; grow: number }[] = []; let last: Record<string, number> = {}; const once = (w: string, gap: number, volume: number, rate = 1): void => { const t = ctx.time.now; if (t - (last[w] ?? -9) < gap) return; last[w] = t; hear(ctx, w === 'gone' ? 'gone' + (1 + Math.floor(ctx.random.next() * 3)) : w, { volume: volume, rate: rate }); }; last = {};
  const spot = (m: Man): [number, number] => { const [x, y, h] = way(m.road, ROAD - m.at + 0.45), off = m.kind === 'boss' ? 0 : (m.id * 7 % 5 - 2) * 6; return [x - Math.sin(h) * off, y + Math.cos(h) * off]; };
  const news = (): void => {
    for (const e of n.news) {
      if (e.kind === 'come') { const m = e.man, [x, y] = spot(m); looks.set(m.id, { a: s.pic(`m-${m.kind}-0`, x, y, 9, PIC[m.kind]), bar: m.kind === 'boss' || m.kind === 'shell' ? ctx.world.spawn({ x: x, y: y, layer: 11, shape: { kind: 'rect', width: 60, height: 9, color: '#fff3a8', radius: 4 } }) : null, arrow: m.kind === 'jumper' ? s.pic('i-next', x, y, 11, 0.8) : null, wet: null, x: x, y: y, hop: 1, fx: x, fy: y, foot: 0, step: 0, m: m }); }
      else if (e.kind === 'hop') { const l = looks.get(e.man.id); if (l) { l.hop = 0; l.fx = l.x; l.fy = l.y; once('hop', 0.12, 0.22); } }
      else if (e.kind === 'shot') {
        const t: Tower = e.tower, [x0, y0] = ring.place(e.seat, n.rot), l = looks.get(e.man), [x1, y1] = l ? [l.x, l.y] : way(e.road, ROAD - e.at); ring.kick[e.seat] = 1; once(t, 0.09, { bow: 0.16, hammer: 0.34, can: 0.1, fan: 0.24, whistle: 0.14, magnet: 0.16 }[t], 0.95 + ctx.random.next() * 0.1);
        const a = s.pic('s-' + t, x0, y0, 16, t === 'hammer' ? 0.4 : 1); a.angle = t === 'hammer' || t === 'whistle' ? 0 : Math.atan2(y1 - y0, x1 - x0) * 57.2958 - (t === 'fan' || t === 'magnet' ? 0 : 90); shots.push({ a: a, t: 0, span: t === 'hammer' ? 0.24 : t === 'magnet' ? 0.12 : 0.15, x0: t === 'hammer' ? x1 : x0, y0: t === 'hammer' ? y1 : y0, id: e.man, x1: x1, y1: y1, grow: t === 'hammer' ? 0.6 : t === 'fan' ? 0.35 : 0 });
      } else if (e.kind === 'gone') { const l = looks.get(e.man.id); if (l) { drop(l); once('gone', 0.05, 0.4); const f = s.pic('fluff', l.x, l.y, 10, 1); s.fx.burst({ image: 'fluff', pickColor: true, count: 7, color: [M_COLOR[l.m.kind], CREAM], speed: 170, life: 0.45, size: [20, 6] }, l.x, l.y); void s.run(0.4, (q) => { f.scaleX = f.scaleY = 1.1 + 0.5 * easeOut(q); f.alpha = 1 - q; }).then(() => f.kill()); } }
      else { const l = looks.get(e.man.id); if (l) { drop(l); once('steal', 0.06, 0.6); const c = ring.cakes[n.cakes], a = s.pic(`m-${l.m.kind}-0`, l.x, l.y, 17, PIC[l.m.kind]); ring.left(n.cakes); void s.run(0.45, (q) => { const u = q < 0.5 ? q * 2 : 1, v = q < 0.5 ? 0 : q * 2 - 1; a.x = l.x + (c.x - l.x) * u; a.y = l.y + (c.y - l.y) * u + Math.sin(q * Math.PI) * 46; a.scaleX = a.scaleY = PIC[l.m.kind] * (1 - 0.9 * v); }).then(() => { a.kill(); s.fx.burst({ image: 'fluff', pickColor: true, count: 10, color: ['#d9925a', '#ffb3b0', CREAM], speed: 150, life: 0.5, size: [18, 6] }, c.x, c.y); }); if (ring.num) { const w = ring.num; void s.run(0.5, (q) => { w.scaleX = w.scaleY = 1 + 0.5 * (1 - q); }); } } }
    }
    n.news.length = 0;
  };
  const drop = (l: Look): void => { l.a.kill(); l.bar?.kill(); l.arrow?.kill(); l.wet?.kill(); looks.delete(l.m.id); };
  // ── Input: a side of the screen, the ring itself, the keys ──
  let grab: number | null = null, from = 0, moved = false, wait = 0; const turnTo = (x: number, y: number): number => Math.atan2(y - CY, x - CX);
  const input = (dt: number): void => {
    for (const q of ctx.input.pointers) {
      if (s.covered) { grab = null; continue; }
      if (q.pressed && q.y < 590) { if (Math.hypot(q.x - CX, q.y - CY) < RING + 26) { grab = q.id; from = turnTo(q.x, q.y); moved = false; } else push(q.x < 0 ? -1 : 1); }
      if (q.id === grab && q.down) { let d = turnTo(q.x, q.y) - from; if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; if (Math.abs(d) > 0.42) { push(d > 0 ? -1 : 1); from += Math.sign(d) * Math.PI / 4; moved = true; } }
      else if (q.id === grab) { if (!moved) push(q.x < CX ? -1 : 1); grab = null; }
    }
    if (s.covered) return; const st = ctx.input.stick('move').x; if (s.dx) { push(s.dx); wait = 0.34; } else if (Math.abs(st) > 0.5) { wait -= dt; if (wait <= 0 && !want && !n.turning) { push(Math.sign(st)); } } if (ctx.input.pressed('left')) push(-1); if (ctx.input.pressed('right')) push(1);
  };
  let shown = 0, clock = 0, told = 0; const tips: [number, string][] = solo && k === 0 ? [[6, 'drag'], [13, 'still'], [20, 'lamp']] : solo && k === 5 ? [[5, 'lean']] : [];
  s.each((dt) => {
    if (held) return; const d = Math.min(dt, 0.05); input(d);
    if (!over) {
      if (want && !n.turning && !stop) { const dir = Math.sign(want); if (n.turn(dir)) { want -= dir; hear(ctx, 'turn', { volume: 0.55, rate: dir > 0 ? 1 : 0.94 }); } }
      if (stop) { const m = n.men[0]; if (m && m.at > 4.2) { if (!hint.length) { say(s.say(ctx.input.device === 'touch' ? 'turn' : 'turnKeys')); } if (hand) { hand.visible = true; hand.y = -612 + Math.sin(ctx.time.now * 4) * 12; } if (want > 0) { stop = false; if (hand) hand.kill(); say(''); } else want = 0; } else { want = 0; n.step(d); } }
      else { clock += d; n.step(d / 2); n.step(d / 2); if (told < tips.length && clock > tips[told][0]) say(s.say(tips[told++][1]), 4.2); }
      news(); if (n.over) finish();
    }
    if (hintT > 0) { hintT -= d; if (hintT <= 0) say(''); }
    ring.turn(n.rot + (n.turning ? n.turning * easeInOut(clamp(n.turned / TURN, 0, 1)) : 0), d);
    for (const l of looks.values()) {
      const m = l.m, [x, y] = spot(m); let u = x, v = y; if (l.hop < 1) { l.hop = Math.min(1, l.hop + d / 0.34); u = l.fx + (x - l.fx) * l.hop; v = l.fy + (y - l.fy) * l.hop + Math.sin(l.hop * Math.PI) * 42; } l.x = u; l.y = v; if (!stop || n.men[0]?.at <= 4.2) l.step += d * THIEVES[m.kind].speed * (m.slow > 0 ? 0.6 : 1) * 2.6; const f = Math.floor(l.step) % 2; if (f !== l.foot) { l.foot = f; l.a.setImage(s.art.need(`m-${m.kind}-${f}`)); }
      const z = PIC[m.kind], hurt = m.hurt > 0 ? m.hurt / 0.18 : 0; l.a.x = u; l.a.y = v + Math.abs(Math.sin(l.step * Math.PI)) * 5; l.a.scaleX = z * (1 + 0.16 * hurt); l.a.scaleY = z * (1 - 0.14 * hurt); l.a.angle = Math.sin(l.step * Math.PI) * 4; l.a.layer = 9 - v / 2000; if (l.wet) { l.wet.visible = m.slow > 0; l.wet.x = u + 28; l.wet.y = v + (m.kind === 'boss' ? 44 : 24); } else if (m.slow > 0) l.wet = s.pic('s-can', u + 28, v + 24, 11, 0.9);
      if (l.bar) { const w = clamp(m.life / m.full, 0, 1); l.bar.visible = w < 0.999; l.bar.x = u; l.bar.y = v + (m.kind === 'boss' ? 62 : 40); l.bar.scaleX = w; } if (l.arrow) { const on = m.hop < 1.3 && l.hop >= 1; l.arrow.visible = on; if (on) { const [x2, y2] = way(m.road + m.side, ROAD - m.at + 0.45), a = Math.atan2(y2 - v, x2 - u); l.arrow.x = u + Math.cos(a) * 52; l.arrow.y = v + Math.sin(a) * 52; l.arrow.angle = a * 57.2958; } }
    }
    for (let i = shots.length - 1; i >= 0; i--) { const q = shots[i]; q.t += d / q.span; const l = looks.get(q.id); if (l && !q.grow) { q.x1 = l.x; q.y1 = l.y; } const e = clamp(q.t, 0, 1); q.a.x = q.x0 + (q.x1 - q.x0) * e; q.a.y = q.y0 + (q.y1 - q.y0) * e; if (q.grow) { q.a.scaleX = q.a.scaleY = 0.4 + q.grow * e; q.a.alpha = 1 - e * 0.8; } if (q.t >= 1) { q.a.kill(); shots.splice(i, 1); } }
    const near = Array(SEATS).fill(0) as number[]; for (const m of n.men) near[m.road] = Math.max(near[m.road], m.at); lamps.forEach((a, i) => { const q = clamp((near[i] - 4) / 5.5, 0, 1); a.alpha += (q * (0.82 + 0.18 * Math.sin(ctx.time.now * 3 + i)) - a.alpha) * Math.min(1, d * 7); a.scaleX = a.scaleY = 0.8 + 0.3 * q; });
    const part = 1 - (n.list.length - n.next + n.men.length) / n.list.length; shown += (part - shown) * Math.min(1, d * 4); bar.scaleX = Math.max(0.03, shown); bar.x = 130 - 170 * (1 - Math.max(0.03, shown));
  });
  function finish(): void { over = true; say(''); if (hand?.alive) hand.kill(); for (const q of arrows) for (const a of q) if (a.alive) a.kill(); void s.wait(0.7).then(() => dawn(s, { go: go, night: n, seats: seats, ring: ring })); }
  void T_COLOR;
}
