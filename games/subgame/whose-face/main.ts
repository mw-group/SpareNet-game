// Whose Face Today: four clans hate each other in a ring; whoever wears a face belongs to that clan.
//
// sim.ts the whole play without a picture (check.mjs lets three kinds of players walk through it); play.ts shows it and takes the hands;
// main.ts title, crossroads, long table, end; art.ts all pictures (drawn by brush.ts, or files); desk.ts sheets and buttons;
// words.ts all texts; store.ts what is remembered; sound/make.py makes the sounds.
import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';
import { ALL, IMAGES, PAL, plate as plateOf, prepare } from './art';
import { Desk } from './desk';
import { Play, helpSheet, hills, ring, theme, type Trip } from './play';
import { COST, STAGES, ownedAt, suit, type Clan, type Face, type Skill } from './sim';
import { MUSIC, SOUNDS, hear } from './sounds';
import { crowdOf, fresh, load, store, type Kept } from './store';
import { DOES, FOLK, PLACE, STORY, W, say } from './words';

let desk: Desk | null = null, play: Play | null = null, tick: ((dt: number) => void) | null = null, visit = 0;
const pic = (ctx: Ctx, image: string, x: number, y: number, w: number, h: number, layer: number): Actor => ctx.world.spawn({ x, y, image, size: { width: w, height: h }, layer });
const back = (ctx: Ctx, color: string): void => { ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 4000, height: 2400, color }, layer: -20 }); };
const page = (enter: (ctx: Ctx, live: () => boolean) => Promise<void>) => ({ controls: 'none' as const, enter(ctx: Ctx) { desk = null; play = null; tick = null; const me = ++visit; void enter(ctx, () => me === visit); }, update(_: Ctx, dt: number) { tick?.(dt); desk?.update(dt); } });

async function title(ctx: Ctx, live: () => boolean): Promise<void> {
  const keep = load(ctx), known = keep.tips.length > 0; back(ctx, '#ef8f5c'); await prepare(ctx, ['title', 'face-ox', 'face-crow', 'face-ape', 'face-otter', 'face-own', 'me']); if (!live()) return;
  pic(ctx, 'title', 0, 0, 720, 1280, 0); const name = ctx.world.spawn({ x: 0, y: 484, text: { text: say(ctx, W.title), size: 96, font: 'title', color: '#fffaf0', outline: { color: PAL.ink, width: 14 }, shadow: { color: PAL.ink, dy: -7 } }, layer: 5 }); if (name.width > 650) name.scaleX = name.scaleY = 650 / name.width;
  ctx.world.spawn({ x: 0, y: 372, text: { text: say(ctx, W.blurb), size: 25, font: 'text', color: PAL.ink, width: 640 }, layer: 5 });
  // The ring of grudges: four masks that go round; one tap puts one on the child.
  const body = pic(ctx, 'me', 0, -86, 180, 220, 6), face = pic(ctx, 'face-own', 0, -36, 168, 168, 7), masks = (['ox', 'crow', 'ape', 'otter'] as Clan[]).map((c) => pic(ctx, 'face-' + c, 0, 0, 150, 150, 5)); let on = -1;
  desk = new Desk(ctx, theme()); const s = desk.sheet(40), hots = masks.map((m, i) => s.hot(0, 0, 150, 150, [], () => { on = on === i ? -1 : i; hear(ctx, on < 0 ? 'off' : 'on-' + ['ox', 'crow', 'ape', 'otter'][i]); face.setImage('face-' + (on < 0 ? 'own' : ['ox', 'crow', 'ape', 'otter'][on])); face.scaleX = face.scaleY = 1.35; void face.tween({ scaleX: 1, scaleY: 1 }, 0.25, 'back'); }, true));
  // The rest is painted behind the title, so that nothing empty comes after the button.
  let gone = false; const rest = prepare(ctx, [...ALL, known ? 'ground-market' : 'ground-' + STAGES[0].ground]);
  s.button(0, -396, 400, 116, 'main', say(ctx, known ? W.go : W.start), () => { if (gone) return; gone = true; void rest.then(() => { if (live()) ctx.goto(known ? 'cross' : 'play', { n: 0, faces: [null, null], mode: 'plain' } satisfies Trip); }); }, { size: 42, font: 'title', color: '#fffaf0' }); s.first = 4; s.eager = true;
  s.button(-140, -522, 256, 84, 'side', say(ctx, W.help), () => { void prepare(ctx, ['arrow', 'loop']).then(() => { if (live()) helpSheet(desk!, ctx); }); }, { size: 28 }); s.button(140, -522, 256, 84, 'side', say(ctx, W.sets), () => settings(ctx), { size: 28 });
  if (Desk.keyed) desk.stand(s.hots[4]); hills(ctx, 0, keep.sound);
  tick = () => { const t = ctx.time.now * 0.35; masks.forEach((m, i) => { const a = Math.PI / 2 - t - (i * Math.PI) / 2; m.x = Math.cos(a) * 252; m.y = -46 + Math.sin(a) * 214; m.scaleX = m.scaleY = on === i ? 0.5 : 0.92 + Math.sin(a) * -0.1; m.alpha = on === i ? 0.35 : 1; hots[i].x = m.x; hots[i].y = m.y; }); body.y = -86 + Math.abs(Math.sin(ctx.time.now * 2)) * 4; };
}
function settings(ctx: Ctx): void {
  const keep = load(ctx), s = desk!.over(), label = (): string => `${say(ctx, W.music)}  ${say(ctx, keep.sound ? W.on : W.off)}`; s.back = () => s.close(); s.plate('paper', 0, 0, 500, 460); s.text(0, 164, say(ctx, W.sets), 36, { font: 'title' });
  const b = s.button(0, 66, 360, 82, 'side', label(), () => { keep.sound = !keep.sound; store(ctx, keep); hills(ctx, 0, keep.sound); b.parts[1].setText(label()); }, { size: 27 });
  s.button(0, -30, 360, 82, 'side', say(ctx, W.reset), () => { const q = desk!.over(); q.back = () => q.close(); q.plate('paper', 0, 0, 470, 260); q.text(0, 56, say(ctx, W.reset) + '?', 32); q.button(-110, -50, 196, 80, 'side', say(ctx, W.no), () => q.close(), { size: 28 }); q.button(110, -50, 196, 80, 'main', say(ctx, W.yes), () => { store(ctx, fresh()); ctx.goto('title'); }, { size: 28, color: '#fffaf0' }); }, { size: 27 });
  s.button(0, -150, 250, 80, 'main', say(ctx, W.ok), () => s.close(), { size: 28, color: '#fffaf0' }); s.first = 2;
}

/** The crossroads: which stretch, which faces, what to learn. */
async function cross(ctx: Ctx, live: () => boolean): Promise<void> {
  const keep = load(ctx); back(ctx, '#e6b98f'); await prepare(ctx, [...ALL, 'ground-market']); if (!live()) return;
  pic(ctx, 'ground-market', 0, 0, 1120, 1440, 0); hills(ctx, keep.done, keep.sound); desk = new Desk(ctx, theme()); const s = desk.sheet(40); s.back = () => ctx.goto('title');
  const over = keep.done >= 12, open = (n: number): boolean => (keep.mode === 'rev' ? n <= keep.rev : n <= keep.done); let at = Math.max(0, Math.min(11, keep.mode === 'rev' ? keep.rev : over ? keep.at : keep.done));
  s.text(-332, 598, say(ctx, W.cross), 42, { at: 'left', font: 'title', color: '#fffaf0', outline: { color: PAL.ink, width: 9 } }); s.pic('cone', 156, 598, 44, 44, 4); const purse = s.text(186, 598, '', 32, { at: 'left', font: 'number', color: '#fffaf0', outline: { color: PAL.ink, width: 7 } }); s.button(318, 598, 78, 74, 'side', '', () => ctx.goto('title'), { icon: 'back' });
  // Twelve stretches in two rows.
  const cells: Actor[][] = []; STAGES.forEach((_, n) => { const x = -290 + (n % 6) * 116, y = 508 - Math.floor(n / 6) * 104, on = open(n), p = s.plate(on ? 'slot' : 'shut', x, y, 108, 98, 1), t = s.text(x - (on ? 0 : 0), y + (on ? 12 : 0), String(n + 1), 36, { font: 'number', color: on ? PAL.ink : '#8a7f88' }), parts = [p, t]; if (on) { const bar = s.text(x, y - 24, `${keep.crowd[n]} / 8`, 24, { font: 'number', color: keep.crowd[n] >= 8 ? '#c0492f' : '#8a7467' }); parts.push(bar); if (keep.badge[n]) parts.push(s.pic('badge', x + 38, y + 32, 34, 34, 4)); if (STAGES[n].boss) parts.push(s.pic('face-' + ['ox', 'oxape', 'none'][[3, 7, 11].indexOf(n)], x - 38, y + 32, 38, 38, 4)); } cells.push(parts); s.hot(x, y, 108, 98, parts, () => { at = n; keep.at = n; store(ctx, keep); ready(); show(); }).off = !on; });
  // The signpost.
  s.plate('wood', 0, 216, 692, 256, 1); const name = s.text(0, 306, '', 38, { font: 'title' }), info = s.text(0, 128, '', 28, { color: '#5a3622' }); let mobs: Actor[] = [];
  const owned = ownedAt(keep.done); let hand: Face[] = [];
  // The faces that suit this stretch lie ready; whoever wants others taps them.
  const ready = (): void => { hand = suit(at, owned, keep.mode === 'rev').slice(0, keep.mode === 'one' ? 1 : 2); if (hand[0]) does.setText(say(ctx, DOES[hand[0]])); };
  const pickText = s.text(0, 62, say(ctx, owned.length ? (keep.mode === 'one' ? W.pickOne : W.pickTwo) : W.noFace), 25, { color: '#fffaf0', outline: { color: PAL.ink, width: 6 } }), does = s.text(0, -96, '', 24, { color: '#fffaf0', outline: { color: PAL.ink, width: 6 }, width: 680 }), faces = owned.map((f, i) => { const x = (i - (owned.length - 1) / 2) * 114, lit = s.plate('lit', x, -14, 108, 108, 1), p = s.plate('slot', x, -14, 108, 108, 1), a = s.pic('face-' + f, x, -12, 82, 82, 3), num = s.text(x + 38, -52, '', 24, { font: 'number', color: '#fffaf0', outline: { color: PAL.ink, width: 6 }, up: 6 }); s.hot(x, -14, 108, 108, [lit, p, a], () => { const k = hand.indexOf(f); if (k >= 0) { if (hand.length > 1) hand.splice(k, 1); } else { if (hand.length >= (keep.mode === 'one' ? 1 : 2)) hand.shift(); hand.push(f); } does.setText(say(ctx, DOES[f])); show(); }); return { f, lit, p, num }; });
  // Three things to learn.
  const cards = (['carve', 'lacquer', 'legs'] as Skill[]).map((k, i) => { const x = -230 + i * 230, y = -232, parts = [s.plate('slot', x, y, 222, 212, 1), s.pic(['chisel', 'lacquer', 'walk'][i], x - 64, y + 58, 64, 64, 3), s.text(x + 34, y + 74, say(ctx, W[k]), 28, { font: 'title', width: 130 })], what = s.text(x, y - 10, say(ctx, W[k + 'Is']), 23, { width: 206, color: '#7a6458' }), level = s.text(x + 34, y + 42, '', 24, { font: 'number', color: '#c0492f' }), price = s.text(x + 14, y - 68, '', 30), c = s.pic('cone', x - 38, y - 68, 34, 34, 4); s.hot(x, y, 222, 212, [...parts, what, level, price, c], () => { const cost = COST[k][keep.skills[k]]; if (cost === undefined || cost > keep.cones) { hear(ctx, 'no'); return; } keep.cones -= cost; keep.skills[k]++; store(ctx, keep); hear(ctx, 'buy'); show(); }); return { k, level, price, c, all: [...parts, what, level, price, c] }; });
  const show = (): void => {
    purse.setText(String(keep.cones)); const st = STAGES[at], few = (c: Clan): number => (st.mobs[c] ?? 0) + (st.elders?.[c] ?? 0); name.setText(`${at + 1}  ${say(ctx, PLACE[at])}`); info.setText(say(ctx, W.badge, st.limit) + (keep.badge[at] ? '  ✓' : '') + (keep.mode === 'one' && keep.one[at] ? '    ' + say(ctx, W.best, keep.one[at]) : '')); for (const a of mobs) a.kill(); mobs = [];
    const kinds = (['ox', 'crow', 'ape', 'otter'] as Clan[]).filter((c) => few(c)); kinds.forEach((c, i) => { const x = (i - (kinds.length - 1) / 2) * 164, big = kinds.length > 3 ? 84 : 104; mobs.push(s.pic('face-' + c, x - 34, 216, big, big, 4), s.text(x + 46, 212, '× ' + few(c), kinds.length > 3 ? 30 : 36, { font: 'number' })); }); cells.forEach((p, i) => { p[1].scaleX = p[1].scaleY = i === at ? 1.35 : 1; p[0].setImage(plateOf(ctx, i === at ? 'lit' : open(i) ? 'slot' : 'shut', 108, 98)); });
    for (const f of faces) { const k = hand.indexOf(f.f); f.lit.visible = k >= 0; f.p.visible = k < 0; f.num.setText(k >= 0 && keep.mode !== 'one' ? String(k + 1) : ''); }
    for (const c of cards) { const cost = COST[c.k][keep.skills[c.k]], ok = cost !== undefined && cost <= keep.cones; c.level.setText(`${keep.skills[c.k]} / ${COST[c.k].length}`); c.price.setText(cost === undefined ? say(ctx, W.full) : String(cost)); c.price.scaleX = c.price.scaleY = Math.min(1, 150 / Math.max(1, c.price.width)); c.c.visible = cost !== undefined; c.price.x = c.c.x + (cost === undefined ? 38 : 52); for (const a of c.all) a.alpha = ok || cost === undefined ? 1 : 0.62; }
  };
  s.button(0, -404, 420, 112, 'main', say(ctx, W.off2), () => ctx.goto('play', { n: at, faces: [hand[0] ?? null, hand[1] ?? null], mode: keep.mode } satisfies Trip), { size: 42, font: 'title', color: '#fffaf0' }); s.first = s.hots.length - 1;
  s.button(over ? -226 : -150, -524, over ? 216 : 280, 88, 'side', say(ctx, W.table), () => ctx.goto('table'), { size: 27, icon: 'table' }); s.button(over ? 0 : 150, -524, over ? 216 : 280, 88, 'side', say(ctx, W.help), () => helpSheet(desk!, ctx), { size: 27 });
  if (over) s.button(226, -524, 216, 88, 'side', say(ctx, W.modes), () => modes(ctx, keep), { size: 24 }); if (keep.mode !== 'plain') pickText.setText(say(ctx, keep.mode === 'rev' ? W.rev : W.pickOne)); if (keep.mode === 'rev') { pickText.visible = false; ring(s, 0, 70, 0.46, true); }
  ready(); show(); if (Desk.keyed) desk.stand(s.hots[s.first]);
}
function modes(ctx: Ctx, keep: Kept): void { const s = desk!.over(); s.back = () => s.close(); s.plate('paper', 0, 0, 520, 480); s.text(0, 176, say(ctx, W.modes), 34, { font: 'title' }); (['plain', 'rev', 'one'] as const).forEach((m, i) => s.button(0, 88 - i * 92, 420, 80, keep.mode === m ? 'main' : 'side', say(ctx, W[m]), () => { keep.mode = m; store(ctx, keep); ctx.goto('cross'); }, { size: 27, ...(keep.mode === m ? { color: '#fffaf0' } : {}) })); s.button(0, -190, 230, 74, 'side', say(ctx, W.ok), () => s.close(), { size: 26 }); s.first = ['plain', 'rev', 'one'].indexOf(keep.mode); }

/** The long table: ninety-six chairs. */
async function table(ctx: Ctx, live: () => boolean): Promise<void> {
  const keep = load(ctx); back(ctx, '#7a4a86'); await prepare(ctx, [...ALL, 'ground-stage']); if (!live()) return;
  pic(ctx, 'ground-stage', 0, 0, 1120, 1440, 0); desk = new Desk(ctx, theme()); const s = desk.sheet(40); s.back = () => ctx.goto('cross');
  s.text(-332, 598, say(ctx, W.table), 42, { at: 'left', font: 'title', color: '#fffaf0', outline: { color: PAL.ink, width: 9 } }); s.text(-332, 548, say(ctx, W.seats, crowdOf(keep)), 25, { at: 'left', color: '#fffaf0', outline: { color: PAL.ink, width: 6 } }); s.button(310, 588, 88, 84, 'side', '', () => ctx.goto('cross'), { icon: 'back' });
  s.plate('wood', 0, 60, 700, 890, 1); const kinds: Clan[] = ['ox', 'crow', 'ape', 'otter'];
  for (let n = 0; n < 12; n++) { s.text(-318, 456 - n * 72, String(n + 1), 22, { font: 'number', color: '#6b3f26' }); for (let i = 0; i < 8; i++) { const x = -256 + i * 80, y = 456 - n * 72, here = i < keep.crowd[n], a = here ? s.pic('folk-' + kinds[(n * 3 + i * 5 + (i >> 2)) % 4], x, y + 2, 56, 70, 3) : s.put(ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: 17, color: '#a8683c' }, layer: 43 })); if (!here) a.alpha = 0.5; s.hot(x, y, 76, 70, [a], () => { const [who, what] = FOLK[n * 8 + i]; tell(here ? say(ctx, who) : '', here ? say(ctx, what) : say(ctx, W.empty)); }); } }
  s.plate('paper', 0, -462, 690, 136, 1); const who = s.text(0, -430, '', 25, { font: 'title', color: '#a8502a' }), what = s.text(0, -476, '', 25, { width: 630 }), tell = (a: string, b: string): void => { who.setText(a); what.setText(b); what.y = a ? -480 : -462; }; tell('', say(ctx, crowdOf(keep) ? W.me2 : W.empty));
  s.button(0, -580, 380, 82, 'main', say(ctx, W.stories), () => { const q = desk!.over(); q.back = () => q.close(); q.plate('paper', 0, 0, 670, 760); q.text(0, 326, say(ctx, W.stories), 34, { font: 'title' }); (['crow', 'otter', 'ape', 'ox'] as Clan[]).forEach((c, i) => { const y = 232 - i * 138, has = keep.elders.includes(c), f = q.pic('face-' + c, -268, y, 88, 88, 4); f.alpha = has ? 1 : 0.3; q.text(-206, y, say(ctx, has ? STORY[c] : W.elderNo), 23, { at: 'left', align: 'left', width: 500, ...(has ? {} : { color: '#a79a8d' }) }); }); q.button(0, -318, 240, 78, 'main', say(ctx, W.ok), () => q.close(), { size: 28, color: '#fffaf0' }); }, { size: 27, color: '#fffaf0' });
  if (Desk.keyed) desk.stand(s.hots[0]);
}
async function end(ctx: Ctx, live: () => boolean): Promise<void> {
  const keep = load(ctx); back(ctx, '#ef8f5c'); await prepare(ctx, ALL); if (!live()) return; pic(ctx, 'title', 0, 0, 720, 1280, 0); const kinds: Clan[] = ['ox', 'crow', 'ape', 'otter'], n = Math.min(30, 6 + Math.round(crowdOf(keep) / 4));
  pic(ctx, plateOf(ctx, 'wood', 680, 96), 0, -250, 680, 96, 12); for (let i = 0; i < 13; i++) { const x = -288 + i * 48, y = i % 2 ? -262 : -236; ctx.world.spawn({ x, y, shape: { kind: 'circle', radius: 15, color: PAL.ink }, layer: 13 }); ctx.world.spawn({ x, y: y + 1, shape: { kind: 'circle', radius: 11, color: ['#fff3dc', '#efae2b', '#d8452f'][i % 3] }, layer: 13 }); } const crowd: Actor[] = []; for (let i = 0; i < n; i++) { const row = i % 2, x = -300 + (Math.floor(i / 2) * 600) / Math.max(1, Math.ceil(n / 2) - 1); crowd.push(pic(ctx, 'folk-' + kinds[(i * 3) % 4], x, row ? -330 : -176, 88, 110, row ? 14 : 10)); }
  pic(ctx, 'me', 0, -140, 100, 122, 11); pic(ctx, 'face-own', 0, -112, 94, 94, 11); pic(ctx, 'nobody', 190, -120, 110, 151, 9); pic(ctx, 'face-none', 190, -94, 78, 78, 9);
  desk = new Desk(ctx, theme()); const s = desk.sheet(40), lines = [W.end1, W.end2, W.end3]; let i = 0; s.plate('paper', 0, 330, 660, 250, 1); const x = s.text(0, 352, say(ctx, lines[0]), 30, { width: 580 }); hear(ctx, 'crowd'); s.button(0, -520, 340, 104, 'main', say(ctx, W.ok), () => { if (++i < 3) { x.setText(say(ctx, lines[i])); hear(ctx, 'home'); } else ctx.goto('cross'); }, { size: 34, color: '#fffaf0', font: 'title' }); hills(ctx, 0, keep.sound);
  tick = () => crowd.forEach((a, k) => { a.scaleY = 1 + 0.03 * Math.sin(ctx.time.now * 4 + k * 1.7); });
}

export default defineGame({
  screen: { width: 720, height: 1280, orientation: 'portrait' },
  assets: { images: IMAGES, fonts: { title: { ja: 'fonts/title-ja.ttf', zh: 'fonts/title-zh.ttf', en: 'fonts/title-en.ttf' }, text: { ja: 'fonts/text-ja.ttf', zh: 'fonts/text-zh.ttf', en: 'fonts/text-ja.ttf' }, number: 'fonts/title-en.ttf' }, sounds: SOUNDS, music: MUSIC },
  // In the order of a gamepad's buttons: A, X, B.
  actions: { move: { kind: 'stick', label: '+', keys: 'both' }, act: { kind: 'button', label: 'A', keys: ['KeyC', 'Space'] }, one: { kind: 'button', label: 'X', keys: ['KeyZ'] }, two: { kind: 'button', label: 'B', keys: ['KeyX'] }, ok: { kind: 'button', label: 'OK', keys: ['Enter', 'Space', 'NumpadEnter'] }, back: { kind: 'button', label: 'Back', keys: ['Backspace'] }, pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] } },
  start: 'title',
  scenes: {
    title: page(title), cross: page(cross), table: page(table), end: page(end),
    play: { controls: 'none', enter(ctx, data) { desk = null; play = null; tick = null; const me = ++visit, trip = (data as Trip | undefined) ?? { n: 0, faces: [null, null], mode: 'plain' }; back(ctx, '#3c5a46'); void prepare(ctx, [...ALL, 'ground-' + STAGES[trip.n].ground]).then(() => { if (me === visit) play = new Play(ctx, trip); }); hills(ctx, trip.n, load(ctx).sound); }, update(_, dt) { play?.update(dt); } },
  },
});
