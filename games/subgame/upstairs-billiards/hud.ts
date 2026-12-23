// Upstairs Billiards, what lies over the picture: who plays, the score, the balls left, the cue for the strength, the
// white ball for the place of the tip, messages.

import type { Actor } from '../../../engine/api/core';
import { ease, L, type Screen } from './kit';
import { CREAM, GOLD, PALE, RED } from './look';
import type { Match } from './match';
import { PUZZLES } from './puzzles';
import { groupOf, targets, type Seat } from './rules';

export const GAUGE = { x: 592, top: 196, low: -196, pull: 170 };
export const SPIN = { x: -560, y: -266, r: 57 };

export class Hud {
  private s: Screen;
  private sides: { plate: Actor; glow: Actor; name: Actor; state: Actor; balls: Actor[]; clock: Actor }[] = [];
  private score: Actor;
  private race: Actor;
  private next: Actor;
  private nextWord: Actor;
  private cue: Actor;
  private trough: Actor;
  private fill: Actor;
  private percent: Actor;
  private spin: Actor;
  private dot: Actor;
  private note: Actor;
  private noteId = 0;
  private hint: Actor;

  constructor(s: Screen, m: Match) {
    this.s = s;
    const single = m.setup.mode === 'free' || m.setup.mode === 'puzzle', y = 316, z = L.hud;
    for (const seat of single ? [0] : [0, 1]) {
      const d = seat ? 1 : -1, x = d * 338;
      const glow = s.box(x, y, 398, 84, '#ffcf6e55', z - 1, 40), plate = s.skin.panel({ x: x, y: y, width: 386, height: 72, style: 'plate', layer: z });
      const face = s.pic(m.setup.faces[seat], x + d * 156, y, z + 2, 0.56);
      face.state.seat = seat;
      const name = s.sign(x + d * 4, y + 15, m.setup.names[seat], 24, CREAM, z + 1, { align: seat ? 'right' : 'left', width: 200 });
      const state = s.text(x + d * 4, y - 17, '', 18, PALE, z + 1, { align: seat ? 'right' : 'left', width: 200 });
      const balls: Actor[] = [];
      for (let i = 0; i < 8; i++) { const b = s.pic('icon-1', x + d * (108 - i * 29), y - 16, z + 1, 0.82); b.visible = false; balls.push(b); }
      const clock = s.box(x, y - 40, 300, 5, '#ffcf6e', z + 1, 2);
      clock.visible = false;
      this.sides.push({ plate: plate, glow: glow, name: name, state: state, balls: balls, clock: clock });
    }
    this.score = s.sign(0, y + 8, '', 40, GOLD, z + 1);
    this.race = s.text(0, y - 26, '', 17, PALE, z + 1);
    this.next = s.pic('icon-1', 104, y + 8, z + 1, 1.15);
    this.nextWord = s.text(104, y - 25, s.say('lowest'), 14, PALE, z + 1);
    this.next.visible = this.nextWord.visible = false;

    const g = GAUGE, h = g.top - g.low;
    this.trough = s.box(g.x, 0, 62, h + 22, '#160d08b8', z, 26);
    this.fill = s.box(g.x, 0, 50, 10, '#e8923c', z + 1, 20);
    this.fill.visible = false;
    this.cue = s.pic('cue-gauge', g.x, 0, z + 2);
    this.percent = s.sign(g.x, g.low - 36, '', 24, GOLD, z + 1);
    this.spin = s.pic('spin', SPIN.x, SPIN.y, z + 1);
    this.dot = s.ctx.world.spawn({ x: SPIN.x, y: SPIN.y, layer: z + 2, shape: { kind: 'circle', radius: 8, color: '#2f6fb0' } });
    this.note = s.sign(0, 214, '', 34, CREAM, z + 4);
    this.note.alpha = 0;
    this.hint = s.text(0, -334, '', 21, CREAM, z + 1);
    s.each(() => { for (const v of this.sides) if (v.glow.visible) v.glow.alpha = 0.78 + 0.16 * Math.sin(s.ctx.time.now * 1.5); });
  }

  /** Everything that depends on how the match lies. */
  show(m: Match): void {
    const f = m.f, set = m.setup, single = this.sides.length === 1;
    this.sides.forEach((v, i) => {
      const seat = i as Seat, on = f.phase !== 'over' && f.turn === seat;
      v.glow.visible = on && !single;
      let icons: number[] = [], word = '';
      if (f.game === 'eight') {
        if (f.groups) { icons = m.t.balls.filter((b) => b.on && groupOf(b.id) === f.groups![seat]).map((b) => b.id).sort((a, b) => a - b); if (!icons.length) icons = [8]; }
        else word = this.s.say('open');
      } else if (f.game === 'nine') { if (f.fouls[seat]) word = this.s.say('fouls') + ' ' + f.fouls[seat]; }
      else if (set.puzzle !== undefined) { const p = PUZZLES[set.puzzle]; icons = p.pot.filter((id) => m.t.ball(id).on); if (icons.length < 4) word = ''; }
      else icons = m.t.balls.filter((b) => b.on && b.id).map((b) => b.id).slice(0, 8);
      v.balls.forEach((a, k) => { a.visible = k < icons.length; if (a.visible && a.state.id !== icons[k]) { a.state.id = icons[k]; a.setImage('icon-' + icons[k]); } });
      this.s.set(v.state, word);
    });
    this.s.set(this.score, single ? '' : `${m.wins[0]} : ${m.wins[1]}`);
    if (set.puzzle !== undefined) { const p = PUZZLES[set.puzzle]; this.s.set(this.sides[0].name, `${set.puzzle + 1}  ${this.s.pick(p.name)}`); this.s.set(this.score, ''); this.s.set(this.race, this.s.say('shotsLeft', Math.max(0, p.shots - f.strokes))); return; }
    this.s.set(this.race, single ? '' : this.s.say('race', set.race));
    const low = f.game === 'nine' && f.phase !== 'over' ? targets(f, m.t)[0] : 0;
    this.next.visible = this.nextWord.visible = !!low;
    if (low && this.next.state.id !== low) { this.next.state.id = low; this.next.setImage('icon-' + low); }
  }
  /** The share of the time that is left; null hides the bar. */
  clock(seat: Seat, share: number | null): void {
    this.sides.forEach((v, i) => { v.clock.visible = share !== null && i === seat; if (v.clock.visible) { v.clock.scaleX = Math.max(0.01, share!); v.clock.alpha = share! < 0.25 ? 1 : 0.7; } });
  }

  power(p: number, can: boolean): void {
    this.cue.y = -p * GAUGE.pull * 0.6;
    this.cue.alpha = can ? 1 : 0.4; this.trough.alpha = can ? 1 : 0.5;
    this.fill.visible = p > 0.01;
    if (p > 0.01) { const h = (GAUGE.top - GAUGE.low + 6) * p; this.fill.scaleY = h / 10; this.fill.y = GAUGE.top + 3 - h / 2; this.fill.alpha = 0.35 + 0.5 * p; }
    this.s.set(this.percent, p > 0.01 ? String(Math.round(p * 100)) : '');
  }
  tip(side: number, high: number, can: boolean): void {
    this.dot.x = SPIN.x + (side / 100) * SPIN.r * 0.5; this.dot.y = SPIN.y + (high / 100) * SPIN.r * 0.5;
    this.spin.alpha = this.dot.alpha = can ? 1 : 0.45;
  }

  say(text: string, bad = false, stay = 1.8): void {
    const id = ++this.noteId, a = this.note;
    a.setText(text);
    a.state.said = text;
    a.alpha = 0;
    void this.s.run(0.3, (k) => { if (id === this.noteId) { a.alpha = k; a.y = 206 + 8 * ease(k); a.scaleX = a.scaleY = 0.94 + 0.06 * ease(k); } });
    void this.s.run(0.5, (k) => { if (id === this.noteId) a.alpha = 1 - k; }, stay);
    this.tint(bad);
  }
  /** A quiet red behind bad news. */
  private tint(bad: boolean): void { if (!bad) return; const b = this.s.box(0, 214, 620, 62, RED + '44', L.hud + 3, 31); void this.s.run(0.5, (k) => { b.alpha = 1 - k; }, 1.7).then(() => b.kill()); }
  help(text: string): void { this.s.set(this.hint, text); this.hint.visible = !!text; }
  /** Things a finger should not aim through. */
  over(x: number, y: number): boolean { return y > 276 || x > 545 || Math.hypot(x - SPIN.x, y - SPIN.y) < SPIN.r + 26; }
}

