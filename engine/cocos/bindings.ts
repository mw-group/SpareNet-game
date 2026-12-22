// Which keys and gamepad buttons drive which action, and the master volume.
// A game declares its actions with default keys; the player may change them in the page's settings.
// The choices are kept on the device, per game. Gamepads are read through the browser, so a controller
// plugged in or paired over Bluetooth works without anything in the game's own code.

import { sys } from 'cc';
import type { ActionDef, GameDef, Vec2 } from '../api/core';
import { GAME_ID } from './gameid';

const STORE = `mw.input.${GAME_ID}`;
/** Buttons handed to the game's button actions, in the order the game declares them: A, X, B, Y, RB, LB, RT, LT. */
const PAD_ORDER = [0, 2, 1, 3, 5, 4, 7, 6];
const DEAD = 0.25;

interface Saved { keys?: Record<string, string[]>; pad?: Record<string, number>; volume?: number }

export interface ActionInfo {
  name: string;
  label: string;
  kind: 'button' | 'stick';
  /** KeyboardEvent.code values for a button; 'arrows', 'wasd' or 'both' for a stick. */
  keys: string[] | string;
  /** Gamepad button number of a button action; for a stick 0 (left stick and cross) or 1 (right stick). */
  pad: number;
  /** Whether the player changed it. */
  changed: boolean;
}

export class Bindings {
  private saved: Saved = {};
  private buttons: string[];
  private sticks: string[];
  private now: boolean[] = [];
  private before: boolean[] = [];
  private axes: number[] = [];
  padName: string | null = null;

  constructor(private def: GameDef) {
    try { this.saved = JSON.parse(sys.localStorage.getItem(STORE) ?? '{}') as Saved; } catch { this.saved = {}; }
    const names = Object.keys(def.actions);
    this.buttons = names.filter((n) => def.actions[n].kind === 'button');
    this.sticks = names.filter((n) => def.actions[n].kind === 'stick');
  }

  private keep() { sys.localStorage.setItem(STORE, JSON.stringify(this.saved)); }

  get volume(): number { return Math.max(0, Math.min(1, this.saved.volume ?? 1)); }
  setVolume(v: number) { this.saved.volume = Math.max(0, Math.min(1, v)); this.keep(); }

  /** Keyboard keys of a button action: the player's own if set, else the game's. */
  keys(name: string): string[] {
    const d: ActionDef | undefined = this.def.actions[name];
    if (!d || d.kind !== 'button') return [];
    return this.saved.keys?.[name] ?? d.keys ?? [];
  }
  setKeys(name: string, keys: string[]) {
    if (this.def.actions[name]?.kind !== 'button') return;
    (this.saved.keys ??= {})[name] = keys.filter((k) => typeof k === 'string').slice(0, 4);
    this.keep();
  }

  padButton(name: string): number {
    const own = this.saved.pad?.[name];
    if (typeof own === 'number') return own;
    const i = this.buttons.indexOf(name);
    return i >= 0 && i < PAD_ORDER.length ? PAD_ORDER[i] : -1;
  }
  setPad(name: string, button: number) {
    if (this.def.actions[name]?.kind !== 'button') return;
    (this.saved.pad ??= {})[name] = Math.max(0, Math.min(16, Math.round(button)));
    this.keep();
  }

  reset() { this.saved = { volume: this.saved.volume }; this.keep(); }

  /** Read the first connected gamepad. Called once a frame. */
  poll() {
    this.before = this.now;
    this.now = []; this.axes = []; this.padName = null;
    if (typeof navigator === 'undefined' || !navigator.getGamepads) return;
    let pads: (Gamepad | null)[] = [];
    try { pads = Array.from(navigator.getGamepads()); } catch { return; }
    const pad = pads.find((p) => p && p.connected);
    if (!pad) return;
    this.padName = pad.id;
    this.now = pad.buttons.map((b) => b.pressed || b.value > 0.5);
    this.axes = [...pad.axes];
  }

  padDown(name: string): boolean { const b = this.padButton(name); return b >= 0 && !!this.now[b]; }
  padPressed(name: string): boolean { const b = this.padButton(name); return b >= 0 && !!this.now[b] && !this.before[b]; }
  padReleased(name: string): boolean { const b = this.padButton(name); return b >= 0 && !this.now[b] && !!this.before[b]; }

  /** The first stick action gets the left stick and the cross, the second the right stick. y is up. */
  padStick(name: string): Vec2 {
    const i = this.sticks.indexOf(name);
    if (i < 0 || i > 1 || !this.padName) return { x: 0, y: 0 };
    let x = this.axes[i * 2] ?? 0, y = -(this.axes[i * 2 + 1] ?? 0);
    const far = Math.hypot(x, y);
    if (far < DEAD) { x = 0; y = 0; } else if (far > 1) { x /= far; y /= far; }
    if (i === 0) {
      if (this.now[14]) x = -1; else if (this.now[15]) x = 1;
      if (this.now[13]) y = -1; else if (this.now[12]) y = 1;
    }
    return { x, y };
  }

  /** The right stick when no stick action owns it, for looking around. y is up. */
  padLook(): Vec2 {
    if (this.sticks.length > 1 || !this.padName) return { x: 0, y: 0 };
    const x = this.axes[2] ?? 0, y = -(this.axes[3] ?? 0);
    return Math.hypot(x, y) < DEAD ? { x: 0, y: 0 } : { x, y };
  }

  /** Any button newly pressed, for "press the button you want" in the settings. -1 when none. */
  padAnyPressed(): number {
    for (let b = 0; b < this.now.length; b++) if (this.now[b] && !this.before[b]) return b;
    return -1;
  }

  describe(): { actions: ActionInfo[]; volume: number; pad: string | null } {
    const actions = Object.entries(this.def.actions).map(([name, d]): ActionInfo => d.kind === 'button'
      ? { name, label: d.label, kind: 'button', keys: this.keys(name), pad: this.padButton(name), changed: !!this.saved.keys?.[name] || typeof this.saved.pad?.[name] === 'number' }
      : { name, label: d.label, kind: 'stick', keys: d.keys ?? 'both', pad: this.sticks.indexOf(name), changed: false });
    return { actions, volume: this.volume, pad: this.padName };
  }
}
