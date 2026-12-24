// The title, the map of the mountain, lining up before a climb, the moves, and the gate at the end.

import type { Ctx } from '../../../engine/api/core';
import { C, roadAt, STOPS } from './art';
import { Fig, L, LANDS, place, Scene } from './common';
import { atFirst, type Trip } from './play';
import { ALL, ALLIES, FOES, FEWER, GOLD, isAlly, knows, OTHERS, party, PASS, passed, PRICE, SECOND_FROM, STAGES, WHOLE, type Act, type AllyId, type Id } from './rules';
import { hear } from './sounds';
import { clamp, easeBack, Heap, lengthOf } from './stage';
import { ENDS, LORD, NAMES, PLACES, told, type Line } from './words';

const people: Id[] = [...ALL, ...(Object.keys(FOES) as Id[])];

export function title(ctx: Ctx): void {
  const s = new Scene(ctx, 'road'), far = passed(s.kept);
  s.pic(s.art.get('land-foot'), 0, 0, L.back);
  // The whole queue wanders by, ours and theirs mixed.
  const show: Id[] = ['drum', 'mud', 'lamp', 'stone', 'carrier', 'vine', 'monkey', 'mist', 'herb'];
  show.forEach((id, i) => { const f = new Fig(s, i, id); f.badge = false; f.jump(560 - i * 142, 0.98); s.each(() => { const beat = Math.max(0, Math.sin(ctx.time.now * 1.6 - i * 0.7)); f.dip = beat * beat * 10; }); });
  const size = s.lang === 'en' ? 128 : s.lang === 'ja' ? 98 : 132, big = s.sign(0, 232, s.word('title'), size, C.sun, L.hud, { line: C.ink, width: 16 });
  void s.run(0.5, (k) => { big.scaleX = big.scaleY = 0.7 + 0.3 * easeBack(k); }, 0.1);
  s.tag(0, 134, s.word('sub'), 28, L.hud);
  s.button({ x: 0, y: -262, w: 350, h: 112, label: s.word(far ? 'on' : 'start'), kind: 'main', color: C.cream, size: 44, layer: L.hud, tag: 'start', go: () => far >= 15 ? ctx.goto('map') : far ? ctx.goto('pick', { n: far }) : ctx.goto('climb', { n: 0, team: atFirst(0) }) });
  if (far) s.button({ x: 372, y: -262, w: 290, h: 92, label: s.word('map'), size: 32, layer: L.hud, tag: 'map', go: () => ctx.goto('map') });
  if (s.kept.ends.length) s.button({ x: -372, y: -262, w: 290, h: 92, label: s.word('gateAgain'), size: 32, layer: L.hud, tag: 'gate', go: () => ctx.goto('gate') });
  s.lead('start');
  s.warm([...people, 'land-' + LANDS[Math.min(14, far)], 'map', 'bad', 'good', 'none', 'arc', 'front', 'bump', 'poof', 'away', 'twice', 'tired', 'finger', 'place', 'stop', 'stop-big', 'stop-shut']);
}

export function map(ctx: Ctx, data?: unknown): void {
  const s = new Scene(ctx, 'road'), { art, kept } = s, done = passed(kept), open = Math.min(14, done);
  let n = clamp((data as { n?: number } | undefined)?.n ?? open, 0, open), few = false;
  s.pic(art.get('map'), 0, 0, L.back);
  s.button({ x: -588, y: 312, w: 72, h: 68, icon: art.get('left'), iconSize: 36, layer: L.hud, tag: 'back', go: () => ctx.goto('title') });
  s.sign(-532, 312, s.word('map'), 42, C.cream, L.hud, { align: 'left', line: C.ink, width: 9 });
  s.plate('note', -536, 232, 176, 66, L.hud); s.pic(art.get('coin'), -592, 232, L.hud + 1, { width: 48, height: 48 }); s.sign(-558, 232, String(kept.coins), 34, C.ink, L.hud + 1, { align: 'left' });
  s.button({ x: -494, y: 142, w: 260, h: 88, label: s.word('school'), size: 32, layer: L.hud, tag: 'school', go: () => ctx.goto('school', { back: 'map' }) });
  if (done >= 15) s.button({ x: -494, y: 44, w: 260, h: 88, label: s.word('clouds'), note: kept.far ? s.word('farthest', kept.far) : undefined, size: 28, layer: L.hud, tag: 'clouds', go: () => ctx.goto('pick', { cloud: true }) });
  const card = new Heap(), ring = s.pic(art.get('ours'), 0, 0, L.fig - 1), who = new Fig(s, 0, 'carrier'); who.badge = false; who.still = true; who.level = 8;
  STOPS.forEach(([x, y], i) => {
    const shut = i > open, big = i % 5 === 4, p = s.pic(art.get(shut ? 'stop-shut' : big ? 'stop-big' : 'stop'), x, y, L.fig + 1);
    if (shut) s.pic(art.get('lock'), x, y + 2, L.fig + 2, { width: 34, height: 34 }); else s.sign(x, y + 1, String(i + 1), big ? 36 : 31, C.ink, L.fig + 2);
    const f = kept.flags[i], got = [[PASS, 'f-pass'], [WHOLE, 'f-whole'], [OTHERS, 'f-others']].filter(([b]) => f & (b as number)).length;
    if (got && !shut) s.pic(art.get(f & FEWER ? 'f-fewer' : 'f-pass'), x + 30, y + 26, L.fig + 3, { width: 34, height: 29 });
    s.spot({ x: x, y: y, w: 100, h: 82, layer: L.fig, tag: 'stop-' + (i + 1), alive: () => p.alive, big: (k) => { p.scaleX = p.scaleY = 1 + 0.08 * k; }, go: () => {
      if (shut) { hear(ctx, 'nope', { volume: 0.5 }); return; }
      if (n === i) { start(); return; }
      hear(ctx, 'tap', { volume: 0.7 }); n = i; show(); s.lead('go');
    } });
  });
  const start = (): void => { ctx.goto('pick', { n: n, few: few }); };
  const show = (): void => {
    const [x, y] = STOPS[n], f = kept.flags[n], cx = 450, st = STAGES[n];
    ring.x = x; ring.y = y - 4; ring.scaleX = ring.scaleY = 0.9; who.jump(x - 8, 0.5); who.up = y + 18 - roadAt(x - 8);
    card.clear();
    card.add(s.plate('sheet', cx, 172, 356, 356, L.hud));
    const name = `${n + 1}  ${s.line(PLACES[n])}`; card.add(s.text(cx, 306, s.wrapped(name, 31, 330), name.length > 20 ? 26 : 31, C.ink, L.hud + 1));
    // Who waits there.
    const foes = st.queue.filter((id) => !isAlly(id)), step = Math.min(84, 300 / foes.length);
    foes.forEach((id, i) => { const p = card.add(s.pic(art.get(id), cx + (i - (foes.length - 1) / 2) * step, 232, L.hud + 1)), big = !isAlly(id) && !!FOES[id].big; p.scaleX = p.scaleY = big ? 0.4 : 0.5; });
    ([['f-pass', PASS], ['f-whole', WHOLE], ['f-others', OTHERS]] as [string, number][]).forEach(([pic, bit], i) => { const has = f & bit, fx = cx - 100 + i * 100, pole = card.add(s.pic(art.get(f & GOLD ? 'pole-gold' : 'pole'), fx - 12, 140, L.hud + 1)), flag = card.add(s.pic(art.get(has ? pic : 'f-none'), fx + 14, 160, L.hud + 2)); pole.scaleX = pole.scaleY = 0.9; if (!has) flag.alpha = 0.5; });
    if (done >= 15) card.add(s.button({ x: cx - 86, y: 44, w: 160, h: 82, label: s.word('few'), size: 25, kind: few ? 'on' : 'button', layer: L.hud + 1, tag: 'few', go: () => { few = !few; show(); if (ctx.input.device !== 'touch') s.lead('few'); } }));
    card.add(s.button({ x: done >= 15 ? cx + 84 : cx, y: 44, w: done >= 15 ? 160 : 300, h: 88, label: s.word('go'), kind: 'main', color: C.cream, size: 38, layer: L.hud + 1, tag: 'go', go: start }));
  };
  show();
  s.onBack = () => ctx.goto('title');
  s.lead('go'); s.warm(people);
}

/** Who stands where: the monsters keep their places, ours are put on the free ones. */
export function pick(ctx: Ctx, data?: unknown): void {
  const d = (data ?? {}) as { n?: number; few?: boolean; cloud?: boolean; team?: (AllyId | null)[] }, s = new Scene(ctx, 'road'), { art, kept } = s, n = d.n ?? 14, cloud = !!d.cloud;
  const have = cloud ? ALL : party(Math.max(n, passed(kept))), first = cloud ? [] : atFirst(n), slots = cloud ? 5 : first.length, room = slots - (d.few ? 1 : 0);
  let team: (AllyId | null)[] = d.team ? [...d.team] : cloud ? [...kept.cloud, ...Array(5).fill(null)].slice(0, 5) : kept.teams[n] ? [...kept.teams[n]] : [...first];
  if (d.few && team.filter(Boolean).length > room) team[team.length - 1] = null;
  let sel = team.indexOf(null);
  s.pic(art.get('land-' + (cloud ? 'high' : LANDS[n])), 0, 0, L.back);
  s.button({ x: -588, y: 312, w: 72, h: 68, icon: art.get('left'), iconSize: 36, layer: L.hud, tag: 'back', go: () => ctx.goto('map', { n: n }) });
  s.sign(-532, 312, cloud ? s.word('clouds') : `${n + 1}  ${s.line(PLACES[n])}`, 40, C.cream, L.hud, { align: 'left', line: C.ink, width: 9 });
  if (!cloud) s.button({ x: 236, y: 312, w: 270, h: 78, label: s.word('atFirst'), size: 27, layer: L.hud, tag: 'first', go: () => { team = [...first]; if (d.few) team[team.length - 1] = null; sel = team.indexOf(null); redo(); } });
  s.button({ x: 508, y: 312, w: 240, h: 78, label: s.word('school'), size: 29, layer: L.hud, tag: 'school', go: () => { const t: Trip & { few?: boolean } = { n: n, team: team, cloud: cloud, few: d.few }; ctx.goto('school', { back: 'pick', with: t }); } });
  const queue: (Id | null)[] = cloud ? Array(5).fill(null) : STAGES[n].queue, count = queue.length, figs = new Map<string, Fig>(), marks = new Heap(), tray = new Heap(), info = new Heap();
  const at = queue.flatMap((id, i) => !id || isAlly(id) ? [i] : []), put = (key: string, id: Id, i: number): Fig => { const f = new Fig(s, i, id), p = place(i, count); f.jump(p.x, p.k); f.level = i + 1; f.hp = isAlly(id) ? ALLIES[id].hp : FOES[id].hp; figs.set(key, f); return f; };
  queue.forEach((id, i) => { if (id && !isAlly(id)) { const f = put('foe' + i, id, i); s.spot({ x: f.x, y: f.y + 60, w: 104, h: 170, layer: L.fig, tag: 'foe-' + i, alive: () => !f.dead, go: () => { hear(ctx, 'move', { volume: 0.4 }); tell(id); }, focus: () => tell(id) }); } });
  at.forEach((i, k) => { const p = place(i, count), mark = s.pic(art.get('place'), p.x, roadAt(p.x), L.foot + 1); mark.scaleX = mark.scaleY = p.k * 1.2; s.each(() => { mark.alpha = sel === k ? 0.75 + 0.25 * Math.sin(ctx.time.now * 4) : 0.5; });
    s.spot({ x: p.x, y: roadAt(p.x) + 60, w: Math.min(140, p.gap), h: 180, layer: L.fig + 1, tag: 'place-' + (k + 1), alive: () => mark.alive, go: () => { const a = team[k]; if (sel === k && a) { team[k] = null; hear(ctx, 'move', { volume: 0.5 }); } else { sel = k; hear(ctx, 'tap', { volume: 0.5 }); if (a) tell(a); } redo(); } }); });
  const tell = (id: Id): void => {
    info.clear(); const act = isAlly(id) ? ALLIES[id].acts[kept.uses[id] ?? 0] : FOES[id].act, t = s.line(NAMES[id]) + (s.lang === 'en' ? ': ' : '：') + told(act, s.lang); for (const a of s.tag(0, 232, s.wrapped(t, 28, 1080), 28, L.hud + 2)) info.add(a); };
  const step = Math.min(116, 830 / have.length), x0 = -622 + step / 2;
  const redo = (): void => {
    team.forEach((id, k) => { const key = 'our' + k, f = figs.get(key); if (f && f.id !== id) { f.kill(); figs.delete(key); } if (id && !figs.has(key)) { const g = put(key, id, at[k]); g.squash = 0.8; } });
    tray.clear(); marks.clear();
    const full = team.filter(Boolean).length === room;
    have.forEach((id, i) => {
      const inside = team.includes(id), x = x0 + i * step, b = tray.add(s.button({ x: x, y: -282, w: step - 8, h: 138, icon: art.get(id), iconSize: 1, kind: inside ? 'on' : 'button', layer: L.hud, tag: 'who-' + id, focus: () => tell(id), go: () => {
        if (inside) { const k = team.indexOf(id); team[k] = null; sel = k; }
        else { const k = sel >= 0 ? sel : team.indexOf(null); if (k < 0 || !team[k] && full) { tell(id); hear(ctx, 'nope', { volume: 0.4 }); return; } team[k] = id; sel = team.indexOf(null); hear(ctx, 'move', { volume: 0.5 }); }
        tell(id); redo(); if (ctx.input.device !== 'touch') s.lead('who-' + id);
      } }));
      const p = b.all[1]; p.kill(); const pic = tray.add(s.pic(art.get(id), x, -276, L.hud + 1)); pic.scaleX = pic.scaleY = Math.min(0.62, step / 175); if (inside) pic.alpha = 0.55;
    });
    tray.add(s.button({ x: 470, y: -282, w: 300, h: 122, label: s.word('ready'), kind: 'main', color: C.cream, size: 42, off: !full, layer: L.hud, tag: 'ready', go: () => {
      hear(ctx, 'send', { volume: 0.6 });
      if (cloud) { kept.cloud = team.filter((a): a is AllyId => !!a); s.save(); }
      ctx.goto('climb', { n: n, team: team, cloud: cloud });
    } }));
    if (!full) { info.clear(); for (const a of s.tag(0, 232, s.word(cloud ? 'five' : 'pickHint'), 28, L.hud + 2)) info.add(a); }
  };
  redo();
  if (cloud && kept.far) s.tag(120, 312, s.word('farthest', kept.far), 28);
  if (d.few) for (const a of s.tag(0, 232, s.word('fewHint'), 28, L.hud + 2)) info.add(a);
  else if (sel < 0) for (const a of s.tag(0, 232, s.word('pickHint'), 28, L.hud + 2)) info.add(a);
  s.onBack = () => ctx.goto('map', { n: n });
  s.lead('ready');
}

/** The three ways each of ours can act, drawn as places in the queue. */
export function school(ctx: Ctx, data?: unknown): void {
  const d = (data ?? {}) as { back?: string; with?: unknown }, s = new Scene(ctx, 'road'), { art, kept } = s, far = passed(kept), have = party(far), leave = (): void => ctx.goto(d.back ?? 'map', d.with);
  let who: AllyId = have.find((a) => far >= 1 && !knows(kept, a, 1)) ?? have[0];
  s.pic(art.get('land-mist'), 0, 0, L.back); s.box(0, 0, 1700, 900, '#fdf0cf', L.back + 1).alpha = 0.55;
  s.button({ x: -588, y: 312, w: 72, h: 68, icon: art.get('left'), iconSize: 36, layer: L.hud, tag: 'back', go: leave });
  s.sign(-532, 312, s.word('school'), 42, C.ink, L.hud, { align: 'left' });
  s.plate('note', 536, 312, 176, 66, L.hud); s.pic(art.get('coin'), 480, 312, L.hud + 1, { width: 48, height: 48 }); const purse = s.sign(514, 312, String(kept.coins), 34, C.ink, L.hud + 1, { align: 'left' });
  s.text(60, 312, s.wrapped(s.word('schoolHint'), 28, 800), 28, C.ink, L.hud);
  const left = new Heap(), right = new Heap();
  const faces = (): void => { left.clear(); have.forEach((id, i) => { const x = -536 + i % 2 * 156, y = 186 - (i >> 1) * 144; const b = left.add(s.button({ x: x, y: y, w: 146, h: 134, icon: art.get(id), iconSize: 1, kind: id === who ? 'on' : 'button', layer: L.hud, tag: 'who-' + id, go: () => { who = id; faces(); ways(); if (ctx.input.device !== 'touch') s.lead('who-' + id); } })); b.all[1].kill(); const p = left.add(s.pic(art.get(id), x, y + 5, L.hud + 1)); p.scaleX = p.scaleY = 0.62; }); };
  const ways = (): void => {
    right.clear(); purse.setText(String(kept.coins));
    ALLIES[who].acts.forEach((act, i) => {
      const y = 176 - i * 196, x = 164, own = knows(kept, who, i), now = (kept.uses[who] ?? 0) === i, late = i === 2 && far < SECOND_FROM;
      right.add(s.plate(now ? 'on' : 'sheet', x, y, 908, 186, L.hud - 1));
      row(act, x - 424, y + 34);
      right.add(s.text(x - 424, y - 56, told(act, s.lang), lengthOf(told(act, s.lang), 31) < 860 ? 31 : 25, C.ink, L.hud + 1, { align: 'left' }));
      const label = now ? s.word('using') : own ? s.word('use') : late ? s.word('later', SECOND_FROM) : s.word('learn', PRICE[i]);
      if (now) { right.add(s.text(x + 326, y + 30, label, 30, C.ink, L.hud + 1)); return; }
      right.add(s.button({ x: x + 326, y: y + 26, w: 218, h: 92, label: label, size: 27, kind: own || late ? 'button' : 'main', color: own || late ? C.ink : C.cream, off: late, layer: L.hud + 1, tag: 'way-' + (i + 1), go: () => {
        if (!own) { if (kept.coins < PRICE[i]) { hear(ctx, 'nope', { volume: 0.5 }); for (const a of s.tag(x, -330 + 20, s.word('poor'), 28, L.talk + 40, 'dark')) void s.wait(1.6).then(() => a.kill()); return; } kept.coins -= PRICE[i]; kept.learned[who] = (kept.learned[who] ?? 0) | 1 << i - 1; hear(ctx, 'learn', { volume: 0.7 }); }
        kept.uses[who] = i; s.save(); faces(); ways(); if (ctx.input.device !== 'touch') s.lead('who-' + who);
      } }));
    });
  };
  /** A little queue: the one who acts at the right, the places behind him to the left, and at the far end the last. */
  const row = (act: Act, x: number, y: number): void => {
    const head = right.add(s.pic(art.get(who), x + 556, y + 6, L.hud + 1)); head.scaleX = head.scaleY = 0.55;
    [[1, 474], [2, 392], [3, 310], [4, 228], [-2, 122], [-1, 40]].forEach(([p, dx]) => {
      const hit = act.hits.find(([v]) => v === p), twice = act.twice?.includes(p), sent = act.send?.includes(p), any = hit || twice || sent;
      if (any && hit) { const b = right.add(s.pic(art.get(hit[1] < 0 ? 'bad' : 'good'), x + dx, y + 6, L.hud + 1)); b.scaleX = b.scaleY = 1.08; right.add(s.sign(x + dx, y + 8, hit[1] > 0 ? '+' + hit[1] : '−' + -hit[1], 34, '#ffffff', L.hud + 2)); }
      else if (!any) { right.add(s.dot(x + dx, y - 4, 13, '#cdbd9d', L.hud + 1)); }
      if (twice) right.add(s.pic(art.get('twice'), x + dx + (hit ? 26 : 0), y + (hit ? 34 : 2), L.hud + 3, { width: 54, height: 54 }));
      if (sent) right.add(s.pic(art.get('away'), x + dx - (hit ? 22 : 0), y + (hit ? 34 : 2), L.hud + 3, { width: 50, height: 46 }));
      right.add(s.text(x + dx, y - 38, p === -1 ? s.word('last') : p === -2 ? '−2' : String(p), 22, '#6a5566', L.hud + 1));
    });
  };
  faces(); ways();
  s.onBack = leave; s.lead('who-' + who);
}

/** The end: everybody stands in line once more, and the player says who goes in first. */
export function gate(ctx: Ctx): void {
  const s = new Scene(ctx, 'road'), { art, kept } = s, seen = kept.ends.length > 0;
  s.pic(art.get('land-night'), 0, 0, L.back);
  const gx = 470, gy = roadAt(gx); s.pic(art.get('torii'), gx, gy + 176, L.behind); const dark = s.pic(art.get('lantern'), gx + 30, gy + 96, L.behind + 1), lit = s.pic(art.get('lantern-lit'), gx + 30, gy + 96, L.behind + 2); lit.alpha = 0;
  const ids: (AllyId | 'lord')[] = [...ALL, 'lord'], figs = ids.map((id, i) => { const f = new Fig(s, i, id); f.badge = false; f.jump(206 - i * 96 - (id === 'lord' ? 10 : 0), id === 'lord' ? 0.92 : 0.82); f.level = 9 - i; if (id === 'lord') f.level = -1; return f; });
  if (seen) s.tag(-440, 312, s.word('ends', kept.ends.length), 30);
  const lord = figs[8], talk = async (l: Line): Promise<void> => { const a = s.tag(clamp(lord.x, -400, 400), lord.top + 50, s.wrapped(s.line(l), 30, 460), 30, L.talk); await new Promise<void>((done) => { let ok = false; const go = (): void => { if (!ok) { ok = true; s.onGround = null; for (const v of a) v.kill(); done(); } }; s.onGround = go; s.each(() => { if (ctx.input.pressed('use') || ctx.input.pressed('go')) go(); }, () => !ok); void s.wait(3.2).then(go); }); };
  const choose = (): void => {
    const head = s.tag(0, 236, s.word('gate'), 38, L.hud, 'dark'), hint = s.tag(0, -270, s.word('whoFirst'), 30, L.hud); let chosen = false;
    figs.forEach((f, i) => s.spot({ x: f.x, y: f.y + 62, w: 94, h: 180, layer: L.fig, tag: 'first-' + ids[i], alive: () => !chosen, big: (k) => { f.up = 14 * k; }, go: () => { if (chosen) return; chosen = true; for (const a of [...head, ...hint]) a.kill(); void enter(i); } }));
    s.lead('first-' + ids[0]);
  };
  const enter = async (i: number): Promise<void> => {
    const f = figs[i], id = ids[i]; f.up = 0; f.level = 14; hear(ctx, 'send', { volume: 0.6 });
    const from = f.x; f.still = true; await s.run(1.8, (k) => { f.x = from + (gx - 74 - from) * k; f.dip = -44 * Math.sin(k * Math.PI) + Math.abs(Math.sin(k * 26)) * 6; }); f.dip = 0;
    await s.run(0.3, (k) => { f.up = 20 * Math.sin(k * Math.PI); }); hear(ctx, 'lamp', { volume: 0.8 });
    dark.alpha = 1; await s.run(1.4, (k) => { lit.alpha = k; }); hear(ctx, 'won', { volume: 0.6 });
    for (const [k, g] of figs.entries()) if (g !== f) void s.run(0.4, (t) => { g.up = 26 * Math.sin(t * Math.PI); }, 0.2 + k * 0.07);
    if (!kept.ends.includes(id)) kept.ends.push(id); s.save(); ctx.platform.event('game_over', { won: true, first: id });
    s.tag(0, 262, s.word('lit', s.line(NAMES[id])), 36, L.hud, 'dark'); await s.wait(1);
    const t = s.tag(0, 160, s.wrapped(s.line(ENDS[id]), 30, 900), 30, L.hud); void s.run(0.6, (k) => { for (const a of t) a.alpha = k; }); await s.wait(1.6);
    s.tag(-430, -286, s.word('ends', kept.ends.length), 30);
    s.button({ x: 470, y: -286, w: 290, h: 100, label: s.word('home'), kind: 'main', color: C.cream, size: 34, layer: L.hud, tag: 'home', go: () => ctx.goto('title') }); s.button({ x: 100, y: -286, w: 390, h: 92, label: s.word('clouds'), size: 30, layer: L.hud, tag: 'clouds', go: () => ctx.goto('pick', { cloud: true }) }); s.lead('home');
  };
  void s.wait(0.8).then(async () => { if (!seen) { await talk(LORD[0]); await talk(LORD[2]); } choose(); });
  s.onBack = () => { if (kept.ends.length) ctx.goto('title'); };
}
