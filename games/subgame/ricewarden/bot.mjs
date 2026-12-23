// Players for the checks. Not people, but a measure: "good" looks often and seldom errs, "fair" is slower and sometimes
// forgets a board, "poor" is a beginner, "water" only moves boards, "still" never touches anything.
import { BUGS, DEVICES, LEVELS, STEP, price } from './rules.ts';

export const PLAYERS = {
  good: { every: 0.6, slip: 0.03, builds: true, save: true },
  fair: { every: 1.6, slip: 0.12, builds: true, save: true },
  poor: { every: 4, slip: 0.35, builds: true, save: false },
  water: { every: 0.8, slip: 0.05, builds: false, save: true },
  towers: { every: 1e9, slip: 0, builds: true, save: false },
  still: { every: 1e9, slip: 0, builds: false, save: false },
};
export class Bot {
  constructor(nature, seed) { this.n = nature; this.q = seed * 7919 + 13; this.wait = 0; this.shop = 0; }
  rnd() { this.q = (this.q * 48271) % 2147483647; return this.q / 2147483647; }
  /** What water in this ditch would do: insects it reaches, fields that thirst. */
  worth(g, r, seen = new Set()) {
    if (seen.has(r)) return { threat: 0, near: 99, thirst: 0 };
    seen.add(r);
    let threat = 0, near = 99, thirst = 0;
    for (const w of g.bugs) if (w.run === r && !w.gone && w.def.stand < 5) { threat += w.grip / w.def.stand; near = Math.min(near, w.at); }
    const to = r.to;
    if (to.def.kind === 'field' && to.rice > 0) { const f = to.water / to.cap; thirst += f < 0.25 ? 3 : f < 0.5 ? 1 : f < 0.75 ? 0.2 : 0; }
    for (const o of to.outs) { const d = this.worth(g, o, seen); threat += d.threat * 0.8; near = Math.min(near, r.length + d.near); thirst += d.thirst * 0.6; }
    return { threat, near, thirst };
  }
  act(g) {
    if (g.wave < 0 && g.time > 4) g.order({ do: 'call' });
    this.wait -= STEP; this.shop -= STEP;
    if (this.n.builds && this.shop <= 0) { this.shop = 1.5; this.build(g); }
    if (this.wait > 0) return;
    this.wait = this.n.every * (0.7 + this.rnd() * 0.6);
    for (const n of g.nodes) {
      const gated = n.outs.filter((r) => r.gate);
      if (!gated.length) continue;
      const v = gated.map((r) => { const w = this.worth(g, r); return { r, ...w, value: w.threat * (w.near < 12 ? 1 : 0.4) + w.thirst * 1.2 }; }), best = Math.max(...v.map((o) => o.value));
      for (const o of v) {
        if (this.rnd() < this.n.slip) continue;
        let want = o.value > 0 && o.value >= best * 0.45;
        if (n.def.kind === 'pond' && this.n.save) want = (o.threat > 0 && o.near < 9) || o.thirst > 1.5 || n.water > n.cap * 0.95;
        if (want !== o.r.open) g.order({ do: 'gate', run: o.r.i });
      }
    }
  }
  build(g) {
    const soon = g.map.waves.slice(Math.max(0, g.wave), g.wave + 3).flatMap((w) => w.groups.map((q) => q.bug)), have = g.built.filter(Boolean).map((b) => b.device), can = g.map.devices;
    const need = soon.some((b) => BUGS[b].flies) && !have.includes('lamp') ? 'lamp' : soon.some((b) => b.includes('snail')) && !have.includes('ducks') ? 'ducks' : soon.some((b) => b === 'beetle' || b.includes('big')) && have.filter((d) => d === 'pump').length < 2 ? 'pump' : soon.some((b) => b.includes('mole')) && have.filter((d) => d === 'knocker').length < 2 ? 'knocker' : 'wheel';
    const pick = can.includes(need) ? need : 'wheel', free = g.built.findIndex((b) => !b);
    if (free >= 0) { if (g.money >= price(pick, 0)) g.order({ do: 'build', pad: free, device: pick }); return; }
    const b = g.built.filter((o) => o.level + 1 < LEVELS).sort((a, c) => a.level - c.level)[0];
    if (b && g.money >= price(b.device, b.level + 1)) g.order({ do: 'better', pad: b.pad });
  }
}
