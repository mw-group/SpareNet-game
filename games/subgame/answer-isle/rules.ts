// Answer Isle: the rules, without any picture. One plain object is the whole island; it is saved as it is.
//
// Time. Three clocks, and none of them can be missed:
// - Plants and building sites follow the clock on the wall, also while the game is closed. What is ripe or finished waits.
// - A new day of the island begins when the player comes back on another day of the calendar, however long he was away:
//   nobody loses anything by staying away, and nothing piles up. Seasons and the story count these days.
// - The tide follows the time played: low and high water both fall into one visit.
// Setting the clock of the device back gives nothing and takes nothing; setting it forward gives at most one day of growth
// and one new day. There is no ranking and nothing to buy, so more would only cost honest players.
import { CROPS, CURIOS, DECOR_COST, FISH, FISH_IDS, LIKES, PEOPLE, PRICE, SEASON_DAYS, SHELL_IDS, STUFF, WORKS, WORK_IDS, isFood, type CropId, type Fish, type FishId, type Item, type Season, type Stuff, type Weather, type Who, type WorkId } from './data';
import { BEDS, DRIFT, FRUITS, HIGH, LOW, SHELLS, type DecorId, type WaterId } from './map';
import { SCENES, type Scene } from './scenes';

export interface Bed { crop: CropId | ''; grown: number; wet: boolean }
export interface Wish { who: Who; item: Item; n: number; pay: number; done: boolean }
export interface Save {
  v: 1; seed: number; seen: number; date: string; begun: number; day: number; played: number; today: number; tide: number; low: boolean;
  coins: number; bag: Record<string, number>; beds: Bed[]; fruit: number[]; built: string[]; site: { id: WorkId; left: number } | null;
  drift: (Item | '')[]; shells: (Item | '')[]; wishes: Wish[]; hearts: Record<string, number>; told: string[]; book: Record<string, number>; greeted: string[];
  weather: Weather; whistled: boolean; deeds: number; taught: string[]; sold: Record<string, number>;
  /** Where the hero stood last. */
  at?: { x: number; z: number };
  /** What was bought to make the island nicer, and whether it is set up. */
  decor?: Partial<Record<DecorId, boolean>>;
}
export const DAY_MINUTES = 1440, TIDE_SECONDS = 480, MOST_AWAY = 1440;

export function fresh(now: number, seed: number): Save {
  return {
    v: 1, seed, seen: now, date: dateOf(now), begun: now, day: 1, played: 0, today: 0, tide: 0.5, low: true, coins: 20, bag: {}, beds: BEDS.map(() => ({ crop: '', grown: 0, wet: false })), fruit: FRUITS.map(() => 0),
    built: [], site: null, drift: DRIFT.map((_, i) => (['wood', 'wood', 'wood', 'stone', 'wood', '', '', 'wood', '', ''] as (Item | '')[])[i]), shells: SHELLS.map((_, i) => SHELL_IDS[i % 3]), wishes: [], hearts: {}, told: [], book: {}, greeted: [],
    weather: 'sun', whistled: false, deeds: 0, taught: [], sold: {},
  };
}
/** The day as the player sees it: it changes at four in the morning, so that a late evening stays one day. */
export function dateOf(now: number): string { const d = new Date(now - 4 * 3600e3); return `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`; }

export class Isle {
  s: Save;
  constructor(s: Save) { this.s = s; if (!s.wishes.length && this.has('pier')) this.ask(); }

  /** Every chance comes from the save, so that loading again changes nothing. */
  private chance(): number { let t = (this.s.seed = (this.s.seed + 0x6d2b79f5) | 0); t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  private pick<T>(list: readonly T[]): T { return list[Math.floor(this.chance() * list.length)]; }

  // ── time ──
  get season(): Season { return (Math.floor((this.s.day - 1) / SEASON_DAYS) % 4) as Season; }
  /** Height of the water. */
  private level(tide: number): number { return (LOW + HIGH) / 2 + ((HIGH - LOW) / 2) * Math.max(-1, Math.min(1, -1.35 * Math.cos((tide - 0.5) * 2 * Math.PI))); }
  get sea(): number { return this.level(this.s.tide); }
  /** Minutes of play until the sandbank is covered, or until it is dry again. */
  get turnsIn(): number { const low = this.isLow; let t = 0; while (t < 1 && this.level(this.s.tide + t) < -0.35 === low) t += 0.01; return Math.max(1, Math.round((t * TIDE_SECONDS) / 60)); }
  get isLow(): boolean { return this.sea < -0.35; }

  /** Lets the wall clock go on: minutes that passed since the last call, also with the game closed. */
  clock(now: number): { minutes: number; ripe: number; done: WorkId | null } {
    const s = this.s, minutes = Math.max(0, Math.min(MOST_AWAY, (now - s.seen) / 60e3));
    s.seen = now;
    let ripe = 0;
    s.beds.forEach((b, i) => { if (!b.crop) return; const was = this.ripe(i); b.grown += minutes; if (!was && this.ripe(i)) ripe++; });
    if (this.has('orchard')) s.fruit = s.fruit.map((f) => f + minutes);
    let done: WorkId | null = null;
    if (s.site && (s.site.left -= minutes) <= 0) { done = s.site.id; s.site = null; s.built.push(done); this.after(done); }
    return { minutes, ripe, done };
  }
  /** Seconds of play: moves the tide. True when the water has just turned and brought something. */
  play(dt: number): boolean {
    const s = this.s;
    s.played += dt; s.today += dt;
    s.tide = (s.tide + dt / TIDE_SECONDS) % 1;
    const low = this.isLow, turned = low && !s.low;
    s.low = low;
    if (turned) this.wash(4);
    return turned;
  }
  newDayDue(now: number): boolean { const s = this.s; return dateOf(now) !== s.date && Math.abs(now - s.begun) > 3 * 3600e3; }
  newDay(now: number): void {
    const s = this.s;
    s.day++; s.date = dateOf(now); s.begun = now; s.today = 0; s.whistled = false; s.deeds = 0; s.greeted = []; s.sold = {};
    const roll = this.chance(), table: [Weather, number][] = [
      [['sun', 0.4], ['cloud', 0.2], ['rain', 0.2], ['wind', 0.1], ['fog', 0.1]], [['sun', 0.55], ['cloud', 0.15], ['rain', 0.15], ['wind', 0.1], ['fog', 0.05]],
      [['sun', 0.35], ['cloud', 0.2], ['rain', 0.15], ['wind', 0.2], ['fog', 0.1]], [['sun', 0.3], ['cloud', 0.2], ['snow', 0.35], ['wind', 0.05], ['fog', 0.1]],
    ][this.season] as [Weather, number][];
    let at = 0;
    s.weather = table.find(([, p]) => (at += p) > roll)?.[0] ?? 'sun';
    if (s.weather === 'rain' || s.weather === 'snow' || this.has('pump')) for (const b of s.beds) b.wet = true;
    // A visit begins shortly before low water, with something on the beach.
    s.tide = 0.93; s.low = false;
    this.wash(6);
    this.ask();
  }
  /** The tide lays things on the beach and sets the shells anew. */
  private wash(n: number): void {
    const s = this.s, need = this.missing();
    for (let k = 0; k < n; k++) {
      const free = s.drift.map((d, i) => (d ? -1 : i)).filter((i) => i >= 0);
      if (!free.length) break;
      const i = this.pick(free), r = this.chance(), curios = CURIOS.filter((c) => !s.book[c] && !s.drift.includes(c));
      // The sea is kind: half of what comes is something the next repair needs.
      s.drift[i] = curios.length && s.day > 1 && r < 0.07 ? this.pick(curios) : need.length && r < 0.55 ? this.pick(need) : this.pick(['wood', 'wood', 'wood', 'stone', 'stone', 'rope', 'rope', 'glass'] as Stuff[]);
    }
    s.shells = s.shells.map((h) => h || this.pick(SHELL_IDS));
  }

  // ── bag ──
  count(i: string): number { return this.s.bag[i] ?? 0; }
  gain(i: Item, n = 1): void { const s = this.s; s.bag[i] = this.count(i) + n; s.book[i] = (s.book[i] ?? 0) + n; }
  private take(i: string, n: number): void { const left = this.count(i) - n; if (left > 0) this.s.bag[i] = left; else delete this.s.bag[i]; }
  /** Price of the next one. After six of a kind on one day the buyer has enough and pays half. */
  worth(i: string, ahead = 0): number { return Math.max(1, Math.round(PRICE[i] * (this.has('stall') ? 1.25 : 1) * ((this.s.sold[i] ?? 0) + ahead >= 6 ? 0.5 : 1))); }
  sell(i: string, n: number): number {
    n = Math.min(n, this.count(i));
    let got = 0;
    for (let k = 0; k < n; k++) { got += this.worth(i); this.s.sold[i] = (this.s.sold[i] ?? 0) + 1; }
    this.take(i, n); this.s.coins += got;
    return got;
  }
  /** Building stuff can be bought, for people who do not like searching the beach. */
  buyPrice(i: Stuff): number { return PRICE[i] * 3; }
  buy(i: Stuff): boolean { if (this.s.coins < this.buyPrice(i)) return false; this.s.coins -= this.buyPrice(i); this.gain(i); return true; }

  // ── garden ──
  bedOpen(i: number): boolean { return i < 4 || (i < 12 ? this.has('beds') : this.has('glass')); }
  crops(i: number): CropId[] { return (Object.keys(CROPS) as CropId[]).filter((c) => i >= 12 || (CROPS[c].seasons as Season[]).includes(this.season)); }
  ripe(i: number): boolean { const b = this.s.beds[i]; return !!b.crop && b.grown >= CROPS[b.crop].minutes; }
  growth(i: number): number { const b = this.s.beds[i]; return b.crop ? Math.min(1, b.grown / CROPS[b.crop].minutes) : 0; }
  plant(i: number, c: CropId): boolean {
    const s = this.s, b = s.beds[i];
    if (!this.bedOpen(i) || b.crop || s.coins < CROPS[c].seed || !this.crops(i).includes(c)) return false;
    s.coins -= CROPS[c].seed;
    b.crop = c; b.grown = 0; b.wet = s.weather === 'rain' || s.weather === 'snow' || this.has('pump');
    return true;
  }
  /** Water makes one more of it; it is never needed. */
  water(i: number): boolean { const b = this.s.beds[i]; if (!b.crop || b.wet || this.ripe(i)) return false; b.wet = true; return true; }
  harvest(i: number): { item: CropId; n: number } | null {
    const b = this.s.beds[i];
    if (!this.ripe(i)) return null;
    const item = b.crop as CropId, n = CROPS[item].yields + (b.wet ? 1 : 0);
    this.gain(item, n); this.s.beds[i] = { crop: '', grown: 0, wet: false }; this.deed();
    return { item, n };
  }
  fruitReady(i: number): boolean { return this.has('orchard') && this.s.fruit[i] >= 600; }
  pluck(i: number): number { if (!this.fruitReady(i)) return 0; this.s.fruit[i] = 0; this.gain('orange', 2); this.deed(); return 2; }

  // ── shore ──
  pickDrift(i: number): Item | '' { const d = this.s.drift[i]; if (d) { this.s.drift[i] = ''; this.gain(d); } return d; }
  pickShell(i: number): Item | '' { const d = this.s.shells[i]; if (d) { this.s.shells[i] = ''; this.gain(d); } return d; }
  /** What bites here now, each with its share. */
  fishAt(w: WaterId): { id: FishId; weight: number }[] {
    return FISH_IDS.filter((f) => { const q = FISH[f] as Fish; return q.at.includes(w) && q.seasons.includes(this.season) && (!q.weather || q.weather.includes(this.s.weather)); })
      .map((id) => { const q = FISH[id]; return { id, weight: q.weight * (q.tide === 0 ? 1 : q.tide === (this.sea > -0.2 ? 1 : -1) ? 1.5 : 0.25) }; });
  }
  bite(w: WaterId): FishId { const list = this.fishAt(w); let r = this.chance() * list.reduce((a, f) => a + f.weight, 0); return (list.find((f) => (r -= f.weight) <= 0) ?? list[0]).id; }
  caught(f: FishId): boolean { const first = !this.s.book[f]; this.gain(f); this.deed(); return first; }

  // ── repairs ──
  has(id: string): boolean { return id.startsWith('x-') ? !!this.s.decor?.[id.slice(2) as DecorId] : this.s.built.includes(id); }
  owns(id: DecorId): boolean { return this.s.decor?.[id] !== undefined; }
  /** Buys it; what is there already is put away or set up again. Returns whether it stands now. */
  adorn(id: DecorId): boolean {
    const s = this.s, d = (s.decor ??= {});
    if (!this.owns(id)) { if (s.coins < DECOR_COST[id]) return false; s.coins -= DECOR_COST[id]; d[id] = true; this.deed(); } else d[id] = !d[id];
    return !!d[id];
  }
  /** What can be ordered or worked for now. */
  open(): WorkId[] {
    const s = this.s;
    return WORK_IDS.filter((id) => { const w = WORKS[id]; return !this.has(id) && s.site?.id !== id && s.day >= w.day && (w.after ?? []).every((a) => this.has(a)) && (!w.scene || s.told.includes(w.scene)); });
  }
  /** Stuff that is still lacking for the repairs that are open. */
  missing(): Stuff[] { return STUFF.filter((m) => this.open().some((id) => (WORKS[id].cost[m] ?? 0) > this.count(m))); }
  canBuild(id: WorkId): boolean { const w = WORKS[id]; return !this.s.site && this.open().includes(id) && this.s.coins >= w.coins && STUFF.every((m) => this.count(m) >= (w.cost[m] ?? 0)); }
  build(id: WorkId): boolean {
    if (!this.canBuild(id)) return false;
    const w = WORKS[id], s = this.s;
    for (const m of STUFF) this.take(m, w.cost[m] ?? 0);
    s.coins -= w.coins; this.deed();
    if (w.minutes) s.site = { id, left: w.minutes }; else { s.built.push(id); this.after(id); }
    return true;
  }
  private after(id: WorkId): void { if (id === 'pier' && !this.s.wishes.length) this.ask(); if (id === 'orchard') this.s.fruit = this.s.fruit.map(() => 300); }

  // ── people ──
  heart(w: Who): number { return this.s.hearts[w] ?? 0; }
  told(id: string): boolean { return this.s.told.includes(id); }
  /** Who is on the island today. */
  here(w: Who): boolean {
    const d = this.s.day;
    switch (w) {
      case 'oto': return true;
      case 'bibi': case 'maro': return this.has('pier');
      case 'teo': return this.has('pier') && d >= 2;
      case 'ines': return this.has('pier') && d >= 3;
      case 'rui': return this.has('stall') && d >= 4;
      case 'pell': return this.has('guest') && d >= 5;
      case 'lune': return this.has('guest') && d >= 8;
    }
  }
  /** The next piece of somebody's story, when its time has come. */
  scene(w: Who): Scene | null {
    const next = SCENES.find((c) => c.who === w && !this.told(c.id));
    if (!next || !this.here(w)) return null;
    const n = next.need;
    const ok = this.s.day >= (n.day ?? 0) && this.heart(w) >= (n.heart ?? 0) && (n.built ?? []).every((b) => this.has(b)) && (n.told ?? []).every((t) => this.told(t)) && (!n.low || this.isLow) && Object.entries(n.bag ?? {}).every(([i, k]) => this.count(i) >= (k as number));
    return ok ? next : null;
  }
  tell(c: Scene): void {
    if (this.told(c.id)) return;
    this.s.told.push(c.id); this.deed();
    for (const [i, k] of Object.entries(c.need.bag ?? {})) this.take(i, k as number);
    for (const [i, k] of Object.entries(c.gift ?? {})) if (i === 'coins') this.s.coins += k as number; else this.gain(i as Item, k as number);
    this.s.hearts[c.who] = this.heart(c.who) + 1;
  }
  /** A first word every day makes friends too. */
  greet(w: Who): boolean { if (this.s.greeted.includes(w)) return false; this.s.greeted.push(w); this.s.hearts[w] = this.heart(w) + 1; return true; }

  // ── wishes ──
  /** What can be had at all these days. */
  private within(i: Item): boolean {
    if (i in CROPS) return (CROPS[i as CropId].seasons as Season[]).includes(this.season) || this.has('glass');
    if (i in FISH) { const f = FISH[i as FishId] as Fish; return f.seasons.includes(this.season) && f.at.some((w) => w !== 'islet') && f.weight >= 4; }
    return i === 'orange' ? this.has('orchard') : true;
  }
  private ask(): void {
    const s = this.s, who = PEOPLE.filter((w) => this.here(w)), out: Wish[] = s.wishes.filter((w) => !w.done).slice(0, 1).filter((w) => this.within(w.item));
    while (out.length < 3) {
      const free = who.filter((w) => !out.some((o) => o.who === w)), w = this.pick(free.length ? free : who);
      const likes = LIKES[w].filter((i) => this.within(i) && !out.some((o) => o.item === i));
      const item = likes.length ? this.pick(likes) : s.day % 2 ? 'radish' : 'clam', price = PRICE[item];
      const n = price >= 30 ? 1 : price >= 14 ? 2 : 2 + Math.floor(this.chance() * 2);
      out.push({ who: w, item, n, pay: Math.round(price * n * (isFood(item) ? 2.2 : 3) + 8), done: false });
    }
    s.wishes = out;
  }
  canGive(i: number): boolean { const w = this.s.wishes[i]; return !!w && !w.done && this.count(w.item) >= w.n; }
  give(i: number): boolean {
    if (!this.canGive(i)) return false;
    const s = this.s, w = s.wishes[i];
    this.take(w.item, w.n); s.coins += w.pay; w.done = true; s.hearts[w.who] = this.heart(w.who) + 2; this.deed();
    return true;
  }

  // ── the evening ──
  private deed(): void { this.s.deeds++; }
  /** The ferry whistles in passing when the day has had its share: that is the moment to stop for today. */
  whistleDue(): boolean { const s = this.s; return !s.whistled && this.has('pier') && ((s.wishes.every((w) => w.done) && s.today > 240) || s.today > 600); }
  whistle(): number { this.s.whistled = true; return this.answers(); }
  /** How many voices answer the whistle by now: each friend who has understood adds one; 9 is the bell. */
  answers(): number { return this.told('bell') ? 9 : SCENES.filter((c) => c.answers && this.told(c.id)).length; }
}
