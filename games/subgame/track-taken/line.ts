// Track Ahead Taken, the rules without pictures: four trains on one net of single lines, three plates each.
// Everything runs in small steps of the same length, and a claim is only a train and a line: enough for playing over a network later.

/** Two ends and how many beats of two seconds a train needs. `via`: points the line bends through. */
export interface Line { a: number; b: number; beats: number; via?: readonly (readonly [number, number])[] }
export interface Net { spots: readonly (readonly [number, number])[]; lines: readonly Line[] }
const l = (a: number, b: number, beats: number, ...via: [number, number][]): Line => ({ a: a, b: b, beats: beats, via: via });
export const NETS: readonly Net[] = [
  { spots: [[-520, -20], [-270, 210], [270, 210], [520, -20], [270, -250], [-270, -250]], lines: [l(0, 1, 3, [-470, 130]), l(1, 2, 3, [0, 246]), l(2, 3, 3, [470, 130]), l(3, 4, 3, [470, -170]), l(4, 5, 3, [0, -286]), l(5, 0, 3, [-470, -170]), l(0, 3, 4)] },
  { spots: [[-520, 180], [-175, 200], [175, 200], [520, 180], [-520, -220], [-175, -240], [175, -240], [520, -220]], lines: [l(0, 1, 3), l(1, 2, 3), l(2, 3, 3), l(4, 5, 3), l(5, 6, 3), l(6, 7, 3), l(0, 4, 2, [-560, -20]), l(1, 5, 2, [-140, -20]), l(2, 6, 2, [140, -20]), l(3, 7, 2, [560, -20])] },
  { spots: [[-570, 30], [-430, 225], [-235, 70], [235, 70], [430, 225], [570, 30], [-150, -150], [150, -150], [0, -295]], lines: [l(0, 1, 2, [-540, 145]), l(1, 2, 3, [-300, 185]), l(0, 2, 3, [-400, 0]), l(2, 3, 2), l(3, 4, 3, [300, 185]), l(4, 5, 3, [540, 145]), l(3, 5, 3, [400, 0]), l(0, 6, 4, [-520, -150], [-330, -200]), l(7, 5, 4, [330, -200], [520, -150]), l(6, 7, 2), l(7, 8, 2, [105, -245]), l(6, 8, 2, [-105, -245])] },
  { spots: [[0, 95], [0, -115], [-230, 195], [-450, 95], [-450, -115], [-230, -215], [230, 195], [450, 95], [450, -115], [230, -215]], lines: [l(0, 1, 2), l(0, 2, 2), l(2, 3, 2), l(3, 4, 2), l(4, 5, 2), l(5, 1, 2), l(0, 6, 2), l(6, 7, 2), l(7, 8, 2), l(8, 9, 2), l(9, 1, 2), l(2, 6, 4, [0, 262]), l(4, 8, 5, [-420, -285], [0, -318], [420, -285])] },
];
/** beats of daydreaming: how often a driver lets a chance pass. fix: lines under repair. */
export interface Stage { net: number; goal: number; dream: number; fix: number }
export const STAGES: readonly Stage[] = [
  { net: 0, goal: 4, dream: 0.5, fix: 0 }, { net: 0, goal: 5, dream: 0.42, fix: 0 }, { net: 0, goal: 5, dream: 0.34, fix: 0 },
  { net: 1, goal: 5, dream: 0.38, fix: 0 }, { net: 1, goal: 6, dream: 0.3, fix: 0 }, { net: 1, goal: 6, dream: 0.24, fix: 0 },
  { net: 2, goal: 6, dream: 0.28, fix: 0 }, { net: 2, goal: 7, dream: 0.26, fix: 0 }, { net: 2, goal: 7, dream: 0.22, fix: 0 },
  { net: 3, goal: 7, dream: 0.24, fix: 0 }, { net: 3, goal: 8, dream: 0.18, fix: 1 }, { net: 3, goal: 9, dream: 0.12, fix: 2 },
];
export const BEAT = 2, HAND = 3, LOAD = 4, READY = 6, FIX = 40, WARN = 10, STEP = 1 / 30;

/** How somebody drives: plates out at once, beats a taken line counts more, share of chances missed. */
export interface Way { hold: number; shy: number; dream: number }
/** The three others, always the same: Hasty one plate and any way round, Full all three, Slow two and never a detour. */
export const WAYS: readonly Omit<Way, 'dream'>[] = [{ hold: 2, shy: 3 }, { hold: 1, shy: 7 }, { hold: 3, shy: 3 }, { hold: 2, shy: 0 }];
export type News = { what: 'claim' | 'back' | 'go' | 'pass' | 'home' | 'fix' | 'warn' | 'wait' | 'over'; who: number; line: number; at: number };
export interface Train { spot: number; from: number; line: number; done: number; need: number; plates: number[]; load: number; aim: number; got: number; wait: number; waited: number; human: boolean; way: Way; think: number; dream: number; slow: boolean }
export type Answer = 'ok' | 'back' | 'taken' | 'fixing' | 'far' | 'none' | 'under';

export function rng(seed: number): () => number { let s = seed >>> 0 || 1; return () => { s = Math.imul(s ^ (s >>> 15), 2246822519) + 0x6d2b79f5 | 0; let t = Math.imul(s ^ (s >>> 13), 3266489917); t ^= t >>> 16; return (t >>> 0) / 4294967296; }; }

export class Race {
  readonly net: Net; readonly goal: number; readonly trains: Train[] = []; readonly owner: number[]; readonly news: News[] = [];
  /** Lines closed now, and those that come next. */
  shut: number[] = []; next: number[] = []; t = 0; over = false; running = false;
  /** The longest anybody human stood still because a line was taken. */
  worst = { who: -1, line: -1, by: -1, time: 0, at: 0, free: [] as number[] };
  private rand: () => number; private fixes: number; private clock = FIX; private ends: number[][];
  constructor(net: number, goal: number, seed: number, ways: readonly { human: boolean; way: Way }[], fixes = 0) {
    this.net = NETS[net]; this.goal = goal; this.rand = rng(seed); this.owner = this.net.lines.map(() => -1); this.fixes = fixes; this.ends = this.net.spots.map((_, i) => this.net.lines.map((_l, j) => j).filter((j) => this.net.lines[j].a === i || this.net.lines[j].b === i));
    const free = this.net.spots.map((_, i) => i); ways.forEach((w, i) => { const s = free.splice(Math.floor(this.rand() * free.length), 1)[0]; this.trains.push({ spot: s, from: -1, line: -1, done: 0, need: 1, plates: [], load: READY, aim: -1, got: 0, wait: 0, waited: 0, human: w.human, way: w.way, think: 0.4 + i * 0.45, dream: 0, slow: false }); }); for (const t of this.trains) t.aim = this.pick(t.spot, -1);
    if (fixes) { this.shut = this.closing(fixes); this.next = []; }
  }
  far(line: number, spot: number): number { const e = this.net.lines[line]; return e.a === spot ? e.b : e.a; }
  /** Shortest ways to a spot: the beats left from everywhere. `cost` adds to a line. */
  ways(to: number, cost: (line: number) => number = () => 0): number[] { const d = this.net.spots.map(() => Infinity), left = new Set(d.keys()); d[to] = 0; while (left.size) { let u = -1; for (const i of left) if (u < 0 || d[i] < d[u]) u = i; left.delete(u); if (d[u] === Infinity) break; for (const j of this.ends[u]) { const v = this.far(j, u), n = d[u] + this.net.lines[j].beats + cost(j); if (n < d[v]) d[v] = n; } } return d; }
  private pick(spot: number, not: number): number { const d = this.ways(spot), ok = d.map((_, i) => i).filter((i) => i !== spot && i !== not && d[i] >= 4 && d[i] <= 9); return ok[Math.floor(this.rand() * ok.length)] ?? (spot + 1) % d.length; }
  /** Where the last plate leads to. */
  front(i: number): number { const t = this.trains[i]; let s = t.line >= 0 ? this.far(t.line, t.from) : t.spot; for (const p of t.plates) if (p !== t.line) s = this.far(p, s); return s; }
  /** Lines that can be asked for next. */
  open(i: number): number[] { return this.ends[this.front(i)].filter((j) => !this.trains[i].plates.includes(j)); }
  out(i: number): number { return this.trains[i].plates.length; }
  claim(i: number, line: number): Answer {
    const t = this.trains[i]; if (this.over) return 'none';
    if (t.plates.includes(line)) { if (line === t.line) return 'under'; const k = t.plates.indexOf(line); for (const p of t.plates.splice(k)) { this.owner[p] = -1; this.news.push({ what: 'back', who: i, line: p, at: 0 }); } return 'back'; }
    if (!this.open(i).includes(line)) return 'far'; if (this.shut.includes(line)) return 'fixing'; if (this.owner[line] >= 0) return 'taken'; if (t.plates.length >= HAND) return 'none';
    t.plates.push(line); this.owner[line] = i; this.news.push({ what: 'claim', who: i, line: line, at: 0 }); return 'ok';
  }
  /** Takes the farthest plate back. */
  recall(i: number): Answer { const p = this.trains[i].plates; return p.length && p[p.length - 1] !== this.trains[i].line ? this.claim(i, p[p.length - 1]) : 'none'; }
  /** The next line on the quickest free way to a spot. */
  toward(i: number, to: number, shy = 3): number { const f = this.front(i); if (f === to) return -1; const d = this.ways(to, (j) => this.shut.includes(j) ? 30 : this.owner[j] >= 0 && this.owner[j] !== i ? shy : 0); let best = -1, least = Infinity; for (const j of this.open(i)) { const v = d[this.far(j, f)] + this.net.lines[j].beats + (this.shut.includes(j) ? 30 : this.owner[j] >= 0 ? shy : 0); if (v < least) { least = v; best = j; } } return best; }
  private think(i: number): void { const t = this.trains[i]; t.dream = 0; if (this.rand() < t.way.dream) { t.dream = BEAT; return; } while (t.plates.length < t.way.hold) { const j = this.toward(i, t.aim, t.way.shy); if (j < 0 || this.claim(i, j) !== 'ok') break; } }
  private closing(n: number): number[] { const ok = this.net.lines.map((_, j) => j).filter((j) => !this.shut.includes(j)), out: number[] = []; for (let g = 0; g < 80 && out.length < n; g++) { const j = ok[Math.floor(this.rand() * ok.length)]; if (out.includes(j)) continue; const seen = new Set([0]), todo = [0]; while (todo.length) { const u = todo.pop() as number; for (const e of this.ends[u]) if (e !== j && !out.includes(e)) { const v = this.far(e, u); if (!seen.has(v)) { seen.add(v); todo.push(v); } } } if (seen.size === this.net.spots.length) out.push(j); } return out; }

  step(dt = STEP): void {
    if (this.over || !this.running) return; this.t += dt;
    if (this.fixes) { this.clock -= dt; if (this.clock <= WARN && !this.next.length) { this.next = this.closing(this.fixes); for (const j of this.next) this.news.push({ what: 'warn', who: -1, line: j, at: 0 }); } if (this.clock <= 0) { this.clock = FIX; this.shut = this.next; this.next = []; for (const j of this.shut) { const o = this.owner[j]; if (o >= 0 && this.trains[o].line !== j) this.claim(o, j); this.news.push({ what: 'fix', who: -1, line: j, at: 0 }); } } }
    for (let i = 0; i < this.trains.length; i++) {
      const t = this.trains[i]; if (!t.human) { t.think -= dt; if (t.think <= 0) { t.think += BEAT; this.think(i); } }
      if (t.line >= 0) { t.done += dt; if (t.done >= t.need) { t.spot = this.far(t.line, t.from); this.owner[t.line] = -1; t.plates.shift(); t.line = -1; t.wait = 0; if (t.spot === t.aim) this.home(i); else { if (!t.plates.length) t.think = Math.min(t.think, 0.2); this.news.push({ what: 'pass', who: i, line: -1, at: t.spot }); } if (this.over) return; } }
      else if (t.load > 0) t.load -= dt;
      if (t.line < 0 && t.load <= 0) {
        if (t.plates.length) { const j = t.plates[0]; t.from = t.spot; t.line = j; t.done = 0; t.slow = t.plates.length >= HAND; t.need = this.net.lines[j].beats * BEAT + (t.slow ? BEAT : 0); this.news.push({ what: 'go', who: i, line: j, at: t.spot }); }
        else { if (t.wait === 0) this.news.push({ what: 'wait', who: i, line: -1, at: t.spot }); t.wait += dt; t.waited += dt; if (t.human && t.wait > this.worst.time) { const j = this.toward(i, t.aim, 0); this.worst = { who: i, line: j, by: j >= 0 ? this.owner[j] : -1, time: t.wait, at: this.t, free: this.free(i) }; } }
      }
    }
  }
  /** The quickest way that is not taken just now. */
  private free(i: number): number[] { const t = this.trains[i], out: number[] = []; const d = this.ways(t.aim, (j) => this.owner[j] >= 0 || this.shut.includes(j) ? 99 : 0); let s = t.spot; if (d[s] >= 99) return []; while (s !== t.aim && out.length < 9) { let b = -1; for (const j of this.ends[s]) if (this.owner[j] < 0 && !this.shut.includes(j) && Math.abs(d[this.far(j, s)] + this.net.lines[j].beats - d[s]) < 0.01) b = j; if (b < 0) return []; out.push(b); s = this.far(b, s); } return out; }
  private home(i: number): void { const t = this.trains[i]; t.got++; for (const p of t.plates.splice(0)) { this.owner[p] = -1; } this.news.push({ what: 'home', who: i, line: -1, at: t.spot }); if (t.got >= this.goal) { this.over = true; this.news.push({ what: 'over', who: i, line: -1, at: t.spot }); return; } t.load = LOAD; t.aim = this.pick(t.spot, t.from); }
  /** Who is ahead: homes first, then the way that is left. */
  standing(): number[] { const left = this.trains.map((t) => { const d = this.ways(t.aim); return t.line >= 0 ? d[this.far(t.line, t.from)] + (t.need - t.done) / BEAT : d[t.spot]; }); return this.trains.map((_, i) => i).sort((a, b) => this.trains[b].got - this.trains[a].got || left[a] - left[b] || a - b); }
}
