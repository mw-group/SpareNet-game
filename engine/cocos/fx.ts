// Cocos implementation of the effects module.
// Each particle is a reused sprite node; all glowing particles share one material so they are drawn together.

import { Color, ImageAsset, builtinResMgr, Material, Node, Sprite, SpriteFrame, Texture2D, UITransform, gfx } from 'cc';
import type { Actor } from '../api/core';
import { EFFECTS, type Effect, type EffectName, type Emitter, type EmitterOpts, type Fx, type FxOpts, type Look, type ParticleDef, type Tune } from '../api/fx';
import { ActorImpl, parseColor, registerModule, type Runtime } from './runtime';

const RAD = Math.PI / 180;
const BOX = 64;

// ───── built-in shapes, drawn once ─────

type Draw = (c: CanvasRenderingContext2D, s: number) => void;

const DRAW: Record<Look, Draw> = {
  soft(c, s) {
    const g = c.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.25, 'rgba(255,255,255,0.75)'); g.addColorStop(0.6, 'rgba(255,255,255,0.2)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.fillRect(0, 0, s, s);
  },
  dot(c, s) {
    const g = c.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.82, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.fillRect(0, 0, s, s);
  },
  // A streak lying along x, bright in the middle.
  spark(c, s) {
    c.translate(s / 2, s / 2); c.scale(1, 0.26);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, s / 2);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.3, 'rgba(255,255,255,0.85)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.fillRect(-s / 2, -s / 2 / 0.26, s, s / 0.26);
  },
  // A few soft blobs, so a puff is not a perfect circle.
  smoke(c, s) {
    const blobs = [[0.5, 0.52, 0.34], [0.34, 0.42, 0.24], [0.66, 0.4, 0.25], [0.42, 0.66, 0.23], [0.64, 0.63, 0.24]];
    for (const [x, y, r] of blobs) {
      const g = c.createRadialGradient(x * s, y * s, 0, x * s, y * s, r * s);
      g.addColorStop(0, 'rgba(255,255,255,0.6)'); g.addColorStop(0.55, 'rgba(255,255,255,0.3)'); g.addColorStop(1, 'rgba(255,255,255,0)');
      c.fillStyle = g; c.fillRect(0, 0, s, s);
    }
  },
  // Four points with a soft halo.
  star(c, s) {
    DRAW.soft(c, s);
    c.globalAlpha = 1; c.fillStyle = '#fff'; c.translate(s / 2, s / 2);
    c.beginPath();
    for (let i = 0; i < 8; i++) { const r = i % 2 ? s * 0.09 : s * 0.48, a = (i * Math.PI) / 4; c.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
    c.closePath(); c.fill();
  },
  ring(c, s) {
    const g = c.createRadialGradient(s / 2, s / 2, s * 0.3, s / 2, s / 2, s / 2);
    g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.62, 'rgba(255,255,255,0.35)'); g.addColorStop(0.82, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.fillRect(0, 0, s, s);
  },
  shard(c, s) {
    c.fillStyle = '#fff'; c.beginPath(); c.moveTo(s * 0.5, s * 0.06); c.lineTo(s * 0.9, s * 0.8); c.lineTo(s * 0.14, s * 0.92); c.closePath(); c.fill();
  },
  leaf(c, s) {
    c.fillStyle = '#fff'; c.beginPath(); c.moveTo(s * 0.04, s * 0.5);
    c.quadraticCurveTo(s * 0.5, s * 0.08, s * 0.96, s * 0.5); c.quadraticCurveTo(s * 0.5, s * 0.92, s * 0.04, s * 0.5); c.fill();
    c.globalCompositeOperation = 'destination-out'; c.strokeStyle = 'rgba(0,0,0,0.35)'; c.lineWidth = s * 0.03;
    c.beginPath(); c.moveTo(s * 0.1, s * 0.5); c.lineTo(s * 0.9, s * 0.5); c.stroke();
  },
  // A drop lying along x, round in front and thin behind.
  drop(c, s) {
    c.fillStyle = '#fff'; c.beginPath(); c.moveTo(s * 0.04, s * 0.5);
    c.quadraticCurveTo(s * 0.6, s * 0.22, s * 0.8, s * 0.34); c.arc(s * 0.78, s * 0.5, s * 0.16, -Math.PI / 2, Math.PI / 2); c.quadraticCurveTo(s * 0.6, s * 0.78, s * 0.04, s * 0.5); c.fill();
  },
  paper(c, s) {
    c.fillStyle = '#fff'; c.fillRect(s * 0.14, s * 0.3, s * 0.72, s * 0.4);
    c.fillStyle = 'rgba(255,255,255,0.7)'; c.fillRect(s * 0.14, s * 0.3, s * 0.72, s * 0.12);
  },
};

const frames: Partial<Record<Look, SpriteFrame>> = {};
function builtIn(look: Look): SpriteFrame {
  const have = frames[look];
  if (have) return have;
  // The ring is shown large, so it gets more pixels.
  const s = look === 'ring' ? 256 : look === 'smoke' ? 128 : BOX;
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = s;
  DRAW[look](canvas.getContext('2d')!, s);
  const texture = new Texture2D();
  texture.image = new ImageAsset(canvas);
  const frame = new SpriteFrame();
  frame.texture = texture;
  frames[look] = frame;
  return frame;
}

let glowMaterial: Material | null = null;
function glow(): Material {
  if (!glowMaterial) {
    // A copy of the engine's own sprite material with one change: light is added, not laid over.
    glowMaterial = new Material();
    glowMaterial.copy(builtinResMgr.get<Material>('ui-sprite-material'));
    glowMaterial.overridePipelineStates({ blendState: { targets: [{ blend: true, blendSrc: gfx.BlendFactor.SRC_ALPHA, blendDst: gfx.BlendFactor.ONE, blendSrcAlpha: gfx.BlendFactor.ZERO, blendDstAlpha: gfx.BlendFactor.ONE }] } });
  }
  return glowMaterial;
}

// ───── particle kinds, prepared once per use ─────

type Rgba = [number, number, number, number];
const pair = (v: number | [number, number] | undefined, a: number, b: number): [number, number] => (v === undefined ? [a, b] : typeof v === 'number' ? [v, v] : v);

interface Kind {
  frame: SpriteFrame;
  /** Pixels of the picture's longer side, to turn a size in pixels into a scale. */
  box: number;
  glow: boolean;
  count: [number, number];
  life: [number, number];
  speed: [number, number];
  angle: number; spread: number; area: number; gravity: number; drag: number;
  size: [number, number]; sizeVary: number; out: boolean;
  colors: Rgba[]; pick: boolean; alpha: number[];
  spin: [number, number]; face: 'random' | 'flight' | 'none';
  delay: number;
}

const isWhite = (c: Rgba) => c[0] > 250 && c[1] > 250 && c[2] > 250;

function prepare(rt: Runtime, d: ParticleDef, tune: Tune | undefined): Kind {
  const k = tune?.scale ?? 1;
  const own = d.image ? rt.images[d.image] : undefined;
  const frame = own ?? builtIn(d.look ?? 'soft');
  const toRgba = (c: string): Rgba => { const p = parseColor(c); return [p.r, p.g, p.b, p.a]; };
  let colors = (d.color === undefined ? ['#ffffff'] : typeof d.color === 'string' ? [d.color] : d.color).map(toRgba);
  // A new colour replaces the effect's own, but a pure white flash stays white so the effect keeps its light.
  if (tune?.color !== undefined && !(colors.length === 1 && isWhite(colors[0]))) {
    const given = (typeof tune.color === 'string' ? [tune.color] : tune.color).map(toRgba);
    colors = given.length > 1 || colors.length === 1 || d.pickColor ? given : [colors.every(isWhite) ? given[0] : [255, 255, 255, 255], given[0]];
  }
  const spin = pair(d.spin, 0, 0);
  const size = pair(d.size, 24, 0), speed = pair(d.speed, 0, 0), count = pair(d.count, 12, 12);
  const amount = tune?.amount ?? 1;
  return {
    frame, box: Math.max(frame.originalSize.width, frame.originalSize.height) || BOX, glow: tune?.glow ?? !!d.glow,
    count: [Math.max(1, Math.round(count[0] * amount)), Math.max(1, Math.round(count[1] * amount))],
    life: pair(d.life, 0.4, 0.8), speed: [speed[0] * k, speed[1] * k],
    angle: (d.angle ?? 90) + (tune?.angle ?? 0), spread: d.spread ?? 360, area: (d.area ?? 0) * k,
    gravity: (d.gravity ?? 0) * k, drag: d.drag ?? 0,
    size: [size[0] * k, size[1] * k], sizeVary: d.sizeVary ?? 0.3, out: d.grow === 'out',
    colors, pick: !!d.pickColor, alpha: d.alpha && d.alpha.length ? d.alpha : [1, 1, 0],
    spin, face: d.face ?? (spin[0] || spin[1] ? 'random' : 'none'), delay: d.delay ?? 0,
  };
}

interface Particle {
  node: Node; sprite: Sprite; kind: Kind;
  x: number; y: number; vx: number; vy: number;
  age: number; life: number; vary: number; turn: number; spin: number;
  /** Index of the particle's own colour when the kind picks one, else -1. */
  own: number;
}

/** Value at `t` (0 to 1) on evenly spaced stops. */
function along(stops: number[], t: number): number {
  if (stops.length === 1) return stops[0];
  const f = Math.min(0.9999, Math.max(0, t)) * (stops.length - 1), i = Math.floor(f);
  return stops[i] + (stops[i + 1] - stops[i]) * (f - i);
}

class Layer {
  readonly host: ActorImpl;
  free: Particle[] = [];
  constructor(rt: Runtime, layer: number) { this.host = rt.spawn({ x: 0, y: 0, layer }); }
}

class EmitterImpl implements Emitter {
  on = true;
  dead = false;
  left: number[];
  constructor(public kinds: Kind[], public x: number, public y: number, public rate: number, public layer: number, public follow: Actor | null, public dx: number, public dy: number) {
    this.left = kinds.map(() => 0);
  }
  stop() { this.dead = true; }
}

function create(rt: Runtime, opts: FxOpts | undefined): { api: Fx; update(dt: number): void } {
  const limit = Math.max(1, opts?.limit ?? 500);
  const baseLayer = opts?.layer ?? 50;
  const layers = new Map<number, Layer>();
  let live: Particle[] = [];
  let emitters: EmitterImpl[] = [];
  let waiting: { at: number; kind: Kind; x: number; y: number; layer: number }[] = [];
  let clock = 0;
  const tint = new Color();
  const rnd = (a: number, b: number) => a + Math.random() * (b - a);

  const layerOf = (n: number) => {
    let l = layers.get(n);
    if (!l || !l.host.alive) { l = new Layer(rt, n); layers.set(n, l); }
    return l;
  };

  const kindsOf = (effect: Effect, tune?: Tune): Kind[] => {
    const defs = typeof effect === 'string' ? EFFECTS[effect] : Array.isArray(effect) ? effect : [effect];
    if (!defs) throw new Error(`There is no effect "${String(effect)}"`);
    return defs.map((d) => prepare(rt, d, tune));
  };

  const retire = (p: Particle, l: Layer) => { p.node.active = false; l.free.push(p); };

  const paint = (p: Particle) => {
    const k = p.kind, t = p.age / p.life;
    const e = k.out ? 1 - (1 - t) * (1 - t) : t;
    const size = Math.max(0, (k.size[0] + (k.size[1] - k.size[0]) * e) * p.vary);
    const s = size / k.box;
    p.node.setPosition(p.x, p.y, 0);
    p.node.setScale(s, s, 1);
    p.node.angle = p.turn;
    let c: Rgba, c2: Rgba, f = 0;
    if (p.own >= 0 || k.colors.length === 1) { c = c2 = k.colors[Math.max(0, p.own)]; }
    else { const u = Math.min(0.9999, t) * (k.colors.length - 1), i = Math.floor(u); c = k.colors[i]; c2 = k.colors[i + 1]; f = u - i; }
    const a = along(k.alpha, t);
    tint.set(c[0] + (c2[0] - c[0]) * f, c[1] + (c2[1] - c[1]) * f, c[2] + (c2[2] - c[2]) * f, Math.max(0, Math.min(255, (c[3] + (c2[3] - c[3]) * f) * a)));
    p.sprite.color = tint;
  };

  const one = (k: Kind, x: number, y: number, layer: number) => {
    const l = layerOf(layer);
    if (live.length >= limit) { const old = live.shift()!; retire(old, layerOf((old.node as Node & { fxLayer?: number }).fxLayer ?? layer)); }
    let p = l.free.pop();
    if (!p) {
      const node = new Node('p');
      node.layer = l.host.node.layer;
      node.addComponent(UITransform);
      const sprite = node.addComponent(Sprite);
      sprite.sizeMode = Sprite.SizeMode.RAW;
      sprite.trim = false;
      l.host.node.addChild(node);
      (node as Node & { fxLayer?: number }).fxLayer = layer;
      p = { node, sprite, kind: k, x: 0, y: 0, vx: 0, vy: 0, age: 0, life: 1, vary: 1, turn: 0, spin: 0, own: -1 };
    }
    p.kind = k;
    if (p.sprite.spriteFrame !== k.frame) p.sprite.spriteFrame = k.frame;
    const mat = k.glow ? glow() : null;
    if (p.sprite.customMaterial !== mat) p.sprite.customMaterial = mat;
    const dir = (k.angle + rnd(-k.spread / 2, k.spread / 2)) * RAD, v = rnd(k.speed[0], k.speed[1]);
    const far = k.area ? Math.sqrt(Math.random()) * k.area : 0, where = Math.random() * Math.PI * 2;
    p.x = x + Math.cos(where) * far; p.y = y + Math.sin(where) * far;
    p.vx = Math.cos(dir) * v; p.vy = Math.sin(dir) * v;
    p.age = 0; p.life = Math.max(0.01, rnd(k.life[0], k.life[1]));
    p.vary = 1 + rnd(-k.sizeVary, k.sizeVary);
    p.turn = k.face === 'random' ? Math.random() * 360 : k.face === 'flight' ? dir / RAD : 0;
    p.spin = rnd(k.spin[0], k.spin[1]) * (Math.random() < 0.5 ? -1 : 1);
    p.own = k.pick ? Math.floor(Math.random() * k.colors.length) : -1;
    p.node.active = true;
    // Newest on top, as the eye expects of sparks over smoke.
    p.node.setSiblingIndex(l.host.node.children.length - 1);
    paint(p);
    live.push(p);
  };

  const burstKind = (k: Kind, x: number, y: number, layer: number) => {
    const n = Math.round(rnd(k.count[0], k.count[1]));
    for (let i = 0; i < n; i++) one(k, x, y, layer);
  };

  const api: Fx = {
    burst(effect, x, y, tune) {
      const layer = tune?.layer ?? baseLayer;
      for (const k of kindsOf(effect, tune)) {
        if (k.delay > 0) waiting.push({ at: clock + k.delay, kind: k, x, y, layer });
        else burstKind(k, x, y, layer);
      }
    },
    emitter(effect, o: EmitterOpts) {
      const e = new EmitterImpl(kindsOf(effect, o), o.x ?? 0, o.y ?? 0, o.rate ?? 30, o.layer ?? baseLayer, o.follow ?? null, o.dx ?? 0, o.dy ?? 0);
      if (e.follow) { e.x = e.follow.x + e.dx; e.y = e.follow.y + e.dy; }
      emitters.push(e);
      return e;
    },
    trail(actor, tune) {
      return api.emitter(tune?.effect ?? 'trail', { ...tune, follow: actor, rate: tune?.rate ?? 70, layer: tune?.layer ?? actor.layer - 1 });
    },
    preset(name: EffectName) { return EFFECTS[name].map((d) => ({ ...d })); },
    get count() { return live.length; },
    clear() {
      for (const p of live) retire(p, layerOf((p.node as Node & { fxLayer?: number }).fxLayer ?? baseLayer));
      live = []; emitters = []; waiting = [];
    },
  };

  return {
    api,
    update(dt: number) {
      clock += dt;
      if (waiting.length) {
        const due = waiting.filter((w) => w.at <= clock);
        if (due.length) { waiting = waiting.filter((w) => w.at > clock); for (const w of due) burstKind(w.kind, w.x, w.y, w.layer); }
      }
      for (const e of emitters) {
        if (e.follow) {
          if (!e.follow.alive) { e.dead = true; continue; }
          // Particles are laid along the way the actor came, so a fast actor leaves a line, not beads.
          const nx = e.follow.x + e.dx, ny = e.follow.y + e.dy;
          if (e.on) e.kinds.forEach((k, i) => {
            e.left[i] += e.rate * dt;
            const n = Math.floor(e.left[i]); e.left[i] -= n;
            for (let j = 0; j < n; j++) { const f = (j + 1) / n; one(k, e.x + (nx - e.x) * f, e.y + (ny - e.y) * f, e.layer); }
          });
          e.x = nx; e.y = ny;
        } else if (e.on) {
          e.kinds.forEach((k, i) => {
            e.left[i] += e.rate * dt;
            const n = Math.floor(e.left[i]); e.left[i] -= n;
            for (let j = 0; j < n; j++) one(k, e.x, e.y, e.layer);
          });
        }
      }
      if (emitters.some((e) => e.dead)) emitters = emitters.filter((e) => !e.dead);

      let gone = false;
      for (const p of live) {
        p.age += dt;
        if (p.age >= p.life) { gone = true; continue; }
        const k = p.kind;
        if (k.drag) { const keep = Math.exp(-k.drag * dt); p.vx *= keep; p.vy *= keep; }
        p.vy -= k.gravity * dt;
        p.x += p.vx * dt; p.y += p.vy * dt;
        if (k.face === 'flight' && (p.vx || p.vy)) p.turn = Math.atan2(p.vy, p.vx) / RAD;
        else p.turn += p.spin * dt;
        paint(p);
      }
      if (gone) {
        live = live.filter((p) => {
          if (p.age < p.life) return true;
          retire(p, layerOf((p.node as Node & { fxLayer?: number }).fxLayer ?? baseLayer));
          return false;
        });
      }
    },
  };
}

registerModule('fx', (rt, opts) => create(rt, opts as FxOpts | undefined));
