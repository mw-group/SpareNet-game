// A dancer on the stage: which move comes next, and every move exactly on the beat of the song.
import type { Stage3D, Thing } from '../../../engine/api/stage3d';
import { MOVES } from './dances';
import type { Grade } from './judge';

/** Seconds of clip per beat: all moves are made at 120 beats a minute. */
const BEAT = 0.5;
const FADE = 0.34;

export class Dancer {
  readonly body: Thing;
  /** Move running now, and the beat of the song on which it began. */
  private move = '';
  private from = 0;
  private until = 0;
  private lastly: string[] = [];
  private pick = 0;
  /** Seconds of clip that pass in a second of the song. */
  private pace: number;

  constructor(stage: Stage3D, model: string, x = 0, z = 0, private taste = 0, bpm = 120) {
    this.pace = (bpm / 60) * BEAT;
    stage.add('shadow', { x, y: 0.012, z });
    this.body = stage.add(model, { x, z, ry: 180 });
    this.start('wait', 0, 0);
  }

  private start(name: string, beat: number, fade: number, late = 0): void {
    this.move = name;
    this.from = beat - late;
    // The move that ends dances on by itself, at the pace it had, while the new one comes in; the new one stands where the
    // song is (update), so its own speed is 0 as soon as the change has begun. dance/joins.py measures these changes.
    this.body.speed = this.pace;
    this.body.play(name, { fade, restart: true, flow: true });
    this.body.speed = 0;
  }

  /** A move for the bar that begins on `beat`. `level` 0 waits, 1 to 3 dances; `feel` is what the song is like there. */
  next(beat: number, level: number, feel: string): void {
    if (level <= 0) { if (this.move !== 'wait') this.start('wait', beat, FADE); this.until = beat + 4; return; }
    const now = MOVES[this.move];
    // A move runs for its two halves, left and right, unless the player got better or worse.
    if (now && now.level === level && beat < this.from + now.beats && this.move !== 'slip') return;
    const all = Object.keys(MOVES).filter((m) => MOVES[m].level === level), fresh = all.filter((m) => !this.lastly.includes(m)), fit = fresh.filter((m) => MOVES[m].feel === feel);
    const from = fit.length ? fit : fresh.length ? fresh : all, name = from[(this.pick++ * 3 + this.taste) % from.length];
    this.lastly = [name, ...this.lastly].slice(0, Math.max(1, Math.min(3, all.length - 1)));
    this.start(name, beat, FADE);
    this.until = beat + MOVES[name].beats;
  }
  slip(beat: number): void { this.start('slip', beat, 0.3); this.until = beat + 4; }
  pose(beat: number): void { this.start('pose', beat, 0.3); this.until = Infinity; }

  /** Every frame: the clip stands where the song is. */
  update(beat: number): void {
    const m = MOVES[this.move];
    if (!m) return;
    const all = m.beats * BEAT, at = (beat - this.from) * BEAT;
    this.body.time = ((at % all) + all) % all;
  }
}

/** How richly the next bar is danced after a grade. */
export function levelAfter(grade: Grade, perfects: number, chain: number): number {
  if (grade === 'miss') return 0;
  if (perfects >= 3) return 3;
  if (grade === 'perfect' || (grade === 'good' && chain >= 3)) return 2;
  return 1;
}
