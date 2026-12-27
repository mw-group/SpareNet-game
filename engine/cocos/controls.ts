// On-screen touch controls: one virtual stick per stick action, one round button per button action.
// Shown on touch devices only. The player can drag each one to where it suits them (the page around
// the game switches that mode on); the layout is saved on the device per game. The game never sees any of it.

import { Graphics, Label, Node, UIOpacity, UITransform, sys } from 'cc';
import type { GameDef, Vec2 } from '../api/core';
import { GAME_ID } from './gameid';
import { applyText, parseColor } from './runtime';

/** How a skin dresses the controls. Each function fills a node whose middle is the control's middle. */
export interface PadLook {
  base(n: Node, r: number): void;
  knob(n: Node, r: number): void;
  /** Returns what to call when the button goes down or up. */
  button(n: Node, name: string, label: string, r: number): (down: boolean) => void;
  alpha: number;
}

interface Pad {
  label: string; press?: (down: boolean) => void;
  /** Its picture is not the current look's yet. */
  stale: boolean;
  name: string; kind: 'stick' | 'button'; x: number; y: number; r: number; node: Node; knob?: Node;
  /** Where the pad sits when the player has not moved it. */
  home: Vec2;
  /** False while the current scene does not use this control. */
  shown: boolean;
  touch: number | null; value: Vec2; down: boolean; pressed: boolean; released: boolean; letGo: boolean;
  /** Its place on the design screen. It cannot be found again from where it lies: one just below the middle may come up above it. */
  own: Vec2;
}

const LAYOUT_KEY = 'mw.controls.' + GAME_ID;

export class Controls {
  /** True on devices with a touch screen. Without one the controls exist but stay hidden. */
  readonly enabled: boolean;
  /** True while the player is arranging the controls. */
  editing = false;
  private pads: Pad[] = [];
  private drag: { pad: Pad; touch: number; dx: number; dy: number } | null = null;
  private hint: Node | null = null;

  constructor(private root: Node, def: GameDef, private screen: { width: number; height: number }) {
    const forced = (globalThis as { __mwTouch?: boolean }).__mwTouch;
    this.enabled = forced ?? (sys.isMobile || (typeof navigator !== 'undefined' && navigator.maxTouchPoints > 0));
    let saved: Record<string, { x: number; y: number }> = {};
    try { saved = JSON.parse(sys.localStorage.getItem(LAYOUT_KEY) || '{}'); } catch { /* keep defaults */ }
    const { width: w, height: h } = screen;
    let sticks = 0, buttons = 0;
    for (const name of Object.keys(def.actions)) {
      const a = def.actions[name];
      // Only the first player has a place on a touch screen.
      if ((a.player ?? 1) !== 1) continue;
      const r = a.kind === 'stick' ? 84 : 52;
      // Defaults: sticks from the bottom-left corner, buttons from the bottom-right corner going left and up.
      const home = a.kind === 'stick'
        ? { x: -w / 2 + 130 + sticks++ * 200, y: -h / 2 + 130 }
        : { x: w / 2 - 90 - (buttons % 2) * 124, y: -h / 2 + 100 + Math.floor(buttons / 2) * 124 };
      if (a.kind === 'button') buttons++;
      const pos = saved[name] ?? home;
      this.pads.push(this.build(name, a.kind, pos.x, pos.y, r, a.label, home));
    }
    this.refresh();
  }

  /**
   * How far the usable picture reaches beyond the design screen on each side (below zero where a notch takes some
   * of it). A pad keeps its distance to the nearer side edge and to the nearer of top and bottom, so on a longer
   * screen the pads stay in the corners under the thumbs. Saved places are kept as places on the design screen.
   */
  private room = { left: 0, right: 0, bottom: 0, top: 0 };
  fit(room: { left: number; right: number; bottom: number; top: number }): void {
    const r = this.room;
    if (r.left === room.left && r.right === room.right && r.bottom === room.bottom && r.top === room.top) return;
    this.room = { ...room };
    this.lay();
  }
  /**
   * Every pad where it belongs on this screen. Where the screen takes room at the lower edge only, the pads below the
   * middle come up and those above it stay: the two rows beside the middle can then lie on each other. Only where two
   * pads on screen really do, and do not in their own places, the upper ones of that side go up until the rows are as
   * far apart as they were made, or as far as the screen lets them. In every other case nothing is moved.
   */
  private lay(): void {
    for (const side of [-1, 1]) {
      const all = this.pads.filter((p) => (p.own.x < 0 ? -1 : 1) === side).map((p) => ({ p, ...this.shown(p.own.x, p.own.y) }));
      const high = all.filter((q) => q.p.own.y >= 0), seen = high.filter((q) => q.p.shown);
      let need = 0;
      for (const a of all) if (a.p.shown && a.p.own.y < 0) for (const b of seen) {
        const touching = a.p.r + b.p.r, apart = b.p.own.y - a.p.own.y;
        if (Math.hypot(a.x - b.x, a.y - b.y) < touching && Math.hypot(a.p.own.x - b.p.own.x, apart) >= touching) need = Math.max(need, apart - (b.y - a.y));
      }
      const free = Math.min(...seen.map((q) => this.screen.height / 2 + this.room.top - q.y - q.p.r)), lift = need ? Math.max(0, Math.min(need, free)) : 0;
      for (const q of all) { const y = q.p.own.y >= 0 ? q.y + lift : q.y; if (q.p.x === q.x && q.p.y === y) continue; q.p.x = q.x; q.p.y = y; q.p.node.setPosition(q.x, y, 0); }
    }
  }
  private shown(x: number, y: number): Vec2 { return { x: x < 0 ? x - this.room.left : x + this.room.right, y: y < 0 ? y - this.room.bottom : y + this.room.top }; }
  private designed(x: number, y: number): Vec2 { return { x: x < 0 ? Math.min(-0.001, x + this.room.left) : Math.max(0, x - this.room.right), y: y < 0 ? Math.min(-0.001, y + this.room.bottom) : Math.max(0, y - this.room.top) }; }

  private build(name: string, kind: 'stick' | 'button', x: number, y: number, r: number, label: string, home: Vec2): Pad {
    const node = new Node('pad-' + name);
    node.layer = this.root.layer;
    node.addComponent(UITransform).setContentSize(r * 2, r * 2);
    node.setPosition(x, y, 0);
    node.addComponent(UIOpacity);
    this.root.addChild(node);
    // Its picture is made when it first comes on screen: see refresh().
    const pad: Pad = { name, label, kind, x, y, r, node, home, shown: true, touch: null, value: { x: 0, y: 0 }, down: false, pressed: false, released: false, letGo: false, stale: true, own: { x, y } };
    return pad;
  }

  /** Make the picture of one control: the plain grey one, or the skin's. */
  private draw(pad: Pad, look: PadLook | null) {
    const { node, r } = pad;
    node.destroyAllChildren();
    node.getComponent(UIOpacity)!.opacity = look ? Math.round(255 * look.alpha) : 255;
    pad.press = undefined;
    pad.knob = undefined;
    const part = (name: string) => {
      const n = new Node(name);
      n.layer = node.layer;
      n.addComponent(UITransform);
      node.addChild(n);
      return n;
    };
    if (look) {
      if (pad.kind === 'stick') { look.base(part('base'), r); pad.knob = part('knob'); look.knob(pad.knob, r * 0.42); }
      else pad.press = look.button(part('face'), pad.name, pad.label, r);
      return;
    }
    const g = part('plain').addComponent(Graphics);
    g.fillColor = parseColor('#ffffff26');
    g.strokeColor = parseColor('#ffffff66');
    g.lineWidth = 3;
    g.circle(0, 0, r); g.fill(); g.stroke();
    if (pad.kind === 'stick') {
      pad.knob = part('knob');
      const kg = pad.knob.addComponent(Graphics);
      kg.fillColor = parseColor('#ffffff80');
      kg.circle(0, 0, r * 0.42); kg.fill();
    } else applyText(part('label').addComponent(Label), { text: pad.label, size: 22, color: '#ffffffcc' });
  }

  /** Dress every control in a skin's look, or back in the plain one with null. */
  dress(look: PadLook | null): void {
    if (look === this.look) return;
    this.look = look;
    for (const p of this.pads) { this.let(p); p.stale = true; }
    this.refresh();
  }
  private look: PadLook | null = null;

  /** A pad is on screen when the device has touch and the scene uses it, and always while arranging. */
  private refresh() {
    for (const p of this.pads) {
      p.node.active = this.editing || (this.enabled && p.shown);
      // A picture is drawn only for a control that is on screen. Drawn on a hidden one (every control on a
      // computer without touch) and thrown away at the next scene, its labels were never given back by the
      // base engine, and each change of scene left a little more to send to the graphics card in every frame.
      if (p.node.active && p.stale) { p.stale = false; this.draw(p, this.look); }
    }
  }

  private let(pad: Pad, tell = false) {
    if (pad.down) { pad.press?.(false); if (tell && pad.kind === 'button') pad.letGo = true; }
    pad.touch = null; pad.down = false; pad.value = { x: 0, y: 0 };
    pad.knob?.setPosition(0, 0, 0);
  }

  /**
   * Choose the controls of the current scene: all of them, none, or the named actions. With `tell` (a change
   * in the middle of a scene) a button that was held counts as released in the next frame, so that the game
   * hears of it wherever in its frame it asks; a new scene starts without such news.
   */
  show(which: 'all' | 'none' | string[], tell = false): void {
    for (const p of this.pads) {
      p.shown = which === 'all' || (which !== 'none' && which.includes(p.name));
      // A finger still resting on a control that goes away must not keep it pressed.
      if (!p.shown) this.let(p, tell);
    }
    // With none on screen the last places stay, so that nothing jumps when they come back.
    if (!this.editing && this.pads.some((p) => p.shown)) this.lay();
    this.refresh();
  }

  /** Each returns true when the touch belongs to a control, so the game does not see it as a pointer. */
  touchStart(id: number, p: Vec2): boolean {
    if (this.editing) {
      if (!this.drag) {
        // The nearest pad under the finger is picked up.
        const pad = this.pads.filter((q) => Math.hypot(p.x - q.x, p.y - q.y) <= q.r * 1.35).sort((a, b) => Math.hypot(p.x - a.x, p.y - a.y) - Math.hypot(p.x - b.x, p.y - b.y))[0];
        if (pad) this.drag = { pad, touch: id, dx: pad.x - p.x, dy: pad.y - p.y };
      }
      return true;
    }
    if (!this.enabled) return false;
    // A little slack around the drawn circle makes the controls easier to hit. Where the slack of two overlaps, the nearer one is meant.
    const far = (q: Pad): number => Math.hypot(p.x - q.x, p.y - q.y) / q.r;
    const pad = this.pads.filter((q) => q.shown && q.touch === null && far(q) <= 1.35).sort((a, b) => far(a) - far(b))[0];
    if (!pad) return false;
    pad.touch = id;
    if (pad.kind === 'button') { pad.down = true; pad.pressed = true; pad.press?.(true); }
    else this.moveStick(pad, p);
    return true;
  }

  touchMove(id: number, p: Vec2): boolean {
    if (this.editing) {
      if (this.drag?.touch === id) this.move(this.drag.pad, p.x + this.drag.dx, p.y + this.drag.dy);
      return true;
    }
    const pad = this.pads.find((q) => q.touch === id);
    if (!pad) return false;
    if (pad.kind === 'stick') this.moveStick(pad, p);
    return true;
  }

  touchEnd(id: number): boolean {
    if (this.editing) {
      if (this.drag?.touch === id) { this.drag = null; this.store(); }
      return true;
    }
    const pad = this.pads.find((q) => q.touch === id);
    if (!pad) return false;
    pad.touch = null;
    if (pad.kind === 'button') { pad.down = false; pad.released = true; pad.press?.(false); }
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
    for (const p of this.pads) { p.pressed = false; p.released = p.letGo; p.letGo = false; }
  }

  // ───── arranging ─────

  /** Current layout, for the page around the game and for tests. */
  layout(): Record<string, { x: number; y: number; r: number; kind: string; visible: boolean }> {
    const out: Record<string, { x: number; y: number; r: number; kind: string; visible: boolean }> = {};
    for (const p of this.pads) out[p.name] = { x: p.x, y: p.y, r: p.r, kind: p.kind, visible: p.node.active };
    return out;
  }

  /** Put a pad somewhere inside the screen. */
  private move(pad: Pad, x: number, y: number) {
    const hw = this.screen.width / 2 - pad.r, hh = this.screen.height / 2 - pad.r, m = this.room;
    pad.x = Math.max(-hw - m.left, Math.min(hw + m.right, x)); pad.y = Math.max(-hh - m.bottom, Math.min(hh + m.top, y));
    pad.own = this.designed(pad.x, pad.y);
    pad.node.setPosition(pad.x, pad.y, 0);
  }

  private store() {
    const saved: Record<string, { x: number; y: number }> = {};
    for (const p of this.pads) saved[p.name] = { x: Math.round(p.own.x), y: Math.round(p.own.y) };
    sys.localStorage.setItem(LAYOUT_KEY, JSON.stringify(saved));
  }

  /** Move one control and remember it on this device. */
  place(name: string, x: number, y: number): void {
    const pad = this.pad(name);
    if (!pad) return;
    this.move(pad, x, y);
    this.store();
  }

  /** Switch arranging on or off. While it is on every control shows and can be dragged; none of them acts. */
  edit(on: boolean): void {
    this.editing = on;
    this.drag = null;
    for (const p of this.pads) this.let(p);
    if (on && !this.hint && this.pads.length === 0) {
      // A game without actions has nothing to arrange; say so instead of showing an empty screen.
      this.hint = new Node('hint');
      this.hint.layer = this.root.layer;
      this.hint.addComponent(UITransform);
      applyText(this.hint.addComponent(Label), { text: '—', size: 28, color: '#ffffff99' });
      this.root.addChild(this.hint);
    }
    if (this.hint) this.hint.active = on;
    this.refresh();
  }

  /** Put every control back where it was made, and forget the saved layout. */
  reset(): void {
    for (const p of this.pads) { const s = this.shown(p.home.x, p.home.y); this.move(p, s.x, s.y); if (p.x === s.x && p.y === s.y) p.own = { ...p.home }; }
    this.lay();
    sys.localStorage.removeItem(LAYOUT_KEY);
  }
}
