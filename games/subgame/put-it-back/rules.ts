// Thirty houses, what is brought back to them, and one night in a house: weight, steps, noise, sleepers.
// No pictures and no input here: check.mjs plays every house with these rules alone.

export type Sleeper = 'deaf' | 'normal' | 'light' | 'child' | 'snore' | 'dog' | 'cat' | 'walk' | 'guard';
export interface Item { what: string; kg: number; f: number; x: number; home: number; key: string }
export interface Someone { kind: Sleeper; f: number; x: number; a: number; b: number; hears: number }
export interface House { id: number; floors: number; limit: number; light: number; items: Item[]; people: Someone[]; extra: { kind: string; f: number; a: number; b: number }[]; best: number[] }
/** Fields between the walls, and how high a floor is. A weight above `light` cannot climb over the furniture. */
export const WIDE = 14, TALL = 4;
/** The heaviest bag that may walk past without waking anybody. */
const TIP: Record<Sleeper, number> = { deaf: 20, normal: 10, light: 6, child: 4, snore: 12, dog: 99, cat: 99, walk: 99, guard: 99 };
// id | floors | seconds | light | people kind:floor:x(:weight) | things kind(.colour):kg:floor:x | what is special | the quickest order
const RAW = [
  '1|1|35|9|deaf:1:9|kettle:1.4:1:6,yarn:0.6:1:11,photo:1:1:3||201',
  '2|1|36|9|walk:1:3-11|pin:1.2:1:11,apron:0.6:1:6,scale:2.2:1:4||210',
  '3|2|36|3|normal:2:6,normal:2:8|blocks:1.4:1:8,whistle:0.4:2:2,pillow:1:2:9,trumpet:2.2:1:1|pair|3120',
  '4|2|37|3|normal:2:7|knife:0.8:2:6,apron.2:1.4:1:6,boot:1.5:1:2,photo.2:1.8:2:12|lasts:1:7,lasts:2:4|2103',
  '5|2|38|3.5|normal:2:6,normal:2:8,dog:1:7|blanket:1.6:2:12,bones:1.4:1:3,radio:1.8:2:1,vase:1.7:1:1||3120',
  '6|2|38|3|deaf:1:8,deaf:2:7|chess0:1.1:1:12,chess1:1.1:2:6,chess2:1.1:1:2,chess3:1.1:1:6,chess4:1.1:1:4||24310',
  '7|2|39|3.8|snore:2:8|helm:2.6:1:3,lantern:1.4:2:2,shellbox:1.2:1:1,anchor:1.8:1:12|tilt|2013',
  '8|5|40|4.5|normal:3:7:6,light:5:9:4|rocker:4.2:1:4,telescope:1.2:4:8,chart:0.8:5:4,bell:1.8:5:5||0231',
  '9|2|41|4|snore:2:7,cat:1:4,cat:1:9,cat:2:11|fishscale:2:2:2,boots:1.6:1:3,pick:1.3:1:5,abacus:1:2:12,luckycat:2.6:1:1||41203',
  '10|2|41|4.5|walk:1:3-10,walk:2:4-11|flags:1.4:2:6,ticketbox:3.2:1:6,thermos:1.2:1:1,cushion:1:2:12,clock:3.2:1:4||24103',
  '11|3|42|4|normal:3:7|paints:3:1:2,ruler:0.8:3:4,gold:1.6:1:12,hat:0.4:2:9,ladder:2.2:1:4||04132',
  '12|3|43|4|light:2:8,child:3:6|iron:3:1:1,tub:2.6:3:5,hangers:1:1:3,soap:1:1:5,mirror:1.4:2:12|sheets:1:4-8,sheets:2:3-6|02314',
  '13|3|43|5|light:3:8:5,normal:2:8:7|tableclock:4.6:1:6,lamp:1.9:1:4,glass:0.5:2:5,screws:1:2:11,springs:1.5:3:6,alarm:1:3:10||102453',
  '14|3|44|5|normal:3:7|cage:4:1:1,seedjar:1.5:2:12,perch:1.4:1:5,stool:2.6:3:5,book:2:1:3|birds:2:8|04231',
  '15|3|45|5.5|walk:2:2-12|globe:2.6:1:5,accordion:3.8:1:3,trophy:1.6:2:12,bell:2.2:3:12,ruler:0.8:3:5,album:2:1:1||510432',
  '16|3|46|4.8|light:3:7|chime0:1.4:3:5,chime1:1.4:1:3,chime2:1.4:3:12,chime3:1.4:1:1,chime4:1.4:2:12,drawer:3.5:1:5|wind|315024',
  '17|3|46|5|normal:3:5,light:3:9|skates:2:2:12,medals:2.4:1:5,gramophone:3.6:1:1,rug:2.6:1:3,stone:1.4:3:5|wax:1,wax:2|23140',
  '18|4|47|5.5|walk:2:3-11,snore:4:7|crown:1.2:1:6,sword:1.2:4:2,footlight:2.2:2:2,rope:2.4:1:4,mask:1:3:12,propbox:5:1:2|fake:2:7|530214',
  '19|4|48|6|normal:1:8,normal:2:5,normal:4:8|fan:2.6:3:11,sewing:4:1:3,fishbowl:2.4:1:11,mailbox:1.8:1:1,stool.2:2.4:4:2,cane:0.8:2:2|lift|312045',
  '20|4|48|6|normal:2:7,light:4:6|suitcase:4:1:1,record:0.7:2:2,jar:4:1:6,board:3:1:4,calendar:0.6:3:12,pan:3.2:4:2|chute|032154',
  '21|4|49|5.5|light:2:5,light:3:9|umbrella:1.2:3:12,plant:3:1:6,chessboard:2.2:1:1,plate:1:4:2,teapot:2:2:2,ladder.2:3.6:1:3|drops|251430',
  '22|4|50|6|snore:2:8,light:4:6|plugs:0.4:2:12,radio.2:1.8:3:3,dumbbell:4.5:1:4,bookend:2:4:1,kettle.2:1.6:1:2,shoebox:1.2:4:9,quilt:3:1:6||4261350',
  '23|4|50|6|child:3:7|steth:0.6:3:5,medbox:3.4:1:4,lunch:1.4:2:12,heater:5.5:1:9,doll:0.8:3:12,curtain:3.8:4:5|nurse:25|132450',
  '24|4|51|6.5|normal:1:9:16,normal:2:8:10,normal:3:7:9,normal:4:7:5.5|bucket:4.4:2:13,deckchair:4:1:1,plantstand:3.2:3:1,telescope:1.8:3:12,antenna:1.6:1:6,pigeon:0.5:3:13,kite:1:4:1||1405326',
  '25|4|52|7|light:2:8,light:4:5|keys:2:3:11,horn:2.2:2:3,gatelamp:3:1:2,bootrack:4.5:1:12,book.2:2.6:4:1,tag:0.6:1:6,stand:3.6:1:8|lamps:1:5,lamps:3:8|2563041',
  '26|4|52|6|normal:4:8,walk:1:3-11|plates:1.6:1:3,plates:1.6:1:1,plates:1.6:4:3,plates:1.6:3:12,pot:4:1:4,knives:2:1:5,spices:2.1:2:3,salt:1:1:2||17045623',
  '27|4|53|6.5|light:3:6:7,normal:2:8:11|books:2.6:1:2,books:2.6:1:3,books:2.6:1:7,books:2.6:3:13,globe:3.4:1:5,inkstone:1.8:2:1,chessclock:1.4:4:1|strike|0142563',
  '28|4|54|7|guard:1:2-12,normal:2:8:12,light:4:8:7|painting:7:1:3,bust:4.6:1:5,photo:1.3:2:1,easel:2.4:3:13,cards:1:3:6,candle:2.2:4:1||012543',
  '29|3|55|8|none|lantern.2:2:1:12,suitcase.2:5:1:1,rope.2:2.4:1:3,boots.2:2:2:6,stone:1.6:3:12,book.2:2.2:2:4,hat.2:0.5:1:4,cage.2:3.8:1:2||17265340',
  '30|5|55|9|light:2:6:13,light:4:7:8|painting.2:4.2:1:4,tiger:2.2:1:1,umbrella.2:1.4:1:2,cage:2.6:1:10,chess4:1.6:2:2,kettle:1.6:4:2,plates:3.4:4:11,blanket:3:5:6,alarm:1:5:9||120345786',
];
export const HOUSES: House[] = RAW.map((raw) => {
  const [id, floors, limit, light, people, items, extra, best] = raw.split('|'), span = (s: string): [number, number] => { const [a, b] = s.split('-').map(Number); return [a, b ?? a]; };
  return {
    id: +id, floors: +floors, limit: +limit, light: +light, best: [...best].map(Number),
    items: items.split(',').map((s, i) => { const [what, kg, f, x] = s.split(':'); return { what: what, kg: +kg, f: +f, x: +x, home: +id, key: id + '-' + i }; }),
    people: people === 'none' ? [] : people.split(',').map((s) => { const [k, f, x, tip] = s.split(':'), [a, b] = span(x), kind = k as Sleeper; return { kind: kind, f: +f, x: a, a: a, b: b, hears: 1.02 + 0.15 * (tip ? +tip : TIP[kind]) }; }),
    extra: extra ? extra.split(',').map((s) => { const [kind, f, x] = s.split(':'), [a, b] = span(x ?? '0'); return { kind: kind, f: +(f ?? 0), a: a, b: b }; }) : [],
  };
});
export const house = (id: number): House => HOUSES[id - 1];
export const STREETS = [1, 7, 13, 19, 25];

export const SKILLS = [['soles', 25], ['rope', 35], ['cotton', 50], ['strap', 65], ['knees', 85], ['gloves', 105], ['memory', 130], ['tiptoe', 160], ['shadow', 190], ['still', 230]] as const;
export type Skill = (typeof SKILLS)[number][0];
export const pay = (id: number): number => 6 + Math.floor((id - 1) / 2);

/** Things that break when one drops more than a chair's height with them, that ring by themselves, that smell of fish, that chirp, that sing in the wind. */
const FRAGILE = ['vase', 'plates', 'mirror', 'fishbowl', 'teapot', 'record', 'footlight', 'bust'], FISH = ['fishscale', 'boots', 'luckycat'], base = (w: string): string => w.replace(/\.\d$/, '');
export const fragile = (i: Item): boolean => FRAGILE.includes(base(i.what));
export const fishy = (i: Item): boolean => i.home === 9 && FISH.includes(base(i.what));
export const rings = (i: Item): boolean => base(i.what) === 'alarm';
export const chirps = (i: Item): boolean => base(i.what) === 'cage' && i.home !== 29;
export const sings = (i: Item): boolean => /^chime/.test(i.what);

export const ladderAt = (m: number): number => (m % 2 ? 13 : 1);
export const hatchAt = (m: number): number => (m % 2 ? 10 : 4);
export const speedOf = (kg: number): number => 6 * (1 - 0.025 * kg);
export const jumpOf = (kg: number): number => 3.2 * (1 - 0.03 * kg);
/** The furniture under a hatch: just as high as somebody can jump who carries `light`. */
export const chestOf = (h: House): number => jumpOf(h.light) - 0.17;
const G = 27, REST = 0.35;

export interface Hand { x: number; y: number; jump: boolean; put: boolean; swap: boolean; tip: boolean }
export const still: Hand = { x: 0, y: 0, jump: false, put: false, swap: false, tip: false };
export interface Body extends Someone { turns: number; calm: number; busy: number; up: number; dir: number; wait: number; asleep: boolean; seen: number; look: number; barks: number }
export interface Event { kind: 'step' | 'land' | 'jump' | 'put' | 'home' | 'take' | 'swap' | 'turn' | 'sit' | 'lie' | 'bark' | 'meow' | 'ring' | 'chirp' | 'chime' | 'clatter' | 'lamp' | 'hoist' | 'cover' | 'wind' | 'nurse' | 'shadow' | 'slide'; f: number; x: number; loud: number; who?: number; item?: Item }
export type End = 'home' | 'dawn' | 'seen' | 'broken';

/** One visit. `bag`: what is carried, the last one on top. */
export class Visit {
  x = 0.5; y = 0; vx = 0; vy = 0; on: 'floor' | 'air' | 'ladder' | 'chute' = 'floor'; dir = 1; t = 0; started = false; end: End | null = null; lying: Item[] = []; home: Item[] = []; events: Event[] = [];
  people: Body[]; walked = 0; from = 0; ladder = 0; busy = 0; first = 1; turns = 0; laid = 0; liftY = 0; shadowed = 0; shadowUsed = false; tipping = false; lamps: number[] = []; hidden = false; caught = -1; frozen = 0; clatter: House['extra'] = [];
  private ringT = 0; private jumpT = 0; private chimeT = 0; private wasCover = false; private wasWind = false;
  constructor(readonly h: House, public bag: Item[], readonly skills: readonly string[] = [], readonly limit = h.limit, readonly take = false) {
    this.people = h.people.map((p) => ({ ...p, turns: 0, calm: 0, busy: 0, up: 0, dir: 1, wait: 0, asleep: true, seen: 0, look: 0, barks: 0 })); if (take) this.lying = [...h.items];
    this.lamps = h.extra.filter((e) => e.kind === 'lamps').map(() => 0);
  }
  has(s: Skill): boolean { return this.skills.includes(s); }
  extra(kind: string): House['extra'] { return this.h.extra.filter((e) => e.kind === kind); }
  get real(): number { return this.bag.reduce((a, i) => a + i.kg, 0); }
  /** What the legs feel: the watchman, half asleep, carries the other end of the great painting. */
  get kg(): number { let k = this.real; if (this.h.id === 28 && this.bag.some((i) => i.what === 'painting') && this.people.some((p) => p.kind === 'guard' && p.f === this.floor)) k -= 3.5; return k * (this.has('strap') ? 0.9 : 1); }
  get floor(): number { return Math.max(1, Math.min(this.h.floors, Math.floor((this.y + 0.35) / TALL) + 1)); }
  get left(): number { return this.limit - this.t; }
  get mine(): number { return this.bag.filter((i) => i.home === this.h.id).length + this.lying.filter((i) => i.home === this.h.id).length; }
  get done(): boolean { return this.take ? !this.lying.length : !this.mine && !this.lying.length; }
  /** Somebody else is louder: the lift, the great clock, the snoring. Then nobody hears anything. */
  get cover(): boolean { const t = this.t; return (this.extra('lift').length > 0 && t % 12 >= 6) || (this.extra('strike').length > 0 && t % 18 >= 13) || (this.h.id === 22 && t % 6 < 3.4); }
  get wind(): boolean { return this.extra('wind').length > 0 && this.t % 8 > 5.2; }
  get tilt(): number { return this.extra('tilt').length ? Math.sin(this.t * 0.9) : 0; }
  private say(kind: Event['kind'], loud = 0, more: Partial<Event> = {}): void { this.events.push({ kind: kind, f: this.floor, x: this.x, loud: loud, ...more }); if (loud) this.noise(loud, more.f ?? this.floor, more.x ?? this.x); }
  /** Half as loud every four fields, half as loud through a ceiling. */
  noise(loud: number, f: number, x: number): void {
    if (this.cover) return;
    this.people.forEach((p, i) => { if (p.kind === 'dog' || p.kind === 'cat' || p.kind === 'walk' || p.kind === 'guard' || p.busy > 0 || p.up > 0) return; const hears = this.snoring(p) ? p.hears * 2.2 : p.hears; if (loud * 0.5 ** (Math.abs(x - p.x) / 4 + Math.abs(f - p.f)) > hears) { this.stir(i); if (this.extra('pair').length) this.people.forEach((q, j) => { if (j !== i && q.busy <= 0 && q.up <= 0) this.stir(j); }); } });
  }
  snoring(p: Someone): boolean { return p.kind === 'snore' && (this.t + p.f) % 7 < 4.4; }
  private stir(i: number): void {
    const p = this.people[i]; p.turns++; p.calm = 0; p.busy = 1.3; this.turns++; this.events.push({ kind: 'turn', f: p.f, x: p.x, loud: 0, who: i });
    if (p.turns >= 3) { p.turns = 0; this.events.push({ kind: 'sit', f: p.f, x: p.x, loud: 0, who: i }); if (p.kind === 'child') { p.busy = 6; this.noise(6, p.f, p.x); } else { p.up = 3.4; p.asleep = false; } }
  }
  /** Moves the top of the bag to the bottom, or one chosen thing to the top. */
  swap(key?: string): void {
    if (this.bag.length < 2 || (this.busy > 0 && !this.has('memory')) || (this.on !== 'floor' && this.started)) return;
    if (key) { const i = this.bag.findIndex((b) => b.key === key); if (i < 0 || i === this.bag.length - 1) return; this.bag.push(this.bag.splice(i, 1)[0]); } else this.bag.unshift(this.bag.pop()!);
    if (this.started && !this.has('memory')) this.busy = 0.5; this.events.push({ kind: 'swap', f: this.floor, x: this.x, loud: 0 });
  }
  /** What the hand would do now. */
  offer(): 'home' | 'hoist' | 'take' | 'lay' | null {
    if (this.on !== 'floor') return null; const top = this.bag[this.bag.length - 1], near = this.lying.some((i) => i.f === this.floor && Math.abs(i.x - this.x) < 0.85);
    if (this.take) return near ? 'take' : null;
    if (top && this.fits(top)) return 'home'; if (near) return 'take';
    if (top && this.has('rope') && this.floor < this.h.floors && Math.abs(this.x - ladderAt(this.floor)) < 0.8) return 'hoist'; return top ? 'lay' : null;
  }
  fits(i: Item): boolean { return i.home === this.h.id && i.f === this.floor && Math.abs(i.x - this.x) < 0.85 && this.y - (this.floor - 1) * TALL < 0.3; }
  private put(): void {
    const what = this.offer(), f = this.floor; if (!what || this.busy > 0) return; this.busy = REST; this.vx = 0;
    if (what === 'home') { const i = this.bag.pop()!; this.home.push(i); this.say('home', 2, { item: i }); }
    else if (what === 'take') { const i = this.lying.filter((v) => v.f === f && Math.abs(v.x - this.x) < 0.85).sort((a, b) => Math.abs(a.x - this.x) - Math.abs(b.x - this.x))[0]; this.lying.splice(this.lying.indexOf(i), 1); this.bag.push(this.origin(i)); this.say('take', 1, { item: i }); }
    else if (what === 'hoist') { const i = this.bag.pop()!; this.lying.push({ ...i, f: f + 1, x: ladderAt(f) }); this.busy = 0.8; this.say('hoist', 1, { item: i }); }
    else { const i = this.bag.pop()!; this.lying.push({ ...i, f: f, x: this.x }); this.laid++; this.say('put', 2, { item: i }); }
  }
  /** A thing lying about has a place of its own; back in the bag it remembers where it belongs. */
  private origin(i: Item): Item { return HOUSES[i.home - 1].items.find((v) => v.key === i.key) ?? i; }

  step(dt: number, hand: Hand): void {
    this.events.length = 0; if (this.end) return;
    if (!this.started) { if (hand.swap) this.swap(); if (Math.abs(hand.x) > 0.3 || hand.jump || hand.put) this.started = true; else return; }
    this.t += dt; this.busy = Math.max(0, this.busy - dt); this.shadowed = Math.max(0, this.shadowed - dt); this.jumpT = hand.jump ? 0.12 : this.jumpT - dt; this.hidden = this.extra('sheets').some((e) => e.f === this.floor && this.x > e.a && this.x < e.b);
    if (this.t >= this.limit) { this.end = 'dawn'; return; }
    const h = this.h, kg = this.kg, wax = this.on === 'floor' && this.extra('wax').some((e) => e.f === this.floor), f0 = (this.floor - 1) * TALL, tip = (hand.tip || Math.abs(hand.x) < 0.62) && Math.abs(hand.x) > 0.05; this.tipping = tip && this.on === 'floor';
    if (hand.swap) this.swap(); if (hand.put) this.put();
    const free = this.busy <= 0, top = speedOf(kg) * (tip ? (this.has('tiptoe') ? 0.7 : 0.5) : 1), want = free ? Math.sign(hand.x) * (Math.abs(hand.x) > 0.05 ? top : 0) : 0;
    if (want) this.dir = Math.sign(want);
    // Ladders: up or down at their foot takes hold by itself.
    if (free && this.on === 'floor' && Math.abs(hand.y) > 0.5) { const f = this.floor, up = hand.y > 0; if (up && f < h.floors && Math.abs(this.x - ladderAt(f)) < 0.7 && this.y - f0 < 0.2) { this.on = 'ladder'; this.ladder = ladderAt(f); this.vx = 0; } else if (!up && f > 1 && Math.abs(this.x - ladderAt(f - 1)) < 0.7) { this.on = 'ladder'; this.ladder = ladderAt(f - 1); this.vx = 0; this.y -= 0.02; } }
    if (this.on === 'ladder') {
      const climb = ((TALL * speedOf(kg)) / (hand.y > 0 ? 4 * (1 + 0.05 * kg) : 2.5)) * (this.has('gloves') ? 1.3 : 1); this.x += (this.ladder - this.x) * Math.min(1, dt * 14); const was = this.y; this.y += Math.abs(hand.y) > 0.3 ? Math.sign(hand.y) * climb * dt : 0; this.vx = 0; this.vy = (this.y - was) / dt;
      const m = Math.round(this.y / TALL) * TALL; if ((was < m && this.y >= m && hand.y > 0) || (was > m && this.y <= m && hand.y < 0) || this.y <= 0) { this.y = Math.max(0, m); this.on = 'floor'; this.vy = 0; }
      else if (Math.abs(this.y - m) < 0.3 && Math.abs(hand.x) > 0.5) { this.y = m; this.on = 'floor'; this.vy = 0; }
      if (Math.abs(this.vy) > 0.1) { this.walked += Math.abs(this.vy) * dt; if (this.walked > 1.1) { this.walked = 0; this.say('step', (1 + 0.15 * kg) * 0.7); } }
    } else if (this.on === 'chute') { this.y -= dt * 11; if (this.y <= 0) { this.y = 0; this.on = 'floor'; this.say('land', 6 + kg * 0.15); } }
    else {
      const grip = this.on === 'floor' ? (wax ? 5 : 40) : 22; this.vx += Math.max(-grip * dt, Math.min(grip * dt, want - this.vx)); if (this.tilt && this.on === 'floor') this.x += this.tilt * 0.9 * dt;
      let was = this.y; this.x = Math.max(0.3, Math.min(WIDE - 0.3, this.x + this.vx * dt)); this.first = Math.abs(this.vx) > 0.4 ? this.first + dt : 0;
      if (this.on === 'floor') {
        const s = this.support(this.x, this.y), low = free && hand.y < -0.6; if (s < this.y - 0.05) { this.on = 'air'; this.vy = 0; this.from = this.y; }
        else if (free && this.jumpT > 0) { this.jumpT = 0; this.on = 'air'; this.vy = Math.sqrt(2 * G * jumpOf(kg)); this.from = this.y; this.say('jump'); }
        else if (low && this.y > f0 + 0.3) { this.on = 'air'; this.vy = -1; this.from = this.y; this.y -= 0.06; was = this.y; }
        else if (low && this.floor > 1 && Math.abs(this.x - hatchAt(this.floor - 1)) < 0.9) { this.on = 'air'; this.vy = -1; this.from = this.y; this.y -= 0.42; was = this.y; }
        else if (low && this.extra('chute').length && this.floor > 1 && Math.abs(this.x - 7) < 0.8) { this.on = 'chute'; this.x = 7; this.vx = 0; this.events.push({ kind: 'slide', f: this.floor, x: this.x, loud: 0 }); }
      }
      if (this.on === 'air') {
        this.vy -= G * dt; this.y += this.vy * dt; if (this.vy < 0) { const s = this.support(this.x, was); if (this.y <= s && was >= s - 0.001) { const drop = Math.max(0, this.from - s); this.y = s; this.vy = 0; this.on = 'floor'; this.land(drop, kg); } } else { this.from = Math.max(this.from, this.y); const roof = h.floors * TALL - 1.2; if (this.y > roof) { this.y = roof; this.vy = 0; } }
      } else if (this.on === 'floor' && Math.abs(this.vx) > 0.3) {
        this.walked += Math.abs(this.vx) * dt; const quiet = this.first < 1 && this.has('still'); if (this.walked > 1.15) { this.walked = 0; if (!(wax && !want) && !quiet) this.say('step', (1 + kg * 0.15) * (tip ? 0.3 : 1) * (this.has('soles') ? 0.8 : 1)); }
        for (const e of this.extra('lasts')) if (!tip && e.b >= 0 && e.f === this.floor && Math.abs(this.x - e.a) < 0.4 && this.y - f0 < 0.3 && !this.clatter.includes(e)) { this.clatter.push(e); this.say('clatter', 6); }
      }
    }
    this.liftY = this.extra('lift').length ? this.liftAt(this.t) : 0;
    this.others(dt); if (this.end) return;
    if (this.done && this.floor === 1 && this.x > WIDE - 0.6) { this.end = 'home'; return; }
    // From the window under the roof the washing line leads straight to the garden wall.
    if (this.done && this.floor === h.floors && h.floors > 1 && this.x > WIDE - 0.6 && this.on === 'floor') this.end = 'home';
  }
  /** The lift stands on a floor for six seconds and then goes on for six. */
  liftAt(t: number): number { const n = this.h.floors, k = Math.floor(t / 12), at = (i: number): number => { const q = i % (2 * n - 2); return q < n ? q : 2 * n - 2 - q; }, u = Math.max(0, (t % 12) - 6) / 6; return (at(k) + (at(k + 1) - at(k)) * u) * TALL; }
  /** The highest thing under the feet at a place. */
  private support(x: number, y: number): number {
    const f = Math.floor((y + 0.01) / TALL), low = f * TALL; let s = low;
    if (f + 1 < this.h.floors && Math.abs(x - hatchAt(f + 1)) < 1.05) { const top = low + chestOf(this.h); if (y >= top - 0.01) s = Math.max(s, top); }
    if (this.extra('lift').length && Math.abs(x - 7) < 0.9 && y >= this.liftY - 0.3 && this.liftY > s) s = this.liftY; return s;
  }
  private land(drop: number, kg: number): void {
    const f = this.floor, loud = 1 + kg * 0.15 + Math.max(0, drop - 0.3) * kg * 0.12 * (this.has('knees') ? 0.7 : 1); this.say('land', loud * (this.has('knees') ? 0.8 : 1), { f: f });
    if (drop > 2.45 && this.bag.some(fragile)) { this.end = 'broken'; return; }
    if (this.bag.some(chirps) && drop > 0.6 && !this.has('cotton')) this.say('chirp', 5);
  }
  private others(dt: number): void {
    const moving = Math.abs(this.vx) > 0.35 || Math.abs(this.vy) > 0.35 || this.on === 'chute', f = this.floor; this.frozen = moving ? 0 : this.frozen + dt;
    if (this.bag.some(rings) && !this.has('cotton')) { this.ringT += dt; if (this.ringT > 12) { this.ringT = 0; this.say('ring', 5); } }
    const wind = this.wind; if (wind && !this.wasWind) this.events.push({ kind: 'wind', f: f, x: this.x, loud: 0 }); this.wasWind = wind; if (wind && moving && this.bag.some(sings) && !this.has('cotton')) { this.chimeT -= dt; if (this.chimeT <= 0) { this.chimeT = 0.9; this.say('chime', 4.4); } }
    const cover = this.cover; if (cover && !this.wasCover) this.events.push({ kind: 'cover', f: f, x: this.x, loud: 0 }); this.wasCover = cover;
    this.extra('lamps').forEach((e, i) => { if (this.lamps[i] > 0) this.lamps[i] -= dt; else if (e.f === f && Math.abs(this.x - e.a) < 1.6 && moving && !this.tipping) { this.lamps[i] = 3; this.say('lamp', 7, { f: e.f, x: e.a }); } });
    const nurse = this.extra('nurse')[0]; if (nurse && this.t > nurse.f && !this.people.some((p) => p.kind === 'walk')) { this.people.push({ kind: 'walk', f: 1, x: 0.4, a: 0.4, b: 11, hears: 99, turns: 0, calm: 0, busy: 0, up: 0, dir: 1, wait: 0, asleep: false, seen: 0, look: 0, barks: 0 }); this.events.push({ kind: 'nurse', f: 1, x: 0.4, loud: 0 }); }
    this.people.forEach((p, i) => {
      p.busy = Math.max(0, p.busy - dt); p.calm += dt; if (p.calm > 8 && p.turns > 0) { p.turns--; p.calm = 0; }
      const near = p.f === f, away = Math.abs(this.x - p.x);
      if (p.kind === 'dog') { const own = this.h.items[0], calm = this.home.includes(own) || this.bag[this.bag.length - 1] === own || this.take; p.asleep = this.home.includes(own); if (!calm && near && away < 3.2 && this.shadowed <= 0) { if (this.shade(i)) return; p.barks -= dt; p.dir = Math.sign(this.x - p.x); if (p.barks <= 0) { p.barks = 1.1; this.say('bark', 6, { f: p.f, x: p.x, who: i }); } } else p.barks = 0.35; return; }
      if (p.kind === 'cat') { const goal = this.bag.some(fishy) ? (near ? this.x : null) : (this.home.filter(fishy).find((v) => v.f === p.f)?.x ?? null); p.asleep = goal === null; if (goal !== null && Math.abs(goal - p.x) > 0.5) { p.dir = Math.sign(goal - p.x); p.x += p.dir * dt * 1.9; } if (near && this.bag.some(fishy) && away < 0.8 && this.shadowed <= 0) { if (this.shade(i)) return; p.barks += dt; if (p.barks > 1.6) { p.barks = 0; this.say('meow', 3.4, { f: p.f, x: p.x, who: i }); } } return; }
      if (p.kind === 'walk' || p.kind === 'guard') {
        const help = p.kind === 'guard' && this.bag.some((v) => v.what === 'painting'); if (p.wait > 0) p.wait -= dt; else { p.x += p.dir * dt * (p.kind === 'guard' ? 1.2 : 1.7); if ((p.dir > 0 && p.x >= p.b) || (p.dir < 0 && p.x <= p.a)) { p.x = p.dir > 0 ? p.b : p.a; p.dir = -p.dir; p.wait = 1.6; } }
        const ahead = (this.x - p.x) * p.dir, sees = near && ahead > -0.4 && ahead < 5 && !this.hidden && !help && this.shadowed <= 0 && this.t > 0.6; if (sees && moving && !(this.first < 1 && this.has('still'))) { if (p.seen > 0.1 && this.shade(i)) { p.seen = 0; return; } p.seen += dt; if (p.seen > 0.42) { this.end = 'seen'; this.caught = i; } } else p.seen = Math.max(0, p.seen - dt); p.look = sees ? 1 : 0; return;
      }
      if (p.up > 0) { p.up -= dt; if (p.up <= 0) { p.asleep = true; p.busy = 1; this.events.push({ kind: 'lie', f: p.f, x: p.x, loud: 0, who: i }); } else if (near && !this.hidden && p.up < 2.9 && moving) { p.seen += dt; if (p.seen > 0.12) { this.end = 'seen'; this.caught = i; } } else p.seen = 0; }
    });
  }
  /** Once a night: a rabbit made of two hands on the wall. */
  private shade(i: number): boolean { if (this.shadowUsed || !this.has('shadow')) return false; this.shadowUsed = true; this.shadowed = 5; const p = this.people[i]; this.events.push({ kind: 'shadow', f: p.f, x: p.x, loud: 0, who: i }); return true; }
}

/** A row of five houses: two things for each, one from the ground floor and one from the top. */
export const NIGHTS: number[][] = ['1 3 2 5 4', '3 5 4 7 6', '5 7 6 9 8', '7 9 8 11 10', '9 11 10 13 12', '11 13 12 15 14', '13 15 14 17 16', '15 17 16 19 18', '17 19 18 21 20', '19 21 20 23 22', '1 8 14 20 26', '2 9 15 21 27', '3 10 16 22 28', '4 11 17 23 29', '5 12 18 24 30', '30 24 18 12 6', '29 23 17 11 5', '28 22 16 10 4', '27 21 15 9 3', '26 20 14 8 2'].map((s) => s.split(' ').map(Number));
export const twoOf = (id: number): Item[] => { const h = house(id), low = h.items.filter((i) => i.f === 1), high = h.items.filter((i) => i.f === Math.max(...h.items.map((v) => v.f))), a = low[id % low.length], b = high.filter((i) => i !== a)[0] ?? h.items.find((i) => i !== a)!; return [a, b]; };
export const nightLimit = (n: number): number => Math.round(NIGHTS[n].reduce((a, id) => a + house(id).limit, 0) * 0.62);
/** Still dark, nobody turned over, everything put right at once. */
export const starsOf = (v: Visit): boolean[] => [v.left >= 10, v.turns === 0, v.laid === 0];

/** Somebody who knows the way: where to go for the next thing, how to walk, when to stand still. check.mjs uses it. */
export class Guide {
  constructor(readonly order: string[], readonly careful = true) {}
  next(v: Visit): Hand {
    const o: Hand = { ...still }, h = v.h, f = v.floor, top = v.bag[v.bag.length - 1]; let goal: { f: number; x: number };
    const want = this.order.find((k) => (v.take ? v.lying : v.bag).some((b) => b.key === k));
    if (want === undefined || v.done) goal = { f: f >= h.floors ? f : 1, x: WIDE };
    else { const it = h.items.find((i) => i.key === want)!; goal = { f: it.f, x: it.x }; if (!v.take && top.key !== want) { if (v.on === 'floor' && v.busy <= 0) v.swap(want); if (v.started) return o; } }
    // Nobody moves while somebody looks.
    const watched = v.people.some((p) => p.f === f && ((p.up > 0 && p.up < 3.35) || ((p.kind === 'walk' || (p.kind === 'guard' && !v.bag.some((b) => b.what === 'painting'))) && (v.x - p.x) * p.dir > -0.8 && (v.x - p.x) * p.dir < 5.6))) && v.shadowed <= 0 && !v.hidden && v.on !== 'air';
    if (watched) return o;
    const eyes = (g: number, x: number): boolean => v.people.some((p) => p.f === g && p.kind === 'walk' && (x - p.x) * p.dir > -1.5 && (x - p.x) * p.dir < 7);
    if (goal.f !== f && v.on === 'floor' && this.careful && eyes(f + Math.sign(goal.f - f), v.x)) return o;
    if ((v.wind && v.bag.some(sings) && this.careful) || v.busy > 0) return o;
    const kg = v.kg, go = (x: number, near = 0.12): boolean => { const d = x - v.x; if (Math.abs(d) < near) return true; o.x = Math.sign(d) * Math.min(1, Math.max(0.3, Math.abs(d) * 2)); return false; };
    if (v.on === 'ladder') { o.y = goal.f > v.y / TALL + 0.99 ? 1 : -1; return o; }
    if (v.on === 'air') { if (goal.f > f) go(hatchAt(f), 0.1); return o; }
    if (goal.f === f && v.y - (f - 1) * TALL < 0.2) { if (go(goal.x, 0.4) && want !== undefined && Math.abs(v.vx) < 1.5) o.put = true; else if (goal.x >= WIDE) o.x = 1; }
    else if (goal.f === f) go(goal.x);
    else if (goal.f > f) { if (kg <= h.light) { if (go(hatchAt(f), 0.35)) o.jump = Math.abs(v.vx) < 1.6; } else if (go(ladderAt(f), 0.4)) o.y = 1; }
    else if (kg <= 3 && !v.bag.some(fragile)) { if (go(hatchAt(f - 1), 0.5)) o.y = -1; } else if (go(ladderAt(f - 1), 0.4)) o.y = -1;
    // Past somebody who would hear the step, on tiptoe.
    if (this.careful && !v.cover && o.x) { const loud = (1 + kg * 0.15) * (v.has('soles') ? 0.8 : 1); o.tip = v.people.some((p) => p.hears < 10 && p.up <= 0 && loud * 0.5 ** (Math.abs(v.x + Math.sign(o.x) * 0.6 - p.x) / 4 + Math.abs(f - p.f)) > p.hears) || v.extra('lamps').some((e) => e.f === f && Math.abs(v.x - e.a) < 2.3) || v.extra('lasts').some((e) => e.f === f && !v.clatter.includes(e) && Math.abs(v.x - e.a) < 1); }
    if (!v.started && !o.x && !o.jump) o.x = 1; return o;
  }
}
