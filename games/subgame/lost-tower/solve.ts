// The Lost-Property Tower: looks for ways to beat the lord of a zone. check-tower.mjs proves the floors with it,
// and in the game it warns when no way is seen any more.
//
// It plays many ways side by side: everything free in reach is taken at once, then each open door, fight and
// purchase is tried, and only the most promising positions are kept.

import { type Hero, type Level, type State, beside, blade, bottle, CELLS, fight, gem, lanternGives, lanternPrice, meets, mothGives, mothPrice, takes, TOWER, type What } from './rules';

export interface Node extends Hero {
  /** Reached cells of all floors up to this zone, and what lies at their edge. */
  seen: Uint8Array; edge: number[];
  bought: number; lit: number; moth: number; lamp: number;
  hash: number; won: boolean; value: number; last: Node | null; act: string;
}

const HASH: number[] = [];
{ let n = 77; for (let i = 0; i < 40 * CELLS; i++) { n = (Math.imul(n, 1664525) + 1013904223) >>> 0; HASH.push(n ^ (n >>> 15)); } }

export interface Search { nodes: Node[]; best: Node | null; wins: number; tried: number; done: boolean; at: number; next: Map<number, Node[]>; /** All winning ends, when asked for. */ ends?: Node[] }

export class Solver {
  readonly end: number; level: Level;
  private size: number;
  private twist: number[];
  private width: number;
  readonly from: State; readonly zone: number;
  /** `more` picks one of five ways to judge a position. */
  constructor(from: State, width: number, zone = TOWER[from.floor].zone, more = 0) {
    this.from = from; this.width = width; this.zone = zone; this.level = from.level;
    let end = TOWER.length;
    for (let f = 0; f < TOWER.length; f++) if (TOWER[f].zone > zone) { end = f; break; }
    this.end = end; this.size = this.end * CELLS;
    // Positions are judged by what the strength is worth, which differs from zone to zone.
    this.twist = [[9, 9], [14, 10], [10, 14], [20, 16], [5, 5]][more % 5].map((v) => v * [1, 1.6, 2.4, 3.4, 4.5][zone]);
  }

  root(): Node {
    const s = this.from, gone = new Set(s.gone);
    const n: Node = { hp: s.hp, atk: s.atk, def: s.def, gold: s.gold, light: s.light, keys: [...s.keys], seen: new Uint8Array(this.size), edge: [], bought: s.bought, lit: s.lit, moth: -1, lamp: -1, hash: 0, won: false, value: 0, last: null, act: '' };
    this.gone = gone;
    this.flood(n, [s.floor * CELLS + s.cell]);
    this.gates(n);
    this.judge(n);
    return n;
  }
  private gone = new Set<number>();
  private what(id: number): What { return this.gone.has(id) ? FREE : meets(TOWER[(id / CELLS) | 0].plan[id % CELLS], this.from.told); }

  /** Walks on from cells just freed and takes what lies free. */
  private flood(n: Node, queue: number[]): void {
    for (const id of queue) n.seen[id] = 1;
    while (queue.length) {
      const id = queue.pop()!, floor = (id / CELLS) | 0, w = this.what(id), cell = id % CELLS;
      if (w.kind === 'up' || w.kind === 'down') {
        const to = floor + (w.kind === 'up' ? 1 : -1);
        if (to < this.end && to >= 0) { const at = to * CELLS + TOWER[to].plan.findIndex((v) => v.kind === (w.kind === 'up' ? 'down' : 'up')); if (!n.seen[at]) { n.seen[at] = 1; queue.push(at); } }
      } else if (takes(w)) {
        const z = TOWER[floor].zone;
        if (w.kind === 'key') n.keys[w.color]++; else if (w.kind === 'gem') n[w.good] += gem(z); else if (w.kind === 'bottle') n.hp += bottle(z, w.large);
        else if (w.kind === 'sword') n.atk += blade(z); else if (w.kind === 'shield') n.def += blade(z);
      }
      for (const c of beside(cell)) {
        const to = floor * CELLS + c;
        if (n.seen[to]) continue;
        const v = this.what(to);
        if (v.kind === 'wall') continue;
        n.seen[to] = 1;
        if (v.kind === 'floor' || v.kind === 'crack' || v.kind === 'up' || v.kind === 'down' || takes(v)) queue.push(to);
        else if (v.kind === 'moth') n.moth = Math.max(n.moth, TOWER[floor].zone);
        else if (v.kind === 'lantern') n.lamp = Math.max(n.lamp, TOWER[floor].zone);
        // The king gives a key to whoever speaks to him.
        else if (v.kind === 'folk') { if (v.who === 'king' && !this.from.told.king) n.keys[0]++; }
        else n.edge.push(to);
      }
    }
  }

  private judge(n: Node): void {
    const [a, d] = this.twist, k = [18, 45, 60], z = this.zone;
    const m = Math.min(1, n.gold / mothPrice(n.bought)) * 2 * a;
    n.value = n.hp + a * n.atk + d * n.def + k.reduce((t, v, i) => t + v * (1 + z * 0.6) * Math.min(4, n.keys[i]), 0) + m + (n.light / lanternPrice(z)) * 2 * a;
  }

  /** Everything that can be done next. */
  next(n: Node): Node[] {
    const out: Node[] = [];
    const child = (act: string, hash: number): Node => { const c: Node = { ...n, keys: [...n.keys], seen: n.seen.slice(), edge: n.edge, hash: n.hash ^ hash, last: n, act: act }; out.push(c); return c; };
    if (n.moth >= 0 && n.gold >= mothPrice(n.bought)) for (const g of ['atk', 'def', 'hp'] as const) { const c = child('moth ' + g, HASH[3000 + n.bought * 3 + 'adh'.indexOf(g[0])]); c.gold -= mothPrice(n.bought); c.bought++; c[g] += mothGives(g, n.moth); this.judge(c); }
    if (n.lamp >= 0 && n.light >= lanternPrice(n.lamp)) for (const g of ['atk', 'def', 'hp'] as const) { const c = child('lantern ' + g, HASH[3300 + n.lit * 3 + 'adh'.indexOf(g[0])]); c.light -= lanternPrice(n.lamp); c.lit++; c[g] += lanternGives(g, n.lamp); this.judge(c); }
    for (const id of n.edge) {
      const w = this.what(id), floor = (id / CELLS) | 0;
      let c: Node;
      if (w.kind === 'door') {
        if (!n.keys[w.color]) continue;
        c = child('door ' + (floor + 1) + ':' + (id % CELLS), HASH[id]); c.keys[w.color]--;
      } else if (w.kind === 'beast') {
        const f = fight(n, w.beast, this.level);
        if (f.loss >= n.hp) continue;
        c = child(w.beast.id + ' ' + (floor + 1) + ':' + (id % CELLS), HASH[id]);
        c.hp -= f.loss; c.gold += w.beast.gold; c.light += w.beast.light;
        if (w.beast.lord && TOWER[floor].zone === this.zone) c.won = true;
      } else continue;
      c.edge = n.edge.filter((e) => e !== id);
      this.floodFrom(c, [id]); this.gates(c);
      this.judge(c);
    }
    return out;
  }
  /** Opens every gate in reach whose guards are beaten, also when the hero comes to it only later. */
  private gates(n: Node): void {
    for (;;) {
      const at = n.edge.find((e) => {
        if (this.what(e).kind !== 'gate') return false;
        const floor = (e / CELLS) | 0;
        return TOWER[floor].def.guards!.every((g) => n.seen[floor * CELLS + g] && !n.edge.includes(floor * CELLS + g));
      });
      if (at === undefined) return;
      n.edge = n.edge.filter((e) => e !== at);
      this.floodFrom(n, [at]);
    }
  }
  private floodFrom(n: Node, ids: number[]): void {
    // The freed cells are floor from now on; what is beside them comes into reach.
    n.edge = [...n.edge];
    const queue: number[] = [];
    for (const id of ids) {
      const floor = (id / CELLS) | 0;
      for (const c of beside(id % CELLS)) {
        const to = floor * CELLS + c;
        if (n.seen[to]) continue;
        const v = this.what(to);
        if (v.kind === 'wall') continue;
        n.seen[to] = 1;
        if (v.kind === 'floor' || v.kind === 'crack' || v.kind === 'up' || v.kind === 'down' || takes(v)) queue.push(to);
        else if (v.kind === 'moth') n.moth = Math.max(n.moth, TOWER[floor].zone);
        else if (v.kind === 'lantern') n.lamp = Math.max(n.lamp, TOWER[floor].zone);
        else if (v.kind === 'folk') { if (v.who === 'king' && !this.from.told.king) n.keys[0]++; }
        else n.edge.push(to);
      }
    }
    if (queue.length) this.flood(n, queue);
  }

  /** The whole search, or `slice` positions of it at a time: call again until `done`. */
  begin(): Search { return { nodes: [this.root()], best: null, wins: 0, tried: 0, done: false, at: 0, next: new Map() }; }
  step(q: Search, slice = Infinity): void {
    const next = q.next;
    for (let i = 0; i < slice && q.at < q.nodes.length; i++) for (const c of this.next(q.nodes[q.at++])) {
      q.tried++;
      if (c.won) { q.wins++; q.ends?.push(c); if (!q.best || c.hp > q.best.hp) q.best = c; continue; }
      const same = next.get(c.hash);
      if (!same) next.set(c.hash, [c]);
      else if (!same.some((o) => o.hp >= c.hp && o.atk >= c.atk && o.def >= c.def)) next.set(c.hash, [...same.filter((o) => !(c.hp >= o.hp && c.atk >= o.atk && c.def >= o.def)), c]);
    }
    if (q.at < q.nodes.length) return;
    const all = [...next.values()].flat();
    all.sort((a, b) => b.value - a.value);
    q.nodes = all.slice(0, this.width); q.at = 0; q.next = new Map();
    q.done = !q.nodes.length;
  }
  all(everyEnd = false): Search { const q = this.begin(); if (everyEnd) q.ends = []; while (!q.done) this.step(q); return q; }
}
const FREE: What = { kind: 'floor' };
export const way = (n: Node | null): string[] => { const l: string[] = []; for (; n?.last; n = n.last) l.unshift(n.act); return l; };

/** A position of the search as a climb, with the hero on the floor where the zone begins. */
export function asState(n: Node, from: State, zone: number): State {
  const gone = new Set(from.gone), rest = new Set(n.edge), first = TOWER.findIndex((p) => p.zone === zone);
  n.seen.forEach((v, id) => { if (!v || rest.has(id)) return; const w = TOWER[(id / CELLS) | 0].plan[id % CELLS]; if (takes(w) || /^(beast|door|gate|crack)$/.test(w.kind)) gone.add(id); });
  const met = from.told.king || n.seen.some((v, id) => !!v && id < CELLS && TOWER[0].plan[id].kind === 'folk') ? 1 : 0;
  return { ...from, hp: n.hp, atk: n.atk, def: n.def, gold: n.gold, light: n.light, keys: [...n.keys], bought: n.bought, lit: n.lit, gone: [...gone], floor: first, top: first, cell: zone ? TOWER[first].plan.findIndex((w) => w.kind === 'down') : from.cell, told: { ...from.told, king: met } };
}

/** The climb after a zone: its lord is beaten and the hero waits beside the next stairs. */
export function toState(n: Node, from: State, zone: number): State {
  const s = asState(n, from, zone), last = TOWER.reduce((m, p, f) => (p.zone === zone ? f : m), 0), floor = TOWER[last + 1] ? last + 1 : last;
  for (const p of TOWER) for (const w of p.plan) if (w.kind === 'beast' && w.beast.lord && p.zone <= zone) s.told[w.beast.id] = 1;
  return { ...s, floor: floor, top: floor, cell: TOWER[floor].plan.findIndex((w) => w.kind === 'down') };
}
