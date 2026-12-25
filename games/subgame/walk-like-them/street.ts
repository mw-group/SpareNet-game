// One walk down a street. The line stands still on the screen, the street moves past it; a sign that is a place passes everybody one after the other, so it hands itself down the line.
import type { Actor, Ctx } from '../../../engine/api/core';
import { ready, soon } from './art';
import { boxOf, fit, keep, L, load, Menu, NIGHT, PALE, pic, put, text } from './kit';
import { GAP, GROUND, partsOf, Person, type Show } from './line';
import type { Who } from './people';
import { type Act, type Cue, gearOf, invitation, makePlan, type Mark, nightQuick, nightStreet, poseAt, rice, rightAt, RULES, type Sign, STEP, STREETS, Walk, walked } from './rules';
import { hear } from './sounds';
import { ASK, ASKING, CALL, CALLED, CLOSE, type Say, STREET, UI, WHY } from './words';

export interface Trip { street: number; place: number; card?: number; night?: number; role?: 'drum' | 'shoes'; faces?: number; mask?: boolean }
const SPEED = GAP / STEP, LINE: Who[] = ['long', 'jar', 'umbrella', 'shoes', 'elder', 'plain', 'kids', 'short', 'drum', 'long', 'plain', 'jar', 'short', 'long', 'plain', 'kids', 'short'];
/** Which wrong-doer somebody is, by place in LINE. */
const WRONG: Record<number, number> = { 3: 0, 7: 1, 5: 2 };
const LATE: Partial<Record<Who, number>> = { drum: 0.28, kids: -0.12 };
/** Pieces of the row of houses for each street. */
const HOUSES = [['shop', 'tile', 'door'], ['door', 'curtain', 'tile'], ['jars', 'tile', 'shop'], ['river', 'river', 'door'], ['door', 'tile', 'plates'], ['pawn', 'curtain', 'tile'], ['blossom', 'tile', 'blossom'], ['river', 'reeds', 'reeds'], ['mirror', 'mirror', 'mirror'], ['plates', 'plates', 'tile'], ['reeds', 'tile', 'door'], ['home', 'shop', 'home']];

interface Man { id: number; who: Who; body: Person; slot: number; gone?: boolean; twin?: Person; shade?: [Actor, Actor]; water?: Actor }
interface Place { cue: Cue; at: number; parts: { a: Actor; dx: number; slow?: number }[]; first: number }

export async function enterStreet(ctx: Ctx, data?: unknown): Promise<void> {
  const trip = (data as Trip) ?? { street: 0, place: 6 }, lang = L(ctx), save = load(ctx), s = trip.street, night = trip.card !== undefined, def = night ? nightStreet(invitation(trip.card!), trip.night ?? 0) : STREETS[s];
  const seed = 1 + Math.floor(ctx.random.next() * 9999), plan = makePlan(night ? 20 + (trip.night ?? 0) : s, def, seed, night ? nightQuick(invitation(trip.card!), trip.night ?? 0) : 1), gear = gearOf(save.own); if (trip.role === 'drum') gear.shift = LATE.drum;
  const walk = new Walk(plan, gear); walk.faces = trip.faces ?? 0; if (night && invitation(trip.card!).guide === 'elder' && !trip.night) walk.faces = 1;
  const lead = !!def.lead, PX = lead ? 250 : -130, mirror = !!def.mirror, look = night ? (trip.night ?? 0) % 12 : s, water = !night && s === 3; let place = lead ? 0 : trip.place, over = false, pausedNow = false, hold: Menu | null = null, begun = false;

  // ───────── Pictures first, behind a sheet of paper with the name of the street ─────────
  const cover = [pic(ctx, 'paper', 0, 0, 190, { width: 1900, height: 740 }), text(ctx, 0, 30, night ? put(UI.nightN[lang], (trip.night ?? 0) + 1) : STREET[s][lang], 78, 191, { font: 'title', color: NIGHT }), text(ctx, 0, -60, night ? '' : put(UI.street[lang], s + 1), 32, 191, { color: NIGHT })];
  const people = LINE.map((w, i) => ({ who: w, id: i })), names = new Set<string>(['far', 'ground', 'moon', 'shade', 'glow', 'glow_mine', 'lamp', 'lamp_mine', 'lamp_back', 'thread', 'dim', 'say', 'dark', 'slip', 'tagw', 'mask_no', 'mask_on', 'pause', 'stool', 'wave1', 'finger', 'btn', 'btn_on', ...HOUSES[look].map((h) => 'w_' + h)]);
  for (const k of ['bow', 'lift', 'turn', 'walk', 'pick', 'voice']) { names.add('k_' + k); names.add(`k_${k}_on`); }
  const near = lead ? [0, 1, 2, 3, 4, 5, 6, 7] : people.filter((q) => q.id > place - 10 && q.id < place + 5).map((q) => q.id); for (const i of near) partsOf(LINE[i]).forEach((n) => names.add(n)); partsOf('me').forEach((n) => names.add(n)); partsOf('elder').forEach((n) => names.add(n));
  const signs = new Set(plan.cues.map((c) => c.sign)), PIC: Partial<Record<Sign, string[]>> = { gate: ['gate', 'beam', 'gate_blue', 'beam_blue'], bell: ['bell'], bells: ['bell'], bridge: ['bridge'], sneeze: ['puff'], dog: ['dog'], moon: ['moonpool'], name: ['caller'], petal: ['tree', 'petal'], other: ['others'], shadow: ['shadow', 'shadow_h0', 'shadow_h1'], child: ['child'], drum: ['drumbig'], yard: ['yard'], ask: [...partsOf('asker'), 'btn', 'btn_on'], roll: ['btn', 'btn_on'] }; for (const g of signs) (PIC[g] ?? []).forEach((n) => names.add(n)); SIGHTS[look].forEach((q) => q.pics.forEach((n) => names.add('s_' + n))); if (def.things) names.add('drop'); if (def.fog) { names.add('fog'); names.add('veil'); }
  const slips = (trip.role ? [] : save.slips.filter((r) => def.rules.includes(r))).slice(0, save.own.notes); for (const r of def.rules) names.add('g_' + (r === 'gate' && def.change?.gate && !night ? 'gate2' : r)); for (const k of ['bow', 'lift', 'turn', 'stop', 'none']) names.add('i_' + k);
  await soon(ctx, [...names]); if (over) return;

  // ───────── The street ─────────
  const full = (): number => ctx.screen.full.width; pic(ctx, 'paper', 0, 0, -60, { width: 1900, height: 740 }); pic(ctx, 'moon', 380, 262, -59);
  const far = [-1, 0, 1, 2].map((i) => ({ a: pic(ctx, 'far', i * 1280, 40, -58), i })), ground = [-1, 0, 1, 2].map((i) => ({ a: pic(ctx, 'ground', i * 1280, -264, -40, { width: 1284, height: 250 }), i })), walls = [0, 1, 2, 3, 4, 5].map((i) => ({ a: pic(ctx, 'w_' + HOUSES[look][i % 3], 0, -150 + 235, -42), i, n: i }));
  const slide = (x: number): void => {
    for (const q of far) q.a.x = q.i * 1280 - ((x * 0.12) % 1280); for (const q of ground) q.a.x = q.i * 1280 - (x % 1280);
    for (const q of walls) { const n = Math.floor((x - 1100) / 640) + 1 + q.i; if (n !== q.n) { q.n = n; q.a.setImage('w_' + HOUSES[look][((n % 3) + 3) % 3]); } q.a.x = n * 640 - x; }
  };
  const dim = pic(ctx, 'dim', 0, 0, 38, { width: 1000, height: 740 }); dim.alpha = 0; const veil = def.fog ? pic(ctx, 'veil', PX + GAP * 3.55 + 500, 0, 37, { width: 1000, height: 740 }) : null, haze = def.fog ? [0, 1, 2].map((i) => { const a = pic(ctx, 'fog', i * 640 - 640, 0, 36, { width: 760, height: 740 }); a.alpha = 0.6; return a; }) : []; if (save.own.mask && trip.mask !== false && !lead) { const m = pic(ctx, 'dim', PX + GAP * 5.6 + 320, 0, 36.5, { width: 640, height: 740 }); m.alpha = 0.55; } if (save.own.lamp && !lead) { const m = pic(ctx, 'dim', PX + 700, 0, 36.4, { width: 1200, height: 740 }); m.alpha = 0.1 * save.own.lamp; }

  // ───────── The line ─────────
  const me = new Person(ctx, trip.role ?? 'me', 20, true, 1.06); const men: Man[] = near.map((id) => ({ id, who: LINE[id], body: new Person(ctx, LINE[id], 2 + (16 - id) * 0.6), slot: lead ? -1 - id : place - 1 - id >= 0 ? place - id : place - 1 - id }));
  // slot: how many places ahead (above 0) or behind (below 0). Ahead of place 6 are the numbers 5 to 0.
  for (const m of men) { if (mirror) m.twin = new Person(ctx, m.who, -30 + m.id * 0.1, false, 0.56); if (signs.has('shadow')) { m.shade = [pic(ctx, 'shadow', 0, 0, -39), pic(ctx, 'shadow_h1', 0, 0, -38.9)]; } if (water) { m.water = pic(ctx, `${m.who}_h2`, 0, 0, -6); m.water.alpha = 0; } } const myTwin = mirror ? new Person(ctx, 'me', -28, true, 0.56) : null, myShade = signs.has('shadow') ? [pic(ctx, 'shadow', 0, 0, -39), pic(ctx, 'shadow_h1', 0, 0, -38.9)] : null;
  const foot = (): number => walk.t / STEP;

  // ───────── Signs in the street ─────────
  const spots: Place[] = plan.cues.filter((c) => c.place || c.sign === 'other').map((c) => ({ cue: c, at: walked(plan, c.t0), parts: [], first: 0 })), sights = (SIGHTS[look] ?? []).map((q, i) => ({ q, at: walked(plan, Math.min(plan.end - 8, plan.end * (i ? 0.72 : 0.36))), parts: [] as Actor[], out: false })), things = def.things ? gaps(plan.cues) : []; const drops = things.map((t) => ({ t, at: walked(plan, t), a: null as Actor | null, done: false }));
  const build = (p: Place): void => {
    const c = p.cue, w = (c.t1 - c.t0) * SPEED, add = (n: string, dx: number, y: number, layer: number, size?: { width: number; height: number }): Actor => { const a = pic(ctx, n, 2000, y, layer, size); p.parts.push({ a, dx }); return a; }, blue = !night && def.change?.gate ? '_blue' : '';
    if (c.sign === 'gate') { add('gate' + blue, 10, GROUND + 208, -12); add('beam' + blue, w / 2, GROUND + 372, -11, { width: w + 130, height: 76 }); add('gate' + blue, w - 10, GROUND + 196, 34); }
    if (c.sign === 'bridge') add('bridge', w / 2, GROUND - 58, -8, { width: w + 60, height: 130 }); if (c.sign === 'yard') add('yard', w / 2, GROUND + 190, -8, { width: w * 1.45, height: 440 }); if (c.sign === 'other') add('others', w / 2 + 40, GROUND + 176, -9, { width: Math.max(620, w + 60), height: 330 });
    if (c.sign === 'dog') { const l = boxOf(ctx, 2000, GROUND - 40, w, 5, 29.5, '#4b5055'); p.parts.push({ a: l, dx: w / 2 }); const q = add('dog', 60, GROUND + 26, 30, { width: 160, height: 136 }); q.state.run = w - 120; } if (c.sign === 'moon') add('moonpool', 120, GROUND - 16, -9); if (c.sign === 'name') { add('caller', w / 2, GROUND + 190, -10); } if (c.sign === 'child') add('child', 138, GROUND + 92, 1);
    if (c.sign === 'petal') { add('tree', w / 2 - 40, GROUND + 214, -12); for (let i = 0; i < 9; i++) { const q = add('petal', i * (w / 9), 0, 36, { width: 30, height: 22 }); q.state.fall = i * 0.37; } }
  };
  const X = (at: number): number => PX + (at - walked(plan, walk.t)) * SPEED;

  // ───────── Boards ─────────
  const HX = 78, strip = pic(ctx, 'dark', HX, -290, 60, { width: 560, height: 78 }), words = text(ctx, HX, -288, '', 28, 61, { color: PALE, width: 530 }); strip.visible = words.visible = false; let sayFor = 0;
  const tell = (v: string, sec = 2.2): void => { words.setText(v); strip.visible = words.visible = true; sayFor = sec; };
  const bubbles: { parts: Actor[]; left: number }[] = [], bubble = (v: string, x: number, y: number, sec: number, color = NIGHT): void => { const w = Math.min(460, Math.max(170, fitWide(v) + 60)); bubbles.push({ parts: [pic(ctx, 'say', x, y, 55, { width: w, height: 78 }), text(ctx, x, y + 1, v, fit(v, w - 40, 28, 24), 56, { color })], left: sec }); };
  const left = -Math.min(full() / 2 - 30, 760) + Math.max(0, ctx.screen.safe.left), right = -left, TOP = 306, masks = Array.from({ length: gear.faces }, (_, i) => pic(ctx, 'mask_no', left + 40 + i * 50, TOP, 58, { width: 46, height: 50 })), stop = pic(ctx, 'pause', right - 40, TOP, 58, { width: 72, height: 72 }); stop.onTap(() => openPause());
  slips.forEach((r, i) => { const x = (i - (slips.length - 1) / 2) * 222, c = def.change?.[r] ?? RULES[r]; pic(ctx, 'slip', x, TOP, 58, { width: 210, height: 74 }); pic(ctx, 'g_' + (r === 'gate' && def.change?.gate && !night ? 'gate2' : r), x - 66, TOP, 59, { width: 56, height: 56 }); if (c.stop) pic(ctx, 'i_stop', x + (c.act === 'none' ? 34 : 4), TOP, 59, { width: 50, height: 54 }); if (c.act !== 'none' || !c.stop) pic(ctx, 'i_' + c.act, x + (c.stop ? 62 : 34), TOP, 59, { width: 54, height: 58 }); });
  if (night) { const v = invitation(trip.card!), r = v.odd, c = def.change![r]!; if (!slips.includes(r) && slips.length < 3) { const x = left + 130, y = TOP - 74; pic(ctx, 'slip', x, y, 58, { width: 230, height: 74 }); pic(ctx, 'g_' + r, x - 72, y, 59, { width: 56, height: 56 }); if (c.stop) pic(ctx, 'i_stop', x + 6, y, 59, { width: 50, height: 54 }); if (c.act !== 'none') pic(ctx, 'i_' + c.act, x + 64, y, 59, { width: 54, height: 58 }); } }
  const roleText = trip.role === 'shoes' ? text(ctx, 0, TOP - 4, '', 28, 59, { color: PALE }) : null; if (roleText) pic(ctx, 'dark', 0, TOP, 58, { width: 640, height: 66 });
  // Hands: three on the left, walking on the right. On a computer they show the key.
  const KEYS: [Act | 'walk' | 'pick', number, number, number, Say, string][] = [['bow', -562, -280, 128, UI.bow, '↓'], ['lift', -424, -280, 128, UI.lift, '↑'], ['turn', -286, -280, 128, UI.turn, '←'], ['walk', 548, -272, 152, UI.walk, '→'], ['pick', 392, -286, 116, UI.pick, '']];
  const hands = KEYS.map(([k, x, y, d, label]) => ({ k, x, y, d, a: pic(ctx, 'k_' + k, x, y, 62, { width: d, height: d }), on: false, t: text(ctx, x, y + d / 2 + 6, label[lang], 25, 63, { color: PALE, outline: { color: NIGHT, width: 4 } }), glow: 0 })), pickHand = hands[4]; const showPick = (v: boolean): void => { pickHand.a.visible = pickHand.t.visible = v; }; showPick(false);
  const finger = pic(ctx, 'finger', 0, 0, 66); finger.visible = false; const threads = Array.from({ length: 7 }, () => { const a = pic(ctx, 'thread', 0, 0, 33); a.visible = false; return a; });
  ctx.platform.event('level_start', { street: s + 1, night: night ? 1 : 0, place }); for (const c of cover) void c.tween({ alpha: 0 }, 0.45).then(() => c.kill());
  const hum = ctx.audio.loop('song', { volume: 0.28 });

  // For the test browser only: where the walk stands.
  const probe = (globalThis as { __pt?: { line?: unknown } }).__pt; if (probe) probe.line = { walk, plan, get talk() { return scene ? [scene.c.sign, scene.step, scene.said] : null; }, get place() { return place; }, get reply() { return reply; } };

  // ───────── Input ─────────
  let lastWalk = -9, was = false, fast = 0, slow = 0, crouch = 0, fallen = 0, dark = 0, myFoot = 0, offset = 0;
  const readHands = (): { walk: boolean; act: Act; pick: boolean } => {
    const st = ctx.input.stick('move'), pad = ctx.input.device === 'pad', on: Record<string, boolean> = { walk: ctx.input.down('walk') || (pad && st.x > 0.6), bow: ctx.input.down('bow') || (pad && st.y < -0.5), lift: ctx.input.down('lift') || (pad && st.y > 0.5), turn: ctx.input.down('turn') || (pad && st.x < -0.6), pick: ctx.input.pressed('a1') };
    for (const f of ctx.input.pointers) if (f.down) for (const h of hands) if (h.a.visible && Math.hypot(f.x - h.x, f.y - h.y) < h.d * 0.62) { if (h.k === 'pick') { if (f.pressed) on.pick = true; } else on[h.k] = true; }
    for (const h of hands) { const v = !!on[h.k]; if (v !== h.on) { h.on = v; h.a.setImage(`k_${h === pickHand && scene ? 'voice' : h.k}${v || h.glow > 0 ? '_on' : ''}`); } }
    return { walk: on.walk, act: on.bow ? 'bow' : on.lift ? 'lift' : on.turn ? 'turn' : 'none', pick: on.pick };
  };
  const calm = (sec: number): boolean => !plan.cues.some((c) => c.t1 > walk.t - 0.3 && c.t0 < walk.t + sec);
  const moveUp = (): void => {
    if (lead || fast > 0) return; if (place <= (save.ended ? 3 : 4) || !calm(2.2)) { if (place > 4) { tell(UI.busy[lang]); hear(ctx, 'nope', 0.5); } return; }
    const m = men.find((q) => q.slot === 1); if (!m) return; for (const q of men) q.slot = q === m ? -1 : q.slot < 0 ? q.slot - 1 : q.slot - 1; place--; fast = 1; tell(UI.up[lang]); hear(ctx, 'away');
  };
  const fallBack = (): void => { const m = men.find((q) => q.slot === -1); if (!m || place >= 9) return; for (const q of men) q.slot = q === m ? 1 : q.slot > 0 ? q.slot + 1 : q.slot + 1; for (const q of men) if (q.slot === 0) q.slot = 1; place++; tell(UI.down[lang]); hear(ctx, 'away', 0.8, 0.8); };

  // ───────── Faces that turn ─────────
  let turned: { m: Man; t: number }[] = [];
  const faces = (dt: number): void => {
    const want = Math.min(walk.faces, 6); if (turned.length < want) { const free = men.filter((m) => !turned.some((q) => q.m === m) && m.who !== 'umbrella' && !m.gone && m.slot > -3 && m.slot < 5).sort((a, b) => (a.who === 'elder' ? -9 : Math.abs(a.slot)) - (b.who === 'elder' ? -9 : Math.abs(b.slot))); if (free[0]) { turned.push({ m: free[0], t: 0 }); hear(ctx, 'look', 0.6); } }
    if (turned.length > want) { turned.pop(); hear(ctx, 'away', 0.9, 1.3); } for (const q of turned) q.t += dt; masks.forEach((a, i) => a.setImage(i < walk.faces ? 'mask_on' : 'mask_no'));
    threads.forEach((a, i) => { const q = turned[i]; a.visible = !!q && q.t > 0.9; if (!a.visible) return; const [x1, y1] = q!.m.body.eye, [x2, y2] = me.eye, d = Math.hypot(x2 - x1, y2 - y1); a.x = (x1 + x2) / 2; a.y = (y1 + y2) / 2; a.scaleX = d / 200; a.scaleY = 1; a.angle = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI; a.alpha = Math.min(0.8, q!.t - 0.9); });
  };
  const faceOf = (m: Man): 0 | 1 | 2 => { const q = turned.find((v) => v.m === m); return !q ? 0 : q.t < 0.6 ? 1 : 2; };

  // ───────── Sounds and marks of a sign as it begins at the head of the line ─────────
  const rung = new Set<number>(), closed = new Set<number>(); let hung: Actor[] = [];
  const headTime = (c: Cue): number => (lead ? c.t0 - 1.1 : c.t0 - Math.min(place, 6) * STEP);
  const hang = (n: string, sec: number, waves: number): void => { hung.forEach((a) => a.kill()); const x = lead ? PX + 210 : Math.min(full() / 2 - 120, PX + GAP * 5), y = 214, a = pic(ctx, n, x, y, 40); hung = [a]; for (let i = 0; i < waves; i++) { const v = pic(ctx, 'wave1', x + 76 + i * 44, y - 24, 40), u = pic(ctx, 'wave1', x - 76 - i * 44, y - 24, 40); u.scaleX = -1; hung.push(v, u); } const mine = hung; void a.tween({ angle: 16 }, 0.14).then(() => a.tween({ angle: -13 }, 0.24)).then(() => a.tween({ angle: 0 }, 0.3, 'out')); ctx.time.after(sec, () => { for (const q of mine) void q.tween({ alpha: 0 }, 0.3).then(() => q.kill()); }); };
  const signal = (c: Cue): void => {
    if (!night && !save.known.includes(c.sign) && c.sign !== 'ask' && c.sign !== 'roll') { save.known.push(c.sign); }
    if (c.sign === 'bell') { hear(ctx, 'bell'); hang('bell', 1.2, 1); } if (c.sign === 'bells') { hear(ctx, 'bell', 0.9, 1.25); ctx.time.after(0.22, () => hear(ctx, 'bell', 0.9, 1.25)); hang('bell', 1.2, 2); } if (c.sign === 'drum') { hang('drumbig', 1.4, 0); }
    if (c.sign === 'sneeze') { hear(ctx, 'sneeze', 1, 0.8); const m = men.filter((q) => q.slot > 0).sort((a, b) => b.slot - a.slot).find((q) => q.slot <= 5) ?? men[1], p = pic(ctx, 'puff', m.body.eye[0] + 70, m.body.eye[1], 40); void p.tween({ x: p.x + 70, alpha: 0 }, 1.1, 'out').then(() => p.kill()); }
    if (c.sign === 'dog') hear(ctx, 'chain'); if (c.sign === 'petal') hear(ctx, 'petal', 0.7); if (c.sign === 'other') hear(ctx, 'other', 0.5); if (c.sign === 'moon' || c.sign === 'bridge') hear(ctx, 'water', 0.6);
  };
  const ending = (c: Cue): void => { if (c.sign === 'bell') hear(ctx, 'bell', 0.6, 1.1); if (c.sign === 'dog') hear(ctx, 'chain', 0.6, 0.8); };

  // ───────── Questions and the calling of names ─────────
  let scene: { c: Cue; t: number; step: number; menu?: Menu; asker?: Person; said: number; from: number } | null = null, asked = 0, reply = 0;
  const settle = (ok: boolean): void => { const c = scene!.c; walk.count({ cue: c.i, bad: ok ? 0 : 1, why: ok ? 'ok' : 'nothing' }); if (ok) hear(ctx, 'right'); };
  const talk = (dt: number, pick: boolean): void => {
    const q = scene!; q.t += dt; const c = q.c;
    if (c.sign === 'ask') {
      const set = ASK[asked % 3], who = q.asker!, goal = q.step < 2 ? PX + GAP * 1.65 : q.step < 4 ? PX + GAP * 0.72 : PX + GAP * 0.68; who.put(who.x + Math.max(-260 * dt, Math.min(260 * dt, goal + (q.step < 2 ? GAP : 0) - who.x)), GROUND - 26, { walk: Math.abs(goal + (q.step < 2 ? GAP : 0) - who.x) > 4, act: q.step === 6 ? 'bow' : 'turn', high: 0, foot: q.t / STEP, face: 2 }, dt);
      const at = (x: number): number => Math.min(420, x); if (q.step === 0 && q.t > 0.7) { q.step = 1; bubble(set.q[0][lang], at(who.x), 178, 1.7); hear(ctx, 'call', 1, 0.8); } if (q.step === 1 && q.t > 2.2) { q.step = 2; bubble(set.a[0][lang], at(PX + GAP * 2 + 30), 112, 1.5, '#a8442f'); hear(ctx, 'say'); } if (q.step === 2 && q.t > 4) { q.step = 3; bubble(set.q[1][lang], at(who.x + 40), 178, 1.7); hear(ctx, 'call', 1, 0.8); } if (q.step === 3 && q.t > 5.5) { q.step = 4; bubble(set.a[1][lang], at(PX + GAP + 30), 112, 1.5, '#a8442f'); hear(ctx, 'say', 1, 1.2); }
      if (q.step === 4 && q.t > 7.3) { q.step = 5; hear(ctx, 'call', 1, 0.8); hands.forEach((k) => { k.a.visible = k.t.visible = false; }); strip.visible = words.visible = false; bubble(set.q[2][lang], PX + 120, 178, 9999); const order = [0, 1, 2].sort((a, b) => ((a * 7 + seed + asked) % 5) - ((b * 7 + seed + asked) % 5)); reply = order.indexOf(0); q.menu = new Menu(ctx, order.map((k, i) => { const v = set.mine[k][lang]; return { x: -340 + i * 340, y: -282, w: 330, h: 96, image: 'btn', label: v, size: fit(v, 268, 30, 24), pick: () => { q.menu?.remove(); q.menu = undefined; hands.slice(0, 4).forEach((k) => { k.a.visible = k.t.visible = true; }); bubbles.forEach((b) => (b.left = 0)); settle(k === 0); q.step = 6; q.t = 20; } }; }), 0); }
      if (q.step === 5 && q.menu) { q.menu.step(dt); for (const [i, k] of ['one', 'two', 'three'].entries()) if (ctx.input.pressed(k)) { q.menu.index = i; q.menu.item!.pick(); break; } }
      if (q.step === 6 && q.t > 21.2) { who.kill(); asked++; scene = null; walk.t = c.t1 - 0.35; }
      return;
    }
    // At the ferry: every two seconds a name. For the first "Ning" somebody has to answer, for the second nobody.
    const n = Math.floor((q.t - 1.2) / 1.75); if (n > q.step - 1 && n < CALL.length) { q.step = n + 1; const v = CALL[n][lang]; bubble(v, 150, 214, 1.5); hear(ctx, 'call', 1, 0.85); if (n !== 3 && n !== 5) { const m = men.find((k) => k.slot === [2, 1, 3, 0, -1, 0][n]); ctx.time.after(0.7, () => { if (m) bubble(UI.yes[lang], Math.min(420, m.body.x + 20), 118, 0.8, '#a8442f'); hear(ctx, 'say', 0.8, 1 + n * 0.1); }); } }
    if (pick) { bubble(UI.yes[lang], PX, 118, 0.8, '#a8442f'); hear(ctx, 'say', 1, 1.35); if (n === 3) q.said++; else q.from++; }
    if (q.t > 1.2 + 1.75 * CALL.length + 0.3) { settle(q.said === 1 && q.from === 0); if (q.said !== 1 || q.from) tell(UI.noticed[lang]); showPick(false); pickHand.a.setImage('k_pick'); pickHand.t.setText(UI.pick[lang]); scene = null; walk.t = c.t1 - 0.35; }
  };

  // ───────── Pause, end ─────────
  let page: Actor[] = [];
  const openPause = (): void => { if (pausedNow || over || !begun) { if (!begun && !over && !pausedNow) begun = true; else return; } pausedNow = true; hear(ctx, 'tap'); ctx.platform.mayLeave(true); page = [boxOf(ctx, 0, 0, 1900, 900, 150, '#26303ab0')]; ready(ctx, ['tall']); page.push(pic(ctx, 'tall', 0, 0, 151, { width: 460, height: 430 }), text(ctx, 0, 130, UI.paused[lang], 50, 152, { font: 'title' })); hold = new Menu(ctx, [{ x: 0, y: 30, w: 340, h: 88, image: 'btn', label: UI.go[lang], pick: closePause }, { x: 0, y: -90, w: 340, h: 88, image: 'btn', label: UI.leave[lang], pick: () => { over = true; hum.stop(); ctx.goto(night ? 'night' : trip.role ? 'roles' : 'wall'); } }], 0, closePause, 153); };
  const closePause = (): void => { hold?.remove(); hold = null; page.forEach((a) => a.kill()); page = []; pausedNow = false; ctx.platform.mayLeave(false); };
  const finish = (won: boolean): void => {
    if (over) return; over = true; hum.stop(0.6); const part = won ? 1 : Math.min(0.99, walk.t / plan.end), got = night || trip.role ? 0 : rice(s, place, part, plan.cues.length), clean = won && walk.clean && walk.faces === 0; ctx.platform.event(won ? 'level_end' : 'level_fail', { street: s + 1, night: night ? 1 : 0, wrong: walk.wrong, place });
    let first = false; if (!night && !trip.role) { save.rice += got; save.place = trip.place; if (won) { first = save.best[s] < 0; save.best[s] = Math.max(save.best[s], lead ? (clean ? 2 : 1) : place >= 8 ? 0 : place >= 5 ? 1 : 2); save.seal[s] ||= clean; save.open = Math.max(save.open, Math.min(12, s + 2)); if (lead) save.ended = true; } } if (night) { const n = (trip.night ?? 0) + (won ? 1 : 0); save.far = Math.max(save.far, n); if (won && !save.cards.includes(trip.card!)) save.cards.push(trip.card!); } const twice = trip.role !== 'shoes' || walk.wrong >= 2; if (trip.role && won && twice) save.role[trip.role] = true; keep(ctx, save);
    if (!won) {
      // Everybody stands. A stool comes, and it grows dark slowly.
      hear(ctx, 'sit'); const st = pic(ctx, 'stool', PX, GROUND + 34, 19); st.alpha = 0; void st.tween({ alpha: 1 }, 0.5); tell(UI.tired[lang], 9); ctx.time.after(0.6, () => { sit = true; }); ctx.time.after(2.4, () => result(false, got, first, clean, twice)); return;
    }
    hear(ctx, 'won'); if (lead && !trip.role) { ctx.time.after(1.2, () => ctx.goto('end', { kind: 'home', got, clean })); return; } ctx.time.after(0.9, () => result(true, got, first, clean, twice));
  };
  let sit = false;
  const result = (won: boolean, got: number, first: boolean, clean: boolean, twice: boolean): void => {
    const [who, line] = CLOSE[s], small = night || !!trip.role; ready(ctx, ['sheet', 'grain', 'seal']); const veilA = boxOf(ctx, 0, 0, 1900, 900, 140, '#26303a'); veilA.alpha = 0; void veilA.tween({ alpha: 0.72 }, 0.5); pic(ctx, 'sheet', 0, 20, 141, { width: 880, height: 520 }); const head = !won ? UI.tired : trip.role === 'shoes' && !twice ? UI.warnWrong : clean ? UI.done : UI.through, v = trip.role === 'shoes' && !twice ? put(head[lang], walk.wrong) : head[lang]; text(ctx, 0, 206, v, fit(v, 760, 48, 30), 142, { font: 'title' });
    if (won && !small) { const n = `wall${s}_${Math.max(0, save.best[s])}`; ready(ctx, [n]); const w = pic(ctx, n, -290, 20, 142, { width: 200, height: 260 }); w.alpha = 0; void w.tween({ alpha: 1 }, 1.2); if (clean) { const q = pic(ctx, 'seal', -200, -74, 143, { width: 84, height: 84 }); q.angle = -9; } text(ctx, 100, 112, line[lang], fit(line[lang], 900, 32, 27), 142, { width: 500 }); if (who !== 'me') { pic(ctx, `${who}_h0`, 366, 176, 143, { width: 110, height: 110 }); } }
    if (!won && missed.size) { const list = [...missed].slice(-4); text(ctx, 0, 132, UI.wrongs[lang], 28, 142); list.forEach((r, i) => { const x = (i - (list.length - 1) / 2) * 196, c = def.change?.[r] ?? RULES[r]; pic(ctx, 'g_' + (r === 'gate' && def.change?.gate && !night ? 'gate2' : r), x - 44, 66, 142, { width: 76, height: 76 }); if (c.stop) pic(ctx, 'i_stop', x + 26, 66, 142, { width: 60, height: 65 }); if (c.act !== 'none' || !c.stop) pic(ctx, 'i_' + c.act, x + (c.stop ? 74 : 36), 66, 142, { width: 66, height: 72 }); }); }
    if (night) text(ctx, 0, won || !missed.size ? 90 : -58, put(UI.best[lang], save.far), 34, 142); if (!small) { pic(ctx, 'grain', won ? 30 : -60, won ? 6 : -40, 142, { width: 56, height: 56 }); text(ctx, won ? 110 : 20, won ? 6 : -40, `+${got}`, 40, 142); }
    if (won && first && s === 0) text(ctx, 100, -58, UI.dbl[lang], 26, 142, { width: 520 });
    const go = (scene: string, d?: unknown) => (): void => ctx.goto(scene, d), items = won && night ? [{ label: UI.go[lang], to: go('street', { ...trip, night: (trip.night ?? 0) + 1, faces: Math.max(0, walk.faces - 1) }) }, { label: UI.back[lang], to: go('night') }] : trip.role ? [{ label: won && twice ? UI.go[lang] : UI.again[lang], to: won && twice && trip.role === 'shoes' ? go('end', { kind: 'umbrella' }) : won && twice ? go('roles') : go('street', trip) }, { label: UI.back[lang], to: go('roles') }] : night ? [{ label: UI.again[lang], to: go('night') }, { label: UI.wall[lang], to: go('wall') }] : [{ label: won ? UI.go[lang] : UI.again[lang], to: go('corner', { street: won ? s + 1 : s }) }, { label: UI.shop[lang], to: go('stall', { street: won ? s + 1 : s }) }, { label: UI.wall[lang], to: go('wall') }];
    hold = new Menu(ctx, items.map((q, i) => ({ x: (i - (items.length - 1) / 2) * 274, y: -164, w: 264, h: 88, image: 'btn', label: q.label, size: fit(q.label, 216, 32, 24), pick: q.to })), 0, undefined, 144);
  };

  // ───────── Every frame ─────────
  let seat: { a: Actor; b: Person; at: number } | null = null, sent = false, first = { gate: 0, bell: 0 };
  const teach = (h: { walk: boolean }): void => {
    finger.visible = false; for (const q of hands) q.glow = 0; if (s !== 0 || night || trip.role || save.best[0] >= 0) { if (!begun && !strip.visible) tell(UI.hold[lang], 99); return; }
    const c = plan.cues.find((q) => walk.t < q.t1 + 0.3 && walk.t > q.t0 - 3), i = c ? plan.cues.filter((q) => q.sign === c.sign && q.i <= c.i).length : 9; const point = (k: number): void => { const q = hands[k]; q.glow = 1; finger.visible = true; finger.x = q.x + 26; finger.y = q.y - 44 + Math.sin(ctx.time.now * 7) * 6; };
    if (!begun) { if (!strip.visible) tell(UI.hold[lang], 99); point(3); return; } if (!c || i > 2) return;
    if (c.sign === 'gate') { if (walk.t < c.t0 - 0.2) { if (i === 1 && sayFor < 0.2) tell(UI.watch[lang], 0.5); } else if (walk.t < c.t1 - 0.05) point(0); if (first.gate !== i && walk.t > c.t0) first.gate = i; }
    if (c.sign === 'bell') { if (walk.t > c.t0 - 0.1 && walk.t < c.t1) { tell(UI.let[lang], 0.3); } else if (walk.t >= c.t1 && !h.walk) { tell(UI.resume[lang], 0.3); point(3); } }
  };
  const update = (dt: number): void => {
    if (sayFor > 0) { sayFor -= dt; if (sayFor <= 0) strip.visible = words.visible = false; } for (const b of bubbles) { b.left -= dt; if (b.left <= 0) b.parts.forEach((a) => a.kill()); } for (let i = bubbles.length - 1; i >= 0; i--) if (bubbles[i].left <= 0) bubbles.splice(i, 1);
    if (hold) { hold.step(dt); if (pausedNow || over) { if (pausedNow) return; } } if (!over && ctx.input.pressed('pause')) { openPause(); return; }
    const h = readHands(); if (!begun && h.walk) { begun = true; sayFor = 0.01; if (def.lead) tell(put(STREET[11][lang], ''), 1.5); } if (!over) teach(h);
    let rate = begun && !over ? 1 : 0; const right = rightAt(plan, walk.t);
    if (rate && !scene) {
      if (h.walk && !was) { if (ctx.time.now - lastWalk < 0.32) moveUp(); lastWalk = ctx.time.now; } if (ctx.input.pressed('quick')) moveUp(); was = h.walk;
      if (fast > 0) { fast -= dt; rate = 1.55; } const idle = !h.walk && right.walk && rightAt(plan, walk.t - 0.6).walk && rightAt(plan, walk.t + 0.25).walk && !lead; slow = idle ? slow + dt : 0; if (slow > 0.45 && calm(0.3)) { rate = 0.31; if (slow > 1.25) { slow = 0.45; if (place < 9) fallBack(); else if (++fallen % 2 === 0) { walk.count({ cue: -1, bad: 0.5, why: 'stood' }); tell(WHY.stood[lang]); } } }
    }
    if (scene) { rate = 0; talk(dt, h.pick); } if (crouch > 0) { crouch -= dt; if (crouch <= 0) { if (walk.faces > 0) walk.faces--; else walk.row += 2; tell(UI.gave[lang]); hear(ctx, 'away', 1, 1.2); } }
    const before = walk.t; if (rate) {
      const marks = walk.step(dt * rate, h.walk || crouch > 0, crouch > 0 ? 'none' : h.act); marks.forEach(mark); if (walk.over) { finish(false); } else if (walk.done) finish(true);
      for (const c of plan.cues) { const ht = headTime(c); if (!rung.has(c.i) && walk.t >= ht) { rung.add(c.i); if (walk.t < c.t1) signal(c); } if (!closed.has(c.i) && walk.t >= ht + (c.t1 - c.t0)) { closed.add(c.i); ending(c); } if ((c.sign === 'ask' || c.sign === 'roll') && before < c.t0 + 0.3 && walk.t >= c.t0 + 0.3) { scene = { c, t: 0, step: 0, said: 0, from: 0 }; if (c.sign === 'ask') { scene.asker = new Person(ctx, 'asker', 25); scene.asker.put(Math.min(full() / 2, 700), GROUND - 26, { walk: true, act: 'turn', high: 0, foot: 0, face: 2 }, 1); if (!asked) tell(ASKING[lang], 4); } else { tell(CALLED[lang], 11); showPick(true); pickHand.a.setImage('k_voice'); pickHand.t.setText(UI.yes[lang]); } } }
      if (signs.has('drum')) { const quiet = plan.cues.some((c) => c.sign === 'drum' && walk.t > headTime(c) && walk.t < headTime(c) + c.t1 - c.t0), k = Math.floor(walk.t / (STEP * 2)); if (!quiet && k !== Math.floor(before / (STEP * 2))) hear(ctx, 'drum', 0.55); }
    }
    draw(dt, h, rate);
  };
  const missed = new Set<Sign>(); const mark = (m: Mark): void => {
    if (m.bad && m.cue >= 0) missed.add(plan.cues[m.cue].sign); if (!m.bad) { hear(ctx, 'right', 0.35, 1 + Math.min(6, walk.row) * 0.05); return; } const why = m.why === 'ok' ? 'miss' : m.why; tell(s === 0 && walk.wrong === 1 && !night ? UI.noticed[lang] : WHY[why][lang], 2.4); hear(ctx, 'nope', 0.25, 0.7);
    if (roleText) roleText.setText(put(UI.warnWrong[lang], Math.min(2, walk.wrong)));
  };
  if (roleText) roleText.setText(put(UI.warnWrong[lang], 0)); if (trip.role === 'drum') ctx.time.after(0.6, () => tell(UI.late[lang], 4));
  let steps = -1;
  const draw = (dt: number, h: { walk: boolean; act: Act; pick: boolean }, rate: number): void => {
    const t = walk.t, x = walked(plan, t) * SPEED; slide(x); const right = rightAt(plan, t), standing = over || !begun;
    const f = Math.floor(foot() * 2); if (rate && f !== steps) { steps = f; if (right.walk) hear(ctx, 'step', walk.faces ? 0.35 : 0.55, 0.94 + ((f * 7) % 5) * 0.03); }
    // The third street: one who errs is asked to sit.
    if (s === 2 && !night && !sent && plan.cues.some((c) => c.wrong[0] && c.t1 < t - 1.5 && !plan.cues.some((d) => d.wrong[0] && d.i > c.i && d.i < c.i + 9)) && calm(0.4)) { const m = men.find((q) => q.who === 'shoes'); sent = true; if (m) { m.gone = true; m.body.kill(); const at = walked(plan, t) + (m.slot * GAP + 60) / SPEED, b = new Person(ctx, 'shoes', -3), a = pic(ctx, 'stool', 0, GROUND + 60, -4); seat = { a, b, at }; tell(UI.tired[lang], 3); hear(ctx, 'sit'); } } if (seat) { const sx = X(seat.at); seat.a.x = sx; seat.b.put(sx, GROUND + 30, { walk: false, act: 'none', high: 0, foot: 0, face: 0, sit: true }, dt); if (sx < -1100) { seat.b.kill(); seat.a.kill(); seat = null; } }
    const ease = Math.min(1, dt * 3.2);
    for (const m of men) {
      if (m.gone) continue; const goal = PX + m.slot * GAP, tm = t + m.slot * STEP, k = def.wrong && WRONG[m.id] !== undefined && WRONG[m.id] < def.wrong ? WRONG[m.id] : -1, late = LATE[m.who] ?? (((m.id * 37) % 7) - 3) * 0.012, pose = standing || scene ? { walk: false, act: 'none' as Act, high: 0 } : lead ? { walk: h.walk, act: h.act, high: walk.high } : poseAt(plan, tm, k, late, mirror), lag = lead || standing || scene ? 0 : (pose.walk ? 0 : -26) + (right.walk ? 0 : 26), body = m.body, now = body.x || goal, nx = body.x === 0 && body.y === 0 ? goal : now + (goal + lag - now) * ease, c = plan.cues.find((q) => tm >= q.t0 && tm < q.t1), show: Show = { ...pose, foot: tm / STEP + (m.id % 2) * 0.5, face: over && !sit ? faceOf(m) : faceOf(m), back: c?.sign === 'bridge' && pose.act === 'lift' };
      if (lead) { const q = follow[Math.min(follow.length - 1, Math.round((-m.slot * STEP) / 0.05))]; if (q && !standing) { show.walk = q.walk; show.act = q.act; show.high = q.high; } } const passing = Math.abs(nx - goal) > 60 ? -10 : 0; body.put(nx, GROUND + passing + (m.id % 2) * 6, show, dt);
      if (m.twin) { const real = standing ? pose : poseAt(plan, tm, k, late); m.twin.put(nx + 26, 18, { ...real, foot: show.foot, face: 0 }, dt); m.twin.fade(0.62); } if (m.shade) shadeOf(m.shade, nx, c?.sign === 'shadow', dt); if (m.water) { const on = plan.cues.some((q) => q.sign === 'bridge' && tm > q.t0 - 0.2 && tm < q.t1 + 0.2); m.water.x = nx + 10; m.water.y = GROUND - 84; m.water.scaleY = -0.8; m.water.scaleX = k >= 0 ? 1.3 : 0.9; m.water.alpha += ((on ? (k >= 0 ? 0.95 : 0.5) : 0) - m.water.alpha) * Math.min(1, dt * 6); m.water.angle = k >= 0 ? Math.sin(t * 5) * 9 : 0; }
    }
    follow.unshift({ walk: h.walk, act: h.act, high: walk.high }); while (follow.length > 130) follow.pop(); const mine = sit ? false : h.walk && !scene && begun && !over; myFoot += mine ? dt / STEP : 0; const drift = begun && !over && !scene ? (h.walk === right.walk ? 0 : h.walk ? 46 : -46) : 0; offset += (drift - offset) * Math.min(1, dt * 2.4);
    const cn = plan.cues.find((q) => t >= q.t0 && t < q.t1), act = sit || crouch > 0 || over ? 'none' : h.act; me.put(PX + offset, GROUND - 12, { walk: mine && crouch <= 0, act, high: walk.high, foot: right.walk && mine ? foot() : myFoot, face: 0, sit: sit || crouch > 0, back: cn?.sign === 'bridge' && act === 'lift' }, dt); myTwin?.put(PX + offset + 26, 12, { walk: mine, act, high: walk.high, foot: foot(), face: 0 }, dt); if (myShade) shadeOf(myShade, PX + offset, cn?.sign === 'shadow', dt);
    // Turned away, or down on the ground: the ones ahead can hardly be seen.
    const blind = !lead && !over && (h.act === 'turn' || crouch > 0) ? 0.9 : 0; dark += (blind - dark) * Math.min(1, dt * 7); dim.x = PX + 560; dim.alpha = dark; haze.forEach((a, i) => { a.x = (((i * 640 - x * 0.35) % 1920) + 1920) % 1920 - 960; });
    for (const p of spots) { const px = X(p.at); if (!p.parts.length && px < full() / 2 + 700 && px > -1500) build(p); if (p.parts.length) { const w = (p.cue.t1 - p.cue.t0) * SPEED; for (const q of p.parts) { q.a.x = px + q.dx; const st = q.a.state; if (st.run) q.a.x += Math.max(0, Math.min(Number(st.run), PX + 60 - q.a.x)); if (st.fall !== undefined) { const u = (ctx.time.now * 0.42 + Number(st.fall)) % 1; q.a.y = 190 - u * 370; q.a.x += Math.sin(u * 9 + Number(st.fall) * 20) * 26; q.a.angle = u * 300; q.a.alpha = Math.min(1, (1 - u) * 4); } } if (p.cue.sign === 'child' && t > p.cue.t1) { const a = p.parts[0].a; a.y += dt * 60; a.alpha = Math.max(0, a.alpha - dt * 1.4); } if (p.cue.sign === 'name' && !p.first && t > headTime(p.cue)) { p.first = 1; } if (p.cue.sign === 'name' && p.first === 1 && t > p.cue.t0 - 0.5) { p.first = 2; bubble(NAMES[p.cue.i % 3][lang], Math.min(330, px + w / 2 + 130), 172, 1.7); hear(ctx, 'call', 1, 1.1); } if (px + w < -1500) { p.parts.forEach((q) => q.a.kill()); p.parts = [{ a: pic(ctx, 'shade', -3000, 0, -60), dx: -3000 }]; } } }
    for (const q of sights) { const px = X(q.at); if (!q.out && px < full() / 2 + 300) { q.out = true; q.parts = q.q.pics.map((n, i) => pic(ctx, 's_' + n, px, 0, q.q.low ? -7 : -20 + i * 0.1)); } if (q.out && px > -1300) q.q.move(q.parts, px, ctx.time.now, PX - px); }
    let reach = false; for (const d of drops) { const px = X(d.at); if (d.done) continue; if (!d.a && px < PX + GAP * 1.4) { d.a = pic(ctx, 'drop', px, GROUND + 90, 21, { width: 80, height: 54 }); void d.a.tween({ y: GROUND + 8 }, 0.35, 'in'); hear(ctx, 'step', 1, 0.7); } if (d.a) d.a.x = px; if (d.a && px < PX + 130 && px > PX - 90) { reach = true; if (h.pick && !scene && crouch <= 0) { d.done = true; const a = d.a; crouch = 1.2; hear(ctx, 'lift'); ctx.time.after(0.4, () => a.kill()); } } if (px < -1200) d.done = true; } if (!scene) showPick(reach && !over);
    faces(dt);
  };
  const follow: { walk: boolean; act: Act; high: number }[] = [];
  // The followers of the last street read what you did a little earlier; the list grows by one each twentieth of a second.
  const shadeOf = (q: Actor[], x: number, on: boolean | undefined, dt: number): void => { q[0].x = x + 56; q[0].y = GROUND + 196; q[1].x = x + 60; q[1].y = GROUND + 322; for (const a of q) a.alpha += ((on ? 1 : 0) - a.alpha) * Math.min(1, dt * 7); };
  let bank = 0; ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => { if (lead) { bank += dt; const n = Math.floor(bank / 0.05); bank -= n * 0.05; const last = follow[0]; if (last) { follow.shift(); for (let i = 0; i < n; i++) follow.unshift({ ...last }); if (!n && !follow.length) follow.unshift(last); } } update(dt); } });
}
const fitWide = (v: string): number => { let n = 0; for (const ch of v) n += ch.charCodeAt(0) > 0x2e00 ? 28 : 15; return n; };
const NAMES: Say[] = [{ en: 'You there, in the hat?', ja: '笠の、おひとり？', zh: '戴斗笠的那位？' }, { en: 'Zhao? Is that you?', ja: 'テルちゃん？　あなたなの？', zh: '小照？是你吗？' }, { en: 'Come in. Supper is ready.', ja: 'お入り。ごはんよ。', zh: '进来吧，饭好了。' }];
/** Two moments of a street with room to pick something up. */
const gaps = (cues: Cue[]): number[] => { const out: number[] = []; for (const [a, b] of [[0.2, 0.45], [0.55, 0.8]]) { let best = -1, at = 0; cues.forEach((c, i) => { const n = cues[i + 1]; if (!n || i / cues.length < a || i / cues.length > b) return; const g = n.t0 - c.t1; if (g > best) { best = g; at = c.t1 + 0.7; } }); if (best > 1.9) out.push(at); } return out; };

// ───────── Small sights, two for every street. move: actors, x of the sight, time, how far past it the player is ─────────
interface Sight { pics: string[]; low?: boolean; move: (a: Actor[], x: number, t: number, past: number) => void }
const still = (y: number, stir: (a: Actor, t: number, past: number) => void = () => undefined): Sight['move'] => (a, x, t, past) => a.forEach((q) => { q.x = x; q.y = y; stir(q, t, past); });
const SIGHTS: Sight[][] = [
  [{ pics: ['knife'], move: still(GROUND + 122, (a, t) => { a.angle = Math.sin(t * 5) * 1.6; }) }, { pics: ['cat0', 'cat1'], move: (a, x, _t, past) => { const low = past > -120 && past < 160; a.forEach((q, i) => { q.x = x + past * 0.25; q.y = 142; q.visible = low === (i === 1); }); } }],
  [{ pics: ['robe'], move: still(150, (a, _t, past) => { a.y = 150 + Math.max(0, Math.min(150, (past + 200) * 0.5)); }) }, { pics: ['vat'], move: still(GROUND + 88, (a, t) => { a.scaleX = 1 + Math.sin(t * 4) * 0.03; }) }],
  [{ pics: ['vat', 'lid'], move: (a, x, t) => { a[0].x = a[1].x = x; a[0].y = GROUND + 88; a[1].y = GROUND + 124 + Math.max(0, Math.sin(t * 1.7)) * 22; } }, { pics: ['bottle'], move: still(GROUND + 80) }],
  [{ pics: ['boat'], move: still(GROUND + 128, (a, t) => { a.y += Math.sin(t * 1.4) * 4; a.angle = Math.sin(t * 1.1) * 2; }) }, { pics: ['sunk'], move: still(GROUND + 96, (a, t) => { a.y += Math.sin(t * 1.4) * 5; }) }],
  [{ pics: ['bowl', 'bowl'], move: (a, x) => { a.forEach((q, i) => { q.x = x + i * 200; q.y = GROUND + 48; }); } }, { pics: ['tail'], move: still(GROUND + 88, (a, t) => { a.angle = Math.sin(t * 9) * 2; }) }],
  [{ pics: ['hand'], move: (a, x, t) => { a[0].x = x + Math.max(0, Math.sin(t * 1.3)) * 50; a[0].y = 76; } }, { pics: ['noshade'], move: still(GROUND + 150) }],
  [{ pics: ['cloud'], low: true, move: (a, _x, t, past) => { a[0].x = -130 + Math.sin(t) * 10; a[0].y = 226; a[0].alpha = Math.max(0, Math.min(1, 2 - Math.abs(past) / 300)); } }, { pics: ['sugar'], move: still(GROUND + 130) }],
  [{ pics: ['oar'], move: still(GROUND + 118, (a, t) => { a.angle = Math.sin(t * 2) * 9; }) }, { pics: ['twin'], move: (a, x, _t, past) => { a[0].x = x + past * 0.7; a[0].y = 96; } }],
  [{ pics: ['bare'], move: still(GROUND + 150) }, { pics: ['cloth'], move: still(GROUND + 150, (a, t, past) => { a.angle = past > 60 ? Math.sin(t * 8) * 2.4 : 0; }) }],
  [{ pics: ['plate', 'plate'], move: (a, x) => { a.forEach((q, i) => { q.x = x + i * 190; q.y = 60; }); } }, { pics: ['bower'], move: still(GROUND + 132) }],
  [{ pics: ['clogs'], low: true, move: (a, x, _t, past) => { a[0].x = x - past * 0.6; a[0].y = GROUND - 40; } }, { pics: ['float'], move: (a, x, t, past) => { a[0].x = x + past * 0.5; a[0].y = 90 + Math.sin(t * 1.6) * 14; } }],
  [{ pics: ['eyes'], move: still(150) }, { pics: ['homegate'], move: still(GROUND + 190) }],
];
