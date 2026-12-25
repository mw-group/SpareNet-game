// One evening: the curtain opens, he runs, you push, the house claps.
import type { Actor } from '../../../engine/api/core';
import { C } from './art';
import { fold, look, out, wide, type Stage } from './kit';
import { deckSize, dice, flat, FULL, GEARS, need, pay, PLAYS, PUSHES, Show, suggest, tonight, TOWNS, type Scenery } from './rules';
import { helpSheet, nameSheet } from './sheets';
import { claps, hear, music } from './sounds';
import { Curtain, STAR, Theatre } from './stage';
import { allFull, load, store } from './state';
import { PLAYNAMES, TOWNNAMES } from './words';

export function show(s: Stage, data: unknown): void {
  const { ctx } = s, q = (data ?? {}) as { i?: number; night?: number; deck?: string[] }, saved = load(ctx), long = (q.i ?? 0) < 0, i = q.i ?? 0, night = long ? 0 : q.night ?? saved.nights[i] ?? 0;
  const t = long ? { troubles: [], wants: [], extra: -1 } : tonight(i, night), deck = q.deck ?? (i === 0 ? ['bridge', 'ladder', 'bridge', 'ladder', 'umbrella', 'birds'] : suggest(saved.own, t, long ? 12 : deckSize(i), saved.paint, 0.4)), goal = long ? 0 : need(i, night > 0);
  const sh = new Show({ ...t, sec: long ? 5.6 : PLAYS[i].sec, deck, gears: saved.gears, paint: saved.paint, endless: long ? dice(Math.floor(Math.random() * 1e9)) : undefined }), learn = !saved.met.includes('tap');
  saved.shows++; saved.at = Math.max(0, i); store(ctx, saved); ctx.platform.event('level_start', { play: i + 1, night, long }); music(ctx, 'show', 0.36);
  const th = new Theatre(s, sh.wants[0]); th.speed = 880 / sh.sec; let phase: 'load' | 'open' | 'run' | 'wait' | 'end' = 'load';
  const know = (k: string): boolean => { if (saved.met.includes(k)) return false; saved.met.push(k); store(ctx, saved); return true; };

  // ── The script on top, the ties, the claps
  s.face('sheet', -180, 316, 520, 80, 42); const marks: Actor[] = [0, 1, 2].map((k) => s.pic('d-pit', [-392, -304, -232][k], 316, 44, { w: [78, 54, 54][k] })); const wishBack = s.face('card', -6, 316, 156, 66, 43), wish = s.pic('v-' + sh.wants[0], -46, 316, 45, { w: 62 }), actText = s.text('', -146, 317, 29, { layer: 44 }); void wishBack; s.text('+5', 28, 317, 32, { layer: 45, color: C.sky });
  const ties = Array.from({ length: sh.most }, (_, k) => s.pic('tie', -540 + (k % 2) * 56, sh.most > 2 ? 332 - Math.floor(k / 2) * 40 : 316, 44, { w: 50 })); s.face('tag', -512, 312, 124, 88, 42);
  s.face('tag', 292, 316, 400, 74, 42); s.pic('clap', 128, 317, 44, { w: 54 }); const clapText = s.text('0', 172, 318, 36, { layer: 45, color: C.chalk, align: 'left' }), goalText = s.text(long ? '' : '/ ' + goal, 482, 318, 28, { layer: 45, color: '#c9c5bc', align: 'right' }), bar = s.keep(ctx.world.spawn({ x: 310, y: 288, layer: 44, shape: { kind: 'rect', width: 340, height: 8, color: C.sky, radius: 4 } })), chainText = s.sign('', 346, 317, 34, { layer: 46, color: C.town }); void goalText;
  const rest = s.button({ x: 590, y: 316, w: 80, h: 76, icon: 'i-pause', kind: 'round', id: 'pause', layer: 59, go: () => pause() }); s.scope.back = () => pause();
  let shown = -1, clapNow = 0;
  const script = (): void => { if (shown === sh.i) return; shown = sh.i; marks.forEach((m, k) => { const kind = sh.troubles[sh.i + k]; m.visible = !!kind; if (kind) m.setImage(look(ctx, 'd-' + kind)); }); const w = sh.wants[Math.min(sh.act, sh.wants.length - 1)]; wish.setImage(look(ctx, 'v-' + w)); actText.setText(long ? String(sh.i + 1) : `${Math.min(sh.troubles.length, sh.i + 1)}/${sh.troubles.length}`); const m = marks[0]; void s.run(0.3, (k) => { m.scaleX = m.scaleY = m0 * (1.35 - 0.35 * k); }, out); }, m0 = marks[0].scaleX;
  const calm = (): void => ties.forEach((a, k) => { a.setImage(look(ctx, k < sh.calm ? 'tie' : 'tie-off')); a.angle = k < sh.calm && k === sh.calm - 1 && sh.calm < sh.most ? 14 : 0; });

  // ── One line of help at a time, and who says it
  let line: Actor[] = [], lineT = 0, lineNow = '';
  const tell = (text: string, long2 = 0, who = '', strong = false): void => { if (text === lineNow) { lineT = Math.max(lineT, long2); return; } if (lineNow && !text === false && lineT > 0.4 && who && line.length) return; lineNow = text; for (const a of line) if (a.alive) a.kill(); line = []; lineT = long2; if (!text) return; const size = 30, w = Math.min(980, Math.ceil((wide(text) * size + (who ? 150 : 70)) / 40) * 40); line = [s.face(strong ? 'main' : 'say', 30, 244, w, 60, 52), s.text(text, 30 + (who ? 36 : 0), 245, size, { layer: 53, fit: w - (who ? 130 : 40) })]; if (who) line.push(s.pic(who, 30 - w / 2 + 46, 252, 54, { w: 74 })); };
  const float = (text: string, x: number, y: number, c: string, size: number): void => { const a = s.sign(text, x, y, size, { color: c, outline: { color: C.coal, width: 7 }, layer: 50 }); void s.run(1.1, (k) => { a.y = y + 54 * k; a.alpha = k > 0.6 ? (1 - k) / 0.4 : 1; }, out).then(() => a.alive && a.kill()); };

  // ── The hand
  const n = sh.hand.length, step = n > 5 ? 163 : 178, cx = (k: number): number => -128 + (k - (n - 1) / 2) * step, CY = -248, W = step - 14, H = 178; interface Card { id: string | null; all: Actor[]; at: [number, number][]; y: number; dx: number; dy: number; bar: Actor | null; a: number }
  const cards: Card[] = Array.from({ length: n }, () => ({ id: null, all: [], at: [], y: -200, dx: 0, dy: 0, bar: null, a: 1 })); let sel = 0, touch = ctx.input.device === 'touch';
  const make = (k: number, id: string | null): void => {
    const c = cards[k]; for (const a of c.all) a.kill(); c.bar?.kill(); c.bar = null; c.all = []; c.id = id; c.dx = c.dy = 0; c.y = -170; if (!id) return; const f = flat(id), x = cx(k), L = 30, add = (a: Actor): void => { c.all.push(a); };
    add(s.face('card', x, CY, W, H, L)); f.against.forEach((w, j) => add(s.pic('s-' + w, x + (f.against.length > 1 ? (j ? 36 : -36) : 0), CY + 56, L + 2, { w: 64 }))); add(s.pic('f-' + id, x, CY - 8, L + 1, { w: 122 })); add(s.pic('v-' + f.scenery, x - W / 2 + 32, CY - 62, L + 2, { w: 42 })); for (let j = 0; j <= f.weight; j++) add(s.pic('weight', x - 4 + (j - f.weight / 2) * 20, CY - 62, L + 2, { w: 20 })); add(s.text(String(f.claps + 3 * (saved.paint[id] ?? 0)), x + W / 2 - 28, CY - 62, 30, { layer: L + 2, color: C.sky })); if (!touch) add(s.text(String(k + 1), x - W / 2 + 22, CY + 68, 25, { layer: L + 3, color: '#a9a59a' }));
    c.at = c.all.map((a) => [a.x, a.y]); c.bar = s.keep(ctx.world.spawn({ x, y: CY, layer: L + 4, shape: { kind: 'rect', width: W - 16, height: 12, color: C.warm, radius: 6 } })); c.bar.visible = false;
  };
  const frame = s.face('frame', 0, CY, W + 14, H + 14, 29.5); frame.visible = false;
  const rack: Actor[] = []; let rackNow = ''; const drawRack = (): void => { const now = sh.rack.slice(0, 3).join(); if (now === rackNow) return; rackNow = now; for (const a of rack) a.kill(); rack.length = 0; sh.rack.slice(0, 3).forEach((id, k) => { const x = 448 + k * 72, y = CY - 10, f = flat(id); rack.push(s.face('card', x, y, 68, 140 - k * 14, 28 - k)); rack.push(s.pic('f-' + id, x, y - 26, 28.5 - k, { w: 66 })); f.against.forEach((w, j) => rack.push(s.pic('s-' + w, x, y + 46 - k * 6 - j * 30, 28.6 - k, { w: 36 }))); }); if (sh.rack.length > 3) rack.push(s.text('+' + (sh.rack.length - 3), 612, CY + 84, 25, { layer: 29, color: '#c9c5bc' })); rack.push(s.pic('i-back', 392, CY, 29, { w: 34 })); };
  const place = (dt: number): void => {
    cards.forEach((c, k) => {
      if (c.id !== sh.hand[k]) make(k, sh.hand[k]); if (!c.id) return; const as = sh.use(c.id), ok = !!as && sh.inTime(c.id), mine = sh.push?.slot === k, busy = !!sh.push && !mine, want = mine ? 34 : phase === 'run' || phase === 'wait' ? (ok && !(as === 'stack' && busy) ? 22 : -14) : 0, bright = ok || mine || phase === 'open' || phase === 'load' ? 1 : 0.5;
      c.y += (want - c.y) * Math.min(1, dt * 12); c.a += (bright - c.a) * Math.min(1, dt * 10); if (!grabs.some((g) => g.k === k)) { c.dx *= Math.max(0, 1 - dt * 14); c.dy *= Math.max(0, 1 - dt * 14); }
      c.all.forEach((a, j) => { a.x = c.at[j][0] + c.dx; a.y = c.at[j][1] + c.y + c.dy; a.alpha = c.a; }); const b = c.bar!; b.visible = mine; if (mine) { const p = Math.min(1, sh.push!.done / sh.push!.need); b.scaleX = Math.max(0.02, p); b.x = cx(k) - ((W - 16) * (1 - p)) / 2 + c.dx; b.y = CY + 94 + c.y; }
    });
    frame.visible = !touch && phase !== 'end' && !!cards[sel]?.id; if (frame.visible) { frame.x = cx(sel) + cards[sel].dx; frame.y = CY + cards[sel].y + cards[sel].dy; } drawRack();
  };
  // ── Pushing and swapping: every finger on its own, or keys
  interface Grab { id: number; k: number; x: number; y: number; done: boolean; sent: boolean } const grabs: Grab[] = []; let keyHeld = -1;
  const push = (k: number, quiet = false): boolean => { if (phase !== 'run' && phase !== 'wait') return false; if (phase === 'wait' && sh.hand[k] !== 'bridge') { hear(ctx, 'nope'); return false; } if (sh.start(k)) { know('tap'); hear(ctx, flat(sh.hand[k]!).weight ? 'heavy' : 'light'); if (phase === 'wait') { phase = 'run'; finger.visible = false; tell(''); } return true; } if (!quiet && sh.hand[k]) { hear(ctx, 'nope'); tell(s.say(sh.push ? 'busy' : 'not'), 1.2); } return false; };
  const swap = (k: number): void => { if (phase !== 'run' || !sh.hand[k]) return; if (sh.push?.slot === k && flat(sh.push.id).weight === 0 && sh.push.done < 0.35) { sh.push = null; sh.pushing = false; } if (sh.swap(k)) { hear(ctx, 'swap'); know('swap'); tell(''); } else hear(ctx, 'nope'); };
  const cardAt = (x: number, y: number): number => (y > CY + 135 || y < -372 ? -1 : cards.findIndex((_, k) => Math.abs(x - cx(k)) < step / 2));
  const finger = s.pic('finger', cx(0), CY, 48, { w: 74 }); finger.visible = false;
  const input = (): void => {
    const p = ctx.input; if (p.device === 'touch' !== touch && p.pointer.pressed) touch = p.device === 'touch';
    for (const f of p.pointers) {
      if (f.pressed) { const k = cardAt(f.x, f.y); if (k >= 0) { sel = k; grabs.push({ id: f.id, k, x: f.x, y: f.y, done: false, sent: push(k, true) }); } }
      const g = grabs.find((v) => v.id === f.id); if (!g) continue; const c = cards[g.k]; if (f.down) { c.dy = Math.min(14, f.y - g.y); c.dx = (f.x - g.x) * 0.2; if (!g.done && g.y - f.y > 46) { g.done = true; swap(g.k); } }
    }
    for (const g of [...grabs]) { const f = p.pointers.find((v) => v.id === g.id); if (f?.down) continue; grabs.splice(grabs.indexOf(g), 1); if (sh.push?.slot === g.k) sh.release(); if (!g.done && !g.sent && sh.hand[g.k] && phase === 'run') { hear(ctx, 'nope'); tell(s.say(sh.push ? 'busy' : 'not'), 1.2); } }
    if (p.pressed('swapm')) { const k = cardAt(p.pointer.x, p.pointer.y); if (k >= 0) swap(k); } if (p.pressed('alt')) { touch = false; swap(sel); }
    if (p.device !== 'touch' && !p.pointer.down) { const k = cardAt(p.pointer.x, p.pointer.y); if (k >= 0 && k !== sel && (p.pointer.x !== px || p.pointer.y !== py)) sel = k; px = p.pointer.x; py = p.pointer.y; }
    for (let k = 0; k < n; k++) if (p.pressed(PUSHES[k])) { touch = false; sel = k; keyHeld = k; push(k); } if (keyHeld >= 0 && !(keyHeld === 99 ? p.down('ok') : p.down(PUSHES[keyHeld]))) { keyHeld = -1; sh.release(); }
  }; let px = 0, py = 0;
  s.scope.keys = (dx, _dy, ok) => { if (phase === 'end') return false; touch = false; if (dx) sel = (sel + dx + n) % n; if (ok) { if (push(sel)) keyHeld = 99; } return true; };

  // ── What happened
  const heard = (): void => {
    for (const e of sh.news) {
      if (e.what === 'solved' || e.what === 'stacked') { const at = th.stands(e.at!, e.id!); hear(ctx, 'stand', { rate: 1.1 - flat(e.id!).weight * 0.12 }); s.fx.burst('dust', at.x, -58); claps(ctx, Math.min(4, (e.chain ?? 0) + (e.match ? 1 : 0) + flat(e.id!).weight * 0.5)); const c = e.chain ?? 0; float('+' + e.n, at.x, at.y + 10, c ? C.sky : C.chalk, 44 + c * 7); if (e.match) s.fx.burst({ look: 'star', speed: [80, 260], size: [20, 0], gravity: 300, count: 7, color: C.warm }, at.x, at.y); chainText.setText(c ? ` ×${(1 + c * 0.25).toFixed(2).replace(/0$/, '')} ` : ''); if (c && know('chain')) tell(s.say('tChain'), 4); else if (e.match && know('wish')) { tell(s.say('tWish'), 4.5); void s.run(1.8, (k) => { wish.scaleX = wish.scaleY = w0 * (1 + 0.3 * Math.abs(Math.sin(k * 9.4))); }); } }
      if (e.what === 'pass') { th.arrive(e.at!, false); if (sh.i === 2 && know('back')) tell(s.say('tBack'), 4); }
      if (e.what === 'hard') { th.arrive(e.at!, true); th.loseTie(); chainText.setText(''); hear(ctx, 'oops'); void s.wait(0.55).then(() => hear(ctx, 'laugh')); tell(s.say(sh.calm > 0 ? 'hard' : 'shut'), 1.8); if (sh.calm > 0) void s.wait(2).then(() => phase === 'run' && sh.calm === 1 && tell(s.say('k0'), 3, 'lamp-girl')); }
      if (e.what === 'act') { const w = sh.wants[e.n!]; th.scenery(w); hear(ctx, 'act'); float(long || e.n! < sh.wants.length - 1 ? s.say('act', e.n! + 1) : s.say('last'), 40, 110, C.chalk, 62); if (e.n === 1 && saved.shows < 9) tell(s.say('k2'), 3.2, 'lamp-girl'); else if (!long && e.n === sh.wants.length - 1) tell(s.say(i > 2 ? 'k3' : 's' + (i % 4)), 3, i > 2 ? 'lamp-girl' : 'star-stand'); }
      if (e.what === 'swapped') hear(ctx, 'card');
      if (e.what === 'shut' || e.what === 'end') { phase = 'end'; void finish(); }
    }
    sh.news.length = 0; calm();
  }, w0 = wish.scaleX;
  const hints = (): void => {
    if (lineT > 0 || phase !== 'run') return; const slot = (f: (id: string, k: number) => boolean): number => sh.hand.findIndex((id, k) => !!id && f(id, k));
    if (!sh.up && !sh.push && !saved.met.includes('heavy') && slot((id) => sh.use(id) === 'solve' && flat(id).weight > 0) >= 0) { know('heavy'); tell(s.say('tHeavy'), 5); }
    else if (!sh.up && !sh.push && !saved.met.includes('swap') && !sh.swaps.length && slot((id) => sh.use(id) === 'solve') < 0) tell(s.say(touch ? 'tSwap' : 'tSwapK'), 1.5);
    else if (i >= 3 && sh.up && !sh.over && !saved.met.includes('stack') && slot((id) => sh.use(id) === 'stack' && sh.inTime(id)) >= 0) { know('stack'); tell(s.say('tStack'), 4); }
    else if (learn && sh.i === 1 && know('script')) { tell(s.say('tScript'), 4); void s.run(2, (k) => marks.forEach((m, j) => { m.angle = Math.sin(k * 25 + j) * 6 * (1 - k); })); }
  };

  // ── The clock
  s.each((dt) => {
    if (s.layers > 1) return; if (lineT > 0) { lineT -= dt; if (lineT <= 0) tell(''); } if (phase === 'run' || phase === 'wait') input();
    if (phase === 'run') { if (learn && sh.i === 0 && !saved.met.includes('tap') && sh.left < 4.4) { phase = 'wait'; tell(s.say(touch ? 'tTap' : ctx.input.device === 'pad' ? 'tPad' : 'tKey'), 0, '', true); finger.visible = touch; } else { sh.step(Math.min(0.05, dt)); if (sh.news.length) heard(); hints(); } }
    // Both bridges gone already: nothing left to wait for
    if (phase === 'wait' && !sh.hand.includes('bridge')) { phase = 'run'; know('tap'); finger.visible = false; tell(''); }
    if (phase === 'wait') { const k = sh.hand.indexOf('bridge'); finger.x = cx(k) + 34; finger.y = CY - 34 + Math.abs(Math.sin(s.now * 4)) * 22; finger.visible = touch; sel = touch ? sel : k; }
    if (phase !== 'end' || !ended) th.place(sh, dt, phase === 'wait' || phase === 'load' || phase === 'open'); place(dt); script();
    clapNow += (sh.claps - clapNow) * Math.min(1, dt * 7); if (sh.claps - clapNow < 0.6) clapNow = sh.claps; clapText.setText(String(Math.round(clapNow))); const p = long ? 1 : Math.min(1, clapNow / goal); bar.visible = !long; bar.scaleX = Math.max(0.01, p); bar.x = 310 - (340 * (1 - p)) / 2;
  });

  const curtain = new Curtain(s, 56, 0); let ended = false;
  const sign = s.sign(long ? s.say('long') : PLAYNAMES[i][s.lang], 0, 120, 64, { layer: 57, color: C.chalk, outline: { color: '#5e211e', width: 12 }, fit: 1100 }), under = s.text(long ? s.say('longBest', saved.long[0]?.n ?? 0) : `${night > 1 ? s.say('tour', TOWNNAMES[(night - 2) % TOWNS][s.lang]) : s.say(night ? 'second' : 'first')}   ${s.say('enough', goal)}`, 0, 50, 32, { layer: 57, color: C.warm, fit: 1000 });
  void (async () => {
    const want = [...new Set([...sh.hand, ...sh.rack].filter(Boolean) as string[])].map((id) => 'f-' + id), names = [...want, ...[...new Set(sh.troubles)].map((k) => 't-' + k), ...[...new Set(sh.wants)].map((w: Scenery) => 'drop-' + w), 'star-1', 'star-2', 'star-3', 'star-climb', 'star-oops', 'star-stand']; for (const m of names) { look(ctx, m); await s.wait(0.001); }
    await s.wait(0.5); hear(ctx, 'curtain'); void s.run(0.7, (k) => { sign.alpha = under.alpha = 1 - k; }); phase = 'open'; await curtain.move(1, 1.0); sign.kill(); under.kill(); phase = 'run';
  })();

  // ── The end
  async function finish(): Promise<void> {
    tell(''); s.scope.at = null; rest.show(false); const won = sh.won && (long || sh.claps >= goal), full = won && !long && sh.claps >= goal * FULL, wage = long ? Math.round(sh.claps * 0.12) : pay(sh.claps, won, full), first = won && !long && night < 2 && (saved.nights[i] ?? 0) <= night;
    const newFull = full && !saved.full[i], best = long ? sh.passed > (saved.long[0]?.n ?? 0) : sh.claps > (saved.best[i] ?? 0); saved.coins += wage; if (!long) { if (won) saved.nights[i] = Math.max(saved.nights[i] ?? 0, night + 1); if (full) saved.full[i] = true; if (best) saved.best[i] = sh.claps; saved.decks[i] = deck; } else saved.longDeck = deck; store(ctx, saved);
    ctx.platform.event(long ? 'game_over' : 'level_end', { play: i + 1, night, won, claps: sh.claps, places: sh.passed }); void ctx.audio.music('show', { volume: 0.16, fade: 0.8 });
    if (sh.won) { await s.wait(1.3); ended = true; claps(ctx, won ? 4 : 1); th.wear('bow'); await s.wait(1.1); th.wear('point'); const ray = s.pic('glow', STAR, -190, 31, { w: 520, h: 150 }); await s.run(0.6, (k) => { ray.alpha = k * 0.7; }); if (won) hear(ctx, 'won'); await s.wait(0.7); } else { await s.wait(1); hear(ctx, long ? 'won' : 'lost'); }
    await curtain.move(0, 0.8); hear(ctx, 'curtain'); const y = 30; s.face('poster', 0, y, 760, 470, 58); s.sign(long ? s.say('longOver', sh.passed) : s.say(full ? 'full' : won ? 'won' : sh.won ? 'less' : 'shut'), 0, y + 178, 46, { layer: 60, fit: 690, color: won ? C.coal : '#8f3a33' });
    const num = s.sign('0', 0, y + 98, 78, { layer: 60, color: '#8f3a33' }); s.pic('clap', -170, y + 98, 60, { w: 80 }); await s.run(0.8, (k) => { num.setText(` ${Math.round(sh.claps * k)} `); }, out); if (!long) s.text('/ ' + goal, 176, y + 90, 32, { layer: 60, color: '#6a6458' });
    const rows: string[] = [s.say('paid', wage)]; if (!long) rows.push(full ? s.say('chain', (1 + sh.best * 0.25).toFixed(2)) : s.say('toFull', Math.ceil(goal * FULL))); else rows.push(s.say('longBest', Math.max(sh.passed, saved.long[0]?.n ?? 0))); s.pic('coin', -300, y + 28, 60, { w: 44 }); s.text(rows[0], -266, y + 28, 32, { layer: 60, align: 'left' }); s.text(rows[1], 310, y + 28, 30, { layer: 60, align: 'right', color: '#6a4a12' }); if (full) { const a = s.pic('full', 296, y + 176, 61, { w: 84 }); void s.run(0.4, (k) => { a.scaleX = a.scaleY = (84 / 70) * (2 - k); a.alpha = k; }, out); hear(ctx, 'full'); }
    const gear = GEARS.find((g) => !long && first && night === 1 && i + 1 === g.after), who = gear || won && saved.shows % 3 === 0 ? 'boss' : won ? 'star-stand' : long ? 'lamp-girl' : 'boss', say = gear ? s.say('new') : !won ? s.say(long ? 'k1' : 'b3') : who === 'boss' ? s.say('b' + (saved.shows % 3)) : s.say('s' + (deck.includes('whale') ? 0 : 1 + (saved.shows % 3))); s.pic(who, -300, y - 56, 60, { w: who === 'star-stand' ? 128 : 92 }); s.text(fold(say, 28, 520), -220, y - 56, 28, { layer: 60, align: 'left', color: '#4a463e' });
    if (long && sh.passed > 0) { await s.wait(0.6); await nameSheet(s, saved, sh.passed, sh.claps); }
    const L = 60, last = !long && i === 15 && night === 1 && first && !saved.ended, faced = newFull && allFull(saved) && saved.face < 0;
    if (last || faced) { s.button({ x: 0, y: y - 165, w: 420, h: 96, label: s.say('goOn'), id: 'next', layer: L, go: () => ctx.goto('ending', { face: faced }) }); s.focus('next'); return; }
    s.button({ x: -250, y: y - 170, w: 210, h: 84, label: s.say('toMap'), kind: 'quiet', id: 'map', size: 32, layer: L, go: () => ctx.goto('map', { at: Math.max(0, i) }) }); if (won && !long) { s.button({ x: 130, y: y - 168, w: 430, h: 98, label: s.say('next'), id: 'next', size: 42, layer: L, go: () => (night === 0 ? (i === 0 ? ctx.goto('show', { i, night: 1 }) : ctx.goto('pick', { i, night: 1 })) : ctx.goto('map', { at: Math.min(15, i + (night === 1 ? 1 : 0)), open: false })) }); s.focus('next'); } else { s.button({ x: 130, y: y - 168, w: 430, h: 98, label: s.say('again'), id: 'again', size: 42, layer: L, go: () => (i === 0 ? ctx.goto('show', { i, night }) : ctx.goto('pick', { i, night })) }); s.focus('again'); }
  }
  function pause(): void {
    if (s.layers > 1 || phase === 'end') return; sh.release(); keyHeld = -1; grabs.length = 0; const o = s.open({ w: 560, h: 520, back: () => shut() }), shut = (): void => { ctx.platform.mayLeave(false); o.close(); }; ctx.platform.mayLeave(true); s.sign(s.say('pause'), 0, 196, 50, { layer: 44, fit: 480 }); s.text(long ? s.say('long') : PLAYNAMES[i][s.lang], 0, 140, 28, { layer: 44, color: '#6a4a12', fit: 480 });
    s.button({ x: 0, y: 62, w: 380, h: 96, label: s.say('goOn'), id: 'on', size: 42, go: shut }); s.button({ x: 0, y: -30, w: 380, h: 76, label: s.say('help'), kind: 'quiet', id: 'help', size: 32, go: () => helpSheet(s) }); s.button({ x: 0, y: -114, w: 380, h: 76, label: s.say('restart'), kind: 'quiet', id: 're', size: 32, go: () => ctx.goto('show', { i, night, deck }) }); s.button({ x: 0, y: -198, w: 380, h: 76, label: s.say('quit'), kind: 'quiet', id: 'quit', size: 32, go: () => ctx.goto('map', { at: Math.max(0, i) }) }); s.focus('on');
  }
}
