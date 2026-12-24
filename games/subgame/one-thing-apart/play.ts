// One Thing Apart, a parade in the making: the square below, the street above, pieces of a line that are joined and parted.

import type { Actor, Ctx } from '../../../engine/api/core';
import { CORAL, NAVY } from './art';
import { clamp, L, Panel, Stage } from './kit';
import { march } from './march';
import { Figure } from './men';
import { PARADES, paradeOf, pay } from './parades';
import { showHelp } from './pieces';
import { coins, load, next, store } from './progress';
import { complete, differ, follows, friends, insert, join, tuneOf, type Chain, type Parade } from './rules';
import { hear, music } from './sounds';
import { AFTER, STREETS, TALK } from './words';

/** What the play scene is given: a parade of the town, one of a friend, or a tune of the book to be heard. */
export interface Job { parade?: number; friend?: Parade; listen?: Chain }
/** Between street and square. */
const KERB = -42, WIDE = 1300;

export function playScene(ctx: Ctx, job?: Job): void {
  const s = new Stage(ctx), save = load(ctx), friend = job?.friend, index = friend ? -1 : job?.parade ?? Math.max(0, next(save)), p = friend ?? paradeOf(index), n = p.men.length, street = friend ? 7 : index >> 2, look = friend ? n % 7 : street;
  music(ctx);
  s.pic('bg-play', 0, 0, L.back); s.pic('street-' + look, 0, 320, L.back + 1);

  // ── Who stands where in the square ──
  const cols = Math.ceil(n / 2), gap = Math.min(250, 1240 / cols), size = clamp(gap / 122, 1, 1.42), homes = p.men.map((_m, i): [number, number] => { const row = i % 2, k = i >> 1; return [(k - (cols - 1) / 2) * gap + (row ? 0.25 : -0.25) * gap, row ? -376 : -232]; });
  const men = p.men.map((m, i) => new Figure(s, m, homes[i][0], homes[i][1], size, i));
  let chains: Chain[] = [], past: string[] = [], state: 'play' | 'sheet' | 'march' = 'play', asked = 0;
  if (p.first >= 0) chains.push([p.first]);
  if (p.last >= 0) chains.push([p.last]);
  const chainOf = (m: number): number => chains.findIndex((c) => c.includes(m)), flags: Actor[] = [];

  // ── Above: pause, tools, what is going on, march ──
  s.button(-648, 340, 76, 76, '', 'dark', L.hud, 'pause', () => pause(), 'i-pause');
  s.button(-558, 340, 76, 76, '', 'blue', L.hud, 'undo', () => undo(), 'i-undo');
  s.button(-468, 340, 76, 76, '', 'teal', L.hud, 'net', () => { net = !net; strings(); talk(resting()); }, 'i-net');
  if (!friend) s.button(446, 340, 150, 76, s.say('ask'), 'sun', L.hud, 'ask', () => ask());
  let marchButton: Actor[] = [];
  s.sheet(-28, 340, 740, 72, L.hud);
  const words = s.text(-28, 341, '', 34, NAVY, L.hud + 1);
  let turn = 0;
  const talk = (text: string, back = 0): void => {
    const mine = ++turn; words.setText(text); words.scaleX = words.scaleY = Math.min(1, 700 / (s.wide(text) * 34));
    if (back) void s.wait(back).then(() => { if (mine === turn && words.alive) talk(resting()); });
  };
  const rule = p.ring ? 'ring' : p.last >= 0 ? 'both' : p.first >= 0 ? 'leads' : 'free', name = friend ? s.say('friend') : `${s.pick(STREETS[street])} ${index % 4 + 1}`;
  const whole = (): boolean => chains.length === 1 && complete(p, chains[0]);
  const resting = (): string => whole() ? s.say('ready') : chains.length === 1 && chains[0].length === n && p.ring ? s.say('ringOff') : `${name}   ${s.say(rule)}`;
  const buttons = (): void => { for (const a of marchButton) if (a.alive) a.kill(); marchButton = s.button(612, 340, 160, 84, s.say('march'), whole() ? 'red' : 'dark', L.hud, 'march', () => void go()); };

  // ── Everybody walks to where they belong ──
  let row: { x: number; y: number; m: number; pitch: number }[] = [], signs: Actor[] = []; const cuts = new Map<Actor, number>();
  const layout = (skip: Chain = []): void => {
    const list = chains.filter((c) => c !== skip).sort((a, b) => Number(b[0] === p.first && p.first >= 0) - Number(a[0] === p.first && p.first >= 0) || Number(a[a.length - 1] === p.last && p.last >= 0) - Number(b[b.length - 1] === p.last && p.last >= 0)), all = list.reduce((k, c) => k + c.length, 0);
    /** Fills one or two rows; null when a pitch is too wide. */
    const fill = (pitch: number, rows: number): Chain[][] | null => { const out: Chain[][] = [[]]; let used = 0; for (const c of list) { const w = c.length * pitch + pitch * 0.55; if (used + w > WIDE + pitch * 0.55 && used) { if (out.length === rows) return null; out.push([]); used = 0; } if (w > WIDE + pitch * 0.55) return null; out[out.length - 1].push(c); used += w; } return out; };
    let pitch = Math.floor(clamp(1240 / n, 112, 150) / 2) * 2, rows: Chain[][] | null = null;
    for (; pitch > 60 && !(rows = fill(pitch, pitch > 84 ? 1 : 2)); pitch -= 2);
    rows ??= fill(60, 3) ?? [list];
    const k = clamp(pitch / 92, 0.8, 1.42), two = rows.length > 1;
    row = [];
    rows.forEach((r, j) => {
      const w = r.reduce((q, c) => q + c.length * pitch, 0) + (r.length - 1) * pitch * 0.55, y = two ? 104 - j * 134 : 38;
      let x = -w / 2 + pitch / 2;
      // The leader's flag stands at the left edge while the line grows.
      if (all && (p.first >= 0 && r[0][0] === p.first)) x = Math.min(x, -WIDE / 2 + pitch / 2 + 20);
      r.forEach((c, i) => { if (p.last >= 0 && c[c.length - 1] === p.last && i === r.length - 1 && r.length > 1) x = Math.max(x, WIDE / 2 - c.length * pitch + pitch / 2 - 20); for (const m of c) { row.push({ x: x, y: y, m: m, pitch: pitch }); men[m].to(x, y, k); x += pitch; } x += pitch * 0.55; });
    });
    men.forEach((f, i) => { if (!row.some((q) => q.m === i) && !skip.includes(i)) f.to(homes[i][0], homes[i][1], size); });
    for (const a of signs) a.kill();
    signs = []; cuts.clear();
    for (const c of list) c.forEach((m, i) => {
      if (!i) return;
      const a = row.find((q) => q.m === c[i - 1])!, b = row.find((q) => q.m === m)!, sign = s.pic('link-' + differ(p.men[c[i - 1]], p.men[m])[0], (a.x + b.x) / 2, a.y - 10, L.link, Math.min(1.2, pitch / 90));
      sign.alpha = 0; void s.run(0.2, (q) => { if (sign.alive) sign.alpha = q; }, 0.22);
      signs.push(sign); cuts.set(sign, m);
    });
    // In a ring the two ends look for each other.
    if (p.ring && list.length === 1 && list[0].length === n) for (const [m, d] of [[list[0][0], -1], [list[0][n - 1], 1]]) { const q = row.find((z) => z.m === m)!, a = s.pic(whole() ? 'link-' + differ(p.men[list[0][n - 1]], p.men[list[0][0]])[0] : 'gap', q.x + d * pitch * 0.5, q.y - 10, L.link, Math.min(1.2, pitch / 90)); signs.push(a); }
  };
  if (p.first >= 0) flags.push(s.pic('flag-first', 0, 0, L.men));
  if (p.last >= 0) flags.push(s.pic('flag-last', 0, 0, L.men));
  s.each(() => { [p.first, p.last].filter((m) => m >= 0).forEach((m, i) => { const f = men[m], d = m === p.first ? -1 : 1, a = flags[i]; a.visible = state !== 'march'; a.x = f.x + d * 52 * f.k; a.y = f.y + 48 * f.k; a.layer = L.men + Math.round((400 - f.y) / 30) - 1; }); });

  // ── Strings: who could stand beside whom ──
  let net = false, picked: number[] = [], knots: { a: Actor; i: number; j: number }[] = [];
  const beside = (i: number, j: number): boolean => { const c = chains[chainOf(i)]; return !!c && Math.abs(c.indexOf(i) - c.indexOf(j)) === 1 && c.includes(j); };
  const strings = (): void => {
    for (const k of knots) k.a.kill();
    knots = [];
    const want = net ? p.men.map((_m, i) => i) : picked;
    for (const i of want) for (let j = 0; j < n; j++) if (friends(p, i, j) && !(want.includes(j) && j < i) && !beside(i, j)) { const a = s.pic('string', 0, 0, L.men - 1); knots.push({ a: a, i: i, j: j }); }
    men.forEach((f, i) => { const now = picked[picked.length - 1]; f.ring(i === now ? 'halo-pick' : now !== undefined && friends(p, now, i) ? 'halo' : ''); });
  };
  /** How many neighbours somebody has already. */
  const taken = (m: number): number => { const c = chains[chainOf(m)]; return c ? Number(c.indexOf(m) > 0) + Number(c.indexOf(m) < c.length - 1) : 0; };
  s.each(() => {
    for (const { a, i, j } of knots) {
      const [ax, ay] = men[i].chest, [bx, by] = men[j].chest;
      a.x = (ax + bx) / 2; a.y = (ay + by) / 2; a.angle = Math.atan2(by - ay, bx - ax) * 180 / Math.PI; a.scaleX = Math.hypot(bx - ax, by - ay) / 16; a.visible = state !== 'march';
      a.alpha = taken(i) > 1 || taken(j) > 1 ? 0.16 : net && !picked.includes(i) && !picked.includes(j) ? 0.62 : 0.95; a.scaleY = picked.includes(i) || picked.includes(j) ? 1.25 : 0.8;
    }
    for (const f of men) f.tick(ctx.time.now - before);
    before = ctx.time.now;
  });
  let before = ctx.time.now;
  const choose = (m: number): void => {
    if (m < 0) picked = []; else { picked = [...picked.filter((q) => q !== m), m].slice(-3); const k = p.men.filter((_q, j) => friends(p, m, j)).length; talk(k === 1 && !p.ring && m !== p.first && m !== p.last ? s.say('hands1') : s.say('hands', k), 4); }
    strings();
  };

  // ── Joining and parting ──
  const note = (): void => { past.push(JSON.stringify(chains)); if (past.length > 80) past.shift(); };
  const settle = (glad: number[] = []): void => {
    chains = chains.filter((c) => c.length > 1 || c[0] === p.first || c[0] === p.last || onStreet.has(c[0]));
    layout(); strings(); buttons();
    for (const m of glad) { men[m].feel('-glad', 0.8); men[m].hop = 0.28; }
    if (whole()) { hear(ctx, 'coin', { volume: 0.5 }); talk(resting()); }
  };
  /** Single musicians that were set down on the street. */
  const onStreet = new Set<number>();
  const refuse = (a: number, b: number): void => {
    for (const m of [a, b]) men[m].feel('-hmm', 1.2);
    hear(ctx, 'nope');
    const d = Math.min(differ(p.men[a], p.men[b]).length, differ(p.men[b], p.men[a]).length);
    talk(d !== 1 ? s.say('bad', d) : [a, b].some((m) => m === p.first || m === p.last) ? s.say('lead') : s.say('wedge'), 2.6);
  };
  /** Tries to bring a piece beside somebody. `x` tells which side is meant. */
  const bring = (piece: Chain, to: number, x: number): boolean => {
    const at = chainOf(to), host = at < 0 ? [to] : chains[at], i = host.indexOf(to), left = x < men[to].x;
    let made: Chain | null = null;
    const ends = (side: 'left' | 'right'): Chain | null => (side === 'left' ? i === 0 : i === host.length - 1) ? join(p, piece, host, side) : insert(p, piece, host, side === 'left' ? i - 1 : i);
    made = ends(left ? 'left' : 'right') ?? ends(left ? 'right' : 'left');
    if (!made) { const near = [piece[0], piece[piece.length - 1]].sort((a, b) => differ(p.men[a], p.men[to]).length - differ(p.men[b], p.men[to]).length)[0]; refuse(near, to); return false; }
    note();
    chains = [...chains.filter((c) => c !== host && c !== piece), made];
    for (const m of made) onStreet.delete(m);
    const a = piece.find((m) => beside(m, to)) ?? piece[0], k = beside(a, to) ? differ(...(made.indexOf(a) < made.indexOf(to) ? [p.men[a], p.men[to]] : [p.men[to], p.men[a]]) as [Parade['men'][0], Parade['men'][0]])[0] : -1;
    hear(ctx, 'put', { rate: 1 + made.length * 0.02 });
    // Each says the word that differs, with their own voice.
    ctx.audio.play(['n-drum', 'n-flute', 'n-squeeze'][p.men[a].look[2]], { rate: 1.26, volume: 0.28 });
    picked = []; if (k >= 0) talk(s.say('good' + k), 1.8);
    settle([a, to]);
    return true;
  };
  /** Takes somebody or a whole piece out of the line, for the hand. */
  const take = (m: number): Chain => {
    const at = chainOf(m); if (at < 0) return [m];
    const c = chains[at], i = c.indexOf(m);
    if (c.length > 1 && (i === 0 || i === c.length - 1) && m !== p.first && m !== p.last) return [m];
    return c;
  };
  const part = (m: number): void => {
    const c = chains[chainOf(m)], i = c?.indexOf(m) ?? 0;
    if (!c || i < 1) return;
    note(); hear(ctx, 'cut'); chains = [...chains.filter((q) => q !== c), c.slice(0, i), c.slice(i)]; for (const q of [c.slice(0, i), c.slice(i)]) if (q.length === 1) onStreet.add(q[0]);
    picked = []; settle(); talk(resting());
  };
  const undo = (): void => { if (state !== 'play' || hold) return; const q = past.pop(); if (!q) { hear(ctx, 'nope'); return; } hear(ctx, 'lift'); onStreet.clear(); chains = JSON.parse(q) as Chain[]; for (const c of chains) if (c.length === 1) onStreet.add(c[0]); picked = []; settle(); talk(resting()); };

  // ── The hand ──
  let hold: { m: number; piece: Chain; x: number; y: number; dx: number; dy: number; moved: boolean; from: string } | null = null, over = -1, cursor = p.first >= 0 ? p.first : 0;
  const under = (x: number, y: number, but: Chain = []): number => { let best = -1, least = Infinity; men.forEach((f, i) => { const room = Math.min(62, Math.max(33, (row.find((q) => q.m === i)?.pitch ?? 110) / 2)); if (!but.includes(i) && f.hit(x, y, room)) { const d = Math.abs(x - f.x) + Math.abs(y - f.y - 60 * f.k) * 0.4; if (d < least) { least = d; best = i; } } }); return best; };
  /** Whom a carried piece would join: a little more generous than a touch. */
  const goal = (x: number, y: number, but: Chain): number => { let best = -1, least = 150; men.forEach((f, i) => { if (but.includes(i)) return; const d = Math.hypot(x - f.x, (y - f.y - 60 * f.k) * 0.8); if (d < least) { least = d; best = i; } }); return best; };
  const drop = (): void => {
    const h = hold!, q = ctx.input.pointer, x = q.x + h.dx, y = q.y + h.dy + 60;
    hold = null; for (const m of h.piece) men[m].held = false;
    if (over >= 0) men[over].ring('');
    const to = goal(x, y, h.piece);
    over = -1;
    const c = chains.find((k) => k.includes(h.m)), whole = c === h.piece;
    if (to >= 0) {
      // Taken off a line first, then brought to the other: one step to undo.
      const old = chains, line = past.length;
      if (c && !whole) chains = [...chains.filter((k) => k !== c), c.filter((k) => k !== h.m)].filter((k) => k.length);
      const same = old;
      if (bring(h.piece, to, x)) { past.length = line; past.push(JSON.stringify(same)); return; }
      chains = old; layout(); return;
    }
    if (y - 60 > KERB - 30) {
      // Set down on the street by itself.
      if (!whole) { note(); if (c) chains = [...chains.filter((k) => k !== c), c.filter((k) => k !== h.m)]; onStreet.add(h.m); chains.push([h.m]); hear(ctx, 'put'); }
    } else if (c) {
      note(); hear(ctx, 'lift');
      const stay = (m: number): boolean => m === p.first || m === p.last;
      chains = chains.filter((k) => k !== c); if (!whole) chains.push(c.filter((k) => k !== h.m)); else for (const m of c) if (stay(m)) chains.push([m]);
      for (const m of h.piece) onStreet.delete(m);
    }
    settle(); if (!whole || c) talk(resting());
  };
  const teach = index === 0 && save.done[0] === undefined;
  let hand: Actor | null = null;
  if (teach) { const [a, b] = PARADES[0].sure.split(' ')[0].split('-').map(Number); hand = s.pic('hand', 0, 0, L.held + 30, 1.2); const h = hand; s.each(() => { const k = ctx.time.now * 0.42 % 1, e = clamp(k * 1.6 - 0.25, 0, 1), u = e * e * (3 - 2 * e), side = men[a].x < men[b].x ? -70 : 70; h.visible = state === 'play' && !hold && !chains.some((c) => c.length > 1); h.x = men[a].x + (men[b].x + side - men[a].x) * u + 16; h.y = men[a].y + 24 + (men[b].y - men[a].y) * u; h.alpha = Math.min(1, 7 * k, 7 * (1 - k)); }); }
  s.each(() => {
    if (state !== 'play' || s.covered) return;
    const { input } = ctx, q = input.pointer;
    if (q.pressed && q.y < 296) {
      const cut = signs.find((a) => cuts.has(a) && a.alive && Math.hypot(q.x - a.x, (q.y - a.y) * 0.9) < 26), m = under(q.x, q.y);
      if (cut) { part(cuts.get(cut)!); return; }
      if (m < 0) { if (picked.length) choose(-1); talk(resting()); return; }
      cursor = m; hold = { m: m, piece: take(m), x: q.x, y: q.y, dx: men[m].x - q.x, dy: men[m].y - q.y, moved: false, from: '' };
    }
    if (hold) {
      const h = hold;
      if (q.down) {
        if (!h.moved && Math.hypot(q.x - h.x, q.y - h.y) > 14) { h.moved = true; hear(ctx, 'lift', { volume: 0.6 }); for (const m of h.piece) men[m].held = true; if (picked.length) { picked = []; } picked = [h.m]; strings(); }
        if (h.moved) {
          const lift = input.device === 'touch' ? 34 : 0, i = h.piece.indexOf(h.m), pitch = row.find((z) => z.m === h.m)?.pitch ?? 100;
          h.dx *= 0.86; h.dy += (lift - 60 - h.dy) * 0.14;
          h.piece.forEach((m, k) => men[m].to(q.x + h.dx + (k - i) * pitch, q.y + h.dy, Math.max(0.86, men[m].tk)));
          const to = goal(q.x + h.dx, q.y + h.dy + 60, h.piece);
          if (to !== over) { over = to; strings(); if (to >= 0) men[to].ring('halo-pick'); }
        }
      } else if (h.moved) drop(); else {
        hold = null;
        const last = picked[picked.length - 1];
        // A second touch on somebody who fits brings the first one there.
        if (last !== undefined && last !== h.m && friends(p, last, h.m) && !beside(last, h.m)) {
          const c = chains.find((k) => k.includes(last)), piece = c && taken(last) < 2 && !c.includes(h.m) ? c : c ? null : [last];
          if (piece && taken(h.m) < 2) { bring(piece, h.m, followsSide(last, h.m)); return; }
        }
        hear(ctx, 'page', { volume: 0.5 }); choose(last === h.m ? -1 : h.m); if (!picked.length) talk(resting());
      }
      return;
    }
    // ── Keys: the arrows walk from one to the next ──
    if (s.dx || s.dy) {
      const f = men[cursor]; let least = Infinity, to = cursor;
      men.forEach((g, i) => { if (i === cursor) return; const u = g.tx - f.tx, v = g.ty - f.ty, on = u * s.dx + (s.dx ? 0 : v * s.dy), off = s.dx ? Math.abs(v) * 2.4 : Math.abs(u) * 0.7; if (on > 8 && on + off < least) { least = on + off; to = i; } });
      if (to !== cursor) { cursor = to; hear(ctx, 'page', { volume: 0.35 }); }
    }
    if (input.pressed('ok')) {
      const last = picked[picked.length - 1];
      if (last !== undefined && last !== cursor) { const c = chains.find((k) => k.includes(last)), piece = c && (taken(last) < 2 || c.length === n) ? c : c ? null : [last]; if (piece && !piece.includes(cursor) && friends(p, last, cursor)) { bring(piece, cursor, followsSide(last, cursor)); return; } }
      hear(ctx, 'page', { volume: 0.5 }); choose(last === cursor ? -1 : cursor);
    }
    if (input.pressed('cut')) { const c = chains[chainOf(cursor)]; if (c && c.length > 1) { const i = c.indexOf(cursor); if (i === c.length - 1 || i === 0) { note(); hear(ctx, 'cut'); chains = [...chains.filter((k) => k !== c), c.filter((k) => k !== cursor)]; if (cursor === p.first || cursor === p.last) chains.push([cursor]); settle(); talk(resting()); } else part(cursor); } }
    if (input.pressed('back')) undo();
    if (input.pressed('net')) { net = !net; strings(); talk(resting()); }
    if (input.pressed('hint') && !friend) ask();
    if (input.pressed('march')) void go();
  });
  /** On which side somebody has room for the other one. */
  const followsSide = (a: number, b: number): number => { const c = chains[chainOf(b)], i = c?.indexOf(b) ?? 0; return men[b].x + (c && i === 0 && c.length > 1 ? -9 : c && i === c.length - 1 && c.length > 1 ? 9 : follows(p, b, a) ? 9 : -9); };
  const mark = ctx.world.spawn({ x: 0, y: 0, image: s.art.need('i-point'), layer: L.held - 1, tags: ['cursor'] });
  s.each(() => { const f = men[cursor]; mark.visible = state === 'play' && ctx.input.device !== 'touch' && ctx.input.device !== undefined && !s.covered && !hold; mark.x = f.x; mark.y = f.y + 190 * f.k + 4 * Math.sin(ctx.time.now * 4); });

  // ── Asking the shopkeeper ──
  const ask = (): void => {
    if (state !== 'play' || s.covered) return;
    state = 'sheet'; s.first = 'yes';
    const q = new Panel(s, 760, 400, s.say('askTitle'));
    q.add(s.pic('keeper-' + street, -260, -6, L.panel + 1, 0.95));
    q.text(100, 26, s.fold(s.say('askText'), 32, 470), 32);
    q.button(-150, -130, 270, 88, s.say('back'), 'dark', 'ok', () => { q.close(); state = 'play'; });
    q.button(150, -130, 270, 88, s.say('ask'), 'sun', 'yes', () => { q.close(); state = 'play'; tellPair(); });
  };
  const tellPair = (): void => {
    const sure = PARADES[index].sure.split(' ').map((t) => t.split('-').map(Number)), way = PARADES[index].way.split(' ').map(Number), a = sure.filter(([i, j]) => !beside(i, j)), b = way.slice(1).map((m, i) => [way[i], m]).filter(([i, j]) => !beside(i, j)), pair = a.length ? ctx.random.pick(a) : b[0];
    if (!pair) { talk(resting()); return; }
    asked++; hear(ctx, 'buy');
    picked = [pair[0], pair[1]]; strings();
    for (const m of pair) { men[m].ring('halo-pick'); men[m].hop = 0.28; men[m].feel('-glad', 2.4); }
    talk(s.say(a.length ? 'sure' : 'maybe'), 6);
  };

  // ── Off they go ──
  const clearStage = (): void => { state = 'march'; picked = []; net = false; strings(); mark.visible = false; for (const a of signs) a.kill(); signs = []; };
  const go = async (): Promise<void> => {
    if (state !== 'play' || s.covered || hold) return;
    if (!whole()) {
      hear(ctx, 'nope');
      const out = n - chains.reduce((k, c) => k + c.length, 0);
      talk(out ? s.say('still', out) : chains.length > 1 ? s.say('pieces', chains.length) : s.say('ringOff'), 2.6);
      if (out) men.forEach((f, i) => { if (chainOf(i) < 0) f.hop = 0.28; });
      return;
    }
    const line = chains[0];
    clearStage(); for (const a of s.hud) if (a.alive) a.visible = false;
    await march(s, line.map((m) => men[m]), p.ring, street, friend ? n : index);
    if (friend) { result(false, 0); return; }
    const had = save.tunes[index] ?? [], key = tuneOf(p, line), fresh = !had.some((c) => tuneOf(p, c) === key), money = coins(save), first = save.done[index] === undefined;
    save.done[index] = Math.min(save.done[index] ?? 9, asked);
    if (fresh) save.tunes[index] = [line.slice(), ...had].slice(0, 6);
    store(ctx, save);
    ctx.platform.event('level_end', { level: index + 1, won: true, asked: asked, tunes: save.tunes[index].length });
    const all = [0, 1, 2, 3, 4, 5, 6].every((z) => [0, 1, 2, 3].filter((k) => save.done[z * 4 + k] !== undefined).length >= 3);
    if (all && !save.ended) { save.ended = true; store(ctx, save); ctx.goto('end'); return; }
    result(fresh && !first, coins(save) - money);
  };
  const result = (fresh: boolean, earned: number): void => {
    s.first = 'next';
    const q = new Panel(s, 900, 520, s.say('won'));
    if (friend) { q.button(0, -150, 420, 100, s.say('town'), 'red', 'next', () => ctx.goto('town')); q.text(0, 20, s.fold(s.pick(TALK[6][2]), 34, 760), 34); return; }
    q.add(s.pic('keeper-' + street, -310, 30, L.panel + 1, 1.12));
    q.text(110, 104, s.fold(s.pick(AFTER[street][index % 4] ?? TALK[street][2]), 34, 560), 34);
    q.add(s.pic('coin', 20, 14, L.panel + 1, 1.2), s.sign(96, 14, '+' + earned, 52, CORAL, L.panel + 1)); if (earned) hear(ctx, 'coin');
    const found = save.tunes[index].length, more = PARADES[index].tunes > found;
    q.text(110, -58, s.fold(fresh ? s.say('newTune') : more ? s.say('more') : s.say('known'), 28, 560), 28, 'center', '#4a5590');
    const to = next(save, index);
    q.button(-280, -180, 260, 96, s.say('again'), 'blue', 'again', () => ctx.goto('play', { parade: index })).button(0, -180, 260, 96, s.say('town'), 'teal', 'town', () => ctx.goto('town', { look: street }));
    q.button(280, -180, 260, 96, s.say('next'), 'red', 'next', () => { if (to < 0) ctx.goto('town', { look: street }); else begin(ctx, to); });
  };

  const pause = (): void => {
    if (state !== 'play' || s.covered) return;
    state = 'sheet'; ctx.platform.mayLeave(true); s.first = 'resume';
    const q = new Panel(s, 760, 520, s.say('paused')), done = (): void => { q.close(); state = 'play'; ctx.platform.mayLeave(false); };
    q.button(0, 90, 480, 92, s.say('resume'), 'red', 'resume', done);
    q.button(-180, -20, 330, 88, s.say('fresh'), 'blue', 'fresh', () => { done(); note(); onStreet.clear(); chains = []; for (const m of [p.first, p.last]) if (m >= 0) chains.push([m]); picked = []; settle(); talk(resting()); });
    q.button(180, -20, 330, 88, s.say('help'), 'blue', 'help', () => { q.close(); showHelp(s, () => { state = 'play'; ctx.platform.mayLeave(false); }); });
    q.button(-180, -130, 330, 88, s.say('town'), 'teal', 'town', () => ctx.goto('town', { look: friend ? 0 : street })).button(180, -130, 330, 88, s.say('toTitle'), 'dark', 'title', () => ctx.goto('title'));
  };

  if (job?.listen) { const line = job.listen; clearStage(); for (const a of s.hud) if (a.alive) a.visible = false; void march(s, line.map((m) => men[m]), p.ring, street, index).then(() => ctx.goto('book', { look: index })); return; }
  layout(); buttons();
  talk(teach ? s.say('first') : index === 11 ? s.say('petNote') : p.men.some((m) => m.then !== undefined) ? s.say('hatterNote') : resting(), teach ? 0 : 5);
  if (!friend && !teach && save.done[index] === undefined && index !== 11 && index < 26) talk(s.pick(TALK[street][index % 4 === 0 ? 0 : 1]), index % 4 < 2 ? 4.2 : 0.01);
}
export function begin(ctx: Ctx, i: number): void { ctx.platform.event('level_start', { level: i + 1 }); ctx.goto('play', { parade: i }); }
