// Echo Lap, a driver: finds the line, rides in the wind, passes, takes plates that are planned. Drives the old grey car, the car on the title, and all runs of check.mjs.
import { bend, CAR, half, inside, middle, plateX, Race, WIDE, WIND, type Kit, type Lap, type Track } from './rules';

/** `plan`: lap and plate; `shaky` 0 to 1: how late and how uneven the hand is. */
export function driver(r: Race, plan: [number, number][], shaky = 0, rnd: () => number = () => 0.5): () => number {
  let aim = r.x, think = 0, wob = 0, side = 1; const t = r.t;
  return () => {
    if (--think <= 0) {
      think = 3 + Math.round(shaky * 16 * rnd()); wob = (rnd() - 0.5) * shaky * 60;
      const ahead = r.s + r.v * 0.22, w = half(t, ahead), look = r.s + r.v * 0.7, k = bend(t, look); let off = k * (w - 46);
      if (t.salt && r.laps.length) { const l = r.laps[r.laps.length - 1]; let lo = 0; while (lo < l.s.length - 1 && l.s[lo] < ahead) lo += 8; off = l.x[Math.min(lo, l.x.length - 1)] - middle(t, l.s[Math.min(lo, l.s.length - 1)]); }
      let must = false;
      for (const [a, o] of [...(t.pools ?? []), ...(t.crates ?? []), ...r.wet.filter((q) => q.lap < r.lap).map((q) => [q.s, q.x] as [number, number])]) if (a > r.s && a - r.s < 30 && Math.abs(off - o) < 78) { off = o > 0 ? o - 92 : o + 92; must = true; }
      const e = r.echoes.filter((q) => q.on && q.s > r.s - (q.passed ? 9 : 5) && q.s - r.s < WIND[1] + 8).sort((a, b) => a.s - b.s)[0];
      if (e && !must) { const d = e.s - r.s, ox = r.echoX(e) - middle(t, e.s); if (d > CAR + 5) off = Math.max(-w + 34, Math.min(w - 34, ox)); else { if (Math.abs(r.x - r.echoX(e)) < 30) side = ox > 0 ? -1 : 1; else side = Math.sign(r.x - r.echoX(e)) || 1; if (ox + side * 72 > w - 14 || ox + side * 72 < 14 - w) side = -side; off = ox + side * 72; } }
      const lane = [...(t.splits ?? []).map((q, i) => ({ at: q.at, len: q.len, i: i }))].find((q) => inside(look + 14, q.at, q.len + 14) || inside(r.s, q.at, q.len));
      if (lane && r.way < 0) { const q = t.splits![lane.i], wait = (q.at - r.s) / Math.max(10, r.v), open = q.kind === 'mill' && r.until[lane.i] < r.time + wait ? !r.sweeps(r.time + wait) : q.kind === 'table' ? r.free(lane.i) : r.until[lane.i] > r.time + wait; off = (open ? q.side : -q.side) * 94; }
      else if (r.way >= 0) off = r.x - middle(t, r.s);
      const fork = (t.forks ?? []).find((q) => inside(look + 14, q[0], q[1] + 14)); if (fork && r.way < 0) off = e ? Math.max(-128, Math.min(128, Math.round((r.echoX(e) - middle(t, e.s)) / 128) * 128)) : 0;
      aim = middle(t, ahead) + off + wob;
      for (const [lap, p] of plan) { const q = t.plates?.[p]; if (q && lap === r.lap && q.at > r.s - 1 && q.at - r.s < 26 + shaky * 10) aim = plateX(t, p) + wob * 0.4; }
    }
    return aim;
  };
}
export function run(t: Track, kit: Kit, plan: [number, number][], shaky = 0, rnd?: () => number, guest?: Lap | null): Race { const r = new Race(t, kit, guest ?? null), d = driver(r, plan, shaky, rnd); for (let i = 0; i < 60 * 60 * 6 && !r.over; i++) r.tick(d()); return r; }
/** One lap that presses these plates: the old grey car. */
export function greyLap(t: Track, plates: number[]): Lap { return run({ ...t, laps: 1 }, { parts: [0, 0, 0, 0], gear: [] }, plates.map((p) => [0, p] as [number, number])).laps[0]; }
export const width = WIDE;
