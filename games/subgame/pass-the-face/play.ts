// Pass the Face On: one umbrella. The witnesses above, the own face in the middle, and then the owner comes through the gate.
import type { Actor, Ctx } from '../../../engine/api/core';
import { BLUE, CREAM, GREEN, INK, RED } from './art';
import { FaceView, rings, Table, told } from './face';
import { easeBack, easeOut, FAINT, L, Panel, Stage } from './kit';
import { idOf, nameOf, portrait, villager } from './pieces';
import { finished, load, pay, remember, store, things } from './progress';
import { affair, alike, asWitness, CASES, dice, SNOWMAN, VILLAGERS, type Affair, type Case, type Face, type Villager } from './rules';
import { hear, music } from './sounds';
import { UMBRELLA } from './words';

export const PLAIN: Face = [1, 1, 2, 1, 1, 1, 1, 0];
const RIBBON = [RED, BLUE];
/** Rain in front of a scene, thin and slow. */
export function rain(s: Stage, layer: number, n = 22): void { const all = Array.from({ length: n }, (_, i) => { const a = s.ctx.world.spawn({ x: (i * 197) % 1000 - 500, y: (i * 331) % 1700 - 850, layer: layer, shape: { kind: 'rect', width: 4, height: 34, color: '#4d7f8c', radius: 2 } }); a.alpha = 0.3; a.angle = -10; return a; }); s.each((dt) => { for (const a of all) { a.y -= 620 * dt; a.x -= 110 * dt; if (a.y < -860) { a.y += 1720; a.x = (a.x + 500 + 1000 * 3 + 137) % 1000 - 500; } } }); }
export const pauseSheet = (s: Stage, leave: () => void, change?: (open: boolean) => void): void => { const { platform } = s.ctx; platform.mayLeave(true); change?.(true); s.first = 'resume'; const q = new Panel(s, 540, 480, s.say('pause')), end = (): void => { q.close(); platform.mayLeave(false); change?.(false); }; q.button(0, 20, 420, 110, s.say('resume'), 'red', 'resume', end); q.button(0, -120, 420, 96, s.say('leave'), 'brown', 'leave', () => { end(); leave(); }); };

export function meScene(ctx: Ctx, data?: { again?: boolean }): void {
  const s = new Stage(ctx), p = load(ctx), again = !!data?.again; music(ctx); s.pic('bg-desk', 0, 0, L.back); s.sheet(0, 480, 620, 170, L.plate); s.sign(0, 510, s.say('you'), 58, RED, L.plate + 1); s.text(0, 440, s.say('youSub'), 32, INK, L.plate + 1);
  if (again) s.button(-300, 640, 90, 84, '', 'brown', L.hud, 'back', () => ctx.goto('village'), 'i-back'); else s.button(-300, 640, 90, 84, '', 'brown', L.hud, 'back', () => ctx.goto('title'), 'i-back');
  const t = new Table(s, (again ? p.look : null) ?? p.me ?? PLAIN, 60, things(p)); guide(s, t); const go = (): void => { t.on = false; hear(ctx, 'win'); p.look = [...t.face]; if (!again) p.me = [...t.face]; store(ctx, p); void s.wait(0.5).then(() => ctx.goto(again ? 'village' : 'play')); };
  s.button(0, -520, 420, 118, s.say('youDone'), 'red', L.hud, 'done', go); s.each(() => { if (ctx.input.pressed('ok') && !s.covered && t.on && ctx.time.now > 0.4) go(); });
}
/** Shows once how a part is changed. */
function guide(s: Stage, t: Table): void {
  const keys = s.ctx.input.device !== 'touch', w = s.say(keys && s.ctx.input.device === 'keys' ? 'swipeKeys' : 'swipe'), z = Math.min(32, 640 / s.wide(w)), y = t.view.y - 200, b = s.sheet(0, y, Math.min(690, s.wide(w) * z + 50), 60, L.line, '#fff6df'), a = s.text(0, y, w, z, INK, L.line + 1), h = s.pic('pointer', 0, t.view.y - 70, L.line + 2, 1.05); let u = 0;
  s.each((dt) => { if (!h.alive) return; if (t.touched) { for (const q of [a, b, h]) q.kill(); return; } u = (u + dt / 1.9) % 1; const k = Math.max(0, Math.min(1, (u - 0.2) / 0.45)); h.x = -80 + 160 * k; h.y = t.view.y - 78; h.alpha = u < 0.12 ? u / 0.12 : u > 0.8 ? (1 - u) / 0.2 : 1; });
}
/** Villagers and the friends of the party, by number. */
function folk(p: ReturnType<typeof load>): Villager[] { const l: Villager[] = [...VILLAGERS]; for (const [k, f] of Object.entries(p.friends)) l[100 + +k] = asWitness(f.habit, 'f' + k); return l; }
export function playScene(ctx: Ctx, data?: { mixed?: boolean }): void {
  const s = new Stage(ctx), p = load(ctx), mixed = !!data?.mixed || finished(p), n = p.done, r = dice(p.tries * 7 + 3), all = folk(p); let c: Case, u = n;
  if (mixed) { const known = Object.entries(p.friends).filter(([, f]) => asWitness(f.habit, '').wrong.length).map(([k]) => 100 + +k), who: number[] = []; if (known.length) who.push(known[p.mixed % known.length]); while (who.length < 3) { const k = Math.floor(r() * 11); if (!who.includes(k)) who.push(k); } c = { need: 88, who: who }; u = p.mixed % 14; }
  else { c = CASES[n]; if (p.fails >= 3 && !c.who.includes(1) && !c.of) c = { ...c, who: [...c.who, 1] }; }
  const a = affair(c, p.tries * 131 + n * 7 + 11, p.me ?? PLAIN, all), two = a.truth.length > 1, m = c.who.length, cw = m === 2 ? 312 : m === 3 ? 222 : 168, k = m === 2 ? 0.58 : m === 3 ? 0.44 : 0.34, faces: Face[] = a.truth.map(() => [...PLAIN]), used = a.truth.map(() => false); let me = 0, tea = p.up[2], seen = 0, cards: FaceView[] = [];
  music(ctx); s.pic('bg-desk', 0, 0, L.back); ctx.platform.event('level_start', { level: mixed ? 100 + p.mixed : n + 1 });
  s.button(-306, 634, 90, 84, '', 'brown', L.hud, 'pause', () => pauseSheet(s, () => ctx.goto('title')), 'i-pause'); const need = s.say('need', c.need); s.sheet(20, 634, 420, 84, L.hud); s.pic('umb-' + u, -130, 636, L.hud + 1, 0.42); s.sign(50, 636, need, Math.min(42, 300 / s.wide(need)), RED, L.hud + 1);
  const t = new Table(s, faces[0], -20, 6); t.changed = () => { faces[me] = [...t.face]; used[me] = true; };
  const open = (i: number): void => { const q = a.says[i], sp = q.via >= 0 ? q.via : q.who, left = tea > 0 && !(q as { cup?: boolean }).cup && (sp === SNOWMAN || q.side || all[sp].blind >= 0) ? tea : 0; seen = i; hand?.(); villager(s, p, { who: sp, say: q, own: faces[me], hat: c.odd === 'hat' ? a.truth[0] : undefined, tea: left, line: n === 1 && q.who === 0 && !mixed ? s.say('same') : undefined, pour: () => pour(i), copy: n > 0 ? () => { t.set(q.face.map((v, j) => q.dark[j] ? t.face[j] : v)); t.changed?.(); hear(ctx, 'land'); } : undefined }); };
  /** A cup of tea: the one who tells looks again where nobody looked. */
  const pour = (i: number): void => { const q = a.says[i] as Affair['says'][0] & { cup?: boolean }, sp = q.via >= 0 ? q.via : q.who, real = a.truth[q.of]; tea--; q.cup = true; const parts = q.side ? [3, 6] : sp === SNOWMAN ? [0, 1, 2, 3, 4, 5, 6, 7] : [all[sp].blind]; q.face = q.face.map((v, j) => parts.includes(j) ? real[j] : v); if (sp === SNOWMAN) q.dark = q.dark.map((_, j) => ![...parts].includes(j)); q.side = false; const f = cards[i], [x, y] = f.spot(parts[0]); f.kill(); cards[i] = told(s, q, f.x, f.y, k, L.plate + 1, c.odd === 'hat' ? a.truth[0] : undefined); hear(ctx, 'win'); s.fx.burst({ image: s.art.need('spark'), count: 14, speed: [60, 200], life: [0.4, 0.8], size: [36, 8] }, x, y); toast(s, s.say('teaGot')); };
  a.says.forEach((q, i) => {
    const x = (i - (m - 1) / 2) * (cw + (m === 4 ? 5 : 14)), y = 408, b = s.sheet(x, y, cw, 296, L.plate, '#f3dcae'), sp = q.via >= 0 ? q.via : q.who, nm = q.via >= 0 && s.lang !== 'en' ? nameOf(s, q.who) + ' > ' + nameOf(s, sp) : nameOf(s, sp); cards[i] = told(s, q, x, y + 26, k, L.plate + 1, c.odd === 'hat' ? a.truth[0] : undefined); s.text(x, y - 122, nm, Math.min(28, (cw - 20) / s.wide(nm)), INK, L.plate + 2);
    if (q.via >= 0) { portrait(s, q.who, x - cw / 2 + 34, y + 116, 0.13, L.plate + 3); s.pic('arrow', x - cw / 2 + 76, y + 116, L.plate + 3, 0.5); } if (c.odd === 'twins') s.sheet(x, y + 142, 84, 26, L.plate + 3, RIBBON[q.of]); s.tappable([b], 'say' + i, cw, 296, () => open(i));
  });
  if (two) [0, 1].forEach((i) => { const x = i ? 300 : -300; s.sheet(x, 70, 84, 26, L.plate + 1, RIBBON[i]); s.button(x, -10, 92, 120, 'AB'[i], i ? 'blue' : 'red', L.plate, 'face' + i, () => flip(i)); });
  const flip = (i: number): void => { me = i; t.face = [...faces[i]]; t.view.show(t.face); t.draw(); hear(ctx, 'page'); t.view.hop(0); if (mark) mark.x = i ? 300 : -300; }, mark = two ? s.pic('ring', -300, -8, L.plate + 3, 0.82) : null;
  let hand: (() => void) | null = null;
  const go = (): void => { if (!t.on) return; if (used.some((v) => !v)) { hear(ctx, 'nope'); toast(s, s.say(two && used.some((v) => v) ? 'both' : 'first')); return; } t.on = false; hear(ctx, 'open'); ctx.goto('result', { a: a, faces: faces, mixed: mixed, u: u, n: n }); };
  s.button(0, -585, 440, 118, s.say('done'), 'red', L.hud, 'done', go);
  let ready = false; s.each(() => { if (s.covered || !ready) return; if (ctx.input.pressed('ok')) go(); if (ctx.input.pressed('side')) { open((seen + (ctx.time.now > 0 && opened ? 1 : 0)) % m); opened = true; } if (two && ctx.input.pressed('flip')) flip(1 - me); }); let opened = false;
  const begin = (): void => { void s.wait(0.25).then(() => { ready = true; if (!n && !mixed) { guide(s, t); void s.wait(0.1).then(() => { let told2 = false; s.each(() => { if (told2 || !t.touched) return; told2 = true; void s.wait(2).then(() => { if (!t.on || s.covered) return; const h = s.pic('pointer', cards[0].x + 60, 330, L.line, 1.05); toast(s, s.say('lookCard'), 4); s.each(() => { if (h.alive) h.y = 330 + Math.sin(ctx.time.now * 4) * 10; }); hand = () => { if (h.alive) h.kill(); hand = null; }; }); }); }); } }); };
  // The umbrella introduces itself; whoever fails sees it only the first time.
  if (p.fails && !mixed) { if (c.who.length > CASES[n].who.length) toast(s, s.say('baker')); begin(); return; }
  s.first = 'ok'; const q = new Panel(s, 640, 900, s.pick(UMBRELLA[u].name)), on = L.panel + 1, um = s.pic('umb-' + u, 0, 190, on, 1.25), tip = mixed ? s.say(c.who[0] >= 100 ? 'friend' : 'mix') : s.pick(UMBRELLA[u].tip); hear(ctx, 'umbrella'); void s.run(0.5, (v) => { if (um.alive) { um.scaleX = 1.25 * easeBack(v); um.angle = 14 * (1 - v); } }); q.add(um); if (u === 11 && !mixed) { um.x = -120; q.add(s.pic('umb-11', 130, 190, on, 1.25)); }
  q.text(0, 10, s.fold(tip, 32, 560), 32); c.who.forEach((w, i) => q.add(...portrait(s, w, (i - (m - 1) / 2) * 140, -140, 0.27, on))); q.text(0, -248, need, 34, 'center', RED); q.button(0, -350, 320, 104, s.say('ok'), 'red', 'ok', () => { q.close(); begin(); });
}
/** A sentence that comes and goes. */
export function toast(s: Stage, w: string, span = 2.6, y = 200): void { const z = Math.min(32, 640 / s.wide(w)), b = s.sheet(0, y, Math.round(Math.min(690, s.wide(w) * z + 60)), 66, L.line + 4, '#fff6df'), a = s.text(0, y, w, z, INK, L.line + 5); void s.run(0.2, (k) => { b.alpha = a.alpha = k; }); void s.wait(span).then(() => s.run(0.3, (k) => { b.alpha = a.alpha = 1 - k; })).then(() => { a.kill(); b.kill(); }); }

export function resultScene(ctx: Ctx, data: { a: Affair; faces: Face[]; mixed: boolean; u: number; n: number }): void {
  const s = new Stage(ctx), p = load(ctx), { a, mixed, n } = data, two = a.truth.length > 1; let faces = data.faces; s.menu = true;
  // Which of the two is which is only a matter of the order they are handed over in.
  if (two && a.case.odd === 'two' && alike(faces[1], a.truth[0]) + alike(faces[0], a.truth[1]) > alike(faces[0], a.truth[0]) + alike(faces[1], a.truth[1])) faces = [faces[1], faces[0]];
  const score = Math.round(faces.reduce((v, f, i) => v + alike(f, a.truth[i]), 0) / faces.length), ok = score >= a.case.need; p.tries++;
  a.says.forEach((q) => { if (q.via < 0 && !(q as { cup?: boolean }).cup) remember(p, idOf(q.who), { said: q.face, real: a.truth[q.of], dark: q.dark }); }); const full = mixed ? 40 : pay(n), got = ok ? full : Math.round(full / 2); p.coins += got; const gift = ok && !mixed && n < 12 ? 6 + n : -1;
  if (ok) { if (mixed) p.mixed++; else { p.done = n + 1; p.fails = 0; p.people[n] = a.truth[0]; } } else if (!mixed) p.fails++; store(ctx, p); ctx.platform.event(ok ? 'level_complete' : 'level_fail', { level: mixed ? 100 + p.mixed : n + 1, score: score });
  music(ctx); s.pic('bg-station', 0, 0, L.back); rain(s, L.back + 2); const k = two ? 0.5 : 0.76, hw = two ? 250 : 330, hh = two ? 246 : 380, rows = two ? [462, 208] : [380], late: Promise<void>[] = [];
  for (const q of [-1, 1]) { s.sheet(q * 174, two ? 608 : 598, 170, 54, L.plate + 3, '#fff6df'); s.text(q * 174, two ? 608 : 598, s.say(q < 0 ? 'mine' : 'owner'), 30, INK, L.plate + 4); }
  faces.forEach((f, i) => {
    const y = rows[i]; s.sheet(-174, y, hw, hh, L.plate - 2); new FaceView(s, -174, y, k, L.plate, f); const coat = (n * 5 + i * 3) % 12, v = new FaceView(s, 700, y, k, L.plate, a.truth[i], { coat: coat }), b = s.sheet(700, y, hw, hh, L.plate - 2, '#f3dcae');
    late.push(s.run(0.7, (q) => { const x = 700 - 526 * easeOut(q); v.move(x, y + Math.abs(Math.sin(q * 9.4)) * 10); b.x = x; }, 0.3 + i * 0.5).then(async () => { for (const g of rings(s, v, f, L.plate + 2)) { const x = g.scaleX, z = g.scaleY; g.alpha = 0; hear(ctx, 'ring', { volume: 0.7 }); await s.run(0.22, (q) => { g.alpha = q; g.scaleX = x * (1.25 - 0.25 * q); g.scaleY = z * (1.25 - 0.25 * q); }); } }));
  });
  void Promise.all(late).then(async () => {
    const y0 = two ? 4 : 88; s.sheet(0, y0, 420, 156, L.plate); const num = s.sign(0, y0 + 20, '0', 88, RED, L.plate + 1); s.text(0, y0 - 50, s.say('need', a.case.need), 28, FAINT, L.plate + 1); let last = -1; await s.run(0.8, (q) => { const v = Math.round(score * easeOut(q)); if (v !== last) { num.setText(String(v)); if (v % 6 === 0) hear(ctx, 'tick', { volume: 0.4, rate: 0.7 + v / 130 }); last = v; } });
    hear(ctx, ok ? 'win' : 'lost'); if (ok) s.fx.burst({ image: s.art.need('heart'), count: 16, speed: [140, 380], life: [0.6, 1.2], size: [54, 20], gravity: -300 }, 174, rows[0]); const w = s.say(ok ? 'yes' : 'no'), z = Math.min(46, 620 / s.wide(w)), y1 = y0 - (two ? 122 : 130); s.sheet(0, y1, Math.round(s.wide(w) * z + 90), 84, L.plate + 3, ok ? '#e6ecc8' : '#f6d6c0'); s.sign(0, y1 + 2, w, z, ok ? GREEN : RED, L.plate + 4);
    const y2 = y1 - (two ? 78 : 82), c1 = s.pic('coin', gift > 0 ? -226 : -66, y2, L.plate + 3, 0.95), c2 = s.sign(gift > 0 ? -130 : 30, y2, '+' + got, 44, INK, L.plate + 4, CREAM); void c1; void c2; hear(ctx, 'coin'); if (gift > 0) { const g = s.say('gift'); s.text(98, y2, g, Math.min(28, 310 / s.wide(g)), INK, L.plate + 4); s.sheet(306, y2, 84, 76, L.plate + 2); gifted(s, gift, 306, y2, L.plate + 3); }
    const m = a.says.length, cw = 150, y3 = two ? -386 : -310; const cp = s.say(ok ? 'compare' : 'half'), cz = Math.min(28, 660 / s.wide(cp)); s.sheet(0, y3 + 104, Math.round(s.wide(cp) * cz + 50), 52, L.plate, '#fff6df'); s.text(0, y3 + 104, cp, cz, INK, L.plate + 1);
    a.says.forEach((q, i) => { const x = (i - (m - 1) / 2) * (cw + 14), sp = q.via >= 0 ? q.via : q.who; const b = s.sheet(x, y3, cw, 150, L.plate, '#f3dcae'), f = told(s, q, x, y3 + 12, 0.24, L.plate + 1), nm = nameOf(s, sp); s.text(x, y3 - 58, nm, Math.min(24, 140 / s.wide(nm)), INK, L.plate + 2); void f; s.tappable([b], 'say' + i, cw, 150, () => { s.first = 'say' + i; villager(s, p, { who: sp, done: () => { s.first = 'next'; } }); }); });
    s.first = 'next'; const end = ok && !mixed && p.done === CASES.length; s.button(110, -575, 440, 114, s.say(ok ? 'next' : 'again'), 'red', L.hud, 'next', () => ctx.goto(end ? 'end' : 'play', { mixed: mixed })); s.button(-240, -575, 210, 100, s.say('home'), 'brown', L.hud, 'home', () => ctx.goto(end ? 'end' : 'title'));
  });
}
/** A little thing on its own, as large as a thumb. */
export function gifted(s: Stage, t: number, x: number, y: number, layer: number, k = 1): Actor { const at: Record<number, [number, number, number]> = { 6: [0, 165, 0.46], 7: [-50, 165, 0.6], 8: [0, 168, 0.58], 9: [0, 176, 0.62], 10: [0, 182, 0.54], 11: [72, -62, 0.6], 12: [-66, 124, 0.9], 13: [0, 60, 0.2], 14: [0, -152, 0.5], 15: [0, 100, 0.27], 16: [0, 162, 0.24], 17: [74, 148, 0.86] }, [dx, dy, z] = at[t]; return s.pic('thing-' + t, x - dx * z * k, y - dy * z * k, layer, z * k); }
