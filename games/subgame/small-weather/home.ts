// Small Weather, the room: the days, what is done in them, and the nights.
import type { Actor } from '../../../engine/api/core';
import type { Emitter } from '../../../engine/api/fx';
import { Cloud } from './cloud';
import * as FX from './effects';
import { morning, type Scene } from './events';
import { CREAM, GOLD, Heap, INK, L, SOFT, type Button, type Stage } from './kit';
import { ROOM } from './look';
import { BIG, CARES, CHILD, DAYS, diaryKey, feed, FOOD_IDS, give, leave, PLACE_IDS, play, sleep, stand, stroke, TABLES, TUNE_IDS, walk, type CareId, type FoodId, type Life } from './rules';
import { hear, MUSIC } from './sounds';
import { loadBook, saveBook, saveLife, type Book } from './state';
import { talk } from './talk';
import { caress, drift, hint, hush, solo, tune } from './trips';
import { CARE, DIARY, FOOD, FOOD_NOTE, NAMES, PLACE_NOTE, PLACES, SOLO, TUNE, TUNE_NOTE, type Line } from './words';

export class Home {
  private c!: Cloud;
  private b: Book;
  private hud = new Heap();
  private head: { day: Actor; sub: Actor } | null = null;
  private dials: ((dt: number) => void)[] = [];
  private dusk!: Actor; private night!: Actor; private bubble: Actor[] = [];
  private busy = false;
  private stars!: Emitter;

  constructor(private s: Stage, private l: Life, private fresh: boolean) { this.b = loadBook(s.ctx); }
  private get name(): string { return this.s.line(NAMES[this.l.name]); }
  private put(l: Line): string { return this.s.line(l).split('*').join(this.name); }
  private word(key: string): string { return this.s.say(key).split('*').join(this.name); }
  private save(): void { saveLife(this.s.ctx, this.l); }
  /** True the first two times something is done, over all lives. */
  private help(what: string): boolean {
    const n = this.b.helped.filter((h) => h === what).length;
    if (n < 2) { this.b.helped.push(what); saveBook(this.s.ctx, this.b); }
    return n < 2;
  }

  async begin(): Promise<void> {
    const { s, l } = this, veil = s.box(0, 0, 1700, 1700, CREAM, L.top);
    await s.ctx.load(ROOM);
    if (MUSIC.home) s.ctx.audio.music('home', { volume: 0.5, fade: 1.5 });
    s.pic('bg-room', 0, 0, L.back);
    this.night = s.pic('bg-night', 0, 0, L.back + 1); this.night.alpha = 0;
    this.dusk = s.box(0, 0, 1700, 1700, '#ff9a62', L.tint); this.dusk.alpha = l.part === 'eve' ? 0.17 : 0;
    s.fx.emitter(FX.DUST, { x: 0, y: 150, rate: 1.1, layer: L.far });
    this.stars = s.fx.emitter(FX.STARS, { x: 0, y: 300, rate: 1.4, layer: L.far }); this.stars.on = false;
    this.c = new Cloud(s, 'c-' + l.kid, L.cloud);
    this.c.life = l;
    this.dress();
    this.keeps();
    this.header();
    s.onBack = () => { if (!s.deep && !this.busy) this.menu(); };
    void s.run(0.7, (k) => { veil.alpha = 1 - k; }).then(() => veil.kill());
    if (this.fresh) { this.c.jump(330, 420); this.c.size = 0.3; this.c.haste = 1; this.c.tx = 0; this.c.ty = 170; void s.wait(0.6).then(() => { this.dress(); }); await s.wait(2.4); this.c.haste = 2.4; }
    else if (l.part !== 'morning') { this.c.mood = 'sleep'; void s.wait(0.9).then(() => hint(s, this.word('welcomeBack'), -250, L.hud + 20, 3)); await s.wait(1.6); this.c.mood = 'plain'; this.c.push(2); this.c.feel('glad'); }
    else await s.wait(0.8);
    for (;;) {
      if (l.part === 'morning') await this.wake();
      else if (l.part === 'night') { if (await this.bed()) return; }
      else await this.care();
    }
  }

  /** Size and mood by age and by what it has eaten. */
  private dress(): void {
    const l = this.l, c = this.c;
    c.size = (l.kid === 'wisp' ? 1 + l.day * 0.025 : 0.98 + (l.day - CHILD) * 0.01 + (l.day >= BIG ? 0.05 : 0)) * (l.full ? 1 : 0.86);
    c.alpha = l.full ? 1 : 0.72;
    c.mood = l.full ? 'plain' : 'sad';
  }
  private keeps(): void { this.b.keeps.forEach((k, i) => this.hud.add(this.s.pic('s-' + k, -290 + i * 88, -92, L.thing, 0.62))); }

  private header(): void {
    const s = this.s;
    if (!this.head) {
      s.box(0, 482, 676, 84, '#fffaf0ee', L.hud, 26);
      this.head = { day: s.sign(-212, 592, '', 44, CREAM, L.hud), sub: s.text(-212, 552, '', 22, CREAM, L.hud) };
      const pairs: [string, string, string][] = [['cold', 'warm', '#f0a25a'], ['dry', 'wet', '#5c9ed8'], ['calm', 'wild', '#a48ad0']];
      pairs.forEach(([a, b, color], i) => {
        const x = -218 + i * 218;
        s.text(x - 62, 500, s.say(a), 21, SOFT, L.hud + 1); s.text(x + 62, 500, s.say(b), 21, SOFT, L.hud + 1);
        s.box(x, 466, 172, 10, '#d9deea', L.hud + 1, 5); s.box(x, 466, 3, 18, '#b9c2d6', L.hud + 1, 1);
        const knob = s.ctx.world.spawn({ x: x, y: 466, shape: { kind: 'circle', radius: 12, color: color }, layer: L.hud + 2 });
        let at = stand(this.l)[i];
        s.each((dt) => { at += (stand(this.l)[i] - at) * Math.min(1, dt * 3); knob.x = x + at * 78; });
      });
    }
    const l = this.l, left = Math.max(0, DAYS - l.day);
    this.head.day.setText(s.say('day', l.day));
    this.head.sub.setText(`${s.say(l.part === 'eve' ? 'evening' : l.part === 'night' ? 'dark' : 'daytime')}  ·  ${left > 1 ? s.say('left', left) : s.say('left' + left)}`);
  }

  // ───────── the morning ─────────

  private async wake(): Promise<void> {
    const { s, l, b } = this;
    this.header();
    this.dusk.alpha = 0;
    if (l.day === 3 && b.last) await this.postcard();
    const e = morning(l, b.known, TABLES.storyDays, () => s.ctx.random.next());
    if (e) await this.scene(e);
    if (l.day === 1) await this.christen();
    l.part = 'day';
    this.save();
  }
  private async scene(e: Scene): Promise<void> {
    const { s, l, b, c } = this;
    this.busy = true;
    if (e.mood) { c.mood = e.mood; c.push(1.5); }
    c.tx = e.lines.some((v) => v[0]) ? 130 : 0; c.ty = 230;
    for (let i = 0; i < e.lines.length; i++) {
      const [who, line] = e.lines[i], last = i === e.lines.length - 1 && e.choices.length > 0;
      const n = await talk(s, who, this.put(line), last ? e.choices.map((v) => this.put(v.label)) : []);
      if (!last) continue;
      const v = e.choices[n], before = { ...l };
      give(l, v.gives);
      l.seen.push(e.id); l.part = 'day';
      if (b.known.indexOf(e.id) < 0) b.known.push(e.id);
      if (v.keep && b.keeps.indexOf(v.keep) < 0) { b.keeps.push(v.keep); this.hud.clear(); this.keeps(); hear(s.ctx, 'keep', { volume: 0.7 }); }
      if (v.keep && l.keeps.indexOf(v.keep) < 0) l.keeps.push(v.keep);
      saveBook(s.ctx, b); this.save();
      c.mood = v.mood; c.push(2);
      if (v.mood === 'glad' || v.mood === 'joy') s.fx.burst(FX.GLAD, c.x, c.y);
      await talk(s, '', this.put(v.then));
      this.change(before);
    }
    this.busy = false;
    this.dress(); c.tx = 0; c.ty = 150;
  }
  private async christen(): Promise<void> {
    const { s, l } = this;
    this.busy = true;
    // Twelve names in an order of this life, four at a time.
    const order = NAMES.map((_, i) => i).sort((p, q) => ((p * 7 + l.fav.length * 5) % 12) - ((q * 7 + l.fav.length * 5) % 12));
    for (let from = 0; ; from = (from + 4) % 12) {
      const four = order.slice(from, from + 4), n = await talk(s, 'quill', s.say('nameAsk'), [...four.map((i) => s.line(NAMES[i])), s.say('others')]);
      if (n < 4) { l.name = four[n]; break; }
    }
    this.save();
    this.c.feel('joy', 2); this.c.push(3); s.fx.burst(FX.GLAD, this.c.x, this.c.y); hear(s.ctx, 'granted', { volume: 0.7 });
    await s.wait(1);
    this.busy = false;
  }
  private async postcard(): Promise<void> {
    const { s, b } = this, pic = 'z-' + b.last!.form;
    await s.ctx.load([pic]);
    const card = [s.panel('ui-paper', 0, 130, 420, 560, L.talk), s.pic(pic, 0, 130, L.talk + 1, 0.42)];
    this.c.tx = 260; this.c.ty = -40; this.c.size *= 0.6;
    await talk(s, '', s.say('postcard') + '\n' + s.say('postText').replace('#', s.line(NAMES[b.last!.name])));
    for (const a of card) a.kill();
    this.dress(); this.c.tx = 0; this.c.ty = 150;
  }

  // ───────── the two cares of a day ─────────

  private async care(): Promise<void> {
    const { s, l } = this, eve = l.part === 'eve';
    this.header();
    const from = this.dusk.alpha, to = eve ? 0.17 : 0;
    void s.run(1, (k) => { this.dusk.alpha = from + (to - from) * k; });
    this.wish(true);
    let id: CareId, what: string | null;
    do { id = await this.choose(eve); what = await this.which(id); } while (what === null);
    this.wish(false);
    this.busy = true;
    const before = { ...l };
    let granted = false, loved = false;
    if (id === 'food') { await this.eat(what as FoodId); const f = feed(l, what as FoodId); granted = f.granted; loved = f.loved; }
    else if (id === 'walk') granted = walk(l, await drift(s, this.c, what as (typeof PLACE_IDS)[number], this.name, this.help('walk')));
    else if (id === 'music') { const t = what as (typeof TUNE_IDS)[number]; granted = play(l, t, await tune(s, this.c, t, this.help('music'))); }
    else if (id === 'stroke') { await caress(s, this.c, this.name, this.help('stroke')); granted = stroke(l); }
    else {
      const way = s.ctx.random.int(0, 2);
      hint(s, this.put(SOLO[way][s.ctx.random.int(0, 2)]), -400, L.hud, 4);
      await solo(s, this.c, way); granted = leave(l);
    }
    l.part = eve ? 'night' : 'eve';
    this.save();
    this.dress();
    this.c.feel(granted || loved ? 'joy' : 'glad', 2.4);
    if (granted || loved) { s.fx.burst(FX.GLAD, this.c.x, this.c.y); hear(s.ctx, 'granted', { volume: 0.7 }); s.float(0, 330, s.say(loved ? 'loved' : 'granted'), 36, GOLD, 1.1); await s.wait(0.5); }
    this.change(before);
    await s.wait(1.3);
    this.busy = false;
  }
  /** What the cloud would like today, in a bubble beside it. */
  private wish(on: boolean): void {
    for (const a of this.bubble) a.kill();
    this.bubble = [];
    if (!on) return;
    const { s, l } = this, dot = (x: number, y: number, r: number): Actor => s.ctx.world.spawn({ x: x, y: y, shape: { kind: 'circle', radius: r, color: CREAM }, layer: L.hud });
    this.bubble = [dot(178, 268, 8), dot(200, 292, 12), s.panel('ui-button', 256, 356, 122, 112, L.hud), s.pic('i-' + l.wish, 256, 358, L.hud + 1, 0.56)];
    void s.run(0.3, (k) => { for (const a of this.bubble) if (a.alive) a.alpha = k; });
  }
  /** Says how it has changed, and only what can be felt. */
  private change(before: Life): void {
    const { s, l } = this, all: [number, string, string][] = [[l.warm - before.warm, 'warmer', 'colder'], [l.wet - before.wet, 'wetter', 'drier'], [l.wild - before.wild, 'wilder', 'calmer']];
    all.filter((v) => Math.abs(v[0]) >= 1.5).sort((p, q) => Math.abs(q[0]) - Math.abs(p[0])).forEach((v, i) => {
      void s.wait(i * 0.35).then(() => s.float(-190 + i * 190, 40 - i * 34, s.say(v[0] > 0 ? v[1] : v[2]), 34, CREAM, 0.9));
    });
  }

  private choose(eve: boolean): Promise<CareId> {
    const { s } = this, h = new Heap();
    return new Promise((done) => {
      h.add(s.sign(0, -350, s.say(eve ? 'askEve' : 'askDay'), 34, CREAM, L.hud));
      CARES.forEach((id, i) => {
        const x = -280 + i * 140, wish = this.l.wish === id;
        const b = h.add(s.button({ x: x, y: -470, w: 132, h: 164, label: '', layer: L.hud, tag: 'care-' + id, main: wish, go: () => { hush(); h.clear(); done(id); } }));
        b.all.push(s.pic('i-' + id, x, -448, L.hud + 1, 0.66), s.text(x, -522, s.line(CARE[id]), Math.min(25, 108 / Math.max(1, s.line(CARE[id]).length * (s.lang === 'en' ? 0.56 : 1))), wish ? CREAM : INK, L.hud + 2));
      });
      const round = (x: number, tag: string, go: () => void): Button => h.add(s.button({ x: x, y: 578, w: 92, h: 88, label: '', layer: L.hud, tag: tag, plain: true, go: go }));
      const book = round(206, 'book', () => { this.save(); s.ctx.goto('book', { from: 'home' }); });
      book.all.push(s.pic('i-book', 206, 580, L.hud + 1, 0.5));
      const menu = round(302, 'menu', () => this.menu());
      for (let i = 0; i < 3; i++) menu.all.push(s.box(302, 594 - i * 14, 34, 6, INK, L.hud + 1, 3));
      if (this.l.day <= 2) hint(s, this.word('help2'), -240, L.hud, 6);
      if (s.ctx.input.device !== 'touch') s.lead('care-' + this.l.wish);
    });
  }
  /** Which food, place or tune; null goes back. */
  private which(id: CareId): Promise<string | null> {
    if (id === 'stroke' || id === 'alone') return Promise.resolve('');
    const { s, l } = this, h = new Heap(), ids: string[] = id === 'food' ? FOOD_IDS : id === 'walk' ? PLACE_IDS : TUNE_IDS;
    const names = id === 'food' ? FOOD : id === 'walk' ? PLACES : TUNE, notes = id === 'food' ? FOOD_NOTE : id === 'walk' ? PLACE_NOTE : TUNE_NOTE;
    const cols = id === 'food' ? 2 : 1, rows = Math.ceil(ids.length / cols), w = cols === 1 ? 580 : 326, tall = rows * 122 + 160, top = -616 + tall;
    s.deep++;
    return new Promise((done) => {
      const before = s.onBack, shut = (v: string | null): void => { s.onBack = before; h.clear(); s.deep--; done(v); };
      s.onBack = () => shut(null);
      h.add(s.box(0, 0, 1700, 1700, '#27375f40', L.shade - 1));
      h.add(s.panel('ui-paper', 0, -616 + tall / 2, 696, tall, L.shade));
      h.add(s.sign(0, top - 44, s.say(id === 'food' ? 'whichFood' : id === 'walk' ? 'whichPlace' : 'whichTune'), 32, INK, L.shade + 1));
      ids.forEach((v, i) => {
        const x = cols === 1 ? 0 : -165 + (i % 2) * 330, y = top - 130 - Math.floor(i / cols) * 122, fav = id === 'food' && l.fav === v && l.liked;
        const b = h.add(s.button({ x: x, y: y, w: w, h: 114, label: '', layer: L.shade + 1, tag: 'pick-' + v, go: () => shut(v) }));
        const pic = id === 'food' ? 'f-' + v : id === 'walk' ? 'k-' + ({ meadow: 'dew', harbour: 'gust', town: 'ember', hill: 'frost' } as Record<string, string>)[v] : 'k-note';
        b.all.push(s.pic(pic, x - w / 2 + 54, y + 2, L.shade + 2, id === 'food' ? 0.58 : 0.8));
        const tx = x + 42, room = w - 118, fit = (t: string, max: number): number => Math.min(max, room / Math.max(1, s.long(t, 1)));
        const name = s.line(names[v]), note = fav ? s.say('fav') : s.line(notes[v]);
        b.all.push(s.text(tx, y + 20, name, fit(name, 28), INK, L.shade + 2), s.text(tx, y - 20, note, fit(note, 25), fav ? '#c2574a' : SOFT, L.shade + 2));
      });
      h.add(s.button({ x: 0, y: -570, w: 220, h: 70, label: s.say('back'), layer: L.shade + 1, tag: 'back', size: 25, go: () => shut(null) }));
      if (s.ctx.input.device !== 'touch') s.lead('pick-' + ids[0]);
    });
  }
  private async eat(id: FoodId): Promise<void> {
    const { s, c, l } = this, dish = s.pic('f-' + id, 0, -330, L.cloud - 2);
    dish.alpha = 0;
    await s.run(0.4, (k) => { dish.alpha = k; dish.y = -330 + 250 * k * (2 - k); });
    c.open = false; c.haste = 3.4; c.ty = 20; c.feel('oh', 1);
    await s.wait(0.9);
    for (let i = 0; i < 4; i++) {
      c.feel('joy', 0.5); c.push(i % 2 ? 2.2 : -2.2);
      hear(s.ctx, 'eat', { volume: 0.7, rate: 0.95 + i * 0.05 });
      s.fx.burst(FX.CRUMBS, 0, -70, { layer: L.cloud + 6 });
      dish.scaleX = dish.scaleY = 1 - (i + 1) * 0.2;
      await s.wait(0.42);
    }
    dish.kill();
    if (l.fav === id) l.liked = true;
    c.open = true; c.haste = 2.4; c.ty = 150;
    await s.wait(0.4);
  }

  // ───────── the night ─────────

  /** Resolves to true when the thirty days are over. */
  private async bed(): Promise<boolean> {
    const { s, l, c } = this;
    this.busy = true;
    this.header();
    await s.run(1.1, (k) => { this.night.alpha = k; this.dusk.alpha *= 1 - k; });
    c.mood = 'sleep'; c.ty = 190; c.feel('sleep', 1);
    hear(s.ctx, 'night', { volume: 0.5 });
    this.stars.on = true;
    const key = diaryKey(l), had = l.diary.filter((d) => d.key === key).length, line = DIARY[key][had % DIARY[key].length];
    if (!l.diary.some((d) => d.day === l.day)) l.diary.push({ day: l.day, key: key, n: had });
    this.save();
    await talk(s, '', `${s.say('diary')}, ${s.say('day', l.day)}\n${this.put(line)}`);
    this.stars.on = false;
    if (l.day >= DAYS) { this.busy = false; s.ctx.goto('ending'); return true; }
    const grown = sleep(l, () => s.ctx.random.next());
    this.save();
    const veil = s.box(0, 0, 1700, 1700, CREAM, L.top); veil.alpha = 0;
    await s.run(0.5, (k) => { veil.alpha = k; });
    this.night.alpha = 0;
    if (grown) c.wear('c-' + l.kid);
    this.dress(); c.jump(0, 150); c.mood = 'sleep';
    this.header();
    await s.run(0.6, (k) => { veil.alpha = 1 - k; });
    veil.kill();
    hear(s.ctx, grown ? 'grow' : 'morning', { volume: 0.6 });
    if (grown) { s.fx.burst(FX.PUFF, c.x, c.y); c.push(4); }
    this.dress(); c.push(1.5); c.feel('glad', 1.2);
    await s.wait(0.5);
    this.busy = false;
    return false;
  }

  // ───────── the pause ─────────

  private menu(): void {
    const { s } = this, h = new Heap();
    if (s.deep) return;
    s.deep++; s.ctx.platform.mayLeave(true);
    const text = [1, 2, 3].map((i) => s.wrapped(this.word('help' + i), 25, 570)).join('\n\n'), n = text.split('\n').length, tall = n * 35 + 330;
    const before = s.onBack, shut = (): void => { s.onBack = before; h.clear(); s.deep--; s.ctx.platform.mayLeave(false); };
    s.onBack = shut;
    h.add(s.box(0, 0, 1700, 1700, '#27375f80', L.menu));
    h.add(s.panel('ui-paper', 0, 0, 680, tall, L.menu + 1));
    h.add(s.sign(0, tall / 2 - 56, s.say('menu'), 38, INK, L.menu + 2));
    h.add(s.text(0, tall / 2 - 100 - (n * 35) / 2, text, 25, INK, L.menu + 2));
    h.add(s.text(0, -tall / 2 + 160, s.say('saved'), 22, SOFT, L.menu + 2));
    h.add(s.button({ x: -155, y: -tall / 2 + 84, w: 280, h: 84, label: s.say('toTitle'), layer: L.menu + 2, tag: 'title', go: () => { this.save(); s.ctx.goto('title'); } }));
    h.add(s.button({ x: 155, y: -tall / 2 + 84, w: 280, h: 84, label: s.say('resume'), main: true, layer: L.menu + 2, tag: 'resume', go: shut }));
    s.lead('resume');
  }
}
