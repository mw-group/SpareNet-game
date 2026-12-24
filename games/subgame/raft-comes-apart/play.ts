// A landing: cut, untie, take people on, look at both ways, push off. The ride itself is in raft.ts, the drawing of the whole river in map.ts.
import type { Actor, Ctx } from '../../../engine/api/core';
import { BLUE, CREAM, FRUIT, INK, clear } from './art';
import { easeBoth, Sheet, Stage } from './kit';
import { RIVERS } from './levels';
import { mapSheet, sides } from './map';
import { Raft, ride } from './raft';
import { begin, board, cells, copy, cut, go, MOST, Pilot, spare, stuck, trip, untie, waiting, WOODS, type State, type Trip, type Way, type Why, type Wood } from './rules';
import { hear, note } from './sounds';
import { AGAIN, FOLK, MUTTER, RIVERNAMES, say, W } from './words';

/** One river on its way: each landing with how the raft came and how it left. */
export interface Run { river: number; trail: { came: State; left: State }[]; came: State; now: State }
export interface Mark { bells: number; rung: number[] }
export const marks = (ctx: Ctx): Record<string, Mark> => ctx.save.get<Record<string, Mark>>('marks', {});
export const isFree = (ctx: Ctx, k: number): boolean => k === 0 || !!marks(ctx)[k - 1];
export const have = (ctx: Ctx): string[] => ctx.save.get<string[]>('have', []);
export const nextRiver = (ctx: Ctx): number => RIVERS.findIndex((_r, i) => !marks(ctx)[i]);
export const letter = (k: number, i: number, lang: number): string => (i === RIVERS[k].ways.length - 1 ? say(W.sea, lang) : String.fromCharCode(65 + i));
export const whyText = (y: Why, lang: number): string => say(W[y.kind], lang, y.n);

/** How large the raft is drawn at a landing. */
const BIG = 1.2;
const Z = { back: 0, lane: 2, sign: 4, raft: 8, shore: 6, hud: 20, text: 24, over: 100 } as const;

export function playScene(ctx: Ctx, data: unknown): void {
  const s = new Stage(ctx), given = data as { river?: number; fresh?: boolean } | undefined, t = (key: string, ...v: (string | number)[]): string => say(W[key], s.lang, ...v);
  let run = ctx.save.get<Run | null>('run', null);
  const k = given?.river ?? run?.river ?? 0;
  if (!run || run.river !== k || given?.fresh) run = { river: k, trail: [], came: begin(), now: begin() };
  const R = run, r = RIVERS[k], sea = r.ways.length - 1, pilot = new Pilot(r), name = (i: number): string => letter(k, i, s.lang), who = (g: number): string => say(FOLK[r.guests[g].who].name, s.lang), low = (x: string): string => (s.lang ? x : x[0].toLowerCase() + x.slice(1));
  if (R.now.at === sea) { ctx.goto('sea', { river: k }); return; }
  clear(ctx, 'land' + k, 'stream' + k);
  ctx.audio.music(null, { fade: 1 });
  const brook = ctx.audio.loop('brook', { volume: 0.22 });
  ctx.platform.event('level_start', { level: k + 1 });
  const side = sides(r);

  s.pic('land' + k, 0, 0, Z.back);
  let hist: State[] = [], lane = -1, busy = false, board0 = new Sheet(), talk = new Sheet(), restarts = ctx.save.get('restarts' + k, 0), quiet = 0;
  const keep = (): void => ctx.save.set('run', R);
  const into = (sheet: Sheet, fn: () => void): Sheet => { const below = s.sheet; s.sheet = sheet; fn(); s.sheet = below; return sheet; };
  const ways = (): Way[] => r.ways[R.now.at].slice().sort((a, b) => side[a.to] - side[b.to]);
  const tell = (text: string, face = -1): void => { talk.kill(); talk = into(new Sheet(), () => { const long = text.length > (s.lang ? 44 : 84); s.plate('say', 0, -494, 690, long ? 104 : 92, Z.hud); s.pic(face < 0 ? 'azhou' : 'guest' + face, -292, -478, Z.text, 0.95); s.text(48, -494, text, long ? 25 : 28, INK, Z.text, { width: 560, max: long ? 3 : 2 }); }); };

  // ───────── What one sees at a landing ─────────

  let raft: Raft;
  const draw = (): void => {
    const st = R.now, here = ways(), focus = s.where();
    board0.kill();
    board0 = into(new Sheet(), () => {
      // Above: time and bells.
      s.button(-300, 584, 92, 84, '', Z.hud, 'menu', () => pause(), { icon: 'menu', back: true });
      s.plate('say', 45, 584, 560, 76, Z.hud);
      s.pic('sun', -192, 584, Z.text, 0.8); s.text(-160, 584, t('days', r.days - st.day), 29, r.days - st.day < 3 ? '#b0482a' : INK, Z.text, { align: 'left', width: 170, max: 1 });
      s.pic('bell', 92, 586, Z.text, 0.8); s.text(124, 584, String(st.bells), 34, INK, Z.text, { align: 'left', width: 60, max: 1 });
      s.pic(st.bells >= r.goal ? 'flag' : 'noFlag', 226, 586, Z.text, 0.72); s.text(254, 584, String(r.goal), 30, INK, Z.text, { align: 'left', width: 60, max: 1 });
      here.forEach((w, i) => way(w, i, st));
      raft = new Raft(s, r, st, -26, -76, Z.raft, BIG);
      raft.logs.forEach((l, i) => {
        const p = raft.spot(i, 3), g = l.person, mine = g >= 0 && r.guests[g].from === st.at;
        const face = s.box(p.x, p.y, 104, 104, '#ffffff', Z.raft + 0.4, 12); face.alpha = 0.01;
        s.press([face], 104, 104, 'log-' + i + '-' + (l.wood ?? 'gap'), () => { if (g >= 0 && (mine || l.wood === null)) { if (mine) ashore(g); else tell(t('staysOn', who(g), name(r.guests[g].to)), r.guests[g].who); } else if (g >= 0 && cells(st) <= st.aboard.length + 1) tell(t('staysOn', who(g), name(r.guests[g].to)), r.guests[g].who); else if (l.wood) loosen(l.wood); }, { quiet: true });
        if (g >= 0) { const q = s.plate('say', p.x - 32, p.y - 36, 48, 38, Z.raft + 4); q.alpha = 0.95; s.text(p.x - 32, p.y - 36, name(r.guests[g].to), 28, FRUIT, Z.raft + 5, { width: 60, max: 1 }); }
      });
      // Lift to spare, as drops.
      const n = spare(r, st);
      s.plate(n < 0 ? 'no' : 'say', 284, -78, 116, 262, Z.sign); s.text(284, 34, t('float'), 24, INK, Z.sign + 1, { width: 108, max: 1 });
      if (n < 0) { s.pic('noDrop', 284, -58, Z.sign + 1, 1.1); s.text(284, -122, String(n), 40, '#b0482a', Z.sign + 1, { width: 100, max: 1 }); }
      else { for (let i = 0; i < 10; i++) s.pic(i < n ? 'drop' : 'noDrop', 260 + (i % 2) * 48, -2 - Math.floor(i / 2) * 41, Z.sign + 1, 0.62).alpha = i < n ? 1 : 0.5; if (n > 10) { s.plate('say', 306, -192, 62, 40, Z.sign + 2); s.text(306, -192, '+' + (n - 10), 25, BLUE, Z.sign + 3, { width: 60, max: 1 }); } }
      // The shore: a tree, and people.
      const wood = r.woods[st.at], can = st.cuts < 2 && st.day < r.days, list = waiting(r, st), room = wood.length ? 250 : 0;
      wood.forEach((w) => {
        s.pic(w === 'pine' ? 'treePine' : w === 'oak' ? 'treeOak' : 'treeBamboo', -262, -308, Z.shore + 1, 1.05); const face = s.plate(can ? 'say' : undefined, -250, -406, 210, 62, Z.shore);
        if (!can) face.alpha = 0.7;
        s.text(-250, -406, t(can ? 'cut' : 'cutNo'), 26, can ? INK : '#8a8490', Z.shore + 1, { width: 196, max: 1 });
        if (can) for (let i = 0; i < 2 - st.cuts; i++) s.pic(w, -176 + i * 14, -330 - i * 12, Z.shore + 1.2 - i * 0.1, 0.46);
        const hit = s.box(-255, -340, 216, 196, '#ffffff', Z.shore + 2, 20); hit.alpha = 0.01;
        s.press([hit], 216, 196, 'cut-' + w, () => chop(w), { quiet: true });
      });
      list.forEach((g, i) => {
        const q = r.guests[g], w = list.length > 2 && room ? 148 : 158, span = 700 - room, x = 350 - span / 2 + (i - (list.length - 1) / 2) * Math.min(w + 10, span / list.length), face = s.plate('say', x, -350, w, 196, Z.shore);
        s.pic('guest' + q.who, x + 4, -302, Z.shore + 1, 1);
        s.pic('walk', x - w / 2 + 28, -366, Z.shore + 1, 0.56); s.text(x - w / 2 + 48, -368, name(q.to), 31, FRUIT, Z.shore + 1, { align: 'left', width: 60, max: 1 });
        s.pic('bell', x + 16, -366, Z.shore + 1, 0.56); s.text(x + 36, -368, String(q.bells), 31, INK, Z.shore + 1, { align: 'left', width: 50, max: 1 });
        for (let c = 0; c < q.weight; c++) s.pic('sack', x + (c - (q.weight - 1) / 2) * 32, -416, Z.shore + 1, 0.54);
        s.press([face], w, 196, 'guest-' + g, () => aboard(g), { quiet: true });
      });
      if (!wood.length && !r.guests.some((g) => g.from === st.at)) { s.plate('say', 0, -350, 420, 110, Z.shore); s.text(0, -350, t('village') + ' ' + t('nobody'), 26, INK, Z.shore + 1, { width: 390, max: 3 }); }
      // Below: back, the river, Azhou, off.
      s.button(-290, -588, 116, 92, t('undo'), Z.hud, 'undo', () => undo(), { icon: 'undo', stack: true, size: 24 });
      s.button(-164, -588, 116, 92, t('map'), Z.hud, 'map', () => openMap(), { icon: 'map', stack: true, size: 24 });
      if (restarts > 0) s.button(-38, -588, 116, 92, t('think'), Z.hud, 'think', () => hint(), { icon: 'think', stack: true, size: 24 });
      const x = restarts > 0 ? 190 : 126, wide = restarts > 0 ? 320 : 440, good = lane >= 0 && trip(r, st, here[lane]).ok;
      s.button(x, -588, wide, 92, lane < 0 ? t('pick') : good ? t('push') : whyText(trip(r, st, here[lane]).why!, s.lang), Z.hud, 'push', () => { if (lane < 0) { choose(0); } else push(); }, { look: good ? 'primary' : undefined, size: good ? 40 : 27, first: true });
    });
    if (focus) s.focus(focus);
  };
  const way = (w: Way, i: number, st: State): void => {
    const x = i ? 186 : -186, on = lane === i, q = trip(r, st, w);
    if (on) s.plate('pick', x, 312, 340, 452, Z.lane - 1);
    w.water.forEach((v, j) => s.pic(v.kind + (v.kind === 'gorge' ? v.w + 'x' + v.l : v.n), x, w.water.length > 1 ? 366 - j * 142 : 300, Z.lane, 1));
    // The next landing on its sign.
    const wood = r.woods[w.to], folk = r.guests.map((_g, g) => g).filter((g) => r.guests[g].from === w.to), down = st.aboard.filter((g) => r.guests[g].to === w.to);
    s.plate('say', x, 488, 316, 80, Z.sign); s.pic(w.to === sea ? 'spotSea' : 'spotNow', x - 116, 488, Z.sign + 1, 0.86); s.text(x - 116, 488, name(w.to), 36, CREAM, Z.sign + 2, { width: 60, max: 1 });
    let px = x - 52; for (const v of wood) { s.pic(v === 'pine' ? 'treePine' : v === 'oak' ? 'treeOak' : 'treeBamboo', px, 488, Z.sign + 1, 0.48); px += 56; }
    for (const g of folk) { s.pic('guest' + r.guests[g].who, px, 490, Z.sign + 1, 0.58); px += 50; }
    // Who gets off there leaves bells.
    down.forEach((_g, j) => s.pic('bell', x + 130 - j * 30, 516, Z.sign + 3, 0.6));
    const bad = !q.ok, breaks = q.ok && q.broken.some((b) => b.pine), scat = q.broken.some((b) => b.bamboo > 0), text = bad ? whyText(q.why!, s.lang) : breaks ? t('breaks', q.broken.reduce((n, b) => n + b.pine, 0)) + (scat ? (s.lang ? '、' : ', ') + t('scatter') : '') : t('ok');
    s.plate(bad ? 'no' : 'yes', x, 126, 316, breaks && scat ? 74 : 56, Z.sign); if (!bad && !breaks) s.pic('tick', x - 118, 126, Z.sign + 1, 0.6);
    s.text(x + (!bad && !breaks ? 16 : 0), 126, text, 27, bad ? '#8a3418' : '#4a6420', Z.sign + 1, { width: 296, max: 2 });
    const hit = s.box(x, 330, 326, 440, '#ffffff', Z.sign + 6, 28); hit.alpha = 0.01;
    s.press([hit], 326, 440, 'lane-' + i, () => { if (lane === i && q.ok) push(); else choose(i); }, { quiet: true });
  };
  const choose = (i: number): void => {
    const here = ways(); if (busy || !here[i]) return;
    lane = i; hear(ctx, 'tap', { volume: 0.5 }); draw(); showLoss(trip(r, R.now, here[i]));
    const next = go(r, R.now, here[i]);
    if (next?.off.length) tell(t('wouldOff', next.off.map((g) => low(who(g))).join(s.lang ? '、' : ', ')), r.guests[next.off[0]].who); else if (!teach()) talk.kill();
  };
  /** Red lines on what would break. */
  const showLoss = (q: Trip): void => {
    let pine = q.broken.reduce((n, b) => n + b.pine, 0), cane = q.broken.reduce((n, b) => n + b.bamboo, 0);
    for (let i = raft.logs.length - 1; i >= 0; i--) { const l = raft.logs[i]; if ((l.wood === 'pine' && pine-- > 0) || (l.wood === 'bamboo' && cane-- > 0)) { const p = raft.spot(i, 3); board0.add(s.pic('crack', p.x, p.y, Z.raft + 1, BIG)); } }
  };

  // ───────── Doing ─────────

  const step = (n: State): void => { hist.push(R.now); R.now = n; keep(); draw(); if (lane >= 0) showLoss(trip(r, n, ways()[lane])); quiet = 0; };
  const fly = async (pic: string, x: number, y: number, x1: number, y1: number, k1 = 1, span = 0.38): Promise<void> => { const a = s.pic(pic, x, y, Z.raft + 6, BIG); await s.run(span, (e) => { const q = easeBoth(e); a.x = x + (x1 - x) * q; a.y = y + (y1 - y) * q + Math.sin(e * Math.PI) * 50; a.scaleX = a.scaleY = 1 + (k1 - 1) * q; }); a.kill(); };
  const chop = (w: Wood): void => {
    if (busy) return;
    const n = cut(r, R.now, w);
    if (!n) { hear(ctx, 'nope', { volume: 0.5 }); tell(t(cells(R.now) >= MOST ? 'full' : R.now.cuts >= 2 ? 'cutNo' : 'noDay')); return; }
    busy = true; hear(ctx, 'chop', { volume: 0.7 }); void s.run(0.24, () => undefined).then(() => hear(ctx, 'chop', { volume: 0.6, rate: 0.92 }));
    void fly(w, -262, -300, 0, -160).then(() => { busy = false; hear(ctx, w === 'bamboo' ? 'cane' : 'wood', { volume: 0.7, rate: w === 'oak' ? 0.8 : 1 }); step(n); if (!teach()) tell(say(W[w], s.lang) + (s.lang ? '：' : ': ') + t(w + 'Text')); });
  };
  const loosen = (w: Wood): void => {
    if (busy) return;
    const n = untie(R.now, w); if (!n) { hear(ctx, 'nope', { volume: 0.5 }); return; }
    const i = raft.logs.map((l) => l.wood).lastIndexOf(w), p = raft.spot(i, 3), d = i % 2 ? 1 : -1; busy = true; raft.logs[i].a.visible = false;
    hear(ctx, w === 'bamboo' ? 'cane' : 'wood', { volume: 0.6, rate: w === 'oak' ? 0.75 : 0.95 });
    void fly(w, p.x, p.y, d * 200, -236, 0.6, 0.45).then(() => { busy = false; step(n); if (!teach()) tell(t('untied')); });
  };
  const aboard = (g: number): void => {
    if (busy) return;
    const n = board(r, R.now, g); if (!n) return;
    const met = ctx.save.get<number[]>('met', []), f = r.guests[g].who; busy = true; hear(ctx, 'hop', { volume: 0.6 });
    void fly('guest' + f, 100, -300, 0, -80).then(() => { busy = false; step(n); if (!teach()) tell(met.includes(f) && (g + k) % 2 ? say(AGAIN[(f + k) % AGAIN.length], s.lang) : say(FOLK[f].hello, s.lang), f); });
  };
  const ashore = (g: number): void => { const n = copy(R.now); n.aboard = n.aboard.filter((x) => x !== g); hear(ctx, 'hop', { volume: 0.5, rate: 0.85 }); step(n); };
  const undo = (): void => {
    if (busy) return;
    if (hist.length) { R.now = hist.pop()!; hear(ctx, 'undo', { volume: 0.5 }); keep(); draw(); if (!teach()) talk.kill(); return; }
    const last = R.trail.pop(); if (!last) { hear(ctx, 'nope', { volume: 0.4 }); return; }
    R.now = last.left; R.came = last.came; hear(ctx, 'undo', { volume: 0.5 }); keep(); ctx.goto('play', { river: k });
  };
  const back = (at: number): void => { const i = R.trail.findIndex((q) => q.came.at === at); if (at !== R.now.at && i < 0) return; if (i >= 0) { R.came = R.trail[i].came; R.trail = R.trail.slice(0, i); } R.now = copy(R.came); ctx.save.set('restarts' + k, restarts + 1); keep(); ctx.goto('play', { river: k }); };

  const push = (): void => {
    const w = ways()[lane]; if (busy || !w) return;
    const q = trip(r, R.now, w), n = go(r, R.now, w);
    if (!n) { hear(ctx, 'nope', { volume: 0.5 }); return; }
    busy = true; hear(ctx, 'push', { volume: 0.7 });
    const st = R.now; R.trail.push({ came: R.came, left: st }); R.now = n.state; R.came = copy(n.state); keep(); brook.stop(0.5);
    s.open(() => { void ride(s, r, k, st, w, q).then(() => arrive(n.rang, n.off)); });
  };
  /** Who gets off, with the bells; then the scene is made anew for the next landing. */
  const arrive = (rang: number[], off: number[]): void => {
    const met = ctx.save.get<number[]>('met', []), own = have(ctx); let gift = '';
    for (const g of rang) if (!met.includes(r.guests[g].who)) met.push(r.guests[g].who);
    ctx.save.set('met', met);
    if (rang.length && k >= 1 && !own.includes('rope')) { own.push('rope'); gift = 'gotRope'; } else if (rang.length && k >= 3 && !own.includes('reed')) { own.push('reed'); gift = 'gotReed'; }
    ctx.save.set('have', own);
    if (!rang.length && !off.length) { ctx.goto('play', { river: k }); return; }
    s.open((close) => {
      const z = Z.over, all = [...rang, ...off], h = Math.min(250, 860 / all.length);
      s.plate('veil', 0, 0, 720, 1280, z);
      s.pic('spotNow', 0, 540, z + 1, 1.3); s.text(0, 540, name(R.now.at), 50, CREAM, z + 2, { width: 90, max: 1 });
      all.forEach((g, i) => {
        const y = 400 - i * h - (all.length < 3 ? 60 : 0), q = r.guests[g], ok = i < rang.length; s.pic('guest' + q.who, -262, y, z + 2, 1.3);
        s.plate('say', 66, y, 520, Math.min(h - 24, 176), z + 1);
        s.text(66, y + (ok ? 30 : 0), ok ? say(FOLK[q.who].thanks, s.lang) : t('off', who(g), name(q.to)), 28, INK, z + 2, { width: 480, max: 3 });
        if (ok) { for (let b = 0; b < q.bells; b++) { const e = s.pic('bell', 66 + (b - (q.bells - 1) / 2) * Math.min(40, 460 / q.bells), y - Math.min(h - 24, 176) / 2 + 30, z + 3, 0.56); e.alpha = 0; void s.run(0.16, (v) => { e.alpha = v; }, 0.4 + i * 0.5 + b * 0.05); } void s.run(0.1, () => undefined, 0.4 + i * 0.5).then(() => note(ctx, k, g)); }
      });
      if (gift) { s.plate('yes', 0, -390, 660, 140, z + 1); s.pic(gift === 'gotRope' ? 'rope' : 'reed', -274, -390, z + 2, 1.3); s.text(50, -390, t(gift), 27, INK, z + 2, { width: 500, max: 4 }); }
      s.button(0, -540, 420, 110, t('goOn'), z + 1, 'next', () => { close(); ctx.goto('play', { river: k }); }, { look: 'primary', size: 42, first: true, back: true });
    });
  };

  // ───────── Azhou ─────────

  const hint = (): void => {
    if (busy) return;
    if (pilot.best(R.now) < 0) { let to = 0; for (let i = R.trail.length - 1; i >= 0; i--) if (pilot.best(R.trail[i].came) >= 0) { to = R.trail[i].came.at; break; } if (pilot.best(R.came) >= 0) to = R.now.at; tell(t('hintLost', name(to))); return; }
    // First the thought from the sea upwards, then what to do here.
    if (quiet++ === 0 && R.now.at > 0) {
      let st = R.now, lake = 0, at = -1, wood = -1; const line: number[] = [st.at];
      while (st.at !== sea) { const q = pilot.step(st)!, w = r.ways[st.at].find((v) => v.to === q.to)!; for (const v of w.water) if (v.kind === 'lake') { lake = v.n; at = st.at; } let n = copy(st); for (const c of q.cuts) { n[c]++; n.day++; } for (const c of WOODS) n[c] -= q.leave[c]; n.aboard.push(...q.board); n = go(r, n, w)!.state; st = n; line.push(st.at); }
      for (const i of line) if (i <= at && r.woods[i].some((c) => c !== 'bamboo')) wood = i;
      if (lake && wood >= 0) { tell(t('hintLast', lake, name(wood))); return; }
    }
    const q = pilot.step(R.now)!, parts: string[] = [];
    for (const c of q.cuts) parts.push(t('hintCut', low(say(W[c], s.lang))));
    for (const c of WOODS) if (q.leave[c]) parts.push(t('hintLeave', low(say(W[c], s.lang))) + (q.leave[c] > 1 ? ' ×' + q.leave[c] : ''));
    for (const g of q.board) parts.push(t('hintBoard', low(who(g))));
    parts.push(t('hintGo', name(q.to))); const line = parts.join(s.lang ? '、' : ', '); tell(line[0].toUpperCase() + line.slice(1) + (s.lang ? '。' : '.'));
  };
  let finger: Actor | null = null;
  const point = (x: number, y: number): void => { const f = finger = board0.add(s.pic('finger', x + 10, y - 46, Z.raft + 9, 1)); let c = 0; board0.add(ctx.world.spawn({ x: 0, y: 0, update: (_a, dt) => { if (!f.alive) return; c += dt; f.y = y - 46 + Math.max(0, Math.sin(c * 3)) * 12; } })); };
  /** The first landings, and the first time each kind of water lies ahead. */
  const teach = (): boolean => {
    finger = null;
    const st = R.now;
    if (k === 0 && !R.trail.length) {
      if (cells(st) > 3) { const i = raft.logs.findIndex((l) => l.wood === 'oak' && l.person === -2), p = raft.spot(Math.max(0, i), 3); tell(t('tipOak')); point(p.x, p.y); }
      else if (lane !== 0) { tell(t('tipWay')); point(-186, 280); } else { tell(t('tipPush')); point(126, -560); }
      return true;
    }
    if (k === 0 && R.trail.length === 1 && st.at === 1 && !st.aboard.length) { tell(t('tipBoard'), 0); return true; }
    if (k === 0 && r.woods[st.at].includes('bamboo') && !st.cuts && !ctx.save.get('seenCut', false)) { ctx.save.set('seenCut', true); tell(t('tipCut')); return true; }
    if (hist.length || lane >= 0) return false;
    const seen = ctx.save.get<string[]>('seen', []);
    for (const w of ways()) for (const v of w.water) if (v.kind !== 'gorge' && !seen.includes(v.kind)) { ctx.save.set('seen', [...seen, v.kind]); tell(t(v.kind === 'lake' ? 'tipLake' : v.kind === 'shoal' ? 'tipShoal' : 'tipReef')); return true; }
    return false;
  };

  // ───────── Menus ─────────

  const openMap = (lost = false): void => { if (busy) return; ctx.platform.mayLeave(true); hear(ctx, 'page', { volume: 0.5 }); s.open((close) => mapSheet(s, { river: k, run: R, lost: lost, close: close, back: back, name: name, who: who }), () => ctx.platform.mayLeave(false)); };
  const pause = (): void => {
    ctx.platform.mayLeave(true);
    s.open((close) => {
      const z = Z.over; s.plate('veil', 0, 0, 720, 1280, z); s.pic('azhou', 0, 420, z + 1, 2.2);
      s.print(0, 250, t('pause'), 64, INK, z + 1, 640); s.text(0, 160, say(RIVERNAMES[k], s.lang) + (s.lang ? '　' : '. ') + t('goalText', r.goal, r.best), 28, INK, z + 1, { width: 600, max: 3 });
      s.button(0, 20, 480, 108, t('resume'), z + 1, 'resume', close, { look: 'primary', size: 42, first: true, back: true });
      s.button(0, -110, 480, 96, t('again'), z + 1, 'again', () => { ctx.save.set('restarts' + k, restarts + 1); ctx.goto('play', { river: k, fresh: true }); }, { size: 32 });
      s.button(0, -224, 480, 96, t('toRivers'), z + 1, 'rivers', () => ctx.goto('rivers'), { size: 32 });
    }, () => ctx.platform.mayLeave(false));
  };
  s.sheet.add(ctx.world.spawn({ x: 0, y: 0, update: () => {
    if (s.depth > 0 || busy) return;
    const { input } = ctx;
    if (input.pressed('undo')) undo(); else if (input.pressed('map')) openMap();
    else { const w = r.woods[R.now.at][0]; if (w && input.pressed('cut')) chop(w); if (input.pressed('left')) choose(0); if (input.pressed('right')) choose(1); }
  } }));

  keep(); draw();
  if (!teach()) { const n = waiting(r, R.now); tell(R.trail.length % 3 === 2 && !n.length ? say(MUTTER[(R.trail.length + k) % MUTTER.length], s.lang) : say(MUTTER[(R.trail.length * 3 + k) % MUTTER.length], s.lang)); }
  if (stuck(r, R.now)) { restarts++; ctx.save.set('restarts' + k, restarts); void s.run(0.7, () => undefined).then(() => openMap(true)); }
}
