// A room: two people whose guns are wired the wrong way round, three waves of things that have come alive.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, TALL, WIDE, Z } from './art';
import { Heap, kit, L, Scene, wins } from './common';
import { begin, BIG_BOX, helpFor, KINDS, MENDS, open, PEG, Peg, REST, ROOMS, STEP, step, STILL, TOGETHER, type Act, type Did, type Guest, type Kind, type World } from './rules';
import { hear } from './sounds';
import { clamp, easeBack } from './stage';
import { BARK, GUEST, PAIR, TIPS, WITH_PEG, type Word } from './words';

const BY = -36, X = (x: number): number => (x - 7) * Z, Y = (y: number): number => BY + (y - 4.5) * Z, DEG = 180 / Math.PI, SIDE = ['o', 'g'] as const, TOP = 324;
/** What is drawn: the world, or one moment of it that was kept for looking at again. */
type View = Pick<World, 'folk' | 'guests' | 'corks' | 'papers'>;
interface Shape { body: Actor; hat: Actor; gun: Actor; shade: Actor; aim: Actor; dots: Actor[]; mood: number; t: number; back: number }
interface Thing { a: Actor; shade: Actor; mark?: Actor; ring?: Actor; bar?: Actor; under?: Actor; t: number; flip: number }
const FIRST: Partial<Record<Kind, number>> = {}; ROOMS.forEach((r, i) => r.waves.forEach((w) => w.forEach(([k]) => { FIRST[k] ??= i; })));

export function room(ctx: Ctx): void { const s = new Scene(ctx, 'room'), { kept } = s; kept.run ??= { n: kept.at, wave: 0, sat: false }; new Play(s, kept.run); }

class Play {
  private s: Scene; private n: number; private w: World; private wave: number; private mode: 'ready' | 'play' | 'rest' | 'again' | 'end' = 'ready'; private peg: Peg | null; private help: { hearts: number; fewer: number };
  private people: [Shape, Shape]; private things = new Map<number, Thing>(); private corks = new Map<number, Actor>(); private papers = new Map<number, Actor>(); private debt = 0; private t = 0; private heard: Record<string, number> = {}; private bar = new Heap(); private tip = new Heap(); private tipFor = 0; private hearts: Actor[][] = [[], []]; private call: { h: Heap; who: 0 | 1; t: number; all: Actor[] } | null = null; private quiet = 4;
  private lock = 0; private walker: { id: number; x: number; y: number } | null = null; private toward = { x: 0, y: 0 }; private mouse = { x: 1e9, y: 1e9, on: false }; private spin = [0, 0]; private goal: Actor; private lesson = -1; private asked = 0; private acts: [Act, Act] = [{ ...STILL }, { ...STILL }]; private ups = 0;
  private film: View[] = []; private best: View[] = []; private bestIn = 0; private bestIs = 0; private reel = 0; private count: Actor | null = null; private pause: Actor[] = [];
  constructor(s: Scene, run: { n: number; wave: number; sat: boolean }) {
    this.s = s; const { art, kept, ctx } = s, n = this.n = run.n; this.wave = run.wave; s.steer = true; this.help = helpFor(kept.goes[n] ?? 1); this.w = open(kit(kept, this.help.hearts), Math.floor(ctx.random.next() * 1e9)); this.w.sat = run.sat; this.w.own = kept.own; this.peg = kept.two ? null : new Peg(1, PEG, () => ctx.random.next());
    s.pic(art.get('page'), 0, 0, L.back, { width: 1660, height: 760 }); s.pic(art.get('room-' + (n + 1)), 0, BY, L.floor, { width: WIDE + 26, height: TALL + 26 }); this.goal = s.pic(art.get('ring'), 0, 0, L.air - 2, { width: 104, height: 104 }); this.goal.visible = false;
    this.pause = s.button({ x: -567, y: TOP - 4, w: 92, h: 66, icon: art.get('bars'), iconSize: 40, layer: L.hud, tag: 'pause', go: () => this.stop() }).all; s.onBack = () => { if (!s.deep) this.stop(); };
    const one = (i: 0 | 1): Shape => { const who = SIDE[i], pic = i && this.peg ? 'p' : who; return { shade: s.pic(art.get('shade'), 0, 0, L.mark, { width: 82, height: 30 }), body: s.pic(art.get(`body-${pic}-0`), 0, 0, L.folk, { width: 77, height: 94 }), hat: s.pic(art.get(`hat-${kept.wear[i]}-${who}`), 0, 0, L.folk, { width: 90, height: 80 }), gun: s.pic(art.get('gun-' + who), 0, 0, L.folk, { width: 96, height: 41 }), aim: s.pic(art.get('aim-' + who), 0, 0, L.air - 4, { width: 230, height: 16 }), dots: Array.from({ length: this.w.kit.store }, () => s.dot(0, 0, 8, C.ink, L.air - 6)), mood: 0, t: 0, back: 0 }; }; this.people = [one(0), one(1)]; for (const p of this.people) for (const d of [...p.dots]) { const f = s.dot(0, 0, 5, C.paper, L.air - 5); p.dots.push(f); }
    for (const i of [0, 1] as const) this.card(i); this.head(); s.each((dt) => this.step(dt)); s.warm(() => [...new Set(ROOMS[n].waves.flat().map(([k]) => k))].flatMap((k) => k === 's' ? ['lid-o', 'lid-g'] : k === 'p' ? ['sock-o-1', 'sock-o-2', 'sock-g-1', 'sock-g-2'] : [k + '-1', k + '-2']).concat(['mark-o', 'mark-g', 'paper', 'cork-o', 'cork-g', 'pop', 'bang', 'tink', 'puff', 'fold', 'back', 'call', ...[0, 1, 2, 3].flatMap((k) => ['body-o-' + k, (this.peg ? 'body-p-' : 'body-g-') + k])])); this.draw(this.w, 0); this.door();
  }
  private get other(): string { return this.peg ? 'p' : 'g'; }
  private ping(name: string, volume = 0.4, rate = 1): void { if (this.t - (this.heard[name] ?? -9) < 0.06) return; this.heard[name] = this.t; hear(this.s.ctx, name, { volume: volume, rate: rate }); }

  // ───────── round the room ─────────

  private card(i: 0 | 1): void { const { s } = this, x = i ? 567 : -567; s.plate(i ? 'card1' : 'card0', x, 40, 132, 400, L.hud); s.pic(s.art.get('face-' + (i ? this.other : 'o')), x, 160, L.hud + 1, { width: 122, height: 122 }); s.text(x, 78, i ? s.word(this.peg ? 'who2' : 'who1') : s.word(this.peg ? 'you' : 'who0'), 28, C.paper, L.hud + 1); for (let k = 0; k < this.w.kit.hearts; k++) this.hearts[i].push(s.pic(s.art.get('heart'), x - 29 + (k % 2) * 58, 26 - Math.floor(k / 2) * 46, L.hud + 1, { width: 48, height: 46 })); }
  private head(): void { const { s, bar: h } = this; h.clear(); h.add(s.plate('dark', 567, TOP - 4, 132, 60, L.hud)); h.add(s.text(567, TOP - 4, `${this.wave + 1} / 3`, 32, C.paper, L.hud + 1)); if (this.tip.busy) return; h.add(s.sign(0, TOP + 2, s.line(ROOMS[this.n].name), 38, C.paper, L.hud, { line: C.ink, width: 7 })); }
  /** One line in the strip above the room. */
  private hint(text: string, span: number): void { const { s, tip: h } = this; h.clear(); s.tag(0, TOP - 2, text, 29, L.hud + 2, 'tip', 980).forEach((a) => h.add(a)); this.tipFor = span; this.head(); }
  /** Something short, above a head. */
  private bark(who: 0 | 1, key: string): void { if (this.quiet > 0 || this.call) return; const { s } = this, all = BARK[key], h = new Heap(), made = s.tag(0, 0, s.line(all[Math.floor(s.ctx.random.next() * all.length)]), 25, L.air + 10, 'tip', 330); made.forEach((a) => h.add(a)); this.call = { h: h, who: who, t: 0, all: made }; this.quiet = 5; hear(s.ctx, 'talk', { volume: 0.3, rate: who ? (this.peg ? 0.7 : 1.25) : 1 }); }

  // ───────── before it starts ─────────

  private door(): void {
    const { s, n } = this, { art, kept } = s, h = new Heap(), z = L.sheet, kinds = [...new Set(ROOMS[n].waves.flat().map(([k]) => k))].sort((a, b) => FIRST[b]! - FIRST[a]!), fresh = kinds.find((k) => FIRST[k] === n), two = !this.peg, [who, text] = (two ? PAIR : WITH_PEG)[n], first = n === 0 && !kept.won[0], how = first || two && n < 3; s.deep = 1; h.add(s.veil(0.35)); h.add(s.plate('sheet', 0, 0, 940, 560, z));
    h.add(s.sign(0, 222, `${s.word('room', n + 1)}　${s.line(ROOMS[n].name)}`, 38, C.ink, z + 1)); s.talk(h, who ? this.other : 'o', s.line(text), 66, 118, 640, z + 1);
    if (how) {
      const box = (x: number, w: number, kind: string, ink: string, lines: string[]): void => { h.add(s.plate(kind, x, -66, w, 190, z + 1)); lines.forEach((t, i) => { const size = i ? 23 : two ? 26 : 30; h.add(s.text(x, lines.length > 1 ? -34 - i * 82 : -66, s.wrapped(t, size, w - 40), size, ink, z + 2)); }); }, { input } = s.ctx, mine = (): string[] => input.device === 'touch' ? [s.word('howTouch', two ? s.word('who1') : s.word('who2'))] : input.device === 'pad' ? [s.word('howPad')] : [s.word('how1'), s.word('how1b')];
      if (two) { box(-222, 420, 'card0', C.ink, mine()); box(222, 420, 'two', C.ink, input.pads > 1 ? [s.word('howPad')] : [s.word('how2')]); } else { box(-150, 560, 'main', C.ink, mine()); h.add(s.pic(art.get('w-1'), 270, -44, z + 2, { width: 150, height: 113 })); h.add(s.text(270, -128, s.line(GUEST.w[0]), 30, C.ink, z + 2)); }
    } else if (fresh) { h.add(s.plate('main', 0, -64, 860, 196, z + 1)); const big = fresh === 'k' ? 190 : 150; if (fresh === 's') { for (const i of [0, 1]) { const a = h.add(s.pic(art.get('lid-' + SIDE[i]), -340 + i * 118, -64, z + 2, { width: 112, height: 112 })), m = h.add(s.pic(art.get('mark-' + SIDE[i]), -332 + i * 118, -64, z + 3, { width: 42, height: 42 })); if (i) { a.angle = 180; m.x -= 16; } } } else if (fresh === 'p') [0, 1].forEach((i) => h.add(s.pic(art.get(`sock-${SIDE[i]}-1`), -340 + i * 108, -64, z + 2, { width: 114, height: 135 }))); else h.add(s.pic(art.get(fresh + '-1'), -300, -64, z + 2, { width: big, height: big * (fresh === 'k' ? 1.05 : fresh === 'v' ? 1.4 : fresh === 'w' ? 0.76 : 1) })); if (fresh === 'v') h.add(s.pic(art.get('paper'), -200, -20, z + 2, { width: 50, height: 50 })); h.add(s.text(110, 0, s.line(GUEST[fresh][0]), 36, C.ink, z + 2)); h.add(s.text(110, -86, s.wrapped(s.line(GUEST[fresh][1]), 28, 560), 28, C.ink, z + 2)); }
    else kinds.forEach((k, i) => { const gap = Math.min(240, 890 / kinds.length), x = (i - (kinds.length - 1) / 2) * gap; h.add(s.plate('soft', x, -64, gap - 18, 180, z + 1)); h.add(s.pic(art.get(k === 's' ? 'lid-o' : k === 'p' ? 'sock-g-1' : k + '-1'), x, -44, z + 2, k === 'k' ? { width: 104, height: 110 } : k === 'v' ? { width: 68, height: 110 } : k === 'w' ? { width: 120, height: 90 } : k === 'p' ? { width: 88, height: 104 } : { width: 92, height: 92 })); if (k === 's') h.add(s.pic(art.get('mark-o'), x + 6, -44, z + 3, { width: 34, height: 34 })); h.add(s.text(x, -128, s.line(GUEST[k][0]), 26, C.ink, z + 2)); });
    const go = (): void => { h.clear(); s.deep = 0; s.steer = false; this.start(); }; s.onBack = () => this.away(); h.add(s.button({ x: 90, y: -218, w: 380, h: 92, label: s.word('ready'), size: 38, kind: 'main', layer: z + 1, tag: 'ready', go: go })); h.add(s.button({ x: -260, y: -218, w: 230, h: 84, label: s.word('map'), size: 29, kind: 'button', layer: z + 1, tag: 'away', go: () => this.away() })); s.lead('ready'); s.ctx.platform.mayLeave(true); hear(s.ctx, 'talk', { volume: 0.4, rate: who ? (this.peg ? 0.7 : 1.25) : 1 });
  }
  private away(): void { const { s } = this; if (!this.wave) s.kept.run = null; s.save(); s.ctx.goto('map'); }
  private start(): void {
    const { s, w, n } = this; s.onBack = () => { if (!s.deep) this.stop(); }; s.ctx.platform.mayLeave(false); this.mode = 'play'; this.lock = 0; this.debt = 0; begin(w, ROOMS[n], this.wave, this.help.fewer); this.head(); this.ping('door', 0.5); this.quiet = 2.5; s.ctx.platform.event?.('level_start', { level: n + 1 });
    if (!n && !this.wave && !s.kept.won[0] && this.peg) { this.lesson = 0; this.asked = w.folk[0].walked; for (const d of w.due) d.at += 60; this.hint(s.line(TIPS.walk), 99); }
  }

  // ───────── hands ─────────

  private hands(dt: number): void {
    const { s, w } = this, { input } = s.ctx, [a, b] = this.acts, solo = !!this.peg, legs = input.stick('move'), more = input.stick('move2'), p = input.pointer;
    a.x = legs.x + (solo ? more.x : 0); a.y = legs.y + (solo ? more.y : 0); a.aim = null; a.fire = input.down('fire') || input.down('fireR') || solo && input.down('fire2'); a.turn = this.twist(0, input.down('left'), input.down('right'), dt);
    // Fingers: dragging walks, wherever it begins; a tap on a guest sends the other one's gun after it.
    if (input.device === 'touch') {
      for (const f of input.pointers) { if (f.pressed && !s.over(f.x, f.y)) { const g = this.under(f.x, f.y); if (g) { this.lock = g.id; this.ping('lock', 0.35); } if (!this.walker) { this.walker = { id: f.id, x: f.x, y: f.y }; this.toward = { x: 0, y: 0 }; } } if (this.walker?.id === f.id) { if (!f.down) this.walker = null; else { let x = f.x - this.walker.x, y = f.y - this.walker.y; const d = Math.hypot(x, y); if (d > 74) { this.walker.x = f.x - x / d * 74; this.walker.y = f.y - y / d * 74; x *= 74 / d; y *= 74 / d; } this.toward = d < 12 ? { x: 0, y: 0 } : { x: x / 52, y: y / 52 }; } } }
      if (this.walker) { a.x = this.toward.x; a.y = this.toward.y; }
      const g = w.guests.find((v) => v.id === this.lock), c = w.folk[w.own ? 0 : 1]; if (g) { const t = Math.hypot(g.x - c.x, g.y - c.y) / 14, x = g.x + (g.stun > 0 ? 0 : g.vx * t) - c.x, y = g.y + (g.stun > 0 ? 0 : g.vy * t) - c.y; a.aim = Math.atan2(y, x); const soft = g.kind !== 's' || Math.abs(Math.atan2(Math.sin(Math.atan2(y, x) - g.face), Math.cos(Math.atan2(y, x) - g.face))) < 1; a.fire = soft && c.load > 0 && Math.hypot(x, y) < 8.2 && Math.abs(Math.atan2(Math.sin(a.aim - c.gun), Math.cos(a.aim - c.gun))) < 0.08; } else this.lock = 0;
    } else {
      this.walker = null; const st = input.stick('aim'); if (Math.hypot(st.x, st.y) > 0.4) { a.aim = Math.atan2(st.y, st.x); this.mouse.on = false; } else if (input.device === 'keys') { if (a.turn) this.mouse.on = false; if (p.pressed || Math.hypot(p.x - this.mouse.x, p.y - this.mouse.y) > 3 && this.mouse.x < 1e8) this.mouse.on = true; this.mouse.x = p.x; this.mouse.y = p.y; if (this.mouse.on) { const c = w.folk[w.own ? 0 : 1]; a.aim = Math.atan2(p.y - Y(c.y) - 12, p.x - X(c.x)); if (p.down && !s.over(p.x, p.y)) a.fire = true; if (input.down('follow')) { const m = w.folk[0], x = p.x - X(m.x), y = p.y - Y(m.y), d = Math.hypot(x, y); if (d > 24) { a.x = x / d; a.y = y / d; } } } }
    }
    if (solo) return; b.x = more.x; b.y = more.y; b.aim = null; b.fire = input.down('fire2') || input.down('fireR2'); b.turn = this.twist(1, input.down('left2'), input.down('right2'), dt); const st = input.stick('aim2'); if (Math.hypot(st.x, st.y) > 0.4) b.aim = Math.atan2(st.y, st.x);
  }
  /** A short tap turns a gun a little, holding turns it fast. */
  private twist(i: number, left: boolean, right: boolean, dt: number): number { if (left === right) { this.spin[i] = 0; return 0; } this.spin[i] += dt; return (left ? 1 : -1) * (this.spin[i] < 0.12 ? 1 : Math.min(5, 1.6 + this.spin[i] * 9)); }
  private under(x: number, y: number): Guest | undefined { let best: Guest | undefined, far = 74; for (const g of this.w.guests) { const d = Math.max(0, Math.hypot(X(g.x) - x, Y(g.y) + 10 - y) - (g.kind === 'k' ? 60 : 0)); if (d < far) { far = d; best = g; } } return best; }

  // ───────── time ─────────

  private step(dt: number): void {
    const { s, w } = this; this.t += dt; if (s.deep && this.mode !== 'again') { this.draw(this.w, 0); return; } if (this.tip.busy && (this.tipFor -= dt) <= 0) { this.tip.clear(); this.head(); } this.quiet -= dt; this.speak(dt);
    if (this.mode === 'again') { this.reel += dt; const at = Math.min(this.best.length - 1, Math.floor(this.reel * 30)); this.draw(this.best[at], dt); const { input } = s.ctx; if (this.reel > this.best.length / 30 + 0.4 || this.reel > 0.5 && (input.pointer.pressed || input.pressed('fire') || input.pressed('fire2'))) this.finish(); return; }
    if (this.mode === 'end') { this.draw(this.w, dt); return; }
    this.hands(dt); this.debt = Math.min(0.1, this.debt + dt); while (this.debt >= STEP) { this.debt -= STEP; if (this.peg) this.acts[1] = this.peg.think(w, STEP); if (this.mode === 'rest') { w.over = ''; step(w, this.acts, (d) => this.did(d)); w.over = ''; } else step(w, this.acts, (d) => this.did(d)); if (this.mode === 'play' && w.over) break; }
    if (this.mode === 'play') { if (Math.floor(this.t * 30) !== Math.floor((this.t - dt) * 30)) { this.film.push({ folk: [{ ...w.folk[0] }, { ...w.folk[1] }], guests: w.guests.map((g) => ({ ...g })), corks: w.corks.map((c) => ({ ...c })), papers: w.papers.map((c) => ({ ...c })) }); if (this.film.length > 90) this.film.shift(); } if (this.bestIn > 0 && (this.bestIn -= dt) <= 0) this.best = this.film.slice(); this.teach(); if (w.over) { this.draw(w, dt); this.done(w.over === 'won'); return; } }
    else if (this.mode === 'rest') { const left = REST - this.t; this.count?.setText(String(Math.max(1, Math.ceil(left)))); if (left <= 0) { this.count?.kill(); this.count = null; this.start(); } }
    this.draw(w, dt);
  }
  private teach(): void {
    const { s, w } = this; if (this.lesson < 0) return;
    if (this.lesson === 0 && w.folk[0].walked - this.asked > 3.5) { this.lesson = 1; for (const d of w.due) d.at -= 58; w.due.forEach((d) => { d.at = Math.max(d.at, w.t + 0.4); }); this.hint(s.line(TIPS.aim), 99); } else if (this.lesson === 1 && w.guests.length && this.acts[0].aim !== null) { this.lesson = 2; this.asked = this.t; } else if (this.lesson === 2 && this.t - this.asked > 3) { this.lesson = -1; this.hint(s.line(TIPS.shoot), 6); }
  }
  /** What the partner calls out, so that the two can work together. */
  private speak(dt: number): void {
    const c = this.call; if (c) { c.t += dt; if (c.t > 2) { c.h.clear(); this.call = null; } } if (this.quiet > 0 || this.mode !== 'play') return; const [a, b] = this.w.folk; if (a.down && !b.down) { this.bark(1, 'up'); return; } if (b.down && !a.down) { this.bark(1, 'down'); return; } if (b.load === 0 && !b.down) { this.bark(1, 'dry'); return; } if (!this.peg) return;
    const g = this.w.guests.find((v) => v.kind === 's' && v.age < 6 && Math.hypot(v.x - (v.who ? b : a).x, v.y - (v.who ? b : a).y) < 5); if (g) { this.bark(1, g.who ? 'me' : 'you'); this.quiet = 11; }
  }
  private did(d: Did): void {
    const { s, w } = this, { art } = s;
    if (d.t === 'shot') { const b = w.folk[d.who], p = this.people[d.who], x = X(b.x) + Math.cos(b.gun) * 46, y = Y(b.y) + 52 + Math.sin(b.gun) * 46; p.back = 1; this.ping('shot' + d.who, 0.32); this.fly('puff', x, y, 34, 0.25); } else if (d.t === 'wind') this.ping('wind', d.who ? 0.12 : 0.22, d.who ? 0.85 : 1); else if (d.t === 'dry') this.ping('dry', 0.2);
    else if (d.t === 'hurt') { this.ping('hurt', 0.5); this.show(d.who); if (!this.bestIs) { this.bestIn = 0.9; } } else if (d.t === 'sit') { this.ping('sit', 0.5); this.show(d.who); this.quiet = 0; this.hint(s.line(d.who === 0 || !this.peg ? TIPS.lost : TIPS.help), 5); } else if (d.t === 'rise') { this.ping('rise', 0.5); this.ups++; this.show(d.who); }
    else if ('id' in d) {
      const x = X(d.x), y = Y(d.y) + 12; if (d.t === 'hit') { this.ping('hit', 0.32); this.fly('pop', x, y, 62, 0.22); } else if (d.t === 'tink') { this.ping('tink', 0.3); this.fly('tink', x, y, 48, 0.25); } else if (d.t === 'gone') { this.ping(d.kind === 'k' ? 'fall' : 'gone', 0.4); this.fly('puff', x, y, d.kind === 'k' ? 190 : 80, 0.4); this.leave(x, y, d.kind === 'k' ? 120 : 58); } else if (d.t === 'lit') this.ping('lit', 0.35); else if (d.t === 'throw') this.ping('throw', 0.25);
      else if (d.t === 'both') { this.ping('both', 0.5); this.bestIn = 1; this.bestIs = 1; const a = s.pic(art.get('bang'), x, y + 10, L.air + 4, { width: 200, height: 166 }), all = BARK.both, t = s.sign(x, y + 12, s.line(all[Math.floor(s.ctx.random.next() * all.length)]), 34, C.red, L.air + 5); void s.run(0.16, (k) => { a.scaleX = a.scaleY = t.scaleX = t.scaleY = 0.5 + 0.5 * easeBack(k); }).then(() => s.wait(0.5)).then(() => { a.kill(); t.kill(); }); } else if (d.t === 'come') this.fly('puff', x, y, 70, 0.35);
    }
  }
  private fly(name: string, x: number, y: number, z: number, span: number): void { const { s } = this, a = s.pic(s.art.get(name), x, y, L.air, { width: z, height: z * 0.9 }); void s.run(span, (k) => { a.scaleX = a.scaleY = 0.6 + 0.5 * k; a.alpha = k < 0.5 ? 1 : 2 - 2 * k; }).then(() => a.kill()); }
  /** What is left of a guest: clean washing, nicely folded. */
  private leave(x: number, y: number, z: number): void { const { s } = this, a = s.pic(s.art.get('fold'), x, y - 10, L.mark + 1, { width: z, height: z * 0.74 }); void s.run(0.25, (k) => { a.scaleX = a.scaleY = 0.4 + 0.6 * easeBack(k); }).then(() => s.wait(1.4)).then(() => s.run(0.4, (k) => { a.alpha = 1 - k; })).then(() => a.kill()); }
  private show(i: 0 | 1): void { this.hearts[i].forEach((a, k) => a.setImage(this.s.art.get(k < this.w.folk[i].hearts ? 'heart' : 'noheart'))); }

  // ───────── what is seen ─────────

  private draw(v: View, dt: number): void {
    const { s } = this, { art } = s;
    v.folk.forEach((b, i) => {
      const p = this.people[i], x = X(b.x), y = Y(b.y), pic = i && this.peg ? 'p' : SIDE[i], going = Math.hypot(b.vx, b.vy) > 0.1, z = L.folk + Math.round((9 - b.y) * 32); p.t = going ? p.t + dt * 7 : 0; const f = b.down ? 3 : going ? 1 + Math.floor(p.t) % 2 : 0, hop = going ? Math.abs(Math.sin(p.t * Math.PI)) * 3 : 0, low = b.down ? 14 : 0; p.back = Math.max(0, p.back - dt * 7);
      p.body.setImage(art.get(`body-${pic}-${f}`)); p.body.x = x; p.body.y = y - 4 + hop; p.hat.x = x; p.hat.y = y + 40 + hop - low - (b.down ? 7 : 0); p.hat.angle = Math.cos(b.gun) * -6; p.gun.x = x - Math.cos(b.gun) * p.back * 7; p.gun.y = y + 52 + hop - low - Math.sin(b.gun) * p.back * 7; p.gun.angle = b.gun * DEG; p.gun.scaleY = Math.cos(b.gun) < 0 ? -1 : 1; p.body.layer = z; p.hat.layer = z + 1; p.gun.layer = z + 2; p.shade.x = x; p.shade.y = y - 42; const soft = b.safe > 0 && !b.down ? 0.55 : 1; for (const a of [p.body, p.hat, p.gun]) a.alpha = soft;
      const far = 158, mine = this.peg ? i === (this.w.own ? 0 : 1) : true; p.aim.visible = !b.down && this.mode !== 'again'; p.aim.x = x + Math.cos(b.gun) * far; p.aim.y = y + 40 + Math.sin(b.gun) * far; p.aim.angle = b.gun * DEG; p.aim.alpha = mine ? 1 : 0.3; const store = this.w.kit.store, wide = Math.min(20, 100 / store); for (let k = 0; k < store; k++) { const d = p.dots[k], o = p.dots[store + k]; d.x = o.x = x + (k - (store - 1) / 2) * wide; d.y = o.y = y - 58; d.visible = o.visible = !b.down; d.layer = L.air - 6; o.layer = L.air - 5; o.scaleX = o.scaleY = k < b.load ? 1.15 : 0.55; o.alpha = k < b.load ? 1 : 0.35; }
      if (b.down) { const g = b.up / 3; p.dots.forEach((d, k) => { d.visible = k < store ? k / store < g : false; d.scaleX = d.scaleY = 1.2; }); } else p.dots.slice(0, store).forEach((d) => { d.scaleX = d.scaleY = 1; });
    });
    if (this.call) { const b = v.folk[this.call.who], w = this.call.all[0].width / 2, x = clamp(X(b.x), -WIDE / 2 + w, WIDE / 2 - w), y = Math.min(TOP - 70, Y(b.y) + 112); this.call.all.forEach((a) => { a.x = x; a.y = y; }); }
    const seen = new Set<number>(); for (const g of v.guests) { seen.add(g.id); this.guest(g, dt); } for (const [id, t] of this.things) if (!seen.has(id)) { for (const a of [t.a, t.shade, t.mark, t.ring, t.bar, t.under]) a?.kill(); this.things.delete(id); }
    const c1 = new Set<number>(); for (const c of v.corks) { c1.add(c.id); let a = this.corks.get(c.id); if (!a) { a = s.pic(art.get('cork-' + SIDE[c.from]), 0, 0, L.air - 1, { width: 42, height: 27 }); this.corks.set(c.id, a); } const gone = 8 - c.left; a.x = X(c.x); a.y = Y(c.y) + 12 + 40 * Math.max(0, 1 - gone / 2); a.angle = Math.atan2(c.dy, c.dx) * DEG; } for (const [id, a] of this.corks) if (!c1.has(id)) { a.kill(); this.corks.delete(id); }
    const p1 = new Set<number>(); for (const c of v.papers) { p1.add(c.id); let a = this.papers.get(c.id); if (!a) { a = s.pic(art.get('paper'), 0, 0, L.air - 3, { width: 46, height: 46 }); this.papers.set(c.id, a); } a.x = X(c.x); a.y = Y(c.y) + 10; a.angle = c.left * 100; } for (const [id, a] of this.papers) if (!p1.has(id)) { a.kill(); this.papers.delete(id); }
    const g = this.lock && this.mode === 'play' ? v.guests.find((o) => o.id === this.lock) : undefined; this.goal.visible = !!g; if (g) { this.goal.x = X(g.x); this.goal.y = Y(g.y) + 8; this.goal.scaleX = this.goal.scaleY = g.kind === 'k' ? 1.7 : 1; }
  }
  private guest(g: Guest, dt: number): void {
    const { s } = this, { art } = s, k = g.kind; let t = this.things.get(g.id); const x = X(g.x), y = Y(g.y) + 10, z = L.folk + Math.round((9 - g.y) * 32), side = SIDE[g.who];
    if (!t) {
      const [w, h, name] = ({ w: [88, 66, 'w-1'], f: [58, 58, 'f-1'], s: [88, 88, 'lid-' + side], p: [80, 95, `sock-${side}-1`], v: [68, 110, 'v-1'], k: [170, 178, 'k-1'] } as Record<Kind, [number, number, string]>)[k]; t = { a: s.pic(art.get(name), x, y, z, { width: w, height: h }), shade: s.pic(art.get('shade'), x, y, L.mark, { width: w * 0.95, height: w * 0.34 }), t: g.id * 0.37, flip: 1 }; if (k === 's') t.mark = s.pic(art.get('mark-' + side), x, y, z + 1, { width: 36, height: 36 }); if (k === 'p') { t.ring = s.pic(art.get('ring'), x, y, L.air - 2, { width: 100, height: 100 }); t.ring.visible = false; } if (k === 'k') { t.under = s.box(x, y, 126, 16, C.ink, L.air, 4); t.bar = s.box(x, y, 118, 9, C.red, L.air + 1, 2); } this.things.set(g.id, t);
    }
    if (g.stun <= 0) t.t += dt * KINDS[k].speed * 4; const f = 1 + Math.floor(t.t) % 2, tall = k === 's' || k === 'f' ? 26 : k === 'k' ? 84 : k === 'v' ? 48 : k === 'p' ? 42 : 28; if (Math.abs(g.vx) > 0.2) t.flip = g.vx > 0 ? 1 : -1; const come = Math.min(1, g.age * 3); t.a.x = t.shade.x = x; t.a.y = y; t.shade.y = y - tall; t.a.layer = z; t.a.alpha = come;
    if (k === 's') { t.a.angle = g.face * DEG; t.mark!.x = x + Math.cos(g.face) * 6; t.mark!.y = y + Math.sin(g.face) * 6; t.mark!.layer = z + 1; } else { t.a.setImage(art.get(k === 'p' ? `sock-${side}-${f}` : `${k}-${f}`)); t.a.scaleX = t.flip; if (g.stun > 0 && k !== 'f') t.a.scaleY = 0.88; else t.a.scaleY = 1; }
    if (t.ring) { t.ring.visible = g.lit > 0; if (g.lit > 0) { t.ring.x = x; t.ring.y = y; t.ring.scaleX = t.ring.scaleY = 0.55 + 0.6 * g.lit / TOGETHER; } } if (t.bar) { const q = clamp(g.hp / g.max, 0, 1); t.under!.x = x; t.under!.y = t.bar.y = y + 104; t.bar.scaleX = q; t.bar.x = x - 59 * (1 - q); }
  }

  // ───────── after a wave ─────────

  private done(won: boolean): void {
    const { s, w, n } = this, { kept } = s; this.lock = 0; for (const c of [w.corks, w.papers]) c.length = 0; if (this.bestIn > 0) { this.best = this.film.slice(); this.bestIn = 0; }
    if (won && this.wave < 2) { this.wave++; kept.run = { n: n, wave: this.wave, sat: w.sat }; s.save(); this.mode = 'rest'; this.t = 0; this.heard = {}; for (const i of [0, 1] as const) { const b = w.folk[i]; b.down = false; b.hearts = w.kit.hearts; b.up = 0; this.show(i); } hear(s.ctx, 'fine', { volume: 0.45 }); this.hint(s.word('rest'), REST - 0.5); this.head(); this.count = s.sign(0, 60, String(REST), 130, C.paper, L.mark + 2, { line: C.ink, width: 14 }); this.count.alpha = 0.85; return; }
    if (!won) { kept.goes[n] = (kept.goes[n] ?? 1) + 1; kept.run = null; s.save(); hear(s.ctx, 'lost', { volume: 0.5 }); this.mode = 'end'; void s.wait(1.1).then(() => this.end(false, 0)); return; }
    hear(s.ctx, 'won', { volume: 0.55 }); if (this.best.length > 40) { this.mode = 'again'; this.reel = 0; this.tip.clear(); this.hint('▶ ' + s.word('replay'), 9); } else this.finish();
  }
  private finish(): void {
    const { s, w, n } = this, { kept } = s, first = !kept.won[n] && !kept.own, gain = first ? ROOMS[n].gain : 0, mate = kept.with[this.peg ? 0 : 1]; this.tip.clear(); this.head(); if (!kept.own) { kept.won[n] = true; if (!w.sat) kept.clean[n] = true; } kept.goes[n] = 1; kept.corks += gain; kept.run = null; mate.rooms++; mate.ups += this.ups; if (first) kept.at = Math.min(ROOMS.length - 1, n + 1); s.save(); s.ctx.platform.event?.('level_end', { level: n + 1 }); if (first && n === ROOMS.length - 1) { s.ctx.goto('end'); return; } this.end(true, gain);
  }
  private end(won: boolean, gain: number): void {
    const { s, n, w } = this, { kept, art } = s, h = new Heap(), z = L.sheet; this.mode = 'end'; s.deep = 1; s.steer = true; s.onBack = null; h.add(s.veil(0.45)); h.add(s.plate('sheet', 0, 0, 820, 560, z));
    const go = (to: 'again' | 'next' | 'map' | 'shop'): void => { if (to === 'map' || to === 'shop') { s.save(); s.ctx.goto(to); return; } const m = to === 'next' ? Math.min(ROOMS.length - 1, n + 1) : n; kept.at = m; kept.run = { n: m, wave: 0, sat: false }; s.save(); s.ctx.goto('room'); }, button = (x: number, word: Word, tag: string, kind: string, wide: number, to: 'again' | 'next' | 'map' | 'shop'): void => { h.add(s.button({ x: x, y: -200, w: wide, h: 94, label: s.word(word), size: 31, kind: kind, layer: z + 1, tag: tag, go: () => go(to) })); };
    const said = s.word(won ? 'won' : 'lost'); h.add(s.sign(0, said.includes('\n') ? 186 : 200, said, said.includes('\n') ? 42 : 50, C.ink, z + 1));
    if (won) {
      const ok = !w.sat && !kept.own, a = h.add(s.pic(art.get(ok ? 'badge' : 'nobadge'), -200, 20, z + 1, { width: 140, height: 140 })); void s.run(0.4, (k) => { if (a.alive) a.scaleX = a.scaleY = 0.5 + 0.5 * easeBack(k); }, 0.2); h.add(s.text(-200, -88, s.wrapped(s.word(ok ? 'clean' : 'cleanHow'), 27, 330), 27, C.soft, z + 1)); if (gain) { h.add(s.pic(art.get('cork'), 120, 36, z + 1, { width: 84, height: 84 })); h.add(s.sign(196, 36, '+' + gain, 50, C.ink, z + 1)); } if (w.both) h.add(s.text(160, -56, s.word('hits', w.both), 28, C.soft, z + 1));
      const some = gain > 0 && MENDS.some((m) => !kept.have.includes(m.id) && m.after <= wins(kept) && m.cost <= kept.corks) || gain > 0 && wins(kept) === BIG_BOX; button(-256, 'map', 'map', 'button', 230, 'map'); if (some) button(0, 'shop', 'shop', 'on', 236, 'shop'); else button(0, 'again', 'again', 'button', 230, 'again'); button(256, 'next', 'next', 'main', 236, 'next'); s.lead(some ? 'shop' : 'next');
    } else { h.add(s.pic(art.get('face-o'), -210, 20, z + 1, { width: 190, height: 190 })); h.add(s.pic(art.get('face-' + this.other), -50, 0, z + 1, { width: 190, height: 190 })); const more = helpFor(kept.goes[n] ?? 1).hearts; h.add(s.text(210, 16, s.wrapped(more ? s.word('more', more) : s.word('tryAgain'), 29, 330), 29, C.ink, z + 1)); button(-150, 'map', 'map', 'button', 270, 'map'); button(150, 'again', 'again', 'main', 270, 'again'); s.lead('again'); }
    s.ctx.platform.mayLeave(true);
  }
  private stop(): void { const { s, n } = this, { kept } = s; if (this.mode === 'ready' || this.mode === 'end' || this.mode === 'again') return; const rows: [Word, string, () => void][] = [['back', 'on', () => undefined], ['over', 'over', () => { kept.run = { n: n, wave: 0, sat: false }; s.save(); s.ctx.goto('room'); }], ['leave', 'leave', () => this.away()]]; s.sheet(rows, 'pause', 'keep'); }
}
