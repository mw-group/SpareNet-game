// Gravewake (working title), a prototype of the fight: guard, deflect, shield parry, roll, resolve and the last rite,
// on one road from the graveyard to the gate of the market that never sleeps. Everything seen is built from plain
// blocks on purpose: this build is for the feel of the fight only. The story is in docs/souls-story/STORY.md.
//
// rules.ts   the fight itself, without pictures; check-fight.mjs plays it
// words.ts   every word, in Chinese, Japanese and English
// main.ts    title, the road as it is seen, figures, view, bars and messages

import { defineGame, type Actor, type Color, type Ctx, type UIBar, type UIText } from '../../../engine/api/core';
import { stage3d, type Part, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { DEG, Fight, PARRY_TO, ROAD, SORTS, angle, bearing, dist, turn, type Fighter, type Kind, type Wish } from './rules';
import { langOf, say, type Lang } from './words';

const W = 1280, H = 720;
const SIZE: Record<Kind, number> = { hero: 1, husk: 0.95, collector: 1.3, scale: 2.4 };
const SKIN: Record<Kind, { body: Color; head: Color; arm: Color; blade: Color; length: number }> = {
  hero: { body: '#cfc8b2', head: '#ead9c2', arm: '#b9b29c', blade: '#e8ecef', length: 1.15 },
  husk: { body: '#6f6657', head: '#938877', arm: '#6f6657', blade: '#4d463c', length: 0.45 },
  collector: { body: '#2c4a4d', head: '#8c9a92', arm: '#24393b', blade: '#b9953f', length: 1.7 },
  scale: { body: '#5c2e2a', head: '#a08a78', arm: '#4a2522', blade: '#c7a24a', length: 1.35 },
};
const WARN = '#ff9a3c', GRAB = '#b78cff';

// ───────── What stands on the road ─────────

function figure(stage: Stage3D, kind: Kind): void {
  const k = SIZE[kind], c = SKIN[kind];
  const parts: Part[] = [
    { kind: 'box', size: [0.2 * k, 0.8 * k, 0.24 * k], at: [-0.16 * k, 0.4 * k, 0], color: c.arm },
    { kind: 'box', size: [0.2 * k, 0.8 * k, 0.24 * k], at: [0.16 * k, 0.4 * k, 0], color: c.arm },
    { kind: 'box', size: [0.64 * k, 0.72 * k, 0.36 * k], at: [0, 1.16 * k, 0], color: c.body, bevel: 0.05 * k },
    { kind: 'sphere', radius: 0.2 * k, at: [0, 1.72 * k, 0], color: c.head },
    // The face: all that is left of a person looks ahead.
    { kind: 'box', size: [0.2 * k, 0.07 * k, 0.08 * k], at: [0, 1.75 * k, 0.17 * k], color: '#1c1c1c' },
  ];
  if (kind === 'collector') parts.push({ kind: 'box', size: [0.7 * k, 0.08 * k, 0.08 * k], at: [0, 1.5 * k, -0.26 * k], color: '#b9953f' }, { kind: 'cylinder', radius: 0.16 * k, height: 0.05 * k, at: [-0.33 * k, 1.25 * k, -0.26 * k], color: '#b9953f' }, { kind: 'cylinder', radius: 0.16 * k, height: 0.05 * k, at: [0.33 * k, 1.25 * k, -0.26 * k], color: '#b9953f' });
  if (kind === 'scale') parts.push({ kind: 'box', size: [1.5 * k, 0.1 * k, 0.1 * k], at: [0, 1.52 * k, 0], color: '#c7a24a' }, { kind: 'cylinder', radius: 0.3 * k, height: 0.06 * k, at: [-0.72 * k, 1.0 * k, 0], color: '#c7a24a' }, { kind: 'cylinder', radius: 0.3 * k, height: 0.06 * k, at: [0.72 * k, 1.0 * k, 0], color: '#c7a24a' });
  stage.model('body-' + kind, parts);
  const arm = (name: string, blade: Color, bright: boolean): void => stage.model(name, [
    { kind: 'box', size: [0.15 * k, 0.15 * k, 0.6 * k], at: [0, 0, 0.3 * k], color: c.arm },
    { kind: 'box', size: [0.09 * k, 0.09 * k, c.length * k], at: [0, 0, (0.6 + c.length / 2) * k], color: blade, bright },
  ], bright ? 'shine' : 'solid');
  arm('arm-' + kind, c.blade, false); arm('arm-' + kind + '-warn', WARN, true); arm('arm-' + kind + '-grab', GRAB, true);
}

function build(stage: Stage3D): void {
  stage.model('ground', [{ kind: 'box', size: [32, 0.4, 20.2], at: [0, -0.2, 0], color: '#3e443f' }]);
  stage.model('path', [{ kind: 'box', size: [5, 0.06, 20.2], at: [0, 0.03, 0], color: '#56564e' }]);
  for (let z = 0; z <= 120; z += 20) { stage.add('ground', { z }); stage.add('path', { z }); }
  ROAD.walls.forEach((w, i) => {
    const high = i < 8, h = high ? 3.4 : 1.25;
    stage.model('wall' + i, [{ kind: 'box', size: [w.x1 - w.x0, h, w.z1 - w.z0], at: [0, h / 2, 0], color: high ? '#2e3235' : '#737773', bevel: high ? 0 : 0.08 }]);
    stage.add('wall' + i, { x: (w.x0 + w.x1) / 2, z: (w.z0 + w.z1) / 2 });
  });
  stage.model('stone', [{ kind: 'box', size: [0.7, 1.0, 0.18], at: [0, 0.5, 0], color: '#7d817c', bevel: 0.06 }]);
  stage.model('own', [{ kind: 'box', size: [0.42, 0.55, 0.12], at: [0, 0.27, 0], color: '#a9ada6', bevel: 0.04 }]);
  for (let i = 0; i < 18; i++) stage.add('stone', { x: (i % 2 ? 1 : -1) * (10.5 + (i * 7 % 5) * 0.8), z: -5 + i * 2.4, ry: (i * 37 % 30) - 15 });
  stage.model('grave', [
    { kind: 'sphere', radius: 1, scale: [0.9, 0.22, 1.5], at: [0, 0.05, 0], color: '#5b4d3d' },
    { kind: 'box', size: [0.9, 1.0, 0.2], at: [0, 0.5, -1.4], color: '#9a9e98', bevel: 0.08 },
    { kind: 'box', size: [0.18, 0.18, 0.18], at: [0.55, 0.3, -1.2], color: '#ffe0a8', bright: true },
  ], { lamps: [{ at: [0.55, 0.5, -1.0], color: '#ffd9a0', radius: 5, power: 1.1 }] });
  stage.model('keeper', [
    { kind: 'box', size: [0.7, 1.3, 0.5], at: [0, 0.65, 0], color: '#4a463f', bevel: 0.08 },
    { kind: 'sphere', radius: 0.2, at: [0, 1.5, 0], color: '#c9b9a2' },
    { kind: 'cylinder', radius: 0.36, top: 0.1, height: 0.3, at: [0, 1.78, 0], color: '#2b2925' },
    { kind: 'box', size: [0.07, 1.7, 0.07], at: [0.5, 0.85, 0.1], color: '#6b5a44' },
    { kind: 'box', size: [0.3, 0.36, 0.05], at: [0.5, 1.72, 0.1], color: '#8f9396' },
  ]);
  stage.model('tag', [{ kind: 'box', size: [0.26, 0.04, 0.16], at: [0, 0.1, 0], color: '#d9dde0', bright: true }, { kind: 'sphere', radius: 0.5, scale: [1, 0.15, 1], at: [0, 0.03, 0], color: '#6a5a48' }]);
  stage.model('lamp', [{ kind: 'cylinder', radius: 0.07, height: 2.6, at: [0, 1.3, 0], color: '#2a2a2a' }, { kind: 'box', size: [0.34, 0.4, 0.34], at: [0, 2.75, 0], color: '#ffcf7a', bright: true }], 'shine');
  for (const z of [44, 58, 72, 86, 100]) for (const x of [-4.2, 4.2]) stage.add('lamp', { x, z });
  // The market behind the last wall: the only warm light there is. "Walk towards the lamps."
  stage.model('market', [-9, -5.5, -2, 2, 5.5, 9].map((x, i): Part => ({ kind: 'box', size: [1.4, 1.1 + (i % 3) * 0.5, 0.3], at: [x, 4.4 + (i % 2) * 1.2, 0], color: i % 2 ? '#ffb85a' : '#ffd98a', bright: true })), 'shine');
  stage.add('market', { z: 113 });
  stage.model('mist', [{ kind: 'box', size: [7.2, 3.4, 0.5], at: [0, 1.7, 0], color: '#cdd6e8a0' }], 'clear');
  stage.model('soil', [{ kind: 'sphere', radius: 0.28, at: [0, 0.55, 0], color: '#9be0b4', bright: true }], 'shine');
  stage.model('spark', [{ kind: 'sphere', radius: 0.3, color: '#ffe7b0' }], 'glow');
  stage.model('mark', [{ kind: 'sphere', radius: 0.16, scale: [1, 1.5, 1], color: '#ff5a48', bright: true }], 'shine');
  stage.model('shield', [{ kind: 'box', size: [0.52, 0.74, 0.08], at: [0, 0, 0], color: '#8d9194', bevel: 0.05 }]);
  (Object.keys(SIZE) as Kind[]).forEach((k) => figure(stage, k));
}

/** One body on the stage, posed from what its fighter does. */
class Figure {
  root: Thing; arm: Thing; shield: Thing | null = null; mark: Thing;
  private shown = '';
  constructor(private stage: Stage3D, public f: Fighter) {
    const k = SIZE[f.kind];
    this.root = stage.add('body-' + f.kind, { x: f.x, z: f.z, ry: f.face });
    this.arm = stage.add('arm-' + f.kind, { parent: this.root, x: 0.42 * k, y: 1.36 * k, z: 0.05 * k });
    if (f.kind === 'hero') this.shield = stage.add('shield', { parent: this.root, x: -0.46, y: 1.15, z: 0.12 });
    this.mark = stage.add('mark', { parent: this.root, y: 2.25 * k, visible: false });
  }

  pose(guard: number): void {
    const f = this.f, k = SIZE[f.kind], m = f.move, root = this.root;
    root.x = f.x; root.z = f.z; root.ry = f.face;
    // Standing, crouched in a roll, kneeling with broken resolve, lying.
    const tall = f.stance === 'dead' ? Math.max(0.14, 1 - f.t * 4) : f.stance === 'broken' ? 0.62 : f.stance === 'roll' ? 0.5 : f.stance === 'heal' ? 0.85 : 1;
    root.scale(1, tall, 1);
    this.mark.visible = f.stance === 'broken' && f.kind !== 'hero';
    let swing = 28, lift = -38, reach = 0.05 * k, look = 'arm-' + f.kind;
    if (m && f.stance === 'windup') {
      const p = Math.min(1, f.t / m.windup), e = p * p * (3 - 2 * p);
      if (m.arc < 45 || m.grab) { reach -= 0.55 * k * e; lift = -38 + 30 * e; } else { swing = 28 + 95 * e; lift = -38 - 30 * e; }
      if (f.kind !== 'hero') look += m.grab ? '-grab' : '-warn';
    } else if (m && (f.stance === 'strike' || f.stance === 'recover')) {
      const t = f.stance === 'strike' ? 0 : f.t, cut = Math.min(1, t / 0.1), back = Math.min(1, Math.max(0, (t - 0.1) / Math.max(0.1, m.recover - 0.1)));
      if (m.arc < 45 || m.grab) { reach += (-0.55 + 1.25 * cut - 0.7 * back) * k; lift = -8 - 30 * back; } else { swing = 123 - 205 * cut + 110 * back; lift = -68 + 63 * cut - 33 * back; }
    }
    if (f.stance === 'broken' || f.stance === 'dead') { swing = 80; lift = 20; }
    this.arm.ry = swing; this.arm.rx = lift; this.arm.z = reach;
    if (look !== this.shown) { this.arm.model(look); this.shown = look; }
    if (this.shield) {
      const up = f.stance === 'parry' ? (f.t < PARRY_TO ? 2 : 1) : guard >= 0 ? 1 : 0;
      this.shield.x = up ? -0.12 : -0.46; this.shield.z = up === 2 ? 0.8 : up ? 0.5 : 0.12; this.shield.y = up === 2 ? 1.3 : 1.15;
      this.shield.scale(up === 2 ? 1.3 : 1);
    }
  }
  remove(): void { this.root.remove(); }
}

// ───────── The game scene ─────────

interface Play {
  ctx: Ctx; lang: Lang; stage: Stage3D; fight: Fight;
  hero: Figure; foes: Figure[]; sparks: { thing: Thing; t: number; big: number }[];
  cam: number; target: Fighter | null; auto: boolean;
  hp: UIBar; stamina: UIBar; resolve: UIBar; info: UIText; ask: UIText; help: UIText;
  banner: Actor; bannerFor: number;
  foeBack: Actor; foeHp: Actor; foeName: Actor;
  mist: Thing; soil: Thing; tag: Thing | null; own: Thing[];
  talks: number; busy: boolean; helpFor: number;
  /** The mouse was caught in the last frame: when the player frees it with Esc, the game pauses. */
  held: boolean;
}
let play: Play | null = null;

function enterPlay(ctx: Ctx): void {
  const lang = langOf(ctx.platform.lang);
  const stage = stage3d(ctx, {
    sky: { top: '#161b26', horizon: '#4a4f5e', bottom: '#2a2d33' }, fog: { color: '#3a3f4b', near: 35, far: 170 },
    light: { dir: [-0.4, -1, 0.5], sun: 0.75, ambient: 0.5 },
  });
  build(stage);
  let seed = 20261224;
  const fight = new Fight(ROAD, () => (seed = (seed * 48271) % 2147483647) / 2147483647);
  ROAD.graves.forEach((g) => stage.add('grave', { x: g.x, z: g.z, ry: g.face }));
  stage.add('keeper', { x: 3.4, z: 3.2, ry: 215 });
  const bar = (dy: number, width: number, color: Color): UIBar => ctx.ui.bar({ anchor: 'top-left', dx: 24, dy, width, height: 14, color, value: 1 });
  const rect = (w: number, h: number, color: Color, layer: number): Actor => ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: w, height: h, color }, layer });
  const p: Play = {
    ctx, lang, stage, fight, hero: new Figure(stage, fight.hero), foes: [], sparks: [],
    cam: 0, target: null, auto: false,
    hp: bar(-24, 330, '#b9483d'), stamina: bar(-46, 260, '#5fa36a'),
    resolve: ctx.ui.bar({ anchor: 'bottom', dy: 150, width: 300, height: 10, color: '#e2a83a', value: 0 }),
    info: ctx.ui.text({ anchor: 'top-left', dx: 24, dy: -84, text: '', size: 22, color: '#e8e2d2', align: 'left', outline: { color: '#000000', width: 3 } }),
    ask: ctx.ui.text({ anchor: 'bottom', dy: 200, text: '', size: 26, color: '#ffe7b0', outline: { color: '#000000', width: 4 } }),
    help: ctx.ui.text({ anchor: 'bottom', dy: 28, text: '', size: 19, color: '#d8d8d8', width: 1180, align: 'center', outline: { color: '#000000', width: 3 } }),
    banner: ctx.world.spawn({ x: 0, y: 150, text: { text: '', size: 32, color: '#ffe7b0', outline: { color: '#000000', width: 5 }, align: 'center', width: 1000 }, layer: 30 }), bannerFor: 0,
    foeBack: rect(124, 13, '#000000a0', 20), foeHp: rect(120, 8, '#b9483d', 21),
    foeName: ctx.world.spawn({ x: 0, y: 0, text: { text: '', size: 20, color: '#f0e8d8', outline: { color: '#000000', width: 3 }, align: 'center' }, layer: 22 }),
    mist: stage.add('mist', { z: ROAD.mist + 0.5 }), soil: stage.add('soil', { visible: false }),
    tag: stage.add('tag', { x: -11.5, z: 55.5 }), own: [],
    talks: 0, busy: false, helpFor: 18, held: false,
  };
  for (let i = 0; i < 6; i++) p.sparks.push({ thing: stage.add('spark', { visible: false }), t: 9, big: 1 });
  ctx.ui.button({ anchor: 'top-right', dx: -20, dy: -20, label: 'II', onTap: () => void pause(p) });
  p.help.set(say(lang, ctx.input.device === 'touch' ? 'touch' : 'keys'));
  // The mouse turns the view: it is caught at the first click and freed with Esc.
  ctx.input.capture(true);
  play = p;
  figures(p);
  ctx.platform.event('level_start', { road: 1 });
}

/** The fight makes new fighters when the road fills again: give each a body. */
function figures(p: Play): void {
  if (p.foes.length === p.fight.foes.length && p.foes.every((g, i) => g.f === p.fight.foes[i])) return;
  p.foes.forEach((g) => g.remove());
  p.foes = p.fight.foes.map((f) => new Figure(p.stage, f));
  p.target = null;
}

async function pause(p: Play): Promise<void> {
  if (p.busy) return;
  p.busy = true;
  let pick = 1;
  // The middle button switches and the sheet comes again, so that one sees what it is set to.
  while (pick === 1) pick = await p.ctx.ui.dialog({
    title: say(p.lang, 'paused'),
    buttons: [say(p.lang, 'resume'), say(p.lang, p.fight.immortal ? 'immortalOn' : 'immortalOff'), say(p.lang, 'toTitle')], back: 0,
  }).then((i) => { if (i === 1) p.fight.immortal = !p.fight.immortal; return i; });
  p.busy = false; p.held = false;
  if (pick === 2) p.ctx.goto('title');
}

async function tell(p: Play, title: string, text: string): Promise<void> {
  p.busy = true;
  await p.ctx.ui.dialog({ title: say(p.lang, title), text: say(p.lang, text), buttons: [say(p.lang, 'ok')] });
  p.busy = false; p.held = false;
}

function banner(p: Play, key: string, seconds = 1.4): void {
  p.banner.setText(say(p.lang, key)); p.banner.alpha = 1; p.bannerFor = seconds;
}

function spark(p: Play, at: { x: number; z: number }, height: number, big: number): void {
  const s = p.sparks.reduce((a, b) => (b.t > a.t ? b : a));
  s.thing.x = at.x; s.thing.y = height; s.thing.z = at.z; s.thing.visible = true; s.t = 0; s.big = big;
}

function updatePlay(ctx: Ctx, dt: number): void {
  const p = play;
  if (!p || p.busy) return;
  const { fight, lang } = p, h = fight.hero, input = ctx.input;
  if (input.pressed('menu') || (p.held && !input.captured)) { p.held = false; void pause(p); return; }
  p.held = input.captured;

  // Whom the hero keeps in view: the nearest one that has noticed him, unless the player let go.
  // With mouse and keys he chooses himself (middle button or F: the one nearest to where the view looks, again to
  // let go). With thumbs there is no room for that: the nearest one that has noticed him is watched by itself.
  p.auto = input.device === 'touch';
  if (p.target && (p.target.stance === 'dead' || dist(h, p.target) > 20)) p.target = null;
  if (input.pressed('lock')) {
    if (p.target) p.target = null;
    else if (h.stance !== 'dead') {
      const off = (f: Fighter): number => dist(h, f) + Math.abs(angle(bearing(h, f) - p.cam)) * 0.12;
      p.target = fight.foes.filter((f) => f.stance !== 'dead' && dist(h, f) < 18 && Math.abs(angle(bearing(h, f) - p.cam)) < 75).sort((a, b) => off(a) - off(b))[0] ?? null;
    }
  } else if (p.auto && !p.target && h.stance !== 'dead') {
    const near = fight.foes.filter((f) => f.stance !== 'dead' && f.alert && dist(h, f) < 13).sort((a, b) => dist(a, h) - dist(b, h))[0];
    if (near) p.target = near;
  }

  // The view: behind the hero, turned towards the one he watches, or by hand.
  const turnBy = input.stick('cam').x * 130 * dt + input.look.x;
  const stick = input.stick('move'), going = Math.hypot(stick.x, stick.y) > 0.2;
  if (p.target) p.cam = turn(p.cam, bearing(h, p.target), (Math.abs(angle(bearing(h, p.target) - p.cam)) * 3 + 20) * dt);
  else if (turnBy !== 0) p.cam += turnBy;
  else if (going) p.cam = turn(p.cam, h.face, Math.abs(Math.sin(angle(h.face - p.cam) / DEG)) * 26 * dt);
  const a = p.cam / DEG, sin = Math.sin(a), cos = Math.cos(a);

  const wish: Wish = {
    x: stick.x * cos + stick.y * sin, z: -stick.x * sin + stick.y * cos,
    cut: input.pressed('cut'), guard: input.down('guard'), parry: input.pressed('parry'), roll: input.pressed('roll'), heal: input.pressed('heal'),
    target: p.target,
  };
  const length = Math.hypot(wish.x, wish.z);
  if (length > 1) { wish.x /= length; wish.z /= length; }
  fight.step(dt, wish);
  figures(p);

  for (const n of fight.news) {
    const onHero = n.on === h;
    if (n.what === 'hit') spark(p, n.on, 1.2 * SIZE[n.on.kind], 0.8);
    else if (n.what === 'deflected') { spark(p, h, 1.3, 1.5); banner(p, 'deflected', 0.7); ctx.platform.event('deflect'); }
    else if (n.what === 'staggered') banner(p, 'staggered', 1.6);
    else if (n.what === 'parried') { spark(p, h, 1.3, 2); banner(p, 'parried', 1.6); ctx.platform.event('parry'); }
    else if (n.what === 'guarded') spark(p, n.by, 1.2 * SIZE[n.by.kind], 0.5);
    else if (n.what === 'broken') banner(p, onHero ? 'heroBroken' : 'broken', 2.2);
    else if (n.what === 'grabbed') banner(p, 'grabbed', 2.4);
    else if (n.what === 'tired') banner(p, 'tired', 1);
    else if (n.what === 'laid' && n.on.kind !== 'husk') banner(p, n.on.stance === 'dead' ? 'laid' : 'again', 2);
    else if (n.what === 'died') { banner(p, 'died', 3); ctx.platform.event('game_over', { by: n.by.kind, deaths: fight.deaths + 1 }); }
    else if (n.what === 'woke') {
      banner(p, fight.drop ? 'dropped' : 'woke', 3.5);
      // One more small stone with the same number, for every time he came back.
      if (p.own.length < 40) { const i = p.own.length; p.own.push(p.stage.add('own', { x: -3.2 - (i % 8) * 0.8, z: -2 - Math.floor(i / 8) * 1.1, ry: (i * 53 % 20) - 10 })); }
    }
    else if (n.what === 'picked') banner(p, 'picked', 2);
    else if (n.what === 'rested') banner(p, 'rested', 3.5);
    else if (n.what === 'closed') banner(p, 'closed', 2.5);
    else if (n.what === 'won') { ctx.platform.event('level_end', { deaths: fight.deaths }); void tell(p, 'won', 'wonText'); }
  }
  fight.news.length = 0;

  // Things at hand: a grave, the keeper, the tag.
  const grave = ROAD.graves.findIndex((g) => dist(h, g) < 2.6);
  const keeper = dist(h, { x: 3.4, z: 3.2 }) < 2.8, tag = !!p.tag && dist(h, { x: -11.5, z: 55.5 }) < 2;
  const calm = h.stance === 'idle' && !fight.foes.some((f) => f.alert && f.stance !== 'dead');
  const what = !calm ? '' : keeper ? 'askKeeper' : tag ? 'askTag' : grave >= 0 ? 'askGrave' : '';
  p.ask.set(what ? say(lang, what) : '');
  if (what && input.pressed('use')) {
    if (what === 'askGrave') fight.rest(grave);
    else if (what === 'askTag') { p.tag?.remove(); p.tag = null; void tell(p, 'tag', 'tagText'); }
    else { const line = fight.won ? 'keeper4' : fight.deaths > 0 && p.talks > 0 ? 'keeper3' : p.talks === 0 ? 'keeper1' : 'keeper2'; p.talks++; void tell(p, 'keeper', line); }
  }

  // Pictures.
  p.hero.pose(h.guard);
  for (const g of p.foes) g.pose(-1);
  for (const s of p.sparks) {
    if (s.t > 0.25) { s.thing.visible = false; continue; }
    s.t += dt; s.thing.scale(s.big * (0.4 + s.t * 5));
  }
  p.mist.visible = !fight.won;
  p.soil.visible = !!fight.drop;
  if (fight.drop) { p.soil.x = fight.drop.x; p.soil.z = fight.drop.z; }
  // A little above and to the right of him, so that whoever he watches is seen past his shoulder.
  const eye = { x: h.x - sin * 6.6 + cos * 2.1, y: 4.5, z: h.z - cos * 6.6 - sin * 2.1 };
  p.stage.view.look(eye, { x: h.x + sin * 4.5, y: 1.0, z: h.z + cos * 4.5 });

  // Bars and words.
  p.hp.set(h.hp / SORTS.hero.hp); p.stamina.set(Math.max(0, h.stamina) / 100);
  p.resolve.set(h.resolve / SORTS.hero.resolve); p.resolve.visible = h.resolve > 1;
  p.info.set(`${say(lang, 'flasks')} ${h.flasks}    ${say(lang, 'soil')} ${h.soil}    ${say(lang, 'deaths')} ${fight.deaths}${fight.immortal ? '    ' + say(lang, 'immortal') : ''}`);
  if (p.bannerFor > 0) { p.bannerFor -= dt; p.banner.alpha = Math.min(1, Math.max(0, p.bannerFor * 2)); }
  if (p.helpFor > 0) { p.helpFor -= dt; if (p.helpFor <= 0) p.help.set(''); }
  const t = p.target, at = t ? p.stage.toScreen(t.x, 2.1 * SIZE[t.kind] + 0.35, t.z) : null, seen = !!t && !!at;
  for (const one of [p.foeBack, p.foeHp, p.foeName]) one.visible = seen;
  if (t && at) {
    const s = SORTS[t.kind], life = Math.max(0, t.hp / s.hp);
    p.foeBack.x = at.x; p.foeBack.y = at.y;
    p.foeHp.scaleX = life; p.foeHp.x = at.x - 60 * (1 - life); p.foeHp.y = at.y;
    p.foeName.x = at.x; p.foeName.y = at.y + 22;
    p.foeName.setText(say(lang, t.kind) + (s.lives > 1 ? '  ' + '◆'.repeat(s.lives - t.life) : ''));
  }
}

// ───────── Title ─────────

function enterTitle(ctx: Ctx): void {
  const lang = langOf(ctx.platform.lang);
  play = null;
  ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 2, height: H * 2, color: '#15181d' }, layer: -5 });
  ctx.ui.text({ anchor: 'center', dy: 170, text: say(lang, 'title'), size: 96, color: '#e8e2d2', bold: true, spacing: 12 });
  ctx.ui.text({ anchor: 'center', dy: 86, text: say(lang, 'sub'), size: 26, color: '#b7a77a' });
  ctx.ui.button({ anchor: 'center', dy: -20, label: say(lang, 'start'), onTap: () => ctx.goto('play') });
  ctx.ui.text({ anchor: 'center', dy: -150, text: say(lang, ctx.input.device === 'touch' ? 'touch' : 'keys'), size: 21, color: '#c8c8c8', width: 1060, align: 'center' });
  ctx.ui.text({ anchor: 'bottom', dy: 40, text: say(lang, 'note'), size: 18, color: '#8a8a8a' });
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: {},
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'wasd' },
    cam: { kind: 'stick', label: 'View', keys: 'arrows', axes: 'horizontal' },
    cut: { kind: 'button', label: 'Cut', keys: ['KeyJ', 'Mouse0'] },
    guard: { kind: 'button', label: 'Deflect', keys: ['Mouse2', 'KeyK'] },
    parry: { kind: 'button', label: 'Parry', keys: ['KeyL', 'KeyQ'] },
    roll: { kind: 'button', label: 'Roll', keys: ['Space'] },
    heal: { kind: 'button', label: 'Flask', keys: ['KeyR'] },
    use: { kind: 'button', label: 'Use', keys: ['KeyE', 'Enter'] },
    lock: { kind: 'button', label: 'Lock', keys: ['Mouse1', 'KeyF'] },
    menu: { kind: 'button', label: 'Pause', keys: ['KeyP'] },
  },
  start: 'title',
  scenes: {
    title: { controls: 'none', enter: enterTitle, update: (ctx) => { if (ctx.input.pressed('use')) ctx.goto('play'); } },
    play: { controls: ['move', 'cut', 'guard', 'parry', 'roll', 'heal', 'use'], enter: enterPlay, update: updatePlay, leave: () => { play = null; } },
  },
});
