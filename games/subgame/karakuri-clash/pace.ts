// How two machines stay side by side in time: how long buttons are held back, and how fast the fight runs here.

const STEP = 1000 / 60;

export class Pace {
  /** Milliseconds from the other one to here by this machine's clock, smoothed; a slow packet counts more than a quick one. */
  mine = 60;
  /** The same as the other machine measures it. Clocks that disagree make one too long and the other just as much too short. */
  private theirs = 60;
  /** Steps this machine is ahead of the other one. */
  private ahead = 0;
  private known = false;

  /** Milliseconds from one player to the other. */
  get way(): number { return (this.mine + this.theirs) / 2; }

  /** A packet said "I am at step `step`, and your packets take me `theirs` ms"; it was `age` milliseconds under way. */
  heard(step: number, theirs: number, age: number, here: number): void {
    age = Math.max(-500, Math.min(1500, age));
    if (!this.known) this.mine = age;
    this.mine += (age - this.mine) * (age > this.mine ? 0.15 : 0.04);
    this.theirs = this.known ? theirs : age;
    this.known = true;
    const real = age - (this.mine - this.theirs) / 2;
    this.ahead += (here - (step + real / STEP) - this.ahead) * 0.12;
  }

  /** About half of the way is hidden by holding the own buttons back, from 33 to 100 ms: enough to keep guesses short, too little to feel heavy on a good line. */
  get delay(): number { return Math.max(2, Math.min(6, Math.round((this.way / STEP) * 0.45))); }

  /** Who is ahead runs a little slower, who is behind a little faster. */
  rate(): number {
    const a = this.ahead;
    if (Math.abs(a) < 0.7) return 1;
    return a > 6 ? 0.85 : a > 0 ? 0.97 : a < -6 ? 1.12 : 1.03;
  }
}
