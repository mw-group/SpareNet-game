// A visit to the island: fingers and keys on one side, the rules on the other, the view in between.
import type { Actor, Ctx, Loop } from '../../../engine/api/core';
import type { Fx } from '../../../engine/api/fx';
import { CROPS, DECOR_COST, DECOR_IDS, FISH, PEOPLE, SHELL_IDS, STUFF, WORKS, type CropId, type FishId, type Item, type Who, type WorkId } from './data';
import { Angling } from './fish';
import { H, PAL, W } from './look';
import { BEDS, DECOR, DRIFT, FRUITS, PLACES, SHELLS, WATERS, ground, inland, type Spot, type WaterId } from './map';
import { Panel, dress, icon, plate } from './panel';
import { Isle, fresh, type Save, type Wish } from './rules';
import { CHAT, FINALE, THANKS, type Line, type Scene } from './scenes';
import { Sheets } from './sheets';
import { LABEL } from './skin';
import { hear } from './sounds';
import { RIPPLE, TWINKLE, View } from './view';
import { ADORN, ANSWERS, DO, GOAL, HELP, ITEMS, NAMES, SEASONS, TIDE, UI, WEATHERS, WORK_WORDS, fill, langOf, type Deed, type Lang, type T3 } from './words';

export const loadIsle = (ctx: Ctx): Save | null => { const s = ctx.save.get<Save | null>('isle', null); return s && s.v === 1 ? s : null; };
/** The clock on the wall as an hour, unless the player wants daylight always. */
export const hourOf = (ctx: Ctx): number => { if (ctx.save.get('always', false)) return 11; const d = new Date(); return d.getHours() + d.getMinutes() / 60; };

/** Something the hero can do somewhere. `r` is how far around it a finger may land, `reach` how near the hero must be. */
interface Target { key: string; at: Spot; y: number; use: Spot; reach: number; deed: Deed; run: () => void; r: number }

/** A small sign at the edge of the screen: a picture of what the next aim is, with a corner that points there. */
class Pointer {
  private tip: Actor; private plate: Actor; private pic: Actor | null = null;
  private shown = '';
  constructor(private ctx: Ctx, private layer: number) {
    this.tip = ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'rect', width: 26, height: 26, radius: 4, color: '#fffaf0' }, layer });
    this.plate = plate(0, 0, 68, 68, 'bubble', layer + 1);
  }
  set(x: number, y: number, angle: number, sign: string, on: boolean): void {
    if (sign && sign !== this.shown) { this.pic?.kill(); this.pic = icon(this.ctx, 0, 0, sign, 52, this.layer + 2); this.shown = sign; }
    for (const a of [this.tip, this.plate, this.pic]) if (a) { a.visible = on; a.x = x; a.y = y; }
    const t = (angle * Math.PI) / 180;
    this.tip.x += Math.cos(t) * 32; this.tip.y += Math.sin(t) * 32; this.tip.angle = angle + 45;
  }
}

export class Play {
  readonly isle: Isle;
  readonly view: View;
  private fire: Fx;
  private lang: Lang;
  private sheets: Sheets;
  private hud: Panel;
  private menu: Panel | null = null;
  private talk: { lines: Line[]; at: number; who: Who; then: () => void; parts: Actor[]; age: number } | null = null;
  private todo: Target | null = null;
  private busy = 0;
  private after: (() => void) | null = null;
  private held = 0;
  private angling: Angling | null = null;
  private water: WaterId = 'pier';
  private gauge: Panel | null = null;
  private bars: { near: Actor; tight: Actor; word: Actor } | null = null;
  private tick = 0; private store = 6; private second = 0;
  private toasts: { a: Actor[]; age: number }[] = [];
  private queue: { item: string; text: string }[] = [];
  private gap = 0;
  private coinText: Actor; private goalText: Actor; private tide: Actor; private deedPlate: Actor; private deedIdle: Actor; private deedText: Actor;
  private shown = { coins: -1, goal: '', deed: '' };
  private pointer: Pointer;
  private bubbles: { who: Who; parts: Actor[]; kind: string }[] = [];
  private goalAt: Spot | null = null;
  private goalSign = 'heart';
  /** The tide matters now: the old woman will say a word about it, once. */
  private tideDue = false;
  private helpLeft = 0;
  private repeat: CropId | null = null;
  private waves: Loop;
  private stride = 0;
  /** Seconds since the ferry put the hero ashore, on the very first day. */
  private arrival = -1;
  private evening = -1;
  private finale = -1;
  private chatted: Partial<Record<Who, number>> = {};

  constructor(private ctx: Ctx, home = false) {
    this.lang = langOf(ctx);
    this.fire = dress(ctx);
    const now = Date.now(), old = loadIsle(ctx), s = old ?? fresh(now, ctx.random.int(1, 2 ** 31 - 1));
    this.isle = new Isle(s);
    if (!this.isle.told('oto1')) s.at = { x: 0.4, z: -18.4 };
    const news = this.isle.clock(now), next = !!old && this.isle.newDayDue(now);
    if (next) this.isle.newDay(now);
    if (this.bellNight()) s.weather = 'fog';
    this.view = new View(ctx, this.isle, this.fire, () => (this.finale >= 0 ? 19.2 : hourOf(ctx)));
    if (s.whistled) this.view.ferryOut = 100;
    this.view.jump();
    this.sheets = new Sheets(ctx, this.isle, this.lang);
    ctx.audio.music('isle', { volume: 0.45 });
    this.waves = ctx.audio.loop('waves', { volume: 0.6 });
    const b = (this.hud = new Panel(ctx, 30, 0)), top = H / 2 - 48;
    b.board(-W / 2 + 84, top, 146, 60, 'plaque'); b.icon(-W / 2 + 40, top, 'coins', 36);
    this.coinText = b.text(-W / 2 + 96, top, '0', 26, PAL.light);
    b.board(20, top, 236, 60, 'plaque');
    b.fit(8, top + 11, `${this.tr(UI.day, s.day)}  ${this.tr(SEASONS[this.isle.season])}`, 21, 170, PAL.light); b.fit(8, top - 13, this.tr(WEATHERS[s.weather]), 18, 170, PAL.pale);
    // The tide as a little glass: how high the water stands.
    b.rect(118, top, 16, 40, '#d8c8a0', 8, 5); this.tide = b.rect(118, top, 12, 36, '#3aa5c8', 6, 6);
    b.area(114, top, 56, 64, () => { hear(ctx, 'tap'); this.toast('clam', this.tr(this.isle.isLow ? UI.tideLow : UI.tideHigh, this.isle.turnsIn)); });
    b.button(W / 2 - 44, top, 70, 62, 'side', () => this.pause()).parts.push(...[-7, 7].map((d) => b.rect(W / 2 - 44 + d, top, 7, 24, PAL.paper, 3, 5)));
    b.board(0, top - 62, 500, 48, 'plaque'); this.goalText = b.text(0, top - 62, ' ', 21);
    const low = -H / 2 + 56;
    ([[UI.bag, () => this.openBag(false)], [UI.book, () => this.openNotes()], [UI.far, () => this.toggleFar()]] as [T3, () => void][]).forEach(([w, fn], i) => b.button(-W / 2 + 62 + i * 104, low, 100, 64, 'side', () => { hear(ctx, 'tap'); fn(); }, this.tr(w), 23));
    this.deedPlate = b.button(W / 2 - 94, low + 8, 160, 84, 'main', () => this.act()).parts[0];
    this.deedIdle = b.board(W / 2 - 94, low + 8, 160, 70, 'cell', 2);
    this.deedText = b.text(W / 2 - 94, low + 8, ' ', 28);
    this.pointer = new Pointer(ctx, 26);
    ctx.platform.event('level_start', { level: s.day });
    this.look();
    const lines: string[] = [];
    if (old && news.ripe) lines.push(this.tr(UI.ripeN, news.ripe));
    if (news.done) lines.push(this.tr(UI.doneW, this.tr(WORK_WORDS[news.done][0])));
    if (next) this.say(this.tr(UI.day, s.day), [`${this.tr(SEASONS[this.isle.season])}  ${this.tr(WEATHERS[s.weather])}`, ...(lines.length ? lines : [this.tr(UI.calm)])]);
    else if (s.whistled && home) this.say(this.tr(UI.day, s.day), [this.tr(UI.stroll), this.tr(UI.enough), ...lines].slice(0, 3));
    else if (lines.length && home) this.say(this.tr(UI.away), lines);
    if (!this.isle.told('oto1')) { this.arrival = 0; this.view.passing = true; this.view.hero.turn = 180; this.view.shoot('land', { x: 1.8, y: 0.4, z: -20.5 }); this.view.jump(); this.showHud(false); }
    this.save();
  }
  /** The ferry goes, and the old woman speaks first. */
  private arrive(dt: number): void {
    const { view } = this, was = this.arrival, t = (this.arrival += dt);
    view.ferryOut = Math.max(0, t - 0.8) ** 1.7 * 0.9;
    if (was < 0.9 && t >= 0.9) hear(this.ctx, 'ferry', { volume: 0.8 });
    if (t < 4.4 && !(t > 1.5 && (this.ctx.input.pointer.pressed || this.ctx.input.pressed('act')))) return;
    this.arrival = -1; view.passing = false; view.ferryOut = 0;
    this.meet('oto');
  }
  private tr(k: T3, ...v: (string | number)[]): string { return fill(k[this.lang], ...v); }
  /** Everything is told but the last thing: tonight there is fog. */
  private bellNight(): boolean { const i = this.isle; return i.s.day >= 23 && i.has('frame') && !i.told('bell') && ['lune4', 'bibi4', 'maro4', 'teo4'].every((t) => i.told(t)); }
  save(): void { this.isle.s.at = { x: Math.round(this.view.hero.x * 10) / 10, z: Math.round(this.view.hero.z * 10) / 10 }; this.ctx.save.set('isle', this.isle.s); }
  private showHud(on: boolean): void { for (const a of this.hud.all) a.visible = on; if (on) { this.shown.deed = '?'; this.look(); } }

  // ───────── Panels ─────────
  private shut(): void { this.menu?.close(); this.menu = null; this.ctx.platform.mayLeave(false); }
  private close = (): void => { hear(this.ctx, 'tap'); this.shut(); };
  private put(m: Panel): void { this.menu?.close(); this.ctx.platform.mayLeave(false); this.menu = m; this.view.hero.path = []; this.todo = null; }
  private say(title: string, lines: string[]): void { this.put(this.sheets.card(title, lines, [[this.tr(UI.ok), this.close]])); }
  private openBag(trade: boolean): void {
    const again = (): void => this.openBag(trade);
    this.put(this.sheets.bag(trade ? (item, n) => { const got = this.isle.sell(item, n); hear(this.ctx, 'coin'); this.toast('coins', `+${got}`); again(); } : null, trade ? (s) => { if (this.isle.buy(s)) { hear(this.ctx, 'coin'); this.toast(s, '+1'); } again(); } : null, () => this.put(this.sheets.finds(this.close)), this.close));
  }
  private openDecor(): void {
    this.put(this.sheets.decor((id) => {
      const up = this.isle.adorn(id), at = DECOR[id]; this.shut(); hear(this.ctx, up ? 'build' : 'tap'); this.save();
      // Look at the place while the thing appears there, then back to the hero.
      this.view.shoot('fish', { x: at.x, y: ground(at.x, at.z) + 0.6, z: at.z }); this.busy = 2.6; this.after = () => { this.view.shoot('walk'); this.openDecor(); };
      this.ctx.time.after(0.8, () => { this.view.refresh(); if (up) { hear(this.ctx, 'done'); const q = this.view.stage.toScreen(at.x, ground(at.x, at.z) + 0.8, at.z); if (q) this.fire.burst('leaves', q.x, q.y, { scale: 1.2 }); } });
    }, this.close));
  }
  private openNotes(): void {
    this.put(this.sheets.notes((to) => {
      this.shut();
      const t = this.targets().find((q) => q.key === to || q.key === 'work-' + to);
      if (t) this.walk(t); else if (to in WORKS) this.openWork(to as WorkId);
    }, this.close));
  }
  private openWork(id: WorkId): void {
    this.put(this.sheets.work(id, () => {
      if (!this.isle.build(id)) return;
      this.shut(); hear(this.ctx, 'build');
      this.do('work', 1.1, () => { this.view.refresh(); this.save(); if (this.isle.has(id)) this.finished(id); });
    }, this.close));
  }
  private finished(id: WorkId): void {
    hear(this.ctx, 'done');
    const p = PLACES[WORKS[id].place], q = this.view.stage.toScreen(p.x, ground(p.x, p.z) + 1.4, p.z);
    if (q && Math.abs(q.x) < W / 2 && Math.abs(q.y) < H / 2) this.fire.burst('leaves', q.x, q.y, { scale: 1.4 });
    this.toast('heart', this.tr(UI.doneW, this.tr(WORK_WORDS[id][0])));
  }
  private toggleFar(): void { const v = this.view, far = v.shot !== 'far'; v.shoot(far ? 'far' : 'walk', far ? { x: -8, y: 0, z: -3 } : null); }
  pause(): void {
    hear(this.ctx, 'tap');
    const always = this.ctx.save.get('always', false);
    this.put(this.sheets.pause(always, () => { this.ctx.save.set('always', !always); this.view.sky(1); this.pause(); }, () => { this.save(); this.ctx.goto('title'); }, this.close));
    this.ctx.platform.mayLeave(true);
  }

  // ───────── What can be done ─────────
  targets(): Target[] {
    const { isle, view } = this, s = isle.s, { hero } = view, out: Target[] = [];
    const add = (key: string, at: Spot, use: Spot, deed: Deed, run: () => void, r = 46, up = 0.5, reach = 0.9): void => { out.push({ key, at, use, deed, run, r, reach, y: view.ways.height(at.x, at.z) + up }); };
    for (const w of PEOPLE) {
      const f = view.folk.get(w); if (!f?.here) continue;
      const d = Math.hypot(hero.x - f.x, hero.z - f.z) || 1, k = Math.min(1, 1.25 / d);
      add(w, { x: f.x, z: f.z }, { x: f.x + (hero.x - f.x) * k, z: f.z + (hero.z - f.z) * k }, 'talk', () => this.meet(w), 54, 0.9, 1.7);
    }
    BEDS.forEach((b, i) => {
      if (!isle.bedOpen(i) || !isle.has('pier')) return;
      const bed = s.beds[i], deed: Deed = !bed.crop ? 'plant' : isle.ripe(i) ? 'reap' : !bed.wet && isle.has('well') ? 'water' : 'wait';
      add('bed' + i, b, { x: b.x, z: b.z - (i < 12 ? 0.95 : 1.1) }, deed, () => this.garden(i), 40, 0.3, 1.45);
    });
    s.drift.forEach((d, i) => { if (d) add('drift' + i, DRIFT[i], DRIFT[i], 'pick', () => this.gather(() => isle.pickDrift(i)), 44, 0.2, 1.2); });
    s.shells.forEach((d, i) => { if (d && isle.isLow) add('shell' + i, SHELLS[i], SHELLS[i], 'pick', () => this.gather(() => isle.pickShell(i)), 40, 0.2, 1.2); });
    FRUITS.forEach((f, i) => { if (isle.fruitReady(i)) add('fruit' + i, f, { x: f.x, z: f.z - 0.9 }, 'pluck', () => this.gather(() => (isle.pluck(i) ? 'orange' : ''), 2), 50, 1.1, 1.3); });
    for (const id of [...isle.open(), ...(s.site ? [s.site.id] : [])]) {
      const w = WORKS[id], p = PLACES[w.place];
      if (w.place === 'board' || (id === 'raised' && !isle.isLow)) continue;
      add('work-' + id, p, p.use, 'build', () => this.openWork(id), 60, 0.6, 1.1);
    }
    add('board', PLACES.board, PLACES.board.use, 'board', () => this.openBoard(), 48, 0.9, 1.1);
    add('hut', PLACES.hut, PLACES.hut.use, 'shelf', () => this.openDecor(), 80, 1.4, 1);
    if (isle.has('stall')) add('stall', PLACES.stall, PLACES.stall.use, 'sell', () => this.openBag(true), 64, 1.2, 1.2);
    for (const w of ['pier', 'rocks', 'islet'] as WaterId[]) if (w !== 'pier' || isle.has('pier')) add('fish-' + w, WATERS[w].float, WATERS[w].stand, 'fish', () => this.fish(w), 60, 0, 1.2);
    if (!isle.has('bridge')) add('boat', PLACES.boat, PLACES.boat.use, 'row', () => this.row(), 50, 0.4, 1.2);
    return out;
  }
  private openBoard(): void { const id = this.isle.open().find((w) => WORKS[w].place === 'board'); if (id && !this.isle.s.site) this.openWork(id); else this.openNotes(); }
  private reach(t: Target): boolean { const { hero } = this.view, use = Math.hypot(hero.x - t.use.x, hero.z - t.use.z); return use < (t.deed === 'fish' ? 1.2 : /^(pick|plant|water|reap|wait)$/.test(t.deed) ? 0.45 : 0.75) || Math.hypot(hero.x - t.at.x, hero.z - t.at.z) < t.reach; }
  private walk(t: Target): void {
    const { view } = this;
    this.todo = t;
    if (view.shot === 'far') this.toggleFar();
    view.hero.path = this.reach(t) ? [] : view.ways.path(view.hero, t.use, this.isle.sea);
  }
  private nearest(): Target | null {
    const { hero } = this.view;
    let best: Target | null = null, least = 1e9;
    for (const t of this.targets()) {
      if (!this.reach(t)) continue;
      const d = Math.hypot(hero.x - t.at.x, hero.z - t.at.z) + (t.deed === 'wait' ? 3 : t.deed === 'fish' || t.deed === 'shelf' ? 1 : t.deed === 'talk' ? -0.3 : 0);
      if (d < least) { least = d; best = t; }
    }
    return best;
  }
  private act(): void { if (this.busy > 0) return; const t = this.nearest(); if (t) this.run(t); }
  private run(t: Target): void { const { hero } = this.view; hero.path = []; this.todo = null; hero.face(t.at); t.run(); }

  // ───────── Doing it ─────────
  private do(clip: string, seconds: number, then: () => void): void { this.view.hero.act(clip, seconds); this.busy = seconds; this.after = then; }
  private gather(take: () => Item | '', n = 1): void {
    this.do('pick', 0.5, () => {
      const it = take(), { hero } = this.view; if (!it) return;
      hear(this.ctx, 'pick'); this.toast(it, `${this.tr(ITEMS[it])} +${n}`); this.view.refresh();
      // The next thing close by comes along without another press.
      this.goOn((t) => (t.deed === 'pick' || t.deed === 'pluck') && Math.hypot(t.at.x - hero.x, t.at.z - hero.z) < 3.4);
    });
  }
  private goOn(fits: (t: Target) => boolean): boolean {
    const { hero } = this.view, far = (t: Target): number => Math.hypot(t.at.x - hero.x, t.at.z - hero.z), t = this.targets().filter(fits).sort((a, b) => far(a) - far(b))[0];
    if (t) this.walk(t);
    return !!t;
  }
  private garden(i: number): void {
    const { isle, view } = this, bed = isle.s.beds[i];
    if (!bed.crop) {
      const sow = (c: CropId): void => this.do('pick', 0.5, () => {
        this.repeat = null;
        if (!isle.plant(i, c)) return;
        hear(this.ctx, 'plant'); view.refresh(); this.toast('coins', `-${CROPS[c].seed}`);
        // The other empty beds get the same, until the coins are gone or the player does something else.
        if (isle.s.coins >= CROPS[c].seed && this.goOn((t) => t.deed === 'plant' && isle.crops(+t.key.slice(3)).includes(c))) this.repeat = c;
      });
      if (this.repeat && isle.s.coins >= CROPS[this.repeat].seed) sow(this.repeat); else this.put(this.sheets.seeds(i, (c) => { this.shut(); sow(c); }, this.close));
    } else if (isle.ripe(i)) this.do('pick', 0.5, () => { const g = isle.harvest(i); if (!g) return; hear(this.ctx, 'reap'); this.toast(g.item, `${this.tr(ITEMS[g.item])} +${g.n}`); view.refresh(); this.goOn((t) => t.deed === 'reap'); });
    else if (!bed.wet && isle.has('well')) { view.hold('can'); this.do('fish', 0.75, () => { view.hold(''); isle.water(i); hear(this.ctx, 'water'); view.refresh(); this.goOn((t) => t.deed === 'water'); }); }
    else this.toast(bed.crop, this.sheets.time(CROPS[bed.crop].minutes - bed.grown));
  }
  private row(): void {
    const { hero, ways } = this.view, p = ways.spot(ways.near(-13.2, 0.8, 0.12));
    this.do('fish', 0.6, () => { hero.x = p.x; hero.z = p.z; this.view.jump(); });
  }

  // ───────── People ─────────
  private meet(w: Who): void {
    const { isle, view } = this, f = view.folk.get(w)!;
    // Not nose to nose: one of them would hide the other.
    const h = view.hero, d = Math.hypot(h.x - f.x, h.z - f.z);
    if (d < 1.25) { const x = f.x + (d > 0.05 ? (h.x - f.x) / d : 1) * 1.3, z = f.z + (d > 0.05 ? (h.z - f.z) / d : 0) * 1.3; if (view.ways.free(view.ways.cellAt(x, z), isle.sea)) { h.x = x; h.z = z; } }
    f.path = []; f.face(view.hero); view.hero.face(f);
    const c = isle.scene(w);
    if (c) {
      this.speak(w, c.lines, () => {
        if (c.id === 'bell') { this.startFinale(c); return; }
        isle.tell(c); hear(this.ctx, 'heart');
        for (const [i, n] of Object.entries(c.gift ?? {})) this.toast(i, `${this.tr(ITEMS[i])} +${n}`);
        this.toast('heart', '+1'); view.refresh(); this.save();
      });
      return;
    }
    const i = isle.s.wishes.findIndex((q, k) => q.who === w && isle.canGive(k));
    if (i >= 0) {
      const q = isle.s.wishes[i]; isle.give(i);
      hear(this.ctx, 'coin'); this.toast('coins', `+${q.pay}`);
      this.speak(w, [THANKS[w]], () => this.save());
      f.act('cheer', 1.4);
      return;
    }
    const trade = w === 'bibi' || w === 'rui', first = isle.greet(w);
    if (trade && !first) { this.openBag(true); return; }
    const wet = ['rain', 'snow', 'fog'].includes(isle.s.weather), n = this.chatted[w] ?? isle.s.day, wish = isle.s.wishes.find((q) => q.who === w && !q.done);
    this.chatted[w] = n + 1;
    this.speak(w, [CHAT[w][wet && n % 2 ? 3 : n % 3]], () => { if (wish) this.toast(wish.item, `${isle.count(wish.item)} / ${wish.n}`); else if (trade) this.openBag(true); });
  }
  private speak(who: Who, lines: Line[], then: () => void): void {
    const f = this.view.folk.get(who), h = this.view.hero;
    this.view.mark(null);
    if (f && this.finale < 0 && Math.hypot(h.x - f.x, h.z - f.z) < 4) this.view.between(h, f, (f.y + h.y) / 2 - 0.35);
    this.showHud(false);
    this.talk = { lines, at: -1, who, then, parts: [], age: 0 };
    this.line();
  }
  private line(): void {
    const t = this.talk!, { ctx } = this;
    for (const a of t.parts) a.kill();
    t.parts = []; t.age = 0;
    for (const f of this.view.folk.values()) if (f.clip === 'talk') f.clip = '';
    if (++t.at >= t.lines.length) {
      this.talk = null; this.showHud(true);
      this.view.shoot('walk');
      t.then();
      return;
    }
    const l = t.lines[t.at], by = l.by === undefined ? t.who : l.by, y = -H / 2 + 168, f = by ? this.view.folk.get(by) : undefined;
    if (f?.here) f.clip = 'talk';
    hear(ctx, by ? 'talk' : 'page', { volume: 0.6 });
    const p = new Panel(ctx, 46, 0);
    p.board(0, y, 516, 226);
    const text = p.text(0, y - (by ? 8 : 0), this.tr(l), 25, by ? PAL.ink : PAL.soft, 'center', 424);
    if (by) { p.board(-130, y + 112, 190, 54, 'plaque', 6); p.fit(-130, y + 112, this.tr(NAMES[by]), 25, 150, PAL.light).layer = 54; }
    // A small mark: there is more.
    for (const s of [1, -1]) p.rect(212 + s * 5, y - 82, 17, 5, PAL.coral, 2, 6).angle = s * 45;
    text.alpha = 0; void text.tween({ alpha: 1 }, 0.25);
    t.parts = p.all;
  }

  // ───────── Fishing ─────────
  private fish(w: WaterId): void {
    const { isle, view, ctx } = this, spot = WATERS[w], { hero } = view;
    hero.path = []; hero.x = spot.stand.x; hero.z = spot.stand.z; hero.face(spot.float); hero.clip = 'fish';
    this.water = w;
    this.angling = new Angling(isle.bite(w), () => ctx.random.next(), !isle.s.taught.includes('fish'));
    view.buoy.x = spot.float.x; view.buoy.z = spot.float.z; view.cast(true); view.mark(null);
    view.shoot('fish', { x: (spot.stand.x * 2 + spot.float.x) / 3, y: 0.4, z: (spot.stand.z * 2 + spot.float.z) / 3 });
    hear(ctx, 'cast'); this.showHud(false);
    const g = (this.gauge = new Panel(ctx, 40, 0)), y = -H / 2 + 120;
    g.board(0, y, 500, 176);
    // Upper bar: how near the fish is. Lower bar: how tight the line; its last part is red.
    g.icon(-206, y - 5, 'bream', 46); g.icon(-206, y - 47, 'rope', 38);
    g.rect(24, y - 6, 400, 24, '#3b2f3a', 12, 2); g.rect(24, y - 46, 400, 24, '#3b2f3a', 12, 2); g.rect(180, y - 46, 82, 18, '#c2503f', 9, 3);
    this.bars = { near: g.rect(24, y - 6, 394, 18, '#5cc06a', 9, 4), tight: g.rect(24, y - 46, 394, 10, '#ffc34d', 5, 4), word: g.fit(0, y + 46, this.tr(UI.waits), 24, 420) };
    const x = g.button(W / 2 - 44, H / 2 - 48, 70, 62, 'side', () => this.stopFishing());
    for (const angle of [45, -45]) { const a = g.rect(W / 2 - 44, H / 2 - 48, 28, 6, PAL.paper, 3, 5); a.angle = angle; x.parts.push(a); }
  }
  private stopFishing(): void {
    this.angling = null; this.gauge?.close(); this.gauge = null; this.bars = null;
    this.view.cast(false); this.view.hero.clip = ''; this.view.shoot('walk'); this.showHud(true);
  }
  private word(k: T3, color: string = PAL.ink): void { const b = this.bars!, y = b.word.y; b.word.visible = false; b.word = this.gauge!.fit(0, y, this.tr(k), 24, 420, color); }
  private angle(dt: number): void {
    const a = this.angling!, { input } = this.ctx, p = input.pointer, { view, isle } = this, b = this.bars!, spot = WATERS[this.water], held = p.down || input.down('act');
    if (p.pressed && this.gauge!.press(p.x, p.y)) return;
    if (input.pressed('back') || input.pressed('pause')) { this.stopFishing(); return; }
    const was = a.state, pulled = a.pulls, q = view.stage.toScreen(view.buoy.x, isle.sea, view.buoy.z) ?? { x: 0, y: 0 };
    a.update(dt, p.pressed || input.pressed('act'), held);
    const under = a.state === 'dip' || (a.state === 'reel' && a.pulls);
    view.buoy.y += (isle.sea + (under ? -0.34 : 0.02 + 0.03 * Math.sin(this.ctx.time.now * 1.8)) - view.buoy.y) * Math.min(1, dt * 9);
    if (a.state === 'reel') { const k = a.near * 0.62; view.buoy.x = spot.float.x + (spot.stand.x - spot.float.x) * k; view.buoy.z = spot.float.z + (spot.stand.z - spot.float.z) * k; }
    view.hero.clip = a.state === 'reel' && held ? 'reel' : 'fish';
    const tight = a.state === 'reel' ? Math.min(1, a.tight) : 0.02, near = a.state === 'reel' || a.state === 'got' ? a.near : 0.02;
    b.near.scaleX = near; b.near.x = -173 + 197 * near; b.tight.scaleX = tight; b.tight.x = -173 + 197 * tight;
    if (a.state !== was) {
      if (a.state === 'dip') { this.word(UI.bite, PAL.coral); hear(this.ctx, 'dip'); this.fire.burst(RIPPLE, q.x, q.y, { scale: 1.6 }); this.fire.burst('splash', q.x, q.y, { scale: 0.5, amount: 0.6 }); }
      if (a.state === 'wait') this.word(UI.waits);
      if (a.state === 'reel') { this.word(UI.hold); hear(this.ctx, 'hook'); if (!isle.s.taught.includes('fish')) isle.s.taught.push('fish'); }
      if (a.state === 'got') {
        const first = isle.caught(a.fish), h = view.stage.toScreen(view.hero.x, view.hero.y + 1.5, view.hero.z) ?? q;
        hear(this.ctx, 'catch'); this.fire.burst('splash', q.x, q.y); this.stopFishing(); this.do('cheer', 1.2, () => undefined);
        const pic = icon(this.ctx, h.x, h.y + 30, a.fish, 110, 24), k = pic.scaleX;
        pic.scaleX = pic.scaleY = k * 0.4; void pic.tween({ scaleX: k, scaleY: k, y: h.y + 96 }, 0.35, 'out'); this.ctx.time.after(1.5, () => { void pic.tween({ alpha: 0 }, 0.3).then(() => pic.kill()); });
        this.toast(a.fish, `${this.tr(ITEMS[a.fish])} +1`); if (first) this.toast('heart', this.tr(UI.first));
        view.refresh(); this.save();
      } else if (a.state === 'gone') { hear(this.ctx, 'slip'); this.stopFishing(); this.toast('rope', this.tr(UI.slip)); }
    } else if (a.state === 'reel' && a.pulls && !pulled) { this.fire.burst('splash', q.x, q.y, { scale: 0.7 }); hear(this.ctx, 'tug'); }
  }

  // ───────── The evening and the bell ─────────
  private startEvening(): void { const { view } = this; this.isle.whistle(); this.evening = 0; view.hero.path = []; view.mark(null); view.shoot('fish', { x: 1.6, y: 0.4, z: -27 }); this.showHud(false); }
  private endDay(dt: number): void {
    const { isle, view } = this, was = this.evening, n = isle.answers();
    this.evening += dt;
    const at = (t: number): boolean => was < t && this.evening >= t;
    view.ferryOut = Math.max(0, this.evening - 0.6) ** 1.7 * 0.8;
    if (at(1)) hear(this.ctx, 'ferry');
    if (at(3.4)) { if (n >= 9) hear(this.ctx, 'bell'); else for (let i = 0; i < n; i++) this.ctx.time.after(i * 0.45, () => hear(this.ctx, 'answer' + (i + 1))); }
    if (this.evening < 5.4) return;
    this.evening = -1; view.ferryOut = 100; view.refresh(); view.shoot('walk'); this.showHud(true);
    const line = this.tr(ANSWERS[n >= 9 ? 3 : Math.min(2, n)], n);
    this.put(this.sheets.card(this.tr(UI.evening), [line, this.tr(UI.deeds, isle.s.deeds), this.tr(UI.enough)], [[this.tr(UI.bye), () => { this.save(); this.ctx.goto('title'); }], [this.tr(UI.more), this.close]]));
    this.save();
  }
  private startFinale(c: Scene): void {
    const { isle, view } = this, b = PLACES.bell;
    this.finale = 0; isle.s.weather = 'fog';
    view.sky(3); view.shoot('bell', { x: b.x, y: ground(b.x, b.z) + 0.6, z: b.z - 0.8 }); view.mark(null); this.showHud(false);
    hear(this.ctx, 'ferry');
    const m = (this.menu = new Panel(this.ctx, 60, 1.5));
    m.button(0, -H / 2 + 130, 320, 92, 'main', () => {
      this.shut(); hear(this.ctx, 'bell');
      const q = view.stage.toScreen(b.x, ground(b.x, b.z) + 1.9, b.z) ?? { x: 0, y: 0 };
      for (let i = 0; i < 4; i++) this.ctx.time.after(i * 0.9, () => this.fire.burst({ look: 'ring', count: 1, life: 2.6, size: [60, 900], grow: 'out', color: '#ffe9a8', alpha: [0.7, 0], sizeVary: 0 }, q.x, q.y));
      for (const f of view.folk.values()) f.act('cheer', 1.4);
      this.ctx.time.after(4.2, () => {
        this.speak('oto', FINALE.map((l) => ({ by: '' as const, ...l })), () => {
          isle.tell(c); this.finale = -1; isle.s.weather = 'sun'; view.sky(3); view.refresh(); this.save();
          this.ctx.platform.event('game_over', { level: isle.s.day });
          this.put(this.sheets.card(this.tr(UI.end), [this.tr(UI.endText)], [[this.tr(UI.ok), this.close]]));
        });
      });
    }, this.tr(UI.ring), 34);
  }

  // ───────── What the screen says ─────────
  private toast(item: string, text: string): void { this.queue.push({ item, text }); }
  private toasting(dt: number): void {
    this.gap -= dt;
    if (this.queue.length && this.gap <= 0) {
      const q = this.queue.shift()!, y = this.menu ? H / 2 - 40 : 40; this.gap = 0.5;
      const word = this.ctx.world.spawn({ x: 22, y, text: { text: q.text, size: 25, color: PAL.ink, font: 'text' }, layer: 82 }), w = word.width + 86;
      this.toasts.push({ a: [plate(0, y, w, 52, 'bubble', 80), icon(this.ctx, -w / 2 + 36, y, q.item, 44, 82), word], age: 0 });
    }
    // The newest stands lowest; the older ones make room for it.
    const last = this.toasts.length - 1;
    this.toasts = this.toasts.filter((t, i) => {
      t.age += dt;
      if (t.age > 2.4) { for (const a of t.a) a.kill(); return false; }
      for (const a of t.a) { a.y += ((this.menu ? H / 2 - 40 - (last - i) * 58 : 110 + (last - i) * 58) - a.y) * (1 - Math.exp(-dt * 7)); a.alpha = Math.min(1, t.age * 8, (2.4 - t.age) * 3); }
      return true;
    });
  }
  /** The one thing that would be good to do next, and where. */
  private goal(): { text: string; at: Spot | null; sign?: string } {
    const { isle } = this, s = isle.s, { hero, folk } = this.view, item = (i: string): string => this.tr(ITEMS[i]), work = (id: WorkId): string => this.tr(WORK_WORDS[id][0]);
    const spot = (w: Who): Spot | null => { const f = folk.get(w); return f && f.here ? { x: f.x, z: f.z } : null; }, far = (p: Spot): number => Math.hypot(p.x - hero.x, p.z - hero.z), close = (l: Spot[]): Spot | null => l.slice().sort((a, b) => far(a) - far(b))[0] ?? null;
    if (!isle.told('oto1')) return { text: this.tr(GOAL.oto), at: spot('oto'), sign: 'oto' };
    if (!isle.has('pier')) return isle.count('wood') < 5 ? { text: this.tr(GOAL.wood, isle.count('wood')), at: close(DRIFT.filter((_, i) => s.drift[i] === 'wood')), sign: 'wood' } : { text: this.tr(GOAL.pier), at: PLACES.pier.use, sign: 'mallet' };
    if (this.bellNight()) return { text: this.tr(GOAL.bell), at: spot('oto'), sign: 'bell' };
    const ripe = BEDS.filter((_, i) => isle.ripe(i)); if (ripe.length) return { text: this.tr(GOAL.reap), at: close(ripe), sign: s.beds.find((_, i) => isle.ripe(i))!.crop };
    for (const w of PEOPLE) if (spot(w) && isle.scene(w)) return { text: this.tr(GOAL.scene, this.tr(NAMES[w])), at: spot(w), sign: w };
    const free = BEDS.filter((_, i) => isle.bedOpen(i) && !s.beds[i].crop); if (free.length && s.coins >= 2) return { text: this.tr(GOAL.plant), at: close(free), sign: 'radish' };
    const g = s.wishes.find((_, i) => isle.canGive(i)); if (g) return { text: this.tr(GOAL.wish, this.tr(NAMES[g.who]), item(g.item)), at: spot(g.who), sign: g.who };
    const can = isle.open().find((id) => isle.canBuild(id)); if (can) return { text: this.tr(GOAL.work, work(can)), at: PLACES[WORKS[can].place].use, sign: 'mallet' };
    if (!s.taught.includes('fish')) return { text: this.tr(GOAL.fish), at: WATERS.pier.stand, sign: 'sandgoby' };
    if (s.coins >= 60 && DECOR_IDS.some((d) => !isle.owns(d) && DECOR_COST[d] <= s.coins * (isle.open().length ? 0.25 : 1))) return { text: this.tr(ADORN), at: PLACES.hut.use, sign: 'x-flowers' };
    // What somebody would like and what can be fetched now; then what lies about; then what has to be waited for.
    const wants = s.wishes.filter((q) => !q.done), much = (q: Wish): string => `${item(q.item)} ${isle.count(q.item)}/${q.n}`, isShell = (q: Wish): boolean => (SHELL_IDS as readonly string[]).includes(q.item);
    for (const q of wants) {
      const lying = isShell(q) && isle.isLow ? SHELLS.filter((_, i) => s.shells[i] === q.item) : [];
      if (lying.length) return { text: this.tr(GOAL.shell, much(q)), at: close(lying), sign: q.item };
      const w = q.item in FISH ? (['pier', 'rocks'] as WaterId[]).find((k) => isle.fishAt(k).some((f) => f.id === (q.item as FishId))) : undefined;
      if (w) return { text: this.tr(GOAL.angle, this.tr(NAMES[q.who]), much(q)), at: WATERS[w].stand, sign: q.item };
    }
    const drift = close(DRIFT.filter((_, i) => s.drift[i])); if (drift) return { text: this.tr(GOAL.drift), at: drift, sign: s.drift[DRIFT.indexOf(drift)] };
    if (s.whistled) return { text: this.tr(GOAL.day), at: null };
    const sunk = isle.isLow ? undefined : wants.find(isShell); if (sunk) { this.tideDue = true; return { text: this.tr(GOAL.tide, item(sunk.item), isle.turnsIn), at: null }; }
    const want = wants.find((q) => !isShell(q)); if (want) return { text: this.tr(s.beds.some((b) => b.crop === want.item) ? GOAL.grow : GOAL.wish, this.tr(NAMES[want.who]), much(want)), at: null };
    const next = s.site ? undefined : isle.open()[0];
    if (!next) return { text: this.tr(GOAL.rest), at: null };
    const c = WORKS[next], lack = STUFF.filter((m) => (c.cost[m] ?? 0) > isle.count(m)).map((m) => `${item(m)} ${c.cost[m]! - isle.count(m)}`);
    if (c.coins > s.coins) lack.push(`${item('coins')} ${c.coins - s.coins}`);
    return { text: this.tr(GOAL.save, work(next), lack.slice(0, 2).join(', ')), at: null };
  }
  private swap(old: Actor, x: number, y: number, text: string, size: number, room: number, color?: string, more = {}): Actor { const l = this.hud.all, i = l.indexOf(old); if (i >= 0) l.splice(i, 1); old.kill(); return this.hud.fit(x, y, text || ' ', size, room, color ?? PAL.light, 'center', more); }
  private look(): void {
    const { isle, shown, view } = this, top = H / 2 - 48, low = -H / 2 + 64;
    if (shown.coins !== isle.s.coins) { shown.coins = isle.s.coins; this.coinText = this.swap(this.coinText, -W / 2 + 96, top, String(isle.s.coins), 26, 84); }
    const g = this.goal(), text = this.helpLeft > 0 ? this.tr(HELP[this.ctx.input.device]) : g.text;
    this.goalAt = g.at; this.goalSign = g.sign ?? 'heart';
    if (shown.goal !== text) { shown.goal = text; this.goalText = this.swap(this.goalText, 0, top - 62, text, 21, 456); }
    const near = this.busy > 0 ? null : this.nearest(), word = near ? this.tr(DO[near.deed]) : '';
    const idle = near?.deed === 'wait';
    if (shown.deed !== word) { shown.deed = word; this.deedText = idle ? this.swap(this.deedText, W / 2 - 94, low, word, 24, 128, PAL.soft) : this.swap(this.deedText, W / 2 - 94, low, word, 28, 128, PAL.paper, { ...LABEL, outline: { color: PAL.coralInk, width: 4 } }); }
    this.deedPlate.visible = !!near && !idle; this.deedIdle.visible = idle;
    view.mark(near && near.deed !== 'wait' && near.key !== 'hut' ? (near.deed === 'fish' || near.key.startsWith('work') || near.key === 'stall' ? near.use : near.at) : null, near?.key.startsWith('bed') ? 1.15 : 0.8);
    const k = Math.max(0.12, Math.min(1, (isle.sea + 0.55) / 0.67)); this.tide.scaleY = k; this.tide.y = top - 18 + 18 * k;
    // Bubbles over people who have something to say, or would like something that is in the bag.
    for (const w of PEOPLE) {
      const f = view.folk.get(w), wish = isle.s.wishes.find((q, i) => q.who === w && isle.canGive(i)), kind = !f?.here ? '' : isle.scene(w) ? 'scene' : wish ? wish.item : '', b = this.bubbles.find((q) => q.who === w);
      if ((b?.kind ?? '') === kind) continue;
      if (b) { for (const a of b.parts) a.kill(); this.bubbles = this.bubbles.filter((q) => q !== b); }
      if (!kind) continue;
      const parts = [plate(0, 0, 62, 50, 'bubble', 12)];
      if (kind === 'scene') for (let i = 0; i < 3; i++) parts.push(this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 5, color: PAL.coral }, layer: 13 })); else parts.push(icon(this.ctx, 0, 0, kind, 38, 13));
      this.bubbles.push({ who: w, parts, kind });
    }
  }
  private follow(): void {
    const { view } = this, quiet = !!this.talk || !!this.angling || this.arrival >= 0 || this.evening >= 0 || this.finale >= 0;
    for (const b of this.bubbles) {
      const f = view.folk.get(b.who)!, q = quiet ? null : view.stage.toScreen(f.x, f.y + (b.who === 'teo' ? 1.75 : 2.15), f.z);
      const on = !!q && q.y < H / 2 - 135 && this.busy <= 0;
      b.parts.forEach((a, i) => { a.visible = on; if (q) { a.x = q.x + (b.kind === 'scene' && i ? (i - 2) * 14 : 0); a.y = q.y; } });
    }
    const g = this.goalAt, { hero } = view;
    // What lies behind the eye has no place in the picture: then the way from the hero shows the direction, at the lower edge.
    const q = g && !quiet && !this.menu ? view.stage.toScreen(g.x, view.ways.height(g.x, g.z) + 0.4, g.z) ?? { x: (g.x - hero.x) * 200, y: Math.min(-2, g.z - hero.z) * 200 } : null;
    const near = !!g && Math.hypot(g.x - view.hero.x, g.z - view.hero.z) < 2;
    view.aim = q && !near ? g : null;
    if (!q || !g) { this.pointer.set(0, 0, 0, '', false); return; }
    const w = W / 2 - 52, up = H / 2 - 190, down = -H / 2 + 140, mid = (up + down) / 2;
    if (Math.abs(q.x) < w && q.y < up && q.y > down) { this.pointer.set(0, 0, 0, '', false); return; }
    const k = Math.min(w / Math.max(1, Math.abs(q.x)), (up - mid) / Math.max(1, Math.abs(q.y - mid)));
    this.pointer.set(q.x * k, mid + (q.y - mid) * k, (Math.atan2(q.y - mid, q.x) * 180) / Math.PI, this.goalSign, view.shot === 'walk');
  }

  // ───────── Every frame ─────────
  update(dt: number): void {
    const { ctx, isle, view } = this, { input } = ctx, p = input.pointer, { hero } = view;
    this.toasting(dt);
    // Steps, and the sea: louder on the beach than in the middle of the island.
    if (hero.moving) { if ((this.stride -= dt) < 0) { this.stride = 0.33; hear(ctx, 'step', { volume: 0.7 }); } } else this.stride = 0.1;
    this.waves.volume = 0.5 + 0.9 * Math.max(0, Math.min(1, 1 - inland(hero.x, hero.z) / 9));
    if ((this.second -= dt) < 0) { this.second = 1; const n = isle.clock(Date.now()); if (n.ripe) this.toast('radish', this.tr(GOAL.reap)); view.refresh(); if (n.done) this.finished(n.done); }
    if ((this.store -= dt) < 0) { this.store = 3; this.save(); view.light(3); }
    if (this.talk) { this.talk.age += dt; if (this.talk.age > 0.3 && (p.pressed || input.pressed('act'))) this.line(); view.update(dt, undefined, true); this.follow(); return; }
    if (this.arrival >= 0) { view.update(dt, undefined, true); this.arrive(dt); this.follow(); return; }
    if (this.evening >= 0) { this.endDay(dt); view.update(dt); this.follow(); return; }
    if (this.finale >= 0) { this.finale += dt; this.menu?.update(dt); view.update(dt, undefined, true); this.follow(); return; }
    if (this.menu) { this.menu.update(dt); view.update(dt); this.follow(); return; }
    if (isle.play(dt)) { this.toast('wood', this.tr(UI.lowTide)); hear(ctx, 'tide'); view.refresh(); if (isle.has('pier')) this.tideDue = true; }
    if (this.angling) { this.angle(dt); view.update(dt); this.follow(); return; }
    if (this.helpLeft > 0) this.helpLeft -= dt;
    if (!isle.s.taught.includes('walk')) { isle.s.taught.push('walk'); this.helpLeft = 9; }
    if (input.pressed('pause')) { this.pause(); return; }
    if (input.pressed('bag')) { this.openBag(false); return; }
    if (input.pressed('book')) { this.openNotes(); return; }
    if (input.pressed('far')) this.toggleFar();
    let push: Spot | undefined;
    if (this.busy > 0) { this.busy -= dt; if (this.busy <= 0) { const f = this.after; this.after = null; f?.(); } }
    else {
      const s = input.stick('move');
      if (Math.hypot(s.x, s.y) > 0.2) { push = { x: s.x, z: s.y }; this.todo = null; this.repeat = null; if (view.shot === 'far') this.toggleFar(); }
      if (input.pressed('act')) this.act();
      else if (p.pressed) { if (this.hud.press(p.x, p.y)) this.held = -1e9; else this.tap(p.x, p.y); }
      else if (p.down && this.held >= 0 && (this.held += dt) > 0.35) {
        // A finger that stays down leads the hero.
        this.held = 0.2; const g = view.shot === 'walk' ? view.under(p) : null;
        if (g) { this.todo = null; hero.path = view.ways.path(hero, g, isle.sea); }
      }
      if (!p.down) this.held = 0;
      const t = this.todo;
      if (t && !this.menu && (this.reach(t) || !hero.path.length)) {
        const still = this.targets().find((q) => q.key === t.key);
        if (still && this.reach(still)) this.run(still); else { this.todo = null; if (/^shell|raised|islet/.test(t.key)) this.toast('kelp', this.tr(UI.tooHigh, isle.turnsIn)); }
      }
    }
    // The water rises: nobody is left standing in the sea.
    if (!hero.path.length && !view.ways.free(view.ways.cellAt(hero.x, hero.z), isle.sea)) { const q = view.ways.spot(view.ways.near(hero.x, hero.z, isle.sea)); if (Math.hypot(q.x - hero.x, q.z - hero.z) > 0.6) hero.path = [q]; }
    if ((this.tick -= dt) < 0) { this.tick = 0.15; this.look(); }
    view.update(dt, push); this.follow();
    if (this.todo || this.menu || this.talk || this.busy > 0 || hero.moving) return;
    if (isle.whistleDue()) this.startEvening();
    else if (this.tideDue && !isle.s.taught.includes('tide')) {
      isle.s.taught.push('tide');
      this.speak('oto', [TIDE[isle.isLow ? 'low' : 'high'], { by: '', ...TIDE.glass }], () => this.fire.burst(TWINKLE, 118, H / 2 - 48, { layer: 40, scale: 1.6 }));
    }
  }
  private tap(x: number, y: number): void {
    const { view } = this;
    this.repeat = null; this.held = 0;
    let best: Target | null = null, least = 1;
    const far = view.shot === 'far' ? 0.55 : 1;
    for (const t of this.targets()) { const q = view.stage.toScreen(t.at.x, t.y, t.at.z); if (!q) continue; const d = Math.hypot(q.x - x, q.y - y) / (t.r * far); if (d < least) { least = d; best = t; } }
    if (best) { this.walk(best); this.fire.burst(TWINKLE, x, y, { layer: 14 }); return; }
    const g = view.under({ x, y });
    if (!g) return;
    this.todo = null;
    view.hero.path = view.ways.path(view.hero, g, this.isle.sea);
    if (view.shot === 'far') this.toggleFar();
    this.fire.burst(RIPPLE, x, y, { layer: 14 });
  }
}
