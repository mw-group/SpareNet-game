// The Last Night of Tallow Hollow, what is heard: the list of sounds, and which one belongs to what happens.
// make-sounds.mjs computes them. The volumes keep the order of importance in a fight: warnings and wounds first,
// then the guns, then hits and voices; the music and one's own steps lie under all of it.

import type { Ctx } from '../../../engine/api/core';
import { alive, cellOf, TOUGH, type Event, type Foe, type Gun, type World } from './rules';

/** Sounds that exist in several variants: name1, name2 and so on. */
const SEVERAL: Record<string, number> = { hit: 3, clink: 2, wood: 2, hurt: 2, strike: 2, rise: 2, moan: 2, 'moan-high': 2, 'step-wood': 4, 'step-stone': 4, 'step-dirt': 4, 'step-iron': 4 };
const ONE = ['tap', 'click', 'swing', 'arc', 'pistol', 'shotgun', 'reload-pistol', 'reload-coach', 'hit-wax', 'melt', 'melt-door', 'explosion', 'splash', 'throw', 'roar', 'crate', 'glass', 'bell', 'pickup', 'find', 'heal', 'door', 'gate', 'locked', 'steam', 'kindle', 'paper', 'goal', 'radio', 'win', 'lose'];
const SHORT = /^(tap|click|swing|arc|hit\d|clink\d|wood\d|step-dirt\d)$/;
const file = (name: string): string => name + (SHORT.test(name) ? '.wav' : '.mp3');

export const SOUNDS: Record<string, string> = {};
for (const name of ONE) SOUNDS[name] = file(name);
for (const name of Object.keys(SEVERAL)) for (let i = 1; i <= SEVERAL[name]; i++) SOUNDS[name + i] = file(name + i);
export const MUSIC: Record<string, string> = {};
for (const name of ['title', 'town', 'works', 'tower', 'boss']) MUSIC[name] = `music-${name}.mp3`;

/** What the ground of a cell sounds like. */
const GROUND: Record<string, string> = { planks: 'wood', wood: 'wood', dirt: 'dirt', iron: 'iron' };

export class Ears {
  private ctx: Ctx;
  private world: World;
  private last: Record<string, number> = {};
  private hum = 0;
  private walked = 0;
  private moan = 6;

  constructor(ctx: Ctx, world: World) { this.ctx = ctx; this.world = world; }

  /** Plays a sound; one with variants is never the same twice in a row. */
  play(name: string, volume: number, vary = 0.03): void {
    const n = SEVERAL[name], rnd = this.ctx.random;
    if (n) {
      const before = this.last[name] ?? 0;
      this.last[name] = (before + 1 + (n > 2 ? Math.floor(rnd.range(0, n - 1)) : 0)) % n;
      name += this.last[name] + 1;
    }
    this.ctx.audio.play(name, { volume: Math.min(1, volume), rate: rnd.range(1 - vary, 1 + vary) });
  }

  /** The same from a place in the world: quieter far away, and once more behind walls. */
  private at(name: string, x: number, z: number, volume: number, far = 26): void {
    const p = this.world.s.player, d = Math.hypot(x - p.x, z - p.z), k = Math.max(0, 1 - d / far);
    const v = volume * k * k * (d < 3 || this.world.sees(p.x, p.z, x, z) ? 1 : 0.55);
    if (v > 0.015) this.play(name, v, 0.05);
  }

  /** The friend fires, or takes a step. */
  friend(what: Gun | 'step', x: number, z: number): void {
    if (what === 'step') this.at('step-' + (GROUND[(this.world.cell(cellOf(x), cellOf(z))?.floor ?? '').replace('out-', '')] ?? 'stone'), x, z, 0.4, 16);
    else this.at(what === 'coach' ? 'shotgun' : 'pistol', x, z, 0.5, 70);
  }

  private voice(f: Foe): string { return f.kind === 'drip' ? 'moan-high' : 'moan'; }

  hear(e: Event): void {
    const w = this.world, foe = 'foe' in e ? w.s.foes[e.foe] : null;
    switch (e.t) {
      case 'shot': this.play(e.gun === 'coach' ? 'shotgun' : 'pistol', 0.6); break;
      case 'strike': this.play('swing', 0.4); break;
      case 'reload': this.play('reload-' + e.gun, 0.4, 0); break;
      case 'swap': this.play('click', 0.6); break;
      case 'hit': this.at(e.wax ? 'clink' : 'hit', e.x, e.z, e.wax ? 0.75 : e.head ? 0.62 : 0.5, 40); break;
      case 'wall':
        if (e.what === 'bell') this.play('bell', 0.6, 0);
        else if (e.what === 'lantern' || e.what === 'lamppost') this.at('glass', e.x, e.z, 0.6);
        else if (e.what === 'door-wood' || (e.prop >= 0 && w.area.props[e.prop].what in TOUGH)) this.at('wood', e.x, e.z, 0.6);
        break;
      case 'broke': if (e.what === 'crate') this.at('crate', e.x, e.z, 0.55); break;
      case 'sore': this.at('hit', foe!.x, foe!.z, 0.35, 30); break;
      case 'down': this.play('strike', 0.5); break;
      case 'up': this.play('heal', 0.5, 0); break;
      case 'crack': this.at('hit-wax', foe!.x, foe!.z, 1, 40); break;
      case 'dead': this.at('melt', foe!.x, foe!.z, 0.7); break;
      case 'burst': this.at('explosion', e.x, e.z, 0.75, 50); break;
      case 'splash': this.at('splash', e.x, e.z, 0.5, 34); break;
      case 'throw': this.at('throw', e.x, e.z, 0.55, 40); break;
      case 'wake': if (foe!.kind === 'chandler') this.play('roar', 0.55, 0); else this.at(this.voice(foe!), foe!.x, foe!.z, foe!.kind === 'drip' ? 0.6 : 0.85, 34); break;
      case 'rise': this.at('rise', foe!.x, foe!.z, 0.6, 30); break;
      case 'swing': this.at('strike', foe!.x, foe!.z, 0.6); break;
      case 'phase': this.play('roar', 0.55, 0); break;
      case 'hurt': this.play('hurt', 0.42); break;
      case 'take':
        if (/^(gun|key)/.test(e.what)) this.play('find', 0.5, 0);
        else if (e.what === 'heal') this.play('heal', 0.45, 0);
        else this.play('pickup', 0.4);
        break;
      case 'door': { const look = w.area.doors[e.door].look; this.play(look === 'wax' ? 'melt-door' : look === 'wood' ? 'door' : 'gate', look === 'wood' ? 0.55 : look === 'wax' ? 0.6 : 0.42, look === 'wood' ? 0.06 : 0.02); break; }
      case 'locked': this.play('locked', 0.65, 0); break;
      case 'flag':
        if (e.what === 'chandler') break;
        this.play(e.what.startsWith('valve') ? 'steam' : 'kindle', 0.6, 0);
        // High above, the bell answers every watch candle.
        if (e.what.startsWith('seal')) this.play('bell', 0.3, 0);
        break;
      case 'candle': this.play('kindle', 0.6, 0); break;
      case 'note': this.play('paper', 0.8); break;
      case 'goal': this.play('goal', 0.75, 0); break;
    }
  }

  /** What goes on by itself: steps on the ground under one's feet, the lamp, and the voices of those who wander about. */
  update(dt: number, walking: number, run: boolean, lamp: boolean): void {
    const w = this.world, p = w.s.player;
    this.walked += walking > 0.2 ? dt * (run ? 2.9 : 2.1) : 0;
    if (this.walked >= 1) {
      this.walked -= 1;
      const floor = (w.cell(cellOf(p.x), cellOf(p.z))?.floor ?? '').replace('out-', '');
      this.play('step-' + (GROUND[floor] ?? 'stone'), run ? 0.5 : 0.36, 0.05);
    }
    this.hum -= dt;
    if (lamp && this.hum <= 0) { this.hum = 0.2; this.play('arc', 0.4, 0.01); }
    // One at a time, whoever is near: so one hears that somebody is there, and what kind, before one sees him.
    this.moan -= dt;
    if (this.moan > 0) return;
    this.moan = this.ctx.random.range(7, 13);
    const near = w.s.foes.filter((f) => alive(f) && f.kind !== 'chandler' && Math.hypot(f.x - p.x, f.z - p.z) < 24);
    if (near.length) { const f = near[Math.floor(this.ctx.random.range(0, near.length - 0.001))]; this.at(this.voice(f), f.x, f.z, f.kind === 'drip' ? 0.4 : 0.65, 28); }
  }
}
