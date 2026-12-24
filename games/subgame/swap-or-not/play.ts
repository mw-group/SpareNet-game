// Swap or Not, one day at the dryer: pairs come down, one press swaps them, equal socks roll up.
import type { Actor, Ctx } from '../../../engine/api/core';
import { CREAM, INK, TOMATO } from './art';
import { clamp, easeBack, easeOut, L, mix, Panel, Stage } from './kit';
import { KINDS, showHelp } from './pieces';
import { drawers, key, load, morning, now, pass, store } from './progress';
import { Day, DAYS, gap, need, order, pairs, pity, replay, type Fall } from './rules';
import { hear, music, tone } from './sounds';
import { CIRCUS, DAY, GUEST, KEEPER, SEASON, TIP } from './words';

const X = [-165, 165], FLOOR = -579, STEP = 54, HIGHEST = 168, WHITE = '#ffffff';
export interface Start { season: number; day: number; quick?: boolean }

export function playScene(ctx: Ctx, data?: Start): void {
  const s = new Stage(ctx), p = load(ctx), next = now(p), season = data?.season ?? next?.season ?? 0, n = data?.day ?? next?.day ?? 0, kinds = KINDS[season];
  const m = morning(p, season, n), [left, right] = drawers(m), stock = pairs(season, n), want = need(season, n, m.tries), d = new Day(stock, left, right), again = p.day[season] !== n, teach = season === 0 && n === 0 && !again && m.tries === 0;
  const sock = (k: number): string => s.art.need('sock-' + kinds[k]);
  let running = false, ended = false;
  music(ctx, 'drum'); s.pic('bg-' + season, 0, 0, L.back);

  // ── The drum: what comes next tumbles in it ──
  s.pic('drum', -95, 395, L.drum); s.pic('glass', -95, 395, L.drum + 4);
  const tumble = [0, 1, 2, 3, 4, 5].map((i) => s.pic('bud-' + kinds[stock[(i * 3) % stock.length][i % 2]], 0, 0, L.drum + 1 + (i % 2), 0.95)); let turn = 0, speed = 0;
  const bang = s.pic('bang', 74, 262, L.mark, 0.5), chain = s.sign(74, 262, '', 64, WHITE, L.mark + 1, INK); bang.visible = false;

  // ── Above ──
  s.button(-302, 648, 92, 72, '', 'dark', L.hud, 'pause', () => pause(), 'i-pause');
  s.sheet(-46, 648, 366, 66, L.hud); s.sheet(268, 648, 164, 66, L.hud); s.pic('i-clock', 220, 648, L.hud + 1, 0.95);
  const score = s.sign(-130, 648, '', 44, INK, L.hud + 1), rest = s.sign(294, 648, '', 42, INK, L.hud + 1);
  ctx.world.spawn({ x: 42, y: 648, layer: L.hud + 1, shape: { kind: 'rect', width: 164, height: 28, color: INK, radius: 6 } });
  let fill: Actor | null = null, shown = m.shelf;
  const tally = (): void => { score.setText(`${shown} / ${want}`); const k = Math.max(0, 154 * Math.min(1, shown / want)); fill?.kill(); fill = k > 1 ? ctx.world.spawn({ x: 42 - 77 + k / 2, y: 648, layer: L.hud + 2, shape: { kind: 'rect', width: k, height: 18, color: shown >= want ? '#3aa884' : '#f8bb3d', radius: 3 } }) : null; };
  tally();

  // ── What comes next ──
  let list: Actor[] = [];
  const queue = (): void => {
    for (const a of list) a.kill(); list = []; rest.setText(String(stock.length - d.at));
    for (let i = 0; i < 3; i++) { const q = stock[d.at + 1 + i]; if (!q) break; const y = 298 + i * 110; q.forEach((k, j) => list.push(s.pic('bud-' + kinds[k], 246 + (j ? 38 : -38), y, L.water + 1, i ? 0.8 : 0.9))); }
  };

  // ── The drawers ──
  interface Lying { a: Actor; k: number; hop: number }
  const stack: Lying[][] = [left, right].map((l, e) => l.map((k, i) => ({ a: tagged(s, sock(k), X[e], FLOOR + i * STEP, L.stack + i, ['s' + e]), k: k, hop: 0 })));
  const warn = X.map((x) => { const a = ctx.world.spawn({ x: x, y: -384, layer: L.stack - 1, shape: { kind: 'rect', width: 288, height: 432, color: TOMATO, radius: 10 } }); a.alpha = 0; return a; });
  const topY = (e: number): number => FLOOR + d.drawers[e].length * STEP;
  let shut: Actor[] = [];

  // ── The pair on its way ──
  let a: Actor | null = null, b: Actor | null = null, t = 0, dur = 1, swap = false, cross = 0, glance = 0, eyes: Actor[] = [], ready = 0;
  const bring = (): void => {
    if (d.over) { a = b = null; rest.setText('0'); void s.wait(0.9).then(finish); return; }
    const [l, r] = stock[d.at]; a = tagged(s, sock(l), X[0], HIGHEST, L.fall + 1, ['fall', 'n' + d.at]); b = tagged(s, sock(r), X[1], HIGHEST, L.fall, ['fall']);
    t = 0; dur = gap(n, d.at, stock.length); swap = false; cross = 0; glance = 0; queue();
  };
  const press = (): void => {
    if (!a || d.jam) return; const [l, r] = stock[d.at];
    if (l === r) { if (!eyes.length) { eyes = [s.pic('eyes', 0, 0, L.fall + 3), s.pic('eyes', 0, 0, L.fall + 3)]; eyes[1].scaleX = -1; hear(ctx, 'nope', { volume: 0.25, rate: 1.5 }); } glance = 0.5; return; }
    swap = !swap; hear(ctx, 'swap', { volume: 0.5, rate: swap ? 1.1 : 0.95 });
  };
  const float = (text: string, x: number, y: number, color = CREAM, size = 44): void => { const f = s.fold(text, size, 400), q = s.sign(x, y, f, Math.min(size, 620 / Math.max(...f.split('\n').map((l) => s.wide(l)))), color, L.held + 2, INK); void s.run(1, (k) => { q.y = y + 40 * easeOut(k); q.scaleX = q.scaleY = k < 0.2 ? easeBack(k / 0.2) : 1; q.alpha = Math.min(1, 4 * (1 - k)); }).then(() => q.kill()); };
  const puff = (x: number, y: number, c: number): void => { s.fx.burst({ image: s.art.need('puff'), count: c, speed: [120, 330], life: [0.2, 0.5], size: [34, 8], alpha: [1, 0] }, x, y); };
  let doubled = false, two = 0, creaked = false;

  const landed = (f: Fall | null, l: Actor, r: Actor, kl: number, kr: number): void => {
    if (!f) { [l, r].forEach((q, e) => { const x = q.x, y = q.y; hear(ctx, 'land1', { volume: 0.3, rate: 0.8 }); void s.run(0.6, (k) => { q.x = x + (e ? 1 : -1) * 210 * k; q.y = y + 240 * k * (0.7 - k) * 2; q.angle = (e ? -1 : 1) * 140 * k; q.alpha = 1 - k * k; }).then(() => q.kill()); }); if (!d.jam) { for (const q of shut) { const y = q.y; void s.run(0.3, (k) => { q.y = y + 60 * k; q.alpha = 1 - k; }).then(() => q.kill()); } shut = []; } return; }
    [l, r].forEach((q, e) => {
      const st = stack[e], k0 = e ? kr : kl;
      if (f.roll[e]) {
        const old = st.pop(), y = FLOOR + st.length * STEP + 20; old?.a.kill(); q.kill(); puff(X[e], y, 8);
        const o = s.pic('roll-' + kinds[k0], X[e], y, L.mark + 2, 0.4); void s.run(0.16, (k) => { o.scaleX = o.scaleY = mix(0.4, 1.35, easeBack(k)); }).then(() => s.run(0.42, (k) => { o.x = mix(X[e], -46, k); o.y = mix(y, 640, k * k * 0.6 + k * 0.4); o.scaleX = o.scaleY = mix(1.35, 0.55, k); o.angle = 260 * k; })).then(() => { o.kill(); shown = Math.min(m.shelf + d.folded, shown + f.worth); tally(); score.scaleX = score.scaleY = 1.18; void s.run(0.15, (k) => { score.scaleX = score.scaleY = 1.18 - 0.18 * k; }); });
        const w = s.sign(X[e] + (e ? -1 : 1) * 96, y + 26, '+' + f.worth, f.worth > 1 ? 76 : 60, f.worth > 1 ? '#ffe14d' : WHITE, L.mark + 3, INK); void s.run(0.7, (k) => { w.y = y + 26 + 50 * easeOut(k); w.alpha = Math.min(1, 3 * (1 - k)); }).then(() => w.kill());
        hear(ctx, 'roll', { volume: 0.75, rate: 1 + 0.02 * f.run }); tone(ctx, f.run, 0.6, e && f.roll[0] ? 4 : 0);
      } else { q.x = X[e]; q.layer = L.stack + st.length; st.push({ a: q, k: k0, hop: 0 }); const o = q; void s.run(0.16, (k) => { if (o.alive) { o.scaleY = 1 - 0.22 * Math.sin(k * Math.PI); o.scaleX = 1 + 0.07 * Math.sin(k * Math.PI); } }); }
    });
    if (!f.roll[0] || !f.roll[1]) hear(ctx, 'land' + (1 + d.at % 3), { volume: 0.45 });
    if (f.roll[0] && f.roll[1] && two++ < 4) float(s.say('two'), 0, 40);
    if (f.run >= 3 && !doubled) { doubled = true; if (n < 4 && !again) float(s.say('double'), 0, 110, '#ffe14d', 40); }
    if (f.run > 1) { bang.visible = true; chain.setText(String(f.run)); const z = Math.min(0.78, 0.44 + f.run * 0.03); void s.run(0.22, (k) => { const q = easeBack(k); bang.scaleX = bang.scaleY = z * q; chain.scaleX = chain.scaleY = (0.8 + Math.min(0.5, f.run * 0.04)) * q; }); } else if (!f.run) { bang.visible = false; chain.setText(''); }
    if (f.broke >= 0) {
      const e = f.broke, out = stack[e].splice(0, 5); hear(ctx, 'crash', { volume: 0.9 }); float(s.say('broke'), 0, 40, '#ff9db2', 52); puff(X[e], -560, 14); ctx.platform.event('drawer_broke', { pair: d.at });
      out.forEach((q, i) => { q.a.layer = L.mark; const x = q.a.x, y = q.a.y, u = (i - 2) * 62; void s.run(0.9, (k) => { q.a.x = x + u * k; q.a.y = y + 120 * k - 620 * k * k; q.a.angle = (i % 2 ? 1 : -1) * 90 * k; }).then(() => q.a.kill()); });
      stack[e].forEach((q, i) => { q.a.layer = L.stack + i; });
      shut = X.map((x) => s.pic('shut', x, -120, L.mark + 1, 0.92)); shut.forEach((q) => { void s.run(0.25, (k) => { q.scaleX = q.scaleY = 0.92 * easeBack(k); }); });
    } else if (d.drawers.some((q) => q.length > 6)) { hear(ctx, 'creak', { volume: 0.4, rate: 0.9 + 0.1 * (d.at % 3) }); if (!creaked) { creaked = true; float(s.say('creak'), 0, 40, CREAM, 40); } }
  };

  // ── What is said at the bottom ──
  let strip: Actor[] = [], said = '';
  const say = (text: string): void => { if (text === said) return; said = text; for (const q of strip) q.kill(); strip = []; if (!text) return; const z = Math.min(34, 640 / s.wide(text)); strip.push(s.sheet(0, -652, 690, 66, L.hud, '#ffe14d'), s.text(0, -652, text, z, INK, L.hud + 1)); };
  const hand = s.pic('hand', 0, 0, L.held, 1.25); hand.visible = false; let shy = 0, taught = false;

  s.each((dt) => {
    dt = Math.min(dt, 0.1);
    speed += ((running && !ended ? 1 : 0.12) - speed) * Math.min(1, dt * 2); turn += dt * speed * (2 + d.at / stock.length * 1.6);
    tumble.forEach((q, i) => { const w = turn + i * 1.05, u = w % (Math.PI * 2), r = u < 2.2 ? 88 : u < 4 ? 88 - 60 * Math.sin((u - 2.2) / 1.8 * Math.PI) : 88; q.x = -95 - Math.cos(w) * r; q.y = 395 + Math.sin(w - 1.2) * r; q.angle = w * 57; });
    for (let e = 0; e < 2; e++) {
      const high = d.drawers[e].length; warn[e].alpha += ((high > 6 ? 0.14 + 0.1 * (high - 6) : 0) - warn[e].alpha) * Math.min(1, dt * 6);
      stack[e].forEach((q, i) => { q.hop = Math.max(0, q.hop - dt * 3); const y = FLOOR + i * STEP + Math.sin(q.hop * Math.PI) * 12; q.a.y += (y - q.a.y) * Math.min(1, dt * 14); q.a.x = X[e]; });
    }
    if (!running || s.covered || ended) return;
    if (ready > 0) { ready -= dt; if (ready <= 0) bring(); return; }
    if (!a || !b) return;
    const q = ctx.input.pointer; if (ctx.input.pressed('ok') || q.pressed && q.y < 600) press();
    const [kl, kr] = stock[d.at], tops = d.drawers.map((l) => l[l.length - 1]), good = (u: number, v: number): number => +(tops[0] === u) + +(tops[1] === v);
    // The first pair that must be swapped waits until it is.
    const wait = teach && !taught && good(kr, kl) > good(kl, kr); hand.visible = false;
    if (wait && t / dur > 0.42 && !swap) { t = dur * 0.42; say(s.say(ctx.input.device === 'touch' ? 'tap' : 'tapKeys')); const u = ctx.time.now % 1; hand.visible = true; hand.angle = 90; hand.x = 6; hand.y = -40 + (u < 0.5 ? 18 * Math.sin(u * Math.PI * 2) : 0); } else t += dt;
    if (wait && swap && t / dur > 0.45) { taught = true; say(''); }
    if (shy > 0) { shy -= dt; if (shy <= 0) say(''); }
    if (m.tries >= 3 && !again) { hand.visible = true; hand.angle = 0; hand.scaleX = hand.scaleY = 0.9; hand.x = 112 + 5 * Math.sin(ctx.time.now * 3); hand.y = 408; }
    cross += clamp((swap ? 1 : 0) - cross, -dt * 9, dt * 9);
    const f = Math.min(1, t / dur), g = f < 0.4 ? 0.14 * (f / 0.4) : 0.14 + 0.86 * Math.pow((f - 0.4) / 0.6, 1.7), arc = Math.sin(cross * Math.PI) * 44, low = d.jam ? [-90, -90] : [topY(0), topY(1)];
    a.x = mix(X[0], X[1], cross); b.x = mix(X[1], X[0], cross); a.y = mix(HIGHEST, mix(low[0], low[1], cross), g) + arc; b.y = mix(HIGHEST, mix(low[1], low[0], cross), g) - arc; a.angle = -arc * 0.3; b.angle = arc * 0.3;
    glance = Math.max(0, glance - dt); if (glance > 0) { a.angle = -7; b.angle = 7; }
    eyes.forEach((o, i) => { const v = i ? b : a; if (v) { o.x = v.x + (i ? -40 : 40); o.y = v.y + 14; } }); if (!glance && eyes.length) { for (const o of eyes) o.kill(); eyes = []; }
    // The sock whose twin hangs above it looks up.
    if (!d.jam) [swap ? kr : kl, swap ? kl : kr].forEach((k, e) => { const top = stack[e][stack[e].length - 1]; if (top && top.k === k && f > 0.15 && f < 0.75 && top.hop <= 0) top.hop = 1; });
    if (f >= 1) { const l = swap ? b : a, r = swap ? a : b; for (const o of eyes) o.kill(); eyes = []; l.angle = r.angle = 0; const e = d.land(swap); landed(e, l, r, swap ? kr : kl, swap ? kl : kr); bring(); }
  });

  // ── Morning ──
  const open = (): void => { running = true; ready = 0.9; hear(ctx, 'open', { volume: 0.6 }); ctx.platform.event('level_start', { season: season + 1, day: n + 1, tries: m.tries }); };
  queue();
  const who = 'who-' + (n + 1), facts = [m.shelf ? s.say('shelf', m.shelf) : '', m.tries >= 3 && m.left.length + m.right.length ? s.say('emptied') : left.length + right.length ? s.say('still') : ''].filter((q) => q);
  if (data?.quick) { say(m.tries === 3 ? s.say('emptied') : m.tries > 3 ? s.say('look') : s.say('same')); shy = 3.4; open(); }
  else {
    const q = new Panel(s, 660, 800, '', 250), y = 250; s.first = 'go';
    q.add(s.pic(who, -200, y + 226, L.panel + 2, 0.98)); const words = s.fold(s.pick(GUEST[n][season ? 1 : 0]), 32, 320); q.add(s.speech(376, 178, -120, L.panel + 1, 112, y + 246)); q.text(112, y + 268, words, 32);
    const name = `${s.pick(SEASON[season])}  ${s.say('day', n + 1)}  ${s.pick(DAY[n])}`; q.add(s.sheet(0, y + 48, 610, 66, L.panel + 1, TOMATO), s.sign(0, y + 48, name, Math.min(38, 560 / s.wide(name)), CREAM, L.panel + 2, INK));
    q.add(s.sign(0, y - 36, s.say('order', want), Math.min(56, 580 / s.wide(s.say('order', want))), INK, L.panel + 1)); facts.forEach((f, i) => q.text(0, y - 98 - i * 42, f, Math.min(30, 580 / s.wide(f))));
    const tip = again || season ? s.pick(KEEPER[n % 3]) : s.pick(TIP[n]), f = s.fold(tip, 30, 500); q.add(s.sheet(0, y - 222, 600, 92, L.panel + 1, '#ffe28a'), s.pic('star', -262, y - 222, L.panel + 2)); q.text(20, y - 222, f, 30);
    q.button(0, y - 334, 460, 104, s.say('go'), 'red', 'go', () => { q.close(); open(); });
  }

  // ── Evening ──
  const finish = (): void => {
    if (ended) return; ended = true; const total = m.shelf + d.folded, ok = total >= want, was = p.best[key(season, n)]?.[0] ?? 0, z = pity(stock, left, right, d.swaps);
    let gold = false, shelf = 0; const first = ok && !again, lastDay = first && n === DAYS - 1;
    if (ok) { const r = pass(p, season, n, d.folded, d.best, order(season, n), want, d.drawers[0], d.drawers[1]); gold = r.gold; shelf = r.shelf; } else if (!again) p.morning[key(season, n)] = { ...m, tries: m.tries + 1 };
    p.rope = Math.max(p.rope, d.best); store(ctx, p); hear(ctx, ok ? gold ? 'gold' : 'win' : 'sigh'); if (ok) for (let i = 0; i < 3; i++) s.fx.burst({ image: s.art.need('star'), count: 8, speed: [150, 460], life: [0.5, 1.1], size: [46, 10], gravity: -500, alpha: [1, 0] }, (i - 1) * 200, 420);
    ctx.platform.event(ok ? 'level_end' : 'level_fail', { season: season + 1, day: n + 1, folded: d.folded, run: d.best, broken: d.broken });
    const y = 0, q = new Panel(s, 670, 1120, ok ? s.say('passed') : s.say('short', want - total), y);
    q.add(s.pic(ok ? who + '-glad' : 'who-0-sorry', -205, y + 320, L.panel + 2, 0.95)); const line = s.pick(ok ? n === 12 ? CIRCUS : KEEPER[(n + 2) % 3] : KEEPER[(m.tries + 1) % 3]); q.add(s.speech(370, 170, -120, L.panel + 1, 116, y + 336)); q.text(116, y + 358, s.fold(line, 31, 316), 31);
    const rows = [s.say('folded', d.folded), s.say('run', d.best), again ? was ? s.say('was', was) : '' : ok ? s.say('kept', shelf) : ''].filter((r) => r);
    q.add(s.sheet(0, y + 128, 610, 162, L.panel + 1, '#cfeef0')); rows.forEach((r, i) => q.text(0, y + 128 + (rows.length - 1) * 24 - i * 48, r, Math.min(34, 560 / s.wide(r))));
    // The one choice that cost most, as it stood.
    q.add(s.sheet(0, y - 122, 610, 300, L.panel + 1, '#ffffff'));
    if (z.at < 0) { q.add(s.pic('star', 0, y - 90, L.panel + 2, 2)); q.text(0, y - 190, s.say('clean'), Math.min(34, 560 / s.wide(s.say('clean')))); }
    else {
      const yes = !d.swaps[z.at], at = replay(stock, left, right, d.swaps.slice(0, z.at)), head = s.say(yes ? 'pity' : 'pityNot'), pair = yes ? [stock[z.at][1], stock[z.at][0]] : stock[z.at];
      q.text(0, y - 8, head, Math.min(33, 560 / s.wide(head)), 'center', '#b8261f'); q.text(0, y - 48, s.say('pityAt', z.at + 1), 26);
      pair.forEach((k, e) => { const x = e ? 158 : -158; q.add(s.pic('sock-' + kinds[k], x, y - 94, L.panel + 2, 0.78)); at.drawers[e].slice(-2).reverse().forEach((c, i) => { const o = s.pic('sock-' + kinds[c], x, y - 176 - i * 40, L.panel + 2 - i * 0.1, 0.72); o.alpha = i ? 0.55 : 1; q.add(o); }); });
      if (yes) q.add(s.pic('swap', 0, y - 96, L.panel + 2, 0.72)); q.add(s.pic('bang', 0, y - 190, L.panel + 3, 0.44), s.sign(0, y - 190, '+' + z.more, 46, WHITE, L.panel + 4, INK));
    }
    if (gold) q.text(0, y - 296, s.say('gold'), Math.min(30, 600 / s.wide(s.say('gold'))), 'center', '#b8261f'); else if (!ok && !again) { const f = m.tries + 1 === 3 && m.left.length + m.right.length ? s.say('emptied') : s.say('same'); q.text(0, y - 296, f, Math.min(30, 600 / s.wide(f))); }
    const retry = (): void => ctx.goto('play', { season: season, day: n, quick: true }); s.first = first ? 'next' : 'again';
    if (first) q.button(0, y - 372, 520, 104, s.say('next'), 'red', 'next', () => { if (lastDay) { p.ended[season] = true; store(ctx, p); ctx.goto('end', { season: season }); } else ctx.goto('play', { season: season, day: n + 1 }); }); else q.button(0, y - 372, 520, 104, s.say('again'), 'red', 'again', retry);
    if (first) { q.button(-140, y - 486, 270, 88, s.say('back'), 'dark', 'calendar', () => ctx.goto('calendar', { season: season })); q.button(152, y - 486, 290, 88, s.say('again'), 'plain', 'again', retry); } else q.button(0, y - 486, 400, 88, s.say('leave'), 'dark', 'calendar', () => ctx.goto('calendar', { season: season }));
  };
  const pause = (): void => {
    if (ended || s.covered) return; ctx.platform.mayLeave(true);
    const q = new Panel(s, 580, 700, s.say('pause')), shutUp = (): void => { q.close(); ctx.platform.mayLeave(false); }; s.first = 'resume';
    ([['resume', 'red', shutUp], ['restart', 'lamp', () => { shutUp(); ctx.goto('play', { season: season, day: n, quick: true }); }], ['help', 'green', () => { q.close(); showHelp(s, () => ctx.platform.mayLeave(false)); }], ['leave', 'dark', () => { shutUp(); ctx.goto('calendar', { season: season }); }]] as [string, string, () => void][]).forEach(([k, c, fn], i) => q.button(0, 150 - i * 122, 470, 100, s.say(k), c, k, fn));
  };
}
const tagged = (s: Stage, image: string, x: number, y: number, layer: number, tags: string[]): Actor => s.ctx.world.spawn({ x: x, y: y, image: image, layer: layer, tags: tags });
