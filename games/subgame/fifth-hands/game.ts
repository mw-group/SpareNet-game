// The valley on the screen: months, the stones' turns, handing over, twenty-five years.
// The rules know nothing of this; here a choice is waited for, given to the rules, and what they did is shown.
import type { Actor, Ctx } from '../../../engine/api/core';
import { at, C, HOME, PAINTINGS, ROW } from './art';
import { close, headOf, Heap, L, Scene, snap } from './common';
import { able, act, begin, block, can, clearRoad, CRAFTS, front, GENERATIONS, hand, hands, hardOf, hiveOf, HOUSES, next, nextLevel, PLACES, reach, retry, ROADS, settle, STONES, tempers, THINGS, TOP, treeOf, use, walk, wallOf, worth, type Act, type Battle, type Family, type Kind, type Plot, type Stone, type Thing } from './rules';
import { hear } from './sounds';
import { ease, easeBack, easeOut, lengthOf } from './stage';
import { AFTER, CRAFT, LEAVE, LETTER, REGRET, ROAD, STONE, TABLETS, TALK, TEMPER, THING, type Word } from './words';

const GROWN = [1.3, 0.95, 0.78, 0.66, 0.6], KINDS = Object.keys(STONES) as Kind[], copy = <T>(o: T): T => JSON.parse(JSON.stringify(o)) as T;
/** What a plot will be in twenty-five years. */
const aged = (p: Plot | null): Plot | null => { if (!p) return null; const q = { ...p, age: p.age + 1 }; if (q.k === 'wall') { q.hp -= 3; if (q.age > 2 || q.hp <= 0) return null; } return q; };
const nameOf = (k: Thing, age: number): string => k === 'tree' ? 'tree-' + Math.min(4, age) : k === 'wall' ? 'wall-' + Math.min(2, age) : k === 'hive' ? 'hive-' + Math.min(3, age) : 'ditch-' + Math.min(1, age);
interface Walker { k: Kind; pic: Actor; plate: Actor; hp: Actor; rope: Actor; x: number; y: number; road: number; pos: number; layer: number; /** The how manyth on its place. */ n: number }

export class Valley extends Scene {
  private f: Family; private plots: Heap[] = Array.from({ length: 12 }, () => new Heap()); private walkers = new Map<number, Walker>(); /** Houses lost by each road in this winter. */ private slipped = [0, 0, 0]; private heaps = new Heap(); private homes: Actor[] = []; private folk: Actor[] = []; private hud = new Heap(); private marks = new Heap(); private note = new Heap(); private bubble = new Heap(); private hint = new Heap();
  private sel = -1; private did: ((a: Act | null) => void) | null = null; private pick: ((a: [number, number] | null) => void) | null = null; private drag: { i: number; x: number; y: number; ghost: Actor | null } | null = null; private ground: Actor;
  constructor(ctx: Ctx) {
    super(ctx, 'play'); this.f = this.kept.fam!; const f = this.f; this.ground = this.behind('valley-' + f.gen, 1660, 760); this.season();
    HOME.forEach(([x, y]) => { this.homes.push(this.stand('house-0', x, y, L.road + (y > 90 ? 0 : y > -30 ? 20 : 40))); }); this.people();
    for (let i = 0; i < 12; i++) { this.plot(i); const [x, y] = at(Math.floor(i / PLACES), i % PLACES), aim = this.pic(this.art.get('spot-aim'), x, y, L.spot + 1); aim.alpha = 0; this.spot({ x: x, y: y + 18, w: 176, h: 112, layer: L.spot, tag: 'q' + i, bare: true, alive: () => !f.battle, go: () => this.press1(i), big: (k) => { aim.alpha = k * 0.9; } }); }
    this.onBack = () => this.pause(); this.button({ x: -590, y: 322, w: 84, h: 66, icon: this.art.get('bars'), iconSize: 44, layer: L.hud, tag: 'pause', go: () => this.pause() });
    this.each(() => { this.carry(); if (this.steer && !this.deep && this.did && ctx.input.pressed('look')) void this.future(3); }); void this.loop();
  }
  private stand(name: string, x: number, foot: number, layer: number, z = 1): Actor { const [w, h] = PAINTINGS[name]; return this.pic(this.art.get(name), x, foot + (h / 2 - 12) * z, layer, { width: w * z, height: h * z }); }
  private season(): void { const tone = ['', '#e08a3c', '#dfe9f2'][Math.min(2, this.f.season)]; if (tone) this.box(0, 0, 2600, 1600, tone, L.tint).alpha = this.f.season === 2 ? 0.3 : 0.14; }
  private people(): void { const h = headOf(this.f, this.f.gen); this.folk = [this.stand(`b${h}-0`, -350, -30, L.road + 21)]; this.folk[0].y = -30 + 56; for (const e of [0, 1]) if (this.f.gen < GENERATIONS - 1) { const a = this.stand('c' + (1 + 2 * this.f.gen + e), e ? -352 : -338, 0, L.road + (e ? 41 : 1)); a.y = [96, -150][e] + 56; this.folk.push(a); } }
  private pause(): void { if (this.sel >= 0) { this.choose(-1); return; } this.sheet([['back', 'on', () => undefined], ['leave', 'out', () => { this.save(); this.ctx.goto('title'); }]], 'pause', 'keep'); }

  // ───────── what stands on the ground ─────────

  /** A number on a small plate: dark for what it stops, yellow for what it stings. */
  private count(h: { add<T extends { kill(): void }>(a: T): T }, x: number, y: number, n: number, kind: string, layer: number): [Actor, Actor] { const t = String(Math.round(n * 10) / 10); return [h.add(this.plate(kind, x, y, 30 + t.length * 15, 36, layer)), h.add(this.text(x, y + 1, t, 26, kind === 'dark' || kind === 'main' ? C.cream : C.ink, layer + 1))]; }
  private plot(i: number, p: Plot | null = this.f.plots[i], grow = false): void {
    const h = this.plots[i], b = this.f.battle; h.clear(); if (!p) return; const road = Math.floor(i / PLACES), [x, y] = at(road, i % PLACES), layer = L.road + road * 20, down = !!b?.open[i], z = p.k === 'tree' ? GROWN[Math.min(4, p.age)] : 1, foot = p.k === 'tree' ? y + 13 : p.k === 'hive' ? y + 6 : y - 6, a = h.add(p.k === 'ditch' ? this.pic(this.art.get(nameOf(p.k, p.age)), x, y - 2, L.road - 4) : this.stand(nameOf(p.k, p.age), x, foot, layer, z)); if (down) a.alpha = 0.35;
    if (p.by < this.f.gen) h.add(this.pic(this.art.get('cord'), x + (p.k === 'tree' ? 14 : 50), foot + (p.k === 'tree' ? 22 + 8 * Math.min(4, p.age) : p.k === 'ditch' ? 24 : 26), layer + 2, { width: 34, height: 29 }));
    const n = b ? block(this.f, b, i) : p.k === 'tree' ? treeOf(this.f, p.age) : p.k === 'wall' ? p.hp : 0; if (n > 0) this.count(h, x - (p.k === 'tree' ? 40 : 56), y - 16, n, 'dark', layer + 3); else if (p.k === 'hive') this.count(h, x - 60, y - 16, hiveOf(this.f, p.age), 'on', layer + 3);
    if (grow) { const w = a.scaleX; void this.run(0.4, (k) => { if (a.alive) a.scaleX = a.scaleY = w * (0.3 + 0.7 * easeBack(k)); }); }
  }
  private puff(x: number, y: number, z = 1): void { const a = this.pic(this.art.get('puff'), x, y, L.tag + 4); void this.run(0.5, (k) => { a.scaleX = a.scaleY = z * (0.6 + 0.8 * k); a.alpha = 1 - k; }).then(() => a.kill()); }
  private rise(x: number, y: number, text: string, color: string = C.red): void { const a = this.sign(x, y, text, 40, color, L.tag + 6, { line: C.cream, width: 8 }); void this.run(0.9, (k) => { a.y = y + 40 * easeOut(k); a.alpha = k < 0.6 ? 1 : (1 - k) / 0.4; }).then(() => a.kill()); }

  // ───────── words ─────────

  private say(text: string): void { this.note.clear(); this.hint.clear(); for (const a of this.tag(20, -196, text, 26, L.tip, 'tip', 1100)) this.note.add(a); }
  /** A line once in a game's life, on its own plate over the hills. */
  private once(id: Word, color = 'on'): boolean { if (this.f.no || !this.tell(id)) return false; this.hint.clear(); for (const a of this.tag(20, -196, this.word(id), 27, L.tip, color, 1100)) this.hint.add(a); return true; }
  private speak(who: number, kid: boolean, text: string): void {
    this.bubble.clear(); const wide = lengthOf(text, 27) > 1150 ? 860 : 640, t = this.wrapped(text, 27, wide), rows = t.split('\n'), w = Math.max(...rows.map((r) => lengthOf(r, 27))) + 150, h = Math.max(82, rows.length * 36 + 28), x = 60, y = 246, a = [this.bubble.add(this.plate('tip', x, y, w, h, L.tip + 2)), this.bubble.add(this.text(x + 46, y, t, 27, C.ink, L.tip + 3)), this.bubble.add(this.bust(who, 0, x - w / 2 + 44, y + 4, 108, L.tip + 4, kid))]; for (const v of a) v.alpha = 0; void this.run(0.25, (k) => { for (const v of a) if (v.alive) v.alpha = k; }); hear(this.ctx, 'talk', { volume: 0.4 });
  }
  private talk(): void { const f = this.f, v = f.no ? undefined : TALK.find((t) => t[0] === f.gen && t[1] === f.season && t[2] === f.month); if (!v) return; const [, , , who, line] = v, kid = who > 0; this.speak(kid ? f.gen > 3 ? who * 2 - 1 : 2 * f.gen + who : headOf(f, f.gen), kid, this.line(line)); }

  // ───────── the course of things ─────────

  private async loop(): Promise<void> {
    const f = this.f; this.steer = false; await this.intro();
    for (;;) {
      if (f.battle) { if (!f.battle.over) await this.fight(); if (await this.after()) return; } else if (f.season > 2) { await this.handOver(); return; } else {
        await this.months(); const r = f.gen === GENERATIONS - 1 && f.season === 2 ? clearRoad(f) : null; if (r && await this.ask(r.left)) { close(this.kept, f, r.left ? 'half' : 'way'); this.save(); this.ctx.goto('end'); return; }
        begin(f); this.save(); for (let i = 0; i < 12; i++) this.plot(i); hear(this.ctx, 'horn', { volume: 0.5 });
      }
    }
  }
  private top(right: string): void {
    const { f, hud } = this, a = `${this.word('gen', f.gen + 1)}  ${this.nameOf(headOf(f, f.gen))}`, b = f.battle ? this.word('turn', f.battle.turn) : this.word((['spring', 'autumn', 'winter'] as Word[])[Math.min(2, f.season)]), w = lengthOf(a, 27) + lengthOf(b, 25) + 90; hud.add(this.plate('tip', -536 + w / 2, 322, w, 60, L.hud)); hud.add(this.text(-512, 323, a, 27, C.ink, L.hud + 1, { align: 'left' })); hud.add(this.text(-560 + w, 323, b, 25, C.soft, L.hud + 1, { align: 'right' }));
    const v = lengthOf(right, 27) + 60 + (f.battle ? 46 : 0), x = -522 + w + v / 2; hud.add(this.plate('main', x, 322, v, 60, L.hud)); if (f.battle) hud.add(this.pic(this.art.get('house-0'), x - v / 2 + 44, 324, L.hud + 1, { width: 62, height: 46 })); hud.add(this.text(x + (f.battle ? 26 : 0), 323, right, 27, C.cream, L.hud + 1));
    const who = headOf(f, f.gen); hud.add(this.bust(who, 0, -572, f.temper === 'plain' ? -286 : -264, 128, L.hud)); if (f.temper !== 'plain') { const t = this.line(TEMPER[f.temper][0]); for (const q of this.tag(-572, -338, t, 24, L.hud + 1)) hud.add(q); }
  }
  /** A card in the lower row. */
  private card(i: number, picture: string, name: string, tag: string, kind: string, go: () => void, badge = ''): void {
    const { hud } = this, x = -432 + i * 132, y = -280, p = hud.add(this.plate(kind, x, y, 122, 124, L.hud)), [w, h] = PAINTINGS[picture], z = Math.min(1, 92 / w, 72 / h), a = hud.add(this.pic(this.art.get(picture), x, y + 20, L.hud + 1, { width: w * z, height: h * z })), t = hud.add(this.text(x, y - 37, name, Math.min(25, 108 / lengthOf(name, 1)), C.ink, L.hud + 1)); if (badge) this.count(hud, x + 42, y + 48, Number(badge), 'dark', L.hud + 2); if (kind === 'off') a.alpha = t.alpha = 0.5; if (kind === 'on') for (const v of [p, a, t]) v.y += 8;
    this.spot({ x: x, y: y, w: 128, h: 132, layer: L.hud, tag: tag, alive: () => p.alive, go: go, big: (k) => { if (p.alive) p.scaleX = p.scaleY = 1 + 0.05 * k; } });
  }

  // ───────── months ─────────

  private cards(): (Thing | 'teach')[] { const f = this.f, m = f.no || f.gen || f.season ? 9 : f.month, all: (Thing | 'teach')[] = m < 1 ? ['tree'] : m < 2 ? ['tree', 'wall'] : m < 3 ? ['tree', 'wall', 'teach'] : [...THINGS, 'teach']; return f.gen === GENERATIONS - 1 ? all.filter((v) => v !== 'teach' || this.unread()) : all; }
  private unread(): boolean { return CRAFTS.some((_, c) => can(this.f, { t: 'learn', c: c })); }
  private async months(): Promise<void> {
    const f = this.f; this.scouts(); let first = true;
    while (f.month < f.months) {
      this.steer = true; this.hudMonths(); if (!first || f.month === 0 || f.season || f.gen) this.talk(); first = false; this.helps(); const a = await new Promise<Act | null>((d) => { this.did = d; }); this.did = null; this.steer = false; this.sel = -1; this.note.clear(); this.hint.clear(); this.bubble.clear(); this.marks.clear(); await this.month(a); this.save();
    }
    this.hud.clear(); this.marks.clear(); this.steer = false; if (f.gen === GENERATIONS - 1 && f.season === 2) return; await this.wait(0.2);
  }
  private helps(): void {
    const f = this.f; if (f.no) return; if (!f.gen && !f.season) { if (f.month === 0) { this.once(this.ctx.input.device === 'touch' ? 'p1' : 'p1k'); this.show(); } else if (f.month === 1) this.once('p2'); else if (f.month === 2) this.once('p4'); else if (f.month === 3) this.once('p3'); return; }
    if (f.gen === 1 && !f.season && f.month === 1) this.once('p8'); else if (f.plots.some((p) => p?.k === 'tree' && p.age > 2)) this.once('p12');
  }
  /** A finger shows once how it goes: from the card to the ground. */
  private show(): void { const a = this.pic(this.art.get('finger'), -420, -300, L.tip + 8), [x, y] = at(1, 1), from = this.did; let t = 0; this.each((dt) => { t += dt; const k = ease(Math.max(0, Math.min(1, (t % 2.6 - 0.5) / 1.3))); a.x = -420 + (x + 432) * k; a.y = -310 + (y + 280) * k; a.alpha = t % 2.6 > 2.2 ? 0 : 1; if (this.f.month || this.drag?.ghost || this.did !== from && t > 0.5 && !this.did || this.deep) a.kill(); }, () => a.alive); }
  private hudMonths(): void {
    const { f, hud, art } = this, left = f.months - f.month; hud.clear(); this.marks.clear(); this.top(left === 1 ? this.word('left1') : this.word('left', left)); const list = this.cards();
    list.forEach((k, i) => { const on = this.sel === i; this.card(i, k === 'teach' ? this.unread() && f.gen === GENERATIONS - 1 ? 'text-0' : 'roll' : nameOf(k, k === 'tree' ? 1 : 0), k === 'teach' ? this.word(f.gen === GENERATIONS - 1 ? 'relearn' : 'teach') : this.line(THING[k][0]), 'c' + i, on ? 'on' : 'card', () => { if (k === 'teach') { this.choose(-1); this.teach(); } else this.grab(i); }); });
    if (f.no || f.gen || f.season || f.month > 1) { hud.add(this.button({ x: 492, y: -286, w: 262, h: 88, label: this.word('skip'), size: 25, kind: 'soft', layer: L.hud, tag: 'skip', go: () => this.did?.(null) })); hud.add(this.button({ x: 592, y: 322, w: 88, h: 66, icon: art.get('eye'), iconSize: 58, layer: L.hud, tag: 'eye', go: () => { void this.future(3); } })); }
    this.lead('c0');
  }
  private choose(i: number): void { this.sel = i; const list = this.cards(), k = list[i]; this.redraw = true; this.hudMonths(); this.redraw = false; this.note.clear(); if (i < 0 || !k || k === 'teach') return; this.say(this.line(THING[k][1])); let to = ''; for (let n = 0; n < 12; n++) { const q = [5, 1, 9, 6, 2, 10, 4, 0, 8, 7, 3, 11][n]; if (can(this.f, { t: 'put', k: k, at: q })) { const [x, y] = at(Math.floor(q / PLACES), q % PLACES), a = this.marks.add(this.pic(this.art.get('spot-free'), x, y, L.spot)); a.alpha = 0.9; to = to || 'q' + q; } } if (to) this.lead(to); }
  /** Pressing a card takes it up; it can be dragged from there, or a place is pressed next. */
  private grab(i: number): void { const p = this.ctx.input.pointer; hear(this.ctx, 'tap', { volume: 0.4 }); if (this.sel === i && !p.down) { this.choose(-1); return; } this.choose(i); if (p.down) this.drag = { i: i, x: p.x, y: p.y, ghost: null }; }
  private carry(): void {
    const d = this.drag, p = this.ctx.input.pointer; if (!d) return; const k = this.cards()[d.i]; if (!this.did || this.deep || !k || k === 'teach') { d.ghost?.kill(); this.drag = null; return; }
    if (!d.ghost && Math.hypot(p.x - d.x, p.y - d.y) > 26) { d.ghost = this.pic(this.art.get(nameOf(k, k === 'tree' ? 1 : 0)), p.x, p.y, L.tip + 9); d.ghost.alpha = 0.85; } if (d.ghost) { d.ghost.x = p.x; d.ghost.y = p.y + 34; }
    if (!p.down) { this.drag = null; if (d.ghost) { d.ghost.kill(); const i = this.near(p.x, p.y + 10); if (i >= 0) this.press1(i); } }
  }
  private near(x: number, y: number): number { let best = -1, far = 110; for (let i = 0; i < 12; i++) { const [a, b] = at(Math.floor(i / PLACES), i % PLACES), d = Math.hypot((x - a) * 0.8, y - b - 14); if (d < far) { far = d; best = i; } } return best; }
  private press1(i: number): void {
    if (!this.did) return; const p = this.f.plots[i], k = this.cards()[this.sel]; if (this.sel < 0 || !k || k === 'teach') { if (p) this.info(i); else { this.say(this.word('noMore')); hear(this.ctx, 'nope', { volume: 0.3 }); } return; }
    const a: Act = { t: 'put', k: k, at: i }; if (can(this.f, a)) this.did(a); else { this.say(this.word('taken')); hear(this.ctx, 'nope', { volume: 0.3 }); }
  }
  /** A month goes by. */
  private async month(a: Act | null): Promise<void> {
    const f = this.f; if (!a) { f.month++; hear(this.ctx, 'page', { volume: 0.4 }); await this.wait(0.3); return; } if (!act(f, a)) return;
    if (a.t === 'teach' || a.t === 'learn') { const kid = this.folk[0], pic = this.pic(this.art.get('craft-' + CRAFTS[a.c]), kid.x + 20, kid.y + 60, L.tag); hear(this.ctx, 'teach', { volume: 0.5 }); const y = pic.y; void this.run(0.9, (k) => { pic.y = y + 50 * easeOut(k); pic.alpha = k < 0.6 ? 1 : (1 - k) / 0.4; }).then(() => pic.kill()); await this.wait(0.5); return; }
    const [x, y] = at(Math.floor(a.at / PLACES), a.at % PLACES); if (a.t === 'put') { this.plot(a.at, f.plots[a.at], true); this.puff(x, y + 6, 0.8); hear(this.ctx, a.k, { volume: 0.5 }); } else { this.plot(a.at); this.puff(x, y + 30, 1.3); hear(this.ctx, a.t === 'cut' ? 'fell' : 'clear', { volume: 0.5 }); if (a.t === 'cut') this.rise(x, y + 70, '+2', C.green); } await this.wait(0.45);
  }
  /** Who will come, and on which road, as long as there are months left. */
  private scouts(): void {
    const { f } = this, h = new Heap(), all = this.queue(); for (let r = 0; r < ROADS; r++) { const by = KINDS.map((k) => [k, all.filter((q) => q[0] === k && q[1] === r).length] as [Kind, number]).filter((v) => v[1]); if (!by.length) continue; const step = Math.min(66, 196 / by.length), w = by.length * step + 22, x0 = 628 - w / 2, y = ROW[r] + 26; h.add(this.plate('tip', x0, y, w, 92, L.road + 90)); by.forEach(([k, n], i) => { const [pw, ph] = PAINTINGS[k + '-0'], z = Math.min(step / pw, 52 / ph), x = x0 + (i - (by.length - 1) / 2) * step; h.add(this.pic(this.art.get(k + '-0'), x, y + 14, L.road + 91, { width: pw * z, height: ph * z })); h.add(this.text(x, y - 28, String(n), 27, C.red, L.road + 92)); this.spot({ x: x, y: y, w: step, h: 92, layer: L.road + 91, tag: `s${r}${i}`, alive: () => !this.f.battle && h.busy, go: () => { hear(this.ctx, 'tap', { volume: 0.3 }); this.say(`${this.line(STONE[k][0])} · ${this.word(ROAD[r])}: ${this.line(STONE[k][1])} ${this.word('needs', hardOf(f, k))}`); } }); }); } this.heaps.add({ kill: () => h.clear() });
  }
  private queue(): [Kind, number][] { const g = copy(this.f); return [...begin(g).stones.map((s) => [s.k, s.road] as [Kind, number]), ...g.battle!.queue]; }
  /** What a thing is, what it will be, and what can be done with it. */
  private info(i: number): void {
    const f = this.f, p = f.plots[i]!; if (this.deep) return; hear(this.ctx, 'tap', { volume: 0.4 }); const h = new Heap(), shut = this.cover(h, 980, 520, 10), l = L.sheet + 1; this.onBack = shut; h.add(this.sign(-440, 222, this.line(THING[p.k][0]), 46, C.ink, l, { align: 'left' })); if (p.by < f.gen) { h.add(this.pic(this.art.get('cord'), 260, 222, l, { width: 48, height: 41 })); h.add(this.text(292, 222, this.nameOf(headOf(f, p.by)), 26, C.soft, l, { align: 'left' })); } h.add(this.text(-440, 160, this.wrapped(this.line(THING[p.k][1]), 26, 880), 26, C.soft, l, { align: 'left' }));
    let q: Plot | null = p; (['now', 'y25', 'y50', 'y75'] as Word[]).forEach((w, j) => { const x = -348 + j * 232; h.add(this.plate('soft', x, -10, 220, 236, l)); h.add(this.text(x, 84, this.word(w), 26, C.ink, l + 1)); if (!q) h.add(this.text(x, 0, this.word('gone'), 27, C.soft, l + 1)); else { const n = nameOf(q.k, q.age), [pw, ph] = PAINTINGS[n], z = Math.min(1, 150 / pw, 118 / ph); h.add(this.pic(this.art.get(n), x, 4, l + 1, { width: pw * z, height: ph * z })); const v = q.k === 'tree' ? treeOf(f, q.age) : q.hp, t = q.k === 'hive' ? this.word('sting', Math.round(hiveOf(f, q.age) * 10) / 10) : q.k === 'ditch' ? this.word(q.age || f.land === 'wet' ? 'slow' : 'soft') : v ? this.word('stand', v) : this.word('nothing'); h.add(this.text(x, -92, t, Math.min(25, 200 / lengthOf(t, 1)), C.red, l + 1)); } q = aged(q); });
    const go = (a: Act) => (): void => { shut(); this.did?.(a); }, list: [Word, string, () => void, string][] = [['close', 'close', shut, 'main']]; if (can(f, { t: 'cut', at: i })) list.push(['cut', 'cut', go({ t: 'cut', at: i }), 'button']); else if (can(f, { t: 'put', k: 'wall', at: i }) && p.k === 'wall') list.push(['mend', 'mend', go({ t: 'put', k: 'wall', at: i }), 'button']); list.push(['clear', 'clear', go({ t: 'clear', at: i }), 'button']); const w = 900 / list.length - 14; list.forEach(([t, tag, fn, kind], j) => { h.add(this.button({ x: (j - (list.length - 1) / 2) * (w + 14), y: -190, w: Math.min(w, 330), h: 82, label: this.word(t), size: 28, kind: kind, layer: l, tag: tag, go: fn })); }); this.lead('close');
  }
  private teach(): void {
    const f = this.f; if (this.deep) return; const h = new Heap(), shut = this.cover(h, 1190, 560, 6), l = L.sheet + 1, last = f.gen === GENERATIONS - 1; this.onBack = shut; h.add(this.sign(-540, 236, this.word(last ? 'relearn' : 'whichTeach'), 42, C.ink, l, { align: 'left' })); if (!last) h.add(this.text(-540, 184, this.wrapped(this.word('teachNote'), 25, 960), 25, C.soft, l, { align: 'left' })); h.add(this.button({ x: 526, y: 232, w: 84, h: 72, icon: this.art.get('back'), iconSize: 42, kind: 'soft', layer: l, tag: 'close', go: shut })); let lead = '';
    CRAFTS.forEach((c, i) => {
      const x = -456 + i * 228, lv = f.lv[i], t = f.taught[i], learn = can(f, { t: 'learn', c: i }), may = can(f, { t: 'teach', c: i }), up = nextLevel(lv, t, i), ok = learn || may; h.add(this.plate(ok ? 'soft' : 'off', x, -52, 214, 418, l)); h.add(this.pic(this.art.get('craft-' + c), x, 92, l + 1)); h.add(this.sign(x, 30, this.line(CRAFT[c][0]), 34, C.ink, l + 1)); h.add(this.text(x, -8, lv ? this.word('lv', lv) : this.word('unknown'), Math.min(25, 200 / lengthOf(lv ? '' : this.word('unknown'), 1) || 25), lv ? C.red : C.soft, l + 1));
      const v = this.wrapped(this.line(CRAFT[c][1], worth(f, i, Math.max(1, lv))), 22, 190); h.add(this.text(x, -78, v, v.split('\n').length > 3 ? 20 : 22, C.ink, l + 1)); if (!last) { const s = t ? up > lv ? this.word('risen', up) : t > lv && lv === TOP ? this.word('fullTaught') : this.word('kept') : lv ? this.word('fades') : ''; if (s) h.add(this.text(x, -142, this.wrapped(s, 22, 196), 22, t ? C.moss : C.red, l + 1)); }
      const note = learn && !last && !may ? 'relearn' : may ? 'teach' : learn ? 'relearn' : 'fullTaught'; if (ok) { h.add(this.button({ x: x, y: -214, w: 194, h: 74, label: this.word(note), size: 26, kind: 'main', layer: l + 1, tag: 'k' + i, go: () => { shut(); this.did?.(note === 'relearn' ? { t: 'learn', c: i } : { t: 'teach', c: i }); } })); lead = lead || 'k' + i; }
    }); this.lead(lead || 'close');
  }
  /** The whole valley as it will be in twenty-five years. */
  private async future(span: number): Promise<void> {
    if (this.deep) return; this.deep = 1; this.bubble.clear(); this.hint.clear(); this.note.clear(); const was = this.onBack; this.onBack = null; const v = this.box(0, 0, 2600, 1600, '#fff3d0', L.tint + 1), t = this.tag(100, 250, this.word('future'), 30, L.tip + 6, 'dark'); v.alpha = 0; hear(this.ctx, 'years', { volume: 0.4 }); void this.run(0.4, (k) => { v.alpha = 0.4 * k; }); for (let i = 0; i < 12; i++) this.plot(i, aged(this.f.plots[i]), true); await this.wait(span); for (let i = 0; i < 12; i++) this.plot(i); for (const a of t) a.kill(); await this.run(0.3, (k) => { v.alpha = 0.4 * (1 - k); }); v.kill(); this.deep = 0; this.onBack = was; this.lead(this.first);
  }

  // ───────── the stones ─────────

  private foot(s: { road: number; pos: number }, n: number): [number, number] { const [x, y] = at(s.road, s.pos); return [x + n * 42, y - 15 - (n % 2) * 9 + (n > 1 ? 4 : 0)]; }
  private place(w: Walker, x: number, y: number): void { const [, h] = PAINTINGS[w.k + '-0'], z = w.k === 'ridge' ? 0.88 : 1.2, top = y + (h - 26) * z; w.x = x; w.y = y; w.pic.x = x; w.pic.y = y + (h / 2 - 12) * z; w.plate.x = w.hp.x = x; const up = w.n % 2 ? 30 : 0; w.plate.y = top + 10 + up; w.hp.y = top + 11 + up; w.rope.x = x; w.rope.y = y + h * z * 0.32; }
  private pop(s: Stone): Walker { const layer = L.road + s.road * 20 + 8, z = s.k === 'ridge' ? 0.88 : 1.2, [w, h] = PAINTINGS[s.k + '-0'], q: Walker = { k: s.k, pic: this.pic(this.art.get(s.k + '-0'), 0, 0, layer, { width: w * z, height: h * z }), plate: this.plate('main', 0, 0, 62, 36, layer + 4), hp: this.text(0, 0, '000', 26, C.cream, layer + 5), rope: this.pic(this.art.get('loop'), 0, 0, layer + 2), x: 0, y: 0, road: s.road, pos: s.pos, layer: layer, n: 0 }; q.rope.visible = false; this.walkers.set(s.id, q); return q; }
  /** Brings the screen to what the rules say. */
  private async sync(b: Battle, span = 0.35): Promise<void> {
    const seen: Record<string, number> = {}, all: Promise<void>[] = []; for (const [id, w] of [...this.walkers]) if (!b.stones.some((s) => s.id === id)) this.drop(id, w);
    for (const s of b.stones.slice().sort((a, c) => a.id - c.id)) { const key = s.road + ':' + s.pos, n = seen[key] = (seen[key] ?? -1) + 1, [x, y] = this.foot(s, n), had = this.walkers.get(s.id), w = had ?? this.pop(s); w.hp.setText(String(Math.round(s.hp * 10) / 10)); w.rope.visible = s.held > 0; w.pos = s.pos; const moved = w.n !== n; w.n = n; if (moved && had) this.place(w, w.x, w.y); if (!had) { this.place(w, x + 130, y); } if (Math.hypot(w.x - x, w.y - y) > 1) all.push(this.glide(w, x, y, span)); }
    this.heap(b); if (all.length) await Promise.all(all);
  }
  private glide(w: Walker, x: number, y: number, span: number): Promise<void> { const a = w.x, c = w.y, two = this.art.get(w.k + '-1'), one = this.art.get(w.k + '-0'); return this.run(span, (k) => { if (!w.pic.alive) return; const e = ease(k); w.pic.setImage(Math.floor(k * 4) % 2 && k < 1 ? two : one); this.place(w, a + (x - a) * e, c + (y - c) * e + (w.k === 'ball' || w.k === 'small' ? Math.abs(Math.sin(k * Math.PI * 2)) * 5 : 0)); if (w.k === 'ball') w.pic.angle = k < 1 ? k * 360 * Math.sign(a - x) : 0; }); }
  private drop(id: number, w: Walker): void { this.walkers.delete(id); this.puff(w.x, w.y + 30, w.k === 'ridge' ? 2 : 1.1); w.plate.kill(); w.hp.kill(); w.rope.kill(); void this.run(0.35, (k) => { w.pic.alpha = 1 - k; w.pic.scaleY = 1 - 0.5 * k; }).then(() => w.pic.kill()); }
  private mounds = new Heap();
  private heap(b: Battle): void { this.mounds.clear(); for (const p of b.piles) { const [x, y] = at(p.road, p.pos), l = L.road + p.road * 20 + 5; this.mounds.add(this.stand('pile', x - 22, y - 20, l)); this.count(this.mounds, x - 58, y + 26, p.hp, 'dark', l + 1); } }
  private town(b: Battle): void { this.homes.forEach((a, i) => { const down = i < HOUSES - b.houses; a.setImage(this.art.get(down ? 'house-1' : 'house-0')); }); }

  private hudFight(b: Battle): void {
    const { f, hud } = this; hud.clear(); this.marks.clear(); this.top(`${b.houses} / ${HOUSES}`); let i = 0; for (let c = 0; c < 5; c++) if (f.lv[c]) { const ok = [0, 1, 2].some((r) => able(f, b, c, r)), n = i++; this.card(n, 'craft-' + CRAFTS[c], this.line(CRAFT[CRAFTS[c]][0]), 'c' + c, this.sel === c ? 'on' : ok ? 'card' : 'off', () => { hear(this.ctx, ok ? 'tap' : 'nope', { volume: 0.4 }); if (!ok) { this.say(this.word(b.rest[c] || b.used.includes(c) ? 'resting' : b.used.length >= hands(f, b) ? 'twoOnly' : c === 1 ? 'p11' : c === 4 ? 'tooNear' : 'notRoad')); return; } this.aim(b, this.sel === c ? -1 : c); }, String(worth(f, c))); if (b.rest[c] || b.used.includes(c)) hud.add(this.pic(this.art.get('hour'), -432 + n * 132, -266, L.hud + 3, { width: 52, height: 68 })); }
    hud.add(this.button({ x: 500, y: -286, w: 240, h: 92, label: this.word('endTurn'), size: 28, kind: b.used.length ? 'main' : 'button', layer: L.hud, tag: 'walk', go: () => this.pick?.(null) }));
    next(f, b, f.temper === 'careful' ? 2 : 1).forEach((list, t) => list.forEach(([k, r], j) => { const n = list.slice(0, j).filter((v) => v[1] === r).length; const [w, h] = PAINTINGS[k + '-0'], z = 48 / Math.max(w, h) * (t ? 0.85 : 1), x = 604 - n * 62 + t * 30, y = ROW[r] + 72 - t * 12, under = hud.add(this.plate('tip', x, y, 58, 58, L.road + r * 20 + 1)), a = hud.add(this.pic(this.art.get(k + '-0'), x, y, L.road + r * 20 + 2, { width: w * z, height: h * z })); a.alpha = under.alpha = t ? 0.6 : 1; }));
    const best = [0, 3, 1, 2, 4].find((c) => [0, 1, 2].some((r) => able(f, b, c, r))); this.lead(best === undefined ? 'walk' : 'c' + best);
  }
  /** A craft is chosen: the roads on which it does something light up, with what it does there. */
  private aim(b: Battle, c: number): void {
    this.sel = c; this.redraw = true; this.hudFight(b); this.redraw = false; this.note.clear(); this.hint.clear(); if (c < 0) return; const { f } = this; this.say(this.line(CRAFT[CRAFTS[c]][1], worth(f, c))); let to = '';
    for (const r of [0, 1, 2].sort((p, q) => (front(b, q)?.pos ?? -9) - (front(b, p)?.pos ?? -9))) { const y = ROW[r] - 4, ok = able(f, b, c, r), a = this.marks.add(this.pic(this.art.get('lane'), 104, y, L.road - 2)); a.alpha = ok ? 0.75 : 0; this.spot({ x: 104, y: y + 20, w: 900, h: 122, layer: L.spot, tag: 'r' + r, bare: true, alive: () => a.alive && !!f.battle, big: (k) => { if (a.alive && ok) a.alpha = 0.75 + 0.25 * k; }, go: () => { if (!ok) { hear(this.ctx, 'nope', { volume: 0.3 }); this.say(this.word(!front(b, r) ? 'notRoad' : c === 1 ? 'p11' : c === 4 ? 'tooNear' : 'notRoad')); return; } this.pick?.([c, r]); } }); if (!ok) continue; to = to || 'r' + r; const told: number[] = []; for (const s of reach(b, c, r)) if ((c !== 3 || s.road === r) && !told.includes(s.pos)) { told.push(s.pos); const w = this.walkers.get(s.id)!, n = c === 1 ? `${worth(f, c)} →` : c === 0 || c === 3 ? '−' + worth(f, c) : c === 2 ? `×${worth(f, c)}` : '+' + worth(f, c); this.marks.add(this.sign(w.x - 62, w.y + 34, n, 36, C.red, L.tag + 2, { line: C.cream, width: 8 })); } }
    if (to) this.lead(to);
  }
  private async fight(): Promise<void> {
    const f = this.f, b = f.battle!; this.heaps.clear(); this.town(b); this.steer = false; await this.sync(b, 0.6); this.onGround = (_x, y) => { if (this.pick && this.sel < 0 && y > -170 && y < 220) this.say(this.word('p5')); };
    for (;;) {
      const free = b.used.length < hands(f, b) && CRAFTS.some((_, c) => [0, 1, 2].some((r) => able(f, b, c, r))); let go: [number, number] | null = null; this.sel = -1; this.redraw = b.used.length > 0 || b.turn > 1; this.hudFight(b); this.redraw = false; this.tips(b);
      if (free) { this.steer = true; go = await new Promise<[number, number] | null>((d) => { this.pick = d; }); this.pick = null; } this.steer = false; this.sel = -1; this.marks.clear(); this.note.clear(); if (go) { this.hint.clear(); this.hudFight(b); await this.cast(b, go[0], go[1]); this.save(); continue; }
      await this.wait(free ? 0.05 : 0.35); this.hint.clear(); this.hudFight(b); await this.march(b); this.save(); if (b.over) break;
    }
    this.onGround = null; this.hud.clear(); this.marks.clear(); await this.wait(0.3);
  }
  private tips(b: Battle): void { const f = this.f; if (f.no) return; if (this.once('p5')) return; if (b.used.length === 1 && b.used[0] === 0 && this.once('p7')) return; if (b.rest.some((v) => v) && this.once('p6')) return; if (b.stones.some((s) => s.k === 'ball') && this.once('p10')) return; if (b.stones.some((s) => s.k === 'ridge')) this.once('p11'); }
  private async cast(b: Battle, c: number, r: number): Promise<void> {
    const f = this.f, all = reach(b, c, r).map((s) => ({ s: s, w: this.walkers.get(s.id)! })), n = worth(f, c), me = this.folk[0], h = headOf(f, f.gen); me.setImage(this.art.get(`b${h}-1`)); hear(this.ctx, CRAFTS[c], { volume: 0.55 });
    if (c === 0) { const t = all[0].w, [w0, h0] = PAINTINGS['craft-arrow'], a = this.pic(this.art.get('craft-arrow'), me.x, me.y + 20, L.tag + 3, { width: w0 * 0.8, height: h0 * 0.8 }), x = me.x + 40, y = me.y + 6, tx = t.x - 20, ty = t.y + 34; a.angle = Math.atan2(ty - y, tx - x) * 180 / Math.PI - 45; await this.run(0.32, (k) => { a.x = x + (tx - x) * k; a.y = y + (ty - y) * k + Math.sin(k * Math.PI) * 26; }); a.kill(); }
    else if (c === 1) { const a = this.pic(this.art.get('ring'), me.x + 40, ROW[r] + 20, L.tag + 3); void this.run(0.7, (k) => { a.scaleX = a.scaleY = 0.6 + 6 * easeOut(k); a.alpha = 0.9 * (1 - k); }).then(() => a.kill()); await this.wait(0.2); }
    else if (c === 2) { const t = all[0].w, a = this.pic(this.art.get('loop'), me.x, me.y + 40, L.tag + 3), x = a.x, y = a.y; await this.run(0.4, (k) => { a.x = x + (t.x - x) * k; a.y = y + (t.y + 30 - y) * k + Math.sin(k * Math.PI) * 60; }); a.kill(); }
    else if (c === 3) { for (const { w } of all) { const a = this.pic(this.art.get('blaze'), w.x, w.y + 24, w.layer + 3); void this.run(0.8, (k) => { a.scaleX = a.scaleY = 0.5 + 0.7 * easeOut(Math.min(1, k * 2)); a.alpha = k < 0.6 ? 1 : (1 - k) / 0.4; }).then(() => a.kill()); } await this.wait(0.4); }
    if (c === 0 || c === 3) for (const { w } of all) { this.rise(w.x, w.y + 60, '−' + n); if (c === 0) this.puff(w.x, w.y + 30, 0.7); } const gone = use(f, b, c, r); if (gone.length) hear(this.ctx, 'crumble', { volume: 0.5 }); await this.sync(b, 0.4); me.setImage(this.art.get(`b${h}-0`));
  }
  /** The stones walk, one after the other, front ones first. */
  private async march(b: Battle): Promise<void> {
    const f = this.f, houses = b.houses, busy = new Map<number, Promise<void>>(); let left = houses; const list = walk(f, b), quick = list.length > 10 ? 0.07 : 0.12; if (list.some((e) => e.t === 'walk')) hear(this.ctx, 'steps', { volume: 0.4 });
    const one = async (e: typeof list[number]): Promise<void> => {
      const w = this.walkers.get(e.id); if (!w) return; if (e.t === 'walk') { w.pos = e.to; const n = [...this.walkers.values()].filter((v) => v !== w && v.road === w.road && v.pos === e.to).length, [x, y] = this.foot({ road: w.road, pos: e.to }, n); await this.glide(w, x, y, w.k === 'ball' ? 0.24 : 0.36); return; }
      if (e.t === 'wait') { await this.wait(0.05); return; } if (e.t === 'sting') { this.rise(w.x, w.y + 54, '−' + Math.round(e.n * 10) / 10, C.gold); hear(this.ctx, 'bees', { volume: 0.35 }); await this.wait(0.12); return; }
      const x = w.x; if (e.t === 'knock') { await this.run(0.16, (k) => { if (w.pic.alive) w.pic.x = x - 34 * Math.sin(k * Math.PI); }); hear(this.ctx, 'knock', { volume: 0.45 }); const [tx, ty] = at(Math.floor(e.at / PLACES), e.at % PLACES); this.puff(tx + 30, ty + 26, 0.7); if (!e.pile) { const p = f.plots[e.at]!; this.plot(e.at, { ...p, hp: e.left }); if (!e.left) this.puff(tx, ty + 40, 1.8); } return; }
      this.slipped[w.road] += e.n; left = Math.max(0, left - e.n); await this.glide(w, x - 170, w.y, 0.35); hear(this.ctx, 'house', { volume: 0.5 }); const now = { ...b, houses: left }; this.town(now); for (let i = HOUSES - left - e.n; i < HOUSES - left; i++) if (i >= 0) this.puff(HOME[i][0], HOME[i][1] + 26, 1.4); this.walkers.delete(e.id); w.plate.kill(); w.hp.kill(); w.rope.kill(); void this.run(0.5, (k) => { w.pic.x = w.x - 300 * k; w.pic.alpha = 1 - k; }).then(() => w.pic.kill());
    };
    for (const e of list) { const was = busy.get(e.id) ?? Promise.resolve(); busy.set(e.id, was.then(() => one(e))); await this.wait(quick); } await Promise.all(busy.values()); for (let i = 0; i < 12; i++) this.plot(i); this.town(b); await this.sync(b, 0.4);
  }

  // ───────── between ─────────

  /** The stones have gone by. True when this scene is over. */
  private async after(): Promise<boolean> {
    const f = this.f, b = f.battle!, last = f.gen === GENERATIONS - 1 && f.season === 2, turn = f.gen * 3 + f.season, tab = b.slabs && f.tablets < 10 ? f.tablets : -1; this.town(b);
    if (last && !b.houses) { const again = await this.panel(this.word('noneStand'), this.word('tryNote'), 2, -1, [['tryAgain', 'again'], ['thatIsIt', 'enough']]); if (!again) { const n = f.again + 1, g = this.kept.autumn ?? f; this.kept.fam = copy(g); retry(this.kept.fam, n); this.save(); this.ctx.goto('valley'); return true; } }
    else { hear(this.ctx, b.houses > 6 ? 'good' : 'soft', { volume: 0.5 }); await this.panel(b.houses === HOUSES ? this.word('allStand') : b.houses ? this.word('houses', b.houses) : this.word('noneStand'), this.line(AFTER[turn]) + this.why() + (b.houses < HOUSES && !f.no && this.tell('rebuilt') ? '\n' + this.word('rebuilt') : ''), b.houses > 7 ? 1 : b.houses > 3 ? 0 : 2, tab, [['next', 'ok']]); }
    settle(f); if (last) { close(this.kept, f, 'held'); this.save(); this.ctx.goto('end'); return true; } if (f.gen === GENERATIONS - 1 && f.season === 2) this.kept.autumn = copy(f); this.save(); if (f.season > 2) return false;
    if (!f.gen && f.season === 2 && !f.no) { for (let i = 0; i < 12; i++) this.plot(i); this.town({ ...b, houses: 10 }); await this.future(4.5); } this.ctx.goto('valley'); return true;
  }
  /** After the first losses: by which road they came, and what was missing there. */
  private why(): string {
    const f = this.f, most = Math.max(...this.slipped); if (f.gen > 1 || !most) return ''; const r = this.slipped.indexOf(most), there = f.plots.slice(r * PLACES, r * PLACES + PLACES).filter((p): p is Plot => !!p);
    return '\n' + this.word('cameBy', this.word(ROAD[r])) + (this.lang === 'en' ? ' ' : '') + this.word(!there.length ? 'bareWay' : there.every((p) => p.k === 'tree' && p.age < 2) ? 'youngWay' : 'thinWay');
  }
  /** A sheet with a face, one or two sentences, perhaps a stone that was let go, and buttons; gives the number of the button. */
  private panel(head: string, text: string, mood: number, tab: number, rows: [Word, string][]): Promise<number> {
    return new Promise((done) => {
      const h = new Heap(), t = this.wrapped(head, 34, 690), n = t.split('\n').length, u = this.wrapped(text, 28, 690), m = u.split('\n').length, tall = Math.max(tab < 0 ? 360 : 500, 190 + n * 46 + m * 38 + (tab < 0 ? 0 : 172)), shut = this.cover(h, 960, tall), l = L.sheet + 1, y = tall / 2; h.add(this.bust(headOf(this.f, this.f.gen), mood, -368, y - 104, 156, l)); h.add(this.text(-264, y - 46 - n * 22, t, 34, C.red, l, { align: 'left' })); h.add(this.text(-264, y - 62 - n * 46 - m * 18, u, 28, C.ink, l, { align: 'left' }));
      if (tab >= 0) { const [w, th] = TABLETS[tab], q = 204 - y; h.add(this.plate('board', 0, q, 880, 156, l)); h.add(this.pic(this.art.get('text-' + tab), -368, q, l + 1, { width: 106, height: 134 })); h.add(this.sign(-290, q + 34, this.line(w), 40, C.red, l + 1, { align: 'left' })); h.add(this.text(-290, q - 32, this.wrapped(this.line(th), 26, 680), 26, C.ink, l + 1, { align: 'left' })); hear(this.ctx, 'tablet', { volume: 0.5 }); }
      rows.forEach(([w, tag], i) => { h.add(this.button({ x: (i - (rows.length - 1) / 2) * 420, y: 66 - y, w: rows.length > 1 ? 400 : 320, h: 84, label: this.word(w), size: 30, kind: i ? 'button' : 'main', layer: l, tag: tag, go: () => { shut(); done(i); } })); }); this.lead(rows[0][1]);
    });
  }
  private async ask(left: number): Promise<boolean> { const n = await this.panel(this.word(left ? 'wayAsk1' : 'wayAsk'), this.line(TABLETS[5][0]) + '…', 0, -1, [['wayYes', 'way'], ['wayNo', 'hold']]); return n === 0; }
  /** A new one in charge: who it is, what was left for them, a letter in later families, three stones side by side in the last one. */
  private async intro(): Promise<void> {
    const f = this.f; if (f.month || f.season || f.battle || !this.tell(`g${f.no}-${f.gen}`)) return; const was = f.no ? this.kept.past[this.kept.past.length - 1] : null;
    if (f.gen) { const who = headOf(f, f.gen), t = `${this.nameOf(who)} · ${this.line(TEMPER[f.temper][0])}`, more = f.bonus ? '\n' + this.word('moreHands', f.bonus) : ''; await this.panel(t, this.line(TEMPER[f.temper][1]), 0, -1, [['next', 'ok']]); await this.panel(this.word('fromBefore'), this.line(LEAVE[f.gen - 1][f.words[f.gen - 1] ?? 0]) + more, 1, -1, [['next', 'ok']]); }
    if (was) { const bad = was.log.find((v) => v.gen === f.gen && v.t === 'cut') ?? was.log.find((v) => v.gen === f.gen && v.t === 'lost') ?? was.log.find((v) => v.gen === f.gen && v.t === 'house'), n = was.log.filter((v) => v.gen === f.gen && v.t === 'house').reduce((a, v) => a + v.n, 0), t = !bad ? this.line(REGRET.none) : bad.t === 'cut' ? this.line(REGRET.cut) : bad.t === 'lost' ? this.line(REGRET.lost, this.line(CRAFT[CRAFTS[bad.n]][0])) : this.line(REGRET.house, n, this.nameOf(headOf(was, f.gen))); await this.panel(this.word('letter'), this.line(LETTER[f.gen]) + '\n' + t, 0, -1, [['next', 'ok']]); }
    if (f.gen === GENERATIONS - 1 && !f.no) await this.three();
  }
  /** Three stones side by side. */
  private three(): Promise<void> { return new Promise((done) => { const h = new Heap(), shut = this.cover(h, 1000, 480), l = L.sheet + 1; [1, 2, 5].forEach((t, i) => { const x = -300 + i * 300, a = h.add(this.pic(this.art.get('text-' + t), x, 70, l + 1, { width: 176, height: 222 })), b = h.add(this.text(x, -84, this.wrapped(this.line(TABLETS[t][0]), 28, 270), 28, C.red, l + 1)); a.alpha = b.alpha = 0; void this.run(0.5, (k) => { if (a.alive) { a.alpha = b.alpha = k; a.y = 90 - 20 * easeOut(k); } }, 0.3 + i * 0.7); }); h.add(this.button({ x: 0, y: -176, w: 320, h: 84, label: this.word('next'), size: 30, kind: 'main', layer: l, tag: 'ok', go: () => { shut(); done(); } })); this.lead('ok'); }); }

  /** The year is over: who, and one sentence; then twenty-five years. */
  private async handOver(): Promise<void> {
    const f = this.f, kids = tempers(f), who = 1 + 2 * f.gen; this.warm(() => ['valley-' + (f.gen + 1)]); let pick = -1;
    pick = await new Promise<number>((done) => { const h = new Heap(), shut = this.cover(h, 1040, 540), l = L.sheet + 1; h.add(this.sign(0, 218, this.word('who'), 46, C.ink, l)); [0, 1].forEach((e) => { const x = e ? 250 : -250, t = TEMPER[kids[e]]; h.add(this.plate('soft', x, -28, 470, 392, l)); h.add(this.bust(who + e, 0, x - 146, 76, 156, l + 1, true)); h.add(this.sign(x - 52, 108, this.nameOf(who + e), 42, C.ink, l + 1, { align: 'left' })); h.add(this.text(x - 52, 50, this.line(t[0]), 29, C.red, l + 1, { align: 'left' })); h.add(this.text(x, -56, this.wrapped(this.line(t[1]), 27, 420), 27, C.ink, l + 1)); h.add(this.button({ x: x, y: -168, w: 330, h: 84, label: this.word('handOver'), size: 30, kind: 'main', layer: l + 1, tag: 'h' + e, go: () => { shut(); done(e); } })); }); this.lead('h0'); });
    const word = await new Promise<number>((done) => { const h = new Heap(), shut = this.cover(h, 960, 540), l = L.sheet + 1; h.add(this.bust(headOf(f, f.gen), 0, -390, 196, 130, l)); h.add(this.sign(-300, 200, this.word('leaveWord'), 42, C.ink, l, { align: 'left' })); LEAVE[f.gen].forEach((t, i) => { h.add(this.button({ x: 0, y: 78 - i * 116, w: 860, h: 100, label: this.line(t), size: 31, kind: 'soft', layer: l, tag: 'w' + i, go: () => { shut(); done(i); } })); }); this.lead('w0'); });
    const old = f.plots.map((p) => p ? { ...p } : null); this.kept.snaps.push(snap(f.plots)); hand(f, pick); f.words.push(word); this.save(); await this.years(old); this.ctx.goto('valley');
  }
  /** Seasons go by softly; trees rise, walls crumble; the red cord stays. */
  private async years(old: (Plot | null)[]): Promise<void> {
    this.hud.clear(); hear(this.ctx, 'years', { volume: 0.55 }); const tints = ['#bfe0b0', '#f0c878', '#e2ecf4'].map((v) => { const a = this.box(0, 0, 2600, 1600, v, L.tag + 20); a.alpha = 0; return a; }), t = this.sign(0, 250, this.word('years'), 60, C.cream, L.tag + 30, { line: C.ink, width: 10 }), scarf = this.folk[0]; t.alpha = 0; void this.run(0.8, (k) => { t.alpha = k; scarf.alpha = 1 - k; for (const a of this.folk) if (a !== scarf) a.alpha = 1 - k; });
    let on = -1; const up = this.f.plots, name = 'valley-' + this.f.gen; let nextOne: Actor | null = null; await this.run(7.4, (k) => { const s = Math.min(5, Math.floor(k * 6)), u = k * 6 - s; if (s !== on) { on = s; if (s === 1 || s === 3) for (let i = 0; i < 12; i++) if (old[i]) { if (s === 1 && !up[i]) { const [x, y] = at(Math.floor(i / PLACES), i % PLACES); this.puff(x, y + 20, 1.2); this.plot(i, null); } else if (s === 3 && up[i]) this.plot(i, up[i], true); } } tints.forEach((a, i) => { a.alpha = i === s % 3 ? 0.34 * Math.sin(u * Math.PI) : 0; }); if (!nextOne && k > 0.4 && this.art.has(name)) { nextOne = this.pic(this.art.get(name), 0, 0, L.back + 1, { width: 1660, height: 760 }); nextOne.alpha = 0; } if (nextOne) nextOne.alpha = Math.min(1, nextOne.alpha + 0.012); if (k > 0.85) t.alpha = (1 - k) / 0.15; });
    for (const a of tints) a.kill(); t.kill();
  }
}
export const valley = (ctx: Ctx): void => { new Valley(ctx); };
