// One sitting at the table: a lesson with its three parts, a guest, the three old questions, the last lesson, a day of one's own, or practice out loud.
import type { Actor, Ctx } from '../../../engine/api/core';
import { PAL, pic } from './art';
import { Cards, Group, Leaf, MonthWall, Ring, SumWall, YearWall, type Wall } from './desk';
import { EXAM, EXAM_NEED, GUESTS, GUEST_PAY, LESSONS, NEED, THINK, ask, daily, guestAsk, leap, nextLeap, pinOf, road, today, wayOf, weekday, yearDay, years, type Ask, type Day } from './rules';
import { load, slowness, store, type Kept } from './state';
import { fill, sk, write } from './ui';
import { FINE, HOLIDAY, LI, LOOK, NAMES, T, WAIT, WHO, dateWord, dayLong, dayShort, fullDate, langOf, monthWord, say, yearWord, type Lang, type Line } from './words';

export type Job = { kind: 'lesson'; l: number; part?: 'look' | 'walk' | 'think' } | { kind: 'guest'; i: number } | { kind: 'daily' } | { kind: 'exam' } | { kind: 'own'; q: Day } | { kind: 'aloud' } | { kind: 'year' };
/** What came of it, for the page that follows. */
export interface Out { job: Job; right: number; of: number; secs: number; passed: boolean; first: boolean; blue: boolean; papers: number }
type Turn = { k: 'cards'; days: Day[]; turn: 'one' | 'all' } | { k: 'ask'; q: Day } | { k: 'day'; q: Day } | { k: 'year'; to: number } | { k: 'sum'; y: number } | { k: 'say'; w?: number; y?: number; n?: number; keep?: boolean };

function look(l: number, now: number): Turn[] {
  const D = (m: number, d: number, y = now): Day => ({ y, m, d }), lp = nextLeap(now), far = nextLeap(now + 1), old = (() => { let y = now - 5; while (!leap(y)) y--; return y; })();
  switch (l) {
    case 0: return [{ k: 'cards', days: [D(4, 4), D(6, 6), D(8, 8), D(10, 10), D(12, 12)], turn: 'one' }, { k: 'ask', q: D(6, 6) }, { k: 'say' }, { k: 'day', q: D(6, 13) }, { k: 'say' }];
    case 1: return [{ k: 'day', q: D(8, 11) }, { k: 'say', w: weekday(D(8, 11)), keep: true }, { k: 'day', q: D(8, 6) }, { k: 'say', w: weekday(D(8, 6)), keep: true }];
    case 2: return [{ k: 'day', q: D(12, 22) }, { k: 'say', w: weekday(D(12, 22)), keep: true }, { k: 'day', q: D(12, 31) }, { k: 'say', w: weekday(D(12, 31)), keep: true }];
    case 3: return [{ k: 'cards', days: [D(5, 9), D(9, 5)], turn: 'all' }, { k: 'cards', days: [D(7, 11), D(11, 7)], turn: 'all' }, { k: 'day', q: D(9, 18) }, { k: 'say', w: weekday(D(9, 18)), keep: true }];
    case 4: return [{ k: 'cards', days: [D(3, 7)], turn: 'all' }, { k: 'day', q: D(3, 3) }, { k: 'say', w: weekday(D(3, 3)), keep: true }];
    case 5: return [{ k: 'cards', days: [D(1, 3), D(2, 7)].map((q) => (leap(now) ? { ...q, y: now + 1 } : q)), turn: 'all' }, { k: 'cards', days: [D(1, 4, lp), D(2, 1, lp)], turn: 'all' }, { k: 'day', q: D(2, 29, lp) }, { k: 'say', w: yearDay(lp), keep: true }];
    case 6: return [{ k: 'cards', days: Array.from({ length: 12 }, (_, i) => D(i + 1, pinOf(now, i + 1))), turn: 'all' }, { k: 'say', keep: true }];
    case 7: return [{ k: 'year', to: now + 1 }, { k: 'say', w: yearDay(now + 1), y: now + 1, keep: true }, { k: 'year', to: far }, { k: 'say', w: yearDay(far), y: far, keep: true }];
    case 8: return [{ k: 'year', to: now - 7 }, { k: 'say', w: yearDay(now - 7), y: now - 7, keep: true }, { k: 'year', to: old }, { k: 'say', w: yearDay(old), y: old, keep: true }];
    case 9: return [{ k: 'sum', y: 2008 }, { k: 'say', w: yearDay(2008), y: 2008, keep: true }];
    default: return [{ k: 'sum', y: 1964 }, { k: 'say', w: yearDay(1964), y: 1964, keep: true }];
  }
}

export class Sitting extends Group {
  readonly now = today().y; private k: Kept; private leaf: Leaf | null = null; private ring: Ring | null = null; private wall: Wall | null = null; private cards: Cards | null = null; private folk: Actor | null = null; private stage: Group; private tally: Actor | null = null; private tallyT: Actor | null = null; private finger: Actor | null = null; private lead: [number, number][] = []; private leadT = 0;
  private part: 'look' | 'walk' | 'think' = 'think'; private qs: Ask[] = []; private asked: Ask[] = []; private i = -1; private right = 0; private secs = 0; private clock = 0; private state: 'wait' | 'ask' | 'done' | 'show' | 'look' = 'wait'; private go: (() => void) | null = null; private marks: Actor[] = []; private res: (0 | 1 | 2)[] = []; private peeked = false; private wide = false; private at = 0; private turns: Turn[] = []; private hold = 0; private spoken = 0; private said: Actor[] = []; private yearPart = false; private nextBtn: Actor[] = [];
  constructor(ctx: Ctx, readonly job: Job, private over: (o: Out) => void) {
    super(ctx, langOf(ctx)); this.k = load(ctx); this.img(0, 0, 'room', -20); this.stage = new Group(ctx, this.lang);
    if (job.kind === 'lesson') this.begin(job.part ?? 'look'); else if (job.kind === 'year') { this.part = 'look'; this.turns = [{ k: 'cards', days: [4, 6, 8, 10, 12].map((m) => ({ y: this.now, m, d: m })), turn: 'all' }, { k: 'say', keep: true }]; this.step(); }
    else { this.part = 'think'; const { now } = this; if (job.kind === 'guest') this.qs = [guestAsk(job.i, now)]; else if (job.kind === 'daily') this.qs = daily(this.k.done, slowness(this.k), now, Math.random); else if (job.kind === 'own') this.qs = [wayOf(job.q, now)]; else if (job.kind === 'exam') { const e = this.k.exam; if (e) { this.qs = e.list; this.right = e.right; } else for (let i = 0; i < EXAM; i++) this.qs.push(ask(11, i, now, this.qs, Math.random)); } this.dots(); this.next(); }
  }
  private get lesson(): number { return this.job.kind === 'lesson' ? this.job.l : -1; }
  private begin(part: 'look' | 'walk' | 'think'): void {
    this.clear(); this.part = part; this.right = 0; this.secs = 0; this.i = -1; this.res = []; const l = this.lesson; if (part === 'look') { this.turns = look(l, this.now); this.at = 0; this.step(); return; }
    this.qs = []; const n = part === 'walk' ? LESSONS[l].walk : THINK; for (let i = 0; i < n; i++) { const q = ask(l, i, this.now, [...this.asked, ...this.qs].slice(-12), Math.random); this.qs.push(q); } if (part === 'think') this.ctx.audio.play('drop', { volume: 0.7 }); this.dots(); this.next();
  }
  /** Where one is in the round. */
  private dots(): void { for (const m of this.marks) this.drop(m); this.marks = []; const { kind } = this.job, L = 40; if (kind === 'exam') { this.marks.push(this.txt(0, 594, say(T.examN, this.lang, this.right), 36, L, PAL.ink, { font: 'num' })); return; } if (kind === 'aloud' || kind === 'guest' || kind === 'own' || this.part === 'look') return; const n = this.qs.length; for (let i = 0; i < n; i++) this.marks.push(this.img((i - (n - 1) / 2) * 40, 594, 'dot' + (this.res[i] ?? 0), L)); }
  private clear(): void { this.stage.kill(); this.stage = new Group(this.ctx, this.lang); this.leaf?.kill(); this.leaf = null; this.ring?.kill(); this.ring = null; this.wall?.kill(); this.wall = null; this.cards?.kill(); this.cards = null; this.folk = this.tally = this.tallyT = this.finger = null; this.said = []; this.nextBtn = []; this.lead = []; }

  // ───────── Speech ─────────

  private speak(l: string, x: number, y: number, w: number, h: number, size = 32): void { for (const a of this.said) this.stage.drop(a); const f = fill(l, size, w - 44, h - 26), p = sk.panel({ x, y, width: w, height: h, style: 'hint', layer: 33 }); this.adopt(p); const t = this.stage.txt(x, y, f.text, f.size, 34, PAL.ink, { room: w - 30 }); this.said = [p, t]; }
  private adopt(a: Actor): Actor { return this.stage.add(a); }
  private talk(l: string): void { if (this.wide) this.speak(l, 0, 40, 676, 150, 40); else this.speak(l, 120, 474, 440, 168, 33); }
  private button(label: string, x: number, y: number, w: number, h: number, fn: () => void, style = 'main', size = 38, image = ''): void { const p = this.adopt(sk.panel({ x, y, width: w, height: h, style, layer: 50 })); this.nextBtn.push(p); if (image) this.nextBtn.push(this.stage.img(x, y, image, 52, 0.9)); else this.nextBtn.push(this.stage.txt(x, y + 1, label, size, 52, PAL.paper, { room: w - 26 })); p.onTap(() => { if (this.ctx.time.now - this.hold < 0.2) return; this.ctx.audio.play('tap', { volume: 0.5 }); fn(); }); }
  private unbutton(): void { for (const a of this.nextBtn) this.stage.drop(a); this.nextBtn = []; }

  // ───────── The first part: finding out ─────────

  private say(line: string): void { this.speak(line, 0, -20, 676, 150, 38); }
  private step(): void {
    const t = this.turns[this.at], { now, lang, ctx } = this; if (!t) { this.finishLook(); return; } this.unbutton(); this.state = 'look'; this.go = null; this.finger?.kill(); this.finger = null; this.lead = []; const l = this.lesson, src: Line = l < 0 ? (this.at ? LOOK[0][2] : T.newYear) : LOOK[l][this.at], w = t.k === 'say' ? (t.w ?? yearDay(now)) : yearDay(now), n = t.k === 'year' ? now - t.to : t.k === 'say' ? t.n ?? 0 : 0, line = say(src, lang, dayLong(w, lang), t.k === 'say' ? t.y ?? now : now, n), more = (): void => { this.at++; this.step(); };
    if (t.k !== 'say' && !(t.k === 'ask')) { this.wall?.kill(); this.wall = null; this.cards?.kill(); this.cards = null; } this.leaf?.kill(); this.leaf = null; this.ring?.kill(); this.ring = null; if (!this.folk) this.folk = this.stage.img(-176, -440, 'li.0', 28, 1.44); this.folk.setImage(pic(ctx, t.k === 'say' ? 'li.1' : 'li.0')); this.folk.alpha = 1; this.say(line);
    const guide = (p: [number, number][]): void => { this.lead = p; this.leadT = 0; };
    if (t.k === 'cards') { const c = (this.cards = new Cards(ctx, lang, t.days, 320)); c.limit = t.turn === 'one' ? 1 : 99; guide([c.where()]); c.onTurn = (left) => { this.finger?.kill(); this.finger = null; this.lead = []; if (t.turn === 'one') { c.onTurn = null; this.after(0.7, more); return; } if (left) guide([c.where()]); else this.after(0.5, () => this.ready(more)); }; }
    if (t.k === 'day') { const m = (this.wall = new MonthWall(ctx, lang, t.q, 320, true, true)); m.onStep = (s) => this.count(s.text, s.w, true); m.onGoal = more; guide(m.lead()); this.count('', yearDay(t.q.y), true); }
    if (t.k === 'year') { const m = (this.wall = new YearWall(ctx, lang, now, t.to, 330, true)); m.onStep = (s) => this.count(s.text, s.w, true); m.onGoal = more; guide(m.lead()); this.count('', yearDay(now), true); }
    if (t.k === 'sum') { const m = (this.wall = new SumWall(ctx, lang, t.y, 320)); m.onGoal = more; guide(m.lead()); }
    if (t.k === 'ask') { this.folk.alpha = 0; this.ring = new Ring(ctx, lang, this.k.sunday, (w2) => { const r = weekday(t.q); if (w2 !== r) { ctx.audio.play('hm', { volume: 0.5 }); this.ring?.lit(r); this.say(say(T.pinIs, lang, dateWord(t.q.m, t.q.d, lang), dayLong(r, lang))); } else { this.ring?.lit(r, 'right'); ctx.audio.play('day' + r); } this.ring?.shade(false); this.cards?.rest(); this.after(1.7, more); }); this.ring.pin(yearDay(now)); }
    if (t.k === 'say') { if (!t.keep) { if (this.cards) this.cards.rest(); } ctx.audio.play('yes', { volume: 0.6 }); this.after(0.35, () => this.ready(more)); }
  }
  private ready(fn: () => void): void { this.go = fn; this.unbutton(); this.button(say(T.on, this.lang), 190, -500, 290, 124, fn); }
  private finishLook(): void { if (this.job.kind === 'year') { this.end(true); return; } this.begin(LESSONS[this.lesson].walk ? 'walk' : 'think'); }
  /** The plate that counts along while one walks. */
  private count(text: string, w: number, low = false): void { if (w >= 0) w %= 7; const x = low ? 170 : 40, y = low ? -240 : 350; if (this.tally) this.stage.drop(this.tally); if (this.tallyT) this.stage.drop(this.tallyT); this.tally = this.tallyT = null; const s = [text, w >= 0 ? dayLong(w, this.lang) : ''].filter(Boolean).join('  '); if (!s) return; this.tally = this.adopt(sk.panel({ x, y, width: low ? 320 : 270, height: low ? 88 : 70, style: 'rowon', layer: 33 })); this.tallyT = this.stage.txt(x, y, s, low ? 36 : 32, 34, PAL.ink, { room: low ? 296 : 250 }); if (this.ring && w >= 0) this.ring.lit(w); }

  // ───────── Questions ─────────

  private lay(q: Ask, wide: boolean): void {
    this.clear(); this.wide = wide; const { ctx, lang, job } = this, exam = job.kind === 'exam', who = job.kind === 'guest' ? job.i : exam ? (this.i * 7 + this.right) % 22 : -1, face = who < 0 ? 'li.0' : `guest.${who}.0`; this.folk = this.stage.img(wide ? -190 : 268, wide ? 330 : 356, face, 28, wide ? 1.16 : 0.52); if (wide && who >= 0) { const f = this.folk; f.x -= 150; f.alpha = 0; void f.tween({ x: -190, alpha: 1 }, 0.35, 'out'); }
    this.leaf = wide ? new Leaf(ctx, lang, q, 168, 348, 1.16) : new Leaf(ctx, lang, q, -226, 430, 0.8); if (job.kind !== 'aloud') { this.ring = new Ring(ctx, lang, this.k.sunday, (w) => this.answer(w)); if (!wide && q.way !== 'sum' && q.way !== 'walk') this.ring.pin(yearDay(q.y)); }
  }
  private hang(q: Ask, yearFirst: boolean): void {
    this.wall?.kill(); const { ctx, lang } = this, far = q.way === 'walk' || q.way === 'sum'; this.yearPart = far && yearFirst; this.wall = this.yearPart ? (q.way === 'sum' ? new SumWall(ctx, lang, q.y, 80) : new YearWall(ctx, lang, this.now, q.y, 96, false)) : new MonthWall(ctx, lang, q, 92, !far); this.wall.onStep = (s) => this.count(s.text, s.w); this.count('', -1); if (far) this.tabs(q);
  }
  private tabList: Actor[] = [];
  private tabs(q: Ask): void { for (const a of this.tabList) this.stage.drop(a); this.tabList = []; [T.tabY, T.tabM].forEach((l, i) => { const x = -20 + i * 122, on = this.yearPart === (i === 0), p = this.adopt(sk.panel({ x, y: 286, width: 112, height: 60, style: on ? 'on' : 'tab', layer: 15 })); this.tabList.push(p, this.stage.txt(x, 286, say(l, this.lang), 28, 16, PAL.ink, { room: 100 })); p.onTap(() => { if (this.state === 'ask' && this.yearPart !== (i === 0)) { this.ctx.audio.play('flip', { volume: 0.4 }); this.hang(q, i === 0); } }); }); }
  private next(): void {
    this.i++; this.go = null; const { job, ctx, lang } = this; if (job.kind === 'aloud') { this.aloud(); return; } const q = this.qs[this.i]; if (!q) { this.finish(); return; }
    const walk = this.part === 'walk', now = yearDay(this.now); this.lay(q, !walk); this.peeked = false; this.clock = 0; this.state = 'ask'; this.hold = ctx.time.now;
    if (walk) { this.hang(q, true); const first = this.i === 0; this.talk(first ? (q.way === 'sum' ? say(T.peek, lang) : say(T.wallOn, lang) + (lang ? '。' : '. ') + say(T.yearPin, lang, dayLong(yearDay(q.way === 'given' ? q.y : this.now), lang))) : this.hintOf(q)); }
    else if (job.kind === 'guest') { ctx.audio.play('come', { volume: 0.6 }); this.talk(say(WHO[job.i][1], lang)); } else if (job.kind === 'exam') { ctx.audio.play('come', { volume: 0.4 }); this.talk(fullDate(q.y, q.m, q.d, lang) + (lang ? '？' : '?')); } else if (job.kind === 'own') this.talk(say(T.ownL, lang)); else if (job.kind === 'daily') this.talk(this.i ? this.hintOf(q) : say(T.todayL, lang)); else this.talk(this.i ? this.hintOf(q) : `${say(T.wallOff, lang)}${lang ? '。' : '. '}${say(T.yearPin, lang, dayLong(now, lang))}`);
    if (!walk && job.kind !== 'exam') this.button('', -286, -560, 116, 104, () => this.peek(), 'tab', 30, 'foot'); if (walk) this.button('', -286, -560, 116, 104, () => this.peek(), 'tab', 30, 'foot');
  }
  /** What Li says beside a question: a rhyme for the month, or something of his own. */
  private hintOf(q: Ask): string { const { lang } = this, m = q.m; if (this.part === 'walk' && this.lesson < 9) return say(T.pinIs, lang, dateWord(m, pinOf(q.y, m), lang), q.way === 'walk' ? '?' : dayLong(yearDay(q.y), lang)); return say(LI[(this.i * 3 + this.lesson + 8 + this.k.visits) % LI.length], lang); }
  private answer(w: number): void {
    if (this.state !== 'ask' || this.ctx.time.now - this.hold < 0.25) return; const q = this.qs[this.i], r = weekday(q), ok = w === r, { ctx, job } = this, sec = Math.min(60, this.clock); this.asked = [...this.asked, q].slice(-12); if (!this.peeked) { this.secs += sec; const m = this.k.months[q.m - 1]; m[0] += Math.round(sec * 10) / 10; m[1]++; if (!ok) m[2]++; }
    this.unbutton(); this.state = 'done'; if (job.kind === 'exam') this.examStep(q, ok); if (ok) { this.good(q); return; } ctx.audio.play('hm', { volume: 0.6 }); if (job.kind === 'exam') { this.ring?.lit(w); this.ring?.shade(false); this.talk(say(WAIT, this.lang)); if (this.folk) void this.folk.tween({ x: -520 }, 0.9, 'in'); this.after(1.1, () => this.next()); return; } this.note(false); this.explain(q);
  }
  /** The way is shown; the question does not count then. */
  private peek(): void { if (this.state !== 'ask') return; this.peeked = true; this.unbutton(); const m = this.k.months[this.qs[this.i].m - 1]; m[1]++; m[2]++; this.note(false); this.state = 'done'; this.explain(this.qs[this.i]); }
  private note(ok: boolean): void { if (this.job.kind === 'exam') return; this.res[this.i] = ok ? 1 : 2; if (ok) this.right++; this.dots(); }
  private good(q: Ask): void {
    const { ctx, lang, job } = this, r = weekday(q); if (job.kind === 'exam') { this.right++; this.dots(); } else this.note(true); this.ring?.lit(r, 'right'); this.ring?.shade(false); ctx.audio.play('day' + r, { volume: 0.8 }); ctx.audio.play('yes', { volume: 0.6 }); this.leaf?.turn(); this.folk?.setImage(pic(ctx, job.kind === 'guest' ? `guest.${job.i}.1` : job.kind === 'exam' ? this.happy() : 'li.1'));
    if (job.kind === 'guest') { this.remember(q); return; } const it = say(q.y > this.now || (q.y === this.now && job.kind !== 'exam') ? T.itNow : T.it, lang, dayLong(r, lang)); this.talk(job.kind === 'exam' ? say(FINE[(this.i * 3) % FINE.length], lang) : it); this.go = () => this.next(); this.state = 'show'; this.hold = ctx.time.now; this.spoken = job.kind === 'own' ? 99 : 1.5; if (job.kind === 'own') { this.unbutton(); this.button(say(T.on, lang), 0, -350, 170, 84, () => this.next(), 'main', 30); }
  }
  private happy(): string { return `guest.${(this.i * 7 + this.right - 1) % 22}.1`; }
  private remember(q: Ask): void { const { lang, job } = this; if (job.kind !== 'guest') return; const w = weekday(q); this.after(0.5, () => { this.talk(say(job.i === 0 && (w > 4 || q.m === 8) ? (w > 4 ? HOLIDAY : WHO[0][2]) : WHO[job.i][2], lang)); this.ctx.audio.play('thanks', { volume: 0.6 }); this.state = 'show'; this.spoken = 99; this.hold = this.ctx.time.now; this.go = () => this.end(true); this.button(say(T.on, lang), 0, -350, 170, 84, () => this.end(true), 'main', 30); }); }
  /** Walks from the known day to the asked one, first through the years if need be. */
  private explain(q: Ask): void {
    const { lang } = this, r = weekday(q), far = q.way === 'walk' || q.way === 'sum'; this.lay(q, false); this.ring?.shade(false); this.ring?.lit(-1); this.talk(say(T.wrong, lang)); this.state = 'done'; const end = (): void => { this.ring?.lit(r, 'right'); this.ctx.audio.play('yes', { volume: 0.5 }); this.leaf?.turn(); this.talk(this.wayText(q)); this.state = 'show'; this.spoken = 99; this.hold = this.ctx.time.now; const on = (): void => { if (this.job.kind === 'guest') { this.lay(q, true); this.leaf?.kill(); this.leaf = null; this.leaf = new Leaf(this.ctx, lang, q, 168, 348, 1.16); this.leaf.turn(); this.ring?.lit(r, 'right'); this.ring?.shade(false); this.folk?.setImage(pic(this.ctx, `guest.${this.job.i}.1`)); this.state = 'done'; this.remember(q); } else this.next(); }; this.go = on; this.button(say(T.next, lang), 0, -350, 170, 84, on, 'main', 30); };
    const month = (): void => { this.hang(q, false); this.ring?.pin(yearDay(q.y)); this.wall?.walk(end); }; if (far) { this.hang(q, true); this.wall?.walk(() => this.after(0.5, month)); } else month();
  }
  /** The same way in words. */
  private wayText(q: Ask): string { const { lang } = this, { weeks, days } = road(q), out: string[] = [say(T.pinIs, lang, dateWord(q.m, pinOf(q.y, q.m), lang), dayLong(yearDay(q.y), lang))]; if (weeks) out.push(`${weeks > 0 ? '+' : '−'}${Math.abs(weeks * 7)} = 0`); if (days) out.push(say(days > 0 ? T.plus : T.minus, lang, Math.abs(days))); else if (!weeks) out.push(say(T.zero, lang)); return out.join([', ', '、', '，'][lang]) + ['.', '。', '。'][lang]; }

  // ───────── Out loud ─────────

  private aloud(): void {
    const { ctx, lang } = this, d = Math.max(7, Math.min(11, this.k.done)), q = ask(Math.min(10, 6 + Math.floor(Math.random() * (d - 6))), 0, this.now, this.asked, Math.random); this.asked = [...this.asked, q].slice(-12); this.qs[this.i] = q; this.lay(q, true); this.state = 'wait'; this.talk(this.i ? fullDate(q.y, q.m, q.d, lang) : say(T.aloudL, lang));
    const dot: Actor[] = []; for (let s = 0; s < 4; s++) dot.push(this.stage.img((s - 1.5) * 70, -200, 'dot0', 30, 1.6)); for (let s = 0; s < 4; s++) this.after(s + 1, () => { if (dot[s].alive) dot[s].setImage(pic(ctx, 'dot1')); ctx.audio.play('step', { volume: 0.5 }); }); this.after(4.2, () => { this.leaf?.turn(); this.talk(say(T.itNow, lang, dayLong(weekday(q), lang))); ctx.audio.play('day' + weekday(q)); const on = (ok: boolean) => (): void => { this.res.push(ok ? 1 : 2); if (ok) this.right++; this.next(); }; this.button(say(T.yes, lang), 168, -380, 310, 150, on(true), 'main', 38); this.button(say(T.nope, lang), -168, -380, 310, 150, on(false), 'side', 34); this.go = on(true); this.state = 'show'; this.spoken = 99; });
  }

  // ───────── The end of a round ─────────

  private finish(): void {
    const { job, k, ctx } = this; this.state = 'wait'; this.go = null; if (job.kind === 'lesson') { if (this.part === 'walk') { store(ctx, k); this.begin('think'); return; } const l = job.l, passed = this.right >= NEED, secs = this.secs / Math.max(1, this.qs.length), first = passed && k.done <= l, blue = passed && secs <= LESSONS[l].ring && !k.blue[l], papers = first ? LESSONS[l].pay : 0; if (first) k.done = l + 1; if (blue) k.blue[l] = true; if (passed) k.best[l] = k.best[l] ? Math.min(k.best[l], secs) : secs; k.papers += papers; store(ctx, k); this.over({ job, right: this.right, of: this.qs.length, secs, passed, first, blue, papers }); return; }
    this.end(true);
  }
  private end(passed: boolean): void {
    const { job, k, ctx } = this; if (this.dead) return; this.state = 'wait'; this.go = null; let papers = 0, first = false; const secs = this.secs / Math.max(1, this.qs.length); if (job.kind === 'guest' && !k.served.includes(job.i)) { k.served.push(job.i); papers = GUEST_PAY; first = true; } if (job.kind === 'daily') { papers = this.right; } if (job.kind === 'year') k.year = this.now; if (job.kind === 'own' && !k.own.some((o) => o.y === job.q.y && o.m === job.q.m && o.d === job.q.d)) k.own.push(job.q);
    if (job.kind === 'exam') { passed = this.right >= EXAM_NEED; first = passed && k.done < 12; if (passed) { papers = first ? LESSONS[11].pay : 0; k.done = 12; k.exam = null; if (secs <= LESSONS[11].ring) k.blue[11] = true; } } k.papers += papers; store(ctx, k); this.over({ job, right: this.right, of: this.qs.length, secs, passed, first, blue: false, papers });
  }
  /** Keeps the last lesson: who is still to be asked, how many were right. */
  private examStep(q: Ask, ok: boolean): void { const { k } = this; const e = k.exam ?? { list: [...this.qs], right: 0 }; e.list = e.list.filter((o) => !(o.y === q.y && o.m === q.m && o.d === q.d)); if (ok) e.right++; k.exam = { list: [...e.list, ...(ok ? [] : [q])], right: e.right }; store(this.ctx, k); }

  // ───────── Every frame ─────────

  override update(dt: number): void {
    if (this.dead) return; super.update(dt); if (this.dead) return; this.stage.update(dt); this.leaf?.update(dt); this.wall?.update(dt); this.cards?.update(dt); const { input, time } = this.ctx; if (this.state === 'ask') { this.clock += dt; }
    const a = input.pressed('a') || input.pressed('ok') || input.pressed('enter'), young = time.now - this.hold < 0.25; if (this.state === 'show') { this.spoken -= dt; if ((this.spoken <= 0 || (!young && (a || (this.spoken < 90 && input.pointer.pressed)))) && this.go) { const g = this.go; this.go = null; this.state = 'wait'; g(); return; } return; }
    if (this.state === 'look') { if (this.go && (input.pressed('enter') || input.pressed('ok') || input.pressed('a'))) { const g = this.go; this.go = null; g(); return; } if (this.cards && a && !this.ring) this.cards.next(); }
    this.ring?.input(); if (this.dead) return; if (this.state === 'ask' && (input.pressed('show') || input.pressed('x'))) { this.peek(); return; } this.wall?.touch(); if (this.state === 'look' && this.wall) { const v = input.stick('move'), far = Math.hypot(v.x, v.y); if (far < 0.4) this.moved = false; else if (!this.moved) { this.moved = true; const w = this.wall as Wall & { nudge?(x: number, y: number): void }; w.nudge?.(Math.abs(v.x) >= Math.abs(v.y) ? Math.sign(v.x) : 0, Math.abs(v.x) < Math.abs(v.y) ? Math.sign(v.y) : 0); } if (a && this.wall instanceof SumWall) this.wall.next(); }
    this.guide(dt);
  }
  private moved = false;
  /** A hand that shows the way once in a while until somebody follows it. */
  private guide(dt: number): void {
    if (!this.lead.length || this.state !== 'look') return; this.leadT += dt; if (this.ctx.input.pointer.down) { this.leadT = -1.5; this.finger?.kill(); this.finger = null; return; } if (this.wall instanceof SumWall) this.lead = this.wall.lead(); if (this.leadT < 0.5) return; const t = (this.leadT - 0.5) % 2.6, n = this.lead.length; if (!this.finger) this.finger = this.stage.img(0, 0, 'finger', 45, 0.9); const p = n < 2 ? 0 : Math.min(0.999, Math.max(0, (t - 0.3) / 1.5)) * (n - 1), i = Math.floor(p), f = p - i, [x0, y0] = this.lead[i], [x1, y1] = this.lead[Math.min(n - 1, i + 1)]; this.finger.x = x0 + (x1 - x0) * f + 16; this.finger.y = y0 + (y1 - y0) * f - 46 - (n < 2 ? Math.max(0, Math.sin(t * 5)) * -10 : 0); this.finger.alpha = t > 2.1 ? Math.max(0, 1 - (t - 2.1) * 3) : Math.min(1, t * 5);
  }
  override kill(): void { this.clear(); super.kill(); }
  get sounding(): boolean { return this.state !== 'wait'; }
}
export { NAMES, GUESTS, monthWord, yearWord, years, write };
