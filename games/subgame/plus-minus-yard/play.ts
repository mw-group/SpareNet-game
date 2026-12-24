// A yard in play: takes taps, keys and pad, moves rules.ts on, tells what happened, and says the few words that are needed.
import type { Actor, Ctx } from '../../../engine/api/core';
import { fx } from '../../../engine/api/fx';
import { PAL, ready, SMALL } from './art';
import { clamp, EDGE, HEAD, keep, L, load, Menu, pic, rankOf, rise, text } from './kit';
import { PUZZLES } from './puzzles';
import * as R from './rules';
import { BLUE, DUST, GROUND, RED, SHARDS, SPARKS, tall, View, yOf } from './scene';
import { hear } from './sounds';
import { AMAN_SAYS, fill, KINDS, TEXT, type Words, YARD_NAMES, YARD_TIPS, ZERO_SAYS } from './words';

export interface PlayData { mode: 'yard' | 'night' | 'puzzle'; no: number }
export interface Ended { mode: PlayData['mode']; no: number; won: boolean; stars: [boolean, boolean, boolean]; copper: number; shots: number; hardest: number; chain: number; time: number }

const MUZZLE = { x: 0, y: 150 }, TOP = 322;
/** Sky of each yard: 0 dusk, 1 night, 2 early light. */
const SKY = [0, 0, 0, 1, 0, 2, 0, 1, 2, 1, 0, 1, 2, 1, 1];
const CHANGES = ['belt', 'dark', 'bounce', 'rich', 'towers'] as const;

export function enterPlay(ctx: Ctx, raw?: unknown): void {
  const data = (raw as PlayData | undefined) ?? { mode: 'yard', no: 0 }, lang = L(ctx), saved = load(ctx), rank = rankOf(saved), seen = new Set(saved.seen);
  const yard = data.mode === 'yard', puzzle = data.mode === 'puzzle', night = data.mode === 'night', boss = yard && [4, 9, 14].includes(data.no), lesson = yard && data.no === 0 && !seen.has('lesson');
  const y = yard ? R.openYard(data.no, saved.gear, lesson) : night ? R.openNight(saved.gear, Math.floor(ctx.random.next() * 1e6)) : R.openPuzzle(PUZZLES[data.no]);
  ready(ctx, SMALL);
  pic(ctx, `yard${night ? 1 : puzzle ? 2 : SKY[data.no]}`, 0, 0, 0);
  ctx.audio.music(boss ? 'boss' : 'song', { volume: 0.34, fade: 0.8 });
  ctx.platform.event(yard ? 'level_start' : 'start_' + data.mode, { level: data.no + 1 });
  const dust = fx(ctx, { layer: 32, limit: 420 });
  let clock = 0;

  // ── Gate, plates, gun ──
  pic(ctx, 'gate', 0, -12, 2);
  const plates = Array.from({ length: puzzle ? 0 : y.platesMax }, (_, i) => pic(ctx, 'plate', (i % 2 ? 1 : -1) * 42, -84 + Math.floor(i / 2) * 37, 3));
  pic(ctx, 'seat', 0, 122, 3.4);
  const man = pic(ctx, 'aman_calm', -92, 134, 3.3, { width: 84, height: 92 }), gun = pic(ctx, `gun${rank}`, 0, MUZZLE.y + 6, 3.6);
  const nextGlow = pic(ctx, 'aura_plus', 0, 232, 40, { width: 170, height: 170 }), next = pic(ctx, 'plus', 0, 232, 41, { width: 84, height: 84 }), loading = pic(ctx, 'ring_plus12', 0, 232, 40.5, { width: 104, height: 104 });
  let gunTurn = 0, kick = 0, turned = 1;
  const pointAt = (tx: number, ty: number): number => { const a = (Math.atan2(ty - MUZZLE.y, tx - MUZZLE.x) * 180) / Math.PI - 90; return a < -180 ? a + 360 : a; };

  // ── The ground ──
  const views = new Map<number, View>(), dim = ctx.world.spawn({ x: 0, y: 0, layer: 20, shape: { kind: 'rect', width: 1700, height: 1000, color: '#0c0a20' } }), belts: Actor[] = [];
  dim.alpha = 0;
  const layBelt = (): void => { for (let i = 0; i < 8; i++) belts.push(pic(ctx, 'belt', -700 + i * 198, GROUND - 10, 4)); };
  if (y.ground.belt) layBelt();
  let beam: Actor | null = yard && data.no === 9 ? pic(ctx, 'beam', 0, GROUND + 262, 7) : null;
  const DIAL = { x: 355, y: GROUND + 232 }, dial = yard && data.no === 14 ? (pic(ctx, 'round', DIAL.x, DIAL.y, 9, { width: 84, height: 84 }), ctx.world.spawn({ ...DIAL, layer: 9.2, shape: { kind: 'rect', width: 6, height: 34, color: PAL.cream, radius: 3 } })) : null;

  // ── Head-up signs ──
  if (yard) pic(ctx, 'slab', -398, TOP - 35, 40); else pic(ctx, 'strip', -424, TOP, 40);
  text(ctx, -612, TOP + 1, puzzle ? fill(TEXT.page, lang, data.no + 1) : night ? TEXT.night[lang] : `${fill(TEXT.yardNo, lang, data.no + 1)}  ${YARD_NAMES[data.no][lang]}`, 26, 41, { align: 'left' });
  const dots = Array.from({ length: yard ? 4 : puzzle ? 6 : 0 }, (_, i) => pic(ctx, 'dot_line', (puzzle ? -350 : -266) + i * 24, TOP, 41, { width: 16, height: 16 })), watch = night ? text(ctx, -290, TOP + 1, '0:00', 26, 41, { font: 'num' }) : null;
  const goals = yard ? [36, 68].map((d) => text(ctx, -612, TOP - d, ' ', 24, 41, { align: 'left' })) : [];
  let hudIs = '';
  const showHud = (): void => {
    dots.forEach((d, i) => { d.alpha = (puzzle ? i < 6 - y.shots : i <= y.wave) ? 1 : 0.28; });
    const s = Math.floor(Math.max(0, y.t)), now = watch ? `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}` : `${Math.floor(y.hardest)}|${y.shots}`;
    if (now === hudIs) return; hudIs = now;
    watch?.setText(now);
    if (goals.length) { const need = R.starsNeed(data.no); goals[0].setText(`${TEXT.hard[lang]}  ${Math.floor(y.hardest)} / ${need.hardest}`); goals[1].setText(`${TEXT.shots[lang]}  ${y.shots} / ${need.shots}`); goals[1].alpha = y.shots > need.shots ? 0.5 : 1; }
  };

  // ── Words ──
  let talk: { all: Actor[]; left: number } | null = null, hint: Actor[] = [], hintIs = '', tipLeft = 0, lessonStep = lesson ? 1 : 9;
  const say = (who: 'zero' | 'aman', words: Words, seconds = 3.4): void => {
    for (const a of talk?.all ?? []) a.kill();
    const long = words[lang].length * (lang === 'en' ? 13.4 : 27), lines = long > 700 ? 2 : 1, wide = clamp(76 + long / lines + (lines > 1 ? 50 : 0), 260, 860), x = -528 + wide / 2;
    const all = [pic(ctx, who === 'zero' ? `zero${Math.max(1, rank)}` : 'aman_happy', -590, -304, 45, who === 'zero' ? { width: 68, height: 88 } : { width: 84, height: 92 }), pic(ctx, 'bubble', x, -300 + lines * 4, 44, { width: wide, height: 52 + lines * 30 }), text(ctx, x, -291 + lines * 5, words[lang], 26, 44.5, { color: '#3a2c3c', ...(lines > 1 ? { width: wide - 60 } : {}) })];
    for (const a of all) { a.scaleX = a.scaleY = 0.7; void a.tween({ scaleX: 1, scaleY: 1 }, 0.2, 'back'); }
    talk = { all, left: seconds };
  };
  /** One line at the top, for what must be done now. */
  const show = (words: string): void => {
    if (words === hintIs) return; hintIs = words; for (const a of hint) a.kill(); hint = []; if (!words) return;
    const wide = clamp(100 + words.length * (lang === 'en' ? 16 : 32), 280, 980);
    hint = [pic(ctx, wide > 640 ? 'strip_l' : 'strip', 0, 60, 46, { width: wide, height: 66 }), text(ctx, 0, 61, words, 31, 46.1)];
    for (const a of hint) { const to = a.y; a.y -= 24; void a.tween({ y: to }, 0.25, 'back'); }
  };
  const saw = (id: string): void => { if (seen.has(id)) return; seen.add(id); const s = load(ctx); s.seen = [...seen]; keep(ctx, s); };
  const tipOnce = (id: string, words: Words): void => { if (seen.has(id) || tipLeft > 0 || lessonStep < 9) return; saw(id); show(words[lang]); tipLeft = 5; };

  // ── Buttons ──
  interface Key { back: Actor; icon: Actor; x: number; y: number; r: number; act: () => void; on: () => number }
  const keys: Key[] = [];
  const key = (x: number, ky: number, icon: string, act: () => void, on: () => number, size = 84, image = 'round'): Key => { const k: Key = { back: pic(ctx, image, x, ky, 42, { width: size, height: size }), icon: pic(ctx, icon, x, ky + 1, 43, { width: size * 0.56, height: size * 0.56 }), x, y: ky, r: size / 2 + 6, act, on }; keys.push(k); return k; };
  let earthOn = false;
  const doFlip = (): void => { if (lessonStep === 9 && R.flip(y)) { turned = 0; hear(ctx, 'fly', 0.7, 1.4); saw('turn'); } else hear(ctx, 'nope', 0.5); };
  const doEarth = (): void => { if (y.earthWait > 0) hear(ctx, 'nope', 0.5); else { earthOn = !earthOn; hear(ctx, 'tap'); } };
  key(590, TOP - 6, 'pause', () => halt(), () => 1, 66);
  if (!puzzle) key(582, -296, 'turn', doFlip, () => (y.flips > 0 ? 1 : 0));
  const flipsLeft = puzzle ? null : text(ctx, 616, -264, '3', 24, 44, { font: 'num', outline: EDGE });
  key(puzzle ? 582 : 484, -296, 'spade', () => waste(), () => 1);
  const earthKey = y.gear.earth && !puzzle ? key(386, -296, 'wire', doEarth, () => 1 - y.earthWait / 8, 84, 'round_red') : null;

  // ── Aiming ──
  const mark = pic(ctx, 'aim', 0, 0, 28), line = Array.from({ length: 34 }, () => pic(ctx, 'dot_line', 0, 0, 24, { width: 9, height: 9 })), weights = Array.from({ length: 5 }, () => pic(ctx, 'weight', 0, 0, 29));
  let target = 0, queued: number | null = null, queuedFor = 0, finger: { since: number; wasted: boolean } | null = null, held = -10, mouse = { x: 0, y: 0 }, byHand = false, stopped = false, ending = -1;
  /** In the first minute only the thing the hint names can be chosen. */
  const allowed = (t: R.Thing): boolean => R.canAim(y, t) && (lessonStep !== 1 || t.hang) && (lessonStep !== 3 || t.kind === 'dog');
  const thing = (id: number): R.Thing | undefined => y.things.find((t) => t.id === id && allowed(t));
  const pick = (x: number, py: number, slack = 24): number => {
    let best = 0, least = 1e9;
    for (const t of y.things) {
      if (!allowed(t)) continue;
      const hw = R.SPEC[t.kind].r, hh = tall(t.kind) / 2, ty = yOf(t);
      if (Math.abs(x - t.x) - hw > slack || Math.abs(py - ty) - hh > slack) continue;
      // Of two things under the finger the one whose middle is nearer, and a machine before the scrap behind it.
      const d = Math.hypot(x - t.x, (py - ty) * 0.6) / Math.sqrt(hw) - (R.isScrap(t.kind) ? 0 : 1);
      if (d < least) { least = d; best = t.id; }
    }
    return best;
  };
  const nearest = (): number => { const l = y.things.filter(allowed); return l.length ? l.reduce((a, b) => (Math.abs(b.x) < Math.abs(a.x) ? b : a)).id : 0; };
  /** A shot taken while the gun loads is remembered for a moment. */
  const fire = (id: number): void => {
    if (y.over || stopped) return;
    if (earthOn && id) { if (R.earth(y, id)) earthOn = false; else hear(ctx, 'nope', 0.5); return; }
    if (y.ready > 0) { queued = id; queuedFor = 0.7; } else R.shoot(y, id);
  };
  function waste(): void { if (y.over || stopped || lessonStep < 9) return; if (earthOn) { earthOn = false; return; } fire(0); saw('skip'); }
  const steer = (dt: number): void => {
    const input = ctx.input, p = input.pointer;
    if (p.x !== mouse.x || p.y !== mouse.y) { if (input.device === 'keys' && !p.down) { target = pick(p.x, p.y, 10); byHand = false; } mouse = { x: p.x, y: p.y }; }
    if (p.pressed) {
      const k = keys.find((o) => Math.hypot(p.x - o.x, p.y - o.y) < o.r);
      if (k) { k.act(); k.back.scaleX = k.back.scaleY = 0.88; void k.back.tween({ scaleX: 1, scaleY: 1 }, 0.16, 'back'); finger = null; return; }
      if (Math.hypot(p.x - next.x, p.y - next.y) < 62 && !puzzle) { doFlip(); finger = null; return; }
      target = pick(p.x, p.y); byHand = false; finger = { since: 0, wasted: false };
    } else if (finger && p.down) {
      finger.since += dt; target = pick(p.x, p.y);
      if (!target && finger.since > 0.45 && !finger.wasted && p.y < 60) { finger.wasted = true; waste(); }
    } else if (finger) { if (target && !finger.wasted) fire(target); finger = null; if (input.device === 'touch') target = 0; }
    // Keys and the left stick step from thing to thing; the right stick points.
    const s = input.stick('move'), dir = s.x > 0.5 ? 1 : s.x < -0.5 ? -1 : 0, aim = input.stick('aim'), list = y.things.filter(allowed).sort((a, b) => a.x - b.x);
    if (!dir) held = -10;
    else if ((held -= dt) <= 0) {
      held = held < -9 ? 0.32 : 0.15; byHand = true;
      const at = thing(target)?.x ?? 0, go = dir > 0 ? list.find((t) => t.x > at + 0.5 && t.id !== target) : [...list].reverse().find((t) => t.x < at - 0.5 && t.id !== target);
      if (go) { target = go.id; hear(ctx, 'tap', 0.25, 1.3); }
    }
    if (Math.hypot(aim.x, aim.y) > 0.4 && list.length) {
      byHand = true; const a = Math.atan2(aim.y, aim.x); let least = 9;
      for (const t of list) { let d = Math.abs(Math.atan2(yOf(t) - 60, t.x) - a); if (d > Math.PI) d = 2 * Math.PI - d; if (d < least) { least = d; target = t.id; } }
    }
    const shot = input.pressed('fire') || input.pressed('shoot');
    if (shot) byHand = true;
    if (byHand && !thing(target)) target = nearest();
    if (shot && target) fire(target);
    if (input.pressed('waste')) waste();
    if (input.pressed('flip') && !puzzle) doFlip();
    if (input.pressed('earth') && earthKey) { if (thing(target)?.mark) R.earth(y, target); else doEarth(); }
  };
  const showAim = (): void => {
    const t = y.over ? undefined : thing(target), heavy = t ? [1, 3, 8, 20, 40].findIndex((m) => R.SPEC[t.kind].mass <= m) + 1 : 0;
    mark.visible = !!t;
    if (t) { mark.x = t.x; mark.y = yOf(t); mark.scaleX = mark.scaleY = ((Math.max(R.SPEC[t.kind].r, Math.min(70, tall(t.kind) / 2)) * 2 + 34) / 96) * (1 + Math.sin(clock * 6) * 0.03); mark.angle = clock * 24; }
    weights.forEach((a, i) => { a.visible = i < heavy; if (t) { a.x = t.x + (i - (heavy - 1) / 2) * 19; a.y = GROUND - 44; } });
    let n = 0;
    const trace = (a: R.Thing, b: R.Thing, faint: number): void => {
      const x0 = a.x, y0 = yOf(a), dx = b.x - x0, dy = yOf(b) - y0, k = Math.min(12, Math.ceil(Math.abs(dx) / 30));
      for (let i = 0; i < k && n < line.length; i++) { const d = line[n++], f = (i + ((clock * 2.4) % 1)) / k; d.visible = true; d.x = x0 + dx * f; d.y = y0 + dy * f + Math.sin(f * Math.PI) * 20; d.alpha = faint * Math.sin(Math.PI * clamp(f, 0.06, 0.94)); }
    };
    // Before the shot: the way this thing would fly, and to whom.
    const to = t && !t.mark ? R.partner(y, t, y.sign) : null; if (t && to) trace(t, to, 1);
    for (const o of y.things) if (o.mark && !o.gone && n < 24) { const m = R.partner(y, o, o.mark); if (m && (!m.mark || m.id > o.id)) trace(o, m, 0.5); }
    for (; n < line.length; n++) line[n].visible = false;
  };

  // ── What happened ──
  let slow = 0, nearSaid = 0;
  /** Points jump up from the crash, larger the harder it was. */
  const points = (x: number, py: number, words: string, size: number, colors: [string, string]): void => { const a = text(ctx, x, py, words, size, 36, { font: 'num', gradient: colors, outline: { color: PAL.ink, width: 6 } }); a.scaleX = a.scaleY = 0.4; void a.tween({ scaleX: 1, scaleY: 1, y: py + 46 }, 0.28, 'back').then(() => a.tween({ y: py + 84, alpha: 0 }, 0.5, 'in')).then(() => a.kill()); };
  const knock = (id: number): void => { const v = views.get(id); if (v) v.hit = 0; };
  const onShot = (sign: R.Sign, on: number, ok: boolean): void => {
    kick = 1; turned = 0;
    const v = views.get(on), tx = v ? v.t.x : clamp(mouse.x, -560, 560), ty = v ? yOf(v.t) : GROUND - 20, name = sign > 0 ? 'plus' : 'minus', color = sign > 0 ? RED : BLUE;
    gunTurn = pointAt(tx, ty);
    const b = pic(ctx, name, MUZZLE.x, MUZZLE.y + 40, 31, { width: 44, height: 44 }); void b.tween({ x: tx, y: ty }, 0.1).then(() => b.kill());
    hear(ctx, name, 0.9);
    if (!v) { dust.burst(DUST, tx, ty, { scale: 0.7 }); return; }
    if (!ok) { hear(ctx, 'boing', 0.5); dust.burst(SPARKS, tx, ty, { amount: 0.5, color }); if (seen.has('kind_' + v.t.kind)) tipOnce('slip_' + v.t.kind, YARD_TIPS[v.t.kind === 'plusbot' ? 6 : 5]); return; }
    v.hit = 0.1; dust.burst('shockwave', tx, ty, { scale: 0.5, color });
    if (R.partner(y, v.t, sign)) hear(ctx, 'fly', 0.5);
    else if (y.things.some((q) => q !== v.t && q.mark === sign && Math.abs(q.x - v.t.x) < 380)) { hear(ctx, 'boing', 0.7); tipOnce('same', TEXT.same); }
  };
  const tell = (e: R.Happening): void => {
    if (e.what === 'shot') onShot(e.sign, e.on, e.ok);
    else if (e.what === 'crash') {
      const py = GROUND + 46 + e.h, loud = clamp(e.score / 14, 0.35, 1); knock(e.a); knock(e.b);
      hear(ctx, e.score >= 14 ? 'big' : e.score >= 7 ? 'mid' : 'hit', loud); dust.burst(SPARKS, e.x, py, { amount: 0.6 + loud, scale: 0.7 + loud * 0.7 }); dust.burst(DUST, e.x, GROUND + 6, { scale: 0.6 + loud * 0.7 });
      points(e.x + ctx.random.range(-14, 14), py + 34, String(Math.max(1, Math.floor(e.score))), Math.round(clamp(24 + e.score * 1.9, 26, 74)), e.big ? ['#fffbe0', '#ffb23e'] : ['#ffffff', '#ffe0b0']);
      if (e.score >= 11) { slow = Math.max(slow, 0.14 + Math.min(0.16, e.score / 140)); dust.burst('shockwave', e.x, py, { scale: 0.8 + loud, color: '#fff0c8' }); if (!talk && ctx.random.chance(0.12)) say('zero', ZERO_SAYS[Math.floor(e.score) === 11 ? 1 : ctx.random.pick([2, 4, 5])], 2.8); }
    } else if (e.what === 'dead') {
      const big = R.isBoss(e.kind) || e.kind === 'truck', py = GROUND + tall(e.kind) * 0.4;
      dust.burst(SHARDS, e.x, py, { amount: big ? 3 : 1, scale: big ? 1.7 : R.SPEC[e.kind].r / 28 }); hear(ctx, big ? 'bigdead' : 'dead', 0.8);
      if (big) { dust.burst('explosion', e.x, GROUND + 80, { scale: 1.6 }); slow = 0.6; }
      if (e.chain >= 2) points(clamp(e.x, -520, 520), GROUND + 170 + Math.min(4, e.chain) * 10, `×${e.chain}`, 40 + Math.min(8, e.chain) * 5, ['#ffffff', '#ff9a5a']);
      if (e.chain === 3) say('zero', ZERO_SAYS[3], 2.6);
    } else if (e.what === 'gate') {
      const p = plates[Math.max(0, e.plates)]; hear(ctx, 'gate'); dust.burst(SPARKS, e.x, GROUND + 60); dust.burst(DUST, e.x, GROUND + 10);
      if (p?.alive) { p.layer = 13; void p.tween({ x: p.x * 2.4 + ctx.random.range(-30, 30), y: GROUND - 60, angle: ctx.random.range(-160, 160) }, 0.55, 'in').then(() => p.tween({ alpha: 0 }, 0.5)).then(() => p.kill()); }
      man.setImage('aman_wide'); ctx.time.after(1, () => { if (!y.over) man.setImage('aman_calm'); });
    } else if (e.what === 'land') { dust.burst(DUST, e.x, GROUND + 6, { scale: 1.2 }); hear(ctx, 'hit', 0.7, 0.8); knock(e.id); }
    else if (e.what === 'crush') { const a = pic(ctx, 'barrel_flat', e.x, GROUND + 10, 6); void a.tween({ alpha: 0 }, 2.4, 'in').then(() => a.kill()); }
    else if (e.what === 'steal') { hear(ctx, 'steal'); say('zero', YARD_TIPS[7], 2.4); }
    else if (e.what === 'throw' || e.what === 'spill') { hear(ctx, e.what === 'spill' ? 'spill' : 'fly'); dust.burst(DUST, e.x, GROUND + 40, { scale: 1.6 }); }
    else if (e.what === 'eat') { hear(ctx, 'mid', 0.7, 0.8); dust.burst(SPARKS, e.x, GROUND + 60); }
    else if (e.what === 'spit') hear(ctx, 'spill', 0.7);
    else if (e.what === 'open') hear(ctx, 'flip', 0.7);
    else if (e.what === 'flip') { hear(ctx, 'flip'); for (const t of y.things) if (t.kind === 'coil' && !t.gone) dust.burst('shockwave', t.x, GROUND + 130, { color: e.sign > 0 ? RED : BLUE }); }
    else if (e.what === 'ground') { hear(ctx, 'earth'); dust.burst('shockwave', e.x, GROUND + 30, { scale: e.reach / 70, color: e.sign > 0 ? RED : BLUE }); dust.burst(DUST, e.x, GROUND + 10, { scale: 2, amount: 2 }); }
    else if (e.what === 'wave' && yard) {
      if (e.n > 0) hear(ctx, 'wave', 0.6);
      if (e.n === 1 || e.n === 2) say('aman', AMAN_SAYS[(data.no + e.n) % AMAN_SAYS.length], 3.2);
      if (e.n === 1) tipOnce('skip', TEXT.skip); if (e.n === 2) tipOnce('turn', TEXT.turnTip); if (e.n === 3) ctx.audio.music('boss', { volume: 0.34, fade: 1.2 });
    } else if (e.what === 'arrive') introduce(e.kind, e.id);
    else if (e.what === 'won' || e.what === 'lost') end(e.what === 'won');
  };
  /** The name of a machine, the first time it is ever met. */
  const introduce = (kind: R.Kind, id: number): void => {
    const n = KINDS[kind], t = y.things.find((o) => o.id === id); if (!n || !t || kind === 'dog' || seen.has('kind_' + kind)) return; saw('kind_' + kind);
    const x = clamp(t.x, -480, 480), a = [pic(ctx, 'strip', x, GROUND + 178, 38, { width: 76 + n[lang].length * (lang === 'en' ? 15 : 29), height: 54 }), text(ctx, x, GROUND + 179, n[lang], 27, 38.1)];
    ctx.time.after(3, () => { for (const q of a) void q.tween({ alpha: 0 }, 0.4).then(() => q.kill()); });
  };

  // ── End, pause, choices ──
  const end = (won: boolean): void => {
    ending = 0; target = 0; tipLeft = 0; show(puzzle ? TEXT[won ? 'clear' : 'empty'][lang] : TEXT[won ? 'won' : 'lost'][lang]);
    ctx.audio.music(null, { fade: 0.6 }); hear(ctx, won ? 'win' : 'lose'); man.setImage(won ? 'aman_happy' : 'aman_sad');
    if (won) for (let i = 0; i < 4; i++) ctx.time.after(0.2 + i * 0.3, () => dust.burst('confetti', -360 + i * 240, 120, { scale: 1.1 }));
  };
  const leave = (): void => {
    const won = y.over === 'won', time = Math.max(0, y.t), copper = yard ? Math.round(R.prize(data.no) * (won ? 1 : 0.5 * R.progress(y))) : night ? Math.round(time / 3) : 0;
    ctx.goto('result', { mode: data.mode, no: data.no, won, stars: yard ? R.starsOf(y) : [false, false, false], copper, shots: y.shots, hardest: y.hardest, chain: y.bestChain, time } satisfies Ended);
  };
  let sheet: { menu: Menu; all: Actor[]; ring: Actor | null } | null = null;
  const close = (): void => { sheet?.menu.remove(); for (const a of sheet?.all ?? []) a.kill(); sheet = null; stopped = false; finger = null; ctx.platform.mayLeave(false); };
  const veil = (): Actor => { const a = ctx.world.spawn({ x: 0, y: 0, layer: 70, shape: { kind: 'rect', width: 1700, height: 1000, color: '#17112a' } }); a.alpha = 0.66; stopped = true; finger = null; return a; };
  function halt(): void {
    if (stopped || ending >= 0) return;
    const all = [veil(), pic(ctx, 'tin_small', 0, 176, 71, { width: 460, height: 100 }), text(ctx, 0, 184, TEXT.pause[lang], 40, 72, { font: HEAD[lang], outline: EDGE }), pic(ctx, 'aman_happy', -190, 252, 70.5), pic(ctx, `zero${Math.max(1, rank)}`, 188, 256, 70.5)];
    ctx.platform.mayLeave(true); hear(ctx, 'tap');
    const acts: [Words, () => void][] = [[TEXT.resume, close], [TEXT.retry, () => ctx.goto('play', data)], [TEXT.leave, () => ctx.goto(puzzle ? 'book' : night ? 'title' : 'yards', { at: data.no })]];
    sheet = { all, ring: null, menu: new Menu(ctx, acts.map(([words, act], n) => ({ x: 0, y: 70 - n * 92, w: 330, h: 84, label: words[lang], image: n ? 'btn_side' : 'btn_main', pick: act })), 0, close, 72) };
  }
  let nextChange = 60;
  /** Every minute of the night shift the player picks how the ground changes. */
  const change = (): void => {
    nextChange += 60; const three = ctx.random.shuffle(CHANGES.filter((g) => !y.ground[g])).slice(0, 3); if (!three.length) return;
    const all = [veil(), text(ctx, 0, 214, TEXT.choose[lang], 36, 72, { font: HEAD[lang], outline: EDGE })];
    const items = three.map((g, i) => {
      const x = (i - (three.length - 1) / 2) * 330;
      all.push(text(ctx, x, 22, TEXT[g][lang], 32, 73, { color: '#3a2c3c', font: HEAD[lang] }), text(ctx, x, -46, TEXT[`${g}Is`][lang], 25, 73, { color: '#3a2c3c', width: 240 }));
      return { x, y: 0, w: 290, h: 240, image: 'tag_next', pick: () => { y.ground[g] = true; if (g === 'belt') layBelt(); close(); } };
    });
    const ring = pic(ctx, 'aim', items[0].x, 0, 71.5, { width: 344, height: 344 }); all.push(ring);
    sheet = { all, ring, menu: new Menu(ctx, items, 0, undefined, 72) };
  };

  // ── The first minute ──
  /** 1 the car waits for its tap, 2 a dog walks under it, 3 the dog waits, 4 the car comes down, 9 the yard is free. False while the yard waits. */
  const glove = lesson ? pic(ctx, 'hand', 0, 0, 47) : null;
  /** The glove shows the tap: comes down on the thing, presses, lifts, until the player does it. */
  const point = (t?: R.Thing): void => {
    if (!glove) return; glove.visible = !!t && !finger; if (!t) return;
    const k = clock % 1.5, up = k < 0.5 ? 1 - k / 0.5 : k < 0.8 ? 0 : Math.min(1, (k - 0.8) / 0.5), press = k >= 0.5 && k < 0.8 ? 0.9 : 1;
    glove.x = t.x + 26 + up * 22; glove.y = yOf(t) - 44 - up * 34; glove.scaleX = glove.scaleY = press;
    if (!byHand && !finger) target = t.id;
  };
  const teach = (): boolean => {
    if (lessonStep === 9) return true;
    const car = y.things.find((t) => t.kind === 'car'), dog = y.things.find((t) => t.kind === 'dog');
    if (lessonStep === 1) { if (!car?.mark) { show(TEXT.car[lang]); point(car); return false; } lessonStep = 2; y.t = Math.max(y.t, -0.05); show(''); point(); target = 0; }
    if (lessonStep === 2) { if (car) car.left = 6; if (dog && dog.x > -500) lessonStep = 3; }
    if (lessonStep === 3) { if (!dog?.mark) { show(TEXT.dog[lang]); point(dog); return false; } lessonStep = 4; show(''); point(); target = 0; }
    if (lessonStep === 4 && (!car || (!car.hang && car.h <= 0))) { lessonStep = 9; y.lesson = false; saw('lesson'); say('aman', YARD_TIPS[0], 4.5); }
    return true;
  };

  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      if (sheet) { sheet.menu.step(dt); const s = sheet; if (s?.ring && s.menu.item) { s.ring.x = s.menu.item.x; s.ring.angle += dt * 30; } return; }
      clock += dt;
      if (ctx.input.pressed('pause')) halt();
      if (stopped) return;
      if (ending < 0) steer(dt);
      if (stopped) return;
      slow = Math.max(0, slow - dt);
      if (teach()) R.step(y, Math.min(dt, 0.05) * (slow > 0 ? 0.3 : 1)); else y.ready = 0;
      if (queued !== null) { queuedFor -= dt; if (queuedFor <= 0 || y.over) queued = null; else if (y.ready <= 0) { const q = queued; queued = null; if (!q || thing(q)) R.shoot(y, q); } }
      for (const t of y.things) if (!views.has(t.id) && !t.gone) views.set(t.id, new View(ctx, t));
      for (const e of y.events.splice(0)) tell(e);
      const here = new Set(y.things.filter((t) => !t.gone || t.kind === 'coil').map((t) => t.id));
      for (const [id, v] of views) if (here.has(id)) v.draw(y, dt, clock, dim.alpha > 0.1); else { v.kill(); views.delete(id); }
      showAim(); showHud(); furnish(dt);
      if (night && y.t >= nextChange && ending < 0) change();
      if (ending >= 0 && (ending += dt) > 2) { ending = -1e9; leave(); }
    },
  });
  /** Gun, next sign, buttons, belts, dial: everything that moves and is not a thing in the yard. */
  const furnish = (dt: number): void => {
    const t = thing(target), name = y.sign > 0 ? 'plus' : 'minus', busy = y.ready > 0;
    if (t && kick < 0.4) gunTurn += (pointAt(t.x, yOf(t)) - gunTurn) * Math.min(1, dt * 14);
    kick = Math.max(0, kick - dt * 5); turned = Math.min(1, turned + dt * 5);
    gun.angle += (gunTurn - gun.angle) * Math.min(1, dt * 22);
    const rad = ((gun.angle + 90) * Math.PI) / 180, out = 26 - kick * 16; gun.x = MUZZLE.x + Math.cos(rad) * out; gun.y = MUZZLE.y + Math.sin(rad) * out;
    next.setImage(name); nextGlow.setImage(`aura_${name}`); next.scaleX = Math.sin((turned * Math.PI) / 2); next.alpha = busy ? 0.65 : 1; nextGlow.alpha = busy ? 0.2 : 0.7 + Math.sin(clock * 5) * 0.2;
    loading.visible = busy; if (busy) loading.setImage(`ring_${name}${clamp(12 - Math.floor((y.ready / R.reload(y.gear)) * 12), 1, 12)}`);
    for (const k of keys) { const on = k.on(); k.back.alpha = 0.5 + 0.5 * on; k.icon.alpha = on < 1 ? 0.45 : 1; }
    flipsLeft?.setText(String(y.flips));
    if (earthKey) earthKey.icon.scaleX = earthKey.icon.scaleY = earthOn ? 1.2 + Math.sin(clock * 8) * 0.06 : 1;
    dim.alpha += ((y.ground.dark && y.t > 0 && !y.over ? 0.8 : 0) - dim.alpha) * Math.min(1, dt * 1.6);
    if (y.t > 0) for (const b of belts) { b.x += 40 * dt; if (b.x > 780) b.x -= 198 * 8; }
    if (beam && y.t > 0 && !y.things.some((o) => o.kind === 'crane' && !o.gone)) { const b = beam; beam = null; void b.tween({ y: GROUND, angle: 4, alpha: 0 }, 0.7, 'in').then(() => b.kill()); }
    const n = dial ? R.needle(y) : null; if (dial && n) { dial.angle = 100 - n.at * 200; const a = (dial.angle * Math.PI) / 180; dial.x = DIAL.x - Math.sin(a) * 13; dial.y = DIAL.y + Math.cos(a) * 13; }
    if (talk && (talk.left -= dt) <= 0) { for (const a of talk.all) a.kill(); talk = null; }
    if (tipLeft > 0 && (tipLeft -= dt) <= 0) show('');
    // A machine at the gate is heard before it knocks.
    if (!y.over && !puzzle && clock > nearSaid && y.things.some((o) => !R.isScrap(o.kind) && !R.fixed(o.kind) && !o.gone && Math.abs(o.x) < 150 && o.daze <= 0)) { nearSaid = clock + 1.6; hear(ctx, 'near', 0.5); }
  };
  if (yard && !lesson) say('aman', YARD_TIPS[data.no], 5.6);
  rise(ctx);
}
