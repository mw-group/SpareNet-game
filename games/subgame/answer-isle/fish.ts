// Fishing with one button: wait until the float goes down, press, then hold to reel in and let go while the fish pulls.
// Nothing is lost when it gets away. No picture here; play.ts shows what this says.
import { FISH, type FishId } from './data';

export type FishState = 'wait' | 'dip' | 'reel' | 'got' | 'gone';
export class Angling {
  state: FishState = 'wait';
  /** 0 to 1: how near the fish is, and how tight the line. */
  near = 0.18; tight = 0.25;
  /** The fish pulls now: let go. */
  pulls = false;
  private left: number;
  private turn = 1.1;
  constructor(readonly fish: FishId, private chance: () => number, easy: boolean) { this.left = 1.8 + chance() * (easy ? 1.2 : 3.4); }
  update(dt: number, pressed: boolean, held: boolean): void {
    const pull = FISH[this.fish].pull;
    switch (this.state) {
      case 'wait': if ((this.left -= dt) <= 0) { this.state = 'dip'; this.left = 1.7; } break;
      case 'dip': if (pressed) this.state = 'reel'; else if ((this.left -= dt) <= 0) { this.state = 'wait'; this.left = 1.5 + this.chance() * 2; } break;
      case 'reel':
        if ((this.turn -= dt) <= 0) { this.pulls = !this.pulls && this.chance() < 0.35 + pull; this.turn = this.pulls ? 0.6 + pull * 0.9 : 0.9 + this.chance() * (1.3 - pull * 0.6); }
        if (held) { this.near += dt * (this.pulls ? 0.06 : 0.34 - pull * 0.1); this.tight += dt * (this.pulls ? 0.75 + pull * 0.55 : 0.1); } else { this.near -= dt * (0.02 + pull * 0.05); this.tight -= dt * 0.75; }
        this.tight = Math.max(0.05, this.tight); this.near = Math.max(0.05, this.near);
        if (this.near >= 1) this.state = 'got'; else if (this.tight >= 1) this.state = 'gone';
        break;
      default: break;
    }
  }
}
