// Big Bubble, Little Bubble, one evening at one water: the frog, the bubbles on their way, the guests on their leaves.
import type { Actor, Ctx } from '../../../engine/api/core';
import { LOW, NAVY, radius, SUN, TOP, WHITE } from './art';
import { clamp, easeBack, easeOut, L, mix, Panel, Stage } from './kit';
import { showHelp } from './pieces';
import { canBuy, load, next, pay, PHOTO, store, today } from './progress';
import { FEET, most, PLACES, recipe, step, TUBE, Water, type Bubble, type Guest, DEPTH } from './rules';
import { hear, music, tone } from './sounds';
import { GUEST, SAYS, TURTLE } from './words';

export const X = [-230, 0, 230];
const up = (y: number): number => LOW + y * (TOP - LOW) / DEPTH, MOUTH = -550;
interface Ball { a: Actor; n: Actor; size: number; beat: number; col: number }
interface Seat { g: Guest; parts: Actor[]; raft: Actor; body: Actor; wish: Actor; num: Actor; x: number; in: number; shake: number; look: number }

export function playScene(ctx: Ctx, data?: { n?: number; night?: boolean }): void {
  const s = new Stage(ctx), night = !!data?.night, n = night ? 13 : data?.n ?? 0, place = night ? null : PLACES[n], p = load(ctx), day = today();
  const w = new Water(place, p.things, night ? 7000 + day : 1000 + n), balls = new Map<number, Ball>(), seats: (Seat | null)[] = [null, null, null], teach = n === 0 && !p.done[0] && !night;
  let ended = false, hint: Actor[] = [], hintFor = -1, hints = 0, missed = 0, wait = -1, news = '';
  music(ctx, night || n === 13 || n === 11 ? 'moon' : 'lake');
  s.pic('bg-' + n, 0, 0, L.back);

  // ── Above ──
  s.button(-302, 640, 92, 84, '', 'dark', L.hud, 'pause', () => pause(), 'i-pause');
  s.sheet(-20, 640, 420, 80, L.hud); s.sheet(282, 640, 150, 80, L.hud); s.pic('gone', 246, 642, L.hud + 1, 0.95);
  const score = s.sign(night ? -20 : -120, 641, '', 44, NAVY, L.hud + 1), may = s.sign(308, 641, '', 42, NAVY, L.hud + 1);
  if (place) ctx.world.spawn({ x: 70, y: 640, layer: L.hud + 1, shape: { kind: 'rect', width: 200, height: 26, color: '#c4e2f0', radius: 13 } });
  let fill: Actor | null = null;
  const tally = (): void => { score.setText(place ? `${w.lifted} / ${place.need}` : String(w.lifted)); may.setText(String(Math.max(0, w.limit + (night ? 1 : 0) - w.drifted))); if (place) { fill?.kill(); const k = 200 * Math.min(1, w.lifted / place.need); fill = k > 0 ? ctx.world.spawn({ x: 70 - 100 + Math.max(26, k) / 2, y: 640, layer: L.hud + 2, shape: { kind: 'rect', width: Math.max(26, k), height: 26, color: k < 200 ? '#ff7f9e' : '#2fc48d', radius: 13 } }) : null; } };
  tally();

  // ── The frog ──
  const frog = s.pic('frog', X[1], MOUTH, L.frog), fins = p.things & FEET ? s.pic('fins', X[1], MOUTH - 52, L.frog - 1, 0.95) : null;
  const breath = s.pic('bub-1', 0, LOW, L.bubble + 2), count = s.sign(0, LOW, '', 40, WHITE, L.bubble + 3, NAVY); breath.visible = count.visible = false;
  const marks: Actor[] = []; if (p.things & TUBE) for (let i = 1; i <= most(p.things); i++) { const a = ctx.world.spawn({ x: 0, y: 0, layer: L.bubble + 1, shape: { kind: 'circle', radius: 7, color: WHITE } }); a.visible = false; marks.push(a); }
  const places = (dt: number): void => {
    const k = w.jump > 0 ? 1 - w.jump / w.leap : 1, x = mix(X[w.from], X[w.col], k), hop = w.jump > 0 ? Math.sin(k * Math.PI) * 90 : 0, size = w.size, now = w.blow, limit = most(p.things);
    frog.x = x; frog.y = MOUTH + hop; frog.setImage(s.art.need(w.jump > 0 ? 'frog-jump' : size ? 'frog-' + size : 'frog')); if (fins) { fins.x = x; fins.y = MOUTH - 56 + hop; fins.visible = w.jump <= 0; }
    frog.scaleY = 1 + (size || w.jump > 0 ? 0 : 0.014 * Math.sin(ctx.time.now * 2.2));
    breath.visible = count.visible = size > 0;
    if (size) {
      // It grows on without a jump; the number says what it would be if let go now.
      const first = 0.375, st = step(p.things), v = size === 1 ? 0.55 + 0.45 * Math.min(1, now / first) : size + Math.min(0.4, (now - first - (size - 2) * st) / st * 0.4), r = radius(size === limit ? size : v) + (size === limit ? 1.5 * Math.sin(ctx.time.now * 6) : 0);
      breath.setImage(s.art.need('bub-' + size)); breath.x = x; breath.y = LOW + Math.max(0, r - 52) * 0.5; breath.scaleX = breath.scaleY = r / radius(size); count.x = x; count.y = breath.y; count.setText(String(size)); count.scaleX = count.scaleY = 1 + size * 0.1;
    }
    marks.forEach((m, i) => { m.visible = size > 0; m.x = x + 92; m.y = LOW - 54 + i * 34; m.scaleX = m.scaleY = i < size ? 1.7 : 1; m.alpha = i < size ? 1 : 0.45; });
    // Bubbles on their way
    for (let c = 0; c < 3; c++) for (const b of w.cols[c]) {
      const q = balls.get(b.id); if (!q) continue; q.beat = Math.max(0, q.beat - dt * 2.2);
      const m = Math.min(8, b.size), wob = Math.sin(q.beat * Math.PI * 3) * q.beat * 0.14, k2 = radius(b.size) / radius(m);
      q.a.x = q.n.x = X[c]; q.a.y = q.n.y = up(b.y) + (b.rest > 0 ? 3 * Math.sin(ctx.time.now * 5) : 0); q.a.scaleX = k2 * (1 + wob); q.a.scaleY = k2 * (1 - wob);
    }
    // Guests
    for (const e of seats) {
      if (!e) continue;
      e.in = Math.min(1, e.in + dt * 2.6); e.shake = Math.max(0, e.shake - dt * 1.6);
      const x2 = e.x + (1 - easeOut(e.in)) * 130, bob = 4 * Math.sin(ctx.time.now * 1.5 + e.g.id), left = e.g.left / e.g.wait, look = left > 0.55 ? 0 : left > 0.3 ? 1 : left > 0.14 ? 2 : 3;
      if (look !== e.look) { e.look = look; e.raft.setImage(s.art.need('raft-' + look)); }
      e.raft.x = x2; e.raft.y = TOP + 8 + bob * 0.6; e.body.x = x2 + Math.sin(e.shake * Math.PI * 4) * 8 * e.shake; e.body.y = TOP + 66 + bob; e.wish.x = e.num.x = x2; e.wish.y = e.num.y = TOP + 196 + bob * 0.5;
      const pulse = look === 3 ? 1 + 0.07 * Math.sin(ctx.time.now * 7) : 1, size2 = 58 / radius(e.g.want) * pulse; e.wish.scaleX = e.wish.scaleY = size2; e.num.scaleX = e.num.scaleY = pulse; for (const a of e.parts) a.alpha = e.in;
    }
  };

  const float = (text: string, x: number, y: number, color = WHITE): void => { const f = s.fold(text, 34, 236), a = s.sign(x, y, f, Math.min(38, 236 / Math.max(...f.split('\n').map((l) => s.wide(l)))), color, L.mark, NAVY); void s.run(1.1, (k) => { a.y = y + 34 * easeOut(k); a.alpha = Math.min(1, 3 * (1 - k)); }).then(() => a.kill()); };
  const drops = (x: number, y: number, count: number, power: number): void => { s.fx.burst({ image: s.art.need('drop'), count: count, speed: [power * 0.4, power], life: [0.25, 0.6], size: [16, 5], gravity: -420, alpha: [1, 0] }, x, y); };

  // ── What happens in the water ──
  const show = (b: Bubble, c: number): void => { const m = Math.min(8, b.size), q = balls.get(b.id); if (q) { q.a.setImage(s.art.need('bub-' + m)); q.n.setText(String(b.size)); q.n.scaleX = q.n.scaleY = 1 + m * 0.1; q.size = b.size; q.beat = 1; return; } const a = s.pic('bub-' + m, X[c], up(0), L.bubble), t = s.sign(X[c], up(0), String(b.size), 40, WHITE, L.bubble + 1, NAVY); t.scaleX = t.scaleY = 1 + m * 0.1; balls.set(b.id, { a: a, n: t, size: b.size, beat: 0.6, col: c }); };
  const drop = (b: Bubble): void => { const q = balls.get(b.id); if (q) { q.a.kill(); q.n.kill(); balls.delete(b.id); } };
  const unhint = (): void => { for (const a of hint) if (a.alive) a.kill(); hint = []; hintFor = -1; };
  /** The old turtle draws in the sand how this size can be made. */
  const sand = (g: Guest): void => {
    unhint(); hintFor = g.id; hints++; const r = recipe(g.want, p.things, true), wide = 86 * (r.length + 1) + 60, x0 = -wide / 2 + 40;
    hint.push(s.sheet(40, -655, wide + 40, 84, L.hud), s.pic('turtle', 40 - wide / 2 - 70, -640, L.hud + 1, 0.95));
    r.forEach((q, i) => { hint.push(s.pic('bub-' + q, 40 + x0 + i * 84, -655, L.hud + 1, 34 / radius(q)), s.sign(40 + x0 + i * 84, -655, String(q), 34, WHITE, L.hud + 2, NAVY)); });
    const xe = 40 + x0 + r.length * 84 + 24; hint.push(s.sign(xe - 58, -655, '=', 38, NAVY, L.hud + 2), s.pic('bub-' + g.want, xe, -655, L.hud + 1, 36 / radius(g.want)), s.sign(xe, -655, String(g.want), 36, WHITE, L.hud + 2, NAVY));
  };
  const strip = (text: string, id: number): void => { unhint(); hintFor = id; const f = s.fold(text, 30, 620), tall = f.includes('\n'); hint.push(s.sheet(0, -652, 690, tall ? 92 : 68, L.hud), s.text(0, -652, f, 30, NAVY, L.hud + 1)); };

  const seat = (g: Guest, c: number): void => {
    const x = X[c], raft = s.pic('raft-0', x, TOP + 8, L.guest), body = s.pic('guest-' + g.kind, x, TOP + 66, L.guest + 1), wish = s.pic('bub-' + g.want, x, TOP + 196, L.guest + 2), num = s.sign(x, TOP + 196, String(g.want), 58, WHITE, L.guest + 3, NAVY);
    seats[c] = { g: g, parts: [raft, body, wish, num], raft: raft, body: body, wish: wish, num: num, x: x, in: 0, shake: 0, look: 0 }; hear(ctx, 'drop', { volume: 0.5 });
    if (g.want > most(p.things)) { if (n === 2 && !night && !p.done[2] && !hints) { hints++; strip(s.say('five'), g.id); } else if (hints < 4 && (missed === g.want || (p.lost[n] ?? 0) >= 3 && !night)) sand(g); }
  };
  const lift = (e: Seat, b: Bubble): void => {
    const { body, raft, wish, num, x } = e, big = s.pic('bub-ride', x, TOP, L.mark - 2); drop(b); body.setImage(s.art.need(`guest-${e.g.kind}-glad`)); wish.kill(); num.kill();
    const y0 = body.y, sway = x ? -Math.sign(x) * 40 : 30; void s.run(0.3, (k) => { raft.alpha = 1 - k; big.scaleX = big.scaleY = mix(radius(Math.min(8, b.size)) / 114, 0.92, easeBack(k)); big.y = mix(TOP, y0, k); }).then(() => { raft.kill(); return s.run(1.5, (k) => { const q = k * k * 0.75 + k * 0.25; big.y = body.y = y0 + 520 * q; big.x = body.x = x + sway * Math.sin(k * 2.4); }); }).then(() => { big.kill(); body.kill(); });
    body.layer = L.mark - 1;
    s.fx.burst({ image: s.art.need('spark'), count: 9, speed: [90, 260], life: [0.3, 0.8], size: [34, 8], alpha: [1, 0] }, x, TOP + 60); drops(x, TOP, 10, 260);
  };
  const push = (dt: number): void => {
    for (const e of w.step(dt)) {
      if (e.type === 'size') tone(ctx, e.size, 0.34);
      else if (e.type === 'blow') { show(e.bubble, e.col); hear(ctx, 'bubble', { volume: 0.4, rate: 1.35 - e.bubble.size * 0.09 }); if (teach && w.came < 2) unhint(); }
      else if (e.type === 'join') { const y = up(e.bubble.y); drop(e.eaten); show(e.bubble, e.col); tone(ctx, e.bubble.size, 0.75); drops(X[e.col], y, 5 + e.bubble.size, 150); }
      else if (e.type === 'come') seat(e.guest, e.col);
      else if (e.type === 'drift') { const q = seats[e.col]; seats[e.col] = null; p.row[e.guest.kind] = 0; if (e.guest.want > most(p.things)) missed = e.guest.want; hear(ctx, 'drift', { volume: 0.6 }); float(s.say('drift').replace('~', s.pick(GUEST[e.guest.kind])), X[e.col], TOP + 120); tally(); if (q) { q.wish.kill(); q.num.kill(); const dir = X[e.col] < 0 ? -1 : 1, bx = q.body.x; void s.run(1, (k) => { q.body.x = q.raft.x = bx + dir * 190 * k * k; q.body.alpha = q.raft.alpha = 1 - k * k; }).then(() => { q.body.kill(); q.raft.kill(); }); } if (hintFor === e.guest.id) unhint(); }
      else if (e.type === 'lift') { const q = seats[e.col]; seats[e.col] = null; if (q) lift(q, e.bubble); p.row[e.guest.kind]++; if (p.row[e.guest.kind] >= PHOTO && !p.photo.includes(e.guest.kind)) { p.photo.push(e.guest.kind); news = s.pick(SAYS[e.guest.kind]); photo = e.guest.kind; } if (missed === e.guest.want) missed = 0; hear(ctx, 'splash', { volume: 0.5 }); tone(ctx, e.bubble.size, 0.8); tone(ctx, Math.max(1, e.bubble.size - 4), 0.5); tally(); if (hintFor === e.guest.id) unhint(); if (e.streak > 2 && e.streak % 5 === 0) float(s.say('streak', e.streak), 0, TOP - 90, SUN); }
      else if (e.type === 'pop') { drop(e.bubble); drops(X[e.col], TOP, 9 + e.bubble.size, 230); hear(ctx, 'pop', { volume: 0.6 }); if (e.guest) { const q = seats[e.col]; if (q) q.shake = 1; float(s.say(e.bubble.size > e.guest.want ? 'big' : 'small'), X[e.col], TOP - 60); } }
      else if (e.type === 'over') wait = 1.9;
    }
  };

  // ── Hands ──
  let after = 0, held = false, finger = false;
  const hand = teach ? s.pic('hand', 0, 0, L.held, 1.15) : null; if (hand) hand.visible = false;
  s.each((dt) => {
    if (hand?.alive) hand.visible = false;
    if (s.covered) { held = false; return; }
    if (ended) { places(dt); return; }
    const q = ctx.input.pointer;
    if (q.pressed && q.y < 590) { let c = 0; for (let i = 1; i < 3; i++) if (Math.abs(q.x - X[i]) < Math.abs(q.x - X[c])) c = i; if (w.go(c)) hear(ctx, 'frog', { volume: 0.18, rate: 1.4 }); finger = true; }
    if (!q.down) finger = false;
    if (s.dx) { if (!w.go(w.col + s.dx) && w.blow >= 0) after = s.dx; }
    const on = finger || ctx.input.down('ok');
    if (on !== held) { held = on; w.press(on); }
    if (after && w.blow < 0) { w.go(w.col + after); after = 0; }
    push(Math.min(dt, 0.1));
    if (teach && w.came === 1 && hand?.alive) {
      const c = seats.findIndex((e) => e), e = seats[c];
      if (e && !w.cols[c].length) {
        const go = w.blow >= 0 && w.size >= e.g.want; if (hintFor !== (go ? -3 : -2)) { strip(s.say(go ? 'letGo' : ctx.input.device === 'keys' && !q.down ? 'firstKeys' : 'first'), go ? -3 : -2); }
        const t = ctx.time.now % 2 / 2; hand.visible = w.blow < 0; hand.x = X[c] + 44; hand.y = MOUTH + 40 - (t < 0.55 ? 14 * easeOut(clamp(t * 6, 0, 1)) : 0); hand.scaleX = hand.scaleY = t < 0.55 ? 1.05 : 1.15;
      } else if (hintFor < -1) unhint();
    }
    places(dt);
    if (wait >= 0) { wait -= dt; if (wait < 0) finish(); }
  });

  // ── The end of the evening ──
  let photo = -1;
  const finish = (): void => {
    ended = true; unhint(); const ok = night || w.lifted >= (place?.need ?? 0), full = !night && w.drifted === 0;
    let got = 0; const first = !p.done[n];
    if (night) { p.night = Math.max(p.night, w.lifted); p.today = p.day === day ? Math.max(p.today, w.lifted) : w.lifted; p.day = day; got = Math.floor(w.lifted / 4); }
    else { got = pay(n, ok); if (ok) { p.done[n] = Math.max(p.done[n] ?? 0, full ? 2 : 1); p.lost[n] = 0; } else p.lost[n] = (p.lost[n] ?? 0) + 1; }
    p.pearls += got; store(ctx, p); hear(ctx, ok ? 'win' : 'sigh');
    ctx.platform.event(ok ? 'level_end' : 'level_fail', { level: night ? 0 : n + 1, lifted: w.lifted, drifted: w.drifted, largest: w.largest });
    const panel = new Panel(s, 660, 860, night ? s.say('nightDone', w.lifted) : ok ? s.say('passed', w.lifted) : s.say('failed'), 20), y = 20;
    if (photo >= 0 || ok) panel.add(s.sheet(0, y + 196, 600, 214, L.panel + 0.5, '#7fd4f2'));
    if (photo >= 0) { panel.add(s.pic('bub-ride', -190, y + 190, L.panel + 1, 0.85), s.pic(`guest-${photo}-glad`, -190, y + 190, L.panel + 2, 0.95)); const f = s.fold(news, 32, 330); panel.text(110, y + 190, f, 32); }
    else if (ok) { [0, 1, 2].forEach((i) => { const kind = night ? [2, 7, 4][i] : [n % 9, (n + 4) % 9, (n + 7) % 9][i]; panel.add(s.pic('bub-ride', (i - 1) * 190, y + 190 + (i % 2 ? 18 : 0), L.panel + 1, 0.76), s.pic(`guest-${kind}-glad`, (i - 1) * 190, y + 190 + (i % 2 ? 18 : 0), L.panel + 2, 0.86)); }); if (full) panel.add(s.pic('crown', 0, y + 304, L.panel + 3, 1)); }
    else { panel.add(s.pic('turtle', -200, y + 190, L.panel + 1, 1.5)); const t = s.pick(TURTLE[(p.lost[n] + n) % TURTLE.length]); panel.text(100, y + 190, s.fold(t, 32, 340), 32); }
    const facts = night ? [s.say('nightBest', p.night), s.say('nightSame')] : [full ? s.say('perfect') : ok ? s.say('streak', w.best) : s.say('need', place?.need).replace('~', String(place?.guests)), s.say('largest', w.largest)];
    facts.forEach((t, i) => panel.text(0, y + 62 - i * 46, t, Math.min(32, 580 / s.wide(t)), 'center', i || !full ? NAVY : '#e23d6a'));
    panel.add(s.pic('pearl', -46, y - 58, L.panel + 1, 1.05), s.sign(40, y - 56, '+' + got, 52, NAVY, L.panel + 1));
    const to = next(p), last = !night && ok && to < 0 && !p.ended, shop = canBuy(p);
    s.first = shop && !last ? 'shop' : ok ? 'next' : 'again';
    const go = night ? s.say('again') : ok ? s.say('next') : s.say('again'), act = (): void => { if (night) ctx.goto('play', { night: true }); else if (last) ctx.goto('end'); else if (ok && to >= 0) ctx.goto('play', { n: first ? to : Math.min(13, n + 1) }); else if (ok) ctx.goto('map'); else ctx.goto('play', { n: n }); };
    panel.button(0, y - 168, 480, 112, go, 'red', ok && !night ? 'next' : 'again', act);
    const more: [string, string, () => void][] = [['map', 'dark', () => ctx.goto('map')]]; if (shop) more.unshift(['shop', 'lamp', () => ctx.goto('shop', { then: ok ? to : n })]); else if (ok && !night) more.unshift(['again', 'plain', () => ctx.goto('play', data)]);
    more.forEach(([k, c, fn], i) => panel.button(more.length < 2 ? 0 : (i - 0.5) * 300, y - 298, 280, 96, s.say(k), c, k, fn));
  };
  const pause = (): void => {
    if (ended) return;
    ctx.platform.mayLeave(true);
    const q = new Panel(s, 580, 690, s.say('pause')), shut = (): void => { q.close(); ctx.platform.mayLeave(false); };
    s.first = 'resume';
    ([['resume', 'red', shut], ['restart', 'lamp', () => { shut(); ctx.goto('play', data); }], ['help', 'green', () => { q.close(); showHelp(s, () => ctx.platform.mayLeave(false)); }], ['leave', 'dark', () => { shut(); ctx.goto('map'); }]] as [string, string, () => void][]).forEach(([k, c, fn], i) => q.button(0, 150 - i * 122, 470, 100, s.say(k), c, k, fn));
  };
  ctx.platform.event('level_start', { level: night ? 0 : n + 1, things: p.things });
}
