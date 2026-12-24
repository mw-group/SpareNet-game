// One water from the first stone to the far shore: fingers and keys in, the evening out.
import type { Actor } from '../../../engine/api/core';
import type { Loop } from '../../../engine/api/core';
import { C, GEARICON } from './art';
import { fold, inOut, look, out, wide, type Btn, type Stage } from './kit';
import { BEASTS, help, HIGH, JOINT, kickOf, NIGHT_MORE, NIGHT_SUN, nightPart, STEP, STONE, stepOf, TALLEST, Wade, WATERS, type BeastId, type Water } from './rules';
import { helpSheet } from './sheets';
import { hear, music } from './sounds';
import { load, store } from './state';
import { Creature, Evening, SEA, Walker } from './view';
import { BOARDS, WATERNAMES } from './words';

const MEET: Record<BeastId, string> = { frog: 'frogs', heron: 'herons', turtle: 'turtles', gnat: 'gnats', croc: 'crocs' };
const CALL: Record<BeastId, string> = { frog: 'croak', heron: 'cry', turtle: 'shell', gnat: 'whine', croc: 'grunt' };
let drum: Loop | null = null;

export function wade(s: Stage, data: unknown): void {
  const { ctx } = s, saved = load(ctx), d = (data ?? {}) as { n?: number; night?: boolean }, night = !!d.night, n = d.n ?? 0, dice = (): number => ctx.random.next();
  const water: Water = night ? { n: 13, rush: 1.7, joints: 5, sun: NIGHT_SUN, flag: 99, roof: 'willow', parts: [0, 1, 2].map((i) => nightPart(i, dice)) } : WATERS[n], w = new Wade(water, saved.gear, dice, night ? 0 : saved.fails[n] ?? 0), lesson = n === 0 && !night && saved.done === 0, dark = night || n === 9, dev = (): string => ctx.input.device;
  music(ctx, 'river', 0.34); drum?.stop(); drum = ctx.audio.loop('drum', { volume: 0 }); ctx.platform.event('level_start', { level: night ? 99 : n + 1 }); saved.at = n; store(ctx, saved);
  const eve = new Evening(s, dark), her = new Walker(s, 8, TALLEST); let Z = 1280 / 18, cam = 2, halted = false, phase = 0, stride = 0, tilt = 0, shownH = w.h, down = 0;
  const X = (m: number): number => (m - cam) * Z, once = (id: string): boolean => { if (saved.met.includes(id)) return false; saved.met.push(id); store(ctx, saved); return true; };

  // ── Everything that lies along the way
  const edges: { a: Actor; m: number }[] = [], roofs: { a: Actor; m: number; up: number; flip: number }[] = [], waters: { a: Actor; m: number; i: number }[] = [], stones: { a: Actor; m: number }[] = [], props: { a: Actor; m: number; y: number; k: number }[] = [], canes: { a: Actor; stub: Actor; i: number }[] = [], beasts: Creature[] = []; let laid = 0, caned = 0, foed = 0;
  const lay = (): void => {
    for (; laid < water.parts.length; laid++) {
      const i = laid, p = water.parts[i], m0 = i * STEP; for (const q of [0, 1]) waters.push({ a: s.pic('water-' + Math.min(6, p.min), 0, SEA - 108, 10), m: m0 + 2 + 4.5 + q * 9, i }); stones.push({ a: s.pic('stone', 0, 0, 7), m: m0 + 2 }); if (p.min !== (water.parts[i - 1]?.min ?? 1)) edges.push({ a: s.pic('edge-' + Math.min(6, p.min), 0, SEA - 108, 10.05), m: m0 + 0.35 });
      if (p.max < TALLEST) for (const q of [0, 1]) roofs.push({ a: s.pic('roof-' + water.roof, 0, 0, 3), m: m0 + STONE + 3.7 + q * 6.6, up: p.max * JOINT + 1.72 - 0.25, flip: q ? -1 : 1 });
      if (dark) for (const [x, y] of [[0.5, 0.2], [3.4, 0.16]]) props.push({ a: s.pic('shroom', 0, 0, 6.9), m: m0 + x, y: y + 0.55, k: 0.8 });
    }
    for (; caned < w.canes.length; caned++) { const stub = s.pic('stub', 0, 0, 5.9); stub.visible = false; canes.push({ a: s.pic('cane', 0, 0, 6), stub, i: caned }); } for (; foed < w.foes.length; foed++) beasts.push(new Creature(s, w.foes[foed]));
  }; lay(); for (const q of [0, 1, 2]) waters.push({ a: s.pic('water-1', 0, SEA - 108, 9.99), m: 2 - 4.5 - q * 9, i: -1 });
  props.push({ a: s.pic('houses', 0, 0, 2), m: -2.6, y: 1.35, k: 1 }); props.push({ a: s.pic('board', 0, 0, 7.5), m: 3.2, y: 0.9, k: 1 }); if (!night) { for (const q of [0, 1, 2, 3]) waters.push({ a: s.pic('water-' + Math.min(6, water.parts[water.parts.length - 1].min), 0, SEA - 108, 9.99), m: w.end + 2 + 4.5 + q * 9, i: -1 }); stones.push({ a: s.pic('stone', 0, 0, 7), m: w.end + 2 }); props.push(n === 11 ? { a: s.pic('tower', 0, 0, 2), m: w.end + 5, y: 2.3, k: 1.05 } : { a: s.pic('houses', 0, 0, 2), m: w.end + 6, y: 1.35, k: 1 }); props.push({ a: s.pic('lantern', 0, 0, 7.6), m: w.end + 3.2, y: 0.95, k: 1 }); }
  const fly = s.pic('heronfly', 0, 0, 12); fly.visible = false; const flyShade = s.pic('shroom', 0, 0, 0); flyShade.kill();

  // ── Counters above
  s.face('tag', -512, 318, 232, 62, 20); s.pic('i-joint', -600, 318, 21, { w: 50 }); const packT = s.text('00 / 0', -520, 318, 34, { font: 'sign', color: C.gold, layer: 21 }), pauseB = s.button({ x: 594, y: 312, w: 74, h: 74, icon: 'i-pause', kind: 'round', id: 'pause', go: () => pause() }); void pauseB;
  const dots: Actor[] = [], nDots = night ? 0 : water.parts.length + 1; if (nDots) { const gap = Math.min(40, 460 / nDots); s.face('tag', 60, 326, Math.round(gap * nDots + 40), 38, 20); for (let i = 0; i < nDots; i++) dots.push(s.pic(i === nDots - 1 ? 'i-flag' : 'i-dot', 60 + (i - (nDots - 1) / 2) * gap, 326, 21, { w: i === nDots - 1 ? 38 : 22, alpha: 0.45 })); } const here = s.pic('i-here', 0, 326, 22, { w: 36 }); here.visible = !night;
  const nightT = s.text(s.say('nightGot', 888), 60, 318, 34, { font: 'sign', color: C.gold, layer: 21 }); nightT.setText(''); if (night) s.face('tag', 60, 318, 300, 56, 20);
  const showPack = (): void => packT.setText(`${w.pack} / ${w.most}`); showPack();

  // ── What is said: on a plate of its own below the middle
  let said: Actor[] = [], saidT = 0; const tell = (t: string, sec = 3.2): void => { for (const a of said) if (a.alive) a.kill(); const q = fold(t, 30, 640), rows = q.split('\n').length, W = Math.min(720, Math.ceil((wide(q) * 30 + 64) / 20) * 20); said = [s.face('tag', -90, -312 + (rows - 1) * 18, W, 26 + rows * 40, 30), s.text(q, -90, -311 + (rows - 1) * 18, 30, { color: C.cream, layer: 31 })]; saidT = sec; };
  const big = (t: string, x: number, y: number, color = C.cream): void => { const a = s.sign(t, Math.max(-420, Math.min(420, x)), Math.min(230, y), 54, { color, outline: { color: C.ink, width: 9 }, layer: 32, fit: 700 }); void s.run(0.95, (k) => { if (!a.alive) return; a.y = Math.min(230, y) + 46 * out(k); a.scaleX = a.scaleY = k < 0.2 ? 0.6 + 2 * k : 1; a.alpha = k > 0.7 ? (1 - k) / 0.3 : 1; }, (k) => k).then(() => a.alive && a.kill()); };

  // ── Buttons below on the right; on a stone they turn into adding and taking off
  interface Key { b: Actor[]; x: number; y: number; r: number; on: boolean; press: number; do: () => void }
  const keyOf = (kind: string, x: number, y: number, r: number, icon: string, label: string, letter: string, act: () => void): Key => { const b = [s.face(kind, x, y, r * 2, r * 2, 24), s.pic(icon, x, y + 16, 25, { w: r * 0.98 }), s.text(s.say(label), x, y - r * 0.5, 27, { font: 'sign', color: C.cream, layer: 25, fit: r * 1.6 })]; const l = s.text(letter, x + r * 0.56, y + r * 0.56, 25, { color: C.cream, layer: 26 }); l.visible = false; b.push(l); for (const a of b) a.visible = false; return { b, x, y, r, on: false, press: 0, do: act }; };
  const kKick = keyOf('act', 528, -236, 82, 'i-kick', 'kick', 'J', () => { wish.kick = 0.22; }), kStep = keyOf('act2', 352, -268, 72, 'i-step', 'step', 'K', () => { wish.step = 0.22; }), kAdd = keyOf('act', 528, -170, 80, 'i-add', 'add', 'W', () => { wish.add = 0.2; }), kTake = keyOf('act2', 528, -300, 0.1, 'i-take', 'take', 'S', () => undefined); for (const a of kTake.b) a.kill();
  const kOff = keyOf('act2', 350, -236, 80, 'i-take', 'take', 'S', () => { wish.take = 0.2; }), keys = [kKick, kStep, kAdd, kOff], wish = { kick: 0, step: 0, add: 0, take: 0 };
  const show = (k: Key, on: boolean): void => { if (k.on !== on) { k.on = on; for (const a of k.b) a.visible = on; } k.b[3].visible = on && dev() === 'keys'; };
  let hands: { id: number; x: number; stick: boolean; key: Key | null }[] = [], ix = 0, iy = 0; const knob = [s.pic('i-dot', 0, 0, 24, { w: 116, alpha: 0.22 }), s.pic('i-dot', 0, 0, 25, { w: 64, alpha: 0.6 })]; for (const a of knob) a.visible = false;
  const read = (dt: number): void => {
    ix = iy = 0; for (const k of ['kick', 'step', 'add', 'take'] as const) wish[k] = Math.max(0, wish[k] - dt); let stick = false;
    for (const p of ctx.input.pointers) {
      let h = hands.find((q) => q.id === p.id);
      if (p.pressed && !h) { if (Math.hypot(p.x - 594, p.y - 312) < 50) continue; const k = keys.find((q) => q.on && Math.hypot(p.x - q.x, p.y - q.y) < q.r + 14) ?? null; h = { id: p.id, x: p.x, stick: !k, key: k }; if (k) { k.do(); k.press = 1; } hands.push(h); }
      if (!h) continue; if (!p.down) { hands = hands.filter((q) => q !== h); continue; }
      if (h.key === kAdd) wish.add = Math.max(wish.add, 0.05); if (h.key === kOff) wish.take = Math.max(wish.take, 0.05); if (h.key === kKick) wish.kick = Math.max(wish.kick, 0.05);
      if (h.stick) { const dx = p.x - h.x; if (Math.abs(dx) > 78) h.x += dx - Math.sign(dx) * 78; ix = Math.abs(dx) < 12 ? 0 : dx / 46; stick = true; knob[0].x = h.x; knob[0].y = knob[1].y = p.y; knob[1].x = p.x; }
    }
    hands = hands.filter((h) => ctx.input.pointers.some((p) => p.id === h.id)); knob[0].visible = knob[1].visible = stick && dev() === 'touch';
    const st = ctx.input.stick('nav'); if (Math.abs(st.x) > 0.25) ix = st.x; if (Math.abs(st.y) > 0.5) iy = st.y; const pad = dev() === 'pad', q = (k: string): boolean => ctx.input.pressed(k as 'ok');
    if (pad ? q('alt') : q('kickk') || q('ok')) { wish.kick = 0.22; kKick.press = 1; } if (pad ? q('ok') : q('stepk')) { wish.step = 0.22; kStep.press = 1; } if (iy > 0.5) wish.add = 0.05; if (iy < -0.5) wish.take = 0.05; if (pad ? q('more') : q('back')) pause();
    for (const k of keys) { k.press = Math.max(0, k.press - dt * 6); if (k.on) { k.b[0].scaleX = k.b[0].scaleY = 1 - 0.08 * k.press; } }
  };
  s.scope.keys = () => true;

  // ── What comes next: two cards, only on a stone
  let cards: Actor[] = [], carded = -2; const cardUp = (i: number): void => {
    for (const a of cards) a.kill(); cards = []; carded = i; if (i < 0 || (lesson && i < 3)) return;
    [i, i + 1].forEach((j, q) => { const p = water.parts[j]; if (!p) return; if (n === 9 && q && !night) return; const W = q ? 316 : 380, x = q ? 474 : 118, H = q ? 104 : 124, y = 216, c = q ? 0.84 : 1; cards.push(s.face('card', x, y, W, H, 26)); cards.push(s.text(s.say(q ? 'after' : 'soon'), x - W / 2 + 18, y + H / 2 - 24, 25, { align: 'left', color: '#8a4a2c', layer: 27 })); let cx = x - W / 2 + 50; const cy = y - 16 * c;
      const bit = (icon: string, t: string, col: string): void => { cards.push(s.pic(icon, cx, cy, 27, { w: 58 * c })); cards.push(s.text(t, cx + 48 * c, cy, 42 * c, { font: 'sign', color: col, layer: 27 })); cx += 104 * c; };
      bit('i-deep', String(p.min), w.h < p.min ? '#c2321c' : C.ink); if (p.max < TALLEST) bit('i-roof', String(p.max), w.h > p.max ? '#c2321c' : C.ink); p.beasts.forEach((b, k) => { const a = s.pic(b + '-a', cx + (b === 'croc' ? 24 : 8) + k * 66 * c, cy + 2, 27, { w: (b === 'croc' ? 104 : b === 'heron' ? 88 : 78) * c }); cards.push(a); }); if (p.canes) cards.push(s.pic('i-joint', x + W / 2 - 30, y + H / 2 - 28, 27, { w: 38 })); });
  };

  function pause(): void {
    if (halted) return; halted = true; ctx.platform.mayLeave(true); const shut = (): void => { ctx.platform.mayLeave(false); halted = false; o.close(); }, o = s.open({ w: 560, h: 560, back: () => shut() }); s.sign(s.say('pause'), 0, 212, 54); ([['resume', shut, 'main'], ['help', () => helpSheet(s), 'quiet'], ['quit', () => { drum?.stop(); drum = null; ctx.goto('map', { at: n }); }, 'quiet']] as [string, () => void, string][]).forEach(([k, f, kind], i) => s.button({ x: 0, y: 104 - i * 116, w: 460, h: 96, label: s.say(k), kind, id: k, size: 36, go: f })); s.text(s.say('quitNote'), 0, -212, 26, { fit: 500, color: '#6b5a4c' }); s.focus('resume');
  }

  // ── Small things that happen
  const hop = (name: string, x: number, y: number, z: number, sec = 0.26): void => { const a = s.pic(name, x, y, 15, { angle: dice() * 90 }); void s.run(sec, (t) => { if (!a.alive) return; a.scaleX = a.scaleY = z * (0.4 + 0.75 * t); a.alpha = t > 0.55 ? (1 - t) * 2.2 : 1; }, out).then(() => a.kill()); };
  const ring = (x: number, z = 1): void => { const a = s.pic('ripple', x, SEA - 8, 11.4); void s.run(0.9, (t) => { if (!a.alive) return; a.scaleX = a.scaleY = z * (0.4 + 1.1 * t); a.alpha = 1 - t; }, out).then(() => a.kill()); };
  const spray = (x: number, count: number, up = 260): void => { ring(x, 1 + count / 14); s.fx.burst({ look: 'drop', count, life: [0.4, 0.8], speed: [up * 0.4, up], angle: 90, spread: 90, gravity: 760, size: [22, 14], alpha: [1, 1, 0] }, x, SEA); };
  const loose = (k: number): void => { for (let i = 0; i < k; i++) { const m0 = w.x + (dice() - 0.5) * 0.7, a = s.pic('joint-' + (i % 2), 0, 0, 12.5), dir = dice() < 0.5 ? -1 : 1, y0 = 0.5; let t = 0; s.each((dt) => { if (!a.alive) return; t += dt; a.scaleX = a.scaleY = Z / 100; a.x = X(m0 + dir * Math.min(1.5, t * 0.9) - t * 0.12); const y = t < 0.5 ? SEA + (y0 + Math.sin((t / 0.5) * Math.PI) * 0.8) * Z * (1 - t) : SEA + Math.sin(t * 3) * 3; a.y = y; a.angle = t < 0.5 ? dir * t * 420 : dir * 210 + (dir * 90 - 0) * Math.min(1, (t - 0.5) * 1.2) + Math.sin(t * 1.6) * 5; a.alpha = t > 5 ? Math.max(0, 6 - t) : 1; if (t > 6) a.kill(); }); } };

  let slow = 0, sunSaid = false; const teach = (id: string, words: string, sec = 4): boolean => { if (!once(id)) return false; tell(words, sec); return true; };
  const news = (): void => {
    for (const q of w.news) {
      const x = X(q.x); switch (q.what) {
        case 'kick': hear(ctx, 'swing', { volume: 0.5, rate: 1.25 - w.h * 0.07 }); break;
        case 'hit': hear(ctx, w.h >= 4 ? 'heavy' : 'hit', { volume: 0.85, rate: 1.15 - w.h * 0.05 }); { const c = beasts.find((b) => b.foe.id === q.id && Math.abs(b.foe.x - q.x) < 0.3); hop('pow', x, (c?.y ?? SEA) + 10, 0.55 + w.h * 0.09); } spray(x, 4 + w.h, 160); break;
        case 'weak': hear(ctx, 'tok', { volume: 0.8 }); hop('pow', x, SEA + 20, 0.4); if (teach('w' + q.id, s.say(q.id === 'turtle' ? 'hard' : q.id === 'gnat' ? 'high' : 'weak'))) break; big(s.say('weak'), x, SEA + 120, C.gold); break;
        case 'sat': hear(ctx, 'sat', { volume: 0.7, rate: { frog: 1, heron: 1.2, turtle: 0.75, gnat: 1.5, croc: 0.5 }[q.id!] }); spray(x, 16); s.fx.burst({ look: 'star', count: 7, life: [0.5, 0.9], speed: [90, 210], angle: 90, spread: 160, gravity: 260, size: [24, 10], color: ['#fbd07a', '#fff3da'], pickColor: true, alpha: [1, 1, 0] }, x, SEA + 60); break;
        case 'step': hear(ctx, 'step', { volume: 0.55, rate: 1.2 - w.h * 0.05 }); ring(X(w.x), 0.8); break;
        case 'miss': break;
        case 'snap': hear(ctx, 'snap', { volume: 1 }); hear(ctx, 'splash', { volume: 0.4 }); down = 0.7; loose(q.n!); hop('pow', X(w.x), SEA + 34, 0.7); spray(X(w.x), 12); big(s.say(q.n === 2 ? 'shorter2' : 'shorter'), X(w.x), her.top + 6, '#ffd9b0'); if (w.h > 0) { if (lesson) teach('less', s.say('tLess'), 4.5); else if (q.n === 2) teach('two', s.say('herons'), 4); } slow = 0; break;
        case 'fall': hear(ctx, 'splash'); spray(X(w.x), 30, 420); if (w.mood === 'down') tell(s.say('sit'), 2.4); break;
        case 'rise': hear(ctx, 'join'); showPack(); break;
        case 'cane': hear(ctx, 'chop'); showPack(); { const c = canes.find((k) => Math.abs(w.canes[k.i].x - q.x) < 0.1); if (c) { c.a.visible = false; c.stub.visible = true; const a = s.pic('i-joint', x, SEA + 70, 33, { w: 74 }); void s.run(0.6, (t) => { if (!a.alive) return; a.x = x + (-600 - x) * t; a.y = SEA + 70 + (318 - SEA - 70) * t + Math.sin(t * Math.PI) * 90; a.angle = t * 360; }, inOut).then(() => { a.kill(); hear(ctx, 'tok', { volume: 0.7 }); }); } } break;
        case 'full': big(s.say('full'), X(w.x), her.top + 6, C.gold); hear(ctx, 'nope'); break;
        case 'join': case 'part': hear(ctx, q.what); showPack(); cardUp(carded); big(s.say('taller', w.h), X(w.x), her.top + 10, C.gold); break;
        case 'low': hear(ctx, 'nope'); if (!teach('take', s.say('tTake'), 4)) tell(s.say('low', q.n!), 2); break;
        case 'shoal': hear(ctx, 'nope'); tell(s.say('shoal'), 3.4); for (const a of waters) if (a.i === w.part) a.a.setImage(look(ctx, 'water-1')); break;
        case 'wait': tell(s.say('wait'), 1.8); break;
        case 'tell': hear(ctx, CALL[q.id!], { volume: 0.6 }); if (lesson && once('step')) { tell(s.say('tStep'), 5); slow = 2.6; } break;
        case 'cry': hear(ctx, 'cry', { volume: 0.9 }); teach('cry', s.say('cry'), 2.6); break;
        case 'pass': hear(ctx, 'swing', { volume: 0.4, rate: 0.7 }); break;
        case 'enter': { cardUp(-1); const ids = water.parts[q.n!].beasts; for (const id of ids) if (id !== 'frog' && teach(id, s.say(MEET[id]), 4.6)) break; } break;
        case 'stone': if (night) { w.sun = Math.min(w.sunMost, w.sun + NIGHT_MORE); water.parts.length < q.n! + 3 && w.grow(nightPart(water.parts.length, dice)); lay(); nightT.setText(s.say('nightGot', q.n!)); hear(ctx, 'flag', { volume: 0.3 }); } break;
        case 'home': void arrive(); break; case 'lost': void lost(); break; default: break;
      }
    }
    w.news.length = 0;
  };
  const hush = (): void => { halted = true; for (const k of keys) show(k, false); drum?.stop(); drum = null; for (const a of said) if (a.alive) a.visible = false; };
  async function arrive(): Promise<void> {
    hush(); hear(ctx, 'won'); const left = w.total, first = saved.done <= n, flag = left >= water.flag, gift = first && n === 4; saved.bank += left; saved.done = Math.max(saved.done, n + 1); saved.best[n] = Math.max(saved.best[n] ?? 0, left); const newFlag = flag && !saved.flags[n]; if (flag) saved.flags[n] = 1; saved.fails[n] = 0; saved.worst[n] = null; saved.at = Math.min(11, n + 1); if (gift) saved.gear.light = Math.max(1, saved.gear.light); store(ctx, saved);
    ctx.platform.event('level_end', { level: n + 1, won: true, left, sun: Math.round(w.sun) }); ctx.platform.rank.submit(saved.done * 1000 + saved.flags.filter(Boolean).length * 100 + saved.best.reduce((a, b) => a + (b ?? 0), 0)); await s.wait(1.1);
    s.open({ w: 760, h: gift ? 590 : 500 }); const T = gift ? 40 : 0; s.sign(WATERNAMES[n][s.lang], 0, 186 + T, 52, { fit: 660 }); s.text(s.say('home', left), 0, 122 + T, 33, { fit: 680 }); const per = Math.min(58, 620 / left); for (let i = 0; i < left; i++) { const a = s.pic('joint-' + (i % 2), (i - (left - 1) / 2) * per, 40 + T, 43, { w: 34 }); a.visible = false; void s.wait(0.25 + i * 0.11).then(() => { if (!a.alive) return; a.visible = true; hear(ctx, 'tok', { volume: 0.6, rate: 0.9 + i * 0.05 }); }); }
    s.pic(flag ? 'flag' : 'flag-off', -280, -62 + T, 43, { w: 72 }); s.text(flag ? (newFlag ? s.say('flag') : s.say('bank', saved.bank)) : s.say('flagNo', water.flag), 30, -54 + T, 30, { fit: 520, color: flag ? '#b8431f' : '#6b5a4c' }); if (newFlag) void s.wait(0.4 + left * 0.11).then(() => hear(ctx, 'flag')); if (gift) { s.pic(GEARICON.light, -300, -138, 43, { w: 72 }); s.text(fold(s.say('gift'), 27, 540), 40, -136, 27, { fit: 580 }); }
    const Y = gift ? -226 : -180, last = n === 11 && !saved.ended; s.button({ x: last ? 0 : 172, y: Y, w: 320, h: 104, label: s.say(last ? 'next' : n < 11 ? 'nextWater' : 'toMap'), id: 'next', size: 40, go: () => (last ? ctx.goto('lamp') : ctx.goto('map', { at: Math.min(11, n + 1), open: n < 11 })) }); if (!last) s.button({ x: -172, y: Y, w: 320, h: 104, label: s.say('town'), kind: 'quiet', id: 'shop', size: 36, go: () => ctx.goto('map', { at: Math.min(11, n + 1), shop: true }) }); s.focus('next');
  }
  async function lost(): Promise<void> {
    hush(); hear(ctx, 'lost'); const sun = w.sun <= 0; if (night) { const got = Math.max(0, w.stone >= 0 ? w.stone : w.part), record = got > saved.night; saved.night = Math.max(saved.night, got); saved.bank += w.total; store(ctx, saved); ctx.platform.event('game_over', { night: got }); await s.wait(1.2); s.open({ w: 640, h: 440 }); s.pic('i-night', 0, 140, 43, { w: 96 }); s.sign(s.say('nightGot', got), 0, 44, 58); s.text(record ? s.say('nightNew') : s.say('nightBest', saved.night), 0, -30, 30, { color: record ? '#b8431f' : C.ink, fit: 580 }); s.button({ x: 150, y: -142, w: 270, h: 104, label: s.say('again'), id: 'again', size: 38, go: () => ctx.goto('wade', { night: true }) }); s.button({ x: -150, y: -142, w: 270, h: 104, label: s.say('toMap'), kind: 'quiet', id: 'map', size: 34, go: () => ctx.goto('map', { at: 11 }) }); s.focus('again'); return; }
    let part = -1, most = 0; w.broken.forEach((v, i) => { if (v > most) { most = v; part = i; } }); saved.fails[n] = (saved.fails[n] ?? 0) + 1; saved.worst[n] = part >= 0 ? [part, most] : null; store(ctx, saved); ctx.platform.event('level_end', { level: n + 1, won: false, part: w.part + 1, dark: sun }); await s.wait(1.3);
    s.open({ w: 680, h: 440 }); s.pic('girl-sit', -240, 96, 43, { w: 190 }); s.pic('ripple', -240, 34, 44, { w: 200 }); s.sign(fold(s.say(sun ? 'lostSun' : 'lostJoints'), 44, 420), 90, 130, 44, { fit: 420 }); if (part >= 0) s.text(s.say('worst', most), 90, 52, 29, { color: '#b8431f', fit: 430 }); const f = help(saved.fails[n]); s.text(fold(s.say(f.joints > 1 ? 'more2' : 'more'), 27, 600), 0, -30, 27, { fit: 640 });
    s.button({ x: 160, y: -142, w: 290, h: 104, label: s.say('again'), id: 'again', size: 40, go: () => ctx.goto('wade', { n }) }); s.button({ x: -160, y: -142, w: 290, h: 104, label: s.say('toMap'), kind: 'quiet', id: 'map', size: 34, go: () => ctx.goto('map', { at: n }) }); s.focus('again');
  }
  // What the dearest stretch cost last time floats at its stone.
  const worst = saved.worst[n]; if (worst && !night) { const a = s.pic('i-joint', 0, 0, 12.2, { w: 46 }), t = s.text('−' + worst[1], 0, 0, 34, { font: 'sign', color: '#ffd9b0', outline: { color: C.ink, width: 6 }, layer: 12.3 }); s.each(() => { a.x = X(worst[0] * STEP + STONE + 0.9); t.x = a.x + 46; a.y = t.y = SEA + 16 + Math.sin(s.now * 2) * 4; a.angle = Math.sin(s.now) * 14; a.visible = t.visible = w.stone === worst[0]; }); }

  // ── Every frame
  let stepped = 0; const draw = (dt: number): void => {
    const stone = w.stone, dry = stone >= 0, busy = dry ? [] : w.busy().filter((f) => f.mood !== 'wait'); shownH += (w.h - shownH) * Math.min(1, dt * 5); const want = (1280 / (10 + 2 * Math.max(1, w.h))) * (dry ? 0.9 : 1); Z += (want - Z) * Math.min(1, dt * 3.4); const half = 640 / Z; let lead = dry ? half * 0.5 : half * 0.34; if (busy.length) { const mid = busy.reduce((a, f) => a + f.x, 0) / busy.length; lead = Math.max(-half * 0.3, Math.min(half * 0.42, (mid - w.x) * 0.5 + half * 0.06)); } const goal = Math.max(half - 7, w.x + lead); cam += (goal - cam) * Math.min(1, dt * 2.6);
    const p = 1 - w.sun / w.sunMost, t0 = Math.min(1.1, n * 0.1), time = dark ? 3 : t0 + p * (2.5 - t0); eve.put(time, Math.max(0, w.sun / w.sunMost), cam);
    for (const r of roofs) { r.a.x = X(r.m); r.a.visible = Math.abs(r.a.x) < 900; const k = Z / 100; r.a.scaleX = k * r.flip * 0.96; r.a.scaleY = k; r.a.y = SEA + r.up * Z + 226 * k; } for (const q of waters) { q.a.x = X(q.m); q.a.visible = Math.abs(q.a.x) < 640 + 5 * Z; q.a.scaleX = (9 * Z + 2) / 740; } for (const q of edges) { q.a.x = X(q.m); q.a.visible = Math.abs(q.a.x) < 900; q.a.scaleX = (3.32 * Z) / 240; } for (const q of stones) { q.a.x = X(q.m); q.a.visible = Math.abs(q.a.x) < 900; q.a.scaleX = q.a.scaleY = Z / 100; q.a.y = SEA - 0.28 * Z; } for (const q of props) { q.a.x = X(q.m); q.a.visible = Math.abs(q.a.x) < 1000; q.a.scaleX = q.a.scaleY = (Z / 100) * q.k; q.a.y = SEA + q.y * Z; }
    for (const c of canes) { const m = w.canes[c.i], x = X(m.x); c.a.x = c.stub.x = x; c.a.scaleX = c.a.scaleY = c.stub.scaleX = c.stub.scaleY = Z / 100 * 1.15; c.a.y = SEA + 1.2 * Z; c.stub.y = SEA + 0.15 * Z; c.a.angle = Math.sin(s.now * 1.4 + c.i) * 2; c.a.visible = m.there && Math.abs(x) < 720; c.stub.visible = !m.there && Math.abs(x) < 720; }
    const moving = w.mood === 'walk' && Math.abs(ix) > 0.15 && !halted, sit = w.mood === 'down' || (w.mood === 'lost' && w.h === 0); stride += ((moving ? 1 : 0) - stride) * Math.min(1, dt * 9); if (moving) { const was = phase; phase += dt * (9.4 - w.h * 0.72); if (Math.floor(was / Math.PI) !== Math.floor(phase / Math.PI) && stepped++ >= 0) { if (dry) hear(ctx, 'tok', { volume: 0.25 }); else if (w.h >= 4) { hear(ctx, 'tok', { volume: 0.42, rate: 1.1 - w.h * 0.05 }); ring(X(w.x), 0.5); } else { hear(ctx, 'wade', { volume: 0.4 }); ring(X(w.x), 0.7); } } }
    down = Math.max(0, down - dt); tilt += ((w.mood === 'step' ? 9 : down > 0 ? -8 : moving ? 2 : 0) - tilt) * Math.min(1, dt * 12); const kick = w.mood === 'kick' ? Math.min(1, w.t / kickOf(w.h, saved.gear).long) : undefined, f = w.target, reach = f ? Math.min(3, Math.abs(f.x - w.x)) : 1.8, tall = w.h * JOINT, aim = f?.id === 'gnat' && f.mood !== 'sit' ? 82 : Math.min(78, (Math.atan(reach / Math.max(0.8, tall)) * 180) / Math.PI + 6);
    const step = w.mood === 'step' ? Math.max(0, w.t - stepOf(w.h, saved.gear).wait) / stepOf(w.h, saved.gear).long : 0, deep = dry ? 0 : w.min(w.part), blink = w.safe > 0 && w.mood !== 'step' && down <= 0.35 && Math.floor(s.now * 11) % 2 ? 0.55 : 1;
    her.put({ x: X(w.x), h: sit ? 0 : Math.max(0, w.h), z: Z, pose: sit ? 'sit' : w.mood === 'home' ? 'glad' : w.mood === 'fix' ? 'fix' : down > 0.2 ? 'hurt' : kick !== undefined ? 'kick' : w.mood === 'step' ? 'step' : Math.sin(phase) > 0 && moving ? 'b' : 'a', face: w.face, phase, stride, kick, aim, lift: (dry ? 0.52 : 0) + Math.sin(Math.min(1, step) * Math.PI) * 0.5 + (w.mood === 'fix' ? Math.sin((w.t / 0.7) * Math.PI) * 0.12 : 0) + (sit ? -0.42 : 0), sink: dry ? 0.1 : 0.22 + 0.06 * deep, lean: tilt * (w.mood === 'step' ? 1 : 1), pack: w.pack, alpha: blink });
    for (const b of beasts) if (b.foe.part >= w.part - 1 && b.foe.part <= w.part + 2) b.put(X, Z, w.x, tall, s.now, dt); else if (!halted) b.put(() => 9999, Z, w.x, tall, s.now, dt);
    fly.visible = w.flying >= 0; if (fly.visible) { const q = (w.flying - 1.25) / 1.15; fly.scaleX = fly.scaleY = 0.9 + 0.2 * Math.sin(s.now * 9) * 0.3; fly.x = X(w.x) - q * 760; fly.y = SEA + Math.max(3, w.h) * JOINT * Z + 0.75 * Z + Math.abs(q) * 170; }
    if (!night) { here.x = 60 + (Math.min(w.x, w.end) / STEP - (nDots - 1) / 2) * Math.min(40, 460 / nDots); dots.forEach((a, i) => { a.alpha = i <= w.x / STEP ? 1 : 0.45; }); }
  };
  const hand = s.pic('hand', 0, 0, 34, { w: 78 }); hand.visible = false;
  s.each((dt) => {
    if (saidT > 0) { saidT -= dt; if (saidT <= 0) for (const a of said) if (a.alive) a.kill(); }
    if (!halted) {
      read(dt); const dry = w.stone >= 0; if (halted) return; if (w.x > 2.5 && lesson) once('walk'); slow = Math.max(0, slow - dt); if (slow > 0 && wish.step > 0) slow = 0; const go = slow > 0 ? dt * 0.3 : dt, was = w.stone;
      w.step(Math.min(0.05, go), { x: ix, kick: wish.kick > 0, step: wish.step > 0, add: wish.add > 0, take: wish.take > 0 }); if (w.mood === 'kick' && w.t < 0.03) wish.kick = 0; if (w.mood === 'step' && w.t < 0.03) wish.step = 0; news(); if (w.stone !== was || carded === -2) { if (w.stone >= 0) { if (carded !== w.stone) cardUp(w.stone); } else if (carded >= 0) cardUp(-1); }
      const met = (q: string): boolean => !lesson || saved.met.includes(q), foe = !dry && w.busy().some((f) => f.mood !== 'wait'), cane = !dry && w.canes.some((c) => c.there && Math.abs(c.x - w.x) < 1.9); show(kKick, !halted && !dry && (met('kick') || foe)); show(kStep, !halted && !dry && met('step')); show(kAdd, !halted && dry && w.canAdd() && met('cane')); show(kOff, !halted && dry && w.h > 1 && (n > 0 || night));
      if (lesson) { if (foe && !saved.met.includes('kick')) { once('kick'); tell(s.say('tKick'), 5); } if (cane && !foe && !saved.met.includes('cane')) { once('cane'); tell(s.say('tCane'), 5); } if (dry && w.pack > 0 && saved.met.includes('cane') && !saved.met.includes('add')) { once('add'); tell(s.say('tAdd'), 5); } }
      const next = water.parts[w.stone]; if (dry && next && w.h < next.min && next.min > 1 && w.total >= next.min) teach('deep', s.say('tDeep', next.min), 5);
      if (!sunSaid && w.sun < 18 && w.mood !== 'home') { sunSaid = true; if (!night) tell(s.say('sunLow'), 2.6); }
      if (drum) drum.volume = !dry && w.h <= 2 && w.h > 0 ? 0.42 : foe && w.h <= 3 ? 0.16 : 0; const showHand = lesson && !saved.met.includes('walk') || (lesson && kKick.on && w.kicks === 0); hand.visible = showHand; if (showHand) { const u = Math.sin(s.now * 3); if (kKick.on) { hand.x = kKick.x - 96; hand.y = kKick.y + 40 + u * 9; hand.angle = -40; } else { hand.x = -380 + (s.now * 0.8 % 1) * 150; hand.y = -250; hand.angle = 0; } }
    }
    draw(dt);
  });
  if (lesson && !saved.met.includes('walk')) tell(s.say('tWalk'), 60); else if (!night) tell(BOARDS[n][s.lang], 4.6); else tell(s.say('nightSub'), 4.4); if (lesson) void s.wait(0.1);
  void BEASTS; void HIGH; const _: Btn | null = null; void _; showPack();
}
