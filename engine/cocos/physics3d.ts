// Cocos implementation of the 3D physics layer, on the base engine's cannon backend.
//
// Unlike the flat layer, bodies sit on the things' own nodes: a 3D stage is not moved by the 2D camera.
// The stage mirrors z (games use z forward, Cocos looks along -z); a mirrored world obeys the same physics,
// so only the numbers that cross this file's border change sign.

import {
  BoxCollider, Collider, ERigidBodyType, Node, PhysicsMaterial, PhysicsSystem, PlaneCollider, RigidBody, SphereCollider, Vec3,
  geometry, type ICollisionEvent, type ITriggerEvent,
} from 'cc';
import type { Off } from '../api/core';
import type { Body3D, Body3DDef, Character3D, Character3DOpts, Physics3D, Physics3DOpts, RayHit3D, Touch3D } from '../api/physics3d';
import type { Stage3D, Thing, Vec3 as V3 } from '../api/stage3d';
import { registerModule, type Runtime } from './runtime';
import type { ThingImpl } from './stage3d';

const STEP = 1 / 60;
const MAX_STEPS = 8;
const KIND = { moving: ERigidBodyType.DYNAMIC, fixed: ERigidBodyType.STATIC, driven: ERigidBodyType.KINEMATIC };
const DEG = 180 / Math.PI;
const tmp = new Vec3();

class BodyImpl implements Body3D {
  readonly node: Node;
  readonly rb: RigidBody;
  readonly collider: Collider;
  /** All shapes of the body; `collider` is the first. */
  readonly colliders: Collider[] = [];
  readonly touches = new Set<BodyImpl>();
  readonly touchFns: ((other: Body3D, touch: Touch3D) => void)[] = [];
  readonly leaveFns: ((other: Body3D) => void)[] = [];
  gone = false;
  private _kind: 'moving' | 'fixed' | 'driven';
  private ax = 0; private ay = 0; private az = 0;
  /** Part of gravity that is added by hand, for bodies that are pulled more or less than the rest. */
  readonly gravityScale: number;

  constructor(readonly world: World, readonly thing: ThingImpl, def: Body3DDef) {
    this.node = thing.node;
    this._kind = def.kind ?? 'moving';
    this.gravityScale = def.gravity ?? 1;
    const rb = (this.rb = this.node.addComponent(RigidBody));
    rb.type = KIND[this._kind];
    rb.mass = def.mass ?? 1;
    rb.linearDamping = def.drag ?? 0;
    rb.angularDamping = def.drag ?? 0;
    rb.useGravity = this.gravityScale !== 0;
    rb.allowSleep = false;
    if (def.fixedAngle) rb.angularFactor = new Vec3(0, 0, 0);
    const s = def.shape, o = def.offset ?? [0, 0, 0];
    let c: Collider;
    if (s.kind === 'box') { const k = this.node.addComponent(BoxCollider); k.size = new Vec3(s.size[0], s.size[1], s.size[2]); c = k; }
    else if (s.kind === 'sphere') { const k = this.node.addComponent(SphereCollider); k.radius = s.radius; c = k; }
    else {
      // The cannon backend has no capsule. Balls stacked along the height roll over edges the same way.
      const span = Math.max(0, s.height - s.radius * 2), count = Math.max(1, Math.ceil(span / (s.radius * 1.5)) + 1);
      let first: Collider | null = null;
      for (let i = 0; i < count; i++) {
        const k = this.node.addComponent(SphereCollider);
        k.radius = s.radius;
        k.center = new Vec3(o[0], o[1] - span / 2 + (count > 1 ? (span * i) / (count - 1) : span / 2), -o[2]);
        this.finish(k, def);
        this.colliders.push(k);
        first ??= k;
      }
      this.collider = first!;
      return;
    }
    c.center = new Vec3(o[0], o[1], -o[2]);
    this.finish(c, def);
    this.colliders.push(c);
    this.collider = c;
  }

  finish(c: Collider, def: Pick<Body3DDef, 'friction' | 'bounce' | 'sensor'>) {
    const m = new PhysicsMaterial();
    // The backend multiplies the values of the two bodies that meet. Fixed bodies default to 1, so the moving one decides.
    const fixed = this._kind === 'fixed';
    m.friction = def.friction ?? (fixed ? 1 : 0.6);
    m.restitution = def.bounce ?? (fixed ? 1 : 0);
    c.material = m;
    c.isTrigger = !!def.sensor;
    c.on('onCollisionEnter', (e: ICollisionEvent) => this.world.began(this, e.otherCollider, e));
    c.on('onCollisionExit', (e: ICollisionEvent) => this.world.ended(this, e.otherCollider));
    c.on('onTriggerEnter', (e: ITriggerEvent) => this.world.began(this, e.otherCollider, null));
    c.on('onTriggerExit', (e: ITriggerEvent) => this.world.ended(this, e.otherCollider));
  }

  get alive() { return !this.gone && this.node.isValid; }
  get kind() { return this._kind; }
  set kind(k) { this._kind = k; this.rb.type = KIND[k]; }
  private v(): Vec3 { this.rb.getLinearVelocity(tmp); return tmp; }
  get vx() { return this.v().x; }
  get vy() { return this.v().y; }
  get vz() { return -this.v().z; }
  set vx(x) { this.set(x, this.vy, this.vz); }
  set vy(y) { this.set(this.vx, y, this.vz); }
  set vz(z) { this.set(this.vx, this.vy, z); }
  set(x: number, y: number, z: number) { this.rb.setLinearVelocity(new Vec3(x, y, -z)); this.rb.wakeUp(); }
  push(x: number, y: number, z: number) { this.set(this.vx + x, this.vy + y, this.vz + z); }
  accelerate(x: number, y: number, z: number) { this.ax += x; this.ay += y; this.az += z; }
  get touching() { return [...this.touches].filter((b) => b.alive); }
  onTouch(fn: (other: Body3D, touch: Touch3D) => void): Off { this.touchFns.push(fn); return () => { const i = this.touchFns.indexOf(fn); if (i >= 0) this.touchFns.splice(i, 1); }; }
  onLeave(fn: (other: Body3D) => void): Off { this.leaveFns.push(fn); return () => { const i = this.leaveFns.indexOf(fn); if (i >= 0) this.leaveFns.splice(i, 1); }; }
  remove() {
    if (this.gone) return;
    this.gone = true;
    if (this.node.isValid) { for (const c of this.colliders) c.destroy(); this.rb.destroy(); }
  }
  before(dt: number, g: number) {
    if (this._kind !== 'moving') return;
    // A body pulled more or less than the others gets the difference by hand.
    const extra = this.gravityScale !== 0 && this.gravityScale !== 1 ? -g * (this.gravityScale - 1) : 0;
    if (this.ax || this.ay || this.az || extra) this.set(this.vx + this.ax * dt, this.vy + (this.ay + extra) * dt, this.vz + this.az * dt);
    this.ax = this.ay = this.az = 0;
  }
}

class World implements Physics3D {
  private bodies: BodyImpl[] = [];
  private byThing = new Map<Thing, BodyImpl>();
  private byCollider = new Map<Collider, BodyImpl>();
  private events: (() => void)[] = [];
  private ticks: ((dt: number) => void)[] = [];
  private sys = PhysicsSystem.instance;
  private stage: Stage3D;
  private g = 20;
  disposed = false;

  constructor(private rt: Runtime, opts: Physics3DOpts & { stage: Stage3D }) {
    this.stage = opts.stage;
    this.sys.enable = true;
    // Stepped from update() below, with the game's own time.
    this.sys.autoSimulation = false;
    this.gravity = opts.gravity ?? 20;
  }

  get gravity() { return this.g; }
  set gravity(g: number) { this.g = g; this.sys.gravity = new Vec3(0, -g, 0); }

  private keep(b: BodyImpl): BodyImpl { this.bodies.push(b); this.byThing.set(b.thing, b); for (const c of b.colliders) this.byCollider.set(c, b); return b; }
  body(thing: Thing, def: Body3DDef): Body3D {
    const had = this.byThing.get(thing);
    if (had && had.alive) return had;
    return this.keep(new BodyImpl(this, thing as ThingImpl, def));
  }
  bodyOf(thing: Thing): Body3D | null { const b = this.byThing.get(thing); return b && b.alive ? b : null; }
  floor(y = 0, def: Pick<Body3DDef, 'friction' | 'bounce'> = {}): Body3D {
    // An endless plane cannot be a box; it is made by hand and then treated like any fixed body.
    const thing = this.stage.add(null, { y }) as ThingImpl;
    const b = Object.create(BodyImpl.prototype) as BodyImpl;
    const plane = thing.node.addComponent(PlaneCollider);
    Object.assign(b, { world: this, thing, node: thing.node, rb: null, collider: plane, colliders: [plane], touches: new Set(), touchFns: [], leaveFns: [], gone: false, _kind: 'fixed', ax: 0, ay: 0, az: 0, gravityScale: 0 });
    b.finish(plane, def);
    Object.defineProperties(b, { vx: { value: 0 }, vy: { value: 0 }, vz: { value: 0 }, kind: { value: 'fixed' } });
    b.remove = () => { b.gone = true; thing.remove(); };
    b.push = b.accelerate = () => {};
    return this.keep(b);
  }
  block(centre: V3, size: [number, number, number], def: Pick<Body3DDef, 'friction' | 'bounce' | 'sensor'> = {}): Body3D {
    return this.body(this.stage.add(null, centre), { ...def, kind: 'fixed', shape: { kind: 'box', size } });
  }

  ray(from: V3, to: V3, opts: { skip?: Body3D } = {}): RayHit3D | null {
    const dx = to.x - from.x, dy = to.y - from.y, dz = -(to.z - from.z), len = Math.hypot(dx, dy, dz);
    if (len === 0) return null;
    const ray = new geometry.Ray(from.x, from.y, -from.z, dx / len, dy / len, dz / len);
    if (!this.sys.raycast(ray, 0xffffffff, len, true)) return null;
    let best: RayHit3D | null = null;
    for (const r of this.sys.raycastResults) {
      const body = this.byCollider.get(r.collider);
      if (!body || !body.alive || body === opts.skip) continue;
      if (!best || r.distance < best.distance) best = { body, x: r.hitPoint.x, y: r.hitPoint.y, z: -r.hitPoint.z, nx: r.hitNormal.x, ny: r.hitNormal.y, nz: -r.hitNormal.z, distance: r.distance };
    }
    return best;
  }

  blast(at: V3, radius: number, power: number, opts: { skip?: Body3D } = {}) {
    const out: { body: Body3D; strength: number }[] = [];
    for (const b of this.bodies) {
      if (!b.alive || b === opts.skip || b.collider instanceof PlaneCollider) continue;
      const dx = b.thing.x - at.x, dy = b.thing.y - at.y, dz = b.thing.z - at.z, d = Math.hypot(dx, dy, dz);
      if (d > radius) continue;
      const strength = 1 - d / radius, n = d || 1;
      if (b.kind === 'moving') b.push((dx / n) * power * strength, (d ? dy / n : 1) * power * strength, (dz / n) * power * strength);
      out.push({ body: b, strength });
    }
    return out;
  }

  character(thing: Thing, o: Character3DOpts): Character3D {
    const radius = o.radius ?? 0.4, height = o.height ?? 1.8, response = o.response ?? 0.1;
    const body = this.body(thing, { shape: { kind: 'capsule', radius, height }, offset: [0, height / 2, 0], fixedAngle: true, friction: 0 }) as BodyImpl;
    let wantX = 0, wantZ = 0, grounded = false, sinceGround = 99, wantJump = 99, stun = 0;
    const c = {
      thing, body, speed: o.speed,
      move(x: number, z: number) { wantX = Math.max(-1, Math.min(1, x)); wantZ = Math.max(-1, Math.min(1, z)); },
      jump() { wantJump = 0; return tryJump(); },
      get grounded() { return grounded; },
      knock(vx: number, vy: number, vz: number, seconds = 0.3) { body.set(vx, vy, vz); stun = seconds; grounded = false; sinceGround = 99; },
    };
    const tryJump = (): boolean => {
      if (!o.jump || stun > 0 || wantJump > 0.1 || sinceGround > 0.1) return false;
      body.vy = Math.sqrt(2 * this.g * o.jump);
      wantJump = 99; sinceGround = 99; grounded = false;
      return true;
    };
    this.ticks.push((dt) => {
      if (!body.alive) return;
      const hit = body.vy < 0.5 ? this.ray({ x: thing.x, y: thing.y + 0.3, z: thing.z }, { x: thing.x, y: thing.y - 0.15, z: thing.z }, { skip: body }) : null;
      grounded = !!hit && !(hit.body as BodyImpl).collider.isTrigger && hit.ny > 0.5;
      sinceGround = grounded ? 0 : sinceGround + dt;
      wantJump += dt;
      tryJump();
      if (stun > 0) { stun -= dt; return; }
      const k = Math.min(1, dt / (response * (grounded ? 1 : 3)));
      const len = Math.hypot(wantX, wantZ), scale = len > 1 ? 1 / len : 1;
      body.set(body.vx + (wantX * scale * c.speed - body.vx) * k, body.vy, body.vz + (wantZ * scale * c.speed - body.vz) * k);
      if (len > 0.05 && o.turn !== false) thing.ry = Math.atan2(wantX, wantZ) * DEG;
      wantX = wantZ = 0;
    });
    return c;
  }

  follow(thing: Thing, o: { distance?: number; height?: number; ease?: number; turn?: boolean; lookUp?: number } = {}): () => void {
    const distance = o.distance ?? 8, height = o.height ?? 4, ease = o.ease ?? 0.25, lookUp = o.lookUp ?? 1;
    let eye: V3 | null = null, off = false;
    this.ticks.push((dt) => {
      if (off) return;
      const a = o.turn ? thing.ry / DEG : 0;
      const want = { x: thing.x - Math.sin(a) * distance, y: thing.y + height, z: thing.z - Math.cos(a) * distance };
      const k = eye ? Math.min(1, dt / ease) : 1;
      eye = eye ? { x: eye.x + (want.x - eye.x) * k, y: eye.y + (want.y - eye.y) * k, z: eye.z + (want.z - eye.z) * k } : want;
      this.stage.view.look(eye, { x: thing.x, y: thing.y + lookUp, z: thing.z });
    });
    return () => { off = true; };
  }

  // Touches are noted during the step and told to the game after it, when bodies may be removed safely.
  began(self: BodyImpl, otherCollider: Collider, e: ICollisionEvent | null) {
    const other = this.byCollider.get(otherCollider);
    if (!other || self.touches.has(other)) return;
    self.touches.add(other);
    if (self.touchFns.length === 0) return;
    const sp = self.node.worldPosition, op = other.node.worldPosition;
    const touch: Touch3D = { x: (sp.x + op.x) / 2, y: (sp.y + op.y) / 2, z: -(sp.z + op.z) / 2, nx: 0, ny: 0, nz: 0 };
    const contact = e?.contacts[0];
    if (contact) {
      const p = new Vec3(), n = new Vec3();
      contact.getWorldPointOnA(p); contact.getWorldNormalOnB(n);
      // Whatever side the backend measures the direction from, it is turned to point at this body.
      const centre = new Vec3(); self.collider.worldBounds.getBoundary(new Vec3(), new Vec3()); Vec3.copy(centre, self.collider.worldBounds.center);
      if (n.x * (centre.x - p.x) + n.y * (centre.y - p.y) + n.z * (centre.z - p.z) < 0) n.multiplyScalar(-1);
      Object.assign(touch, { x: p.x, y: p.y, z: -p.z, nx: n.x, ny: n.y, nz: -n.z });
    } else {
      const dx = sp.x - op.x, dy = sp.y - op.y, dz = sp.z - op.z, d = Math.hypot(dx, dy, dz) || 1;
      Object.assign(touch, { nx: dx / d, ny: dy / d, nz: -dz / d });
    }
    this.events.push(() => { if (self.alive && other.alive) for (const fn of [...self.touchFns]) fn(other, touch); });
  }
  ended(self: BodyImpl, otherCollider: Collider) {
    const other = this.byCollider.get(otherCollider);
    if (!other || !self.touches.delete(other)) return;
    if (self.leaveFns.length > 0) this.events.push(() => { if (self.alive) for (const fn of [...self.leaveFns]) fn(other); });
  }

  update(dt: number) {
    if (this.disposed || dt <= 0) return;
    for (const b of this.bodies) if (!b.alive) { for (const c of b.colliders) this.byCollider.delete(c); if (this.byThing.get(b.thing) === b) this.byThing.delete(b.thing); }
    this.bodies = this.bodies.filter((b) => b.alive);
    for (const t of this.ticks) t(dt);
    for (const b of this.bodies) if (b.rb) b.before(dt, this.g);
    // The whole frame is simulated, in equal parts of at most 1/60 s, so physics keeps the game's time.
    const steps = Math.min(MAX_STEPS, Math.ceil(dt / STEP - 1e-6)), h = dt / steps;
    const world = this.sys.physicsWorld;
    for (let i = 0; i < steps; i++) {
      world.syncSceneToPhysics();
      world.step(h);
      world.emitEvents();
      world.syncAfterEvents();
    }
    for (const b of this.bodies) if (b.alive && b.rb && b.kind === 'moving') b.thing.readNode();
    const events = this.events;
    this.events = [];
    for (const e of events) e();
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    this.sys.autoSimulation = true;
    this.sys.enable = false;
  }
}

let current: World | null = null;

registerModule('physics3d', (rt, opts) => {
  current?.dispose();
  const world = (current = new World(rt, opts as Physics3DOpts & { stage: Stage3D }));
  // The core destroys a scene's actors when the scene ends; this invisible one takes the world with it.
  rt.spawn({ x: 0, y: 0 }).node.once(Node.EventType.NODE_DESTROYED, () => world.dispose());
  return { api: world, update: (dt) => world.update(dt) };
});
