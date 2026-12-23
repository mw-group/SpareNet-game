// What can be known for certain from what lies open. It serves two purposes: the boards without guessing are dealt
// until this can clear them, and the hint shows what it finds.

/** The cells round each cell. */
export function around(w: number, h: number): number[][] {
  const all: number[][] = [];
  for (let i = 0; i < w * h; i++) {
    const x = i % w, y = (i / w) | 0, l: number[] = [];
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if ((dx || dy) && x + dx >= 0 && x + dx < w && y + dy >= 0 && y + dy < h) l.push(i + dy * w + dx);
    all.push(l);
  }
  return all;
}

/** `why` are the numbers the answer follows from; empty where only the count of all mines tells it. */
export interface Found { safe: number[]; mines: number[]; why: number[] }
/** What the player sees: -1 closed, -2 known to hold a mine, 0 to 8 an open number. */
export type Seen = Int8Array;

interface Rule { cells: number[]; mines: number; from: number }

/** Cells that must be safe or must hold a mine; both lists empty when nothing is certain. `left` counts the mines not known yet. */
export function deduce(seen: Seen, near: number[][], left: number): Found {
  const rules: Rule[] = [], safe = new Set<number>(), mines = new Set<number>(), why = new Set<number>();
  // One number by itself.
  for (let i = 0; i < seen.length; i++) {
    if (seen[i] <= 0) continue;
    let need = seen[i];
    const cells: number[] = [];
    for (const j of near[i]) if (seen[j] === -1) cells.push(j); else if (seen[j] === -2) need--;
    if (!cells.length) continue;
    if (need === 0) { for (const c of cells) safe.add(c); why.add(i); } else if (need === cells.length) { for (const c of cells) mines.add(c); why.add(i); } else rules.push({ cells, mines: need, from: i });
  }
  if (safe.size || mines.size) return pack(safe, mines, why);
  // Two numbers beside each other: what one sees more than the other.
  const by = new Map<number, Rule[]>();
  for (const r of rules) for (const c of r.cells) { const l = by.get(c); if (l) l.push(r); else by.set(c, [r]); }
  for (const a of rules) {
    const tried = new Set<Rule>([a]);
    for (const c of a.cells) for (const b of by.get(c)!) {
      if (tried.has(b)) continue;
      tried.add(b);
      const only = b.cells.filter((x) => !a.cells.includes(x)), rest = a.cells.length - (b.cells.length - only.length), more = b.mines - a.mines;
      // Every mine of `a` may lie in the shared cells, so `only` holds at least `more` mines.
      if (!only.length || more !== only.length) { if (rest || !only.length || more) continue; for (const x of only) safe.add(x); } else {
        for (const x of only) mines.add(x);
        // Then all of a's mines are in the shared part and the rest of its cells is free.
        for (const x of a.cells) if (!b.cells.includes(x)) safe.add(x);
      }
      why.add(a.from); why.add(b.from);
    }
    if (safe.size || mines.size) return pack(safe, mines, why);
  }
  return every(seen, rules, by, left);
}
const pack = (safe: Set<number>, mines: Set<number>, why: Set<number>): Found => ({ safe: [...safe], mines: [...mines], why: [...why] });

/** Tries every way the mines can lie along the edge of what is open. */
function every(seen: Seen, rules: Rule[], by: Map<number, Rule[]>, left: number): Found {
  const none: Found = { safe: [], mines: [], why: [] };
  let budget = 60000;
  const done = new Set<number>(), groups: { cells: number[]; rules: Rule[]; ways: Map<number, { n: number; on: Float64Array }> }[] = [];
  for (const start of by.keys()) {
    if (done.has(start)) continue;
    // Cells that share a number belong together, in an order in which neighbours follow each other.
    const cells: number[] = [], own = new Set<Rule>(), queue = [start];
    done.add(start);
    for (let q = 0; q < queue.length; q++) {
      cells.push(queue[q]);
      for (const r of by.get(queue[q])!) if (!own.has(r)) { own.add(r); for (const c of r.cells) if (!done.has(c)) { done.add(c); queue.push(c); } }
    }
    const list = [...own], at = new Map(list.map((r, i) => [r, i])), of = cells.map((c) => by.get(c)!.map((r) => at.get(r)!));
    const need = list.map((r) => r.mines), open = list.map((r) => r.cells.length), set = new Uint8Array(cells.length), ways = new Map<number, { n: number; on: Float64Array }>();
    const go = (k: number, used: number): void => {
      if (budget-- <= 0 || used > left) return;
      if (k === cells.length) {
        let e = ways.get(used);
        if (!e) ways.set(used, (e = { n: 0, on: new Float64Array(cells.length) }));
        e.n++;
        for (let i = 0; i < cells.length; i++) if (set[i]) e.on[i]++;
        return;
      }
      for (let v = 0; v < 2; v++) {
        let ok = true;
        for (const r of of[k]) { need[r] -= v; open[r]--; if (need[r] < 0 || need[r] > open[r]) ok = false; }
        set[k] = v;
        if (ok) go(k + 1, used + v);
        for (const r of of[k]) { need[r] += v; open[r]++; }
      }
      set[k] = 0;
    };
    go(0, 0);
    if (budget <= 0) return none;
    groups.push({ cells, rules: list, ways });
  }
  let far = 0;
  for (let i = 0; i < seen.length; i++) if (seen[i] === -1 && !by.has(i)) far++;
  // Which numbers of mines the groups can hold together: from the front, and from the back.
  const add = (a: Set<number>, g: (typeof groups)[0]): Set<number> => { const s = new Set<number>(); for (const x of a) for (const y of g.ways.keys()) if (x + y <= left) s.add(x + y); return s; };
  const front: Set<number>[] = [new Set([0])], back: Set<number>[] = [new Set([0])];
  for (const g of groups) front.push(add(front[front.length - 1], g));
  for (let i = groups.length - 1; i >= 0; i--) back.push(add(back[back.length - 1], groups[i]));
  back.reverse();
  const fits = (n: number): boolean => left - n >= 0 && left - n <= far;
  const safe = new Set<number>(), mines = new Set<number>(), why = new Set<number>();
  groups.forEach((g, i) => {
    const can = [...g.ways].filter(([n]) => [...front[i]].some((a) => [...back[i + 1]].some((b) => fits(a + n + b))));
    if (!can.length) return;
    let some = false;
    g.cells.forEach((c, k) => {
      if (can.every(([, e]) => e.on[k] === 0)) { safe.add(c); some = true; } else if (can.every(([, e]) => e.on[k] === e.n)) { mines.add(c); some = true; }
    });
    if (some) for (const r of g.rules) if (r.cells.some((c) => safe.has(c) || mines.has(c))) why.add(r.from);
  });
  const totals = [...front[groups.length]].filter(fits);
  if (far && totals.length && (totals.every((n) => n === left) || totals.every((n) => left - n === far))) {
    const to = totals[0] === left ? safe : mines;
    for (let i = 0; i < seen.length; i++) if (seen[i] === -1 && !by.has(i)) to.add(i);
  }
  return pack(safe, mines, why);
}

/** Whether a board can be cleared from this first cell by thinking alone. */
export function clears(mine: Uint8Array, near: number[][], count: number, first: number): boolean {
  const seen = new Int8Array(mine.length).fill(-1), value = (i: number): number => { let n = 0; for (const j of near[i]) n += mine[j]; return n; };
  let closed = mine.length - count, left = count;
  const open = (from: number): void => {
    const queue = [from];
    while (queue.length) {
      const i = queue.pop()!;
      if (seen[i] !== -1) continue;
      seen[i] = value(i); closed--;
      if (!seen[i]) for (const j of near[i]) if (seen[j] === -1) queue.push(j);
    }
  };
  open(first);
  while (closed) {
    const f = deduce(seen, near, left);
    if (!f.safe.length && !f.mines.length) return false;
    for (const i of f.mines) { seen[i] = -2; left--; }
    for (const i of f.safe) open(i);
  }
  return true;
}
