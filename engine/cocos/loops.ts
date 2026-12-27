// Sounds that keep running and can be changed while they run (an engine tone, wind, tyres).
// They go through the browser's Web Audio directly, because that is what gives a loop without
// a gap and a pitch that can follow the game. Short one-shot sounds and music stay with Cocos, except in a game
// that asks for something Cocos cannot do with them (GameDef.soundPitch, audio.echo).

import type { Echo, Loop, Track } from '../api/core';

/** More voices than this at once are not started; the extra ones stay silent. */
const MAX_VOICES = 8;
/** Seconds a change of volume or rate takes to arrive, so that it never clicks. */
const GLIDE = 0.03;

/** One-shot sounds at once, as many as Cocos allows; one more and the oldest gives way. */
const MAX_ONCE = 24;

const clamp = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, Number.isFinite(v) ? v : lo));

class Voice implements Loop {
  private src: AudioBufferSourceNode | null = null;
  private gain: GainNode | null = null;
  private vol: number;
  private speed: number;
  private dead = false;

  constructor(private owner: Loops, volume: number, rate: number) {
    this.vol = clamp(volume, 0, 1);
    this.speed = clamp(rate, 0.25, 4);
  }

  /** Called once the sound is decoded. Does nothing if the game stopped the voice in the meantime. */
  begin(ac: AudioContext, out: AudioNode, buffer: AudioBuffer) {
    if (this.dead) return;
    this.gain = ac.createGain();
    this.gain.gain.value = this.vol;
    this.gain.connect(out);
    this.src = ac.createBufferSource();
    this.src.buffer = buffer;
    this.src.loop = true;
    this.src.playbackRate.value = this.speed;
    this.src.connect(this.gain);
    this.src.start();
  }

  get playing() { return !this.dead && !!this.src; }
  get volume() { return this.vol; }
  set volume(v: number) {
    this.vol = clamp(v, 0, 1);
    if (this.gain) this.gain.gain.setTargetAtTime(this.vol, this.gain.context.currentTime, GLIDE);
  }
  get rate() { return this.speed; }
  set rate(v: number) {
    this.speed = clamp(v, 0.25, 4);
    if (this.src) this.src.playbackRate.setTargetAtTime(this.speed, this.src.context.currentTime, GLIDE);
  }

  stop(fade = 0.08) {
    if (this.dead) return;
    this.dead = true;
    this.owner.forget(this);
    const { src, gain } = this;
    this.src = null; this.gain = null;
    if (!src || !gain) return;
    const now = gain.context.currentTime;
    const t = Math.max(0.01, fade);
    gain.gain.cancelScheduledValues(now);
    gain.gain.setValueAtTime(gain.gain.value, now);
    gain.gain.linearRampToValueAtTime(0, now + t);
    src.stop(now + t + 0.02);
    src.onended = () => { src.disconnect(); gain.disconnect(); };
  }
}

/**
 * The decoded sound inside a Cocos clip, so that it need not lie in memory twice: clip, its player, the player of the
 * platform. Found by its kind and by how a name ends, because the build puts letters before the names. Null if it is not there.
 */
export function decoded(o: unknown, deep = 3): AudioBuffer | null {
  if (typeof AudioBuffer === 'undefined' || !o || typeof o !== 'object') return null;
  if (o instanceof AudioBuffer) return o;
  if (!deep) return null;
  const parts = Object.entries(o), own = parts.find(([, v]) => v instanceof AudioBuffer);
  return own ? own[1] as AudioBuffer : decoded(parts.find(([k]) => k.endsWith('_player'))?.[1], deep - 1);
}

/** Seconds between a song being ready and its first sample, so that the start can be scheduled exactly. */
const LEAD = 0.1;
/** A sample counts as sound from this level on (about -50 dB); what lies before it in a file is silence. */
const AUDIBLE = 0.00316;

/**
 * The time of the sample that is leaving the loudspeaker now, in the context's seconds.
 * The context's own clock says what has been handed to the sound card, and in some browsers it moves in steps;
 * the output timestamp pairs it with the wall clock, so it can be carried on evenly between two steps.
 */
function heard(ac: AudioContext): number {
  const ts = typeof ac.getOutputTimestamp === 'function' ? ac.getOutputTimestamp() : null;
  if (ts && ts.contextTime && ts.performanceTime) return Math.min(ac.currentTime, ts.contextTime + (performance.now() - ts.performanceTime) / 1000);
  return ac.currentTime - (ac.outputLatency || ac.baseLatency || 0);
}

class Song implements Track {
  private src: AudioBufferSourceNode | null = null;
  private gain: GainNode | null = null;
  private ac: AudioContext | null = null;
  /** The context time at which second 0 of the song (after trimming) is played. */
  private zero = 0;
  private last = -1;
  private vol: number;
  length = 0;
  state: 'loading' | 'playing' | 'ended' = 'loading';

  constructor(private owner: Loops, volume: number, private from: number, private trim: boolean) { this.vol = clamp(volume, 0, 1); }

  begin(ac: AudioContext, out: AudioNode, buffer: AudioBuffer) {
    if (this.state !== 'loading') return;
    let skip = 0;
    if (this.trim) {
      // Decoders leave a different amount of silence in front of an MP3; zero is set at the first sample that can be heard.
      let first = buffer.length;
      for (let c = 0; c < buffer.numberOfChannels; c++) {
        const data = buffer.getChannelData(c);
        let i = 0;
        while (i < first && Math.abs(data[i]) < AUDIBLE) i++;
        first = Math.min(first, i);
      }
      skip = first >= buffer.length ? 0 : first / buffer.sampleRate;
    }
    const from = clamp(this.from, 0, Math.max(0, buffer.duration - skip));
    this.ac = ac;
    this.length = buffer.duration - skip;
    this.gain = ac.createGain();
    this.gain.gain.value = this.vol;
    this.gain.connect(out);
    this.src = ac.createBufferSource();
    this.src.buffer = buffer;
    this.src.connect(this.gain);
    const at = ac.currentTime + LEAD;
    this.zero = at - from;
    this.last = from - LEAD - 1;
    this.src.onended = () => this.finish();
    this.src.start(at, skip + from);
    this.state = 'playing';
  }

  get time() {
    if (this.state !== 'playing' || !this.ac) return this.last;
    // While the context stands still (the game is paused, the tab is hidden) the song stands still too.
    if (this.ac.state !== 'running' || this.owner.holding) return this.last;
    const t = Math.min(heard(this.ac) - this.zero, this.length);
    if (t > this.last) this.last = t;
    return this.last;
  }
  get volume() { return this.vol; }
  set volume(v: number) {
    this.vol = clamp(v, 0, 1);
    if (this.gain) this.gain.gain.setTargetAtTime(this.vol, this.gain.context.currentTime, GLIDE);
  }

  private finish() {
    if (this.state === 'ended') return;
    if (this.state === 'playing') void this.time;
    this.state = 'ended';
    this.owner.forgetSong(this);
    this.src?.disconnect(); this.gain?.disconnect();
    this.src = null; this.gain = null;
  }

  stop(fade = 0.08) {
    if (this.state === 'ended') return;
    const { src, gain } = this;
    if (this.state === 'loading' || !src || !gain) { this.state = 'ended'; this.owner.forgetSong(this); return; }
    void this.time;
    this.state = 'ended';
    this.owner.forgetSong(this);
    this.src = null; this.gain = null;
    const now = gain.context.currentTime, t = Math.max(0.01, fade);
    gain.gain.cancelScheduledValues(now);
    gain.gain.setValueAtTime(gain.gain.value, now);
    gain.gain.linearRampToValueAtTime(0, now + t);
    src.onended = () => { src.disconnect(); gain.disconnect(); };
    try { src.stop(now + t + 0.02); } catch { /* it had not begun yet */ }
  }
}

/** A song that makes no sound: returned when the name is unknown or the device has no sound. */
const NO_SONG: Track = { time: -1, length: 0, state: 'ended', volume: 0, stop() {} };

/** A voice that makes no sound: returned when the sound is unknown or too many are running. */
const SILENT: Loop = { playing: false, volume: 0, rate: 1, stop() {} };

/** A one-shot sound on its way out, and what of it goes into the echo. */
interface Shot { src: AudioBufferSourceNode; gain: GainNode; send: GainNode | null }

/** The echo of one place: what goes in at `into` comes out of `out`, drawn out over so many seconds. */
interface Place { into: GainNode; wait: DelayNode; room: ConvolverNode; out: GainNode; seconds: number }
/** The longest echo on a device played with fingers. */
const SHORT = 1;

export class Loops {
  private ac: AudioContext | null = null;
  /** Where repeating sounds go, and where songs go: the player sets the two apart. */
  private out: GainNode | null = null;
  private songOut: GainNode | null = null;
  private buffers = new Map<string, Promise<AudioBuffer | null>>();
  private live = new Set<Voice>();
  /** Which sound file each running voice or song plays, so that a file in use is not let go (ctx.release). */
  private using = new Map<Voice | Song, string>();
  private level = 1;
  private songLevel = 1;
  private held = false;

  /**
   * `url` is where the sound file can be fetched; null when the game has no sound of that name.
   * A promise is given while the sound itself is still on its way: the voice begins when it is there.
   */
  start(url: string | null | Promise<string | null>, opts?: { volume?: number; rate?: number }): Loop {
    if (!url || this.live.size >= MAX_VOICES) return SILENT;
    const ac = this.context();
    if (!ac || !this.out) return SILENT;
    const v = new Voice(this, opts?.volume ?? 1, opts?.rate ?? 1);
    this.live.add(v);
    const out = this.out;
    void Promise.resolve(url).then((u) => (u ? this.buffer(ac, u, v) : null)).then((b) => { if (b) v.begin(ac, out, b); else v.stop(); });
    return v;
  }

  /** A song with a clock (ctx.audio.track). `url` as in start(). */
  song(url: string | null | Promise<string | null>, opts?: { volume?: number; from?: number; trim?: boolean }): Track {
    if (!url) return NO_SONG;
    const ac = this.context();
    if (!ac || !this.songOut) return NO_SONG;
    const s = new Song(this, opts?.volume ?? 1, opts?.from ?? 0, !!opts?.trim);
    this.songs.add(s);
    const out = this.songOut;
    void Promise.resolve(url).then((u) => (u ? this.buffer(ac, u, s) : null)).then((b) => { if (b) s.begin(ac, out, b); else s.stop(); });
    return s;
  }
  /**
   * A sound once, at its own pitch. False if it cannot be played here just now (no sound output, the player has not
   * touched the page yet, the game is paused): Cocos plays it then.
   */
  once(buffer: AudioBuffer, volume: number, rate: number, echo = 1): boolean {
    const ac = this.context();
    if (!ac || !this.out || this.held || ac.state !== 'running') return false;
    if (this.shots.length >= MAX_ONCE) this.hush(this.shots[0]);
    const src = ac.createBufferSource(), gain = ac.createGain();
    src.buffer = buffer;
    src.playbackRate.value = clamp(rate, 0.25, 4);
    gain.gain.value = clamp(volume, 0, 1);
    src.connect(gain);
    gain.connect(this.out);
    let send: GainNode | null = null;
    if (this.place && echo > 0) {
      send = ac.createGain();
      send.gain.value = clamp(echo, 0, 1);
      gain.connect(send);
      send.connect(this.place.into);
    }
    const shot: Shot = { src, gain, send };
    this.shots.push(shot);
    src.onended = () => { this.shots = this.shots.filter((s) => s !== shot); src.disconnect(); gain.disconnect(); send?.disconnect(); };
    src.start();
    return true;
  }
  private shots: Shot[] = [];
  /** The oldest one gives way, quickly but without a click. */
  private hush(s: Shot) {
    this.shots = this.shots.filter((q) => q !== s);
    const now = s.gain.context.currentTime;
    s.gain.gain.setTargetAtTime(0, now, 0.005);
    s.src.stop(now + 0.03);
  }

  /** True from the first echo a game asks for. */
  echoes = false;
  private place: Place | null = null;
  /** The shapes made so far. */
  private tails = new Map<string, AudioBuffer>();

  /** Another place, over `fade` seconds: new sounds go into the new one, and what rings in the old one rings out by itself. */
  echo(e: Echo | null, fade = 1.5) {
    if (!e && !this.place) return;
    const ac = this.context();
    if (!ac || !this.out) return;
    this.echoes = true;
    const now = ac.currentTime, slow = Math.max(0.05, fade) / 3, old = this.place;
    this.place = null;
    if (old) {
      old.into.gain.cancelScheduledValues(now);
      old.into.gain.setTargetAtTime(0, now, slow);
      // On the clock of the sound output, which stands still while the game is paused.
      const over = now + fade + old.seconds + 0.5;
      const look = () => {
        if (ac.currentTime < over) { setTimeout(look, 500); return; }
        for (const n of [old.into, old.wait, old.room, old.out]) n.disconnect();
      };
      setTimeout(look, 500);
    }
    if (!e) return;
    const into = ac.createGain(), wait = ac.createDelay(0.2), room = ac.createConvolver(), out = ac.createGain();
    const tail = this.tail(ac, e);
    room.buffer = tail;
    wait.delayTime.value = clamp(e.wait ?? 0, 0, 0.2);
    out.gain.value = clamp(e.level, 0, 4);
    into.gain.setValueAtTime(0, now);
    into.gain.setTargetAtTime(1, now, slow);
    into.connect(wait);
    wait.connect(room);
    room.connect(out);
    out.connect(this.out);
    this.place = { into, wait, room, out, seconds: tail.duration + wait.delayTime.value };
  }

  /** How a sound dies away there: a hiss that sinks and grows dull. It is never heard, it only gives what is heard its shape. */
  private tail(ac: AudioContext, e: Echo): AudioBuffer {
    const small = typeof matchMedia === 'function' && matchMedia('(pointer: coarse)').matches;
    const seconds = clamp(e.seconds, 0.05, small ? SHORT : 6), bright = clamp(e.bright ?? 3500, 200, 12000), key = `${seconds} ${bright}`;
    const had = this.tails.get(key);
    if (had) return had;
    const n = Math.round(seconds * ac.sampleRate), tail = ac.createBuffer(small ? 1 : 2, n, ac.sampleRate);
    for (let c = 0; c < tail.numberOfChannels; c++) {
      const data = tail.getChannelData(c);
      let y = 0;
      for (let i = 0; i < n; i++) {
        const k = i / n;
        y += (Math.random() * 2 - 1 - y) * (1 - Math.exp(-2 * Math.PI * bright * (1 - 0.7 * k) / ac.sampleRate));
        // Down by 60 dB at the end, and the last tenth down to nothing.
        data[i] = y * Math.exp(-6.9 * k) * Math.min(1, (1 - k) * 10);
      }
    }
    this.tails.set(key, tail);
    return tail;
  }

  private songs = new Set<Song>();
  forgetSong(s: Song) { this.songs.delete(s); this.using.delete(s); }
  /** True while the game is paused. */
  get holding() { return this.held; }

  forget(v: Voice) { this.live.delete(v); this.using.delete(v); }

  /** True while a repeating sound or a song from this file is running or about to begin. */
  uses(url: string): boolean { for (const u of this.using.values()) if (u === url) return true; return false; }

  /** Lets the decoded sound of this file go. The next voice or song that wants it fetches and decodes it again. */
  drop(url: string) { this.buffers.delete(url); }

  stopAll() { this.echo(null, 0.3); for (const v of [...this.live]) v.stop(0.05); for (const s of [...this.songs]) s.stop(0.05); }

  /** The player's settings, 0 to 1 each: `sound` for repeating sounds, `music` for songs. */
  levels(sound: number, music: number) {
    this.level = clamp(sound, 0, 1);
    this.songLevel = clamp(music, 0, 1);
    if (this.out) this.out.gain.setTargetAtTime(this.level, this.out.context.currentTime, GLIDE);
    if (this.songOut) this.songOut.gain.setTargetAtTime(this.songLevel, this.songOut.context.currentTime, GLIDE);
  }

  /** While held (the game is paused), every voice stands still where it is and goes on from there afterwards. */
  hold(on: boolean) {
    if (on === this.held) return;
    this.held = on;
    if (!this.ac) return;
    if (on) void this.ac.suspend(); else void this.ac.resume();
  }

  private context(): AudioContext | null {
    if (this.ac) return this.ac;
    const Ctor = (globalThis as { AudioContext?: typeof AudioContext; webkitAudioContext?: typeof AudioContext }).AudioContext
      ?? (globalThis as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (!Ctor) return null;
    const ac = new Ctor();
    this.ac = ac;
    this.out = ac.createGain();
    this.out.gain.value = this.level;
    this.out.connect(ac.destination);
    this.songOut = ac.createGain();
    this.songOut.gain.value = this.songLevel;
    this.songOut.connect(ac.destination);
    // Browsers keep sound shut until the player has touched the page once.
    const wake = () => { if (!this.held && ac.state === 'suspended') void ac.resume(); };
    for (const type of ['pointerdown', 'keydown', 'touchend']) window.addEventListener(type, wake, true);
    wake();
    return ac;
  }

  private buffer(ac: AudioContext, url: string, by: Voice | Song): Promise<AudioBuffer | null> {
    // A voice or song the game stopped before its file arrived is no longer on the lists and holds nothing.
    if (this.live.has(by as Voice) || this.songs.has(by as Song)) this.using.set(by, url);
    let b = this.buffers.get(url);
    if (!b) {
      b = fetch(url).then((r) => r.arrayBuffer()).then((bytes) => ac.decodeAudioData(bytes))
        .catch((e) => { console.error('[mw] sound could not be read', url, e); this.buffers.delete(url); return null; });
      this.buffers.set(url, b);
    }
    return b;
  }
}
