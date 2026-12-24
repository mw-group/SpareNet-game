// What a chart is, how it looks for any position of its handles, and what counts as put right. No engine in here, so node can check it.
export type T3 = { en: string; ja: string; zh: string };
export const t = (en: string, ja: string, zh: string): T3 => ({ en, ja, zh });
/** Questions for the reporter: all years, how many people live there, how many were asked, each time, one by one, what else changed. */
export type Ask = 'Y' | 'P' | 'N' | 'T' | 'E' | 'C';
/** The day from which a question can be asked. */
export const ASK_DAY: Record<Ask, number> = { Y: 2, P: 3, N: 5, T: 6, E: 7, C: 10 };
export const ASKS: Ask[] = ['Y', 'P', 'N', 'T', 'E', 'C'];
/** Faults in the order in which they are met, one a day. */
export const AXIS = 0, RANGE = 1, HEADS = 2, AREA = 3, FEW = 4, SUM = 5, MEAN = 6, WIDTH = 7, TWO = 8, CAUSE = 9;

/**
 * One thing that can be changed in a chart. `u` runs from 0 to 1.
 * `up`: handle at the foot of the upright axis (1 = starts as high as in the paper, 0 = starts at zero); `side`: handle at the lower axis; `flip`: a switch with two words; `auto`: comes true by asking.
 * `good`: where it has to stand in the end, null = both are fine. `need`: only after this question.
 */
export interface Op { id: string; how: 'up' | 'side' | 'flip' | 'auto'; start: number; good: number | null; need?: Ask; fault?: number; a?: T3; b?: T3 }
export interface Series { v: number[]; lo: number; hi: number; c: number; name?: T3 }
export interface Chart {
  kind: 'bars' | 'line' | 'pics' | 'pie' | 'two'; title: T3; now: T3; answer: 0 | 1 | 2; ops: Op[]; say?: Partial<Record<Ask, T3>>; unit?: T3; unit2?: T3;
  v: number[]; lab: (T3 | string)[]; hi: number; lo?: number; /** Highest start of the upright axis. */ from?: number; flat?: boolean; show?: boolean;
  /** Other values for the same places (op `alt`). */ alt?: number[]; hi2?: number;
  /** Earlier years, put before v (op `years`). */ before?: number[]; labBefore?: string[];
  /** The same months last year (op `prev`). */ prev?: number[]; prevName?: T3; nowName?: T3;
  /** True places on the lower axis, 0 to 1 (op `width`). */ at?: number[];
  /** The last bar holds so many equal steps (op `split`). */ split?: number;
  /** Every single value (op `each` or `mid`). */ each?: number[]; hiE?: number;
  /** Second line with its own scale; `one` the common one (op `one`). */ more?: Series; one?: [number, number]; /** A third line that explains both (op `cause`). */ third?: Series;
  img?: string; per?: number; perText?: T3; share?: number; asked?: number;
}

// ───────── The picture for a position ─────────

export interface Mark { k: string; t: 'bar' | 'dot' | 'pic' | 'txt'; x: number; y: number; w: number; h: number; c: number; a: number; img?: string; s?: string | T3; size?: number; rot?: number }
export interface Wire { x: number; y: number; X: number; Y: number; c: number; a: number }
export interface View { marks: Mark[]; wires: Wire[]; ticks: { s: string; at: number; a: number }[]; right: { s: string; at: number; a: number }[]; flat: boolean; axis: boolean }
/** Width and height of the plot in the paper; places are fractions of it, y upwards. */
export const PW = 700, PH = 350;
const mix = (a: number, b: number, u: number): number => a + (b - a) * u, hold = (v: number): number => Math.max(0, Math.min(1, v));
export function nice(lo: number, hi: number, n = 4): number[] { const raw = (hi - lo) / n, p = 10 ** Math.floor(Math.log10(raw)), step = [1, 2, 2.5, 5, 10].map((k) => k * p).find((s) => s >= raw * 0.98)!, o: number[] = []; for (let v = Math.ceil(lo / step - 1e-6) * step; v <= hi + step * 0.01; v += step) o.push(+v.toFixed(4)); return o; }
export const num = (v: number): string => String(+v.toFixed(v < 10 ? 1 : 0));

export function view(c: Chart, u: Record<string, number>): View {
  const o: View = { marks: [], wires: [], ticks: [], right: [], flat: !!c.flat, axis: c.kind === 'bars' || c.kind === 'line' }, at = (id: string): number => u[id] ?? 0;
  const lo0 = c.lo ?? 0, lo = c.from !== undefined ? c.from * at('axis') : lo0; let hi = c.hi2 !== undefined ? mix(c.hi, c.hi2, at('alt')) : c.hi; if (c.hiE) hi = mix(hi, c.hiE, at('each')) ; if (at('mid') && c.hiE && c.hiE > c.hi * 3) hi = mix(hi, c.hiE / 4, at('mid'));
  let L = lo, HI = hi; if (c.one) { L = mix(lo0, c.one[0], at('one')); HI = mix(c.hi, c.one[1], at('one')); } if (c.before && c.kind === 'line') { const all = [...c.before, ...c.v]; void all; }
  const y = (v: number, a = L, b = HI): number => (v - a) / (b - a);
  if (o.axis) for (const v of nice(L, HI)) o.ticks.push({ s: num(v), at: y(v), a: hold(1.6 - Math.abs(y(v) - 0.5) * 1.2) });
  const label = (k: string, s: string | T3, x: number, a = 1, size = 26): void => { o.marks.push({ k: 'l' + k, t: 'txt', x, y: -0.075, w: 0, h: 0, c: 0, a, s, size }); };
  const val = (i: number): number => (c.alt ? mix(c.v[i], c.alt[i], at('alt')) : c.v[i]);

  if (c.kind === 'bars') {
    const old = c.before ?? [], N = old.length + c.v.length, shown = c.v.length + old.length * at('years'), all = [...old, ...c.v.map((_, i) => val(i))], labs = [...(c.labBefore ?? []), ...c.lab], w3 = c.split ? 1 + (c.split - 1) * at('split') : 1, total = shown - 1 + w3;
    const room = c.each ? 0.36 : 1;
    all.forEach((v0, i) => {
      const place = i - (N - shown), a = hold(place + 1), last = i === N - 1; if (a <= 0.02) return; let v = v0; if (c.each) v = mix(v, median(c.each), at('mid'));
      const x = ((place + (last ? w3 / 2 : 0.5)) / total) * room, w = ((last ? w3 : 1) / total) * room, col = last || c.flat ? 1 : 2;
      if (c.split && last) { const each = v / w3, thin = w / c.split; for (let q = 0; q < c.split; q++) o.marks.push({ k: `b${i}-${q}`, t: 'bar', x: x + (q - (c.split - 1) / 2) * thin, y: 0, w: thin * mix(1.02, 0.7, at('split')) * (at('split') > 0 ? 1 : 1), h: Math.max(0, y(each)), c: col, a: 1 }); }
      else o.marks.push({ k: `b${i}`, t: 'bar', x, y: 0, w: Math.min(0.24, w * (N > 4 ? 0.66 : 0.56)), h: Math.max(0, Math.min(1.04, y(v))), c: col, a });
      if (c.show) o.marks.push({ k: `v${i}`, t: 'txt', x, y: Math.min(1, y(v)) + 0.07, w: 0, h: 0, c: 0, a, s: num(v), size: 32 });
      label(`${i}`, labs[i], x, a);
    });
    if (c.each) { const n = c.each.length, a = Math.max(at('each'), at('mid')); c.each.forEach((v, i) => { const mid = n % 2 ? i === (n - 1) / 2 : i === n / 2 || i === n / 2 - 1, x = 0.45 + (i * 0.55) / n; o.marks.push({ k: `e${i}`, t: 'dot', x, y: Math.min(0.94, y(v)), w: 26, h: 26, c: mid ? 1 : 2, a }); o.marks.push({ k: `f${i}`, t: 'txt', x, y: Math.min(0.94, y(v)) + 0.075, w: 0, h: 0, c: 0, a, s: num(v), size: 22 }); }); }
  }
  if (c.kind === 'line') {
    const old = c.before ?? [], N = old.length + c.v.length, shown = c.v.length + old.length * at('years'), all = [...old, ...c.v.map((_, i) => val(i))], labs = [...(c.labBefore ?? []), ...c.lab];
    const X = (i: number): number => { const p = (i - (N - shown)) / (shown - 1), q = c.at ? mix(p, c.at[i], at('width')) : p; return 0.05 + q * 0.87; };
    const run = (vals: number[], col: number, a: number, a0: number, b0: number, key: string): void => vals.forEach((v, i) => { const al = a * hold(i - (N - shown) + 1); if (al <= 0.02) return; o.marks.push({ k: key + i, t: 'dot', x: X(i), y: y(v, a0, b0), w: 22, h: 22, c: col, a: al }); if (i) o.wires.push({ x: X(i - 1), y: y(vals[i - 1], a0, b0), X: X(i), Y: y(v, a0, b0), c: col, a: al }); });
    // Names of the lines stand in a row above the plot, each in the colour of its line.
    const tag = (s: T3, x: number, col: number, a: number, k: string, up = 1.075): void => { o.marks.push({ k, t: 'txt', x, y: up, w: 0, h: 0, c: col, a, s, size: 26 }); };
    run(all, 1, 1, L, HI, 'p'); if (c.prev) { run(c.prev, 2, at('prev'), L, HI, 'q'); tag(c.prevName!, 0.42, 2, at('prev'), 'tq'); tag(c.nowName!, 0.74, 1, at('prev'), 'tp'); }
    if (c.more) { const m = c.more, a0 = mix(m.lo, c.one![0], at('one')), b0 = mix(m.hi, c.one![1], at('one')); run(m.v, m.c, 1, a0, b0, 'm'); tag(c.nowName!, 0.42, 1, 1, 'tp'); tag(m.name!, 0.76, m.c, 1, 'tm'); for (const v of nice(a0, b0)) o.right.push({ s: num(v), at: y(v, a0, b0), a: hold(1 - at('one') * 1.4) }); }
    if (c.third) { const m = c.third, a = at('cause'); run(m.v, m.c, a, m.lo, m.hi, 'n'); tag(m.name!, 0.34, m.c, a, 'tn', 0.93); }
    labs.forEach((s, i) => { const a = hold(i - (N - shown) + 1), many = shown > 6; label(`${i}`, s, X(i), a > 0.5 ? 1 : 0, many ? 23 : 26); });
  }
  if (c.kind === 'pics') {
    const g = c.v.length, top = Math.max(...c.v), row = at('row'), most = Math.max(...c.v.map((v) => v / c.per!)), cols = most > 6 ? 5 : most > 4 ? 3 : 2, s0 = most > 6 ? 0.18 : most > 4 ? 0.29 : 0.4;
    c.v.forEach((v, i) => {
      const x = (i + 0.5) / g, n = Math.round(v / c.per!), big = (v / top) * 0.94, k = 1 - row; o.marks.push({ k: `g${i}`, t: 'pic', img: c.img, x, y: 0, w: big * PH, h: big * PH, c: 0, a: hold(k * 1.6) });
      const lines = Math.ceil(n / cols); for (let q = 0; q < n; q++) { const r = Math.floor(q / cols), inRow = Math.min(cols, n - r * cols), px = x + (((q % cols) - (inRow - 1) / 2) * s0 * PH * 1.02) / PW, py = r * s0 * 1.02; void lines; o.marks.push({ k: `s${i}-${q}`, t: 'pic', img: c.img, x: mix(x, px, row), y: mix(0, py, row), w: s0 * PH, h: s0 * PH, c: 0, a: hold(row * 1.6 - 0.3) }); }
      label(`${i}`, c.lab[i], x);
    });
    if (c.perText) o.marks.push({ k: 'per', t: 'txt', x: 0.5, y: 1.04, w: 0, h: 0, c: 0, a: row, s: c.perText, size: 24 });
  }
  if (c.kind === 'pie') {
    const few = at('few'), cx = mix(0.5, 0.3, few), n = Math.round(c.share! / 5); for (let q = 0; q < 20; q++) o.marks.push({ k: `w${q}`, t: 'pic', img: q < n ? 'wedge_a' : 'wedge_b', x: cx, y: 0.5, w: 350, h: 350, c: 0, a: 1, rot: -q * 18 }); o.marks.push({ k: 'pc', t: 'txt', x: cx, y: 0.5, w: 0, h: 0, c: 0, a: 1, s: `${c.share}%`, size: 54 });
    if (c.asked! <= 8) { const yes = Math.round((c.share! / 100) * c.asked!), cols = Math.ceil(c.asked! / 2); for (let q = 0; q < c.asked!; q++) o.marks.push({ k: `h${q}`, t: 'pic', img: q < yes ? 'hand_up' : 'hand_no', x: 0.66 + (((q % cols) - (cols - 1) / 2) * 0.34) / cols + 0.12, y: 0.52 - Math.floor(q / cols) * 0.46, w: 118, h: 150, c: 0, a: few }); }
  }
  if (c.kind === 'two') {
    const one = at('one'), m = c.more!, box = (vals: number[], hi1: number, x0: number, col: number, k: string, name: T3): void => { vals.forEach((v, i) => { const x = x0 + 0.1 + i * 0.17, a = hold(1 - one * 1.5), h = (v / hi1) * 0.8; o.marks.push({ k: `${k}${i}`, t: 'bar', x, y: 0, w: 0.11, h, c: col, a }); o.marks.push({ k: `${k}v${i}`, t: 'txt', x, y: h + 0.07, w: 0, h: 0, c: 0, a, s: num(v), size: 27 }); label(`${k}${i}`, c.lab[i], x, a); }); o.marks.push({ k: `${k}n`, t: 'txt', x: x0 + 0.185, y: 1.02, w: 0, h: 0, c: col, a: hold(1 - one * 1.5), s: name, size: 27 }); };
    box(c.v, c.hi, 0.06, 1, 'A', c.nowName!); box(m.v, m.hi, 0.56, 2, 'B', m.name!); const a = hold(one * 1.5 - 0.5), wire = (vals: number[], a0: number, b0: number, col: number, k: string, name: T3): void => { o.wires.push({ x: 0.2, y: y(vals[0], a0, b0), X: 0.8, Y: y(vals[1], a0, b0), c: col, a }); vals.forEach((v, i) => o.marks.push({ k: `${k}w${i}`, t: 'dot', x: 0.2 + 0.6 * i, y: y(v, a0, b0), w: 24, h: 24, c: col, a })); o.marks.push({ k: `${k}t`, t: 'txt', x: 0.32, y: y(vals[0], a0, b0) + 0.1, w: 0, h: 0, c: col, a, s: name, size: 26 }); }; wire(c.v, 1.8, 2.6, 1, 'A', c.nowName!); wire(m.v, 1420, 1530, 2, 'B', m.name!); c.lab.forEach((s, i) => label(`z${i}`, s, 0.2 + 0.6 * i, a));
  }
  return o;
}
export const median = (v: number[]): number => { const s = [...v].sort((a, b) => a - b), n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2] + s[n / 2 - 1]) / 2; };

// ───────── Right or not ─────────

export const NEAR = 0.04;
export const stands = (op: Op, u: number): boolean => op.good === null || Math.abs(u - op.good) <= NEAR;
export const begin = (c: Chart): Record<string, number> => Object.fromEntries(c.ops.map((o) => [o.id, o.start]));
/** How many neighbours this chart can fool: one for every fault (a sound chart: one for spoiling it), one for the headline. */
export const risk = (c: Chart): number => Math.max(1, c.ops.filter((o) => o.fault !== undefined).length) + 1;
/** Neighbours fooled: every fault left in, any harm done, a wrong decision about the headline. */
export function fooled(c: Chart, u: Record<string, number>, answer: number): { chart: number; title: number; found: number[] } {
  const faults = c.ops.filter((o) => o.fault !== undefined), left = faults.filter((o) => !stands(o, u[o.id])).length, harm = c.ops.some((o) => o.fault === undefined && !stands(o, u[o.id])) ? 1 : 0;
  return { chart: Math.min(risk(c) - 1, left + harm), title: answer === c.answer ? 0 : 1, found: faults.filter((o) => stands(o, u[o.id])).map((o) => o.fault!) };
}
