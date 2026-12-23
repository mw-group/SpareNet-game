// Clockwork Chick: a wind-up tin chick crosses a toy workshop at cleaning time to reach its music box.
//
// Jump-and-stomp platformer in seven short levels. Three moves: jump, glide (hold jump while falling),
// and a ground pound that goes through wooden crates and turns spiky beetles on their backs.
import { defineGame, type Actor, type Ctx, type ShapeDef, type SheetDef, type TextDef } from '../../../engine/api/core';
import { fx, type ParticleDef } from '../../../engine/api/fx';
import { platformer } from '../../../engine/api/platformer';
import { skin, type Face, type SkinStyle } from '../../../engine/api/skin';
import { hear, MUSIC, SOUNDS } from './sounds';

const W = 960;
const H = 540;
const T = 48;

// ───────── Tuning ─────────

const RUN = 250;
const JUMP = 770;
const GRAVITY = 2050;
const FALL_MAX = 760;
const POUND = 1050;
const GLIDE_FALL = 75;
const GLIDE_TIME = 0.65;
const JACK = 1010;
const JACK_POUND = 1290;
const BODY_W = 30;
const BODY_H = 42;
const HEARTS = 4;
const SAFE_TIME = 1.7;
const COYOTE = 0.1;
const BUFFER = 0.12;
const BELT = 105;

const PAL = {
  ink: '#1f2430', text: '#fff8e6', dim: '#c3bfae', panel: '#1b2a33e0', panelLit: '#2f5661', accent: '#ff7d3c', gold: '#ffd84a',
  heart: '#ff5a6e', heartOff: '#41525a',
  chick: '#ffd23f', chickDark: '#eda92c', chickLight: '#ffe98a', beak: '#ff8a3d', key: '#d94b57', keyDark: '#a8323f',
  crate: '#c98a4e', crateDark: '#96602f', crateLight: '#e4ad6d',
  mouse: '#9aa7b8', mouseDark: '#6d7a8c', mousePink: '#f2a0ac', beetle: '#7b4fb3', beetleDark: '#54337f', pin: '#e9edf2',
  paper: '#f7f4ea', paperDark: '#c9cfd8', jack: '#3aa7a0', jackDark: '#26756f', jackLid: '#e0584f', steel: '#8493a0', steelDark: '#55626e', steelLight: '#c4ced6',
  marble: '#4f9de8', marbleLight: '#a9d6ff', brass: '#d9a441', brassDark: '#9c6f24', dust: '#b8b4a6', white: '#ffffff',
};

/** Colours of a group of levels. */
interface Theme { wall: string[]; far: string; farLit: string; near: string; soil: string; soilDeep: string; top: string; lip: string; song: string }

const THEMES: Theme[] = [
  // Toy shelves by lamp light.
  { wall: ['#1d4b57', '#22586a', '#2a6778', '#357a86', '#478f93'], far: '#1a414d', farLit: '#f6c667', near: '#143541', soil: '#a8683a', soilDeep: '#87502b', top: '#efc07c', lip: '#cf9552', song: 'shelf' },
  // The machine floor.
  { wall: ['#4a2f45', '#5a3850', '#6d435a', '#834f60', '#9a5e63'], far: '#3f2a3e', farLit: '#ffb066', near: '#312133', soil: '#5d6673', soilDeep: '#474f5b', top: '#aab6c0', lip: '#7f8c98', song: 'belt' },
  // The music box tower at night.
  { wall: ['#1b2352', '#242e66', '#303b7a', '#404c8c', '#55609c'], far: '#19204a', farLit: '#ffe08a', near: '#131940', soil: '#7a4a5e', soilDeep: '#5f384b', top: '#f0a9a0', lip: '#c47c80', song: 'tower' },
];

// ───────── Text ─────────

type Lang = 'ja' | 'en' | 'zh';
type Words = Record<Lang, string>;

const TEXT = {
  title: { ja: 'ぜんまいピヨ', en: 'Clockwork Chick', zh: '发条小鸡' },
  tagline: { ja: 'おそうじの時間までに、オルゴールへ帰ろう。', en: 'Get home to the music box before cleaning time.', zh: '赶在大扫除之前，回到八音盒。' },
  keys: { ja: '移動：矢印 / WASD　ジャンプ・滑空：Space　ドスン：J / ↓（空中）', en: 'Move: arrows / WASD   Jump and glide: Space   Pound: J, or down in the air', zh: '移动：方向键 / WASD　跳跃、滑翔：空格　下砸：J，或空中按下' },
  pad: { ja: '移動：左スティック　ジャンプ・滑空：X　ドスン：A', en: 'Move: left stick   Jump and glide: X   Pound: A', zh: '移动：左摇杆　跳跃、滑翔：X　下砸：A' },
  touch: { ja: '左のスティックで移動、右のボタンでジャンプ・滑空・ドスン', en: 'Stick on the left to move, buttons on the right to jump, glide and pound', zh: '左边摇杆移动，右边按钮跳跃、滑翔、下砸' },
  locked: { ja: 'まだ行けない', en: 'Locked', zh: '尚未开放' },
  best: { ja: '最高', en: 'Best', zh: '最高' },
  paused: { ja: 'ひとやすみ', en: 'Paused', zh: '暂停' },
  resume: { ja: 'つづける', en: 'Resume', zh: '继续' },
  restart: { ja: '最初から', en: 'Restart', zh: '重新开始' },
  toTitle: { ja: 'タイトルへ', en: 'Title', zh: '回标题' },
  next: { ja: 'つぎへ', en: 'Next', zh: '下一关' },
  again: { ja: 'もう一度', en: 'Play again', zh: '再来一次' },
  goOn: { ja: '時計から', en: 'Continue', zh: '从闹钟继续' },
  revive: { ja: '広告で復活', en: 'Ad: revive', zh: '看广告复活' },
  rank: { ja: 'ランキング', en: 'Ranking', zh: '排行榜' },
  won: { ja: 'ぜんまい、まきなおし！', en: 'All wound up!', zh: '发条上满啦！' },
  lost: { ja: 'ぜんまいが止まった', en: 'The spring ran down', zh: '发条停住了' },
  lostTip: { ja: 'ジャンプ中にボタンをおし続けると、ゆっくり落ちる。', en: 'Keep jump held and you fall slowly.', zh: '跳起后按住跳跃键，会慢慢飘下来。' },
  ending: { ja: 'オルゴールが鳴りだし、おもちゃたちは朝までおどった。', en: 'The music box began to play, and the toys danced until morning.', zh: '八音盒响了起来，玩具们一直跳舞到天亮。' },
  newBest: { ja: '新記録', en: 'New best', zh: '新纪录' },
  gears: { ja: '歯車', en: 'Gears', zh: '齿轮' },
  time: { ja: 'タイム', en: 'Time', zh: '用时' },
  sec: { ja: '秒', en: 's', zh: '秒' },
  clock: { ja: 'ここから再開できる', en: 'Checkpoint', zh: '可以从这里继续' },
  chase: { ja: 'おそうじロボだ！ 走れ！', en: 'The sweeper is coming! Run!', zh: '清扫机来了！快跑！' },
  safe: { ja: 'にげきった！', en: 'You got away!', zh: '逃掉了！' },
} satisfies Record<string, Words>;

const HINTS: Words[] = [
  { ja: '長くおすと高くとぶ', en: 'Hold jump to go higher', zh: '按得久，跳得高' },
  { ja: 'ネズミは上からふめる', en: 'Land on a mouse to stop it', zh: '老鼠可以从上面踩' },
  { ja: 'おし続けると、ゆっくり落ちる', en: 'Keep holding jump to glide', zh: '一直按住，会慢慢飘下来' },
  { ja: '空中で「ドスン」：木箱をつきぬける', en: 'Pound in the air to break crates', zh: '在空中按“下砸”，可以砸穿木箱' },
  { ja: 'ドスンのゆれで、トゲ虫がひっくり返る', en: 'A pound nearby flips spiky beetles', zh: '在旁边下砸，会把刺甲虫震翻' },
  { ja: 'びっくり箱にのると高くはねる', en: 'Jump on the box to bounce high', zh: '跳到惊吓盒上会弹得很高' },
  { ja: 'びっくり箱にドスン：もっと高く', en: 'Pound the box to bounce even higher', zh: '对着惊吓盒下砸，弹得更高' },
  { ja: '紙ひこうきも足場になる', en: 'Paper planes are stepping stones', zh: '纸飞机也能踩着走' },
];

const LEVEL_NAMES: Words[] = [
  { ja: 'おもちゃの棚', en: 'Toy Shelf', zh: '玩具架' },
  { ja: '木箱の街', en: 'Crate Town', zh: '木箱街' },
  { ja: 'びっくり箱', en: 'Jack-in-the-Box', zh: '惊吓盒' },
  { ja: 'ベルトの道', en: 'Conveyor Road', zh: '传送带路' },
  { ja: '紙ひこうき便', en: 'Paper Plane Post', zh: '纸飞机航线' },
  { ja: 'おそうじの時間', en: 'Cleaning Time', zh: '大扫除' },
  { ja: 'オルゴールの塔', en: 'Music Box Tower', zh: '八音盒之塔' },
];

function langOf(ctx: Ctx): Lang {
  const l = ctx.platform.lang.slice(0, 2);
  return l === 'ja' || l === 'zh' ? l : 'en';
}

// ───────── Levels ─────────
//
// A level is a list of segments from left to right: [width, ground height, things], in tiles.
// Ground height 0 is a pit. A thing is "<kind><column>,<height>,<extra>,<extra2>"; the column counts
// from the segment's left edge, the height from its ground (in a pit, from the ground before it).
//   @ start   C alarm clock (checkpoint)   G music box (goal)   h hint, extra is the index
//   g gears: extra is the number, extra2 the height of the arc in tiles   k winding key (three in each level)   H heart
//   b wooden crates: extra wide, extra2 high   B solid block: extra wide, extra2 high   = walkway, extra is its length
//   x / y moving platform, extra is the reach   v conveyor belt, extra is its length, extra2 its direction
//   m mouse   s spiky beetle   p paper plane, extra is its reach   o marble pipe, extra is the pause between marbles
//   j jack-in-the-box   t drawing pins, extra is the length   V the sweeper starts here   E and stops here
//   l lamp   d toy blocks (decoration)

type Segment = [number, number, string];
interface Level { theme: number; par: number; segments: Segment[] }

const LEVELS: Level[] = [
  {
    theme: 0, par: 45,
    segments: [
      [13, 3, '@2 h6,3.6,0 g8,0.6,4 d4 l11'],
      [7, 4, 'g1,0.6,4 d5'],
      [13, 3, 'h4,3.8,1 m8 g3,0.6,3 l1'],
      [3, 0, 'g0,1.6,3,0.8'],
      [13, 3, 'b4,0,1,1 b7,0,2,2 g7,2.6,2 m11 k7.5,4.2'],
      [8, 5, 'h5,3.4,2 g1,0.6,4 d2'],
      [4, 0, 'g0,1.6,4,1.2'],
      [12, 5, 'C3 m10 =4,2.4,4 g4,3,4 l11'],
      [4, 3, 'k1.5,0.8'],
      [10, 5, 't4,0,2 g3.4,2.2,3,0.5 m8 d1'],
      [4, 0, 'g0,1.6,4,1.2 k1.5,4'],
      [12, 4, 'm5 m8 g3,0.6,5 l10'],
      [12, 3, 'G7 d3 l10'],
    ],
  },
  {
    theme: 0, par: 60,
    segments: [
      [11, 3, '@2 d5 g5,0.6,4 l8'],
      [10, 5, 'h3,3.6,3 b6,0,2,1 g5.5,1.8,3'],
      // The way on leads down: through the crates in the shaft and along the tunnel.
      [2, 1, 'b0,0,2,4'],
      [10, 1, 'B0,2.6,8,5.4 g1,0.6,7 l4'],
      [9, 3, 'C2 m5 g3,0.6,4'],
      [9, 5, 'h4,3.6,4 s6 g2,0.6,2'],
      [3, 0, 'g0,1.6,3,0.8'],
      [14, 5, 'B3,0,1,1 b4,0,1,2 b5,0,1,3 k5,3.8 s9 s11 g8,2.8,4 l1'],
      [2, 1, 'b0,0,2,4 k0.5,0.8'],
      [9, 1, 'B0,2.6,7,5.4 m5 g1,0.6,5'],
      [8, 3, 'b3,0,2,2 k3.5,4.4 H6,0.7'],
      [4, 0, 'g0,1.6,4,1'],
      [13, 4, 'm3 s6 m9 b11,0,1,1 l5'],
      [12, 3, 'G7 d3 l10'],
    ],
  },
  {
    theme: 0, par: 60,
    segments: [
      [13, 3, '@2 h6,3.6,5 j10 g10,2,3,0 l4'],
      [10, 7, 'g1,0.6,4 m6 d3'],
      [6, 3, 'j1.5 g2,4.5,4,0.6'],
      [9, 7, 'm4 l7 g2,0.6,3'],
      [4, 0, 'g0,1.6,4,1'],
      [10, 5, 'C2 h5,3.6,6 j7 k7,7.4 g3.5,0.6,2'],
      [9, 9, 'm4 g2,0.6,5 d7'],
      [7, 4, 't1,0,2 j5.5 g5,2,1'],
      [10, 8, 's4 s7 H9,0.7 l2'],
      [3, 0, ''],
      [8, 5, 'b1,0,2,2 k1.5,3.4 j6'],
      [8, 9, 'm3 m5 g1,0.6,6'],
      [5, 0, 'g0,1.6,5,1.2'],
      [8, 7, 'j5 k5,8 g1,0.6,3'],
      [12, 4, 'G7 d3 l10'],
    ],
  },
  {
    theme: 1, par: 65,
    segments: [
      [10, 3, '@2 g5,0.6,4 l7'],
      [12, 4, 'v2,0,8,1 g3,0.6,5 m10'],
      [4, 0, 'g0,1.6,4,1'],
      [14, 4, 'v2,0,9,-1 t6,0,1 g4,0.6,2 g8,0.6,3 l12'],
      [12, 3, 'o11,3.2,2.4 b4,0,1,1 g6,0.6,4'],
      [6, 0, 'x2.5,0,1.6 g0,2,6,0.8'],
      [9, 4, 'C2 =5,2.4,3 k6,3.2 m6'],
      [14, 6, 'v1,0,11,-1 o13,3.4,2.2 g2,0.6,4 =5,2.4,3 k6,4.8'],
      [6, 0, 'y1.6,-1,1.6 y4.2,0.4,1.6 g0,2.6,6,0.4'],
      [13, 6, 'v1,0,10,1 t5,0,1 t9,0,1 g6,0.6,2 s11'],
      [5, 0, 'g0,1.6,5,1.2'],
      [11, 5, 'b3,0,2,2 m7 m9 H4,2.8 l1'],
      [2, 1, 'b0,0,2,4 k0.5,0.8'],
      [8, 1, 'B0,2.6,6,5.4 v0,0,6,1 g1,0.6,4'],
      [12, 3, 'G7 d3 l10'],
    ],
  },
  {
    theme: 1, par: 60,
    segments: [
      [11, 4, '@2 h7,3.6,7 g4,0.6,3 l5'],
      [8, 0, 'p2,0.6,0 p5,1,0 g0,2,8,1'],
      [9, 5, 'm5 g2,0.6,4 d7'],
      [9, 0, 'p1.6,0.8,0.8 p4.4,1.4,0.8 p7.2,0.8,0.8 g0,2.6,9,0.6'],
      [10, 5, 'C2 s6 o9,3.4,2.8 g3,0.6,3'],
      [6, 0, 'p2.6,0.6,1.4 k2.6,3.8'],
      [8, 4, 'j5 g5,2,3,0'],
      [7, 8, 'm3 g1,0.6,5'],
      [10, 0, 'p2,0,1 x5,-1.5,1.4 p8,-0.6,1 g0,1,10,0.6 k8,3'],
      [11, 5, 'b2,0,2,2 s6 H3,2.8 m9 l5'],
      [9, 0, 'p2,1.2,0 p4.6,2.2,0 p7,1.4,0 k4.6,5.2 g0,3,9,1.2'],
      [13, 5, 'G8 d3 l11'],
    ],
  },
  {
    theme: 0, par: 45,
    segments: [
      [12, 3, '@3 l5 g7,0.6,4'],
      [12, 3, 'V1 b6,0,1,1 g3,0.6,3 g8,0.6,3'],
      [6, 4, 'g1,0.6,4'],
      [3, 0, 'g0,1.6,3,0.8'],
      [14, 4, 'm4 b8,0,1,2 k8,3.6 g10,0.6,3 l2'],
      [8, 3, 'g1,0.6,5'],
      [4, 0, 'g0,1.6,4,1'],
      [14, 4, 'C2 t6,0,1 m10 g5,2.2,3,0.6'],
      [8, 6, 'g1,0.6,5 =3,2.4,3 k4,3.2'],
      [5, 0, 'g0,1.6,5,1.2'],
      [14, 5, 'b4,0,1,1 m7 b10,0,1,2 g11,0.6,2 l1'],
      [3, 0, ''],
      [12, 4, 'j9 g2,0.6,4 g9,2.4,2'],
      [9, 8, 'g1,0.6,6 k7,2.6'],
      [4, 0, 'g0,1.6,4,1'],
      [10, 7, 'm5 E8 l7'],
      [13, 4, 'G8 d4 l11 H2,0.7'],
    ],
  },
  {
    theme: 2, par: 85,
    segments: [
      [11, 3, '@2 g5,0.6,4 l8'],
      [8, 5, 'm4 b6,0,1,1 g1,0.6,3'],
      [6, 0, 'x2.6,0.6,1.5 g0,2.4,6,0.8'],
      [10, 6, 's5 s7 g3,2.4,4,0.4 j9'],
      [9, 10, 'm3 v4,0,4,-1 g1,0.6,5'],
      [8, 0, 'p2,0.4,0.6 p5.4,0.8,0.6 k5.4,3.6 g0,2,8,1'],
      [12, 9, 'C2 o11,3.4,2.4 b5,0,1,2 g6,0.6,3'],
      [2, 3, 'b0,0,2,6'],
      [9, 3, 'B0,2.6,8,3.4 v1,0,7,-1 g1,0.6,6 k7,1.6'],
      [8, 5, 'm3 H5,0.7 j6.4 h2,3.8,6'],
      [9, 11, 's4 g1,0.6,6'],
      [6, 0, 'y1.6,-1,1.8 y4.4,0.4,1.8 g0,2.4,6,0.4'],
      [12, 10, 'C2 t5,0,2 t8.5,0,2 p7,3.2,1.5 g5,2.6,4 l10'],
      [9, 0, 'p1.6,0.8,0.8 p4.4,1.6,0.8 p7.2,1,0.8 k4.4,4.6 g0,2.4,9,1.2'],
      [10, 11, 'm3 s6 m8 g2,0.6,5'],
      [15, 9, 'G9 d3 l12'],
    ],
  },
];

interface Thing { kind: string; x: number; y: number; extra: number; more: number }
interface Block { x: number; w: number; top: number }

/** Turn a level into world pixels. It starts at x = 0 and y = 0 is its lowest line. */
function layout(level: Level): { blocks: Block[]; things: Thing[]; width: number } {
  const blocks: Block[] = [], things: Thing[] = [];
  let col = 0, base = 3;
  for (const [w, g, text] of level.segments) {
    if (g > 0) {
      base = g;
      const last = blocks[blocks.length - 1];
      // Neighbouring segments of one height become one block, so there is no seam to trip on.
      if (last && last.top === g * T && last.x + last.w === col * T) last.w += w * T;
      else blocks.push({ x: col * T, w: w * T, top: g * T });
    }
    for (const word of text.split(' ')) {
      const m = /^([^\d.,-])(-?[\d.]+)(?:,(-?[\d.]+))?(?:,(-?[\d.]+))?(?:,(-?[\d.]+))?$/.exec(word);
      if (m) things.push({ kind: m[1], x: (col + Number(m[2]) + 0.5) * T, y: (base + Number(m[3] ?? 0)) * T, extra: Number(m[4] ?? 0), more: Number(m[5] ?? 0) });
    }
    col += w;
  }
  return { blocks, things, width: col * T };
}

// ───────── Helpers ─────────

const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
const approach = (v: number, to: number, step: number): number => (v < to ? Math.min(to, v + step) : Math.max(to, v - step));
/** Frame-rate independent smoothing factor. */
const ease = (rate: number, dt: number): number => 1 - Math.exp(-rate * dt);
const rect = (width: number, height: number, color: string, radius = 0): ShapeDef => ({ kind: 'rect', width, height, color, radius });
const circle = (radius: number, color: string): ShapeDef => ({ kind: 'circle', radius, color });

function put(ctx: Ctx, x: number, y: number, layer: number, shape: ShapeDef, angle = 0, tags: string[] = []): Actor {
  const a = ctx.world.spawn({ x, y, shape, layer, tags });
  if (angle) a.angle = angle;
  return a;
}

/** Every text has a dark rim and a small shadow, so it reads well on every wall. */
function inked(size: number): Pick<TextDef, 'outline' | 'shadow' | 'font'> {
  return { font: 'sign', outline: { color: '#16264f', width: Math.max(2, Math.round(size * 0.11)) }, shadow: { color: '#070d2280', dy: -Math.max(1, Math.round(size * 0.07)) } };
}

function label(ctx: Ctx, x: number, y: number, text: string, size: number, color: string, layer = 60, more: Partial<TextDef> = {}): Actor {
  return ctx.world.spawn({ x, y, text: { text, size, color, align: 'center', ...inked(size), ...more }, layer });
}

/** Printed tin, like old wind-up toys: glossy blue, red and yellow with white rims. */
const RIM = { color: '#fff6dc', width: 3 };
const TIN_FACES: Record<string, Face> = {
  panel: { color: '#4270bf', color2: '#253f80', radius: 26, border: { color: '#fff6dc', width: 5 }, edge: 8, edgeColor: '#142650', gloss: 0.12, shadow: { color: '#050a1e80', dy: 8, blur: 16 } },
  main: { color: '#ff7f68', color2: '#dd3b45', radius: 22, edge: 7, edgeColor: '#8c1c30', gloss: 0.4, border: RIM, shadow: { color: '#050a1e70', dy: 5, blur: 9 } },
  side: { color: '#5f97e8', color2: '#3565bd', radius: 22, edge: 7, edgeColor: '#1d3b7a', gloss: 0.35, border: RIM, shadow: { color: '#050a1e70', dy: 5, blur: 9 } },
  plate: { edge: 0, color: '#3d66b0', color2: '#233c78', radius: 22, gloss: 0.25, border: { color: '#fff6dc', width: 2 }, shadow: { color: '#050a1e60', dy: 3, blur: 6 } },
  round: { edge: 0, color: '#ff7f68', color2: '#dd3b45', radius: 26, gloss: 0.4, border: { color: '#fff6dc', width: 2 }, shadow: { color: '#050a1e60', dy: 3, blur: 6 } },
  inset: { edge: 0, color: '#16285a', color2: '#1f3670', radius: 15, highlight: 0, gloss: 0, border: { color: '#0f1d44', width: 2 }, shadow: { color: '#00000000' } },
  /** A paper price tag for the hints. */
  sign: { color: '#fff3d0', color2: '#f4d99a', radius: 12, edge: 4, edgeColor: '#b98a4a', gloss: 0, border: { color: '#a8703a', width: 2 }, shadow: { color: '#050a1e60', dy: 4, blur: 8 } },
  choice: { edge: 0, color: '#ffe06640', color2: '#ffe06640', radius: 28, border: { color: '#ffe066', width: 4 }, shadow: { color: '#ffe066b0', dy: 0, blur: 12 } },
};
const TIN: SkinStyle = {
  font: 'sign',
  panels: TIN_FACES, panel: TIN_FACES.panel,
  button: { ...TIN_FACES.side, text: { size: 25, color: '#fffdf2', ...inked(25) } },
  buttons: { primary: { ...TIN_FACES.main } },
  controls: {
    button: { text: { size: 20, ...inked(20) } },
    buttons: {
      pound: { label: { ja: 'ドスン', en: 'Pound', zh: '重踏' } },
      jump: { label: { ja: 'ジャンプ', en: 'Jump', zh: '跳跃' } },
    },
  },
  dialog: { title: { size: 38, color: '#ffe066', ...inked(38) }, text: { size: 20, color: '#e4edff', ...inked(20) } },
};

/** One piece of the tin set at a place. */
function tin(ctx: Ctx, style: string, x: number, y: number, width: number, height: number, layer: number): Actor {
  return skin(ctx, TIN).panel({ x, y, width, height, style, layer });
}

// ───────── Pictures ─────────
//
// Everything has a look made of shapes. Naming a picture in READY switches that one thing to
// its file in assets/; the others keep their shapes. art.md lists size and content of each file.

const READY = [
  'chick_body', 'chick_foot', 'chick_wing', 'chick_key', 'mouse_body', 'beetle_body', 'marble', 'plane', 'crate', 'jack_shut', 'jack_open',
  'clock_off', 'clock_on', 'music_box', 'sweeper', 'gear', 'key', 'heart', 'lamp', 'wall1', 'wall2', 'wall3', 'far1', 'far2', 'far3',
  'near1', 'near2', 'near3', 'soil1', 'soil2', 'soil3', 'block',
];

/** Display size of every picture. The files may be larger, for sharp screens. */
const SIZE: Record<string, [number, number]> = {
  chick_body: [48, 50], chick_foot: [18, 16], chick_wing: [22, 15], chick_key: [28, 42], mouse_body: [68, 34], beetle_body: [58, 42],
  marble: [40, 40], plane: [96, 40], crate: [48, 48], jack_shut: [58, 40], jack_open: [64, 104],
  clock_off: [60, 76], clock_on: [60, 76], music_box: [220, 100], sweeper: [300, 400], gear: [30, 30], key: [44, 44], heart: [40, 40], lamp: [120, 170],
  wall1: [1000, 580], wall2: [1000, 580], wall3: [1000, 580], far1: [1259, 366], far2: [1766, 461], far3: [1349, 443], near1: [1519, 324], near2: [1707, 253], near3: [1569, 291],
  soil1: [48, 170], soil2: [48, 170], soil3: [48, 170], block: [192, 96],
};

const IMAGES: Record<string, string> = Object.fromEntries(Object.keys(SIZE).filter((n) => READY.includes(n) && !n.startsWith('soil')).map((n) => [n, n + '.png']));

/** Ground: 16 columns in five rows: middle, left ends, right ends. cut-ground.py makes them from ground1.png, one colour for each level. */
const SHEETS: Record<string, SheetDef> = Object.fromEntries(['soil1', 'soil2', 'soil3'].filter((n) => READY.includes(n)).map((n) => [n, {
  file: n + '.png', frameWidth: SIZE[n][0] * 2, frameHeight: SIZE[n][1] * 2,
  anims: Object.fromEntries(Array.from({ length: 80 }, (_, i) => ['g' + i, { frames: [i], fps: 1 }])),
}]));
/** The surface lies this far under the upper edge of a ground tile. */
const TILE_ABOVE = 20;
/** The flat colours in which the ground tiles of the levels end. */
const SOIL_END = ['#532818', '#343b46', '#41213d'];

/** One column of ground, 48 wide, with its surface at `top`. `end`: 1 the left end of a piece, 2 the right end. */
function groundTile(ctx: Ctx, theme: number, x: number, top: number, column: number, end = 0): Actor {
  const name = 'soil' + (theme + 1), [width, height] = SIZE[name];
  const a = ctx.world.spawn({ x, y: top + TILE_ABOVE - height / 2, layer: 1, size: { width, height }, sheet: { name } });
  a.play('g' + ((end && end * 2 - 1 + (Math.abs(column) % 2)) * 16 + (((column % 16) + 16) % 16)));
  return a;
}

/** Ground across the whole screen, for the title and the result. */
function groundFloor(ctx: Ctx, theme: number): void {
  if (SHEETS['soil' + (theme + 1)]) for (let i = -10; i <= 10; i++) groundTile(ctx, theme, i * T, -212, i);
  else {
    put(ctx, 0, -245, 0, rect(W + 20, 60, THEMES[theme].soil));
    put(ctx, 0, -218, 1, rect(W + 20, 12, THEMES[theme].top));
  }
}

/** A picture at its display size. */
function picture(ctx: Ctx, name: string, x: number, y: number, layer: number, tags: string[] = []): Actor {
  const [width, height] = SIZE[name];
  return ctx.world.spawn({ x, y, layer, tags, size: { width, height }, image: name });
}

/** One piece of a look: offset from the thing's origin (feet or centre), shape or name of a picture, angle and a role for motion. */
type Piece = [number, number, ShapeDef | string, number?, string?];
/** Where a piece goes for a moment: shift, turn, and height for pieces that turn away from the viewer. */
type Move = [number, number, number, number?];

/**
 * Something drawn as a set of pieces or, once its own picture exists, as that picture. The toys that walk are
 * always put together from pieces, so their bodies stay the same picture and cannot tremble.
 */
class Look {
  readonly parts: { a: Actor; ox: number; oy: number; rot: number; role: string; flip: boolean; size: number }[] = [];
  readonly drawn: boolean;
  /** `foot` tells that the origin is at the feet, so a picture is lifted by half its height. */
  constructor(ctx: Ctx, name: string, layer: number, pieces: Piece[], foot: boolean, tags: string[] = []) {
    this.drawn = Boolean(IMAGES[name]);
    if (this.drawn) {
      const a = picture(ctx, name, 0, 0, layer, tags);
      this.parts.push({ a, ox: 0, oy: foot ? a.height / 2 : 0, rot: 0, role: 'picture', flip: true, size: 1 });
    } else pieces.forEach(([ox, oy, shape, rot = 0, role = ''], i) => {
      const flip = typeof shape === 'string', at = layer + i * 0.001, own = i ? [] : tags;
      this.parts.push({ a: flip ? picture(ctx, shape, 0, 0, at, own) : put(ctx, 0, 0, at, shape, rot, own), ox, oy, rot, role, flip, size: role === 'smallkey' ? 0.55 : 1 });
    });
  }
  /** Put the whole thing somewhere; `move` may shift single pieces by their role. */
  place(x: number, y: number, face = 1, angle = 0, sx = 1, sy = 1, move?: (role: string) => Move | null): void {
    const c = Math.cos((angle * Math.PI) / 180), s = Math.sin((angle * Math.PI) / 180);
    for (const p of this.parts) {
      const m = p.role && move ? move(p.role) : null;
      const ox = (p.ox + (m ? m[0] : 0)) * sx, oy = (p.oy + (m ? m[1] : 0)) * sy;
      p.a.x = x + face * (ox * c - oy * s);
      p.a.y = y + ox * s + oy * c;
      p.a.angle = face * (p.rot + (m ? m[2] : 0) + angle);
      p.a.scaleX = sx * p.size * (p.flip ? face : 1);
      p.a.scaleY = sy * p.size * (m?.[3] ?? 1);
    }
  }
  set alpha(v: number) { for (const p of this.parts) p.a.alpha = v; }
  set visible(v: boolean) { for (const p of this.parts) p.a.visible = v; }
  kill(): void { for (const p of this.parts) p.a.kill(); }
}


/** Load every sound early, silently, so the first jump is not late. */
function warmSounds(ctx: Ctx): void {
  for (const name of Object.keys(SOUNDS)) ctx.audio.play(name, { volume: 0 });
}

const SAVE = 'progress';
interface Progress { cleared: number; best: number[]; keys: boolean[][] }

function loadProgress(ctx: Ctx): Progress {
  const p = ctx.save.get<Progress | null>(SAVE, null);
  if (p && Array.isArray(p.best) && Array.isArray(p.keys)) return p;
  return { cleared: 0, best: LEVELS.map(() => 0), keys: LEVELS.map(() => [false, false, false]) };
}

// ───────── Effects ─────────

/** The effects of this game, on top of the engine's ready-made ones. */
const EFFECT = {
  /** A crate breaking: planks and splinters. */
  crate: [
    { look: 'shard', count: [9, 12], life: [0.5, 0.9], speed: [160, 420], angle: 90, spread: 240, gravity: 1200, size: [26, 16], color: ['#c98a4b', '#e6b271', '#8a5a2e'], pickColor: true, alpha: [1, 1, 0], spin: [200, 700] },
    { look: 'smoke', count: [4, 5], life: [0.4, 0.7], speed: [30, 110], drag: 3, area: 14, size: [26, 62], color: '#e8d3b0', alpha: [0.5, 0.3, 0], spin: [10, 50] },
  ],
  /** A wind-up toy falling apart: screws, springs and a flash. */
  toy: [
    { look: 'soft', count: 1, life: 0.16, size: [46, 84], color: '#ffffff', alpha: [0.9, 0], glow: true },
    { look: 'star', count: [5, 7], life: [0.35, 0.6], speed: [120, 280], drag: 2.5, size: [24, 0], color: ['#ffffff', '#ffe066'], spin: [60, 200], glow: true },
    { look: 'shard', count: [5, 7], life: [0.5, 0.8], speed: [140, 340], angle: 90, spread: 200, gravity: 1100, size: [13, 10], color: ['#d5dde4', '#8f9ba8', '#e7b04b'], pickColor: true, alpha: [1, 1, 0], spin: [200, 700] },
  ],
  /** A gear picked up: a small blink that does not cover the chick. */
  glint: [
    { look: 'soft', count: 1, life: 0.25, size: [24, 62], color: '#ffe066', alpha: [0.5, 0], glow: true },
    { look: 'star', count: [3, 5], life: [0.3, 0.55], speed: [50, 150], drag: 3, gravity: -80, size: [17, 0], color: ['#ffffff', '#ffe066'], spin: [40, 140], glow: true },
  ],
  puff: { look: 'smoke', count: [4, 6], life: [0.3, 0.5], speed: [30, 130], drag: 3, size: [16, 40], color: '#ffffff', alpha: [0.5, 0.3, 0], spin: [10, 50] },
  /** The floor shaken by a pound: dust to both sides. */
  thud: { look: 'smoke', count: [8, 10], life: [0.4, 0.7], speed: [90, 260], angle: 90, spread: 176, drag: 3.5, area: 14, size: [24, 60], color: '#e8dcc4', alpha: [0.6, 0.35, 0], spin: [10, 50] },
  /** Dust under quick little feet, and behind a marble. */
  patter: { look: 'smoke', count: 1, life: [0.3, 0.5], speed: [15, 45], angle: 90, spread: 80, drag: 2, area: 4, size: [9, 24], color: '#efe3c8', alpha: [0.4, 0.22, 0], spin: [10, 40] },
  /** A toy lamp coming on. */
  shine: [
    { look: 'soft', count: 1, life: 0.6, size: [40, 170], color: '#ffe9a8', alpha: [0.55, 0], glow: true },
    { look: 'star', count: [5, 7], life: [0.5, 0.9], speed: [40, 130], drag: 2.5, gravity: 40, size: [16, 0], color: ['#ffffff', '#ffe066'], spin: [30, 120], glow: true },
  ],
  feather: { look: 'leaf', count: 1, life: [0.4, 0.7], speed: [20, 70], angle: 270, spread: 100, drag: 1, size: [11, 8], color: ['#fff0a0', '#ffd84a'], pickColor: true, alpha: [0.9, 0.7, 0], spin: [60, 200] },
  cloud: { look: 'smoke', count: [12, 14], life: [0.8, 1.3], speed: [20, 110], drag: 1, area: 150, size: [50, 130], color: '#cbbfa8', alpha: [0, 0.5, 0.3, 0], spin: [10, 40] },
  sucked: { look: 'smoke', count: 1, life: [0.3, 0.45], speed: [300, 460], angle: 180, spread: 14, area: 30, size: [12, 26], color: '#d9cdb6', alpha: [0, 0.5, 0] },
} satisfies Record<string, ParticleDef | ParticleDef[]>;

// ───────── The chick ─────────

interface ChickPose { x: number; foot: number; face: number; vx: number; vy: number; grounded: boolean; glide: boolean; pound: boolean; hurt: boolean; asleep?: boolean }

class Chick {
  private body: Look;
  private t = 0;
  private run = 0;
  private turn = 0;
  private spin = 0;
  private rest = 0;
  sx = 1;
  sy = 1;

  constructor(ctx: Ctx) {
    this.body = new Look(ctx, 'chick', 10, IMAGES.chick_body ? [
      [-26, 25, 'chick_key', 0, 'key'], [-5, 8, 'chick_foot', 0, 'legB'], [9, 8, 'chick_foot', 0, 'legA'], [3, 32, 'chick_body', 0, 'body'], [-4, 28, 'chick_wing', 0, 'wing'],
    ] : [
      // The key in its back turns while it moves; its two loops swap places to look like a rotation.
      [-22, 25, rect(18, 6, PAL.steelLight, 2), 0, 'body'], [-33, 34, circle(9, PAL.key), 0, 'keyA'], [-33, 16, circle(9, PAL.keyDark), 0, 'keyB'],
      [-33, 34, circle(4, PAL.steelLight), 0, 'keyA'], [-33, 16, circle(4, PAL.steelLight), 0, 'keyB'],
      [-7, 4, rect(16, 7, PAL.beak, 3), 0, 'legB'], [-9, 9, rect(5, 10, PAL.beak, 2), 0, 'legB'],
      [8, 4, rect(16, 7, PAL.beak, 3), 0, 'legA'], [6, 9, rect(5, 10, PAL.beak, 2), 0, 'legA'],
      [-17, 31, rect(14, 9, PAL.chickDark, 4), 30, 'body'],
      [0, 27, circle(20, PAL.chick), 0, 'body'], [2, 21, rect(27, 15, PAL.chickLight, 7), 0, 'body'],
      [0, 27, rect(3, 37, PAL.chickDark, 1), 0, 'body'], [0, 38, circle(2, PAL.brassDark), 0, 'body'], [0, 16, circle(2, PAL.brassDark), 0, 'body'],
      [-3, 28, rect(20, 13, PAL.chickDark, 6), 12, 'wing'],
      [18, 36, rect(15, 8, PAL.beak, 3), 0, 'body'], [18, 32, rect(11, 5, '#e06f28', 2), 0, 'body'],
      [9, 40, circle(5, PAL.white), 0, 'body'], [10.5, 40, circle(3, PAL.ink), 0, 'body'],
      [-2, 50, rect(5, 10, PAL.chickDark, 2), -18, 'body'], [3, 51, rect(5, 11, PAL.chick, 2), 8, 'body'],
    ], true, []);
  }

  set alpha(v: number) { this.body.alpha = v; }

  /** A quick full turn, for pounds and cheers. */
  flip(): void { this.spin = 360; }

  step(p: ChickPose, dt: number): void {
    this.t += dt;
    const speed = Math.min(1, Math.abs(p.vx) / RUN);
    this.run += dt * speed * 19;
    this.turn += dt * (p.asleep ? 0 : p.glide ? 26 : 3 + speed * 9);
    this.spin = approach(this.spin, 0, 1500 * dt);
    this.sx += (1 - this.sx) * ease(13, dt);
    this.sy += (1 - this.sy) * ease(13, dt);
    const bob = p.grounded ? (speed > 0.1 ? Math.sin(this.run) ** 2 * 1.4 : Math.sin(this.t * 3) * 0.8) : 0;
    // Left alone it looks at the floor now and then and pecks twice.
    this.rest = p.grounded && speed <= 0.1 && !p.asleep ? this.rest + dt : 0;
    const beat = this.rest % 3.6, peck = beat > 2.4 && beat < 3.4 ? Math.sin(((beat - 2.4) / 0.5) * Math.PI) ** 2 : 0, flap = Math.sin(this.run) * speed;
    const tilt = p.hurt ? 16 : p.asleep ? -8 : p.pound ? -this.spin : p.grounded ? -speed * 6 - peck * 20 + flap * 2.5 : clamp(p.vy * 0.02, -10, 10);
    this.body.place(p.x, p.foot, p.face, tilt, this.sx, this.sy, (role) => {
      const c = Math.cos(this.turn);
      if (role === 'key') return [0, bob, 0, Math.sign(c) * Math.max(0.12, Math.abs(c))];
      if (role === 'keyA') return [0, (c - 1) * 9 + bob, 0];
      if (role === 'keyB') return [0, (1 - c) * 9 + bob, 0];
      if (role === 'wing') return p.glide ? [-3, 8 + Math.sin(this.t * 48) * 6, 40 + Math.sin(this.t * 48) * 45] : !p.grounded ? [-2, 5, p.vy > 0 ? -20 : 45] : [0, bob + peck * 3, flap * 16 - peck * 14];
      if (role === 'legA' || role === 'legB') {
        const phase = this.run + (role === 'legA' ? 0 : Math.PI);
        if (!p.grounded) return role === 'legA' ? [2, 3, 20] : [-3, 2, -24];
        return speed > 0.1 ? [Math.sin(phase) * 9, Math.max(0, Math.cos(phase)) * 7, Math.sin(phase) * 24] : null;
      }
      return [0, bob, 0];
    });
  }
}

// ───────── Backdrop ─────────

/** Wall, shelves and toys behind a level. Returns the function that moves it with the camera. */
function backdrop(ctx: Ctx, theme: number): (dt: number) => void {
  const th = THEMES[theme], r = ctx.random, n = theme + 1;
  const fixed: { a: Actor; x: number; y: number }[] = [];
  const far: { a: Actor; x: number; y: number; k: number; span: number; spin: number }[] = [];
  const motes: { a: Actor; x: number; y: number; v: number; p: number }[] = [];
  const pin = (x: number, y: number, layer: number, shape: ShapeDef, angle = 0): void => { fixed.push({ a: put(ctx, x, y, layer, shape, angle), x, y }); };
  const drift = (x: number, y: number, layer: number, shape: ShapeDef, k: number, span: number, angle = 0, spin = 0): void => {
    far.push({ a: put(ctx, x, y, layer, shape, angle), x, y, k, span, spin });
  };
  const strip = (name: string, bottom: number, layer: number, k: number): boolean => {
    if (!IMAGES[name]) return false;
    // Two copies of a wide repeating picture take turns, so there is never a gap.
    for (const i of [0, 1]) {
      const y = bottom + SIZE[name][1] / 2, a = picture(ctx, name, 0, y, layer);
      far.push({ a, x: i * a.width, y, k, span: a.width * 2, spin: 0 });
    }
    return true;
  };

  if (IMAGES['wall' + n]) fixed.push({ a: picture(ctx, 'wall' + n, 0, 0, -100), x: 0, y: 0 });
  else th.wall.forEach((c, i) => { const top = H / 2 + 20 - i * 105, h = top + H / 2 + 20; pin(0, top - h / 2, -100 + i, rect(W + 40, h, c)); });

  if (!strip('far' + n, -250, -90, 0.15)) {
    if (theme === 0) for (let i = 0; i < 4; i++) {
      // Shelves with toys, and a lamp in every second bay.
      const x = i * 420;
      drift(x, -20, -88, rect(16, 600, th.far), 0.16, 1680);
      for (const y of [120, -70]) drift(x + 210, y, -88, rect(420, 14, th.far, 3), 0.16, 1680);
      drift(x + 90, 158, -87.9, circle(32, th.far), 0.16, 1680);
      drift(x + 90, 197, -87.9, circle(20, th.far), 0.16, 1680);
      drift(x + 200, 152, -87.9, rect(70, 50, th.far, 8), 0.16, 1680);
      drift(x + 200, 188, -87.9, rect(44, 30, th.far, 4), 0.16, 1680, 14);
      drift(x + 320, 165, -87.9, rect(34, 80, th.far, 14), 0.16, 1680);
      drift(x + 110, -40, -87.9, rect(110, 46, th.far, 6), 0.16, 1680);
      drift(x + 300, -30, -87.9, circle(34, th.far), 0.16, 1680);
      if (i % 2) { drift(x + 210, 230, -87.8, rect(5, 90, th.near), 0.16, 1680); drift(x + 210, 182, -87.7, circle(92, th.farLit + '1c'), 0.16, 1680); drift(x + 210, 182, -87.6, circle(50, th.farLit + '30'), 0.16, 1680); drift(x + 210, 188, -87.5, rect(62, 26, th.farLit, 12), 0.16, 1680); }
    }
    if (theme === 1) for (let i = 0; i < 4; i++) {
      // Slow gear wheels and warm windows.
      const x = i * 420;
      drift(x + 100, 60, -88, circle(96, th.far), 0.16, 1680);
      for (let q = 0; q < 4; q++) drift(x + 100, 60, -88.1, rect(228, 26, th.far, 4), 0.16, 1680, q * 45, 9);
      drift(x + 100, 60, -87.9, circle(40, th.wall[1]), 0.16, 1680);
      drift(x + 300, -50, -88, circle(62, th.far), 0.16, 1680);
      for (let q = 0; q < 4; q++) drift(x + 300, -50, -88.1, rect(154, 20, th.far, 4), 0.16, 1680, q * 45, -14);
      drift(x + 300, 170, -88, rect(90, 70, th.far, 8), 0.16, 1680);
      drift(x + 300, 170, -87.9, rect(68, 48, th.farLit + '90', 5), 0.16, 1680);
    }
    if (theme === 2) {
      drift(270, 150, -91, circle(100, th.farLit + '22'), 0, 1300);
      drift(270, 150, -90.9, circle(62, th.farLit), 0, 1300);
      for (let i = 0; i < 26; i++) drift(r.range(0, 1300), r.range(-40, 262), -92, circle(r.range(1.2, 2.6), '#fff6d8'), 0.02, 1300);
      for (let i = 0; i < 6; i++) {
        const x = i * 270, h = 260 + ((i * 97) % 170);
        drift(x, h / 2 - 300, -88, rect(110, h, th.far, 6), 0.16, 1620);
        drift(x, h - 300, -87.9, rect(82, 82, th.far, 4), 0.16, 1620, 45);
        drift(x, h - 350, -87.8, rect(20, 32, th.farLit + 'a0', 9), 0.16, 1620);
      }
    }
  }
  if (!strip('near' + n, -320, -70, 0.45)) for (let i = 0; i < 7; i++) {
    // Building blocks and balls close by.
    const x = i * 240;
    drift(x, -250, -70, rect(118, 160, th.near, 8), 0.45, 1680);
    drift(x + 8, -140, -70, rect(74, 74, th.near, 8), 0.45, 1680, (i % 3) * 9 - 9);
    drift(x + 122, -230, -69.9, circle(52, th.near), 0.45, 1680);
    if (i % 2) drift(x, -92, -69.9, rect(66, 66, th.near, 3), 0.45, 1680, 45);
  }
  for (let i = 0; i < 12; i++) motes.push({ a: put(ctx, 0, 0, -60, circle(r.range(1.4, 3), '#ffe9b8')), x: r.range(0, W), y: r.range(0, H), v: r.range(-14, 10), p: r.range(0, 6) });

  let t = 0;
  return (dt) => {
    t += dt;
    const cx = ctx.camera.x, cy = ctx.camera.y;
    for (const f of fixed) { f.a.x = cx + f.x; f.a.y = cy + f.y; }
    for (const f of far) {
      // Wrap each piece around the screen, so a short set of shapes covers any level length.
      const x = (((f.x - cx * f.k) % f.span) + f.span) % f.span - f.span / 2;
      f.a.visible = Math.abs(x) < W / 2 + (f.span > 2000 ? f.span : 240);
      f.a.x = cx + x;
      f.a.y = cy + f.y - Math.max(0, cy - H / 2) * f.k * 0.35;
      if (f.spin) f.a.angle += f.spin * dt;
    }
    for (const m of motes) {
      m.y = (m.y + m.v * dt + H) % H;
      m.a.x = cx - W / 2 + (((m.x + Math.sin(t * 0.6 + m.p) * 30 - cx * 0.4) % W) + W) % W;
      m.a.y = cy - H / 2 + m.y;
      m.a.alpha = 0.35 + 0.3 * Math.sin(t * 1.7 + m.p);
    }
  };
}

// ───────── Menus ─────────

interface MenuItem { x: number; y: number; w: number; h: number; text: string; primary?: boolean; enabled?: boolean; onPick: () => void }

/** Buttons that work by touch, by mouse and by keyboard (left / right plus jump or pound). */
class Menu {
  private items: { def: MenuItem; back: Actor; ring: Actor }[];
  /** Direction held last frame; null until the first frame, so a key held from the level does not move the choice. */
  private held: number | null = null;
  private age = 0;
  private done = false;

  constructor(private ctx: Ctx, defs: MenuItem[], private index = 0) {
    this.items = defs.map((def, i) => {
      const on = def.enabled !== false;
      const ring = tin(ctx, 'choice', def.x, def.y, def.w + 12, def.h + 12, 50);
      const back = tin(ctx, def.primary ? 'main' : 'side', def.x, def.y, def.w, def.h, 51);
      if (def.text) label(ctx, def.x, def.y, def.text, 23, on ? PAL.text : PAL.dim, 52);
      if (!on) back.alpha = 0.5;
      back.onTap(() => { if (on) { this.index = i; this.pick(); } });
      return { def, back, ring };
    });
  }

  get current(): number { return this.index; }

  private pick(): void {
    const it = this.items[this.index];
    // The short wait keeps a jump pressed at the end of a level from choosing a button.
    if (this.done || this.age < 0.7) return;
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
    const x = this.ctx.input.stick('move').x, dir = x > 0.5 ? 1 : x < -0.5 ? -1 : 0;
    if (dir !== this.held) {
      const fresh = this.held !== null;
      this.held = dir;
      if (dir && fresh && !this.done) {
        let i = this.index + dir;
        while (this.items[i]?.def.enabled === false) i += dir;
        if (this.items[i]) { this.index = i; hear(this.ctx, 'land', { volume: 0.6 }); }
      }
    }
    this.items.forEach((it, i) => { it.ring.visible = i === this.index; it.ring.alpha = 0.75 + 0.25 * Math.sin(this.age * 6); });
    if (this.ctx.input.pressed('jump') || this.ctx.input.pressed('pound')) this.pick();
  }
}

// ───────── Scene data ─────────

interface PlayData { level: number; from?: number; score?: number; gears?: number; time?: number; keys?: boolean[] }
interface ResultData { won: boolean; level: number; score: number; gears: number; total: number; time: number; hearts: number; keys: boolean[]; from?: number; /** Gears taken before the checkpoint; the others come back on a continue. */ kept: number }

/** A winding key, lit or as an empty slot. */
function keyIcon(ctx: Ctx, x: number, y: number, layer: number, on: boolean, size = 1): Actor[] {
  if (IMAGES.key) { const a = picture(ctx, 'key', x, y, layer); a.scaleX = a.scaleY = size * 0.8; a.alpha = on ? 1 : 0.25; return [a]; }
  const c = on ? PAL.gold : PAL.heartOff, parts = [[-7, 4, circle(7.5 * size, c)], [7, 4, circle(7.5 * size, c)], [0, -6, rect(6 * size, 18 * size, c, 2)], [-7, 4, circle(3 * size, PAL.panel)], [7, 4, circle(3 * size, PAL.panel)]] as [number, number, ShapeDef][];
  return parts.map(([ox, oy, s], i) => { const a = put(ctx, x + ox * size, y + oy * size, layer + i * 0.01, s); a.state.ox = ox * size; a.state.oy = oy * size; return a; });
}

// ───────── Title ─────────

/** A line of help that names what the player has in the hands: keys, a gamepad or fingers; it changes with it at any time. */
function follow(ctx: Ctx, line: Actor, texts: Record<'keys' | 'pad' | 'touch', Record<Lang, string>>, lang: Lang): void {
  let is = '';
  ctx.world.spawn({ x: 0, y: 0, update() { const now = ctx.input.device; if (now !== is && line.alive) { is = now; line.setText(texts[now][lang]); } } });
}

function enterTitle(ctx: Ctx, raw?: unknown): void {
  const lang = langOf(ctx), progress = loadProgress(ctx), wall = backdrop(ctx, 0), chick = new Chick(ctx);
  warmSounds(ctx);
  ctx.audio.music('shelf', { volume: 0.48 });
  groundFloor(ctx, 0);
  const size = lang === 'en' ? 76 : 90;
  const title = label(ctx, 0, 180, TEXT.title[lang], size, PAL.gold, 60, {
    font: 'sign',
    gradient: ['#fff7c2', '#ffb42e'], outline: { color: '#b92a38', width: 10 }, shadow: { color: '#4e0f22', dy: -7, blur: 2 },
  });
  label(ctx, 0, 110, TEXT.tagline[lang], 22, PAL.text);
  follow(ctx, label(ctx, 0, -246, TEXT.keys[lang], 18, PAL.text), { keys: TEXT.keys, pad: TEXT.pad, touch: TEXT.touch }, lang);

  const asked = (raw as { level?: number } | undefined)?.level, x = (i: number): number => (i - (LEVELS.length - 1) / 2) * 130;
  const menu = new Menu(ctx, LEVELS.map((_, i) => ({
    x: x(i), y: 14, w: 114, h: 112, text: '', enabled: i <= progress.cleared,
    onPick: () => ctx.goto('play', { level: i } satisfies PlayData),
  })), clamp(asked ?? progress.cleared, 0, LEVELS.length - 1));
  LEVELS.forEach((_, i) => {
    const open = i <= progress.cleared;
    label(ctx, x(i), 34, String(i + 1), 42, open ? PAL.text : PAL.dim);
    tin(ctx, 'inset', x(i), -18, 98, 30, 52);
    [0, 1, 2].forEach((k) => keyIcon(ctx, x(i) + (k - 1) * 30, -18, 53, progress.keys[i][k], 0.78));
  });
  const name = label(ctx, 0, -74, '', 26, PAL.gold);

  // The chick patrols the shelf below the menu.
  const p: ChickPose = { x: -280, foot: -212, face: 1, vx: 0, vy: 0, grounded: true, glide: false, pound: false, hurt: false };
  let t = 0, next = 1, want = 1, shown = -1;
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      next -= dt;
      if (next <= 0) { next = ctx.random.range(0.8, 2.2); want = ctx.random.pick([-1, 0, 1]); if (p.grounded && ctx.random.chance(0.4)) { p.vy = 520; p.grounded = false; } }
      if (p.x > 380) want = -1;
      if (p.x < -380) want = 1;
      p.vx = approach(p.vx, want * 170, 900 * dt);
      if (want) p.face = want;
      p.x += p.vx * dt;
      if (!p.grounded) {
        p.vy -= 1500 * dt;
        p.foot += p.vy * dt;
        if (p.foot < -212) { p.foot = -212; p.grounded = true; p.vy = 0; chick.sx = 1.15; chick.sy = 0.85; }
      }
      chick.step(p, dt);
      title.y = 180 + Math.sin(t * 1.5) * 4;
      if (menu.current !== shown) {
        shown = menu.current;
        name.setText(`${LEVEL_NAMES[shown][lang]}    ${TEXT.best[lang]} ${progress.best[shown]}`);
      }
      wall(dt);
      menu.step(dt);
    },
  });
  wall(0);
}

// ───────── Result ─────────

function enterResult(ctx: Ctx, raw?: unknown): void {
  const r = raw as ResultData, lang = langOf(ctx), theme = LEVELS[r.level].theme, wall = backdrop(ctx, theme), sparks = fx(ctx, { layer: 24 }), chick = new Chick(ctx);
  const last = r.level === LEVELS.length - 1, progress = loadProgress(ctx);
  const bonus = r.won ? r.hearts * 200 + Math.max(0, Math.round((LEVELS[r.level].par - r.time) * 20)) : 0;
  const total = r.score + bonus, newBest = r.won && total > progress.best[r.level];
  if (r.won) {
    progress.cleared = Math.max(progress.cleared, r.level + 1);
    progress.best[r.level] = Math.max(progress.best[r.level], total);
    progress.keys[r.level] = progress.keys[r.level].map((had, i) => had || r.keys[i]);
    ctx.save.set(SAVE, progress);
  }
  ctx.platform.event(r.won ? 'level_end' : 'game_over', { level: r.level + 1, score: total, time: Math.round(r.time) });
  // The ranking counts the sum of the best result of every level.
  ctx.platform.rank.submit(Math.max(progress.best.reduce((a, b) => a + b, 0), total));
  if (r.won) ctx.audio.music(THEMES[theme].song, { volume: 0.42 });

  const th = THEMES[theme];
  groundFloor(ctx, theme);
  tin(ctx, 'panel', 0, 122, 636, 256, 49);
  const head = label(ctx, 0, 206, r.won ? TEXT.won[lang] : TEXT.lost[lang], 38, r.won ? PAL.gold : PAL.dim);
  head.scaleX = head.scaleY = 0.4;
  void head.tween({ scaleX: 1, scaleY: 1 }, 0.4, 'back');
  const count = label(ctx, 0, 150, '0', 54, PAL.text, 60, { font: 'num' });
  r.keys.forEach((on, i) => {
    keyIcon(ctx, (i - 1) * 58, 96, 53, false, 1.25);
    if (on) ctx.time.after(0.9 + i * 0.25, () => { for (const a of keyIcon(ctx, (i - 1) * 58, 96, 54, true, 1.25)) { const s = a.scaleX; a.scaleX = a.scaleY = s * 1.8; void a.tween({ scaleX: s, scaleY: s }, 0.2, 'in'); } hear(ctx, 'key', { volume: 0.5 }); });
  });
  label(ctx, 0, 54, `${TEXT.gears[lang]} ${r.gears} / ${r.total}    ${TEXT.time[lang]} ${Math.round(r.time)}${TEXT.sec[lang]}`, 19, PAL.dim);
  const note = !r.won ? TEXT.lostTip : last ? TEXT.ending : newBest ? TEXT.newBest : null;
  if (note) label(ctx, 0, 24, note[lang], 18, PAL.gold);

  let leaving = false;
  /** Leave through the platform's ad break: this is the natural pause of the game. */
  const leave = (scene: string, data: unknown): void => {
    if (leaving) return;
    leaving = true;
    void ctx.platform.ads.break().then(() => ctx.goto(scene, data));
  };
  const back: PlayData = { level: r.level, from: r.from, gears: r.kept, time: r.time, score: Math.floor(r.score / 2), keys: r.keys };
  const saved = !r.won && r.from !== undefined;
  const items: Pick<MenuItem, 'text' | 'primary' | 'onPick'>[] = [];
  if (r.won && !last) items.push({ text: TEXT.next[lang], primary: true, onPick: () => leave('play', { level: r.level + 1 }) });
  if (saved) items.push({ text: TEXT.goOn[lang], primary: true, onPick: () => leave('play', back) });
  items.push({ text: r.won ? TEXT.again[lang] : TEXT.restart[lang], primary: items.length === 0, onPick: () => leave('play', { level: r.level }) });
  if (saved && ctx.platform.ads.rewardReady) items.push({
    text: TEXT.revive[lang],
    onPick: () => { void ctx.platform.ads.reward().then((seen) => { if (seen) ctx.goto('play', { ...back, score: r.score }); else menu.again(); }); },
  });
  else items.push({ text: TEXT.rank[lang], onPick: () => { ctx.platform.rank.show(); menu.again(); } });
  items.push({ text: TEXT.toTitle[lang], onPick: () => leave('title', { level: r.level }) });
  const menu: Menu = new Menu(ctx, items.map((it, i) => ({ ...it, x: (i - (items.length - 1) / 2) * 186, y: -50, w: 170, h: 62 })));

  const p: ChickPose = { x: 0, foot: -212, face: 1, vx: 0, vy: 0, grounded: true, glide: false, pound: false, hurt: false, asleep: !r.won };
  let t = 0;
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      count.setText(String(Math.round(total * clamp((t - 0.2) / 0.9, 0, 1))));
      if (r.won) {
        if (ctx.random.chance(dt * 3)) sparks.burst('confetti', ctx.random.range(-440, 440), ctx.random.range(-60, 200), { amount: 0.5, scale: 0.8 });
        const beat = (t * 1.3) % 1;
        p.foot = -212 + (beat < 0.6 ? Math.sin((beat / 0.6) * Math.PI) * 46 : 0);
        p.grounded = beat >= 0.6;
        p.vy = beat < 0.3 ? 200 : -100;
        p.face = Math.floor(t * 0.65) % 2 ? -1 : 1;
      }
      chick.step(p, dt);
      wall(dt);
      menu.step(dt);
    },
  });
  wall(0);
}

// ───────── Play: things ─────────

/** Something to stand on: a solid box from `b` up to `y`, or a walkway that only holds from above. */
interface Top { l: number; r: number; y: number; b: number; solid: boolean; a: Actor; crate?: Look }
type FoeKind = 'mouse' | 'beetle' | 'marble';
interface Foe { kind: FoeKind; look: Look; x: number; y: number; vx: number; vy: number; t: number; flipped: number; dead: boolean; parts?: number }
interface Plane { x: number; y: number; reach: number; t: number; dip: number; scored: boolean; look: Look }
interface Lift { a: Actor; x: number; y: number; reach: number; vertical: boolean; phase: number }
interface Belt { l: number; r: number; y: number; dir: number; marks: Actor[] }
interface Jack { x: number; y: number; open: number; shut: Look; out: Look }
interface Pipe { x: number; y: number; pause: number; t: number }
interface Gear { x: number; y: number; parts: Actor[]; taken: boolean }
interface Prize { x: number; y: number; index: number; parts: { a: Actor; ox: number; oy: number }[]; taken: boolean }
interface Clock { x: number; y: number; ring?: number; on: boolean; off: Look; lit: Look }
interface Pins { l: number; r: number; y: number }

const SCORE: Record<FoeKind, number> = { mouse: 100, beetle: 150, marble: 50 };

/** The turning wheels of the mouse, and its key, which is the chick's at half size. */
const MOUSE_PARTS: Piece[] = [
  [-13, 6, circle(6, PAL.ink)], [-13, 6, rect(3, 9, PAL.steelLight, 1), 0, 'wheel'], [12, 6, circle(6, PAL.ink)], [12, 6, rect(3, 9, PAL.steelLight, 1), 0, 'wheel'],
  [-10, 36, 'chick_key', -90, 'smallkey'], [2, 21, 'mouse_body'],
];
const BEETLE_LEGS: Piece[] = [[-14, 4, rect(6, 10, PAL.ink, 2), 0, 'legB'], [0, 4, rect(6, 10, PAL.ink, 2), 0, 'legA'], [14, 4, rect(6, 10, PAL.ink, 2), 0, 'legB']];

const FOE_PIECES: Record<FoeKind, Piece[]> = {
  mouse: IMAGES.mouse_body && IMAGES.chick_key ? MOUSE_PARTS : [
    [-26, 12, rect(20, 4, PAL.mousePink, 2), -14, 'tail'], [-10, 6, circle(6, PAL.ink)], [11, 6, circle(6, PAL.ink)],
    [0, 17, rect(42, 23, PAL.mouse, 11)], [15, 14, rect(22, 16, PAL.mouse, 8)], [-4, 13, rect(28, 9, PAL.mouseDark, 4)],
    [4, 31, circle(8, PAL.mouseDark)], [4, 31, circle(4.5, PAL.mousePink)], [27, 14, circle(3.5, PAL.mousePink)], [16, 20, circle(3, PAL.ink)],
    [-10, 33, rect(4, 10, PAL.steelLight)], [-10, 40, rect(16, 6, PAL.key, 3), 0, 'key'],
  ],
  beetle: IMAGES.beetle_body ? [...BEETLE_LEGS, [1, 25, 'beetle_body']] : [
    ...BEETLE_LEGS,
    [-15, 33, rect(5, 17, PAL.pin, 1), 28], [-2, 37, rect(5, 19, PAL.pin, 1)], [11, 34, rect(5, 17, PAL.pin, 1), -26],
    [0, 19, rect(48, 26, PAL.beetle, 13)], [0, 11, rect(46, 9, PAL.beetleDark, 4)], [23, 16, circle(9, PAL.beetleDark)], [26, 18, circle(3, PAL.gold)],
    [-10, 22, circle(4, PAL.beetleDark)], [4, 24, circle(4, PAL.beetleDark)],
  ],
  marble: [[0, 0, circle(20, PAL.marble)], [0, 0, rect(9, 36, PAL.marbleLight, 4), 24], [6, 7, circle(5, PAL.white)]],
};

const CRATE: Piece[] = [
  [0, 0, rect(47, 47, PAL.crateDark, 4)], [0, 0, rect(39, 39, PAL.crate, 2)], [0, 0, rect(48, 7, PAL.crateLight, 2), 45], [0, 0, rect(48, 7, PAL.crateLight, 2), -45],
  [0, 20, rect(47, 7, PAL.crateLight, 2)], [0, -20, rect(47, 7, PAL.crateLight, 2)],
];

/** Middle of the shade of a standing lamp, from its foot. */
const LAMP = [25, 112];
const TOYS = ['#e0584f', '#4f9de8', '#ffd23f', '#5fb870', '#9a6bd0'];

function enterPlay(ctx: Ctx, raw?: unknown): void {
  const data = (raw as PlayData | undefined) ?? { level: 0 };
  const level = LEVELS[data.level], th = THEMES[level.theme], lang = langOf(ctx), map = layout(level), r = ctx.random;
  const pf = platformer(ctx, { gravity: { x: 0, y: -GRAVITY } });
  const wall = backdrop(ctx, level.theme), sparks = fx(ctx, { layer: 24 });
  const startX = data.from ?? map.things.find((k) => k.kind === '@')!.x;
  const passed = (x: number): boolean => data.from !== undefined && x < data.from + 40;
  ctx.platform.event('level_start', { level: data.level + 1, from: data.from === undefined ? 'start' : 'clock' });
  ctx.audio.music(th.song, { volume: 0.5 });

  // Static scenery is hidden while far from the camera, which keeps long levels cheap to draw.
  const scenery: { a: Actor; x: number; r: number; on: boolean }[] = [];
  const keep = (a: Actor, x: number, radius: number): Actor => { scenery.push({ a, x, r: radius, on: true }); return a; };
  const still = (x: number, y: number, layer: number, shape: ShapeDef, angle = 0): Actor =>
    keep(put(ctx, x, y, layer, shape, angle), x, shape.kind === 'rect' ? Math.max(shape.width, shape.height) / 2 : shape.radius);

  // ── Ground ──
  const tops: Top[] = [];
  /** A solid piece of shelf from height b to height y. */
  const mass = (l: number, right: number, b: number, y: number): void => {
    const w = right - l, h = y - b, cx = l + w / 2, a = still(cx, y - h / 2, 0, rect(w, h, th.soil));
    pf.wall(a);
    tops.push({ l, r: right, y, b, solid: true, a });
    const name = 'soil' + (level.theme + 1);
    if (b < 0 && SHEETS[name]) {
      const i = map.blocks.findIndex((k) => k.x === l), before = map.blocks[i - 1], after = map.blocks[i + 1], deep = SIZE[name][1] - TILE_ABOVE;
      // An end is rounded where nothing at least as high stands next to it.
      const open = [!(before && before.x + before.w >= l - 1 && before.top >= y), !(after && after.x <= right + 1 && after.top >= y)];
      const n = Math.round(w / T), first = Math.round(l / T);
      a.alpha = 0;
      still(cx, y - deep + 3 - 260, 0.9, rect(w, 520, SOIL_END[level.theme]));
      for (let c = 0; c < n; c++) {
        const x = l + (c + 0.5) * T;
        keep(groundTile(ctx, level.theme, x, y, first + c, c === 0 && open[0] ? 1 : c === n - 1 && open[1] ? 2 : 0), x, T / 2);
      }
      return;
    }
    if (b >= 0 && IMAGES.block) {
      a.alpha = 0;
      keep(skin(ctx, TIN).panel({ x: cx, y: y - h / 2, width: w, height: h, layer: 1, style: { image: 'block', scale: 1 / 3, inset: [60, 60, 60, 60] } }), cx, w / 2);
      return;
    }
    still(cx, y - h / 2 - 9, 0.1, rect(w - 18, h - 34, th.soilDeep, 8));
    still(cx, y - 8, 1, rect(w, 16, th.lip));
    still(cx, y - 3, 1.1, rect(w + 6, 9, th.top, 4));
  };
  for (const b of map.blocks) mass(b.x, b.x + b.w, -80, b.top);
  for (const x of [-20, map.width + 20]) pf.wall(ctx.world.spawn({ x, y: 1200, hit: { kind: 'rect', width: 40, height: 4800 } }));

  /** Top of the highest floor at x that is not above `below`; `solid` leaves out walkways. */
  const floorAt = (x: number, below: number, solid = false, slack = 0): number => {
    let best = -Infinity;
    for (const s of tops) if (x > s.l - slack && x < s.r + slack && s.y <= below + 2 && s.y > best && (!solid || s.solid)) best = s.y;
    return best;
  };
  const inside = (x: number, y: number): boolean => tops.some((s) => s.solid && x > s.l && x < s.r && y > s.b && y < s.y);

  // ── Things ──
  const foes: Foe[] = [], planes: Plane[] = [], lifts: Lift[] = [], belts: Belt[] = [], jacks: Jack[] = [], pipes: Pipe[] = [], gears: Gear[] = [], prizes: Prize[] = [], clocks: Clock[] = [], pins: Pins[] = [], hearts0: Prize[] = [];
  const goal = { x: 0, y: 0, look: null as Look | null };
  /** Stacks of toy blocks: solid from above, and they give a little when something lands on them. */
  const stacks: { x: number; y: number; dip: number; parts: { a: Actor; x: number; y: number }[] }[] = [];
  /** Lamps come on when the chick runs by. */
  const lamps: { x: number; y: number; on: boolean; k: number; light: Actor }[] = [];
  const perch = (x: number, y: number, w: number): void => {
    const a = ctx.world.spawn({ x, y: y - 6, hit: { kind: 'rect', width: w, height: 12 } });
    pf.wall(a, { oneWay: true });
    tops.push({ l: x - w / 2, r: x + w / 2, y, b: y - 12, solid: false, a });
  };
  const sweeper = { from: Infinity, to: Infinity, x: 0, y: 0, on: false, done: false, back: 0, t: 0, look: null as Look | null };
  const keys = [0, 1, 2].map((i) => Boolean(data.keys?.[i]));
  let keyCount = 0;

  const addFoe = (kind: FoeKind, x: number, y: number, vx: number): Foe => {
    const look = new Look(ctx, kind, 6 + (foes.length % 50) * 0.02, FOE_PIECES[kind], kind !== 'marble', ['foe', kind]);
    const f: Foe = { kind, look, x, y, vx, vy: 0, t: r.range(0, 2), flipped: 0, dead: false };
    look.place(x, y);
    look.visible = false;
    foes.push(f);
    return f;
  };
  const deck = (x: number, y: number, w: number, color: string): Actor => {
    const a = put(ctx, x, y - 7, 2, rect(w, 14, color, 5), 0, ['deck']);
    pf.wall(a, { oneWay: true });
    tops.push({ l: x - w / 2, r: x + w / 2, y, b: y - 14, solid: false, a });
    return a;
  };

  /** Hints stand still on the screen, so they can always be read whole; only the nearest one shows. */
  const signs: { x: number; parts: Actor[]; k: number }[] = [];
  const showSigns = (dt: number): void => {
    const near = signs.reduce<(typeof signs)[number] | null>((best, s) => (Math.abs(s.x - body.x) < 270 && (!best || Math.abs(s.x - body.x) < Math.abs(best.x - body.x)) ? s : best), null);
    for (const s of signs) {
      s.k = clamp(s.k + (s === near ? dt : -dt) * 4, 0, 1);
      for (const a of s.parts) { a.visible = s.k > 0; a.alpha = s.k; a.x = ctx.camera.x; a.y = ctx.camera.y + 172 + (1 - s.k) * 14; }
    }
  };
  const build: Record<string, (x: number, y: number, k: Thing) => void> = {
    m: (x, y) => { if (!passed(x)) addFoe('mouse', x, y, -62); },
    s: (x, y) => { if (!passed(x)) addFoe('beetle', x, y, -42); },
    p: (x, y, k) => { planes.push({ x, y, reach: k.extra * T, t: x * 0.01, dip: 0, scored: false, look: new Look(ctx, 'plane', 5, [
      [0, 0, rect(84, 9, PAL.paper, 3), 5], [-6, -6, rect(52, 9, PAL.paperDark, 3), 14], [-32, 7, rect(24, 8, PAL.paper, 2), 38], [6, 5, rect(62, 3, PAL.white, 1), 5],
    ], false, ['plane']) }); },
    o: (x, y, k) => {
      still(x + 16, y, 4, rect(60, 58, PAL.steelDark, 6));
      still(x - 14, y, 4.1, rect(12, 68, PAL.brass, 4));
      still(x + 20, y - 100, -2, rect(18, 200, PAL.steelDark));
      pipes.push({ x: x - 26, y, pause: k.extra || 2.5, t: 0.6 });
    },
    b: (x, y, k) => {
      for (let i = 0; i < k.extra; i++) for (let j = 0; j < k.more; j++) {
        const cx = x + i * T, cy = y + (j + 0.5) * T, a = ctx.world.spawn({ x: cx, y: cy, tags: ['crate'], hit: { kind: 'rect', width: T, height: T } });
        const look = new Look(ctx, 'crate', 1.5 + j * 0.02, CRATE, false);
        look.place(cx, cy);
        for (const p of look.parts) keep(p.a, cx, T / 2);
        pf.wall(a);
        tops.push({ l: cx - T / 2, r: cx + T / 2, y: cy + T / 2, b: cy - T / 2, solid: true, a, crate: look });
      }
    },
    B: (x, y, k) => { mass(x - T / 2, x - T / 2 + k.extra * T, y, y + k.more * T); },
    '=': (x, y, k) => {
      // A pencil laid across two spools.
      const w = k.extra * T, cx = x - T / 2 + w / 2;
      keep(deck(cx, y, w, '#f0b33c'), cx, w / 2);
      still(cx, y - 3, 2.1, rect(w - 26, 4, '#ffd77d', 1));
      still(cx + w / 2 - 5, y - 7, 2.1, rect(12, 14, '#f3dcb8', 4));
      still(cx - w / 2 + 8, y - 7, 2.1, rect(16, 14, PAL.mousePink, 5));
      for (const s of [-1, 1]) still(cx + s * (w / 2 - 18), y - 164, -2, rect(12, 300, th.near));
    },
    x: (x, y, k) => { lifts.push({ a: deck(x, y, 2.4 * T, PAL.jackLid), x, y: y - 7, reach: k.extra * T, vertical: false, phase: 0 }); },
    y: (x, y, k) => { lifts.push({ a: deck(x, y, 2.4 * T, PAL.jackLid), x, y: y - 7, reach: k.extra * T, vertical: true, phase: x }); },
    v: (x, y, k) => {
      const l = x - T / 2, w = k.extra * T, marks: Actor[] = [];
      still(l + w / 2, y - 8, 1.3, rect(w, 17, PAL.ink, 8));
      for (let i = 0; i < k.extra; i++) marks.push(still(l + i * T, y - 8, 1.35, rect(13, 5, PAL.gold, 1)));
      for (const s of [0, 1]) still(l + 9 + s * (w - 18), y - 8, 1.4, circle(6, PAL.steelLight));
      belts.push({ l, r: l + w, y, dir: k.more, marks });
    },
    j: (x, y) => {
      const box: Piece[] = [[0, 16, rect(48, 32, PAL.jack, 5)], [0, 16, rect(48, 9, PAL.jackDark)], [0, 16, circle(8, PAL.gold)]];
      const shut = new Look(ctx, 'jack_shut', 3, [...box, [0, 34, rect(54, 8, PAL.jackLid, 3)]], true, ['jack']);
      const out = new Look(ctx, 'jack_open', 3, [
        ...[0, 1, 2, 3].map((i): Piece => [0, 38 + i * 10, rect(28, 5, PAL.steelLight, 2), i % 2 ? 10 : -10]), [0, 82, circle(17, PAL.gold)], [-6, 85, circle(3, PAL.ink)], [6, 85, circle(3, PAL.ink)], [0, 77, rect(14, 4, PAL.jackLid, 2)],
        [-26, 40, rect(8, 30, PAL.jackLid, 3), 24], ...box,
      ], true);
      shut.place(x, y);
      out.place(x, y);
      out.visible = false;
      jacks.push({ x, y, open: 0, shut, out });
    },
    t: (x, y, k) => {
      for (let i = 0; i < k.extra * 3; i++) {
        const px = x - T / 2 + 8 + i * 16;
        still(px, y + 4, 1.4, rect(14, 6, i % 2 ? PAL.jackLid : PAL.marble, 3));
        still(px, y + 13, 1.35, rect(3.5, 18, PAL.pin, 1));
      }
      pins.push({ l: x - T / 2, r: x - T / 2 + k.extra * T, y });
    },
    g: (x, y, k) => {
      for (let i = 0; i < k.extra; i++) {
        const u = k.extra > 1 ? i / (k.extra - 1) : 0.5, gx = x + i * T, gy = y + Math.sin(u * Math.PI) * k.more * T;
        const parts = IMAGES.gear ? [picture(ctx, 'gear', gx, gy, 3, ['gear'])] : [put(ctx, gx, gy, 3, rect(21, 21, PAL.brass, 4), 0, ['gear']), put(ctx, gx, gy, 3.01, rect(21, 21, PAL.gold, 4), 45), put(ctx, gx, gy, 3.02, circle(4.5, PAL.brassDark))];
        for (const a of parts) keep(a, gx, 14);
        gears.push({ x: gx, y: gy, parts, taken: false });
      }
    },
    k: (x, y) => {
      const index = keyCount++;
      const parts = [put(ctx, x, y, 2.9, circle(27, PAL.gold + '38'), 0, ['key']), ...keyIcon(ctx, x, y, 3.1, !keys[index], 1.5)].map((a) => ({ a, ox: a.x - x, oy: a.y - y }));
      prizes.push({ x, y, index, parts, taken: keys[index] });
      if (keys[index]) for (const p of parts) p.a.visible = false;
    },
    H: (x, y) => {
      const list = IMAGES.heart ? [picture(ctx, 'heart', x, y, 3.1)] : [put(ctx, x - 7, y + 4, 3.1, circle(10, PAL.heart)), put(ctx, x + 7, y + 4, 3.1, circle(10, PAL.heart)), put(ctx, x, y - 3, 3.1, rect(20, 20, PAL.heart, 3), 45)];
      hearts0.push({ x, y, index: -1, parts: list.map((a) => ({ a, ox: a.x - x, oy: a.y - y })), taken: false });
    },
    C: (x, y) => {
      const on = data.from !== undefined && x <= data.from + 1;
      const body: Piece[] = [[-13, 5, rect(6, 14, PAL.steelDark, 2), -24], [13, 5, rect(6, 14, PAL.steelDark, 2), 24]];
      const face = (rim: string, plate: string): Piece[] => [[-15, 60, circle(9, rim)], [15, 60, circle(9, rim)], [0, 34, circle(27, rim)], [0, 34, circle(21, plate)], [0, 41, rect(4, 16, PAL.ink, 1)], [6, 34, rect(14, 4, PAL.ink, 1)]];
      const off = new Look(ctx, 'clock_off', 2.5, [...body, ...face(PAL.steel, PAL.dim)], true), lit = new Look(ctx, 'clock_on', 2.6, [...body, ...face(PAL.key, PAL.text), [0, 66, rect(6, 12, PAL.gold, 2)]], true);
      off.place(x, y);
      lit.place(x, y);
      off.visible = !on;
      lit.visible = on;
      clocks.push({ x, y, on, off, lit });
    },
    G: (x, y) => {
      goal.x = x;
      goal.y = y;
      goal.look = new Look(ctx, 'music_box', 2.5, [
        [0, 34, rect(150, 68, '#a34a6a', 8)], [0, 34, rect(134, 50, '#c25f80', 5)], [0, 72, rect(160, 12, PAL.gold, 4)], [0, 84, rect(66, 14, PAL.brass, 5)],
        [-46, 34, circle(9, PAL.gold)], [0, 34, circle(9, PAL.gold)], [46, 34, circle(9, PAL.gold)], [85, 34, rect(20, 7, PAL.steelLight, 2)], [97, 42, rect(7, 22, PAL.steelLight, 3)], [104, 53, circle(7, PAL.key)],
      ], true, ['goal']);
      goal.look.place(x, y);
      still(x, y + 120, 2.2, circle(90, PAL.gold + '16'));
    },
    V: (x) => { sweeper.from = x; },
    E: (x) => { sweeper.to = x; },
    h: (x, _y, k) => {
      const text = HINTS[k.extra][lang], w = text.length * (lang === 'en' ? 10 : 20) + 44;
      signs.push({ x, k: 0, parts: [tin(ctx, 'sign', 0, 0, w + 16, 48, 38), label(ctx, 0, 0, text, 19, '#6b3f1c', 38.1, { outline: undefined, shadow: undefined })] });
    },
    l: (x, y) => {
      const light = skin(ctx, TIN).panel({ x: x + LAMP[0], y: y + LAMP[1], width: 44, height: 14, layer: -4.6, style: { edge: 0, gloss: 0, highlight: 0, color: '#fff6d0', color2: '#fff6d0', radius: 7, border: { color: '#00000000', width: 0 }, shadow: { color: '#ffe08a', blur: 44, dy: -10 } } });
      light.angle = 24;
      light.alpha = 0;
      lamps.push({ x, y, on: passed(x), k: 0, light });
      if (IMAGES.lamp) { keep(picture(ctx, 'lamp', x, y + SIZE.lamp[1] / 2, -5), x, 60); return; }
      still(x, y + 5, -5, rect(54, 11, th.near, 5));
      still(x - 6, y + 62, -5, rect(8, 116, th.near, 3), 8);
      still(x + 12, y + 140, -5, rect(8, 66, th.near, 3), -42);
      still(x + 40, y + 124, -5.1, circle(74, th.farLit + '24'));
      still(x + 36, y + 142, -4.9, rect(56, 34, th.farLit, 14), -24);
    },
    d: (x, y) => {
      const c = Math.floor(x / T) % TOYS.length, first = scenery.length;
      still(x - 26, y + 24, -4, rect(48, 48, TOYS[c], 6));
      still(x - 26, y + 24, -3.9, rect(28, 28, '#ffffff38', 4));
      still(x + 26, y + 24, -4, rect(48, 48, TOYS[(c + 1) % TOYS.length], 6));
      still(x + 26, y + 24, -3.9, circle(13, '#ffffff38'));
      still(x, y + 72, -4, rect(48, 48, TOYS[(c + 3) % TOYS.length], 6));
      still(x, y + 72, -3.9, rect(20, 20, '#ffffff38', 2), 45);
      stacks.push({ x, y, dip: 0, parts: scenery.slice(first).map((q) => ({ a: q.a, x: q.a.x, y: q.a.y })) });
      perch(x, y + 96, 48);
      perch(x, y + 48, 100);
    },
  };
  for (const k of map.things) build[k.kind]?.(k.x, k.y, k);

  // ── Player ──
  const startY = Math.max(0, floorAt(startX, Infinity, true));
  const body = ctx.world.spawn({ x: startX, y: startY + BODY_H / 2 + 1, tags: ['hero'], hit: { kind: 'rect', width: BODY_W, height: BODY_H } });
  const mover = pf.mover(body, { coyoteTime: COYOTE }), chick = new Chick(ctx);
  const pose: ChickPose = { x: body.x, foot: startY, face: 1, vx: 0, vy: 0, grounded: true, glide: false, pound: false, hurt: false };

  let hearts = HEARTS, score = data.score ?? 0, taken = data.gears ?? 0, elapsed = data.time ?? 0, from = data.from, kept = taken;
  let mode: 'play' | 'fallen' | 'dead' | 'won' = 'play', modeTime = 0, finished = false;
  let buffer = 0, rising = false, glide = GLIDE_TIME, invuln = 0, stun = 0, pound = 0, combo = 0, chime = 0, chimeTime = 0, wasGrounded = true, wasDown = false, camX = 0, camY = 0, look = 80, lead = 80, t = 0;
  let patter = 0;
  let safe = { x: startX, y: startY };
  // Gears behind a checkpoint were counted before the continue.
  if (data.from !== undefined) for (const g of gears) if (g.x < data.from) { g.taken = true; for (const a of g.parts) a.visible = false; }

  // ── HUD ──
  // The camera is moved by hand (no follow), so world actors placed from it stay fixed on screen.
  const hud: { a: Actor; x: number; y: number }[] = [];
  const pin = (x: number, y: number, layer: number, shape: ShapeDef, angle = 0): Actor => { const a = put(ctx, x, y, layer, shape, angle); hud.push({ a, x, y }); return a; };
  const LEFT = -W / 2, TOP = H / 2 - 36;
  const plate = (style: string, x: number, y: number, w: number, h: number, layer: number): Actor => { const a = tin(ctx, style, x, y, w, h, layer); hud.push({ a, x, y }); return a; };
  plate('plate', LEFT + 100, TOP, 172, 48, 40);
  const heartIcons = Array.from({ length: HEARTS }, (_, i) => {
    const x = LEFT + 44 + i * 37;
    const make = (color: string, layer: number): Actor[] => (color === PAL.heart && IMAGES.heart
      ? [picture(ctx, 'heart', 0, 0, layer)].map((a) => { a.scaleX = a.scaleY = 0.75; hud.push({ a, x, y: TOP }); return a; })
      : [pin(x - 5.5, TOP + 3, layer, circle(7.5, color)), pin(x + 5.5, TOP + 3, layer, circle(7.5, color)), pin(x, TOP - 2, layer, rect(15, 15, color, 2), 45)]);
    make(PAL.heartOff, 41);
    return make(PAL.heart, 42);
  });
  plate('plate', LEFT + 262, TOP, 144, 48, 40);
  for (const q of [0, 45]) pin(LEFT + 216, TOP, 41, rect(19, 19, q ? PAL.gold : PAL.brass, 4), q);
  pin(LEFT + 216, TOP, 42, circle(4, PAL.panel));
  const gearText = label(ctx, 0, 0, '', 22, PAL.text, 43);
  hud.push({ a: gearText, x: LEFT + 276, y: TOP });
  plate('plate', 0, TOP, 154, 48, 40);
  const scoreText = ctx.ui.text({ anchor: 'top', dy: -11, text: String(score), size: 32, color: PAL.text, ...inked(32), font: 'num' });
  plate('plate', W / 2 - 146, TOP, 132, 48, 40);
  const keySlots = [0, 1, 2].map((i) => {
    const make = (on: boolean): Actor[] => keyIcon(ctx, 0, 0, on ? 42 : 41, on).map((a) => { hud.push({ a, x: W / 2 - 184 + i * 38 + Number(a.state.ox ?? 0), y: TOP + Number(a.state.oy ?? 0) }); return a; });
    make(false);
    return make(true);
  });
  const showHud = (): void => {
    heartIcons.forEach((h, i) => { for (const a of h) a.visible = i < hearts; });
    keySlots.forEach((k, i) => { for (const a of k) a.visible = keys[i]; });
    gearText.setText(`${taken} / ${gears.length}`);
    scoreText.set(String(score));
  };
  const pauseButton = plate('round', W / 2 - 44, TOP, 52, 52, 41);
  pin(W / 2 - 51, TOP, 42, rect(6, 20, PAL.text, 2));
  pin(W / 2 - 37, TOP, 42, rect(6, 20, PAL.text, 2));
  const pause = (): void => {
    if (mode !== 'play') return;
    void ctx.ui.dialog({ title: TEXT.paused[lang], text: LEVEL_NAMES[data.level][lang], buttons: [TEXT.resume[lang], TEXT.restart[lang], TEXT.toTitle[lang]], back: 0 }).then((i) => {
      if (i === 1) ctx.goto('play', { level: data.level } satisfies PlayData);
      if (i === 2) ctx.goto('title', { level: data.level });
    });
  };
  pauseButton.onTap(pause);
  const banner = ctx.ui.text({ anchor: 'center', dy: 120, text: LEVEL_NAMES[data.level][lang], size: 54, gradient: ['#fff7c2', '#ffb42e'], ...inked(54) });
  let bannerRun = 0;
  const announce = (text: string): void => {
    const run = ++bannerRun;
    banner.set(text);
    banner.visible = true;
    ctx.time.after(1.7, () => { if (run === bannerRun) banner.visible = false; });
  };
  announce(LEVEL_NAMES[data.level][lang]);

  // ── Small actions ──
  const say = (x: number, y: number, text: string, color: string, size = 22): void => {
    const a = label(ctx, x, y, text, size, color, 26);
    void a.tween({ y: y + 46, alpha: 0 }, 0.8, 'out').then(() => a.kill());
  };
  const setMode = (m: typeof mode): void => { mode = m; modeTime = 0; };

  const hurt = (fromX: number, falling = false): void => {
    if ((invuln > 0 && !falling) || mode !== 'play') return;
    hearts--;
    invuln = SAFE_TIME;
    pound = 0;
    combo = 0;
    hear(ctx, 'hurt');
    sparks.burst('hit', body.x, body.y);
    if (!falling) {
      stun = 0.28;
      body.vx = body.x < fromX ? -240 : 240;
      body.vy = 360;
      rising = false;
    }
    if (hearts <= 0) { setMode('dead'); ctx.audio.music(null); hear(ctx, 'fail'); }
    showHud();
  };

  const smash = (s: Top, reward = true): void => {
    tops.splice(tops.indexOf(s), 1);
    s.a.kill();
    s.crate?.kill();
    hear(ctx, 'crate', { volume: 0.6 });
    const x = (s.l + s.r) / 2, y = (s.b + s.y) / 2;
    sparks.burst(EFFECT.crate, x, y);
    if (reward) { score += 20; showHud(); }
  };

  const topple = (f: Foe, points = true): void => {
    f.dead = true;
    hear(ctx, 'stomp');
    sparks.burst(EFFECT.toy, f.x, f.y + 14);
    if (points) {
      const worth = SCORE[f.kind] * Math.min(8, 2 ** combo);
      combo++;
      score += worth;
      say(f.x, f.y + 44, '+' + worth, PAL.gold);
      showHud();
    }
    // Knocked off the shelf: it tumbles out of the picture.
    f.vy = 330;
    f.vx = pose.face * 70;
  };

  const bounce = (speed: number, high: number): void => {
    body.vy = ctx.input.down('jump') ? high : speed;
    rising = false;
    pound = 0;
    glide = GLIDE_TIME;
    chick.sx = 0.84;
    chick.sy = 1.18;
  };

  /** The floor shakes: beetles close by land on their backs. */
  const quake = (x: number, y: number): void => {
    hear(ctx, 'pound');
    sparks.burst(EFFECT.thud, x, y + 4);
    sparks.burst('shockwave', x, y + 6, { scale: 0.45, color: '#ffe9b0' });
    for (const f of foes) {
      if (f.dead || f.kind === 'marble' || Math.abs(f.x - x) > 150 || Math.abs(f.y - y) > 60) continue;
      // Mice only hop with fright, beetles land on their backs.
      if (f.kind === 'mouse') { f.vy = 210; continue; }
      f.flipped = 5;
      f.vy = 260;
      hear(ctx, 'flip', { volume: 0.6 });
    }
  };

  // ── Player movement ──
  const steer = (dt: number): void => {
    const s = mode === 'play' && stun <= 0 ? ctx.input.stick('move') : { x: 0, y: 0 };
    const sx = s.x > 0.3 ? 1 : s.x < -0.3 ? -1 : 0, down = s.y < -0.7;
    const foot = body.y - BODY_H / 2, floor = floorAt(body.x, foot + 3, false, BODY_W / 2 - 1), standing = body.vy <= 0 && foot - floor < 3;
    if (sx && !pound) pose.face = sx;
    if (standing) { glide = GLIDE_TIME; if (!pound) combo = 0; }

    if (pound) {
      pound += dt;
      body.vx = 0;
      // A short turn in the air, then straight down.
      if (pound < 0.17) body.vy = 40;
      else {
        const reach = foot - POUND * dt * 2 - 6;
        const under = tops.filter((q) => q.crate && Math.abs((q.l + q.r) / 2 - body.x) < (T + BODY_W) / 2 && q.y <= foot + 5 && q.y > reach);
        for (const q of under) smash(q);
        // A slow frame may already have reached the floor beside a box: the box still counts.
        const onJack = jacks.some((j) => Math.abs(j.x - body.x) <= 38 && Math.abs(j.y - foot) < 6);
        if (under.length || onJack) body.vy = -POUND;
        else if (standing) { pound = 0; quake(body.x, foot); chick.sx = 1.3; chick.sy = 0.7; }
        else body.vy = -POUND;
      }
    } else if (stun <= 0) {
      const belt = standing ? belts.find((b) => body.x > b.l && body.x < b.r && Math.abs(b.y - foot) < 4) : undefined;
      body.vx = approach(body.vx, sx * RUN + (belt ? belt.dir * BELT : 0), (standing ? 2600 : 1900) * dt);
    }

    const pressed = mode === 'play' && ctx.input.pressed('jump');
    buffer = pressed ? BUFFER : buffer - dt;
    if (buffer > 0 && stun <= 0 && !pound && mode === 'play' && mover.jump(JUMP)) {
      buffer = 0;
      rising = true;
      chick.sx = 0.82;
      chick.sy = 1.2;
      hear(ctx, 'jump', { volume: 0.5 });
      sparks.burst('dust', body.x, foot + 3, { scale: 0.6, amount: 0.6 });
    }
    // Letting go early makes a short hop.
    if (rising && body.vy > 0 && !ctx.input.down('jump')) { body.vy *= 0.5; rising = false; }
    if (body.vy <= 0) rising = false;

    const wantsPound = ctx.input.pressed('pound') || (down && !wasDown);
    wasDown = down;
    if (mode === 'play' && stun <= 0 && !pound && !standing && wantsPound && foot - floor > 20) { pound = 0.001; chick.flip(); hear(ctx, 'spin', { volume: 0.5 }); }

    // Holding jump on the way down lets the wings hum for a moment.
    pose.glide = mode === 'play' && !standing && !pound && stun <= 0 && body.vy < -GLIDE_FALL && glide > 0 && ctx.input.down('jump');
    if (pose.glide) {
      if (glide === GLIDE_TIME) hear(ctx, 'wings', { volume: 0.4 });
      glide -= dt;
      body.vy = -GLIDE_FALL;
      if (r.chance(dt * 22)) sparks.burst(EFFECT.feather, body.x - pose.face * 16, body.y - 10);
    }
    if (!pound && body.vy < -FALL_MAX) body.vy = -FALL_MAX;
  };

  const moveLifts = (dt: number): void => {
    for (const l of lifts) {
      l.phase += dt * 1.05;
      const s = Math.sin(l.phase) * l.reach, x = l.vertical ? l.x : l.x + s, y = l.vertical ? l.y + s : l.y, dx = x - l.a.x, dy = y - l.a.y;
      const riding = mover.grounded && body.vy <= 0 && Math.abs(body.y - BODY_H / 2 - l.a.y - 7) < 3 && Math.abs(body.x - l.a.x) < (l.a.width + BODY_W) / 2;
      l.a.x = x;
      l.a.y = y;
      const top = tops.find((q) => q.a === l.a)!;
      top.l = x - l.a.width / 2;
      top.r = x + l.a.width / 2;
      top.y = y + 7;
      if (riding) { body.x += dx; body.y += dy; }
    }
    for (const b of belts) {
      if (b.r < camX - W / 2 || b.l > camX + W / 2) continue;
      b.marks.forEach((m, i) => { m.x = b.l + 12 + ((((i * T + t * b.dir * BELT) % (b.r - b.l - 24)) + (b.r - b.l - 24)) % (b.r - b.l - 24)); });
    }
  };

  const touches = (x: number, y: number, w: number, h: number): boolean => Math.abs(body.x - x) < 11 + w / 2 && Math.abs(body.y - y) < 18 + h / 2;

  const moveFoes = (dt: number): void => {
    for (const p of pipes) {
      if (Math.abs(p.x - camX) > W / 2 + 260 || p.x < camX - W / 2) continue;
      if ((p.t -= dt) > 0) continue;
      p.t = p.pause;
      addFoe('marble', p.x, p.y, -175);
      hear(ctx, 'roll', { volume: 0.35 });
    }
    for (const f of foes) {
      const ball = f.kind === 'marble';
      if (f.y < -140) { if (!f.dead) f.dead = true; f.look.visible = false; continue; }
      if (f.dead) {
        if (f.parts === -1) continue;
        f.vy -= 1500 * dt;
        f.x += f.vx * dt;
        f.y += f.vy * dt;
        f.look.place(f.x, f.y, f.vx > 0 ? 1 : -1, (f.t += dt * 400) % 360, 1, 1);
        if (f.y < camY - H) { f.parts = -1; f.look.visible = false; }
        continue;
      }
      const seen = Math.abs(f.x - camX) < W / 2 + 80;
      f.look.visible = seen;
      if (!seen) { if (ball && f.x < camX - W) { f.dead = true; f.parts = -1; } continue; }
      f.t += dt;
      const floor = floorAt(f.x, f.y + 12) + (ball ? 20 : 0), resting = f.y <= floor + 1;
      f.vy = resting && f.vy <= 0 ? 0 : f.vy - 1500 * dt;
      f.y = Math.max(f.y + f.vy * dt, f.y >= floor - 14 ? floor : -Infinity);
      const dir = f.vx > 0 ? 1 : -1;
      if (f.flipped > 0) f.flipped -= dt;
      else {
        f.x += f.vx * dt;
        const nose = f.x + dir * (ball ? 20 : 26);
        if (inside(nose, f.y + (ball ? 0 : 14))) { if (ball) { topple(f, false); continue; } f.vx = -f.vx; f.x -= dir * 3; }
        else if (!ball && resting && floorAt(nose, f.y + 6) < f.y - 8) { f.vx = -f.vx; f.x -= dir * 3; }
      }
      const face = f.vx > 0 ? 1 : -1;
      if (ball) { f.look.place(f.x, f.y, 1, (f.t * 480) % 360); if (resting && r.chance(dt * 9)) sparks.burst(EFFECT.patter, f.x + 16, f.y - 17); }
      else if (f.flipped > 0) {
        // On its back it rocks and kicks, faster just before it gets up again.
        const pace = f.flipped < 1.2 ? 13 : 7;
        f.look.place(f.x, f.y + 38, face, 180 + Math.sin(f.t * pace * 0.5) * 9, 1, 1, (role) => [Math.sin(f.t * pace + (role === 'legA' ? 0 : 3)) * 4, 0, Math.sin(f.t * pace + (role === 'legA' ? 0 : 3)) * 30]);
      }
      else {
        // A mouse surges forward with every turn of its key, a beetle waddles; both stretch and dip as they go.
        const step = Math.sin(f.t * (f.kind === 'mouse' ? 6 : 8)), sy = 1 + step * (f.kind === 'mouse' ? 0.05 : 0.03);
        if (f.kind === 'mouse' && r.chance(dt * 3)) sparks.burst(EFFECT.patter, f.x - face * 22, f.y + 4);
        f.look.place(f.x, f.y, face, step * (f.kind === 'mouse' ? 2.5 : 3.5), 2 - sy, sy, (role) => (role === 'smallkey' ? [0, 0, 0, Math.cos(f.t * 5)] : role === 'wheel' ? [0, 0, -f.t * 500] : role === 'key' ? [0, 0, f.t * 200] : role === 'tail' ? [0, 0, Math.sin(f.t * 9) * 12] : [Math.sin(f.t * 11 + (role === 'legA' ? 0 : 3)) * 3, 0, Math.sin(f.t * 11 + (role === 'legA' ? 0 : 3)) * 18]));
      }

      const cy = f.y + (ball ? 0 : 17);
      if (mode !== 'play' || !touches(f.x, cy, ball ? 30 : 40, ball ? 32 : 30)) continue;
      const above = body.vy < 30 && body.y - BODY_H / 2 > cy - 6;
      if (f.flipped > 0) { topple(f); if (above) bounce(430, 640); }
      else if (f.kind === 'beetle') {
        if (above && pound) { f.flipped = 5; f.vy = 200; hear(ctx, 'flip', { volume: 0.6 }); bounce(480, 640); } else hurt(f.x);
      } else if (above) { topple(f); bounce(470, 720); }
      else hurt(f.x);
    }

    for (const p of planes) {
      p.t += dt;
      p.dip *= Math.exp(-4 * dt);
      const x = p.x + Math.sin(p.t * 1.1) * p.reach, y = p.y + Math.sin(p.t * 2.3) * 5 - p.dip, foot = body.y - BODY_H / 2;
      p.look.visible = Math.abs(x - camX) < W / 2 + 60;
      p.look.place(x, y, p.reach && Math.cos(p.t * 1.1) < 0 ? -1 : 1, Math.sin(p.t * 1.7) * 3 - p.dip * 0.3);
      if (mode !== 'play' || body.vy > -20 || Math.abs(body.x - x) > 54 || foot > y + 16 || foot < y - 22) continue;
      p.dip = 26;
      bounce(620, 800);
      hear(ctx, 'paper');
      sparks.burst(EFFECT.puff, x, y);
      if (!p.scored) { p.scored = true; score += 30; say(x, y + 30, '+30', PAL.gold); showHud(); }
    }

    for (const j of jacks) {
      if (j.open > 0 && (j.open -= dt) <= 0) { j.shut.visible = true; j.out.visible = false; }
      if (j.open > 0) j.out.place(j.x, j.y, 1, 0, 1, 1 + Math.sin(j.open * 20) * 0.2 * j.open);
      const foot = body.y - BODY_H / 2;
      if (mode !== 'play' || body.vy > -60 || Math.abs(body.x - j.x) > 38 || foot > j.y + 42 || foot < j.y - 6) continue;
      const hard = pound > 0;
      pound = 0;
      glide = GLIDE_TIME;
      rising = false;
      body.vy = hard ? JACK_POUND : JACK;
      body.y = j.y + 44 + BODY_H / 2;
      chick.sx = 0.72;
      chick.sy = 1.32;
      j.open = 0.7;
      j.shut.visible = false;
      j.out.visible = true;
      hear(ctx, 'boing', { rate: hard ? 1.2 : 1 });
      sparks.burst('confetti', j.x, j.y + 40, { amount: hard ? 0.6 : 0.3, scale: 0.7 });
    }
  };

  const touchThings = (dt: number): void => {
    chimeTime -= dt;
    if (chimeTime <= 0) chime = 0;
    const playing = mode === 'play';
    for (const g of gears) {
      if (g.taken || !playing || !touches(g.x, g.y, 26, 26)) continue;
      g.taken = true;
      for (const a of g.parts) a.visible = false;
      taken++;
      score += 10;
      // A row of gears climbs a scale.
      hear(ctx, 'gear', { volume: 0.4, rate: 2 ** ([0, 2, 4, 7, 9, 12, 14, 16][Math.min(7, chime)] / 12) });
      chime++;
      chimeTime = 0.6;
      sparks.burst(EFFECT.glint, g.x, g.y);
      showHud();
    }
    for (const p of [...prizes, ...hearts0]) {
      if (p.taken || Math.abs(p.x - camX) > W / 2 + 60) continue;
      for (const q of p.parts) q.a.y = p.y + q.oy + Math.sin(t * 3 + p.x) * 5;
      if (!playing || !touches(p.x, p.y, 38, 42)) continue;
      p.taken = true;
      for (const q of p.parts) q.a.visible = false;
      if (p.index >= 0) { keys[p.index] = true; score += 300; hear(ctx, 'key'); say(p.x, p.y + 34, '+300', PAL.gold, 28); sparks.burst('pickup', p.x, p.y, { scale: 1.6, amount: 1.6 }); }
      else if (hearts < HEARTS) { hearts++; hear(ctx, 'heart'); say(p.x, p.y + 34, '+1', PAL.heart, 28); }
      else { score += 100; hear(ctx, 'heart'); say(p.x, p.y + 34, '+100', PAL.gold); }
      showHud();
    }
    const foot = body.y - BODY_H / 2;
    for (const q of pins) if (playing && body.x > q.l - 6 && body.x < q.r + 6 && foot < q.y + 16 && foot > q.y - 10) hurt(body.x + (body.vx >= 0 ? 1 : -1));
    for (const c of clocks) {
      if (c.on || !playing || Math.abs(body.x - c.x) > 34 || Math.abs(foot - c.y) > 90) continue;
      c.on = true;
      c.ring = 1.6;
      from = c.x;
      kept = taken;
      c.off.visible = false;
      c.lit.visible = true;
      hearts = HEARTS;
      hear(ctx, 'clock');
      say(c.x, c.y + 96, TEXT.clock[lang], PAL.text, 22);
      sparks.burst('pickup', c.x, c.y + 60, { scale: 1.4 });
      showHud();
    }
    if (playing && goal.look && Math.abs(body.x - goal.x) < 84 && foot < goal.y + 130 && foot > goal.y - 10) {
      setMode('won');
      pound = 0;
      invuln = 0;
      ctx.audio.music(null);
      hear(ctx, 'win');
    }
  };

  /** Small answers of the room: gears turn, lamps light up, blocks give, the clock rings. */
  const liven = (dt: number): void => {
    const foot = body.y - BODY_H / 2;
    for (const g of gears) if (!g.taken && Math.abs(g.x - camX) < W / 2 + 30) for (const a of g.parts) a.angle = t * 50 + g.x * 0.4;
    for (const l of lamps) {
      if (!l.on && mode === 'play' && Math.abs(body.x - l.x) < 50 && Math.abs(foot - l.y) < 170) {
        l.on = true;
        sparks.burst(EFFECT.shine, l.light.x, l.light.y);
        hear(ctx, 'gear', { volume: 0.25, rate: 0.7 });
        score += 10;
        showHud();
      }
      l.k += ((l.on ? 1 : 0) - l.k) * ease(5, dt);
      l.light.alpha = l.k * (0.9 + 0.1 * Math.sin(t * 1.6 + l.x));
    }
    for (const q of stacks) {
      if (mover.grounded && !wasGrounded && Math.abs(body.x - q.x) < 60 && foot > q.y + 40 && foot < q.y + 104) q.dip = 1;
      if (q.dip <= 0) continue;
      q.dip = Math.max(0, q.dip - dt * 2);
      const lean = Math.sin(q.dip * Math.PI * 3) * q.dip * 2.2, rad = (lean * Math.PI) / 180;
      for (const p of q.parts) { p.a.x = p.x - (p.y - q.y) * Math.sin(rad); p.a.y = p.y - Math.sin(q.dip * Math.PI) * ((p.y - q.y) / 96) * 3; }
    }
    for (const c of clocks) if (c.ring && c.ring > 0) {
      c.ring = Math.max(0, c.ring - dt);
      c.lit.place(c.x, c.y, 1, Math.sin(c.ring * 14) * c.ring * 5, 1, 1 + Math.sin(c.ring * 7) * 0.03 * c.ring);
    }
  };

  // ── The sweeper ──
  const chase = (dt: number): void => {
    const s = sweeper;
    if (s.done || s.from === Infinity) return;
    if (!s.on) {
      if (body.x < s.from || mode !== 'play') return;
      s.on = true;
      s.x = Math.min(body.x, s.from) - 560;
      s.y = Math.max(0, floorAt(s.from, Infinity, true));
      s.look = new Look(ctx, 'sweeper', 8, [
        [-120, 210, rect(230, 330, '#3e6f7c', 40)], [-120, 210, rect(200, 300, '#4f8b99', 30)], [-120, 330, rect(170, 60, PAL.ink, 14)], [-150, 330, circle(17, PAL.heart)], [-90, 330, circle(17, PAL.heart)],
        [-150, 355, rect(46, 10, '#3e6f7c'), -18], [-90, 355, rect(46, 10, '#3e6f7c'), 18], [-120, 230, rect(120, 12, PAL.ink, 4)], [-120, 205, rect(120, 12, PAL.ink, 4)], [-120, 60, rect(270, 46, PAL.gold, 12)], [-120, 60, rect(270, 14, PAL.ink)],
        ...[0, 36, 72, 108, 144].map((a): Piece => [18, 62, rect(118, 20, a % 72 ? PAL.jackLid : '#f08a7e', 6), a, 'brush']), [18, 62, circle(20, PAL.steelDark)],
      ], true, ['sweeper']);
      announce(TEXT.chase[lang]);
      ctx.audio.music('chase', { volume: 0.55 });
      hear(ctx, 'sweeper');
    }
    s.t += dt;
    // The drawn picture has its brush at the right edge; the shapes are laid out around the brush.
    const front = s.x + 70, px = s.look!.drawn ? s.x - 72 : s.x;
    if (front > s.to) {
      // Stuck at the step: it coughs, sinks and gives up.
      s.done = true;
      s.look!.place(px, s.y - 20, 1, 8);
      hear(ctx, 'crate');
      hear(ctx, 'spin');
      sparks.burst(EFFECT.cloud, s.x - 50, s.y + 180);
      announce(TEXT.safe[lang]);
      ctx.audio.music(th.song, { volume: 0.5 });
      score += 500;
      showHud();
      return;
    }
    if (mode === 'play' || mode === 'dead') {
      s.back = approach(s.back, 0, dt);
      // It hurries when far behind and eases off a little when close, so the chase stays tight but fair.
      const gap = body.x - front, speed = s.back > 0 ? -420 : gap > 520 ? 330 : gap > 260 ? 212 : 172;
      s.x += speed * dt;
      const g = floorAt(s.x + 40, Infinity, true);
      if (g > 0) s.y += (g - s.y) * ease(4, dt);
      if (Math.floor(s.t / 0.42) !== Math.floor((s.t - dt) / 0.42)) { hear(ctx, 'sweeper', { volume: clamp(1 - gap / 900, 0.1, 0.5) }); }
      if (mode === 'play' && gap < 6) { hurt(front - 100); body.vx = 420; s.back = 0.7; }
      for (const q of [...tops]) if (q.crate && q.l < front - 6) smash(q, false);
      for (const f of foes) if (!f.dead && f.x < front) { f.dead = true; f.parts = -1; f.look.visible = false; }
      if (r.chance(dt * 40)) { const x = front + r.range(60, 300); sparks.burst(EFFECT.sucked, x, s.y + r.range(5, 200)); }
    }
    s.look!.place(px, s.y + 1.5 - 1.5 * Math.cos(s.t * 5), 1, Math.sin(s.t * 2.5) * 1.2, 1, 1, (role) => (role === 'brush' ? [0, 0, -s.t * 620] : null));
  };

  const falling = (dt: number): void => {
    const foot = body.y - BODY_H / 2;
    if (mode === 'play' && foot < -100) {
      hurt(body.x, true);
      if (hearts > 0) setMode('fallen');
    }
    if (mode === 'fallen') {
      body.vy = 0;
      body.y = -240;
      if ((modeTime += dt) > 0.5) {
        setMode('play');
        body.x = safe.x;
        body.y = safe.y + BODY_H / 2 + 60;
        body.vx = body.vy = 0;
        invuln = SAFE_TIME;
        if (sweeper.on) sweeper.x = Math.min(sweeper.x, safe.x - 470);
      }
      return;
    }
    // Remember solid ground well inside its edges as the place to come back to.
    if (mode === 'play' && mover.grounded && body.vy <= 0) {
      const s = tops.find((q) => q.solid && !q.crate && body.x > q.l + 36 && body.x < q.r - 36 && Math.abs(q.y - foot) < 3);
      if (s && !pins.some((p) => body.x > p.l - 50 && body.x < p.r + 50)) safe = { x: body.x, y: s.y };
    }
  };

  const moveCamera = (dt: number, snap = false): void => {
    const running = sweeper.on && !sweeper.done;
    // Smoothed twice, so the view starts moving softly after a turn instead of being thrown to the other side.
    lead += ((running ? 60 : pose.face * 80) - lead) * (snap ? 1 : ease(3, dt));
    look += (lead - look) * (snap ? 1 : ease(3, dt));
    const k = (rate: number): number => (snap ? 1 : ease(rate, dt)), foot = body.y - BODY_H / 2;
    const wantX = clamp(body.x + look, W / 2, map.width - W / 2);
    // One base for the height: the floor, walkway or lift under the chick, over a pit the last safe place.
    const under = floorAt(body.x, foot + 30), floor = under > 0 ? under : safe.y;
    if (mode !== 'fallen') {
      const wantY = Math.max(H / 2, Math.min(floor, foot + 60) + 120 + Math.max(0, foot - floor - 170));
      camX += (wantX - camX) * k(7);
      camY += (wantY - camY) * k(foot < camY - H / 2 + 90 ? 9 : 4);
      // Whatever happens, the chick stays inside the picture; only a fall into a pit leaves it.
      camX = clamp(camX, body.x - W / 2 + 10, body.x + W / 2 - 10);
      camY = Math.max(H / 2, clamp(camY, foot - 110, foot + 180));
    }
    ctx.camera.x = camX;
    ctx.camera.y = camY;
    for (const h of hud) { h.a.x = camX + h.x; h.a.y = camY + h.y; }
    for (const s of scenery) { const on = Math.abs(s.x - camX) < W / 2 + s.r + 30; if (on !== s.on) { s.on = on; s.a.visible = on; } }
    for (const g of gears) if (g.taken) for (const a of g.parts) a.visible = false;
  };

  const finish = (won: boolean): void => {
    if (finished) return;
    finished = true;
    ctx.goto('result', { won, level: data.level, score, gears: taken, total: gears.length, time: elapsed, hearts, keys: [...keys], from, kept } satisfies ResultData);
  };

  let homeX = 0, homeY = 0;
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      if (ctx.input.pressed('pause')) pause();
      if (mode === 'play') elapsed += dt;
      invuln -= dt;
      stun -= dt;
      moveLifts(dt);
      steer(dt);
      falling(dt);

      const foot = body.y - BODY_H / 2, grounded = mover.grounded && body.vy <= 0 && !pound;
      if (grounded && !wasGrounded) { chick.sx = 1.18; chick.sy = 0.82; hear(ctx, 'land', { volume: 0.3 }); sparks.burst('dust', body.x, foot + 3, { scale: 0.7, amount: 0.7 }); }
      liven(dt);
      wasGrounded = grounded;
      if (grounded && Math.abs(body.vx) > 170 && (patter -= dt) <= 0) { patter = 0.15; sparks.burst(EFFECT.patter, body.x - pose.face * 12, foot + 3); }
      Object.assign(pose, { x: body.x, foot, vx: body.vx, vy: body.vy, grounded, hurt: stun > 0, pound: pound > 0 });
      if (mode === 'won') {
        // A last hop onto the music box, then the key turns.
        if (modeTime === 0) { homeX = body.x; homeY = foot; }
        modeTime += dt;
        const u = clamp(modeTime / 0.55, 0, 1), spin = modeTime > 0.7;
        Object.assign(pose, { x: homeX + (goal.x - homeX) * u, foot: homeY + (goal.y + 90 - homeY) * u + Math.sin(u * Math.PI) * 70, vx: 0, vy: u < 0.5 ? 200 : -200, grounded: u >= 1, glide: false, hurt: false, pound: false });
        body.vx = body.vy = 0;
        body.x = pose.x;
        body.y = pose.foot + BODY_H / 2;
        if (spin) {
          pose.foot += Math.abs(Math.sin((modeTime - 0.7) * 7)) * 12;
          pose.face = Math.floor((modeTime - 0.7) / 0.28) % 2 ? -1 : 1;
          if (r.chance(dt * 4)) sparks.burst('confetti', goal.x + r.range(-60, 60), goal.y + 96, { amount: 0.4, scale: 0.8 });
        }
        if (modeTime > 2.7) finish(true);
      }
      if (mode === 'dead') {
        pose.asleep = true;
        pose.hurt = false;
        if (stun <= 0) body.vx = 0;
        if ((modeTime += dt) > 1.5) finish(false);
      }
      chick.step(pose, dt);
      chick.alpha = mode === 'fallen' ? 0 : invuln > 0 && mode === 'play' ? 1 - 0.45 * Math.min(1, invuln * 3) : 1;

      moveFoes(dt);
      chase(dt);
      touchThings(dt);
      moveCamera(dt);
      showSigns(dt);
      wall(dt);
    },
  });
  showHud();
  moveCamera(0, true);
  wall(0);
}

// ───────── Entry ─────────

/** Cut by tools/fonts.mjs to the characters used here; see fonts.json. */
/** `num`: the 0 of the Chinese font looks like a box. */
const FONTS = { num: 'fonts/sign.ttf', sign: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/sign-zh.ttf' } };

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { fonts: FONTS, images: IMAGES, sheets: SHEETS, sounds: SOUNDS, music: MUSIC },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    pound: { kind: 'button', label: 'Pound', keys: ['KeyJ', 'KeyX', 'Enter'] },
    jump: { kind: 'button', label: 'Jump', keys: ['Space', 'KeyZ'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    // Menus are tapped directly, so the touch pads would only cover them.
    title: { enter: enterTitle, controls: 'none' },
    play: { enter: enterPlay, controls: ['move', 'pound', 'jump'] },
    result: { enter: enterResult, controls: 'none' },
  },
});
