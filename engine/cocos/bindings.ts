// Which keys and gamepad buttons drive which action, and how loud the player wants music and sound effects.
// A game declares its actions with default keys; the player may change them in the page's settings.
// Keys are kept on the device per game; loudness and vibration are one choice for all games. Gamepads are read through the browser, so a controller
// plugged in or paired over Bluetooth works without anything in the game's own code.

import { sys } from 'cc';
import type { ActionDef, GameDef, Vec2 } from '../api/core';
import { GAME_ID } from './gameid';

const STORE = `mw.input.${GAME_ID}`;
/** Loudness and vibration: one choice for every game on this device. */
const PREFS = 'mw.prefs';
interface Prefs { music?: number; sound?: number; vibrate?: boolean }
const unit = (v: number) => Math.max(0, Math.min(1, v));
/** Buttons handed to the game's button actions, in the order the game declares them: A, X, B, Y, RB, LB, RT, LT. */
const PAD_ORDER = [0, 2, 1, 3, 5, 4, 7, 6];
const DEAD = 0.25;
/** The Start button of a standard gamepad. */
const START = 9;

interface Saved { keys?: Record<string, string[]>; pad?: Record<string, number>; volume?: number }

export interface ActionInfo {
  name: string;
  label: string;
  kind: 'button' | 'stick';
  /** KeyboardEvent.code values for a button; 'arrows', 'wasd', 'both' or 'none' for a stick. */
  keys: string[] | string;
  /** Gamepad button number of a button action; for a stick 0 (left stick and cross) or 1 (right stick). */
  pad: number;
  /** Whether the player changed it. */
  changed: boolean;
}

export class Bindings {
  private saved: Saved = {};
  private prefs: Prefs = {};
  /** Button and stick actions per player (index 0 to 3), in the order the game declares them. */
  private buttons: string[][];
  private sticks: string[][];
  /** State of the first four gamepads; the plain fields below are the first one's. */
  private pads: { now: boolean[]; before: boolean[]; axes: number[] }[] = [0, 1, 2, 3].map(() => ({ now: [], before: [], axes: [] }));
  /** How many gamepads are connected. */
  padCount = 0;
  private get now() { return this.pads[0].now; }
  private get before() { return this.pads[0].before; }
  padName: string | null = null;

  constructor(private def: GameDef) {
    try { this.saved = JSON.parse(sys.localStorage.getItem(STORE) ?? '{}') as Saved; } catch { this.saved = {}; }
    try { this.prefs = JSON.parse(sys.localStorage.getItem(PREFS) ?? '{}') as Prefs; } catch { this.prefs = {}; }
    if (!this.prefs || typeof this.prefs !== 'object') this.prefs = {};
    const names = Object.keys(def.actions);
    const of = (kind: string, player: number) => names.filter((n) => def.actions[n].kind === kind && (def.actions[n].player ?? 1) === player);
    this.buttons = [1, 2, 3, 4].map((p) => of('button', p));
    this.sticks = [1, 2, 3, 4].map((p) => of('stick', p));
  }
  /** 0 for the first player's actions, 1 for the second's, up to 3. */
  private side(name: string): number { return (this.def.actions[name]?.player ?? 1) - 1; }

  private keep() { sys.localStorage.setItem(STORE, JSON.stringify(this.saved)); }

  /** How loud music is, 0 to 1. A volume chosen for this game before the two were split counts until the player sets them. */
  get music(): number { return unit(typeof this.prefs.music === 'number' ? this.prefs.music : this.saved.volume ?? 1); }
  /** How loud sound effects are, 0 to 1. */
  get sound(): number { return unit(typeof this.prefs.sound === 'number' ? this.prefs.sound : this.saved.volume ?? 1); }
  /** Whether the player wants the device to shake. */
  get vibrate(): boolean { return this.prefs.vibrate !== false; }
  setPrefs(p: { music?: number; sound?: number; vibrate?: boolean }) {
    if (typeof p.music === 'number' && Number.isFinite(p.music)) this.prefs.music = unit(p.music);
    if (typeof p.sound === 'number' && Number.isFinite(p.sound)) this.prefs.sound = unit(p.sound);
    if (typeof p.vibrate === 'boolean') this.prefs.vibrate = p.vibrate;
    try { sys.localStorage.setItem(PREFS, JSON.stringify(this.prefs)); } catch { /* no room: the choice lasts until the page closes */ }
  }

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
    const i = this.buttons[this.side(name)].indexOf(name);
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
    this.pads = this.pads.map((p) => ({ now: [], before: p.now, axes: [] }));
    this.padName = null;
    this.padCount = 0;
    if (typeof navigator === 'undefined' || !navigator.getGamepads) return;
    let found: (Gamepad | null)[] = [];
    try { found = Array.from(navigator.getGamepads()); } catch { return; }
    // The first connected gamepad is player 1's, the next one player 2's, up to four.
    const live = found.filter((p): p is Gamepad => !!p && p.connected).slice(0, 4);
    this.padCount = live.length;
    live.forEach((pad, i) => {
      this.pads[i].now = pad.buttons.map((b) => b.pressed || b.value > 0.5);
      this.pads[i].axes = [...pad.axes];
    });
    if (live[0]) this.padName = live[0].id;
  }

  /**
   * The pad buttons of an action: its own, and for an action named "pause" or "menu" also Start (button 9),
   * because that is where players look for it, wherever the action stands in the game's list.
   */
  private padButtons(name: string): number[] {
    const own = this.padButton(name), list = own >= 0 ? [own] : [];
    if ((name === 'pause' || name === 'menu') && own !== START && this.def.actions[name]?.kind === 'button') list.push(START);
    return list;
  }
  padDown(name: string): boolean { const p = this.pads[this.side(name)]; return this.padButtons(name).some((b) => !!p.now[b]); }
  padPressed(name: string): boolean { const p = this.pads[this.side(name)]; return this.padButtons(name).some((b) => !!p.now[b] && !p.before[b]); }
  padReleased(name: string): boolean { const p = this.pads[this.side(name)]; return this.padButtons(name).some((b) => !p.now[b] && !!p.before[b]); }

  /** The first stick action gets the left stick and the cross, the second the right stick. y is up. */
  padStick(name: string): Vec2 {
    const pad = this.pads[this.side(name)], i = this.sticks[this.side(name)].indexOf(name);
    if (i < 0 || i > 1 || !pad.now.length) return { x: 0, y: 0 };
    let x = pad.axes[i * 2] ?? 0, y = -(pad.axes[i * 2 + 1] ?? 0);
    const far = Math.hypot(x, y);
    if (far < DEAD) { x = 0; y = 0; } else if (far > 1) { x /= far; y /= far; }
    if (i === 0) {
      if (pad.now[14]) x = -1; else if (pad.now[15]) x = 1;
      if (pad.now[13]) y = -1; else if (pad.now[12]) y = 1;
    }
    return { x, y };
  }

  /** The right stick when no stick action owns it, for looking around. y is up. */
  padLook(): Vec2 {
    if (this.sticks[0].length > 1 || !this.padName) return { x: 0, y: 0 };
    const x = this.pads[0].axes[2] ?? 0, y = -(this.pads[0].axes[3] ?? 0);
    return Math.hypot(x, y) < DEAD ? { x: 0, y: 0 } : { x, y };
  }

  /** True while the player is clearly using a gamepad: a button held or a stick pushed well out. */
  padActive(): boolean {
    return this.pads.some((p) => p.now.some(Boolean) || p.axes.some((a) => Math.abs(a) > 0.5));
  }

  /** Any button newly pressed, for "press the button you want" in the settings. -1 when none. */
  padAnyPressed(): number {
    for (let b = 0; b < this.now.length; b++) if (this.now[b] && !this.before[b]) return b;
    return -1;
  }

  describe(): { actions: ActionInfo[]; music: number; sound: number; vibrate: boolean; pad: string | null } {
    const actions = Object.entries(this.def.actions).map(([name, d]): ActionInfo => d.kind === 'button'
      ? { name, label: d.label, kind: 'button', keys: this.keys(name), pad: this.padButton(name), changed: !!this.saved.keys?.[name] || typeof this.saved.pad?.[name] === 'number' }
      : { name, label: d.label, kind: 'stick', keys: d.keys ?? 'both', pad: this.sticks[this.side(name)].indexOf(name), changed: false });
    return { actions, music: this.music, sound: this.sound, vibrate: this.vibrate, pad: this.padName };
  }
}
