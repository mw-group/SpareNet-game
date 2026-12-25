// A fight: a board says what is coming, one cell takes it. Every number on the page comes from the same `blow` that then happens.
import type { Actor, Ctx } from '../../../engine/api/core';
import { C, TONES } from './art';
import { cellX, fightsAt, Heap, L, Plates, Scene, type Run } from './common';
import { begin, blow, can, CELLS, COST, FOES, hitAt, HP, KINDS, mend, more, pieceOf, reward, ROUNDS, TASKS, tie, taskWar, type Armour, type Hit, type Outcome, type War } from './rules';
import { hear } from './sounds';
import { ease, easeOut, Stage } from './stage';
import { FOE, KIND, PLACE, type Word } from './words';

let chosen = 0;
export const chooseTask = (n: number): void => { chosen = n; };
const CY = -232, FX = 250, HEIGHT = { high: 196, mid: 92, low: -12 } as const;

export function fight(ctx: Ctx): void { const s = new Scene(ctx, ''); const r = s.kept.run; if (!r) { ctx.goto('title'); return; } if (!r.war) { r.war = begin(fightsAt(r)[r.fight], r.station, r.losses); r.place = 'fight'; s.save(); } s.play(FOES[r.war.foe].big ? 'great' : 'fight'); new Fight(s, r, r.war, r.armour, null); }
export function task(ctx: Ctx): void { const s = new Scene(ctx, 'great'), [w, a] = taskWar(TASKS[chosen]); new Fight(s, null, w, a, chosen); }

class Fight {
  private plates: Plates; private foe: Actor; private shi: Actor; private ui = new Heap(); private marks = new Heap(); private note = new Heap(); private busy = true; private held: { c: number; t: number } | null = null; private at = -1; private foeY: number; private t = 0; private bar: Actor; private left: Actor; private mine: Actor; private strength: Actor; private dusk: Actor[] = []; private flame: Actor[]; private words: Actor[] = []; private sum = 0;
  constructor(private s: Scene, private r: Run | null, private w: War, private a: Armour, private job: number | null) {
    const { art, ctx } = s, big = FOES[w.foe].big, n = r ? r.station : 11; Stage.back2 = 'back'; ctx.platform.mayLeave(false); s.onBack = () => this.rest(); s.pic(art.get('land-' + n), 0, 165, L.sky, { width: 1660, height: 596 }); s.box(0, -240, 2400, 280, C.black, L.ground);
    this.shi = s.pic(art.get('s-shi'), -330, 6, L.folk, { width: 150, height: 220 }); this.foeY = big ? 66 : 50; this.foe = s.pic(art.get('f-' + w.foe), FX, this.foeY, L.folk, big ? { width: 340, height: 340 } : { width: 290, height: 300 });
    s.button({ x: -590, y: 312, w: 76, h: 68, icon: art.get('bars'), iconSize: 38, layer: L.hud, tag: 'pause', go: () => this.rest() });
    s.pic(art.get('heart'), -512, 312, L.hud, { width: 58, height: 58 }); s.box(-368, 312, 206, 30, C.black, L.hud); this.mine = s.box(-368, 312, 200, 24, C.glaze, L.hud + 1); this.strength = s.text(-236, 312, '', 32, C.bone, L.hud + 1);
    for (let i = 0; i < ROUNDS; i++) this.dusk.push(s.dot(-464 + i * 22, 268, 7, C.bone, L.hud)); s.box(-343, 251, 290, 64, C.black, L.hud - 1, 10).alpha = 0.72; this.words.push(s.text(-464 - 9, 235, s.word('dusk', 12), 26, C.bone, L.hud, { align: 'left' }));
    s.text(FX, 334, s.line(FOE[w.foe]), 30, C.light, L.hud); s.box(FX, 300, 306, 26, C.black, L.hud); this.bar = s.box(FX, 300, 300, 20, C.clay, L.hud + 1); this.left = s.text(FX + 186, 300, '', 30, C.bone, L.hud + 1); if (FOES[w.foe].shell) { s.pic(art.get('shell'), FX - 184, 304, L.hud, { width: 48, height: 48 }); s.spot({ x: FX - 184, y: 304, w: 80, h: 70, layer: L.hud, tag: 'shell', alive: () => true, go: () => this.tell('shell') }); }
    this.flame = [s.pic(art.get('flame'), FX + 128, 20, L.hud, { width: 64, height: 64 }), s.text(FX + 168, 14, '', 34, C.bone, L.hud)];
    this.plates = new Plates(s, CY, (c) => this.press(c), (c) => this.look(c)); s.each((dt) => this.tick(dt)); this.numbers(); if (job === null && w.round === 0 && r) { for (const v of s.tag(-20, 70, `${s.line(PLACE[r.station])}  ${s.word('ofThree', Math.min(3, r.fight + 1))}`, 34, L.tip, 'dark')) this.note.add(v); void s.wait(1.1).then(() => { this.note.clear(); this.turn(); }); } else this.turn();
  }
  private tick(dt: number): void {
    const { s } = this, p = s.ctx.input.pointer; this.t += dt; this.foe.scaleY = 1 + 0.012 * Math.sin(this.t * 2.2); this.foe.y = this.foeY + 1.8 * Math.sin(this.t * 2.2); if (s.deep) return;
    // A finger that stays reads the cell; one that taps uses it.
    if (this.held) { this.held.t += dt; if (this.held.t > 0.28) this.look(this.held.c); if (!p.down) { const { c, t } = this.held, on = Math.abs(p.x - cellX(c)) < 60 && Math.abs(p.y - CY) < 100; this.held = null; if (t < 0.32 && on) this.take(c); } }
    else if (s.ctx.input.device === 'keys' && !this.busy) { const c = this.under(p.x, p.y); if (c >= 0 && c !== this.at) this.look(c); }
    if (!this.busy && s.ctx.input.pressed('pattern')) this.pattern();
  }
  private under(x: number, y: number): number { if (Math.abs(y - CY) > 90) return -1; for (let c = 0; c < CELLS; c++) if (Math.abs(x - cellX(c)) < 53) return c; return -1; }
  private press(c: number): void { if (this.busy) return; const p = this.s.ctx.input.pointer; if (p.pressed && this.s.ctx.input.device === 'touch') { this.held = { c: c, t: 0 }; return; } this.take(c); }

  // ───────── the page between two blows ─────────

  private numbers(): void { const { w } = this; this.strength.setText(String(w.me)); this.mine.scaleX = Math.max(0.001, w.me / HP); this.mine.x = -368 - 100 * (1 - w.me / HP); const k = this.job === null ? w.hp / w.full : Math.min(1, this.sum / TASKS[this.job].need); this.bar.scaleX = Math.max(0.001, k); this.bar.x = FX - 150 * (1 - k); this.left.setText(this.job === null ? String(w.hp) : `${this.sum}/${TASKS[this.job].need}`); this.left.x = FX + (this.job === null ? 186 : 236); this.dusk.forEach((d, i) => { d.alpha = i < w.round ? 0.18 : 1; }); this.words[0].setText(this.s.word('dusk', ROUNDS - w.round)); for (const f of this.flame) f.visible = w.fire > 0; this.flame[1].setText(String(w.fire)); }
  private sign(h: Hit, x: number, y: number, small: boolean): void {
    const { s, ui } = this, { art } = s; if (small) { ui.add(s.pic(art.get('tile'), x, y, L.hud, { width: 74, height: 74 })); ui.add(s.pic(art.get('k-' + h.k), x - 12, y + 8, L.hud + 1, { width: 42, height: 42 })); ui.add(s.text(x + 22, y + 12, String(h.f), 28, C.bone, L.hud + 2)); ui.add(s.pic(art.get(h.h), x, y - 24, L.hud + 1, { width: 30, height: 24 })); return; }
    ui.add(s.pic(art.get('board'), x, y, L.hud + 4, { width: 176, height: 140 })); ui.add(s.pic(art.get('k-' + h.k), x - 40, y + 4, L.hud + 5, { width: 70, height: 70 })); ui.add(s.text(x + 34, y + 4, String(h.f), 62, C.bone, L.hud + 5)); ui.add(s.text(x, y - 42, `${s.word(h.h)}  ${s.line(KIND[h.k][0])}`, 29, C.bone, L.hud + 5));
  }
  private turn(): void {
    const { s, w, a, ui, marks } = this; ui.clear(); marks.clear(); if (w.done) { void this.finish(); return; } this.busy = false; this.at = -1; this.numbers(); const h = hitAt(w); this.sign(h, 10, HEIGHT[h.h], false); if (w.chill) { ui.add(s.pic(s.art.get('k-cold'), 96, HEIGHT[h.h] + 40, L.hud + 6, { width: 44, height: 44 })); }
    const show = Math.min(3, ROUNDS - w.round - 1); for (let i = 1; i <= show; i++) this.sign({ ...hitAt(w, w.round + i) }, 364 + i * 78, 196, true); if (show) s.spot({ x: 520, y: 196, w: 240, h: 90, layer: L.hud, tag: 'pattern', alive: () => !this.busy && !s.deep, go: () => this.pattern() });
    const ready = Array.from({ length: CELLS }, (_, c) => can(w, a, c)); this.plates.show(a, (c) => ready[c]); this.plates.hot = -1; let best = -1, top = -99;
    ready.forEach((ok, c) => { if (!ok) { if (pieceOf(c) === w.hum) return; return; } const o = blow(w, a, c), x = cellX(c); marks.add(s.text(x - 26, -333, String(o.back), 38, C.gold, L.hud)); if (o.hurt) marks.add(s.text(x + 8, -333, '−' + o.hurt, 35, '#ff8b6b', L.hud)); if (o.cracks || o.loosens) marks.add(s.pic(s.art.get(o.loosens ? 'loose' : 'crack-sign'), x + 38, -332, L.hud, { width: 34, height: 34 })); const v = o.back - o.hurt * 2 - (o.loosens ? 3 : 0); if (v > top) { top = v; best = c; } });
    if (w.hum >= 0) marks.add(s.text([-419, 0 + 0 * w.hum, 419][w.hum] ?? 0, CY + 96, s.word('humming'), 24, TONES.ring, L.hud + 1));
    if (best < 0) { const b = ui.add(s.button({ x: 0, y: -132, w: 760, h: 60, label: s.word('nothing'), size: 27, kind: 'main', color: C.black, layer: L.tip, tag: 'bear', go: () => this.take(-1) })); void b; s.lead('bear'); } else { s.lead('c' + best); this.hint(h, best); }
  }
  /** Says in words what happens if this cell takes the blow. */
  private look(c: number): void {
    if (this.busy || this.s.deep) return; this.at = c; const { s, w, a, note } = this; note.clear(); this.plates.hot = c; if (!can(w, a, c)) { const q = a.cells[c]; for (const v of s.tag(0, -114, pieceOf(c) === w.hum ? s.word('humming') : q.loose ? s.word('loosens') : s.word('tHeight'), 27, L.tip)) note.add(v); return; }
    const o = blow(w, a, c), gap = s.lang === 'en' ? ', ' : s.lang === 'ja' ? '、' : '，', all = [s.word('gives', o.back), o.hurt ? s.word('hurts', o.hurt) : s.word('safe'), ...(o.loosens ? [s.word('loosens')] : o.cracks ? [s.word('cracks')] : []), ...a.cells[c].gold.map((g) => s.line(KIND[g.k][1]))]; for (const v of s.tag(0, -114, all.join(gap), 28, L.tip, 'dark', 1100)) note.add(v);
  }
  private tell(id: Word, once = false): boolean { const { s, note } = this; if (once && !s.tell(id)) return false; note.clear(); for (const v of s.tag(0, -114, s.word(id), 28, L.tip, 'main', 1100)) note.add(v); return true; }
  private hint(h: Hit, best: number): void {
    const { s, w, a, r } = this; if (!r) return; this.note.clear(); const gold = a.cells.findIndex((q, c) => q.gold.length > 0 && can(w, a, c)); if (this.tell('tCell', true)) { this.finger(4); return; } if (w.round === 1 && this.tell('tNumbers', true)) return; if (gold >= 0 && this.tell('tUse', true)) { this.finger(gold); return; } if (h.h !== 'mid' && this.tell('tHeight', true)) return; if (w.round > 1 && this.tell('tNext', true)) return; if (h.k === 'ring' && this.tell('tHum', true)) return; if (a.cells.some((q) => q.gold.some((g) => g.k === 'ring')) && this.tell('tRing', true)) return; if (r.station === 1 && s.ctx.input.device === 'touch') this.tell('tHold', true); void best;
  }
  private finger(c: number): void { const { s } = this, f = s.pic(s.art.get('finger'), cellX(c), CY - 40, L.fly, { width: 82, height: 100 }); let t = 0; s.each((dt) => { t += dt; f.y = CY - 34 + 9 * Math.sin(t * 2.6); if (this.busy) f.kill(); }, () => f.alive); }
  private pattern(): void {
    const { s, w } = this; if (this.busy || s.deep) return; s.deep = 1; const h = new Heap(), f = FOES[w.foe], back = s.onBack, first = s.first, close = (): void => { h.clear(); s.deep = 0; s.onBack = back; s.lead(this.at >= 0 ? 'c' + this.at : first); }; s.onBack = close; h.add(s.veil(0.62)); h.add(s.plate('dark', 0, 20, Math.max(560, f.hits.length * 170 + 60), 330, L.sheet)); h.add(s.sign(0, 140, `${s.line(FOE[w.foe])}`, 44, C.gold, L.sheet + 1));
    f.hits.forEach((v, i) => { const x = (i - (f.hits.length - 1) / 2) * 165, on = i === w.round % f.hits.length; h.add(s.box(x, 24, 150, 160, on ? C.wine : C.lacquer, L.sheet + 1, 10)); h.add(s.pic(s.art.get('k-' + v.k), x - 26, 50, L.sheet + 2, { width: 62, height: 62 })); h.add(s.text(x + 36, 50, String(v.f + more(w.station)), 44, C.bone, L.sheet + 2)); h.add(s.text(x, -14, `${s.word(v.h)}  ${s.line(KIND[v.k][0])}`, 27, C.bone, L.sheet + 2)); if (on) h.add(s.box(x, -44, 110, 5, C.gold, L.sheet + 2)); }); if (f.shell) h.add(s.text(0, -96, s.wrapped(s.word('shell'), 24, 500), 24, C.bone, L.sheet + 2));
    s.spot({ x: 0, y: 0, w: 2400, h: 1400, layer: L.sheet, tag: 'close', alive: () => s.deep === 1 && h.busy, go: close });
  }

  // ───────── the blow ─────────

  private take(c: number): void {
    if (this.busy) return; if (c >= 0 && !can(this.w, this.a, c)) { hear(this.s.ctx, 'nope', { volume: 0.4 }); this.look(c); return; } this.busy = true; this.note.clear(); this.marks.clear(); this.plates.hot = c; const o = blow(this.w, this.a, c), seams = this.a; this.w = o.war; this.a = o.armour; if (this.r) { const { r, s } = this; r.war = o.war; r.armour = o.armour; if (o.cracks) { const k = o.armour.cells[c].crack!; r.notes.push(k); const id = `${k.by}-${k.k}`; if (!s.kept.sources.includes(id)) s.kept.sources.push(id); } s.save(); } this.sum += o.back; void this.act(o, seams);
  }
  private float(x: number, y: number, t: string, tone: string, size = 46): void { const { s } = this, a = s.text(x, y, t, size, tone, L.fly, { line: C.black, width: 7 }); void s.run(0.9, (k) => { a.y = y + 60 * easeOut(k); a.alpha = k > 0.6 ? (1 - k) / 0.4 : 1; }).then(() => a.kill()); }
  private async act(o: Outcome, was: Armour): Promise<void> {
    const { s, foe, shi, plates } = this, c = o.cell, x = c >= 0 ? cellX(c) : 0; await s.run(0.2, (k) => { foe.x = FX - 90 * ease(k); }); hear(s.ctx, 'hit-' + o.hit.k, { volume: 0.55 }); if (c >= 0) hear(s.ctx, 'block', { volume: 0.45 }); void s.run(0.24, (k) => { foe.x = FX - 90 * (1 - ease(k)); shi.x = -330 - 14 * Math.sin(k * Math.PI); });
    if (o.hurt) { hear(s.ctx, 'ouch', { volume: 0.4 }); this.float(-330, 120, '−' + o.hurt, '#ff8b6b'); } this.strength.setText(String(o.war.me)); this.mine.scaleX = Math.max(0.001, o.war.me / HP); this.mine.x = -368 - 100 * (1 - o.war.me / HP);
    if (o.cracks || o.loosens) { plates.show(o.armour, () => true); if (o.cracks) { hear(s.ctx, 'crack', { volume: 0.5 }); void plates.grow(c, 0.4); } else hear(s.ctx, 'loose', { volume: 0.5 }); if (o.cracks && this.r && s.tell('tCrack')) for (const v of s.tag(0, -114, s.word('tCrack'), 28, L.tip, 'main')) this.note.add(v); if (o.loosens && this.r && s.tell('tLoose')) for (const v of s.tag(0, -114, s.word('tLoose'), 28, L.tip, 'main', 1000)) this.note.add(v); await s.wait(0.42); } else await s.wait(0.12);
    // Every seam that speaks up sends its sign across.
    if (o.spoke.length) { const seen = new Set<string>(); let i = 0; for (const v of o.spoke) { if (seen.has(v.k + v.cell)) continue; seen.add(v.k + v.cell); const a = s.pic(s.art.get('g-' + v.k), cellX(v.cell), CY + 40, L.fly, { width: v.half ? 58 : 78, height: v.half ? 58 : 78 }), x0 = cellX(v.cell), own = v.k === 'smash' || v.k === 'ring', x1 = own ? x : FX, y1 = own ? CY + 120 : 60; hear(s.ctx, 'gold-' + v.k, { volume: v.half ? 0.3 : 0.45 }); void s.run(0.42, (k) => { const e = ease(k); a.x = x0 + (x1 - x0) * e; a.y = CY + 40 + (y1 - CY - 40) * e + 90 * Math.sin(k * Math.PI); a.alpha = k > 0.8 ? (1 - k) / 0.2 : 1; }, i * 0.08).then(() => a.kill()); i++; } await s.wait(0.34 + i * 0.06); }
    void was; if (!o.war.me) { await s.wait(0.3); this.numbers(); this.turn(); return; }
    await s.run(0.14, (k) => { shi.x = -330 + 150 * ease(k); }); hear(s.ctx, 'strike', { volume: 0.35 + Math.min(0.35, o.strike * 0.03) }); this.float(FX - 30, 110, String(o.strike), C.shine, 44 + Math.min(34, o.strike * 2.4)); if (o.burn) { this.float(FX + 90, 70, String(o.burn), TONES.fire, 42); hear(s.ctx, 'burn', { volume: 0.3 }); } this.numbers(); void s.run(0.3, (k) => { shi.x = -330 + 150 * (1 - ease(k)); foe.x = FX + 26 * Math.sin(k * Math.PI); }); await s.wait(0.36); this.turn();
  }

  // ───────── how it ends ─────────

  private async finish(): Promise<void> {
    const { s, w, r, foe, job } = this, { kept, ctx } = s; this.busy = true; this.plates.off = true; this.plates.show(this.a, () => true); if (job !== null) { this.closeTask(); return; } if (!r) return; const won = w.done === 'won', fights = fightsAt(r), last = r.fight === fights.length - 1, half = won && !r.back && r.station === 11 && r.fight === 2, bell = won && !r.back && r.station === 11 && last, neat = won && !r.armour.cells.some((c) => c.loose); let gain = 0;
    if (won) { hear(ctx, 'fall', { volume: 0.55 }); const y = foe.y; await s.run(0.7, (k) => { foe.alpha = 1 - ease(k); foe.scaleX = 1 + 0.3 * k; foe.y = y - 60 * k; }); if (w.foe !== 'great') { const h = s.pic(s.art.get('heap'), FX, -56, L.folk, { width: 280, height: 170 }); h.alpha = 0; void s.run(0.4, (k) => { h.alpha = k; }); } }
    gain = won ? reward(r.station) + (neat ? COST.neat : 0) : COST.lost; r.dust += gain; r.war = null; tie(r.armour); const id = `${r.station}-${r.fight}`, first = neat && !kept.stamps.includes(id); if (first) kept.stamps.push(id); if (won) { r.losses = 0; r.fight++; } else r.losses++; if (half || bell) for (let c = 0; c < CELLS; c++) mend(r.armour, c); if (bell) r.place = 'bell'; else r.place = won && !last ? 'fight' : 'camp'; if (won && last && !bell) { r.losses = 0; } s.save(); ctx.platform.event('level_end', { level: r.station + 1, fight: r.fight, won: won });
    hear(ctx, won ? 'won' : 'lost', { volume: 0.5 }); const text = [s.word(won ? (half ? 'half' : 'won') : w.done === 'dark' ? 'dark' : 'lost'), ...(won ? (neat && !half ? [s.word('neat')] : []) : [s.word('crumbs', begin(fights[r.fight], r.station, r.losses).hp)])].join('\n'), top = L.sheet; s.box(0, 74, 2400, 330, C.black, top - 1).alpha = 0.72; const t = s.wrapped(text, 32, 900); s.text(0, 142, t, 32, C.bone, top + 1); if (neat && won) { const m = s.pic(s.art.get('stamp'), 470, 142, top + 1, { width: 96, height: 96 }); m.angle = 8; } s.pic(s.art.get('gold'), -120, 42, top + 1, { width: 62, height: 62 }); s.text(-76, 42, s.word('dust', gain), 34, C.gold, top + 1, { align: 'left' });
    s.button({ x: 0, y: -46, w: 420, h: 92, label: s.word(r.place === 'camp' ? 'toCamp' : 'next'), size: 38, kind: 'main', color: C.black, layer: top + 2, tag: 'next', go: () => ctx.goto(r.place) }); s.lead('next'); if (half) this.plates.show(r.armour, () => true);
  }
  private closeTask(): void {
    const { s, job } = this, t = TASKS[job!], ok = this.sum >= t.need, { kept, ctx } = s; kept.best[t.id] = Math.max(kept.best[t.id] ?? 0, this.sum); s.save(); hear(ctx, ok ? 'won' : 'lost', { volume: 0.5 }); ctx.platform.event('level_end', { level: 'task ' + t.id, won: ok }); const top = L.sheet; s.box(0, 74, 2400, 330, C.black, top - 1).alpha = 0.72; s.sign(0, 140, s.word(ok ? 'didReach' : 'notReach', this.sum, t.need), 52, ok ? C.gold : C.bone, top + 1);
    s.button({ x: -170, y: 4, w: 310, h: 96, label: s.word('retry'), size: 38, kind: ok ? 'button' : 'main', color: ok ? C.bone : C.black, layer: top + 2, tag: 'retry', go: () => ctx.goto('task') }); s.button({ x: 170, y: 4, w: 310, h: 96, label: s.word('tasks'), size: 34, kind: ok ? 'main' : 'button', color: ok ? C.black : C.bone, layer: top + 2, tag: 'tasks', go: () => ctx.goto('tasks') }); s.lead(ok ? 'tasks' : 'retry'); s.onBack = () => ctx.goto('tasks');
  }
  private rest(): void { if (this.s.deep) return; this.s.pause(() => this.s.ctx.goto(this.job === null ? 'title' : 'tasks')); }
}
void KINDS;
