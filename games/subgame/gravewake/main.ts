// Gravewake (working title): a test subject wakes in a graveyard, again and again, and takes from six houses the
// thing each of them built its deathlessness on. Guard, deflect, shield parry, roll; one world of thirteen regions that
// hang together like a maze in three storeys. Everything seen is built from plain blocks on purpose.
// The story is in docs/souls-story/STORY.md.
//
// rules.ts   the fight and the ground, without pictures      check-fight.mjs, check-world.mjs play them
// sorts.ts   everybody one meets                              world.ts   the one world, its doors, lifts and things
// gear.ts    levels, weapons, what is kept between sittings   view.ts    how all of it is seen
// words.ts   the words of the interface                       lore.ts    names, things, people and what they say
// main.ts    title, the scene, bars, menus, endings

import { defineGame, type Actor, type Color, type Ctx, type UIBar, type UIText } from '../../../engine/api/core';
import { stage3d, type Mood, type Stage3D, type Thing } from '../../../engine/api/stage3d';
import { story, type Story } from '../../../engine/api/story';
import { DEG, Fight, STRAIN, angle, bearing, dist, near, turn, type Fighter, type Spot, type Wish } from './rules';
import { LOOK, SORTS } from './sorts';
import { DOORS, ITEMS, LINKS, NPCS, REGIONS, WORLD, regionAt, type Link } from './world';
import { CORES, DROPS, MAX_UP, STATS, TAGS, build, fresh, kindOf, level, levelCost, load, upCost, type State } from './gear';
import { Figure, across, buildWorld, newStage } from './view';
import { langOf, say, type Lang } from './words';
import { ending, lines, text } from './lore';

const W = 1280, H = 720, SAVE = 'gravewake-1';

const sky = (top: Color, horizon: Color, fog: Color, near: number, far: number, tint: Color = '#ffffff'): Mood => ({ sky: { top, horizon, bottom: fog }, fog: { color: fog, near, far }, tint });
const MOODS: Record<string, Mood> = {
  yard: sky('#161b26', '#4a4f5e', '#3a3f4b', 30, 150),
  market: sky('#1a1420', '#6a4630', '#3a2c28', 28, 130, '#ffe8d0'),
  manor: sky('#1c1a26', '#4a4458', '#34303e', 26, 120, '#e8e0f0'),
  garden: sky('#16241c', '#4a6a4c', '#2e4434', 24, 110, '#e0f4d8'),
  ice: sky('#0c1620', '#1c3444', '#14242e', 16, 80, '#d0e8ff'),
  temple: sky('#8aa0b8', '#e8dcc0', '#cfc8b4', 40, 180),
  tower: sky('#1a2a30', '#5a8088', '#38525a', 30, 140, '#d8f4f0'),
  bridge: sky('#5a7088', '#c8c4b4', '#a8a8a0', 40, 170),
  hall: sky('#d8d4c8', '#f4f0e4', '#e8e4d8', 30, 120),
  catacombs: sky('#0e0d0c', '#2e2a24', '#1c1a17', 14, 70, '#f0e4d0'),
  sewer: sky('#0c120e', '#2a3a2c', '#18221a', 14, 70, '#dcecd8'),
  forest: sky('#121c16', '#3c5a40', '#243828', 20, 95, '#e0f4d8'),
  archive: sky('#14100c', '#4a3a28', '#2a2018', 16, 80, '#ffe8c8'),
};

interface Play {
  ctx: Ctx; lang: Lang; stage: Stage3D; story: Story; fight: Fight; state: State;
  hero: Figure; bodies: Map<Fighter, Figure>; sparks: { thing: Thing; t: number; big: number }[]; bolts: Thing[];
  cam: number; eyeY: number; heroY: number; target: Fighter | null;
  hp: UIBar; stamina: UIBar; strain: UIBar; info: UIText; ask: UIText; help: UIText;
  banner: Actor; bannerFor: number;
  foeBack: Actor; foeHp: Actor; foeName: Actor; aim: Thing;
  bossBack: Actor; bossHp: Actor; bossName: Actor;
  soil: Thing; own: Thing[]; doors: Map<string, Thing>; things: Map<string, Thing>; mists: { yard: number; thing: Thing }[]; veil: Thing;
  region: number; busy: boolean; helpFor: number; saveIn: number;
  /** The mouse was caught in the last frame: when the player frees it with Esc, the game pauses. */
  held: boolean;
}
let play: Play | null = null;

const saved = (ctx: Ctx): State | null => { const s = ctx.save.get<State | null>(SAVE, null); return s ? { ...fresh(), ...s } : null; };

function keep(p: Play): void {
  const { fight, state } = p;
  state.laid = [...fight.laid]; state.doors = [...fight.doors]; state.soil = fight.hero.soil; state.deaths = fight.deaths;
  state.drop = fight.drop; state.grave = fight.grave; state.immortal = fight.immortal;
  p.ctx.save.set(SAVE, state);
}

function enterPlay(ctx: Ctx): void {
  const lang = langOf(ctx.platform.lang), state = saved(ctx) ?? fresh();
  const stage = stage3d(ctx, { ...MOODS.yard, light: { dir: [-0.4, -1, 0.5], sun: 0.75, ambient: 0.5 } });
  newStage();
  buildWorld(stage);
  let seed = 20261224 + state.deaths * 7919;
  const fight = new Fight(WORLD, SORTS, build(state), () => (seed = (seed * 48271) % 2147483647) / 2147483647, new Set(state.laid), new Set(state.doors), state.grave);
  fight.hero.soil = state.soil; fight.drop = state.drop; fight.deaths = state.deaths; fight.immortal = state.immortal;
  const bar = (dy: number, width: number, color: Color): UIBar => ctx.ui.bar({ anchor: 'top-left', dx: 24, dy, width, height: 14, color, value: 1 });
  const rect = (w: number, h: number, color: Color, layer: number): Actor => ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: w, height: h, color }, layer });
  const label = (size: number, layer: number): Actor => ctx.world.spawn({ x: 0, y: 0, text: { text: '', size, color: '#f0e8d8', outline: { color: '#000000', width: 3 }, align: 'center' }, layer });
  const gate = LINKS.find((l) => l.kind === 'gate') as Link;
  const p: Play = {
    ctx, lang, stage, story: story(ctx, { speed: 60 }), fight, state,
    hero: new Figure(stage, fight.hero), bodies: new Map(), sparks: [], bolts: [],
    cam: fight.hero.face, eyeY: fight.hero.y + 4.5, heroY: fight.hero.y, target: null,
    hp: bar(-24, 330, '#b9483d'), stamina: bar(-46, 260, '#5fa36a'),
    strain: ctx.ui.bar({ anchor: 'bottom', dy: 150, width: 300, height: 10, color: '#e2a83a', value: 0 }),
    info: ctx.ui.text({ anchor: 'top-left', dx: 24, dy: -84, text: '', size: 22, color: '#e8e2d2', align: 'left', outline: { color: '#000000', width: 3 } }),
    ask: ctx.ui.text({ anchor: 'bottom', dy: 200, text: '', size: 26, color: '#ffe7b0', outline: { color: '#000000', width: 4 } }),
    help: ctx.ui.text({ anchor: 'bottom', dy: 28, text: '', size: 19, color: '#d8d8d8', width: 1180, align: 'center', outline: { color: '#000000', width: 3 } }),
    banner: ctx.world.spawn({ x: 0, y: 150, text: { text: '', size: 32, color: '#ffe7b0', outline: { color: '#000000', width: 5 }, align: 'center', width: 1000 }, layer: 30 }), bannerFor: 0,
    foeBack: rect(124, 13, '#000000a0', 20), foeHp: rect(120, 8, '#b9483d', 21), foeName: label(20, 22), aim: stage.add('aim', { visible: false }),
    bossBack: rect(708, 18, '#000000a0', 20), bossHp: rect(700, 10, '#b9483d', 21), bossName: label(24, 22),
    soil: stage.add('soil', { visible: false }), own: [], doors: new Map(), things: new Map(), mists: [],
    veil: stage.add('veil', { x: gate.a.x, y: gate.a.y, z: gate.a.z, visible: false }),
    region: -1, busy: false, helpFor: state.deaths === 0 && state.laid.length === 0 ? 18 : 0, saveIn: 10, held: false,
  };
  for (let i = 0; i < 6; i++) p.sparks.push({ thing: stage.add('spark', { visible: false }), t: 9, big: 1 });
  for (let i = 0; i < 8; i++) p.bolts.push(stage.add('bolt', { visible: false }));
  for (const d of DOORS) if (!fight.doors.has(d.key)) p.doors.set(d.key, across(stage, 'door', d.at, d.along, d.wide));
  for (const i of ITEMS) if (!state.have.includes(i.what)) p.things.set(i.key, stage.add('thing', { x: i.x, y: i.y, z: i.z }));
  WORLD.yards.forEach((y, i) => y.gates.forEach((g) => {
    const along = g.x1 - g.x0 > g.z1 - g.z0 ? 'x' : 'z';
    p.mists.push({ yard: i, thing: across(stage, 'mist', { x: (g.x0 + g.x1) / 2, y: g.y0, z: (g.z0 + g.z1) / 2 }, along, along === 'x' ? g.x1 - g.x0 : g.z1 - g.z0) });
  }));
  for (const n of NPCS) stage.add(n.key === 'keeper' || n.key === 'mason' ? 'npc-' + n.key : 'npc', { x: n.x, y: n.y, z: n.z, ry: n.face });
  for (let i = 0; i < Math.min(40, state.deaths); i++) stone(p);
  ctx.ui.button({ anchor: 'top-right', dx: -20, dy: -20, label: 'II', onTap: () => void pause(p) });
  if (p.helpFor > 0) p.help.set(say(lang, ctx.input.device === 'touch' ? 'touch' : 'keys'));
  // The mouse turns the view: it is caught at the first click and freed with Esc.
  ctx.input.capture(true);
  play = p;
  ctx.platform.event('level_start', { deaths: state.deaths, laid: state.laid.length });
}

/** One more small stone with the same number, for every time he came back. */
function stone(p: Play): void {
  const i = p.own.length;
  if (i < 40) p.own.push(p.stage.add('own', { x: -3.4 - (i % 8) * 0.8, z: -3 - Math.floor(i / 8) * 1.1, ry: (i * 53 % 20) - 10 }));
}

// ───────── Sheets: everything that stops the game and asks ─────────

/** Run something that asks the player, with the game held still and the mouse free. */
async function hold(p: Play, what: () => Promise<void>): Promise<void> {
  if (p.busy) return;
  p.busy = true; p.ctx.input.capture(false);
  try { await what(); } finally {
    if (play === p) { keep(p); p.busy = false; p.held = false; p.ctx.input.capture(true); }
  }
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
  keep(p);
  p.busy = false; p.held = false;
  if (pick === 2) p.ctx.goto('title');
}

/** A list of any length, five rows a page. Resolves to the index, or -1. */
async function list(p: Play, title: string, rows: string[], dead: boolean[] = []): Promise<number> {
  for (let from = 0; ;) {
    const page = rows.slice(from, from + 5), more = rows.length > 5, off = page.map((_, i) => !!dead[from + i]);
    const got = await p.story.pick(more ? [...page, say(p.lang, 'more')] : page, { title, back: say(p.lang, 'back'), dead: more ? [...off, false] : off });
    if (got < 0) return -1;
    if (more && got === page.length) { from = from + 5 >= rows.length ? 0 : from + 5; continue; }
    return from + got;
  }
}

const name = (p: Play, id: string): string => text(p.lang, id).name + (kindOf(id) === 'weapon' && p.state.up[id] ? ' +' + p.state.up[id] : '');
const show = (p: Play, id: string): Promise<void> => p.story.read(text(p.lang, id).text, { title: name(p, id) });

/** Take something up: it is his from now on, and he looks at it once. */
async function take(p: Play, ids: string[]): Promise<void> {
  for (const id of ids) { if (!p.state.have.includes(id)) p.state.have.push(id); await show(p, id); }
  p.fight.build = build(p.state);
}

async function levels(p: Play): Promise<void> {
  const { state, fight, lang } = p;
  for (;;) {
    const cost = levelCost(state);
    const got = await p.story.pick(STATS.map((k) => `${say(lang, k)}  ${state.stats[k]}`), { title: `${say(lang, 'level')} ${level(state)} · ${say(lang, 'soil')} ${fight.hero.soil} · ${say(lang, 'cost')} ${cost}`, back: say(lang, 'back'), dead: STATS.map(() => fight.hero.soil < cost) });
    if (got < 0) return;
    fight.hero.soil -= cost; state.stats[STATS[got]]++;
    fight.build = build(state); fight.hero.hp = fight.build.hp; fight.hero.stamina = fight.build.stamina;
    keep(p);
  }
}

async function wear(p: Play): Promise<void> {
  const { state, lang } = p;
  for (;;) {
    const heavy = load(state);
    const slot = await p.story.pick([
      `${say(lang, 'weapon')}: ${name(p, state.weapon)}`, `${say(lang, 'armour')}: ${name(p, state.armour)}`,
      `${say(lang, 'ring')} 1: ${state.rings[0] ? name(p, state.rings[0]) : '-'}`, `${say(lang, 'ring')} 2: ${state.rings[1] ? name(p, state.rings[1]) : '-'}`,
    ], { title: `${say(lang, 'load')} ${Math.round(heavy * 100)}% · ${say(lang, heavy > 0.7 ? 'heavy' : heavy < 0.3 ? 'light' : 'middle')}`, back: say(lang, 'back') });
    if (slot < 0) return;
    const kind = slot === 0 ? 'weapon' : slot === 1 ? 'armour' : 'ring';
    const own = state.have.filter((id) => kindOf(id) === kind && (kind !== 'ring' || state.rings[3 - slot] !== id));
    const rows = kind === 'ring' ? ['-', ...own.map((id) => name(p, id))] : own.map((id) => name(p, id));
    const got = await list(p, say(lang, kind), rows);
    if (got < 0) continue;
    if (slot === 0) state.weapon = own[got]; else if (slot === 1) state.armour = own[got]; else state.rings[slot - 2] = got === 0 ? '' : own[got - 1];
    p.fight.build = build(state); p.fight.hero.hp = Math.min(p.fight.hero.hp, p.fight.build.hp);
  }
}

async function things(p: Play): Promise<void> {
  for (;;) {
    const got = await list(p, say(p.lang, 'things'), p.state.have.map((id) => name(p, id)));
    if (got < 0) return;
    await show(p, p.state.have[got]);
  }
}

/** Sitting at a grave: the world fills again, and there is time for everything else. */
async function sit(p: Play, grave: number): Promise<void> {
  const { fight, state, lang } = p;
  fight.rest(grave);
  if (!state.sat.includes(grave)) state.sat.push(grave);
  keep(p);
  for (;;) {
    const cores = fight.grave === 0 ? CORES.filter((c) => state.have.includes(c) && !state.burnt.includes(c)) : [];
    const rows = [say(lang, 'levelUp'), say(lang, 'wear'), say(lang, 'things'), say(lang, 'travel')];
    if (cores.length) rows.push(say(lang, 'bury'));
    const got = await p.story.pick(rows, { title: `${say(lang, 'grave' + fight.grave)} · ${say(lang, 'soil')} ${fight.hero.soil}`, back: say(lang, 'rise'), dead: [false, false, false, state.sat.length < 2] });
    if (got < 0) return;
    if (got === 0) await levels(p);
    else if (got === 1) await wear(p);
    else if (got === 2) await things(p);
    else if (got === 3) {
      const to = await list(p, say(lang, 'travel'), state.sat.map((g) => say(lang, 'grave' + g)));
      if (to >= 0 && state.sat[to] !== fight.grave) {
        const g = WORLD.graves[state.sat[to]];
        fight.rest(state.sat[to]); fight.place(g.x + Math.sin(g.face / DEG) * 1.3, g.y, g.z + Math.cos(g.face / DEG) * 1.3, g.face);
        p.heroY = g.y; p.eyeY = g.y + 4.5; p.cam = g.face;
      }
    } else {
      // Give the cores to the earth. Each one is something a house could not let go of.
      for (const c of cores) { state.burnt.push(c); await p.story.read(text(lang, c).end ?? '', { title: text(lang, c).name }); }
      if (state.burnt.length === CORES.length) await p.story.say(lines(lang, 'gateOpen', state));
      p.ctx.platform.event('core', { count: state.burnt.length });
    }
  }
}

async function mason(p: Play): Promise<void> {
  const { state, fight, lang } = p;
  await p.story.say(lines(lang, 'mason', state).map((t) => ({ name: say(lang, 'mason'), text: t })));
  state.talk.mason = (state.talk.mason ?? 0) + 1;
  for (;;) {
    const up = state.up[state.weapon] ?? 0, cost = upCost(state, state.weapon), full = up >= MAX_UP;
    const got = await p.story.pick([full ? `${name(p, state.weapon)} · ${say(lang, 'full')}` : `${say(lang, 'work')}: ${name(p, state.weapon)} → +${up + 1} · ${say(lang, 'soil')} ${cost}`], { title: `${say(lang, 'mason')} · ${say(lang, 'soil')} ${fight.hero.soil}`, back: say(lang, 'back'), dead: [full || fight.hero.soil < cost] });
    if (got < 0) return;
    fight.hero.soil -= cost; state.up[state.weapon] = up + 1; fight.build = build(state);
  }
}

async function speak(p: Play, key: string): Promise<void> {
  if (key === 'mason') return mason(p);
  await p.story.say(lines(p.lang, key, p.state).map((t) => ({ name: say(p.lang, key), text: t })));
  p.state.talk[key] = (p.state.talk[key] ?? 0) + 1;
}

/** The king lies. What the test subject does with what is left is the only thing he was ever asked. */
async function end(p: Play): Promise<void> {
  const { lang, state } = p;
  await p.story.say(lines(lang, 'kingLast', state).map((t) => ({ name: say(lang, 'king'), text: t })));
  const all = TAGS.every((t) => state.have.includes(t));
  const got = await p.story.pick([say(lang, 'endGive'), say(lang, 'endTake'), say(lang, 'endLie')], { title: say(lang, 'endAsk'), dead: [false, false, !all] });
  const which = ['give', 'take', 'lie'][Math.max(0, got)];
  state.ending = which;
  await p.story.read(ending(lang, which), { title: say(lang, 'end-' + which) });
  p.ctx.platform.event('level_end', { ending: which, deaths: p.fight.deaths });
  keep(p);
  p.ctx.goto('title');
}

function banner(p: Play, words: string, seconds = 1.4): void {
  p.banner.setText(words); p.banner.alpha = 1; p.bannerFor = seconds;
}

function spark(p: Play, at: Spot, height: number, big: number): void {
  const s = p.sparks.reduce((a, b) => (b.t > a.t ? b : a));
  s.thing.x = at.x; s.thing.y = at.y + height; s.thing.z = at.z; s.thing.visible = true; s.t = 0; s.big = big;
}

/** What is at hand: the nearest thing one can do something with. */
function atHand(p: Play): { ask: string; act?: () => void } | null {
  const { fight, state, lang } = p, h = fight.hero;
  const grave = WORLD.graves.findIndex((g) => near(h, g, 2.6));
  if (grave >= 0) return { ask: say(lang, 'askGrave'), act: () => void hold(p, () => sit(p, grave)) };
  const person = NPCS.find((n) => near(h, n, 2.6));
  if (person) return { ask: `${say(lang, 'askTalk')} · ${say(lang, person.key)}`, act: () => void hold(p, () => speak(p, person.key)) };
  const thing = ITEMS.find((i) => p.things.has(i.key) && near(h, i, 1.9));
  if (thing) return { ask: say(lang, 'askTake'), act: () => { p.things.get(thing.key)?.remove(); p.things.delete(thing.key); void hold(p, () => take(p, [thing.what])); } };
  const door = DOORS.find((d) => !fight.doors.has(d.key) && near(h, d.at, 2.6));
  if (door) return dist(h, door.side) < dist(h, { x: 2 * door.at.x - door.side.x, z: 2 * door.at.z - door.side.z })
    ? { ask: say(lang, 'askDoor'), act: () => { fight.doors.add(door.key); p.doors.get(door.key)?.remove(); p.doors.delete(door.key); banner(p, say(lang, 'doorOpen'), 2.5); keep(p); } }
    : { ask: say(lang, 'doorShut') };
  for (const l of LINKS) {
    const atA = near(h, l.a, 1.9), atB = near(h, l.b, 1.9);
    if (!atA && !atB) continue;
    if (l.kind === 'gate' && state.burnt.length < CORES.length) return { ask: say(lang, 'gateShut') };
    const going = l.from === 'both' || state.links.includes(l.key) || (l.from === 'a' ? atA : atB);
    if (!going) return { ask: say(lang, l.kind === 'lift' ? 'liftAway' : l.from === 'b' ? 'ladderDown' : 'ladderUp') };
    const to = atA ? l.b : l.a;
    return { ask: say(lang, l.kind === 'lift' ? 'askLift' : l.kind === 'ladder' ? 'askLadder' : 'askGate'), act: () => {
      if (!state.links.includes(l.key)) state.links.push(l.key);
      fight.place(to.x, to.y, to.z + (l.kind === 'gate' ? 2.2 : -1.2), l.kind === 'gate' ? 0 : fight.hero.face);
      p.heroY = to.y; p.eyeY = to.y + 4.5; keep(p);
    } };
  }
  return null;
}

function updatePlay(ctx: Ctx, dt: number): void {
  const p = play;
  if (!p || p.busy) return;
  const { fight, lang, state } = p, h = fight.hero, input = ctx.input;
  if (input.pressed('menu') || (p.held && !input.captured)) { p.held = false; void pause(p); return; }
  p.held = input.captured;

  // Whom the hero keeps in view. With mouse and keys he chooses himself (middle button or F: the one nearest to
  // where the view looks, again to let go). With thumbs the nearest one that has noticed him is watched by itself.
  const seen = (f: Fighter): boolean => f.stance !== 'dead' && f.stance !== 'down' && Math.abs(f.y - h.y) < 5;
  if (p.target && (!seen(p.target) || dist(h, p.target) > 22 || !fight.foes.includes(p.target))) p.target = null;
  if (input.pressed('lock')) {
    if (p.target) p.target = null;
    else if (h.stance !== 'dead') {
      const off = (f: Fighter): number => dist(h, f) + Math.abs(angle(bearing(h, f) - p.cam)) * 0.12;
      p.target = fight.foes.filter((f) => seen(f) && dist(h, f) < 18 && Math.abs(angle(bearing(h, f) - p.cam)) < 75).sort((a, b) => off(a) - off(b))[0] ?? null;
    }
  } else if (input.device === 'touch' && !p.target && h.stance !== 'dead') {
    p.target = fight.foes.filter((f) => seen(f) && f.alert && dist(h, f) < 13).sort((a, b) => dist(a, h) - dist(b, h))[0] ?? null;
  }

  // The view: behind the hero, turned towards the one he watches, or by hand.
  const turnBy = input.stick('cam').x * 130 * dt + input.look.x;
  const stick = input.stick('move'), going = Math.hypot(stick.x, stick.y) > 0.2;
  if (p.target) p.cam = turn(p.cam, bearing(h, p.target), (Math.abs(angle(bearing(h, p.target) - p.cam)) * 3 + 20) * dt);
  else if (turnBy !== 0) p.cam += turnBy;
  // Walking towards the viewer must not swing the view round, or 'back' would never stay back.
  else if (going && stick.y > -0.3) p.cam = turn(p.cam, h.face, Math.abs(Math.sin(angle(h.face - p.cam) / DEG)) * 26 * dt);
  const a = p.cam / DEG, sin = Math.sin(a), cos = Math.cos(a);

  const wish: Wish = {
    x: stick.x * cos + stick.y * sin, z: -stick.x * sin + stick.y * cos,
    cut: input.pressed('cut'), guard: input.down('guard'), parry: input.pressed('parry'), roll: input.pressed('roll'), heal: input.pressed('heal'),
    target: p.target,
  };
  const length = Math.hypot(wish.x, wish.z);
  if (length > 1) { wish.x /= length; wish.z /= length; }
  fight.step(dt, wish);

  let over = false;
  for (const n of fight.news) {
    const onHero = n.on === h, size = LOOK[n.on.kind].size;
    if (n.what === 'hit') spark(p, n.on, 1.2 * size, 0.8);
    else if (n.what === 'deflected') { spark(p, h, 1.3, 1.5); banner(p, say(lang, 'deflected'), 0.7); }
    else if (n.what === 'staggered') banner(p, say(lang, 'staggered'), 1.6);
    else if (n.what === 'parried') { spark(p, h, 1.3, 2); banner(p, say(lang, 'parried'), 1.6); }
    else if (n.what === 'guarded') spark(p, n.by, 1.2 * LOOK[n.by.kind].size, 0.5);
    else if (n.what === 'broken') banner(p, say(lang, onHero ? 'heroBroken' : 'broken'), 2.2);
    else if (n.what === 'grabbed') banner(p, say(lang, 'grabbed'), 2.4);
    else if (n.what === 'tired') banner(p, say(lang, 'tired'), 1);
    else if (n.what === 'rose' && SORTS[n.on.kind].tier !== 'soldier') banner(p, say(lang, 'again'), 2);
    else if (n.what === 'laid' && n.on.key) {
      banner(p, `${say(lang, n.on.kind)} · ${say(lang, 'laid')}`, 4);
      ctx.platform.event('boss', { kind: n.on.kind, deaths: fight.deaths });
      const drops = (DROPS[n.on.key] ?? []).filter((id) => !state.have.includes(id));
      if (n.on.kind === 'king') over = true;
      else if (drops.length) void hold(p, () => take(p, drops));
      keep(p);
    }
    else if (n.what === 'died') { banner(p, say(lang, 'died'), 3); ctx.platform.event('game_over', { by: n.by.kind, deaths: fight.deaths + 1 }); }
    else if (n.what === 'woke') { banner(p, say(lang, fight.drop ? 'dropped' : 'woke'), 3.5); stone(p); p.heroY = h.y; p.eyeY = h.y + 4.5; p.cam = h.face; keep(p); }
    else if (n.what === 'picked') banner(p, say(lang, 'picked'), 2);
    else if (n.what === 'rested') banner(p, say(lang, 'rested'), 3.5);
    else if (n.what === 'closed') banner(p, say(lang, n.on.kind), 3);
  }
  fight.news.length = 0;
  if (over) { void hold(p, () => end(p)); return; }

  // Things at hand.
  const calm = h.stance === 'idle' && fight.shut < 0 && !fight.foes.some((f) => f.alert && f.stance !== 'dead' && near(f, h, 14));
  const hand = calm && !p.busy ? atHand(p) : null;
  p.ask.set(hand ? hand.ask : '');
  if (hand?.act && input.pressed('use')) { hand.act(); return; }

  // Where he is: the name of the region once, and its air.
  const region = regionAt(h.x, h.y, h.z);
  if (region !== p.region && h.stance !== 'dead') {
    if (p.region >= 0) banner(p, say(lang, REGIONS[region].key), 3);
    p.stage.mood(MOODS[REGIONS[region].key], p.region < 0 ? 0 : 2.5);
    p.region = region;
  }

  // Bodies: only those near enough to be seen have one.
  p.heroY += Math.max(-30 * dt, Math.min(30 * dt, h.y - p.heroY));
  p.hero.pose(h.guard, p.heroY);
  const now = new Set(fight.foes);
  for (const [f, body] of p.bodies) if (!now.has(f) || Math.abs(f.x - h.x) > 62 || Math.abs(f.z - h.z) > 62 || Math.abs(f.y - h.y) > 24) { body.remove(); p.bodies.delete(f); }
  for (const f of fight.foes) {
    if (Math.abs(f.x - h.x) > 55 || Math.abs(f.z - h.z) > 55 || Math.abs(f.y - h.y) > 20) continue;
    let body = p.bodies.get(f);
    if (!body) { body = new Figure(p.stage, f); p.bodies.set(f, body); }
    body.pose(-1, f.y);
  }
  for (const s of p.sparks) {
    if (s.t > 0.25) { s.thing.visible = false; continue; }
    s.t += dt; s.thing.scale(s.big * (0.4 + s.t * 5));
  }
  p.bolts.forEach((b, i) => { const s = fight.bolts[i]; b.visible = !!s; if (s) { b.x = s.x; b.y = s.y + 1.2; b.z = s.z; } });
  for (const m of p.mists) m.thing.visible = fight.foes.some((f) => f.yard === m.yard && f.stance !== 'dead');
  p.veil.visible = state.burnt.length === CORES.length;
  p.soil.visible = !!fight.drop;
  if (fight.drop) { p.soil.x = fight.drop.x; p.soil.y = fight.drop.y; p.soil.z = fight.drop.z; }
  // A little above and to the right of him, so that whoever he watches is seen past his shoulder.
  p.eyeY += (p.heroY + 4.5 - p.eyeY) * Math.min(1, dt * 6);
  p.stage.view.look({ x: h.x - sin * 6.6 + cos * 2.1, y: p.eyeY, z: h.z - cos * 6.6 - sin * 2.1 }, { x: h.x + sin * 4.5, y: p.eyeY - 3.5, z: h.z + cos * 4.5 });

  // Bars and words.
  p.hp.set(h.hp / fight.build.hp); p.stamina.set(Math.max(0, h.stamina) / fight.build.stamina);
  p.strain.set(h.strain / STRAIN); p.strain.visible = h.strain > 1;
  p.info.set(`${say(lang, 'flasks')} ${h.flasks}    ${say(lang, 'soil')} ${h.soil}    ${say(lang, 'level')} ${level(state)}${fight.immortal ? '    ' + say(lang, 'immortal') : ''}`);
  if (p.bannerFor > 0) { p.bannerFor -= dt; p.banner.alpha = Math.min(1, Math.max(0, p.bannerFor * 2)); }
  if (p.helpFor > 0) { p.helpFor -= dt; if (p.helpFor <= 0) p.help.set(''); }
  p.saveIn -= dt;
  if (p.saveIn <= 0) { p.saveIn = 10; keep(p); }
  const boss = fight.shut >= 0 ? fight.foes.find((f) => f.yard === fight.shut && f.stance !== 'dead') ?? null : null;
  const t = p.target && p.target !== boss ? p.target : null, size = t ? LOOK[t.kind].size : 1;
  const at = t ? p.stage.toScreen(t.x, t.y + 2.1 * size + 0.35, t.z) : null;
  for (const one of [p.foeBack, p.foeHp, p.foeName]) one.visible = !!at;
  if (t && at) {
    const s = SORTS[t.kind], life = Math.max(0, t.hp / s.hp);
    p.foeBack.x = at.x; p.foeBack.y = at.y;
    p.foeHp.scaleX = life; p.foeHp.x = at.x - 60 * (1 - life); p.foeHp.y = at.y;
    p.foeName.x = at.x; p.foeName.y = at.y + 22;
    p.foeName.setText(say(lang, t.kind) + (s.lives > 1 ? '  ' + '◆'.repeat(s.lives - t.life) : ''));
  }
  p.aim.visible = !!p.target;
  if (p.target) { p.aim.x = p.target.x; p.aim.y = p.target.y + 1.25 * LOOK[p.target.kind].size; p.aim.z = p.target.z; }
  for (const one of [p.bossBack, p.bossHp, p.bossName]) one.visible = !!boss;
  if (boss) {
    const s = SORTS[boss.kind], life = Math.max(0, boss.hp / s.hp);
    p.bossBack.y = p.bossHp.y = -262; p.bossHp.scaleX = life; p.bossHp.x = -350 * (1 - life);
    p.bossName.y = -236; p.bossName.setText(say(lang, boss.kind) + (s.lives > 1 ? '  ' + '◆'.repeat(s.lives - boss.life) : ''));
  }
}

// ───────── Title ─────────

function enterTitle(ctx: Ctx): void {
  const lang = langOf(ctx.platform.lang), old = saved(ctx);
  play = null;
  ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: W * 2, height: H * 2, color: '#15181d' }, layer: -5 });
  ctx.ui.text({ anchor: 'center', dy: 190, text: say(lang, 'title'), size: 96, color: '#e8e2d2', bold: true, spacing: 12 });
  ctx.ui.text({ anchor: 'center', dy: 106, text: say(lang, 'sub'), size: 26, color: '#b7a77a' });
  if (old) {
    ctx.ui.button({ anchor: 'center', dy: 20, label: say(lang, 'go'), onTap: () => ctx.goto('play') });
    ctx.ui.button({ anchor: 'center', dy: -60, label: say(lang, 'anew'), onTap: () => {
      void ctx.ui.dialog({ title: say(lang, 'anew'), text: say(lang, 'anewAsk'), buttons: [say(lang, 'back'), say(lang, 'anew')], back: 0 }).then((i) => { if (i === 1) { ctx.save.set(SAVE, null); ctx.goto('play'); } });
    } });
    if (old.ending) ctx.ui.text({ anchor: 'center', dy: -120, text: say(lang, 'end-' + old.ending), size: 22, color: '#b7a77a' });
  } else ctx.ui.button({ anchor: 'center', dy: -10, label: say(lang, 'start'), onTap: () => ctx.goto('play') });
  ctx.ui.text({ anchor: 'center', dy: -200, text: say(lang, ctx.input.device === 'touch' ? 'touch' : 'keys'), size: 20, color: '#c8c8c8', width: 1100, align: 'center' });
  ctx.ui.text({ anchor: 'bottom', dy: 30, text: say(lang, 'note'), size: 18, color: '#8a8a8a' });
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
    title: { controls: 'none', enter: enterTitle },
    play: { controls: ['move', 'cut', 'guard', 'parry', 'roll', 'heal', 'use'], enter: enterPlay, update: updatePlay, leave: () => { if (play) keep(play); play = null; } },
  },
});
