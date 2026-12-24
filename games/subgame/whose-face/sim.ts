// The whole game without a picture: who hates whom, who follows, who strikes. Metres and seconds, y grows up the hill.
// play.ts draws what stands here and plays what it reports in `news`; check.mjs lets players of three skills walk through it.
export type Clan = 'ox' | 'crow' | 'ape' | 'otter';
export type Face = Clan | 'oxape' | 'crowotter';
export const CLANS: readonly Clan[] = ['ox', 'crow', 'ape', 'otter'];
const HATE: Record<Clan, Clan> = { ox: 'crow', crow: 'ape', ape: 'otter', otter: 'ox' }, BACK: Record<Clan, Clan> = { ox: 'otter', crow: 'ox', ape: 'crow', otter: 'ape' };
/** Whom a clan cannot stand. After the end the ring runs the other way round. */
export const hated = (c: Clan, reverse: boolean): Clan => (reverse ? BACK : HATE)[c];
export const hater = (c: Clan, reverse: boolean): Clan => (reverse ? HATE : BACK)[c];
export const clansOf = (f: Face | null): Clan[] => (f === null ? [] : f === 'oxape' ? ['ox', 'ape'] : f === 'crowotter' ? ['crow', 'otter'] : [f]);

interface Kind { hp: number; hit: number; every: number; cones: number; speed: number; r: number; reach: number; wind: number }
export const KIND: Record<Clan, Kind> = {
  ox: { hp: 80, hit: 14, every: 3.2, cones: 7, speed: 4.5, r: 0.5, reach: 2.6, wind: 0.6 }, crow: { hp: 30, hit: 6, every: 1.7, cones: 4, speed: 4, r: 0.32, reach: 1.1, wind: 0.35 },
  ape: { hp: 45, hit: 8, every: 2.2, cones: 5, speed: 3.4, r: 0.38, reach: 5, wind: 0.5 }, otter: { hp: 55, hit: 8, every: 2.6, cones: 5, speed: 3.6, r: 0.4, reach: 3, wind: 0.45 },
};
export const ELDER: Record<Clan, Kind> = {
  ox: { ...KIND.ox, hp: 190, hit: 20, every: 3.4, cones: 18, r: 0.7 }, crow: { ...KIND.crow, hp: 80, hit: 9, every: 1.6, cones: 12, r: 0.45 },
  ape: { ...KIND.ape, hp: 110, hit: 12, cones: 14, r: 0.5 }, otter: { ...KIND.otter, hp: 130, hit: 12, cones: 14, r: 0.55 },
};
export type Boss = 'bull' | 'twoface' | 'nobody';
const BOSS: Record<Boss, Kind> = {
  bull: { hp: 520, hit: 24, every: 3, cones: 70, speed: 3.4, r: 0.95, reach: 7, wind: 0.85 }, twoface: { hp: 900, hit: 20, every: 2, cones: 130, speed: 2.8, r: 0.85, reach: 5, wind: 0.6 },
  nobody: { hp: 1150, hit: 16, every: 2.4, cones: 120, speed: 3.4, r: 0.6, reach: 1.7, wind: 0.6 },
};
export type Ground = 'slope' | 'yard' | 'orchard' | 'bridge' | 'pool' | 'market' | 'cliff' | 'stage' | 'ditch' | 'graves' | 'fog' | 'top';
type Few = Partial<Record<Clan, number>>;
export interface Stage { ground: Ground; mobs: Few; elders?: Few; boss?: Boss; k: number; limit: number; gives?: Face; need: number }
const S = (ground: Ground, mobs: Few, k: number, limit: number, o: Partial<Stage> = {}): Stage => ({ ground, mobs, k, limit, need: 8, ...o });
export const STAGES: readonly Stage[] = [
  S('slope', { ox: 4, crow: 8 }, 0.9, 2, { gives: 'ox' }), S('yard', { ox: 5, crow: 10 }, 0.95, 2, { gives: 'crow' }), S('orchard', { crow: 12, ape: 8 }, 1.35, 3, { gives: 'ape' }),
  S('bridge', { ox: 3, crow: 6 }, 1.35, 3, { boss: 'bull' }), S('pool', { otter: 12, ape: 9 }, 1.4, 3, { gives: 'otter' }), S('market', { ox: 6, otter: 9, crow: 8 }, 1.5, 4),
  S('cliff', { crow: 14, ape: 8 }, 1.55, 4, { elders: { crow: 3 } }), S('stage', { ape: 8, otter: 8 }, 1.4, 4, { boss: 'twoface', gives: 'oxape' }), S('ditch', { otter: 10, ox: 8 }, 1.8, 5, { elders: { otter: 3 } }),
  S('graves', { ox: 6, crow: 10, ape: 8, otter: 8 }, 1.7, 5, { elders: { ape: 2 } }), S('fog', { ox: 2, crow: 3, ape: 2 }, 1.05, 5, { elders: { ox: 4, crow: 5, ape: 4 } }), S('top', { ox: 4, otter: 5, ape: 5 }, 1.2, 6, { boss: 'nobody' }),
];
export const FACES: readonly Face[] = ['ox', 'crow', 'ape', 'otter', 'oxape', 'crowotter'];
/** Faces one owns after so many stages: each new one is picked up on the way or carved at the crossroads. */
export const ownedAt = (done: number): Face[] => [...(done >= 1 ? ['ox'] : []), ...(done >= 2 ? ['crow'] : []), ...(done >= 3 ? ['ape'] : []), ...(done >= 5 ? ['otter'] : []), ...(done >= 8 ? ['oxape', 'crowotter'] : [])] as Face[];
export const COST = { carve: [60, 100, 160, 230, 310, 400, 500], lacquer: [70, 130, 210, 310, 430], legs: [60, 100, 160, 230, 310, 400, 500] } as const;
export type Skill = keyof typeof COST;
export interface Skills { carve: number; lacquer: number; legs: number }

export const W = 14, H = 18, GATE = 1.6;
export interface Rock { x: number; y: number; r: number; pillar?: boolean; sluice?: boolean; broken?: boolean }
const RINGS: [number, number, number][][] = [
  [[-3.4, 6, 0.8], [3.2, 8.2, 0.9], [-1.6, 12.6, 0.8]], [[3.8, 5.6, 0.9], [-3.6, 9.4, 1], [2.2, 13, 0.8]], [[-4, 5, 0.9], [4.2, 6.4, 0.8], [0, 10.4, 1], [-3.8, 13.6, 0.8]],
];
export type State = 'roam' | 'chase' | 'wind' | 'dash' | 'stun' | 'sit' | 'march' | 'fight' | 'leave';
export interface Mob {
  id: number; clan: Clan; elder: boolean; boss: Boss | null; villager: boolean; x: number; y: number; vx: number; vy: number; hp: number; max: number; k: Kind; state: State; t: number; cool: number;
  /** Walks with the player. */ mine: boolean; foe: number; foeT: number; tx: number; ty: number; dx: number; dy: number; hitDone: boolean; free: boolean; mark: number; hurt: number; look: number; bumps: number; stolen: Face | 'own' | null; turnT: number; push: number; ang: number; joined: boolean; alarm: number;
}
export interface Shot { x: number; y: number; x0: number; y0: number; tx: number; ty: number; t: number; T: number; hit: number; from: number; good: boolean; mark: boolean }
export interface Puddle { x: number; y: number; r: number; t: number }
export interface Hands { x: number; y: number; one: boolean; two: boolean; act: boolean }
export type News =
  | { k: 'hit'; x: number; y: number; on: number; n: number } | { k: 'ouch'; n: number } | { k: 'home'; id: number; x: number; y: number; cones: number; clan: Clan } | { k: 'lost'; id: number; x: number; y: number } | { k: 'face'; f: Face | null } | { k: 'got'; f: Face } | { k: 'miss'; id: number }
  | { k: 'stuck' } | { k: 'come'; x: number; y: number; clan: Clan } | { k: 'act'; f: Face | null } | { k: 'wind'; id: number } | { k: 'swing' } | { k: 'throw' } | { k: 'open' } | { k: 'down' } | { k: 'steal'; f: Face | 'own' } | { k: 'back'; f: Face } | { k: 'bridge'; n: number } | { k: 'flood'; y: number } | { k: 'crowd'; n: number } | { k: 'turn'; id: number } | { k: 'join'; id: number };

const dist = (a: { x: number; y: number }, b: { x: number; y: number }): number => Math.hypot(a.x - b.x, a.y - b.y);

export class Sim {
  readonly stage: Stage; field = 0; mobs: Mob[] = []; shots: Shot[] = []; puddles: Puddle[] = []; rocks: Rock[] = []; news: News[] = []; time = 0;
  me = { x: 0, y: 1.6, vx: 0, vy: 0, hp: 130, max: 130, dir: 90, cool: 0, still: 0, slip: 0, hurt: 0 };
  face: Face | null = null; faces: (Face | null)[]; lost: boolean[] = [false, false]; deep = 0; stuck = 0; worn = 0; actCool = 0; actAll = 1;
  cones = 0; walked = 0; sent = 0; open = false; over: 'won' | 'down' | null = null; finale = false; flood = -1; private floodCool = 0; private waiting: Clan[] = []; private called = new Set<Clan>(); private id = 1; private left: Few[] = []; private elders: Few[] = [];
  readonly n: number; readonly skills: Skills; private rnd: () => number; readonly o: { reverse?: boolean; crowd?: number };
  constructor(n: number, faces: (Face | null)[], skills: Skills, rnd: () => number, o: { reverse?: boolean; crowd?: number } = {}) {
    this.n = n; this.skills = skills; this.rnd = rnd; this.o = o;
    this.stage = STAGES[n]; this.faces = [faces[0] ?? null, faces[1] ?? null]; this.me.max = this.me.hp = 130 + 16 * skills.legs;
    const share = [0.27, 0.33, 0.4], cut = (few: Few): Few[] => { const parts: Few[] = [{}, {}, {}]; for (const c of CLANS) { let rest = few[c] ?? 0; for (let i = 0; i < 3; i++) { const v = i === 2 ? rest : Math.min(rest, n === 0 && c === 'ox' ? 2 - i : Math.round((few[c] ?? 0) * share[i])); parts[i][c] = v; rest -= v; } } return parts; };
    this.left = cut(this.stage.mobs); this.elders = cut(this.stage.elders ?? {}); this.enter();
  }
  get rev(): boolean { return !!this.o.reverse; }
  /** How much harder the followers hit, and how much faster. */
  get strength(): number { return (1 + 0.15 * this.skills.carve) * (0.7 + 0.05 * this.skills.lacquer); }
  get swift(): number { return 1 + 0.05 * this.skills.lacquer; }
  get speed(): number { return 4.2 * (1 + 0.02 * this.skills.legs); }
  get limit(): number { return this.finale ? 99 : this.stage.limit; }
  get mine(): Mob[] { return this.mobs.filter((m) => m.mine); }
  /** Those who are after the player as he looks now. */
  hostile(m: Mob): boolean {
    if (m.villager || m.state === 'leave') return false;
    if (m.boss === 'nobody') return true;
    if (this.finale) return true;
    const thief = this.mobs.find((q) => q.boss === 'nobody');
    if (thief?.stolen && thief.stolen !== 'own' && clansOf(thief.stolen).includes(m.clan)) return true;
    if (!this.face) return true;
    const f = clansOf(this.face);
    if (f.includes(m.clan)) return false;
    return f.includes(hated(m.clan, this.rev));
  }
  kin(m: Mob): boolean { return m.villager || (!!this.face && !this.finale && !m.boss && !this.hostile(m) && clansOf(this.face).includes(m.clan)); }

  // Setting up a clearing.
  private enter(): void {
    const keep = this.mobs.filter((m) => m.mine); this.mobs = keep; this.shots = []; this.puddles = []; this.open = false; this.called.clear(); this.waiting = []; this.flood = -1;
    this.me.x = 0; this.me.y = 1.4; keep.forEach((m, i) => { m.x = ((i % 3) - 1) * 1.1; m.y = 0.5 - Math.floor(i / 3) * 0.6; m.hp = Math.min(m.max, m.hp + m.max * 0.25); m.state = 'march'; m.foe = 0; });
    const g = this.stage.ground, last = this.field === 2;
    this.rocks = g === 'bridge' && last ? [-1, 1].flatMap((s) => [{ x: s * 3.4, y: 6.4, r: 0.55, pillar: true }, { x: s * 3.4, y: 12, r: 0.55, pillar: true }]) : g === 'pool' ? [{ x: -4.4, y: 4.4, r: 0.8 }, { x: 4.6, y: 14, r: 0.9 }] : RINGS[(this.n + this.field) % 3].map(([x, y, r]) => ({ x: (this.n % 2 ? -1 : 1) * x, y, r }));
    if (g === 'ditch') this.rocks = [{ x: -4.6, y: 9, r: 0.7, sluice: true }, { x: 4.4, y: 4.6, r: 0.8 }, { x: 3.4, y: 13.6, r: 0.9 }];
    if (g === 'pool') this.puddles.push({ x: 0, y: 9.4, r: 3.6, t: 1e9 });
    const few = this.left[this.field], old = this.elders[this.field];
    for (const c of CLANS) {
      const cx = (this.rnd() - 0.5) * 8, cy = 6.5 + this.rnd() * 8;
      for (let i = 0; i < (old[c] ?? 0); i++) this.add(c, cx, cy, true);
      for (let i = 0; i < (few[c] ?? 0); i++) if (this.mobs.length - keep.length < 14) this.add(c, cx, cy); else this.waiting.push(c);
    }
    if (last && this.stage.boss) { const b = this.add(this.stage.boss === 'twoface' ? 'ape' : 'ox', 0, 13, false, this.stage.boss); if (b.boss === 'nobody') this.steal(b); }
  }
  add(clan: Clan, x: number, y: number, elder = false, boss: Boss | null = null, villager = false): Mob {
    const k = boss ? BOSS[boss] : elder ? ELDER[clan] : KIND[clan], a = this.rnd() * 7, d = boss ? 0 : 0.5 + this.rnd() * 2, hp = Math.round(k.hp * (boss ? (this.o.reverse ? 1.15 : 1) : villager ? 1.2 : this.stage.k));
    const m: Mob = { id: this.id++, clan, elder, boss, villager, x: Math.max(-6.2, Math.min(6.2, x + Math.cos(a) * d)), y: Math.max(3.5, Math.min(H - 1, y + Math.sin(a) * d)), vx: 0, vy: 0, hp, max: hp, k, state: 'roam', t: this.rnd() * 2, cool: 0.6 + this.rnd() * k.every * 0.6, mine: false, foe: 0, foeT: 0, tx: x, ty: y, dx: 0, dy: 1, hitDone: false, free: false, mark: 0, hurt: 0, look: 1, bumps: 0, stolen: null, turnT: 7, push: 0, ang: a, joined: false, alarm: 0.4 + this.rnd() * 0.5 };
    if (villager) { m.x = x; m.y = y; m.mine = true; }
    this.mobs.push(m); return m;
  }
  /** The one without a face takes a whole face if there is one: a half one does not fit. */
  private steal(b: Mob): void { let i = this.faces.findIndex((f, k) => f && !this.lost[k] && clansOf(f).length === 1); if (i < 0) i = this.faces.findIndex((f, k) => f && !this.lost[k]); if (i < 0) return; const f = this.faces[i]!; this.lost[i] = true; b.stolen = f; b.clan = clansOf(f)[0]; if (this.face === f) this.wear(null); this.news.push({ k: 'steal', f }); }

  // Faces.
  private press(i: number): void {
    const f = this.faces[i];
    if (!f || this.lost[i] || this.stuck > 0 || this.finale) return;
    this.wear(this.face === f ? null : f);
  }
  private wear(f: Face | null): void {
    // Whoever was just about to strike and now sees family strikes into the air.
    const were = this.mobs.filter((m) => m.state === 'wind' && m.t < 0.32 && m.foe === 0 && this.hostile(m));
    if (f && this.face) this.deep *= 0.5;
    this.face = f; this.worn = 0; this.news.push({ k: 'face', f });
    for (const m of were) if (!this.hostile(m)) { m.state = 'stun'; m.t = 2; this.news.push({ k: 'miss', id: m.id }); }
    for (const m of this.mobs) if (!m.villager) { m.joined = false; if (m.mine) { m.mine = false; m.state = 'roam'; m.foe = 0; m.alarm = 0.35; } else if (m.state === 'chase' || m.state === 'sit') m.state = 'roam'; }
    this.gather();
  }
  /** Fills the places beside the player; the others of that clan sit down and watch. */
  private gather(): void {
    if (!this.face) return;
    let n = this.mobs.filter((m) => m.mine && !m.elder).length;
    const kin = this.mobs.filter((m) => this.kin(m) && !m.mine && !m.elder && m.state !== 'stun' && m.state !== 'leave').sort((a, b) => dist(a, this.me) - dist(b, this.me));
    for (const m of kin) if (n < this.limit) { m.mine = true; m.state = 'march'; m.foe = 0; n++; this.news.push({ k: 'join', id: m.id }); } else { m.state = 'sit'; m.foe = 0; }
  }
  private act(): void {
    const f = this.finale ? null : this.face, { me } = this;
    if (!f) {
      if (me.cool > 0) return;
      me.cool = 1; this.news.push({ k: 'swing' });
      const near = this.mobs.filter((m) => !m.mine && m.state !== 'leave' && dist(m, me) < 1.8 + m.k.r).sort((a, b) => dist(a, me) - dist(b, me));
      if (near[0]) { const a = Math.atan2(near[0].y - me.y, near[0].x - me.x); me.dir = (a * 180) / Math.PI; for (const m of near) { const d = Math.abs(((Math.atan2(m.y - me.y, m.x - me.x) - a + Math.PI * 3) % (Math.PI * 2)) - Math.PI); if (d < 0.7) this.hurt(m, 20, 0, true); } }
      return;
    }
    if (this.actCool > 0) return;
    // A half face does what its own friend nearest to the hand does.
    const c = clansOf(f), clan = c.length > 1 ? (this.mine.filter((m) => m.clan === c[0]).length >= this.mine.filter((m) => m.clan === c[1]).length ? c[0] : c[1]) : c[0];
    this.news.push({ k: 'act', f: clan });
    for (const m of this.mobs) if (m.elder && !m.joined && this.kin(m) && dist(m, me) < 5) { m.joined = m.mine = true; m.state = 'march'; this.news.push({ k: 'join', id: m.id }); }
    if (clan === 'ox') { this.actCool = this.actAll = 5; for (const m of this.mine) { const r = this.rival(m, 6.5); if (r) { m.state = 'dash'; m.t = 0.75; m.foe = r.id; m.hitDone = false; const d = dist(r, m) || 1; m.dx = (r.x - m.x) / d; m.dy = (r.y - m.y) / d; } } }
    else if (clan === 'crow') { this.actCool = this.actAll = 4; const foes = this.mobs.filter((m) => !m.mine && !this.kin(m) && m.state !== 'leave').sort((a, b) => dist(b, me) - dist(a, me)); if (foes[0]) for (const m of this.mine) { m.foe = foes[0].id; m.foeT = 3.5; m.state = 'fight'; } }
    else if (clan === 'ape') {
      this.actCool = this.actAll = 3; const foes = this.mobs.filter((m) => !m.mine && !this.kin(m) && m.state !== 'leave' && dist(m, me) < 8).sort((a, b) => dist(a, me) - dist(b, me)), g = foes[0];
      const a = (me.dir * Math.PI) / 180, x = g ? g.x : me.x + Math.cos(a) * 5, y = g ? g.y : me.y + Math.sin(a) * 5; this.shots.push({ x: me.x, y: me.y, x0: me.x, y0: me.y, tx: x, ty: y, t: 0, T: 0.45, hit: 6, from: 0, good: true, mark: true }); this.news.push({ k: 'throw' });
    } else { this.actCool = this.actAll = 4; for (const m of this.mobs) if (!m.mine && !this.kin(m) && dist(m, me) < 3 + m.k.r && m.state !== 'leave') { m.state = 'stun'; m.t = m.boss ? 0.8 : 1.5; m.hurt = 0.2; } this.puddles.push({ x: me.x, y: me.y, r: 2.6, t: 3 }); }
  }

  // Blows.
  /** `by` is the id of who struck, 0 for the player. */
  hurt(m: Mob, n: number, by: number, own = false): void {
    if (m.hp <= 0 || m.state === 'leave') return;
    if (m.boss === 'bull' && m.state === 'stun') n *= 2;
    m.hp -= n; m.hurt = 0.18; this.news.push({ k: 'hit', x: m.x, y: m.y, on: m.id, n: Math.round(n) });
    if (own && m.elder && m.stolen) { const i = this.faces.indexOf(m.stolen as Face); if (i >= 0) this.lost[i] = false; this.news.push({ k: 'back', f: m.stolen as Face }); m.stolen = null; }
    if (by && !m.mine) { m.foe = by; m.foeT = 2.6; } else if (own && !m.mine) { m.foe = 0; m.foeT = 0; }
    if (m.boss === 'nobody' && !this.finale && m.hp < m.max * 0.3) this.last(m);
    if (m.hp > 0) return;
    m.hp = 0;
    if (m.stolen && m.elder) { const i = this.faces.indexOf(m.stolen as Face); if (i >= 0) this.lost[i] = false; m.stolen = null; }
    const was = m.mine; m.mine = false; m.state = 'leave'; m.t = 3; m.vx = m.vy = 0;
    if (was) { this.news.push({ k: 'lost', id: m.id, x: m.x, y: m.y }); this.gather(); return; }
    if (!m.free) { this.cones += m.k.cones; this.sent++; }
    this.news.push({ k: 'home', id: m.id, x: m.x, y: m.y, cones: m.free ? 0 : m.k.cones, clan: m.clan });
    const g = this.stage.gives; if (g && !this.faces.includes(g) && clansOf(g).length === 1 && g === m.clan && !this.faces.every(Boolean)) { this.faces[this.faces[0] ? 1 : 0] = g; this.news.push({ k: 'got', f: g }); }
    if (m.boss) for (const q of this.mobs) if (!q.mine && q !== m && q.hp > 0 && (m.boss === 'nobody')) { q.hp = 0; q.state = 'leave'; q.t = 3; this.cones += q.k.cones; this.sent++; this.news.push({ k: 'home', id: q.id, x: q.x, y: q.y, cones: q.k.cones, clan: q.clan }); }
  }
  /** He takes the face underneath the faces; and those who were helped come up the hill. */
  private last(b: Mob): void {
    this.stuck = 0; this.face = null; this.deep = 0; this.finale = true; b.stolen = 'own'; this.lost = [true, true]; this.news.push({ k: 'steal', f: 'own' }); b.state = 'stun'; b.t = 3;
    for (const m of this.mobs) if (!m.boss && m.mine) { m.mine = false; m.state = 'roam'; }
    const n = Math.max(6, Math.min(12, this.o.crowd ?? 6)); for (let i = 0; i < n; i++) { const m = this.add(CLANS[i % 4], ((i % 6) - 2.5) * 1.3, 0.4 + Math.floor(i / 6) * 0.7, false, null, true); m.state = 'march'; }
    this.me.hp = Math.max(this.me.hp, this.me.max * 0.6); this.news.push({ k: 'crowd', n });
  }
  private ouch(n: number): void {
    if (this.over) return;
    this.me.hp -= n; this.me.hurt = 0.35; this.news.push({ k: 'ouch', n: Math.round(n) });
    if (this.me.hp <= 0) { this.me.hp = 0; this.over = 'down'; this.news.push({ k: 'down' }); }
  }
  /** Whom one of the player's own would go for within that distance. */
  private rival(m: Mob, far: number): Mob | null {
    let best: Mob | null = null, d0 = 1e9;
    for (const q of this.mobs) {
      if (q.mine || q.state === 'leave' || this.kin(q)) continue;
      const wants = m.villager || q.mark > 0 || q.boss !== null || this.hostile(q) || hated(m.clan, this.rev) === q.clan;
      if (!wants) continue;
      const d = Math.min(dist(q, m), dist(q, this.me) + 1) - (q.mark > 0 ? 4 : 0) - (hated(m.clan, this.rev) === q.clan ? 0.8 : 0);
      if (d < d0 && (dist(q, m) < far || q.mark > 0)) { d0 = d; best = q; }
    }
    return best;
  }
  private bring(c: Clan, n: number): void {
    for (let i = 0; i < n; i++) { const side = this.rnd() < 0.5 ? -1 : 1, m = this.add(c, side * 6.6, Math.max(3.6, Math.min(H - 2, this.me.y + (this.rnd() - 0.3) * 6))); m.free = true; m.alarm = 0; this.news.push({ k: 'come', x: m.x, y: m.y, clan: c }); }
  }

  step(dt: number, h: Hands): void {
    this.news = [];
    if (this.over) return;
    this.time += dt;
    const { me } = this;
    if (h.one) this.press(0); if (h.two) this.press(1);
    // Walking; on wet ground one keeps on sliding.
    const len = Math.hypot(h.x, h.y), sp = this.speed, wet = this.puddles.some((p) => p.t < 1e8 && Math.hypot(p.x - me.x, p.y - me.y) < p.r) && !clansOf(this.face).includes('otter'), pool = this.puddles.some((p) => p.t > 1e8 && Math.hypot(p.x - me.x, p.y - me.y) < p.r);
    const vx = len > 0.15 ? (h.x / Math.max(1, len)) * sp * (pool ? 0.75 : 1) : 0, vy = len > 0.15 ? (h.y / Math.max(1, len)) * sp * (pool ? 0.75 : 1) : 0, ease = Math.min(1, dt * (wet ? 2 : 14));
    me.vx += (vx - me.vx) * ease; me.vy += (vy - me.vy) * ease; me.x += me.vx * dt; me.y += me.vy * dt;
    if (len > 0.15) { me.dir = (Math.atan2(h.y, h.x) * 180) / Math.PI; me.still = 0; } else me.still += dt;
    me.cool -= dt; me.hurt -= dt; this.actCool -= dt; this.block(me, 0.34);
    if (h.act) this.act();
    // The part that sticks.
    if (this.stuck > 0) { this.stuck -= dt; if (this.stuck <= 0) { this.deep = 40; this.wear(null); } }
    else if (this.face) { this.deep += 8 * Math.pow(0.9, this.skills.lacquer) * (clansOf(this.face).length > 1 ? 2 : 1) * dt; if (this.deep >= 100) { this.deep = 100; this.stuck = 6; this.news.push({ k: 'stuck' }); for (const c of clansOf(this.face)) this.bring(hater(c, this.rev), clansOf(this.face).length > 1 ? 1 : 2); } }
    else this.deep = Math.max(0, this.deep - 15 * dt);
    // No face is worn for nothing: after five quiet seconds two who hate it come running from the edge.
    if (this.face && !this.open) {
      if (this.mobs.some((m) => m.state !== 'leave' && !m.boss && this.hostile(m)) || this.mobs.every((m) => m.mine || m.state === 'leave' || this.kin(m))) this.worn = 0;
      else if ((this.worn += dt) > 5) { this.worn = 0; for (const c of clansOf(this.face)) { const e = hater(c, this.rev); if (!clansOf(this.face).includes(e) && !this.called.has(e)) { this.called.add(e); this.bring(e, 2); } } }
    }
    for (const p of this.puddles) p.t -= dt; this.puddles = this.puddles.filter((p) => p.t > 0);
    for (const m of this.mobs) this.mob(m, dt);
    this.mobs = this.mobs.filter((m) => m.state !== 'leave' || m.t > 0);
    this.fly(dt); this.water(dt);
    if (this.waiting.length && this.mobs.filter((m) => !m.mine && m.state !== 'leave').length < 10) { const c = this.waiting.shift()!, m = this.add(c, (this.rnd() - 0.5) * 9, H - 1.5); m.alarm = 0; }
    // The gate.
    if (!this.open && !this.waiting.length && this.mobs.every((m) => m.mine || m.state === 'leave' || (this.kin(m) && !m.boss))) { this.open = true; this.deep = 0; this.stuck = 0; this.news.push({ k: 'open' }); }
    if (this.open && me.y > H - 0.7 && Math.abs(me.x) < GATE) {
      if (this.field === 2) { this.over = 'won'; const n = this.mine; this.walked = n.length; for (const m of n) if (!m.villager) this.cones += m.k.cones * 2; return; }
      // Those who only watched go home from here, and say thank you.
      for (const m of this.mobs) if (!m.mine && this.kin(m) && !m.free) { this.cones += m.k.cones; this.sent++; }
      this.field++; me.hp = Math.min(me.max, me.hp + me.max * 0.25); this.enter();
    }
  }
  private block(a: { x: number; y: number }, r: number): boolean {
    let hit = false;
    for (const k of this.rocks) { if (k.broken) continue; const d = Math.hypot(a.x - k.x, a.y - k.y), min = r + k.r; if (d < min && d > 0.001) { a.x = k.x + ((a.x - k.x) / d) * min; a.y = k.y + ((a.y - k.y) / d) * min; hit = true; } }
    a.x = Math.max(-W / 2 + r, Math.min(W / 2 - r, a.x)); a.y = Math.max(0.3, Math.min(this.open && Math.abs(a.x) < GATE ? H + 1 : H - 0.8, a.y));
    return hit;
  }
  private go(m: Mob, x: number, y: number, speed: number, dt: number): void {
    const d = Math.hypot(x - m.x, y - m.y);
    if (d < 0.08) return;
    let ax = (x - m.x) / d, ay = (y - m.y) / d;
    // Walk round what is in the way, and do not stand in each other.
    for (const k of this.rocks) { if (k.broken) continue; const ex = m.x - k.x, ey = m.y - k.y, e = Math.hypot(ex, ey), far = k.r + m.k.r + 0.55; if (e < far && ax * ex + ay * ey < 0) { const s = Math.sign(ax * -ey + ay * ex) || 1; ax += (-ey / e) * s * 1.5 + (ex / e) * 0.5; ay += (ex / e) * s * 1.5 + (ey / e) * 0.5; } }
    for (const q of this.mobs) { if (q === m || q.state === 'leave') continue; const ex = m.x - q.x, ey = m.y - q.y, e = Math.hypot(ex, ey), far = m.k.r + q.k.r + 0.12; if (e < far && e > 0.01) { ax += (ex / e) * (far - e) * 3; ay += (ey / e) * (far - e) * 3; } }
    const l = Math.hypot(ax, ay) || 1, s = Math.min(speed, d / dt); m.x += (ax / l) * s * dt; m.y += (ay / l) * s * dt; if (Math.abs(ax) > 0.25) m.look = Math.sign(ax); m.vx = ax * s;
  }
  private mob(m: Mob, dt: number): void {
    const { me } = this; m.hurt -= dt; m.cool -= dt * (m.mine ? this.swift : 1); m.mark -= dt; m.foeT -= dt; m.alarm -= dt; m.vx = 0;
    if (m.state === 'leave') { m.t -= dt; if (m.t < 2.3) m.y -= dt * 2.2; return; }
    if (m.state === 'stun') { m.t -= dt; if (m.t <= 0) { m.state = 'roam'; m.cool = Math.max(m.cool, 0.4); } return; }
    if (m.boss === 'twoface') { m.turnT -= dt; if (m.turnT <= 0) { m.turnT = 7; m.clan = m.clan === 'ape' ? 'otter' : 'ape'; m.state = 'roam'; this.news.push({ k: 'turn', id: m.id }); } }
    if (m.state === 'dash') {
      m.t -= dt; const v = m.boss ? 10 : m.clan === 'ox' ? 9 : 8; m.x += m.dx * v * dt; m.y += m.dy * v * dt; if (Math.abs(m.dx) > 0.2) m.look = Math.sign(m.dx);
      this.touch(m);
      const x = m.x, y = m.y; for (const k of this.rocks) if (!k.broken && Math.hypot(x - k.x, y - k.y) < k.r + m.k.r + 0.05) { this.bump(m, k); break; }
      this.block(m, m.k.r); if (m.state === 'dash' && m.t <= 0) { m.state = 'roam'; m.cool = m.k.every; }
      return;
    }
    if (m.state === 'wind') {
      m.t -= dt;
      if (m.t <= 0) this.strike(m);
      return;
    }
    if (m.mine) { this.friend(m, dt); this.block(m, m.k.r); return; }
    if (this.kin(m) && !m.boss) {
      // Family that found no place, or an elder that waits to be greeted.
      m.state = 'sit'; if (!m.elder && this.mine.filter((q) => !q.elder).length < this.limit) this.gather();
      return;
    }
    if (m.state === 'sit') m.state = 'roam';
    // The very first clearing lets a newcomer look around for a moment.
    const calm = this.stage === STAGES[0] && this.field === 0 && this.time < 6 && m.hp >= m.max && Math.hypot(m.x - me.x, m.y - me.y) > 2.4;
    const foe = m.foeT > 0 ? this.mobs.find((q) => q.id === m.foe && q.mine && q.state !== 'leave') : undefined, hot = !calm && this.hostile(m) && m.alarm <= 0 && !(m.boss === 'bull' && clansOf(this.face).includes('ox'));
    if (!foe && !hot) {
      if ((m.t -= dt) <= 0) { m.t = 1.5 + this.rnd() * 3; m.tx = Math.max(-6, Math.min(6, m.x + (this.rnd() - 0.5) * 4)); m.ty = Math.max(3.5, Math.min(H - 1.5, m.y + (this.rnd() - 0.5) * 4)); }
      if (m.state !== 'roam') m.state = 'roam'; this.go(m, m.tx, m.ty, 1.1, dt); this.block(m, m.k.r); return;
    }
    const aim = foe ?? me; m.state = 'chase'; this.hunt(m, aim, foe ? foe.id : 0, dt); this.block(m, m.k.r);
  }
  /** Runs to a place from which it can strike, then lifts its arm. */
  private hunt(m: Mob, aim: { x: number; y: number }, id: number, dt: number): void {
    const d = dist(m, aim), boost = (m.clan === 'otter' && this.puddles.some((p) => Math.hypot(p.x - m.x, p.y - m.y) < p.r) ? 1.9 : 1) * (m.mine ? 1.15 : 1), wet = m.clan !== 'otter' && this.puddles.some((p) => Math.hypot(p.x - m.x, p.y - m.y) < p.r) ? 0.65 : 1;
    if (d < m.k.reach && m.cool <= 0) { m.state = 'wind'; m.t = m.k.wind; m.foe = id; if (!m.mine) this.news.push({ k: 'wind', id: m.id }); m.dx = (aim.x - m.x) / (d || 1); m.dy = (aim.y - m.y) / (d || 1); if (Math.abs(m.dx) > 0.1) m.look = Math.sign(m.dx); return; }
    // Crows come round from behind; monkeys keep away; the others go straight.
    if (m.clan === 'ape' && !m.boss) { if (d < 3.4) this.go(m, m.x * 2 - aim.x, m.y * 2 - aim.y, m.k.speed * 0.7, dt); else if (d > 4.6) this.go(m, aim.x, aim.y, m.k.speed * boost * wet, dt); else if (Math.abs(aim.x - m.x) > 0.2) m.look = Math.sign(aim.x - m.x); return; }
    if (m.cool > 0.5 && d < 2 && !m.boss) { m.ang += dt * (m.id % 2 ? 1.1 : -1.1); this.go(m, aim.x + Math.cos(m.ang) * 1.7, aim.y + Math.sin(m.ang) * 1.7, m.k.speed * 0.6, dt); return; }
    const side = m.clan === 'crow' && d > 1.6 ? 1.1 * (m.id % 2 ? 1 : -1) : 0; this.go(m, aim.x + (-(aim.y - m.y) / (d || 1)) * side, aim.y + ((aim.x - m.x) / (d || 1)) * side, m.k.speed * boost * wet, dt);
  }
  private friend(m: Mob, dt: number): void {
    const { me } = this, far = dist(m, me);
    if (me.still > 2 && !m.villager) { m.state = 'sit'; m.foe = 0; return; }
    let r = m.state === 'fight' && m.foeT > 0 ? this.mobs.find((q) => q.id === m.foe && !q.mine && q.state !== 'leave') ?? null : null;
    if (!r && far < 8 && this.rnd() < dt * 8 || m.state === 'fight' && !r) { r = this.rival(m, 4); if (r) { m.foe = r.id; m.foeT = 1.2; m.state = 'fight'; } }
    if (!r && m.state === 'fight') m.state = 'march';
    if (r && far < 9) { this.hunt(m, r, r.id, dt); if ((m.state as State) !== 'wind') m.state = 'fight'; return; }
    // Everyone has a place a little behind the player.
    m.state = 'march'; const i = this.mine.indexOf(m), row = Math.floor(i / 3), back = ((me.dir + 180) * Math.PI) / 180, sx = Math.cos(back) * (1.3 + row) - Math.sin(back) * ((i % 3) - 1) * 1.1, sy = Math.sin(back) * (1.3 + row) + Math.cos(back) * ((i % 3) - 1) * 1.1;
    if (Math.hypot(me.x + sx - m.x, me.y + sy - m.y) > 0.35) this.go(m, me.x + sx, me.y + sy, far > 8 ? 9 : Math.max(m.k.speed, this.speed * 1.08), dt);
  }
  private power(m: Mob): number { return m.villager ? 13 * m.k.every : m.mine ? 8 * m.k.every * this.strength * (this.mobs.some((q) => q.elder && q.mine && q.clan === m.clan && q !== m) ? 1.3 : 1) * (m.elder ? 1.6 : 1) : m.k.hit * (m.boss ? 1 : this.stage.k); }
  private strike(m: Mob): void {
    const aim = m.foe ? this.mobs.find((q) => q.id === m.foe && q.state !== 'leave') : this.me; m.cool = m.k.every * (0.85 + this.rnd() * 0.3); m.state = m.mine ? 'fight' : 'chase';
    if (!aim) return;
    if (m.boss === 'bull' || (!m.boss && (m.clan === 'ox' || m.clan === 'otter'))) { m.state = 'dash'; m.t = m.boss ? 1.15 : m.clan === 'ox' ? 0.36 : 0.44; m.hitDone = false; return; }
    if (m.clan === 'ape' && m.boss !== 'nobody') { const d = dist(m, aim); this.shots.push({ x: m.x, y: m.y, x0: m.x, y0: m.y, tx: aim.x, ty: aim.y, t: 0, T: Math.max(0.3, d / 8.5), hit: this.power(m), from: m.id, good: m.mine, mark: false }); this.news.push({ k: 'throw' }); return; }
    if (m.boss === 'twoface') { m.state = 'dash'; m.t = 0.5; m.hitDone = false; return; }
    if (dist(m, aim) < m.k.reach + 0.55) this.land(m, aim, this.power(m));
  }
  private land(m: Mob, aim: { x: number; y: number }, n: number): void {
    if (aim === this.me) { this.ouch(n); if (m.clan === 'ape' && m.elder) this.snatch(m); } else this.hurt(aim as Mob, n, m.id);
  }
  private snatch(m: Mob): void { if (m.stolen || !this.face || this.stuck > 0) return; const i = this.faces.indexOf(this.face); if (i < 0) return; m.stolen = this.face; this.lost[i] = true; this.news.push({ k: 'steal', f: this.face }); this.wear(null); }
  /** Whoever stands in the way of a run. */
  private touch(m: Mob): void {
    if (m.hitDone) return;
    if (!m.mine && this.hostile(m) && dist(m, this.me) < m.k.r + 0.5) { m.hitDone = true; this.land(m, this.me, this.power(m)); this.me.x += m.dx * 0.5; this.me.y += m.dy * 0.5; return; }
    for (const q of this.mobs) if (q !== m && q.mine !== m.mine && q.state !== 'leave' && !(m.mine && this.kin(q)) && dist(m, q) < m.k.r + q.k.r + 0.15) { if (!m.mine && !q.mine) continue; m.hitDone = true; this.hurt(q, this.power(m) * (m.mine && m.t > 0.4 ? 1.4 : 1), m.id); if (!q.boss) { q.x += m.dx * 0.4; q.y += m.dy * 0.4; } return; }
  }
  private bump(m: Mob, k: Rock): void {
    if (m.boss === 'bull' && k.pillar) { m.bumps++; m.state = 'stun'; k.broken = m.bumps % 3 === 0; m.t = m.bumps % 3 === 0 ? 6 : 2; this.news.push({ k: 'bridge', n: m.bumps % 3 }); if (k.broken) this.hurt(m, 60, 0); }
    else if (k.sluice && this.flood < 0 && this.floodCool <= 0) { m.state = 'stun'; m.t = 0.6; m.x -= m.dx * 0.4; m.y -= m.dy * 0.4; if (++this.knocks >= 3) { this.knocks = 0; this.flood = 0; this.floodCool = 12; this.news.push({ k: 'flood', y: k.y }); } else this.news.push({ k: 'bridge', n: this.knocks }); }
    else if (m.t > 0.1) { m.state = 'stun'; m.t = 0.7; }
  }
  knocks = 0;
  private fly(dt: number): void {
    for (const s of this.shots) {
      s.t += dt; const f = Math.min(1, s.t / s.T); s.x = s.x0 + (s.tx - s.x0) * f; s.y = s.y0 + (s.ty - s.y0) * f;
      if (f < 1) continue;
      if (s.good) { const m = this.mobs.filter((q) => !q.mine && q.state !== 'leave' && !this.kin(q) && Math.hypot(q.x - s.x, q.y - s.y) < q.k.r + 0.6)[0]; if (m) { this.hurt(m, s.hit, s.from, s.from === 0); if (s.mark) { m.mark = 3; m.foeT = 0; } } }
      else { const from = this.mobs.find((q) => q.id === s.from); if (Math.hypot(this.me.x - s.x, this.me.y - s.y) < 0.65 && (!from || this.hostile(from))) { this.ouch(s.hit); if (from?.elder && from.clan === 'ape') this.snatch(from); } else { const m = this.mobs.find((q) => q.mine && q.state !== 'leave' && Math.hypot(q.x - s.x, q.y - s.y) < q.k.r + 0.4); if (m) this.hurt(m, s.hit, s.from); } }
    }
    this.shots = this.shots.filter((s) => s.t < s.T);
    for (const m of this.mobs) if (m.elder && m.clan === 'otter' && !m.mine && m.state === 'dash' && !this.puddles.some((p) => Math.hypot(p.x - m.x, p.y - m.y) < 1)) this.puddles.push({ x: m.x, y: m.y, r: 1.2, t: 10 });
  }
  /** The water let loose runs across the ditch and carries off whoever stands in it. */
  private water(dt: number): void {
    this.floodCool -= dt; if (this.flood < 0) return;
    const was = this.flood; this.flood += dt; const x = -W / 2 + this.flood * 9;
    for (const m of this.mobs) if (m.state !== 'leave' && Math.abs(m.y - 9) < 2.4 && m.x < x && m.x > -W / 2 + was * 9 - 0.01) { this.hurt(m, m.mine ? 8 : 60, 0); m.x += 2.5; if (m.hp > 0) { m.state = 'stun'; m.t = 1.6; } }
    if (Math.abs(this.me.y - 9) < 2.2 && this.me.x < x && this.me.x > x - 1.5) { this.me.vx = 9; }
    if (this.flood > 2) this.flood = -1;
  }
}
/** The two faces that suit a signpost best: many friends, and quarrels for them to settle. */
export function suit(n: number, own: readonly Face[], rev = false): Face[] {
  const st = STAGES[n], few = (c: Clan): number => (st.mobs[c] ?? 0) + 2 * (st.elders?.[c] ?? 0);
  return [...own].map((f) => ({ f, v: clansOf(f).reduce((a, c) => a + Math.min(4, few(c)) + Math.min(8, few(hated(c, rev))) * 0.5, 0) * (clansOf(f).length > 1 ? 0.62 : 1) })).sort((a, b) => b.v - a.v).slice(0, 2).map((x) => x.f);
}
