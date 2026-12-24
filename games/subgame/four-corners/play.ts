// One round at the sheet: who holds which corner, one key each, what happened, and the finest moment once more at the end.
import type { Actor, Ctx } from '../../../engine/api/core';
import { COLOR, INK } from './art';
import { clamp, keep, L, load, Menu, PAPER, pic, RED, rise, text } from './kit';
import * as R from './rules';
import { hear } from './sounds';
import { at, BASKET, type Figure, type Snap, STAND, YardView } from './view';
import { DAY_NAMES, DAY_TIPS, fill, SAY, TEXT } from './words';

/** `human`: the corners held by people; without it everybody lifts once before the round. */
export interface PlayData { mode: R.Mode; day: number; party?: boolean; human?: boolean[]; round?: number; sums?: number[] }
export interface Ended extends PlayData { right: number; lost: number; score: number[]; won: boolean; gold: boolean; pay: number; time: number; record: boolean; first: boolean; who: Figure[] }
const KEYS = ['Z', 'M', 'P', 'Q'];

export function enterPlay(ctx: Ctx, raw?: unknown): void {
  const data = (raw as PlayData | undefined) ?? { mode: 'day', day: 0 }, { mode, day } = data, lang = L(ctx), saved = load(ctx), D = R.DAYS[day], solo = !data.party, me = saved.corner, mine = mode === 'day';
  const human = data.human ? [...data.human] : [0, 1, 2, 3].map((i) => solo && i === me), family = [...D.family], who: R.Who[] = [0, 1, 2, 3].map((i) => (human[i] ? 'plain' : family.shift() ?? 'boy'));
  let y = R.open(mode, day, saved.gear, who, human, Math.floor(Math.random() * 1e6)); const hole = D.hole ?? 0, show = mode === 'day' ? hole : 0, lesson = solo && mode === 'day' && day === 0 && !saved.seen.includes('lesson'); if (mode !== 'day') { y.hole = 0; y.wind = 0; y.speed = R.HAND * (1 + 0.18 * saved.gear.peg); }
  let view = new YardView(ctx, human.map((h, i) => (h ? 'kid' : who[i])), mode === 'day' ? D.mood : mode === 'line' ? 1 : 0, { hole: y.hole, hem: show && saved.gear.patch ? hole : 0, patch: saved.pattern, wet: mode === 'day' && !!D.wet }, saved.gear.basket, mode === 'day' && !!D.wind);
  ctx.audio.music('song', { volume: 0.3, fade: 0.8 }); ctx.platform.event(mode === 'line' ? 'start_endless' : 'level_start', { level: day + 1 }); ctx.platform.mayLeave(false);

  // ───────── Signs ─────────
  const bar = pic(ctx, 'plate', 0, 324, 40, { width: 620, height: 66 }), count = text(ctx, -210, 326, '', 36, 41, { font: 'num' }), track = ctx.world.spawn({ x: 95, y: 312, layer: 41, shape: { kind: 'rect', width: 330, height: 5, color: '#fff3dc88' } }), sun = pic(ctx, 'sun', -84, 324, 42, { width: 56, height: 56 }), cloud = pic(ctx, 'cloud', 252, 328, 43, { width: 84, height: 54 }); pic(ctx, 'pause', 604, 322, 44); void bar; if (mode === 'line') { sun.visible = cloud.visible = track.visible = false; count.x = 0; }
  const lost3 = mode === 'line' ? [0, 1, 2].map((i) => pic(ctx, 'sock_' + i, 190 + i * 46, 324, 42, { width: 42, height: 42 })) : [];
  const points = mode === 'own' || mode === 'team' ? [0, 1, 2, 3].map((i) => text(ctx, STAND[i][0] + (STAND[i][0] < 0 ? -64 : 64), STAND[i][1] - 76, '0', 48, 45, { font: 'num', outline: { color: INK, width: 9 } })) : [];
  let note: Actor[] = [], noteIs = '', noteLeft = 0, noteRank = 0, banner: Actor[] = [], bubble: Actor[] = [], bubbleLeft = 0;
  const width = (s: string, size = 30): number => [...s].reduce((n, c) => n + (c.charCodeAt(0) > 255 ? 1 : 0.6), 0) * size;
  const say = (words: string, seconds: number, rank = 1): void => { if (words === noteIs) { noteLeft = Math.max(noteLeft, seconds); return; } if (noteIs && rank < noteRank && words) return; for (const a of note) a.kill(); note = []; noteIs = words; noteLeft = seconds; noteRank = words ? rank : 0; if (!words) return; note = [pic(ctx, 'plate', 0, 262, 46, { width: clamp(width(words) + 90, 240, 1000), height: 62 }), text(ctx, 0, 264, words, 30, 47)]; for (const a of note) { a.alpha = 0; void a.tween({ alpha: 1 }, 0.15); } };
  const shout = (big: string, small = '', stay = 2.2): void => { for (const a of banner) a.kill(); const l = [text(ctx, 0, 70, big, width(big, 84) > 1100 ? 60 : 84, 50, { font: 'sign', outline: { color: INK, width: 13 } })]; if (small) l.push(pic(ctx, 'plate', 0, -18, 49, { width: clamp(width(small) + 90, 260, 1100), height: 64 }), text(ctx, 0, -16, small, 30, 50)); banner = l; for (const a of l) { const y0 = a.y; a.y += 24; a.alpha = 0; void a.tween({ y: y0, alpha: 1 }, 0.2, 'out'); } if (stay) ctx.time.after(stay, () => { for (const a of l) if (a.alive) void a.tween({ alpha: 0 }, 0.3).then(() => a.kill()); }); };
  /** Somebody in the family says something, over their head. */
  const talk = (i: number, k: number): void => { const lines = SAY[who[i]]; if (!lines || human[i]) return; for (const a of bubble) a.kill(); const s = lines[k % lines.length][lang], wide = clamp(width(s, 26) + 56, 180, 560), x = (STAND[i][0] < 0 ? -1 : 1) * (622 - wide / 2), yy = i < 2 ? -28 : 330 - 128 - 160 + 300; bubble = [pic(ctx, 'bubble', x, Math.min(yy, i < 2 ? -28 : 318), 44, { width: wide * 1.045, height: 84 }), text(ctx, x, Math.min(yy, i < 2 ? -28 : 318) + 7, s, 26, 45, PAPER)]; bubbleLeft = 3; hear(ctx, 'talk', 0.6, who[i] === 'gran' ? 1.05 : who[i] === 'boy' ? 1.35 : 0.8); };

  // ───────── Hands ─────────
  let phase: 'lift' | 'wait' | 'run' | 'again' | 'done' = data.party && !data.human ? 'lift' : 'wait', clock = 0, wait = lesson ? 1.2 : 2.4, menu: Menu | null = null, panel: Actor[] = [], stopped = false; const joined = [...human], spot = (i: number): [number, number] => [Math.sign(STAND[i][0]) * (i < 2 ? 508 : 572), i < 2 ? -18 : 236], tokens = [0, 1, 2, 3].map((i) => { const a = pic(ctx, 'token_' + i, ...spot(i), 30, { width: 84, height: 84 }), k = text(ctx, ...spot(i), data.party ? KEYS[i] : '', 34, 31, { font: 'num', outline: { color: INK, width: 7 } }); return { a, k }; });
  const hands = (): boolean[] => {
    const input = ctx.input, out = [false, false, false, false];
    for (const f of input.pointers) { if (f.pressed && Math.hypot(f.x - 604, f.y - 322) < 58) { halt(); return out; } if (!f.down) continue; if (solo) out[me] = true; else out[f.y < -10 ? (f.x < 0 ? 0 : 1) : f.x < 0 ? 3 : 2] = true; }
    const k = ['kz', 'km', 'kp', 'kq'].map((a) => input.down(a)), a1 = input.down('lift') || input.down('ok');
    if (solo) { if (a1 || k.some(Boolean)) out[me] = true; return out; }
    k.forEach((d, i) => { if (d) out[i] = true; }); if (a1 || input.down('lb')) out[0] = true; if (input.down('rb') || input.down('a2')) out[1] = true; if (input.down('a3') || input.down('l2')) out[3] = true; if (input.down('a4') || input.down('r2')) out[2] = true; return out;
  };
  const begin = (): void => { phase = 'run'; for (const t of tokens) for (const a of [t.a, t.k]) void a.tween({ alpha: 0 }, 0.4).then(() => a.kill()); hear(ctx, 'bell', 0.6); if (lesson) { y.next = 0; for (let i = 0; i < 4; i++) if (!human[i]) y.think[i] = 1e9; } };
  // Whoever has lifted stands there as a child; the family takes the rest.
  const settle = (): void => { const f = [...D.family]; for (let i = 0; i < 4; i++) { human[i] = joined[i]; who[i] = human[i] ? 'plain' : f.shift() ?? 'boy'; } ctx.goto('play', { ...data, human } satisfies PlayData); };

  // ───────── What happened ─────────
  const puff = (x: number, yy: number, n: number, colors: string[], far = 70): void => { for (let i = 0; i < n; i++) { const a = (i / n) * 6.283 + Math.random(), r = far * (0.5 + Math.random() * 0.5), s = 9 + Math.random() * 9, b = ctx.world.spawn({ x, y: yy, layer: 24, shape: { kind: 'circle', radius: s / 2, color: colors[i % colors.length] } }); void b.tween({ x: x + Math.cos(a) * r, y: yy + Math.sin(a) * r * 0.7 }, 0.4, 'out').then(() => b.tween({ alpha: 0 }, 0.18)).then(() => b.kill()); } };
  const rise1 = (x: number, yy: number, words: string, color: string, size = 44): void => { const t = text(ctx, x, yy, words, size, 34, { font: 'num', color, outline: { color: INK, width: 8 } }); t.scaleX = t.scaleY = 0.5; void t.tween({ scaleX: 1, scaleY: 1, y: yy + 46 }, 0.25, 'back').then(() => t.tween({ alpha: 0, y: yy + 80 }, 0.55)).then(() => t.kill()); };
  let told = 0, snaps: Snap[] = [], snapIn = 0, best: { v: number; list: Snap[]; id: number } = { v: 0, list: [], id: -1 }, spoke = 0;
  const moment = (id: number, weight: number): void => { let way = 0; for (let i = 1; i < snaps.length; i++) { const a = snaps[i - 1].balls.find((b) => b.id === id), b = snaps[i].balls.find((q) => q.id === id); if (a && b) way += Math.hypot(a.x - b.x, a.y - b.y); } if (way * weight > best.v) best = { v: way * weight, list: [...snaps], id }; };
  const tell = (e: R.Event): void => {
    // In the lesson the family stands still until the first thing has gone, one way or the other.
    if (lesson && (e.what === 'in' || e.what === 'lost')) for (let i = 0; i < 4; i++) if (!human[i] && y.think[i] > 1e6) y.think[i] = 0.2 + i * 0.1;
    if (e.what === 'come') { hear(ctx, 'drop', 0.7); const b = y.balls.find((q) => q.id === e.id); if (b && lesson && y.right === 0) b.x = b.y = b.vx = b.vy = 0; if (b?.thing === 'cat') hear(ctx, 'meow', 0.5); if (b?.thing === 'soap') hear(ctx, 'soap', 0.5); }
    if (e.what === 'sit') hear(ctx, 'meow', 0.45, 0.9);
    if (e.what === 'in') {
      moment(e.id, e.right ? 0.8 : 1.1); const a = view.take(e.id), [bx, by] = BASKET[e.at], near = e.at < 2; if (a) { a.layer = near ? 15.5 : 4.5; void a.tween({ x: bx, y: by + 66, scaleX: 0.85, scaleY: 0.85 }, 0.16, 'out').then(() => a.tween({ y: by + 2, scaleX: 0.7, scaleY: 0.7 }, 0.14, 'in')).then(() => a.kill()); }
      ctx.time.after(0.28, () => { hear(ctx, 'in', 0.8); for (const q of view.baskets[e.at]) { q.scaleY = 0.86; void q.tween({ scaleY: 1 }, 0.25, 'back'); } if (e.right) { hear(ctx, 'home', 0.8, 1 + Math.min(6, y.combo) * 0.06); puff(bx, by + 20, 12, [COLOR[e.at], '#fff3dc'], 90); view.holders[e.at].cheer(); for (const h of e.helped) view.holders[h].cheer(); } else hear(ctx, 'wrong', 0.7); });
      if (mode === 'own' || mode === 'team') { rise1(bx, by + 50, '+' + (e.right ? 3 : 2), '#ffffff'); for (const h of e.helped) rise1(STAND[h][0], STAND[h][1] + 120, '+1', '#ffe08a', 34); } else if (e.right) rise1(bx, by + 50, '+1', '#ffffff'); if (told < 3 || !e.right) { say(e.right ? TEXT.home[lang] : TEXT.wrong[lang], 1.3, 1); told++; }
      if (lesson && e.right && y.right === 1) y.next = y.t + 1; if (!e.right && clock - spoke > 9) { spoke = clock; const i = [0, 1, 2, 3].filter((q) => !human[q])[Math.floor(Math.random() * 3)]; if (i !== undefined) talk(i, 2); }
    }
    if (e.what === 'lost') {
      moment(e.id, 1.5); const a = view.take(e.id), [X, Y] = at(y.h, e.x, e.y); if (e.hole) { hear(ctx, 'hole', 0.7); if (a) void a.tween({ y: Y - 40, scaleX: 0.3, scaleY: 0.3, alpha: 0 }, 0.3, 'in').then(() => a.kill()); } else { const tx = X + Math.sign(e.x) * (Math.abs(e.x) > 0.97 ? 70 : 10), ty = Math.max(-318, -26 + e.y * 184 - 60 + (Math.abs(e.y) > 0.97 ? Math.sign(e.y) * 40 : 0)); if (a) { a.layer = e.y > 0.9 ? 6 : 12; void a.tween({ x: tx, y: ty, angle: a.angle - 80 }, 0.38, 'in').then(() => { hear(ctx, 'grass', 0.9); const g = pic(ctx, 'tuft', tx, ty - 12, a.layer + 0.1); void a.tween({ alpha: 0 }, 1.4, 'in').then(() => { a.kill(); g.kill(); }); }); } }
      say(e.hole ? TEXT.hole[lang] : TEXT.grass[lang], 1.3, 2); if (mode === 'line') { const s = lost3[3 - y.lost]; if (s) s.alpha = 0.2; } if (lesson && y.right === 0) y.next = y.t + 0.8; if (clock - spoke > 8) { spoke = clock; const i = [0, 1, 2, 3].filter((q) => !human[q])[Math.floor(Math.random() * 3)]; if (i !== undefined) talk(i, who[i] === 'gran' ? 0 : 2); }
    }
    if (e.what === 'end') { snaps = []; const goal = mode === 'day' || mode === 'shout'; if (goal) hear(ctx, y.right >= D.need ? 'won' : 'lost'); else hear(ctx, 'won'); if (best.list.length > 12 && mode !== 'line') { phase = 'again'; wait = -0.9; view.clear(); say(TEXT.craziest[lang], 99, 9); } else { phase = 'done'; ctx.time.after(1, leave); } }
  };
  const leave = (): void => {
    const s = load(ctx), won = mode !== 'day' || y.right >= D.need, gold = mode === 'day' && y.right >= D.need + R.GOLD && !s.gold[day], first = mode === 'day' && won && s.won <= day, pay = mode === 'day' ? y.right + (won ? R.dayPay(day) : 0) : Math.floor(y.right / 2), record = mode === 'line' && y.t > s.best; s.pegs += pay; if (gold) s.gold[day] = true; if (first) s.won = day + 1; if (record) s.best = Math.floor(y.t); if (lesson && won) s.seen.push('lesson'); keep(ctx, s);
    ctx.platform.event(mode === 'line' ? 'end_endless' : won ? 'level_complete' : 'level_fail', { level: day + 1, score: y.right }); if (mode === 'line') ctx.platform.rank.submit(Math.floor(y.t)); const sums = (data.sums ?? [0, 0, 0, 0]).map((n, i) => n + y.score[i]);
    ctx.goto('result', { ...data, human: data.party ? human : undefined, sums, right: y.right, lost: y.lost, score: [...y.score], won, gold, pay, time: Math.floor(y.t), record, first, who: human.map((h, i) => (h ? 'kid' : who[i])) } satisfies Ended);
  };
  const halt = (): void => {
    if (stopped || phase === 'done') return; stopped = true; hear(ctx, 'tap'); ctx.platform.mayLeave(true); panel = [ctx.world.spawn({ x: 0, y: 0, layer: 55, shape: { kind: 'rect', width: 1400, height: 800, color: INK + 'aa' } }), pic(ctx, 'slab', 0, 0, 56, { width: 520, height: 500 }), text(ctx, 0, 178, TEXT.rest[lang], 54, 57, { ...PAPER, font: 'sign' })]; const go = (): void => { stopped = false; menu?.remove(); menu = null; for (const a of panel) a.kill(); panel = []; ctx.platform.mayLeave(false); };
    menu = new Menu(ctx, [{ x: 0, y: 82, w: 380, h: 104, size: 34, image: 'btn_main', label: TEXT.on[lang], stay: true, pick: go }, { x: 0, y: -28, w: 380, h: 96, image: 'btn_side', label: TEXT.again[lang], pick: () => ctx.goto('play', { ...data, human: data.human } satisfies PlayData) }, { x: 0, y: -136, w: 380, h: 96, image: 'btn_side', label: TEXT.leave[lang], pick: () => ctx.goto(solo && mode === 'day' ? 'days' : 'party', { at: day }) }], 0, go);
  };
  const hand = pic(ctx, 'hand', 0, 0, 60); hand.visible = false; let was = [false, false, false, false], frame = 0, idle = 0, countIs = '';
  if (phase === 'lift') { shout(TEXT.lift[lang], ctx.input.device === 'touch' ? TEXT.liftTouch[lang] : TEXT.liftKeys[lang], 0); wait = 12; } else if (mode === 'day') shout(DAY_NAMES[day][lang], lesson ? '' : DAY_TIPS[day][lang], lesson ? 1 : 2.3); else shout(mode === 'own' ? fill(TEXT.round, lang, (data.round ?? 0) + 1) : mode === 'team' ? TEXT.team[lang] : mode === 'shout' ? TEXT.shout[lang] : TEXT.line[lang], mode === 'own' ? TEXT.ownTip[lang] : mode === 'team' ? TEXT.teamTip[lang] : mode === 'shout' ? TEXT.shoutTip[lang] : TEXT.lineTip[lang]); if (mode === 'shout') wait = 5;

  ctx.world.spawn({ x: 0, y: 0, update: (_a: Actor, dt: number) => {
    menu?.step(dt); if (stopped) return; clock += dt; if (ctx.input.pressed('pause')) { halt(); return; } if (noteIs && (noteLeft -= dt) <= 0) say('', 0); if (bubble.length && (bubbleLeft -= dt) <= 0) { for (const a of bubble) a.kill(); bubble = []; }
    const now = hands(); if (stopped) return; for (let i = 0; i < 4; i++) { if (human[i] || phase === 'lift') { if (now[i] && !was[i]) hear(ctx, 'lift', 0.5, 0.9 + i * 0.07); if (!now[i] && was[i]) hear(ctx, 'down', 0.35, 0.9 + i * 0.07); } } was = now;
    tokens.forEach((t, i) => { if (!t.a.alive) return; const on = phase === 'lift' ? joined[i] : human[i]; t.a.alpha = on ? 1 : 0.45; const s = on ? 1 + Math.sin(clock * 4) * 0.05 : 0.8; t.a.scaleX = t.a.scaleY = s; t.a.y = spot(i)[1] + y.h[i] * 18; t.k.y = t.a.y; });
    if (phase === 'lift' || phase === 'wait') {
      for (let i = 0; i < 4; i++) { const on = (phase === 'lift' || human[i]) && now[i]; y.h[i] = clamp(y.h[i] + (on ? 3 : -3) * dt, 0, 1); if (phase === 'lift' && on && !joined[i]) { joined[i] = true; hear(ctx, 'home', 0.9, 1 + i * 0.1); view.holders[i].cheer(); wait = 3.2; say(TEXT.nobody[lang], 4); } }
      wait -= dt; view.step(y, dt); if (wait <= 0) { if (phase === 'lift') { if (!joined.some(Boolean)) wait = 4; else { phase = 'done'; settle(); } } else begin(); } return;
    }
    if (phase === 'run') {
      for (let i = 0; i < 4; i++) if (human[i]) y.hold[i] = now[i]; const early = y.t; for (let left = Math.min(dt, 0.1); left > 0; left -= 0.025) R.step(y, Math.min(left, 0.025)); view.step(y, dt); if ((snapIn -= dt) <= 0) { snapIn = 0.05; snaps.push(view.snap(y)); if (snaps.length > 46) snaps.shift(); }
      for (const e of y.events.splice(0)) tell(e); if (mode !== 'line' && early < y.time - 10 && y.t >= y.time - 10) { say(TEXT.rain[lang], 2.2, 3); hear(ctx, 'rain', 0.5); } if (mode === 'day' && early < 3 && y.t >= 3) { if (D.wind) say(TEXT.gust[lang], 2.4, 3); if (D.wet) say(TEXT.wet[lang], 2.4, 3); } if (D.wind && mode === 'day' && Math.floor(early / 3.93) !== Math.floor(y.t / 3.93)) hear(ctx, 'wind', 0.35);
      const goal = mode === 'day' ? D.need : 0, words = mode === 'line' ? fill(TEXT.seconds, lang, Math.floor(y.t)) : goal ? `${y.right}/${y.right >= goal ? goal + R.GOLD : goal}` : String(y.right); if (words !== countIs) { countIs = words; count.setText(words); } const k = clamp(y.t / y.time, 0, 1); cloud.x = 252 - k * 318; sun.alpha = 1 - k * 0.6; points.forEach((p, i) => { const s = String(mode === 'team' ? R.teamScore(y, i % 2) : (data.sums?.[i] ?? 0) + y.score[i]); if ((p as Actor & { is?: string }).is !== s) { (p as Actor & { is?: string }).is = s; p.setText(s); } });
      // The two things to learn: a lift pushes away; what is yours comes when you let go.
      const own = y.balls.find((b) => b.color === me), side = y.balls.find((b) => b.color === (me + 2) % 4); hand.visible = false;
      if (lesson && y.right === 0 && side && side.age > 0.5) { say(`${TEXT.hold[lang]}${ctx.input.device === 'touch' ? '' : ' · ' + (ctx.input.device === 'pad' ? TEXT.holdPad[lang] : TEXT.holdKeys[lang])}`, 0.5, 4); hand.visible = !now[me]; hand.x = STAND[me][0] + (STAND[me][0] < 0 ? 40 : -20); hand.y = STAND[me][1] - 50 + Math.abs(Math.sin(clock * 3)) * 14; }
      else if (solo && mine && day < 2 && own && y.t < 40 && y.balls.length === 1) { idle += dt; if (now[me]) idle += dt * 2; if (idle > 0.3 && idle < 9) say(TEXT.yours[lang], 0.4, 3); }
      if (mine && clock - spoke > 17 && y.t > 8) { spoke = clock; const i = [0, 1, 2, 3].filter((q) => !human[q])[Math.floor(Math.random() * 3)]; if (i !== undefined) talk(i, who[i] === 'gran' && D.hole ? 1 : who[i] === 'gran' && D.things.includes('cat') ? 2 : who[i] === 'gran' ? 0 : Math.floor(Math.random() * 2)); }
      return;
    }
    if (phase === 'again') { wait += dt * 0.55; const i = Math.floor(clamp(wait, 0, 99) / 0.05); if (frame !== i) { frame = i; if (i % 14 === 0) hear(ctx, 'again', 0.25, 0.8); } view.again(best.list[Math.min(best.list.length - 1, i)], dt); if (i >= best.list.length + 5) { phase = 'done'; leave(); } }
  } });
  rise(ctx); void RED;
}
