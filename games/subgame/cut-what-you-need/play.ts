// One day in the reeds as it is seen and felt: tips that shake, the round cut, the swing, the bar with the two numbers.
import type { Actor } from '../../../engine/api/core';
import { ART, at, C, CH, CW, mapArt } from './art';
import { fold, look, out, wide, type Btn, type Stage } from './kit';
import { ALL, CALM, cutSo, gusty, inReeds, PLOTS, seen, standing, step, W, type Day, type Foe, type Hand, type Kind } from './rules';
import { helpSheet, today } from './sheets';
import { hear, hum, music } from './sounds';
import { begin, finish, load, store, type Saved } from './state';
import { CALLS, FIELDS, HOW, KINDNAMES } from './words';

export const rect = (s: Stage, x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0): Actor => s.keep(s.ctx.world.spawn({ x, y, layer: layer + s.scope.base, shape: { kind: 'rect', width: w, height: h, color, radius } }));
export type Made = (Actor | Btn)[];
export const wipe = (l: Made): void => { for (const a of l) if ('remove' in a) a.remove(); else if (a.alive) a.kill(); l.length = 0; };
/** Paints pictures for later, one per moment, while the scene already stands. */
/** You are drawn a little larger than the badgers' world: on a phone you must find yourself at once. */
const BIG = 1.3;
export function ahead(s: Stage, names: string[]): void { const l = [...names]; let t = 0.4; s.each((dt) => { t -= dt; if (t > 0 || !l.length) return; t = 0.04; look(s.ctx, l.shift()!); }); }
/** The picture of a field from above; every pattern is its own picture. */
export function mapPic(s: Stage, stand: string, x: number, y: number, w: number, layer: number): Actor { const n = 'map-' + stand; ART[n] ??= mapArt(stand); return s.pic(n, x, y, layer, { w }); }
const REEDW = 92, REEDH = 126, FOOT = REEDH * 0.467, order = (y: number): number => 5 + 2 * Math.floor(y + 0.28);
const live = (f: Foe): boolean => f.st !== 'gone' && f.st !== 'flee';

export function field(s: Stage): void {
  const { ctx } = s, { input } = ctx, saved = load(ctx), d = saved.day; if (!d) { ctx.goto('village'); return; }
  const n = saved.at, plot = d.plot, first = n === saved.done, L = s.lang; ctx.platform.mayLeave(false); ctx.platform.event('level_start', { level: n + 1 }); music(ctx, 'none'); const still = hum(ctx, 'wind', plot.gust ? 0.5 : 0.24); store(ctx, saved);
  s.pic('sky', 0, 0, -40); const dawn = rect(s, 0, -67, 1160, 572, '#6f8fc4', 34), dusk = rect(s, 0, -67, 1160, 572, '#e07a2c', 34); dawn.alpha = dusk.alpha = 0;

  // The reeds
  const reeds: (Actor | null)[] = [], fade: number[] = [], offX = (i: number): number => ((i * 73) % 19) - 9, offY = (i: number): number => ((i * 41) % 13) - 6; for (let i = 0; i < ALL; i++) { const c = i % W, r = Math.floor(i / W), [x, y] = at(c + 0.5, r + 0.72); if (d.stand[i]) reeds[i] = s.pic('reed-' + ((c * 7 + r * 3 + ((c * r) % 5)) % 4), x, y + FOOT, 4 + 2 * r, { w: REEDW, h: REEDH }); if (reeds[i] && (i * 29) % 7 < 3) reeds[i]!.scaleX = -1; else { reeds[i] = null; stub(i); } fade[i] = 1; }
  function stub(i: number): void { const [x, y] = at((i % W) + 0.5, Math.floor(i / W) + 0.6); s.pic('stub-' + (i % 2), x, y, 1); }
  const fallen = (i: number): void => { const r = reeds[i]; if (!r) return; reeds[i] = null; stub(i); const x = r.x, y = r.y, w = i % 2 ? 1 : -1; r.alpha = 1; void s.run(0.35, (k) => { if (!r.alive) return; r.angle = w * 84 * k; r.y = y - FOOT * k; r.x = x - w * FOOT * k; r.alpha = 1 - k * k; }).then(() => { if (r.alive) r.kill(); }); if (i % 3 === 0) { const [a, b] = at((i % W) + 0.5, Math.floor(i / W) + 0.75); s.pic('lying', a, b, 2, { w: 84, angle: ((i * 37) % 40) - 20 }); } };

  // You
  const spot = s.pic('spot', 0, 0, 26), me = s.pic('me-f-0', 0, 0, 5), sweep = s.pic('sweep', 0, 0, 27, { w: 190 }), round = s.pic('round', 0, 0, 3), arc = s.pic('arc', 0, 0, 28), lane = rect(s, 0, 0, 100, 44, C.red, 3, 10); sweep.alpha = arc.alpha = lane.alpha = round.alpha = 0; let blow = 0, stride = 0;

  // The band above
  s.face('band', 0, 322, 1268, 72, 50); s.button({ x: -596, y: 322, w: 62, h: 58, icon: 'i-back', kind: 'round', id: 'back', layer: 51, go: () => pause() }); s.scope.back = () => pause();
  const hearts: Actor[] = []; for (let i = 0; i < d.most; i++) hearts.push(s.pic('heart', -540 + i * Math.min(38, 300 / d.most), 322, 52, { w: Math.min(40, 330 / d.most) }));
  const BX = -196, BW = 400, limit = ALL - plot.keep, most = limit + 10, X = (v: number): number => BX + (BW * Math.min(v, most)) / most; rect(s, BX + BW / 2, 340, BW + 6, 24, C.ink, 51, 4); if (plot.need) rect(s, X(plot.need / 2), 340, X(plot.need) - BX, 18, C.green, 52); rect(s, (X(plot.need) + X(limit)) / 2, 340, X(limit) - X(plot.need), 18, C.leaf, 52); rect(s, (X(limit) + X(most)) / 2, 340, X(most) - X(limit), 18, C.red, 52); const pin = s.pic('bundle', BX, 340, 54, { w: 40 }), count = s.text('', BX + BW / 2, 309, 25, { layer: 53, fit: BW + 40 });
  const sun = s.button({ x: 288, y: 322, w: 134, h: 60, label: '11', icon: 'sun', id: 'sun', layer: 51, size: 30, go: () => { ready = true; } }); let ready = false; const coming: Made = []; let shown = '';
  s.hot({ x: 500, y: 322, w: 260, h: 66, id: 'today', go: () => { if (s.layers < 2) { const q = s.open({ w: 900, h: 620, back: () => q.close() }); today(s, saved, n, 0, () => q.close()); } } });
  const roster = (): void => { const key = d.mode === 'wave' ? 'w' + d.wave + d.foes.map((f) => (live(f) ? 1 : 0)).join('') : d.mode + d.wave; if (key === shown) return; shown = key; wipe(coming); if (d.mode === 'wave') { const w = Math.min(56, 250 / d.foes.length); d.foes.forEach((f, i) => { const a = s.pic(f.k + '-0', 500 + (i - (d.foes.length - 1) / 2) * w, 322, 53, { w: w * 1.02 }); a.alpha = live(f) ? 1 : 0.22; coming.push(a); }); return; } const list = plot.waves[d.wave]; if (!list) return; const kinds = [...new Set(list)], w = kinds.length < 3 ? 116 : 84; kinds.forEach((k, i) => { const x = 500 + (i - (kinds.length - 1) / 2) * w, m = list.filter((q) => q === k).length; coming.push(s.pic(k + '-0', x - (m > 1 ? 13 : 0), 322, 53, { w: 60 })); if (m > 1) coming.push(s.text('×' + m, x + 28, 318, 25, { layer: 54 })); }); };

  // One sentence at a time, on its own plate
  const plate: Actor[] = []; let plateFor = 0, said = ''; const tell = (t: string, seconds = 4): void => { if (t === said && plateFor > 0) { plateFor = Math.max(plateFor, seconds); return; } said = t; plateFor = seconds; for (const a of plate) if (a.alive) a.kill(); plate.length = 0; const size = 28, q = fold(t, size, 860), rows = q.split('\n').length, w = Math.ceil((wide(q) * size + 70) / 40) * 40; plate.push(s.face('tag', 0, 250 - (rows - 1) * 17, w, 24 + rows * 34, 56), s.text(q, 0, 250 - (rows - 1) * 17, size, { layer: 57, color: C.white })); };
  const how = (k: keyof typeof HOW): string => HOW[k][input.device === 'touch' ? 0 : mouse ? 2 : 1][L]; const once = (k: string): boolean => { if (saved.seen.includes(k)) return false; saved.seen.push(k); return true; };
  const pop = (t: string, x: number, y: number, color = C.white): void => { const [a, b] = at(x, y), q = s.text(t, a, b + 90, 30, { layer: 45, color, outline: { color: C.ink, width: 5 } }); void s.run(1, (k) => { q.y = b + 90 + 40 * k; q.alpha = k > 0.6 ? (1 - k) / 0.4 : 1; }, out).then(() => { if (q.alive) q.kill(); }); };

  function pause(): void { if (s.layers > 1 || over) return; const q = s.open({ w: 520, h: 440, back: () => q.close() }), b = (k: string, y: number, kind: string, go: () => void): void => { s.button({ x: 0, y, w: 400, h: 86, label: s.say(k), id: k, kind, size: 34, go }); }; s.sign(s.say('pause'), 0, 150, 46, { layer: 44, fit: 440 }); b('goOn', 54, 'main', () => q.close()); b('help', -46, 'quiet', () => helpSheet(s)); b('leave', -146, 'quiet', () => { still(); ctx.goto('village'); }); s.focus('goOn'); }

  // Hands: a stick under the left thumb, the scythe under the right one; or keys; or the mouse
  s.scope.keys = () => true; let mouse = false, press = -1, lx = 0, ly = 0; const fingers = new Map<number, { x: number; y: number; t: number; left: boolean; used: boolean }>(), stick = s.pic('stick', 0, 0, 58), knob = s.pic('knob', 0, 0, 59); stick.alpha = knob.alpha = 0;
  const target = (): Foe | null => { let b: Foe | null = null, q = 2.4; for (const f of d.foes) { if (!live(f) || (f.k === 'crow' && !f.sees) || !(seen(d, f) || (f.k !== 'snake' && f.go > 0.3 && !gusty(d)))) continue; const e = Math.hypot(f.x - d.x, f.y - d.y); if (e < q) { q = e; b = f; } } return b; };
  const hands = (dt: number): Hand => {
    const h: Hand = { mx: 0, my: 0 }, st = input.stick('nav'), p = input.pointer; h.mx = st.x; h.my = -st.y; h.ready = ready || input.pressed('more'); ready = false; const [ox, oy] = at(d.x, d.y); let aim = false;
    if (input.device === 'touch') {
      mouse = false; let thumb = false; for (const f of input.pointers) { let g = fingers.get(f.id); if (f.pressed) { if (f.y > 284) continue; g = { x: f.x, y: f.y, t: 0, left: f.x < 0, used: false }; fingers.set(f.id, g); } if (!g) continue; g.t += dt; const x = f.x - g.x, y = f.y - g.y, l = Math.hypot(x, y);
        if (g.left) { if (f.down) { thumb = true; const m = Math.min(1, l / 62), u = l || 1; h.mx = l < 9 ? 0 : (x / u) * m; h.my = l < 9 ? 0 : (-y / u) * m; stick.x = g.x; stick.y = g.y; knob.x = g.x + (x / u) * m * 60; knob.y = g.y + (y / u) * m * 60; } }
        else if (!g.used && l > 52 && g.t < 0.4) { g.used = true; h.dodge = true; h.mx = x / l; h.my = -y / l; } else if (!f.down && !g.used && g.t < 0.3) h.swing = true; else if (f.down && !g.used && g.t >= 0.3) h.cut = true;
        if (!f.down) fingers.delete(f.id); } stick.alpha = thumb ? 1 : 0; knob.alpha = thumb ? 1 : 0;
    } else {
      stick.alpha = knob.alpha = 0; if (Math.abs(p.x - lx) + Math.abs(p.y - ly) > 3 || p.pressed) mouse = true; lx = p.x; ly = p.y; const down = input.down('alt') || (p.down && press >= 0); if (input.pressed('alt')) { mouse = false; press = 0; h.swing = true; } else if (p.pressed && p.y < 284) { press = 0; h.swing = true; } else if (press >= 0) { if (down) { press += dt; if (press > 0.3) h.cut = true; } else press = -1; }
      if (input.pressed('ok')) h.dodge = true; if (mouse) { aim = true; h.ax = (p.x - ox) / CW; h.ay = -(p.y - oy) / CH; const q = Math.hypot(h.ax, h.ay) || 1; h.ax /= q; h.ay /= q; }
    }
    if (h.swing && !aim) { const f = target(); if (f) { const q = Math.hypot(f.x - d.x, f.y - d.y) || 1; h.ax = (f.x - d.x) / q; h.ay = (f.y - d.y) / q; } } return h;
  };

  // The creatures
  interface Look { a: Actor; shade: Actor; mark: Actor; rust: Actor; bar: Actor; fill: Actor; w: number }
  const looks = new Map<number, Look>(); const lookOf = (f: Foe): Look => { let q = looks.get(f.id); if (!q) { const a = s.pic(f.k + '-0', 0, 0, 5), w = f.k === 'boar' ? 84 : 56; q = { a, shade: s.pic('shade', 0, 0, 2), mark: s.pic('mark', 0, 0, 3), rust: s.pic('rustle', 0, 0, 31, { w: f.k === 'boar' || f.k === 'dog' ? 136 : 106 }), bar: rect(s, 0, 0, w + 6, 12, C.ink, 32, 3), fill: rect(s, 0, 0, w, 7, C.red, 33, 2), w }; looks.set(f.id, q); } return q; };
  const creature = (f: Foe): void => {
    const q = lookOf(f), all = [q.a, q.shade, q.mark, q.rust, q.bar, q.fill]; if (f.st === 'gone') { for (const a of all) if (a.alive) a.kill(); looks.delete(f.id); return; }
    const [x, y] = at(f.x, f.y), see = seen(d, f) || f.st === 'flee' || f.st === 'dash', fly = f.k === 'crow', high = fly ? (f.st === 'wind' ? 26 : 62) : 0, frame = f.st === 'wind' || f.st === 'dash' ? 2 : f.go > 0.2 ? Math.floor(s.now * (f.go > 3 ? 11 : 7)) % 2 : 0, h = ART[f.k + '-0'].h;
    q.a.visible = see; q.shade.visible = see && (fly || !inReeds(d, f.x, f.y)); q.shade.x = x; q.shade.y = y; if (see) { q.a.setImage(look(ctx, `${f.k}-${frame}`)); q.a.x = x; q.a.y = y + h * 0.36 + high + (fly ? Math.sin(s.now * 5) * 5 : 0); q.a.layer = fly ? 30 : order(f.y); const face = f.dx < -0.05 ? -1 : f.dx > 0.05 ? 1 : Math.sign(q.a.scaleX) || 1; q.a.scaleX = face; q.a.angle = f.st === 'tired' ? Math.sin(s.now * 9) * 2.5 : 0; }
    q.mark.visible = f.st === 'wind' && f.k !== 'boar' && see; q.mark.x = at(d.x, d.y)[0]; q.mark.y = at(d.x, d.y)[1]; q.mark.scaleX = q.mark.scaleY = 0.7 + f.t; q.rust.visible = !see && f.k !== 'snake' && f.go > 0.3 && !gusty(d); q.rust.x = x; q.rust.y = y + 96 + Math.sin(s.now * 22) * 3; q.rust.alpha = 0.75 + 0.25 * Math.sin(s.now * 14);
    const hurt = see && f.hp < f.full && live(f); q.bar.visible = q.fill.visible = hurt; if (hurt) { const k = Math.max(0.02, f.hp / f.full); q.bar.x = x; q.bar.y = q.fill.y = q.a.y + h * 0.5 + 8; q.fill.scaleX = k; q.fill.x = x - (q.w * (1 - k)) / 2; }
  };
  const clods = new Map<object, [Actor, Actor]>();

  // What the day says
  let over = false, tips = 0; const cries: Record<Kind, [string, number]> = { badger: ['grunt', 1], snake: ['hiss', 1], crow: ['caw', 1], thief: ['stone', 1], dog: ['bark', 1], boar: ['bark', 0.5] };
  const announce = (): void => { const w = plot.waves[d.wave]; if (!w) return; const past = new Set(plot.waves.slice(0, d.wave).flat()), k = w.find((q) => !past.has(q)) ?? w[w.length - 1]; tell(`${s.say(d.wave === plot.waves.length - 1 ? 'last' : 'next')}${L === 0 ? ': ' : L === 1 ? '。' : '：'}${CALLS[k][L]}`, 4.5); const [c, r] = cries[k]; hear(ctx, c, { rate: r, volume: 0.7 }); };
  const hearAll = (): void => { for (const e of d.said) { const [x, y] = at(e.x, e.y); switch (e.k) {
    case 'swing': blow = 0.24; hear(ctx, 'swing'); break; case 'cut': fallen(Math.floor(e.y) * W + Math.floor(e.x)); hear(ctx, 'cut', { rate: 0.92 + Math.random() * 0.2, volume: 0.8 }); if (Math.random() < 0.5) s.fx.burst('leaves', x, y + 40); break;
    case 'sneak': hear(ctx, 'hit', { rate: 0.8 }); s.fx.burst('hit', x, y + 40); pop(s.say('sneak'), e.x, e.y, C.leaf); break; case 'hit': hear(ctx, 'hit'); s.fx.burst('hit', x, y + 40); break;
    case 'hurt': hear(ctx, 'hurt'); pop('−' + e.n, e.x, e.y, '#ff9d8c'); break; case 'dodge': if (e.n) hear(ctx, 'dodge'); else pop(s.say('dodged'), e.x, e.y); break;
    case 'away': hear(ctx, e.foe === 'crow' ? 'caw' : e.foe === 'dog' ? 'bark' : 'grunt', { rate: e.foe === 'boar' ? 0.6 : 1.2 }); s.fx.burst('dust', x, y + 10); break; case 'throw': hear(ctx, 'stone', { rate: 1.3 }); break; case 'land': hear(ctx, 'stone'); s.fx.burst('dust', x, y); break;
    case 'raise': if (e.foe) hear(ctx, cries[e.foe][0], { rate: cries[e.foe][1] * 1.1, volume: 0.6 }); if (n === 0 && once('dodge')) tell(how('dodge'), 5); break;
    case 'wave': if (n === 0 && e.n === 0) tell(FIELDS[0][1][L], 6); break; case 'calm': hear(ctx, 'calm'); store(ctx, saved); announce(); tips = 1; break; case 'end': end(); break; } } d.said.length = 0; };

  function end(): void {
    over = true; still(); const won = d!.mode === 'won', n1 = n + 1; ctx.platform.event('level_end', { level: n1, won, cut: cutSo(d!), hearts: d!.hearts }); if (!won) ctx.platform.event('game_over', { level: n1, why: d!.mode });
    if (d!.mode === 'down') { me.visible = false; const [x, y] = at(d!.x, d!.y); s.pic('me-down', x, y + 14, 29); hear(ctx, 'fall'); if (d!.from) { const [a, b] = at(d!.from.x, d!.from.y), l = Math.hypot(a - x, b - y), q = rect(s, (a + x) / 2, (b + y) / 2, Math.max(20, l), 14, C.red, 28, 6); q.angle = (Math.atan2(b - y, a - x) * 180) / Math.PI; q.alpha = 0.7; s.pic(d!.from.k + '-2', a, b + 30, 29); } }
    const from = d!.from, mode = d!.mode, stand = standing(d!), pattern = d!.stand.map((v) => (v ? '1' : '0')).join(''), pay = finish(saved); saved.ended ||= saved.done >= 10; store(ctx, saved); void s.wait(mode === 'down' ? 1.7 : 1.1).then(() => evening(s, saved, { n, mode, stand, pattern, pay, first, from }));
  }

  if (d.wave > 0) announce(); else if (n > 0) tell(FIELDS[n][1][L], 7); else tell(how('walk'), 4); ahead(s, ['me-b-0', 'me-s-0', 'me-s-1', 'me-f-x', 'me-s-x', 'me-b-x', 'badger-1', 'badger-2', ...[...new Set(plot.waves.flat())].flatMap((k) => [k + '-1', k + '-2']), 'clod', 'lying', 'me-down']); let acc = 0; const shield = (dt: number): void => { if (plateFor > 0) { plateFor -= dt; const a = Math.min(1, plateFor * 3); for (const q of plate) if (q.alive) q.alpha = a; } };

  s.each((dt) => {
    shield(dt); if (s.layers > 1) return; const h = over ? { mx: 0, my: 0 } : hands(Math.min(dt, 0.1)); acc = Math.min(0.12, acc + dt); let fresh = true; while (acc >= 1 / 60 && !over) { step(d, fresh ? h : { ...h, swing: false, dodge: false, ready: false }, 1 / 60); fresh = false; acc -= 1 / 60; if (d.said.length) hearAll(); } if (fresh && !over && (h.swing || h.dodge || h.ready)) { step(d, h, 0.001); if (d.said.length) hearAll(); }
    // Lessons, each when it is needed
    if (n === 0 && !over) { if (d.mode === 'calm' && d.wave === 0 && d.t < CALM - 4 && tips === 0) { tips = -1; tell(how('wait'), 9); } if (d.mode === 'wave' && d.wave === 0 && once2('swing') && target()) tell(how('swing'), 6); } if (tips === 1 && d.mode === 'calm' && d.t < CALM - 4.6) { tips = 2; if (n < 2) tell(how('cut'), 5); else if (n === 2) tell(s.say('calm'), 5); } if (d.mode === 'dusk') tell(s.say('dusk', Math.max(0, plot.need - cutSo(d))), 1);
    if (n === 1 && d.wave === 0 && d.mode === 'calm' && d.t < CALM - 7 && once2('cut1')) tell(how('cut'), 4);
    // Light through the day
    const all = plot.waves.length, p = d.mode === 'dusk' ? 1 : (d.wave + (d.mode === 'wave' ? 0.6 : 0)) / all; dawn.alpha = Math.max(0, 0.26 - p * 0.7); dusk.alpha = Math.max(0, (p - 0.55) * 0.55);
    // You
    const [x, y] = at(d.x, d.y); spot.x = x; spot.y = y; blow = Math.max(0, blow - dt); if (d.moving) stride += dt; const side = Math.abs(d.fx) > 0.45 || (blow > 0 && Math.abs(d.fx) > 0.3), way = side ? 's' : d.fy < 0 && (d.moving || blow > 0) ? 'b' : 'f', pose = blow > 0 ? 'x' : d.moving ? Math.floor(stride * (d.roll > 0 ? 14 : 6)) % 2 : 0; if (!over || d.mode !== 'down') { me.setImage(look(ctx, `me-${way}-${pose}`)); me.x = x; me.y = y + 44 * BIG + (d.moving ? Math.abs(Math.sin(stride * 9)) * 3 : 0); me.scaleX = side && d.fx < 0 ? -BIG : BIG; me.scaleY = BIG; me.layer = order(d.y); me.angle = d.roll > 0 ? -Math.sign(me.scaleX) * 18 : 0; me.alpha = d.safe > 0 && d.safe < 1.05 ? 0.88 + 0.12 * Math.cos(s.now * 9) : 1; }
    if (blow > 0) { const a = Math.atan2(-d.fy * CH, d.fx * CW), k = 1 - blow / 0.24; sweep.x = x; sweep.y = y + 26; sweep.angle = (a * 180) / Math.PI + 50 - k * 100; sweep.alpha = Math.sin(k * Math.PI); } else sweep.alpha = 0; round.x = x; round.y = y; round.alpha += ((h.cut && !d.moving ? 0.9 : 0) - round.alpha) * Math.min(1, dt * 10);
    for (const f of [...d.foes]) if (f.st !== 'gone' || looks.has(f.id)) creature(f); if (d.mode === 'calm') for (const [id, q] of looks) if (!d.foes.some((f) => f.id === id && f.st !== 'gone')) { for (const a of [q.a, q.shade, q.mark, q.rust, q.bar, q.fill]) if (a.alive) a.kill(); looks.delete(id); }
    const boar = d.foes.find((f) => f.k === 'boar' && (f.st === 'wind' || f.st === 'dash')); if (boar) { const [a, b] = at(boar.x, boar.y), u = boar.tx * CW * 5.1, v = -boar.ty * CH * 5.1, l = Math.hypot(u, v); lane.x = a + u / 2; lane.y = b + v / 2; lane.scaleX = l / 100; lane.angle = (Math.atan2(v, u) * 180) / Math.PI; lane.alpha = boar.st === 'wind' ? 0.42 : 0.2; lane.layer = 27; } else lane.alpha = 0;
    const quiet = d.still > 0.5 && d.foes.filter((f) => f.k === 'snake' && live(f) && !seen(d, f) && Math.hypot(f.x - d.x, f.y - d.y) < 4.5).sort((a, b) => Math.hypot(a.x - d.x, a.y - d.y) - Math.hypot(b.x - d.x, b.y - d.y))[0]; if (quiet) { const [a, b] = at(quiet.x, quiet.y); arc.x = x; arc.y = y + 30; arc.angle = (Math.atan2(b - y, a - x) * 180) / Math.PI; arc.alpha = 0.55 + 0.35 * Math.sin(s.now * 6); if (once2('hiss')) hear(ctx, 'hiss', { volume: 0.5 }); } else arc.alpha = 0;
    for (const [c, q] of clods) if (!d.clods.includes(c as never)) { q.forEach((a) => a.kill()); clods.delete(c); } for (const c of d.clods) { let q = clods.get(c); if (!q) { q = [s.pic('clod', 0, 0, 31), s.pic('mark', ...at(c.tx, c.ty), 3, { w: 88 })]; clods.set(c, q); } const [a, b] = at(c.x, c.y), k = c.t / c.long; q[0].x = a; q[0].y = b + 40 + Math.sin(k * Math.PI) * 90; q[0].angle = c.t * 500; }
    // The tips tell
    const gust = gusty(d), under = d.foes.filter((f) => f.st !== 'gone' && f.k !== 'snake' && f.k !== 'crow' && f.go > 0.3), show: [number, number, boolean][] = [[d.x, d.y, true]]; for (const f of d.foes) if (f.st !== 'gone' && f.k !== 'crow' && (seen(d, f) || f.st === 'dash')) show.push([f.x, f.y, false]);
    for (let i = 0; i < ALL; i++) { const r = reeds[i]; if (!r || !r.alive) continue; const c = i % W, q = Math.floor(i / W), bx = c + 0.5, by = q + 0.72; let a = Math.sin(s.now * 1.25 - c * 0.5 + q * 0.3) * 1.7; if (gust) a += Math.sin(s.now * 5.2 - c * 0.9 + q * 1.7) * 5 - 5; for (const f of under) { const l = Math.hypot(f.x - bx, f.y - q - 0.5), far = f.k === 'boar' || f.k === 'dog' ? 1.25 : 0.95; if (l < far) a += Math.sin(s.now * 21 + i) * (f.k === 'boar' ? 15 : 11) * (1.15 - l / far); } if (d.moving && Math.hypot(d.x - bx, d.y - q - 0.5) < 0.9) a += Math.sin(s.now * 14 + i) * 5;
      let see = 1; for (const [u, v, own] of show) { const e = Math.abs(u - bx), g = by - v; if (own && Math.hypot(u - bx, v - q - 0.5) < 1.35) see = Math.min(see, g > 0 ? 0.2 : 0.5); if (e < 0.95 && g > -0.1 && g < 2.05) see = Math.min(see, 0.24); } fade[i] += (see - fade[i]) * Math.min(1, dt * 9); const m = (a * Math.PI) / 180, [X0, Y0] = at(bx, by); r.angle = a; r.x = X0 + offX(i) - Math.sin(m) * FOOT; r.y = Y0 + offY(i) + Math.cos(m) * FOOT; r.alpha = fade[i]; }
    // The band
    hearts.forEach((a, i) => { const on = i < d.hearts; a.setImage(look(ctx, on ? 'heart' : 'heart-off')); }); const cutN = cutSo(d); pin.x += (X(cutN) - pin.x) * Math.min(1, dt * 8); const words = cutN < plot.need ? s.say('needMore', plot.need - cutN) : cutN > limit ? s.say('tooMuch', cutN - limit) : plot.need ? s.say('margin', limit - cutN) : s.say('marginFree', limit - cutN); if (words !== lastWords) { lastWords = words; count.setText(words); } const wait = d.mode === 'calm' || d.mode === 'dusk', sec = String(Math.max(0, Math.ceil(d.t))); if (wait !== sunOn) { sunOn = wait; sun.show(wait); } if (wait && sec !== secWas) { secWas = sec; sun.set(sec); } roster();
  }); let lastWords = '', sunOn = true, secWas = ''; const did = new Set<string>(), once2 = (k: string): boolean => (did.has(k) ? false : (did.add(k), true));
}

/** The evening: the shape that was cut, seen from above, and what it means. */
function evening(s: Stage, saved: Saved, e: { n: number; mode: Day['mode']; stand: number; pattern: string; pay: number; first: boolean; from: Day['from'] }): void {
  const { ctx } = s, L = s.lang, won = e.mode === 'won', P = FIELDS[e.n], home = (): void => { ctx.goto(saved.done >= 10 && e.first && won ? 'end' : 'village'); }; hear(ctx, won ? 'won' : 'lost'); s.open({ w: 1080, h: 600, back: home });
  const m = mapPic(s, e.pattern, -262, 20, 460, 44); void s.run(0.7, (k) => { m.scaleX = m.scaleY = 0.86 + 0.14 * k; m.alpha = Math.min(1, k * 2); }, out); s.text(`${s.say('field', e.n + 1)}${L === 0 ? ' · ' : '　'}${P[0][L]}`, -262, 206, 30, { layer: 44, fit: 460 }); const cut = ALL - e.stand; s.text(`${s.say('cutWas', cut)}${L === 0 ? ' · ' : '　'}${s.say('keptWas', e.stand)}`, -262, -166, 27, { layer: 44, fit: 460 });
  const X = 256, head = s.say(won ? 'won' : e.mode === 'less' ? 'less' : e.mode === 'over' ? 'over' : 'beaten'); s.sign(fold(head, 46, 480), X, 176, 46, { layer: 44, color: won ? C.dark : C.red, fit: 500 });
  if (won) { s.text(fold(P[3][L], 29, 440), X, 48, 29, { layer: 44, fit: 460 }); if (e.pay) { s.pic('coin', X - 86, -72, 44, { w: 60 }); const t = s.sign('0', X + 10, -72, 60, { layer: 44 }); void s.run(0.9, (k) => { t.setText(` ${Math.round(e.pay * k)} `); }, out).then(() => hear(ctx, 'coin')); s.text(s.say('spare', e.stand - PLOTKEEP(e.n)), X, -130, 26, { layer: 44, fit: 460 }); } else s.text(s.say('old'), X, -80, 27, { layer: 44, fit: 460 }); }
  else { const why = e.mode === 'less' ? s.say('lessT', NEED(e.n) - cut) : e.mode === 'over' ? s.say('overT', e.stand, PLOTKEEP(e.n)) : e.from ? s.say(e.from.open ? 'hitOpen' : 'hitReeds', KINDNAMES[e.from.k][L]) : ''; s.text(fold(why, 30, 440), X, 52, 30, { layer: 44, fit: 460 }); if (e.from && e.mode === 'down') s.pic(e.from.k + '-2', X, -40, 44, { w: 120 }); if (e.first) { const t = s.say(saved.back >= 3 ? 'plusMax' : 'plus'), w = Math.min(400, wide(t) * 27); s.pic('heart', X + 20 - w / 2 - 32, -122, 44, { w: 40 }); s.text(t, X + 20, -122, 27, { layer: 44, fit: 400 }); } }
  if (won) s.button({ x: X, y: -212, w: 380, h: 92, label: s.say(saved.done >= 10 && e.first ? 'rain' : 'toVillage'), id: 'go', size: 38, go: home }); else { s.button({ x: X - 118, y: -212, w: 226, h: 92, label: s.say('once'), id: 'go', size: 34, go: () => { begin(saved, e.n); store(ctx, saved); ctx.goto('field'); } }); s.button({ x: X + 122, y: -212, w: 226, h: 92, label: s.say('toVillage'), kind: 'quiet', id: 'home', size: 30, go: home }); } s.focus('go');
}
const PLOTKEEP = (n: number): number => PLOTS[n].keep, NEED = (n: number): number => PLOTS[n].need;
