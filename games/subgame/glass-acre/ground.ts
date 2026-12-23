// The ground in the box: a grid of cells that fall, slide, flow, soak and come to rest. Plain numbers, no drawing, no engine.
// Row 0 is at the top. What does not move costs nothing: only tiles of 8 x 8 cells that were touched are worked on.

/** The box is full when a heap comes this near to the lid: whoever stands on it needs room for the head. */
const ROOM = 16;
export const W = 280, H = 130;
export const AIR = 0, EARTH = 1, SAND = 2, STONE = 3, WATER = 4, SNOW = 5, SOLID = 6;
/** Walls, roofs and bridges: solid, but painted by their own picture. */
export const BUILT = 7;
const T = 8, TW = Math.ceil(W / T), TH = Math.ceil(H / T);
/** The most moisture a cell of earth holds; it falls by one from cell to cell, so a pond wets the earth this far around. */
export const WET = 24;

export class Ground {
  readonly mat = new Uint8Array(W * H);
  /** Moisture of earth and sand. */
  readonly wet = new Uint8Array(W * H);
  /** How high the grass stands on a cell of earth, 0 to 8. It holds the earth together. */
  readonly grass = new Uint8Array(W * H);
  /** The grain's own shade; it travels with the grain. */
  readonly tone = new Uint8Array(W * H);
  /** Tiles that have to be painted anew; whoever paints sets them back. */
  readonly dirty = new Uint8Array(TW * TH).fill(1);
  /** Tiles paint.ts still has to look at again because water changed. */
  again = 0;
  private awake = new Uint8Array(TW * TH).fill(1);
  private next = new Uint8Array(TW * TH).fill(1);
  private moved = new Uint32Array(W * H);
  private tick = 1;
  private flowing = true;
  private seed = 1234567;
  private seen = new Uint32Array(W * H);
  private mark = 0;
  private stack = new Int32Array(W * H);
  private tops = new Int32Array(W * H);

  static readonly tiles = { size: T, across: TW, down: TH };

  rnd(): number { let s = this.seed; s ^= s << 13; s ^= s >>> 17; s ^= s << 5; this.seed = s; return (s >>> 0) / 4294967296; }
  at(x: number, y: number): number { return x < 0 || y < 0 || x >= W || y >= H ? SOLID : this.mat[y * W + x]; }
  wake(x: number, y: number): void {
    const x0 = Math.max(0, (x - 1) >> 3), x1 = Math.min(TW - 1, (x + 1) >> 3), y0 = Math.max(0, (y - 1) >> 3), y1 = Math.min(TH - 1, (y + 1) >> 3);
    for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) { this.next[j * TW + i] = 1; this.dirty[j * TW + i] = 1; }
  }
  set(x: number, y: number, m: number, tone = (this.rnd() * 256) | 0): void {
    if (x < 0 || y < 0 || x >= W || y >= H) return;
    const i = y * W + x;
    if (m === WATER || this.mat[i] === WATER) this.flowing = true;
    this.mat[i] = m; this.tone[i] = tone; this.wet[i] = 0; this.grass[i] = 0;
    this.wake(x, y);
  }
  wakeAll(): void { this.next.fill(1); this.dirty.fill(1); this.flowing = true; }
  /** True while anything still moves. */
  get busy(): boolean { return this.flowing || this.awake.includes(1) || this.next.includes(1); }

  private swap(a: number, b: number, bx: number, by: number, ax: number, ay: number): void {
    const { mat, wet, grass, tone } = this;
    let t = mat[a]; mat[a] = mat[b]; mat[b] = t;
    t = wet[a]; wet[a] = wet[b]; wet[b] = t;
    t = tone[a]; tone[a] = tone[b]; tone[b] = t;
    grass[a] = 0; grass[b] = 0;
    this.moved[b] = this.tick; this.moved[a] = this.tick;
    this.wake(ax, ay); this.wake(bx, by);
  }

  /** One step: everything loose moves by at most one cell down. */
  step(): void {
    this.tick++;
    const t = this.awake; this.awake = this.next; this.next = t; t.fill(0);
    const { mat, awake, moved, tick } = this, right = (tick & 1) === 0;
    for (let ty = TH - 1; ty >= 0; ty--) {
      let any = false;
      for (let tx = 0; tx < TW; tx++) if (awake[ty * TW + tx]) { any = true; break; }
      if (!any) continue;
      for (let y = Math.min(H, ty * T + T) - 1; y >= ty * T; y--) {
        for (let k = 0; k < TW; k++) {
          const tx = right ? k : TW - 1 - k;
          if (!awake[ty * TW + tx]) continue;
          const x0 = tx * T, x1 = Math.min(W, x0 + T);
          for (let q = x0; q < x1; q++) {
            const x = right ? q : x0 + x1 - 1 - q, i = y * W + x, m = mat[i];
            if (m === AIR || m >= SOLID || moved[i] === tick) continue;
            if (m === WATER) this.flow(x, y, i); else this.fall(x, y, i, m);
          }
        }
      }
    }
    if (this.flowing && tick % 6 === 0) this.level();
  }

  private open(m: number): boolean { return m === AIR || m === WATER; }
  private fall(x: number, y: number, i: number, m: number): void {
    if (y === H - 1) return;
    const { mat } = this, d = mat[i + W];
    // Water carries what falls: it sinks at half the speed. Snow turns to water in water.
    if (d === WATER && m === SNOW) { this.set(x, y, this.rnd() < 0.5 ? WATER : AIR); return; }
    if (m === SNOW && (this.tick + x) % 3 !== 0) { if (d === AIR) this.wake(x, y); else if (this.slope(x, y, 1)) this.wake(x, y); return; }
    if (d === AIR || d === WATER) {
      if (d === WATER && ((this.tick + x) & 1)) { this.wake(x, y); return; }
      this.swap(i, i + W, x, y + 1, x, y); return;
    }
    if (this.grass[i]) return;
    const s = this.slope(x, y, m === EARTH || m === STONE ? (x * 3 + y * 5) % 7 < 4 ? 1 : 2 : 1);
    if (s) this.swap(i, i + W + s, x + s, y + 1, x, y);
  }
  /** Which way a grain slides when the drop beside it is at least `steep` cells deep: -1, 1 or 0. */
  private slope(x: number, y: number, steep: number): number {
    const first = (this.tick + x) & 1 ? 1 : -1;
    for (const s of [first, -first]) {
      if (!this.open(this.at(x + s, y))) continue;
      let ok = true;
      for (let k = 1; k <= steep && ok; k++) ok = this.open(this.at(x + s, y + k));
      if (ok) return s;
    }
    return 0;
  }

  private flow(x: number, y: number, i: number): void {
    if (y === H - 1) return;
    const { mat } = this;
    if (mat[i + W] === AIR) { this.flowing = true; this.swap(i, i + W, x, y + 1, x, y); return; }
    // Under water it presses into every hollow beside it, so that no air stays below.
    if (y > 0 && mat[i - W] === WATER) for (const s of (this.tick & 1 ? [1, -1] : [-1, 1])) if (x + s >= 0 && x + s < W && mat[i + s] === AIR) { this.flowing = true; this.swap(i, i + s, x + s, y, x, y); return; }
    // The nearest place on either side where it can go on falling; none means that it lies still.
    let best = 0, far = 40;
    for (const s of [1, -1]) {
      for (let k = 1; k < far; k++) {
        const nx = x + s * k; if (nx < 0 || nx >= W || mat[i + s * k] !== AIR) break;
        if (mat[i + s * k + W] === AIR) { best = s; far = k; break; }
      }
    }
    if (!best) return;
    const go = Math.min(3, far) * best; this.flowing = true;
    this.swap(i, i + go, x + go, y, x, y);
  }

  /** Joined water stands equally high everywhere, also on the two sides of a dam with a gap below: the highest cells move to the lowest places. */
  private level(): void {
    const { mat, seen, stack, tops } = this; let any = false; const mark = ++this.mark;
    for (let s = 0; s < W * H; s++) {
      if (mat[s] !== WATER || seen[s] === mark) continue;
      let n = 0, t = 0, low = -1, high = H; stack[n++] = s; seen[s] = mark;
      while (n) {
        const i = stack[--n], x = i % W, y = (i / W) | 0;
        if (y > 0 && mat[i - W] === AIR) { tops[t++] = i; if (y > low) low = y; if (y < high) high = y; }
        if (x > 0 && mat[i - 1] === WATER && seen[i - 1] !== mark) { seen[i - 1] = mark; stack[n++] = i - 1; }
        if (x < W - 1 && mat[i + 1] === WATER && seen[i + 1] !== mark) { seen[i + 1] = mark; stack[n++] = i + 1; }
        if (y > 0 && mat[i - W] === WATER && seen[i - W] !== mark) { seen[i - W] = mark; stack[n++] = i - W; }
        if (y < H - 1 && mat[i + W] === WATER && seen[i + W] !== mark) { seen[i + W] = mark; stack[n++] = i + W; }
      }
      if (low <= high + 1) {
        // Nearly level: the cells of the last, thin layer gather at one side instead of lying about.
        if (low === high + 1 && !this.busyWater()) { any = this.gather(t, high) || any; }
        continue;
      }
      let a = 0, b = 0;
      for (let k = 0; k < 24; k++) {
        while (a < t && ((tops[a] / W) | 0) !== high) a++;
        while (b < t && ((tops[b] / W) | 0) !== low) b++;
        if (a >= t || b >= t) break;
        const from = tops[a++], to = tops[b++] - W;
        if (mat[from] !== WATER || mat[to] !== AIR) continue;
        this.swap(from, to, to % W, (to / W) | 0, from % W, (from / W) | 0); any = true;
      }
    }
    if (!any && !this.busyWater()) this.flowing = false; else if (any) this.flowing = true;
  }
  private gather(t: number, high: number): boolean {
    const { mat, tops } = this, list = Array.from(tops.subarray(0, t)).sort((a, b) => (a % W) - (b % W)), up = list.filter((i) => ((i / W) | 0) === high).length;
    let a = list.length - 1, any = false;
    for (let k = 0; k < up; k++) {
      if (((list[k] / W) | 0) === high) continue;
      while (a > k && ((list[a] / W) | 0) !== high) a--;
      if (a <= k) break;
      const from = list[a--], to = list[k] - W;
      if (mat[from] === WATER && mat[to] === AIR) { this.swap(from, to, to % W, (to / W) | 0, from % W, (from / W) | 0); any = true; }
    }
    return any;
  }
  private busyWater(): boolean { return this.awake.includes(1); }

  // ───────── Damp earth and grass ─────────

  private turn = 0;
  /**
   * A part of the slow changes, called about ten times a second: water soaks into earth and sand, damp spreads and dries, grass
   * comes up on damp earth under the open sky. `growth` is 0 at night and 1 by day.
   */
  soak(growth: number): void {
    const { mat, wet, grass } = this, part = this.turn = (this.turn + 1) % 8;
    for (let i = part; i < W * H; i += 8) {
      const m = mat[i];
      if (m === SNOW) { if (this.warm && this.near(i, WATER)) this.set(i % W, (i / W) | 0, AIR); continue; }
      if (m !== EARTH && m !== SAND) continue;
      const x = i % W, y = (i / W) | 0, step = m === SAND ? 3 : 1;
      let most = 0, by = -1;
      for (let k = 0; k < 4; k++) {
        if ((k === 0 && x === 0) || (k === 1 && x === W - 1) || (k === 2 && y === 0) || (k === 3 && y === H - 1)) continue;
        const j = i + (k === 0 ? -1 : k === 1 ? 1 : k === 2 ? -W : W), o = mat[j];
        if (o === WATER || o === SNOW) { if (WET > most) { most = WET + step; by = j; } } else if ((o === EARTH || o === SAND) && wet[j] > most) most = wet[j];
      }
      const want = Math.max(0, most - step);
      if (wet[i] < want) {
        // A little of the water goes into the earth.
        if (by >= 0 && mat[by] === WATER && wet[i] < 8 && this.rnd() < 0.12) { while (by >= W && mat[by - W] === WATER) by -= W; this.set(by % W, (by / W) | 0, AIR); }
        wet[i] = Math.min(want, wet[i] + 6); this.touch(x, y);
      } else if (wet[i] > want && this.rnd() < 0.02) { wet[i]--; if ((wet[i] & 3) === 0) this.touch(x, y); }
      if (m !== EARTH) continue;
      const top = y > 0 && mat[i - W] === AIR;
      if (!top) { if (grass[i] && this.rnd() < 0.2) { grass[i]--; this.touch(x, y); } continue; }
      if (wet[i] < 5) { if (grass[i] > 2 && this.rnd() < 0.01) { grass[i]--; this.touch(x, y); } continue; }
      if (growth <= 0) continue;
      const beside = this.sod(x - 1, y) || this.sod(x + 1, y);
      if (grass[i] ? grass[i] < 8 && this.rnd() < 0.05 * growth : this.rnd() < (beside ? 0.16 : 0.0015) * growth) { grass[i]++; this.touch(x, y); }
    }
  }
  warm = false;
  private near(i: number, m: number): boolean { const x = i % W; return (x > 0 && this.mat[i - 1] === m) || (x < W - 1 && this.mat[i + 1] === m) || (i >= W && this.mat[i - W] === m) || (i < W * (H - 1) && this.mat[i + W] === m); }
  /** Grass on this column, one cell higher or lower. */
  private sod(x: number, y: number): boolean {
    if (x < 0 || x >= W) return false;
    for (let k = -3; k <= 3; k++) { const j = y + k; if (j >= 0 && j < H && this.grass[j * W + x] > 1) return true; }
    return false;
  }
  private touch(x: number, y: number): void { for (let j = Math.max(0, y - 3) >> 3; j <= y >> 3; j++) this.dirty[j * TW + (x >> 3)] = 1; }

  /** The first cell from above that something can stand on, or H when the column is open to the glass floor. */
  top(x: number, from = 0): number { let i = from * W + x, y = from; while (y < H && (this.mat[i] === AIR || this.mat[i] === WATER)) { y++; i += W; } return y; }

  // ───────── Pouring and digging ─────────

  /** Strews grains into a round place; `much` is the share of free cells that get one. Returns how many it placed. */
  pour(cx: number, cy: number, r: number, m: number, much = 0.5): number {
    let n = 0;
    for (let x = Math.max(0, Math.floor(cx - r)); x <= Math.min(W - 1, cx + r); x++) if (this.top(x) > ROOM) for (let y = Math.max(0, Math.floor(cy - r)); y <= Math.min(H - 1, cy + r); y++) {
      if ((x - cx) ** 2 + (y - cy) ** 2 > r * r) continue;
      const o = this.mat[y * W + x];
      if ((o === AIR || (o === WATER && m !== WATER && m !== SNOW)) && this.rnd() < much) { this.set(x, y, m); n++; }
    }
    return n;
  }
  /** Takes everything loose away in a round place. */
  dig(cx: number, cy: number, r: number): number {
    let n = 0;
    for (let y = Math.max(0, Math.floor(cy - r)); y <= Math.min(H - 1, cy + r); y++) for (let x = Math.max(0, Math.floor(cx - r)); x <= Math.min(W - 1, cx + r); x++) {
      if ((x - cx) ** 2 + (y - cy) ** 2 > r * r) continue;
      const o = this.mat[y * W + x];
      if (o !== AIR && o < SOLID) { this.set(x, y, AIR); n++; }
    }
    return n;
  }

  // ───────── Keeping ─────────

  /** Material, moisture and grass as one short text. */
  pack(): string {
    let out = '', i = 0;
    while (i < W * H) {
      const v = this.code(i); let n = 1;
      while (i + n < W * H && n < 1295 && this.code(i + n) === v) n++;
      out += v + (n === 1 ? '' : n < 36 ? '!' + n.toString(36) : '?' + n.toString(36).padStart(2, '0'));
      i += n;
    }
    return out;
  }
  private code(i: number): string { const m = this.mat[i]; return String.fromCharCode(64 + m) + (m === EARTH ? String.fromCharCode(97 + (this.wet[i] >> 2)) + this.grass[i] : ''); }
  unpack(s: string): void {
    this.mat.fill(0); this.wet.fill(0); this.grass.fill(0);
    let p = 0, i = 0;
    while (p < s.length && i < W * H) {
      const m = s.charCodeAt(p++) - 64; let wet = 0, grass = 0, n = 1;
      if (m === EARTH) { wet = (s.charCodeAt(p++) - 97) << 2; grass = +s[p++]; }
      if (s[p] === '!') { n = parseInt(s[p + 1], 36); p += 2; } else if (s[p] === '?') { n = parseInt(s.slice(p + 1, p + 3), 36); p += 3; }
      for (; n > 0 && i < W * H; n--, i++) { this.mat[i] = m; this.wet[i] = wet; this.grass[i] = grass; this.tone[i] = (this.rnd() * 256) | 0; }
    }
    this.wakeAll();
  }
}
