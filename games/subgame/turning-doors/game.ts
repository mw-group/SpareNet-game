// A night on the screen: the floor of the hotel, two people in it, the doors that swing, the sheets between the halves.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, DEPTH, SLANT, spot, TALL, unit, UNIT } from './art';
import { begin, done, houseOf, keysOf, L, Heap, Scene, target, win, type Run } from './common';
import { Butler, caught, folk, HOUSES, moves, net, play, ROUNDS, shut, start, think, type House, type Move, type Net, type State } from './rules';
import { hear } from './sounds';
import { ease, easeBack, lengthOf, Stage } from './stage';
import { PEOPLE, type Word } from './words';

/** The middle of the floor from left to right; the left column stays free for the one you play against. */
const MID = 128, LEFT = -520;
interface Leaf { a: Actor; door: number; add: number; k: number }

class Night extends Scene {
  private r: Run; private h: House; private n: Net; private u: number; private oy: number; private flip = false;
  private leaves: Leaf[] = []; private tiles: Actor[] = []; private ghosts: Actor[] = []; private men: Actor[] = []; private rings: Actor[] = []; private pud: Actor; private lamps: Actor[] = []; private hint = new Heap(); private side = new Heap(); private world = new Heap(); private demo: Actor | null = null;
  private choose: ((m: Move) => void) | null = null; private aim = -1; private held = -1; private seen = { x: 1e9, y: 1e9 }; private showing = false; private butler: Butler | null = null; private going = true; private hinted = 0;
  constructor(ctx: Ctx) {
    super(ctx, 'play'); const r = this.kept.run!; Stage.use2 = 'use'; this.steer = false; this.r = r; this.h = houseOf(r); this.n = net(this.h); this.u = unit(this.h); this.oy = 298 - (DEPTH * this.h.h / 2 + 0.55) * this.u; this.showing = (this.kept.lost[r.n] ?? 0) > 0 && r.mode === 'match'; if (r.who === 14) { this.butler = new Butler(this.n); }
    this.behind('night', 1660, 760); this.pud = this.pic(this.art.get('pudding'), 0, 0, L.air, { width: 56, height: 52 });
    this.button({ x: -590, y: 312, w: 84, h: 72, icon: this.art.get('bars'), iconSize: 38, layer: L.hud, tag: 'pause', go: () => this.pause() }); this.onBack = () => this.pause(); this.onGround = (x, y) => { const m = this.roomAt(x, y); if (m >= 0) this.press2(m); };
    this.each(() => this.point()); void this.loop();
  }
  // ───────── where things are ─────────
  private P(x: number, y: number): [number, number] { const [a, b] = spot(this.h, this.u, this.flip ? this.h.w - x : x, this.flip ? this.h.h - y : y); return [a + MID, b + this.oy]; }
  private mid(room: number): [number, number] { return this.P(room % this.h.w + 0.5, Math.floor(room / this.h.w) + 0.5); }
  /** What stands further down on the screen lies in front. */
  private depth(y: number): number { return L.folk + (this.flip ? this.h.h - y : y) * 20; }
  private roomAt(x: number, y: number): number { const v = this.h.h / 2 - (y - this.oy) / (DEPTH * this.u), q = (x - MID) / this.u + this.h.w / 2 + SLANT * (v - this.h.h / 2); if (v < 0 || q < 0 || v >= this.h.h || q >= this.h.w) return -1; const a = Math.floor(q), b = Math.floor(v); return this.flip ? (this.h.h - 1 - b) * this.h.w + this.h.w - 1 - a : b * this.h.w + a; }
  private get human(): boolean { return this.r.mode === 'duo' || (this.r.state.turn === 1) === (this.r.half === 0); }
  /** Who runs after and who runs, as numbers of `face`. */
  private get cast(): [number, number] { const other = this.r.mode === 'duo' ? 16 : this.r.who; return this.r.half === 0 ? [other, 15] : [15, other]; }
  /** Sets up the floor for this half. */
  private build(): void {
    const { art, h, u, r } = this, z = u / UNIT; this.world.clear(); this.leaves = []; this.tiles = []; this.men = []; this.rings = []; this.lamps = []; this.flip = r.half === 1; const W = this.world;
    W.add(this.pic(art.get(r.house ? 'house-x' + h.w : 'house-' + (r.n + 1)), MID, this.oy, L.floor));
    for (let i = 0; i < h.w * h.h; i++) { const [x, y] = this.mid(i), t = W.add(this.pic(art.get('tile-go'), x, y, L.sign, { width: 236 * z, height: 130 * z })); t.visible = false; this.tiles.push(t); const room = i; this.spot({ x: x, y: y, w: u * 0.76, h: u * 0.62, layer: 1, tag: 'r' + i, bare: true, alive: () => t.alive, go: () => this.press2(room), focus: () => this.look2(room) }); }
    if (h.stairs) for (const s of h.stairs) { const [x, y] = this.mid(s); W.add(this.pic(art.get('stairs'), x + u * 0.27, y + u * 0.12, L.sign + 2, { width: u * 0.4, height: u * 0.375 })); }
    for (const [a, b] of h.walls) { const x = a % h.w, y = Math.floor(a / h.w); if (b === a + 1) { const [p, q] = this.P(x + 1, y + 0.5); W.add(this.pic(art.get('wall-y'), p, q + TALL * u / 2, this.depth(y + 0.5) + 1, { width: 80 * z, height: 220 * z })); } else { const [p, q] = this.P(x + 0.5, y + 1); W.add(this.pic(art.get('wall-x'), p, q + TALL * u / 2, this.depth(y + 1), { width: 204 * z, height: 100 * z })); } }
    h.doors.forEach((d, i) => { const [x, y] = this.P(d.x + 1, d.y + 1); for (const add of [0, 1]) { const l: Leaf = { a: W.add(this.pic(art.get('leaf-0'), x, y + 0.2 * u, 0, { width: 394 * z, height: 330 * z })), door: i, add: add, k: 0 }; this.leaves.push(l); this.turnTo(l, (r.state.doors[i] + add) * 8); } W.add(this.pic(art.get('post'), x, y + 50 * z, this.depth(d.y + 1) + 0.6, { width: 44 * z, height: 120 * z })); });
    this.cast.forEach((who, i) => { this.rings.push(W.add(this.pic(art.get((this.r.mode === 'duo' ? i === r.state.turn : who === 15) ? 'me' : 'him'), 0, 0, L.sign + 3, { width: 0.7 * u, height: 0.345 * u }))); this.men.push(W.add(this.pic(art.get(this.figure(who, 0)), 0, 0, 0, { width: 0.72 * u, height: 0.96 * u }))); this.put(i, ...this.mid(r.state.at[i])); });
    const lit = target(r); if (lit < 12) W.add(this.plate('light', MID - 286 + lit * 22, 326, lit * 44 + 12, 62, L.hud)); for (let i = 0; i < 12; i++) this.lamps.push(W.add(this.pic(art.get('nolamp'), MID - 264 + i * 44, 326, L.hud + 1, { width: 38, height: 48 }))); if (lit === 12) W.add(this.pic(art.get('sun'), MID + 284, 326, L.hud + 1, { width: 60, height: 60 })); this.count();
  }
  private count(): void { this.lamps.forEach((a, i) => a.setImage(this.art.get(i < this.r.round ? 'lamp' : 'nolamp'))); }
  private put(i: number, x: number, y: number, up = 0): void { const m = this.men[i]; m.x = x; m.y = y + this.u * (0.3 + up); m.layer = L.folk + (this.h.h / 2 - (y - this.oy) / (DEPTH * this.u)) * 20 + 0.3; this.rings[i].x = x; this.rings[i].y = y - this.u * 0.08; if (i === 1) { this.pud.x = x; this.pud.y = m.y + this.u * 0.42; this.pud.layer = m.layer + 0.1; } }
  private turnTo(l: Leaf, k: number): void { l.k = ((k % 32) + 32) % 32; const v = (Math.round(l.k) + (this.flip ? 16 : 0)) % 32, d = this.h.doors[l.door]; l.a.setImage(this.art.get((d.stuck ? 'stuck-' : 'leaf-') + v)); const way = -Math.cos(v * Math.PI / 16); l.a.layer = this.depth(d.y + 1) + (way < -0.05 ? way * 10 - 0.5 : way > 0.05 ? way * 10 - 0.5 : 0.5); }
  // ───────── choosing a room ─────────
  private reach(s: State, who: 0 | 1): Set<number> { return new Set(moves(this.n, { ...s, turn: who }).map((m) => m.to)); }
  private marks(): void {
    for (const g of this.ghosts) g.kill(); this.ghosts = []; for (const l of this.leaves) l.a.alpha = 1; for (const t of this.tiles) t.visible = false; const s = this.r.state; if (!this.choose) return;
    const all = moves(this.n, s), m = all.find((v) => v.to === this.aim), next = m ? play(s, m) : s, theirs = this.showing ? this.reach(next, s.turn ? 0 : 1) : null, warn = s.turn === 1 && (this.kept.lost[this.r.n] ?? 0) >= 3 && this.r.mode === 'match';
    this.tiles.forEach((t, i) => { const can = all.some((v) => v.to === i), risky = warn && can && this.reach(play(s, all.find((v) => v.to === i)!), 0).has(i), name = m && i === this.aim ? 'aim' : risky ? 'bad' : theirs?.has(i) ? 'his' : can && i !== s.at[s.turn] ? 'go' : ''; if (name) { t.visible = true; t.setImage(this.art.get('tile-' + name)); } });
    if (m && m.by === 'push') for (const [d, to] of m.turns) for (const l of this.leaves) if (l.door === d) { l.a.alpha = 0.35; const p = this.pic(this.art.get('leaf-' + ((to + l.add) * 8 + (this.flip ? 16 : 0)) % 32), l.a.x, l.a.y, l.a.layer + 0.2, { width: 394 * this.u / UNIT, height: 330 * this.u / UNIT }); p.alpha = 0.85; this.ghosts.push(p); }
    if (m && m.to !== s.at[s.turn]) { const [x, y] = this.mid(m.to), who = this.cast[s.turn], g = this.pic(this.art.get(this.figure(who, 0)), x, y + this.u * 0.3, this.depth(Math.floor(m.to / this.h.w) + 0.5) + 0.2, { width: 0.72 * this.u, height: 0.96 * this.u }); g.alpha = 0.5; this.ghosts.push(g); }
  }
  private look2(room: number): void { if (!this.choose || this.aim === room) return; this.aim = room; this.marks(); }
  private press2(room: number): void {
    if (!this.choose) return; const p = this.ctx.input.pointer, s = this.r.state; if (!moves(this.n, s).some((m) => m.to === room)) { hear(this.ctx, 'nope', { volume: 0.4 }); this.tip(room === s.at[1 - s.turn] ? 'theirs' : 'notIn'); const lit = this.tiles.filter((t) => t.visible), z = lit.map((t) => t.scaleX); void this.run(0.6, (k) => lit.forEach((t, i) => { if (t.alive) t.scaleX = t.scaleY = z[i] * (1 + 0.14 * Math.sin(k * Math.PI)); })); return; }
    this.aim = room; this.marks(); if (p.pressed || p.down) { this.held = room; hear(this.ctx, 'move', { volume: 0.3 }); } else this.commit(room);
  }
  private commit(room: number): void { const m = moves(this.n, this.r.state).find((v) => v.to === room), f = this.choose; if (!m || !f) return; this.choose = null; this.steer = false; this.held = -1; this.aim = -1; this.marks(); f(m); }
  /** The finger is held down: the room under it shows what would happen; let go on it and it is done, slide away and nothing is. */
  private point(): void {
    if (this.deep) return; const p = this.ctx.input.pointer, { input } = this.ctx;
    if (this.choose) { if (input.pressed('stay')) { this.commit(this.r.state.at[this.r.state.turn]); return; } if (input.pressed('reach')) this.toggle(); }
    if (this.held >= 0) { const at = this.roomAt(p.x, p.y); if (p.down) { if (at !== this.aim) { this.aim = this.choose && moves(this.n, this.r.state).some((m) => m.to === at) ? at : -1; if (this.aim >= 0) this.held = this.aim; this.marks(); } } else { const go = this.aim; this.held = -1; if (go >= 0 && go === at) this.commit(go); else { this.aim = -1; this.marks(); } } return; }
    if (this.choose && input.device === 'keys' && (p.x !== this.seen.x || p.y !== this.seen.y)) { this.seen = { x: p.x, y: p.y }; const at = this.over(p.x, p.y) && this.roomAt(p.x, p.y) < 0 ? -1 : this.roomAt(p.x, p.y), ok = moves(this.n, this.r.state).some((m) => m.to === at); if (ok) this.look2(at); else if (this.aim >= 0) { this.aim = -1; this.marks(); } }
  }
  private toggle(): void { this.showing = !this.showing; this.marks(); this.column(); this.focusOn('reach'); }
  // ───────── words at the edge ─────────
  private tip(w: Word | string, face = -1): void { this.hint.clear(); const text = w in { theirs: 1, notIn: 1, bad: 1 } || /^t\d/.test(w) ? this.word(w as Word) : w, size = 27, all = this.tag(MID + (face >= 0 ? 34 : 0), -322, text, size, L.tip, 'tip', 960); for (const a of all) this.hint.add(a); if (face >= 0) this.hint.add(this.face(face, 0, MID - Math.min(480, lengthOf(text, size) / 2 + 32) - 16, -314, 84, L.tip + 2)); }
  private column(): void {
    this.side.clear(); const S = this.side, { r, art } = this, [cat] = this.cast, duo = r.mode === 'duo', other = duo ? this.cast[r.state.turn] : r.who; S.add(this.text(-532, 313, r.house ? this.word('tonight') : r.who === 14 ? this.word('butler') : this.word('house', r.n + 1), 27, C.cream, L.hud, { align: 'left' }));
    S.add(this.plate('board', LEFT, 128, 232, 256, L.hud)); S.add(this.face(other, 0, LEFT, 162, 146, L.hud + 1)); S.add(this.text(LEFT, 66, this.nameOf(other, r), Math.min(28, 200 / lengthOf(this.nameOf(other, r), 1)), C.cream, L.hud + 1)); S.add(this.text(LEFT, 32, this.word((duo ? r.state.turn === 0 : cat === other) ? 'chases' : 'runs'), 24, '#ffd766', L.hud + 1));
    const t = target(r), aim = r.mode === 'flee' ? this.word('last', r.best) : r.half === 0 || duo ? this.word('untilDawn') : this.word('byRound', t); S.add(this.plate('dark', LEFT, -52, 232, 92, L.hud)); const a = this.wrapped(aim, 24, 208); S.add(this.text(LEFT, -51, a, 24, C.cream, L.hud + 1));
    S.add(this.button({ x: LEFT, y: -150, w: 232, h: 88, label: this.word('stay'), size: 28, layer: L.hud, tag: 'stay', go: () => { if (this.choose) this.commit(r.state.at[r.state.turn]); } })); S.add(this.button({ x: LEFT, y: -252, w: 232, h: 92, icon: art.get('eye'), iconSize: 52, label: this.word('reach'), size: 25, kind: this.showing ? 'on' : 'button', layer: L.hud, tag: 'reach', go: () => this.toggle() }));
  }
  /** One thing at a time, and only when it can be seen. */
  private teach(): void {
    const { r, h } = this, s = r.state, all = moves(this.n, s), touch = this.ctx.input.device === 'touch'; if (r.mode === 'duo') return; const push = all.some((m) => m.by === 'push');
    const list: [string, boolean, string][] = [['t1', r.half === 0, 't1'], ['t6', r.half === 1, 't6'], ['t2', push, 't2'], ['t9', all.some((m) => m.by === 'push' && m.turns.length > 1), 't9'], ['t7', h.doors.some((d) => !!d.stuck), 't7'], ['t8', !!h.stairs, 't8'], ['t5', this.kept.told.includes('t2'), touch ? 't5' : 't5b'], ['t4', this.kept.told.includes('t5'), 't4']]; for (const [id, on, w] of list) if (on && this.tell(id)) { this.tip(w); this.hinted = 2; return; } if (this.hinted-- <= 0) this.hint.clear();
  }
  // ───────── playing ─────────
  private pause(): void { if (this.held >= 0) { this.held = -1; this.aim = -1; this.marks(); } this.sheet([['back', 'back', () => undefined], ['restart', 'restart', () => { const { r } = this; begin(this.kept, r.n, r.mode, r.house, r.best); this.save(); this.ctx.goto('game'); }], ['leave', 'leave', () => this.ctx.goto(this.kept.won.length || this.r.mode === 'duo' ? 'hotel' : 'title')]], 'pause', 'keep'); }
  private step(who: number): void { const shoe = who === 15 ? this.kept.shoe : 'plain'; hear(this.ctx, 'step-' + shoe, { volume: 0.4 }); }
  private async go(m: Move): Promise<void> {
    const { r } = this, i = r.state.turn, who = this.cast[i], from = this.mid(r.state.at[i]), to = this.mid(m.to), pts = m.by === 'walk' && m.via !== null ? [from, this.mid(m.via), to] : [from, to], push = m.by === 'push' ? m.turns : [];
    if (m.by === 'stay') { await this.wait(0.16); return; } const turning = this.leaves.flatMap((l) => push.filter(([d]) => d === l.door).map(([d, v]) => { let by = (v - r.state.doors[d]) * 8; if (by > 16) by -= 32; if (by < -16) by += 32; return { l: l, k: l.k, by: by }; })); if (push.length) hear(this.ctx, push.length > 1 ? 'doors' : 'door', { volume: 0.5 });
    for (let k = 1; k < pts.length; k++) { const [a, b] = [pts[k - 1], pts[k]], man = this.men[i]; let foot = -1; await this.run(push.length ? 0.52 : 0.3, (t) => { const e = ease(t), f = Math.floor(t * 3.99); if (f !== foot) { foot = f; man.setImage(this.art.get(this.figure(who, f % 2 ? 0 : 1))); if (f % 2 === 0) this.step(who); } this.put(i, a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, Math.abs(Math.sin(t * Math.PI * 2)) * 0.03); for (const q of turning) this.turnTo(q.l, q.k + q.by * e); }); man.setImage(this.art.get(this.figure(who, 0))); }
    if (push.length) { hear(this.ctx, 'shut', { volume: 0.45 }); }
  }
  private ask(): Promise<Move> { return new Promise((d) => { this.choose = d; this.steer = true; const at = this.r.state.at[this.r.state.turn]; this.seen = { x: this.ctx.input.pointer.x, y: this.ctx.input.pointer.y }; this.lead('r' + at); this.at = null; this.marks(); }); }
  private pick(s: State): Move { const { r } = this, roll = Math.random; return this.butler ? this.butler.best(s, roll) : folk(this.n, s, r.who, r.was[s.turn], roll); }
  /** Where a hand shows the way on the very first night. */
  private show(): void { const { r } = this; this.demo?.kill(); this.demo = null; if (r.n !== 0 || r.mode !== 'match' || r.round > 2 || this.kept.lost[0] || r.half || this.ctx.input.device !== 'touch' && this.ctx.input.device !== 'keys') return; const all = moves(this.n, r.state).filter((m) => m.by !== 'stay'), good = think(this.n, r.state, 4, () => 0), m = all.find((v) => v.to === good.to) ?? all[0], [x, y] = this.mid(m.to), a = this.demo = this.pic(this.art.get('hand'), x + 14, y - 24, L.air, { width: 62, height: 72 }); let t = 0; this.each((dt) => { t += dt; a.y = y - 24 + Math.sin(t * 2.4) * 7; }, () => a.alive); }
  async loop(): Promise<void> {
    const { r, art } = this, floor = 'house-' + (r.house ? 'x' + this.h.w : r.n + 1);
    // On a slow machine the floor takes seconds to paint: meanwhile it is said what happens, and the pudding waits in the middle.
    if (!art.has(floor)) { let t = 0; this.pud.x = MID; this.pud.scaleX = this.pud.scaleY = 2.4; this.tip(this.word('builds')); while (!art.part(floor, 30)) { await this.wait(0); t += 0.05; this.pud.y = 14 * Math.abs(Math.sin(t)); } this.pud.scaleX = this.pud.scaleY = 1; this.hint.clear(); } this.warm(() => Array.from({ length: 32 }, (_, k) => 'leaf-' + k)); this.build(); this.column(); if (this.butler && !this.butler.done) { this.tip(this.word('thinks', this.line(PEOPLE[14].name)), 14); while (!this.butler.work(9)) await this.wait(0); this.hint.clear(); }
    if (r.round === 1 && r.state.turn === 0) { if (r.mode === 'duo') { await this.pass(); } else if (r.half === 0 && (r.n || this.kept.won[0])) { this.tip(this.line(PEOPLE[r.who].hello), r.who); this.hinted = 1; hear(this.ctx, 'talk', { volume: 0.4 }); await this.wait(1.5); } else if (r.half === 0) { this.tip('t1'); this.kept.told.push('t1'); this.hinted = 2; await this.wait(1.1); } }
    for (;;) {
      const s = r.state, i = s.turn; if (r.mode === 'duo') { this.column(); this.rings.forEach((a, k) => a.setImage(art.get(k === i ? 'me' : 'him'))); } let m: Move;
      if (this.human) { this.teach(); this.show(); m = await this.ask(); this.demo?.kill(); this.demo = null; } else { const at = this.ctx.time.now; m = this.pick(s); await this.wait(Math.max(0.05, 0.42 - (this.ctx.time.now - at))); }
      const mine = this.human; await this.go(m); r.was[i] = s.at[i]; r.state = play(s, m); if (mine && m.by === 'push' && i === 1 && this.kept.told.includes('t2') && this.n.ways[m.to].some((w) => w.to === s.at[1] && shut(w, r.state.doors)) && this.tell('t3')) { this.tip('t3'); this.hinted = 2; }
      if (caught(r.state)) { await this.finish(r.round, false); return; }
      if (r.state.turn === 0) { const late = r.half === 1 && r.mode !== 'duo' && r.round >= target(r); if (r.round >= ROUNDS || late) { await this.finish(r.round + 1, true); return; } r.round++; this.count(); hear(this.ctx, 'lamp', { volume: 0.2 }); } this.save(); if (!this.going) return;
    }
  }
  /** Two people: who holds what now. */
  private async pass(): Promise<void> { await new Promise<void>((d) => { this.result(this.word('pass', this.word(this.r.half ? 'two' : 'one')), '', [this.r.half ? 16 : 15, 0], [['play', 'on', () => d(), 'main']]); }); this.column(); }
  // ───────── the end of a half ─────────
  private result(head: string, text: string, who: [number, number], rows: [Word, string, () => void, string][], extra = ''): void {
    this.hint.clear(); this.choose = null; this.marks(); this.deep = 1; const h = new Heap(), two = rows.length > 2, tall = (text ? 330 : 270) + (extra ? 60 : 0) + (two ? 96 : 0), top = tall / 2, was = this.onBack; this.onBack = null; h.add(this.veil(0.45)); h.add(this.plate('sheet', 0, 0, 860, tall, L.sheet)); h.add(this.face(who[0], who[1], -322, top - 108, 150, L.sheet + 1)); const t = this.wrapped(head, 38, 560), one = !t.includes('\n'); h.add(this.sign(-226, top - (one ? 84 : 92), t, 38, '#ffd766', L.sheet + 1, { align: 'left' })); if (text) h.add(this.text(-226, top - 156, this.wrapped(text, 26, 600), 26, C.cream, L.sheet + 1, { align: 'left' })); if (extra) h.add(this.text(-226, top - (text ? 206 : 156), this.wrapped(extra, 25, 600), 25, C.pale, L.sheet + 1, { align: 'left' }));
    const close = (): void => { h.clear(); this.deep = 0; this.onBack = was; }; rows.forEach(([w, tag, go, kind], i) => { const low = two && i > 0, wide = rows.length === 1 ? 380 : two && !i ? 560 : 360; h.add(this.button({ x: rows.length === 1 || two && !i ? 0 : (two ? i * 2 - 3 : i * 2 - 1) * 194, y: -top + (two && !low ? 164 : 68), w: wide, h: 84, label: this.word(w), size: 29, kind: kind, layer: L.sheet + 1, tag: tag, go: () => { close(); go(); } })); }); this.lead(rows[0][1]);
  }
  private half2(): void { const { r } = this; r.half = 1; r.state = start(this.h); r.round = 1; r.was = [null, null]; this.save(); this.ctx.goto('game'); }
  /** count: the round of being caught, or the one after the last if nobody was. */
  private async finish(count: number, free: boolean): Promise<void> {
    const { r, kept, ctx } = this, [, run] = this.cast, dawn = free && r.round >= ROUNDS; this.going = false; this.choose = null; this.marks(); this.hint.clear(); this.demo?.kill();
    if (!free) { hear(ctx, 'caught', { volume: 0.5 }); const at = this.mid(r.state.at[0]); this.men[1].setImage(this.art.get(this.figure(run, 2))); this.put(0, at[0] - this.u * 0.2, at[1] + this.u * 0.06); this.put(1, at[0] + this.u * 0.16, at[1] - this.u * 0.08); const c = this.pic(this.art.get('clap'), at[0], at[1] + this.u * 0.75, L.air, { width: 90, height: 90 }); const [px, py] = [this.pud.x, this.pud.y], cy = this.men[0].y + this.u * 0.62, cx = this.men[0].x; this.pud.layer = L.air; await this.run(0.6, (k) => { this.pud.x = px + (cx - px) * ease(k); this.pud.y = py + (cy - py) * ease(k) + Math.sin(k * Math.PI) * 60; c.scaleX = c.scaleY = 0.5 + 0.5 * easeBack(Math.min(1, k * 2)); c.alpha = 1 - k * k; }); c.kill(); await this.wait(0.35); }
    else if (dawn) { hear(ctx, 'dawn', { volume: 0.5 }); const v = this.box(0, 0, 2600, 1600, '#ffcf7a', L.air + 5); v.alpha = 0; await this.run(1.1, (k) => { v.alpha = 0.3 * ease(k); }); await this.wait(0.3); } else await this.wait(0.4);
    const them = r.who, p = PEOPLE[Math.min(14, them)], again = (): void => { begin(kept, r.n, r.mode, r.house, r.best); this.save(); ctx.goto('game'); }, hotel = (): void => { this.ctx.goto('hotel'); }, good = (s: string): void => hear(ctx, s, { volume: 0.5 });
    if (r.mode === 'duo') { if (r.half === 0) { r.ran = count; this.half2(); return; } const a = r.ran, b = count; kept.run = null; this.save(); good('won'); this.result(a === b ? this.word('duoTie') : this.word('duoWon', this.word(a > b ? 'one' : 'two')), this.word('duoHow', a, b), [a >= b ? 15 : 16, 1], [['again', 'again', again, 'main'], ['toHotel', 'hotel', hotel, 'button']]); return; }
    if (r.who === 14) { const right = r.mode === 'flee' ? free || count >= r.best : !free; kept.run = null; if (right) { const k = kept.keys[r.n] ??= [false, false]; k[r.mode === 'flee' ? 0 : 1] = true; } const all = keysOf(kept) >= 28 && !kept.ring; if (all) kept.ring = true; this.save(); good(right ? 'spoon' : 'lost'); this.result(this.word(right ? 'right' : 'wrong'), this.word('keys', keysOf(kept)), [14, right ? 1 : 0], [['again', 'again', again, right ? 'button' : 'main'], ['toHotel', 'hotel', hotel, right ? 'main' : 'button']], all ? this.word('allKeys') : ''); return; }
    if (r.mode === 'spoon') { const got = !free; kept.run = null; if (got) kept.spoon[r.n] = true; this.save(); good(got ? 'spoon' : 'lost'); this.result(this.word(got ? 'gotSpoon' : 'lost'), got ? this.line(p.lose) : this.word('spoonHow', r.best + 1), [them, got ? 0 : 1], got ? [['toHotel', 'hotel', hotel, 'main'], ['again', 'again', again, 'button']] : [['again', 'again', again, 'main'], ['toHotel', 'hotel', hotel, 'button']]); return; }
    if (r.half === 0 && !dawn) { r.ran = count; const go = (): void => this.half2(); r.half = 1; r.state = start(this.h); r.round = 1; r.was = [null, null]; this.save(); r.half = 0; good('caught2'); this.result(this.word('gotYou', count), this.line(p.win), [them, 1], [['swap', 'swap', go, 'main']], this.word('swapHow', count)); return; }
    const won = dawn && r.half === 0 || !free, B = dawn && r.half === 0 ? 0 : count, silver = won && B > 0 && !r.house && B <= r.best + 1 && !kept.spoon[r.n]; kept.run = null; if (!won) { if (!r.house) kept.lost[r.n] = (kept.lost[r.n] ?? 0) + 1; this.save(); good('lost'); this.result(this.word('lost'), this.word('lostHow', r.ran, count - 1), [them, 1], [['again', 'again', again, 'main'], ['toHotel', 'hotel', hotel, 'button']], this.line(p.win)); return; }
    const first = win(kept, r); if (silver) kept.spoon[r.n] = true; this.save(); good(silver ? 'spoon' : 'won'); const last = r.n === HOUSES.length - 1, next = (): void => { if (r.house) { hotel(); return; } if (done(kept) >= HOUSES.length && !kept.ended) { ctx.goto('end'); return; } if (last) { hotel(); return; } begin(kept, r.n + 1, 'match'); this.save(); ctx.goto('game'); }, rows: [Word, string, () => void, string][] = [[r.house || last && kept.ended ? 'toHotel' : last ? 'next2' : 'next', 'next', next, 'main']]; if (!r.house && !kept.spoon[r.n]) rows.push(['spoon', 'spoon', () => { begin(kept, r.n, 'spoon'); this.save(); ctx.goto('game'); }, 'button']); if (!r.house) rows.push(['toHotel', 'hotel', hotel, 'button']); else rows.unshift(['again', 'again', again, 'button']);
    this.result(this.word(B ? 'won' : 'dawn'), B ? this.word('wonHow', r.ran, B) : this.line(p.lose), [them, 0], rows, silver ? this.word('gotSpoon') : first ? `${this.word('cookies')} +2` : B ? this.line(p.lose) : ''); if (first || silver) { const c = this.pic(this.art.get(silver ? 'spoon' : 'cookie'), 330, 250, L.sheet + 5, silver ? { width: 60, height: 115 } : { width: 84, height: 84 }); this.each(() => { if (!this.deep) c.kill(); }, () => c.alive); void this.run(0.5, (k) => { if (c.alive) c.scaleX = c.scaleY = easeBack(k); }); }
  }
}
export function game(ctx: Ctx): void { const k = ctx.save.get<{ run?: Run | null }>('kept', {}); if (!k.run) { ctx.goto('hotel'); return; } void new Night(ctx); }
