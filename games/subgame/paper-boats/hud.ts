// What one player reads during a race: place, how wet the paper is, hints and the count-down. With two at one device
// each half of the screen has its own; for the one who sits opposite it is turned round.
import type { Actor, Ctx } from '../../../engine/api/core';
import type { Bar } from '../../../engine/api/skin';
import { LIFT } from './effects';
import { PAL, TEAM } from './look';
import type { Panel } from './panel';
import type { Race } from './rules';
import { hear } from './sounds';
import type { Words } from './text';
import type { Water } from './water';

export class Hud {
  private place: Actor;
  private gauge: Bar;
  private drop: Actor;
  private big: Actor;
  private note: Actor;
  private plate: Actor;
  private left = 0;
  private queue: string[] = [];
  private soaked = -1;
  private shown = 0;
  private damp = false;

  /** `top` is the upper edge of its part of the screen. */
  constructor(private ctx: Ctx, private b: Panel, private w: Words, private boat: number, private top: number, private turned: boolean, private half: boolean, badge: string) {
    const from = b.all.length, y = top - (half ? 58 : 48), x = half ? 0 : -50, high = half ? 60 : 72;
    b.board(x, y, 404, high, 'plaque');
    b.dot(x - 162, y, half ? 20 : 23, half ? TEAM[boat] : PAL.main, 1); b.text(x - 162, y, badge, half ? 23 : 27, PAL.paper, 'center', undefined, { font: 'number' });
    this.place = b.text(x - 58, y + 1, w.place[3], (w.place[3].length > 4 ? 23 : 32) * (half ? 0.85 : 1), PAL.paper, 'center', undefined, { font: 'title', gradient: ['#ffffff', '#ffe2a0'] });
    // The gauge: how wet the paper is.
    this.gauge = b.gauge(x + 120, y, 128, PAL.wet);
    this.drop = b.picture(x + 34, y, 'ic-drop', half ? 33 : 38);
    this.big = b.title(0, half ? top - 220 : 150, ' ', half ? 96 : 120, { outline: { color: PAL.ink, width: 9 } });
    this.plate = b.board(0, this.line, 516, half ? 46 : 56, 'plaque');
    this.note = b.text(0, this.line, ' ', 24, PAL.gold);
    if (turned) for (const a of b.all.slice(from)) this.turn(a);
    this.say('', 0);
  }
  private get line(): number { return this.top - (this.half ? 118 : 156); }
  private turn(a: Actor): void { a.x = -a.x; a.y = -a.y; a.angle = 180; }

  /** Lines to show one after another. */
  hints(list: string[]): void { this.queue = [...list]; this.say(this.queue.shift() ?? '', 4.5); }
  say(text: string, seconds: number): void {
    this.left = text ? seconds : 0;
    this.plate.visible = !!text;
    this.note = this.b.swap(this.note, 0, this.line + 1, text || ' ', this.half ? 21 : 24, PAL.gold, 470);
    if (this.turned) this.turn(this.note);
    this.note.visible = !!text;
  }
  /** `left` seconds until the start. */
  count(left: number, spoken: boolean): void {
    const n = Math.ceil(left);
    if (spoken) this.big.setText(n > 0 ? String(n) : this.w.go);
    this.big.visible = left <= 3 && left > -0.8;
    this.big.scaleX = this.big.scaleY = n > 0 ? 0.8 + (left - n + 1) * 0.4 : 0.75;
  }
  update(dt: number, race: Race, water: Water): void {
    const { ctx, w } = this, me = race.boats[this.boat], at = race.order.indexOf(this.boat) + 1;
    if (this.left > 0 && (this.left -= dt) <= 0) this.say(this.queue.shift() ?? '', 5);
    if (at !== this.shown) {
      if (this.shown && !me.time && race.time > 1.5) { hear(ctx, at < this.shown ? 'up' : 'down', { volume: 0.4 }); if (at < this.shown) water.show(LIFT, this.boat, 0.6); this.place.scaleX = this.place.scaleY = 1.25; void this.place.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'out'); }
      this.shown = at; this.place.setText(w.place[at - 1]);
    }
    if (me.wet > 0.3) this.damp = true; else if (this.damp && me.wet < 0.05) { this.damp = false; hear(ctx, 'dry', { volume: 0.5 }); water.show(LIFT, this.boat, 0.5); }
    // The gauge is drawn again only when it has moved by a pixel or so.
    const wet = Math.round(me.wet * 100);
    if (wet !== this.soaked) { this.soaked = wet; this.gauge.value = me.wet; }
    this.drop.scaleX = this.drop.scaleY = 0.85 + me.wet * 0.35;
  }
}
