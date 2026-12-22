// Cocos implementation of the skin module.
// Drawn faces are painted once on a small canvas per look and size and then shown as ordinary pictures;
// faces from the game's own pictures use the engine's nine-part sprites.

import { Color, ImageAsset, Label, Node, Sprite, SpriteFrame, Texture2D, UIOpacity, UITransform } from 'cc';
import type { Actor, TextDef } from '../api/core';
import type { Bar, Button, ButtonDef, ButtonStyle, Face, Skin, SkinStyle, TouchButtonStyle } from '../api/skin';
import { ActorImpl, applyText, registerModule, type Runtime } from './runtime';

type Rgba = [number, number, number, number];
type Look = 'normal' | 'pressed' | 'disabled';

function rgba(c: string | undefined, fallback: Rgba): Rgba {
  if (!c || !/^#([0-9a-f]{6}|[0-9a-f]{8})$/i.test(c)) return fallback;
  const n = (i: number) => parseInt(c.slice(i, i + 2), 16);
  return [n(1), n(3), n(5), c.length === 9 ? n(7) / 255 : 1];
}
const css = (c: Rgba) => `rgba(${Math.round(c[0])},${Math.round(c[1])},${Math.round(c[2])},${c[3].toFixed(3)})`;
/** Darker below 1, lighter above. */
const shade = (c: Rgba, f: number): Rgba => (f <= 1 ? [c[0] * f, c[1] * f, c[2] * f, c[3]] : [c[0] + (255 - c[0]) * (f - 1), c[1] + (255 - c[1]) * (f - 1), c[2] + (255 - c[2]) * (f - 1), c[3]]);
const grey = (c: Rgba): Rgba => { const g = (c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11) * 0.75 + 55; return [g, g, g, c[3]]; };

function round(c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  r = Math.max(0, Math.min(r, w / 2, h / 2));
  c.beginPath();
  c.moveTo(x + r, y); c.lineTo(x + w - r, y); c.arcTo(x + w, y, x + w, y + r, r);
  c.lineTo(x + w, y + h - r); c.arcTo(x + w, y + h, x + w - r, y + h, r);
  c.lineTo(x + r, y + h); c.arcTo(x, y + h, x, y + h - r, r);
  c.lineTo(x, y + r); c.arcTo(x, y, x + r, y, r);
  c.closePath();
}

interface Painted { frame: SpriteFrame; k: number }
const painted = new Map<string, Painted>();
let paintedPixels = 0;

/** Space kept round a face for its shadow, in pixels. */
function margin(f: Face): number {
  return f.shadow ? Math.ceil((f.shadow.blur ?? 0) * 1.5 + Math.abs(f.shadow.dy ?? 4)) + 2 : 2;
}

function paint(f: Face, w: number, h: number, look: Look, button: boolean): Painted {
  const key = JSON.stringify([f.color, f.color2, f.radius, f.border, f.edge, f.edgeColor, f.gloss, f.highlight, f.shadow, w, h, look, button]);
  const have = painted.get(key);
  if (have) return have;
  // Twice the pixels for sharp screens, unless the picture would get very large.
  const pad = margin(f);
  const k = (w + pad * 2) * (h + pad * 2) * 4 <= 1_400_000 ? 2 : 1;
  const canvas = document.createElement('canvas');
  canvas.width = Math.ceil((w + pad * 2) * k); canvas.height = Math.ceil((h + pad * 2) * k);
  const c = canvas.getContext('2d')!;
  c.scale(k, k); c.translate(pad, pad);

  const off = look === 'disabled';
  const tone = (x: Rgba) => (off ? grey(x) : look === 'pressed' ? shade(x, 0.92) : x);
  const top = tone(rgba(f.color, [79, 91, 213, 1]));
  const bottom = tone(f.color2 ? rgba(f.color2, top) : shade(rgba(f.color, [79, 91, 213, 1]), 0.84));
  const edge = Math.max(0, f.edge ?? (button ? 6 : 0));
  const lip = tone(f.edgeColor ? rgba(f.edgeColor, top) : shade(bottom, 0.62));
  const r = f.radius ?? 14;
  const sunk = look === 'pressed' && edge > 0;
  // The body leaves room for the edge below it; pressed, it sits down on the edge.
  const by = sunk ? edge : 0, bh = h - edge;

  if (f.shadow && !off) {
    c.save();
    c.shadowColor = css(rgba(f.shadow.color, [0, 0, 0, 0.3]));
    c.shadowBlur = (f.shadow.blur ?? 0) * k * (sunk ? 0.5 : 1);
    c.shadowOffsetY = (f.shadow.dy ?? 4) * k * (sunk ? 0.4 : 1);
    c.fillStyle = css(sunk || !edge ? bottom : lip);
    round(c, 0, by, w, h - by, r); c.fill();
    c.restore();
  }
  if (edge > 0 && !sunk) { c.fillStyle = css(lip); round(c, 0, 0, w, h, r); c.fill(); }
  const g = c.createLinearGradient(0, by, 0, by + bh);
  g.addColorStop(0, css(top)); g.addColorStop(1, css(bottom));
  c.fillStyle = g; round(c, 0, by, w, bh, r); c.fill();

  c.save();
  round(c, 0, by, w, bh, r); c.clip();
  const gloss = off ? 0 : f.gloss ?? (button ? 0.25 : 0);
  if (gloss > 0) {
    const s = c.createLinearGradient(0, by, 0, by + bh * 0.55);
    s.addColorStop(0, `rgba(255,255,255,${(gloss * 0.9).toFixed(3)})`); s.addColorStop(1, `rgba(255,255,255,${(gloss * 0.15).toFixed(3)})`);
    c.fillStyle = s;
    // A band with a curved lower rim, like light on something rounded.
    c.beginPath(); c.moveTo(0, by); c.lineTo(w, by); c.lineTo(w, by + bh * 0.42); c.quadraticCurveTo(w / 2, by + bh * 0.62, 0, by + bh * 0.42); c.closePath(); c.fill();
  }
  const bw = f.border?.width ?? 0;
  const light = off ? 0 : f.highlight ?? 0.5;
  if (light > 0) {
    c.strokeStyle = `rgba(255,255,255,${(light * 0.7).toFixed(3)})`; c.lineWidth = 2;
    round(c, bw + 1, by + bw + 1, w - bw * 2 - 2, bh * 2, Math.max(0, r - bw - 1)); c.stroke();
  }
  c.restore();
  if (f.border && bw > 0) {
    c.strokeStyle = css(tone(rgba(f.border.color, [255, 255, 255, 1]))); c.lineWidth = bw;
    round(c, bw / 2, by + bw / 2, w - bw, (sunk || !edge ? h - by : h) - bw, Math.max(0, r - bw / 2)); c.stroke();
    if (edge > 0 && !sunk) { round(c, bw / 2, bw / 2, w - bw, bh - bw, Math.max(0, r - bw / 2)); c.stroke(); }
  }

  const texture = new Texture2D();
  texture.image = new ImageAsset(canvas);
  const frame = new SpriteFrame();
  frame.texture = texture;
  const out = { frame, k };
  // Looks that change every frame (a bar being resized, say) must not fill the memory.
  paintedPixels += canvas.width * canvas.height;
  if (paintedPixels > 40_000_000) { painted.clear(); paintedPixels = canvas.width * canvas.height; }
  painted.set(key, out);
  return out;
}

const sliced = new Map<string, SpriteFrame>();

class FaceView {
  readonly node: Node;
  private sprite: Sprite;
  constructor(private rt: Runtime, parent: Node, private face: Face, private w: number, private h: number, private button: boolean, private images: { pressed?: string; disabled?: string } = {}) {
    this.node = new Node('face');
    this.node.layer = parent.layer;
    this.node.addComponent(UITransform);
    this.sprite = this.node.addComponent(Sprite);
    this.sprite.trim = false;
    parent.addChild(this.node);
    this.show('normal');
  }

  show(look: Look) {
    const f = this.face;
    const name = (look === 'pressed' && this.images.pressed) || (look === 'disabled' && this.images.disabled) || f.image;
    const picture = name ? this.rt.images[name] : undefined;
    if (!picture) {
      const p = paint(f, this.w, this.h, look, this.button);
      this.sprite.type = Sprite.Type.SIMPLE;
      this.sprite.sizeMode = Sprite.SizeMode.RAW;
      this.sprite.spriteFrame = p.frame;
      this.sprite.grayscale = false;
      this.sprite.color = Color.WHITE;
      this.node.setScale(1 / p.k, 1 / p.k, 1);
      return;
    }
    const inset = f.inset === undefined ? [0, 0, 0, 0] : typeof f.inset === 'number' ? [f.inset, f.inset, f.inset, f.inset] : f.inset;
    const key = name + '|' + inset.join(',');
    let frame = sliced.get(key);
    if (!frame || !frame.isValid) {
      frame = picture.clone();
      frame.insetLeft = inset[0]; frame.insetTop = inset[1]; frame.insetRight = inset[2]; frame.insetBottom = inset[3];
      sliced.set(key, frame);
    }
    // The corners keep their size; where the thing is smaller than its corners together, all of it shrinks evenly.
    let s = f.scale ?? 1;
    const fit = Math.min(1, this.w / s / Math.max(1, inset[0] + inset[2]), this.h / s / Math.max(1, inset[1] + inset[3]));
    s *= fit;
    this.sprite.type = Sprite.Type.SLICED;
    this.sprite.sizeMode = Sprite.SizeMode.CUSTOM;
    this.sprite.spriteFrame = frame;
    this.node.getComponent(UITransform)!.setContentSize(this.w / s, this.h / s);
    this.node.setScale(s, s, 1);
    // Without pictures of their own, a pressed button darkens and a disabled one turns grey.
    this.sprite.grayscale = look === 'disabled' && !this.images.disabled;
    this.sprite.color = look === 'pressed' && !this.images.pressed ? new Color(215, 215, 215, 255) : Color.WHITE;
  }
}

const DEFAULT: SkinStyle = {
  button: { color: '#6c7bf0', color2: '#4a56d0', radius: 16, edge: 6, gloss: 0.25, shadow: { color: '#00000050', dy: 4, blur: 8 }, text: { size: 26, color: '#ffffff', bold: true, shadow: { color: '#00000060', dy: -2 } } },
  panel: { color: '#262a3d', color2: '#1b1e2e', radius: 18, border: { color: '#ffffff22', width: 2 }, shadow: { color: '#00000070', dy: 8, blur: 16 } },
  bar: { back: { color: '#00000066', radius: 8 }, fill: { color: '#ffd84a', color2: '#ff9d2e', radius: 6, gloss: 0.35 }, padding: 3 },
};

class ButtonImpl implements Button {
  readonly actor: ActorImpl;
  private face: FaceView;
  private content: Node;
  private text: Node | null = null;
  private iconNode: Node | null = null;
  private _disabled = false;
  private _label = '';
  private sink: number;
  down = false;

  constructor(private rt: Runtime, readonly def: ButtonDef, readonly style: ButtonStyle, font: string | undefined) {
    this.actor = rt.spawn({ x: def.x, y: def.y, layer: def.layer ?? 100, tags: def.tags, shape: { kind: 'rect', width: def.width, height: def.height, color: '#00000000' } });
    this.face = new FaceView(rt, this.actor.node, style, def.width, def.height, true, { pressed: style.pressedImage, disabled: style.disabledImage });
    const edge = style.image ? 0 : Math.max(0, style.edge ?? 6);
    this.sink = (style.press ?? (edge > 0 ? 'sink' : 'shrink')) === 'sink' ? edge : 0;
    this.content = new Node('content');
    this.content.layer = this.actor.node.layer;
    this.content.addComponent(UITransform);
    this.actor.node.addChild(this.content);
    if (def.icon && rt.images[def.icon]) {
      const frame = rt.images[def.icon];
      this.iconNode = new Node('icon');
      this.iconNode.layer = this.content.layer;
      this.iconNode.addComponent(UITransform);
      const s = this.iconNode.addComponent(Sprite);
      s.sizeMode = Sprite.SizeMode.RAW; s.trim = false; s.spriteFrame = frame;
      const k = (def.iconSize ?? def.height * 0.55) / Math.max(1, frame.originalSize.height);
      this.iconNode.setScale(k, k, 1);
      this.content.addChild(this.iconNode);
    }
    if (def.label !== undefined) {
      this.text = new Node('label');
      this.text.layer = this.content.layer;
      this.text.addComponent(UITransform);
      this.content.addChild(this.text);
      const t: TextDef = { size: 26, color: '#ffffff', font, ...style.text, text: def.label };
      applyText(this.text.addComponent(Label), t);
      this._label = def.label;
    }
    this.layout();
    this.disabled = !!def.disabled;
    // Taking the tap keeps it from reaching anything underneath; the button itself answers when the finger lifts.
    this.actor.onTap(() => { if (!this._disabled) this.press(true); });
  }

  private layout() {
    const label = this.text?.getComponent(Label);
    label?.updateRenderData(true);
    const lw = this.text ? this.text.getComponent(UITransform)!.width : 0;
    const iw = this.iconNode ? this.iconNode.getComponent(UITransform)!.width * this.iconNode.scale.x : 0;
    const gap = lw && iw ? 10 : 0;
    const left = -(lw + iw + gap) / 2;
    this.iconNode?.setPosition(left + iw / 2, 0, 0);
    this.text?.setPosition(left + iw + gap + lw / 2, 0, 0);
    this.place();
  }

  /** The label sits in the middle of the body, which is above the lower edge until the button is pressed. */
  private place() {
    const edge = this.style.image ? 0 : Math.max(0, this.style.edge ?? 6);
    this.content.setPosition(0, this.down && this.sink ? -edge / 2 : edge / 2, 0);
  }

  press(on: boolean) {
    if (this.down === on) return;
    this.down = on;
    this.face.show(this._disabled ? 'disabled' : on ? 'pressed' : 'normal');
    const kind = this.style.press ?? (this.sink ? 'sink' : 'shrink');
    const s = on && kind === 'shrink' ? 0.95 : 1;
    this.actor.node.setScale(s, s, 1);
    this.place();
  }

  get label() { return this._label; }
  set label(v: string) {
    this._label = v;
    const l = this.text?.getComponent(Label);
    if (l) { l.string = v; this.layout(); }
  }
  get disabled() { return this._disabled; }
  set disabled(v: boolean) {
    this._disabled = v;
    if (v) this.down = false;
    this.face.show(v ? 'disabled' : 'normal');
    (this.content.getComponent(UIOpacity) ?? this.content.addComponent(UIOpacity)).opacity = v ? 140 : 255;
    this.place();
  }
  get visible() { return this.actor.visible; }
  set visible(v: boolean) { this.actor.visible = v; }
  remove() { this.actor.kill(); }
}

function create(rt: Runtime, given: SkinStyle | undefined): { api: Skin; frame(): void } {
  const style: SkinStyle = given ?? DEFAULT;
  const buttons: ButtonImpl[] = [];

  const buttonStyle = (s: string | ButtonStyle | undefined): ButtonStyle => {
    const base = style.button ?? DEFAULT.button!;
    const extra = typeof s === 'string' ? style.buttons?.[s] : s;
    if (typeof s === 'string' && !extra) console.warn(`[mw] the skin has no button kind "${s}"`);
    return extra ? { ...base, ...extra, text: { ...base.text, ...extra.text } } : base;
  };
  const panelStyle = (s: string | Face | undefined): Face => {
    const base = style.panel ?? DEFAULT.panel!;
    const extra = typeof s === 'string' ? style.panels?.[s] : s;
    return extra ? { ...base, ...extra } : base;
  };

  const api: Skin = {
    style,
    button(def) {
      const b = new ButtonImpl(rt, def, buttonStyle(def.style), style.font);
      buttons.push(b);
      return b;
    },
    panel(def): Actor {
      const a = rt.spawn({ x: def.x, y: def.y, layer: def.layer ?? 90, tags: def.tags, shape: { kind: 'rect', width: def.width, height: def.height, color: '#00000000' } });
      new FaceView(rt, a.node, panelStyle(def.style), def.width, def.height, false);
      return a;
    },
    bar(def): Bar {
      const b = style.bar ?? DEFAULT.bar!;
      const pad = b.padding ?? 3;
      const a = rt.spawn({ x: def.x, y: def.y, layer: def.layer ?? 95, shape: { kind: 'rect', width: def.width, height: def.height, color: '#00000000' } });
      new FaceView(rt, a.node, b.back ?? DEFAULT.bar!.back!, def.width, def.height, false);
      const fillFace: Face = { ...(b.fill ?? DEFAULT.bar!.fill!), ...(def.color ? { color: def.color, color2: undefined } : {}), shadow: undefined };
      const iw = Math.max(1, def.width - pad * 2), ih = Math.max(1, def.height - pad * 2);
      const fill = new FaceView(rt, a.node, { edge: 0, ...fillFace }, iw, ih, false);
      // The fill is the whole inner bar, shown from the left up to the value.
      const sprite = fill.node.getComponent(Sprite)!;
      if (sprite.type === Sprite.Type.SIMPLE) {
        sprite.type = Sprite.Type.FILLED;
        sprite.fillType = Sprite.FillType.HORIZONTAL;
        sprite.fillStart = 0;
      }
      let value = 0;
      const full = fill.node.getComponent(UITransform)!.width;
      const set = (v: number) => {
        value = Math.max(0, Math.min(1, v));
        if (sprite.type === Sprite.Type.FILLED) {
          // The picture has a small margin round the bar; the cut is counted inside it.
          const k = fill.node.scale.x, m = (full * k - iw) / 2;
          sprite.fillRange = (m + iw * value) / (full * k);
        } else {
          fill.node.active = value > 0;
          const tr = fill.node.getComponent(UITransform)!, s = fill.node.scale.x;
          tr.setContentSize(Math.max(1, (iw * value) / s), tr.height);
          fill.node.setPosition(-iw / 2 + (iw * value) / 2, 0, 0);
        }
      };
      set(def.value);
      return { actor: a, get value() { return value; }, set value(v: number) { set(v); }, remove() { a.kill(); } };
    },
  };

  // The engine's own dialog (ctx.ui.dialog) and screen buttons (ctx.ui.button) wear this skin too:
  // the panel, the first dialog button as 'primary' where the set has one, the others ordinary.
  rt.look = {
    font: style.font,
    panel(n, w, h) { new FaceView(rt, n, panelStyle(style.panels?.dialog ? 'dialog' : undefined), w, h, false); },
    button(n, text, w, h, primary) {
      const bs = buttonStyle(primary && style.buttons?.primary ? 'primary' : undefined);
      new FaceView(rt, n, bs, w, h, true, { pressed: bs.pressedImage, disabled: bs.disabledImage });
      const label = new Node('label');
      label.layer = n.layer;
      label.addComponent(UITransform);
      n.addChild(label);
      const edge = bs.image ? 0 : Math.max(0, bs.edge ?? 6);
      label.setPosition(0, edge / 2, 0);
      applyText(label.addComponent(Label), { size: 26, color: '#ffffff', font: style.font, ...bs.text, text });
    },
  };
  rt.dialogText = { title: style.dialog?.title, text: style.dialog?.text };

  // The touch controls wear it as well: round buttons from the ordinary button, the stick's knob too.
  const touch = style.controls ?? {};
  const lang = typeof navigator !== 'undefined' ? navigator.language.slice(0, 2) : 'en';
  rt.controls.dress({
    alpha: touch.alpha ?? 0.9,
    base(n, r) {
      const d = r * 2;
      new FaceView(rt, n, { color: '#00000059', color2: '#00000073', border: { color: '#ffffff40', width: 3 }, gloss: 0, highlight: 0, edge: 0, ...touch.stick?.base, radius: r }, d, d, false);
    },
    knob(n, r) {
      const d = r * 2, b = buttonStyle(undefined);
      new FaceView(rt, n, { color: b.color, color2: b.color2, border: b.border, gloss: b.gloss, shadow: { color: '#00000060', dy: 3, blur: 6 }, edge: 0, ...touch.stick?.knob, radius: r }, d, d, false);
    },
    button(n, name, label, r) {
      const d = r * 2;
      const bs: TouchButtonStyle = { ...buttonStyle(undefined), ...touch.button, ...touch.buttons?.[name], radius: r };
      const face = new FaceView(rt, n, bs, d, d, true, { pressed: bs.pressedImage });
      const edge = bs.image ? 0 : Math.max(0, bs.edge ?? 6);
      const sink = (bs.press ?? (edge > 0 ? 'sink' : 'shrink')) === 'sink' ? edge : 0;
      const content = new Node('content');
      content.layer = n.layer;
      content.addComponent(UITransform);
      content.setPosition(0, edge / 2, 0);
      n.addChild(content);
      const picture = bs.icon ? rt.images[bs.icon] : undefined;
      if (picture) {
        const sprite = content.addComponent(Sprite);
        sprite.sizeMode = Sprite.SizeMode.CUSTOM;
        sprite.spriteFrame = picture;
        const h = bs.iconSize ?? d * 0.55;
        content.getComponent(UITransform)!.setContentSize((h * picture.originalSize.width) / picture.originalSize.height, h);
      } else {
        const words = bs.label === undefined ? label : typeof bs.label === 'string' ? bs.label : bs.label[lang] ?? bs.label.en ?? Object.values(bs.label)[0] ?? label;
        // A long word is made smaller so that it stays inside the circle.
        const size = Math.min(bs.text?.size ?? 26, (d * 0.8) / Math.max(1, [...words].reduce((w, c) => w + (c.charCodeAt(0) > 0x2e7f ? 1 : 0.58), 0)));
        applyText(content.addComponent(Label), { color: '#ffffff', font: style.font, ...bs.text, size, text: words });
      }
      return (down) => {
        face.show(down ? 'pressed' : 'normal');
        content.setPosition(0, edge / 2 - (down ? sink : 0), 0);
        if (!sink && bs.press !== 'none') n.setScale(down ? 0.94 : 1, down ? 0.94 : 1, 1);
      };
    },
  });

  return {
    api,
    // Runs every frame, also while the game's clock stands still, so buttons of a pause screen still answer.
    frame() {
      const p = rt.ctx.input.pointer;
      for (let i = buttons.length - 1; i >= 0; i--) {
        const b = buttons[i];
        if (!b.actor.alive) { buttons.splice(i, 1); continue; }
        if (!b.down || p.down) continue;
        b.press(false);
        if (b.disabled || !b.actor.visible || !b.actor.contains(p.x, p.y)) continue;
        if (b.style.sound) rt.ctx.audio.play(b.style.sound);
        b.def.onTap();
      }
    },
  };
}

registerModule('skin', (rt, opts) => create(rt, opts as SkinStyle | undefined));
