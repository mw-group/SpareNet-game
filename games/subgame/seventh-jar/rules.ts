// The morning as plain numbers: jars that rise, an oven that holds one loaf, an order that wants the best few.
// Nothing here knows about pictures; check-days.mjs plays whole weeks with it.

/** White flour, rye, whole grain, cold water. */
export type Kind = 'w' | 'r' | 'g' | 'c';
export type Place = 'table' | 'stove' | 'sill';
export type Weather = 'sun' | 'rain' | 'snow' | 'south';
export const KINDS: Kind[] = ['w', 'r', 'g', 'c'];
export const PRICE: Record<Kind, number> = { w: 2, r: 3, g: 4, c: 1 };

export const JARS = [
  { price: 0, born: 0 }, { price: 90, born: -12 }, { price: 180, born: 10 }, { price: 320, born: -6 }, { price: 500, born: 14 }, { price: 720, born: -15 }, { price: 0, born: 5 },
];
export const BRICKS = [{ price: 0, bake: 30 }, { price: 240, bake: 24 }, { price: 560, bake: 20 }];
export const OPEN = 300, CLOSE = 660;
/** The seventh jar takes one spoon before opening and one at each of these bells. */
export const BELLS = [420, 600];
export const LETTER: Record<Kind, number> = { g: 4, r: 2, w: 1, c: 1 };

export type Want = 'sour' | 'scent' | 'soft' | 'big';
export interface Chapter { best: number; need: number; gift: number; wants?: Partial<Record<Want, number>>; weather?: Weather; white?: number; early?: number }
export const CHAPTERS: Chapter[] = [
  { best: 2, need: 190, gift: 40 }, { best: 3, need: 310, gift: 50 }, { best: 4, need: 430, gift: 70 }, { best: 5, need: 560, gift: 90 },
  { best: 6, need: 680, gift: 120, wants: { scent: 1 } }, { best: 6, need: 730, gift: 140, wants: { soft: 1 }, weather: 'rain' },
  { best: 7, need: 870, gift: 170, wants: { sour: 1 }, white: 4 }, { best: 8, need: 1000, gift: 200, wants: { sour: 2 } },
  { best: 8, need: 1050, gift: 230, wants: { soft: 1 }, early: 3 }, { best: 9, need: 1160, gift: 260, wants: { sour: 1, soft: 1 }, weather: 'snow' },
  { best: 9, need: 1220, gift: 320, wants: { big: 2, sour: 2, scent: 2 } }, { best: 10, need: 1320, gift: 0 },
  // After the end: no order, the ten best loaves count.
  { best: 10, need: 0, gift: 0 },
];
/** Loaves asked for early must be out by this time. */
export const EARLY = 480;

export const count = (mem: Kind[]): Record<Kind, number> => { const n = { w: 0, r: 0, g: 0, c: 0 }; for (const k of mem) n[k]++; return n; };
const NEED: Record<Want, [Kind, number]> = { sour: ['r', 3], scent: ['g', 3], soft: ['c', 2], big: ['w', 4] };
export const is = (l: { no: number; mem: Kind[] }, w: Want): boolean => count(l.mem)[NEED[w][0]] >= NEED[w][1] || (l.no === 6 && (w === 'sour' || w === 'scent'));

/** What the last eight spoons make. The hardest one that fits is the one that comes out of the oven; -1 is a plain loaf. */
export const BREADS: Partial<Record<Kind, number>>[] = [
  { w: 4 }, { w: 6 }, { r: 4 }, { r: 6 }, { g: 4 }, { g: 6 }, { c: 4 }, { c: 6 }, { w: 4, r: 4 }, { w: 3, r: 3, g: 2 }, { w: 2, r: 2, g: 2, c: 2 }, { g: 4, c: 3 }, { r: 4, g: 4 }, { c: 4, r: 3 }, { r: 5, w: 3 }, { g: 4, r: 2, w: 1, c: 1 },
];
export function breadOf(mem: Kind[]): number {
  const n = count(mem); let best = -1, most = 0;
  BREADS.forEach((b, i) => { let sum = 0; for (const k of KINDS) { if (n[k] < (b[k] ?? 0)) return; sum += b[k] ?? 0; } if (sum >= most) { best = i; most = sum; } });
  return best;
}

export interface Jar { no: number; mem: Kind[]; own: number | null; place: Place; scent: number }
export const peakOf = (j: Jar): number => { const n = count(j.mem); return 150 - 9 * n.r + 7.5 * n.c + JARS[j.no].born; };
export const halfOf = (j: Jar, kind = false): number => (kind ? 14 : 8 + 3 * count(j.mem).c);
export const slowness = (p: Place, w: Weather): number => (p === 'stove' ? (w === 'snow' ? 0.7 : 0.8) : p === 'sill' ? 1.25 : 1) * (w === 'rain' ? 1.1 : w === 'snow' ? 1.15 : w === 'south' ? 0.9 : 1);

export interface Loaf { no: number; mem: Kind[]; /** Minutes before (−) or after (+) the flat top. */ miss: number; fire: number; score: number; coins: number; bread: number; out: number }
export type News = { what: 'flat' | 'fallen' | 'in' | 'out' | 'bell' | 'last' | 'close' | 'woke' | 'crack' | 'dust'; no?: number; loaf?: Loaf };

export interface Setup { chapter: number; weather: Weather; brick: number; jars: Jar[]; woken: Kind[] | null; first?: boolean }

export class Morning {
  time = OPEN; open = false; over = false;
  readonly jars: Jar[]; readonly bake: number; readonly weather: Weather; readonly chapter: Chapter; readonly no: number; readonly kind: boolean; readonly brick: number;
  oven: { loaf: Loaf; till: number; from: number } | null = null; next: Jar | null = null;
  loaves: Loaf[] = []; spent = 0; white: number;
  /** Spoons the seventh jar has taken so far; null before its letter has come, eight when it lives. */
  woken: Kind[] | null; spoon = 1;
  private told = new Map<number, number>(); private rung = 0; private lastRung = false;
  constructor(s: Setup) {
    this.no = s.chapter; this.chapter = CHAPTERS[s.chapter]; this.weather = s.weather; this.brick = s.brick; this.bake = BRICKS[s.brick].bake; this.jars = s.jars; this.kind = !!s.first; this.woken = s.woken; this.white = this.chapter?.white ?? 99;
    for (const j of this.jars) { j.own = null; if (s.first) j.own = 0.72 * peakOf(j); }
  }
  slow(j: Jar): number { return slowness(j.place, this.weather); }
  /** Minutes until the middle of the flat top, negative once it is past; null when nothing rises. */
  left(j: Jar): number | null { return j.own === null ? null : (peakOf(j) - j.own) * this.slow(j); }
  half(j: Jar): number { return halfOf(j, this.kind); }
  /** 0 just fed, 1 at the flat top, more than 1 sinking. */
  grown(j: Jar): number { if (j.own === null) return 0; const l = this.left(j)!, h = this.half(j), p = peakOf(j) * this.slow(j); return l > h ? 1 - (l - h) / Math.max(1, p - h) : l >= -h ? 1 : 1 + (-l - h) / 40; }
  lastEntry(): number { return CLOSE - this.bake; }
  room(p: Place): number { return p === 'table' ? 4 : p === 'sill' ? 2 : this.brick > 0 ? 2 : 1; }
  /** Why a spoon is refused, or null. A jar that is on its way up is left in peace. */
  refuse(j: Jar, k: Kind): 'rising' | 'white' | null { if (k === 'w' && this.white <= 0) return 'white'; const g = this.grown(j); return this.open && j.own !== null && g > 0.2 && g <= 1.3 ? 'rising' : null; }
  feed(j: Jar, k: Kind): boolean {
    if (this.over || this.refuse(j, k)) return false;
    // Before opening a second spoon takes the place of the first.
    if (!this.open && this.fed.has(j.no)) { const old = this.fed.get(j.no)!; this.spent -= PRICE[old.k]; if (old.k === 'w') this.white++; j.mem = [...old.mem]; }
    if (!this.open) this.fed.set(j.no, { k, mem: [...j.mem] });
    j.mem.push(k); if (j.mem.length > 8) j.mem.shift();
    j.own = 0; this.told.delete(j.no); this.spent += PRICE[k]; if (k === 'w') this.white--; if (this.next === j) this.next = null;
    return true;
  }
  private fed = new Map<number, { k: Kind; mem: Kind[] }>();
  /** A spoon for the dry jar. True when it was one the letter asks for. */
  wake(k: Kind): boolean {
    if (!this.woken || this.woken.length >= 8 || this.spoon < 1) return false;
    this.spoon = 0; this.spent += PRICE[k];
    if (count(this.woken)[k] >= LETTER[k]) return false;
    this.woken.push(k);
    if (this.woken.length === 8) this.jars.push({ no: 6, mem: [...this.woken], own: this.open ? 0 : 0, place: 'table', scent: 0 });
    return true;
  }
  move(j: Jar, p: Place): boolean { if (j.place === p || j.no === 6 || this.jars.filter((o) => o.place === p && o.no !== 6).length >= this.room(p)) return false; j.place = p; return true; }
  judge(j: Jar): Loaf {
    const l = this.left(j)!, h = this.half(j), miss = l > h ? -(l - h) : l < -h ? -l - h : 0, n = count(j.mem);
    let fire = 100 - 2 * Math.abs(miss); if (fire < 40) fire = 20;
    const score = Math.round(fire * (1 + 0.075 * n.w) * (1 + 0.09 * n.g) * (1 + 0.01 * j.scent));
    return { no: j.no, mem: [...j.mem], miss: Math.round(miss), fire, score, coins: Math.round(score * 0.11), bread: fire < 40 ? -1 : breadOf(j.mem), out: this.time + this.bake };
  }
  /** Into the oven, or first in line when it is taken. */
  put(j: Jar): 'in' | 'line' | 'off' | null {
    if (!this.open || this.over || j.own === null || this.time > this.lastEntry()) return null;
    if (this.oven) { if (this.next === j) { this.next = null; return 'off'; } this.next = j; return 'line'; }
    this.enter(j); return 'in';
  }
  private enter(j: Jar): void { this.oven = { loaf: this.judge(j), from: this.time, till: this.time + this.bake }; j.own = null; j.scent = 0; if (this.next === j) this.next = null; }
  tick(dt: number): News[] {
    const news: News[] = [];
    if (!this.open || this.over) return news;
    this.time += dt;
    for (const j of this.jars) {
      if (j.own === null) continue;
      j.own += dt / this.slow(j);
      const g = this.grown(j), t = this.told.get(j.no) ?? 0;
      if (t < 1 && g >= 1) { this.told.set(j.no, 1); news.push({ what: 'flat', no: j.no }); }
      if (t < 2 && g > 1.02) { this.told.set(j.no, 2); news.push({ what: 'fallen', no: j.no }); }
    }
    if (this.oven && this.time >= this.oven.till) { const loaf = this.oven.loaf; this.oven = null; this.loaves.push(loaf); news.push({ what: 'out', loaf }); }
    if (!this.oven && this.next) { const j = this.next; if (this.time <= this.lastEntry()) { this.enter(j); news.push({ what: 'in', no: j.no }); } else this.next = null; }
    if (this.rung < BELLS.length && this.time >= BELLS[this.rung]) { this.rung++; this.spoon = 1; news.push({ what: 'bell' }); }
    if (!this.lastRung && this.time >= this.lastEntry()) { this.lastRung = true; news.push({ what: 'last' }); }
    if (this.time >= CLOSE && !this.oven) { this.over = true; news.push({ what: 'close' }); }
    return news;
  }
  best(): Loaf[] { return [...this.loaves].sort((a, b) => b.score - a.score).slice(0, this.chapter.best); }
  total(): number { return this.best().reduce((s, l) => s + l.score, 0); }
  have(w: Want): number { return this.loaves.filter((l) => l.fire >= 40 && is(l, w)).length; }
  early(): number { return this.loaves.filter((l) => l.fire >= 40 && l.out <= EARLY + 0.5).length; }
  done(): boolean {
    const c = this.chapter;
    return this.total() >= c.need && (Object.keys(c.wants ?? {}) as Want[]).every((w) => this.have(w) >= c.wants![w]!) && this.early() >= (c.early ?? 0) && (this.no !== 11 || this.loaves.some((l) => l.no === 6 && l.fire >= 40));
  }
  earned(): number { return this.loaves.reduce((s, l) => s + l.coins, 0); }
}

/** Weather of a day: the chapter's own, else drawn from what the chapter knows. */
export function weatherOf(chapter: number, roll: number): Weather {
  const c = CHAPTERS[chapter]; if (c?.weather) return c.weather;
  const bag: Weather[] = ['sun', 'sun', 'sun']; if (chapter >= 5) bag.push('rain'); if (chapter >= 7) bag.push('south'); if (chapter >= 9) bag.push('snow');
  return bag[Math.min(bag.length - 1, Math.floor(roll * bag.length))];
}
