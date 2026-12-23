// The Red Pencil, the best moment of the game: the red line is drawn by the player's own hand.
import type { Sheet, Stage } from './kit';
import { clamp, easeOut, GREY, INK, L, RED } from './kit';
import { hear } from './sounds';
import type { T } from './types';

/**
 * Lays the red pencil at the left end of a sentence at height `y`. The line follows the finger; a tap, the OK key or
 * the gamepad draws it in one go. `done` is called after a short silence.
 */
export function stroke(s: Stage, y: number, width: number, prompt: number, done: () => void): void {
  const { ctx } = s, left = -width / 2, input = ctx.input;
  const layer = L.sheet + 14;
  const guide = s.box(0, y, width, 5, RED, layer, 2);
  guide.alpha = 0.22;
  const red = s.line(0, y, width, layer + 1, 9), tip = s.pic('pencil', 0, y, layer + 2, 0.8);
  tip.angle = 215;
  const say = s.text(0, prompt, s.say('draw'), 31, INK, layer, { width: 600 }).actor;
  let k = 0, held = false, auto = false, over = false, from = { x: 0, y: 0, k: 0 };
  const show = (): void => {
    red.scaleX = Math.max(0.01, k);
    red.x = left + (width * k) / 2;
    tip.x = left + width * k + 138;
    tip.y = y + 98;
  };
  show();
  const finish = (): void => {
    over = true;
    k = 1;
    show();
    say.alpha = 0;
    void s.run(0.7, () => undefined).then(done);
  };
  const start = (): void => {
    if (auto || over) return;
    auto = true;
    const begin = k;
    hear(ctx, 'strike', { volume: 1 });
    void s.run(0.55, (q) => { k = begin + (1 - begin) * easeOut(q); show(); }).then(finish);
  };
  // Keys and gamepad only: the finger is read below.
  s.press([guide], width, 150, 'draw', start, { first: true, quiet: true, keys: true });
  let sounded = false;
  s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: () => {
    if (auto || over) return;
    const p = input.pointer;
    if (p.pressed) { held = true; from = { x: p.x, y: p.y, k: k }; return; }
    if (!held) return;
    if (p.down) {
      const far = Math.abs(p.x - from.x);
      if (far < 12) return;
      if (!sounded) { sounded = true; hear(ctx, 'strike', { volume: 1 }); }
      // The tip keeps to the finger if that began near the tip, otherwise it goes along with the movement.
      const near = Math.abs(from.x - (left + width * from.k)) < 120;
      k = Math.max(k, clamp(near ? (p.x - left) / width : from.k + (p.x - from.x) / width, 0, 1));
      show();
      if (k > 0.94) finish();
      return;
    }
    held = false;
    if (Math.abs(p.x - from.x) < 12 && k === from.k) start();
  } }));
}

/** The very first stroke, on a note of Nao's: learnt by doing it. */
export function lesson(s: Stage, texts: { note: T; noteBy: T; seen: T; seenBy: T }, sheet: Sheet, done: () => void): void {
  s.pic('desk', 0, 0, L.sheet);
  s.plate('paper', 0, 60, 712, 900, L.sheet + 1);
  s.print(0, 430, s.say('disagree'), 38, INK, L.sheet + 2, 600);
  s.text(0, 368, s.say('lesson'), 28, GREY, L.sheet + 2, { width: 600 });
  const slip = (y: number, by: T, text: T): number => {
    s.plate('slip', 0, y, 664, 176, L.sheet + 2);
    s.text(-10, y + 74, s.t(by), 24, RED, L.sheet + 3, { width: 600, align: 'left', top: true, max: 1 });
    return y + 36 - s.text(-10, y + 36, s.t(text), 30, INK, L.sheet + 3, { width: 600, align: 'left', top: true, max: 3 }).height / 2;
  };
  slip(210, texts.seenBy, texts.seen);
  stroke(s, slip(10, texts.noteBy, texts.note), 600, -160, () => { sheet.kill(); done(); });
}
