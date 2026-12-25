// What lies over the picture while one plays: life, stamina, the beam that shows the burden, drinks, what the hand can do,
// the name and life of a boss, places entered, dying. Quiet, at the edges, nothing that blinks.

import type { Actor } from '../../../engine/api/core';
import { DIM, GOLD, GREEN, L, PALE, RED, type Screen } from './kit';
import type { Body } from './types';
import type { World } from './world';

const X = -600, TOP = 322, LONG = 300;

/** A bar whose left end stands still. `slow`: a paler part that follows late, so that one sees how much was lost. */
class Bar {
  private fill: Actor; private late: Actor; private back: Actor; private edge: Actor; private was = 1; private wait = 0; private w: number; private x: number;
  constructor(s: Screen, x: number, y: number, w: number, h: number, color: string, layer = L.hud) {
    this.w = w; this.x = x; this.edge = s.box(x + w / 2, y, w + 4, h + 4, '#0d0f12c0', layer); this.back = s.box(x + w / 2, y, w, h, '#2b2d31', layer); this.late = s.box(x + w / 2, y, w, h, '#d8c9a8', layer + 1); this.fill = s.box(x + w / 2, y, w, h, color, layer + 2);
  }
  set(k: number, dt: number): void {
    k = Math.max(0, Math.min(1, k)); if (k < this.was) { this.wait -= dt; if (this.wait <= 0) this.was = Math.max(k, this.was - dt * 0.6); } else { this.was = k; this.wait = 0.5; } if (k >= this.was) this.wait = 0.5;
    const to = (a: Actor, v: number): void => { a.scaleX = Math.max(0.0001, v); a.x = this.x + this.w * v / 2; }; to(this.fill, k); to(this.late, this.was);
  }
  set visible(v: boolean) { for (const a of [this.edge, this.back, this.late, this.fill]) a.visible = v; }
}

export class Hud {
  private s: Screen; private w: World; private life: Bar; private breath: Bar; private boss: Bar; private bossName: Actor; private drinks: Actor; private flask: Actor; private stone: Actor; private beam: Actor[] = []; private marks: number[]; private count: Actor; private hint: Actor; private hintBack: Actor; private said: Actor; private place: Actor; private lesson: Actor; private saidT = 0; private placeT = 0; private countT = 0; private kx = 0; private big: Actor[] = [];
  /** Set by what makes the hero: burden from 0 upwards, 1 is all he can bear. */
  burden = 0;
  /** What is being learned: what it says, and the mark under which it counts as learned. */
  private tries: string[] = []; private known: Set<string>;

  constructor(s: Screen, w: World, marks: number[], known: string[], pause: () => void) {
    this.s = s; this.w = w; this.marks = marks; this.known = new Set(known);
    this.life = new Bar(s, X, TOP, LONG, 13, RED); this.breath = new Bar(s, X, TOP - 21, LONG * 0.86, 9, GREEN);
    // The beam: a thin line with the marks of the four grades; the stone slides along it and sinks a little.
    const y = TOP - 48; this.beam.push(s.box(X + LONG / 2, y, LONG, 3, '#c9c2b4', L.hud), s.box(X + 2, y, 4, 14, '#c9c2b4', L.hud)); for (const m of marks) this.beam.push(s.box(X + this.at(m), y, 2, 12, m >= 1 ? RED : '#c9c2b4', L.hud));
    this.stone = s.box(X, y - 10, 15, 15, GOLD, L.hud + 1, 3); this.count = s.left(X + LONG + 14, y, '', 20, GOLD, L.hud, 120);
    this.flask = s.box(X + 9, TOP - 82, 14, 20, '#c98a4a', L.hud, 5); this.drinks = s.left(X + 26, TOP - 82, '', 22, PALE, L.hud, 90);
    this.boss = new Bar(s, -320, -286, 640, 11, RED); this.boss.visible = false; this.bossName = s.left(-320, -262, '', 23, PALE, L.hud);
    this.hintBack = s.box(0, -212, 420, 44, '#0d0f12a8', L.hud, 6); this.hint = s.text(0, -212, '', 23, PALE, L.hud + 1); this.hintBack.onTap(() => { w.wantUse = true; });
    this.said = s.text(0, -160, '', 24, PALE, L.hud + 1); this.place = s.title(0, 150, '', 46, PALE, L.big); this.place.alpha = 0; this.lesson = s.text(0, 268, '', 24, PALE, L.hud + 1);
    const p = s.box(604, 324, 48, 48, '#0d0f1288', L.hud, 8); p.onTap(pause); s.box(597, 324, 6, 20, PALE, L.hud + 1); s.box(611, 324, 6, 20, PALE, L.hud + 1);
  }
  private at(k: number): number { return Math.min(1, k / 1.2) * LONG; }
  tell(text: string, seconds = 2.6): void { this.s.set(this.said, text); this.saidT = seconds; }
  enter(name: string): void { this.s.set(this.place, name); this.placeT = 4.2; }
  /** Weight came or went. */
  weighed(): void { this.countT = 2.4; }
  teach(what: string): void { if (!this.known.has(what) && !this.tries.includes(what)) this.tries.push(what); }
  learned(what: string): boolean { if (this.known.has(what)) return false; this.known.add(what); this.tries = this.tries.filter((t) => t !== what); return true; }
  get lessons(): string[] { return [...this.known]; }

  /** Large words in the middle, slowly there and slowly gone. */
  say(text: string, color: string, long = 3): void {
    const s = this.s, back = s.box(0, 10, 2600, 150, '#08090b', L.big - 1), t = s.title(0, 10, text, 74, color, L.big); this.big.push(back, t);
    s.run(long, (k) => { const v = Math.min(1, k * 4, (1 - k) * 4); t.alpha = v; back.alpha = v * 0.72; if (k >= 1) { t.kill(); back.kill(); } });
  }

  update(dt: number, boss: { body: Body; name: string } | null, playing: boolean): void {
    const w = this.w, h = w.hero, s = this.s;
    this.life.set(h.hp / h.hpMax, dt); this.breath.set(h.stamina / h.staminaMax, dt); s.set(this.drinks, String(h.drinks)); this.flask.alpha = h.drinks ? 1 : 0.35;
    this.kx += (this.at(this.burden) - this.kx) * (1 - Math.exp(-6 * dt)); this.stone.x = X + this.kx; this.stone.y = TOP - 58 - this.burden * 5;
    // The number only for a moment after it changed.
    this.countT -= dt; s.set(this.count, this.countT > 0 && w.deeds.weight ? String(w.deeds.weight) : ''); this.count.alpha = Math.min(1, Math.max(0, this.countT));
    this.boss.visible = !!boss; s.set(this.bossName, boss?.name ?? ''); if (boss) this.boss.set(boss.body.hp / boss.body.hpMax, dt);
    const n = playing ? w.near : null, text = n ? `${s.key('use')}   ${s.say('do-' + n.what)}` : ''; s.set(this.hint, text); this.hintBack.visible = !!n;
    this.saidT -= dt; this.said.alpha = Math.max(0, Math.min(1, this.saidT * 2)); this.placeT -= dt; this.place.alpha = Math.max(0, Math.min(1, this.placeT, (4.2 - this.placeT) * 1.2));
    const t = this.tries[0]; s.set(this.lesson, t && playing && !boss ? s.say(t, s.key(t.slice(4))) : ''); this.lesson.y = 268;
    void DIM; void this.marks;
  }
}
