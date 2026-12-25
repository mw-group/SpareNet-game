// Title, the eight races, the team before a race, the gear, and the other trails.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, prepare, put, wave } from './art';
import { Band, clock } from './band';
import { DADOU, DOGS, ERDOU, MO, PRICE, RACES, snowAt, SOCK, willing, type Kit } from './race';
import { helpSheet } from './sheets-ui';
import { hear } from './sounds';
import { courseOf, keep, leader, memory, ownKey, week, type Kind, type Setup } from './store';
import { Panel } from './ui';
import { langOf, TEXT, type Words } from './words';

const lay = (ctx: Ctx, bg: string): void => { prepare(ctx, [bg]); ctx.platform.mayLeave(true); ctx.audio.loop('night', { volume: 0.5 }); ctx.audio.loop('wind', { volume: 0.2 }); ctx.world.spawn({ x: 0, y: 0, image: bg, layer: -20 }); };
const head = (ctx: Ctx, p: Panel, title: string, back: () => void, line = '', coins = false): void => { p.button(-580, 304, 104, 84, 'side', back, '←', 44); p.back = back; p.text(-504, 304, title, 50, { font: 'title', align: 'left', fit: 420 }); if (coins) { prepare(ctx, ['coin']); p.plate(550, 304, 160, 66, 'slip', 1); p.picture(504, 304, 'coin', 44); p.text(568, 304, `${memory(ctx).coins}`, 34); } if (line) p.text(coins ? 440 : 620, 304, line, 30, { align: 'right', fit: 480, color: '#cfc8ee' }); };
export class Title {
  private panel: Panel; private over: Panel | null = null;
  constructor(ctx: Ctx) {
    const lang = langOf(ctx), w = TEXT[lang], m = memory(ctx); lay(ctx, 'poster'); const p = (this.panel = new Panel(ctx, 40, 0.2)); p.text(0, 246, w.title, lang === 'ja' ? 104 : 124, { font: 'title', color: '#fff6e0', fit: 1100, spacing: lang === 'en' ? 2 : 10, shadow: { color: '#2a215088', dy: -4, blur: 8 } }, 6); const l = p.text(0, 146, w.line, 32, { fit: 1100 }); p.plate(0, 146, l.width + 52, 60, 'slip', 1);
    const first = !m.done && !m.last[0] && !m.rest, go = (): void => { if (m.rest) ctx.goto('trail', m.rest); else if (first) ctx.goto('trail', { kind: 'race', n: 0, team: [...m.team], lead: 0 } as Setup); else if (m.done < 8) ctx.goto('team', { kind: 'race', n: m.done }); else ctx.goto('races'); }; p.button(first ? -90 : 0, -286, 420, 112, 'main', go, first ? w.start : w.go, 48); p.button(first ? 270 : 370, -286, 260, 96, 'side', () => { this.over = helpSheet(ctx, () => { this.over = null; }); }, w.help, 34); if (!first) p.button(-370, -286, 260, 96, 'side', () => ctx.goto('races'), w.races, 34);
  }
  update(dt: number): void { if (this.over) this.over.update(dt); else this.panel.update(dt); }
}
export class Races {
  private panel: Panel;
  constructor(ctx: Ctx) {
    const w = TEXT[langOf(ctx)], m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)); lay(ctx, 'calm'); head(ctx, p, w.races, () => ctx.goto('title'), w.stripes(m.nova.length), true); prepare(ctx, ['star']);
    RACES.forEach((c, i) => { const x = -459 + (i % 4) * 306, y = 142 - Math.floor(i / 4) * 212, on = i <= m.done, now = i === m.done; if (!on) { p.plate(x, y, 292, 196, 'off', 2); p.text(x, y + 16, w.names[i], 40, { font: 'title', color: '#8f87b8', fit: 260 }); p.text(x, y - 36, w.km(c.km), 28, { color: '#8f87b8' }); return; } put(ctx, `wave${i}`, wave(i, 260, 44, c.limit)); const b = p.button(x, y, 292, 196, now ? 'on' : 'card', () => ctx.goto('team', { kind: 'race', n: i })); b.parts.push(p.text(x, y + 62, w.names[i], 40, { font: 'title', fit: 230 }), p.picture(x, y + 6, `wave${i}`, 260, 44), p.text(x, y - 42, `${w.km(c.km)}　${c.limit} h`, 27, { color: '#cfc8ee', fit: 260 }), p.text(x, y - 76, m.best[i] ? w.best(m.best[i].time.toFixed(1)) : m.last[i] ? `${m.last[i].time.toFixed(1)} h` : w.prize(c.prize), 26, { color: m.best[i] ? PAL.gold : '#cfc8ee', fit: 260 })); if (m.nova.includes(i)) b.parts.push(p.picture(x + 122, y + 78, 'star', 40)); if (now) p.first = p.buttons.length - 1; });
    const open = m.done >= 8, note = (): void => { hear(ctx, 'no'); const t = p.text(120, -214, w.closedMore, 28, {}, 9); p.plate(120, -214, t.width + 36, 52, 'side', 8); }; p.button(-306, -296, 280, 96, 'side', () => ctx.goto('gear', {}), w.gear, 36); p.button(306, -296, 280, 96, open ? 'side' : 'off', () => (open ? ctx.goto('more') : note()), w.more, 36); if (m.rest) p.button(0, -296, 300, 96, 'main', () => ctx.goto('trail', m.rest!), w.carry, 30);
  }
  update(dt: number): void { this.panel.update(dt); }
}
/** Eight of twelve, one of them in front. */
export class Team {
  private panel: Panel; private team: number[]; private lead: number; private info: Actor[] = []; private w: Words; private dogs: { on: Actor; ring: Actor; pic: Actor }[] = []; private count!: Actor; private at = 0; private set: { kind: Kind; n: number };
  constructor(private ctx: Ctx, set: { kind: Kind; n: number }) {
    this.set = set; const w = (this.w = TEXT[langOf(ctx)]), m = memory(ctx), p = (this.panel = new Panel(ctx, 20, 0.3)), c = courseOf(ctx, set), school = set.kind === 'school'; lay(ctx, 'dawn'); this.team = [...m.team]; if (school) { const o = this.team.includes(set.n) ? this.team : [set.n, ...this.team.filter((_, i) => i !== 3)]; this.team = o.slice(0, 8); } this.lead = school ? set.n : leader(this.team); const back = (): void => ctx.goto(set.kind === 'race' ? 'races' : 'more'); head(ctx, p, set.kind === 'race' ? w.names[set.n] : set.kind === 'week' ? w.week : set.kind === 'own' ? w.own : w.school, back, c.limit > 900 ? `${w.km(c.km)}　${clock(c.start)}` : `${w.km(c.km)}　${w.from(clock(c.start), c.limit)}`);
    const b = new Band(ctx, 0, 206, 1180, 100, 24, (t) => snowAt(c, t), c.limit, c.start, 999, true, c.limit > 900 ? c.km / 6.5 : 0); b.draw(0, [{ at: 0, run: true }]); for (const a of b.all) p.keep(a); p.text(0, 134, set.kind === 'race' ? w.about[set.n] : set.kind === 'week' ? w.weekLine : set.kind === 'own' ? w.ownLine : w.schoolLine, 29, { fit: 1180 });
    prepare(ctx, ['led', ...DOGS.map((d) => `${d.id}-still`)]); DOGS.forEach((d, i) => { const x = -515 + (i % 6) * 206, y = 38 - Math.floor(i / 6) * 154, on = p.plate(x, y, 196, 144, 'on', 2.5), q = p.button(x, y, 196, 144, 'card', () => this.tap(i)), pic = p.picture(x, y + 14, `${d.id}-still`, 141, 106), ring = p.picture(x + 74, y + 46, 'led', 40, 40, 6); q.parts.push(pic, p.text(x, y - 53, w.dogs[i][0], 28, { fit: 170 })); this.dogs.push({ on, ring, pic }); });
    this.count = p.text(-616, -300, '8', 34, { align: 'left' }); p.button(150, -300, 210, 96, 'side', () => { this.store(); ctx.goto('gear', set); }, w.gear, 34); p.button(456, -300, 340, 108, 'main', () => this.go(), w.depart, 44); p.first = p.buttons.length - 1; this.show(this.lead);
  }
  private store(): void { const m = memory(this.ctx); if (this.set.kind !== 'school' && this.team.length === 8) { m.team = [...this.team]; keep(this.ctx); } }
  private go(): void { const { ctx, w, team, set } = this, bad = team.length < 8 ? w.needEight : set.kind !== 'school' && team.filter(willing).length < 2 ? w.needLead : ''; if (bad) { hear(ctx, 'no'); this.say(bad, PAL.gold); return; } this.store(); memory(ctx).rest = null; ctx.goto('trail', { kind: set.kind, n: set.n, team: [...team], lead: this.lead } as Setup); }
  private tap(i: number): void { const { team, ctx, w } = this; if (this.at !== i && team.includes(i) && this.panel.mark < 0) { this.show(i); return; } if (team.includes(i)) { if (this.set.kind === 'school' && i === this.set.n) { this.show(i); return; } team.splice(team.indexOf(i), 1); } else { if (team.length >= 8) { hear(ctx, 'no'); this.show(i); this.say(w.team(8), PAL.gold); return; } team.push(i); team.sort((a, b) => a - b); hear(ctx, 'bark', { rate: 0.8 + i * 0.05, volume: 0.5 }); } if (this.set.kind !== 'school' && !team.includes(this.lead)) this.lead = leader(team); this.show(i); }
  private say(t: string, color: string = PAL.pale): void { for (const a of this.info) this.panel.drop(a); const a = this.panel.text(0, -222, t, 30, { fit: 1180, color }); this.info = [a, this.panel.plate(0, -222, a.width * a.scaleX + 44, 52, 'slip', 1)]; }
  private show(i: number): void { const { w, team } = this, d = w.dogs[i]; this.at = i; this.dogs.forEach((q, n) => { const on = team.includes(n); q.on.visible = on; q.pic.alpha = on ? 1 : 0.42; q.ring.visible = n === this.lead && on; }); this.panel.drop(this.count); this.count = this.panel.text(-616, -300, w.team(team.length), 34, { align: 'left', fit: 600 }); const tags = [willing(i) ? w.leads : w.asks, i === MO ? w.night : '', i === DADOU || i === ERDOU ? w.pair : '', i === SOCK ? w.nap : ''].filter((q) => q); this.say(langOf(this.ctx) === 'en' ? `${d[0]} ${d[1]}  ·  ${tags.join('  ·  ')}` : `${d[0]}　${d[1]}　·　${tags.join('　·　')}`); }
  update(dt: number): void { this.panel.update(dt); }
}
export class Gear {
  private panel: Panel;
  constructor(private ctx: Ctx, private from: { kind?: Kind; n?: number }) { lay(ctx, 'calm'); this.panel = this.build(); }
  private build(): Panel {
    const { ctx, from } = this, w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 20, 0.2), pics = ['sled', 'boots', 'straw'], keys: (keyof Kit)[] = ['sled', 'boots', 'straw'], back = (): void => (from.kind ? ctx.goto('team', from) : ctx.goto('races')); prepare(ctx, pics); head(ctx, p, w.gear, back, '', true);
    keys.forEach((k, i) => { const x = (i - 1) * 400, lv = m.kit[k], cost = PRICE[lv]; p.plate(x, 34, 376, 420, 'sheet', 1); p.picture(x, 154, pics[i], 150, 138); p.text(x, 58, w.kit[i], 42, { font: 'title', fit: 330 }); p.text(x, 6, w.kitLine[i], 28, { fit: 340, color: '#cfc8ee' }); for (let q = 0; q < 3; q++) p.keep(ctx.world.spawn({ x: x + (q - 1) * 56, y: -46, shape: { kind: 'circle', radius: 15, color: q < lv ? PAL.gold : '#4a4180' }, layer: 26 })); if (lv >= 3) { p.text(x, -120, w.full, 34, { color: PAL.gold }); return; } const can = m.coins >= cost, b = p.button(x, -120, 300, 92, can ? 'main' : 'off', () => { if (!can) { hear(ctx, 'no'); const t = p.text(0, -210, w.poor, 30, {}, 9); p.plate(0, -210, t.width + 40, 54, 'side', 8); return; } m.coins -= cost; m.kit[k]++; keep(ctx); hear(ctx, 'coin'); const key = p.mark >= 0; p.close(); this.panel = this.build(); if (key) this.panel.mark = 1 + i; }, `${w.buy}　${cost}`, 36); b.parts.push(p.picture(x - 112, -120, 'coin', 42, 42, 5)); });
    p.button(0, -292, 340, 100, 'side', back, from.kind ? w.depart : w.back, 38); p.first = Math.max(0, p.buttons.findIndex((q, i) => i > 0 && m.coins >= 45 && q.y === -120)); if (!p.first) p.first = p.buttons.length - 1; return p;
  }
  update(dt: number): void { this.panel.update(dt); }
}
/** This week's trail, one's own, and the trail for dogs that never lead. */
export class More {
  private panel: Panel;
  constructor(private ctx: Ctx) { lay(ctx, 'dawn'); this.panel = this.build(); }
  private build(mark = -1): Panel {
    const { ctx } = this, w = TEXT[langOf(ctx)], m = memory(ctx), p = new Panel(ctx, 20, 0.2), again = (): void => { keep(ctx); const k = p.mark; p.close(); this.panel = this.build(k); }; head(ctx, p, w.more, () => ctx.goto('races'), w.ledBy(m.led.length)); prepare(ctx, ['led', ...DOGS.map((d) => `${d.id}-still`)]);
    const col = (x: number, W: number, t: string, s: string): void => { p.plate(x, -44, W, 588, 'sheet', 1); p.text(x, 208, t, 42, { font: 'title', fit: W - 40 }); const a = p.text(x, 148, s, 27, { width: W - 44, color: '#cfc8ee' }); if (a.height > 80) a.scaleX = a.scaleY = 80 / a.height; }, B = (x: number, y: number, W: number, kind: Kind, n = 0): void => { const c = courseOf(ctx, { kind, n }), b = new Band(ctx, x, y, W, 90, 24, (t) => snowAt(c, t), 1e4, c.start, 999, true, c.km / 6.5); b.draw(0, [{ at: 0, run: true }]); for (const a of b.all) p.keep(a); };
    const wk = courseOf(ctx, { kind: 'week', n: 0 }), W1 = 350; col(-452, W1, w.week, w.weekLine); B(-452, 50, W1 - 30, 'week'); p.text(-452, -24, `${w.km(wk.km)}　${clock(wk.start)}`, 30); const wb = m.week && m.week.key === `${week()}` ? w.best(m.week.time.toFixed(1)) : ''; if (wb) p.text(-452, -72, wb, 30, { color: PAL.gold }); p.button(-452, -276, W1 - 40, 96, 'main', () => ctx.goto('team', { kind: 'week', n: 0 }), w.depart, 38);
    const o = m.own, X = -48; col(X, 430, w.own, w.ownLine); B(X, 50, 400, 'own'); ([[w.ownKm, `${o.km}`, (d: number): void => { o.km = Math.max(40, Math.min(360, o.km + d * 20)); }], [w.ownStart, clock(o.start), (d: number): void => { o.start = (o.start + d * 3 + 24) % 24; }], [w.ownSky, w.skies[o.sky], (d: number): void => { o.sky = (o.sky + d + 4) % 4; }]] as [string, string, (d: number) => void][]).forEach(([n, v, f], i) => { const y = -40 - i * 68; p.button(X - 172, y, 66, 60, 'side', () => { f(-1); again(); }, '−', 38); p.button(X + 172, y, 66, 60, 'side', () => { f(1); again(); }, '+', 38); p.text(X, y, `${n}　${v}`, 29, { fit: 260 }); }); const ob = m.ownBest[ownKey(m)]; p.button(X, -286, 390, 92, 'main', () => ctx.goto('team', { kind: 'own', n: 0 }), ob ? `${w.depart}　${ob.time.toFixed(1)} h` : w.depart, 36);
    const Y = 402; col(Y, 420, w.school, w.schoolLine); DOGS.map((_, i) => i).filter((i) => !willing(i)).forEach((d, k) => { const x = Y - 130 + (k % 3) * 130, y = 40 - Math.floor(k / 3) * 134, on = m.led.includes(d), b = p.button(x, y, 122, 126, on ? 'on' : 'card', () => ctx.goto('team', { kind: 'school', n: d })); b.parts.push(p.picture(x, y + 18, `${DOGS[d].id}-still`, 106, 80), p.text(x, y - 42, w.dogs[d][0], 26, { fit: 108 })); if (on) b.parts.push(p.picture(x + 46, y + 48, 'led', 30, 30, 6)); }); p.first = 1; if (mark >= 0) p.mark = mark; return p;
  }
  update(dt: number): void { this.panel.update(dt); }
}
