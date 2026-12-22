// On-screen touch controls: one virtual stick per stick action, one round button per button action.
// Shown on touch devices only. Positions come from a layout the player can change in the settings
// (saved on the device); the game never sees them.

import { Graphics, Label, Node, UITransform, sys } from 'cc';
import type { GameDef, Vec2 } from '../api/core';
import { applyText, parseColor } from './runtime';

interface Pad { name: string; kind: 'stick' | 'button'; x: number; y: number; r: number; node: Node; knob?: Node; touch: number | null; value: Vec2; down: boolean; pressed: boolean; released: boolean }

const LAYOUT_KEY = 'mw.controls';

export class Controls {
  readonly enabled: boolean;
  private pads: Pad[] = [];

  constructor(private root: Node, def: GameDef, private screen: { width: number; height: number }) {
    const forced = (globalThis as { __mwTouch?: boolean }).__mwTouch;
    this.enabled = forced ?? (sys.isMobile || (typeof navigator !== 'undefined' && navigator.maxTouchPoints > 0));
    if (!this.enabled) return;
    let saved: Record<string, { x: number; y: number }> = {};
    try { saved = JSON.parse(sys.localStorage.getItem(LAYOUT_KEY) || '{}'); } catch { /* keep defaults */ }
    const { width: w, height: h } = screen;
    let sticks = 0, buttons = 0;
    for (const name of Object.keys(def.actions)) {
      const a = def.actions[name];
      const r = a.kind === 'stick' ? 84 : 52;
      // Defaults: sticks from the bottom-left corner, buttons from the bottom-right corner going left and up.
      const d = a.kind === 'stick'
        ? { x: -w / 2 + 130 + sticks++ * 200, y: -h / 2 + 130 }
        : { x: w / 2 - 90 - (buttons % 2) * 124, y: -h / 2 + 100 + Math.floor(buttons / 2) * 124 };
      if (a.kind === 'button') buttons++;
      const pos = saved[name] ?? d;
      this.pads.push(this.build(name, a.kind, pos.x, pos.y, r, a.label));
    }
  }

  private build(name: string, kind: 'stick' | 'button', x: number, y: number, r: number, label: string): Pad {
    const node = new Node('pad-' + name);
    node.layer = this.root.layer;
    node.addComponent(UITransform).setContentSize(r * 2, r * 2);
    node.setPosition(x, y, 0);
    const g = node.addComponent(Graphics);
    g.fillColor = parseColor('#ffffff26');
    g.strokeColor = parseColor('#ffffff66');
    g.lineWidth = 3;
    g.circle(0, 0, r); g.fill(); g.stroke();
    this.root.addChild(node);
    let knob: Node | undefined;
    if (kind === 'stick') {
      knob = new Node('knob');
      knob.layer = node.layer;
      knob.addComponent(UITransform);
      const kg = knob.addComponent(Graphics);
      kg.fillColor = parseColor('#ffffff80');
      kg.circle(0, 0, r * 0.42); kg.fill();
      node.addChild(knob);
    } else {
      const t = new Node('label');
      t.layer = node.layer;
      t.addComponent(UITransform);
      applyText(t.addComponent(Label), { text: label, size: 22, color: '#ffffffcc' });
      node.addChild(t);
    }
    return { name, kind, x, y, r, node, knob, touch: null, value: { x: 0, y: 0 }, down: false, pressed: false, released: false };
  }

  /** Each returns true when the touch belongs to a control, so the game does not see it as a pointer. */
  touchStart(id: number, p: Vec2): boolean {
    if (!this.enabled) return false;
    for (const pad of this.pads) {
      // A little slack around the drawn circle makes the controls easier to hit.
      const reach = pad.r * 1.35;
      if (pad.touch !== null || Math.hypot(p.x - pad.x, p.y - pad.y) > reach) continue;
      pad.touch = id;
      if (pad.kind === 'button') { pad.down = true; pad.pressed = true; }
      else this.moveStick(pad, p);
      return true;
    }
    return false;
  }

  touchMove(id: number, p: Vec2): boolean {
    const pad = this.pads.find((q) => q.touch === id);
    if (!pad) return false;
    if (pad.kind === 'stick') this.moveStick(pad, p);
    return true;
  }

  touchEnd(id: number): boolean {
    const pad = this.pads.find((q) => q.touch === id);
    if (!pad) return false;
    pad.touch = null;
    if (pad.kind === 'button') { pad.down = false; pad.released = true; }
    else { pad.value = { x: 0, y: 0 }; pad.knob!.setPosition(0, 0, 0); }
    return true;
  }

  private moveStick(pad: Pad, p: Vec2) {
    let dx = p.x - pad.x, dy = p.y - pad.y;
    const len = Math.hypot(dx, dy), max = pad.r * 0.7;
    if (len > max) { dx = (dx / len) * max; dy = (dy / len) * max; }
    pad.knob!.setPosition(dx, dy, 0);
    // A small dead zone keeps a resting thumb from drifting the character.
    const vx = dx / max, vy = dy / max;
    pad.value = { x: Math.abs(vx) < 0.2 ? 0 : vx, y: Math.abs(vy) < 0.2 ? 0 : vy };
  }

  private pad(name: string): Pad | undefined { return this.pads.find((p) => p.name === name); }
  down(name: string): boolean { return this.pad(name)?.down ?? false; }
  pressed(name: string): boolean { return this.pad(name)?.pressed ?? false; }
  released(name: string): boolean { return this.pad(name)?.released ?? false; }
  stick(name: string): Vec2 { return this.pad(name)?.value ?? { x: 0, y: 0 }; }

  endFrame(): void {
    for (const p of this.pads) { p.pressed = false; p.released = false; }
  }

  /** Current layout, for the settings screen. */
  layout(): Record<string, { x: number; y: number; r: number; kind: string }> {
    const out: Record<string, { x: number; y: number; r: number; kind: string }> = {};
    for (const p of this.pads) out[p.name] = { x: p.x, y: p.y, r: p.r, kind: p.kind };
    return out;
  }

  /** Move one control and remember it on this device. */
  place(name: string, x: number, y: number): void {
    const pad = this.pad(name);
    if (!pad) return;
    const hw = this.screen.width / 2 - pad.r, hh = this.screen.height / 2 - pad.r;
    pad.x = Math.max(-hw, Math.min(hw, x)); pad.y = Math.max(-hh, Math.min(hh, y));
    pad.node.setPosition(pad.x, pad.y, 0);
    const saved: Record<string, { x: number; y: number }> = {};
    for (const p of this.pads) saved[p.name] = { x: p.x, y: p.y };
    sys.localStorage.setItem(LAYOUT_KEY, JSON.stringify(saved));
  }
}
