// A night at the radio: the chart with the squares that are still possible, what is asked and told, what comes back, and the candle.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C } from './art';
import { crewName, FOG, Heap, L, nightOf, Scene, spoken, voice, type Run } from './common';
import { after, allSea, answer, belief, best, can, DIRS, FIXES, heard, isWater, norm, NIGHTS, outcomes, over, speak, TOOLS, ways, worth, type Act, type Ask, type Belief, type Dir, type Night, type Quirk, type Said } from './rules';
import { hear } from './sounds';
import { clamp, ease, lengthOf } from './stage';
import { CHAT, HABIT, LATE, SAY, TALES, WHO, type Line, type Word } from './words';

/** Rows that break between words, also where a language writes none of the gaps. */
function words(s: Scene, text: string, size: number, width: number): string {
  const Cut = (Intl as unknown as { Segmenter?: new (lang: string, o: { granularity: 'word' }) => { segment(t: string): Iterable<{ segment: string }> } }).Segmenter; if (s.lang === 'en' || !Cut) return s.wrapped(text, size, width); const f = s.look.body(s.lang)[1], rows = ['']; let last = '';
  // A particle stays with the word in front of it, a mark with whatever it closes.
  const bits: string[] = []; for (const { segment: v } of new Cut(s.lang, { granularity: 'word' }).segment(text)) { if (bits.length && (/^[、。，！？：；」』”）…]/.test(v) || (s.lang === 'ja' && !/[、。！？]$/.test(last) && /^(の|は|が|を|に|へ|で|と|も|や|か|て|た|だ|な|ね|よ|さ|から|まで|より|いる|ます|です|ない|たい|れる|って|せる)$/.test(v)) || (s.lang === 'zh' && /^[的了吧呢吗]$/.test(v)) || /[「『“（]$/.test(last))) bits[bits.length - 1] += v; else bits.push(v); last = v; }
  for (const v of bits) { const r = rows.length - 1; if (rows[r] && lengthOf(rows[r] + v, size * f) > width + (/[、。，！？]$/.test(v) ? size * 0.5 : 0)) rows.push(v); else rows[r] += v; } return rows.join('\n');
}
const CX = -30, CY = -30, SIZE = 600, ASKS: Ask[] = ['n', 'e', 's', 'w', 'depth', 'bell'];
export function radio(ctx: Ctx): void { const s = new Scene(ctx, 'night'), run = s.kept.run ?? nightOf(s, 0); if (!s.kept.run) { s.kept.run = run; s.save(); } new Radio(s, run); }

class Radio {
  private s: Scene; private run: Run; private r: Night; private i = 0; private go: Dir | '' = ''; private far = 0; private tea = false; private calm = false; private busy = false; private z: number; private way: number[];
  private lit: { a: Actor; to: number }[] = []; private marks = new Heap(); private board = new Heap(); private words = new Heap(); private note = new Heap(); private wax: Actor; private flame: Actor; private left: Actor; private face: Actor; private fogs: Actor[] = []; private name: Actor;
  constructor(s: Scene, run: Run) {
    this.s = s; this.run = run; this.r = run.night; const { art } = s, c = this.r.chart; this.z = SIZE / c.w; this.way = ways(c); this.i = Math.max(0, this.r.ships.findIndex((v) => v.state === 'sea'));
    s.pic(art.get('room'), 0, 0, L.back, { width: 1660, height: 760 }); s.plate('glass', CX, CY, SIZE + 22, SIZE + 22, L.far);
    c.cells.forEach((v, k) => { const [x, y] = this.at(k); const a = s.pic(art.get('lit'), x, y, L.air, { width: this.z - 3, height: this.z - 3 }); a.alpha = 0; this.lit.push({ a: a, to: 0 }); s.pic(art.get('c-' + v), x, y, L.folk, { width: this.z * 0.94, height: this.z * 0.94 }); });
    for (let k = 1; k < c.w; k++) { s.box(CX - SIZE / 2 + k * this.z, CY, 1.5, SIZE, C.line, L.air + 1).alpha = 0.22; s.box(CX, CY - SIZE / 2 + k * this.z, SIZE, 1.5, C.line, L.air + 1).alpha = 0.22; }
    const sweep = s.pic(art.get('sweep'), CX, CY, L.folk + 2, { width: SIZE, height: SIZE }); sweep.alpha = 0.3; let t = 0; s.each((dt) => { t += dt; sweep.angle = -t * 14; for (const v of this.lit) if (v.a.alpha !== v.to) v.a.alpha += clamp(v.to - v.a.alpha, -dt * 1.6, dt * 1.6); });
    // The candle: one ring for every quarter of an hour.
    const cx = 306, h = 470; s.plate('soft', cx, CY, 50, SIZE + 22, L.hud); for (let k = 1; k < this.r.candle; k++) s.box(cx, CY - 288 + h * k / this.r.candle, 40, 2, C.line, L.hud + 1).alpha = 0.6; this.wax = s.box(cx, CY, 24, 100, '#cfe9d8', L.hud + 2, 3); this.flame = s.pic(art.get('flame'), cx, 0, L.hud + 3, { width: 52, height: 66 }); this.left = s.text(cx, 254, '', 27, C.amber, L.hud + 3); this.burn();
    // The window with somebody behind the fog.
    s.plate('glass', -500, 172, 268, 206, L.hud); this.face = s.pic(art.get('fog'), -500, 176, L.hud + 1, { width: 196, height: 196 }); for (const [x, y] of [[-540, 190], [-460, 160]]) this.fogs.push(s.pic(art.get('fog'), x, y, L.hud + 2, { width: 170, height: 150 })); s.each(() => this.fogs.forEach((a, k) => { a.x = (k ? -460 : -540) + 10 * Math.sin(t * 0.4 + k * 2); })); this.name = s.text(-500, 50, '', 27, C.pale, L.hud + 1);
    s.button({ x: -596, y: 322, w: 76, h: 66, icon: art.get('bars'), iconSize: 36, layer: L.hud, tag: 'pause', go: () => this.stop() }); s.onBack = () => { if (!s.deep) this.stop(); }; s.button({ x: -508, y: 322, w: 84, h: 66, icon: art.get('book'), iconSize: 50, layer: L.hud, tag: 'log', go: () => this.log() });
    s.each(() => { if (s.deep || this.busy) return; const p = s.ctx.input; ASKS.forEach((q, k) => { if (p.pressed('q' + (k + 1))) this.ask(q); }); if (p.pressed('say') && this.go) void this.tell(); if (p.pressed('ship')) this.other(); });
    s.lead('ask-n'); this.touch(); this.show(true); s.lead('ask-n'); void this.open();
  }
  private at(k: number): [number, number] { const w = this.r.chart.w; return [CX - SIZE / 2 + (k % w + 0.5) * this.z, CY + SIZE / 2 - (Math.floor(k / w) + 0.5) * this.z]; }
  private get story(): boolean { return this.run.n < FOG; }
  private burn(): void { const k = clamp(this.r.left / this.r.candle, 0, 1), h = Math.max(4, 470 * k); this.wax.scaleY = h / 100; this.wax.y = CY - 288 + h / 2; this.flame.y = CY - 288 + h + 26; this.flame.visible = this.r.left > 0; this.left.setText(String(this.r.left)); }

  // ───────── what is on the screen ─────────

  /** The chart after all that has been said. */
  private show(quick = false): void {
    const { s, r } = this, b = r.ships[this.i].state === 'sea' ? belief(r, this.i) : new Map() as Belief, most = Math.max(...b.values(), 1e-9); this.lit.forEach((v, k) => { const w = b.get(k); v.to = w ? 0.4 + 0.6 * w / most : 0; if (quick) v.a.alpha = v.to; });
    this.ghosts(b); this.panel(); const who = r.ships[this.i]; this.face.setImage(s.art.get(this.portrait())); this.face.alpha = who.state === 'home' ? 1 : 0.24; this.fogs.forEach((a) => { a.visible = who.state !== 'home'; }); const name = crewName(who, s).split(/[,、，]/)[0]; this.name.setText(name);
  }
  private portrait(i = this.i): string { const v = this.r.ships[i]; return 'p-' + (v.who === 'guest' ? 'g' + v.name : v.who); }
  /** Where every lit square would end up with the move that is being put together. */
  private ghosts(b = belief(this.r, this.i)): void {
    const { s, r, marks: h } = this, z = this.z; h.clear(); if (b.size === 1) h.add(s.pic(s.art.get('boat'), ...this.at([...b.keys()][0]), L.folk + 4, { width: z * 0.8, height: z * 0.8 }));
    r.ships.forEach((v, k) => { if (k === this.i || v.state !== 'sea') return; const o = belief(r, k); if (o.size && o.size < 8) for (const at of o.keys()) h.add(s.pic(s.art.get('second'), this.at(at)[0] + z * 0.3, this.at(at)[1] + z * 0.3, L.folk + 3, { width: z * 0.7, height: z * 0.7 })); });
    if (!this.go || !b.size || b.size > 40) return; const act: Act = { ship: this.i, go: this.go, n: this.far, calm: this.calm }, q = heard(r.ships[this.i]), seen = new Set<string>(); for (const at of b.keys()) for (const o of outcomes(r.chart, at, act, q, false)) { const bad = o.said.go === 'rock', key = `${o.at}${bad}`; if (seen.has(key)) continue; seen.add(key); const [x, y] = this.at(o.at); h.add(s.pic(s.art.get(bad ? 'crash' : 'ghost'), x, y, L.folk + 5, { width: z * (bad ? 0.62 : 0.96), height: z * (bad ? 0.62 : 0.96) })); }
  }
  private habits(): Quirk[] { const { n } = this.run; return this.story ? FIXES.filter((q) => n >= { depth: 1, dist: 3, like: 6, ew: 9, both: 99, few: 99 }[q]) : FIXES; }
  /** The buttons right and left. */
  private panel(): void {
    const { s, r, board: h } = this, { art } = s, me = r.ships[this.i], was = s.at?.tag ?? ''; h.clear(); const off = me.state !== 'sea', learnt = this.story && this.run.n === 0 && !s.kept.told.includes('h2');
    h.add(s.text(394, 236, s.word('ask'), 30, C.lit, L.hud + 1)); const grid: [Ask, number, number][] = [['n', 490, 232], ['w', 394, 136], ['depth', 490, 136], ['e', 586, 136], ['s', 490, 40], ['bell', 586, 40]]; for (const [q, x, y] of grid) h.add(s.button({ x: x, y: y, w: 90, h: 90, kind: this.tea ? 'light' : 'ask', icon: art.get(q.length > 1 ? q : 'a-' + q), iconSize: 62, layer: L.hud, tag: 'ask-' + q, off: off, go: () => this.ask(q) }));
    if (!learnt) { h.add(s.text(394, -86, s.word('go'), 30, C.lit, L.hud + 1)); const pad: [Dir, number, number][] = [['n', 490, -90], ['w', 394, -186], ['e', 586, -186], ['s', 490, -282]]; for (const [d, x, y] of pad) { h.add(s.button({ x: x, y: y, w: 90, h: 90, kind: this.go === d ? 'light' : 'go', icon: art.get('g-' + d), iconSize: 60, layer: L.hud, tag: 'go-' + d, off: off, go: () => this.point(d) })); if (this.go === d) for (let k = 0; k < this.far; k++) h.add(s.dot(x - (this.far - 1) * 8 + k * 16, y - 34, 5, C.amber, L.hud + 3)); }
      h.add(s.button({ x: 490, y: -186, w: 94, h: 94, kind: this.go ? 'main' : 'soft', label: this.go ? String(this.far) : undefined, icon: this.go ? undefined : art.get('mic'), iconSize: 54, size: 44, color: C.ink, layer: L.hud, tag: 'say', go: () => { if (this.go) void this.tell(); else this.say(s.word('h3')); } })).all.forEach((a, k) => { if (k && this.go) a.y += 14; }); if (this.go) h.add(s.text(490, -216, s.word('sayIt'), s.lang === 'en' ? 21 : 24, C.ink, L.hud + 3)); }
    this.habits().forEach((q, k) => { const x = -566 + (k % 2) * 134, y = -8 - Math.floor(k / 2) * 86, on = me.fix.includes(q); h.add(s.button({ x: x, y: y, w: 128, h: 80, kind: on ? 'light' : 'button', icon: art.get('f-' + q), iconSize: 46, layer: L.hud, tag: 'fix-' + q, off: off, go: () => this.fix(q) })).all[1].x -= 36; h.add(s.text(x + 26, y, s.line(HABIT[q][0]), 24, on ? C.lit : C.pale, L.hud + 2)); });
    const low: [string, string, number, boolean, () => void][] = []; if (r.tea) low.push(['tea', 'tea', r.tea, this.tea, () => { this.tea = !this.tea; if (this.tea) this.say(s.word('teaOn')); this.panel(); }]); if (r.tide && r.chart.cells.some((v) => '<>^v'.includes(v))) low.push(['tide', 'tide', r.tide, this.calm, () => { this.calm = !this.calm; if (this.calm) this.say(s.word('tideOn')); this.panel(); this.ghosts(); }]); low.forEach(([icon, tag, n, on, go], k) => { const x = -566 + k * 134; h.add(s.button({ x: x, y: -184, w: 128, h: 76, kind: on ? 'light' : 'button', icon: art.get(icon), iconSize: 62, layer: L.hud, tag: tag, go: go })); void n; }); if (r.horns) { h.add(s.pic(art.get('horn'), 394, -286, L.hud, { width: 54, height: 54 })); h.add(s.text(394, -324, '×' + r.horns, 26, C.amber, L.hud)); }
    if (r.ships.length > 1) { const o = 1 - this.i, v = r.ships[o]; h.add(s.button({ x: -500, y: -284, w: 262, h: 92, kind: 'go', icon: art.get(this.portrait(o)), iconSize: 80, label: crewName(v, s).split(/[,、，]/)[0], size: 25, layer: L.hud, tag: 'other', go: () => this.other() })).all[1].alpha = v.state === 'home' ? 1 : 0.3; if (v.state === 'home') h.add(s.pic(art.get('tick'), -386, -254, L.hud + 3, { width: 44, height: 44 })); }
    for (let k = 0; k < 3; k++) { const a = h.add(s.pic(art.get(k < me.hull ? 'boat' : 'crash'), -604 + k * 38, 92, L.hud + 3, { width: 36, height: 36 })); a.alpha = k < me.hull ? 0.95 : 0.7; }
    if (!s.deep) s.focusOn(was);
  }
  /** Something said, on the strip over the chart. kind: paper is the voice, tip is advice. */
  private say(text: string, kind: 'paper' | 'tip' | 'board' = 'tip'): void { if (kind === 'tip') { this.advise(text); return; } const { s, words: h } = this; h.clear(); const t = s.wrapped(text, 27, 590), two = t.includes('\n'); h.add(s.plate(kind, CX, 322, SIZE + 22, 76, L.tip)); h.add(s.text(CX, 323, t, two ? 26 : 29, C.cream, L.tip + 1)); }
  /** Advice, on a slip of paper low on the left; it goes with the next press. */
  private advise(text: string): void { const { s, note: h } = this, size = 26, t = words(s, text, size, 244), tall = t.split('\n').length * size * 1.36 + 30, y = -346 + tall / 2, born = s.ctx.time.now; h.clear(); h.add(s.plate('tip', -500, y, 272, tall, L.tip)); h.add(s.text(-500, y, t, size, C.ink, L.tip + 1)); const p = s.ctx.input; let on = true; s.each(() => { if (s.ctx.time.now - born > 0.6 && (p.pointer.pressed || p.pressed('use'))) { on = false; h.clear(); } }, () => on && h.busy); }
  private async open(): Promise<void> {
    const { s, r } = this; if (!r.lines) { this.busy = true; await s.wait(0.25); if (this.story) { const t = TALES[this.run.n]; this.hearing(); this.say(s.line(t.call), 'paper'); await s.wait(this.run.n ? 2.2 : 0.7); } this.busy = false; if (this.story && this.run.n) await this.log(true); } else { const e = r.ships[this.i].log; if (e.length) this.say(this.told(this.i, e[e.length - 1].said), 'paper'); } this.hint();
  }
  private hearing(i = this.i): void { hear(this.s.ctx, 'talk', { volume: 0.32, rate: voice(this.r.ships[i]) }); }
  private hint(): void {
    const { s, r, run } = this, b = belief(r, this.i), once = (id: Word): boolean => { if (!s.tell(id)) return false; this.say(s.word(id)); return true; }, f = (tag: string): void => { s.lead(tag); this.finger(tag); };
    if (!r.lines && run.n === 0) { this.say(s.word('h1')); f('ask-n'); return; } if (r.lines && once('h2')) { this.panel(); return; } if (b.size === 1 && !this.go && once('h3')) { f('go-' + this.good()); return; } if (r.lines > 1 && b.size > 1 && b.size < 5 && once('h4')) return; if (r.ships.length > 1 && r.lines > 1 && once('h5')) return; if (run.n > 2 && r.chart.cells.some((v) => '<>^v'.includes(v)) && r.lines > 1 && once('h6')) return; if (r.chart.cells.filter((v) => v === '钟').length > 1 && r.ships.some((v) => v.log.some((e) => e.said.bell)) && once('h7')) return;
    if (!s.first || !s.at) s.lead('ask-n');
  }
  private good(): Dir { const a = best(this.r, this.i, this.way, heard(this.r.ships[this.i])); return 'go' in a ? a.go : 'e'; }
  private finger(tag: string): void { const { s } = this, v = s.at; if (!v || v.tag !== tag) return; const n = this.r.lines, f = s.pic(s.art.get('hand'), v.x + 24, v.y - 40, L.fly, { width: 74, height: 74 }); let t = 0; s.each((dt) => { t += dt; f.y = v.y - 38 + 9 * Math.sin(t * 2.4); if (this.r.lines !== n || this.busy || this.go || s.deep) f.kill(); }, () => f.alive); }

  // ───────── the chart under a finger ─────────

  /** Drawing a line on the chart points out a move; a tap asks what somebody would say from there. */
  private touch(): void {
    const { s } = this, p = s.ctx.input.pointer; let from: [number, number] | null = null; const w = this.r.chart.w;
    s.each(() => {
      if (s.deep || this.busy) { from = null; return; } const inside = Math.abs(p.x - CX) < SIZE / 2 && Math.abs(p.y - CY) < SIZE / 2; if (p.pressed && inside) { from = [p.x, p.y]; return; } if (!from) return; const dx = p.x - from[0], dy = p.y - from[1], far = Math.max(Math.abs(dx), Math.abs(dy)), ready = s.kept.told.includes('h2') || this.run.n > 0;
      if (far > 34 && ready && this.r.ships[this.i].state === 'sea') { const d: Dir = Math.abs(dx) > Math.abs(dy) ? dx > 0 ? 'e' : 'w' : dy > 0 ? 'n' : 's', n = clamp(Math.round(far / this.z), 1, this.r.horns ? 4 : 3); if (d !== this.go || n !== this.far) { this.go = d; this.far = n; this.look(); } }
      if (!p.down) { if (far <= 34) { const x = Math.floor((from[0] - CX + SIZE / 2) / this.z), y = Math.floor((CY + SIZE / 2 - from[1]) / this.z); this.what(y * w + x); } from = null; }
    });
  }
  private what(k: number): void {
    const { s, r } = this; if (!isWater(r.chart.cells[k])) { this.say(s.word('notSea'), 'board'); return; } const q = r.ships[this.i].quirks.filter((v) => v === 'few'), see = DIRS.map((d) => { const v = answer(r.chart, k, d, q).see![0]; return `${s.word(d)} ${v.what ? `${this.short(v.what)} ${v.far}` : '—'}`; }).join('  ');
    this.say(`${s.word('ifHere')} ${see}`, 'board'); hear(s.ctx, 'move', { volume: 0.25 }); const [x, y] = this.at(k), a = s.pic(s.art.get('ghost'), x, y, L.folk + 6, { width: this.z, height: this.z }); void s.wait(1.2).then(() => a.kill());
  }
  private short(what: string): string { const t: Record<string, Line> = { land: ['shore', '陸', '岸'], '#': ['rock', '岩', '礁'], 石: ['stone', '石', '石'], 塔: ['tower', '灯台', '塔'], 鸟: ['birds', '鳥', '鸟'], 屋: ['house', '家', '屋'], 钟: ['buoy', '鐘', '钟'], P: ['harbour', '港', '港'], '?': ['?', '？', '？'] }; return this.s.line(t[what] ?? t['?']); }

  // ───────── talking ─────────

  private point(d: Dir): void { if (this.busy) return; const most = this.r.horns ? 4 : 3; if (this.go === d) this.far = this.far % most + 1; else { this.go = d; this.far = 1; } this.look(); }
  private look(): void { hear(this.s.ctx, 'move', { volume: 0.3, rate: 0.9 + this.far * 0.1 }); this.ghosts(); this.panel(); const { s } = this; this.say(s.word('far', s.word(this.go as Dir), this.far) + (this.r.chart.swell && this.far > 1 ? '\n' + s.word('short') : ''), 'board'); }
  private ask(q: Ask): void { if (!this.busy) void this.send({ ship: this.i, ask: q, tea: this.tea && this.r.tea > 0 }); }
  private async tell(): Promise<void> { if (this.busy || !this.go) return; await this.send({ ship: this.i, go: this.go, n: this.far, calm: this.calm && this.r.tide > 0 }); }
  private told(i: number, said: Said): string { return spoken(this.s, this.r.ships[i], said, this.r.ships[i].log.length + this.run.n); }
  private async send(a: Act): Promise<void> {
    const { s, r } = this; if (!can(r, a)) return; this.busy = true; const me = r.ships[a.ship], b = belief(r, a.ship), q = heard(me), fine = !this.story && b.size > 1 && b.size < 60 && worth(r.chart, b, a, q, r.lamp, this.way, me.hull) < worth(r.chart, b, best(r, a.ship, this.way, q, b), q, r.lamp, this.way, me.hull) + 0.02, n = b.size;
    const out = speak(r, a); this.tea = this.calm = false; this.go = ''; this.far = 0; s.save(); hear(s.ctx, 'key', { volume: 0.5 }); this.burn(); this.marks.clear(); this.words.clear(); await s.wait(0.35);
    for (const { ship, said } of [...out].reverse()) { if (ship !== a.ship && r.ships[ship].state === 'sea') { this.i = ship; this.show(); this.hearing(ship); this.say(this.told(ship, said), 'paper'); await s.wait(1.4); } } this.i = a.ship; const said = out[0].said; this.hearing(); if (said.go === 'rock') hear(s.ctx, 'scrape', { volume: 0.5 }); if (said.go === 'ok') hear(s.ctx, 'row', { volume: 0.45 }); this.say(this.told(a.ship, said), 'paper');
    this.show(); const now = me.state === 'sea' ? belief(r, a.ship) : new Map(); if (now.size && now.size < n) hear(s.ctx, 'dark', { volume: 0.35, rate: 1 + 0.3 * (1 - now.size / n) }); if (now.size === 1 && n > 1) hear(s.ctx, 'found', { volume: 0.5 }); if (fine && now.size) { const m = s.tag(-500, -100, s.word('mm'), 30, L.tip, 'tip'); void s.wait(1.6).then(() => m.forEach((v) => v.kill())); }
    await s.wait(0.35); if (said.go === 'home') { await this.arrive(a.ship); } const end = over(r); if (end) { await this.finish(end === 'home'); return; } this.busy = false; if (me.state === 'home') { this.i = r.ships.findIndex((v) => v.state === 'sea'); this.show(); this.hearing(); }
    if (me.state === 'sea' && !now.size) { this.say(s.word('wrong')); s.lead('fix-' + this.habits()[0]); } else this.hint();
  }
  /** The fog goes from the window, and there is somebody. */
  private async arrive(i: number): Promise<void> { const { s } = this; hear(s.ctx, 'home', { volume: 0.6 }); this.i = i; this.face.setImage(s.art.get(this.portrait(i))); await s.run(1.4, (k) => { this.face.alpha = 0.24 + 0.76 * ease(k); this.fogs.forEach((a) => { a.alpha = 1 - k; }); }); await s.wait(0.3); this.fogs.forEach((a) => { a.alpha = 1; }); }
  private other(): void { const { r, s } = this; if (this.busy || r.ships.length < 2) return; const o = 1 - this.i; if (r.ships[o].state !== 'sea') { hear(s.ctx, 'nope', { volume: 0.4 }); return; } this.i = o; this.go = ''; this.far = 0; hear(s.ctx, 'key', { volume: 0.4 }); this.words.clear(); const e = r.ships[o].log; if (e.length) this.say(this.told(o, e[e.length - 1].said), 'paper'); else if (this.story && r.ships[o].who === 'father') this.say('…', 'paper'); this.show(); s.lead('other'); }
  private fix(q: Quirk): void { const { s, r } = this, me = r.ships[this.i]; me.fix = me.fix.includes(q) ? me.fix.filter((v) => v !== q) : [...me.fix, q]; s.save(); this.show(); const b = belief(r, this.i); this.say(b.size ? me.fix.includes(q) ? s.line(HABIT[q][1]) : '…' : s.word('wrong'), b.size ? 'board' : 'tip'); s.lead('fix-' + q); }

  // ───────── sheets ─────────

  private log(first = false): Promise<void> {
    const { s, r, run } = this; if (s.deep) return Promise.resolve(); return new Promise((ok) => {
      s.deep = 1; const h = new Heap(), was = s.onBack, from = s.first; hear(s.ctx, 'page', { volume: 0.4 }); h.add(s.veil(0.72)); h.add(s.plate('sheet', 0, 0, 900, 600, L.sheet)); h.add(s.sign(0, 246, this.story ? s.line(TALES[run.n].name) : s.word('day', s.kept.fog + 1), 46, C.amber, L.sheet + 1)); let y = 190;
      const line = (text: string, size: number, color: string): void => { const t = s.wrapped(text, size, 800), rows = t.split('\n').length; y -= rows * size * 0.7; h.add(s.text(0, y, t, size, color, L.sheet + 1)); y -= rows * size * 0.7 + 14; }; if (this.story) line(s.line(TALES[run.n].note), 29, C.cream);
      const known = this.story || s.kept.fog < 7; for (const v of r.ships) { line(crewName(v, s), 25, C.lit); for (const q of v.quirks) if (known) line(s.line(HABIT[q][1]), 24, C.pale); if (!known) line(s.word('unknown'), 24, C.pale); } line(s.word(r.chart.swell ? 'swell' : 'calm'), 24, C.pale); if (run.tries) line(s.word('tries', run.tries), 24, C.pale);
      const close = (): void => { h.clear(); s.deep = 0; s.onBack = was; s.lead(from); hear(s.ctx, 'page', { volume: 0.3 }); ok(); }; s.onBack = close; h.add(s.button({ x: 0, y: -238, w: 340, h: 90, label: s.word(first ? 'start' : 'goOn'), size: 34, kind: 'main', color: C.ink, layer: L.sheet + 1, tag: 'shut', go: close })); s.lead('shut');
    });
  }
  private stop(): void { const { s, run } = this; if (this.busy) return; s.rest([['goOn', 'on', () => undefined], ['fresh', 'fresh', () => { s.kept.run = nightOf(s, run.n); s.save(); s.ctx.goto('radio'); }], ['toBook', 'to-book', () => s.ctx.goto('book')]]); }
  private async finish(won: boolean): Promise<void> {
    const { s, r, run } = this, { kept } = s, n = run.n; if (won) { const lines: Line[] = this.story ? TALES[n].home : [CHAT[(kept.fog + r.lines) % CHAT.length]], last = r.ships[this.i]; await s.wait(0.4); for (let k = 0; k < lines.length; k++) { if (!k || k % 2 === 0) hear(s.ctx, 'talk', { volume: 0.3, rate: voice(last) }); this.say(s.line(lines[k]), k % 2 ? 'board' : 'paper'); await s.read(3.6); } }
    else { hear(s.ctx, 'storm', { volume: 0.5 }); const k = kept.lates++ % LATE.length; this.say(s.word(r.left > 0 ? 'hull' : 'late') + '\n' + s.line(LATE[k]), 'board'); await s.read(4); }
    let got = 0, bell = false; if (won) { if (this.story) { const fresh = !kept.best[n]; got = fresh ? n < 7 ? 3 : 4 : 0; bell = r.left >= NIGHTS[n].coin; if (bell) kept.bells[n] = true; if (!kept.best[n] || r.lines < kept.best[n]) kept.best[n] = r.lines; kept.late = 0; } else { got = 1 + r.ships.length; kept.fog++; for (const v of r.ships) kept.faces[v.name] = (kept.faces[v.name] ?? 0) + 1; kept.late = 0; kept.plan = null; } kept.thanks += got; } else kept.late = run.tries + 1; kept.run = null; kept.at = n; s.save(); if (won) s.ctx.platform.event('level_complete', { level: n + 1, lines: r.lines });
    const end = won && n === 13 && !kept.ended, h = new Heap(); s.deep = 1; s.onBack = null; this.words.clear(); h.add(s.veil(0.55)); h.add(s.plate('sheet', 0, 0, 760, 520, L.sheet)); h.add(s.sign(0, 200, s.word(won ? 'in' : 'late'), 54, C.amber, L.sheet + 1));
    r.ships.forEach((v, k) => { const x = (k - (r.ships.length - 1) / 2) * 210, a = h.add(s.pic(s.art.get(this.portrait(k)), x, 72, L.sheet + 1, { width: 190, height: 190 })); a.alpha = v.state === 'home' ? 1 : 0.3; }); if (won) hear(s.ctx, 'won', { volume: 0.55 });
    if (won) { h.add(s.text(0, -46, s.word('count', r.lines, r.left), 27, C.pale, L.sheet + 1)); if (got) { h.add(s.pic(s.art.get('thanks'), bell ? -150 : -56, -106, L.sheet + 1, { width: 62, height: 62 })); h.add(s.text(bell ? -112 : -18, -106, '+' + got, 36, C.amber, L.sheet + 1, { align: 'left' })); } if (bell) { h.add(s.pic(s.art.get('coin'), got ? 40 : -60, -106, L.sheet + 1, { width: 62, height: 62 })); h.add(s.text(got ? 78 : -22, -106, s.word('bell'), 27, C.amber, L.sheet + 1, { align: 'left' })); } else if (this.story) h.add(s.text(got ? 40 : -230, -106, s.wrapped(s.word('bellFor', NIGHTS[n].coin), 22, got ? 300 : 500), 22, C.dim, L.sheet + 1, { align: 'left' })); } else h.add(s.text(0, -76, s.wrapped(s.word('late2'), 28, 660), 28, C.pale, L.sheet + 1));
    const next = (): void => { if (end) { s.ctx.goto('end'); return; } if (won) { s.ctx.goto('book'); return; } kept.run = nightOf(s, n); s.save(); s.ctx.goto('radio'); }; h.add(s.button({ x: won ? 0 : 170, y: -196, w: won ? 420 : 310, h: 92, label: s.word(won ? end ? 'goOn' : 'toBook' : 'again'), size: 32, kind: 'main', color: C.ink, layer: L.sheet + 1, tag: 'on', go: next })); if (!won) h.add(s.button({ x: -170, y: -196, w: 310, h: 92, label: s.word('toBook'), size: 28, layer: L.sheet + 1, tag: 'to-book', go: () => s.ctx.goto('book') })); s.lead('on');
  }
}
export { after, allSea, norm, TOOLS, WHO };
