// Two callers at one screen, or one against the computer. Everybody looks after the breath of the own eight.
import type { Actor, Ctx, Loop } from '../../../engine/api/core';
import { forget, pic, PLACES } from './art';
import { INK, PAL } from './look';
import { Lungs, Top } from './match';
import { Crew, Ground, Rope, cover } from './puppets';
import { Duel, Rival } from './rules';
import { Page, langOf, say, sk, write, type Lang, type Line } from './ui';
import { T } from './words';

const WHERE: Line[] = [T.pMud, T.pSand, T.pClear, T.pRails, T.pField];
export class Two {
  private lang: Lang; private page: Page | null = null; private crews: [Crew, Crew] | null = null; private rope: Rope | null = null; private ground: Ground | null = null; private top: Top | null = null; private lungs: Lungs[] = []; private d: Duel | null = null; private rival: Rival | null = null; private solo = false; private score: [number, number] = [0, 0]; private wait = 0; private age = 0; private shift = 0; private heave = [0, 0]; private hurt = [0, 0]; private keys: { b: Actor; t: Actor; x: number; who: number; hold: boolean }[] = []; private note: { kill(): void }[] = []; private creak: Loop | null = null;
  constructor(private ctx: Ctx, data: unknown, private go: (where: string, data?: unknown) => void) {
    this.lang = langOf(ctx); forget(ctx, 'them'); const q = data as { place: number; solo: boolean; score: [number, number] } | undefined; if (q) { this.solo = q.solo; this.score = q.score; this.play(q.place); } else this.who();
  }
  private who(): void {
    const { ctx, lang } = this, p = (this.page = new Page(ctx, 60).awake()); cover(ctx, 'poster'); p.panel(0, 0, 1000, 600); p.text(0, 236, say(T.dWho, lang), 46, PAL.red, { font: 'title', room: 900 }); p.text(0, 118, say(T.breathe, lang), 29, INK, { wrap: 850 });
    p.image(-300, -20, pic(ctx, 'head.us.7.2'), 1); p.image(300, -20, pic(ctx, 'head.them.7.2'), 1); p.button(0, 12, 420, 86, say(T.dFriend, lang), () => this.pick(false, false), 'main', 32); p.button(0, -90, 420, 86, say(T.dComp, lang), () => this.pick(true, false), 'teal', 32);
    const pad = ctx.input.device === 'pad'; if (ctx.input.device !== 'touch') { p.text(-300, -170, say(pad ? T.dPad : T.dKeysL, lang), 26, '#7a5230', { room: 300 }); p.text(300, -170, say(pad ? T.dPad : T.dKeysR, lang), 26, '#7a5230', { room: 300 }); } p.button(0, -236, 260, 72, say(T.back, lang), () => this.go('title'), 'side', 28); p.back = () => this.go('title'); p.point();
  }
  /** The side that lost picks; before the first round there is no loser yet, so the left side does. */
  private pick(solo: boolean, by: boolean, score: [number, number] = [0, 0]): void {
    const { ctx, lang } = this; this.page?.kill(); if (solo && by) { this.go('two', { place: ctx.random.int(0, 4), solo, score }); return; } const p = (this.page = new Page(ctx, 80)); p.shade(0.4); p.panel(0, 0, 1180, 420); p.text(0, 150, score[0] + score[1] ? say(T.dPlace, lang, say(by ? T.right : T.left, lang)) : say(T.place, lang), 38, by ? PAL.navy : PAL.red, { font: 'title', room: 1000 });
    WHERE.forEach((l, i) => { const x = -456 + i * 228; p.button(x, -20, 214, 210, '', () => this.go('two', { place: i, solo, score }), 'side'); const a = p.image(x, 14, pic(ctx, 'place.' + PLACES[i]), 0.132, 3); a.scaleY = 0.16; p.text(x, -88, say(l, lang), 25, INK, { room: 196 }); }); p.button(0, -266, 240, 70, say(T.back, lang), () => this.go('title'), 'side', 28); p.back = () => this.go('title'); p.point();
  }
  private play(place: number): void {
    const { ctx, lang } = this; this.ground = new Ground(ctx, PLACES[place]); this.rope = new Rope(ctx); this.crews = [new Crew(ctx, -1, 'us'), new Crew(ctx, 1, 'them')]; this.top = new Top(ctx, say(T.left, lang), say(T.right, lang)); this.top.score(...this.score); this.lungs = [new Lungs(ctx, -480, 60, 210, 232), new Lungs(ctx, 480, 60, 210, 232)]; this.d = new Duel(); if (this.solo) this.rival = new Rival(this.d, 1, 0.5, () => ctx.random.next()); this.creak = ctx.audio.loop('creak', { volume: 0.12 }); ctx.audio.play('whistle', { volume: 0.5 });
    for (const who of this.solo ? [0] : [0, 1]) for (const hold of [true, false]) { const x = (who ? 1 : -1) * (hold ? 520 : 300), b = sk.panel({ x, y: -300, width: 206, height: 104, style: hold ? 'side' : who ? 'teal' : 'main', layer: 60 }), t = write(ctx, x, -298, '', 30, hold ? INK : PAL.cream, 62, { room: 190 }); this.keys.push({ b, t, x, who, hold }); } this.names();
  }
  private names(): void { const d = this.ctx.input.device; for (const k of this.keys) { const s = `${say(k.hold ? T.strain : T.call, this.lang)}${d === 'touch' ? '' : '  ' + (d === 'pad' ? (k.hold ? 'X' : 'A') : k.who ? (k.hold ? 'K' : 'J') : k.hold ? 'S' : 'F')}`; if (k.t.state.s !== s) { k.t.state.s = s; k.t.setText(s); } } }
  private flash(text: string, color: string, x = 0): void { for (const a of this.note) a.kill(); const t = write(this.ctx, x, 158, text, 38, color, 72, { font: 'title', room: 540 }); this.note = [t, sk.panel({ x, y: 156, width: t.width * t.scaleX + 56, height: 74, style: 'note', layer: 71 })]; }
  private read(d: Duel): void {
    const { input } = this.ctx, down = [input.down('holdL') || (this.solo && input.stick('move').y < -0.5), input.down('holdR')], hit = [input.pressed('callL') || input.pressed('ok'), input.pressed('callR')];
    for (const f of input.pointers) for (const k of this.keys) if (Math.abs(f.x - k.x) < 112 && f.y < -200) { if (k.hold && f.down) down[k.who] = true; if (!k.hold && f.pressed) hit[k.who] = true; }
    for (const who of this.solo ? [0] : [0, 1]) { d.hold(who, down[who]); if (hit[who]) d.call(who); for (const k of this.keys) if (k.who === who) k.b.scaleX = k.b.scaleY = (k.hold ? down[who] : this.heave[who] > 0.7) ? 0.93 : 1; }
  }
  update(dt: number): void {
    const { ctx, d, lang } = this; this.age += dt; this.page?.update(dt); if (!d || !this.crews) return; this.names();
    if (!d.over) { this.read(d); this.rival?.step(dt); d.step(dt); for (const n of d.notes.splice(0)) { const x = n.who ? 300 : -300; if (n.kind === 'call' || n.kind === 'hit' || n.kind === 'weak') { ctx.audio.play('lead' + lang, { volume: 0.7, rate: n.who ? 0.86 : 1 }); ctx.audio.play(n.kind === 'weak' ? 'ho2' : 'ho8', { volume: n.kind === 'hit' ? 0.9 : 0.5, rate: n.who ? 0.9 : 1 }); this.heave[n.who] = 1; if (n.kind === 'hit') { this.hurt[1 - n.who] = 1; ctx.audio.play('thud', { volume: 0.7 }); this.flash(say(T.heave, lang), n.who ? PAL.teal : PAL.red, x); } } if (n.kind === 'feint') ctx.audio.play('in', { volume: 0.5, rate: 1.8 }); if (n.kind === 'red') { ctx.audio.play('in', { volume: 0.7 }); this.flash(say(T.empty, lang), PAL.low, x); } }
      if (d.over) { const w = d.over > 0 ? 0 : 1; this.score[w]++; this.top!.score(...this.score); this.wait = 2.2; ctx.audio.play('cheer', { volume: 0.8 }); ctx.audio.play('fall', { volume: 0.6 }); this.flash(say(this.score[w] === 2 ? T.dWon : T.dRound, lang, say(w ? T.right : T.left, lang)), w ? PAL.teal : PAL.red); } }
    else if (this.wait > 0) { this.wait -= dt; if (this.wait <= 0) { const w = this.score[0] === 2 ? 0 : this.score[1] === 2 ? 1 : -1; if (w < 0) this.pick(this.solo, d.over > 0, this.score); else { const p = (this.page = new Page(ctx, 120)); p.shade(0.35); p.panel(0, 0, 760, 420); p.image(-280, 40, pic(ctx, `head.${w ? 'them' : 'us'}.7.4`), 1.2); p.text(60, 90, say(T.dWon, lang, say(w ? T.right : T.left, lang)), 48, w ? PAL.teal : PAL.red, { font: 'title', room: 520 }); p.text(60, 20, `${this.score[0]} : ${this.score[1]}`, 44, INK); ctx.platform.event('game_over', { two: 1, solo: this.solo ? 1 : 0 }); p.button(170, -110, 320, 86, say(T.again, lang), () => this.go('two'), 'main', 32); p.button(-170, -110, 300, 80, say(T.back, lang), () => this.go('title'), 'side', 30); p.point(); } } }
    this.shift += (-d.x * 1.5 - this.shift) * Math.min(1, dt * 12); const over = d.over, fall = over ? 1 - Math.min(1, Math.max(0, (this.wait - 1.4) / 0.7)) : 0;
    this.crews.forEach((c, i) => { const s = d.sides[i]; this.heave[i] = Math.max(0, this.heave[i] - dt * 1.6); this.hurt[i] = Math.max(0, this.hurt[i] - dt * 1.3); const h = this.heave[i], sink = h * h * (3 - 2 * h), up = over ? 0 : d.lift(i) * (h > 0.4 ? 0 : 1), red = s.hold && d.t - Math.max(0, s.open) > 3.6, won = over && (over > 0) === (i === 0);
      for (let j = 0; j < 8; j++) { const w = Math.sin(this.age * 2.2 + j * 1.3 + i); c.pose(j, this.shift, { lean: 12 + (s.hold ? 8 : -3) + sink * 26 - this.hurt[i] * 20 + w - (over && !won ? fall * 38 : 0) + (red ? Math.sin(this.age * 17 + j) * 1 : 0), lift: up, low: s.hold ? 0.18 : 0, face: over ? (won ? 4 : 5) : h > 0.3 ? (j ? 2 : 6) : this.hurt[i] > 0.4 ? 5 : up > 0.15 ? 1 : 2, fall: won ? fall : 0, step: this.hurt[i] > 0.3 ? Math.sin(this.age * 24) : 0 }); } this.lungs[i].update(s.breath); });
    this.ground!.update(d.x, this.shift); this.top!.update(d.x, d.t, dt); const m = (b: number): string => 'rope.' + Math.round((b / 60) * 4); this.rope!.update(this.shift, d.sides[0].hold || d.sides[1].hold ? 0.8 : 0.2, m(d.sides[0].breath), m(d.sides[1].breath), this.age);
  }
  get playing(): boolean { return !!this.d && !this.page; }
  kill(): void { this.page?.kill(); this.creak?.stop(); }
}
