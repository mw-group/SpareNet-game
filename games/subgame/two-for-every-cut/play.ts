// One wall: choose a shoot, see what three turns will make of it, cut or let it grow.
import type { Actor } from '../../../engine/api/core';
import { fold, look, out, type Btn, type Stage } from './kit';
import { WALLS } from './levels';
import { DX, DY, fromCode, Garden, MOST, wayAct, type Act, type Step, type Wall } from './rules';
import { hear, music } from './sounds';
import { angleOf, isOpen, load, Plants, store, tipAt, WallView, type ToolName } from './view';
import { helpSheet } from './sheets';
import { CHAT, LESSONS, NEIGHBOURS, type Line } from './words';

export interface PlayData { wall?: number; own?: number; past?: Act[]; stop?: number }

export function play(s: Stage, data: unknown): void {
  const { ctx } = s, d = (data ?? {}) as PlayData, saved = load(ctx);
  const own = d.own !== undefined, index = d.wall ?? 0;
  const l: Wall = own ? fromCode(saved.own[d.own!].code)! : WALLS[index];
  const g = new Garden(l);
  const TOP = 592;
  music(ctx, 'street');
  s.pic('bg-day', 0, 0, -5);
  const v = new WallView(s, l.w, l.h, 92, 664, 764), k = v.cell / 94;
  v.furnish(l, saved.glaze);
  const plants = new Plants(v), tipSeg: number[] = [-1];
  let greySeg = -1;
  ctx.platform.event('level_start', { level: own ? 100 + d.own! : index + 1 });

  // ── Head of the page
  s.button({ x: -306, y: TOP, w: 78, h: 72, icon: 'i-menu', kind: 'quiet', id: 'pause', go: () => pause() });
  s.sign(own ? s.say('mine', d.own! + 1) : s.say('wall', index + 1), 0, TOP + 8, 44);
  const days: Actor[] = [];
  const dayW = Math.min(40, 600 / l.turns);
  for (let i = 0; i < l.turns; i++) days.push(s.pic('day', (i - (l.turns - 1) / 2) * dayW, TOP - 62, 20, { w: 38 }));
  const left = s.text(s.say('turns', l.turns), 344, TOP + 7, 34, { align: 'right', fit: 230 });
  const showDays = (): void => { days.forEach((a, i) => { const gone = i < g.turn; if (gone && !a.state['gone']) { a.state['gone'] = true; a.setImage(look(ctx, 'day-gone')); s.fx.burst({ image: undefined, look: 'leaf', count: 1, life: 0.9, speed: 40, gravity: 160, size: 22, color: '#d8b04a', spin: 160, alpha: [1, 1, 0] }, a.x, a.y); } }); left.setText(s.say('turns', g.left)); };

  // ── Somebody says something
  let talk: Actor[] = [], talkT = 0;
  const tell = (who: number, text: string, seconds = 5): void => {
    for (const a of talk) a.kill();
    const y = -386, t = fold(text, 28, 510);
    talk = [s.pic('bubble', 22, y, 24, { w: 620 }), who === 2 ? s.pic('cat', -300, y + 4, 25, { w: 92 }) : s.pic('head-' + who, -300, y, 25, { w: 112 }), s.text(t, 48, y, 28, { layer: 26 })];
    talkT = seconds;
    const all = talk;
    void s.run(0.25, (e) => { for (const a of all) if (a.alive) a.alpha = e; });
  };
  s.each((dt) => { if (talkT > 0 && (talkT -= dt) <= 0) { const all = talk; talk = []; void s.run(0.3, (e) => { for (const a of all) if (a.alive) a.alpha = 1 - e; }).then(() => all.forEach((a) => a.kill())); } });

  // ── Heads of the shoots, the drop on the next one
  let heads: Actor[] = [], drop: Actor | null = null, kudzuHead: Actor | null = null;
  const showHeads = (): void => {
    for (const a of heads) a.kill();
    heads = g.tips.map((t, i) => { const [x, y] = tipAt(v, g, i); return s.pic(g.lives(t) ? 'tip' : 'tip-shut', x, y, 18, { w: 82 * k, angle: angleOf(t.d) }); });
    const n = g.next();
    if (n >= 0) { const [x, y] = tipAt(v, g, n); drop ??= s.pic('drop', x, y, 19, { w: 24 * Math.max(0.8, k) }); drop.visible = true; drop.x = x + 8 * k; drop.y = y - 26 * k; } else if (drop) drop.visible = false;
    if (g.kudzu) { const [x, y] = v.xy(g.kudzu.x, g.kudzu.y); kudzuHead ??= s.pic('tip-kudzu', x, y, 13, { w: 62 * k }); kudzuHead.x = x + DX[g.kudzu.d] * 14 * k; kudzuHead.y = y + DY[g.kudzu.d] * 14 * k; kudzuHead.angle = angleOf(g.kudzu.d); }
  };
  s.each(() => {
    if (drop) drop.scaleX = drop.scaleY = 1 + Math.sin(s.now * 3) * 0.06;
    heads.forEach((a, i) => { const z = i === pick && mode === 'cut' ? 1.28 + Math.sin(s.now * 6) * 0.07 : 1; a.scaleX = a.scaleY = z; });
    plants.sway(s.now);
  });

  // ── Looking ahead
  let ghost: Actor[] = [];
  const wipe = (): void => { for (const a of ghost) a.kill(); ghost = []; };
  const ahead = (a: Act): void => {
    wipe();
    if (!g.can(a)) return;
    const h = g.copy(), log: Step[] = [];
    if (a && 'cut' in a) {
      const t = g.tips[a.cut];
      for (const e of [7, 1]) { const dd = (t.d + e) % 8; for (let q = 1; g.free(t.x + DX[dd] * q, t.y + DY[dd] * q); q++) for (const u of [0.66, 0.33, 0]) { const [x, y] = v.xy(t.x + DX[dd] * (q - u), t.y + DY[dd] * (q - u)); ghost.push(s.pic('aim', x, y, 17, { w: 10, alpha: 0.75 })); } }
    }
    for (let i = 0; i < 3 && !h.over; i++) h.play(i ? null : a, log);
    for (const q of log) {
      const [ax, ay] = v.at(q.from), [bx, by] = v.at(q.to), grey = q.kind === 'kudzu';
      for (const u of [0.35, 0.7, 1]) ghost.push(s.pic(grey ? 'dot-kudzu' : 'dot', ax + (bx - ax) * u, ay + (by - ay) * u, 17, { w: 15, alpha: 0.9 }));
      if (q.kind === 'grow' && q.window) ghost.push(s.pic('warn', bx, by, 18, { w: v.cell * 1.1 }));
      if (q.pot) ghost.push(grey ? s.pic('warn', bx, by, 18, { w: v.cell * 1.1 }) : s.pic('flower-' + (q.to % 6), bx, by + 20 * k, 18, { w: 46 * k, alpha: 0.6 }));
    }
    for (const t of h.tips) { const [x, y] = v.xy(t.x, t.y); ghost.push(s.pic('dot-end', x, y, 18, { w: 26 })); }
  };

  // ── Choosing
  let mode: 'cut' | 'twine' | 'bud' = 'cut', pick = -1, way = 0, busy = true, done = false;
  let tool: ToolName | '' = saved.with, left2 = tool === 'twine' ? 2 : 1;
  const acts: Act[] = [];
  const ring = s.pic('pick', 0, 0, 16, { w: 84 * k }); ring.visible = false;
  let arrows: Actor[] = [];
  const oldCells = (): number[] => { const o: number[] = []; g.cell.forEach((_, c) => { if ([0, 1, 2, 3, 4, 5, 6, 7].some((e) => g.can({ bud: c, d: e }))) o.push(c); }); return o; };
  const chosen = (): Act => (mode === 'cut' ? { cut: pick } : mode === 'twine' ? { tie: pick, way: way < 0 ? -1 : 1 } : { bud: pick, d: way });
  const show = (): void => {
    for (const a of arrows) a.kill(); arrows = [];
    wipe();
    ring.visible = pick >= 0;
    if (pick < 0) return;
    if (mode === 'bud') {
      const [x, y] = v.at(pick); ring.x = x; ring.y = y;
      for (let e = 0; e < 8; e++) if (g.can({ bud: pick, d: e })) { const r = v.cell * 0.8 / Math.hypot(DX[e], DY[e]); const a = s.pic('tip', x + DX[e] * r, y + DY[e] * r, 21, { w: (e === way ? 62 : 44) * k, angle: angleOf(e), alpha: e === way ? 1 : 0.6 }); arrows.push(a); }
    } else {
      const [x, y] = tipAt(v, g, pick); ring.x = x; ring.y = y;
      if (mode === 'twine') { const t = g.tips[pick], [cx, cy] = v.xy(t.x, t.y); for (const e of [-1, 1]) { const q = (t.d + e + 8) % 8, r = v.cell * 0.95 / Math.hypot(DX[q], DY[q]); arrows.push(s.pic('tip', cx + DX[q] * r, cy + DY[q] * r, 21, { w: (e === way ? 62 : 44) * k, angle: angleOf(q), alpha: e === way ? 1 : 0.6 })); } }
    }
    if (mode === 'cut' || way !== 0 || mode === 'bud') ahead(chosen());
  };
  const unpick = (): void => { pick = -1; show(); };
  const free = (kind: 'down' | 'move' | 'up', x: number, y: number): void => {
    if (busy || done || kind === 'up') return;
    if (kind === 'move' && (mode !== 'cut' || ctx.input.device === 'touch')) return;
    if (mode === 'bud') {
      if (pick >= 0) {
        const [cx, cy] = v.at(pick), r = Math.hypot(x - cx, y - cy);
        if (r > v.cell * 0.4 && r < v.cell * 1.5) { const e = Math.round((90 - Math.atan2(y - cy, x - cx) * 180 / Math.PI) / 45 + 8) % 8; if (g.can({ bud: pick, d: e })) { if (e === way) void act(chosen()); else { way = e; show(); } return; } }
      }
      const c = v.cellAt(x, y);
      if (c >= 0 && oldCells().includes(c)) { pick = c; way = [0, 1, 2, 3, 4, 5, 6, 7].find((e) => g.can({ bud: c, d: e }))!; show(); } else cancelTool();
      return;
    }
    if (mode === 'twine' && pick >= 0) {
      for (const a of arrows) if (Math.hypot(x - a.x, y - a.y) < v.cell * 0.42) { const e = arrows.indexOf(a) ? 1 : -1; if (e === way) void act(chosen()); else { way = e; show(); } return; }
    }
    let best = -1, near = Math.max(46, v.cell * 0.72);
    g.tips.forEach((_, i) => { const [a, b] = tipAt(v, g, i), r = Math.hypot(x - a, y - b) - (i === pick ? 6 : 0); if (r < near) { near = r; best = i; } });
    if (kind === 'move') { if (best !== pick) { pick = best; show(); } return; }
    if (best < 0) { if (mode === 'twine') cancelTool(); else unpick(); return; }
    if (mode === 'twine') { pick = best; way = -1; show(); return; }
    if (best === pick) void act({ cut: pick });
    else { pick = best; hear(ctx, 'tap', { volume: 0.4 }); show(); }
  };
  s.scope.free = free;
  s.scope.keys = (dx, dy, ok) => {
    if (busy || done) return true;
    if (dy < 0 && mode !== 'bud') { if (!inRow) { inRow = true; unpick(); s.focus('grow'); } return false; }
    if (inRow && dy > 0) { inRow = false; pick = pick < 0 ? 0 : pick; show(); return true; }
    if (inRow) return false;
    if (dx) {
      if (mode === 'bud') { const o = oldCells(); pick = o[(Math.max(0, o.indexOf(pick)) + dx + o.length) % o.length]; way = [0, 1, 2, 3, 4, 5, 6, 7].find((e) => g.can({ bud: pick, d: e }))!; }
      else { pick = pick < 0 ? 0 : (pick + dx + g.tips.length) % g.tips.length; if (mode === 'twine') way = -1; }
      show();
    } else if (dy) { if (mode === 'bud') { do way = (way + dy + 8) % 8; while (!g.can({ bud: pick, d: way })); show(); } else if (mode === 'twine') { way = -way; show(); } }
    if (ok) { if (pick < 0) { pick = 0; show(); } else void act(chosen()); }
    return true;
  };
  let inRow = false;

  // ── The row of buttons
  const Y = -524;
  s.button({ x: 0, y: Y, w: 270, h: 104, label: s.say('grow'), icon: 'leaf', id: 'grow', size: 36, go: () => { void act(null); }, hold: (on) => { if (busy || done) return; if (on) { unpick(); ahead(null); } else wipe(); } });
  s.button({ x: -196, y: Y, w: 92, h: 92, icon: 'i-again', kind: 'quiet', id: 'again', go: () => again(false) });
  const lastCut = (): number => { const p = d.past ?? []; let i = Math.min(p.length, d.stop ?? p.length); while (--i >= 0) if (p[i]) return i; return -1; };
  const beforeB = s.button({ x: -300, y: Y, w: 92, h: 92, icon: 'i-before', kind: 'quiet', id: 'before', off: lastCut() < 0, go: () => again(true) });
  const toolB: Btn | null = saved.tools.length ? s.button({ x: 196, y: Y, w: 92, h: 92, icon: tool ? 'i-' + tool : 'i-back', kind: 'quiet', id: 'tool', off: !tool, go: () => useTool() }) : null;
  if (saved.tools.length) { const n = s.text(tool ? '×' + left2 : '', 226, Y - 30, 22, { layer: 46 }); s.each(() => n.setText(tool && left2 ? '×' + left2 : '')); }
  s.button({ x: saved.tools.length ? 300 : 210, y: Y, w: 92, h: 92, label: '?', kind: 'quiet', id: 'help', size: 44, go: () => helpSheet(s) });
  if (saved.tools.length > 1) toolB?.enable(true);

  function cancelTool(): void { mode = 'cut'; way = 0; unpick(); }
  function useTool(): void {
    if (busy || done) return;
    if (mode !== 'cut') { cancelTool(); return; }
    if (acts.length === 0 && saved.tools.length > 1) { chooseTool(); return; }
    startTool();
  }
  function startTool(): void {
    if (!tool || left2 < 1) { tell(0, s.say('toolGone'), 3); hear(ctx, 'nope'); return; }
    if (tool === 'rice') { void act({ feed: true }); return; }
    mode = tool; pick = -1; way = 0; show(); tell(0, s.say(tool === 'twine' ? 'twineTip' : 'budTip'), 6);
    if (s.byKeys) { inRow = false; pick = tool === 'bud' ? oldCells()[0] : 0; way = tool === 'twine' ? -1 : [0, 1, 2, 3, 4, 5, 6, 7].find((e) => g.can({ bud: pick, d: e }))!; show(); }
  }
  function chooseTool(): void {
    const o = s.open({ w: 640, h: 760, back: () => o.close() });
    s.text(s.say('oneTool'), 0, 316, 26, { fit: 560, layer: 43 });
    saved.tools.forEach((t, i) => {
      const y = 196 - i * 164;
      s.face('tile', 0, y, 590, 150, 2);
      s.pic('i-' + t, -220, y, 43, { w: 66 });
      s.text(s.say(t), -170, y + 42, 30, { align: 'left', layer: 43 });
      s.text(fold(s.say(t + 'Do'), 24, 300), -170, y - 22, 24, { align: 'left', layer: 43 });
      s.button({ x: 214, y, w: 130, h: 80, label: s.say(t === tool ? 'brought' : 'bring'), kind: t === tool ? 'quiet' : 'main', id: t, go: () => { tool = t; saved.with = t; store(ctx, saved); left2 = t === 'twine' ? 2 : 1; o.close(); ctx.goto('play', { ...d }); } });
    });
    s.button({ x: 0, y: -314, w: 280, h: 86, label: s.say(tool ? 'go' : 'close'), kind: 'quiet', id: 'usenow', go: () => { o.close(); if (tool) startTool(); } });
  }

  // ── A turn
  const pace = { grow: 0.2, kudzu: 0.16 };
  async function act(a: Act, quick = false): Promise<void> {
    if (busy && !quick) return;
    if (!g.can(a)) { hear(ctx, 'nope'); if (g.tips.length >= MOST) tell(0, s.say('full'), 3); return; }
    busy = true;
    const tipNow = pick;
    pick = -1; show();
    if (a && !('cut' in a)) { left2--; if (!quick) hear(ctx, 'tool'); }
    mode = 'cut';
    acts.push(a);
    if (a && 'cut' in a) {
      const [x, y] = tipAt(v, g, a.cut), t = g.tips[a.cut], [cx, cy] = v.xy(t.x, t.y);
      const mk = s.pic('mark', cx, cy, 13, { w: 26 * k, alpha: 0 }); void s.wait(0.6).then(() => { if (mk.alive) mk.alpha = 0.5; });
      if (!quick) {
        const sc = s.pic('scissors', x + 60, y - 70, 30, { w: 84, angle: 40 });
        await s.run(0.16, (e) => { sc.x = x + 60 - 48 * e; sc.y = y - 70 + 40 * e; sc.alpha = Math.min(1, e * 2); }, out);
        sc.setImage(look(ctx, 'scissors-shut')); hear(ctx, 'snip');
        s.fx.burst({ look: 'leaf', count: 5, life: [0.8, 1.3], speed: [40, 130], angle: 90, spread: 160, gravity: 220, drag: 1.2, size: [20, 16], color: ['#b5cf62', '#7fa650'], pickColor: true, spin: [80, 240], alpha: [1, 1, 0] }, x, y);
        void s.run(0.25, (e) => { sc.alpha = 1 - e; sc.x += 1.5; }).then(() => sc.kill());
      }
      tipSeg.splice(a.cut, 1, tipSeg[a.cut], tipSeg[a.cut]);
    }
    if (a && 'bud' in a) tipSeg.push(-1);
    const alive = g.tips.filter((t) => g.lives(t)).length, log: Step[] = [];
    const before = g.copy(); if (a && 'cut' in a) { const t = before.tips[a.cut]; before.tips.splice(a.cut, 1, { ...t, d: (t.d + 7) % 8 }, { ...t, d: (t.d + 1) % 8 }); }
    g.play(a, log);
    plants.redraw(plants.segs.length);
    // The heads as they stand after the cut and before growing.
    for (const h of heads) h.kill(); heads = [];
    heads = before.tips.map((t, i) => { const [x, y] = tipAt(v, before, i); return s.pic(before.lives(t) ? 'tip' : 'tip-shut', x, y, 18, { w: 82 * k, angle: angleOf(t.d) }); });
    if (drop) drop.visible = false;
    for (const q of log) {
      const grey = q.kind === 'kudzu', up = q.kind === 'kudzu' ? greySeg : tipSeg[q.tip];
      const i = plants.add(q.from, q.to, up, grey);
      if (q.kind === 'kudzu') greySeg = i; else tipSeg[q.tip] = i;
      const [ax, ay] = v.at(q.from), [bx, by] = v.at(q.to), hd = q.kind === 'kudzu' ? kudzuHead : heads[q.tip], ang = Math.atan2(by - ay, bx - ax);
      if (!quick) hear(ctx, grey ? 'kudzu' : 'rustle', { volume: 0.4 });
      if (hd && !quick) { const r = v.cell * (grey ? 0.15 : 0.34); void s.run(pace[q.kind], (e) => { hd.x = ax + (bx - ax) * e + Math.cos(ang) * r; hd.y = ay + (by - ay) * e + Math.sin(ang) * r; hd.angle = ang * 180 / Math.PI; }); }
      await plants.grow(i, quick ? 0 : pace[q.kind]);
      if (q.kind === 'grow' && q.pot) { v.bloom(q.to); hear(ctx, 'bloom'); if (!quick) await s.wait(0.3); }
      if (q.kind === 'grow' && q.window) { v.panes.get(q.to)?.setImage(look(ctx, 'pane-lit')); s.pic('warn', bx, by, 18, { w: v.cell * 1.1 }); hear(ctx, 'window'); }
      if (grey && q.pot) s.pic('warn', bx, by, 18, { w: v.cell * 1.1 });
    }
    showDays(); showHeads();
    if (!quick && !g.over && !saved.helped && g.tips.filter((t) => g.lives(t)).length < alive) { saved.helped = 1; store(ctx, saved); tell(1, s.say('stopped')); }
    beforeB.enable(lastCut() >= 0);
    if (g.over) { await end(); return; }
    if (!quick) busy = false;
    if (s.byKeys && !inRow && a) { pick = Math.min(Math.max(0, tipNow), g.tips.length - 1); show(); }
  }

  function again(before: boolean): void {
    const past = acts.some((a) => a) || !d.past ? acts : d.past;
    if (!before) { ctx.goto('play', { wall: d.wall, own: d.own, past, stop: past.length }); return; }
    const p = acts.length && !busy || done ? acts : d.past ?? acts; let i = done || acts.length ? p.length : d.stop ?? p.length;
    while (--i >= 0 && !p[i]);
    if (i < 0) { ctx.goto('play', { wall: d.wall, own: d.own }); return; }
    ctx.goto('play', { wall: d.wall, own: d.own, past: p.slice(0, i + 1), stop: i, replay: true });
  }

  // ── The end
  async function end(): Promise<void> {
    done = true; busy = true; wipe();
    for (const h of heads) h.kill(); heads = []; if (drop) drop.visible = false;
    const won = g.won;
    ctx.platform.event('level_end', { level: own ? 100 + d.own! : index + 1, won, turns: g.turn });
    if (won) {
      hear(ctx, 'win');
      // The turns left over: leaves cover the wall, a petal for each.
      for (let i = g.turn; i < l.turns; i++) { const a = days[i]; await s.run(0.16, (e) => { a.y = TOP - 62 - e * 60; a.alpha = 1 - e; }); const gr = plants.leaves(); for (let n = 0; n < 5 && gr.length; n++) { const q = gr[Math.floor(ctx.random.next() * gr.length)], z = 0.5 * k; const f = s.pic('leaf-young', q.x + (ctx.random.next() - 0.5) * v.cell, q.y + (ctx.random.next() - 0.5) * v.cell, 12, { angle: ctx.random.next() * 360 }); void s.run(0.4, (e) => { if (f.alive) f.scaleX = f.scaleY = Math.max(0.01, e * z); }); } hear(ctx, 'petal', { volume: 0.35, rate: 1 + (i - g.turn) * 0.08 }); }
      s.fx.burst('leaves', 0, 100, { scale: 1.4 });
      for (const f of v.panes.values()) f.setImage(look(ctx, 'pane-lit'));
      await s.wait(0.7);
      wonSheet();
    } else {
      hear(ctx, 'lose');
      if (!own) { saved.fails[index] = (saved.fails[index] ?? 0) + 1; store(ctx, saved); }
      for (const a of plants.leaves()) if (a.alive) a.setImage(look(ctx, 'leaf-cold'));
      s.fx.burst({ look: 'leaf', count: 22, life: [1.2, 2.2], speed: [120, 260], angle: 10, spread: 40, area: 260, gravity: 60, size: [22, 18], color: ['#d8b04a', '#c9844a'], pickColor: true, spin: [80, 220], alpha: [0, 1, 1, 0] }, -120, 100);
      await s.wait(1.3);
      lostSheet();
    }
  }
  function lostSheet(): void {
    const why = g.hurt ? 'window' : g.lost ? 'taken' : 'cold';
    s.open({ w: 640, h: 440, y: -386, dim: 0.35 });
    s.pic(g.hurt ? 'head-1' : g.lost ? 'cat' : 'head-0', -240, -268, 43, { w: 120 });
    s.sign(s.say(why), 60, -258, 40, { fit: 430, layer: 43 });
    s.text(`${g.got} / ${l.pots.length}`, 60, -306, 26, { layer: 43 });
    s.button({ x: 0, y: -392, w: 560, h: 92, label: s.say('before'), icon: 'i-before', kind: 'main', id: 'before', size: 32, off: !acts.some((a) => a), go: () => again(true) });
    s.button({ x: -146, y: -500, w: 268, h: 86, label: s.say('again'), kind: 'quiet', id: 'again', go: () => again(false) });
    s.button({ x: 146, y: -500, w: 268, h: 86, label: s.say(own ? 'own' : 'street'), kind: 'quiet', id: 'street', go: () => leave() });
    if (s.byKeys) s.focus('before');
  }
  function wonSheet(): void {
    const turns = g.turn, was = own ? saved.own[d.own!].best : saved.best[index], first = !was;
    let gain = 0, water = false;
    if (own) { if (!was || turns < was) saved.own[d.own!].best = turns; }
    else {
      const worth = l.pots.length + l.turns - turns;
      gain = Math.max(0, worth - (saved.gain[index] ?? 0));
      saved.gain[index] = Math.max(worth, saved.gain[index] ?? 0); saved.petals += gain;
      if (!was || turns < was) saved.best[index] = turns;
      saved.fails[index] = 0;
      water = turns <= l.best + 1;
    }
    if (water) saved.watered[index] = true;
    const finale = !own && !saved.ended && WALLS.every((_, i) => saved.best[i]);
    if (finale) saved.ended = true;
    store(ctx, saved);
    if (!own) ctx.platform.rank.submit(saved.gain.reduce((a, b) => a + (b || 0), 0));
    s.open({ w: 640, h: 900, dim: 0.5 });
    s.sign(s.say('woken'), 0, 372, 56, { fit: 560, layer: 43, color: '#4f7540' });
    // The neighbour's window.
    const who = own ? 2 : index, X = 0, Yw = 176;
    s.pic('pane-lit', X, Yw, 41, { w: 300 });
    if (own) s.pic('cat', X, Yw - 12, 43, { w: 170 });
    else {
      const face = s.pic('head-' + (water ? who : index % 2), X, Yw - 26, 43, { w: 190 });
      void s.run(0.5, (e) => { face.y = Yw - 90 + 66 * e; face.alpha = e; }, out);
      if (water) { const can = s.pic('can', X - 116, Yw + 4, 44, { w: 120, alpha: 0 }); void s.wait(0.6).then(() => s.run(0.4, (e) => { can.alpha = e; can.angle = 26 * e; })).then(() => { hear(ctx, 'water'); if (can.alive) s.fx.burst({ look: 'drop', count: 16, life: [0.5, 0.9], speed: [40, 90], angle: 230, spread: 40, gravity: 420, size: [13, 8], color: ['#dff1f8', '#8cc7de'] }, X - 172, Yw + 6, { layer: 120 }); }); }
    }
    const line: Line = own ? CHAT[3][1] : water ? NEIGHBOURS[index] : CHAT[index % 2 ? 1 + (index % 4 > 1 ? 1 : 0) : 0][1];
    s.text(fold(line[s.lang], 28, 540), 0, -8, 28, { fit: 560, layer: 43 });
    s.text(s.say('used', turns, l.best), 0, -84, 26, { layer: 43, fit: 540 });
    if (!first) s.text(s.say('record', Math.min(was, turns)), 0, -122, 24, { layer: 43, color: '#8c746a' });
    if (gain) { s.pic('petal', -46, -174, 43, { w: 52 }); s.sign('+' + gain, 26, -172, 46, { layer: 43, color: '#c95d70' }); s.fx.burst({ look: 'leaf', count: 14, life: [1, 1.8], speed: [60, 200], angle: 90, spread: 140, gravity: 120, size: [20, 14], color: ['#e98a9b', '#f7c4c8'], pickColor: true, spin: [60, 200] }, 0, -170, { layer: 122 }); }
    const more = !own && index < 23;
    if (finale) s.button({ x: 0, y: -262, w: 520, h: 96, label: s.say('street'), id: 'next', go: () => ctx.goto('street', { finale: true }) });
    else if (more) s.button({ x: 0, y: -262, w: 520, h: 96, label: s.say('next'), id: 'next', go: () => (isOpen(saved, index + 1) ? ctx.goto('play', { wall: index + 1 }) : leave()) });
    else s.button({ x: 0, y: -262, w: 520, h: 96, label: s.say(own ? 'own' : 'street'), id: 'next', go: () => leave() });
    const alone = !own && !more; // the big button already leads to the street
    s.button({ x: alone ? 0 : -134, y: -368, w: 252, h: 84, label: s.say('again'), kind: 'quiet', id: 'again', go: () => again(false) });
    if (!alone) s.button({ x: 134, y: -368, w: 252, h: 84, label: s.say(own ? 'toTitle' : 'street'), kind: 'quiet', id: 'street', go: () => (own ? ctx.goto('title') : leave()) });
    if (s.byKeys) s.focus('next');
  }
  const leave = (): void => ctx.goto(own ? 'own' : 'street');

  function pause(): void {
    const o = s.open({ w: 480, h: 560, back: () => shut() }), shut = (): void => { ctx.platform.mayLeave(false); o.close(); };
    ctx.platform.mayLeave(true);
    s.sign(s.say('paused'), 0, 208, 46, { layer: 43 });
    ([['resume', shut, 'main'], ['again', () => again(false), 'quiet'], ['help', () => helpSheet(s), 'quiet'], [own ? 'own' : 'street', leave, 'quiet']] as [string, () => void, string][]).forEach(([w, f, kind], i) => s.button({ x: 0, y: 110 - i * 104, w: 380, h: 88, label: s.say(w), kind, id: w, go: f }));
    if (s.byKeys) s.focus('resume');
  }
  s.scope.back = () => { if (mode !== 'cut' && !busy) cancelTool(); else pause(); };
  s.each(() => { if (busy || done || s.layers > 1) return; if ((ctx.input.pressed('wait') && !inRow) || ctx.input.pressed('alt')) void act(null); else if (ctx.input.pressed('more') && toolB && !toolB.off) useTool(); });

  // ── Beginning
  showHeads();
  // Little marks where it was cut last time.
  if (d.past?.length) { const h = new Garden(l); d.past.forEach((a, i) => { if (a && 'cut' in a && h.tips[a.cut]) { const t = h.tips[a.cut], [x, y] = v.xy(t.x, t.y); s.pic('mark', x, y, 13, { w: 30 * k, alpha: 0.85 }); s.text(String(i + 1), x + 13 * k, y - 13 * k, 17, { layer: 13 }); } if (h.can(a) && !h.over) h.play(a); }); }
  const start = async (): Promise<void> => {
    if ((d as { replay?: boolean }).replay && d.past) { await s.wait(0.2); for (const a of d.past.slice(0, d.stop)) { await act(a, true); await s.wait(0.12); } }
    busy = false;
    if (own) return;
    if ((saved.fails[index] ?? 0) >= 3) {
      const h = new Garden(l); let n = 0; for (const c of l.way) { const a = wayAct(c); if (a && 'cut' in a) { const t = h.tips[a.cut], [x, y] = v.xy(t.x, t.y); s.pic('cat', x + v.cell * 0.62, y + 10 * k, 20, { w: 62 * k }); break; } h.play(a); n++; }
      hear(ctx, 'meow', { volume: 0.6 }); tell(2, s.say('catTip') + (n ? ' ' + s.say('catWait', n) : ''), 9);
    } else if (!d.past && index === 0) {
      // The very first wall: it grows once by itself, then a hand shows the one thing to touch, until it is touched.
      tell(0, s.say('alone'), 3); await s.wait(1.2); await act(null);
      const [hx, hy] = tipAt(v, g, 0), hand = s.pic('hand', hx + 6, hy - 58, 32, { w: 96 });
      s.each(() => { if (!hand.alive) return; const t = (s.now % 1.4) / 1.4, q = t < 0.3 ? t / 0.3 : t < 0.5 ? 1 : 1 - (t - 0.5) * 2; hand.x = hx + 26 - 20 * q; hand.y = hy - 84 + 26 * q; if (pick >= 0 || acts.length > 1) hand.kill(); });
      tell(0, s.say('first'), 6); await s.wait(5.5); if (acts.length < 2) tell(1, s.say(s.ctx.input.device === 'touch' ? 'tapTip' : s.ctx.input.device === 'pad' ? 'padTip' : 'keyTip'), 9); }
    else if (!d.past && LESSONS[index + 1]) tell(LESSONS[index + 1][0], LESSONS[index + 1][1][s.lang], 8);
  };
  void start();
}
