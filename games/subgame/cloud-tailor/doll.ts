// The Tailor Above the Clouds, the dressed person on the screen: loads what is worn, weaves it, shows it; and swatches.
import type { Ctx } from '../../../engine/api/core';
import { paint, type Paint } from '../../../engine/api/paint';
import { shapeOf, weave, HEIGHT, WIDTH, type Cut, type Shape, type Tile } from './cloth';
import { Fitting, PLACES, type Outfit, type Place, type Rack } from './figure';
import { MOTIFS } from './look';
import { clothOf, garment, trimOf, worn, type Choice, type Look } from './wardrobe';

const tiles: Record<string, Tile> = {};
let flat: Shape | null = null, hemmed: Shape | null = null;
const SWATCH = 108;

function loadTiles(tool: Paint): void {
  for (const m of MOTIFS) if (!tiles[m]) {
    const p = tool.read('k-' + m, 250, 250), n = 250 * 250, b = new Uint8Array(n), c = new Uint8Array(n);
    for (let i = 0; i < n; i++) { b[i] = p.data[i * 4]; c[i] = p.data[i * 4 + 2]; }
    tiles[m] = { name: m, size: 250, b, c };
  }
}

/** One person with one outfit, as the picture `picture`. */
export class Doll {
  private ctx: Ctx;
  private tool: Paint;
  private rack: Rack;
  private fitting: Fitting | null = null;
  private turn = 0;
  readonly picture: string;

  constructor(ctx: Ctx, picture: string) {
    this.ctx = ctx;
    this.picture = picture;
    this.tool = paint(ctx);
    this.rack = {
      mask: (id) => this.tool.read(id, WIDTH, HEIGHT),
      person: (who) => this.tool.read('who-' + who, WIDTH, HEIGHT),
      piece: garment,
    };
  }

  /** Resolves to false when something newer was asked for in the meantime. */
  async show(who: string, look: Look): Promise<boolean> {
    const mine = ++this.turn;
    const need = ['who-' + who, ...MOTIFS.map((m) => 'k-' + m)];
    for (const c of worn(look)) { need.push(c.id); if (garment(c.id).back) need.push(c.id + '-back'); }
    await this.ctx.load(need);
    if (mine !== this.turn) return false;
    loadTiles(this.tool);
    if (this.fitting?.who !== who) this.fitting = new Fitting(this.rack, who);
    const outfit: Outfit = { untucked: look.untucked };
    for (const p of PLACES) { const c = look[p]; if (c) outfit[p] = { id: c.id, cloth: clothOf(c, tiles), trim: trimOf(c) }; }
    this.tool.write(this.picture, this.fitting.dress(outfit), { width: WIDTH / 2, height: HEIGHT / 2 });
    return true;
  }

  /** What lies at a place of the picture, 0..1 from the left and from the top. */
  at(x: number, y: number): Place | null {
    const i = Math.floor(y * HEIGHT) * WIDTH + Math.floor(x * WIDTH), n = this.fitting?.owner[i] ?? 0;
    return n ? PLACES[n - 1] : null;
  }

  /** A little square of cloth with soft folds, as the picture `name`. */
  swatch(name: string, c: Choice): void {
    loadTiles(this.tool);
    if (!flat) flat = sample(SWATCH, 'small');
    this.tool.write(name, weave(flat, clothOf(c, tiles), null, { width: SWATCH, height: SWATCH, data: new Uint8ClampedArray(SWATCH * SWATCH * 4) }), { width: 80, height: 80 });
  }
  /** The same with a hem, to show a trimming. */
  trimSwatch(name: string, c: Choice): void {
    loadTiles(this.tool);
    if (!hemmed) hemmed = sample(78, 'coat');
    this.tool.write(name, weave(hemmed, clothOf(c, tiles), trimOf(c), { width: SWATCH, height: SWATCH, data: new Uint8ClampedArray(SWATCH * SWATCH * 4) }), { width: 80, height: 80 });
  }
}

/** A square of cloth with round corners; `high` is where it ends. */
function sample(high: number, cut: Cut): Shape {
  const data = new Uint8ClampedArray(SWATCH * SWATCH * 4), r = 14;
  for (let y = 0; y < high; y++) for (let x = 0; x < SWATCH; x++) {
    const i = (y * SWATCH + x) * 4, dx = Math.max(r - x, x - (SWATCH - 1 - r), 0), dy = high < SWATCH ? Math.max(r - y, 0) : Math.max(r - y, y - (SWATCH - 1 - r), 0);
    data[i] = data[i + 1] = data[i + 2] = 197 + 17 * Math.sin((x + y * 0.45) * 0.085 + 0.6);
    data[i + 3] = 255 * Math.max(0, Math.min(1, r + 0.5 - Math.hypot(dx, dy)));
  }
  return shapeOf({ width: SWATCH, height: SWATCH, data }, cut, false);
}
