// Sounds that keep running and can be changed while they run (an engine tone, wind, tyres).
// They go through the browser's Web Audio directly, because that is what gives a loop without
// a gap and a pitch that can follow the game. Short one-shot sounds and music stay with Cocos.

import type { Loop } from '../api/core';

/** More voices than this at once are not started; the extra ones stay silent. */
const MAX_VOICES = 8;
/** Seconds a change of volume or rate takes to arrive, so that it never clicks. */
const GLIDE = 0.03;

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

/** A voice that makes no sound: returned when the sound is unknown or too many are running. */
const SILENT: Loop = { playing: false, volume: 0, rate: 1, stop() {} };

export class Loops {
  private ac: AudioContext | null = null;
  private out: GainNode | null = null;
  private buffers = new Map<string, Promise<AudioBuffer | null>>();
  private live = new Set<Voice>();
  private level = 1;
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
    void Promise.resolve(url).then((u) => (u ? this.buffer(ac, u) : null)).then((b) => { if (b) v.begin(ac, out, b); else v.stop(); });
    return v;
  }

  forget(v: Voice) { this.live.delete(v); }

  stopAll() { for (const v of [...this.live]) v.stop(0.05); }

  /** The player's volume setting, 0 to 1. */
  master(v: number) {
    this.level = clamp(v, 0, 1);
    if (this.out) this.out.gain.setTargetAtTime(this.level, this.out.context.currentTime, GLIDE);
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
    // Browsers keep sound shut until the player has touched the page once.
    const wake = () => { if (!this.held && ac.state === 'suspended') void ac.resume(); };
    for (const type of ['pointerdown', 'keydown', 'touchend']) window.addEventListener(type, wake, true);
    wake();
    return ac;
  }

  private buffer(ac: AudioContext, url: string): Promise<AudioBuffer | null> {
    let b = this.buffers.get(url);
    if (!b) {
      b = fetch(url).then((r) => r.arrayBuffer()).then((bytes) => ac.decodeAudioData(bytes))
        .catch((e) => { console.error('[mw] sound could not be read', url, e); return null; });
      this.buffers.set(url, b);
    }
    return b;
  }
}
