// A match on the screen. Everything shown comes from look(): what the one holding the device may know, and nothing else.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C } from './art';
import { count, Heap, L, num, rulesOf, Scene, sit, sitOwn, type Run } from './common';
import { act, canClaim, decide, fair, lastRound, look, MARKS, MISS, SHEETS, TABLES, type Act, type Look, type Match, type Point } from './rules';
import { hear } from './sounds';
import { easeOut, lengthOf } from './stage';
import { PEOPLE, RULE, TIPS, type Word } from './words';

/** Where the others sit, clockwise from left to right, and how wide each place is. */
const SEATS: Record<number, [number[], number]> = { 3: [[-312, 312], 420], 4: [[-416, 0, 416], 396], 5: [[-474, -158, 158, 474], 306] };
const SAY = 72, MID = -15, POOL = -147, HAND = -236;
interface Card { seat: number; k: number; x: number; y: number; lit: Actor }

class Play extends Scene {
  private play!: Run; private m!: Match; private V = 0; /** Nobody in particular is looking: what belongs to the people here is covered. */ private shut = false; private many = false;
  private all = new Heap(); private acts = new Heap(); private words2 = new Heap(); private cards: Card[] = []; private sel: Point[] = []; private mine: number | null = null; private give: ((a: Act) => void) | null = null; private L!: Look; private from: { x: number; y: number } | null = null; private mood: { seat: number; to: number } | null = null; private go: (() => void) | null = null;

  constructor(ctx: Ctx) {
    super(ctx, 'play'); const k = this.kept; if (!k.run) sit(k, 0); this.play = k.run!; this.m = this.play.m; this.many = this.play.who.filter((w) => w < 0).length > 1; this.shut = this.many; this.pic(this.art.get('field'), 0, 0, L.back, { width: 1660, height: 760 });
    this.button({ x: -584, y: -306, w: 92, h: 80, icon: this.art.get('bars'), iconSize: 44, layer: L.hud, tag: 'pause', go: () => this.rest() }); this.onBack = () => this.rest(); this.onGround = () => this.go?.();
    this.each(() => { const i = ctx.input; if (this.deep) return; if (i.pressed('done')) this.confirm(); if (i.pressed('claim')) this.shout(); }); this.save(); this.ctx.platform.event('level_start', { level: this.play.n + 1 }); this.draw(); void this.loop();
  }
  private rest(): void { const own = this.play.n < 0; this.sheet([['back', 'resume', () => undefined], ['fresh', 'fresh', () => { if (own) sitOwn(this.kept); else sit(this.kept, this.play.n); this.save(); this.ctx.goto('game'); }], ['leave', 'leave', () => this.ctx.goto(own ? 'title' : 'road')]], 'pause', 'keep'); }
  private async calm(): Promise<void> { while (this.deep) await this.wait(0.12); }

  // ───────── what lies on the table ─────────

  private draw(): void {
    const { m, art, play: run } = this, s = this.all, n = m.n, open = m.phase === 'show' || m.phase === 'let'; s.clear(); this.cards = []; const see = this.L = look(m, this.V), human = (q: number): boolean => run.who[q] < 0, down = (q: number, k: number): boolean => m.down.some((d) => d.seat === q && d.k === k), acting = m.phase === 'show' ? -1 : m.turn;
    const pointed = (q: number, k: number): boolean => m.phase === 'pick' && m.points.slice(m.down.length).some((p) => p.seat === q && p.ks.includes(k)), call = this.give !== null && m.phase === 'call', colour = !!m.rules.same;
    const [xs, wide] = SEATS[n]; for (let i = 1; i < n; i++) {
      const q = (this.V + i) % n, x = xs[i - 1], cols = Math.ceil(m.h / 2), left = x - wide / 2, mood = this.mood?.seat === q ? this.mood.to : 0; s.add(this.plate(acting === q ? 'turn' : 'seat', x, 228, wide, 254, L.folk)); if (human(q)) this.human(q, left + 42, 316, 62, L.folk + 2).forEach((a) => s.add(a)); else s.add(this.face(run.who[q], mood, left + 42, 316, 72, L.folk + 2)); const name = this.called(run, q), room = wide - 170; s.add(this.text(left + 86, 316, name, Math.min(28, room / lengthOf(name, 1)), C.ink, L.folk + 2, { align: 'left' })); this.score(q, x + wide / 2 - 20, 316, 'right');
      const gap = Math.min(94, (wide - 16) / cols), size = Math.min(92, gap); m.bags[q].forEach((b, k) => { if (b.out) return; const cx = x + (k % cols - (cols - 1) / 2) * gap, cy = k < cols ? 239 : 147; this.basket(q, k, cx, cy, size, 'old', this.shut && human(q) ? null : see.bags[q][k].p, colour && !(this.shut && human(q)) ? see.bags[q][k].c : null, call, pointed(q, k)); });
    }
    // The middle: what has been put down in this round.
    const step = Math.min(168, 720 / Math.max(1, n)), x0 = (n === 5 ? -72 : -30) - (n - 1) / 2 * step; m.down.forEach((d, i) => { const x = x0 + i * step, v = see.bags[d.seat][d.k], fresh = i === m.down.length - 1 && this.from, set: Actor[] = [], won = m.end?.win === d.seat; if (won) { const l = this.pic(art.get('lit'), x, MID + 2, L.hand, { width: 118, height: 118 }); set.push(l); } set.push(this.pic(art.get('bag-' + (human(d.seat) && !this.many ? this.kept.bag : 'old')), x, MID, L.hand + 1, { width: 104, height: 104 })); set.push(...this.price(this.many && human(d.seat) && !open ? null : v.p, x, MID + 16, 62, L.hand + 2)); if (colour && v.c !== null && (open || !human(d.seat) || d.seat !== this.V)) set.push(this.pic(art.get('ware-' + v.c), x - 40, MID + 40, L.hand + 4, { width: 36, height: 36 }));
      if (open) { const w = this.weight(m.bags[d.seat][d.k].w, x, MID - 38, 1); set.push(...w); } const name = this.called(run, d.seat); set.push(this.text(x, MID - 82, name, Math.min(25, (step - 8) / lengthOf(name, 1)), C.ink, L.hand + 2)); set.forEach((a) => s.add(a)); if (fresh) { const f = this.from!, home = set.map((a) => [a.x, a.y]); set.forEach((a) => { a.x += f.x - x; a.y += f.y - MID; }); void this.run(0.34, (k) => { const e = easeOut(k); set.forEach((a, j) => { if (a.alive) { a.x = home[j][0] + (f.x - x) * (1 - e); a.y = home[j][1] + (f.y - MID) * (1 - e) + Math.sin(k * Math.PI) * 26; } }); }); } }); this.from = null;
    if (m.end) this.price(m.end.got, x0 + n * step - step * 0.12, MID + 6, 84, L.hand + 2).forEach((a) => s.add(a)); if (m.phase === 'let') { this.lot(x0 + n * step - step * 0.12); }
    // Left: how far the hand is; right: the rules of this table.
    s.add(this.text(-536, 14, this.word('hand', m.hand + 1, m.hands), this.lang === 'en' ? 24 : 23, C.ink, L.hud)); for (let i = 0; i < m.h; i++) { const last = i === m.h - 1 && m.rules.last; s.add(this.dot(-536 + (i - (m.h - 1) / 2) * 24, -20, last ? 10 : 7.5, i < m.round ? C.soft : i === m.round ? C.brick : '#ffffff', L.hud)); }
    rulesOf(m.rules).forEach((r, i) => { const b = this.button({ x: 526, y: 20 - i * 58, w: 212, h: 52, icon: art.get(r.replace(/\d/, '')), iconSize: 40, kind: r.startsWith('last') && lastRound(m) ? 'on' : 'soft', ...(r.startsWith('last') && lastRound(m) ? { color: C.cream } : {}), layer: L.hud, tag: 'rule' + i, go: () => { void this.rules(); } }), t = this.line(RULE[r][0]); b.all[1].x -= 78; s.add(b); s.add(this.text(552, 20 - i * 58, t, Math.min(26, 150 / lengthOf(t, 1)), r.startsWith('last') && lastRound(m) ? C.cream : C.ink, L.hud + 2)); });
    // The own side of the cards.
    if (!this.shut || !this.many) { const p = see.mine, t = this.word('onBack'), q = 50, long = lengthOf(t, 23), total = long + 16 + p.length * q; if (p.length) { s.add(this.plate('board', -36, POOL, total + 44, 56, L.hand)); s.add(this.text(-36 - total / 2, POOL, t, 23, C.soft, L.hand + 1, { align: 'left' })); p.forEach((v, i) => this.price(v, -36 - total / 2 + long + 16 + (i + 0.5) * q, POOL, 52, L.hand + 1).forEach((a) => s.add(a))); } }
    s.add(this.plate(acting === this.V && !this.shut ? 'turn' : 'seat', -548, -206, 152, 92, L.hud)); const me = this.called(run, this.V); s.add(this.text(-548, -186, me, Math.min(25, 130 / lengthOf(me, 1)), C.ink, L.hud + 1)); this.score(this.V, -548, -222, 'center');
    const order = m.bags[this.V].map((_, k) => k).filter((k) => !m.bags[this.V][k].out).sort((a, b) => m.bags[this.V][a].w - m.bags[this.V][b].w), g = Math.min(122, 830 / Math.max(1, order.length)); if (this.shut && this.many) order.sort((a, b) => a - b); const can = this.give !== null && !this.shut;
    order.forEach((k, i) => { const x = -36 + (i - (order.length - 1) / 2) * g, b = m.bags[this.V][k], y = HAND; this.basket(this.V, k, x, y, Math.min(114, g), this.many ? 'old' : this.kept.bag, undefined, null, can && (m.phase !== 'call' || canClaim(m, this.V)), pointed(this.V, k)); if (this.shut && this.many) return; this.weight(b.w, x, y - 62, 1.12).forEach((a) => s.add(a)); if (b.seen) this.price(b.p, x, y + 12, 58, L.hand + 4).forEach((a) => s.add(a)); if (m.worst === k && m.skill[this.V] === 'mirror') s.add(this.pic(art.get('worst'), x + 34, y + 40, L.hand + 5, { width: 42, height: 42 })); });
    this.lights();
  }
  private lot(x: number): void { const v = this.m.down.reduce((t, d) => t + this.m.bags[d.seat][d.k].p, 0); this.price(v, x, MID + 6, 84, L.hand + 2).forEach((a) => this.all.add(a)); }
  private score(q: number, x: number, y: number, align: 'right' | 'center'): void { const v = this.m.sum[q] + (this.m.phase === 'pause' || this.m.phase === 'over' ? 0 : this.m.now[q]); this.all.add(this.sign(x, y, num(v), 36, v < 0 ? '#3d6f78' : C.brick, L.hud + 1, { align: align })); }
  private weight(w: number, x: number, y: number, z: number): Actor[] { return [this.pic(this.art.get('weight'), x, y, L.hand + 3, { width: 74 * z, height: 45 * z }), this.sign(x, y + 1, String(w), 31 * z, C.cream, L.hand + 4)]; }
  private basket(seat: number, k: number, x: number, y: number, size: number, kind: string, p: number | null | undefined, c: number | null, live: boolean, pointed: boolean): void {
    const s = this.all, lit = s.add(this.pic(this.art.get('lit'), x, y + 1, L.hand, { width: size * 1.06, height: size * 1.06 })), a = s.add(this.pic(this.art.get('bag-' + kind), x, y, L.hand + 1, { width: size * 0.98, height: size * 0.98 })); lit.visible = false; this.cards.push({ seat: seat, k: k, x: x, y: y, lit: lit }); if (p !== undefined) this.price(p, x, y + 1, size * 0.66, L.hand + 2).forEach((v) => s.add(v)); if (c !== null) s.add(this.pic(this.art.get('ware-' + c), x - size * 0.33, y + size * 0.36, L.hand + 4, { width: 32, height: 32 })); const chalk = Math.min(3, this.m.bags[seat][k].chalk); for (let i = 0; i < chalk; i++) s.add(this.pic(this.art.get('chalk'), x + size * 0.33 - i * 12, y - size * 0.14, L.hand + 4, { width: 15, height: 32 }));
    if (pointed) { const f = s.add(this.pic(this.art.get('finger'), x, y, L.hand + 6, { width: 62, height: 53 })); const mine = seat === this.V, off = size * (mine ? 0.42 : -0.5); f.angle = mine ? -90 : 90; f.y = y + off; const t0 = this.ctx.time.now; this.each(() => { f.y = y + off + Math.sin((this.ctx.time.now - t0) * 2.4) * 4; }, () => f.alive); }
    if (live) { this.spot({ x: x, y: y, w: size, h: Math.max(size, 90), layer: L.hand + 1, go: () => this.tap(seat, k), tag: `c${seat}-${k}`, alive: () => a.alive, focus: () => { if (seat === this.V) this.about(k); } }); }
  }
  private lights(): void { for (const c of this.cards) c.lit.visible = c.seat === this.V && c.k === this.mine || this.sel.some((p) => p.seat === c.seat && p.ks.includes(c.k)); }

  // ───────── words ─────────

  private hint(text: string, who = -1): void { const h = this.words2; h.clear(); let size = 28, t = text; while (lengthOf(t, size) > 1010 && size > 23) size--; if (lengthOf(t, size) > 1010) t = this.wrapped(text, size, 1000); const wide = Math.max(...t.split('\n').map((r) => lengthOf(r, size))), rows = t.split('\n').length, dx = who >= 0 ? 34 : 0, w = wide + 56 + dx * 2; h.add(this.plate('tip', 0, SAY, w, rows * size * 1.3 + 18, L.tip)); if (who >= 0) h.add(this.face(who, 0, -w / 2 + 40, SAY, 66, L.tip + 2)); h.add(this.text(dx, SAY + 1, t, size, C.ink, L.tip + 1)); }
  private about(k: number): void { const w = this.m.bags[this.V][k].w, light = !!this.m.rules.light, more = this.L.heavy.filter((v) => light ? v < w : v > w).length; this.hint(more ? this.word(light ? 'lighter' : 'heavier', w, more) : this.word(light ? 'lightest' : 'heaviest', w)); }
  /** One thing to know, with what it is about lit up. Goes on with a press. */
  private async tip(id: keyof typeof TIPS, about: Card[]): Promise<void> {
    await this.calm(); this.deep = 1; const h = new Heap(), was = this.onBack; for (const c of about) { const f = h.add(this.pic(this.art.get('lit'), c.x, c.y < 0 ? c.y - 15 : c.y, L.tip, { width: 124, height: c.y < 0 ? 154 : 122 })); f.alpha = 0.9; } const t = this.wrapped(this.line(TIPS[id]), 31, 640), y = id === 'see' ? -232 : about.length && about[0].y > 0 ? -70 : 20, tall = Math.max(120, t.split('\n').length * 42 + 50); this.words2.clear(); h.add(this.plate('sheet', 0, y, 1000, tall + 30, L.sheet)); h.add(this.text(-100, y + 1, t, 31, C.ink, L.sheet + 1));
    await new Promise<void>((next) => { const go = (): void => { h.clear(); this.deep = 0; this.onBack = was; next(); }; h.add(this.button({ x: 366, y: y, w: 190, h: 88, label: this.word('on'), size: 30, kind: 'main', layer: L.sheet + 1, tag: 'tip', go: go })); this.onBack = go; this.lead('tip'); });
  }
  /** A sheet with buttons; gives the one that was pressed. */
  private async ask(w: number, h: number, head: string, fill: (s: Heap) => void, rows: [label: string, tag: string][], back?: string): Promise<string> {
    await this.calm(); this.deep = 1; this.words2.clear(); const s = new Heap(), was = this.onBack; s.add(this.veil(0.5)); s.add(this.plate('sheet', 0, 0, w, h, L.sheet)); s.add(this.sign(0, h / 2 - 66, head, 42, C.ink, L.sheet + 1)); fill(s);
    return new Promise((done) => { const go = (t: string): void => { s.clear(); this.deep = 0; this.onBack = was; done(t); }, each = Math.min(300, (w - 90) / rows.length - 16); rows.forEach(([label, tag], i) => s.add(this.button({ x: (i - (rows.length - 1) / 2) * (each + 16), y: 78 - h / 2, w: each, h: 86, label: label, size: 30, kind: i ? 'button' : 'main', layer: L.sheet + 1, tag: tag, go: () => go(tag) }))); this.onBack = () => { if (back) go(back); else { this.save(); this.ctx.goto(this.play.n < 0 ? 'title' : 'road'); } }; this.lead(rows[0][1]); });
  }
  private async rules(): Promise<void> {
    if (this.deep) return; const r = rulesOf(this.m.rules), was = this.first; await this.ask(940, 330 + r.length * 74, this.word('rules0'), (s) => { const y = 72 + r.length * 37; r.forEach((v, i) => { s.add(this.pic(this.art.get(v.replace(/\d/, '')), -396, y - i * 74, L.sheet + 1, { width: 60, height: 60 })); s.add(this.text(-350, y - i * 74, this.wrapped(this.line(RULE[v][1]), 27, 740), 27, C.ink, L.sheet + 1, { align: 'left' })); }); const p = SHEETS[this.m.rules.sheet], yy = y - r.length * 74 - 8; s.add(this.text(0, yy + 6, this.word('prices'), 25, C.soft, L.sheet + 1)); p.forEach((v, i) => this.price(v, (i - 6) * 64, yy - 44, 58, L.sheet + 1).forEach((a) => s.add(a))); }, [[this.word('back'), 'shut']], 'shut'); this.lead(was);
  }

  // ───────── the one with the device ─────────

  private say2(): void { const { m } = this; if (m.phase === 'call') this.hint(this.word(m.rules.two ? 'call1' : 'call')); else if (m.phase === 'pick') this.hint(this.word(m.points[m.down.length].ks.length > 1 ? 'pick' : 'pick1'), this.play.who[m.caller]); else if (m.phase === 'lay') this.hint(this.word('lay')); else if (m.phase === 'swap') this.hint(this.word('swap', this.called(this.play, (m.turn + 1) % m.n))); else if (m.phase === 'let') this.hint(this.word('let', num(m.down.reduce((t, d) => t + m.bags[d.seat][d.k].p, 0)))); }
  private choose(): Promise<Act> {
    const { m } = this; this.sel = []; this.mine = null; const said = new Promise<Act>((done) => { this.give = (a) => { this.give = null; this.go = null; this.acts.clear(); this.sel = []; this.mine = null; done(a); }; }); this.draw(); this.say2(); const a = this.acts; a.clear();
    if (m.phase === 'let') { a.add(this.button({ x: 500, y: -206, w: 260, h: 88, label: this.word('yes'), size: 31, kind: 'main', layer: L.hud, tag: 'do', go: () => this.give?.({ t: 'let', yes: true }) })); a.add(this.button({ x: 500, y: -306, w: 260, h: 84, label: this.word('no'), size: 29, layer: L.hud, tag: 'no', go: () => this.give?.({ t: 'let', yes: false }) })); this.lead('do'); return said; }
    a.add(this.button({ x: 526, y: -204, w: 212, h: 92, label: this.word(m.phase === 'call' ? 'point' : m.phase === 'swap' ? 'give' : 'down'), size: 36, kind: 'main', layer: L.hud, tag: 'do', go: () => this.confirm() })); if (canClaim(m, m.turn)) a.add(this.button({ x: 526, y: -306, w: 212, h: 84, label: this.word('claim'), size: 31, note: `+${m.bags[m.turn].filter((b) => !b.out && !b.seen).length - 1} / −${MISS}`, layer: L.hud, tag: 'claim', go: () => this.shout() }));
    const first = m.phase === 'call' ? this.cards.find((c) => c.seat !== this.V) : m.phase === 'pick' ? this.cards.find((c) => c.seat === this.V && m.points[m.down.length].ks.includes(c.k)) : this.cards.find((c) => c.seat === this.V); this.lead(first ? `c${first.seat}-${first.k}` : 'do'); return said;
  }
  private tap(seat: number, k: number): void {
    const { m } = this; if (!this.give) return; hear(this.ctx, 'tap', { volume: 0.35 }); if (seat === this.V) { if (this.mine === k && m.phase !== 'call') { this.confirm(); return; } this.mine = k; this.about(k); this.lights(); return; }
    if (m.phase !== 'call') return; const need = m.rules.two ? 2 : 1, had = this.sel.find((p) => p.seat === seat); if (had?.ks.includes(k)) { if (fair(m, this.sel)) { this.confirm(); return; } had.ks = had.ks.filter((v) => v !== k); if (!had.ks.length) this.sel = this.sel.filter((p) => p !== had); } else if (had) { had.ks.push(k); if (had.ks.length > 2) had.ks.shift(); } else { if (this.sel.length >= need) this.sel.shift(); this.sel.push({ seat: seat, ks: [k] }); } this.lights(); if (fair(m, this.sel) && this.ctx.input.device !== 'touch') this.focusOn('do');
  }
  private confirm(): void {
    const { m } = this; if (!this.give) return; const no = (): void => { hear(this.ctx, 'nope', { volume: 0.4 }); this.say2(); }; if (m.phase === 'call') { if (fair(m, this.sel)) this.give({ t: 'call', to: this.sel }); else no(); return; } if (this.mine === null) { no(); return; } if (m.phase === 'swap') { this.give({ t: 'swap', k: this.mine }); return; } if (m.phase === 'pick' && !m.points[m.down.length].ks.includes(this.mine)) { no(); return; } if (m.phase === 'pick' || m.phase === 'lay') this.give({ t: 'lay', k: this.mine });
  }
  private shout(): void { const { m } = this; if (!this.give || !canClaim(m, this.V)) return; if (this.mine === null || m.bags[this.V][this.mine].seen) { hear(this.ctx, 'nope', { volume: 0.4 }); this.hint(this.word('choose') + ' ' + this.word('claimHow', m.bags[this.V].filter((b) => !b.out && !b.seen).length - 1)); return; } this.give({ t: 'claim', k: this.mine }); }
  /** Waits for a press on the button, or anywhere. */
  private next(): Promise<void> { return new Promise((done) => { let over = false; const go = (): void => { if (over) return; over = true; this.go = null; this.acts.clear(); done(); }; this.acts.clear(); this.acts.add(this.button({ x: 526, y: -204, w: 212, h: 92, label: this.word('on'), size: 34, kind: 'main', layer: L.hud, tag: 'on', go: go })); this.lead('on'); void this.wait(0.25).then(() => { if (this.acts.busy) this.go = go; }); }); }

  // ───────── one step after the other ─────────

  private async loop(): Promise<void> {
    const { m, play: run } = this, person = (q: number): boolean => run.who[q] < 0; await this.wait(0.35); if (!run.begun) { await this.intro(); run.begun = true; this.save(); }
    for (;;) {
      await this.calm(); if (m.phase === 'over') { await this.finale(); return; }
      if (m.phase === 'pause') { this.draw(); await this.table(this.word('handEnd', m.hand + 1), [[this.word('nextHand'), 'next']]); this.act({ t: 'on' }); this.shut = this.many; hear(this.ctx, 'deal', { volume: 0.5 }); this.mood = null; continue; }
      if (m.phase === 'show') { await this.shown(); continue; }
      const q = m.turn; if (person(q)) {
        if (this.many && (this.shut || this.V !== q)) { this.shut = true; this.draw(); await this.hand2(q); this.V = q; this.shut = false; } this.draw(); await this.teach(); const a = await this.choose(); await this.apply(q, a); continue;
      }
      if (this.many && run.who.some((w, i) => w < 0 && i !== this.V)) this.shut = true; this.draw(); if (m.phase !== 'pick') this.hint(this.word('waits', this.called(run, q)), run.who[q]); await this.wait(m.phase === 'pick' ? 0.75 : 0.6); await this.calm(); const lesson = run.n === 0 && !this.kept.told.includes('weight'), a = decide(m, lesson ? { old: false, slip: 0 } : run.hands[q], Math.random); await this.apply(q, a);
    }
  }
  private act(a: Act): void { act(this.m, a); this.save(); }
  private async apply(q: number, a: Act): Promise<void> {
    const { m, play: run } = this, bot = run.who[q] >= 0, name = this.called(run, q); if (a.t === 'lay') { const c = this.cards.find((v) => v.seat === q && v.k === a.k); this.from = c ? { x: c.x, y: c.y } : null; } this.mood = null; this.act(a); hear(this.ctx, a.t === 'lay' ? 'down' : a.t === 'call' ? 'point' : 'move', { volume: 0.5 });
    if (a.t === 'claim') { const n = m.claimed[q], ok = n > 0; if (q === 0 && !this.many) { run.hit[0]++; if (ok) run.hit[1]++; this.save(); } this.draw(); const c = this.cards.find((v) => v.seat === q && v.k === a.k); if (c) c.lit.visible = true; this.hint(this.word('says', name), run.who[q]); await this.wait(bot ? 1 : 0.7); await this.calm(); hear(this.ctx, ok ? 'right' : 'wrong', { volume: 0.5 }); this.hint(this.word('says', name) + ' ' + this.word(ok ? 'right' : 'wrong', n), run.who[q]); await this.wait(1.3); return; }
    this.draw(); if (a.t === 'call' && bot) { const lines = PEOPLE[run.who[q]].call, to = a.to.map((p) => this.called(run, p.seat)), text = Math.random() < 0.4 ? this.line(lines[Math.floor(Math.random() * lines.length)]) : this.word('points', name, to.length > 1 ? this.word('both', to[0], to[1]) : to[0]); this.hint(text, run.who[q]); await this.wait(1.15); return; }
    if (a.t === 'swap') { await this.wait(0.5); return; } this.words2.clear(); await this.wait(0.4);
  }
  private async shown(): Promise<void> {
    const { m, play: run } = this, e = m.end!, bot = run.who[e.win]; if (this.many) this.shut = true; this.mood = e.got ? { seat: e.win, to: e.got > 0 ? 1 : 2 } : null; this.draw(); hear(this.ctx, e.got > 0 ? 'good' : e.got < 0 ? 'bad' : 'move', { volume: 0.5 }); const said = this.word(e.why === 'rope' ? 'rope' : e.why === 'stone' ? 'stone' : e.why === 'let' ? 'letDone' : 'takes', this.called(run, e.win), num(e.got)); this.hint(bot >= 0 && e.got && Math.random() < 0.3 ? said + ' ' + this.quote(bot, e.got > 0) : said, bot); await this.wait(0.25);
    if (run.n === 0 && this.kept.told.includes('pick') && this.tell('see')) { const at = m.down.findIndex((d) => d.seat === 0), step = 168; await this.wait(0.6); await this.tip('see', [{ seat: 0, k: 0, x: -30 + (at - (m.n - 1) / 2) * step, y: MID, lit: null as never }]); const c = this.cards.filter((v) => v.seat === 0 && m.bags[0][v.k].chalk); if (c.length && this.tell('chalk')) await this.tip('chalk', c); this.hint(said, bot); }
    await this.next(); this.mood = null; this.act({ t: 'on' }); this.words2.clear();
  }
  private quote(who: number, good: boolean): string { const t = this.line((good ? PEOPLE[who].good : PEOPLE[who].bad)[0]); return this.lang === 'ja' ? `「${t}」` : `“${t}”`; }
  /** What has to be known now for the first time. */
  private async teach(): Promise<void> { const { m, play: run } = this; if (run.n < 0) return; const own = this.cards.filter((c) => c.seat === this.V), others = this.cards.filter((c) => c.seat !== this.V); if (m.phase === 'pick') { if (this.tell('weight')) await this.tip('weight', own); if (this.tell('pick')) await this.tip('pick', own.filter((c) => m.points[m.down.length].ks.includes(c.k))); } if (m.phase === 'call') { if (this.tell('price')) await this.tip('price', others); if (this.tell('call')) await this.tip('call', others); } if (canClaim(m, m.turn) && this.tell('claim')) await this.tip('claim', own); }

  // ───────── between the rounds ─────────

  private async intro(): Promise<void> {
    const { play: run, m } = this, r = rulesOf(m.rules), folk = run.who.filter((w) => w >= 0), head = run.n < 0 ? this.word('friends') : this.word('table', run.n + 1) + '  ' + this.line(TABLES[run.n].name), hello = folk.length ? folk[Math.floor(Math.random() * folk.length)] : -1, tall = 400 + r.length * 70 + (hello >= 0 ? 70 : 0);
    await this.ask(960, tall, head, (s) => { let y = tall / 2 - 172; const wide = Math.min(200, 820 / run.who.length); run.who.forEach((w, i) => { const x = (i - (run.who.length - 1) / 2) * wide; if (w >= 0) s.add(this.face(w, w === hello ? 1 : 0, x, y, 112, L.sheet + 1)); else this.human(i, x, y, 96, L.sheet + 1).forEach((a) => s.add(a)); const name = this.called(run, i); s.add(this.text(x, y - 72, name, Math.min(25, (wide - 10) / lengthOf(name, 1)), C.soft, L.sheet + 1)); }); y -= 130; if (hello >= 0) { s.add(this.text(0, y, this.wrapped(this.quoteOf(this.line(PEOPLE[hello].hello)), 27, 860), 27, C.ink, L.sheet + 1)); y -= 70; } r.forEach((v, i) => { s.add(this.pic(this.art.get(v.replace(/\d/, '')), -410, y - i * 70, L.sheet + 1, { width: 58, height: 58 })); s.add(this.text(-366, y - i * 70, this.wrapped(this.line(RULE[v][1]), 27, 760), 27, C.ink, L.sheet + 1, { align: 'left' })); }); }, [[this.word('sit'), 'sit']]);
  }
  private quoteOf(t: string): string { return this.lang === 'ja' ? `「${t}」` : `“${t}”`; }
  private hand2(q: number): Promise<string> { const name = this.called(this.play, q); return this.ask(760, 420, this.word('pass', name), (s) => { this.human(q, 0, 40, 120, L.sheet + 1).forEach((a) => s.add(a)); s.add(this.text(0, -60, this.word('passHow'), 28, C.soft, L.sheet + 1)); }, [[this.word('me'), 'me']]); }
  /** Everybody with what this hand and all hands have brought. */
  private table(head: string, rows: [string, string][], note = ''): Promise<string> {
    const { m, play: run } = this, order = m.sum.map((_, i) => i).sort((a, b) => m.sum[b] - m.sum[a]), n = m.n, step = n > 4 ? 70 : 78, tall = 296 + n * step + (note ? 66 : 0); return this.ask(880, tall, head, (s) => { let y = tall / 2 - 144; order.forEach((q) => { const w = run.who[q], place = m.sum.filter((v) => v > m.sum[q]).length; if (w < 0) s.add(this.plate('main', 0, y, 780, step - 6, L.sheet + 1)); s.add(this.sign(-350, y, String(place + 1), 34, C.brick, L.sheet + 2)); if (w >= 0) s.add(this.face(w, m.phase === 'over' ? place === 0 ? 1 : 0 : 0, -286, y, step - 6, L.sheet + 2)); else this.human(q, -286, y, step - 16, L.sheet + 2).forEach((a) => s.add(a)); s.add(this.text(-236, y, this.called(run, q), 30, C.ink, L.sheet + 2, { align: 'left' })); s.add(this.text(180, y, (m.now[q] > 0 ? '+' : '') + num(m.now[q]), 27, C.soft, L.sheet + 2)); s.add(this.sign(330, y, num(m.sum[q]), 40, C.ink, L.sheet + 2)); y -= step; }); if (note) s.add(this.text(0, y + 2, this.wrapped(note, 27, 780), 27, C.ink, L.sheet + 2)); }, rows, m.phase === 'pause' ? undefined : 'road');
  }
  private async finale(): Promise<void> {
    const { m, play: run, kept } = this, own = run.n < 0, place = m.sum.filter((v) => v > m.sum[0]).length, got = place === 0 ? 3 : place === 1 ? 2 : 1, opened = count(kept, run, got); kept.run = null; if (opened && run.n + 1 < TABLES.length) kept.at = run.n + 1; this.save(); this.ctx.platform.event('level_end', { level: run.n + 1, stars: got }); this.draw(); hear(this.ctx, place === 0 ? 'won' : 'lost', { volume: 0.5 }); const best = Math.max(...m.sum), names = m.sum.flatMap((v, i) => v === best ? [this.called(run, i)] : []); const have = kept.strokes[run.n] ?? 0; let note = own ? this.word('winner', names.length > 1 ? this.word('both', names[0], names[1]) : names[0]) : this.word((['first', 'second', 'rest'] as Word[])[Math.min(2, place)] as 'first') + (opened ? (run.n + 1 < TABLES.length ? ' ' + this.word('passed') : '') + ' +6 ' : have < MARKS ? ` ${have}/${MARKS}` : ''); if (!own && run.hit[0]) note += ' ' + this.word('claims', run.hit[1], run.hit[0]);
    const last = opened && run.n === TABLES.length - 1, more = !own && opened && !last, t = await this.table(own ? this.word('friends') : this.line(TABLES[run.n].name), last ? [[this.word('on'), 'end']] : more ? [[this.word('next'), 'more'], [this.word('again'), 'again'], [this.word('road'), 'road']] : [[this.word('again'), 'again'], [this.word(own ? 'leave' : 'road'), 'road']], note); if (t === 'end') { this.ctx.goto('end'); return; } if (t === 'road') { this.ctx.goto(own ? 'title' : 'road'); return; } if (own) sitOwn(kept); else sit(kept, t === 'more' ? run.n + 1 : run.n); this.save(); this.ctx.goto('game');
  }
}
export function game(ctx: Ctx): void { new Play(ctx); }
