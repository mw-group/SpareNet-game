// Foxfire Festival: a small fox carries a lantern through a night festival.
//
// One resource drives everything: the lantern flame. It burns down with time, being hurt
// costs flame, and the mid-air "foxfire leap" is paid with flame. Fireflies feed it.
// When it goes out, the run ends at the last stone lantern the fox lit.
import { defineGame, type Actor, type Ctx, type ShapeDef, type SheetDef, type TextDef } from '../../../engine/api/core';
import { fx, type ParticleDef } from '../../../engine/api/fx';
import { skin, type Face, type SkinStyle } from '../../../engine/api/skin';
import { platformer } from '../../../engine/api/platformer';
import { hear, MUSIC, SOUNDS } from './sounds';

const W = 960;
const H = 540;
const T = 48;
// Screens of another shape than 16:9 show more of the world around the design area,
// so everything that fills the screen is drawn this large.
const FULL_W = 1400;
const FULL_H = 900;

// ───────── Tuning ─────────

const RUN_SPEED = 280;
/** Way covered in one stride of the drawn fox, whose legs follow the way and not the clock. */
const STRIDE = 150;
const ACCEL_GROUND = 2400;
const ACCEL_AIR = 1700;
const BRAKE_GROUND = 2900;
const BRAKE_AIR = 900;
const JUMP_SPEED = 760;
const LEAP_SPEED = 660;
const DRUM_SPEED = 1100;
const STOMP_SPEED = 620;
const GRAVITY_RISE = 1900;
const GRAVITY_APEX = 1100;
const GRAVITY_FALL = 2500;
const MAX_FALL = 820;
const JUMP_BUFFER = 0.13;
const COYOTE = 0.1;

const FLAME_FIREFLY = 0.04;
const FLAME_STOMP = 0.05;
const FLAME_CHECKPOINT = 0.3;
const COST_LEAP = 0.05;
const COST_HURT = 0.18;
const COST_FALL = 0.15;

const BODY_W = 30;
const BODY_H = 46;

const PAL = {
  sky: ['#0d1030', '#141640', '#1f1c52', '#2f2462', '#472d6b'],
  moon: '#fff1c9',
  moonHalo: '#fff1c918',
  star: '#d9d4ff',
  hillFar: '#1a1a48',
  hillNear: '#151438',
  roof: '#110f2c',
  roofLit: '#ffb85c',
  ground: '#33274f',
  groundDeep: '#261d3e',
  groundTop: '#6f9a5c',
  groundLip: '#4c7348',
  stone: '#8d88a8',
  stoneDark: '#5f5a7c',
  wood: '#8a5a3c',
  woodDark: '#5c3a2a',
  awning: ['#e8504f', '#3f8fc9', '#e79a3a', '#5aa56b'],
  cream: '#fff4e0',
  fox: '#ff9140',
  foxLight: '#ffb36b',
  foxDark: '#d96a24',
  ink: '#1a1430',
  lantern: '#ffd27a',
  lanternOff: '#5a4a5c',
  warm: '#ffb84d',
  glow: '#ffbe5c12',
  foxfire: '#6fe7ff',
  foxfireDeep: '#3aa8ff',
  firefly: '#d8ff7a',
  fireflyGlow: '#d8ff7a30',
  red: '#e0344b',
  danger: '#ff5a5a',
  ghost: '#8c5bd6',
  ghostDark: '#6a3fb0',
  moth: '#9fb4d8',
  mothDark: '#6d82ad',
  bambooDark: '#7f9c4e',
  gold: '#ffd84a',
  text: '#fff6e6',
  dim: '#b9b2d6',
  panel: '#1c1838e6',
  panelLit: '#3a2f6b',
  dark: '#05040f',
};

// ───────── Text ─────────

type Lang = 'ja' | 'en' | 'zh';

const TEXT = {
  title: { ja: '狐火夜祭', en: 'Foxfire Festival', zh: '狐火夜祭' },
  tagline: {
    ja: '灯りが消えるまえに、神社へ。',
    en: 'Reach the shrine before the light goes out.',
    zh: '在灯火熄灭之前，赶到神社。',
  },
  pick: {
    ja: 'クリック、または ← → と Space でえらぶ',
    en: 'Click a stage, or use ← → and Space',
    zh: '点一下关卡，或用 ← → 和空格选择',
  },
  pickPad: { ja: 'スティックと A でえらぶ', en: 'Choose with the stick and A', zh: '用摇杆和 A 键选择' },
  pickTouch: { ja: 'ステージをタップ', en: 'Tap a stage', zh: '点一下关卡' },
  locked: { ja: 'まだ行けない', en: 'Locked', zh: '尚未开放' },
  best: { ja: '最高', en: 'Best', zh: '最高' },
  paused: { ja: 'ひとやすみ', en: 'Paused', zh: '暂停' },
  resume: { ja: 'つづける', en: 'Resume', zh: '继续' },
  restart: { ja: '最初から', en: 'Restart', zh: '重新开始' },
  toTitle: { ja: 'タイトルへ', en: 'Title', zh: '回标题' },
  next: { ja: 'つぎへ', en: 'Next', zh: '下一关' },
  again: { ja: 'もう一度', en: 'Play again', zh: '再来一次' },
  goOn: { ja: '灯籠から', en: 'Continue', zh: '从灯笼继续' },
  relight: { ja: '広告で全回復', en: 'Ad: full flame', zh: '看广告满血' },
  rank: { ja: 'ランキング', en: 'Ranking', zh: '排行榜' },
  cleared: { ja: '灯りがとどいた', en: 'The light arrived', zh: '灯火送到了' },
  failed: { ja: '灯りが消えた', en: 'The light went out', zh: '灯火熄灭了' },
  failedTip: {
    ja: 'ホタルをつなぐと、灯りは長もちする。',
    en: 'Follow the fireflies to keep the flame alive.',
    zh: '沿着萤火虫走，灯火能烧得更久。',
  },
  ending: {
    ja: 'その夜、祭りの灯りは朝まで消えなかった。',
    en: 'That night, the festival lights burned until morning.',
    zh: '那一夜，祭典的灯火一直亮到了天明。',
  },
  newBest: { ja: '新記録', en: 'New best', zh: '新纪录' },
  flies: { ja: 'ホタル', en: 'Fireflies', zh: '萤火虫' },
  flameLeft: { ja: '残りの灯り', en: 'Flame left', zh: '剩余灯火' },
  time: { ja: 'タイム', en: 'Time', zh: '用时' },
  sec: { ja: '秒', en: 's', zh: '秒' },
  leapPoor: { ja: '灯りが足りない', en: 'Not enough flame', zh: '灯火不够' },
} as const;

const LEVEL_NAMES: Record<Lang, string>[] = [
  { ja: '参道', en: 'Lantern Road', zh: '参道' },
  { ja: '屋台通り', en: 'Stall Street', zh: '摊贩街' },
  { ja: '石段', en: 'Stone Stairs', zh: '石阶' },
];

const HINTS: Record<Lang, string>[] = [
  { ja: '左右でうごく', en: 'Move left and right', zh: '左右移动' },
  { ja: 'ジャンプ　長く押すと高くとぶ', en: 'Jump: hold to go higher', zh: '跳跃：按得越久跳得越高' },
  { ja: '灯りは少しずつ消える　ホタルで元気に', en: 'The flame burns down. Fireflies feed it', zh: '灯火会慢慢变小，萤火虫能补充' },
  { ja: 'おばけは上からふめる', en: 'Stomp ghosts from above', zh: '可以从上面踩妖怪' },
  { ja: '空中でもう一度ジャンプ　灯りを使って大ジャンプ', en: 'Jump again in mid-air: a leap that uses flame', zh: '空中再跳一次：狐火跳，消耗灯火' },
  { ja: '太鼓にのると高くはねる', en: 'Drums bounce you high', zh: '踩上太鼓会高高弹起' },
  { ja: '石灯籠に火がつくと、ここから再開できる', en: 'Lit stone lanterns save your place', zh: '点亮石灯笼，失败后可从这里继续' },
];

function langOf(ctx: Ctx): Lang {
  const l = ctx.platform.lang.slice(0, 2);
  return l === 'ja' || l === 'zh' ? l : 'en';
}

// ───────── Levels ─────────
//
// A level is a list of segments from left to right: [width, ground height, things].
// Units are tiles. Ground height 0 is a pit. A thing is "<kind><column>,<height>,<extra>";
// column counts from the segment's left edge, height from its ground (in a pit, from the
// ground before it). Kinds:
//   @ start   G goal   C stone lantern (checkpoint)   * firefly   M fox mask
//   = awning, extra is its length   x / y platform moving sideways / up and down, extra is the reach
//   U umbrella ghost   W moth   ^ bamboo spikes   D drum   h hint, extra is the index
//   t pine tree   b bamboo   s festival stall   l lantern string, extra is its length

type Segment = [number, number, string];

interface Level {
  /** Flame lost per second. */
  drain: number;
  /** Seconds under which the clear earns a time bonus. */
  par: number;
  segments: Segment[];
}

const LEVELS: Level[] = [
  {
    drain: 0.017,
    par: 75,
    segments: [
      [15, 3, '@3 t1 h7,3.4,0 l5,5,8 *9,0.7 *10,0.7 *11,0.7 s13'],
      [5, 4, 'h2,3.4,1 *1,1.2 *2,1.6 *3,1.2'],
      [4, 5, '*1,0.8 *2,0.8 t3'],
      [9, 3, 's3 l1,5,7 *4,0.7 *5,0.7 *6,0.7'],
      [2, 0, '*0,1.8 *1,1.8'],
      [10, 3, 'h5,3.4,2 *3,0.7 *5,0.7 *7,0.7 t8'],
      [3, 0, '*0,1.7 *1,2.2 *2,1.7'],
      [14, 3, 'h5,3.4,3 U8 b1 l3,5,9 *10,0.7 *11,0.7'],
      [15, 3, '=2,2,4 *3,2.7 *4,2.7 =7,4,4 M8.5,4.8 *7,4.7 *10,4.7 b0 U11'],
      [11, 3, 'C5 h5,3.4,6 t8'],
      [10, 3, 'h5,3.4,4 *4,0.7 *7,0.7'],
      [5, 0, '*0,1.8 *1,2.6 *2,3 *3,2.6 *4,1.8'],
      [9, 3, 'b2 ^5 ^6 *5,2 *6,2 l1,5,6'],
      [8, 3, 'U4 *3,0.7 *6,0.7'],
      [7, 3, 'D4 h3,3.4,5 *4,2.4 *4,3.4 *4,4.4'],
      [8, 7, 'M1,3.2 *3,0.7 *4,0.7 *5,0.7 t6'],
      [4, 5, '*1,0.7 *2,0.7'],
      [3, 0, '*1,1.8'],
      [10, 3, 'U4 U7 b1 *5,2.2'],
      [4, 0, '=1,1,2 *1,1.8 *2,1.8'],
      [6, 3, '=1,3,3 M2,3.8 *4,0.7'],
      [14, 3, 'l1,5,9 s2 s5 *3,0.7 *4,0.7 *5,0.7 G9'],
    ],
  },
  {
    drain: 0.019,
    par: 85,
    segments: [
      [12, 3, '@3 s2 s6 l1,5,10 *7,0.7 *8,0.7 *9,0.7'],
      [6, 0, '=1,1,2 =4,2,2 *1,1.8 *2,1.8 *4,2.8 *5,2.8'],
      [9, 4, 'U5 s2 *3,0.7 *7,0.7'],
      [8, 0, 'x4,0.4,2 *2,2 *4,2 *6,2'],
      [10, 3, 'b1 W5,1.6 *4,0.7 *5,0.7 *6,0.7 t8'],
      [16, 3, '=1,2,4 =6,4,4 =11,2,4 *2,2.7 *3,2.7 *7,4.7 *8,4.7 *12,2.7 *13,2.7 M8,6 ^6 ^7 ^8 ^9 b0 t15'],
      [7, 3, 'C3 t5'],
      [7, 0, 'x3,0.2,2 W3,3.2 *1,1.8 *5,1.8'],
      [8, 3, 'D4 s1 *4,2.4 *4,3.6 *4,4.8'],
      [9, 8, 'U5 *2,0.7 *3,0.7 *7,0.7 l1,4,7'],
      [6, 0, 'M3,1.7 *1,1.6 *5,1.2 =2,-3,3'],
      [10, 4, 'U3 U7 b8 *5,2.2'],
      [5, 0, 'y2,1,2 *2,3'],
      [8, 7, 'W4,1.7 *2,0.7 *5,0.7 t7'],
      [7, 3, 'C2 *4,0.7 *5,0.7'],
      [5, 0, '*0,1.8 *1,2.6 *2,3 *3,2.6 *4,1.8'],
      [12, 3, '^3 ^4 U8 *3,2 *4,2 =6,3,3 M7,3.8 t10'],
      [9, 0, '=1,1,2 x5,1,1.5 *1,1.8 *2,1.8 *5,2.4'],
      [16, 3, 'l1,5,12 s2 s5 s8 *3,0.7 *4,0.7 *5,0.7 *6,0.7 G12'],
    ],
  },
  {
    drain: 0.021,
    par: 95,
    segments: [
      [10, 3, '@3 b1 b5 *6,0.7 *7,0.7'],
      [3, 4, '*1,0.7'],
      [3, 5, '*1,0.7'],
      [7, 6, 'U4 b2 *5,2.2'],
      [4, 0, '*0,1.8 *1,2.2 *2,2.2 *3,1.8'],
      [9, 6, '^4 W6,2 *4,2 b8'],
      [4, 0, 'y1.5,1,2 *1.5,3.4'],
      [7, 9, 'C3 t5 *5,0.7'],
      [7, 0, 'x3,0,2 W3,2.8 *1,1.8 *3,1.8 *5,1.8'],
      [8, 8, 'U3 U6 b1 =2,3,3 M3,3.8 *5,2.2'],
      [5, 0, '*0,1.8 *1,2.6 *2,3 *3,2.6 *4,1.8'],
      [7, 8, 'D4 ^5 *4,2.4 *4,3.6 *4,4.8'],
      [8, 13, 'U4 b2 *2,0.7 *6,0.7 t7'],
      [9, 0, '=1,-1,2 =4,-3,2 =7,-1,1 W5,0.5 *1,-0.2 *4,-2.2 *5,-2.2 M5,-1'],
      [8, 11, 'C3 *5,0.7 *6,0.7 b7'],
      [3, 12, '^1 *1,2'],
      [4, 13, 'U2 *2,2.2'],
      [10, 0, 'x2,0,1.5 x7,1,1.5 W5,3 *2,1.8 *5,2.2 *7,2.6'],
      [6, 14, '^3 *3,2 b1'],
      [6, 0, '=2,1,2 *2,1.8 *3,1.8 M3,4'],
      [16, 14, 'l1,5,12 s2 s5 *3,0.7 *4,0.7 *5,0.7 *6,0.7 G11'],
    ],
  },
];

interface Thing { kind: string; x: number; y: number; extra: number; segL: number; segR: number }
interface Block { x: number; w: number; top: number }

/** Turn a level into world pixels. The level starts at x = 0 and y = 0 is its lowest line. */
function layout(level: Level): { blocks: Block[]; things: Thing[]; width: number } {
  const blocks: Block[] = [];
  const things: Thing[] = [];
  let col = 0;
  let base = 3;
  for (const [w, g, text] of level.segments) {
    if (g > 0) {
      base = g;
      const last = blocks[blocks.length - 1];
      // Neighbouring segments of one height become one block, so there is no seam to trip on.
      if (last && last.top === g * T && last.x + last.w === col * T) last.w += w * T;
      else blocks.push({ x: col * T, w: w * T, top: g * T });
    }
    for (const word of text.split(' ')) {
      const m = /^([^\d.,-])(-?[\d.]+)?(?:,(-?[\d.]+))?(?:,(-?[\d.]+))?$/.exec(word);
      if (!m) continue;
      things.push({
        kind: m[1],
        x: (col + Number(m[2] ?? 0) + 0.5) * T,
        y: (base + Number(m[3] ?? 0)) * T,
        extra: Number(m[4] ?? 0),
        segL: col * T,
        segR: (col + w) * T,
      });
    }
    col += w;
  }
  return { blocks, things, width: col * T };
}

// ───────── Helpers ─────────

function clamp(v: number, lo: number, hi: number): number {
  return Math.max(lo, Math.min(hi, v));
}

function approach(v: number, target: number, step: number): number {
  return v < target ? Math.min(target, v + step) : Math.max(target, v - step);
}

/** Frame-rate independent smoothing factor. */
function ease(rate: number, dt: number): number {
  return 1 - Math.exp(-rate * dt);
}

function rect(width: number, height: number, color: string, radius = 0): ShapeDef {
  return { kind: 'rect', width, height, color, radius };
}

function circle(radius: number, color: string): ShapeDef {
  return { kind: 'circle', radius, color };
}

function put(ctx: Ctx, x: number, y: number, layer: number, shape: ShapeDef, angle = 0, tags: string[] = []): Actor {
  const a = ctx.world.spawn({ x, y, shape, layer, tags });
  if (angle) a.angle = angle;
  return a;
}

/** An actor that remembers its offset from the thing it belongs to. */
function part(ctx: Ctx, ox: number, oy: number, layer: number, shape: ShapeDef, angle = 0, tags: string[] = []): Actor {
  const a = put(ctx, ox, oy, layer, shape, angle, tags);
  a.state.ox = ox;
  a.state.oy = oy;
  return a;
}

/** Every text has a dark rim and a small shadow, so it reads well on sky, lanterns and lacquer alike. */
function inked(size: number): Pick<TextDef, 'outline' | 'shadow' | 'font'> {
  return { font: 'sign', outline: { color: '#1a1030', width: Math.max(2, Math.round(size * 0.11)) }, shadow: { color: '#0b0620a0', dy: -Math.max(1, Math.round(size * 0.07)) } };
}

function label(ctx: Ctx, x: number, y: number, text: string, size: number, color: string, layer = 60, more: Partial<TextDef> = {}): Actor {
  return ctx.world.spawn({ x, y, text: { text, size, color, align: 'center', ...inked(size), ...more }, layer });
}

/** Ground height at x, or of the closest block when x is over a pit. */
function floorNear(blocks: Block[], x: number): number {
  let best = 0, dist = Infinity;
  for (const b of blocks) {
    const d = Math.max(b.x - x, x - b.x - b.w, 0);
    if (d < dist) { dist = d; best = b.top; }
  }
  return best;
}

// ───────── Pictures ─────────
//
// Everything has a look made of shapes. Naming a picture in READY switches that one thing to
// its file in assets/; the others keep their shapes. art.md lists size and content of each file.

const READY: string[] = ['fox', 'umbrella', 'moth', 'stall_red', 'stall_orange', 'stall_green', 'stall_blue', 'lamp_off', 'lamp_on', 'torii_lantern_on', 'mask', 'lift', 'sky',
  'moon', 'hills', 'town', 'torii', 'pine', 'bamboo', 'drum', 'spikes', 'firefly', 'lantern_a', 'lantern_b', 'light', 'ground_tiles',
  'awning_red', 'awning_blue', 'awning_orange', 'awning_green', 'post', 'torii_on', 'tuft', 'hydrangea', 'rocks', 'reeds', 'sign', 'ui_panel', 'ui_btn_main', 'ui_btn_side', 'ui_plate', 'ui_round', 'ui_bar', 'ic_lantern', 'ic_lock', 'fx_flame', 'fx_petal'];

/** Display size of every picture. The files may be larger, for sharp screens. */
const SIZE: Record<string, [number, number]> = {
  stall_red: [150, 140], stall_blue: [150, 140], stall_orange: [150, 140], stall_green: [150, 140],
  lamp_off: [60, 96], lamp_on: [60, 96], drum: [72, 44], spikes: [48, 44], lift: [144, 48],
  torii: [250, 205], torii_lantern_on: [54, 64], mask: [48, 48], firefly: [40, 40],
  pine: [130, 180], bamboo: [110, 290], lantern_a: [28, 34], lantern_b: [28, 34],
  sky: [1400, 900], moon: [240, 240], hills: [1890, 320], town: [2160, 360],
  awning_red: [192, 34], awning_blue: [192, 34], awning_orange: [192, 34], awning_green: [192, 34], post: [12, 83], torii_on: [250, 205],
  tuft: [44, 26], hydrangea: [64, 48], rocks: [64, 32], reeds: [300, 170],
  sign: [240, 66], ui_panel: [300, 200], ui_btn_main: [220, 68], ui_btn_side: [220, 68], ui_plate: [200, 48], ui_round: [56, 56], ui_bar: [220, 30],
  ic_lantern: [36, 46], ic_lock: [36, 42], fx_flame: [48, 64], fx_petal: [24, 20],
  fox: [128, 96], umbrella: [72, 80], moth: [72, 56], light: [128, 128], ground_tiles: [48, 152],
};

/** Sheet files are drawn this many times larger than they show. */
const SHEET_SCALE = 2;

const IMAGES: Record<string, string> = Object.fromEntries(
  Object.keys(SIZE).filter((n) => READY.includes(n) && !['fox', 'umbrella', 'moth', 'ground_tiles'].includes(n)).map((n) => [n, n + '.png']),
);

const cell = (name: string): { frameWidth: number; frameHeight: number } => ({ frameWidth: SIZE[name][0] * SHEET_SCALE, frameHeight: SIZE[name][1] * SHEET_SCALE });

const ALL_SHEETS: Record<string, SheetDef> = {
  fox: {
    file: 'fox.png', ...cell('fox'),
    anims: {
      idle: { frames: [0], fps: 1 }, blink: { frames: [2], fps: 1 }, sit: { frames: [3], fps: 1 },
      // One stride: stretched, front feet down, passing, gathered, push off. steady-run.py keeps the head in place.
      ...Object.fromEntries([9, 4, 6, 8, 7, 5].map((n, i) => ['run' + i, { frames: [n], fps: 1 }])),
      jump: { frames: [12], fps: 1 }, top: { frames: [13], fps: 1 }, fall: { frames: [14], fps: 1 }, hurt: { frames: [15], fps: 1 },
    },
  },
  umbrella: {
    file: 'umbrella.png', ...cell('umbrella'),
    anims: { crouch: { frames: [0], fps: 1 }, spring: { frames: [1], fps: 1 }, air: { frames: [2], fps: 1 }, flat: { frames: [3], fps: 1 } },
  },
  moth: {
    file: 'moth.png', ...cell('moth'),
    anims: { fly: { frames: [0, 1, 2, 1], fps: 11 }, flat: { frames: [3], fps: 1 } },
  },
  // 16 columns of ground in five rows: middle, left ends, right ends. cut-ground.py makes them from ground.png.
  ground_tiles: {
    file: 'ground_tiles.png', ...cell('ground_tiles'),
    anims: Object.fromEntries(Array.from({ length: 80 }, (_, i) => ['g' + i, { frames: [i], fps: 1 }])),
  },
};
const SHEETS: Record<string, SheetDef> = Object.fromEntries(Object.entries(ALL_SHEETS).filter(([n]) => READY.includes(n)));

/** The feet stand this far above the bottom edge of a sheet frame. */
const FEET_LINE = 4;

/** A picture, or the first frame of a sheet, at its display size. */
function picture(ctx: Ctx, name: string, x: number, y: number, layer: number, tags: string[] = []): Actor {
  const [width, height] = SIZE[name];
  return ctx.world.spawn({ x, y, layer, tags, size: { width, height }, ...(SHEETS[name] ? { sheet: { name } } : { image: name }) });
}

/** A picture standing on y (its bottom edge). */
function stand(ctx: Ctx, name: string, x: number, y: number, layer: number): Actor {
  return picture(ctx, name, x, y + SIZE[name][1] / 2, layer);
}

/** The surface lies this far under the upper edge of a ground tile. */
const TILE_ABOVE = 20;
/** The flat colour in which the ground tiles end. */
const SOIL = '#221536';

/** One column of ground, 48 wide, with its surface at `top`. `end`: 1 the left end of a piece, 2 the right end. */
function groundTile(ctx: Ctx, x: number, top: number, column: number, end = 0): Actor {
  const a = picture(ctx, 'ground_tiles', x, top + TILE_ABOVE - SIZE.ground_tiles[1] / 2, 1);
  animate(a, 'g' + ((end && end * 2 - 1 + (Math.abs(column) % 2)) * 16 + (((column % 16) + 16) % 16)));
  return a;
}

/** Ground across the whole screen, for the title and the result. */
function groundFloor(ctx: Ctx, top: number): void {
  const n = Math.ceil(FULL_W / 2 / T);
  for (let i = -n; i <= n; i++) groundTile(ctx, i * T, top, i);
  put(ctx, 0, top - 330, 0.9, rect(FULL_W, 420, SOIL));
}

/** Start an animation unless it is already running. */
function animate(a: Actor, anim: string): void {
  if (a.state.anim === anim) return;
  a.state.anim = anim;
  a.play(anim);
}


/** Load every sound early, silently, so the first jump is not late. */
function warmSounds(ctx: Ctx): void {
  for (const name of Object.keys(SOUNDS)) ctx.audio.play(name, { volume: 0 });
}

// Prefixed: games served from one address share the same device storage.
const SAVE = 'kitsunebi.progress';

interface Progress { cleared: number; best: number[]; masks: boolean[][] }

function loadProgress(ctx: Ctx): Progress {
  const p = ctx.save.get<Progress | null>(SAVE, null);
  if (p && Array.isArray(p.best) && Array.isArray(p.masks)) return p;
  return { cleared: 0, best: LEVELS.map(() => 0), masks: LEVELS.map(() => [false, false, false]) };
}

// ───────── Particles ─────────
// Reused actors: creating and destroying a node per spark would cost more than the spark is worth.

interface Bit { a: Actor; size: number; vx: number; vy: number; g: number; life: number; max: number; grow: number }

/** A face from a picture, cut in nine parts. `edge` is how far its corners reach in, in shown pixels: left, top, right, bottom. */
const cut = (image: string, ...edge: [number, number, number, number]): Face => ({ image, scale: 1 / 3, inset: edge.map((v) => v * 3) as [number, number, number, number] });

/** Black, red and indigo lacquer with gold: each piece is a picture once it is in READY, a drawn face before. */
const LACQUER_FACES: Record<string, Face> = {
  panel: IMAGES.ui_panel ? cut('ui_panel', 54, 34, 54, 34)
    : { color: '#2a2358', color2: '#161033', radius: 18, border: { color: '#e8bf6a', width: 3 }, gloss: 0.06, shadow: { color: '#00000080', dy: 8, blur: 18 } },
  main: IMAGES.ui_btn_main ? cut('ui_btn_main', 30, 24, 30, 24)
    : { color: '#e8505a', color2: '#b3222f', radius: 15, edge: 6, edgeColor: '#6d1020', gloss: 0.3, border: { color: '#ffd98a', width: 2 }, shadow: { color: '#00000070', dy: 5, blur: 10 } },
  side: IMAGES.ui_btn_side ? cut('ui_btn_side', 30, 24, 30, 24)
    : { color: '#4a4594', color2: '#2c2860', radius: 15, edge: 6, edgeColor: '#171338', gloss: 0.25, border: { color: '#c9a25a', width: 2 }, shadow: { color: '#00000070', dy: 5, blur: 10 } },
  plate: IMAGES.ui_plate ? cut('ui_plate', 24, 20, 24, 20)
    : { color: '#2b2440', color2: '#120d22', radius: 21, gloss: 0.2, border: { color: '#c9a25a', width: 2 }, shadow: { color: '#00000060', dy: 3, blur: 6 } },
  round: IMAGES.ui_round ? { image: 'ui_round', scale: 1 / 3, inset: [0, 0, 0, 0] }
    : { color: '#2b2440', color2: '#120d22', radius: 27, gloss: 0.25, border: { color: '#e8bf6a', width: 2 }, shadow: { color: '#00000060', dy: 3, blur: 6 } },
  sign: IMAGES.sign ? cut('sign', 26, 18, 26, 18)
    : { color: '#6b4630', color2: '#4a2e22', radius: 10, edge: 4, edgeColor: '#2a1812', border: { color: '#c9a25a', width: 2 }, shadow: { color: '#00000060', dy: 4, blur: 8 } },
  groove: IMAGES.ui_bar ? cut('ui_bar', 16, 12, 16, 12)
    : { color: '#0c0818', color2: '#1d1636', radius: 9, border: { color: '#c9a25a', width: 2 } },
  fill: { border: { color: '#ffffff40', width: 1 }, shadow: { color: '#00000000' }, color: '#ffe29a', color2: '#f08a2c', radius: 6, gloss: 0.4 },
  fillLow: { border: { color: '#ffffff40', width: 1 }, shadow: { color: '#00000000' }, color: '#ff8f8a', color2: '#c81f35', radius: 6, gloss: 0.4 },
  choice: { color: '#ffd98a30', color2: '#ffb84d30', radius: 20, border: { color: '#ffe6a8', width: 3 }, shadow: { color: '#ffb84d90', dy: 0, blur: 14 } },
};
// A face without a picture of its own must not take over the one of `panel`.
for (const f of Object.values(LACQUER_FACES)) if (!f.image) f.image = undefined;
/** The same faces for the engine's own windows (pause). */
const LACQUER: SkinStyle = {
  font: 'sign',
  panels: LACQUER_FACES, panel: LACQUER_FACES.panel,
  button: { ...LACQUER_FACES.side, text: { size: 25, color: '#fffdf2', ...inked(25) } },
  buttons: { primary: { ...LACQUER_FACES.main } },
  controls: {
    button: { ...(IMAGES.ui_round ? LACQUER_FACES.round : { ...LACQUER_FACES.round, border: { color: '#e8bf6a', width: 3 } }), text: { size: 21, color: '#fff3d0', ...inked(21) } },
    buttons: { jump: { label: { ja: 'ジャンプ', en: 'Jump', zh: '跳跃' } } },
    stick: {
      base: { color: '#120d2299', color2: '#2b244099', image: undefined, border: { color: '#e8bf6a99', width: 3 }, shadow: { color: '#00000050', dy: 3, blur: 8 } },
      knob: { color: '#e8505a', color2: '#a81f2c', image: undefined, gloss: 0.3, border: { color: '#ffd98a', width: 3 }, shadow: { color: '#00000070', dy: 4, blur: 8 } },
    },
  },
  dialog: { title: { size: 38, color: '#fffdf2', ...inked(38) }, text: { size: 20, color: '#c9bfe6', ...inked(20) } },
};

/** One piece of the lacquer set at a place. */
function lacquer(ctx: Ctx, style: string, x: number, y: number, width: number, height: number, layer: number): Actor {
  return skin(ctx, LACQUER).panel({ x, y, width, height, style, layer });
}

/** A light with a soft edge, for lanterns and the foxfire. */
function glowAt(ctx: Ctx, x: number, y: number, radius: number, layer: number): Actor {
  return ctx.world.spawn({ x, y, layer, size: { width: radius * 2, height: radius * 2 }, image: 'light' });
}

/** The effects of this game, on top of the engine's ready-made ones. */
const FOXFIRE = ['#ffffff', '#6fe7ff', '#2f7bff'];
const LAMPFIRE = ['#fff6d8', '#ffb84d', '#ff6a2e'];
const EFFECT = {
  /** Festival fireworks: a bright core, long streaks that fall, a few slow twinkles. */
  firework: [
    { look: 'soft', count: 1, life: 0.35, size: [70, 190], color: '#ffffff', alpha: [0.45, 0], glow: true },
    { look: 'spark', count: 26, life: [0.7, 1.15], speed: [150, 330], drag: 1.8, gravity: 130, size: [32, 8], color: '#ffb84d', face: 'flight', glow: true, alpha: [1, 0.9, 0] },
    { look: 'star', count: 9, life: [0.9, 1.4], speed: [50, 210], drag: 1.6, gravity: 60, size: [20, 0], color: '#ffd84a', spin: [20, 90], glow: true },
  ],
  /** The second jump: a ring of foxfire and flames thrown down. */
  leap: [
    { look: 'ring', count: 1, life: 0.35, size: [24, 130], grow: 'out', color: '#6fe7ff', alpha: [0.75, 0], sizeVary: 0, glow: true },
    { look: 'soft', count: [12, 15], life: [0.3, 0.6], speed: [70, 290], angle: 270, spread: 120, drag: 2.5, gravity: -120, size: [32, 4], color: FOXFIRE, alpha: [0.95, 0.7, 0], glow: true },
  ],
  /** A firefly caught: a warm blink and a few stars, without covering the fox. */
  glint: [
    { look: 'soft', count: 1, life: 0.28, size: [26, 70], color: '#ffe46a', alpha: [0.55, 0], glow: true },
    { look: 'star', count: [4, 6], life: [0.35, 0.6], speed: [50, 150], drag: 3, gravity: -90, size: [17, 0], color: ['#ffffff', '#ffe46a'], spin: [40, 140], glow: true },
  ],
  /** A lantern catching fire. */
  kindle: [
    { look: 'soft', count: 1, life: 0.5, size: [40, 170], color: '#ffb84d', alpha: [0.6, 0], glow: true },
    { look: 'soft', count: [12, 16], life: [0.5, 1], speed: [40, 170], angle: 90, spread: 150, drag: 2, gravity: -110, area: 12, size: [24, 3], color: LAMPFIRE, glow: true },
    { look: 'star', count: 5, life: [0.6, 1], speed: [60, 160], drag: 2, gravity: -60, size: [20, 0], color: '#ffe6a8', spin: [20, 90], glow: true },
  ],
  /** Drawn foxfire that rises from a lantern as it catches. */
  flame: { image: 'fx_flame', count: 1, life: 0.7, speed: 34, angle: 90, spread: 0, size: [26, 62], grow: 'out', sizeVary: 0, alpha: [0, 1, 0.8, 0], glow: true },
  ember: { look: 'soft', count: 1, life: [0.4, 0.75], speed: [20, 55], angle: 90, spread: 50, area: 5, gravity: -40, size: [11, 1], color: LAMPFIRE, alpha: [0.9, 0], glow: true },
  step: { look: 'smoke', count: 1, life: [0.3, 0.5], speed: [15, 45], angle: 90, spread: 80, drag: 2, area: 4, size: [10, 24], color: '#b8a9d6', alpha: [0.22, 0.13, 0], spin: [10, 40] },
  /** A petal on the wind. */
  petal: { image: 'fx_petal', count: 1, life: [5, 7], speed: [25, 45], angle: 250, spread: 30, gravity: 3, size: [17, 15], alpha: [0, 1, 1, 0], spin: [30, 90] },
  /** The tail of blue flame a foxfire leap draws behind it. */
  trail: { look: 'soft', count: 2, life: [0.35, 0.6], speed: [5, 30], angle: 270, spread: 60, area: 8, gravity: 30, size: [26, 2], color: FOXFIRE, alpha: [0.75, 0.45, 0], glow: true },
  /** Grass and leaves thrown up by a landing or by running through a bush. */
  leaves: { look: 'leaf', count: [2, 4], life: [0.6, 1], speed: [50, 130], angle: 90, spread: 110, drag: 1.6, gravity: 190, area: 10, size: [12, 8], color: ['#6f9a5c', '#8fb96a', '#4d7d55'], alpha: [1, 0.9, 0], spin: [60, 200] },
  /** A ghost comes apart into scraps of paper. */
  scraps: { look: 'paper', count: [9, 12], life: [0.6, 1], speed: [90, 230], angle: 90, spread: 200, drag: 2, gravity: 260, size: [13, 8], color: '#c9a8ff', alpha: [1, 1, 0], spin: [90, 260] },
  /** Warm sparks from a paper lantern the fox has nudged. */
  nudge: { look: 'soft', count: [5, 7], life: [0.5, 0.9], speed: [20, 80], angle: 270, spread: 140, drag: 1.5, gravity: 60, size: [13, 2], color: LAMPFIRE, alpha: [0.95, 0.6, 0], glow: true },
  /** Dust under the paws when the fox turns round at full speed. */
  skid: { look: 'smoke', count: [3, 4], life: [0.3, 0.55], speed: [30, 90], angle: 90, spread: 100, drag: 2.5, area: 6, size: [12, 30], color: '#b8a9d6', alpha: [0.3, 0.16, 0], spin: [10, 40] },
  drift: { look: 'soft', count: 1, life: [2, 3.2], speed: [12, 40], angle: 90, spread: 60, size: [15, 2], color: ['#fff3a8', '#ffd84a'], alpha: [0, 0.85, 0], glow: true },
} satisfies Record<string, ParticleDef | ParticleDef[]>;
const DUST = '#b8a9d6';

// ───────── The fox ─────────

interface FoxPose { x: number; foot: number; face: number; vx: number; vy: number; grounded: boolean; flame: number; hurt?: boolean }

class Fox {
  private parts: { a: Actor; ox: number; oy: number; rot: number; role: string }[] = [];
  private tail: { a: Actor; x: number; y: number }[];
  private glow: Actor;
  /** Lit lantern of the shape look. */
  private lit: Actor | null = null;
  /** The fox as one picture, once its sheet exists. */
  private picture: Actor | null = null;
  private t = 0;
  private run = 0;
  private stride = 0;
  private tilt = 0;
  private swing = 0;
  private turn = 1;
  private rest = 0;
  /** Extra light of the lantern after it was fed or hit; it eases back to 0. */
  flare = 0;
  /** Squash and stretch; set them on impact, they ease back to 1. */
  sx = 1;
  sy = 1;

  constructor(private ctx: Ctx) {
    this.glow = glowAt(ctx, 0, 0, 230, 9.5);
    this.tail = [];
    if (SHEETS.fox) {
      this.picture = picture(ctx, 'fox', 0, 0, 10.5);
      return;
    }
    const look: [number, string][] = [[10, PAL.foxDark], [12, PAL.fox], [10, PAL.foxLight], [7, PAL.cream]];
    this.tail = look.map(([r, c], i) => ({ a: put(ctx, 0, 0, 10.1 + i * 0.01, circle(r, c)), x: 0, y: 0 }));
    this.add(rect(8, 16, PAL.foxDark, 4), -10, 7, 0, 'legB', 10.2);
    this.add(rect(8, 16, PAL.foxDark, 4), 7, 7, 0, 'legA', 10.2);
    this.add(rect(38, 24, PAL.fox, 12), -2, 22, 0, '', 10.3);
    this.add(rect(8, 15, PAL.fox, 4), -6, 7, 0, 'legA', 10.35);
    this.add(rect(8, 15, PAL.fox, 4), 11, 7, 0, 'legB', 10.35);
    this.add(rect(22, 11, PAL.cream, 5), 4, 16, 0, '', 10.4);
    this.add(rect(13, 13, PAL.fox, 2), 3, 52, 38, 'ear', 10.45);
    this.add(rect(13, 13, PAL.fox, 2), 20, 53, 52, 'ear', 10.45);
    this.add(rect(7, 7, PAL.ink, 1), 20, 53, 52, 'ear', 10.46);
    this.add(rect(32, 26, PAL.fox, 12), 12, 40, 0, '', 10.5);
    this.add(rect(20, 11, PAL.cream, 5), 19, 33, 0, '', 10.55);
    this.add(circle(3, PAL.ink), 29, 36, 0, '', 10.6);
    this.add(rect(5, 8, PAL.ink, 2.5), 18, 43, 0, 'eye', 10.6);
    this.add(rect(26, 7, PAL.red, 3), 6, 28, -6, '', 10.6);
    this.add(rect(16, 6, PAL.red, 3), -10, 29, 14, '', 10.58);
    this.add(rect(26, 3, PAL.wood, 1), 26, 31, 24, '', 10.7);
    this.add(rect(16, 20, PAL.lanternOff, 6), 38, 24, 0, 'lamp', 10.75);
    this.lit = this.add(rect(16, 20, PAL.lantern, 6), 38, 24, 0, 'lamp', 10.8);
    this.add(rect(12, 3, PAL.red, 1), 38, 34, 0, 'lamp', 10.85);
    this.add(rect(12, 3, PAL.red, 1), 38, 14, 0, 'lamp', 10.85);
  }

  private add(shape: ShapeDef, ox: number, oy: number, rot: number, role: string, layer: number): Actor {
    const a = put(this.ctx, 0, 0, layer, shape);
    this.parts.push({ a, ox, oy, rot, role });
    return a;
  }

  /** Where the lantern hangs, for sparks. */
  lamp(p: FoxPose): { x: number; y: number } {
    return { x: p.x + this.turn * 38, y: p.foot + 24 };
  }

  setAlpha(v: number): void {
    for (const p of this.parts) if (p.a !== this.lit) p.a.alpha = v;
    for (const t of this.tail) t.a.alpha = v;
    if (this.lit) this.lit.alpha *= v;
    if (this.picture) this.picture.alpha = v;
  }

  step(p: FoxPose, dt: number): void {
    this.t += dt;
    const speed = Math.abs(p.vx) / RUN_SPEED;
    this.run += dt * (6 + speed * 14);
    this.stride = speed > 0.1 ? (this.stride + (Math.abs(p.vx) * dt) / STRIDE) % 1 : 0;
    this.rest = p.grounded && speed <= 0.1 ? this.rest + dt : 0;
    this.flare += (0 - this.flare) * ease(4, dt);
    this.sx += (1 - this.sx) * ease(14, dt);
    this.sy += (1 - this.sy) * ease(14, dt);
    this.turn += (p.face - this.turn) * ease(26, dt);
    const wantTilt = p.grounded ? -speed * 4 : clamp(p.vy * 0.022, -16, 14);
    this.tilt += (wantTilt - this.tilt) * ease(12, dt);
    this.swing += (clamp(-p.vx * p.face * 0.07 + p.vy * 0.03, -28, 28) - this.swing) * ease(8, dt);

    const theta = (this.tilt * Math.PI) / 180;
    const cos = Math.cos(theta), sin = Math.sin(theta);
    const sway = (this.swing * Math.PI) / 180;
    const bob = p.grounded ? (speed > 0.1 ? Math.sin(this.run) ** 2 * 1.4 : Math.sin(this.t * 2.6) * 1.2) : 0;
    const world = (ox: number, oy: number): [number, number] => {
      const x = ox * this.sx, y = oy * this.sy;
      return [p.x + this.turn * (x * cos - y * sin), p.foot + (x * sin + y * cos)];
    };
    const blink = this.t % 3.4 < 0.1 ? 0.15 : 1;
    const side = this.turn < 0 ? -1 : 1;

    for (const q of this.parts) {
      let { ox, oy, rot } = q;
      if (q.role === 'legA' || q.role === 'legB') {
        const phase = this.run + (q.role === 'legA' ? 0 : Math.PI);
        if (!p.grounded) { rot = q.role === 'legA' ? 38 : -38; oy += 3; }
        else if (speed > 0.1) {
          rot = Math.sin(phase) * 34;
          ox += Math.sin(phase) * 5;
          oy += Math.max(0, Math.cos(phase)) * 4;
        }
      } else oy += bob;
      if (q.role === 'lamp') {
        // The lantern swings around the tip of its stick.
        const drop = 36 - q.oy;
        rot = this.swing;
        ox += Math.sin(sway) * drop;
        oy += (1 - Math.cos(sway)) * drop;
      }
      if (q.role === 'ear') rot += Math.sin(this.t * 1.7) * 3 - speed * 6;
      const [x, y] = world(ox, oy);
      q.a.x = x;
      q.a.y = y;
      q.a.angle = (rot + this.tilt) * side;
      q.a.scaleX = Math.max(0.2, Math.abs(this.turn)) * this.sx;
      q.a.scaleY = this.sy * (q.role === 'eye' ? blink : 1);
    }

    // The tail trails behind, its tip slower than its root.
    const rest: [number, number][] = [[-19, 22], [-28, 28], [-36, 37], [-40, 48]];
    this.tail.forEach((s, i) => {
      const wave = Math.sin(this.t * 4 - i * 0.7) * (1.5 + i * 1.6);
      const [x, y] = world(rest[i][0] - speed * i * 3, rest[i][1] - speed * i * 5 + wave + bob);
      const k = Math.abs(s.x - x) + Math.abs(s.y - y) > 120 ? 1 : ease(48 - i * 8, dt);
      s.x += (x - s.x) * k;
      s.y += (y - s.y) * k;
      s.a.x = s.x;
      s.a.y = s.y;
    });

    const l = this.lamp(p);
    const flicker = 1 + Math.sin(this.t * 1.9) * 0.015 + Math.sin(this.t * 3.1) * 0.01;
    this.glow.x = l.x;
    this.glow.y = l.y;
    this.glow.scaleX = this.glow.scaleY = (0.25 + 0.95 * p.flame + 0.3 * this.flare) * flicker;
    this.glow.visible = p.flame > 0;
    if (this.lit) this.lit.alpha = p.flame > 0 ? 0.35 + 0.65 * p.flame : 0;
    if (this.picture) this.pose(this.picture, p, speed, side);
  }

  private pose(a: Actor, p: FoxPose, speed: number, side: number): void {
    animate(a, p.hurt ? 'hurt'
      : !p.grounded ? (p.vy > 140 ? 'jump' : p.vy < -140 ? 'fall' : 'top')
      : speed > 0.1 ? 'run' + Math.floor(this.stride * 6)
      // Left alone for a while the fox sits down, and gets up again now and then.
      : p.flame <= 0 || (this.rest > 5 && this.rest % 14 < 11) ? 'sit'
      : this.t % 3.4 < 0.12 ? 'blink' : 'idle');
    a.scaleX = side * Math.max(0.2, Math.abs(this.turn)) * this.sx;
    // Breathing and the lift of a stride are one slow, even wave each; more would make head and body tremble.
    const still = p.grounded && speed <= 0.1;
    a.scaleY = this.sy * (still ? 1 + Math.sin(this.t * 2.6) * 0.018 : 1);
    a.angle = this.tilt * side * 0.6;
    a.x = p.x;
    a.y = p.foot + (a.height / 2 - FEET_LINE) * a.scaleY + (p.grounded ? 0.7 - 0.7 * Math.cos(this.stride * 2 * Math.PI) : 0);
  }
}

// ───────── Backdrop ─────────

/** Night sky with layers that move slower than the camera. Call the result after moving the camera. */
function backdrop(ctx: Ctx, variant: number): (dt: number) => void {
  const fixed: { a: Actor; x: number; y: number }[] = [];
  const far: { a: Actor; x: number; y: number; k: number; span: number }[] = [];
  const stars: { a: Actor; rate: number; phase: number }[] = [];
  const r = ctx.random;
  const pin = (x: number, y: number, layer: number, shape: ShapeDef): Actor => {
    const a = put(ctx, x, y, layer, shape);
    fixed.push({ a, x, y });
    return a;
  };
  const drift = (x: number, y: number, layer: number, shape: ShapeDef, k: number, span: number): void => {
    far.push({ a: put(ctx, x, y, layer, shape), x, y, k, span });
  };

  // Each band reaches from its top edge down past the bottom of the screen.
  // Raised, so the lanterns painted along its top stay above the score.
  if (IMAGES.sky) fixed.push({ a: picture(ctx, 'sky', 0, 40, -100), x: 0, y: 40 });
  else PAL.sky.forEach((c, i) => {
    const top = i ? H / 2 + 30 - i * 105 : FULL_H / 2, h = top + FULL_H / 2;
    pin(0, top - h / 2, -100 + i, rect(FULL_W, h, c));
  });
  for (let i = 0; i < 44; i++) {
    const a = pin(r.range(-FULL_W / 2, FULL_W / 2), r.range(-20, FULL_H / 2), -90, circle(r.range(0.9, 2.2), PAL.star));
    stars.push({ a, rate: r.range(0.8, 2.4), phase: r.range(0, 6) });
  }
  const mx = variant === 1 ? -290 : 290;
  if (IMAGES.moon) fixed.push({ a: picture(ctx, 'moon', mx, 130, -88), x: mx, y: 130 });
  else {
    pin(mx, 130, -89, circle(110, PAL.moonHalo));
    pin(mx, 130, -88, circle(78, PAL.moonHalo));
    pin(mx, 130, -87, circle(48, PAL.moon));
  }
  /** Two copies of a wide repeating picture take turns, so there is never a gap. */
  const strip = (name: string, y: number, layer: number, k: number): void => {
    for (const i of [0, 1]) {
      const a = picture(ctx, name, 0, y, layer);
      far.push({ a, x: i * a.width, y, k, span: a.width * 2 });
    }
  };

  // Far hills, then the roofs of the town with a few lit windows.
  if (IMAGES.hills) strip('hills', -115, -80, 0.12);
  else for (let i = 0; i < 7; i++) drift(i * 270, -330 + (i % 3) * 34, -80, circle(230, PAL.hillFar), 0.08, 1890);
  if (!IMAGES.hills) for (let i = 0; i < 9; i++) drift(i * 230, -400 + ((i * 2) % 3) * 30, -75, circle(210, PAL.hillNear), 0.16, 2070);
  if (IMAGES.town) strip('town', -188, -70, 0.3);
  else for (let i = 0; i < 8; i++) {
    const x = i * 270, h = 150 + ((i * 53) % 90), w = 130 + ((i * 37) % 60), top = -300 + h;
    drift(x, top - 200, -70, rect(w, 400, PAL.roof), 0.3, 2160);
    drift(x, top, -69, rect(w + 56, 18, PAL.roof, 9), 0.3, 2160);
    drift(x, top + 15, -69, rect(w - 10, 22, PAL.roof, 9), 0.3, 2160);
    drift(x - w / 4, top - 36, -68, rect(16, 22, PAL.roofLit, 3), 0.3, 2160);
    if (i % 2) drift(x + w / 4, top - 36, -68, rect(16, 22, PAL.roofLit, 3), 0.3, 2160);
  }

  let t = 0;
  return (dt) => {
    t += dt;
    const cx = ctx.camera.x, cy = ctx.camera.y;
    for (const f of fixed) { f.a.x = cx + f.x; f.a.y = cy + f.y; }
    for (const s of stars) s.a.alpha = 0.35 + 0.65 * Math.abs(Math.sin(t * s.rate + s.phase));
    for (const f of far) {
      // Wrap each piece around the screen, so a short set of shapes covers any level length.
      const x = (((f.x - cx * f.k) % f.span) + f.span) % f.span;
      f.a.x = cx + x - f.span / 2;
      f.a.y = cy + f.y - Math.max(0, cy - H / 2) * f.k * 0.3;
    }
  };
}

// ───────── Fox mask (the collectible) ─────────

function mask(ctx: Ctx, x: number, y: number, k: number, layer: number, got: boolean): Actor[] {
  if (IMAGES.mask) {
    const a = picture(ctx, 'mask', x, y, layer);
    a.scaleX = a.scaleY = k * 0.75;
    a.alpha = got ? 1 : 0.25;
    a.state.ox = 0;
    a.state.oy = 0;
    return [a];
  }
  const face = got ? PAL.cream : '#4a4370', mark = got ? PAL.red : '#393260';
  const pieces: [number, number, ShapeDef, number][] = [
    [-8, 11, rect(11 * k, 11 * k, face, 2), 45],
    [8, 11, rect(11 * k, 11 * k, face, 2), 45],
    [0, 0, rect(28 * k, 24 * k, face, 10 * k), 0],
    [0, -9, rect(14 * k, 10 * k, face, 5 * k), 0],
    [-6, 1, rect(8 * k, 3 * k, mark, 1), -18],
    [6, 1, rect(8 * k, 3 * k, mark, 1), 18],
    [0, 8, rect(3 * k, 7 * k, mark, 1), 0],
  ];
  return pieces.map(([ox, oy, shape, angle], i) => {
    const a = part(ctx, ox * k, oy * k, layer + i * 0.01, shape, angle);
    a.x += x;
    a.y += y;
    return a;
  });
}

// ───────── Menus ─────────

interface MenuItem { x: number; y: number; w: number; h: number; text: string; primary?: boolean; enabled?: boolean; onPick: () => void }

/** Buttons that work by touch, by mouse and by keyboard (left / right plus jump). */
class Menu {
  private items: { def: MenuItem; back: Actor; ring: Actor }[];
  /** Direction held last frame; null until the first frame, so a key held from the level does not move the choice. */
  private held: number | null = null;
  private age = 0;
  private done = false;

  constructor(private ctx: Ctx, defs: MenuItem[], private index = 0) {
    this.items = defs.map((def, i) => {
      const on = def.enabled !== false;
      const ring = lacquer(ctx, 'choice', def.x, def.y, def.w + 12, def.h + 12, 50);
      const back = lacquer(ctx, def.primary ? 'main' : 'side', def.x, def.y, def.w, def.h, 51);
      if (def.text) label(ctx, def.x, def.y, def.text, 24, on ? PAL.text : PAL.dim, 52);
      if (!on) back.alpha = 0.45;
      back.onTap(() => {
        if (!on) return;
        this.index = i;
        this.pick();
      });
      return { def, back, ring };
    });
  }

  private pick(): void {
    const it = this.items[this.index];
    // The short wait keeps a jump pressed at the end of a level from choosing a button.
    if (this.done || this.age < 0.5) return;
    this.done = true;
    hear(this.ctx, 'select');
    void it.back.tween({ scaleX: 0.92, scaleY: 0.86 }, 0.07);
    this.ctx.time.after(0.13, () => it.def.onPick());
  }

  /** Allow another choice, for items that do not leave the scene. */
  again(): void {
    this.done = false;
    for (const it of this.items) void it.back.tween({ scaleX: 1, scaleY: 1 }, 0.1);
  }

  step(dt: number): void {
    this.age += dt;
    const x = this.ctx.input.stick('move').x;
    const dir = x > 0.5 ? 1 : x < -0.5 ? -1 : 0;
    if (dir !== this.held) {
      const fresh = this.held !== null;
      this.held = dir;
      if (dir && fresh && !this.done) {
        let i = this.index + dir;
        while (this.items[i]?.def.enabled === false) i += dir;
        if (this.items[i]) {
          this.index = i;
          hear(this.ctx, 'land', { volume: 0.6 });
        }
      }
    }
    this.items.forEach((it, i) => {
      it.ring.visible = i === this.index;
    });
    if (this.ctx.input.pressed('jump')) this.pick();
  }
}

// ───────── Scene data ─────────

interface PlayData {
  level: number;
  /** World x of the stone lantern to start from; absent at the start of a level. */
  from?: number;
  score?: number;
  flies?: number;
  masks?: boolean[];
  time?: number;
  flame?: number;
}

interface ResultData {
  won: boolean;
  level: number;
  score: number;
  flies: number;
  flame: number;
  time: number;
  masks: boolean[];
  from?: number;
}

// ───────── Title ─────────

/** A line of help that names what the player has in the hands: keys, a gamepad or fingers; it changes with it at any time. */
function follow(ctx: Ctx, line: Actor, texts: Record<'keys' | 'pad' | 'touch', Record<Lang, string>>, lang: Lang): void {
  let is = '';
  ctx.world.spawn({ x: 0, y: 0, update() { const now = ctx.input.device; if (now !== is && line.alive) { is = now; line.setText(texts[now][lang]); } } });
}

function enterTitle(ctx: Ctx, raw?: unknown): void {
  const lang = langOf(ctx);
  const progress = loadProgress(ctx);
  const sky = backdrop(ctx, 0);
  const sparks = fx(ctx, { layer: 20 });
  const fox = new Fox(ctx);
  // Reeds close to the viewer frame the screen.
  if (IMAGES.reeds) for (const s of [-1, 1]) { const a = stand(ctx, 'reeds', s * 400, -300, 30); a.scaleX = -s; }
  warmSounds(ctx);
  ctx.audio.music('festival', { volume: 0.48 });

  groundFloor(ctx, -214);
  const size = lang === 'en' ? 68 : 80;
  const title = label(ctx, 0, 196, TEXT.title[lang], size, PAL.text, 60, {
    font: 'title',
    gradient: ['#fffdf2', '#ffc766'], outline: { color: '#8e1628', width: 9 }, shadow: { color: '#2a0716', dy: -7, blur: 3 },
  });
  label(ctx, 0, 130, TEXT.tagline[lang], 22, PAL.lantern);
  follow(ctx, label(ctx, 30, -84, TEXT.pick[lang], 19, PAL.dim), { keys: TEXT.pick, pad: TEXT.pickPad, touch: TEXT.pickTouch }, lang);

  const asked = (raw as { level?: number } | undefined)?.level;
  const menu = new Menu(ctx, LEVELS.map((_, i) => ({
    x: (i - 1) * 236, y: 32, w: 212, h: 134, text: '',
    enabled: i <= progress.cleared,
    onPick: () => ctx.goto('play', { level: i } satisfies PlayData),
  })), clamp(asked ?? progress.cleared, 0, LEVELS.length - 1));
  LEVELS.forEach((_, i) => {
    const x = (i - 1) * 236, open = i <= progress.cleared;
    label(ctx, x, 68, LEVEL_NAMES[i][lang], 25, open ? PAL.text : PAL.dim);
    if (!open) {
      if (IMAGES.ic_lock) picture(ctx, 'ic_lock', x, 27, 60);
      label(ctx, x, IMAGES.ic_lock ? -8 : 20, TEXT.locked[lang], IMAGES.ic_lock ? 16 : 18, PAL.dim);
      return;
    }
    for (let m = 0; m < 3; m++) mask(ctx, x + (m - 1) * 42, progress.best[i] ? 29 : 16, 0.85, 60, progress.masks[i][m]);
    if (progress.best[i]) label(ctx, x, -6, `${TEXT.best[lang]} ${progress.best[i]}`, 17, PAL.lantern);
  });

  // The fox strolls along the bottom while the player decides.
  const p: FoxPose = { x: -40, foot: -214, face: 1, vx: 0, vy: 0, grounded: true, flame: 1 };
  let next = 1.5, want = 0, t = 0;
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      next -= dt;
      if (next <= 0) { next = ctx.random.range(1.2, 2.6); want = ctx.random.pick([-1, 0, 1]); }
      if (p.x > 200) want = -1;
      if (p.x < -200) want = 1;
      p.vx = approach(p.vx, want * 120, 500 * dt);
      if (want) p.face = want;
      p.x += p.vx * dt;
      fox.step(p, dt);
      title.y = 196 + Math.sin(t * 1.4) * 4;
      if (IMAGES.fx_petal && ctx.random.chance(dt * 1.6)) sparks.burst(EFFECT.petal, ctx.random.range(-W / 3, W / 2 + 80), H / 2 + 20);
      if (ctx.random.chance(dt * 5)) {
        sparks.burst(EFFECT.drift, ctx.random.range(-W / 2, W / 2), ctx.random.range(-200, 40));
      }
      sky(dt);
      menu.step(dt);
    },
  });
  sky(0);
}

// ───────── Result ─────────

function enterResult(ctx: Ctx, raw?: unknown): void {
  const r = raw as ResultData;
  const lang = langOf(ctx);
  const sky = backdrop(ctx, r.won ? 0 : 1);
  const sparks = fx(ctx, { layer: 24 });
  const fox = new Fox(ctx);
  const last = r.level === LEVELS.length - 1;
  const progress = loadProgress(ctx);
  const flameBonus = r.won ? Math.round(r.flame * 500) : 0;
  const timeBonus = r.won ? Math.max(0, Math.round((LEVELS[r.level].par - r.time) * 10)) : 0;
  const total = r.score + flameBonus + timeBonus;
  const newBest = r.won && total > progress.best[r.level];

  if (r.won) {
    progress.cleared = Math.max(progress.cleared, r.level + 1);
    progress.best[r.level] = Math.max(progress.best[r.level], total);
    progress.masks[r.level] = progress.masks[r.level].map((m, i) => m || r.masks[i]);
    ctx.save.set(SAVE, progress);
  }
  ctx.platform.event(r.won ? 'level_end' : 'game_over', { level: r.level + 1, score: total, time: Math.round(r.time) });
  // The ranking counts the sum of the best result of every level.
  ctx.platform.rank.submit(Math.max(progress.best.reduce((a, b) => a + b, 0), total));
  if (r.won) ctx.audio.music('festival', { volume: 0.42 });

  const cx = 30;
  groundFloor(ctx, -214);
  lacquer(ctx, 'panel', cx, 120, 624, 256, 49);
  const head = label(ctx, cx, 204, r.won ? TEXT.cleared[lang] : TEXT.failed[lang], 40, r.won ? PAL.lantern : PAL.dim);
  head.scaleX = head.scaleY = 0.4;
  void head.tween({ scaleX: 1, scaleY: 1 }, 0.4, 'back');
  const count = label(ctx, cx, 148, '0', 56, PAL.text, 60, { font: 'num' });
  label(ctx, cx, 102, [
    `${TEXT.flies[lang]} ${r.flies}`,
    `${TEXT.time[lang]} ${Math.round(r.time)}${TEXT.sec[lang]}`,
    ...(r.won ? [`${TEXT.flameLeft[lang]} ${Math.round(r.flame * 100)}%`] : []),
  ].join('    '), 19, PAL.dim);
  const note = !r.won ? TEXT.failedTip : last ? TEXT.ending : newBest ? TEXT.newBest : null;
  if (note) label(ctx, cx, 22, note[lang], 18, PAL.gold);
  for (let m = 0; m < 3; m++) {
    const x = cx + (m - 1) * 48;
    mask(ctx, x, 62, 0.9, 58, false);
    if (!r.masks[m]) continue;
    const on = mask(ctx, x, 62, 0.9, 59, true);
    for (const a of on) a.visible = false;
    ctx.time.after(0.7 + m * 0.25, () => {
      for (const a of on) a.visible = true;
      hear(ctx, 'fly' + (m + 2));
      sparks.burst('pickup', x, 62, { scale: 1.2 });
    });
  }

  let leaving = false;
  /** Leave through the platform's ad break: this is the natural pause of the game. */
  const leave = (scene: string, data: unknown): void => {
    if (leaving) return;
    leaving = true;
    void ctx.platform.ads.break().then(() => ctx.goto(scene, data));
  };
  const back: PlayData = {
    level: r.level, from: r.from, flies: r.flies, masks: r.masks, time: r.time, score: Math.floor(r.score / 2), flame: 0.8,
  };
  const saved = !r.won && r.from !== undefined;
  const items: Pick<MenuItem, 'text' | 'primary' | 'onPick'>[] = [];
  if (r.won && !last) items.push({ text: TEXT.next[lang], primary: true, onPick: () => leave('play', { level: r.level + 1 }) });
  if (saved) items.push({ text: TEXT.goOn[lang], primary: true, onPick: () => leave('play', back) });
  items.push({
    text: r.won ? TEXT.again[lang] : TEXT.restart[lang],
    primary: items.length === 0,
    onPick: () => leave('play', { level: r.level }),
  });
  if (saved && ctx.platform.ads.rewardReady) {
    items.push({
      text: TEXT.relight[lang],
      onPick: () => {
        void ctx.platform.ads.reward().then((seen) => {
          if (seen) ctx.goto('play', { ...back, score: r.score, flame: 1 });
          else menu.again();
        });
      },
    });
  } else {
    items.push({ text: TEXT.rank[lang], onPick: () => { ctx.platform.rank.show(); menu.again(); } });
  }
  items.push({ text: TEXT.toTitle[lang], onPick: () => leave('title', { level: r.level }) });
  const menu: Menu = new Menu(ctx, items.map((it, i) => ({
    ...it, x: 40 + (i - (items.length - 1) / 2) * 164, y: -46, w: 150, h: 60,
  })));

  const p: FoxPose = { x: cx, foot: -214, face: 1, vx: 0, vy: 0, grounded: true, flame: r.won ? 1 : 0 };
  let t = 0;
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      count.setText(String(Math.round(total * clamp((t - 0.2) / 0.9, 0, 1))));
      if (r.won) {
        // Happy hops and fireworks.
        const beat = (t * 1.3) % 1;
        p.foot = -214 + (beat < 0.5 ? Math.sin(beat * 2 * Math.PI) * 46 : 0);
        p.vy = beat < 0.25 ? 300 : beat < 0.5 ? -300 : 0;
        p.grounded = beat >= 0.5;
        if (ctx.random.chance(dt * (last ? 5 : 2))) {
          sparks.burst(EFFECT.firework, ctx.random.range(-440, 440), ctx.random.range(60, 230), { color: ctx.random.pick([PAL.gold, PAL.foxfire, PAL.danger, PAL.firefly]) });
        }
      }
      fox.step(p, dt);
      sky(dt);
      menu.step(dt);
    },
  });
  sky(0);
}

// ───────── Play ─────────

interface Top { l: number; r: number; y: number; solid: boolean; a: Actor }
interface Fly { x: number; y: number; phase: number; parts: Actor[]; taken: boolean }
interface Foe { kind: 'U' | 'W'; x: number; y: number; home: number; l: number; r: number; dir: number; phase: number; parts: Actor[]; dead: boolean; turn?: number; down?: boolean }
/** Something that hangs or grows and gives way when the fox passes: `up` is 1 for plants, -1 for lanterns on a string. */
interface Bend { a: Actor; x: number; y: number; half: number; up: 1 | -1; phase: number; wind: number; angle: number; v: number; reach: number; used: boolean }
interface Lift { a: Actor; deck: Actor[]; x: number; y: number; reach: number; vertical: boolean; phase: number }
interface Lamp { x: number; y: number; lit: boolean; light: Actor[] }
interface Drum { x: number; y: number; skin: Actor | null; body: Actor; squash: number }
interface MaskItem { x: number; y: number; parts: Actor[]; index: number; taken: boolean }

/** 'fallen' is the short wait before the fox is put back after a pit, 'out' means the flame died. */
type Mode = 'play' | 'won' | 'out' | 'fallen';

function enterPlay(ctx: Ctx, raw?: unknown): void {
  const data = (raw as PlayData | undefined) ?? { level: 0 };
  const level = LEVELS[data.level];
  const lang = langOf(ctx);
  const map = layout(level);
  const pf = platformer(ctx, { gravity: { x: 0, y: -GRAVITY_FALL } });
  const sky = backdrop(ctx, data.level);
  const sparks = fx(ctx, { layer: 24 });
  const startX = data.from ?? map.things.find((k) => k.kind === '@')!.x;

  ctx.platform.event('level_start', { level: data.level + 1, from: data.from === undefined ? 'start' : 'lantern' });
  ctx.audio.music('festival', { volume: 0.5 });

  // Static scenery is hidden while far from the camera, which keeps long levels cheap to draw.
  const scenery: { a: Actor; x: number; r: number; on: boolean }[] = [];
  const keep = (a: Actor, x: number, r: number): void => { scenery.push({ a, x, r, on: true }); };
  const still = (x: number, y: number, layer: number, shape: ShapeDef, angle = 0): Actor => {
    const a = put(ctx, x, y, layer, shape, angle);
    scenery.push({ a, x, r: shape.kind === 'rect' ? Math.max(shape.width, shape.height) / 2 : shape.radius, on: true });
    return a;
  };

  /** The same for a picture standing on y. */
  const stillPicture = (name: string, x: number, y: number, layer: number): Actor => {
    const a = stand(ctx, name, x, y, layer);
    scenery.push({ a, x, r: a.width / 2, on: true });
    return a;
  };

  // ── Ground ──
  // The outer blocks go on past the level's ends, for wide screens.
  const ends = [map.blocks[0], map.blocks[map.blocks.length - 1]];
  ends[0].x -= 6 * T;
  for (const b of ends) b.w += 6 * T;
  const tops: Top[] = [];
  for (const [i, b] of map.blocks.entries()) {
    const deep = SIZE.ground_tiles[1] - TILE_ABOVE, depth = b.top + 420, cx = b.x + b.w / 2;
    const a = ctx.world.spawn({ x: cx, y: b.top - depth / 2, hit: { kind: 'rect', width: b.w, height: depth } });
    pf.wall(a);
    tops.push({ l: b.x, r: b.x + b.w, y: b.top, solid: true, a });
    still(cx, b.top - deep + 3 - 260, 0.9, rect(b.w, 520, SOIL));
    // An end is rounded where nothing at least as high stands next to it.
    const before = map.blocks[i - 1], after = map.blocks[i + 1];
    const open = [!(before && before.x + before.w >= b.x - 1 && before.top >= b.top), !(after && after.x <= b.x + b.w + 1 && after.top >= b.top)];
    const n = Math.round(b.w / T), first = Math.round(b.x / T);
    for (let c = 0; c < n; c++) {
      const x = b.x + (c + 0.5) * T;
      keep(groundTile(ctx, x, b.top, first + c, c === 0 && open[0] ? 1 : c === n - 1 && open[1] ? 2 : 0), x, T / 2);
    }
  }
  // Invisible walls at both ends of the level.
  for (const x of [-20, map.width + 20]) {
    pf.wall(ctx.world.spawn({ x, y: 1000, hit: { kind: 'rect', width: 40, height: 4000 } }));
  }

  // ── Things ──
  const flies: Fly[] = [];
  const foes: Foe[] = [];
  const lifts: Lift[] = [];
  const lamps: Lamp[] = [];
  const spikes: { x: number; y: number }[] = [];
  const drums: Drum[] = [];
  const masks: MaskItem[] = [];
  const swayers: { a: Actor; phase: number }[] = [];
  const bends: Bend[] = [];
  /** Let a picture give way around its foot (plants) or its hook (lanterns). */
  const bend = (a: Actor, up: 1 | -1, wind: number, reach: number): void => {
    bends.push({ a, x: a.x, y: a.y - up * (a.height / 2), half: a.height / 2, up, phase: a.x * 0.013, wind, angle: 0, v: 0, reach, used: false });
  };
  /** Awnings that dip a little under the fox. */
  const cloths: { a: Actor; top: Actor; y: number; dip: number }[] = [];
  /** A top the fox can stand on, passing through from below and from the side. */
  const perch = (x: number, y: number, w: number): void => {
    const a = ctx.world.spawn({ x, y: y - 5, hit: { kind: 'rect', width: w, height: 10 } });
    pf.wall(a, { oneWay: true });
    tops.push({ l: x - w / 2, r: x + w / 2, y, solid: false, a });
  };
  const goal = { x: map.width - 100, y: 0 };
  const goalLights: Actor[] = [];
  let awnings = 0;
  let maskIndex = 0;

  /** Hints stand still on the screen, so they can always be read whole; only the nearest one shows. */
  const signs: { x: number; parts: Actor[]; k: number }[] = [];
  const showSigns = (dt: number): void => {
    const near = signs.reduce<(typeof signs)[number] | null>((best, s) => (Math.abs(s.x - body.x) < 270 && (!best || Math.abs(s.x - body.x) < Math.abs(best.x - body.x)) ? s : best), null);
    for (const s of signs) {
      s.k = clamp(s.k + (s === near ? dt : -dt) * 4, 0, 1);
      // The drawn board hangs from hooks, so its middle is a little lower than the picture's.
      s.parts.forEach((a, i) => { a.visible = s.k > 0; a.alpha = s.k; a.x = ctx.camera.x; a.y = ctx.camera.y + 172 + (1 - s.k) * 14 - (i && IMAGES.sign ? 5 : 0); });
    }
  };
  /** One builder per thing kind; `behind` marks things the player already passed before a continue. */
  const build: Record<string, (x: number, y: number, k: Thing, behind: boolean) => void> = {
    '*': (x, y, _k, behind) => {
      if (behind) return;
      flies.push({
        x, y, phase: ctx.random.range(0, 6), taken: false,
        parts: IMAGES.firefly
          ? [picture(ctx, 'firefly', x, y, 5)]
          : [put(ctx, x, y, 5, circle(17, PAL.fireflyGlow)), put(ctx, x, y, 5.1, circle(6, PAL.firefly))],
      });
    },
    M: (x, y) => {
      const index = maskIndex++;
      if (data.masks?.[index]) return;
      const halo = glowAt(ctx, x, y, 56, 5);
      halo.state.ox = halo.state.oy = 0;
      masks.push({ x, y, index, taken: false, parts: [halo, ...mask(ctx, x, y, 1.1, 5.2, true)] });
    },
    // Cloth awning on two posts; the fox jumps up through it.
    '=': (x, y, k) => {
      const w = k.extra * T, cx = x - T / 2 + w / 2;
      const color = PAL.awning[awnings++ % PAL.awning.length];
      const a = still(cx, y - 7, 2, rect(w, 14, color, 6));
      pf.wall(a, { oneWay: true });
      tops.push({ l: cx - w / 2, r: cx + w / 2, y, solid: false, a });
      const cloth = 'awning_' + ['red', 'blue', 'orange', 'green'][(awnings - 1) % 4];
      if (IMAGES[cloth]) {
        a.alpha = 0;
        const b = picture(ctx, cloth, cx, y - 15, 2);
        b.scaleX = (w + 8) / SIZE[cloth][0];
        keep(b, cx, w / 2);
        cloths.push({ a: b, top: a, y: b.y, dip: 0 });
      } else for (let i = 0; i < k.extra * 2; i++) {
        still(cx - w / 2 + (i + 0.5) * (T / 2), y - 18, 1.9, rect(T / 2, 18, i % 2 ? PAL.cream : color, 7));
      }
      for (const s of [-1, 1]) {
        const px = cx + s * (w / 2 - 8);
        if (!IMAGES.post) still(px, y - 14 - 210, -2, rect(7, 420, PAL.woodDark));
        else {
          // Posts stand one on another down to the ground, or out of the picture over a pit.
          const base = map.blocks.find((b) => px >= b.x && px <= b.x + b.w)?.top ?? y - 420, step = SIZE.post[1] - 5;
          for (let n = 0; y - 14 - n * step > base; n++) keep(picture(ctx, 'post', px, y - 14 - SIZE.post[1] / 2 - n * step, -2 - n * 0.01), px, 16);
        }
      }
    },
    x: (x, y, k) => addLift(x, y, k.extra, false),
    y: (x, y, k) => addLift(x, y, k.extra, true),
    U: (x, y, k, behind) => {
      if (behind) return;
      const l = Math.max(k.segL + 26, x - 3 * T), r = Math.min(k.segR - 26, x + 3 * T);
      foes.push({
        kind: 'U', x, y: y + 24, home: y + 24, l, r, dir: -1, phase: ctx.random.range(0, 3), dead: false,
        // The sheet frame is taller than the hit area: its feet line goes to the ground, 24 below the centre.
        parts: SHEETS.umbrella ? [creature('umbrella', 'crouch', 80 / 2 - FEET_LINE - 24)] : [
          part(ctx, 0, -14, 7.9, rect(7, 20, PAL.wood, 3)),
          part(ctx, 0, -22, 7.9, rect(16, 6, PAL.woodDark, 3)),
          part(ctx, 0, 6, 8, rect(48, 24, PAL.ghost, 12), 0, ['ghost']),
          part(ctx, 0, 17, 8.1, rect(28, 16, PAL.ghost, 8)),
          part(ctx, 0, 27, 7.95, rect(5, 10, PAL.ghostDark, 2)),
          part(ctx, -14, 2, 8.2, rect(4, 18, PAL.ghostDark, 2), -14),
          part(ctx, 14, 2, 8.2, rect(4, 18, PAL.ghostDark, 2), 14),
          part(ctx, 0, 7, 8.3, circle(8, PAL.cream)),
          part(ctx, 2, 7, 8.4, circle(4, PAL.ink)),
          part(ctx, 3, -8, 8.3, rect(8, 12, PAL.danger, 4)),
        ],
      });
    },
    W: (x, y, _k, behind) => {
      if (behind) return;
      foes.push({
        kind: 'W', x, y, home: y, l: x - 1.6 * T, r: x + 1.6 * T, dir: -1, phase: ctx.random.range(0, 6), dead: false,
        parts: SHEETS.moth ? [creature('moth', 'fly', 0)] : [
          part(ctx, -15, 5, 8, rect(26, 18, PAL.moth, 9), 20),
          part(ctx, 15, 5, 8, rect(26, 18, PAL.moth, 9), -20),
          part(ctx, -15, 5, 8.05, circle(5, PAL.danger)),
          part(ctx, 15, 5, 8.05, circle(5, PAL.danger)),
          part(ctx, 0, 0, 8.1, rect(12, 26, PAL.mothDark, 6), 0, ['ghost']),
          part(ctx, -3, 6, 8.2, circle(2.4, PAL.cream)),
          part(ctx, 3, 6, 8.2, circle(2.4, PAL.cream)),
        ],
      });
    },
    '^': (x, y) => {
      spikes.push({ x, y });
      if (IMAGES.spikes) { stillPicture('spikes', x, y - 2, 4); return; }
      for (let i = -1; i <= 1; i++) {
        still(x + i * 15, y + 14, 4, rect(9, 32, PAL.bambooDark, 2), i * -5);
        still(x + i * 16, y + 30, 4.1, rect(9, 9, PAL.cream, 1), 45);
      }
    },
    D: (x, y) => {
      if (IMAGES.drum) {
        drums.push({ x, y, squash: 0, skin: null, body: stand(ctx, 'drum', x, y, 4) });
        return;
      }
      still(x, y + 5, 3.9, rect(66, 10, PAL.woodDark, 3));
      drums.push({
        x, y, squash: 0,
        body: put(ctx, x, y + 18, 4, rect(54, 28, PAL.red, 10)),
        skin: put(ctx, x, y + 33, 4.1, rect(60, 9, PAL.cream, 4)),
      });
    },
    C: (x, y) => {
      const stones: [number, number, number, string, number][] = [
        [6, 44, 12, PAL.stoneDark, 3], [26, 16, 34, PAL.stone, 3], [46, 38, 8, PAL.stoneDark, 3],
        [61, 30, 24, PAL.stone, 4], [77, 52, 11, PAL.stoneDark, 5], [86, 12, 10, PAL.stone, 4],
      ];
      if (IMAGES.lamp_off) { stillPicture('lamp_off', x, y, 3); perch(x, y + 88, 44); }
      else for (const [dy, w, h, c, r] of stones) still(x, y + dy, 3, rect(w, h, c, r));
      const light = [
        glowAt(ctx, x, y + 61, 120, 2.9),
        IMAGES.lamp_on ? stand(ctx, 'lamp_on', x, y, 3.1) : put(ctx, x, y + 61, 3.1, rect(18, 16, PAL.warm, 4)),
      ];
      const lit = data.from !== undefined && x <= data.from + 1;
      for (const a of light) a.visible = lit;
      lamps.push({ x, y, lit, light });
    },
    h: (x, _y, k) => {
      const text = HINTS[k.extra][lang], w = text.length * (lang === 'en' ? 10 : 20) + 44;
      signs.push({ x, k: 0, parts: [lacquer(ctx, 'sign', 0, 0, w + 24, 50, 38), label(ctx, 0, 0, text, 20, PAL.cream, 38.1)] });
    },
    t: (x, y) => {
      if (IMAGES.pine) { bend(stillPicture('pine', x, y, -5), 1, 0.5, 0); return; }
      still(x, y + 50, -5, rect(14, 100, PAL.woodDark, 4));
      still(x, y + 100, -4.9, rect(120, 40, '#1f3d3a', 20));
      still(x - 6, y + 128, -4.8, rect(92, 38, '#264a44', 19));
      still(x + 4, y + 154, -4.7, rect(58, 34, '#2d574e', 17));
    },
    b: (x, y) => {
      if (IMAGES.bamboo) { bend(stillPicture('bamboo', x, y, -6), 1, 0.9, 0); return; }
      for (let i = 0; i < 3; i++) {
        const bx = x - 24 + i * 24, h = 210 + ((i * 47) % 70);
        still(bx, y + h / 2, -6, rect(9, h, i === 1 ? '#3f6b4c' : '#335a45', 4), i * 2 - 2);
        for (let j = 1; j < 5; j++) still(bx, y + (h * j) / 5, -5.9, rect(12, 3, '#274536', 1));
        still(bx + 14, y + h - 18, -5.8, rect(34, 9, '#4d7d55', 4), -24);
      }
    },
    // A stall behind the path: counter, posts, a lamp and a striped roof the fox can stand on.
    s: (x, y) => {
      const pick = Math.floor(x / T) % PAL.awning.length, c = PAL.awning[pick];
      const stall = ['stall_red', 'stall_blue', 'stall_orange', 'stall_green'][pick];
      if (IMAGES[stall]) {
        stillPicture(stall, x, y, -4);
        const top = ctx.world.spawn({ x, y: y + 134, hit: { kind: 'rect', width: 150, height: 10 } });
        pf.wall(top, { oneWay: true });
        tops.push({ l: x - 75, r: x + 75, y: y + 139, solid: false, a: top });
        return;
      }
      still(x, y + 82, -4.2, rect(104, 70, '#4a2f2c'));
      still(x, y + 22, -4, rect(116, 44, PAL.woodDark, 4));
      still(x, y + 46, -3.9, rect(126, 8, PAL.wood, 3));
      for (const s of [-1, 1]) still(x + s * 54, y + 80, -3.9, rect(7, 80, PAL.woodDark));
      for (let i = 0; i < 6; i++) still(x - 60 + i * 24, y + 118, -3.8, rect(24, 30, i % 2 ? PAL.cream : c, 8));
      const roof = still(x, y + 134, -3.7, rect(150, 10, c, 5));
      pf.wall(roof, { oneWay: true });
      tops.push({ l: x - 75, r: x + 75, y: y + 139, solid: false, a: roof });
      keep(glowAt(ctx, x - 26, y + 84, 60, -3.6), x, 90);
      swayers.push({ a: still(x - 26, y + 84, -3.5, rect(17, 22, PAL.lantern, 7)), phase: x });
      still(x + 18, y + 60, -3.6, circle(9, '#ff8f7a'));
      still(x + 38, y + 60, -3.6, circle(9, '#ffd27a'));
    },
    l: (x, y, k) => {
      const n = Math.round(k.extra / 1.5), step = (k.extra * T) / n;
      const hang = (i: number): number => y - Math.sin((i / n) * Math.PI) * 30;
      for (let i = 0; i <= n; i++) {
        const lx = x + i * step, ly = hang(i);
        if (i < n) {
          const dy = hang(i + 1) - ly;
          still(lx + step / 2, ly + dy / 2 + 13, -7, rect(Math.hypot(step, dy) + 2, 2, '#5b4f86'), (Math.atan2(dy, step) * 180) / Math.PI);
        }
        keep(glowAt(ctx, lx, ly, 46, -6.9), lx, 46);
        const lantern = i % 2 ? 'lantern_a' : 'lantern_b';
        const a = IMAGES[lantern] ? stillPicture(lantern, lx, ly - 17, -6.8) : still(lx, ly, -6.8, rect(20, 24, i % 2 ? '#f6b25a' : '#e8604f', 9));
        if (IMAGES[lantern]) bend(a, -1, 2.5, 26);
        else swayers.push({ a, phase: i });
      }
    },
    // A torii gate with a great lantern waiting for the flame.
    G: (x, y) => {
      goal.x = x;
      goal.y = y;
      const drawn = Boolean(IMAGES.torii);
      if (drawn) stillPicture('torii', x, y, -1);
      else for (const s of [-1, 1]) {
        still(x + s * 74, y + 92, -1, rect(18, 184, PAL.red, 5));
        still(x + s * 74, y + 8, -0.9, rect(26, 16, PAL.ink, 4));
      }
      if (!drawn) {
        still(x, y + 146, -0.9, rect(178, 13, PAL.red, 3));
        still(x, y + 184, -0.8, rect(226, 18, PAL.red, 7));
        still(x, y + 196, -0.7, rect(240, 10, PAL.ink, 5));
        still(x, y + 164, -0.8, rect(12, 26, PAL.red));
        still(x, y + 98, -0.5, rect(54, 64, PAL.lanternOff, 20));
      }
      // The drawn gate has its own unlit lantern, lower and larger than the one made of shapes: a warm light over it is enough.
      const ly = drawn ? y + 70 : y + 98;
      goalLights.push(
        glowAt(ctx, x, ly, 250, -0.6),
        IMAGES.torii_on ? stand(ctx, 'torii_on', x, y, -0.9)
          : drawn ? put(ctx, x - 1, ly, -0.4, rect(78, 70, '#ffab2e96', 32))
          : IMAGES.torii_lantern_on ? picture(ctx, 'torii_lantern_on', x, ly, -0.4)
            : put(ctx, x, ly, -0.4, rect(54, 64, PAL.lantern, 20)),
      );
      for (const a of goalLights) a.visible = false;
      if (!drawn) for (const dy of [65, 131]) still(x, y + dy, -0.3, rect(34, 7, PAL.ink, 3));
    },
  };
  function creature(sheet: string, anim: string, oy: number): Actor {
    const a = picture(ctx, sheet, 0, 0, 8, ['ghost']);
    animate(a, anim);
    a.state.oy = oy;
    a.state.ox = 0;
    return a;
  }
  function addLift(x: number, y: number, reach: number, vertical: boolean): void {
    const w = 3 * T;
    const a = IMAGES.lift
      ? ctx.world.spawn({ x, y: y - 8, tags: ['lift'], hit: { kind: 'rect', width: w, height: 16 } })
      : put(ctx, x, y - 8, 3, rect(w, 16, PAL.wood, 6), 0, ['lift']);
    pf.wall(a, { oneWay: true });
    tops.push({ l: x - w / 2, r: x + w / 2, y, solid: false, a });
    const deck = IMAGES.lift ? [stand(ctx, 'lift', x, y - 48, 2.9)]
      : [-1, 0, 1].map((i) => part(ctx, i * T, y - 26, 2.9, rect(20, 22, i ? PAL.lantern : PAL.red, 8)));
    lifts.push({ a, deck, x, y: y - 8, reach: reach * T, vertical, phase: 0 });
  }
  for (const k of map.things) build[k.kind]?.(k.x, k.y, k, data.from !== undefined && k.x < data.from);

  // Plants and stones along the ground, away from everything the player has to read. The same on every visit.
  const busy = map.things.filter((k) => !'tbl'.includes(k.kind));
  for (const [i, b] of map.blocks.entries()) {
    for (let x = b.x + 40, n = i * 7; x < b.x + b.w - 40; x += 90 + ((n * 53) % 7) * 22, n++) {
      const name = ['tuft', 'hydrangea', 'tuft', 'rocks', 'tuft'][(n * 3 + i) % 5];
      if (!IMAGES[name] || busy.some((k) => Math.abs(k.x - x) < 80 && Math.abs(k.y - b.top) < 90)) continue;
      // Ghosts hop close to the ground, so no stone lies in their way.
      if (name === 'rocks' && foes.some((f) => f.kind === 'U' && x > f.l - 60 && x < f.r + 60)) continue;
      const a = stand(ctx, name, x, b.top - 3, 0.5);
      if (name === 'rocks') perch(x, b.top + 24, 44);
      else bend(a, 1, 1.2, a.width / 2 + 8);
      if (n % 2) a.scaleX = -1;
      keep(a, x, a.width / 2);
    }
  }

  // ── Player ──
  /** Top of the highest floor at x that is not above `below`. */
  const floorAt = (x: number, below: number): number => {
    let best = -Infinity;
    for (const s of tops) if (x > s.l - 12 && x < s.r + 12 && s.y <= below + 2 && s.y > best) best = s.y;
    return best;
  };
  const startY = floorNear(map.blocks, startX);
  const body = ctx.world.spawn({
    x: startX, y: startY + BODY_H / 2 + 1, tags: ['fox'],
    hit: { kind: 'rect', width: BODY_W, height: BODY_H },
  });
  const mover = pf.mover(body, { coyoteTime: COYOTE });
  const fox = new Fox(ctx);
  const pose: FoxPose = { x: body.x, foot: startY, face: 1, vx: 0, vy: 0, grounded: true, flame: 1 };

  let flame = data.flame ?? 1;
  let score = data.score ?? 0;
  let caught = data.flies ?? 0;
  let elapsed = data.time ?? 0;
  let from = data.from;
  const got = data.masks ? [...data.masks] : [false, false, false];
  let mode: Mode = 'play';
  let modeTime = 0;
  let finished = false;
  let buffer = 0;
  let rising = false;
  let leaps = 1;
  let bounceLock = 0;
  let invuln = 0;
  let stun = 0;
  let combo = 0;
  let comboTime = 0;
  let wasGrounded = true;
  let fallSpeed = 0;
  let prevFoot = startY;
  let stepDust = 0;
  let emberTime = 0;
  let trailTime = 0;
  let look = 60, lead = 60;
  let camY = 0;
  let t = 0;
  let safe = { x: startX, y: startY };

  // ── HUD ──
  // The camera is moved by hand (no follow), so world actors placed from it stay fixed on screen.
  const hud: { a: Actor; x: number; y: number }[] = [];
  const pin = (x: number, y: number, layer: number, shape: ShapeDef): Actor => {
    const a = put(ctx, x, y, layer, shape);
    hud.push({ a, x, y });
    return a;
  };
  const plate = (style: string, x: number, y: number, w: number, h: number, layer: number): Actor => {
    const a = lacquer(ctx, style, x, y, w, h, layer);
    hud.push({ a, x, y });
    return a;
  };
  const LEFT = -W / 2, TOP = H / 2 - 38, BAR = 190, BAR_X = LEFT + 172;
  const night = pin(0, 0, 9, rect(FULL_W, FULL_H, PAL.dark));
  plate('plate', LEFT + 154, TOP, 264, 46, 40);
  const hudLamp = IMAGES.ic_lantern ? picture(ctx, 'ic_lantern', 0, 0, 42) : put(ctx, 0, 0, 41, rect(20, 24, PAL.lantern, 8));
  hud.push({ a: hudLamp, x: LEFT + 48, y: TOP });
  if (!IMAGES.ic_lantern) for (const s of [-1, 1]) pin(LEFT + 48, TOP + s * 13, 42, rect(13, 4, PAL.red, 1));
  plate('groove', BAR_X, TOP, BAR + 8, 22, 41);
  const barLag = pin(BAR_X, TOP, 41.5, rect(BAR, 14, PAL.cream, 7));
  const bar = plate('fill', BAR_X, TOP, BAR, 14, 42);
  const barLow = plate('fillLow', BAR_X, TOP, BAR, 14, 42);
  let lag = flame;
  plate('plate', 0, TOP, 144, 46, 40);
  plate('plate', W / 2 - 158, TOP, 132, 46, 40);
  const scoreText = ctx.ui.text({ anchor: 'top', dy: -12, text: String(score), size: 32, color: PAL.text, ...inked(32), font: 'num' });
  const slots = [0, 1, 2].map((i) => {
    const slot = (on: boolean): Actor[] => mask(ctx, 0, 0, 0.8, on ? 42 : 41, on).map((a) => {
      hud.push({ a, x: W / 2 - 196 + i * 38 + (a.state.ox as number), y: TOP + (a.state.oy as number) });
      return a;
    });
    slot(false);
    return slot(true);
  });
  const showSlots = (): void => slots.forEach((s, i) => { for (const a of s) a.visible = got[i]; });
  showSlots();
  const pauseButton = plate('round', W / 2 - 44, TOP, 54, 54, 41);
  pin(W / 2 - 51, TOP, 42, rect(6, 20, PAL.text, 2));
  pin(W / 2 - 37, TOP, 42, rect(6, 20, PAL.text, 2));
  const pause = (): void => {
    if (mode !== 'play') return;
    void ctx.ui.dialog({
      title: TEXT.paused[lang],
      text: LEVEL_NAMES[data.level][lang],
      buttons: [TEXT.resume[lang], TEXT.restart[lang], TEXT.toTitle[lang]], back: 0,
    }).then((i) => {
      if (i === 1) ctx.goto('play', { level: data.level } satisfies PlayData);
      if (i === 2) ctx.goto('title', { level: data.level });
    });
  };
  pauseButton.onTap(pause);
  const banner = ctx.ui.text({ anchor: 'center', dy: 80, text: LEVEL_NAMES[data.level][lang], size: 52, gradient: ['#fffdf2', '#ffc766'], ...inked(52) });
  ctx.time.after(1.6, () => { banner.visible = false; });

  // ── Actions ──
  const say = (x: number, y: number, text: string, color: string, size = 24): void => {
    const a = label(ctx, x, y, text, size, color, 26);
    void a.tween({ y: y + 54, alpha: 0 }, 0.8, 'out').then(() => a.kill());
  };
  const addScore = (n: number): void => {
    score += n;
    scoreText.set(String(score));
  };
  const near = (x: number, y: number, rx: number, ry: number): boolean => Math.abs(body.x - x) < rx && Math.abs(body.y - y) < ry;
  const setMode = (m: Mode): void => {
    mode = m;
    modeTime = 0;
  };

  /** A tiny freeze on impact. Scene time runs at the slowed rate, hence the short timer. */
  const freeze = (): void => {
    ctx.time.scale = 0.1;
    ctx.time.after(0.006, () => { ctx.time.scale = 1; });
  };

  const goOut = (): void => {
    flame = 0;
    setMode('out');
    ctx.audio.music(null);
    hear(ctx, 'fail');
    const l = fox.lamp(pose);
    sparks.burst('smoke', l.x, l.y, { color: ['#9a90b8', '#5a5078'], scale: 0.8 });
  };
  const spend = (cost: number): void => {
    flame = Math.max(0, flame - cost);
    if (flame <= 0) goOut();
  };

  const hurt = (fromX: number): void => {
    if (invuln > 0 || mode !== 'play') return;
    invuln = 1.5;
    stun = 0.22;
    body.vx = body.x < fromX ? -300 : 300;
    body.vy = 420;
    rising = false;
    combo = 0;
    hear(ctx, 'hurt');
    fox.flare = -0.5;
    sparks.burst(EFFECT.nudge, body.x, body.y, { amount: 1.5, scale: 1.2 });
    sparks.burst('hit', body.x, body.y, { scale: 1.2 });
    sparks.burst('sparks', body.x, body.y, { amount: 0.7 });
    freeze();
    spend(COST_HURT);
  };

  const squashFoe = (f: Foe): void => {
    f.dead = true;
    body.vy = ctx.input.down('jump') ? STOMP_SPEED * 1.22 : STOMP_SPEED;
    rising = false;
    leaps = 1;
    bounceLock = 0.1;
    fox.sx = 0.8;
    fox.sy = 1.25;
    flame = Math.min(1, flame + FLAME_STOMP);
    addScore(50);
    say(f.x, f.y + 40, '+50', PAL.gold);
    hear(ctx, 'stomp');
    sparks.burst('hit', f.x, f.y);
    sparks.burst(EFFECT.scraps, f.x, f.y, { color: f.kind === 'U' ? ['#7a4fa8', '#a983d6', '#e0344b'] : ['#c9d2f0', '#8b97c9'] });
    fox.flare = 0.6;
    sparks.burst('magic', f.x, f.y, { color: f.kind === 'U' ? ['#ffffff', '#ff8a7a'] : ['#ffffff', '#c9a8ff'] });
    freeze();
    if (f.kind === 'U' ? SHEETS.umbrella : SHEETS.moth) {
      const a = f.parts[0];
      animate(a, 'flat');
      void a.tween({ alpha: 0, y: a.y - 12 }, 0.35, 'in').then(() => a.kill());
    } else for (const a of f.parts) void a.tween({ alpha: 0, scaleY: 0.1, y: f.y - 20 }, 0.18).then(() => a.kill());
  };

  const win = (): void => {
    setMode('won');
    ctx.audio.music(null);
    hear(ctx, 'goal');
    for (const a of goalLights) {
      a.visible = true;
      a.alpha = 0;
      void a.tween({ alpha: 1 }, 0.5);
    }
    sparks.burst(EFFECT.kindle, goal.x, goal.y + 80, { scale: 1.8 });
  };

  const finish = (won: boolean): void => {
    if (finished) return;
    finished = true;
    ctx.goto('result', { won, level: data.level, score, flies: caught, flame, time: elapsed, masks: got, from } satisfies ResultData);
  };

  // ── Frame steps ──
  const steer = (dt: number): void => {
    const want = mode === 'play' && stun <= 0 ? ctx.input.stick('move').x : 0;
    const ground = mover.grounded;
    if (Math.abs(want) > 0.1) {
      if (ground && want * body.vx < -150 && pose.face * want < 0) sparks.burst(EFFECT.skid, body.x + pose.face * 16, body.y - BODY_H / 2 + 5);
      pose.face = want > 0 ? 1 : -1;
      const reverse = want * body.vx < 0 ? 1.5 : 1;
      body.vx = approach(body.vx, want * RUN_SPEED, (ground ? ACCEL_GROUND : ACCEL_AIR) * reverse * dt);
    } else if (stun <= 0) {
      body.vx = approach(body.vx, 0, (ground ? BRAKE_GROUND : BRAKE_AIR) * dt);
    }
  };

  const leap = (foot: number): void => {
    if (flame <= COST_LEAP + 0.02) {
      say(body.x, body.y + 50, TEXT.leapPoor[lang], PAL.danger, 18);
      return;
    }
    leaps = 0;
    buffer = 0;
    rising = true;
    body.vy = LEAP_SPEED;
    flame -= COST_LEAP;
    fox.sx = 0.75;
    fox.sy = 1.3;
    hear(ctx, 'leap', { volume: 0.8 });
    sparks.burst(EFFECT.leap, body.x, foot);
  };

  const jumping = (dt: number): void => {
    const foot = body.y - BODY_H / 2;
    const pressed = mode === 'play' && ctx.input.pressed('jump');
    const held = ctx.input.down('jump');
    buffer = pressed ? JUMP_BUFFER : buffer - dt;
    if (mover.grounded && body.vy <= 0) leaps = 1;

    if (stun <= 0 && bounceLock <= 0) {
      if (buffer > 0 && mover.jump(JUMP_SPEED)) {
        buffer = 0;
        rising = true;
        fox.sx = 0.78;
        fox.sy = 1.28;
        hear(ctx, 'jump', { volume: 0.7 });
        sparks.burst('dust', body.x, foot + 3, { color: DUST, scale: 0.7, amount: 0.7 });
      } else if (pressed && !mover.grounded && leaps > 0) {
        // Just above the ground the press is meant for the landing, not for a leap.
        const gap = foot - floorAt(body.x, foot);
        if (!(body.vy < 0 && gap < -body.vy * JUMP_BUFFER)) leap(foot);
      }
    }

    // Letting go early makes a short hop.
    if (rising && body.vy > 0 && !held) { body.vy *= 0.5; rising = false; }
    if (body.vy <= 0) rising = false;
    const floaty = held && Math.abs(body.vy) < 100 && !mover.grounded;
    pf.gravity = { x: 0, y: -(floaty ? GRAVITY_APEX : body.vy > 0 ? GRAVITY_RISE : GRAVITY_FALL) };
    if (body.vy < -MAX_FALL) body.vy = -MAX_FALL;
  };

  const moveLifts = (dt: number): void => {
    for (const l of lifts) {
      l.phase += dt * 1.1;
      const s = Math.sin(l.phase) * l.reach;
      const x = l.vertical ? l.x : l.x + s, y = l.vertical ? l.y + s : l.y;
      const dx = x - l.a.x, dy = y - l.a.y;
      const riding = mover.grounded && body.vy <= 0
        && Math.abs(body.y - BODY_H / 2 - l.a.y - 8) < 3 && Math.abs(body.x - l.a.x) < (l.a.width + BODY_W) / 2;
      l.a.x = x;
      l.a.y = y;
      if (IMAGES.lift) {
        // One picture, its upper edge level with the plank's.
        l.deck[0].x = x;
        l.deck[0].y = y + 8 - l.deck[0].height / 2;
      } else for (const d of l.deck) {
        d.x = x + (d.state.ox as number);
        d.y = y - 18;
        d.angle = Math.sin(t * 2 + (d.state.ox as number)) * 6;
      }
      const top = tops.find((s2) => s2.a === l.a)!;
      top.l = x - l.a.width / 2;
      top.r = x + l.a.width / 2;
      top.y = y + 8;
      if (riding) { body.x += dx; body.y += dy; }
    }
  };

  const moveFoes = (dt: number, foot: number): void => {
    for (const f of foes) {
      if (f.dead) continue;
      const seen = Math.abs(f.x - ctx.camera.x) < FULL_W * 0.55;
      for (const a of f.parts) a.visible = seen;
      if (!seen) continue;
      f.phase += dt;
      let squash = 1;
      const drawn = f.kind === 'U' ? SHEETS.umbrella : SHEETS.moth;
      f.turn = (f.turn ?? f.dir) + (f.dir - (f.turn ?? f.dir)) * ease(12, dt);
      if (f.kind === 'U') {
        // Hops along: moves only while in the air, so its rhythm can be read.
        const beat = (f.phase * 1.5) % 1;
        const air = beat < 0.6 ? Math.sin((beat / 0.6) * Math.PI) : 0;
        if (beat < 0.6) f.x += f.dir * 105 * dt;
        f.y = f.home + air * 20;
        if (drawn) animate(f.parts[0], beat >= 0.6 ? 'crouch' : beat < 0.12 ? 'spring' : 'air');
        // It gathers itself before each hop, stretches in the air and lands with a puff.
        squash = beat >= 0.6 ? 1 - 0.13 * Math.sin(((beat - 0.6) / 0.4) * Math.PI) : 1 + 0.07 * Math.sin((beat / 0.6) * Math.PI);
        if (drawn) f.parts[0].angle = -f.dir * air * 7;
        if (f.down === false && beat >= 0.6) sparks.burst(EFFECT.step, f.x, f.home - 20, { amount: 2 });
        f.down = beat >= 0.6;
      } else {
        if (drawn) f.parts[0].angle = f.dir * Math.cos(f.phase * 2.2) * 9;
        f.x += f.dir * 62 * dt;
        f.y = f.home + Math.sin(f.phase * 2.2) * 26;
      }
      if (f.x < f.l) f.dir = 1;
      if (f.x > f.r) f.dir = -1;
      f.parts.forEach((a, i) => {
        a.x = f.x + (a.state.ox as number) * f.dir;
        if (drawn) {
          a.scaleX = (f.turn! < 0 ? -1 : 1) * Math.max(0.2, Math.abs(f.turn!)) * (f.kind === 'U' ? 2 - squash : 1);
          a.scaleY = squash;
        }
        a.y = f.y + (a.state.oy as number) * squash - (1 - squash) * 24;
        if (f.kind === 'W' && !drawn && i < 2) a.scaleY = 0.55 + 0.45 * Math.abs(Math.sin(f.phase * 13));
      });
      if (mode !== 'play' || !near(f.x, f.y, BODY_W / 2 + 19, BODY_H / 2 + 20)) continue;
      if (body.vy < 0 && Math.max(prevFoot, foot) > f.y - 2) squashFoe(f);
      else hurt(f.x);
    }
  };

  const touchFlies = (dt: number): void => {
    comboTime -= dt;
    if (comboTime <= 0) combo = 0;
    for (const f of flies) {
      if (f.taken) continue;
      f.phase += dt;
      const seen = Math.abs(f.x - ctx.camera.x) < FULL_W * 0.55;
      for (const a of f.parts) a.visible = seen;
      if (!seen) continue;
      // Close fireflies drift towards the lantern.
      const dx = body.x - f.x, dy = body.y - f.y, d = Math.hypot(dx, dy) || 1;
      if (d < 90 && mode === 'play') { f.x += (dx / d) * 260 * dt; f.y += (dy / d) * 260 * dt; }
      const x = f.x + Math.sin(f.phase * 1.7) * 4, y = f.y + Math.sin(f.phase * 2.3) * 5;
      for (const a of f.parts) { a.x = x; a.y = y; }
      f.parts[0].scaleX = f.parts[0].scaleY = 1 + Math.sin(f.phase * 4) * 0.18;
      if (mode !== 'play' || !near(x, y, 34, 40)) continue;
      f.taken = true;
      for (const a of f.parts) a.kill();
      combo = Math.min(5, combo + 1);
      comboTime = 1.1;
      caught++;
      flame = Math.min(1, flame + FLAME_FIREFLY);
      fox.flare = Math.min(1, fox.flare + 0.45);
      addScore(10 * combo);
      hear(ctx, 'fly' + combo, { volume: 0.55 });
      sparks.burst(EFFECT.glint, x, y);
      if (combo > 1) say(x, y + 16, '+' + 10 * combo, PAL.firefly, 18);
    }
  };

  const touchThings = (dt: number): void => {
    for (const m of masks) {
      if (m.taken) continue;
      const bob = Math.sin(t * 2.4 + m.index) * 6;
      for (const a of m.parts) { a.x = m.x + (a.state.ox as number); a.y = m.y + (a.state.oy as number) + bob; }
      if (mode !== 'play' || !near(m.x, m.y, 40, 46)) continue;
      m.taken = true;
      got[m.index] = true;
      showSlots();
      for (const a of m.parts) a.kill();
      addScore(200);
      say(m.x, m.y + 30, '+200', PAL.gold, 28);
      hear(ctx, 'mask');
      sparks.burst('pickup', m.x, m.y, { scale: 1.6, amount: 1.6 });
    }
    for (const d of drums) {
      d.squash = Math.max(0, d.squash - dt * 5);
      const q = 1 - Math.sin(d.squash * Math.PI) * 0.4;
      d.body.scaleY = q;
      d.body.y = d.skin ? d.y + 4 + 14 * q : d.y + (d.body.height / 2) * q;
      if (d.skin) d.skin.y = d.y + 5 + 28 * q;
      if (mode !== 'play' || body.vy > 60 || !near(d.x, d.y + 28, 38, BODY_H / 2 + 12)) continue;
      d.squash = 1;
      body.vy = DRUM_SPEED;
      body.y = Math.max(body.y, d.y + 38 + BODY_H / 2);
      rising = false;
      bounceLock = 0.18;
      leaps = 1;
      fox.sx = 0.7;
      fox.sy = 1.4;
      hear(ctx, 'drum');
      sparks.burst('shockwave', d.x, d.y + 38, { scale: 0.45, color: '#ffe6a8' });
      sparks.burst('dust', d.x, d.y + 38, { color: '#ffe6c8' });
    }
    for (const l of lamps) {
      if (l.lit || mode !== 'play' || body.x < l.x - 10 || Math.abs(body.y - l.y) > 220) continue;
      l.lit = true;
      from = l.x;
      flame = Math.min(1, flame + FLAME_CHECKPOINT);
      fox.flare = 1;
      for (const a of l.light) {
        a.visible = true;
        a.alpha = 0;
        void a.tween({ alpha: 1 }, 0.35);
      }
      hear(ctx, 'lamp');
      sparks.burst(EFFECT.kindle, l.x, l.y + 61);
      if (IMAGES.fx_flame) sparks.burst(EFFECT.flame, l.x, l.y + 74);
    }
    for (const s of spikes) if (near(s.x, s.y + 14, BODY_W / 2 + 17, BODY_H / 2 + 12)) hurt(s.x);
    if (mode === 'play' && Math.abs(body.x - goal.x) < 40 && body.y > goal.y) win();
  };

  /** Pits: pay some flame and go back to the last firm ground. */
  const checkFall = (foot: number, onGround: boolean): void => {
    if (mode === 'play' && onGround && invuln <= 0) {
      // Firm means well inside a block and away from spikes.
      const on = tops.find((s) => s.solid && Math.abs(s.y - foot) < 3 && body.x > s.l + 40 && body.x < s.r - 40);
      if (on && !spikes.some((s) => Math.abs(s.x - body.x) < 90 && Math.abs(s.y - on.y) < 60)) safe = { x: body.x, y: on.y };
    }
    if (mode === 'play' && foot < Math.max(-130, floorNear(map.blocks, body.x) - 480)) {
      hear(ctx, 'hurt');
      setMode('fallen');
      spend(COST_FALL);
    }
    if (mode === 'fallen' || mode === 'out') {
      // Hold the body so it does not keep falling out of the world.
      if (foot < safe.y - 200) { body.vx = 0; body.vy = 0; }
      if (mode === 'fallen' && modeTime > 0.4) {
        body.x = safe.x;
        body.y = safe.y + BODY_H / 2 + 1;
        body.vx = body.vy = 0;
        invuln = 1.6;
        leaps = 1;
        setMode('play');
        sparks.burst('magic', safe.x, safe.y + 20, { color: FOXFIRE });
        hear(ctx, 'leap', { volume: 0.4 });
      }
    }
  };

  /** Plants lean away as the fox runs through them, lanterns swing and spark when it brushes them. */
  const giveWay = (dt: number): void => {
    for (const b of bends) {
      if (Math.abs(b.x - ctx.camera.x) > FULL_W / 2 + 80) continue;
      const midY = b.y + b.up * b.half, dx = Math.abs(body.x - b.x);
      let push = 0;
      if (b.reach && mode !== 'fallen' && dx < b.reach + 20 && Math.abs(body.y - midY) < b.half + BODY_H / 2 + 6) {
        push = clamp(body.vx / RUN_SPEED, -1, 1) * (1 - dx / (b.reach + 20)) * (b.up > 0 ? 26 : 60);
        if (!b.used && dx < b.reach && Math.abs(body.vx) + Math.abs(body.vy) > 120) {
          b.used = true;
          sparks.burst(b.up > 0 ? EFFECT.leaves : EFFECT.nudge, b.x, midY);
          if (b.up < 0 && mode === 'play') {
            // The nudged lantern hands a little of its fire to the fox, once.
            flame = Math.min(1, flame + FLAME_FIREFLY / 2);
            fox.flare = Math.min(1, fox.flare + 0.4);
            addScore(5);
            hear(ctx, 'fly1', { volume: 0.35 });
          }
        }
      } else if (dx > b.reach + 90 && b.up > 0) b.used = false;
      // Plants lean with the push from their foot, lanterns swing with it from their hook.
      b.v += ((-b.up * push - b.angle) * (b.up > 0 ? 70 : 26) - b.v * (b.up > 0 ? 9 : 2.2)) * dt;
      b.angle += b.v * dt;
      const deg = b.angle + Math.sin(t * 1.1 + b.phase) * b.wind, rad = (deg * Math.PI) / 180;
      b.a.angle = deg;
      b.a.x = b.x - Math.sin(rad) * b.half * b.up;
      b.a.y = b.y + Math.cos(rad) * b.half * b.up;
    }
    for (const c of cloths) {
      if (c.dip <= 0) continue;
      c.dip = Math.max(0, c.dip - dt * 2.2);
      // The upper edge stays under the paws, the fringe swings down and back.
      const k = 1 + Math.sin(c.dip * Math.PI) * 0.35;
      c.a.scaleY = k;
      c.a.y = c.y - (k - 1) * (c.a.height / 2);
    }
  };

  /** Dust, embers and the squash of a landing, in proportion to the drop. */
  const effects = (dt: number, foot: number, onGround: boolean): void => {
    if (onGround && !wasGrounded && fallSpeed < -250) {
      const k = clamp(-fallSpeed / MAX_FALL, 0, 1);
      fox.sx = 1 + 0.32 * k;
      fox.sy = 1 - 0.34 * k;
      hear(ctx, 'land', { volume: 0.35 + 0.4 * k });
      sparks.burst('dust', body.x, foot + 3, { color: DUST, scale: 0.6 + 0.6 * k });
      const cloth = cloths.find((c) => Math.abs(c.top.y + 7 - foot) < 6 && Math.abs(body.x - c.top.x) < (c.top.width + BODY_W) / 2);
      if (cloth) cloth.dip = 1;
      else sparks.burst(EFFECT.leaves, body.x, foot + 3, { amount: 0.6 + k });
    }
    wasGrounded = onGround;
    if (!onGround) fallSpeed = body.vy;
    stepDust -= dt;
    if (onGround && Math.abs(body.vx) > 200 && stepDust <= 0) {
      stepDust = 0.16;
      sparks.burst(EFFECT.step, body.x - pose.face * 14, foot + 4);
    }
    if (!leaps && body.vy > 0 && mode === 'play') {
      trailTime -= dt;
      if (trailTime <= 0) {
        trailTime = 0.025;
        sparks.burst(EFFECT.trail, body.x - pose.face * 12, foot + 14);
      }
    }
    emberTime -= dt;
    if (flame > 0 && emberTime <= 0) {
      emberTime = 0.12;
      const l = fox.lamp(pose);
      sparks.burst(EFFECT.ember, l.x, l.y + 6, leaps ? {} : { color: FOXFIRE });
    }
    if (IMAGES.fx_petal && ctx.random.chance(dt * 1.1)) sparks.burst(EFFECT.petal, ctx.camera.x + ctx.random.range(-W / 3, W / 2 + 80), ctx.camera.y + H / 2 + 20);
    if (mode === 'won' && modeTime > 0.4 && ctx.random.chance(dt * 5)) {
      sparks.burst(EFFECT.firework, goal.x + ctx.random.range(-360, 360), goal.y + ctx.random.range(170, 330), { color: ctx.random.pick([PAL.gold, PAL.foxfire, PAL.danger, PAL.firefly]) });
    }
    giveWay(dt);
    for (const s of swayers) s.a.angle = Math.sin(t * 1.1 + s.phase) * 2.5;
  };

  const moveCamera = (dt: number, snap = false): void => {
    // Smoothed twice, so the view starts moving softly after a turn instead of being thrown to the other side.
    lead += (pose.face * 80 - lead) * ease(3, dt);
    look += (lead - look) * ease(3, dt);
    const wantX = clamp(mode === 'won' ? goal.x : body.x + look, W / 2, map.width - W / 2);
    // Vertical moves follow the floor under the fox, so small hops do not swing the view.
    const foot = body.y - BODY_H / 2, floor = floorAt(body.x, foot);
    const base = mode === 'fallen' || mode === 'out' ? camY - 105 : Math.max(floor, foot - 170);
    const wantY = Math.max(H / 2 - 10, base + 105);
    ctx.camera.x += (wantX - ctx.camera.x) * (snap ? 1 : ease(7, dt));
    camY += (wantY - camY) * (snap ? 1 : ease(foot < camY - 190 ? 12 : 4.5, dt));
    // Whatever happens, the fox stays inside the picture; only a fall into a pit leaves it.
    if (mode === 'play') camY = Math.max(H / 2 - 10, clamp(camY, foot - 110, foot + 180));
    ctx.camera.y = camY;
  };

  const drawHud = (dt: number): void => {
    const cx = ctx.camera.x, cy = ctx.camera.y;
    for (const h of hud) { h.a.x = cx + h.x; h.a.y = cy + h.y; }
    lag = lag > flame ? Math.max(flame, lag - dt * 0.5) : flame;
    const low = flame < 0.25;
    const fill = (a: Actor, v: number): void => {
      a.scaleX = Math.max(0.001, v);
      a.x = cx + BAR_X - (BAR * (1 - v)) / 2;
    };
    fill(bar, flame);
    fill(barLow, flame);
    fill(barLag, lag);
    bar.visible = !low;
    barLow.visible = low && flame > 0;
    barLow.alpha = 0.85 + 0.15 * Math.sin(t * 5);
    hudLamp.alpha = 0.35 + 0.65 * flame;
    hudLamp.angle = low ? Math.sin(t * 5) * 5 : 0;
    // The night closes in as the flame gets small.
    night.alpha = mode === 'won' ? 0 : mode === 'out' ? Math.min(0.8, 0.5 + modeTime * 0.4) : clamp((0.55 - flame) * 0.9, 0, 0.5);
  };

  const cull = (): void => {
    for (const s of scenery) {
      const on = Math.abs(s.x - ctx.camera.x) < FULL_W / 2 + s.r + 60;
      if (on !== s.on) { s.on = on; s.a.visible = on; }
    }
  };

  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      if (ctx.input.pressed('pause')) pause();
      modeTime += dt;
      invuln -= dt;
      stun -= dt;
      bounceLock -= dt;
      const foot = body.y - BODY_H / 2;
      if (mode === 'play') {
        elapsed += dt;
        spend(level.drain * dt);
      }
      moveLifts(dt);
      steer(dt);
      jumping(dt);
      moveFoes(dt, foot);
      touchFlies(dt);
      touchThings(dt);
      const onGround = mover.grounded && body.vy <= 0;
      effects(dt, foot, onGround);
      checkFall(foot, onGround);
      if (mode === 'won' && modeTime > 1.9) finish(true);
      if (mode === 'out' && modeTime > 1.5) finish(false);

      prevFoot = foot;
      Object.assign(pose, { x: body.x, foot: body.y - BODY_H / 2, vx: body.vx, vy: body.vy, grounded: onGround, flame, hurt: stun > 0 });
      fox.step(pose, dt);
      fox.setAlpha(mode === 'fallen' ? 0 : invuln > 0 ? 1 - 0.45 * Math.min(1, invuln * 3) : 1);
      moveCamera(dt);
      showSigns(dt);
      drawHud(dt);
      cull();
      sky(dt);
    },
  });

  moveCamera(0, true);
  drawHud(0);
  cull();
  sky(0);
}

// ───────── Entry ─────────

/** Cut by tools/fonts.mjs to the characters used here; see fonts.json. */
const FONTS = {
  sign: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/sign-zh.ttf' },
  /** Figures: the 0 of the Chinese font looks like a box. */
  num: 'fonts/sign.ttf',
  title: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/title-zh.ttf' },
};

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { fonts: FONTS, images: IMAGES, sheets: SHEETS, sounds: SOUNDS, music: MUSIC },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both', axes: 'horizontal' },
    jump: { kind: 'button', label: 'Jump', keys: ['Space', 'KeyZ', 'ArrowUp', 'KeyW', 'Enter'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    // Menus are tapped directly, so the touch pads would only cover them.
    title: { enter: enterTitle, controls: 'none' },
    play: { enter: enterPlay, controls: ['move', 'jump'] },
    result: { enter: enterResult, controls: 'none' },
  },
});
