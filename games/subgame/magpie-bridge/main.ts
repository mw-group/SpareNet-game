// Magpie Bridge: a falling-stone puzzle on the Milky Way.
//
// Star stones sink onto the river. Stones of one colour that touch each other all the way from
// the left bank to the right bank (corners count) become a bridge of magpies and fly off.
//
// The file has three parts: the rules (no drawing, also used by check-levels.mjs), the look of
// everything, and the scenes. A name listed in IMAGES is drawn from its file, every other name
// from shapes.

import { defineGame, type Actor, type Ctx } from '../../../engine/api/core';

// ───────── Rules ─────────

const COLS = 8;
const ROWS = 12;
const COLORS = 4;
/** What a cell holds: a colour 0 to 3, or one of these. */
const MOON = 8;
const CLOUD = 9;
/** Stones the magpies must carry before they bring a moon piece. */
const FLOCK = 24;

interface Stone { id: number; kind: number }
interface Spot { col: number; row: number }
/** Cells of a piece in its own small box, row 0 at the bottom. */
interface Piece { shape: number; turn: number; kinds: number[]; col: number; row: number }

/** One beat of clearing: the bridges, the clouds they blew away and how the rest sank. */
interface Beat {
  chain: number;
  bridges: { kind: number; stones: { id: number; kind: number; col: number; row: number }[] }[];
  clouds: { id: number; col: number; row: number }[];
  falls: { id: number; col: number; from: number; to: number }[];
  score: number;
}

/** Piece shapes. None has four cells; the diagonal ones only hold together because corners count. */
const SHAPES: { size: number; cells: [number, number][] }[] = [
  { size: 2, cells: [[0, 0], [1, 0]] },
  { size: 2, cells: [[0, 0], [1, 1]] },
  { size: 3, cells: [[0, 1], [1, 1], [2, 1]] },
  { size: 2, cells: [[0, 0], [1, 0], [0, 1]] },
  { size: 3, cells: [[0, 1], [1, 0], [2, 1]] },
  { size: 3, cells: [[0, 0], [1, 1], [2, 2]] },
  { size: 3, cells: [[0, 1], [0, 0], [1, 0], [2, 0], [2, 1]] },
  { size: 3, cells: [[1, 1], [0, 0], [2, 0], [0, 2], [2, 2]] },
];
const PAIR = 0, KITE = 1, LINE = 2, NEST = 3, WINGS = 4, SLOPE = 5, BOAT = 6, CROSS = 7;

function cellsOf(shape: number, turn: number): [number, number][] {
  const { size, cells } = SHAPES[shape];
  return cells.map(([x, y]) => {
    let a = x, b = y;
    for (let i = 0; i < turn; i++) { const t = a; a = b; b = size - 1 - t; }
    return [a, b] as [number, number];
  });
}

interface Level {
  /** Bridges to build. */
  bridges: number;
  /** Also blow away every cloud. */
  clouds?: string[];
  colors: number;
  shapes: number[];
  /** Seconds a piece takes to sink one cell. */
  pace: number;
  /** Chance that a piece has two colours. */
  mixed: number;
  /** Pieces for three stars and for two. */
  par: [three: number, two: number];
  tip?: string;
}

class River {
  cells: (Stone | null)[] = Array(COLS * ROWS).fill(null);
  piece: Piece | null = null;
  next: { shape: number; kinds: number[] }[] = [];
  score = 0;
  bridges = 0;
  longest = 0;
  pieces = 0;
  flock = 0;
  over = false;
  level: Level;
  private rnd: () => number;
  private ids = 1;
  private bag: number[] = [];
  private hues: number[] = [];

  constructor(level: Level, rnd: () => number) {
    this.level = level;
    this.rnd = rnd;
    (level.clouds ?? []).forEach((line, n, all) => {
      for (let c = 0; c < COLS; c++) {
        const ch = line[c];
        if (ch !== '.') this.cells[(all.length - 1 - n) * COLS + c] = { id: this.ids++, kind: ch === '#' ? CLOUD : Number(ch) };
      }
    });
    while (this.next.length < 3) this.next.push(this.draw());
  }

  at(col: number, row: number): Stone | null { return this.cells[row * COLS + col] ?? null; }
  get cloudsLeft(): number { return this.cells.filter((s) => s && s.kind === CLOUD).length; }
  get done(): boolean { return this.bridges >= this.level.bridges && this.cloudsLeft === 0; }
  get ready(): boolean { return this.flock >= FLOCK; }

  private pull(from: number[], refill: () => number[]): number {
    if (!from.length) from.push(...refill());
    return from.splice(Math.floor(this.rnd() * from.length), 1)[0];
  }

  /** Shapes and colours come from bags, so nothing stays away for long. */
  private draw(): { shape: number; kinds: number[] } {
    const lv = this.level;
    const shape = this.pull(this.bag, () => [...lv.shapes]);
    const hue = (): number => this.pull(this.hues, () => {
      const all: number[] = [];
      for (let i = 0; i < lv.colors; i++) all.push(i, i);
      return all;
    });
    const main = hue();
    const kinds = SHAPES[shape].cells.map(() => main);
    if (this.rnd() < lv.mixed) {
      let other = hue();
      if (other === main) other = (main + 1) % lv.colors;
      const from = Math.ceil(kinds.length / 2);
      for (let i = from; i < kinds.length; i++) kinds[i] = other;
    }
    return { shape: shape, kinds: kinds };
  }

  spots(p: Piece): Spot[] {
    return cellsOf(p.shape, p.turn).map(([x, y]) => ({ col: p.col + x, row: p.row + y }));
  }

  /** Cells above the top row are allowed; walls, the floor and stones are not. */
  fits(p: Piece): boolean {
    return this.spots(p).every((s) => s.col >= 0 && s.col < COLS && s.row >= 0 && (s.row >= ROWS || !this.at(s.col, s.row)));
  }

  /** Bring the next piece in. Returns false when there is no room: the game is over. */
  enter(): boolean {
    const n = this.next.shift()!;
    this.next.push(this.draw());
    const cells = cellsOf(n.shape, 0);
    const top = Math.max(...cells.map((c) => c[1]));
    this.piece = { shape: n.shape, turn: 0, kinds: n.kinds, col: Math.floor((COLS - SHAPES[n.shape].size) / 2), row: ROWS - 1 - top };
    if (!this.fits(this.piece)) { this.piece = null; this.over = true; return false; }
    this.pieces++;
    return true;
  }

  move(dx: number, dy: number): boolean {
    if (!this.piece) return false;
    const p = { ...this.piece, col: this.piece.col + dx, row: this.piece.row + dy };
    if (!this.fits(p)) return false;
    this.piece = p;
    return true;
  }

  /** Turn clockwise; near a wall or a stone the piece steps aside. */
  turn(): boolean {
    if (!this.piece) return false;
    for (const [dx, dy] of [[0, 0], [1, 0], [-1, 0], [0, 1], [2, 0], [-2, 0]]) {
      const p = { ...this.piece, turn: (this.piece.turn + 1) % 4, col: this.piece.col + dx, row: this.piece.row + dy };
      if (this.fits(p)) { this.piece = p; return true; }
    }
    return false;
  }

  /** Where each stone of the piece ends up: every stone sinks on its own. */
  landing(p: Piece | null = this.piece): Spot[] {
    if (!p) return [];
    const spots = this.spots(p);
    const order = spots.map((_, i) => i).sort((a, b) => spots[a].row - spots[b].row);
    const taken = new Set<number>();
    const out: Spot[] = [];
    for (const i of order) {
      const { col } = spots[i];
      let row = Math.min(spots[i].row, ROWS + 4);
      while (row > 0 && !(row - 1 < ROWS && this.at(col, row - 1)) && !taken.has((row - 1) * COLS + col)) row--;
      taken.add(row * COLS + col);
      out[i] = { col: col, row: row };
    }
    return out;
  }

  /** Change the falling piece into moon stones, which join every colour. */
  call(): boolean {
    if (!this.ready || !this.piece) return false;
    this.flock = 0;
    this.piece = { ...this.piece, kinds: this.piece.kinds.map(() => MOON) };
    return true;
  }

  /** Put the piece down. Returns the new stones in the order of the piece's cells. */
  drop(): { id: number; kind: number; col: number; row: number }[] {
    const p = this.piece;
    if (!p) return [];
    const out = this.landing(p).map((s, i) => ({ id: this.ids++, kind: p.kinds[i], col: s.col, row: s.row }));
    for (const s of out) {
      if (s.row >= ROWS) this.over = true;
      else this.cells[s.row * COLS + s.col] = { id: s.id, kind: s.kind };
    }
    this.piece = null;
    return out;
  }

  /** Groups of one colour (moon stones join any), as cell numbers. */
  groups(kind: number): number[][] {
    const seen = new Set<number>();
    const out: number[][] = [];
    const joins = (i: number): boolean => { const s = this.cells[i]; return !!s && (s.kind === kind || s.kind === MOON); };
    for (let i = 0; i < this.cells.length; i++) {
      if (seen.has(i) || !joins(i)) continue;
      const group = [i];
      seen.add(i);
      for (let k = 0; k < group.length; k++) {
        const c = group[k] % COLS, r = Math.floor(group[k] / COLS);
        for (let dc = -1; dc <= 1; dc++) for (let dr = -1; dr <= 1; dr++) {
          const nc = c + dc, nr = r + dr, n = nr * COLS + nc;
          if (nc < 0 || nc >= COLS || nr < 0 || nr >= ROWS || seen.has(n) || !joins(n)) continue;
          seen.add(n);
          group.push(n);
        }
      }
      out.push(group);
    }
    return out;
  }

  found(): { kind: number; cells: number[] }[] {
    const out: { kind: number; cells: number[] }[] = [];
    const used = new Set<string>();
    for (let k = 0; k < COLORS; k++) {
      for (const g of this.groups(k)) {
        if (!g.some((i) => i % COLS === 0) || !g.some((i) => i % COLS === COLS - 1)) continue;
        // A bridge of moon stones alone would otherwise count once for every colour.
        const key = [...g].sort((a, b) => a - b).join();
        if (used.has(key)) continue;
        used.add(key);
        out.push({ kind: k, cells: g });
      }
    }
    return out;
  }

  /** Clear the bridges standing now and let the rest sink. Null when there is none. */
  beat(chain: number): Beat | null {
    const found = this.found();
    if (!found.length) return null;
    const gone = new Set<number>();
    const bridges = found.map((b) => ({
      kind: b.kind,
      stones: b.cells.filter((i) => { const fresh = !gone.has(i); gone.add(i); return fresh; })
        .map((i) => ({ id: this.cells[i]!.id, kind: this.cells[i]!.kind, col: i % COLS, row: Math.floor(i / COLS) })),
    }));
    const clouds: Beat['clouds'] = [];
    for (const i of [...gone]) {
      const c = i % COLS, r = Math.floor(i / COLS);
      for (const [dc, dr] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const s = c + dc >= 0 && c + dc < COLS && r + dr >= 0 && r + dr < ROWS ? this.at(c + dc, r + dr) : null;
        const n = (r + dr) * COLS + c + dc;
        if (s && s.kind === CLOUD && !gone.has(n)) { gone.add(n); clouds.push({ id: s.id, col: c + dc, row: r + dr }); }
      }
    }
    const stones = gone.size - clouds.length;
    for (const i of gone) this.cells[i] = null;
    const falls: Beat['falls'] = [];
    for (let c = 0; c < COLS; c++) {
      let to = 0;
      for (let r = 0; r < ROWS; r++) {
        const s = this.at(c, r);
        if (!s) continue;
        if (r !== to) {
          this.cells[to * COLS + c] = s;
          this.cells[r * COLS + c] = null;
          falls.push({ id: s.id, col: c, from: r, to: to });
        }
        to++;
      }
    }
    const score = (stones * 10 + clouds.length * 20) * chain * found.length;
    this.score += score;
    this.bridges += found.length;
    this.longest = Math.max(this.longest, chain);
    this.flock = Math.min(FLOCK, this.flock + stones);
    return { chain: chain, bridges: bridges, clouds: clouds, falls: falls, score: score };
  }

  /** Whether putting the piece down where it is now would finish a bridge. */
  willBridge(): boolean {
    if (!this.piece) return false;
    const kept = this.cells;
    this.cells = [...kept];
    this.landing().forEach((s, i) => { if (s.row < ROWS) this.cells[s.row * COLS + s.col] = { id: 0, kind: this.piece!.kinds[i] }; });
    const yes = this.found().length > 0;
    this.cells = kept;
    return yes;
  }

  /** Stones joined to a bank by their own colour. */
  lit(): Set<number> {
    const out = new Set<number>();
    for (let k = 0; k < COLORS; k++) {
      for (const g of this.groups(k)) {
        if (g.length > 1 && g.some((i) => i % COLS === 0 || i % COLS === COLS - 1)) for (const i of g) out.add(this.cells[i]!.id);
      }
    }
    return out;
  }

  /** A second chance: everything above the fifth row is carried away. */
  rescue(): number[] {
    const out: number[] = [];
    this.cells.forEach((s, i) => { if (s && i >= 5 * COLS) { out.push(s.id); this.cells[i] = null; } });
    this.over = false;
    this.piece = null;
    return out;
  }

  /** Stars for a won stage. */
  get stars(): number {
    return this.pieces <= this.level.par[0] ? 3 : this.pieces <= this.level.par[1] ? 2 : 1;
  }
}

const SMALL = [PAIR, KITE, NEST, WINGS];
const MOST = [PAIR, KITE, LINE, NEST, WINGS, SLOPE];
const ALL = [PAIR, KITE, LINE, NEST, WINGS, SLOPE, BOAT, CROSS];

const LEVELS: Level[] = [
  { bridges: 2, colors: 2, shapes: [PAIR, LINE, NEST], pace: 0.9, mixed: 0, par: [12, 18], tip: 'tip1' },
  { bridges: 3, colors: 2, shapes: [PAIR, KITE, WINGS], pace: 0.85, mixed: 0, par: [16, 22], tip: 'tip2' },
  { bridges: 3, colors: 3, shapes: SMALL, pace: 0.8, mixed: 0, par: [24, 32], tip: 'tip3' },
  { bridges: 2, colors: 2, shapes: MOST, pace: 0.8, mixed: 0, par: [16, 24], clouds: ['##....##'], tip: 'tip4' },
  { bridges: 4, colors: 3, shapes: MOST, pace: 0.75, mixed: 0, par: [28, 38], tip: 'tip5' },
  { bridges: 4, colors: 3, shapes: ALL, pace: 0.7, mixed: 0.2, par: [28, 38], tip: 'tip6' },
  { bridges: 3, colors: 3, shapes: MOST, pace: 0.7, mixed: 0.2, par: [28, 38], clouds: ['#..##..#', '#..##..#'] },
  { bridges: 5, colors: 3, shapes: ALL, pace: 0.65, mixed: 0.3, par: [32, 44] },
  { bridges: 3, colors: 3, shapes: ALL, pace: 0.62, mixed: 0.3, par: [32, 44], clouds: ['#......#', '##....##', '###..###'] },
  { bridges: 6, colors: 3, shapes: ALL, pace: 0.58, mixed: 0.4, par: [38, 52] },
  { bridges: 2, colors: 4, shapes: MOST, pace: 0.65, mixed: 0, par: [22, 32], tip: 'tip7' },
  { bridges: 3, colors: 3, shapes: ALL, pace: 0.55, mixed: 0.4, par: [32, 46], clouds: ['#......#', '##.##.##', '##.##.##'] },
  { bridges: 3, colors: 4, shapes: MOST, pace: 0.6, mixed: 0, par: [28, 40] },
  { bridges: 8, colors: 3, shapes: ALL, pace: 0.5, mixed: 0.4, par: [44, 60], clouds: ['########'] },
  { bridges: 4, colors: 4, shapes: MOST, pace: 0.55, mixed: 0, par: [34, 48] },
];

/** The endless river gets faster and gains colours as bridges are built. */
function endless(bridges: number): Level {
  const step = Math.floor(bridges / 4);
  return {
    bridges: Infinity, colors: bridges < 16 ? 3 : 4, shapes: step < 1 ? MOST : ALL,
    pace: Math.max(0.12, 0.75 * Math.pow(0.88, step)), mixed: Math.min(0.35, step * 0.07), par: [0, 0],
  };
}

export { cellsOf, CLOUD, COLS, endless, LEVELS, MOON, River, ROWS };

// ───────── Words ─────────

type Lang = 'en' | 'ja' | 'zh';
type Line = [en: string, ja: string, zh: string];

const WORDS: Record<string, Line> = {
  title: ['Magpie Bridge', 'かささぎの橋', '鹊桥'],
  subtitle: ['Join the two banks of the Milky Way', '天の川の両岸をつなごう', '把银河的两岸连起来'],
  start: ['Play', 'はじめる', '开始'],
  stages: ['Stages', 'ステージ', '选关'],
  endless: ['Endless', 'エンドレス', '无尽模式'],
  ranking: ['Ranking', 'ランキング', '排行榜'],
  stage: ['Stage #', 'ステージ #', '第 # 关'],
  back: ['Back', 'もどる', '返回'],
  bridges: ['Bridges', '橋', '桥'],
  clouds: ['Clouds', '雲', '云'],
  next: ['Next', 'つぎ', '下一个'],
  go: ['Start', 'スタート', '开始'],
  goal: ['Build # bridges', '橋を # 本かけよう', '搭 # 座桥'],
  goalClouds: ['Build # bridges and clear the clouds', '橋を # 本かけて、雲もぜんぶ消そう', '搭 # 座桥，并清掉所有的云'],
  goalEndless: ['Build as many bridges as you can', '橋をどこまでかけられる？', '看你能搭多少座桥'],
  tip1: ['Touching stones of one colour, from the\nleft bank to the right, become a bridge.', '同じ色の星が左岸から右岸まで\nつながると、橋になる。', '同色的星石从左岸一直连到\n右岸，就变成一座桥。'],
  tip2: ['Corners count too: stones may\ntouch diagonally.', 'ななめでもつながる。\n角がふれていれば大丈夫。', '斜着碰到也算相连，\n角对角就可以。'],
  tip3: ['Every stone sinks on its own.\nThe pale marks show where they land.', '星は一つずつ沈む。\nうすい印が落ちる場所。', '每颗星石都会各自沉到底，\n淡色的印记就是落点。'],
  tip4: ['Clouds join nothing. A bridge\nbeside them blows them away.', '雲はつながらない。\nとなりに橋をかけると消える。', '云不能连接。在它旁边\n搭成桥，云就会散开。'],
  tip5: ['When the moon is full, tap it: your\npiece turns into moon stones,\nwhich join every colour.', '月が満ちたらタップ。落ちている\n星が、どの色ともつながる\n月の石になる。', '月亮圆了就点它：正在落下的\n星石会变成月石，\n能和任何颜色相连。'],
  tip6: ['Some pieces have two colours. Stones\nthat sink after a bridge can make\nanother one: that is a chain.', '2色の星も流れてくる。橋が消えて\n沈んだ星がまた橋になれば、\n連鎖で高得点。', '有的星石是双色的。桥飞走后\n下沉的星石又连成桥，\n就是连锁，得分更高。'],
  tip7: ['A fourth colour appears.\nKeep one side for each colour.', '4つ目の色が登場。\n色ごとに場所を決めよう。', '出现第四种颜色。\n给每种颜色留好位置。'],
  tipEndless: ['The river flows faster\nafter every four bridges.', '橋を4本かけるたびに\n流れが速くなる。', '每搭四座桥，\n水流就会变快。'],
  bridge: ['Bridge!', '橋がかかった！', '搭成了！'],
  chain: ['Chain ×#', '#連鎖！', '连锁 ×#'],
  double: ['Double!', '同時に2本！', '双桥！'],
  faster: ['Faster!', 'はやくなる！', '加速！'],
  moon: ['The moon is full!', '月が満ちた！', '月亮圆了！'],
  won: ['They met!', '会えた！', '相会了！'],
  lost: ['The river is full', '川がいっぱい…', '银河被填满了'],
  score: ['Score #', 'スコア #', '得分 #'],
  best: ['Best #', 'ベスト #', '最高 #'],
  record: ['New best!', '新記録！', '新纪录！'],
  pieces: ['# pieces used', '使った星 # 組', '用了 # 组星石'],
  par: ['3 stars: # pieces or fewer', '# 組以内で星3つ', '# 组以内得三星'],
  built: ['# bridges', '橋 # 本', '# 座桥'],
  onward: ['Next stage', 'つぎのステージ', '下一关'],
  retry: ['Try again', 'もう一度', '再来一次'],
  more: ['Watch an ad: clear the top', '広告を見て上の星を消す', '看广告，清掉上面的星石'],
  paused: ['Paused', 'ひとやすみ', '暂停'],
  resume: ['Continue', 'つづける', '继续'],
  keys: ['Arrow keys move and turn, Space drops,\nC calls the moon', '矢印キーで移動と回転、スペースで落とす、\nCで月', '方向键移动和旋转，空格直接落下，\nC 键使用月亮'],
  touch: ['Slide to move, tap to turn,\nflick down to drop', 'スライドで移動、タップで回転、\n下にはじいて落とす', '左右滑动移动，点一下旋转，\n向下一划直接落下'],
};

// ───────── Look ─────────

/** Pictures by name. A name that is missing here is drawn from shapes. */
const IMAGES: Record<string, string> = {
  star0: 'star0.png', star1: 'star1.png', star2: 'star2.png', star3: 'star3.png',
  moonstone: 'moonstone.png', cloud: 'cloud.png',
  weaver: 'weaver.png', herder: 'herder.png', magpie: 'magpie.png',
};
/** Size on screen of every picture, as listed in art.md. The files themselves may be larger. */
const SIZES: Record<string, { width: number; height: number }> = {
  star0: { width: 74, height: 74 }, star1: { width: 74, height: 74 }, star2: { width: 74, height: 74 }, star3: { width: 74, height: 74 },
  moonstone: { width: 74, height: 74 }, cloud: { width: 78, height: 74 },
  weaver: { width: 90, height: 110 }, herder: { width: 90, height: 110 }, magpie: { width: 84, height: 60 },
};

const W = 720;
const H = 1360;
const CELL = 78;
const LEFT = (-COLS * CELL) / 2;
const TOP = 400;
const FLOOR = TOP - ROWS * CELL;
const PADS_Y = -608;

const INK = '#141433';
const CREAM = '#fff6e0';
const GOLD = '#ffd15c';
const ROSE = '#e8557f';
const BLUE = '#3d4fa8';
const HUES = ['#ff6f91', '#ffc83d', '#36d1b7', '#9d7bff'];

const L = { back: -20, river: -8, ghost: 2, stone: 10, effect: 20, hud: 30, fly: 60, shade: 100, panel: 104 };

/** One shape: circle [x, y, radius, colour] or box [x, y, width, height, colour, corner radius, angle]. */
type Part =
  | ['c', number, number, number, string]
  | ['r', number, number, number, number, string, number?, number?]
  | ['i', string];

// The four colours also differ in outline and mark, so they can be told apart without colour.
const STARS: Part[][] = [
  [['c', 0, 0, 34, '#d84470'], ['c', 0, 3, 32, HUES[0]], ['c', 0, 2, 17, '#ffe3ea'], ['c', 0, 2, 9, '#d84470'], ['c', -14, 18, 5, '#ffffffcc']],
  [['r', 0, 0, 54, 54, '#d99a14', 9, 45], ['r', 0, 3, 50, 50, HUES[1], 8, 45], ['r', 0, 3, 22, 22, '#fff3c9', 4, 45], ['c', -13, 16, 4, '#ffffffcc']],
  [['r', 0, 0, 64, 64, '#179a86', 14], ['r', 0, 3, 60, 58, HUES[2], 12], ['r', 0, 12, 38, 10, '#d9fff6', 5], ['r', 0, -8, 38, 10, '#d9fff6', 5], ['c', -21, 24, 4, '#ffffffcc']],
  [['r', 0, 0, 40, 70, '#6b47d6', 8], ['r', 0, 0, 40, 70, '#6b47d6', 8, 60], ['r', 0, 0, 40, 70, '#6b47d6', 8, -60], ['c', 0, 2, 28, HUES[3]], ['r', 0, 2, 36, 11, '#efe8ff', 4], ['r', 0, 2, 11, 36, '#efe8ff', 4]],
];
const MOONSTONE: Part[] = [['c', 0, 0, 35, '#cfd6ff'], ['c', 0, 2, 32, '#fffbe6'], ['c', -10, 10, 7, '#e9dfb8'], ['c', 12, 4, 5, '#e9dfb8'], ['c', -2, -13, 9, '#e9dfb8']];
const CLOUDLET: Part[] = [['c', -17, -8, 20, '#8088b8'], ['c', 17, -8, 20, '#8088b8'], ['c', 0, 8, 25, '#8088b8'], ['c', -15, -5, 16, '#a9b0d8'], ['c', 15, -5, 16, '#a9b0d8'], ['c', 0, 11, 20, '#b9c0e4']];

const figure = (robe: string, sash: string, hair: Part[]): Part[] => [
  ['r', 0, -28, 58, 54, robe, 16], ['r', -24, -20, 20, 44, robe, 9, -18], ['r', 24, -20, 20, 44, robe, 9, 18], ['r', 0, -26, 54, 11, sash, 3], ['r', 0, -4, 14, 14, '#ffffff', 3, 45],
  ['c', 0, 20, 23, '#fbdcc0'], ...hair,
  ['c', -8, 17, 3, INK], ['c', 8, 17, 3, INK], ['c', -14, 10, 4, '#ff8a8a88'], ['c', 14, 10, 4, '#ff8a8a88'], ['r', 0, 9, 8, 3, '#c04a5a', 1],
];
const WEAVER = figure('#f27aa5', GOLD, [['r', 0, 35, 44, 18, '#2a2140', 9], ['c', -13, 46, 9, '#2a2140'], ['c', 13, 46, 9, '#2a2140'], ['c', 0, 44, 5, GOLD]]);
const HERDER = figure('#4f7fe0', '#ffffff', [['r', 0, 35, 44, 17, '#2a2140', 9], ['r', 0, 47, 14, 14, '#2a2140', 5], ['r', 0, 42, 22, 5, '#36d1b7', 2]]);
const MAGPIE: Part[] = [['r', -31, 5, 40, 9, '#5468d8', 4, -14], ['r', 0, 0, 46, 28, '#39479e', 14], ['r', 4, -5, 34, 18, '#ffffff', 9], ['c', 22, 10, 13, '#39479e'], ['r', 38, 9, 14, 6, GOLD, 3], ['c', 26, 13, 3.5, '#ffffff'], ['c', 27, 13, 2, INK]];

function look(name: string): Part[] {
  if (IMAGES[name]) return [['i', name]];
  if (name.indexOf('star') === 0) return STARS[Number(name.slice(-1))];
  switch (name) {
    case 'moonstone': return MOONSTONE;
    case 'cloud': return CLOUDLET;
    case 'weaver': return WEAVER;
    case 'herder': return HERDER;
    case 'magpie': return MAGPIE;
    default: return [];
  }
}

const stoneLook = (kind: number): Part[] => look(kind === MOON ? 'moonstone' : kind === CLOUD ? 'cloud' : 'star' + kind);
const hueOf = (kind: number): string => kind === MOON ? '#fff3b8' : kind === CLOUD ? '#b9c0e4' : HUES[kind];
const cellX = (col: number): number => LEFT + (col + 0.5) * CELL;
const cellY = (row: number): number => FLOOR + (row + 0.5) * CELL;

/** Several actors that move, turn and scale as one. */
class Group {
  x = 0;
  y = 0;
  scale = 1;
  squash = 1;
  angle = 0;
  alpha = 1;
  parts: { a: Actor; x: number; y: number; angle: number }[] = [];

  constructor(ctx: Ctx, parts: Part[], x: number, y: number, layer: number, tags: string[] = []) {
    parts.forEach((p, n) => {
      const def = { x: x, y: y, layer: layer, tags: n === 0 ? tags : [] };
      if (p[0] === 'i') this.parts.push({ a: ctx.world.spawn({ ...def, image: p[1], size: SIZES[p[1]] }), x: 0, y: 0, angle: 0 });
      else if (p[0] === 'c') this.parts.push({ a: ctx.world.spawn({ ...def, shape: { kind: 'circle', radius: p[3], color: p[4] } }), x: p[1], y: p[2], angle: 0 });
      else this.parts.push({ a: ctx.world.spawn({ ...def, shape: { kind: 'rect', width: p[3], height: p[4], color: p[5], radius: p[6] ?? 0 } }), x: p[1], y: p[2], angle: p[7] ?? 0 });
    });
    this.at(x, y);
  }

  add(other: Group): this {
    this.parts.push(...other.parts);
    this.at(this.x, this.y);
    return this;
  }

  at(x: number, y: number): void {
    this.x = x;
    this.y = y;
    const turn = (this.angle * Math.PI) / 180;
    const cos = Math.cos(turn);
    const sin = Math.sin(turn);
    const sx = this.scale / Math.sqrt(this.squash);
    const sy = this.scale * this.squash;
    for (const p of this.parts) {
      p.a.x = x + (p.x * cos - p.y * sin) * sx;
      p.a.y = y + (p.x * sin + p.y * cos) * sy;
      p.a.angle = this.angle + p.angle;
      // A turned part cannot be squashed along the screen axes, so it only scales.
      p.a.scaleX = p.angle ? this.scale : sx;
      p.a.scaleY = p.angle ? this.scale : sy;
    }
  }

  refresh(): void { this.at(this.x, this.y); }

  fade(alpha: number): void {
    this.alpha = alpha;
    for (const p of this.parts) p.a.alpha = alpha;
  }

  set layer(v: number) { for (const p of this.parts) p.a.layer = v; }

  kill(): void {
    for (const p of this.parts) if (p.a.alive) p.a.kill();
    this.parts = [];
  }
}

const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
const mix = (a: number, b: number, k: number): number => a + (b - a) * k;
const easeOut = (k: number): number => 1 - (1 - k) * (1 - k);
const easeIn = (k: number): number => k * k;
const easeBack = (k: number): number => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);

interface Spark { a: Actor; color: string; life: number; span: number; gravity: number }

/** Animation clock, sparks, buttons and words shared by all scenes. */
class Stage {
  ctx: Ctx;
  lang: Lang;
  private anims: { t: number; wait: number; span: number; fn: (k: number) => void; done: () => void }[] = [];
  private tickers: ((dt: number) => void)[] = [];
  private sparks: Spark[] = [];
  private idle: Spark[] = [];

  constructor(ctx: Ctx) {
    this.ctx = ctx;
    const l = ctx.platform.lang.slice(0, 2);
    this.lang = l === 'ja' || l === 'zh' ? l : 'en';
    ctx.world.spawn({ x: 0, y: 0, update: (_self, dt) => this.tick(dt) });
  }

  say(key: string, value: string | number = ''): string {
    return this.pick(WORDS[key]).replace('#', String(value));
  }

  pick(line: Line): string {
    return line[this.lang === 'en' ? 0 : this.lang === 'ja' ? 1 : 2];
  }

  each(fn: (dt: number) => void): void { this.tickers.push(fn); }

  /** Calls fn with 0 to 1 over `span` seconds. */
  run(span: number, fn: (k: number) => void, wait = 0): Promise<void> {
    return new Promise((done) => { this.anims.push({ t: 0, wait: wait, span: span, fn: fn, done: done }); });
  }

  private tick(dt: number): void {
    for (const fn of this.tickers) fn(dt);
    const playing = this.anims;
    this.anims = [];
    for (const a of playing) {
      if (a.wait > 0) a.wait -= dt;
      else {
        a.t = Math.min(1, a.t + dt / a.span);
        a.fn(a.t);
      }
      if (a.t >= 1) a.done(); else this.anims.push(a);
    }
    this.sparks = this.sparks.filter((s) => {
      s.life -= dt;
      if (s.life <= 0) {
        s.a.vx = 0; s.a.vy = 0; s.a.x = 5000;
        this.idle.push(s);
        return false;
      }
      s.a.vy -= s.gravity * dt;
      const k = s.life / s.span;
      s.a.alpha = Math.min(1, k * 2);
      s.a.scaleX = s.a.scaleY = 0.3 + 0.7 * k;
      return true;
    });
  }

  spark(x: number, y: number, color: string, count: number, speed: number, gravity = 900): void {
    const r = this.ctx.random;
    for (let i = 0; i < count && this.sparks.length < 160; i++) {
      const n = this.idle.findIndex((s) => s.color === color);
      const s = n >= 0 ? this.idle.splice(n, 1)[0] : { a: this.ctx.world.spawn({ x: 0, y: 0, shape: { kind: 'circle', radius: 8, color: color }, layer: L.effect + 2 }), color: color, life: 0, span: 0, gravity: 0 };
      const turn = r.range(0, Math.PI * 2);
      const v = speed * r.range(0.3, 1);
      s.a.x = x; s.a.y = y; s.a.vx = Math.cos(turn) * v; s.a.vy = Math.sin(turn) * v;
      s.life = s.span = r.range(0.3, 0.6);
      s.gravity = gravity;
      this.sparks.push(s);
    }
  }

  text(x: number, y: number, text: string, size: number, color: string, layer: number, tags: string[] = []): Actor {
    return this.ctx.world.spawn({ x: x, y: y, text: { text: text, size: size, color: color, align: 'center' }, layer: layer, tags: tags });
  }

  box(x: number, y: number, w: number, h: number, color: string, layer: number, radius = 0, angle = 0): Actor {
    const a = this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'rect', width: w, height: h, color: color, radius: radius }, layer: layer });
    a.angle = angle;
    return a;
  }

  dot(x: number, y: number, radius: number, color: string, layer: number): Actor {
    return this.ctx.world.spawn({ x: x, y: y, shape: { kind: 'circle', radius: radius, color: color }, layer: layer });
  }

  /** Big words that pop up over the board and drift away. */
  shout(x: number, y: number, text: string, size: number, color: string, hold = 0.45): void {
    // Four dark copies make an outline, so the words read on any stone.
    const edge = Math.max(2, size / 18);
    const both = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([dx, dy]) => this.text(x + dx * edge, y + dy * edge - 1, text, size, '#0b0c26', L.fly + 4));
    both.push(this.text(x, y, text, size, color, L.fly + 5));
    void this.run(0.2, (k) => { for (const a of both) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); })
      .then(() => this.run(0.35, (k) => { for (const a of both) { a.y += 1.2; a.alpha = 1 - k; } }, hold))
      .then(() => { for (const a of both) a.kill(); });
  }

  button(x: number, y: number, w: number, h: number, label: string, color: string, layer: number, tag: string, fn: () => void): Actor[] {
    const edge = this.box(x, y - 7, w, h, INK, layer, h / 3);
    const face = this.box(x, y, w, h, color, layer, h / 3);
    const text = this.text(x, y, label, Math.min(34, h * 0.42), color === GOLD ? INK : '#ffffff', layer);
    // The marker only tells an automatic playtest where the button is.
    const mark = this.ctx.world.spawn({ x: x, y: y, tags: ['button', tag] });
    let used = false;
    face.onTap(() => {
      if (used) return;
      used = true;
      this.ctx.audio.play('tap');
      void this.run(0.07, (k) => { face.y = text.y = y - 6 * k; })
        .then(() => this.run(0.07, (k) => { face.y = text.y = y - 6 * (1 - k); }))
        .then(() => { used = false; if (face.alive) fn(); });
    });
    return [edge, face, text, mark];
  }
}

// ───────── Shared scenery ─────────

function sky(s: Stage): void {
  s.box(0, 0, W + 40, H + 40, '#0f1030', L.back);
  s.box(0, 240, W + 40, 900, '#13143a', L.back);
  s.box(0, 60, W + 40, 700, '#181945', L.back);
  s.box(0, -480, W + 40, 420, '#1d1c50', L.back);
  const r = s.ctx.random;
  for (let i = 0; i < 44; i++) {
    const a = s.dot(r.range(-W / 2, W / 2), r.range(-H / 2, H / 2), r.range(1.5, 4), i % 4 ? '#cdd6ff' : '#ffe9a8', L.back + 1);
    const phase = r.range(0, 6), speed = r.range(0.6, 2);
    s.each(() => { a.alpha = 0.5 + 0.12 * Math.sin(s.ctx.time.now * speed * 0.5 + phase); });
  }
}

/** A magpie that flaps its wings. */
class Bird {
  body: Group;
  wing: Actor;
  private beat: number;

  constructor(s: Stage, x: number, y: number, scale: number, layer: number) {
    this.body = new Group(s.ctx, look('magpie'), x, y, layer);
    this.wing = s.box(x, y, 24, 36, '#8b9dff', layer, 11);
    this.body.scale = scale;
    this.beat = s.ctx.random.range(0, 6);
    this.wing.visible = !IMAGES.magpie;
    this.at(x, y, 0);
  }

  at(x: number, y: number, time: number): void {
    const flap = Math.sin(time * 16 + this.beat);
    this.body.at(x, y);
    const turn = (this.body.angle * Math.PI) / 180;
    const up = 12 * flap * this.body.scale;
    this.wing.x = x - 4 * this.body.scale * Math.cos(turn) - up * Math.sin(turn);
    this.wing.y = y + up * Math.cos(turn) + 6 * this.body.scale;
    this.wing.angle = this.body.angle + 18;
    this.wing.scaleX = this.body.scale;
    this.wing.scaleY = this.body.scale * (0.35 + 0.65 * Math.abs(flap));
  }

  fade(alpha: number): void { this.body.fade(alpha); this.wing.alpha = alpha; }
  kill(): void { this.body.kill(); this.wing.kill(); }
}

let musicOn = false;
function startMusic(ctx: Ctx): void {
  if (musicOn) return;
  musicOn = true;
  ctx.audio.music('river', { volume: 0.35 });
}

interface Progress { stars: number[]; open: number; best: number; bridges: number }

function progress(ctx: Ctx): Progress {
  return ctx.save.get<Progress>('progress', { stars: [], open: 1, best: 0, bridges: 0 });
}

// ───────── Scenes ─────────

function titleScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  startMusic(ctx);
  sky(s);
  const saved = progress(ctx);

  // The two on their banks, and the bridge of birds between them.
  s.dot(0, 210, 190, '#fff3b8', L.back + 2).alpha = 0.12;
  s.dot(0, 210, 120, '#fff7d6', L.back + 2).alpha = 0.9;
  s.dot(-36, 244, 22, '#efe3b0', L.back + 2);
  s.dot(40, 190, 30, '#efe3b0', L.back + 2);
  for (const side of [-1, 1]) {
    s.box(side * 330, -10, 230, 150, '#2f7a70', L.river, 60);
    s.box(side * 330, 40, 230, 50, '#4fb79a', L.river, 25);
  }
  const weaver = new Group(ctx, look('weaver'), -275, 118, L.stone);
  const herder = new Group(ctx, look('herder'), 275, 118, L.stone);
  weaver.scale = herder.scale = 1.35;
  s.each(() => {
    const t = ctx.time.now;
    weaver.at(-275, 118 + 3 * Math.sin(t));
    herder.at(275, 118 + 3 * Math.sin(t + 1.5));
  });
  for (let i = 0; i < 7; i++) {
    const b = new Bird(s, 0, 0, 0.9, L.stone + 1);
    s.each(() => { b.at(-198 + i * 66, 62 + 46 * Math.sin((Math.PI * (i + 0.5)) / 7) + 3 * Math.sin(ctx.time.now * 1.2 + i), ctx.time.now * 0.7); });
  }

  const size = s.lang === 'en' ? 88 : s.lang === 'ja' ? 98 : 150;
  const back = s.text(5, 470, s.say('title'), size, ROSE, L.panel);
  const name = s.text(0, 477, s.say('title'), size, CREAM, L.panel);
  s.text(0, 368, s.say('subtitle'), 30, GOLD, L.panel);
  void s.run(0.5, (k) => { for (const a of [back, name]) a.scaleX = a.scaleY = Math.max(0.01, easeBack(k)); });

  const next = clamp(saved.open, 1, LEVELS.length);
  s.button(0, -190, 420, 104, s.say('start') + '  ·  ' + s.say('stage', next), ROSE, L.panel, 'start', () => ctx.goto('play', { stage: next }));
  s.button(0, -318, 420, 88, s.say('endless'), BLUE, L.panel, 'endless', () => ctx.goto('play', { stage: 0 }));
  s.button(-109, -432, 202, 80, s.say('stages'), '#5b57a6', L.panel, 'stages', () => ctx.goto('stages'));
  s.button(109, -432, 202, 80, s.say('ranking'), '#5b57a6', L.panel, 'ranking', () => ctx.platform.rank.show());
  s.text(0, -530, `${saved.stars.reduce((sum, v) => sum + (v || 0), 0)} / ${LEVELS.length * 3} ★     ${s.say('endless')} ${s.say('best', saved.best)}`, 28, '#b9c0e4', L.panel);
}

function stagesScene(ctx: Ctx): void {
  const s = new Stage(ctx);
  sky(s);
  const saved = progress(ctx);
  s.text(0, 560, s.say('stages'), 56, CREAM, L.panel);
  LEVELS.forEach((_, n) => {
    const x = -200 + (n % 3) * 200;
    const y = 400 - Math.floor(n / 3) * 180;
    const open = n < saved.open;
    const back = s.dot(x, y, 58, open ? '#ffe9a8' : '#2a2b60', L.hud);
    const face = s.dot(x, y, 52, open ? '#fffbe6' : '#23245a', L.hud);
    const label = s.text(x, y, String(n + 1), 42, open ? INK : '#5b5fa0', L.panel);
    if (!open) return;
    for (let i = 0; i < 3; i++) s.text(x - 32 + i * 32, y - 80, '★', 30, i < (saved.stars[n] || 0) ? GOLD : '#3c3f80', L.panel);
    ctx.world.spawn({ x: x, y: y, tags: ['button', 'stage-' + (n + 1)] });
    face.onTap(() => {
      ctx.audio.play('tap');
      for (const a of [back, face, label]) void a.tween({ scaleX: 1.12, scaleY: 1.12 }, 0.09);
      ctx.time.after(0.12, () => ctx.goto('play', { stage: n + 1 }));
    });
  });
  s.button(0, -560, 260, 84, s.say('back'), '#5b57a6', L.panel, 'back', () => ctx.goto('title'));
}

interface View { group: Group; halo: Actor; kind: number }

function playScene(ctx: Ctx, data?: unknown): void {
  const s = new Stage(ctx);
  const stageNo = (data as { stage?: number } | undefined)?.stage ?? 1;
  const free = stageNo === 0;
  const river = new River(free ? endless(0) : LEVELS[stageNo - 1], () => ctx.random.next());
  const sound = (name: string, volume = 1): void => ctx.audio.play(name, { volume: volume });
  startMusic(ctx);
  ctx.platform.event('level_start', { level: free ? 'endless' : stageNo });

  // ── scenery ──
  sky(s);
  const midY = (TOP + FLOOR) / 2;
  const high = TOP - FLOOR;
  s.box(0, midY, COLS * CELL + 28, high + 20, '#5a68c8', L.river, 14);
  s.box(0, midY, COLS * CELL + 16, high + 8, '#0c0d2c', L.river, 8);
  for (let c = 0; c < COLS; c++) s.box(cellX(c), midY, CELL - 3, high, c % 2 ? '#161848' : '#191c52', L.river + 1);
  for (let i = 0; i < 16; i++) {
    const a = s.box(ctx.random.range(LEFT + 20, -LEFT - 20), 0, 4, ctx.random.range(30, 90), '#8f9cff', L.river + 2, 2);
    const speed = ctx.random.range(6, 16), from = ctx.random.range(0, high);
    a.alpha = 0.16;
    s.each(() => { a.y = TOP - 50 - ((from + ctx.time.now * speed) % (high - 100)); });
  }
  // The banks.
  const banks = [-1, 1].map((side) => {
    s.box(side * 340, midY, 34, high + 20, '#2f7a70', L.river, 10);
    const edge = s.box(side * 321, midY, 8, high, '#7ff0c8', L.river + 1, 4);
    edge.alpha = 0.5;
    return edge;
  });

  // ── heading ──
  s.box(0, 640, W, 80, '#0c0d2c', L.hud).alpha = 0.6;
  s.text(-240, 640, free ? s.say('endless') : s.say('stage', stageNo), 30, '#cdd6ff', L.hud + 1);
  const scoreText = s.text(20, 640, '0', 44, GOLD, L.hud + 1);
  s.box(-180, 543, 320, 92, '#23255e', L.hud, 18);
  s.box(170, 543, 340, 92, '#23255e', L.hud, 18);
  s.text(60, 543, s.say('next'), 22, '#a9b0d8', L.hud + 1);
  const goalText = s.text(-180, 543, '', 28, CREAM, L.hud + 1);
  const showGoal = (): void => {
    const b = s.say('bridges') + ' ' + river.bridges + (free ? '' : ' / ' + river.level.bridges);
    goalText.setText(river.level.clouds ? b + '\n' + s.say('clouds') + ' ' + river.cloudsLeft : b);
  };

  // The two walk towards each other as bridges are built.
  s.box(0, 418, 620, 6, '#7f8ce8', L.hud, 3).alpha = 0.5;
  const weaver = new Group(ctx, look('weaver'), -285, 456, L.hud + 2);
  const herder = new Group(ctx, look('herder'), 285, 456, L.hud + 2);
  weaver.scale = herder.scale = 0.72;
  let near = 0, nearTo = 0;
  s.each((dt) => {
    near += (nearTo - near) * Math.min(1, dt * 3);
    const x = mix(285, 34, near);
    weaver.at(-x, 456);
    herder.at(x, 456);
  });

  // ── stones ──
  const views = new Map<number, View>();
  const makeStone = (kind: number, x: number, y: number, tags: string[] = []): View => {
    const halo = s.dot(x, y, 44, hueOf(kind), L.stone - 1);
    halo.alpha = 0;
    return { group: new Group(ctx, stoneLook(kind), x, y, L.stone, tags), halo: halo, kind: kind };
  };
  const place = (v: View, x: number, y: number): void => { v.group.at(x, y); v.halo.x = x; v.halo.y = y; };
  const drop = (v: View): void => { v.group.kill(); v.halo.kill(); };
  let lit = new Set<number>();
  river.cells.forEach((c, i) => { if (c) views.set(c.id, makeStone(c.kind, cellX(i % COLS), cellY(Math.floor(i / COLS)), ['stone', 'k' + c.kind])); });
  s.each(() => {
    const glow = 0.34 + 0.05 * Math.sin(ctx.time.now * 1.5);
    views.forEach((v, id) => { v.halo.alpha = lit.has(id) ? glow : 0; });
    for (const b of banks) b.alpha = 0.4 + 0.06 * Math.sin(ctx.time.now * 1.5);
  });

  // ── the falling piece ──
  let hand: View[] = [];
  let ghosts: Actor[] = [];
  let pose = { x: 0, y: 0 };
  let spots: Spot[] = [];
  let hot = false;
  const showGhost = (): void => {
    const to = river.landing();
    hot = river.willBridge();
    ghosts.forEach((g, i) => { g.x = cellX(to[i].col); g.y = cellY(to[i].row); g.visible = to[i].row < ROWS; });
  };
  const clearHand = (): void => {
    for (const v of hand) drop(v);
    for (const g of ghosts) g.kill();
    hand = [];
    ghosts = [];
  };
  const showHand = (): void => {
    clearHand();
    const p = river.piece;
    if (!p) return;
    spots = river.spots(p);
    pose = { x: 0, y: CELL * 0.6 };
    hand = p.kinds.map((k, i) => makeStone(k, cellX(spots[i].col), cellY(spots[i].row), ['hand', 'k' + k, 's' + p.shape]));
    ghosts = p.kinds.map((k) => s.box(0, 0, 60, 60, hueOf(k), L.ghost, 20));
    showGhost();
  };
  /** Follow the rules' piece: the picture slides after it. */
  const follow = (turned = false): void => {
    const to = river.spots(river.piece!);
    if (!turned) { pose.x += cellX(spots[0].col) - cellX(to[0].col); pose.y += cellY(spots[0].row) - cellY(to[0].row); }
    spots = to;
    showGhost();
  };
  s.each((dt) => {
    pose.x -= pose.x * Math.min(1, dt * 26);
    pose.y -= pose.y * Math.min(1, dt * 20);
    hand.forEach((v, i) => place(v, cellX(spots[i].col) + pose.x, cellY(spots[i].row) + pose.y));
    // A steady light, no blinking: the player looks here all the time.
    for (const g of ghosts) { g.alpha = hot ? 0.8 : 0.42; g.scaleX = g.scaleY = hot ? 1.08 : 1; }
    for (const v of hand) v.halo.alpha = hot ? 0.42 : 0;
  });

  let queue: Group[] = [];
  const showQueue = (): void => {
    for (const g of queue) g.kill();
    queue = [];
    river.next.slice(0, 2).forEach((n, q) => {
      const cells = cellsOf(n.shape, 0);
      const cx = (Math.min(...cells.map((c) => c[0])) + Math.max(...cells.map((c) => c[0]))) / 2;
      const cy = (Math.min(...cells.map((c) => c[1])) + Math.max(...cells.map((c) => c[1]))) / 2;
      const scale = q ? 0.3 : 0.4;
      cells.forEach(([x, y], i) => {
        const g = new Group(ctx, stoneLook(n.kinds[i]), 0, 0, L.hud + 2);
        g.scale = scale;
        g.at((q ? 282 : 172) + (x - cx) * CELL * scale, 543 + (y - cy) * CELL * scale * 0.88);
        queue.push(g);
      });
    });
  };

  // ── buttons under the river ──
  type Pad = { name: string; x: number; w: number; face: Actor; icon: Group; push: number };
  const chevron = (turn: number, dx = 0, dy = 0): Part[] => {
    const at = (x: number, y: number, a: number): Part => {
      const t = (turn * Math.PI) / 180;
      return ['r', dx + x * Math.cos(t) - y * Math.sin(t), dy + x * Math.sin(t) + y * Math.cos(t), 34, 11, CREAM, 5, a + turn];
    };
    return [at(0, 10, -45), at(0, -10, 45)];
  };
  const pad = (name: string, x: number, w: number, color: string, icon: Part[]): Pad => {
    s.box(x, PADS_Y - 7, w, 104, '#0a0b26', L.hud, 26);
    const face = s.box(x, PADS_Y, w, 104, color, L.hud + 1, 26);
    ctx.world.spawn({ x: x, y: PADS_Y, tags: ['button', 'pad-' + name] });
    return { name: name, x: x, w: w, face: face, icon: new Group(ctx, icon, x, PADS_Y, L.hud + 2), push: 0 };
  };
  const pads: Pad[] = [
    pad('left', -286, 124, BLUE, chevron(180)),
    pad('right', -152, 124, BLUE, chevron(0)),
    pad('moon', 0, 152, '#2a2b66', [['c', 0, 0, 40, '#4a4d92']]),
    pad('turn', 152, 124, BLUE, [['c', 0, 0, 30, CREAM], ['c', 0, 0, 19, BLUE], ['r', 22, -14, 30, 26, BLUE], ['r', 22, 6, 26, 10, CREAM, 4, 40], ['r', 36, 6, 24, 10, CREAM, 4, -45]]),
    pad('drop', 286, 124, BLUE, [...chevron(-90, 0, 16), ...chevron(-90, 0, -8), ['r', 0, -32, 46, 9, CREAM, 4]]),
  ];
  const moonFace = s.dot(0, PADS_Y, 40, '#fff3b8', L.hud + 3);
  const moonShade = s.dot(0, PADS_Y, 41, '#4a4d92', L.hud + 4);
  let moonK = 0;
  s.each((dt) => {
    for (const p of pads) {
      p.push = Math.max(0, p.push - dt * 7);
      const y = PADS_Y - 6 * Math.min(1, p.push * 2);
      p.face.y = y;
      p.icon.at(p.x, y);
    }
    // The shade slides off as the moon fills.
    moonK += (river.flock / FLOCK - moonK) * Math.min(1, dt * 6);
    const full = river.ready;
    moonFace.scaleX = moonFace.scaleY = full ? 1.05 + 0.02 * Math.sin(ctx.time.now * 2) : 1;
    moonShade.scaleX = moonShade.scaleY = Math.max(0.01, 1 - moonK);
    moonShade.x = -moonK * 24;
    moonShade.y = PADS_Y + moonK * 10;
    moonShade.visible = !full;
  });

  // ── flow of the game ──
  let state: 'wait' | 'fall' | 'busy' | 'over' = 'wait';
  let paused = false;
  let helped = false;
  let sink = 0, rest = 0, shifts = 0;

  const refresh = (): void => {
    showGoal();
    scoreText.setText(String(river.score));
    lit = river.lit();
    nearTo = free ? (river.bridges % 4) / 4 : Math.min(1, river.bridges / river.level.bridges);
  };

  const nextPiece = (): void => {
    const ok = river.enter();
    showQueue();
    if (!ok) { void lose(); return; }
    sink = 0; rest = 0; shifts = 0;
    showHand();
    state = 'fall';
  };

  const flyAway = (stones: { col: number; row: number; kind: number }[]): void => {
    const list = [...stones].sort((a, b) => a.col - b.col);
    list.forEach((st, i) => {
      s.spark(cellX(st.col), cellY(st.row), hueOf(st.kind), 5, 260, 300);
      if (list.length > 14 && i % 2) return;
      const x0 = cellX(st.col), y0 = cellY(st.row);
      const b = new Bird(s, x0, y0, 0.75, L.fly);
      const lift = ctx.random.range(420, 760), side = ctx.random.range(120, 420);
      b.body.angle = 24;
      void s.run(1.15, (k) => {
        b.at(x0 + side * k, y0 + lift * k * k + 40 * Math.sin(k * 6), ctx.time.now);
        b.fade(Math.min(1, (1 - k) * 4));
      }, st.col * 0.03).then(() => b.kill());
    });
  };

  const settle = async (): Promise<void> => {
    let chain = 0;
    for (;;) {
      const wasReady = river.ready;
      const step = Math.floor(river.bridges / 4);
      const b = river.beat(chain + 1);
      if (!b) break;
      chain++;
      // The bridge lights up from the left bank to the right one.
      const all = b.bridges.reduce<Beat['bridges'][0]['stones']>((sum, x) => sum.concat(x.stones), []);
      sound('bridge' + Math.min(4, chain));
      await s.run(0.42, (k) => {
        for (const st of all) {
          const v = views.get(st.id)!;
          const on = clamp((k * (COLS + 3) - st.col) / 3, 0, 1);
          v.group.scale = 1 + 0.22 * Math.sin(on * Math.PI);
          v.group.refresh();
          v.halo.alpha = on;
          v.halo.scaleX = v.halo.scaleY = 1 + 0.25 * on;
        }
      });
      sound('birds');
      flyAway(all);
      const mid = all.reduce((sum, st) => sum + cellY(st.row), 0) / all.length;
      for (const st of all) { drop(views.get(st.id)!); views.delete(st.id); }
      for (const c of b.clouds) {
        s.spark(cellX(c.col), cellY(c.row), '#b9c0e4', 8, 220, 0);
        drop(views.get(c.id)!);
        views.delete(c.id);
      }
      if (b.clouds.length) sound('cloud');
      const words = chain > 1 ? s.say('chain', chain) : b.bridges.length > 1 ? s.say('double') : s.say('bridge');
      s.shout(0, clamp(mid, FLOOR + 160, TOP - 160), words, s.lang === 'en' ? 72 : 64, chain > 1 ? GOLD : CREAM);
      s.shout(0, clamp(mid, FLOOR + 160, TOP - 160) - 74, '+' + b.score, 44, GOLD);
      if (chain >= 3) ctx.camera.shake(3, 0.15);
      refresh();
      await s.run(0.16, () => undefined);
      if (b.falls.length) {
        await s.run(0.26, (k) => {
          for (const f of b.falls) place(views.get(f.id)!, cellX(f.col), cellY(mix(f.from, f.to, easeIn(k))));
        });
        sound('land', 0.7);
      }
      if (!wasReady && river.ready) { sound('moon'); s.shout(0, PADS_Y + 120, s.say('moon'), 40, '#fff3b8', 0.8); }
      if (free) {
        river.level = endless(river.bridges);
        if (Math.floor(river.bridges / 4) > step) { sound('faster'); s.shout(0, 200, s.say('faster'), 56, '#7ff0c8', 0.7); }
      }
    }
  };

  const putDown = async (hard: boolean): Promise<void> => {
    state = 'busy';
    const from = hand.map((v) => ({ x: v.group.x, y: v.group.y }));
    const moving = hand;
    hand = [];
    for (const g of ghosts) g.kill();
    ghosts = [];
    const stones = river.drop();
    stones.forEach((st, i) => {
      moving[i].halo.alpha = 0;
    });
    const far = Math.max(...stones.map((st, i) => from[i].y - cellY(st.row)));
    await s.run(clamp(far / (hard ? 5200 : 2600), 0.03, 0.3), (k) => {
      stones.forEach((st, i) => place(moving[i], mix(from[i].x, cellX(st.col), Math.min(1, k * 3)), mix(from[i].y, cellY(st.row), easeIn(k))));
    });
    // Lying stones carry other tags than falling ones, so an automatic playtest can tell them apart.
    stones.forEach((st, i) => {
      drop(moving[i]);
      moving[i] = makeStone(st.kind, cellX(st.col), cellY(st.row), ['stone', 'k' + st.kind]);
      views.set(st.id, moving[i]);
    });
    sound(hard ? 'drop' : 'land');
    stones.forEach((st) => s.spark(cellX(st.col), cellY(st.row) - 30, '#cdd6ff', 2, 130, 500));
    void s.run(0.16, (k) => { for (const v of moving) { v.group.squash = 1 - 0.18 * Math.sin(k * Math.PI); v.group.refresh(); } });
    river.score += hard ? 2 : 1;
    refresh();
    await settle();
    refresh();
    // The end of the game waits while the pause panel is open.
    while (paused) await s.run(0.1, () => undefined);
    if (river.done && !free) { void win(); return; }
    if (river.over) { void lose(); return; }
    nextPiece();
  };

  const step = (dx: number): boolean => {
    if (state !== 'fall' || paused) return false;
    if (!river.move(dx, 0)) return false;
    if (shifts++ < 12) rest = 0;
    follow();
    sound('move', 0.5);
    return true;
  };
  const down = (): boolean => {
    if (state !== 'fall' || paused || !river.move(0, -1)) return false;
    sink = 0; rest = 0;
    follow();
    return true;
  };
  const turn = (): void => {
    if (state !== 'fall' || paused) return;
    if (!river.turn()) { sound('nope', 0.6); return; }
    if (shifts++ < 12) rest = 0;
    follow(true);
    sound('turn', 0.7);
  };
  const slam = (): void => { if (state === 'fall' && !paused) void putDown(true); };
  const callMoon = (): void => {
    if (state !== 'fall' || paused) return;
    if (!river.call()) { sound('nope', 0.6); return; }
    sound('moon');
    const keep = { ...pose };
    showHand();
    pose = keep;
    for (const v of hand) s.spark(v.group.x, v.group.y, '#fff3b8', 8, 300, 0);
  };

  // ── input ──
  // Held keys and buttons repeat after a short wait.
  let held = '', heldFor = 0;
  let grab: { x: number; y: number; at: number; col: number; lastY: number; moved: boolean } | null = null;
  const act = (name: string): void => {
    const p = pads.find((q) => q.name === name);
    if (p) p.push = 1;
    if (name === 'left') step(-1);
    else if (name === 'right') step(1);
    else if (name === 'down') down();
    else if (name === 'turn') turn();
    else if (name === 'drop') slam();
    else if (name === 'moon') callMoon();
  };
  let wasDown = false;
  const input = (dt: number): void => {
    const p = ctx.input.pointer;
    let holding = '';
    for (const name of ['left', 'right', 'down']) if (ctx.input.down(name)) holding = name;
    for (const name of ['turn', 'drop', 'moon']) if (ctx.input.pressed(name)) act(name);
    const over = pads.find((q) => Math.abs(p.x - q.x) < q.w / 2 + 5 && Math.abs(p.y - PADS_Y) < 64);
    if (p.pressed) {
      if (over) { if (over.name !== 'left' && over.name !== 'right') act(over.name); else if (!p.down) act(over.name); }
      else if (p.y < TOP + 20 && p.y > FLOOR - 10) grab = { x: p.x, y: p.y, at: ctx.time.now, col: 0, lastY: p.y, moved: false };
    }
    if (p.down && !grab && over && (over.name === 'left' || over.name === 'right')) holding = over.name;
    if (holding !== held) { held = holding; heldFor = 0; if (held) act(held); }
    else if (held) {
      heldFor += dt;
      const gap = held === 'down' ? 0.045 : 0.06;
      const wait = held === 'down' ? 0.045 : 0.2;
      while (heldFor > wait + gap) { heldFor -= gap; act(held); }
    }
    if (grab && p.down) {
      const col = Math.round((p.x - grab.x) / (CELL * 0.8));
      while (grab.col !== col) { const d = Math.sign(col - grab.col); step(d); grab.col += d; grab.moved = true; }
      // A slow pull down sinks the piece cell by cell.
      if (ctx.time.now - grab.at > 0.28) {
        while (grab.lastY - p.y > CELL * 0.7) { grab.lastY -= CELL * 0.7; grab.moved = true; down(); }
      }
    }
    if (grab && !p.down && (wasDown || p.pressed)) {
      const fast = ctx.time.now - grab.at < 0.32;
      if (fast && grab.y - p.y > 70 && Math.abs(p.x - grab.x) < grab.y - p.y) slam();
      else if (!grab.moved && Math.hypot(p.x - grab.x, p.y - grab.y) < 26) turn();
      grab = null;
    }
    wasDown = p.down;
  };

  s.each((dt) => {
    if (paused || state === 'over' || state === 'wait') { grab = null; held = ''; return; }
    input(dt);
    if (state !== 'fall') return;
    sink += dt;
    const probe = { ...river.piece!, row: river.piece!.row - 1 };
    if (river.fits(probe)) {
      if (sink >= river.level.pace) down();
    } else {
      rest += dt;
      if (rest > 0.5) void putDown(false);
    }
  });

  // ── panels ──
  const shade = s.box(0, 0, W + 40, H + 40, '#070820', L.shade);
  shade.alpha = 0;
  shade.visible = false;
  const panel = (height: number, title: string, color: string): Actor[] => {
    shade.visible = true;
    void s.run(0.2, (k) => { shade.alpha = 0.72 * k; });
    const top = height / 2;
    return [
      s.box(0, -8, 580, height, INK, L.panel, 34), s.box(0, 0, 580, height, CREAM, L.panel, 34),
      s.box(0, top, 440, 92, color, L.panel, 28), s.text(0, top, title, 44, '#ffffff', L.panel + 1),
    ];
  };
  const closePanel = (parts: Actor[]): void => {
    for (const a of parts) if (a.alive) a.kill();
    void s.run(0.15, (k) => { shade.alpha = 0.72 * (1 - k); }).then(() => { shade.visible = false; });
  };
  const leave = async (scene: string, to?: unknown): Promise<void> => {
    await ctx.platform.ads.break();
    ctx.goto(scene, to);
  };

  const intro = (): void => {
    const lv = river.level;
    const tip = free ? 'tipEndless' : lv.tip;
    const demo = stageNo === 1 || stageNo === 2;
    const height = stageNo === 1 ? 850 : demo ? 660 : stageNo === 0 ? 660 : tip ? 480 : 340;
    const parts = panel(height, free ? s.say('endless') : s.say('stage', stageNo), ROSE);
    const groups: Group[] = [];
    let y = height / 2 - 100;
    parts.push(s.text(0, y, free ? s.say('goalEndless') : s.say(lv.clouds ? 'goalClouds' : 'goal', lv.bridges), 30, INK, L.panel + 1));
    y -= 40;
    if (!free) parts.push(s.text(0, y, s.say('par', lv.par[0]), 24, '#7a76a8', L.panel + 1));
    if (demo) {
      // A small picture of a finished bridge.
      y -= 124;
      parts.push(s.box(0, y, 480, 176, '#191c52', L.panel, 12), s.box(-236, y, 10, 176, '#7ff0c8', L.panel, 5), s.box(236, y, 10, 176, '#7ff0c8', L.panel, 5));
      const path = stageNo === 1 ? [0, 0, 1, 1, 1, 0, 0, 0] : [0, 1, 0, 1, 2, 1, 0, 1];
      path.forEach((r, i) => {
        const g = new Group(ctx, stoneLook(stageNo === 1 ? 0 : 1), 0, 0, L.panel + 1);
        g.scale = 0.7;
        g.at(-196 + i * 56, y - 54 + r * 54);
        groups.push(g);
        if (r > 0) for (let k = 0; k < r; k++) {
          const f = new Group(ctx, stoneLook(stageNo === 1 ? 1 : 0), 0, 0, L.panel + 1);
          f.scale = 0.7;
          f.at(-196 + i * 56, y - 54 + k * 54);
          f.fade(0.45);
          groups.push(f);
        }
      });
      y -= 96;
    }
    if (tip) { y -= 74; parts.push(s.text(0, y, s.say(tip), 28, '#3a3768', L.panel + 1)); }
    // How to play, by finger and by keys.
    if (stageNo <= 1) {
      parts.push(s.text(0, y - 96, s.say('touch'), 24, '#7a76a8', L.panel + 1), s.text(0, y - 170, s.say('keys'), 24, '#7a76a8', L.panel + 1));
    }
    parts.push(...s.button(0, -height / 2 + 76, 320, 92, s.say('go'), ROSE, L.panel + 1, 'go', () => {
      closePanel(parts);
      for (const g of groups) g.kill();
      nextPiece();
    }));
  };

  const pause = (): void => {
    if (paused || state === 'over' || state === 'wait') return;
    paused = true;
    const parts = panel(520, s.say('paused'), BLUE);
    parts.push(...s.button(0, 100, 420, 92, s.say('resume'), ROSE, L.panel + 1, 'resume', () => { closePanel(parts); paused = false; }));
    parts.push(...s.button(0, -20, 420, 84, s.say('retry'), BLUE, L.panel + 1, 'retry', () => { void leave('play', { stage: stageNo }); }));
    parts.push(...s.button(0, -134, 420, 84, s.say(free ? 'back' : 'stages'), '#5b57a6', L.panel + 1, 'stages', () => { void leave(free ? 'title' : 'stages'); }));
  };
  s.button(314, 640, 62, 58, '', '#5b57a6', L.hud + 1, 'pause', pause);
  s.box(305, 641, 8, 26, CREAM, L.hud + 2, 3);
  s.box(323, 641, 8, 26, CREAM, L.hud + 2, 3);

  const win = async (): Promise<void> => {
    state = 'over';
    clearHand();
    nearTo = 1;
    const stars = helped ? 1 : river.stars;
    const saved = progress(ctx);
    for (let i = 0; i < stageNo; i++) saved.stars[i] = saved.stars[i] || 0;
    saved.stars[stageNo - 1] = Math.max(saved.stars[stageNo - 1], stars);
    saved.open = clamp(Math.max(saved.open, stageNo + 1), 1, LEVELS.length);
    ctx.save.set('progress', saved);
    ctx.platform.event('level_end', { level: stageNo, won: true, score: river.score, stars: stars, pieces: river.pieces });
    ctx.platform.event('game_over', { level: stageNo, score: river.score });
    await s.run(1.1, () => undefined);
    sound('win');
    for (let i = 0; i < 5; i++) s.spark(-60 + i * 30, 470, i % 2 ? GOLD : HUES[0], 8, 420, 500);
    await s.run(0.7, () => undefined);
    const parts = panel(640, s.say('won'), ROSE);
    for (let i = 0; i < 3; i++) parts.push(s.text(-130 + i * 130, 180 + (i === 1 ? 18 : 0), '★', 120, '#ddd6c4', L.panel + 1));
    parts.push(s.text(0, 58, s.say('score', river.score), 46, INK, L.panel + 1));
    parts.push(s.text(0, 4, s.say('pieces', river.pieces) + '   ·   ' + s.say('par', river.level.par[0]), 22, '#7a76a8', L.panel + 1));
    const last = stageNo === LEVELS.length;
    parts.push(...s.button(0, -90, 420, 96, last ? s.say('endless') : s.say('onward'), ROSE, L.panel + 1, 'next', () => { void leave('play', { stage: last ? 0 : stageNo + 1 }); }));
    parts.push(...s.button(-108, -214, 204, 80, s.say('retry'), GOLD, L.panel + 1, 'retry', () => { void leave('play', { stage: stageNo }); }));
    parts.push(...s.button(108, -214, 204, 80, s.say('stages'), '#5b57a6', L.panel + 1, 'stages', () => { void leave('stages'); }));
    for (let i = 0; i < stars; i++) {
      await s.run(0.28, () => undefined);
      const star = s.text(-130 + i * 130, 180 + (i === 1 ? 18 : 0), '★', 120, '#f5a623', L.panel + 2);
      sound('star' + (i + 1));
      void s.run(0.25, (k) => { star.scaleX = star.scaleY = mix(2.2, 1, easeOut(k)); star.alpha = Math.min(1, k * 2); });
    }
  };

  const lose = async (): Promise<void> => {
    state = 'over';
    clearHand();
    sound('lose');
    void s.run(0.6, (k) => { views.forEach((v) => { v.group.fade(1 - 0.5 * k); }); });
    await s.run(0.8, () => undefined);
    const saved = progress(ctx);
    const record = free && river.score > saved.best;
    if (record) { saved.best = river.score; saved.bridges = river.bridges; ctx.save.set('progress', saved); }
    if (free) ctx.platform.rank.submit(river.score);
    ctx.platform.event('level_end', { level: free ? 'endless' : stageNo, won: false, score: river.score, stars: 0, pieces: river.pieces, bridges: river.bridges });
    ctx.platform.event('game_over', { level: free ? 'endless' : stageNo, score: river.score });
    const offer = !helped && ctx.platform.ads.rewardReady;
    const height = offer ? 640 : 530;
    const parts = panel(height, s.say('lost'), BLUE);
    let y = height / 2 - 110;
    parts.push(s.text(0, y, s.say('score', river.score) + '   ·   ' + s.say('built', river.bridges), 36, INK, L.panel + 1));
    y -= 50;
    parts.push(s.text(0, y, free ? (record ? s.say('record') : s.say('best', saved.best)) : s.say('goal', river.level.bridges), 26, record ? ROSE : '#7a76a8', L.panel + 1));
    y -= 92;
    if (offer) {
      parts.push(...s.button(0, y, 480, 92, s.say('more'), '#1f9a80', L.panel + 1, 'more', () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (!seen) return;
          helped = true;
          closePanel(parts);
          for (const id of river.rescue()) {
            const v = views.get(id)!;
            s.spark(v.group.x, v.group.y, hueOf(v.kind), 3, 200, 0);
            drop(v);
            views.delete(id);
          }
          views.forEach((v) => v.group.fade(1));
          refresh();
          nextPiece();
        });
      }));
      y -= 116;
    }
    parts.push(...s.button(0, y, 420, 92, s.say('retry'), ROSE, L.panel + 1, 'retry', () => { void leave('play', { stage: stageNo }); }));
    parts.push(...s.button(0, y - 112, 420, 80, s.say(free ? 'back' : 'stages'), '#5b57a6', L.panel + 1, 'stages', () => { void leave(free ? 'title' : 'stages'); }));
  };

  refresh();
  showQueue();
  ctx.time.after(0.25, intro);
}

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES,
    sounds: {
      tap: 'tap.wav', move: 'move.wav', turn: 'turn.wav', nope: 'nope.wav', land: 'land.wav', drop: 'drop.wav',
      bridge1: 'bridge1.wav', bridge2: 'bridge2.wav', bridge3: 'bridge3.wav', bridge4: 'bridge4.wav', birds: 'birds.wav',
      cloud: 'cloud.wav', moon: 'moon.wav', faster: 'faster.wav', win: 'win.wav', lose: 'lose.wav',
      star1: 'star1.wav', star2: 'star2.wav', star3: 'star3.wav',
    },
    music: { river: 'river.wav' },
  },
  actions: {
    left: { kind: 'button', label: '◀', keys: ['ArrowLeft', 'KeyA'] },
    right: { kind: 'button', label: '▶', keys: ['ArrowRight', 'KeyD'] },
    down: { kind: 'button', label: '▼', keys: ['ArrowDown', 'KeyS'] },
    turn: { kind: 'button', label: '⟳', keys: ['ArrowUp', 'KeyW', 'KeyX'] },
    drop: { kind: 'button', label: '⤓', keys: ['Space'] },
    moon: { kind: 'button', label: '☽', keys: ['KeyC', 'ShiftLeft'] },
  },
  start: 'title',
  // The game draws its own buttons under the river, so the engine's pads stay hidden.
  scenes: {
    title: { enter: titleScene, controls: 'none' },
    stages: { enter: stagesScene, controls: 'none' },
    play: { enter: playScene, controls: 'none' },
  },
});
