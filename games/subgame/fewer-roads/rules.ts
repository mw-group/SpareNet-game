// How the town drives, without any drawing. Every car takes the way that is quickest for itself, until nobody gains by changing.
// check-maps.mjs proves all maps with this file.

export interface Town {
  signs: number; now: number; best: number; shut: number[][];
  roads: [number, number, number, number][];
  trips: [number, number, number][];
}
/** One way from house to house: arcs are road * 2, plus 1 when driven against the order of its two houses. */
export interface Way { trip: number; arcs: number[]; nodes: number[] }
export interface Day {
  ways: Way[];
  /** Cars on each way. */
  flow: number[];
  /** Cars and minutes on each arc. */
  load: number[]; time: number[];
  average: number;
}

export function waysOf(town: Town, shut: readonly number[]): Way[] {
  const all: Way[] = [];
  town.trips.forEach(([from, to], trip) => {
    const go = (at: number, arcs: number[], nodes: number[]): void => {
      if (at === to) { all.push({ trip: trip, arcs: arcs, nodes: nodes }); return; }
      town.roads.forEach(([a, b], r) => {
        if (shut.includes(r) || (a !== at && b !== at)) return;
        const next = a === at ? b : a;
        if (!nodes.includes(next)) go(next, [...arcs, r * 2 + (a === at ? 0 : 1)], [...nodes, next]);
      });
    };
    go(from, [], [from]);
  });
  return all;
}
/** The first trip that has no way left, or -1. */
export function cutOff(town: Town, shut: readonly number[]): number {
  const ways = waysOf(town, shut);
  return town.trips.findIndex((_t, i) => !ways.some((w) => w.trip === i));
}

const minutes = (time: number[], w: Way): number => w.arcs.reduce((s, a) => s + time[a], 0);

/** What a given spread of the cars means for every road and for the whole town. */
export function measure(town: Town, ways: Way[], flow: number[]): Day {
  const load = new Array<number>(town.roads.length * 2).fill(0);
  ways.forEach((w, i) => { for (const a of w.arcs) load[a] += flow[i]; });
  const time = load.map((x, a) => town.roads[a >> 1][2] + town.roads[a >> 1][3] * x);
  let sum = 0, cars = 0;
  ways.forEach((w, i) => { sum += flow[i] * minutes(time, w); cars += flow[i]; });
  return { ways: ways, flow: flow, load: load, time: time, average: sum / cars };
}

/** Where the cars settle. */
export function settle(town: Town, shut: readonly number[]): Day {
  const ways = waysOf(town, shut), flow = ways.map(() => 0);
  town.trips.forEach(([, , n], t) => { flow[ways.findIndex((w) => w.trip === t)] = n; });
  const slow = (a: number): number => town.roads[a >> 1][3];
  const load = measure(town, ways, flow).load, cost = (w: Way): number => w.arcs.reduce((s, a) => s + town.roads[a >> 1][2] + slow(a) * load[a], 0);
  for (let round = 0; round < 3000; round++) {
    let moved = 0;
    town.trips.forEach((_t, t) => {
      const mine = ways.map((_w, i) => i).filter((i) => ways[i].trip === t);
      for (const i of mine) {
        if (flow[i] <= 0) continue;
        let best = mine[0], low = Infinity;
        for (const j of mine) { const c = cost(ways[j]); if (c < low - 1e-9) { low = c; best = j; } }
        const gap = cost(ways[i]) - low;
        if (gap < 1e-7 || best === i) continue;
        // Move just as many cars as make both ways equally long.
        const bend = ways[i].arcs.filter((a) => !ways[best].arcs.includes(a)).concat(ways[best].arcs.filter((a) => !ways[i].arcs.includes(a))).reduce((s, a) => s + slow(a), 0);
        const n = Math.min(flow[i], bend > 0 ? gap / bend : flow[i]);
        flow[i] -= n; flow[best] += n; moved += n;
        for (const a of ways[i].arcs) load[a] -= n;
        for (const a of ways[best].arcs) load[a] += n;
      }
    });
    if (moved < 1e-6) break;
  }
  return measure(town, ways, flow);
}

/** Every way to put up to `signs` signs that leaves nobody stranded, with the average it leads to; quickest first. */
export function everyShut(town: Town, signs: number): { shut: number[]; average: number }[] {
  const all: { shut: number[]; average: number }[] = [], n = town.roads.length;
  const test = (shut: number[]): void => { if (cutOff(town, shut) < 0) all.push({ shut: shut, average: settle(town, shut).average }); };
  for (let i = 0; i < n; i++) { test([i]); if (signs > 1) for (let j = i + 1; j < n; j++) test([i, j]); }
  return all.sort((a, b) => a.average - b.average);
}

/** Good enough: the best there is, plus a little. */
export const goalOf = (town: Town): number => town.best + 0.2;

/** The road the old driver names: first the one that belongs to every answer. */
export const clue = (town: Town, second: boolean): number => town.shut[0][second && town.signs > 1 ? 1 : 0];

/** Cars that were on a way that is shut now stand before the sign and take, for the moment, the way that looks quickest. */
export function carry(town: Town, before: Day, shut: readonly number[]): Day {
  const ways = waysOf(town, shut), flow = ways.map(() => 0);
  before.ways.forEach((w, i) => {
    if (before.flow[i] <= 0) return;
    let k = ways.findIndex((v) => v.trip === w.trip && v.arcs.length === w.arcs.length && v.arcs.every((a, j) => a === w.arcs[j]));
    if (k < 0) {
      let low = Infinity;
      ways.forEach((v, j) => { if (v.trip === w.trip) { const c = minutes(before.time, v); if (c < low) { low = c; k = j; } } });
    }
    flow[k] += before.flow[i];
  });
  return measure(town, ways, flow);
}
/** Between two days on the same map: k from 0 to 1. */
export const between = (town: Town, a: Day, b: Day, k: number): Day => measure(town, b.ways, b.flow.map((v, i) => a.flow[i] + (v - a.flow[i]) * k));
