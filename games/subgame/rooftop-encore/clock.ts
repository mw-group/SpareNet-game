// The song and the second it is at: the one clock that lanterns and strokes go by.
import type { Ctx, Track } from '../../../engine/api/core';

export class Clock {
  private track: Track;
  /** `from` second of the song where it begins. */
  constructor(private ctx: Ctx, private song: string, private volume = 1, from = 0) { this.track = ctx.audio.track(song, { volume, trim: true, from }); }
  /** The same song again from a little earlier, so that the hands find back into it. */
  back(seconds: number): Clock { const from = Math.max(0, this.track.time - seconds); this.stop(0.05); return new Clock(this.ctx, this.song, this.volume, from); }
  /** Seconds of the song the player hears now, a little below 0 just before it begins; null while it is still being fetched. */
  get time(): number | null { return this.track.state === 'loading' ? null : this.track.time; }
  get over(): boolean { return this.track.state === 'ended'; }
  /** The file could not be fetched. */
  get failed(): boolean { return this.over && !this.track.length; }
  stop(fade = 0.3): void { this.track.stop(fade); }
}
