// Cocos implementation of the physics layer, on the base engine's Box2D.
//
// Bodies do not sit on the actors' own nodes. The actors live under a node the camera moves and scales, and Box2D
// reads world positions, so a moving camera would drag every body along. Each body has an invisible twin node
// under the scene root instead, in the game's own coordinates; every frame the twins and the actors are brought
// in line. The world is stepped from here, with the game's time, so pause and slow motion apply to physics too.

import {
  BoxCollider2D, CircleCollider2D, Collider2D, Contact2DType, DistanceJoint2D, ERaycast2DType, ERigidBody2DType,
  HingeJoint2D, Joint2D, Node, PhysicsSystem2D, PolygonCollider2D, Rect as CcRect, RigidBody2D, Size, SpringJoint2D, Vec2 as V2, director,
  type IPhysics2DContact,
} from 'cc';
import type { Actor, Off, Rect, Vec2 } from '../api/core';
import type { Body, BodyDef, BodyShape, Joint, Physics, PhysicsOpts, Pin, RayHit, Touch } from '../api/physics';
import { registerModule, type ActorImpl, type Runtime } from './runtime';

/** Pixels per Box2D metre, fixed by the base engine. Velocities go through Box2D in metres. */
const PTM = 32;
// Small parts: with the strong gravity games use here, parts of 1/60 s let piles creep and towers fall (measured:
// ten stacked boxes fell at 1/60, drifted at 1/120 and slept in place at 1/240). 16 parts cover frames up to 66 ms.
/**
 * How far a node is turned, in degrees from -180 to 180. Read from the rotation itself: `node.angle` goes through
 * three-axis angles after physics has written the node, and came back mirrored past a quarter turn (measured).
 */
function turnOf(node: Node): number {
  const q = node.rotation, d = (2 * Math.atan2(q.z, q.w) * 180) / Math.PI;
  return d > 180 ? d - 360 : d <= -180 ? d + 360 : d;
}
const STEP = 1 / 240;
const MAX_STEPS = 16;
const KIND = { moving: ERigidBody2DType.Dynamic, fixed: ERigidBody2DType.Static, driven: ERigidBody2DType.Kinematic };
const RAD = Math.PI / 180;

class BodyImpl implements Body {
  readonly node = new Node('body');
  readonly rb: RigidBody2D;
  readonly collider: Collider2D;
  readonly touches = new Set<BodyImpl>();
  readonly touchFns: ((other: Body, touch: Touch) => void)[] = [];
  readonly leaveFns: ((other: Body) => void)[] = [];
  /** Where the body put the actor last; a difference means game code moved the actor. */
  lastX: number; lastY: number; lastAngle: number;
  gone = false;
  private _kind: 'moving' | 'fixed' | 'driven';
  private ax = 0; private ay = 0;

  constructor(readonly world: World, readonly actor: ActorImpl, def: BodyDef, readonly group: string, bit: number) {
    this._kind = def.kind ?? 'moving';
    const a = actor, sx = Math.abs(a.scaleX) || 1, sy = Math.abs(a.scaleY) || 1;
    const shape: BodyShape = def.shape
      ?? (a.hit ? (a.hit.kind === 'rect' ? { kind: 'rect', width: a.hit.width * sx, height: a.hit.height * sy } : { kind: 'circle', radius: a.hit.radius * sx })
        : { kind: 'rect', width: (a.width || 16) * sx, height: (a.height || 16) * sy });
    this.node.setPosition(a.x, a.y, 0);
    this.node.angle = a.angle;
    // Everything is set while the twin is outside the scene; adding it creates the Box2D body in one go.
    const rb = (this.rb = this.node.addComponent(RigidBody2D));
    rb.type = KIND[this._kind];
    rb.group = bit;
    rb.enabledContactListener = true;
    rb.fixedRotation = !!def.fixedAngle;
    rb.bullet = !!def.fast;
    rb.linearDamping = def.drag ?? 0;
    rb.angularDamping = def.spinDrag ?? 0;
    rb.gravityScale = def.gravity ?? 1;
    rb.allowSleep = true;
    let c: Collider2D;
    if (shape.kind === 'circle') { const k = this.node.addComponent(CircleCollider2D); k.radius = shape.radius; c = k; }
    else if (shape.kind === 'rect') { const k = this.node.addComponent(BoxCollider2D); k.size = new Size(shape.width, shape.height); c = k; }
    else { const k = this.node.addComponent(PolygonCollider2D); k.points = shape.points.map((p) => new V2(p.x, p.y)); c = k; }
    c.group = bit;
    c.density = def.density ?? 1;
    c.friction = def.friction ?? 0.3;
    c.restitution = def.bounce ?? 0;
    c.sensor = !!def.sensor;
    this.collider = c;
    c.on(Contact2DType.BEGIN_CONTACT, (_self: Collider2D, other: Collider2D, contact: IPhysics2DContact | null) => world.began(this, other, contact));
    c.on(Contact2DType.END_CONTACT, (_self: Collider2D, other: Collider2D) => world.ended(this, other));
    world.root.addChild(this.node);
    this.lastX = a.x; this.lastY = a.y; this.lastAngle = a.angle;
    // The core must not move the actor on its own.
    a.external = true;
  }

  get alive() { return !this.gone && this.actor.alive; }
  get kind() { return this._kind; }
  set kind(k) { this._kind = k; this.rb.type = KIND[k]; }
  get vx() { return this.rb.linearVelocity.x * PTM; }
  set vx(v) { this.setVelocity(v, this.vy); }
  get vy() { return this.rb.linearVelocity.y * PTM; }
  set vy(v) { this.setVelocity(this.vx, v); }
  setVelocity(x: number, y: number) { this.rb.linearVelocity = new V2(x / PTM, y / PTM); this.rb.wakeUp(); }
  get spin() { return this.rb.angularVelocity / RAD; }
  set spin(v) { this.rb.angularVelocity = v * RAD; this.rb.wakeUp(); }
  get mass() { return this.rb.getMass(); }
  push(vx: number, vy: number) { this.setVelocity(this.vx + vx, this.vy + vy); }
  accelerate(ax: number, ay: number) { this.ax += ax; this.ay += ay; }
  twist(spin: number) { this.spin = this.spin + spin; }
  get touching() { return [...this.touches].filter((b) => b.alive); }
  onTouch(fn: (other: Body, touch: Touch) => void): Off { this.touchFns.push(fn); return () => { const i = this.touchFns.indexOf(fn); if (i >= 0) this.touchFns.splice(i, 1); }; }
  onLeave(fn: (other: Body) => void): Off { this.leaveFns.push(fn); return () => { const i = this.leaveFns.indexOf(fn); if (i >= 0) this.leaveFns.splice(i, 1); }; }
  get sensor() { return this.collider.sensor; }
  set sensor(v) { this.collider.sensor = v; this.collider.apply(); }
  get gravity() { return this.rb.gravityScale; }
  set gravity(v) { this.rb.gravityScale = v; this.rb.wakeUp(); }
  remove() {
    if (this.gone) return;
    this.gone = true;
    if (this.actor.alive) this.actor.external = false;
    if (this.node.isValid) this.node.destroy();
  }

  /** Game → Box2D, before the step. */
  before(dt: number) {
    const a = this.actor;
    const moved = a.x !== this.lastX || a.y !== this.lastY, turned = a.angle !== this.lastAngle;
    if (this._kind === 'driven') {
      // The speed the game moved it with carries whatever stands on it.
      this.rb.linearVelocity = new V2((a.x - this.node.position.x) / dt / PTM, (a.y - this.node.position.y) / dt / PTM);
      this.rb.angularVelocity = ((((a.angle - turnOf(this.node)) % 360) + 540) % 360 - 180) * RAD / dt;
    } else if (moved || turned) {
      this.node.setPosition(a.x, a.y, 0);
      this.node.angle = a.angle;
      this.rb.wakeUp();
    }
    // Added to the speed directly: Box2D forgets forces after each part of a frame, and the game means the whole frame.
    if ((this.ax || this.ay) && this._kind === 'moving') this.setVelocity(this.vx + this.ax * dt, this.vy + this.ay * dt);
  }
  /** Box2D → game, after the step. */
  after() {
    this.ax = this.ay = 0;
    const a = this.actor, p = this.node.position;
    if (this._kind === 'driven') { this.node.setPosition(a.x, a.y, 0); this.node.angle = a.angle; }
    else { a.x = p.x; a.y = p.y; a.angle = turnOf(this.node); }
    this.lastX = a.x; this.lastY = a.y; this.lastAngle = a.angle;
  }
}

class World implements Physics {
  readonly root = new Node('mw-physics');
  private bodies: BodyImpl[] = [];
  private byActor = new Map<Actor, BodyImpl>();
  private byCollider = new Map<Collider2D, BodyImpl>();
  private groups = new Map<string, number>();
  private events: (() => void)[] = [];
  private sys = PhysicsSystem2D.instance;
  disposed = false;

  constructor(private rt: Runtime, private opts: PhysicsOpts = {}) {
    director.getScene()!.addChild(this.root);
    this.sys.enable = true;
    // Stepped from update() below, with the game's own time.
    this.sys.autoSimulation = false;
    this.gravity = opts.gravity ?? { x: 0, y: -1500 };
    this.bit('default');
    for (const [a, b] of opts.ignore ?? []) { this.bit(a); this.bit(b); }
  }

  /** Every group has one bit; what it meets is written into the base engine's collision table. */
  private bit(name: string): number {
    let bit = this.groups.get(name);
    if (bit) return bit;
    if (this.groups.size >= 31) throw new Error('physics: at most 31 groups');
    bit = 1 << this.groups.size;
    this.groups.set(name, bit);
    // A group meets everything except its partners in `ignore`. Groups first named later are never in that list,
    // so the masks of bodies made before them stay right.
    const pairs = this.opts.ignore ?? [];
    for (const [n, b] of this.groups) {
      let mask = 0xffffffff;
      for (const [m, c] of this.groups) if (pairs.some(([x, y]) => (x === n && y === m) || (x === m && y === n))) mask &= ~c;
      (this.sys.collisionMatrix as Record<number, number>)[b] = mask;
    }
    return bit;
  }

  get gravity(): Vec2 { const g = this.sys.gravity; return { x: g.x, y: g.y }; }
  set gravity(g: Vec2) { this.sys.gravity = new V2(g.x, g.y); for (const b of this.bodies) if (b.alive) b.rb.wakeUp(); }

  body(actor: Actor, def: BodyDef = {}): Body {
    const had = this.byActor.get(actor);
    if (had && had.alive) return had;
    const group = def.group ?? 'default';
    const b = new BodyImpl(this, actor as ActorImpl, def, group, this.bit(group));
    this.bodies.push(b);
    this.byActor.set(actor, b);
    this.byCollider.set(b.collider, b);
    return b;
  }
  bodyOf(actor: Actor): Body | null { const b = this.byActor.get(actor); return b && b.alive ? b : null; }
  wall(x: number, y: number, width: number, height: number, def: Pick<BodyDef, 'friction' | 'bounce' | 'group' | 'sensor'> = {}): Body {
    return this.body(this.rt.spawn({ x, y }), { ...def, kind: 'fixed', shape: { kind: 'rect', width, height } });
  }
  fence(area: Rect, def: Pick<BodyDef, 'friction' | 'bounce' | 'group'> = {}): Body[] {
    const t = 200, cx = area.x + area.width / 2, cy = area.y + area.height / 2;
    return [
      this.wall(cx, area.y - t / 2, area.width + t * 2, t, def), this.wall(cx, area.y + area.height + t / 2, area.width + t * 2, t, def),
      this.wall(area.x - t / 2, cy, t, area.height, def), this.wall(area.x + area.width + t / 2, cy, t, area.height, def),
    ];
  }

  private joint<T extends Joint2D>(type: new () => T, a: Body, b: Body | null, anchorA: Vec2, anchorB: Vec2, set: (j: T) => void): Joint {
    const A = a as BodyImpl, B = (b ?? this.anchor()) as BodyImpl;
    const j = A.node.addComponent(type);
    j.connectedBody = B.rb;
    j.anchor = new V2(anchorA.x, anchorA.y);
    j.connectedAnchor = new V2(anchorB.x, anchorB.y);
    set(j);
    j.apply();
    A.rb.wakeUp(); B.rb.wakeUp();
    return { remove() { if (j.isValid) j.destroy(); } };
  }
  /** A fixed body without a shape of its own, for joints to the world. */
  private ground: BodyImpl | null = null;
  private anchor(): BodyImpl {
    if (!this.ground || !this.ground.alive) this.ground = this.body(this.rt.spawn({ x: 0, y: 0 }), { kind: 'fixed', sensor: true, shape: { kind: 'circle', radius: 1 } }) as BodyImpl;
    return this.ground;
  }
  /** A point of the world, seen from a body. */
  private local(b: Body | null, p: Vec2): Vec2 {
    const n = ((b ?? this.anchor()) as BodyImpl).node, dx = p.x - n.position.x, dy = p.y - n.position.y, r = -turnOf(n) * RAD;
    return { x: dx * Math.cos(r) - dy * Math.sin(r), y: dx * Math.sin(r) + dy * Math.cos(r) };
  }
  private gap(a: Body, b: Body): number { return Math.hypot(a.actor.x - b.actor.x, a.actor.y - b.actor.y); }

  pin(a: Body, b: Body | null, at: Vec2, opts: { min?: number; max?: number; motor?: { speed: number; power: number } } = {}): Pin {
    let hinge: HingeJoint2D | null = null;
    const made = this.joint(HingeJoint2D, a, b, this.local(a, at), this.local(b, at), (j) => {
      hinge = j;
      if (opts.min !== undefined || opts.max !== undefined) {
        // Box2D measures the angle of the second body against the first, from zero. The limits here are for the
        // first body, counted from the pose at the moment of pinning, so they are mirrored and shifted.
        const start = turnOf((a as BodyImpl).node) - turnOf(((b ?? this.anchor()) as BodyImpl).node);
        j.enableLimit = true; j.lowerAngle = -(opts.max ?? 360) - start; j.upperAngle = -(opts.min ?? -360) - start;
      }
      if (opts.motor) { j.enableMotor = true; j.motorSpeed = opts.motor.speed; j.maxMotorTorque = opts.motor.power; }
    });
    const j = hinge as HingeJoint2D | null, A = a as BodyImpl;
    return {
      remove: made.remove,
      get speed() { return j?.motorSpeed ?? 0; },
      // The base engine converts degrees only when it builds the joint; a speed set later goes to Box2D as it is
      // (measured: a car ran about 57 times too fast). So the joint is built again with the new speed.
      set speed(v: number) { if (j && j.isValid && j.motorSpeed !== v) { j.motorSpeed = v; j.apply(); A.rb.wakeUp(); } },
    };
  }
  rope(a: Body, b: Body, opts: { length?: number } = {}): Joint {
    return this.joint(DistanceJoint2D, a, b, { x: 0, y: 0 }, { x: 0, y: 0 }, (j) => { j.autoCalcDistance = false; j.maxLength = opts.length ?? this.gap(a, b); });
  }
  spring(a: Body, b: Body, opts: { length?: number; stiffness?: number; damping?: number } = {}): Joint {
    return this.joint(SpringJoint2D, a, b, { x: 0, y: 0 }, { x: 0, y: 0 }, (j) => {
      j.autoCalcDistance = false; j.distance = opts.length ?? this.gap(a, b); j.frequency = opts.stiffness ?? 4; j.dampingRatio = opts.damping ?? 0.5;
    });
  }
  weld(a: Body, b: Body): Joint {
    // Two pins some way apart make a stiff joint that keeps the angle the bodies have now. The base engine's own
    // fixed joint is a soft spring by default and turns both bodies to the same angle.
    const ax = a.actor.x, ay = a.actor.y, d = Math.hypot(b.actor.x - ax, b.actor.y - ay);
    const ux = d > 1 ? (b.actor.x - ax) / d : 1, uy = d > 1 ? (b.actor.y - ay) / d : 0, half = Math.max(d / 2, 16);
    const mx = (ax + b.actor.x) / 2, my = (ay + b.actor.y) / 2;
    const one = this.pin(a, b, { x: mx - ux * half, y: my - uy * half }), two = this.pin(a, b, { x: mx + ux * half, y: my + uy * half });
    return { remove() { one.remove(); two.remove(); } };
  }

  ray(from: Vec2, to: Vec2, opts: { groups?: string[]; skip?: Body } = {}): RayHit | null {
    const len = Math.hypot(to.x - from.x, to.y - from.y);
    if (len === 0) return null;
    let mask = 0xffffffff;
    if (opts.groups) { mask = 0; for (const g of opts.groups) mask |= this.groups.get(g) ?? 0; }
    let best: RayHit | null = null;
    for (const r of this.sys.raycast(new V2(from.x, from.y), new V2(to.x, to.y), ERaycast2DType.All, mask)) {
      const body = this.byCollider.get(r.collider);
      if (!body || !body.alive || body === opts.skip) continue;
      const distance = r.fraction * len;
      if (!best || distance < best.distance) best = { body, x: r.point.x, y: r.point.y, nx: r.normal.x, ny: r.normal.y, distance };
    }
    return best;
  }
  private found(list: readonly Collider2D[]): Body[] {
    const out: Body[] = [];
    for (const c of list) { const b = this.byCollider.get(c); if (b && b.alive && !out.includes(b)) out.push(b); }
    return out;
  }
  at(x: number, y: number): Body[] { return this.found(this.sys.testPoint(new V2(x, y))); }
  inRect(area: Rect): Body[] { return this.found(this.sys.testAABB(new CcRect(area.x, area.y, area.width, area.height))); }

  // Touches are noted during the step and told to the game after it, when bodies may be removed safely.
  began(self: BodyImpl, otherCollider: Collider2D, contact: IPhysics2DContact | null) {
    const other = this.byCollider.get(otherCollider);
    if (!other || self.touches.has(other)) return;
    self.touches.add(other);
    if (self.touchFns.length === 0) return;
    const touch: Touch = { x: (self.actor.x + other.actor.x) / 2, y: (self.actor.y + other.actor.y) / 2, nx: 0, ny: 0 };
    const m = contact?.getWorldManifold();
    if (m) {
      if (m.points.length > 0) { touch.x = m.points[0].x; touch.y = m.points[0].y; }
      // Box2D's direction goes from its first shape to its second; turn it so it points at this body.
      const flip = contact!.colliderA === self.collider ? -1 : 1;
      touch.nx = m.normal.x * flip; touch.ny = m.normal.y * flip;
    }
    if (touch.nx === 0 && touch.ny === 0) {
      // Sensors give no direction: use the line between the centres.
      const dx = self.actor.x - other.actor.x, dy = self.actor.y - other.actor.y, d = Math.hypot(dx, dy) || 1;
      touch.nx = dx / d; touch.ny = dy / d;
    }
    this.events.push(() => { if (self.alive && other.alive) for (const fn of [...self.touchFns]) fn(other, touch); });
  }
  ended(self: BodyImpl, otherCollider: Collider2D) {
    const other = this.byCollider.get(otherCollider);
    if (!other || !self.touches.delete(other)) return;
    if (self.leaveFns.length > 0) this.events.push(() => { if (self.alive) for (const fn of [...self.leaveFns]) fn(other); });
  }

  update(dt: number) {
    if (this.disposed || dt <= 0) return;
    // Bodies whose actor was killed go first.
    for (const b of this.bodies) if (!b.alive) { b.remove(); this.byCollider.delete(b.collider); if (this.byActor.get(b.actor) === b) this.byActor.delete(b.actor); }
    this.bodies = this.bodies.filter((b) => b.alive);

    // The whole frame is simulated, in equal parts of at most 1/240 s, so physics never runs ahead of or behind the game.
    const steps = Math.min(MAX_STEPS, Math.ceil(dt / STEP - 1e-6)), h = dt / steps;
    const world = this.sys.physicsWorld;
    for (const b of this.bodies) b.before(dt);
    world.syncSceneToPhysics();
    for (let i = 0; i < steps; i++) world.step(h, this.sys.velocityIterations, this.sys.positionIterations);
    world.syncPhysicsToScene();
    for (const b of this.bodies) if (b.alive) b.after();

    const events = this.events;
    this.events = [];
    for (const e of events) e();
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    if (this.root.isValid) this.root.destroy();
    this.sys.autoSimulation = true;
    this.sys.enable = false;
  }
}

let current: World | null = null;

registerModule('physics', (rt, opts) => {
  // Cocos destroys nodes at the end of the frame, so the world of the scene just left may still be there.
  current?.dispose();
  const world = (current = new World(rt, opts as PhysicsOpts | undefined));
  // The core destroys a scene's actors when the scene ends; this invisible one takes the world with it.
  rt.spawn({ x: 0, y: 0 }).node.once(Node.EventType.NODE_DESTROYED, () => world.dispose());
  return { api: world, update: (dt) => world.update(dt) };
});
