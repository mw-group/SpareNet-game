// One match on the screen: whoever plays, person, computer or a friend far away, gives wishes to the rules in match.ts;
// this file moves the time on in steps of 1/60 second, tells the picture and the ears, and shows the end.

import type { Actor, Ctx, Loop, SceneDef } from '../../../engine/api/core';
import { fx, type Fx, type ParticleDef } from '../../../engine/api/fx';
import { net } from '../../../engine/api/net';
import { skin } from '../../../engine/api/skin';
import { Bot, type Level } from './bot';
import { CAST } from './cast';
import { Link } from './link';
import { closed } from './lobby';
import { COLORS, has, PLACE, SKIN, TEAM, type PlaceId } from './look';
import { Match, REST, TICK, type News, type Wish } from './match';
import { hear } from './sounds';
import { called, langOf, LIGHT, Page, rect, write, type Lang } from './ui';
import { Thumbs } from './thumbs';
import { View } from './view';
import { BUTTONS, TEXT } from './words';

export interface Setup { mode: 'one' | 'against' | 'together' | 'net'; place: PlaceId; level: Level; goal: number; aid: boolean; /** Players 0 and 1 on the left, 2 and 3 on the right. */ who: number[] }
type Seat = 'one' | 'left' | 'right';

const CONFETTI: ParticleDef = { look: 'paper', count: 80, life: [1.8, 3], speed: [160, 560], angle: 90, spread: 120, gravity: 420, drag: 1.4, size: [14, 10], color: ['#ff6a48', '#ffc53d', '#fff3dc', '#2f63e6', '#8b1f6b'], pickColor: true, spin: [80, 300], alpha: [1, 1, 0] };
const SAND = (color: string): ParticleDef => ({ look: 'dot', count: 26, life: [0.35, 0.8], speed: [60, 260], angle: 90, spread: 130, gravity: 700, drag: 0.6, size: [9, 3], color, alpha: [1, 1, 0] });
const PUFF = (color: string): ParticleDef => ({ look: 'smoke', count: 7, life: [0.4, 0.8], speed: [20, 90], angle: 90, spread: 180, drag: 2, size: [18, 44], color, alpha: [0.55, 0.3, 0] });
const FLASH = (color: string): ParticleDef[] => [{ look: 'ring', count: 1, life: 0.26, size: [16, 92], sizeVary: 0, grow: 'out', color, alpha: [0.9, 0.5, 0] }, { look: 'spark', count: 9, life: [0.16, 0.32], speed: [160, 340], face: 'flight', size: [20, 5], color, alpha: [1, 0.8, 0] }];

/** What a person does with stick and buttons becomes a wish. A press between two steps is kept for the next one. */
class Hands {
  private hit = false; private soft = false;
  constructor(private ctx: Ctx, readonly seat: Seat, readonly me: number, private flip: boolean, private thumb: (() => ReturnType<Thumbs['read']>) | null = null) {}
  frame(): void { if (this.any('hit', 'pressed')) this.hit = true; if (this.any('soft', 'pressed')) this.soft = true; const t = this.thumb?.(); if (t?.hit) this.hit = true; if (t?.soft) this.soft = true; }
  private any(name: string, how: 'pressed' | 'down'): boolean { const i = this.ctx.input; return (this.seat !== 'right' && i[how](name + 'A')) || (this.seat !== 'left' && i[how](name + 'B')); }
  read(): Wish {
    const i = this.ctx.input; let x = 0, y = 0;
    if (this.seat !== 'right') { const v = i.stick('moveA'); x += v.x; y += v.y; }
    if (this.seat !== 'left') { const v = i.stick('moveB'); x += v.x; y += v.y; }
    const t = this.thumb?.(); if (t) { x += t.x; y += t.y; }
    const c = (v: number): number => (Math.abs(v) < 0.18 ? 0 : Math.max(-1, Math.min(1, v))), k = this.flip ? -1 : 1;
    const w: Wish = { x: c(x) * k * (this.me > 1 ? -1 : 1), z: c(y) * k, hit: this.hit, soft: this.soft, hold: this.any('hit', 'down') || this.any('soft', 'down') || !!t?.hold };
    this.hit = this.soft = false;
    return w;
  }
}

/** The score above, own team left. */
class Board {
  private nums: Actor[] = []; private balls: Actor[] = []; private is = '';
  constructor(ctx: Ctx, private g: Match, who: number[], lang: Lang, private flip: boolean, mine: number[]) {
    const s = skin(ctx, SKIN);
    s.panel({ x: 0, y: 236, width: 520, height: 56, style: 'glass', layer: 70 });
    for (const t of [0, 1]) {
      const k = (t === 1) !== flip ? 1 : -1;
      s.panel({ x: k * 40, y: 236, width: 72, height: 50, style: t ? 'blue' : 'coral', layer: 71 });
      this.nums.push(write(ctx, k * 40, 235, '0', 38, { ...LIGHT, font: 'num', layer: 73 }));
      const name = [0, 1].map((n) => CAST[who[t * 2 + n]].name[lang] + (mine.length === 1 && mine[0] === t * 2 + n ? ` (${TEXT.you[lang]})` : '')).join(' · ');
      const a = write(ctx, k * 173, 236, name, 16, { ...LIGHT, font: 'text', layer: 73 }); if (a.width > 146) a.scaleX = a.scaleY = 146 / a.width;
      this.balls.push(ctx.world.spawn({ x: k * 84, y: 236, layer: 74, shape: { kind: 'circle', radius: 6, color: COLORS.gold } }));
    }
  }
  update(): void {
    const { g } = this, is = g.score.join() + g.server;
    if (is === this.is) return;
    [0, 1].forEach((t) => { const a = this.nums[t], v = String(g.score[t]); if (a.state.is !== v) { a.setText(v); a.state.is = v; if (this.is) { a.scaleX = a.scaleY = 1.5; void a.tween({ scaleX: 1, scaleY: 1 }, 0.35, 'out'); } } this.balls[t].visible = g.men[g.server].team === t; });
    this.is = is; void this.flip;
  }
}

interface Game {
  setup: Setup; match: Match; view: View; board: Board; hands: Hands[]; bots: (Bot | null)[]; mine: number[]; link: Link | null; thumbs: Thumbs | null; fx: Fx; page: Page | null; lang: Lang; flip: boolean;
  rest: number; wait: number; ended: boolean; hints: { a: Actor; on: 'keys' | 'pad' }[]; bar: { back: Actor; fill: Actor; best: Actor; word: Actor } | null; say: { a: Actor; t: number } | null; stats: { long: number; spikes: number[]; saves: number[]; blocks: number[] }; last: { by: number; what: string }; up: boolean[]; sea: Loop | null; told: boolean;
}
let now: Game | null = null;
/** For the automatic test matches: the computer plays for the people. */
export const helper = { play: false };

function begin(ctx: Ctx, data: unknown): Game {
  const lang = langOf(ctx), next = (): number => ctx.random.next();
  let match!: Match;
  const link = data ? null : new Link(ctx, () => match), aid = ctx.save.get<boolean>('ebb.aid', true);
  const setup: Setup = link ? { mode: 'net', place: link.start.place, level: link.start.level, goal: link.start.goal, aid, who: link.start.who } : (data as Setup);
  match = new Match(setup.goal, link ? ((link.round.seed % 2) as 0 | 1) : ctx.random.chance(0.5) ? 0 : 1, next);
  const mine = link ? [link.mine] : setup.mode === 'one' ? [0] : setup.mode === 'against' ? [0, 2] : [0, 1], flip = !!link && link.mine > 1;
  match.men.forEach((m, i) => { const c = CAST[setup.who[i]]; m.run = c.run; m.force = c.force; m.help = mine.includes(i) && aid; });
  link?.join(match);
  const view = new View(ctx, match, setup.place, setup.who, mine, flip), two = mine.length > 1, thumbs = two ? new Thumbs(ctx, lang, mine.map((i) => i >> 1)) : null;
  const g: Game = {
    setup, match, view, link, thumbs, lang, flip, mine, fx: fx(ctx, { layer: 60 }), board: new Board(ctx, match, setup.who, lang, flip, mine),
    hands: mine.map((i, n) => new Hands(ctx, two ? (n ? 'right' : 'left') : 'one', i, flip, thumbs && (() => thumbs.read(n)))), bots: [null, null, null, null],
    page: null, rest: 0, wait: 0, ended: false, hints: [], bar: null, say: null, stats: { long: 0, spikes: [0, 0], saves: [0, 0], blocks: [0, 0] }, last: { by: 0, what: '' }, up: [], sea: null, told: false,
  };
  if (ctx.save.get<number>('ebb.played', 0) < 5) for (const on of ['keys', 'pad'] as const) {
    const help = (x: number, text: string, size: number): void => { const a = write(ctx, x, -250, text, size, { ...LIGHT, font: 'text', layer: 72 }); a.visible = false; g.hints.push({ a, on }); };
    if (on === 'pad') help(0, TEXT.keysPad[lang], 18); else if (two) { help(-235, TEXT.keysLeft[lang], 16); help(235, TEXT.keysRight[lang], 16); } else help(0, TEXT.keysOne[lang], 18);
  }
  view.low = ctx.input.device === 'touch' ? 0.85 : 0;
  return g;
}
/** The computer's player for man i, made when needed: also when a friend has left. */
function bot(ctx: Ctx, g: Game, i: number): Bot {
  // The partner of a person sets well and never leaves balls; he is as good as the middle strength.
  const kind = g.mine.some((m) => m >> 1 === i >> 1) || !!g.link?.start.seats.some((s, k) => s >= 0 && k >> 1 === i >> 1);
  return (g.bots[i] ??= new Bot(g.match, i, kind ? (Math.max(1, g.setup.level) as Level) : g.setup.level, () => ctx.random.next(), kind));
}

function say(ctx: Ctx, g: Game, text: string, size: number, color: string, life = 1.2): void {
  g.say?.a.kill();
  const a = write(ctx, 0, 150, text, size, { color, outline: { color: COLORS.ink, width: 7 }, layer: 80 });
  a.scaleX = a.scaleY = 0.7; void a.tween({ scaleX: 1, scaleY: 1 }, 0.18, 'out'); g.say = { a, t: life };
}
/** A small word where it happens. */
function pop(ctx: Ctx, g: Game, x: number, y: number, z: number, text: string, color: string): void {
  const at = g.view.on(x, y, z); if (!at) return;
  const a = write(ctx, at.x, at.y, text, 21, { color, outline: { color: COLORS.ink, width: 5 }, layer: 76 });
  void a.tween({ y: at.y + 34 }, 0.55, 'out').then(() => a.tween({ alpha: 0 }, 0.2)).then(() => { if (a.alive) a.kill(); });
}

function tell(ctx: Ctx, g: Game, e: News): void {
  const { match: m, lang: l, stats } = g, look = PLACE[g.setup.place];
  g.view.tell(e);
  const at = (x: number, y: number, z: number): { x: number; y: number } => g.view.on(x, y, z) ?? { x: 0, y: 0 };
  switch (e.kind) {
    case 'toss': hear(ctx, 'toss', { volume: 0.35 }); break;
    case 'jump': { const q = m.men[e.by], p = at(q.x, 0.1, q.z); g.fx.burst(PUFF(look.dust), p.x, p.y, { scale: 0.7 }); hear(ctx, 'jump', { volume: 0.3 }); break; }
    case 'touch': {
      const own = g.mine.includes(e.by), p = at(e.at.x, e.at.y, e.at.z), t = m.men[e.by].team;
      hear(ctx, e.what === 'spike' ? 'spike' : e.what === 'set' || e.what === 'tip' ? 'set' : e.what === 'block' ? 'block' : e.what === 'serve' ? 'serve' : 'pass', { volume: e.what === 'spike' ? 0.7 : 0.5, rate: 0.96 + ctx.random.next() * 0.08 });
      if (e.what === 'spike' || e.what === 'block') g.fx.burst(FLASH(e.what === 'block' ? TEAM[t] : '#fff3a0'), p.x, p.y); else g.fx.burst(FLASH('#ffffff'), p.x, p.y, { scale: 0.5, amount: 0.5 });
      if (e.what === 'dive') { const q = m.men[e.by], d = at(q.x, 0.1, q.z); g.fx.burst(SAND(look.dust), d.x, d.y); stats.saves[t]++; hear(ctx, 'dive', { volume: 0.45 }); if (g.mine.some((i) => i >> 1 === t)) pop(ctx, g, q.x, 1.6, q.z, TEXT.dive[l], COLORS.gold); }
      if (e.what === 'block') { stats.blocks[t]++; pop(ctx, g, e.at.x, 3.4, e.at.z, TEXT.block[l], '#ffffff'); }
      if (own && e.grade === 0 && e.what !== 'serve') { hear(ctx, 'perfect', { volume: 0.35 }); pop(ctx, g, e.at.x, e.at.y + 0.6, e.at.z, TEXT.perfect[l], COLORS.gold); }
      g.last = { by: e.by, what: e.what };
      break;
    }
    case 'net': hear(ctx, 'net', { volume: 0.5 }); break;
    case 'sand': { const p = at(e.at.x, 0.05, e.at.z); g.fx.burst(SAND(look.dust), p.x, p.y, { scale: 0.7 + e.hard * 0.8 }); g.fx.burst(PUFF(look.dust), p.x, p.y, { scale: 0.8 + e.hard * 0.6 }); hear(ctx, 'sand', { volume: 0.35 + e.hard * 0.45 }); break; }
    case 'point': {
      const own = g.mine.length === 1 ? m.men[g.mine[0]].team === e.team : g.setup.mode === 'together' ? e.team === 0 : null;
      stats.long = Math.max(stats.long, e.touches);
      if ((g.last.what === 'spike' || g.last.what === 'tip') && m.men[g.last.by].team === e.team) stats.spikes[e.team]++;
      const word = e.touches === 1 && e.why === 'in' ? TEXT.ace[l] : e.why === 'out' ? TEXT.out[l] : e.why === 'net' ? TEXT.net[l] : e.why === 'four' ? TEXT.four[l] : TEXT.in[l];
      say(ctx, g, e.touches > 7 ? `${word}  ${e.touches} ${TEXT.rally[l]}` : word, 38, e.team ? '#8fb2ff' : '#ffa38c', 1.5);
      hear(ctx, own === false ? 'lost' : 'point', { volume: 0.5 });
      break;
    }
    case 'ready': { const top = Math.max(...m.score); if (top >= m.goal - 1 && m.score[0] !== m.score[1]) { say(ctx, g, TEXT.match[l], 30, COLORS.gold, 1.3); if (!g.told) hear(ctx, 'match', { volume: 0.35 }); g.told = true; } break; }
  }
}

/** What the server presses to hit, in the words of what is in the hands. */
function hitKey(ctx: Ctx, g: Game, man: number): string {
  const d = ctx.input.device, name = BUTTONS.hit[g.lang];
  if (d === 'pad') return g.lang === 'en' ? 'A' : ' A ';
  if (d === 'touch') return g.lang === 'zh' ? `“${name}”` : g.lang === 'ja' ? `「${name}」` : name;
  const enter = g.mine.length > 1 && man === g.mine[1];
  return { ja: enter ? 'Enter ' : 'スペース', en: enter ? 'ENTER' : 'SPACE', zh: enter ? '回车' : '空格' }[g.lang];
}

/** The bar of the own serve, beside the server: the light part is a good strength, the end is too far. */
function serveBar(ctx: Ctx, g: Game): void {
  const m = g.match, on = m.phase === 'serve' && m.t > 0.5 && g.mine.includes(m.server) && !helper.play;
  if (!on) { if (g.bar) { Object.values(g.bar).forEach((a) => a.kill()); g.bar = null; } return; }
  // Beside the server, towards the net, where the eyes are anyway.
  const man = m.men[m.server], at = g.view.on(man.x, 1.1, man.z)!, side = (man.team === 1) !== g.flip ? -1 : 1, x = Math.max(-350, Math.min(350, at.x + side * 175)), y = Math.max(-100, at.y + 10), w = 200;
  if (!g.bar) g.bar = { back: rect(ctx, x, y, w + 10, 34, COLORS.ink, 72, 8), best: rect(ctx, x + w * 0.16, y, w * 0.34, 24, '#58c48a', 73, 4), fill: rect(ctx, x, y, w, 14, COLORS.gold, 74, 4), word: write(ctx, x, y + 34, TEXT.hold[g.lang].replace('{hit}', hitKey(ctx, g, m.server)), 20, { ...LIGHT, layer: 74 }) };
  // The picture may still be gliding to the server: the bar goes with it.
  const b = g.bar, k = Math.max(0.01, m.power);
  b.back.x = b.word.x = x; b.best.x = x + w * 0.16; b.back.y = b.best.y = b.fill.y = y; b.word.y = y + 34;
  b.fill.scaleX = k; b.fill.x = x - w / 2 + (w * k) / 2;
}

function sheet(ctx: Ctx, g: Game): void {
  const { match: m, lang: l, stats, setup } = g, p = (g.page = new Page(ctx, 150)), won = m.winner, own = g.mine.length === 1 ? m.men[g.mine[0]].team : 0, two = setup.mode === 'against';
  const good = two || won === own;
  ctx.save.set('ebb.played', ctx.save.get<number>('ebb.played', 0) + 1);
  if (setup.mode === 'one' && good) ctx.save.set('ebb.wins', ctx.save.get<number>('ebb.wins', 0) + 1);
  if (setup.mode === 'one') ctx.platform.rank.submit(ctx.save.get<number>('ebb.wins', 0) * 100 + stats.long);
  ctx.platform.event('level_end', { level: ['bank', 'wreck', 'lamps'].indexOf(setup.place) + 1, win: good });
  hear(ctx, good ? 'win' : 'lose', { volume: 0.42 }); if (good) { g.fx.burst(CONFETTI, -200, 40, { layer: 149 }); g.fx.burst(CONFETTI, 200, 40, { layer: 149 }); }
  p.plate(0, -20, 520, 360);
  p.text(0, 122, two ? TEXT[won ? 'rightWins' : 'leftWins'][l] : good ? TEXT.win[l] : TEXT.lose[l], 38, { color: good ? COLORS.coral : COLORS.ink });
  if (good && has('cup')) p.picture(206, 104, 'cup', 80, 80, 12);
  const L = g.flip ? 1 : 0;
  p.plate(-74, 68, 104, 56, L ? 'blue' : 'coral'); p.plate(74, 68, 104, 56, L ? 'coral' : 'blue'); p.text(-74, 67, String(m.score[L]), 40, { ...LIGHT, font: 'num' }); p.text(74, 67, String(m.score[1 - L]), 40, { ...LIGHT, font: 'num' }); p.text(0, 67, ':', 34);
  ([['spikes', stats.spikes], ['saves', stats.saves], ['blocks', stats.blocks]] as const).forEach(([name, v], i) => { const y = 14 - i * 34; p.plate(0, y, 440, 30, 'row', 1); p.text(0, y, TEXT[name][l], 18, { font: 'text' }); p.text(-180, y, String(v[L]), 21, { font: 'num' }); p.text(180, y, String(v[1 - L]), 21, { font: 'num' }); });
  p.text(0, -90, `${TEXT.longest[l]}  ${stats.long}`, 19, { font: 'text', color: COLORS.pale });
  if (g.link) { p.button(-110, -148, 210, 56, TEXT.again[l], () => ctx.goto('lobby'), 'primary'); p.button(120, -148, 180, 50, TEXT.leave[l], () => { net(ctx).room?.leave(); ctx.goto('title'); }); }
  else { p.button(-110, -148, 210, 56, TEXT.again[l], () => ctx.goto(setup.mode === 'one' ? 'play' : 'duel', setup), 'primary'); p.button(120, -148, 180, 50, TEXT.back[l], () => ctx.goto('setup', setup.mode === 'one' ? 'one' : 'two')); }
  p.focus.start(0);
}

function pause(ctx: Ctx, g: Game): void {
  if (g.page || g.ended) return;
  const l = g.lang, p = (g.page = new Page(ctx, 150)), close = (): void => { p.clear(); g.page = null; ctx.platform.mayLeave(false); };
  ctx.platform.mayLeave(true);
  p.add(rect(ctx, 0, 0, 1500, 900, '#0e1838', 146)).alpha = 0.45;
  p.plate(0, 0, 400, 320); p.text(0, 116, TEXT[g.link ? 'menu' : 'pause'][l], 32);
  p.button(0, 52, 280, 58, TEXT.resume[l], close, 'primary');
  if (g.link) p.text(0, 90, TEXT.goesOn[l], 16, { font: 'text', color: COLORS.pale });
  if (g.link) p.button(0, -18, 230, 50, TEXT.leave[l], () => { g.link!.room.leave(); ctx.goto('title'); });
  else { p.button(-74, -18, 140, 48, TEXT.again[l], () => ctx.goto(g.setup.mode === 'one' ? 'play' : 'duel', g.setup), 'small'); p.button(74, -18, 140, 48, TEXT.leave[l], () => ctx.goto('setup', g.setup.mode === 'one' ? 'one' : 'two'), 'small'); }
  p.text(0, -66, TEXT.aid[l], 18, { color: COLORS.pale });
  p.keys(0, -106, 120, [[true, TEXT.on[l]], [false, TEXT.off[l]]], g.setup.aid, (on) => { g.setup.aid = on; ctx.save.set('ebb.aid', on); g.mine.forEach((i) => { g.match.men[i].help = on; }); close(); pause(ctx, g); }, 40);
  p.focus.start(0);
}

export const play: SceneDef = {
  controls: ['moveA', 'hitA', 'softA'],
  enter(ctx, data) {
    const g = (now = begin(ctx, data));
    ctx.audio.music(PLACE[g.setup.place].music, { volume: 0.34 }); g.sea = ctx.audio.loop('sea', { volume: 0.22 });
    skin(ctx, SKIN).button({ x: -442, y: 236, width: 48, height: 46, label: 'II', style: 'dot', layer: 75, onTap: () => pause(ctx, g) });
    if (g.link) g.link.onNews = (what, peer) => say(ctx, g, what === 'gone' ? `${called(peer?.name, g.lang) || '?'} ${TEXT.gone[g.lang]}` : what === 'back' ? 'OK' : TEXT[what === 'down' ? 'down' : 'offline'][g.lang], 24, '#ffd28a', 2.4);
    ctx.platform.event('level_start', { level: ['bank', 'wreck', 'lamps'].indexOf(g.setup.place) + 1 });
    g.view.draw(0.016, true);
  },
  update(ctx, dt) {
    const g = now; if (!g) return;
    if (ctx.input.pressed('pause') && !g.ended) { if (g.page) { g.page.clear(); g.page = null; ctx.platform.mayLeave(false); } else pause(ctx, g); }
    g.page?.focus.update();
    if (now !== g) return;
    const { match: m, link } = g;
    // A window stops the match, but not one with friends.
    const still = !!g.page && !g.ended && !link;
    if (!still) {
      g.thumbs?.update(); g.hands.forEach((h) => { if (!g.page) h.frame(); });
      g.rest = Math.min(g.rest + dt, link ? 0.5 : 5 * TICK);
      while (g.rest >= TICK) {
        g.rest -= TICK;
        link?.place(TICK);
        const wishes = m.men.map((_, i): Wish => {
          if (m.far.has(i)) return REST;
          const n = g.mine.indexOf(i);
          return n >= 0 && !helper.play ? (g.page ? REST : g.hands[n].read()) : bot(ctx, g, i).hands(TICK);
        });
        m.update(TICK, wishes);
        for (const e of m.news.splice(0)) tell(ctx, g, e);
      }
      link?.after(dt);
    }
    m.men.forEach((q, i) => { if (g.up[i] && q.high <= 0.02) { const p = g.view.on(q.x, 0.05, q.z); if (p) g.fx.burst(PUFF(PLACE[g.setup.place].dust), p.x, p.y, { scale: 0.6 }); } g.up[i] = q.high > 0.12 || (g.up[i] && q.high > 0.02); });
    // The sea is heard more the nearer it comes.
    if (g.sea) g.sea.volume = 0.2 + 0.25 * g.view.sea;
    g.view.low = ctx.input.device !== 'touch' ? 0 : (m.phase === 'serve' || m.phase === 'toss') && g.mine.includes(m.server) ? 1.75 : 0.85;
    g.view.draw(still ? 0 : dt, !still);
    const learn = m.score[0] + m.score[1] < 3 && !g.ended; for (const h of g.hints) h.a.visible = learn && h.on === ctx.input.device;
    g.board.update(); serveBar(ctx, g);
    if (g.say && (g.say.t -= dt) <= 0) { const a = g.say.a; g.say = null; void a.tween({ alpha: 0 }, 0.25).then(() => { if (a.alive) a.kill(); }); }
    if (m.phase === 'over' && !g.ended) { g.wait += dt; if (g.wait > 1.2) { g.ended = true; g.page?.clear(); g.page = null; ctx.platform.mayLeave(false); if (link) { closed(link.round.seed); link.finish(); } sheet(ctx, g); } }
  },
  leave() { now = null; },
};
/** Two at one device: the same, but with controls of its own for fingers (thumbs.ts). */
export const duel: SceneDef = { ...play, controls: 'none' };
