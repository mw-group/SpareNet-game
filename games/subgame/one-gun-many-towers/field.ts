// A field: the towers are set up in peace, then the wave walks and the gun does the rest.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, Z } from './art';
import { costOf, forceOf, Heap, L, landFor, purseOf, read, Scene, write, type Run } from './common';
import { BUGS, CODE, FIELDS, free, H, KINDS, kindOf, LIVES, MENDS, NONE, PRICE, roster, SCREWS, SINCE, tick, TICK, trace, W, wave, type Bug, type Did, type Face, type Field, type Kind, type Land, type Plan, type Wave } from './rules';
import { hear } from './sounds';
import { clamp, easeBack } from './stage';
import { BAD, BUG, CROSS, GOOD, say, TALK, TIPS, TOWER, type Word } from './words';

const BX = -164, BY = -38, PX = 472, NEXT: Record<Face, Face> = { e: 's', s: 'w', w: 'n', n: 'e' }, ANGLE: Record<Face, number> = { e: 0, n: 90, w: 180, s: -90 };
const X = (x: number): number => BX + (x - (W - 1) / 2) * Z, Y = (y: number): number => BY + ((H - 1) / 2 - y) * Z;
/** The tower that is new on a field. */
const TODAY: (Kind | undefined)[] = FIELDS.map((_, i) => KINDS.find((k) => SINCE[k] === i && k !== 'bend'));
interface Guest { body: Actor; key: Actor; cold: Actor; bar: Actor; back: Actor; kind: Bug; turn: number; t: number }
interface Grab { from: number; kind: Kind | null; code: number; x: number; y: number; t: number; moved: boolean; ghost: Actor | null; held: boolean }

export function field(ctx: Ctx): void { const s = new Scene(ctx, 'field'), { kept } = s; kept.run ??= { n: kept.at, wave: 0, lives: LIVES, bugs: 0, top: 0, toy: false }; new Play(s, kept.run); }

class Play {
  private s: Scene; private run: Run; private f: Field; private l: Land; private p: Plan; private mode: 'plan' | 'walk' | 'test' | 'rest' = 'rest'; private kinds: Kind[]; private pick: Kind = 'bend';
  private towers = new Map<number, Actor>(); private way: Actor[] = []; private lit: Actor[] = []; private panel = new Heap(); private strip = new Heap(); private pop = new Heap(); private hints = new Heap(); private cursor = 0; private frame: Actor; private gun: Actor; private roll = 0;
  private v: Wave | null = null; private cash = 0; private guests = new Map<number, Guest>(); private balls = new Map<number, Actor>(); private road = 0; private debt = 0; private heard: Record<string, number> = {}; private t = 0;
  private lives: Actor; private coins: Actor; private walked: Actor; private lifeIcon: Actor; private grab: Grab | null = null; private notes: (() => void) | null = null; private noteT = 0;
  constructor(s: Scene, run: Run) {
    this.s = s; this.run = run; const { art, kept } = s, n = run.n; this.f = FIELDS[n]; this.l = landFor(kept, n); this.kinds = KINDS.filter((k) => SINCE[k] <= n || kept.ended); this.p = this.planned(run.wave); this.pick = this.kinds.includes(TODAY[n]!) ? TODAY[n]! : 'bend'; s.steer = false;
    s.pic(art.get('wall'), 0, 0, L.back, { width: 1660, height: 760 }); s.pic(art.get('field-' + (n + 1)), BX, BY, L.far, { width: W * Z, height: H * Z });
    s.button({ x: -590, y: 316, w: 78, h: 72, icon: art.get('bars'), iconSize: 40, layer: L.hud, tag: 'pause', go: () => this.stop() }); s.onBack = () => { if (!s.deep) this.stop(); };
    s.plate('dark', -478, 316, 138, 66, L.hud - 1); this.lifeIcon = s.pic(art.get('life'), -517, 317, L.hud, { width: 50, height: 50 }); this.lives = s.text(-486, 316, '000', 38, C.cream, L.hud, { align: 'left' }); s.plate('dark', PX, 316, 316, 74, L.hud); s.pic(art.get('coin'), PX - 118, 317, L.hud + 1, { width: 50, height: 50 }); this.coins = s.text(PX - 84, 316, '000', 38, C.cream, L.hud + 1, { align: 'left' }); s.pic(art.get('road'), PX + 42, 317, L.hud + 1, { width: 50, height: 50 }); this.walked = s.text(PX + 76, 316, '000', 38, C.cream, L.hud + 1, { align: 'left' });
    this.gun = s.pic(art.get(kept.coat ? 'gun-' + kept.coat : 'gun'), 0, 0, L.tower + 3, { width: 94, height: 94 }); this.aim(); this.frame = s.pic(art.get('here'), 0, 0, L.tower - 1, { width: Z + 8, height: Z + 8 }); this.frame.visible = false; this.cursor = this.front();
    for (const [c, code] of [...this.p].entries()) if (code) this.stand(c, code, false); this.line(); s.each((dt) => this.step(dt)); s.warm(() => ['shot', 'puff', 'spark', 'seed', 'key', ...'wfsbl'.split('').flatMap((k) => [k + '-1', k + '-2']), 'sprout', 'dash-i', 'dash-f', 'dash-b', 'shot-i', 'shot-f', 'shot-b', 'hob', 'mina', 'away', 'fast', 'badge', 'screw']);
    this.show(); this.news(); void this.open();
  }
  private planned(n: number): Plan { const l = this.l, p = read(this.s.kept.plans[this.run.n]?.[n]); p.forEach((_, c) => { if (!free(l, c)) p[c] = NONE; }); const have = purseOf(this.s.kept, this.run.n, n); while (costOf(p) > have) p[Math.max(...[...p.keys()].filter((c) => p[c]))] = NONE; return p; }
  private front(): number { const l = this.l, t = trace(l, new Uint8Array(96), 1).legs.map((g) => g.to[1] * W + g.to[0]).find((c) => c >= 0 && c < W * H && free(l, c)); return t ?? 0; }
  private get money(): number { return this.mode === 'walk' ? this.cash : purseOf(this.s.kept, this.run.n, this.run.wave) - costOf(this.p); }
  private aim(): void { const l = this.l; this.gun.x = X(l.gun % W); this.gun.y = Y(Math.floor(l.gun / W)); this.gun.angle = ANGLE[l.face]; }
  private ping(name: string, volume = 0.4, rate = 1): void { if (this.t - (this.heard[name] ?? -9) < 0.07) return; this.heard[name] = this.t; hear(this.s.ctx, name, { volume: volume, rate: rate }); }

  // ───────── first words ─────────

  private async open(): Promise<void> {
    const { s, run } = this, { kept } = s, h = new Heap(), [who, text] = TALK[run.n];
    if (!run.wave && !run.toy && s.tell('f' + run.n)) { await s.wait(0.5); s.talk(h, who, s.line(text), BX, 60, L.tip); hear(s.ctx, 'talk', { volume: 0.4, rate: who ? 1.35 : 0.75 }); await this.press(5); h.clear(); }
    this.mode = 'plan'; this.show(); if (TODAY[run.n] && s.tell('new' + run.n)) this.about(TODAY[run.n]!, 8); if (kept.goes[run.n] > 2 && !run.wave) this.note(s.word('more', Math.min(3, kept.goes[run.n] - 2) * 45), 5);
    if (!run.n && !run.wave && !kept.won[0]) this.teach();
  }
  private press(span: number): Promise<void> { return new Promise((ok) => { let t = 0, on = true; const { input } = this.s.ctx; this.s.each((dt) => { t += dt; if (t > span || t > 0.5 && (input.pointer.pressed || input.pressed('use') || input.pressed('come'))) { on = false; ok(); } }, () => on); }); }
  /** The very first tower: a finger on the square where the line can turn into the road. */
  private teach(): void {
    const { s, hints: h } = this; h.clear(); const good = this.road > 2; if (this.run.n || this.run.wave || this.mode !== 'plan') return; const [x, y] = good ? [PX + 70, -206] : [X(5), Y(4)]; this.note(s.line(good ? TIPS.start : TIPS.bend), 99); if (!good) h.add(s.pic(s.art.get('here'), x, y, L.line, { width: Z + 8, height: Z + 8 }));
    const hand = h.add(s.pic(s.art.get('hand'), x + 14, y - 40, L.tip + 5, { width: 72, height: 72 })); let t = 0; s.each((dt) => { t += dt; hand.y = y - 44 + 8 * Math.sin(t * 3); }, () => hand.alive);
  }

  // ───────── what is on the screen ─────────

  private stand(c: number, code: number, fresh: boolean): void {
    this.towers.get(c)?.kill(); this.towers.delete(c); if (!code) return; const k = kindOf(code)!, a = this.s.pic(this.s.art.get(k === 'bend' ? 'bend-' + code : k), X(c % W), Y(Math.floor(c / W)), L.tower, { width: 82, height: 82 }); this.towers.set(c, a); if (fresh) void this.s.run(0.22, (q) => { if (a.alive) a.scaleX = a.scaleY = 0.6 + 0.4 * easeBack(q); });
  }
  /** Where every shot goes. `plan` may hold a tower that is only being thought about. */
  private line(plan: Plan = this.p, pale = false): void {
    const { s, l } = this, t = trace(l, plan, forceOf(s.kept)); let i = 0, j = 0; const seen = new Set<number>();
    for (const g of t.legs) { const name = s.art.get(g.ice && g.fire ? 'dash-b' : g.ice ? 'dash-i' : g.fire ? 'dash-f' : 'dash'), a = this.way[i] ??= s.pic(name, 0, 0, L.line, { width: Z, height: 20 }); i++; a.visible = true; a.setImage(name); a.x = X((g.from[0] + g.to[0]) / 2); a.y = Y((g.from[1] + g.to[1]) / 2); a.angle = g.from[0] === g.to[0] ? 90 : 0; a.alpha = pale ? 0.6 : 1; a.scaleY = clamp(0.75 + g.force / 40, 0.8, 1.6);
      const [x, y] = g.to, c = y * W + x; if (x >= 0 && y >= 0 && x < W && y < H && l.road[c] && !seen.has(c)) { seen.add(c); const b = this.lit[j] ??= s.pic(s.art.get('lit'), 0, 0, L.floor, { width: Z, height: Z }); j++; b.visible = true; b.x = X(x); b.y = Y(y); } }
    for (; i < this.way.length; i++) this.way[i].visible = false; for (; j < this.lit.length; j++) this.lit[j].visible = false; this.road = t.road; this.walked.setText(String(t.road));
  }
  private show(): void {
    const { s, panel: h } = this, { art } = s, walk = this.mode === 'walk', test = this.mode === 'test'; h.clear(); s.redraw = this.shown === this.mode; this.shown = this.mode; this.lives.setText(String(Math.max(0, this.run.lives - (this.v?.lost ?? 0)))); this.coins.setText(String(this.money));
    this.kinds.forEach((k, i) => { const x = PX - 79 + (i % 2) * 158, y = 214 - Math.floor(i / 2) * 116; h.add(s.button({ x: x, y: y, w: 154, h: 112, kind: this.pick === k ? 'on' : 'tower', layer: L.hud, tag: 't-' + k, go: () => this.choose(k) })); h.add(s.pic(art.get(k === 'bend' ? 'bend-1' : k), x - 34, y + 1, L.hud + 2, { width: 76, height: 76 })); h.add(s.text(x + 36, y + 20, s.line(TOWER[k][0]), s.lang === 'en' ? 24 : 30, C.ink, L.hud + 2)); const a = h.add(s.text(x + 36, y - 20, String(PRICE[k]), 32, C.ink, L.hud + 2)); if (PRICE[k] > this.money) a.alpha = 0.45; });
    if (this.kinds.length < 3) h.add(s.pic(art.get(this.run.n ? 'mina' : 'hob'), PX, 14, L.hud + 1, { width: 176, height: 208 }));
    const small = (x: number, icon: string, label: string, tag: string, go: () => void): void => { h.add(s.button({ x: x, y: -138, w: 154, h: 78, icon: art.get(icon), iconSize: 48, label: label, size: 25, kind: test || walk ? 'off' : 'button', layer: L.hud, tag: tag, go: go })); }; small(PX - 79, 'test', s.word('testShort'), 'test', () => this.test()); small(PX + 79, 'broom', s.word('clearShort'), 'clear', () => this.clear());
    h.add(walk ? s.button({ x: PX, y: -230, w: 312, h: 96, icon: art.get('fast'), iconSize: 60, label: '×' + s.kept.fast, size: 44, kind: 'button', layer: L.hud, tag: 'come', go: () => this.speed() }) : s.button({ x: PX, y: -230, w: 312, h: 96, icon: art.get('go'), iconSize: 52, label: s.word('come'), size: 36, kind: test ? 'off' : 'main', layer: L.hud, tag: 'come', go: () => this.come() }));
    h.add(s.text(PX, -312, s.word('wave', this.run.wave + 1, this.f.waves.length), 28, C.pale, L.hud)); s.redraw = false;
  }
  /** Who comes next, in the strip over the field. */
  private news(): void {
    const { s, strip: h } = this; h.clear(); this.notes = null; h.add(s.plate('dark', -44, 316, 660, 74, L.hud)); const sum = new Map<Bug, number>(); for (const g of roster(this.f.waves[this.run.wave])) sum.set(g.kind, (sum.get(g.kind) ?? 0) + g.n); let x = -340; for (const [k, n] of sum) { const big = k === 'b' || k === 'l'; h.add(s.pic(s.art.get(k + '-1'), x, 317, L.hud + 1, { width: big ? 82 : 70, height: big ? 67 : 57 })); h.add(s.text(x + 44, 316, '×' + n, 32, C.cream, L.hud + 1, { align: 'left' })); h.add(s.text(x + 104 + (n > 9 ? 16 : 0), 316, s.line(BUG[k]), 25, C.pale, L.hud + 1, { align: 'left' })); x += 326; }
  }
  private note(text: string, span: number): void { const { s, strip: h } = this; h.clear(); h.add(s.plate('tip', -44, 316, 660, 78, L.hud)); const t = s.wrapped(text, 27, 620); h.add(s.text(-44, 318, t, t.includes('\n') ? 26 : 29, C.ink, L.hud + 1)); this.noteT = span; this.notes = () => this.news(); }
  private about(k: Kind, span = 5): void { const { s } = this; this.note(`${s.line(TOWER[k][0])}${s.lang === 'en' ? ': ' : '：'}${s.line(TOWER[k][1])}`, span); }

  // ───────── building ─────────

  private choose(k: Kind): void { this.pick = k; this.pop.clear(); this.show(); this.about(k); }
  /** A bend leans the way that keeps the shot longest over the road. */
  private lean(c: number, from: Plan = this.p): number { const q = from.slice(), worth = (code: number): number => { q[c] = code; const t = trace(this.l, q, 1); return t.road * 100 + t.legs.length; }; return worth(1) >= worth(2) ? 1 : 2; }
  private put(c: number, code: number): boolean {
    const { s, l } = this; if (!free(l, c)) { hear(s.ctx, 'nope', { volume: 0.4 }); this.note(s.word(l.rock[c] ? 'rock' : 'notHere'), 2.5); return false; } const k = kindOf(code)!; if (PRICE[k] > this.money) { hear(s.ctx, 'nope', { volume: 0.4 }); this.note(s.word('dear'), 2.5); return false; }
    const had = this.road; if (this.mode === 'walk') this.cash -= PRICE[k]; this.p[c] = code; this.stand(c, code, true); hear(s.ctx, 'put', { volume: 0.5 }); this.after(); if (this.mode === 'plan' && this.run.n && this.road >= 6 && had < 6 && s.tell('cross')) this.cheer(4); if (k === 'heavy' && [...this.p].filter((v) => v === CODE.heavy).length === 2 && s.tell('second')) this.note(s.line(TIPS.second), 5); return true;
  }
  private cheer(span: number): void { this.note(say(CROSS, this.s.lang, this.road).replace('{n}', String(this.road)), span); }
  private take(c: number, quiet = false): void { const k = kindOf(this.p[c]); if (!k) return; const { s } = this; if (this.mode === 'walk') { this.cash += Math.floor(PRICE[k] / 2); if (s.tell('half')) this.note(s.word('half'), 4); } this.p[c] = NONE; this.stand(c, NONE, false); if (!quiet) hear(s.ctx, 'take', { volume: 0.5 }); this.pop.clear(); this.after(); }
  private flip(c: number): void { this.p[c] = 3 - this.p[c]; this.stand(c, this.p[c], true); hear(this.s.ctx, 'turn', { volume: 0.45 }); this.after(); }
  private after(): void { this.line(); this.coins.setText(String(this.money)); if (this.mode === 'plan') { this.keep(); this.show(); if (!this.run.n && !this.run.wave) this.teach(); } }
  private keep(): void { const { kept } = this.s, n = this.run.n; (kept.plans[n] ??= [])[this.run.wave] = write(this.p); this.s.save(); }
  private get busy(): boolean { return this.mode !== 'plan' && this.mode !== 'walk'; }
  /** A tap or the key on a square. */
  private tap(c: number): void {
    if (this.busy) return; const { s } = this; this.pop.clear(); this.cursor = c; const code = this.p[c]; if (this.l.gun === c) { if (s.kept.ended && this.mode === 'plan') { this.shift(c, NEXT[this.l.face]); return; } hear(s.ctx, 'nope', { volume: 0.4 }); this.note(s.line(TALK[4][1]), 3.5); return; }
    if (!code) { if (this.put(c, this.pick === 'bend' ? this.lean(c) : CODE[this.pick])) this.offer(c); return; } if (code <= 2) this.flip(c); else { this.about(kindOf(code)!, 3.5); hear(s.ctx, 'tap', { volume: 0.4 }); } this.offer(c);
  }
  /** Beside a tower that was touched: a way to take it away. */
  private offer(c: number): void { const { s, pop: h } = this; h.clear(); if (this.frame.visible) return; const x = c % W, y = Math.floor(c / W), side = x > W - 3 ? -1 : 1, b = h.add(s.button({ x: X(x) + side * 82, y: Y(y) + (y ? 34 : -34), w: 74, h: 74, icon: s.art.get('away'), iconSize: 38, kind: 'main', layer: L.tip - 10, tag: 'away', go: () => this.take(c) })); let t = 0; s.each((dt) => { t += dt; if (t > 2.6 && b.all[0].alive) h.clear(); }, () => b.all[0].alive); }
  private clear(): void { if (this.mode !== 'plan') return; for (let c = 0; c < W * H; c++) if (this.p[c]) { this.p[c] = NONE; this.stand(c, NONE, false); } this.pop.clear(); hear(this.s.ctx, 'take', { volume: 0.5 }); this.after(); }
  /** After the last field: the gun goes where it is put. */
  private shift(c: number, face: Face): void { const { s, l } = this; if (l.road[c] || l.rock[c]) { hear(s.ctx, 'nope', { volume: 0.4 }); return; } if (this.p[c]) { this.p[c] = NONE; this.stand(c, NONE, false); } l.gun = c; l.face = face; s.kept.moved[this.run.n] = { gun: c, face: face }; this.run.toy = true; hear(s.ctx, 'turn', { volume: 0.5 }); this.aim(); this.after(); this.note(s.word('toy'), 4); }

  // ───────── finger, mouse, keys ─────────

  private cell(x: number, y: number): number { const u = Math.floor((x - BX) / Z + W / 2), v = Math.floor(H / 2 - (y - BY) / Z); return u >= 0 && v >= 0 && u < W && v < H ? v * W + u : -1; }
  private point(c: number): void { this.cursor = c; this.frame.visible = c >= 0; if (c >= 0) { this.frame.x = X(c % W); this.frame.y = Y(Math.floor(c / W)); } }
  private hands(dt: number): void {
    const { s } = this, { input } = s.ctx, p = input.pointer; if (s.deep || this.busy) { this.drop(); return; }
    if (p.pressed) {
      this.frame.visible = false; const k = this.kinds.find((_, i) => Math.abs(p.x - (PX - 79 + (i % 2) * 158)) < 77 && Math.abs(p.y - (214 - Math.floor(i / 2) * 116)) < 56), c = this.cell(p.x, p.y), from = k ? -1 : c; this.drop();
      if (k || c >= 0 && !s.over(p.x, p.y)) this.grab = { from: from, kind: k ?? kindOf(this.p[c]), code: k ? CODE[k] : this.p[c], x: p.x, y: p.y, t: 0, moved: false, ghost: null, held: false }; return;
    }
    if (this.grab) { this.drag(this.grab, dt); return; }
    // Keys and gamepad walk over the squares.
    const st = input.stick('move'), far = Math.hypot(st.x, st.y); this.roll = Math.max(0, this.roll - dt); if (far < 0.4) this.roll = 0;
    else if (this.roll <= 0) { const first = !this.frame.visible; this.roll = this.fresh ? 0.28 : 0.12; let c = this.cursor < 0 ? this.front() : this.cursor; if (!first) { const x = clamp((c % W) + (Math.abs(st.x) > 0.5 ? Math.sign(st.x) : 0), 0, W - 1), y = clamp(Math.floor(c / W) - (Math.abs(st.y) > 0.5 ? Math.sign(st.y) : 0), 0, H - 1); c = y * W + x; } this.point(c); hear(s.ctx, 'move', { volume: 0.2 }); this.pop.clear(); this.think(); } this.fresh = far < 0.4;
    if (input.pressed('use')) { if (this.frame.visible) this.tap(this.cursor); else { this.point(this.front()); if (s.tell('handy') && this.run.n) this.note(s.word('handy'), 7); this.think(); } } if ((input.pressed('away') || input.pressed('back')) && this.frame.visible) this.take(this.cursor);
    KINDS.forEach((k, i) => { if (input.pressed('k' + (i + 1)) && this.kinds.includes(k)) this.choose(k); }); if (input.pressed('pick')) this.choose(this.kinds[(this.kinds.indexOf(this.pick) + 1) % this.kinds.length]); if (input.pressed('come')) { if (this.mode === 'walk') this.speed(); else this.come(); } else if (input.pressed('test')) this.test();
  }
  private fresh = true; private green = 0; private shown = '';
  /** A finger that went down on a square or on a tower in the box. */
  private drag(g: Grab, dt: number): void {
    const { s } = this, { input } = s.ctx, p = input.pointer, gun = g.from === this.l.gun && s.kept.ended && this.mode === 'plan', what = g.code || gun;
    if (p.down) {
      g.t += dt; if (g.held) return;
      if (!g.moved && what && Math.hypot(p.x - g.x, p.y - g.y) > 34) { g.moved = true; this.cursor = -2; this.pop.clear(); this.hints.clear(); g.ghost = s.pic(s.art.get(gun ? 'gun' : g.code <= 2 ? 'bend-' + g.code : g.kind!), p.x, p.y, L.fly, { width: 96, height: 96 }); if (gun) g.ghost.angle = this.gun.angle; g.ghost.alpha = 0.9; const a = gun ? undefined : this.towers.get(g.from); if (a) a.alpha = 0.3; }
      if (!g.moved) { if (g.t > 0.55 && g.from >= 0 && g.code) { g.held = true; this.take(g.from); } return; }
      const up = input.device === 'touch' ? 46 : 0, c = this.cell(p.x, p.y + up); g.ghost!.x = p.x; g.ghost!.y = p.y + up; if (c === this.cursor) return; this.point(c); if (gun) return;
      const q = this.p.slice(); if (g.from >= 0) q[g.from] = NONE; if (c >= 0 && free(this.l, c) && !q[c]) { if (g.code <= 2 && g.from < 0) { g.code = this.lean(c, q); g.ghost!.setImage(s.art.get('bend-' + g.code)); } q[c] = g.code; } this.line(q, true); return;
    }
    const { from, moved, held, code } = g, c = this.cursor; this.drop(); if (held) return; if (!moved) { if (from >= 0) this.tap(from); return; } this.frame.visible = false; if (!this.run.n) this.teach();
    if (gun) { if (c >= 0) this.shift(c, this.l.face); return; } if (from < 0) { if (c >= 0) { if (free(this.l, c) && this.p[c]) this.take(c, true); this.put(c, code); } this.line(); return; } if (c === from) { this.line(); return; } if (c < 0) { this.take(from); return; }
    if (!free(this.l, c) || this.p[c]) { this.line(); hear(s.ctx, 'nope', { volume: 0.4 }); return; } this.p[from] = NONE; this.stand(from, NONE, false); this.p[c] = code; this.stand(c, code, true); hear(s.ctx, 'put', { volume: 0.5 }); this.after();
  }
  /** The line as it would be with the chosen tower under the frame. */
  private think(): void { const c = this.cursor, k = this.pick; if (this.mode === 'plan' && free(this.l, c) && !this.p[c] && PRICE[k] <= this.money) { const q = this.p.slice(); q[c] = k === 'bend' ? this.lean(c) : CODE[k]; this.line(q, true); } else this.line(); }
  private drop(): void { const g = this.grab; if (!g) return; g.ghost?.kill(); const a = this.towers.get(g.from); if (a) a.alpha = 1; this.grab = null; }

  // ───────── shots and guests ─────────

  private test(): void { if (this.mode !== 'plan') return; this.pop.clear(); this.line(); this.mode = 'test'; this.debt = 0; this.v = { ...wave(this.f, 0), due: [{ at: 999, kind: 'w', lane: 0 }] }; this.show(); }
  private come(): void { if (this.mode !== 'plan') return; const { s } = this; this.pop.clear(); this.hints.clear(); this.line(); this.keep(); this.cash = this.money; this.run.top = Math.max(this.run.top, costOf(this.p)); this.mode = 'walk'; this.v = wave(this.f, this.run.wave); this.debt = 0; hear(s.ctx, 'go', { volume: 0.5 }); this.news(); this.show(); if (this.run.n === 3 && s.tell('shell')) this.note(s.line(TIPS.shell), 5); }
  private speed(): void { const { kept } = this.s; kept.fast = kept.fast % 3 + 1; this.show(); }
  private step(dt: number): void {
    this.t += dt; if (this.notes && !this.s.deep && (this.noteT -= dt) <= 0) this.notes(); this.hands(dt); const v = this.v; if (!v || this.s.deep) return; this.debt += Math.min(dt, 0.05) * (this.mode === 'walk' ? this.s.kept.fast : 1); const force = forceOf(this.s.kept);
    while (this.debt >= TICK && !v.over) { this.debt -= TICK; tick(this.l, this.p, v, force, this.f.times, (d) => this.did(d)); if (this.mode === 'test' && v.shots) { v.shots = 900; if (!v.balls.length) v.over = true; } } this.draw(dt); if (v.over && this.mode !== 'rest') { if (this.mode === 'test') this.tested(); else void this.done(); }
  }
  private did(d: Did): void {
    const { s } = this, { art } = s;
    if (d.t === 'shot') { const g = this.gun; this.ping('shot', 0.32); void s.run(0.2, (k) => { g.scaleX = 1 - 0.16 * Math.sin(k * Math.PI); }); const a = this.gun.angle * Math.PI / 180; this.cloud(g.x + Math.cos(a) * 46, g.y + Math.sin(a) * 46, 40); }
    else if (d.t === 'tower') { const a = this.towers.get(d.cell); this.ping('t-' + d.kind, this.mode === 'test' ? 0.5 : 0.26); if (a) void s.run(0.22, (k) => { if (a.alive) a.scaleX = a.scaleY = 1 + 0.16 * Math.sin(k * Math.PI); }); }
    else if (d.t === 'hit') { this.ping('hit', 0.3); const a = s.pic(art.get('spark'), X(d.x), Y(d.y), L.shot + 3, { width: 54, height: 54 }); void s.run(0.18, (k) => { a.scaleX = a.scaleY = 0.5 + 0.6 * k; a.alpha = 1 - k; }).then(() => a.kill()); if (this.run.wave && this.v!.balls.some((b) => b.hit.length > 1) && s.tell('left')) this.note(s.line(TIPS.left), 5); }
    else if (d.t === 'seed') { this.ping('seed', 0.4); const x = X(d.x), y = Y(d.y), z = d.kind === 'b' || d.kind === 'l' ? 44 : 30, a = s.pic(art.get('seed'), x, y, L.folk - 2, { width: z, height: z }), tx = x + (s.ctx.random.next() - 0.5) * 40, ty = y - 24 - s.ctx.random.next() * 10; void s.run(0.35, (k) => { a.x = x + (tx - x) * k; a.y = y + (ty - y) * k + 40 * Math.sin(k * Math.PI); a.angle = k * 220; }).then(() => s.wait(4)).then(() => { a.kill(); if (this.green++ > 14) return; const b = s.pic(art.get('sprout'), tx, ty, L.floor + 2, { width: 38, height: 38 }); void s.run(0.5, (k) => { b.scaleX = b.scaleY = easeBack(k); }); }); }
    else if (d.t === 'through') { this.ping('through', 0.5); this.lives.setText(String(Math.max(0, this.run.lives - this.v!.lost))); const i = this.lifeIcon; void s.run(0.35, (k) => { i.scaleX = i.scaleY = 1 + 0.35 * Math.sin(k * Math.PI); }); if (this.run.lives - this.v!.lost <= 0) this.v!.over = true; }
    else if (d.t === 'rock') { this.ping('rock', 0.35); this.cloud(X(d.cell % W), Y(Math.floor(d.cell / W)), 50); } else if (d.t === 'gone') this.cloud(X(d.x), Y(d.y), 34);
  }
  private cloud(x: number, y: number, z: number): void { const { s } = this, a = s.pic(s.art.get('puff'), x, y, L.shot + 2, { width: z, height: z }); void s.run(0.35, (k) => { a.scaleX = a.scaleY = 0.6 + k * 0.8; a.alpha = 0.8 * (1 - k); }).then(() => a.kill()); }
  private draw(dt: number): void {
    const { s } = this, { art } = s, v = this.v!, seen = new Set<number>();
    for (const b of v.bugs) {
      seen.add(b.id); const big = b.kind === 'b' || b.kind === 'l', x = X(b.x), y = Y(b.y); let g = this.guests.get(b.id);
      if (!g) { const [w, h] = big ? [100, 82] : [70, 57], z = big ? 34 : 26; g = { cold: s.dot(x, y, big ? 40 : 28, '#aee6ff', L.folk - 1), body: s.pic(art.get(b.kind + '-1'), x, y, L.folk, { width: w, height: h }), key: s.pic(art.get('key'), x, y, L.folk + 1, { width: z, height: z }), back: s.box(x, y, 44, 9, C.ink, L.folk + 4, 4), bar: s.box(x, y, 40, 5, '#7fd06a', L.folk + 5, 2), kind: b.kind, turn: 0, t: 0 }; g.body.alpha = 0; this.guests.set(b.id, g); }
      const lane = this.l.lanes[b.lane], i = Math.min(lane.length - 2, Math.floor(b.s)), to = Math.atan2(lane[i][1] - lane[i + 1][1], lane[i + 1][0] - lane[i][0]) * 180 / Math.PI, d = ((to - g.turn + 540) % 360) - 180; g.turn += d * Math.min(1, dt * 12); g.t += dt * BUGS[b.kind].speed * (b.cold > 0 ? 0.45 : 1); g.body.alpha = Math.min(1, g.body.alpha + dt * 5); g.body.x = x; g.body.y = y; g.body.angle = g.turn; g.body.setImage(art.get(b.kind + (Math.floor(g.t * 8) % 2 ? '-2' : '-1'))); const a = g.turn * Math.PI / 180; g.key.x = x - Math.cos(a) * 6; g.key.y = y - Math.sin(a) * 6; g.key.angle = g.turn; g.key.scaleY = Math.cos(g.t * 9);
      g.cold.visible = b.cold > 0; if (b.cold > 0) { g.cold.x = x; g.cold.y = y; g.cold.alpha = 0.6; } if (b.burn > 0 && this.t - (this.heard['e' + b.id] ?? 0) > 0.3) { this.heard['e' + b.id] = this.t; const e = s.dot(x, y, 7, '#ff9b3a', L.folk + 3); void s.run(0.4, (q) => { e.y = y + 30 * q; e.alpha = 1 - q; }).then(() => e.kill()); }
      const hurt = b.hp < b.max - 0.01, k = clamp(b.hp / b.max, 0, 1), up = big ? 46 : 34; g.bar.visible = g.back.visible = hurt; g.back.x = x; g.back.y = g.bar.y = y + up; g.bar.scaleX = k; g.bar.x = x - 20 * (1 - k);
    }
    for (const [id, g] of this.guests) if (!seen.has(id)) { this.lose(g); this.guests.delete(id); }
    const alive = new Set<number>(); for (const b of v.balls) { alive.add(b.id); const name = art.get(b.ice && b.fire ? 'shot-b' : b.ice ? 'shot-i' : b.fire ? 'shot-f' : 'shot'); let a = this.balls.get(b.id); if (!a) { a = s.pic(name, 0, 0, L.shot, { width: 64, height: 64 }); this.balls.set(b.id, a); } a.setImage(name); a.x = X(b.x); a.y = Y(b.y); a.angle = Math.atan2(-b.dy, b.dx) * 180 / Math.PI; a.scaleX = a.scaleY = clamp(0.62 + b.force / 34, 0.65, 1.6); }
    for (const [id, a] of this.balls) if (!alive.has(id)) { a.kill(); this.balls.delete(id); }
  }
  private lose(g: Guest): void { for (const a of [g.body, g.key, g.cold, g.bar, g.back]) a.kill(); }
  private sweep(): void { for (const g of this.guests.values()) this.lose(g); this.guests.clear(); for (const a of this.balls.values()) a.kill(); this.balls.clear(); this.v = null; }
  private tested(): void { this.sweep(); this.mode = 'plan'; this.show(); if (this.road >= 4 && this.run.n) this.cheer(3); }

  // ───────── after a wave ─────────

  private async done(): Promise<void> {
    const { s, run } = this, { kept } = s, v = this.v!, lost = v.lost, n = run.n; this.mode = 'rest'; this.drop(); this.pop.clear(); this.frame.visible = false; run.lives -= lost; run.bugs += v.through; this.sweep(); const fit = (p: Plan): void => { this.p = p; for (let c = 0; c < W * H; c++) this.stand(c, p[c], false); this.line(); }; fit(read(kept.plans[n][run.wave]));
    if (run.lives <= 0) { kept.goes[n] = (kept.goes[n] ?? 1) + 1; kept.run = null; s.save(); hear(s.ctx, 'lost', { volume: 0.5 }); this.end(false, 0); return; } run.wave++;
    if (run.wave >= this.f.waves.length) { const first = !kept.won[n] && !run.toy, gain = first ? SCREWS[n] : 0; if (!run.toy) { kept.won[n] = true; kept.goes[n] = 1; if (run.bugs <= 1) kept.clean[n] = true; kept.least[n] = Math.min(kept.least[n] ?? 9999, run.top); } kept.screws += gain; kept.run = null; if (first) kept.at = Math.min(FIELDS.length - 1, n + 1); s.save(); hear(s.ctx, 'won', { volume: 0.55 }); if (first && n === FIELDS.length - 1) { await s.wait(1.2); s.ctx.goto('end'); return; } this.end(true, gain); return; }
    if (kept.plans[n][run.wave]) fit(this.planned(run.wave)); s.save(); hear(s.ctx, lost ? 'huh' : 'fine', { volume: 0.45 }); this.show(); this.news(); const all = lost ? BAD : GOOD, [who, text] = all[(n * 3 + run.wave) % all.length], h = new Heap(); s.talk(h, who, (v.through ? s.word('through', v.through) : s.word('none')) + '\n' + s.line(text), BX, 60, L.tip); hear(s.ctx, 'talk', { volume: 0.35, rate: who ? 1.35 : 0.75 }); await this.press(2.8); h.clear(); this.mode = 'plan'; this.show(); if (!n && run.wave === 1 && s.tell('free')) this.note(s.line(TIPS.free), 6);
  }
  private end(won: boolean, gain: number): void {
    const { s, run } = this, { kept, art } = s, n = run.n, h = new Heap(); s.deep = 1; s.onBack = null; const x = BX, z = L.sheet; h.add(s.veil(0.45)); h.add(s.plate('sheet', x, 0, 760, 560, z)); h.add(s.sign(x, 206, s.word(won ? 'won' : 'lost'), won ? 66 : 52, C.red, z + 1));
    const go = (to: 'again' | 'next' | 'map' | 'mend'): void => { if (to === 'map' || to === 'mend') { s.save(); s.ctx.goto(to); return; } const m = to === 'next' ? Math.min(FIELDS.length - 1, n + 1) : n; kept.at = m; kept.run = { n: m, wave: 0, lives: LIVES, bugs: 0, top: 0, toy: !!kept.ended && !!kept.moved[m] }; s.save(); s.ctx.goto('field'); };
    const button = (dx: number, w: Word, tag: string, kind: string, wide: number, to: 'again' | 'next' | 'map' | 'mend'): void => { h.add(s.button({ x: x + dx, y: -194, w: wide, h: 94, label: s.word(w), size: 30, kind: kind, color: kind === 'on' ? C.ink : C.cream, layer: z + 1, tag: tag, go: () => go(to) })); };
    if (won) {
      h.add(s.text(x, 126, run.bugs ? s.word('through', run.bugs) : s.word('none'), 31, C.ink, z + 1)); const ok = run.bugs <= 1 && !run.toy, badge = h.add(s.pic(art.get(ok ? 'badge' : 'nobadge'), x - 220, 22, z + 1, { width: 124, height: 124 })); void s.run(0.4, (k) => { if (badge.alive) badge.scaleX = badge.scaleY = 0.5 + 0.5 * easeBack(k); }, 0.3); h.add(s.text(x - 220, -70, s.wrapped(s.word(ok ? 'clean' : 'cleanHow'), 25, 230), ok ? 28 : 25, C.soft, z + 1)); if (gain) { h.add(s.pic(art.get('screw'), x + 50, 50, z + 1, { width: 72, height: 72 })); h.add(s.text(x + 98, 50, '+' + gain, 44, C.ink, z + 1, { align: 'left' })); } if (!run.toy) { h.add(s.text(x + 120, -24, s.wrapped(s.word('least', run.top), 25, 440), 25, C.soft, z + 1)); h.add(s.text(x + 120, -80, s.wrapped(s.word('best', kept.least[n]), 25, 440), 25, C.soft, z + 1)); }
      const open = gain > 0 && MENDS.some((m) => !kept.have.includes(m.id) && m.after <= n + 1 && m.cost <= kept.screws); button(-236, 'map', 'map', 'button', 222, 'map'); if (open) button(0, 'mend', 'mend', 'on', 236, 'mend'); else button(0, 'again', 'again', 'button', 222, 'again'); button(236, 'next', 'next', 'main', 222, 'next'); s.lead(open ? 'mend' : 'next');
    } else { h.add(s.pic(art.get('hob'), x - 200, 14, z + 1, { width: 230, height: 272 })); const more = Math.min(3, (kept.goes[n] ?? 1) - 2) * 45; h.add(s.text(x + 110, 60, s.wrapped(s.word('keep'), 30, 420), 30, C.ink, z + 1)); if (more > 0) { h.add(s.pic(art.get('coin'), x - 70, -40, z + 1, { width: 56, height: 56 })); h.add(s.text(x + 140, -40, s.wrapped(s.word('more', more), 27, 330), 27, C.soft, z + 1)); } button(-150, 'map', 'map', 'button', 260, 'map'); button(150, 'again', 'again', 'main', 260, 'again'); s.lead('again'); }
    s.ctx.platform.mayLeave(true);
  }
  private stop(): void {
    const { s, run } = this, { kept } = s; if (this.mode === 'rest') return; this.drop(); this.pop.clear(); const anew = (): void => { kept.run = null; kept.at = run.n; s.save(); s.ctx.goto('field'); }, rows: [Word, string, () => void][] = [['back', 'on', () => undefined], ['over', 'over', anew]]; if (kept.ended && kept.moved[run.n]) rows.push(['home', 'home', () => { delete kept.moved[run.n]; anew(); }]); rows.push(['leave', 'leave', () => { s.save(); s.ctx.goto('map'); }]); s.sheet(rows, 'pause', 'keep');
  }
}
