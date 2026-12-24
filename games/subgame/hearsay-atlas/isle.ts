// One isle: the people on the quay talk, patches are laid, one walks out and sees, until everything stands where it is.

import type { Actor } from '../../../engine/api/core';
import { C } from './art';
import { isleOf, kindOf, L, Scene } from './common';
import { beside, BOOK2, clash, cost, DAY, EXTRA, fits, ground, guessed, home, judge, marks, MARKS, PAGE_PAY, path, PAY, setOut, size, step, steps, surest, wide, wrong, type Isle, type Mark, type Sight, type Trip } from './rules';
import { hear } from './sounds';
import { clamp, easeOut, Heap } from './stage';
import { GROUNDS, ISLE, MARK, NAMES, ONLY, PEOPLE, REL, say, sentence } from './words';

const MAP = { x: 0, y: 240, w: 624 }, TRAY = -168, HEADS = -264, ROWS = -334, FOOT = -580;
type Row = { i: number; k: number };

export class Island {
  private s: Scene; private o: Isle; private t: Trip; private n: number; private k: number; private w: number; private cells: Actor[] = []; private over: (Actor | null)[] = []; private patches = new Map<Mark, Actor>(); private list = new Heap(); private listed = ''; private heads: { img: Actor; ring: Actor; badge: Actor | null; mood: string }[] = []; private top = new Heap(); private foot = new Heap();
  private mode: 'talk' | 'think' | 'walk' | 'busy' | 'ask' | 'start' = 'busy'; private pick: Mark | null = null; private person = -1; private only = false; private page = 0; private drag: { m: Mark; from: number | null; x: number; y: number; far: boolean } | null = null; private trail: number[] | null = null; private walker: Actor; private threads: Actor[] = []; private glow: Actor[] = []; private aim: Actor; private cur = 0; private keyed = false; private pushed = false; private tip = new Heap(); private tipText = ''; private tipT = 0; private skip: (() => void) | null = null; private finger: Actor; private clock = 0; private sheet: Heap | null = null; private snack: { kill(): void } | null = null; private quiet = 0; private lesson: boolean;

  constructor(s: Scene) {
    this.s = s; const { kept, art } = s; this.n = kept.trip!.isle; this.t = kept.trip!.t; this.o = isleOf(kept, this.n); this.w = wide(this.o); this.k = MAP.w / Math.max(this.w, this.o.land.length); this.lesson = this.n === 0 && !kept.done[0];
    s.steer = false; this.cur = this.o.spots.pier!;
    s.button({ x: 312, y: 594, w: 76, h: 72, icon: art.get('pause'), iconSize: 38, layer: L.hud, tag: 'pause', go: () => this.pause() });
    this.map(); for (const m of [...marks(this.o)]) this.patch(m); this.people();
    this.walker = s.pic(art.get('walker'), 0, 0, L.walker, { width: 76 * this.k / 125, height: 92 * this.k / 125 }); this.aim = s.pic(art.get('aim'), 0, 0, L.walker + 1, { width: this.k * 1.05, height: this.k * 1.05 }); this.aim.visible = false; this.finger = s.pic(art.get('finger'), 0, 0, L.talk - 1); this.finger.visible = false; this.stand();
    s.onGround = (x, y) => this.press(x, y); s.each((dt) => this.tick(dt)); this.bar();
    s.ctx.platform.event('level_start', { level: this.n + 1 });
    const talked = this.t.day > 1 || this.t.out || Object.keys(this.t.laid).length || this.t.asked === -2; if (this.t.out) this.begin('walk'); else if (talked) this.begin('think'); else void this.quay();
  }
  private keep(): void { this.s.kept.trip = { isle: this.n, t: JSON.parse(JSON.stringify(this.t)) as Trip }; this.s.save(); }
  private at(c: number): [number, number] { const h = this.o.land.length; return [MAP.x + (c % this.w - (this.w - 1) / 2) * this.k, MAP.y + ((h - 1) / 2 - Math.floor(c / this.w)) * this.k]; }
  private cell(x: number, y: number): number { const h = this.o.land.length, i = Math.floor((x - MAP.x) / this.k + this.w / 2), j = Math.floor(h / 2 - (y - MAP.y) / this.k); return i < 0 || j < 0 || i >= this.w || j >= h ? -1 : j * this.w + i; }

  // ───────── the map ─────────

  private landName(c: number, on: boolean): string {
    const g = ground(this.o, c); if (g !== 'r') return `land-${g}-${on ? 1 : 0}`;
    const wet = (d: number): boolean => 'rs'.includes(ground(this.o, d)), x = c % this.w, m = (c >= this.w && wet(c - this.w) ? 1 : 0) | (x < this.w - 1 && wet(c + 1) ? 2 : 0) | (c + this.w < size(this.o) && wet(c + this.w) ? 4 : 0) | (x && wet(c - 1) ? 8 : 0); return `river-${m}-${on ? 1 : 0}`;
  }
  private map(): void {
    const { s, o } = this, { art } = s;
    for (let c = 0; c < size(o); c++) { const [x, y] = this.at(c); this.cells[c] = s.pic(art.get(this.landName(c, !!this.t.seen[c] || this.t.done)), x, y, L.land, { width: this.k + 0.6, height: this.k + 0.6 }); this.over[c] = null; this.sign(c);
      const sea = ground(o, c) === 's', r = c % this.w < this.w - 1 ? c + 1 : -1, d = c + this.w < size(o) ? c + this.w : -1;
      for (const [q, dx, dy, turn] of [[r, 0.5, 0, 90], [d, 0, -0.5, 0]] as const) if (q >= 0) { const wet = sea !== (ground(o, q) === 's') && ground(o, sea ? q : c) !== 'r', e = s.pic(art.get(wet ? 'coast' : 'edge'), x + dx * this.k, y + dy * this.k, L.line, { width: this.k, height: wet ? 16 : 8 }); e.angle = turn; } }
    const [px, py] = this.at(o.spots.pier!); s.pic(art.get('mark-pier'), px, py, L.patch, { width: this.k * 0.84, height: this.k * 0.84 });
  }
  private sign(c: number): void { const { s } = this, v = this.t.seen[c], [x, y] = this.at(c); this.over[c]?.kill(); this.over[c] = null; if (v === 1) { this.over[c] = s.pic(s.art.get('none'), x + this.k * 0.32, y - this.k * 0.32, L.line + 1, { width: 34, height: 34 }); } else if (v === 2) this.over[c] = s.pic(s.art.get('knot'), x, y, L.patch - 1, { width: this.k * 0.62, height: this.k * 0.62 }); }
  private colour(c: number): void { const { s } = this, a = this.cells[c], n = s.art.get(this.landName(c, true)); a.setImage(n); void s.run(0.25, (k) => { a.scaleX = a.scaleY = 1 + 0.06 * Math.sin(k * Math.PI); }); this.sign(c); }
  private stand(): void { const [x, y] = this.at(this.t.at); this.walker.x = x; this.walker.y = y + this.k * 0.14; this.walker.visible = this.t.out; }
  private thread(a: number, b: number): void { const { s } = this, [x, y] = this.at(a), [u, v] = this.at(b); for (const k of [0.2, 0.5, 0.8]) { const p = s.pic(s.art.get('thread'), x + (u - x) * k, y + (v - y) * k, L.path, { width: 32, height: 11 }); p.angle = Math.atan2(v - y, u - x) * 180 / Math.PI; this.threads.push(p); } }

  // ───────── patches ─────────

  private get rest(): Mark[] { return marks(this.o).filter((m) => !this.t.found.includes(m) && this.t.laid[m] === undefined && this.drag?.m !== m); }
  private patch(m: Mark): void { const a = this.s.pic(this.s.art.get('mark-' + m), 0, TRAY, L.patch); this.patches.set(m, a); const h = this.home(m); a.x = h[0]; a.y = h[1]; a.scaleX = a.scaleY = h[2]; }
  /** Where a patch lies: on the map, or in the row below it. */
  private home(m: Mark): [number, number, number] { const c = this.t.laid[m]; if (c !== undefined) { const [x, y] = this.at(c); return [x, y, this.k * 0.84 / 96]; } const all = marks(this.o).filter((v) => !this.t.found.includes(v)), n = all.length, gap = Math.min(100, 690 / n); return [(all.indexOf(m) - (n - 1) / 2) * gap, TRAY, Math.min(1, gap / 96)]; }
  private lay(m: Mark, c: number): boolean {
    const { t, o, s } = this, now = (Object.keys(t.laid) as Mark[]).find((v) => t.laid[v] === c && v !== m);
    if (t.found.includes(m) || now && t.found.includes(now) || t.seen[c] === 1 || t.seen[c] === 3 || !fits(o, m, c)) { hear(s.ctx, 'nope', { volume: 0.4 }); if (!fits(o, m, c)) this.hint(say(ONLY, s.lang, MARK[m][s.lang], [...MARKS[m]].map((g) => GROUNDS[g][s.lang]).join(s.lang === 'en' ? ' or ' : s.lang === 'ja' ? 'か' : '或')), 3); return false; }
    const was = t.laid[m]; if (now) { if (was !== undefined && fits(o, now, was)) t.laid[now] = was; else delete t.laid[now]; } t.laid[m] = c; hear(s.ctx, 'lay', { volume: 0.6 }); this.keep(); this.changed(); return true;
  }
  private takeOff(m: Mark): void { if (this.t.found.includes(m) || this.t.laid[m] === undefined) return; delete this.t.laid[m]; hear(this.s.ctx, 'back', { volume: 0.4 }); this.keep(); this.changed(); }
  private changed(): void { this.listed = ''; this.bar(); this.teachNext(); }

  // ───────── the people ─────────

  private people(): void { const { s, o } = this, n = o.folk.length, gap = Math.min(96, 700 / n); o.folk.forEach((f, i) => { const x = (i - (n - 1) / 2) * gap, ring = s.plate('gold', x, HEADS, gap - 2, 92, L.hud - 1); ring.visible = false; this.heads.push({ img: s.pic(s.art.get('who-' + f.who), x, HEADS, L.hud, { width: Math.min(88, gap), height: Math.min(88, gap) }), ring: ring, badge: null, mood: '' }); }); }
  private faces(): void {
    const { cracked, proven } = clash(this.o, this.t); this.heads.forEach((h, i) => { const mood = proven.includes(i) ? 'proven' : this.t.doubt.includes(i) ? 'doubt' : cracked.includes(i) ? 'torn' : ''; h.ring.visible = i === this.person; if (h.mood === mood) return; h.mood = mood; h.badge?.kill(); h.badge = mood ? this.s.pic(this.s.art.get(mood), h.img.x + 28, HEADS + 28, L.hud + 2, { width: 36, height: 36 }) : null; });
  }
  /** Which sentences are shown: of one person, about one mark, those that clash, or all when they are few. */
  private rows(): Row[] {
    const { o, t } = this, all = o.folk.flatMap((f, i) => f.says.map((_, k) => ({ i: i, k: k })));
    if (this.only) return all.filter((r) => judge(o, o.folk[r.i].says[r.k], { pier: o.spots.pier, ...t.laid }) === false);
    const m = this.drag?.m ?? this.pick; if (m) return all.filter((r) => { const c = o.folk[r.i].says[r.k]; return c[0] === m || c[2] === m; });
    if (this.person >= 0) return all.filter((r) => r.i === this.person); return all.length <= 8 ? all : all.filter((r) => r.i < 2);
  }
  private show(): void {
    const { s, o, t } = this, { art } = s, seen: Partial<Record<Mark, number>> = { pier: o.spots.pier }; for (const m of t.found) seen[m] = o.spots[m];
    const at = { pier: o.spots.pier, ...t.laid }, rows = this.rows(), big = this.person >= 0 && !this.pick && !this.only && !this.drag, pages = Math.max(1, Math.ceil(rows.length / 8)); this.page %= pages; const part = rows.slice(this.page * 8, this.page * 8 + 8), sig = JSON.stringify([part, big, t.laid, t.found, t.sure, t.asked, this.page, this.t.doubt]);
    if (sig === this.listed) return; this.listed = sig; this.list.clear(); this.faces(); const add = <T extends { kill(): void }>(a: T): T => this.list.add(a), word = (v: { en: string; ja: string; zh: string }): string => s.line(v);
    part.forEach((r, n) => {
      const c = o.folk[r.i].says[r.k], now = judge(o, c, at), sure = judge(o, c, seen), state = sure === false ? 'proven' : sure === true ? 'right' : t.asked === r.i && t.sure === r.k ? 'sure' : now === false ? 'torn' : '', w = big ? 560 : 346, h = big ? 62 : 50, x = big ? -64 : n % 2 ? 175 : -175, y = big ? ROWS - 8 - n * 64 : ROWS - 2 - (n >> 1) * 52, dim = sure === false ? 0.45 : 1, ink = C.ink;
      add(s.plate(state === 'torn' ? 'torn' : state === 'right' ? 'mint' : state === 'sure' ? 'gold' : 'line2', x, y, w, h, L.hud)).alpha = dim;
      const icon = big ? 52 : 42, [mid, end] = REL[c[1]], m = s.lang === 'en' ? mid.en.replace(/^is /, '') : word(mid), e = word(end), size = big ? 28 : s.lang === 'en' ? 23 : 27, L0 = x - w / 2 + 8; let u = L0; const put = (a: Actor): void => { add(a).alpha = dim; };
      if (!big) { put(s.pic(art.get('who-' + o.folk[r.i].who), u + 21, y, L.hud + 1, { width: 44, height: 44 })); u += 46; }
      put(s.pic(art.get('mark-' + c[0]), u + icon / 2, y, L.hud + 1, { width: icon, height: icon })); u += icon + 4; put(s.text(u, y, m, size, ink, L.hud + 1, { align: 'left' })); u += this.long(m, size) + 5; put(s.pic(art.get('mark-' + c[2]), u + icon / 2, y, L.hud + 1, { width: icon, height: icon })); u += icon + 4; if (e) put(s.text(u, y, e, size, ink, L.hud + 1, { align: 'left' }));
      if (state) add(s.pic(art.get(state), x + w / 2 - 22, y, L.hud + 2, { width: 32, height: 32 }));
    });
    if (big && !t.out) { const i = this.person, on = t.doubt.includes(i); add(s.button({ x: 288, y: ROWS - 72, w: 126, h: 176, icon: art.get('doubt'), iconSize: 62, kind: on ? 'gold' : 'button', layer: L.hud, tag: 'doubt', go: () => this.suspect(i) })); }
    if (pages > 1) add(s.button({ x: 312, y: ROWS + 32, w: 90, h: 48, label: `${this.page + 1}/${pages}`, size: 24, layer: L.hud + 4, tag: 'page', go: () => { this.page++; this.listed = ''; } }));
  }
  private long(text: string, size: number): number { let n = 0; for (const c of text) n += c >= '\u2e80' ? 1 : 'ijltf '.includes(c) ? 0.33 : 'mw'.includes(c) ? 0.86 : 0.58; return n * size * this.s.look.body(this.s.lang)[1]; }
  private suspect(i: number): void { const { t, s } = this; if (t.doubt.includes(i)) t.doubt = t.doubt.filter((v) => v !== i); else t.doubt.push(i); hear(s.ctx, 'doubt', { volume: 0.5 }); this.keep(); this.listed = ''; }

  // ───────── the quay ─────────

  private async quay(): Promise<void> {
    const { s, o } = this, { art } = s, kind = kindOf(s.kept, this.n), odd = this.n >= 6 && this.n < 11 ? this.n - 6 : this.n >= 100 && kind < 5 ? kind : -1; this.mode = 'talk'; let all = true;
    const veil = s.box(0, 0, 1700, 1700, '#0b1030', L.shade); veil.alpha = 0.55; const h = new Heap(); for (const a of s.tag(0, 520, s.nameOf(this.n), 40, L.sheet)) h.add(a);
    const skip = s.button({ x: 0, y: -520, w: 400, h: 88, label: s.word('skip'), size: 28, layer: L.sheet + 4, tag: 'skip', go: () => { all = false; this.skip?.(); } });
    for (let i = 0; i < o.folk.length && all; i++) {
      const f = o.folk[i], b = new Heap(), left = i % 2 === 0, x = left ? -200 : 200, p = b.add(s.pic(art.get('who-' + f.who), x, 190, L.sheet + 1, { width: 250, height: 250 })), way = i === 0 && odd >= 0 ? ISLE[6 + odd].way : undefined, hello = s.line(way ?? PEOPLE[f.who].hello[(this.n + i) % PEOPLE[f.who].hello.length]); hear(s.ctx, 'talk' + (1 + i % 3), { volume: 0.5 });
      for (const a of s.tag(left ? 120 : -120, 330, s.line(PEOPLE[f.who].name), 26, L.sheet + 1)) b.add(a);
      const text = s.wrapped(hello, 30, 560); b.add(s.plate('button', 0, -60, 660, 330, L.sheet)); b.add(s.text(0, 46, text, 30, '#6b5a86', L.sheet + 1));
      f.says.forEach((c, k) => b.add(s.text(0, -24 - k * 56, sentence(c[0], c[1], c[2], s.lang), Math.min(32, 1000 / Math.max(26, s.lang === 'en' ? sentence(c[0], c[1], c[2], 'en').length : 26)), C.ink, L.sheet + 1)));
      void s.run(0.3, (k) => { p.x = x + (left ? -300 : 300) * (1 - easeOut(k)); }); await this.tapOr(60); b.clear();
    }
    skip.kill(); const n = wrong(o), text = s.word(`wrong${n}` as 'wrong0', o.folk.length); for (const a of s.tag(0, 140, text, 34, L.sheet, 'button')) h.add(a); hear(s.ctx, 'out', { volume: 0.4 }); await this.tapOr(4); h.clear(); veil.kill();
    this.t.asked = -2; this.keep(); this.begin('think');
  }
  private tapOr(time: number): Promise<void> { return new Promise((done) => { let ok = false; const go = (): void => { if (ok) return; ok = true; this.skip = null; done(); }; void this.s.wait(0.2).then(() => { if (!ok) this.skip = go; }); void this.s.wait(time).then(go); }); }

  // ───────── the bar and the buttons ─────────

  private begin(mode: 'think' | 'walk'): void { this.mode = mode; this.bar(); this.listed = ''; this.stand(); if (mode === 'think') { for (const a of this.threads) a.kill(); this.threads = []; this.teachNext(); } }
  private bar(): void {
    const { s, t, o } = this, { art } = s; this.top.clear(); this.foot.clear(); if (this.mode === 'talk') return;
    for (const a of s.tag(-268, 594, s.word('day', t.day), 30, L.hud, 'dark', 260)) this.top.add(a);
    const n = steps(t), gap = Math.min(38, 430 / n); for (let i = 0; i < n; i++) this.top.add(s.pic(art.get(i < t.steps ? 'bead' : 'bead-off'), -158 + i * gap, 594, L.hud, { width: 32, height: 32 }));
    const { cracked } = clash(o, t), bad = wrong(o), all = marks(o).every((m) => t.laid[m] !== undefined), fit = all && cracked.length === bad && !t.done, text = fit ? s.word('could') : bad ? `${s.word(`wrong${bad}` as 'wrong0', o.folk.length)}  ${cracked.length ? s.word('clashes', cracked.length, o.folk.length) : ''}` : s.word('wrong0');
    const size = Math.min(26, 660 / Math.max(1, this.long(text, 1))); this.top.add(s.text(0, -101, text, size, fit ? C.gold : C.cream, L.hud));
    if (this.mode === 'think') {
      this.foot.add(s.button({ x: 0, y: FOOT, w: 300, h: 104, label: s.word('setOut'), kind: 'main', size: 40, layer: L.hud, tag: 'set-out', go: () => this.leave() }));
      this.foot.add(s.button({ x: -252, y: FOOT, w: 186, h: 88, label: s.word('compare'), kind: this.only ? 'gold' : 'button', size: 26, layer: L.hud, tag: 'compare', go: () => { this.only = !this.only; this.pick = null; this.page = 0; this.changed(); } }));
      if (t.with.includes('snack') && t.asked < 0) this.foot.add(s.button({ x: 252, y: FOOT, w: 186, h: 96, icon: art.get('thing-snack'), iconSize: 80, layer: L.hud, tag: 'snack', go: () => { this.mode = 'ask'; this.hint(s.word('hintAsk'), 99); } }));
      else this.foot.add(s.button({ x: 252, y: FOOT, w: 186, h: 88, label: s.word('clear'), size: 26, layer: L.hud, tag: 'clear', go: () => { for (const m of marks(o)) if (!t.found.includes(m)) delete t.laid[m]; hear(s.ctx, 'back', { volume: 0.4 }); this.keep(); this.changed(); } }));
    } else if (this.mode === 'walk') this.foot.add(s.button({ x: 0, y: FOOT, w: 380, h: 96, label: s.word('home'), size: 34, layer: L.hud, tag: 'home', go: () => void this.goHome(false) }));
  }
  private hint(text: string, time: number): void { this.tipT = time; if (text === this.tipText) return; this.tipText = text; this.tip.clear(); if (text) for (const a of this.s.tag(0, -496, text, 25, L.talk, 'button', 712)) this.tip.add(a); }
  private tell(key: string, text: string, time = 7): boolean { const { kept } = this.s; if (kept.told.includes(key)) return false; kept.told.push(key); this.s.save(); this.hint(text, time); return true; }
  private teachNext(): void {
    const { s, t, o } = this; if (this.mode !== 'think') return; const laid = marks(o).filter((m) => t.laid[m] !== undefined).length;
    if (this.lesson && t.day === 1) { this.hint(laid === 0 ? s.word('hintLay') : laid < 3 ? s.word('hintSide') : s.word('hintSet'), 99); return; }
    if (wrong(o) && this.tell('doubt', s.word('hintDoubt'), 9)) return;
    if (clash(o, t).cracked.length && this.tell('crack', s.word('hintCrack'), 9)) return;
    if (o.folk.some((f) => f.says.some((c) => 'NE'.includes(c[1]))) && this.tell('due', s.word('hintDue'), 7)) return;
    if (Object.values(t.seen).includes(2)) this.tell('fog', s.word('hintFog'), 7);
  }

  // ───────── walking ─────────

  private leave(): void {
    const { s, t } = this; if (this.mode !== 'think') return; this.pick = null; this.only = false; this.hint('', 0);
    if (t.with.includes('boat')) { this.mode = 'start'; this.hint(s.word('hintStart'), 99); this.bar(); return; } this.off(this.o.spots.pier!);
  }
  private off(from: number): void { const { s, o, t } = this, seen = setOut(o, t, from); hear(s.ctx, 'out', { volume: 0.5 }); this.keep(); this.begin('walk'); this.cur = from; void this.sights(seen); if (!s.kept.told.includes('walk')) this.tell('walk', s.word('hintWalk'), 8); }
  private async walk(way: number[]): Promise<void> {
    const { s, o, t } = this; if (this.mode !== 'walk' || !way.length) return; this.mode = 'busy'; this.hint('', 0);
    for (const c of way) {
      if (cost(o, t, c) > t.steps || !beside(o, t.at).includes(c)) break; const from = t.at, [x, y] = this.at(from), [u, v] = this.at(c), wet = 'rs'.includes(ground(o, c)), seen = step(o, t, c); this.keep(); hear(s.ctx, wet ? 'wade' : 'step' + (1 + t.way.length % 4), { volume: 0.4 }); this.thread(from, c); this.bar();
      await s.run(wet ? 0.3 : 0.22, (k) => { this.walker.x = x + (u - x) * k; this.walker.y = y + (v - y) * k + this.k * 0.14 + Math.abs(Math.sin(k * Math.PI)) * 9; }); await this.sights(seen); if (t.done) { await this.finish(); return; }
    }
    this.mode = 'walk'; this.cur = t.at; this.bar(); if (!beside(o, t.at).some((c) => cost(o, t, c) <= t.steps)) { await s.wait(0.5); await this.goHome(true); }
  }
  private async sights(all: Sight[]): Promise<void> {
    const { s, t, o } = this;
    for (const v of all) {
      const before = clash(o, { ...t, found: t.found.filter((m) => m !== v.here) }).proven; this.colour(v.cell); const [x, y] = this.at(v.cell);
      if (v.vague) { hear(s.ctx, 'vague', { volume: 0.5 }); await s.wait(0.12); this.tell('fog', s.word('hintFog'), 6); continue; }
      if (v.here) { hear(s.ctx, v.right ? 'stamp' : 'wrong', { volume: 0.6 }); const a = this.patches.get(v.here)!, g = s.pic(s.art.get('glint'), x, y, L.patch + 1, { width: this.k * 1.1, height: this.k * 1.1 }); await s.run(0.42, (k) => { a.scaleX = a.scaleY = this.k * 0.84 / 96 * (1 + 0.35 * Math.sin(k * Math.PI)); g.scaleX = g.scaleY = 0.8 + 0.7 * easeOut(k); g.alpha = 1 - k; }); g.kill(); }
      else if (v.back) { hear(s.ctx, 'wrong', { volume: 0.5 }); await s.wait(0.25); } else hear(s.ctx, 'empty', { volume: 0.25 });
      const now = clash(o, t).proven.filter((i) => !before.includes(i)); this.listed = ''; this.show(); if (now.length) { hear(s.ctx, 'caught', { volume: 0.6 }); for (const i of now) { const h = this.heads[i]; void s.run(0.6, (k) => { h.img.y = HEADS + 20 * Math.sin(k * Math.PI); }); } }
    }
  }
  private async goHome(dark: boolean): Promise<void> {
    const { s, t, o } = this; if (this.mode !== 'walk') return; this.mode = 'busy'; this.hint('', 0); hear(s.ctx, 'dark', { volume: 0.4 }); const v = s.box(0, 0, 1700, 1700, '#0b1030', L.shade); v.alpha = 0; const say2 = dark ? s.tag(0, 60, s.word('dark'), 32, L.sheet) : [];
    await s.run(0.5, (k) => { v.alpha = 0.7 * k; }); if (dark) await this.tapOr(1.6); home(o, t); this.keep(); for (const a of say2) a.kill(); this.begin('think'); void s.run(0.4, (k) => { v.alpha = 0.7 * (1 - k); }).then(() => v.kill());
  }

  // ───────── the isle is drawn ─────────

  private async finish(): Promise<void> {
    const { s, t, o } = this, { kept } = s; this.mode = 'talk'; this.bar(); this.pick = null; hear(s.ctx, 'whole', { volume: 0.7 });
    const [px, py] = this.at(o.spots.pier!), order = Array.from({ length: size(o) }, (_, c) => c).filter((c) => !t.seen[c]).sort((a, b) => Math.hypot(this.at(a)[0] - px, this.at(a)[1] - py) - Math.hypot(this.at(b)[0] - px, this.at(b)[1] - py)); for (const a of this.over) a?.kill(); this.over = this.over.map(() => null);
    for (const c of order) { this.cells[c].setImage(s.art.get(this.landName(c, true))); await s.wait(0.045); }
    this.walker.visible = false; await s.wait(0.4); const veil = s.box(0, 0, 1700, 1700, '#0b1030', L.shade); veil.alpha = 0.45;
    for (const [i, f] of o.folk.entries()) if (f.off) { const b = new Heap(); hear(s.ctx, 'talk' + (1 + i % 3), { volume: 0.5 }); b.add(s.pic(s.art.get('who-' + f.who), 0, 150, L.sheet, { width: 270, height: 270 })); for (const a of s.tag(0, -60, s.line(PEOPLE[f.who].oh), 32, L.sheet, 'button', 640)) b.add(a); await this.tapOr(5); b.clear(); }
    const quick = t.day <= o.days, guess = guessed(o, t), book1 = this.n < 100, old = book1 ? kept.done[this.n] : this.n < 120 ? kept.pages[this.n - 100] : this.n === 120 ? kept.last : null, res = { days: Math.min(t.day, old?.days ?? 99), guess: guess || !!old?.guess, quick: quick || !!old?.quick };
    const pay = old ? 0 : book1 ? PAY + (quick || guess ? EXTRA : 0) : PAGE_PAY; kept.ink += pay; if (book1) kept.done[this.n] = res; else if (this.n < 120) kept.pages[this.n - 100] = res; else if (this.n === 120) kept.last = res; else { kept.more++; kept.moreIsle = null; } kept.trip = null; s.save(); s.ctx.platform.event('level_end', { level: this.n + 1, won: true, days: t.day });
    if (this.n >= 100 && this.n < 120 && kept.names[this.n] === undefined) await this.christen();
    const h = new Heap(), next = this.n < 11 ? this.n + 1 : -1; h.add(s.plate('button', 0, 60, 620, 660, L.sheet)); h.add(s.sign(0, 312, s.nameOf(this.n), Math.min(48, 540 / Math.max(1, this.long(s.nameOf(this.n), 1))), '#c8452c', L.sheet + 1)); h.add(s.text(0, 246, t.day === 1 ? s.word('drawn1') : s.word('drawn', t.day), 34, C.ink, L.sheet + 1));
    const seals: [string, boolean, string][] = [['seal-whole', true, s.word('whole')], ['seal-quick', quick, s.word('quick', o.days)], ['seal-guess', guess, s.word('guess')]]; seals.filter((v) => v[0] !== 'seal-guess' || wrong(o) > 0).forEach(([n, on, text], i) => { const y = 160 - i * 88, p = h.add(s.pic(s.art.get(on ? n : 'seal-none'), -220, y, L.sheet + 1)); h.add(s.text(-160, y, s.wrapped(text, 28, 400), 28, on ? C.ink : '#8b83a0', L.sheet + 1, { align: 'left' })); if (on) void s.run(0.3, (k) => { p.scaleX = p.scaleY = 1 + 0.8 * (1 - easeOut(k)); p.alpha = k; }, 0.2 + i * 0.35).then(() => hear(s.ctx, 'stamp', { volume: 0.4 })); });
    if (pay) { for (let i = 0; i < pay; i++) h.add(s.pic(s.art.get('spool'), -220 + i * 62, -118, L.sheet + 1)); h.add(s.text(-220 + pay * 62 + 4, -118, s.word('took', pay), 28, C.ink, L.sheet + 1, { align: 'left' })); hear(s.ctx, 'thread', { volume: 0.4 }); }
    if (book1) for (const a of s.tag(0, -204, s.word('margin') + s.line(ISLE[this.n].margin), 26, L.sheet + 1, 'dark', 580)) h.add(a);
    s.deep++; if (next >= 0 && next !== 2 && !kept.done[next] && !(['shoes', 'snack', 'glass', 'boat'] as const).some((v) => kept.own.includes(v))) { h.add(s.button({ x: 0, y: -340, w: 420, h: 108, label: s.word('next'), kind: 'main', size: 38, layer: L.sheet + 1, tag: 'next', go: () => { kept.trip = { isle: next, t: freshTrip(isleOf(kept, next)) }; s.save(); s.ctx.goto('isle'); } })); s.lead('next'); h.add(s.button({ x: 0, y: -452, w: 420, h: 84, label: s.word('toAtlas'), size: 30, layer: L.sheet + 1, tag: 'atlas', go: () => s.ctx.goto('atlas') })); }
    else { h.add(s.button({ x: 0, y: -350, w: 420, h: 108, label: s.word('toAtlas'), kind: 'main', size: 38, layer: L.sheet + 1, tag: 'atlas', go: () => s.ctx.goto(this.n >= 100 ? 'second' : 'atlas') })); s.lead('atlas'); }
    if (this.n === BOOK2 - 1 && !old) for (const a of s.tag(0, 440, s.word('second'), 32, L.sheet + 1, 'gold')) h.add(a);
  }
  /** Three names to choose from. */
  private christen(): Promise<void> { const { s } = this, h = new Heap(), all = NAMES[0].length * NAMES[1].length; s.deep++; return new Promise((done) => { h.add(s.plate('button', 0, 60, 600, 520, L.sheet)); h.add(s.sign(0, 256, s.word('name'), 40, C.ink, L.sheet + 1)); for (let i = 0; i < 3; i++) { const id = (this.n * 37 + i * 13 + this.t.day * 7) % all; h.add(s.button({ x: 0, y: 140 - i * 112, w: 480, h: 96, label: s.named(id), size: 34, kind: 'gold', layer: L.sheet + 1, tag: 'name' + i, go: () => { s.kept.names[this.n] = id; s.save(); h.clear(); s.deep--; done(); } })); } s.lead('name0'); }); }

  // ───────── the hand ─────────

  private press(x: number, y: number): void {
    const { s, t } = this; if (s.deep) return; this.keyed = false; if (this.skip) { this.skip(); return; } if (this.quiet > 0) return; if (this.tipT > 0 && !this.lesson && this.mode !== 'ask' && this.mode !== 'start') this.hint('', 0);
    const c = this.cell(x, y), head = Math.abs(y - HEADS) < 48 ? this.heads.findIndex((h) => Math.abs(x - h.img.x) < Math.min(48, 350 / this.heads.length)) : -1;
    if (this.mode === 'ask') { if (head >= 0) this.ask(head); return; }
    if (this.mode === 'start') { if (c >= 0) this.launch(c); return; }
    if (head >= 0) { this.choose(head); return; }
    if (this.mode === 'walk') { if (c >= 0) this.trail = [t.at]; return; }
    if (this.mode !== 'think') return;
    const m = this.under(x, y); if (m) { this.drag = { m: m, from: t.laid[m] ?? null, x: x, y: y, far: false }; hear(s.ctx, 'lift', { volume: 0.4 }); this.listed = ''; return; }
    if (this.pick && c >= 0) { if (this.lay(this.pick, c)) this.pick = null; return; } if (this.pick || this.person >= 0 || this.only) { this.pick = null; this.person = -1; this.only = false; this.changed(); }
  }
  private under(x: number, y: number): Mark | null { let best: Mark | null = null, far = 60; for (const [m, a] of this.patches) { if (this.t.found.includes(m)) continue; const d = Math.max(Math.abs(x - a.x), Math.abs(y - a.y)); if (d < Math.min(far, Math.max(44, 50 * a.scaleX))) { far = d; best = m; } } return best; }
  private choose(i: number): void { this.pick = null; this.only = false; this.page = 0; if (this.person === i) this.person = -1; else { this.person = i; hear(this.s.ctx, 'talk' + (1 + i % 3), { volume: 0.4 }); } this.changed(); }
  private ask(i: number): void { const { s, t, o } = this; t.asked = i; t.sure = surest(o, i); this.keep(); this.mode = 'think'; this.person = i; hear(s.ctx, 'talk' + (1 + i % 3), { volume: 0.5 }); this.bar(); this.listed = ''; this.hint(s.word('sure'), 5); }
  private launch(c: number): void { if (!'rs'.includes(ground(this.o, c))) { hear(this.s.ctx, 'nope', { volume: 0.4 }); return; } this.off(c); }
  private hold(): void {
    const { s, t, o } = this, p = s.ctx.input.pointer;
    if (this.drag) { const d = this.drag, a = this.patches.get(d.m)!; if (Math.hypot(p.x - d.x, p.y - d.y) > 14) d.far = true; if (d.far) { a.x = p.x; a.y = p.y + (s.ctx.input.device === 'touch' ? 46 : 0); a.layer = L.drag; a.scaleX = a.scaleY = 1.12; this.shine(d.m); }
      if (!p.down) { this.drag = null; this.shine(null); a.layer = L.patch; this.listed = ''; if (!d.far) { if (this.pick === d.m) { if (this.rows().length > 8) this.page++; else this.pick = null; } else { this.pick = d.m; this.page = 0; } this.person = -1; this.only = false; } else { const c = this.cell(p.x, p.y + (s.ctx.input.device === 'touch' ? 46 : 0)); if (c >= 0 && c !== d.from) this.lay(d.m, c); else if (c < 0) this.takeOff(d.m); } } }
    if (this.trail) {
      const c = this.cell(p.x, p.y), way = this.trail, end = way[way.length - 1]; if (c >= 0 && c !== end) { const back = way.indexOf(c), used = way.slice(1).reduce((n, v) => n + cost(o, t, v), 0); if (back >= 0) way.length = back + 1; else if (beside(o, end).includes(c) && used + cost(o, t, c) <= t.steps) way.push(c); }
      this.trace(way); if (!p.down) { this.trail = null; this.trace([]); if (way.length > 1) void this.walk(way.slice(1)); else if (c >= 0 && c !== t.at) this.goTo(c); }
    }
  }
  private goTo(c: number): void { const way = path(this.o, this.t, c); if (way.length) void this.walk(way); else hear(this.s.ctx, 'nope', { volume: 0.4 }); }
  private ghost: Actor[] = []; private traced = '';
  private trace(way: number[]): void { const sig = way.join(); if (sig === this.traced) return; this.traced = sig; for (const a of this.ghost) a.kill(); this.ghost = []; for (let i = 1; i < way.length; i++) { const [x, y] = this.at(way[i]); const a = this.s.pic(this.s.art.get('glint'), x, y, L.path, { width: this.k * 0.92, height: this.k * 0.92 }); a.alpha = 0.7; this.ghost.push(a); } }
  /** Lights the places where a patch may lie. */
  private lit: Mark | null = null;
  private shine(m: Mark | null): void { if (m === this.lit) return; this.lit = m; for (const a of this.glow) a.kill(); this.glow = []; if (!m) return; const { t, o } = this; for (let c = 0; c < size(o); c++) if (fits(o, m, c) && t.seen[c] !== 1 && t.seen[c] !== 3) { const [x, y] = this.at(c), b = this.s.box(x, y, this.k - 10, this.k - 10, C.gold, L.line + 2, 14); b.alpha = 0.3; this.glow.push(b); } }
  private keys(): void {
    const { s, t, o } = this, { input } = s.ctx, st = input.stick('move'), push = Math.hypot(st.x, st.y) > 0.6, fresh = push && !this.pushed; this.pushed = push; const use = input.pressed('use'), any = fresh || use || input.pressed('next') || input.pressed('who') || input.pressed('doubt') || input.pressed('go') || input.pressed('undo');
    if (this.skip) { if (use || input.pressed('go')) this.skip(); return; } if (!any || this.mode === 'busy' || this.mode === 'talk') return; const was = this.keyed; this.keyed = true; const n = o.folk.length;
    if (fresh && was) { const dx = Math.abs(st.x) > Math.abs(st.y) ? Math.sign(st.x) : 0, dy = dx ? 0 : -Math.sign(st.y), x = clamp(this.cur % this.w + dx, 0, this.w - 1), y = clamp(Math.floor(this.cur / this.w) + dy, 0, o.land.length - 1); if (this.mode === 'ask') this.choose((Math.max(0, this.person) + (dx || dy) + n) % n); else this.cur = y * this.w + x; hear(s.ctx, 'move', { volume: 0.3 }); return; }
    if (input.pressed('who')) { this.choose((this.person + 1) % n); return; }
    if (input.pressed('doubt') && !t.out) { if (this.person >= 0) this.suspect(this.person); else this.choose(0); return; }
    if (this.mode === 'ask') { if (use) this.ask(Math.max(0, this.person)); else if (input.pressed('undo')) { this.mode = 'think'; this.hint('', 0); } return; }
    if (this.mode === 'start') { if (use || input.pressed('go')) this.launch(this.cur); return; }
    if (this.mode === 'walk') { if (use) { if (this.cur !== t.at) this.goTo(this.cur); } else if (input.pressed('go') || input.pressed('undo')) void this.goHome(false); return; }
    if (input.pressed('next')) { const all = marks(o).filter((m) => !t.found.includes(m)); this.pick = all[(all.indexOf(this.pick as Mark) + 1) % all.length]; this.person = -1; this.only = false; this.page = 0; if (t.laid[this.pick] !== undefined) this.cur = t.laid[this.pick]!; hear(s.ctx, 'lift', { volume: 0.4 }); this.listed = ''; return; }
    if (use) { const here = (Object.keys(t.laid) as Mark[]).find((m) => t.laid[m] === this.cur && !t.found.includes(m)); if (this.pick) { if (this.lay(this.pick, this.cur)) this.pick = null; } else if (here) { this.pick = here; hear(s.ctx, 'lift', { volume: 0.4 }); this.listed = ''; } else { this.pick = this.rest[0] ?? null; this.listed = ''; } return; }
    if (input.pressed('undo')) { if (this.pick && t.laid[this.pick] !== undefined) this.takeOff(this.pick); this.pick = null; this.person = -1; this.only = false; this.changed(); return; }
    if (input.pressed('go')) this.leave();
  }

  // ───────── all the time ─────────

  private tick(dt: number): void {
    const { s, t } = this, { input } = s.ctx; this.clock += dt; this.quiet -= dt;
    if (!s.deep && this.quiet <= 0) { this.hold(); if (input.device !== 'touch') this.keys(); if (input.pressed('pause') && this.mode !== 'talk' && this.mode !== 'busy') this.pause(); }
    for (const [m, a] of this.patches) { if (this.drag?.m === m && this.drag.far) continue; const [x, y, k] = this.home(m), go = Math.min(1, dt * 14), up = this.pick === m ? 1.14 : 1; if (this.mode !== 'busy' || !t.found.includes(m)) { a.x += (x - a.x) * go; a.y += (y + (up > 1 ? 6 : 0) - a.y) * go; a.scaleX += (k * up - a.scaleX) * go; a.scaleY = a.scaleX; } }
    if (this.mode !== 'talk') this.show(); if (!this.drag) this.shine(this.pick && this.mode === 'think' ? this.pick : null);
    this.aim.visible = this.keyed && !s.deep && (this.mode === 'think' || this.mode === 'walk' || this.mode === 'start'); if (this.aim.visible) { const [x, y] = this.at(this.cur); this.aim.x = x; this.aim.y = y; }
    if (this.tipT > 0) { this.tipT -= dt; if (this.tipT <= 0) this.hint('', 0); }
    // The very first patch: a fingertip shows the way of it.
    const show = this.lesson && this.mode === 'think' && !this.drag && !s.deep && t.day === 1 && t.laid.bridge === undefined && !this.pick && Object.keys(t.laid).length === 0; this.finger.visible = show; if (show) { const q = this.clock % 2.6, [x, y] = this.home('bridge'), [u, v] = this.at(this.o.spots.pier! - this.w), k = easeOut(clamp((q - 0.5) / 1.2, 0, 1)); this.finger.x = x + (u - x) * k + 16; this.finger.y = y + (v - y) * k - 34; this.finger.alpha = q > 2.2 ? 0 : 1; }
  }
  private pause(): void {
    const { s } = this; if (this.sheet || s.deep) return; const h = new Heap(); this.sheet = h; this.drag = null; this.trail = null; this.trace([]); s.deep++; s.ctx.platform.mayLeave(true); const v = h.add(s.box(0, 0, 1700, 1700, '#0b1030', L.shade)); v.alpha = 0.6; h.add(s.plate('button', 0, 30, 560, 560, L.sheet));
    const close = (): void => { h.clear(); this.sheet = null; s.deep--; s.ctx.platform.mayLeave(false); this.quiet = 0.25; s.onBack = null; };
    h.add(s.sign(0, 240, s.word('rest'), 46, C.ink, L.sheet + 1)); h.add(s.text(0, 178, s.wrapped(s.word('kept'), 27, 480), 27, C.ink, L.sheet + 1));
    h.add(s.button({ x: 0, y: 80, w: 430, h: 104, label: s.word('resume'), kind: 'main', size: 38, layer: L.sheet + 1, tag: 'resume', go: close })); h.add(s.button({ x: 0, y: -40, w: 430, h: 92, label: s.word('toAtlas'), size: 30, layer: L.sheet + 1, tag: 'atlas', go: () => s.ctx.goto(this.n >= 100 ? 'second' : 'atlas') }));
    h.add(s.button({ x: 0, y: -156, w: 430, h: 88, label: s.word('leave'), size: 28, layer: L.sheet + 1, tag: 'leave', go: () => s.ctx.goto('title') })); s.lead('resume'); s.onBack = close;
  }
}
export function freshTrip(o: Isle, items: Trip['with'] = []): Trip { const t: Trip = { day: 1, steps: DAY, at: o.spots.pier!, out: false, laid: {}, seen: { [o.spots.pier!]: 3 }, found: [], doubt: [], guess: null, with: items, asked: -1, sure: -1, way: [], done: false }; t.steps = steps(t); return t; }
