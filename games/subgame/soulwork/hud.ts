// What lies over the picture while one plays: life, stamina, the beam that shows the burden, drinks, what the hand can do,
// the name and life of a boss, places entered, dying. Quiet, at the edges, nothing that blinks.

import type { Actor } from '../../../engine/api/core';
import { FAINT, AMBER, GREEN, L, INK, PAPER, RED, type Screen } from './kit';
import type { Body } from './types';
import type { World } from './world';

const X = -600, TOP = 322, LONG = 300;

/** A bar whose left end stands still. `slow`: a paler part that follows late, so that one sees how much was lost. */
class Bar {
  private fill: Actor; private late: Actor; private back: Actor; private edge: Actor; private was = 1; private wait = 0; private w: number; private x: number;
  constructor(s: Screen, x: number, y: number, w: number, h: number, color: string, layer = L.hud) {
    this.w = w; this.x = x; this.edge = s.box(x + w / 2, y, w + 4, h + 4, '#24211ed0', layer); this.back = s.box(x + w / 2, y, w, h, '#cfc8ba', layer); this.late = s.box(x + w / 2, y, w, h, '#c98f78', layer + 1); this.fill = s.box(x + w / 2, y, w, h, color, layer + 2);
  }
  set(k: number, dt: number): void {
    k = Math.max(0, Math.min(1, k)); if (k < this.was) { this.wait -= dt; if (this.wait <= 0) this.was = Math.max(k, this.was - dt * 0.6); } else { this.was = k; this.wait = 0.5; } if (k >= this.was) this.wait = 0.5;
    const to = (a: Actor, v: number): void => { a.scaleX = Math.max(0.0001, v); a.x = this.x + this.w * v / 2; }; to(this.fill, k); to(this.late, this.was);
  }
  set visible(v: boolean) { for (const a of [this.edge, this.back, this.late, this.fill]) a.visible = v; }
}

export class Hud {
  private s: Screen; private w: World; private life: Bar; private breath: Bar; private boss: Bar; private bossName: Actor; private drinks: Actor; private flask: Actor; private stone: Actor; private scrap: Actor; private scrapBox: Actor; private pillow: Actor; private beam: Actor[] = []; private marks: number[]; private count: Actor; private hint: Actor; private hintBack: Actor; private said: Actor; private place: Actor; private lesson: Actor; private saidT = 0; private placeT = 0; private countT = 0; private kx = 0; private big: Actor[] = [];
  /** Set by what makes the hero: burden from 0 upwards, 1 is all he can bear. */
  burden = 0;
  /** What is being learned: what it says, and the mark under which it counts as learned. */
  private tries: string[] = []; private known: Set<string>;

  constructor(s: Screen, w: World, marks: number[], known: string[], pause: () => void) {
    this.s = s; this.w = w; this.marks = marks; this.known = new Set(known);
    // A breath of paper behind it all, so that ink can be read before a black wall.
    s.box(X + 160, TOP - 38, 364, 124, '#e9e4d98c', L.hud - 1, 8);
    this.life = new Bar(s, X, TOP, LONG, 13, RED); this.breath = new Bar(s, X, TOP - 21, LONG * 0.86, 9, GREEN);
    // The beam: a thin line with the marks of the four grades; the stone slides along it and sinks a little.
    const y = TOP - 48; this.beam.push(s.box(X + LONG / 2, y, LONG, 3, INK, L.hud), s.box(X + 2, y, 4, 14, INK, L.hud)); for (const m of marks) this.beam.push(s.box(X + this.at(m), y, 2, 12, m >= 1 ? RED : INK, L.hud));
    this.stone = s.box(X, y - 10, 15, 15, AMBER, L.hud + 1, 3); this.count = s.left(X + LONG - 130, y - 34, '', 20, AMBER, L.hud, 120);
    this.flask = s.box(X + 9, TOP - 82, 14, 20, AMBER, L.hud, 5); this.drinks = s.left(X + 26, TOP - 82, '', 22, INK, L.hud, 90);
    this.scrapBox = s.box(X + 76, TOP - 84, 13, 11, INK, L.hud, 3); this.pillow = s.box(X + 75, TOP - 84, 20, 13, '#f6f1e6', L.hud, 6); this.scrap = s.left(X + 91, TOP - 82, '', 22, INK, L.hud, 60); this.counted();
    this.boss = new Bar(s, -320, -286, 640, 11, RED); this.boss.visible = false; this.bossName = s.left(-320, -262, '', 23, INK, L.hud);
    this.hintBack = s.box(0, -212, 420, 44, '#e9e4d9d0', L.hud, 6); this.hint = s.text(0, -212, '', 23, INK, L.hud + 1); this.hintBack.onTap(() => { w.wantUse = true; });
    this.said = s.text(0, -160, '', 24, INK, L.hud + 1); this.place = s.title(0, 150, '', 46, INK, L.big); this.place.alpha = 0; this.lesson = s.text(0, 268, '', 24, INK, L.hud + 1);
    const p = s.box(604, 324, 48, 48, '#e9e4d9b0', L.hud, 8); p.onTap(pause); s.box(597, 324, 6, 20, INK, L.hud + 1); s.box(611, 324, 6, 20, INK, L.hud + 1);
  }
  private at(k: number): number { return Math.min(1, k / 1.2) * LONG; }
  tell(text: string, seconds = 2.6): void { this.s.set(this.said, text); this.saidT = seconds; }
  enter(name: string): void { this.s.set(this.place, name); this.placeT = 4.2; }
  /** Weight came or went. */
  weighed(): void { this.countT = 2.4; }
  /** Lead scrap went out of the bag. */
  counted(): void { const n = this.thing ? this.w.deeds.bag[this.thing] ?? 0 : 0; this.s.set(this.scrap, n ? String(n) : ''); this.scrapBox.visible = !!n && this.thing === 'crumb'; this.pillow.visible = !!n && this.thing === 'pillow'; }
  private thing: 'crumb' | 'pillow' | '' = 'crumb';
  /** What the button would throw now. */
  tossing(thing: 'crumb' | 'pillow' | ''): void { if (thing !== this.thing) { this.thing = thing; this.counted(); } }
  /** Which of the four grades the burden is in; its name stands beside the beam for a while when it changes. */
  private grade = -1; private gradeT = 0;
  graded(n: number): boolean { if (n === this.grade) return false; const first = this.grade < 0; this.grade = n; this.gradeT = 3; return !first; }
  teach(what: string): void { if (!this.known.has(what) && !this.tries.includes(what)) this.tries.push(what); }
  /** A sheet lies over it: nothing asks to be read. */
  quiet(): void { this.s.set(this.lesson, ''); this.s.set(this.hint, ''); this.hintBack.visible = false; }
  learned(what: string): boolean { if (this.known.has(what)) return false; this.known.add(what); this.tries = this.tries.filter((t) => t !== what); return true; }
  get lessons(): string[] { return [...this.known]; }

  /** Large words in the middle, slowly there and slowly gone. */
  say(text: string, color: string, long = 3): void {
    const s = this.s, back = s.box(0, 10, 2600, 150, PAPER, L.big - 1), t = s.title(0, 10, text, 74, color, L.big); this.big.push(back, t);
    s.run(long, (k) => { const v = Math.min(1, k * 4, (1 - k) * 4); t.alpha = v; back.alpha = v * 0.86; if (k >= 1) { t.kill(); back.kill(); } });
  }

  // ───────── What people and foes say ─────────
  private line: Actor[] = [];
  /** One line of a person on a strip of paper; '' takes it away. A finger anywhere asks for the next. */
  speech(text: string, next: (() => void) | null = null): void {
    for (const a of this.line) a.kill(); this.line = []; if (!text) return; const s = this.s;
    this.line.push(s.box(0, -232, 900, 104, '#e9e4d9ee', L.big, 6), s.text(0, -232, text, 28, INK, L.big + 1, { width: 830 }));
    if (next) { const z = s.box(0, 0, 2600, 1500, '#00000001', L.big + 2); z.onTap(next); this.line.push(z); }
  }
  private cries: { body: Body; it: Actor; t: number }[] = [];
  /** Words over the head of a foe, for as long as one needs to read three of them. */
  cry(body: Body, text: string): void { this.cries = this.cries.filter((c) => { if (c.body === body) c.it.kill(); return c.body !== body; }); const it = this.s.text(0, 0, text, 26, INK, L.hud + 1); it.alpha = 0; this.cries.push({ body, it, t: 0 }); }
  /** `at` tells where on the screen the head of a body is, or that it cannot be seen. */
  hover(dt: number, at: (b: Body) => { x: number; y: number } | null): void {
    this.cries = this.cries.filter((c) => {
      c.t += dt; if (c.t > 1.7 || c.body.stance === 'dead') { c.it.kill(); return false; }
      const p = at(c.body); c.it.visible = !!p; if (p) { c.it.x = p.x; c.it.y = Math.min(250, p.y); } c.it.alpha = Math.min(1, c.t * 6, (1.7 - c.t) * 4); return true;
    });
  }

  update(dt: number, boss: { body: Body; name: string } | null, playing: boolean): void {
    const w = this.w, h = w.hero, s = this.s;
    this.life.set(h.hp / h.hpMax, dt); this.breath.set(h.stamina / h.staminaMax, dt); s.set(this.drinks, String(h.drinks)); this.flask.alpha = h.drinks ? 1 : 0.35;
    this.kx += (this.at(this.burden) - this.kx) * (1 - Math.exp(-6 * dt)); this.stone.x = X + this.kx; this.stone.y = TOP - 58 - this.burden * 5;
    // The number only for a moment after it changed.
    this.countT -= dt; this.gradeT -= dt; const long = Math.max(this.countT, this.gradeT);
    s.set(this.count, long <= 0 ? '' : [this.gradeT > 0 && this.grade >= 0 ? s.say('b' + this.grade) : '', this.countT > 0 && w.deeds.weight ? String(w.deeds.weight) : ''].filter(Boolean).join('  ')); this.count.alpha = Math.min(1, Math.max(0, long));
    this.boss.visible = !!boss; s.set(this.bossName, boss?.name ?? ''); if (boss) this.boss.set(boss.body.hp / boss.body.hpMax, dt);
    const n = playing ? w.near : null, text = n ? `${s.key('use')}   ${s.say('do-' + n.what)}` : ''; s.set(this.hint, text); this.hintBack.visible = !!n;
    this.saidT -= dt; this.said.alpha = Math.max(0, Math.min(1, this.saidT * 2)); this.placeT -= dt; this.place.alpha = Math.max(0, Math.min(1, this.placeT, (4.2 - this.placeT) * 1.2));
    const t = this.tries[0]; s.set(this.lesson, t && playing && !boss ? s.say(t, s.key(t.slice(4))) : ''); this.lesson.y = 268;
    void FAINT; void this.marks;
  }
}
