// Plays the levels without a screen, with the same Box2D the built game uses, and looks for ways to win.
//
//   node --experimental-strip-types check-levels.mjs [level|all] [plans to try per number of mochi]
//
// A level is good when it cannot be won without mochi, when several plans win reliably (with aims a few pixels
// off and with the frame times of different devices), when mochi that do not stick never win reliably, and
// when the plan shown as the hint works. Needs the base engine from tools/setup-cocos.mjs; point COCOS_CLI at
// it when it is somewhere else.
import { createRequire, registerHooks } from 'node:module';
import { existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const cli = process.env.COCOS_CLI ?? join(here, '../../../.tools/cocos-cli');
const box2d = join(cli, 'packages/engine/node_modules/@cocos/box2d/index.js');
if (!existsSync(box2d)) { console.error('Box2D not found at ' + box2d); process.exit(1); }
const b2 = createRequire(import.meta.url)(box2d);
// The game's files import each other without an ending, as Cocos wants it.
registerHooks({ resolve: (spec, ctx, next) => next(/^\.\/\w+$/.test(spec) && ctx.parentURL?.endsWith('.ts') ? spec + '.ts' : spec, ctx) });
const { Field, launch, surface } = await import(pathToFileURL(join(here, 'rules.ts')).href);
const { default: LEVELS } = await import(pathToFileURL(join(here, 'content/levels.ts')).href);

const PTM = 32, RAD = Math.PI / 180, KIND = { fixed: 0, driven: 1, moving: 2 };

/** The part of engine/cocos/physics.ts the rules use, on the same Box2D with the same settings and steps. */
function makePhysics(gravity) {
  const world = new b2.World(new b2.Vec2(0, gravity / PTM)), bodies = [], ground = world.CreateBody(new b2.BodyDef());
  let events = [];
  const listener = new b2.ContactListener();
  listener.BeginContact = (c) => {
    const a = c.GetFixtureA().GetBody().mw, b = c.GetFixtureB().GetBody().mw;
    const m = new b2.WorldManifold();
    c.GetWorldManifold(m);
    const p = m.points[0], n = m.normal;
    for (const [self, other, k] of [[a, b, -1], [b, a, 1]]) {
      if (self.touches.has(other)) continue;
      self.touches.add(other);
      for (const fn of self.fns) events.push(() => fn(other, { x: p.x * PTM, y: p.y * PTM, nx: n.x * k, ny: n.y * k }));
    }
  };
  listener.EndContact = (c) => {
    const a = c.GetFixtureA().GetBody().mw, b = c.GetFixtureB().GetBody().mw;
    a.touches.delete(b);
    b.touches.delete(a);
  };
  world.SetContactListener(listener);
  return {
    body(actor, def) {
      const d = new b2.BodyDef();
      d.type = KIND[def.kind ?? 'moving'];
      d.position.Set(actor.x / PTM, actor.y / PTM);
      d.angle = actor.angle * RAD;
      d.angularDamping = def.spinDrag ?? 0;
      d.linearDamping = def.drag ?? 0;
      d.gravityScale = def.gravity ?? 1;
      const b = world.CreateBody(d), f = new b2.FixtureDef(), s = def.shape;
      if (s.kind === 'circle') f.shape = new b2.CircleShape(s.radius / PTM);
      else { f.shape = new b2.PolygonShape(); f.shape.SetAsBox(s.width / 2 / PTM, s.height / 2 / PTM); }
      f.density = def.density ?? 1;
      f.friction = def.friction ?? 0.3;
      b.CreateFixture(f);
      const body = {
        actor, b, fns: [], touches: new Set(),
        get vx() { return b.GetLinearVelocity().x * PTM; },
        get vy() { return b.GetLinearVelocity().y * PTM; },
        onTouch(fn) { this.fns.push(fn); return () => {}; },
      };
      b.mw = body;
      bodies.push(body);
      return body;
    },
    pin(a, b, at) {
      const j = new b2.RevoluteJointDef();
      j.Initialize(a.b, b ? b.b : ground, new b2.Vec2(at.x / PTM, at.y / PTM));
      j.referenceAngle = 0;
      world.CreateJoint(j);
    },
    rope(a, b, opts) {
      const j = new b2.RopeJointDef();
      j.bodyA = a.b;
      j.bodyB = b.b;
      j.localAnchorA.Set(0, 0);
      j.localAnchorB.Set(0, 0);
      j.maxLength = opts.length / PTM;
      world.CreateJoint(j);
    },
    step(dt) {
      const n = Math.min(16, Math.ceil(dt * 240 - 1e-6));
      for (let i = 0; i < n; i++) world.Step(dt / n, 10, 10);
      for (const o of bodies) { const p = o.b.GetPosition(); o.actor.x = p.x * PTM; o.actor.y = p.y * PTM; o.actor.angle = o.b.GetAngle() / RAD; }
      const now = events;
      events = [];
      for (const e of now) e();
    },
  };
}

export function start(level) {
  const physics = makePhysics(-1000);
  const f = new Field(level, { physics, spawn: (_look, _piece, x, y, angle) => ({ x, y, angle, kill() {} }) });
  f.step = (dt) => { f.update(dt); physics.step(dt); };
  return f;
}

/** Frame times of different devices: steady 60, 120 and 50, and an uneven slow one. */
const PACE = [() => 1 / 60, () => 1 / 120, () => 1 / 50, (i) => [0.03, 0.017, 0.045, 0.022][i % 4]];

/** Stick mochi where the aims say, let go, and see. */
export function play(level, aims, pace = 0, opts = {}) {
  const f = start(level), dt = PACE[pace];
  f.dry = !!opts.dry;
  for (const a of aims) if (!f.place(a)) return { won: false, f };
  f.go();
  for (let i = 0; f.phase === 'roll'; i++) { f.step(dt(i)); opts.each?.(f); }
  return { won: f.phase === 'won', time: f.rolling, f };
}

/** Every different place a single throw can reach, a few pixels apart. */
export function places(level, before = [], dry = false) {
  const f = start(level), seen = new Map();
  f.dry = dry;
  for (const a of before) f.place(a);
  for (let y = 250; y >= -230; y -= 12) for (let x = -300; x <= 470; x += 12) for (const high of [false, true]) {
    const v = launch({ x, y, high }), l = v && f.landing(v);
    if (!l || l.on.look === 'grass' || l.on.look === 'basket') continue;
    const key = Math.round(l.x / 9) + ',' + Math.round(l.y / 9);
    if (!seen.has(key)) seen.set(key, { aim: { x: Math.round(l.x), y: Math.round(l.y), high }, l });
  }
  // The aim is moved onto the landing point, which is what a player points at; it must still land there.
  return [...seen.values()].filter((s) => {
    const v = launch(s.aim), l = v && f.landing(v);
    return l && Math.hypot(l.x - s.l.x, l.y - s.l.y) < 14;
  }).map((s) => s.aim);
}

/** How often a plan still wins with aims a few pixels off and with other frame times. */
export function solid(level, aims, dry = false) {
  let tried = 0, won = 0;
  for (const [dx, dy] of [[0, 0], [7, 0], [-7, 0], [0, 7], [0, -7]]) for (let p = 0; p < PACE.length; p++) {
    tried++;
    if (play(level, aims.map((a, i) => ({ ...a, x: a.x + (i % 2 ? -dx : dx), y: a.y + dy })), p, { dry }).won) won++;
  }
  return won / tried;
}

/** Try plans with exactly n mochi: all of them when there are few, else a sample. */
export function search(level, n, budget, dry = false) {
  const one = places(level, [], dry), wins = [], all = one.length ** n <= budget;
  let seed = 7;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, pick = (list) => list[Math.floor(rnd() * list.length)];
  // Most throws of a sample go near something loose, where they can matter.
  const loose = start(level).things.filter((t) => !t.fixed);
  const useful = one.filter((a) => loose.some((t) => surface(t, a).d < 40));
  wins.tried = all ? one.length ** n : budget;
  for (let k = 0; k < wins.tried; k++) {
    let aims = [];
    if (all) for (let i = 0, q = k; i < n; i++, q = Math.floor(q / one.length)) aims.push(one[q % one.length]);
    else if (wins.length && rnd() < 0.3) { aims = [...pick(wins)]; aims[Math.floor(rnd() * n)] = pick(one); }
    else for (let i = 0; i < n; i++) aims.push(pick(useful.length && rnd() < 0.7 ? useful : one));
    if (play(level, aims, 0, { dry }).won) wins.push(aims);
  }
  return wins;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const which = process.argv[2] ?? 'all', budget = Number(process.argv[3] ?? 400);
  let bad = 0;
  LEVELS.forEach((level, i) => {
    if (which !== 'all' && +which !== i + 1) return;
    const line = [`level ${i + 1}`];
    let fine = true, solved = false;
    if (play(level, []).won) { fine = false; line.push('WINS WITHOUT MOCHI'); }
    for (let n = 1; n <= level.mochi; n++) {
      const wins = search(level, n, budget), step = Math.ceil(wins.length / 40);
      const some = wins.filter((_, k) => k % step === 0).map((aims) => ({ aims, s: solid(level, aims) })).sort((a, b) => b.s - a.s);
      const good = some.filter((b) => b.s >= 0.8);
      line.push(`${n} mochi: ${wins.length} of ${wins.tried} plans win, ${good.length} of ${some.length} looked at are reliable`);
      if (good.length > 1) solved = true;
      for (const g of good.slice(0, 2)) line.push('   ' + g.s.toFixed(2) + ' ' + JSON.stringify(g.aims.map((a) => [a.x, a.y, a.high ? 'high' : 'low'])));
    }
    // By chance a loose mochi may lie in the right place once; it must not do so reliably.
    const dry = search(level, level.mochi, budget, true), luck = dry.slice(0, 60).filter((aims) => solid(level, aims, true) >= 0.8).length;
    line.push(`without sticking: ${dry.length} of ${dry.tried} plans win, ${luck} reliable`);
    const hint = solid(level, level.aims);
    line.push(`hint: ${level.aims.length} mochi, wins ${Math.round(hint * 100)} %`);
    if (!solved || luck || hint < 0.8) fine = false;
    if (!fine) { bad++; line.push('NOT GOOD YET'); }
    console.log(line.join('\n  '));
  });
  process.exit(bad ? 1 : 0);
}
