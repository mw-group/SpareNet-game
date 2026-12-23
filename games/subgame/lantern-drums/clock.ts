// The song and the second it is at: the one clock that lanterns and strokes go by.
import type { Ctx, Track } from '../../../engine/api/core';

export class Clock {
  private track: Track;
  constructor(ctx: Ctx, song: string, volume = 1) { this.track = ctx.audio.track(song, { volume, trim: true }); }
  /** Seconds of the song the player hears now, a little below 0 just before it begins; null while it is still being fetched. */
  get time(): number | null { return this.track.state === 'loading' ? null : this.track.time; }
  get over(): boolean { return this.track.state === 'ended'; }
  /** The file could not be fetched. */
  get failed(): boolean { return this.over && !this.track.length; }
  stop(fade = 0.3): void { this.track.stop(fade); }
}
