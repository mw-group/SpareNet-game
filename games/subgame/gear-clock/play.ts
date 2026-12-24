// The Gear and Clock Shop, one repair: the tray, the pins, the key, the hand under its cloth, winding, the customer.
import type { Actor, Ctx } from '../../../engine/api/core';
import { GREEN, INK, IVORY, RED } from './art';
import { Movement, PX, PY } from './board';
import { clamp, easeBack, easeInOut, FAINT, L, Panel, Stage } from './kit';
import { showHelp } from './pieces';
import { load, store, thisWeek, wage } from './progress';
import { CLOCKS, drill, fit, free, judge, lcm, solve, start, TASKS, turns, weekly, type Clock, type Verdict } from './rules';
import { hear, music } from './sounds';
import { CLOCK, MASTER, TASK, WEEKLY, type Line } from './words';

export interface Job { clock?: number; task?: number; week?: boolean }
const MEET: Record<string, string[]> = { animals: ['bird', 'bear', 'sheep'], smiths: ['smith0', 'smith1', 'smith2'] }, ROWS = ['#2f7fb0', '#a8682f', '#5f6f3a'];
/** The tin figure of a clock. */
export const figure = (id: string): string => id in MEET ? MEET[id][1] : id === 'free' ? 'tea' : id.startsWith('week') && id !== 'week' ? ['bird', 'horse', 'ferry', 'cricket'][Number(id.slice(4)) % 4] : id;

export function playScene(ctx: Ctx, data?: Job): void {
  const s = new Stage(ctx), p = load(ctx), task = data?.task, no = data?.clock ?? 0, week = !!data?.week, own = task !== undefined, story = !own && !week, wk = thisWeek(), c: Clock = own ? free(TASKS[task]) : week ? weekly(wk) : CLOCKS[no], text = CLOCK[no], first = story && no === 0 && p.done === 0, seat = start(c);
  music(ctx); s.pic('bench', 0, 0, L.back); s.pic('plate', PX, PY - 10, L.back + 1); s.pic('felt', 545, 10, L.back + 1); const m = new Movement(s, c, seat); let sel = seat.findIndex((v) => v === null), bridge = false, winds = 0, swaps = 0, busy = false, done = false, helped = false, soft = p.tools[3] * (story || week ? 1 : 0);
  const fig = figure(c.id), fixed = new Set(c.fixed?.map((q) => q[0]) ?? []), last = m.count - 1, seen = p.told;
  ctx.platform.event('level_start', { clock: own ? 'task' + task : week ? 'week' : c.id });

  // ── The card of the customer ──
  const TX = -545, name = own ? s.pick(TASK[task]) : week ? s.say('weekly') : s.pick(text[0]), say = own ? s.say('drilled') : s.pick(week ? WEEKLY[wk % WEEKLY.length] : text[1]); s.pic('ticket', TX, 178, L.face);
  const nm = 264 / s.wide(name) >= 26 ? name : s.fold(name, 34, 262), two = nm.includes('\n'); s.sign(TX, two ? 323 : 330, nm, two ? 26 : Math.min(38, 264 / s.wide(name)), RED, L.face + 1);
  const hello = s.fold(say, 26, 268); s.text(TX, 222, hello, 26, INK, L.face + 1);
  if (c.meet) { MEET[c.id].forEach((f, i) => s.pic(`fig-${f}-ok`, TX + (i - 1) * 88, 132, L.face + 1, 0.36)); s.text(TX, 36, s.fold(s.say(c.id === 'animals' ? 'meet60' : 'meet24').replace('\n', s.lang === 'en' ? ' ' : ''), 24, 272), 24, INK, L.face + 1); }
  else { const y = c.same ? 116 : 104; s.sign(TX - 54, y, String(c.main), c.main > 99 ? 42 : 52, INK, L.face + 1); s.sign(TX + 104, y, String(c.hand), 52, INK, L.face + 1); s.pic('key', TX - 114, y, L.face + 1, 0.36); s.pic(`fig-${fig}-ok`, TX + 42, y, L.face + 1, 0.4); const a = s.say('turns', c.main), b = s.say('turnsTo', c.hand), one = s.wide(a + ' ' + b) * 25 < 270; s.text(TX, y - 64, one ? a + (s.lang === 'en' ? ' ' : '') + b : a + '\n' + b, 25, INK, L.face + 1); if (c.same) { const w = s.say('sameWay'); s.text(TX, y - 122, w, Math.min(25, 268 / s.wide(w)), RED, L.face + 1); } }

  // ── The face with the hand, or the strip of beats ──
  const DX = -545, DY = -205; let cloth: Actor | null = null, hand: Actor | null = null, rider: Actor | null = null, guide: Actor | null = null; const beat: Actor[] = [], dots: Actor[] = [], heads: Actor[] = [];
  if (c.meet) { const mt = c.meet; s.sheet(PX, -205, 720, 128, L.plate + 3, '#f3e8cf'); for (let i = 0; i <= mt.all; i++) { const w = i % 5 === 0; ctx.world.spawn({ x: bx(i), y: -258, layer: L.plate + 4, shape: { kind: 'rect', width: w ? 3 : 2, height: w ? 14 : 8, color: INK } }); } for (const q of [mt.pair, mt.none, mt.all]) if (q) { ctx.world.spawn({ x: bx(q), y: -203, layer: L.plate + 4, shape: { kind: 'rect', width: 24, height: 90, color: q === mt.none ? '#d8c49a' : '#ffd36e', radius: 6 } }); s.sign(bx(q), -278, String(q), 28, IVORY, L.plate + 5, INK); }
    MEET[c.id].forEach((f, i) => { heads.push(s.pic(`fig-${f}-ok`, TX + (i - 1) * 100, DY, L.face + 1, 0.46)); }); const w = s.say('meetHow'); s.sheet(TX, DY - 92, 300, 52, L.face); s.text(TX, DY - 92, w, Math.min(26, 276 / s.wide(w)), INK, L.face + 1); beat.push(ctx.world.spawn({ x: bx(0), y: -203, layer: L.plate + 7, shape: { kind: 'rect', width: 5, height: 104, color: RED, radius: 2 } })); }
  else { s.pic('dial', DX, DY, L.face, 0.98); guide = s.pic('guide', DX, DY + 118, L.face + 1, 0.9); guide.visible = false; hand = s.pic('hand', DX, DY, L.face + 2, 0.86); rider = s.pic(`fig-${fig}-ok`, DX, DY + 80, L.face + 3, 0.4); cloth = s.pic('cloth', DX, DY, L.face + 4, 0.96); }
  function bx(b: number): number { return PX - 325 + b / (c.meet?.all ?? 1) * 650; }
  // The hand goes forward when the clock is right; only for clocks that ask for it the way round counts.
  const steps = c.holes.length, handTurns = (): number => { const q = turns(c, seat, steps); return q ? m.main * Math.abs(q[0] / q[1]) * (c.same ? Math.sign(q[0]) * (bridge ? -1 : 1) : 1) : 0; };
  const show = (t: number, tilt = 0): void => { if (!hand || !rider) return; const a = t * Math.PI * 2; hand.angle = -t * 360; rider.x = DX + Math.sin(a) * 80; rider.y = DY + Math.cos(a) * 80; rider.angle = tilt; };

  // ── The line of help, the key, the buttons ──
  const plate = s.sheet(PX, 352, 700, 54, L.hud), line = s.text(PX, 352, '', 30, INK, L.hud + 1); plate.visible = false; let shy = 0;
  const tell = (k: string, span = 4): void => { const w = k.startsWith('=') ? k.slice(1) : s.say(k); line.setText(w); line.scaleX = line.scaleY = Math.min(1, 660 / (s.wide(w) * 30)); plate.visible = line.visible = true; shy = span; }, once = (k: string): void => { if (!seen.includes(k)) { seen.push(k); tell(k, 7); } };
  const KX = -312, KY = -340, key = s.pic('key', KX, KY, L.hud, 0.74), kw = s.say('turn'); s.sheet(-190, KY, 140, 60, L.hud); s.text(-190, KY, kw, Math.min(30, 118 / s.wide(kw)), INK, L.hud + 1);
  s.button(26, KY, 260, 88, s.say('wind'), 'red', L.hud, 'wind', () => void wind(false), 'i-wind'); s.button(370, KY, 84, 84, '', 'wood', L.hud, 'pause', () => pause(), 'i-pause'); let softB: Actor[] = []; const cushion = (): void => { for (const a of softB) a.kill(); softB = soft > 0 ? s.button(243, KY, 146, 84, s.say('slow'), 'green', L.hud, 'soft', () => void wind(true)) : []; }; cushion();
  const bp: [number, number] = [PX + 318, PY - 236]; let bridgeA: Actor | null = null; if (c.bridge) { bridgeA = s.pic('bridge-out', ...bp, L.label, 0.9); s.tappable([bridgeA], 'bridge', 124, 124, () => { if (busy) return; bridge = !bridge; bridgeA!.setImage(s.art.need(bridge ? 'bridge-in' : 'bridge-out')); hear(ctx, 'seat'); show(handTurns()); once('bridge'); }); }
  const chalk: Actor[] = []; const lv = p.tools[2]; if (lv && !c.meet) for (let k = lv > 1 ? 0 : last; k <= last; k++) { const [x, y] = m.pins[k]; chalk[k] = s.sign(x, y + 84, '', 34, '#fffdf4', L.label + 4, '#5a564c'); }

  // ── The tray ──
  const all = [...c.tray].sort((a, b) => a - b), pages = Math.ceil(all.length / (own ? 10 : 12)); let leaf = 0, cur = 0, cells: { n: number; x: number; y: number; a: Actor[] }[] = [], more: Actor[] = []; const fine = (n: number): number => n < 14 ? 5 : 2.2;
  const cursor = ctx.world.spawn({ x: 0, y: 0, layer: L.tray - 1, shape: { kind: 'rect', width: 108, height: 98, color: '#ffd894', radius: 14 } }); cursor.visible = false;
  const lifted = (n: number): boolean => { const t = p.tools[1]; if (!t || c.meet || own) return false; for (let q = 0; q < (t > 1 ? steps : 1); q++) { const a = seat[2 * q], b = seat[2 * q + 1]; if ((a === null) !== (b === null) && (a ?? b)! + n === c.holes[q]) return true; } return false; };
  const tray = (): void => {
    for (const q of cells) for (const a of q.a) a.kill(); for (const a of more) a.kill(); more = []; const per = own ? 10 : 12, list = all.slice(leaf * per, leaf * per + per); cells = list.map((n, i) => {
      const x = 545 + (i % 2 ? 54 : -54), rows = Math.ceil(per / 2), y = (own ? 290 : 282) - Math.floor(i / 2) * (rows === 6 ? 108 : 112), used = seat.includes(n), d = 34 + n * 0.86, up = lifted(n) && !used, img = s.art.gear(n, fine(n)), k = d / (n * fine(n) * 2), a: Actor[] = []; if (up) { const g = s.pic('gleam', x, y, L.tray, 0.1); g.visible = false; const h = ctx.world.spawn({ x: x, y: y, layer: L.tray, shape: { kind: 'rect', width: 102, height: 96, color: '#8fc79a', radius: 14 } }); h.alpha = 0.4; a.push(g, h); }
      const g = ctx.world.spawn({ x: x, y: y + (up ? 7 : 3), image: img, layer: L.tray + 1 }); g.scaleX = g.scaleY = k * (up ? 1.08 : 1); g.alpha = used ? 0.16 : 1; a.push(g); if (!used) a.push(s.sign(x + 30, y - 34, String(n), 33, IVORY, L.tray + 2, INK)); return { n: n, x: x, y: y, a: a }; });
    if (pages > 1) { more.push(...s.button(484, -300, 76, 76, '', 'wood', L.tray, 'less', () => { leaf = (leaf + pages - 1) % pages; tray(); }, 'i-back'), ...s.button(606, -300, 76, 76, '', 'wood', L.tray, 'more', () => { leaf = (leaf + 1) % pages; tray(); }, 'i-next'), s.text(545, -300, `${leaf + 1}/${pages}`, 27, IVORY, L.tray)); }
    cur = Math.min(cur, cells.length - 1);
  };
  const pairs: Actor[] = [], tags = (): void => { for (const a of pairs) a.kill(); pairs.length = 0; const t = p.tools[0]; if (c.meet) return; for (let q = 0; q < Math.min(steps, t > 1 ? 9 : t); q++) if (fit(c, seat, q) === 0) { const a = seat[2 * q]!, b = seat[2 * q + 1]!, g = lcm(a, b), [x, y] = m.pins[q], [u, v] = m.pins[q + 1], w = `${g / a} : ${g / b}`, px = (x + u) / 2, py = Math.max(-235, Math.min(y, v) - 92 - (q % 2) * 30); pairs.push(s.sheet(px, py, 40 + w.length * 17, 48, L.label + 3, '#dcecf2'), s.sign(px, py + 2, w, 32, '#22506a', L.label + 4)); } };
  const change = (): void => { if (own) drill(c, seat); m.build(); tray(); tags(); m.choose(Math.max(0, sel), sel >= 0 && !busy && (seat.includes(null) || ctx.input.device !== 'touch')); show(0); rang = [0, 0, 0]; for (const d of dots) d.kill(); dots.length = 0; if (beat[0]) beat[0].x = bx(0); chalk.forEach((a) => a?.setText('')); if (own) m.pins.forEach(([x, y], k) => { if (chalk[k]) { chalk[k].x = x; chalk[k].y = y + 84; } }); };
  const place = (slot: number, n: number): void => {
    if (fixed.has(slot)) { hear(ctx, 'nope'); return; } const was = seat.indexOf(n); if (was >= 0) seat[was] = null; seat[slot] = n; swaps++; if (own) drill(c, seat); const f = c.meet ? NaN : fit(c, seat, slot >> 1); const empty = seat.map((v, i) => v === null ? i : -1).filter((i) => i >= 0); sel = empty.length ? empty.find((i) => i > slot) ?? empty[0] : slot; change(); const [x, y] = m.pins[m.pin(slot)];
    if (f === 0) { hear(ctx, 'seat'); s.fx.burst({ image: s.art.need('spark'), count: 9, speed: [80, 220], life: [0.3, 0.6], size: [30, 6] }, x, y); if (m.works) once('tryTurn'); else if (steps > 1) once('pinTwo'); } else if (f < 0) { hear(ctx, 'gap'); tell('gap'); } else if (f > 0) { hear(ctx, 'gap', { rate: 0.8 }); tell('tight'); } else hear(ctx, 'lift');
  };
  const take = (slot: number): number | null => { if (fixed.has(slot)) { hear(ctx, 'nope', { volume: 0.5 }); return null; } const n = seat[slot]; seat[slot] = null; sel = slot; change(); hear(ctx, 'lift'); return n; };

  // ── Hands: dragging gears, turning the key ──
  let held: { n: number; a: Actor[]; from: number; x: number; y: number; far: boolean } | null = null, crank: { a: number; still: number } | null = null, rang = [0, 0, 0];
  const target = (x: number, y: number): number => { const k = m.near(x, y, Math.max(74, Math.min(130, m.t * 22))); if (k < 0) return -1; const list = m.slotsAt(k).filter((i) => !fixed.has(i)); if (!list.length) return -1; if (list.length === 1) return list[0]; const n = held!.n, good = list.find((i) => { const o = seat[i % 2 ? i - 1 : i + 1]; return seat[i] === null && o !== null && o + n === c.holes[i >> 1]; }); if (good !== undefined) return good; const emptyL = list.filter((i) => seat[i] === null); if (emptyL.includes(sel)) return sel; if (held!.from >= 0 && list.includes(held!.from) && emptyL.length > 1) return emptyL.find((i) => i !== held!.from)!; return emptyL[0] ?? list[0]; };
  s.each((dt) => {
    if (shy > 0 && (shy -= dt) <= 0) plate.visible = line.visible = false; if (done || s.covered) { m.speed = busy ? m.speed : 0; return; } const { input } = ctx, q = input.pointer; if (busy) return;
    if (q.pressed) {
      const i = cells.findIndex((e) => Math.abs(e.x - q.x) < 53 && Math.abs(e.y - q.y) < 52);
      if (Math.hypot(q.x - KX, q.y - KY) < 66 || Math.abs(q.y - KY) < 34 && Math.abs(q.x + 190) < 74) crank = { a: Math.atan2(q.y - KY, q.x - KX), still: 0 };
      else if (i >= 0 && !seat.includes(cells[i].n)) grab(cells[i].n, -1, q.x, q.y);
      else if (Math.abs(q.x - PX) < 385 && Math.abs(q.y - PY) < 320 && !(c.bridge && Math.hypot(q.x - bp[0], q.y - bp[1]) < 64)) { const h = m.hit(q.x, q.y), k = m.near(q.x, q.y, 70); if (h >= 0 && !(k >= 0 && m.slotsAt(k).some((z) => seat[z] === null) && m.pin(h) !== k)) { const n = take(h); if (n !== null) grab(n, h, q.x, q.y); } else if (k >= 0) { const l = m.slotsAt(k).filter((z) => seat[z] === null); if (l.length) { sel = l.includes(sel) && l.length > 1 ? l.find((z) => z !== sel)! : l[0]; m.choose(sel, true); hear(ctx, 'tap'); } } }
    }
    if (held) {
      if (Math.hypot(q.x - held.x, q.y - held.y) > 16) held.far = true; const lift = input.device === 'touch' && held.far ? 40 : 0; for (const a of held.a) { a.x = q.x + (a === held.a[2] ? 34 : 0); a.y = q.y + lift + (a === held.a[2] ? -40 : a === held.a[0] ? -16 : 0); }
      if (q.down) { const z = target(q.x, q.y + lift); m.choose(z >= 0 ? z : Math.max(0, sel), true); }
      else { const { n, from, far } = held, z = far ? target(q.x, q.y + lift) : -1; for (const a of held.a) a.kill(); held = null; if (!far && from < 0) { if (sel >= 0) place(sel, n); } else if (z >= 0) place(z, n); else { if (far && from < 0) hear(ctx, 'lift'); change(); } }
    }
    // The key: round and round with the finger, or just held
    let v = 0; if (crank) { if (!q.down) crank = null; else { const a = Math.atan2(q.y - KY, q.x - KX); let d = a - crank.a; if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; if (Math.abs(d) > 0.02) { crank.still = 0; v = clamp(Math.abs(d) / (Math.PI * 2) / Math.max(0.004, dt), 0, 5); } else crank.still += dt; crank.a = a; if (crank.still > 0.22) v = 1; } } if (input.down('turn')) v = 1; if (c.meet) v *= 5;
    m.speed = v; if (v) { key.angle -= v * dt * 360 / (c.meet ? 5 : 1); after(false); }
    // Keys and gamepad: left and right between the pins, up and down in the tray, one button to set
    if (input.device !== 'touch' && !held) { if (s.dx) { const free1 = seat.map((_, i) => i).filter((i) => !fixed.has(i)), at = Math.max(0, free1.indexOf(sel)); sel = free1[(at + s.dx + free1.length) % free1.length]; m.choose(sel, true); hear(ctx, 'tap', { volume: 0.5 }); } if (s.dy) { let to = cur; for (let z = 0; z < cells.length; z++) { to -= s.dy; if (to < 0 || to >= cells.length) { if (pages > 1) { leaf = (leaf + (to < 0 ? pages - 1 : 1)) % pages; tray(); to = s.dy > 0 ? cells.length - 1 : 0; } else to = (to + cells.length) % cells.length; } if (!seat.includes(cells[to].n)) break; } cur = to; cursor.visible = true; hear(ctx, 'tap', { volume: 0.4 }); } if (cursor.visible) { cursor.x = cells[cur].x; cursor.y = cells[cur].y; cursor.alpha = 0.55; if (input.pressed('ok') && sel >= 0 && !seat.includes(cells[cur].n)) place(sel, cells[cur].n); } } else cursor.visible = false;
    if (input.pressed('wind')) void wind(false);
  });
  const grab = (n: number, from: number, x: number, y: number): void => { const img = s.art.gear(n, m.t), un = s.pic('under', x + 10, y - 16, L.held, n * m.t / 84), a = ctx.world.spawn({ x: x, y: y, image: img, layer: L.held + 1 }); held = { n: n, from: from, x: x, y: y, far: from >= 0, a: [un, a, s.sign(x + 34, y - 40, String(n), 46, IVORY, L.held + 2, INK)] }; if (from < 0) { const e = cells.find((z) => z.n === n); if (e) for (const b of e.a) b.alpha = 0.2; hear(ctx, 'lift', { volume: 0.7 }); } };
  /** What the turning brings about: rings, chalk marks, animals; `open` while the cloth is away. */
  const after = (open: boolean): void => {
    if (c.meet) { const now = Math.floor(m.main); let some = 0; seat.forEach((n, k) => { if (!n) return; while (rang[k] < Math.floor(now / n)) { rang[k]++; some++; const b = rang[k] * n, rank = [...seat].sort((x, y) => (x ?? 99) - (y ?? 99)).indexOf(n); if (b <= c.meet!.all && (open || lv)) dots.push(ctx.world.spawn({ x: bx(b), y: -178 - rank * 27, layer: L.plate + 6, shape: { kind: 'rect', width: 20, height: 20, color: ROWS[rank], radius: 10 } })); const h = heads[rank]; void s.run(0.35, (u) => { h.y = DY + 34 * Math.sin(u * Math.PI); }); hear(ctx, 'ding', { rate: 0.8 + rank * 0.25, volume: 0.7 }); } }); if (some === 3) hear(ctx, 'chime', { volume: 0.8 }); beat[0].x = bx(Math.min(c.meet.all, m.main)); return; }
    const t = Math.abs(m.turned(last)); if (Math.floor(t + 1e-6) > rang[0]) { rang[0] = Math.floor(t + 1e-6); hear(ctx, 'ding', { volume: 0.8 }); s.fx.burst({ image: s.art.need('spark'), count: 5, speed: [60, 140], life: [0.3, 0.5], size: [22, 6] }, DX, DY + 150); } if (Math.floor(m.main * 4) !== rang[1]) { rang[1] = Math.floor(m.main * 4); if (m.speed < 3) hear(ctx, 'tick', { volume: 0.3, rate: 0.9 + (rang[1] % 2) * 0.12 }); } show(handTurns()); chalk.forEach((a, k) => a?.setText(String(Math.floor(Math.abs(m.turned(k)) * 10 + 1e-6) / 10)));
  };

  // ── Winding: the cloth comes off, the clock goes for a while beside the red ring that is right ──
  const wind = async (gentle: boolean): Promise<void> => {
    if (busy || done || held) return; if (!m.works) { hear(ctx, 'nope'); tell('loose'); return; } busy = true; m.choose(0, false); if (gentle) { soft--; cushion(); } else winds++; hear(ctx, 'key'); m.main = 0; rang = [0, 0, 0]; for (const d of dots) d.kill(); dots.length = 0; show(0); const v: Verdict = judge(c, seat, bridge);
    void s.run(0.6, (k) => { key.angle = -k * 540; }); if (cloth) { hear(ctx, 'cloth'); const q = cloth; await s.run(0.55, (k) => { q.y = DY + 190 * easeInOut(k); q.x = DX - 120 * easeInOut(k); q.angle = 30 * k; q.alpha = 1 - easeInOut(k); }); q.visible = false; } else await s.wait(0.6);
    if (c.meet) { const end = c.meet.all + 0.5, span = 7.5; let t = 0; await new Promise<void>((over) => { let fin = false; s.each((dt) => { if (fin || s.covered) return; t += dt; m.speed = end / span; after(true); if (m.main >= end) { m.speed = 0; fin = true; over(); } }); }); }
    else { const g = guide!, span = 5.4, round = 1.25, ratio = c.main / c.hand; g.visible = true; let t = 0; await new Promise<void>((over) => { let fin = false; s.each((dt) => { if (fin || s.covered) return; t = Math.min(span, t + dt); const u = t / span, ease = 0.5 * (1 - Math.cos(Math.PI * u)); m.main = ease * round * ratio; m.speed = round * ratio * Math.PI / 2 / span * Math.sin(Math.PI * u); g.x = DX + Math.sin(ease * round * 6.2832) * 118; g.y = DY + Math.cos(ease * round * 6.2832) * 118; after(true); if (t >= span) { m.speed = 0; fin = true; over(); } }); }); }
    if (v === 'right') { await win(); return; }
    rider?.setImage(s.art.need(`fig-${fig}-sad`)); if (rider) { const r = rider; void s.run(0.4, (k) => { r.angle = 68 * easeBack(k); }); } heads.forEach((h, i) => h.setImage(s.art.need(`fig-${MEET[c.id][i]}-sad`))); hear(ctx, 'stop', { volume: 0.6 }); tell(v === 'slow' ? 'slowly' : v === 'back' ? 'wayBack' : v, 6); if (v === 'back') once('ways'); await s.wait(1.9);
    rider?.setImage(s.art.need(`fig-${fig}-ok`)); heads.forEach((h, i) => h.setImage(s.art.need(`fig-${MEET[c.id][i]}-ok`))); if (guide) guide.visible = false; if (cloth) { const q = cloth; q.visible = true; hear(ctx, 'cloth', { volume: 0.6 }); await s.run(0.45, (k) => { q.y = DY + 190 * (1 - easeInOut(k)); q.x = DX - 120 * (1 - easeInOut(k)); q.angle = 30 * (1 - k); q.alpha = easeInOut(k); }); }
    if (gentle) tell('soft'); ctx.platform.event('level_fail', { clock: c.id, winds: winds, soft: gentle }); if (winds > 6 && !helped && !own) { helped = true; const a = solve(c)[0]; seat.fill(null); c.fixed?.forEach(([i, n]) => { seat[i] = n; }); const put = c.meet || steps === 1 ? [0] : fixed.has(0) ? [2] : [0, 1]; for (const i of put) { seat[i] = a[i]; fixed.add(i); } sel = seat.findIndex((q) => q === null); tell('placed', 6); } busy = false; change();
  };
  const win = async (): Promise<void> => {
    done = true; tell('right', 5); hear(ctx, 'win'); hear(ctx, 'grand', { volume: 0.5 }); s.fx.burst({ image: s.art.need('spark'), count: 22, speed: [140, 420], life: [0.5, 1], size: [46, 8] }, c.meet ? PX : DX, c.meet ? -200 : DY); if (rider) { const r = rider, y = r.y; void s.run(0.9, (k) => { r.y = y + Math.abs(Math.sin(k * 9.4)) * 26; }); } await s.wait(1.5);
    const fresh = story && no === p.done, full = winds <= 3, need = seat.length - (c.fixed?.length ?? 0), clean = swaps <= need && winds === 1, pay = own || week ? 0 : Math.round(wage(no) * (full ? 1 : 0.5) * (fresh ? 1 : 0.5)); p.coins += pay; if (fresh) p.done++; if (story) p.winds[c.id] = Math.min(winds, p.winds[c.id] ?? 99); if (clean && story && !p.clean.includes(no)) p.clean.push(no); if (own && !p.tasks.includes(task)) p.tasks.push(task); if (week) p.week = wk; store(ctx, p); ctx.platform.event('level_end', { clock: own ? 'task' + task : c.id, winds: winds, swaps: swaps }); ctx.platform.mayLeave(true);
    const q = new Panel(s, 1000, 640, s.say('right')), on = L.panel + 1; hear(ctx, 'page'); const f = s.pic(`fig-${fig}-ok`, -370, 90, on, 1.05); q.add(f); s.each(() => { if (f.alive) f.angle = Math.sin(ctx.time.now * 2) * 5; }); const lines: Line = own ? MASTER[task % 2] : week ? MASTER[1] : text[2]; q.add(s.text(100, 150, s.fold(s.pick(lines), 38, 660), 38, INK, on));
    if (story) { q.add(s.sheet(100, 22, 700, 104, on, '#fbf3da'), s.text(100, 24, s.fold(s.pick(text[3]), 32, 650), 32, '#22506a', on + 1)); }
    const said = clean ? s.say('counted') : s.say('swaps', swaps); q.add(s.text(100, -80, said, Math.min(32, 660 / s.wide(said)), clean ? GREEN : FAINT, on)); if (pay) { const w = s.say('wage') + (full ? '' : s.say('half')), k = Math.min(34, 260 / s.wide(w)); q.add(s.text(-10, -150, w, k, INK, on), s.pic('coin', 190, -150, on, 0.95), s.sign(262, -150, '+' + pay, 44, RED, on)); hear(ctx, 'coin'); }
    const to = (scene: string, d?: object): void => { ctx.platform.mayLeave(false); ctx.goto(scene, d); }, end = fresh && no === 15; s.first = 'next'; q.button(-230, -248, 400, 96, s.say(own ? 'back' : 'shop'), 'wood', 'shop', () => end ? to('end') : to('wall', { fresh: fresh ? no : undefined })); if (end) q.button(230, -248, 400, 96, s.say('ok'), 'red', 'next', () => to('end')); else if (fresh) q.button(230, -248, 400, 96, s.say('next'), 'red', 'next', () => to('play', { clock: no + 1 })); else q.button(230, -248, 400, 96, s.say('again'), 'red', 'again', () => to('play', data));
  };
  const pause = (): void => { if (done || s.covered) return; ctx.platform.mayLeave(true); const q = new Panel(s, 620, 560, s.say('pause')), shut = (): void => { q.close(); ctx.platform.mayLeave(false); }; s.first = 'resume'; ([['resume', 'red', shut], ['help', 'green', () => { q.close(); showHelp(s, () => ctx.platform.mayLeave(false)); }], ['leave', 'wood', () => { shut(); ctx.goto('wall', {}); }]] as [string, string, () => void][]).forEach(([k, kind, fn], i) => q.button(0, 95 - i * 116, 470, 96, s.say(k), kind, k, fn)); };

  change(); if (c.id === 'station') once('pinTwo'); else if (c.id === 'cricket') tell('uneven', 7); else if (c.id === 'sun') tell('sameWay', 7);
  if (first) {
    tell('first', 9); const h = s.pic('pointer', 0, 0, L.held + 4, 0.9), e = cells[2]; s.each(() => { if (!h.alive) return; if (swaps || held || busy) { h.kill(); return; } const u = (ctx.time.now % 2.6) / 2.6, k = easeInOut(clamp(u * 1.5, 0, 1)), [x, y] = m.pins[0]; h.visible = ctx.input.device !== 'pad'; h.x = e.x + (x - e.x) * k + 8; h.y = e.y + (y - e.y) * k - 46; h.alpha = u > 0.85 ? (1 - u) / 0.15 : 1; });
  }
}
