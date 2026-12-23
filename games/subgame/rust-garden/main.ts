// Rust Garden: a gardener with a seed cannon takes a glasshouse back from runaway pruning machines.
//
// A side-scrolling run-and-gun: run, jump, lie down, aim in eight directions, pick up seed weapons,
// beat the machine at the end of each stage. Being hit costs a heart and one level of the weapon.
import { fx, type ParticleDef } from '../../../engine/api/fx';
import { skin, type Face, type SkinStyle } from '../../../engine/api/skin';
import { defineGame, type Actor, type Ctx, type ShapeDef, type SheetDef, type TextDef } from '../../../engine/api/core';
import { platformer } from '../../../engine/api/platformer';
import { hear, MUSIC, SOUNDS } from './sounds';

const W = 960;
const H = 540;
const T = 48;

// ───────── Tuning ─────────

const RUN = 235;
/** Way covered in one step of the drawn hero, whose legs follow the way and not the clock. */
const STEP = 100;
const JUMP = 730;
const GRAVITY = 2000;
const FALL_MAX = 780;
const BODY_W = 26;
const BODY_H = 52;
const HEARTS = 5;
const SAFE_TIME = 1.8;
const COYOTE = 0.1;
const BUFFER = 0.12;

const PAL = {
  ink: '#1d2a2b', text: '#fdfbea', dim: '#b9cbbd', panel: '#17302bdd', panelLit: '#2c5a4c', accent: '#ff8a3d', gold: '#ffe066',
  heart: '#ff5470', heartOff: '#3c4f49',
  straw: '#f6d57e', strawDark: '#d9a944', skin: '#f5c39b', hair: '#4a2a22', shirt: '#fffaf0', denim: '#2f6fe0', denimDark: '#214fa8',
  boot: '#5b3a29', gun: '#3fae5a', gunDark: '#23753b', brass: '#e7b04b',
  rust: '#cf5a2e', rustDark: '#8d3a22', rustLight: '#ee8a50', steel: '#5b6b78', steelDark: '#37444f', steelLight: '#a9b9c2',
  lamp: '#ffe25c', lampHot: '#ff4d4d',
  pea: '#d9ff5e', fan: '#ffd84a', nut: '#b8743a', beam: '#7dffb0', white: '#ffffff',
  shot: '#ff2f6d', shotCore: '#ffffff', steam: '#f2f7f4',
  leaf: '#6fbf4a', leafDark: '#3f8a3c', flower: '#ff9ec4',
};

/** Colours of one stage. */
interface Theme { sky: string[]; frame: string; far: string; near: string; soil: string; soilDeep: string; top: string; lip: string; deck: string; deckDark: string }

const THEMES: Theme[] = [
  { sky: ['#8fd3d6', '#a5dfd6', '#bdeada', '#d6f3df', '#ecfae6'], frame: '#f7fffb', far: '#86c9ae', near: '#55a68a', soil: '#6b4a35', soilDeep: '#523626', top: '#8ed04e', lip: '#5f9c3a', deck: '#e9efe9', deckDark: '#8aa39a' },
  { sky: ['#2c2136', '#432a3f', '#5e3444', '#824245', '#a85a45'], frame: '#c98a5a', far: '#5b3340', near: '#3b2433', soil: '#57494f', soilDeep: '#40343b', top: '#a89a94', lip: '#75686a', deck: '#d79a56', deckDark: '#7b4c33' },
];

// ───────── Text ─────────

type Lang = 'ja' | 'en' | 'zh';
type Words = Record<Lang, string>;

const TEXT = {
  title: { ja: 'サビの庭', en: 'Rust Garden', zh: '铁锈花园' },
  tagline: { ja: '暴走した剪定機械から、温室をとりもどせ。', en: 'Take the glasshouse back from the runaway machines.', zh: '从失控的修剪机器手里，夺回温室。' },
  pick: { ja: 'ステージをえらんでスタート', en: 'Choose a stage', zh: '选择关卡开始' },
  keys: { ja: '移動：矢印 / WASD　ジャンプ：Space　うつ：J / X　止まってねらう：K / C', en: 'Move: arrows / WASD   Jump: Space   Fire: J / X   Stand and aim: K / C', zh: '移动：方向键 / WASD　跳跃：空格　射击：J / X　站定瞄准：K / C' },
  pad: { ja: '移動：左スティック　うつ：A　ジャンプ：X　止まってねらう：B', en: 'Move: left stick   Fire: A   Jump: X   Stand and aim: B', zh: '移动：左摇杆　射击：A　跳跃：X　站定瞄准：B' },
  touch: { ja: '左のスティックで移動、右のボタンでジャンプ・うつ・ねらう', en: 'Stick on the left to move, buttons on the right to jump, fire and aim', zh: '左边摇杆移动，右边按钮跳跃、射击、瞄准' },
  locked: { ja: 'まだ行けない', en: 'Locked', zh: '尚未开放' },
  best: { ja: '最高', en: 'Best', zh: '最高' },
  paused: { ja: 'ひとやすみ', en: 'Paused', zh: '暂停' },
  resume: { ja: 'つづける', en: 'Resume', zh: '继续' },
  restart: { ja: '最初から', en: 'Restart', zh: '重新开始' },
  toTitle: { ja: 'タイトルへ', en: 'Title', zh: '回标题' },
  next: { ja: 'つぎへ', en: 'Next', zh: '下一关' },
  again: { ja: 'もう一度', en: 'Play again', zh: '再来一次' },
  goOn: { ja: '芽の旗から', en: 'Continue', zh: '从旗子继续' },
  revive: { ja: '広告で復活', en: 'Ad: revive', zh: '看广告复活' },
  rank: { ja: 'ランキング', en: 'Ranking', zh: '排行榜' },
  won: { ja: '花がもどった', en: 'The flowers are back', zh: '花又开了' },
  lost: { ja: '倒れてしまった', en: 'Knocked down', zh: '倒下了' },
  lostTip: { ja: '弾は、伏せるかジャンプでよけられる。', en: 'Lie down or jump to let shots pass.', zh: '趴下或跳起来，都能躲开子弹。' },
  ending: { ja: '機械は止まり、庭はまた静かに育ちはじめた。', en: 'The machines fell silent, and the garden began to grow again.', zh: '机器停了下来，花园又安静地生长起来。' },
  newBest: { ja: '新記録', en: 'New best', zh: '新纪录' },
  kills: { ja: 'たおした数', en: 'Machines', zh: '击倒' },
  time: { ja: 'タイム', en: 'Time', zh: '用时' },
  hits: { ja: '受けたダメージ', en: 'Hits taken', zh: '被击中' },
  sec: { ja: '秒', en: 's', zh: '秒' },
  warning: { ja: '大型機械 接近', en: 'BIG MACHINE AHEAD', zh: '大型机器接近' },
  flag: { ja: 'ここから再開できる', en: 'Checkpoint', zh: '已记录位置' },
} as const;

const STAGE_NAMES: Words[] = [
  { ja: '朝の温室', en: 'Morning Glasshouse', zh: '清晨温室' },
  { ja: 'ボイラー棟', en: 'Boiler House', zh: '锅炉房' },
];
const BOSS_NAMES: Words[] = [
  { ja: '刈込機 ガリガリ', en: 'Hedge Crusher', zh: '绿篱粉碎机' },
  { ja: '総管理機 ミズマキ', en: 'The Overwaterer', zh: '浇水总机' },
];
const WEAPON_NAMES: Words[] = [
  { ja: 'マメ', en: 'Pea', zh: '豌豆' },
  { ja: '花粉', en: 'Pollen', zh: '花粉' },
  { ja: 'クルミ', en: 'Walnut', zh: '核桃' },
  { ja: 'つる', en: 'Vine', zh: '藤光' },
];

const HINTS: Words[] = [
  { ja: 'うちっぱなしでOK　上下でねらいを変える', en: 'Hold fire. Up and down change your aim', zh: '按住就能连射，上下改变瞄准方向' },
  { ja: 'ジャンプ中は真下にもうてる', en: 'In the air you can also shoot straight down', zh: '跳在空中可以向正下方射击' },
  { ja: '空とぶサヤをうつと、種の武器が出る', en: 'Shoot flying pods for seed weapons', zh: '打掉飞行豆荚，会掉出种子武器' },
  { ja: '止まって下をおすと伏せる', en: 'Stand still and press down to lie flat', zh: '站住按下，可以趴下' },
  { ja: '下＋ジャンプで足場からおりる', en: 'Down + jump drops through walkways', zh: '下 + 跳跃，可以从走道落下' },
  { ja: '蒸気は止まったすきに通りぬける', en: 'Pass the steam while it is off', zh: '趁蒸汽停下时通过' },
];

function langOf(ctx: Ctx): Lang {
  const l = ctx.platform.lang.slice(0, 2);
  return l === 'ja' || l === 'zh' ? l : 'en';
}

// ───────── Stages ─────────
//
// A stage is a list of segments from left to right: [width, ground height, things], in tiles.
// Ground height 0 is a pit. A thing is "<kind><column>,<height>,<extra>,<extra2>"; the column counts
// from the segment's left edge, the height from its ground (in a pit, from the ground before it).
//   @ start   C checkpoint   B boss arena (20 tiles from here)   h hint, extra is the index
//   = walkway, extra is its length   x / y moving walkway, extra is the reach   j steam jet, extra is its delay
//   r roller   w shear walker   t sprinkler turret   d watering drone
//   c flying pod, extra is what it drops (1 pollen, 2 walnut, 3 vine, 0 heart)
//   W wave: extra is the kind (0 roller, 1 walker, 2 drone), extra2 the number
//   p tall plant   q flower pot   v pipe

type Segment = [number, number, string];
interface Stage { par: number; segments: Segment[] }

const STAGES: Stage[] = [
  {
    par: 130,
    segments: [
      [16, 3, '@3 p1 h7,4,0 q9 r12 r14'],
      [8, 4, 'd6,3 p6 h4,4,1'],
      [13, 3, 'c5,4,1 h5,5.6,2 p1 r8 q7'],
      [2, 0, ''],
      [15, 3, '=3,2.2,4 t9 p13 w12'],
      [5, 0, '=1,1,3 d3,4.5'],
      [12, 4, 'w6 t9 q2 p4 h2,4,3'],
      [10, 3, 'C3 p6 q8'],
      [18, 3, 'W2,0,0,6 =5,2.2,4 =10,4.2,4 t12,4.2 p1 p15'],
      [6, 0, 'x2.5,0.8,1.4'],
      [13, 5, 'w5 t9 c6,3.8,2 w11 p2'],
      [11, 3, 'r3 r5 r7 q9 d8,4.4'],
      [4, 0, '=1,1,2'],
      [18, 3, 'W3,0,1,3 =4,2.2,3 =9,2.2,3 =13,4.2,3 c12,6,3 q2'],
      [8, 3, 'C3 c5,4,0 p6'],
      [22, 3, 'B1 =4,2.3,4 =12,2.3,4'],
    ],
  },
  {
    par: 160,
    segments: [
      [14, 3, '@3 v1 c8,4,1 r11 v12'],
      [10, 3, 'j3,0,0 j6,0,0.8 h4,4.4,5 t9'],
      [6, 0, '=0.5,1,2 =3.5,2.4,2 d3,5'],
      [12, 5, 'w5 w9 v3 d7,4.2'],
      [9, 7, '=-5,-0.6,3 t6 v2 c4,3.6,2'],
      [8, 0, 'x2,0,1.5 x6,-1.6,1.5 d4,3.4'],
      [12, 5, 'C2 v4 j7,0,0 j9,0,0.6 r11'],
      [18, 3, 'W2,0,2,3 =3,2.2,4 =8,4.2,4 =13,2.2,3 t9,4.2 v1 v16 h4,4.6,4'],
      [6, 0, 'y1.5,1,1.6 y4.5,2.6,1.6'],
      [12, 7, 'w5 t10 v2 c6,3.6,3'],
      [7, 4, 'j2,0,0 j5,0,0.9 r4'],
      [16, 3, 'W2,0,1,4 =4,2.2,4 =10,2.2,4 d8,4.4 v7'],
      [5, 0, 'x2,0.8,1.2 d2,4.8'],
      [10, 5, 't4 t8 w6 q2 =3,2.2,4'],
      [9, 3, 'C3 c6,4,0 c8,4.4,1 v1'],
      [22, 3, 'B1 =3,2.3,4 =13,2.3,4'],
    ],
  },
];

interface Thing { kind: string; x: number; y: number; extra: number; more: number }
interface Block { x: number; w: number; top: number }

/** Turn a stage into world pixels. It starts at x = 0 and y = 0 is its lowest line. */
function layout(stage: Stage): { blocks: Block[]; things: Thing[]; width: number } {
  const blocks: Block[] = [], things: Thing[] = [];
  let col = 0, base = 3;
  for (const [w, g, text] of stage.segments) {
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

/** Every text has a dark rim and a small shadow, so it reads well on bright glass and on dark steel alike. */
function inked(size: number): Pick<TextDef, 'outline' | 'shadow' | 'font'> {
  return { font: 'sign', outline: { color: '#12302a', width: Math.max(2, Math.round(size * 0.11)) }, shadow: { color: '#06181480', dy: -Math.max(1, Math.round(size * 0.07)) } };
}

function label(ctx: Ctx, x: number, y: number, text: string, size: number, color: string, layer = 60, more: Partial<TextDef> = {}): Actor {
  return ctx.world.spawn({ x, y, text: { text, size, color, align: 'center', ...inked(size), ...more }, layer });
}

/** Green enamel, brass rims and rust orange, like the fittings of the greenhouse. */
const BRASS = { color: '#e7b04b', width: 3 };
const ENAMEL_FACES: Record<string, Face> = {
  panel: { color: '#2d7159', color2: '#173f35', radius: 20, border: { color: '#e7b04b', width: 4 }, edge: 7, edgeColor: '#0c2620', gloss: 0.08, shadow: { color: '#0a201a80', dy: 8, blur: 16 } },
  main: { color: '#ffa04e', color2: '#e2602a', radius: 16, edge: 7, edgeColor: '#8d3a22', gloss: 0.3, border: { color: '#ffe3a8', width: 3 }, shadow: { color: '#0a201a70', dy: 5, blur: 9 } },
  side: { color: '#4f9a78', color2: '#2b6650', radius: 16, edge: 7, edgeColor: '#133a2e', gloss: 0.25, border: BRASS, shadow: { color: '#0a201a70', dy: 5, blur: 9 } },
  plate: { edge: 0, color: '#2f6b57', color2: '#16382f', radius: 22, gloss: 0.18, border: { color: '#e7b04b', width: 2 }, shadow: { color: '#0a201a60', dy: 3, blur: 6 } },
  round: { edge: 0, color: '#2f6b57', color2: '#16382f', radius: 26, gloss: 0.25, border: { color: '#e7b04b', width: 2 }, shadow: { color: '#0a201a60', dy: 3, blur: 6 } },
  /** A wooden plant label for the hints. */
  sign: { color: '#c98f56', color2: '#a06a38', radius: 9, edge: 4, edgeColor: '#5b3a29', gloss: 0.08, border: { color: '#6e4527', width: 2 }, shadow: { color: '#0a201a60', dy: 4, blur: 8 } },
  groove: { edge: 0, color: '#0b1f1a', color2: '#1b3d34', radius: 12, border: { color: '#e7b04b', width: 2 } },
  fill: { edge: 0, border: { color: '#ffffff40', width: 1 }, color: '#ff8f7a', color2: '#d42a3c', radius: 6, gloss: 0.4 },
  choice: { edge: 0, color: '#ffe06640', color2: '#ffe06640', radius: 22, border: { color: '#fff3c0', width: 4 }, shadow: { color: '#ffe066b0', dy: 0, blur: 12 } },
};
/** The same faces for the engine's own windows (pause). */
const ENAMEL: SkinStyle = {
  font: 'sign',
  panels: ENAMEL_FACES, panel: ENAMEL_FACES.panel,
  button: { ...ENAMEL_FACES.side, text: { size: 25, color: '#fffbe0', ...inked(25) } },
  buttons: { primary: { ...ENAMEL_FACES.main } },
  controls: {
    button: { text: { size: 20, ...inked(20) } },
    buttons: {
      fire: { label: { ja: 'うつ', en: 'Fire', zh: '射击' } },
      jump: { label: { ja: 'ジャンプ', en: 'Jump', zh: '跳跃' } },
      lock: { label: { ja: 'ねらう', en: 'Aim', zh: '瞄准' } },
    },
  },
  dialog: { title: { size: 38, color: '#fffbe0', ...inked(38) }, text: { size: 20, color: '#cfe6d6', ...inked(20) } },
};

/** One piece of the enamel set at a place. */
function enamel(ctx: Ctx, style: string, x: number, y: number, width: number, height: number, layer: number): Actor {
  return skin(ctx, ENAMEL).panel({ x, y, width, height, style, layer });
}

// ───────── Pictures ─────────
//
// Everything has a look made of shapes. Naming a picture in READY switches that one thing to
// its file in assets/; the others keep their shapes. art.md lists size and content of each file.

const READY: string[] = [
  'hero', 'roller', 'walker', 'drone', 'gun', 'turret', 'pod', 'boss1', 'boss1_saw', 'boss2',
  'boss2_pod', 'seed_pollen', 'seed_walnut', 'seed_vine', 'heart', 'plant', 'pot', 'pipe', 'flag_off', 'flag_on',
  'sky1', 'sky2', 'far1', 'far2', 'near1', 'near2',
  'shot_pea', 'shot_pollen', 'shot_walnut', 'shot_vine', 'shot_enemy', 'shot_drop', 'soil1', 'soil2', 'deck1', 'deck2'];

/** Display size of every picture (of one frame for a sheet). The files may be larger, for sharp screens. */
const SIZE: Record<string, [number, number]> = {
  hero: [96, 96], roller: [72, 60], walker: [80, 88], drone: [80, 64],
  gun: [64, 32], turret: [64, 64], pod: [64, 48], boss1: [240, 170], boss1_saw: [72, 72], boss2: [260, 150], boss2_pod: [72, 72],
  seed_pollen: [44, 44], seed_walnut: [44, 44], seed_vine: [44, 44], heart: [40, 40],
  plant: [120, 190], pot: [64, 72], pipe: [72, 200], flag_off: [48, 100], flag_on: [48, 100],
  sky1: [1000, 580], sky2: [1000, 580], far1: [1560, 420], far2: [1600, 420], near1: [1710, 330], near2: [1820, 330], soil1: [48, 130], soil2: [48, 162], deck1: [144, 30], deck2: [144, 30],
  shot_pea: [28, 28], shot_pollen: [28, 28], shot_walnut: [32, 32], shot_vine: [76, 26], shot_enemy: [36, 36], shot_drop: [34, 34],
};

/** Sheet files are drawn this many times larger than they show. */
const SHEET_SCALE = 2;

const cell = (name: string): { frameWidth: number; frameHeight: number } => ({ frameWidth: SIZE[name][0] * SHEET_SCALE, frameHeight: SIZE[name][1] * SHEET_SCALE });
const once = (...frames: number[]): { frames: number[]; fps: number } => ({ frames, fps: 1 });
const ALL_SHEETS: Record<string, SheetDef> = {
  // 16 columns of ground in five rows: middle, left ends, right ends. cut-ground.py makes them from ground1.png and ground2.png.
  ...Object.fromEntries(['soil1', 'soil2'].map((n) => [n, { file: n + '.png', ...cell(n), anims: Object.fromEntries(Array.from({ length: 80 }, (_, i) => ['g' + i, once(i)])) }])),
  hero: {
    file: 'hero.png', ...cell('hero'),
    anims: { idle: once(0), lie: once(2), hurt: once(3), jump: once(12), fall: once(13), win: { frames: [14, 15], fps: 3 },
      // One step: foot down, standing on it, passing, push off, flight. steady-run.py keeps head and hands in place.
      ...Object.fromEntries([4, 10, 5, 6, 7].map((n, i) => ['run' + i, once(n)])) },
  },
  roller: { file: 'roller.png', ...cell('roller'), anims: { move: { frames: [0, 1, 2, 3], fps: 12 } } },
  walker: { file: 'walker.png', ...cell('walker'), anims: { move: { frames: [0, 1, 2, 3], fps: 8 }, stand: once(1) } },
  drone: { file: 'drone.png', ...cell('drone'), anims: { move: { frames: [0, 1], fps: 14 } } },
};
const SHEETS: Record<string, SheetDef> = Object.fromEntries(Object.entries(ALL_SHEETS).filter(([n]) => READY.includes(n)));
const IMAGES: Record<string, string> = Object.fromEntries(Object.keys(SIZE).filter((n) => READY.includes(n) && !ALL_SHEETS[n]).map((n) => [n, n + '.png']));

/** A picture, or the first frame of a sheet, at its display size. */
function picture(ctx: Ctx, name: string, x: number, y: number, layer: number, tags: string[] = []): Actor {
  const [width, height] = SIZE[name];
  return ctx.world.spawn({ x, y, layer, tags, size: { width, height }, ...(SHEETS[name] ? { sheet: { name } } : { image: name }) });
}

/** The surface lies this far under the upper edge of a ground tile. */
const TILE_ABOVE = 20;
/** The flat colours in which the ground tiles of the two stages end. */
const SOIL_END = ['#422716', '#35262c'];

/** One column of ground, 48 wide, with its surface at `top`. `end`: 1 the left end of a piece, 2 the right end. */
function groundTile(ctx: Ctx, stage: number, x: number, top: number, column: number, end = 0): Actor {
  const name = 'soil' + (stage + 1), a = picture(ctx, name, x, top + TILE_ABOVE - SIZE[name][1] / 2, 1);
  a.play('g' + ((end && end * 2 - 1 + (Math.abs(column) % 2)) * 16 + (((column % 16) + 16) % 16)));
  return a;
}

/** Ground across the whole screen, for the title and the result. */
function groundFloor(ctx: Ctx, stage: number): void {
  if (!SHEETS['soil' + (stage + 1)]) {
    put(ctx, 0, -245, 0, rect(W + 20, 60, THEMES[stage].soil));
    put(ctx, 0, -218, 1, rect(W + 20, 12, THEMES[stage].top));
  } else for (let i = -10; i <= 10; i++) groundTile(ctx, stage, i * T, -212, i);
}

/** The feet stand this far above the bottom edge of a sheet frame. */
const FEET_LINE = 4;

/** One piece of a look: offset from the thing's origin (feet or centre), shape, angle and a role for motion. */
type Piece = [number, number, ShapeDef, number?, string?];

/** Something drawn either as a set of shapes or, once its picture exists, as that picture. */
class Look {
  readonly parts: { a: Actor; ox: number; oy: number; rot: number; role: string }[] = [];
  readonly drawn: boolean;
  private anim = '';
  /** `foot` tells that the origin is at the feet, so a picture is lifted by half its height. */
  constructor(ctx: Ctx, name: string, layer: number, pieces: Piece[], foot: boolean, tags: string[] = []) {
    const sheet = SHEETS[name];
    this.drawn = Boolean(sheet || IMAGES[name]);
    if (this.drawn) {
      const a = picture(ctx, name, 0, 0, layer, tags);
      this.parts.push({ a, ox: 0, oy: foot ? a.height / 2 - (sheet ? FEET_LINE : 0) : 0, rot: 0, role: 'picture' });
      if (sheet) this.play(Object.keys(sheet.anims!)[0]);
    } else pieces.forEach(([ox, oy, shape, rot = 0, role = ''], i) => {
      this.parts.push({ a: put(ctx, 0, 0, layer + i * 0.001, shape, rot, i ? [] : tags), ox, oy, rot, role });
    });
  }
  play(anim: string): void {
    if (!this.drawn || anim === this.anim) return;
    this.anim = anim;
    this.parts[0].a.play(anim);
  }
  /** Put the whole thing somewhere; `move` may shift single pieces by their role. */
  place(x: number, y: number, face = 1, angle = 0, sx = 1, sy = 1, move?: (role: string) => [number, number, number] | null): void {
    const c = Math.cos((angle * Math.PI) / 180), s = Math.sin((angle * Math.PI) / 180);
    for (const p of this.parts) {
      const m = p.role && move ? move(p.role) : null;
      const ox = (p.ox + (m ? m[0] : 0)) * sx, oy = (p.oy + (m ? m[1] : 0)) * sy;
      p.a.x = x + face * (ox * c - oy * s);
      p.a.y = y + ox * s + oy * c;
      p.a.angle = face * (p.rot + (m ? m[2] : 0) + angle);
      p.a.scaleX = sx * (this.drawn ? face : 1);
      p.a.scaleY = sy;
    }
  }
  set alpha(v: number) { for (const p of this.parts) p.a.alpha = v; }
  set visible(v: boolean) { for (const p of this.parts) p.a.visible = v; }
  kill(): void { for (const p of this.parts) p.a.kill(); }
}


/** Load every sound early, silently, so the first shot is not late. */
function warmSounds(ctx: Ctx): void {
  for (const name of Object.keys(SOUNDS)) ctx.audio.play(name, { volume: 0 });
}

const SAVE = 'progress';
interface Progress { cleared: number; best: number[]; medals: string[] }

function loadProgress(ctx: Ctx): Progress {
  const p = ctx.save.get<Progress | null>(SAVE, null);
  if (p && Array.isArray(p.best) && Array.isArray(p.medals)) return p;
  return { cleared: 0, best: STAGES.map(() => 0), medals: STAGES.map(() => '') };
}

// ───────── Effects ─────────

/** The effects of this game, on top of the engine's ready-made ones. */
const EFFECT = {
  /** A machine bursting: flash and fire, then scraps of rust and steel falling, smoke last. */
  wreck: [
    { look: 'soft', count: 1, life: 0.18, size: [70, 130], color: '#ffffff', alpha: [0.95, 0] },
    { look: 'soft', count: [12, 15], life: [0.3, 0.6], speed: [50, 230], drag: 3, area: 12, size: [48, 8], color: ['#fff3b0', '#ffc23a', '#ff7a2e', '#b8391e'], alpha: [1, 0.9, 0] },
    { look: 'shard', count: [7, 9], life: [0.6, 1], speed: [180, 430], angle: 90, spread: 220, gravity: 900, size: [17, 12], color: ['#cf5a2e', '#8d3a22', '#a9b9c2', '#5b6b78'], pickColor: true, alpha: [1, 1, 0], spin: [200, 600] },
    { look: 'smoke', count: [4, 6], life: [0.7, 1.2], speed: [20, 80], drag: 1.5, gravity: -60, area: 16, size: [36, 96], color: ['#7b6f6a', '#4f4a4c'], alpha: [0, 0.5, 0.3, 0], spin: [10, 40], delay: 0.06 },
  ],
  /** A seed striking metal. */
  strike: [
    { look: 'soft', count: 1, life: 0.1, size: [26, 40], color: '#ffffff', alpha: [0.9, 0] },
    { look: 'spark', count: [3, 5], life: [0.12, 0.26], speed: [140, 340], drag: 3, size: [28, 8], color: ['#fff6c8', '#ffc23a'], face: 'flight' },
  ],
  muzzle: { look: 'soft', count: 1, life: 0.09, size: [34, 14], sizeVary: 0.2, color: '#ffffff', alpha: [0.9, 0] },
  /** Leaves and petals for good moments. */
  bloom: [
    { look: 'soft', count: 1, life: 0.35, size: [50, 150], color: '#fff3b0', alpha: [0.6, 0] },
    { look: 'leaf', count: [14, 18], life: [0.9, 1.6], speed: [120, 330], angle: 90, spread: 220, drag: 1.8, gravity: 220, size: [22, 16], color: ['#ff9ec4', '#ff5f9a', '#8ed04e', '#ffe066'], pickColor: true, alpha: [1, 1, 0], spin: [80, 260] },
  ],
  /** A clay pot breaking: shards, earth and the leaves that grew in it. */
  crock: [
    { look: 'shard', count: [9, 12], life: [0.6, 1], speed: [120, 330], angle: 90, spread: 200, gravity: 950, area: 14, size: [19, 13], color: ['#e07a48', '#c9582f', '#8d3a22'], pickColor: true, alpha: [1, 1, 0], spin: [160, 500] },
    { look: 'leaf', count: [10, 13], life: [0.8, 1.4], speed: [70, 230], angle: 90, spread: 200, drag: 1.6, gravity: 200, area: 20, size: [20, 14], color: ['#8ed04e', '#5fae35', '#3f8a2c'], pickColor: true, alpha: [1, 1, 0], spin: [80, 240] },
  ],
  /** Leaves and a petal shaken out of a plant. */
  rustle: { look: 'leaf', count: [2, 4], life: [0.7, 1.2], speed: [30, 110], angle: 90, spread: 220, drag: 1.6, gravity: 130, area: 18, size: [16, 12], color: ['#8ed04e', '#5fae35', '#ff9ec4'], pickColor: true, alpha: [1, 1, 0], spin: [60, 200] },
  /** What a seed leaves behind it in the air. */
  wake: { look: 'soft', count: 1, life: [0.18, 0.3], speed: 0, size: [15, 2], color: '#d8ff7a', alpha: [0.55, 0] },
  /** The gun of a machine going off. */
  spit: [
    { look: 'soft', count: 1, life: 0.14, size: [44, 16], color: '#ffd08a', alpha: [0.9, 0] },
    { look: 'smoke', count: [2, 3], life: [0.3, 0.6], speed: [20, 70], angle: 90, spread: 160, drag: 2, size: [14, 36], color: '#7b6f6a', alpha: [0.4, 0], spin: [10, 40] },
  ],
  /** A machine is about to fire: a light that swells where the shot will come from, never a flash. */
  warn: [
    { look: 'soft', count: 1, life: 0.6, size: [34, 130], sizeVary: 0, color: '#ff8a3a', alpha: [0.3, 0.75, 0.9, 0] },
    { look: 'soft', count: 1, life: 0.6, size: [16, 56], sizeVary: 0, color: '#fff3b0', alpha: [0.4, 0.9, 1, 0] },
  ],
  /** Dust under running boots. */
  tread: { look: 'smoke', count: 1, life: [0.3, 0.5], speed: [15, 45], angle: 90, spread: 80, drag: 2, area: 4, size: [10, 26], color: '#c9b48e', alpha: [0.32, 0.18, 0], spin: [10, 40] },
  splat: { look: 'drop', count: [4, 6], life: [0.2, 0.4], speed: [80, 220], angle: 90, spread: 140, gravity: 700, size: [12, 5], color: '#8ed04e', face: 'flight' },
  steam: { look: 'smoke', count: 1, life: [0.45, 0.75], speed: [60, 170], angle: 90, spread: 50, drag: 1, area: 10, size: [24, 62], color: '#f2f7f4', alpha: [0, 0.55, 0.3, 0], spin: [10, 50] },
  exhaust: { look: 'smoke', count: 1, life: [0.5, 0.9], speed: [20, 80], angle: 90, spread: 70, drag: 1, size: [22, 64], color: ['#8a7f7a', '#57504f'], alpha: [0, 0.5, 0], spin: [10, 50] },
  spray: { look: 'drop', count: [2, 3], life: [0.3, 0.6], speed: [120, 290], angle: 90, spread: 150, gravity: 900, size: [15, 7], color: ['#e8f8ff', '#7cc8f0'], face: 'flight' },
} satisfies Record<string, ParticleDef | ParticleDef[]>;

// ───────── The gardener ─────────

interface HeroPose { x: number; foot: number; face: number; vx: number; vy: number; grounded: boolean; lying: boolean; aim: number; hurt: boolean; win?: boolean }

class Hero {
  private body: Look;
  private gun: Look;
  private t = 0;
  /** Height of the cannon above the feet; the drawn hero holds the hands higher. */
  private get grip(): number { return this.body.drawn ? 35 : 28; }
  private run = 0;
  private stride = 0;
  private kick = 0;
  private aim = 0;
  private lean = 0;
  sx = 1;
  sy = 1;

  constructor(ctx: Ctx) {
    this.body = new Look(ctx, 'hero', 10, [
      [-7, 9, rect(11, 18, PAL.denimDark, 4), 0, 'legB'], [-5, 2, rect(15, 7, PAL.boot, 3), 0, 'legB'],
      [6, 9, rect(11, 18, PAL.denim, 4), 0, 'legA'], [8, 2, rect(15, 7, PAL.boot, 3), 0, 'legA'],
      [-13, 30, rect(10, 20, PAL.leafDark, 4), 0, 'top'],
      [0, 27, rect(24, 24, PAL.shirt, 7), 0, 'top'], [0, 21, rect(25, 16, PAL.denim, 5), 0, 'top'],
      [5, 32, rect(4, 13, PAL.denim, 1), 0, 'top'], [-5, 32, rect(4, 13, PAL.denim, 1), 0, 'top'],
      [-10, 46, rect(12, 18, PAL.hair, 6), 0, 'head'], [1, 48, rect(24, 22, PAL.skin, 9), 0, 'head'],
      [8, 48, rect(4, 7, PAL.ink, 2), 0, 'head'], [5, 42, rect(6, 3, '#ef9d86', 1), 0, 'head'],
      [-3, 55, rect(18, 6, PAL.hair, 3), 0, 'head'],
      [0, 59, rect(44, 6, PAL.strawDark, 3), 4, 'head'], [-1, 60, rect(44, 5, PAL.straw, 2), 4, 'head'],
      [-2, 66, rect(24, 13, PAL.straw, 6), 4, 'head'], [-2, 62, rect(25, 4, PAL.accent, 1), 4, 'head'],
    ], true, []);
    this.gun = new Look(ctx, 'gun', 10.5, [
      [4, 0, rect(26, 12, PAL.gunDark, 4)], [6, 1, rect(24, 8, PAL.gun, 3)], [26, 0, rect(22, 9, PAL.gun, 3)],
      [37, 0, rect(8, 15, PAL.brass, 3)], [0, 9, circle(8, PAL.lamp)], [0, 9, circle(5, PAL.leaf)],
      [10, -5, circle(5, PAL.skin)], [-6, -3, circle(5, PAL.skin)],
    ], false);
  }

  /** Where shots leave the cannon. */
  muzzle(p: HeroPose): { x: number; y: number } {
    const a = (p.aim * Math.PI) / 180;
    return { x: p.x + Math.cos(a) * p.face * 40, y: p.foot + (p.lying ? 13 : this.grip + 3) + Math.sin(a) * 40 };
  }

  recoil(): void { this.kick = 1; }

  set alpha(v: number) { this.body.alpha = v; this.gun.alpha = v; }

  step(p: HeroPose, dt: number): void {
    this.t += dt;
    const speed = Math.min(1, Math.abs(p.vx) / RUN);
    this.run += dt * speed * 17;
    this.stride = speed > 0.1 ? (this.stride + (Math.abs(p.vx) * dt) / STEP) % 1 : 0;
    this.kick *= Math.exp(-18 * dt);
    this.sx += (1 - this.sx) * ease(14, dt);
    this.sy += (1 - this.sy) * ease(14, dt);
    this.aim += (p.aim - this.aim) * ease(30, dt);
    const wantLean = p.hurt ? 9 : p.grounded ? -4 * speed + (p.aim > 60 ? 3 : 0) + this.kick * 2 : clamp(p.vy * 0.012, -7, 6);
    this.lean += (wantLean - this.lean) * ease(12, dt);
    const breath = Math.sin(this.t * 3) * 0.8, moving = p.grounded && speed > 0.1;
    const bob = !moving ? breath : this.body.drawn ? 0.7 - 0.7 * Math.cos(this.stride * 2 * Math.PI) : Math.sin(this.run) ** 2 * 1.4;
    if (this.body.drawn) {
      this.body.play(p.win ? 'win' : p.hurt ? 'hurt' : p.lying ? 'lie' : !p.grounded ? (p.vy > 0 ? 'jump' : 'fall') : speed > 0.1 ? 'run' + Math.floor(this.stride * 5) : 'idle');
      if (!moving && p.grounded && !p.lying) this.sy += Math.sin(this.t * 2.4) * 0.0022;
      this.body.place(p.x, p.foot + (moving && !p.lying ? bob : 0), p.face, p.lying || p.win ? 0 : this.lean, this.sx, this.sy);
    } else this.body.place(p.x, p.foot, p.face, p.hurt ? 14 : 0, this.sx, this.sy, (role) => {
      if (p.lying) {
        // Flat on the ground: legs stretched back, head low.
        if (role === 'legA' || role === 'legB') return [-26, 1, -84];
        return role === 'head' ? [6, -33, 0] : [-6, -17, -62];
      }
      if (role === 'legA' || role === 'legB') {
        const phase = this.run + (role === 'legA' ? 0 : Math.PI);
        if (!p.grounded) return role === 'legA' ? [3, 6, 24] : [-4, 3, -30];
        return speed > 0.1 ? [Math.sin(phase) * 9, Math.max(0, Math.cos(phase)) * 6, Math.sin(phase) * 28] : null;
      }
      return role === 'head' ? [this.aim * 0.03, bob * 1.2, this.aim * 0.12] : [0, bob, p.grounded ? -speed * 4 : 0];
    });
    const a = (this.aim * Math.PI) / 180, back = this.kick * 7;
    this.gun.place(p.x + p.face * (4 - Math.cos(a) * back), p.foot + (p.lying ? 13 : this.grip + bob) - Math.sin(a) * back, p.face, this.aim);
  }
}

// ───────── Backdrop ─────────

/** Layers that move slower than the camera. Call the result after moving the camera. */
function backdrop(ctx: Ctx, stage: number): (dt: number) => void {
  const th = THEMES[stage], n = stage + 1;
  const fixed: { a: Actor; x: number; y: number }[] = [];
  const far: { a: Actor; x: number; y: number; k: number; span: number; spin: number }[] = [];
  const motes: { a: Actor; x: number; y: number; v: number; p: number }[] = [];
  const r = ctx.random;
  const pin = (x: number, y: number, layer: number, shape: ShapeDef, angle = 0): void => { fixed.push({ a: put(ctx, x, y, layer, shape, angle), x, y }); };
  const drift = (x: number, y: number, layer: number, shape: ShapeDef, k: number, span: number, angle = 0, spin = 0): void => {
    far.push({ a: put(ctx, x, y, layer, shape, angle), x, y, k, span, spin });
  };
  const strip = (name: string, y: number, layer: number, k: number): boolean => {
    if (!IMAGES[name]) return false;
    // Two copies of a wide repeating picture take turns, so there is never a gap.
    for (const i of [0, 1]) {
      const a = picture(ctx, name, 0, y, layer);
      far.push({ a, x: i * a.width, y, k, span: a.width * 2, spin: 0 });
    }
    return true;
  };

  if (IMAGES['sky' + n]) fixed.push({ a: picture(ctx, 'sky' + n, 0, 0, -100), x: 0, y: 0 });
  else th.sky.forEach((c, i) => { const top = H / 2 + 20 - i * 105, h = top + H / 2 + 20; pin(0, top - h / 2, -100 + i, rect(W + 40, h, c)); });

  if (stage === 0) {
    // Morning light, the ribs of the glass roof, rows of hedges and palms.
    if (!strip('far1', -60, -90, 0.12)) {
      drift(250, 150, -91, circle(74, '#fffbe0'), 0, 1300);
      for (let i = 0; i < 6; i++) {
        const x = i * 260;
        drift(x, 0, -88, rect(9, 620, th.frame), 0.16, 1560);
        drift(x + 65, 205, -88, rect(180, 7, th.frame), 0.16, 1560, 38);
        drift(x + 195, 205, -88, rect(180, 7, th.frame), 0.16, 1560, -38);
        drift(x + 130, 100, -88, rect(262, 5, th.frame), 0.16, 1560);
      }
      for (let i = 0; i < 9; i++) drift(i * 170, -210 + ((i * 37) % 60), -80, circle(100 + ((i * 29) % 40), th.far), 0.3, 1530);
    }
    if (!strip('near1', -200, -70, 0.5)) for (let i = 0; i < 9; i++) {
      const x = i * 190, h = 150 + ((i * 53) % 110);
      drift(x, -300 + h / 2, -70, rect(10, h, th.near, 4), 0.5, 1710);
      for (const q of [-62, -28, 28, 62]) drift(x + q * 0.6, -300 + h - Math.abs(q) * 0.25, -69.9, rect(74, 17, th.near, 8), 0.5, 1710, -q * 0.62);
      drift(x + 95, -290, -69.8, circle(78, th.near), 0.5, 1710);
    }
  } else {
    // Boilers, pipes and slow flywheels in the dark.
    if (!strip('far2', -60, -90, 0.12)) {
      for (let i = 0; i < 5; i++) {
        const x = i * 320;
        drift(x, -10, -88, rect(150, 330, th.far, 60), 0.18, 1600);
        drift(x, 60, -87.9, rect(164, 14, th.frame, 4), 0.18, 1600);
        drift(x, -90, -87.9, rect(164, 14, th.frame, 4), 0.18, 1600);
        drift(x, -20, -87.8, circle(30, '#ffb25a'), 0.18, 1600);
        drift(x, -20, -87.7, circle(20, '#ffe08a'), 0.18, 1600);
        drift(x + 160, 210, -87, rect(330, 22, th.far), 0.18, 1600);
        drift(x + 160, 0, -86, circle(62, th.near), 0.25, 1600);
        for (let q = 0; q < 3; q++) drift(x + 160, 0, -85.9, rect(150, 12, th.near, 4), 0.25, 1600, q * 60, 16);
      }
    }
    if (!strip('near2', -200, -70, 0.5)) for (let i = 0; i < 7; i++) {
      const x = i * 260;
      drift(x, -60, -70, rect(24, 560, th.near), 0.5, 1820);
      drift(x + 130, -190, -70, rect(262, 20, th.near), 0.5, 1820);
      drift(x, -190, -69.9, rect(40, 36, th.near, 6), 0.5, 1820);
      drift(x + 130, -286, -69.9, rect(120, 170, th.near, 12), 0.5, 1820);
    }
  }
  for (let i = 0; i < 14; i++) motes.push({ a: put(ctx, 0, 0, -60, circle(r.range(1.5, 3.5), stage ? '#ffb86a' : '#ffffff')), x: r.range(0, W), y: r.range(0, H), v: r.range(8, 26), p: r.range(0, 6) });

  let t = 0;
  return (dt) => {
    t += dt;
    const cx = ctx.camera.x, cy = ctx.camera.y;
    for (const f of fixed) { f.a.x = cx + f.x; f.a.y = cy + f.y; }
    for (const f of far) {
      // Wrap each piece around the screen, so a short set of shapes covers any stage length.
      const x = (((f.x - cx * f.k) % f.span) + f.span) % f.span - f.span / 2;
      f.a.visible = Math.abs(x) < W / 2 + (f.span > 2000 ? f.span : 340);
      f.a.x = cx + x;
      f.a.y = cy + f.y - Math.max(0, cy - H / 2) * f.k * 0.35;
      if (f.spin) f.a.angle += f.spin * dt;
    }
    for (const m of motes) {
      m.y = (m.y + m.v * dt * (stage ? 1 : 0.6)) % H;
      m.a.x = cx - W / 2 + (((m.x + Math.sin(t * 0.7 + m.p) * 26 - cx * 0.4) % W) + W) % W;
      m.a.y = cy - H / 2 + m.y;
      m.a.alpha = 0.35 + 0.35 * Math.sin(t * 2 + m.p);
    }
  };
}

// ───────── Menus ─────────

interface MenuItem { x: number; y: number; w: number; h: number; text: string; primary?: boolean; enabled?: boolean; onPick: () => void }

/** Buttons that work by touch, by mouse and by keyboard (left / right plus jump or fire). */
class Menu {
  private items: { def: MenuItem; back: Actor; ring: Actor }[];
  /** Direction held last frame; null until the first frame, so a key held from the stage does not move the choice. */
  private held: number | null = null;
  private age = 0;
  private done = false;

  constructor(private ctx: Ctx, defs: MenuItem[], private index = 0) {
    this.items = defs.map((def, i) => {
      const on = def.enabled !== false;
      const ring = enamel(ctx, 'choice', def.x, def.y, def.w + 12, def.h + 12, 50);
      const back = enamel(ctx, def.primary ? 'main' : 'side', def.x, def.y, def.w, def.h, 51);
      if (def.text) label(ctx, def.x, def.y, def.text, 23, on ? PAL.text : PAL.dim, 52);
      if (!on) back.alpha = 0.5;
      back.onTap(() => { if (on) { this.index = i; this.pick(); } });
      return { def, back, ring };
    });
  }

  private pick(): void {
    const it = this.items[this.index];
    // The short wait keeps a shot fired at the end of a stage from choosing a button.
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
    if (this.ctx.input.pressed('jump') || this.ctx.input.pressed('fire')) this.pick();
  }
}

// ───────── Scene data ─────────

interface PlayData { stage: number; from?: number; score?: number; kills?: number; hits?: number; time?: number; weapon?: number; level?: number; retries?: number }
interface ResultData { won: boolean; stage: number; score: number; kills: number; hits: number; time: number; hearts: number; retries: number; from?: number }

/** Medal of a cleared stage: S for hardly a scratch, C after using a checkpoint. */
const medalOf = (r: ResultData): string => (r.retries > 0 ? 'C' : r.hits <= 2 ? 'S' : r.hits <= 5 ? 'A' : 'B');

// ───────── Title ─────────

/** A line of help that names what the player has in the hands: keys, a gamepad or fingers; it changes with it at any time. */
function follow(ctx: Ctx, line: Actor, texts: Record<'keys' | 'pad' | 'touch', Record<Lang, string>>, lang: Lang): void {
  let is = '';
  ctx.world.spawn({ x: 0, y: 0, update() { const now = ctx.input.device; if (now !== is && line.alive) { is = now; line.setText(texts[now][lang]); } } });
}

function enterTitle(ctx: Ctx, raw?: unknown): void {
  const lang = langOf(ctx), progress = loadProgress(ctx), sky = backdrop(ctx, 0), hero = new Hero(ctx);
  warmSounds(ctx);
  ctx.audio.music('garden', { volume: 0.48 });
  groundFloor(ctx, 0);
  const size = lang === 'en' ? 78 : 92;
  const title = label(ctx, 0, 184, TEXT.title[lang], size, PAL.text, 60, {
    font: 'title',
    gradient: ['#fffbe0', '#ffc44d'], outline: { color: '#8d3a22', width: 10 }, shadow: { color: '#4a1c10', dy: -7, blur: 2 },
  });
  label(ctx, 0, 116, TEXT.tagline[lang], 22, PAL.text);
  label(ctx, 0, 84, TEXT.pick[lang], 19, PAL.gold);
  follow(ctx, label(ctx, 0, -246, TEXT.keys[lang], 18, PAL.text), { keys: TEXT.keys, pad: TEXT.pad, touch: TEXT.touch }, lang);

  const asked = (raw as { stage?: number } | undefined)?.stage;
  const menu = new Menu(ctx, STAGES.map((_, i) => ({
    x: (i - 0.5) * 300, y: -8, w: 272, h: 124, text: '', enabled: i <= progress.cleared,
    onPick: () => ctx.goto('play', { stage: i } satisfies PlayData),
  })), clamp(asked ?? progress.cleared, 0, STAGES.length - 1));
  STAGES.forEach((_, i) => {
    const x = (i - 0.5) * 300, open = i <= progress.cleared;
    label(ctx, x, 26, STAGE_NAMES[i][lang], 25, open ? PAL.text : PAL.dim);
    label(ctx, x, -16, open ? `${TEXT.best[lang]} ${progress.best[i]}` : TEXT.locked[lang], 18, open ? PAL.gold : PAL.dim);
    if (progress.medals[i]) label(ctx, x + 104, -42, progress.medals[i], 32, PAL.accent);
  });

  // The gardener patrols the bottom of the screen and waters nothing in particular.
  const p: HeroPose = { x: -260, foot: -212, face: 1, vx: 0, vy: 0, grounded: true, lying: false, aim: 0, hurt: false };
  let t = 0, next = 1, want = 1;
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      next -= dt;
      if (next <= 0) { next = ctx.random.range(0.8, 2.2); want = ctx.random.pick([-1, 0, 1]); p.aim = want ? 0 : ctx.random.pick([0, 45, 90]); }
      if (p.x > 380) want = -1;
      if (p.x < -380) want = 1;
      p.vx = approach(p.vx, want * 170, 900 * dt);
      if (want) p.face = want;
      p.x += p.vx * dt;
      hero.step(p, dt);
      title.y = 184 + Math.sin(t * 1.5) * 4;
      sky(dt);
      menu.step(dt);
    },
  });
  sky(0);
}

// ───────── Result ─────────

function enterResult(ctx: Ctx, raw?: unknown): void {
  const r = raw as ResultData, lang = langOf(ctx), sky = backdrop(ctx, r.stage), sparks = fx(ctx, { layer: 24 }), hero = new Hero(ctx);
  const last = r.stage === STAGES.length - 1, progress = loadProgress(ctx), medal = r.won ? medalOf(r) : '';
  const bonus = r.won ? r.hearts * 300 + Math.max(0, Math.round((STAGES[r.stage].par - r.time) * 20)) : 0;
  const total = r.score + bonus, newBest = r.won && total > progress.best[r.stage];
  if (r.won) {
    progress.cleared = Math.max(progress.cleared, r.stage + 1);
    progress.best[r.stage] = Math.max(progress.best[r.stage], total);
    const order = 'SABC', old = progress.medals[r.stage];
    if (!old || order.indexOf(medal) < order.indexOf(old)) progress.medals[r.stage] = medal;
    ctx.save.set(SAVE, progress);
  }
  ctx.platform.event(r.won ? 'level_end' : 'game_over', { level: r.stage + 1, score: total, time: Math.round(r.time) });
  // The ranking counts the sum of the best result of every stage.
  ctx.platform.rank.submit(Math.max(progress.best.reduce((a, b) => a + b, 0), total));
  if (r.won) ctx.audio.music('garden', { volume: 0.42 });

  const th = THEMES[r.stage];
  groundFloor(ctx, r.stage);
  enamel(ctx, 'panel', 0, 122, 636, 250, 49);
  const head = label(ctx, 0, 202, r.won ? TEXT.won[lang] : TEXT.lost[lang], 40, r.won ? PAL.gold : PAL.dim);
  head.scaleX = head.scaleY = 0.4;
  void head.tween({ scaleX: 1, scaleY: 1 }, 0.4, 'back');
  const count = label(ctx, 0, 144, '0', 56, PAL.text, 60, { font: 'num' });
  label(ctx, 0, 94, `${TEXT.kills[lang]} ${r.kills}    ${TEXT.hits[lang]} ${r.hits}    ${TEXT.time[lang]} ${Math.round(r.time)}${TEXT.sec[lang]}`, 19, PAL.dim);
  const note = !r.won ? TEXT.lostTip : last ? TEXT.ending : newBest ? TEXT.newBest : null;
  if (note) label(ctx, 0, 44, note[lang], 19, PAL.gold);
  if (medal) {
    const m = label(ctx, 236, 150, medal, 96, PAL.accent);
    m.alpha = 0;
    ctx.time.after(1.1, () => {
      m.alpha = 1;
      m.scaleX = m.scaleY = 2.4;
      void m.tween({ scaleX: 1, scaleY: 1 }, 0.22, 'in');
      hear(ctx, 'flag');
      ctx.camera.shake(5, 0.2);
    });
  }

  let leaving = false;
  /** Leave through the platform's ad break: this is the natural pause of the game. */
  const leave = (scene: string, data: unknown): void => {
    if (leaving) return;
    leaving = true;
    void ctx.platform.ads.break().then(() => ctx.goto(scene, data));
  };
  const back: PlayData = { stage: r.stage, from: r.from, kills: r.kills, hits: r.hits, time: r.time, score: Math.floor(r.score / 2), retries: r.retries + 1, weapon: 1 };
  const saved = !r.won && r.from !== undefined;
  const items: Pick<MenuItem, 'text' | 'primary' | 'onPick'>[] = [];
  if (r.won && !last) items.push({ text: TEXT.next[lang], primary: true, onPick: () => leave('play', { stage: r.stage + 1 }) });
  if (saved) items.push({ text: TEXT.goOn[lang], primary: true, onPick: () => leave('play', back) });
  items.push({ text: r.won ? TEXT.again[lang] : TEXT.restart[lang], primary: items.length === 0, onPick: () => leave('play', { stage: r.stage }) });
  if (saved && ctx.platform.ads.rewardReady) items.push({
    text: TEXT.revive[lang],
    onPick: () => {
      void ctx.platform.ads.reward().then((seen) => { if (seen) ctx.goto('play', { ...back, score: r.score, retries: r.retries, weapon: 1, level: 2 }); else menu.again(); });
    },
  });
  else items.push({ text: TEXT.rank[lang], onPick: () => { ctx.platform.rank.show(); menu.again(); } });
  items.push({ text: TEXT.toTitle[lang], onPick: () => leave('title', { stage: r.stage }) });
  const menu: Menu = new Menu(ctx, items.map((it, i) => ({ ...it, x: (i - (items.length - 1) / 2) * 186, y: -46, w: 170, h: 62 })));

  const p: HeroPose = { x: 0, foot: -212, face: 1, vx: 0, vy: 0, grounded: true, lying: !r.won, aim: r.won ? 90 : 0, hurt: false, win: r.won };
  let t = 0;
  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      count.setText(String(Math.round(total * clamp((t - 0.2) / 0.9, 0, 1))));
      if (r.won && ctx.random.chance(dt * 3)) sparks.burst(EFFECT.bloom, ctx.random.range(-440, 440), ctx.random.range(-60, 230));
      if (r.won) { const beat = (t * 1.2) % 1; p.foot = -212 + (beat < 0.5 ? Math.sin(beat * 2 * Math.PI) * 34 : 0); p.grounded = beat >= 0.5; }
      hero.step(p, dt);
      sky(dt);
      menu.step(dt);
    },
  });
  sky(0);
}

// ───────── Play: things ─────────

interface Top { l: number; r: number; y: number; solid: boolean; a: Actor }
type FoeKind = 'roller' | 'walker' | 'turret' | 'drone' | 'pod';
interface Foe {
  kind: FoeKind; look: Look; x: number; y: number; vy: number; dir: number; hp: number; t: number; cool: number; flash: number;
  home: number; wave: boolean; dead: boolean; gift: number; aim: number;
  /** 1 right after firing or being hit, easing back to 0. */
  kick: number; jolt: number; moving?: boolean; turn?: number; puff?: number;
  /** Turning barrel of a turret. */
  barrel?: Actor;
}
/** Size of the hit box, health and points. Ground kinds stand on y, flying kinds have y at their centre. */
const FOES: Record<FoeKind, { w: number; h: number; hp: number; score: number; air: boolean }> = {
  roller: { w: 56, h: 40, hp: 2, score: 50, air: false },
  walker: { w: 40, h: 68, hp: 4, score: 100, air: false },
  turret: { w: 48, h: 46, hp: 6, score: 150, air: false },
  drone: { w: 54, h: 36, hp: 2, score: 80, air: true },
  pod: { w: 48, h: 40, hp: 2, score: 50, air: true },
};

interface Shot { parts: Actor[]; kind: string; x: number; y: number; vx: number; vy: number; g: number; life: number; r: number; dmg: number; bounces: number; pierce: boolean; done: Set<unknown>; mine: boolean; trail?: number }
interface Pickup { kind: number; x: number; y: number; vy: number; look: Look; t: number; taken: boolean }
/** Garden things that answer to seeds and boots: pots break, pipes let off steam, plants give way. */
interface Prop { kind: 'pot' | 'pipe' | 'plant'; a: Actor; x: number; y: number; hp: number; angle: number; v: number; cool: number; leak: number; done: Set<Foe>; top?: Top }
interface Lift { a: Actor; x: number; y: number; reach: number; vertical: boolean; phase: number }
interface Jet { x: number; y: number; t: number; column: Actor; on: boolean }
interface Flag { x: number; y: number; on: boolean; off: Look; lit: Look }
interface Wave { x: number; kind: FoeKind; left: number; cool: number; side: number }
/** Part of a boss that can be shot. `soak` is the share of the damage that gets through. */
interface Weak { x: number; y: number; w: number; h: number; soak: number; pod?: number }

const PIECES: Record<FoeKind, Piece[]> = {
  roller: [
    [-17, 9, circle(9, PAL.steelDark), 0], [17, 9, circle(9, PAL.steelDark), 0], [0, 22, rect(52, 22, PAL.rust, 9)], [0, 31, rect(36, 12, PAL.rustLight, 6)],
    [14, 25, circle(7, PAL.ink)], [15, 25, circle(4, PAL.lamp)], [30, 12, rect(22, 7, PAL.steelLight, 1), 24, 'blade'], [30, 12, rect(22, 7, PAL.steelLight, 1), -24, 'blade'],
  ],
  walker: [
    [-8, 11, rect(9, 24, PAL.steelDark, 3), 0, 'legA'], [8, 11, rect(9, 24, PAL.steelDark, 3), 0, 'legB'], [0, 38, rect(34, 34, PAL.rust, 8)], [0, 30, rect(34, 8, PAL.rustDark, 2)],
    [0, 60, rect(28, 18, PAL.steel, 7)], [6, 61, rect(15, 7, PAL.ink, 3)], [8, 61, circle(3.5, PAL.lamp)],
    [24, 42, rect(34, 7, PAL.steelLight, 2), 16, 'shearA'], [24, 38, rect(34, 7, PAL.steelLight, 2), -16, 'shearB'], [12, 40, circle(6, PAL.brass)],
  ],
  turret: [
    [0, 8, rect(50, 16, PAL.steelDark, 5)], [0, 20, rect(34, 18, PAL.steel, 6)], [0, 32, circle(17, PAL.rust)], [0, 32, circle(9, PAL.ink)], [0, 32, circle(5, PAL.lampHot)],
  ],
  drone: [
    [0, 0, rect(40, 28, PAL.rust, 11)], [0, 4, rect(30, 10, PAL.rustLight, 5)], [12, 0, circle(7, PAL.ink)], [13, 0, circle(4, PAL.lamp)], [0, -17, rect(12, 9, PAL.brass, 2)],
    [0, 17, rect(5, 10, PAL.steelDark, 1)], [0, 23, rect(58, 5, PAL.steelLight, 2), 0, 'rotor'],
  ],
  pod: [
    [0, 0, rect(44, 28, PAL.leaf, 14)], [-10, 0, circle(8, PAL.pea)], [6, 0, circle(8, PAL.pea)], [-16, 17, rect(26, 7, PAL.white, 3), 22, 'wing'], [16, 17, rect(26, 7, PAL.white, 3), -22, 'wing'],
  ],
};
/** Colour and size of the trail behind each kind of seed. */
const WAKES: Record<string, { color: string | string[]; scale?: number }> = { pea: { color: '#d8ff7a', scale: 0.8 }, pollen: { color: '#ffd84a', scale: 0.8 }, walnut: { color: '#c98a4a', scale: 1.4 }, vine: { color: '#7fe08a', scale: 1.5 } };
const SEED_COLORS = [PAL.pea, PAL.fan, PAL.nut, PAL.beam];

function enterPlay(ctx: Ctx, raw?: unknown): void {
  const data = (raw as PlayData | undefined) ?? { stage: 0 };
  const stage = STAGES[data.stage], th = THEMES[data.stage], lang = langOf(ctx), map = layout(stage), r = ctx.random;
  const pf = platformer(ctx, { gravity: { x: 0, y: -GRAVITY } });
  const sky = backdrop(ctx, data.stage), sparks = fx(ctx, { layer: 24 });
  const startX = data.from ?? map.things.find((k) => k.kind === '@')!.x;
  const song = data.stage ? 'boiler' : 'garden';
  ctx.platform.event('level_start', { level: data.stage + 1, from: data.from === undefined ? 'start' : 'flag' });
  ctx.audio.music(song, { volume: 0.5 });

  // Static scenery is hidden while far from the camera, which keeps long stages cheap to draw.
  const scenery: { a: Actor; x: number; r: number; on: boolean }[] = [];
  const keep = (a: Actor, x: number, radius: number): Actor => { scenery.push({ a, x, r: radius, on: true }); return a; };
  const still = (x: number, y: number, layer: number, shape: ShapeDef, angle = 0): Actor =>
    keep(put(ctx, x, y, layer, shape, angle), x, shape.kind === 'rect' ? Math.max(shape.width, shape.height) / 2 : shape.radius);
  const tops: Top[] = [], props: Prop[] = [];
  /** A picture standing on y, if it exists. */
  const drawn = (name: string, x: number, y: number, layer: number): boolean => {
    if (!IMAGES[name]) return false;
    const a = keep(picture(ctx, name, x, y + SIZE[name][1] / 2, layer), x, SIZE[name][0] / 2), kind = name as Prop['kind'];
    const p: Prop = { kind, a, x, y, hp: 3, angle: 0, v: 0, cool: 0, leak: 0, done: new Set() };
    // The gardener can stand on a pot, coming from below or from the side.
    if (kind === 'pot') {
      const wall = ctx.world.spawn({ x, y: y + 53, hit: { kind: 'rect', width: 40, height: 10 } });
      pf.wall(wall, { oneWay: true });
      tops.push(p.top = { l: x - 20, r: x + 20, y: y + 58, solid: false, a: wall });
    }
    props.push(p);
    return true;
  };

  // ── Ground ──
  for (const b of map.blocks) {
    const depth = b.top + 60, cx = b.x + b.w / 2, a = still(cx, b.top - depth / 2, 0, rect(b.w, depth, th.soil));
    pf.wall(a);
    tops.push({ l: b.x, r: b.x + b.w, y: b.top, solid: true, a });
    if (SHEETS['soil' + (data.stage + 1)]) {
      const i = map.blocks.indexOf(b), before = map.blocks[i - 1], after = map.blocks[i + 1], deep = SIZE['soil' + (data.stage + 1)][1] - TILE_ABOVE;
      // An end is rounded where nothing at least as high stands next to it.
      const open = [!(before && before.x + before.w >= b.x - 1 && before.top >= b.top), !(after && after.x <= b.x + b.w + 1 && after.top >= b.top)];
      const n = Math.round(b.w / T), first = Math.round(b.x / T);
      a.alpha = 0;
      still(cx, b.top - deep + 3 - 260, 0.9, rect(b.w, 520, SOIL_END[data.stage]));
      for (let c = 0; c < n; c++) {
        const x = b.x + (c + 0.5) * T;
        keep(groundTile(ctx, data.stage, x, b.top, first + c, c === 0 && open[0] ? 1 : c === n - 1 && open[1] ? 2 : 0), x, T / 2);
      }
      continue;
    }
    still(cx, b.top - 52 - depth / 2, 0.1, rect(b.w - 20, depth, th.soilDeep, 12));
    still(cx, b.top - 8, 1, rect(b.w, 16, th.lip));
    still(cx, b.top - 3, 1.1, rect(b.w + 6, 9, th.top, 4));
    for (let x = b.x + 26; x < b.x + b.w - 26; x += r.range(70, 150)) {
      if (data.stage === 0) still(x, b.top + 5, 1.05, rect(5, 14, th.top, 2), r.range(-25, 25));
      else still(x, b.top - 26, 0.2, circle(5, th.lip));
    }
  }
  for (const x of [-20, map.width + 20]) pf.wall(ctx.world.spawn({ x, y: 1000, hit: { kind: 'rect', width: 40, height: 4000 } }));

  // ── Things ──
  const foes: Foe[] = [], shots: Shot[] = [], pickups: Pickup[] = [], lifts: Lift[] = [], jets: Jet[] = [], flags: Flag[] = [], waves: Wave[] = [];
  const idle: Record<string, Shot[]> = {};
  let arena = Infinity, arenaY = 0;

  const addFoe = (kind: FoeKind, x: number, y: number, wave = false, gift = -1): Foe => {
    const look = new Look(ctx, kind, 6 + (foes.length % 50) * 0.02, PIECES[kind], !FOES[kind].air, ['foe', kind]);
    const f: Foe = { kind, look, x, y, vy: 0, dir: -1, hp: FOES[kind].hp, t: r.range(0, 2), cool: r.range(0.7, 1.6), flash: 0, home: y, wave, dead: false, gift, aim: 180, kick: 0, jolt: 0 };
    look.place(x, y);
    look.visible = false;
    foes.push(f);
    return f;
  };
  /** Drawn boards that follow the walkways, which also move as lifts. */
  const boards: { a: Actor; on: Actor }[] = [];
  const deck = (x: number, y: number, w: number): Actor => {
    const name = 'deck' + (data.stage + 1), drawn = Boolean(IMAGES[name]);
    const a = put(ctx, x, y - 6, 2, rect(w, 12, th.deck, 3), 0, ['deck']);
    if (drawn) { a.alpha = 0; boards.push({ a: skin(ctx, ENAMEL).panel({ x, y: y - 12, width: w + 6, height: 28, layer: 2.05, style: { image: name, scale: 1 / 3, inset: [48, 42, 48, 42] } }), on: a }); }
    pf.wall(a, { oneWay: true });
    tops.push({ l: x - w / 2, r: x + w / 2, y, solid: false, a });
    return a;
  };

  /** One builder per thing kind; `behind` marks things the player already passed before a continue. */
  /** Hints stand still on the screen, so they can always be read whole; only the nearest one shows. */
  const signs: { x: number; parts: Actor[]; k: number }[] = [];
  const showSigns = (dt: number): void => {
    const near = signs.reduce<(typeof signs)[number] | null>((best, s) => (Math.abs(s.x - body.x) < 270 && (!best || Math.abs(s.x - body.x) < Math.abs(best.x - body.x)) ? s : best), null);
    for (const s of signs) {
      s.k = clamp(s.k + (s === near ? dt : -dt) * 4, 0, 1);
      for (const a of s.parts) { a.visible = s.k > 0; a.alpha = s.k; a.x = ctx.camera.x; a.y = ctx.camera.y + 172 + (1 - s.k) * 14; }
    }
  };
  const build: Record<string, (x: number, y: number, k: Thing, behind: boolean) => void> = {
    r: (x, y, _k, behind) => { if (!behind) addFoe('roller', x, y); },
    w: (x, y, _k, behind) => { if (!behind) addFoe('walker', x, y); },
    t: (x, y, _k, behind) => { if (!behind) addFoe('turret', x, y); },
    d: (x, y, _k, behind) => { if (!behind) addFoe('drone', x, y); },
    c: (x, y, k, behind) => { if (!behind) addFoe('pod', x, y, false, k.extra); },
    W: (x, _y, k, behind) => { if (!behind) waves.push({ x, kind: (['roller', 'walker', 'drone'] as const)[k.extra], left: k.more, cool: 0, side: 1 }); },
    '=': (x, y, k) => {
      const w = k.extra * T, cx = x - T / 2 + w / 2;
      keep(deck(cx, y, w), cx, w / 2);
      still(cx, y - 15, 1.9, rect(w - 10, 6, th.deckDark, 2));
      for (let i = 0; i < k.extra; i++) still(cx - w / 2 + (i + 0.5) * T, y - 16, 1.85, rect(4, 24, th.deckDark), i % 2 ? 40 : -40);
      for (const s of [-1, 1]) still(cx + s * (w / 2 - 6), y - 200, -2, rect(7, 390, th.deckDark));
    },
    x: (x, y, k) => { lifts.push({ a: deck(x, y, 2.6 * T), x, y: y - 6, reach: k.extra * T, vertical: false, phase: 0 }); },
    y: (x, y, k) => { lifts.push({ a: deck(x, y, 2.6 * T), x, y: y - 6, reach: k.extra * T, vertical: true, phase: x }); },
    j: (x, y, k) => {
      still(x, y + 4, 1.2, rect(40, 10, PAL.steelDark, 3));
      still(x, y + 9, 1.3, rect(24, 7, PAL.brass, 2));
      const column = put(ctx, x, y + 74, 7, rect(34, 134, '#f2f7f4b0', 15), 0, ['jet']);
      column.visible = false;
      jets.push({ x, y, t: k.more, column, on: false });
    },
    C: (x, y) => {
      const on = data.from !== undefined && x <= data.from + 1;
      const pole: Piece[] = [[0, 44, rect(7, 88, PAL.boot, 3)], [0, 5, rect(34, 12, '#c9704a', 4)]];
      const off = new Look(ctx, 'flag_off', 3, [...pole, [9, 74, rect(20, 10, PAL.steel, 5), -40]], true);
      const lit = new Look(ctx, 'flag_on', 3.1, [...pole, [18, 78, rect(36, 18, PAL.leaf, 9), 18], [-15, 70, rect(30, 15, PAL.leafDark, 7), -20], [0, 94, circle(11, PAL.flower)], [0, 94, circle(5, PAL.gold)]], true);
      off.place(x, y);
      lit.place(x, y);
      off.visible = !on;
      lit.visible = on;
      flags.push({ x, y, on, off, lit });
    },
    B: (x, y) => { arena = x - T / 2; arenaY = y; },
    h: (x, _y, k) => {
      const text = HINTS[k.extra][lang], w = text.length * (lang === 'en' ? 10 : 20) + 44;
      signs.push({ x, k: 0, parts: [enamel(ctx, 'sign', 0, 0, w + 16, 48, 38), label(ctx, 0, 0, text, 19, PAL.text, 38.1)] });
    },
    p: (x, y) => {
      if (drawn('plant', x, y, -5)) return;
      still(x, y + 60, -5, rect(8, 120, PAL.leafDark, 3));
      for (let i = 0; i < 5; i++) still(x + (i % 2 ? 24 : -24), y + 40 + i * 24, -4.9, rect(54, 18, i % 2 ? PAL.leaf : PAL.leafDark, 9), i % 2 ? 26 : -26);
      still(x, y + 142, -4.8, circle(17, PAL.flower));
      still(x, y + 142, -4.7, circle(8, PAL.gold));
    },
    q: (x, y) => {
      if (drawn('pot', x, y, -4)) return;
      still(x, y + 16, -4, rect(36, 32, '#c9704a', 6));
      still(x, y + 32, -3.9, rect(46, 9, '#dd8a5e', 3));
      for (const q of [-1, 0, 1]) still(x + q * 13, y + 50, -4.1, rect(12, 34, PAL.leaf, 6), -q * 24);
    },
    v: (x, y) => {
      if (drawn('pipe', x, y, -5)) return;
      still(x, y + 95, -5, rect(34, 190, '#7d5146', 6));
      still(x - 8, y + 95, -4.9, rect(6, 180, '#9c6a5a', 3));
      for (const q of [24, 160]) still(x, y + q, -4.8, rect(48, 14, '#94604f', 4));
      still(x, y + 100, -4.7, circle(19, PAL.lampHot));
      still(x, y + 100, -4.6, circle(8, '#7d5146'));
    },
  };
  for (const k of map.things) build[k.kind]?.(k.x, k.y, k, data.from !== undefined && k.x < data.from + 40);

  /** Top of the highest floor at x that is not above `below`; `solid` leaves out walkways. */
  const floorAt = (x: number, below: number, solid = false, slack = 0): number => {
    let best = -Infinity;
    for (const s of tops) if (x > s.l - slack && x < s.r + slack && s.y <= below + 2 && s.y > best && (!solid || s.solid)) best = s.y;
    return best;
  };
  /** Height of the solid ground at x, or -Infinity over a pit. */
  const groundAt = (x: number): number => floorAt(x, Infinity, true);

  // ── Player ──
  const startY = Math.max(0, groundAt(startX));
  const body = ctx.world.spawn({ x: startX, y: startY + BODY_H / 2 + 1, tags: ['hero'], hit: { kind: 'rect', width: BODY_W, height: BODY_H } });
  const mover = pf.mover(body, { coyoteTime: COYOTE }), hero = new Hero(ctx);
  const pose: HeroPose = { x: body.x, foot: startY, face: 1, vx: 0, vy: 0, grounded: true, lying: false, aim: 0, hurt: false };

  let hearts = HEARTS, score = data.score ?? 0, kills = data.kills ?? 0, hits = data.hits ?? 0, elapsed = data.time ?? 0, from = data.from;
  let weapon = data.weapon ?? 0, level = data.level ?? 1;
  let mode: 'play' | 'fallen' | 'dead' | 'won' = 'play', modeTime = 0, finished = false;
  let buffer = 0, rising = false, invuln = 0, stun = 0, reload = 0, wasGrounded = true, camX = 0, camY = 0, look = 80, lead = 80, t = 0;
  let tread = 0;
  let safe = { x: startX, y: startY };

  // ── HUD ──
  // The camera is moved by hand (no follow), so world actors placed from it stay fixed on screen.
  const hud: { a: Actor; x: number; y: number }[] = [];
  const pin = (x: number, y: number, layer: number, shape: ShapeDef, angle = 0): Actor => { const a = put(ctx, x, y, layer, shape, angle); hud.push({ a, x, y }); return a; };
  const pinText = (x: number, y: number, text: string, size: number, color: string): Actor => { const a = label(ctx, x, y, text, size, color, 43); hud.push({ a, x, y }); return a; };
  const plate = (style: string, x: number, y: number, w: number, h: number, layer: number): Actor => { const a = enamel(ctx, style, x, y, w, h, layer); hud.push({ a, x, y }); return a; };
  const LEFT = -W / 2, TOP = H / 2 - 36;
  plate('plate', LEFT + 118, TOP, 208, 48, 40);
  const heartIcons = Array.from({ length: HEARTS }, (_, i) => {
    const x = LEFT + 44 + i * 37;
    const make = (color: string, layer: number): Actor[] => (color === PAL.heart && IMAGES.heart
      ? [picture(ctx, 'heart', 0, 0, layer)].map((a) => { a.scaleX = a.scaleY = 0.75; hud.push({ a, x, y: TOP }); return a; })
      : [pin(x - 5.5, TOP + 3, layer, circle(7.5, color)), pin(x + 5.5, TOP + 3, layer, circle(7.5, color)), pin(x, TOP - 2, layer, rect(15, 15, color, 2), 45)]);
    make(PAL.heartOff, 41);
    return make(PAL.heart, 42);
  });
  plate('plate', LEFT + 306, TOP, 156, 48, 40);
  const seedDots = SEED_COLORS.map((c) => pin(LEFT + 254, TOP, 42, circle(11, c)));
  const weaponText = pinText(LEFT + 306, TOP, WEAPON_NAMES[weapon][lang], 18, PAL.text);
  const pips = [0, 1].map((i) => pin(LEFT + 352 + i * 13, TOP, 42, circle(5, PAL.gold)));
  plate('plate', 0, TOP, 154, 48, 40);
  const scoreText = ctx.ui.text({ anchor: 'top', dy: -11, text: String(score), size: 32, color: PAL.text, ...inked(32), font: 'num' });
  const showHud = (): void => {
    heartIcons.forEach((h, i) => { for (const a of h) a.visible = i < hearts; });
    seedDots.forEach((d, i) => { d.visible = i === weapon; });
    weaponText.setText(WEAPON_NAMES[weapon][lang]);
    pips.forEach((p, i) => { p.visible = weapon > 0 && i < level; });
    scoreText.set(String(score));
  };
  const bossBar = [plate('groove', 0, 26 - H / 2, 416, 26, 40), plate('fill', 0, 26 - H / 2, 400, 14, 41)];
  const bossName = pinText(0, 52 - H / 2, BOSS_NAMES[data.stage][lang], 17, PAL.text);
  for (const a of [...bossBar, bossName]) a.visible = false;
  const pauseButton = plate('round', W / 2 - 44, TOP, 52, 52, 41);
  pin(W / 2 - 51, TOP, 42, rect(6, 20, PAL.text, 2));
  pin(W / 2 - 37, TOP, 42, rect(6, 20, PAL.text, 2));
  const pause = (): void => {
    if (mode !== 'play') return;
    void ctx.ui.dialog({ title: TEXT.paused[lang], text: STAGE_NAMES[data.stage][lang], buttons: [TEXT.resume[lang], TEXT.restart[lang], TEXT.toTitle[lang]], back: 0 }).then((i) => {
      if (i === 1) ctx.goto('play', { stage: data.stage } satisfies PlayData);
      if (i === 2) ctx.goto('title', { stage: data.stage });
    });
  };
  pauseButton.onTap(pause);
  const banner = ctx.ui.text({ anchor: 'center', dy: 120, text: STAGE_NAMES[data.stage][lang], size: 54, gradient: ['#fffbe0', '#ffc44d'], ...inked(54) });
  ctx.time.after(1.6, () => { banner.visible = false; });

  // ── Small actions ──
  const say = (x: number, y: number, text: string, color: string, size = 22): void => {
    const a = label(ctx, x, y, text, size, color, 26);
    void a.tween({ y: y + 48, alpha: 0 }, 0.8, 'out').then(() => a.kill());
  };
  const boom = (x: number, y: number, size = 1): void => {
    hear(ctx, size > 1.4 ? 'bigboom' : 'boom', { volume: 0.7 });
    sparks.burst(EFFECT.wreck, x, y, { scale: 0.6 + 0.4 * size });
  };
  const setMode = (m: typeof mode): void => { mode = m; modeTime = 0; };

  const hurt = (fromX: number, falling = false): void => {
    if ((invuln > 0 && !falling) || mode === 'dead' || mode === 'won') return;
    hearts--;
    hits++;
    invuln = SAFE_TIME;
    if (level > 1) level = 1; else weapon = 0;
    hear(ctx, 'hurt');
    sparks.burst('hit', body.x, body.y, { color: ['#ffffff', '#ff9ab0', PAL.heart], glow: false });
    if (!falling) {
      stun = 0.24;
      body.vx = body.x < fromX ? -230 : 230;
      body.vy = 330;
      rising = false;
    }
    if (hearts <= 0) { setMode('dead'); ctx.audio.music(null); hear(ctx, 'fail'); }
    showHud();
  };

  // ── Shots ──
  const fire = (kind: string, x: number, y: number, angle: number, speed: number, more: Partial<Shot> = {}): void => {
    const pool = idle[kind] ?? (idle[kind] = []), a = (angle * Math.PI) / 180, mine = kind !== 'enemy' && kind !== 'drop';
    const s: Shot = pool.pop() ?? { parts: [picture(ctx, 'shot_' + kind, x, y, mine ? 11 : 12, [mine ? 'seed' : 'shot'])], kind } as unknown as Shot;
    Object.assign(s, { x, y, vx: Math.cos(a) * speed, vy: Math.sin(a) * speed, g: 0, life: 2.6, r: 7, dmg: 1, bounces: 0, pierce: false, done: new Set(), mine }, more);
    for (const q of s.parts) { q.visible = true; q.angle = kind === 'vine' ? angle : 0; q.x = x; q.y = y; }
    shots.push(s);
  };
  /** Seconds of warning before anything shoots. */
  const WARN = 0.6;
  /** True in the frame in which a countdown passes the moment of its warning. */
  const passes = (left: number, dt: number): boolean => left <= WARN && left + dt > WARN;
  const enemyFire = (x: number, y: number, angle: number, speed: number): void => { sparks.burst(EFFECT.spit, x, y); fire('enemy', x, y, angle, speed * 0.85, { life: 4.5 }); };
  const angleTo = (x: number, y: number): number => (Math.atan2(body.y - y, body.x - x) * 180) / Math.PI;

  const shoot = (dt: number): void => {
    reload -= dt;
    if (mode !== 'play' || stun > 0 || reload > 0 || !ctx.input.down('fire')) return;
    const m = hero.muzzle(pose), ang = pose.face > 0 ? pose.aim : 180 - pose.aim, up = level > 1;
    if (weapon === 0) { reload = 0.14; fire('pea', m.x, m.y, ang + r.range(-1.2, 1.2), 780); }
    if (weapon === 1) { reload = 0.25; const n = up ? 5 : 3; for (let i = 0; i < n; i++) fire('pollen', m.x, m.y, ang + (i - (n - 1) / 2) * 11, 680, { life: 0.62 }); }
    if (weapon === 2) { reload = 0.34; fire('walnut', m.x, m.y, ang + (pose.aim === 0 ? pose.face * 8 : 0), 560, { g: 900, dmg: up ? 5 : 3.4, bounces: up ? 4 : 2, r: 12, life: 2 }); }
    if (weapon === 3) { reload = up ? 0.2 : 0.28; fire('vine', m.x, m.y, ang, 1080, { dmg: 2, pierce: true, r: 9, life: 0.9 }); }
    hero.recoil();
    hear(ctx, ['pea', 'pollen', 'walnut', 'vine'][weapon], { volume: 0.35 });
    sparks.burst(EFFECT.muzzle, m.x, m.y);
  };

  const giveUp = (f: Foe): void => { f.dead = true; f.look.kill(); f.barrel?.kill(); };
  const damage = (f: Foe, dmg: number, x: number, y: number): void => {
    f.hp -= dmg;
    f.flash = 0.07;
    f.jolt = Math.sign(f.x - x) || 1;
    sparks.burst(EFFECT.strike, x, y);
    if (f.hp > 0) { hear(ctx, 'clank', { volume: 0.35 }); return; }
    const cy = FOES[f.kind].air ? f.y : f.y + FOES[f.kind].h / 2;
    giveUp(f);
    boom(f.x, cy);
    if (f.gift < 0) kills++;
    score += FOES[f.kind].score;
    say(f.x, cy + 20, '+' + FOES[f.kind].score, PAL.gold);
    if (f.gift >= 0) dropPickup(f.gift, f.x, f.y);
    showHud();
  };
  function dropPickup(kind: number, x: number, y: number): void {
    const color = SEED_COLORS[kind], look = kind === 0
      ? new Look(ctx, 'heart', 7, [[0, 0, circle(20, '#ffffff66')], [-6, 3, circle(8.5, PAL.heart)], [6, 3, circle(8.5, PAL.heart)], [0, -2, rect(17, 17, PAL.heart, 2), 45]], false, ['pickup'])
      : new Look(ctx, ['', 'seed_pollen', 'seed_walnut', 'seed_vine'][kind], 7, [[0, 0, circle(21, PAL.white)], [0, 0, circle(18, PAL.panelLit)], [0, 0, circle(11, color)], [5, 12, rect(15, 7, PAL.leaf, 3), 35]], false, ['pickup']);
    pickups.push({ kind, x, y, vy: 220, look, t: 0, taken: false });
  }

  // ── The two big machines ──
  const boss = {
    on: false, dead: false, x: 0, y: 0, vx: 0, dir: -1, hp: 1, max: 1, t: 0, step: 0, wait: 1.6, act: '', actTime: 0, count: 0, flash: 0, end: 0, tilt: 0, jolt: 0,
    pods: [22, 22], look: null as Look | null, podLooks: [] as Look[], saw: null as null | { look: Look; x: number; vx: number; t: number }, beam: [] as Actor[], beamX: 0,
  };
  const arenaMid = (): number => arena + W / 2;

  const startBoss = (): void => {
    boss.on = true;
    // Every retry makes the machine a little weaker, so nobody stays stuck here. The score already pays for it.
    const mercy = Math.max(0.55, 1 - 0.12 * (data.retries ?? 0));
    boss.max = boss.hp = (data.stage === 0 ? 100 : 115) * mercy;
    boss.pods = boss.pods.map((hp) => hp * mercy);
    for (const x of [arena - 20, arena + W + 20]) pf.wall(ctx.world.spawn({ x, y: arenaY + 600, hit: { kind: 'rect', width: 40, height: 2400 } }));
    for (const f of foes) if (!f.dead) giveUp(f);
    foes.length = 0;
    waves.length = 0;
    ctx.audio.music('boss', { volume: 0.55 });
    hear(ctx, 'alarm');
    banner.set(TEXT.warning[lang]);
    banner.visible = true;
    ctx.time.after(1.7, () => { banner.visible = false; });
    for (const a of [...bossBar, bossName]) a.visible = true;
    if (data.stage === 0) {
      boss.x = arena + W + 150;
      boss.y = arenaY;
      boss.look = new Look(ctx, 'boss1', 5, [
        [0, 17, rect(206, 34, PAL.steelDark, 17)], ...[-78, -39, 0, 39, 78].map((x): Piece => [x, 17, circle(12, PAL.steel)]),
        [-8, 64, rect(180, 70, PAL.rust, 14)], [-8, 92, rect(180, 12, PAL.rustLight, 5)], [-60, 122, rect(20, 52, PAL.steelDark, 4)], [-60, 150, rect(30, 9, PAL.steel, 3)],
        [-52, 60, rect(56, 34, PAL.rustDark, 5)], [-52, 68, rect(46, 5, PAL.ink, 2)], [-52, 58, rect(46, 5, PAL.ink, 2)],
        [38, 112, rect(56, 30, PAL.steel, 8)], [72, 116, rect(34, 13, PAL.steelDark, 3), 12], [80, 58, circle(29, PAL.steelDark)], [80, 58, circle(22, PAL.ink)], [80, 58, circle(15, PAL.lampHot), 0, 'core'], [84, 63, circle(5, PAL.white), 0, 'core'],
      ], true, ['boss']);
    } else {
      boss.x = arenaMid();
      boss.y = arenaY + 620;
      boss.look = new Look(ctx, 'boss2', 5, [
        [0, 78, rect(16, 330, PAL.steelDark)], [0, 0, rect(236, 84, PAL.steel, 34)], [0, 24, rect(200, 14, PAL.steelLight, 6)], [0, -30, rect(150, 40, PAL.steelDark, 18)],
        [-84, 0, circle(13, PAL.brass)], [84, 0, circle(13, PAL.brass)], [0, -12, circle(37, PAL.rustDark)], [0, -12, circle(29, PAL.ink)], [0, -12, circle(20, PAL.lampHot), 0, 'core'], [6, -5, circle(6, PAL.white), 0, 'core'],
      ], false, ['boss']);
      boss.podLooks = [-1, 1].map(() => new Look(ctx, 'boss2_pod', 5.5, [
        [0, 22, rect(12, 40, PAL.steelDark, 3)], [0, 0, circle(30, PAL.rust)], [0, 0, circle(22, PAL.rustLight)], [0, 0, circle(13, PAL.ink)], [0, 0, circle(8, PAL.lamp)], [0, -28, rect(22, 14, PAL.brass, 4)],
      ], false, ['bosspod']));
      boss.beam = [put(ctx, 0, 0, 4, rect(6, 700, '#ff4d4d88')), put(ctx, 0, 0, 7, rect(64, 700, '#9fe0ffb0', 10), 0, ['beam']), put(ctx, 0, 0, 7.1, rect(28, 700, PAL.white, 10))];
      for (const a of boss.beam) a.visible = false;
    }
  };

  const podAt = (i: number): { x: number; y: number } => ({ x: boss.x + (i ? 172 : -172), y: boss.y - 6 + Math.sin(boss.t * 2 + i * 2) * 12 });
  const weakSpots = (): Weak[] => {
    if (!boss.on || boss.dead) return [];
    if (data.stage === 0) return [{ x: boss.x + boss.dir * 80, y: boss.y + 58, w: 52, h: 60, soak: 1 }, { x: boss.x, y: boss.y + 74, w: 176, h: 146, soak: 0.5 }];
    const list: Weak[] = boss.pods.map((hp, i) => ({ ...podAt(i), w: 62, h: 66, soak: 1, pod: i, hp })).filter((p) => p.hp > 0);
    const open = boss.pods.every((hp) => hp <= 0);
    return [...list, { x: boss.x, y: boss.y - 12, w: 80, h: 84, soak: open ? 1 : 0.6 }, { x: boss.x, y: boss.y, w: 230, h: 80, soak: open ? 0.6 : 0.3 }];
  };
  const hitBoss = (w: Weak, dmg: number, x: number, y: number): void => {
    boss.flash = 0.06;
    boss.jolt = Math.sign(boss.x - x) || 1;
    sparks.burst(EFFECT.strike, x, y, w.soak >= 1 ? {} : { color: PAL.steelLight });
    hear(ctx, 'clank', { volume: w.soak >= 1 ? 0.5 : 0.25 });
    if (w.pod !== undefined) {
      boss.pods[w.pod] -= dmg;
      if (boss.pods[w.pod] > 0) return;
      const p = podAt(w.pod);
      boom(p.x, p.y, 1.6);
      boss.podLooks[w.pod].kill();
      score += 500;
      say(p.x, p.y, '+500', PAL.gold, 28);
      dropPickup(w.pod ? r.int(1, 3) : 0, p.x, p.y);
      showHud();
      return;
    }
    boss.hp -= dmg * w.soak;
    if (boss.hp > 0) return;
    boss.dead = true;
    boss.end = 0;
    setMode('won');
    score += 2000;
    kills++;
    showHud();
    ctx.audio.music(null);
    for (const s of shots) if (!s.mine) s.life = 0;
    for (const f of foes) if (!f.dead) { boom(f.x, f.y + 20); giveUp(f); }
    boss.saw?.look.kill();
    boss.saw = null;
    for (const a of boss.beam) a.visible = false;
  };
  const act = (name: string): void => { boss.act = name; boss.actTime = 0; boss.count = 0; };

  const crusher = (dt: number): void => {
    const angry = boss.hp < boss.max * 0.55, front = boss.x + boss.dir * 40;
    if (boss.act === 'enter') { boss.x = approach(boss.x, arena + W - 130, 190 * dt); if (boss.x <= arena + W - 130) act(''); return; }
    if (boss.act === '') {
      boss.wait -= dt;
      boss.dir = body.x < boss.x ? -1 : 1;
      if (boss.wait > 0) return;
      const plan = angry ? ['charge', 'fan', 'saw', 'charge', 'rollers', 'fan'] : ['fan', 'saw', 'rollers'];
      const next = plan[boss.step++ % plan.length];
      act(next);
      if (next === 'charge') hear(ctx, 'alarm', { volume: 0.7 });
    }
    boss.actTime += dt;
    const rest = (s: number): void => { act(''); boss.wait = angry ? s * 0.7 : s; };
    if (boss.act === 'fan') {
      if (boss.count < (angry ? 3 : 2) && passes(0.7 + boss.count * 0.75 - boss.actTime, dt)) sparks.burst(EFFECT.warn, front + boss.dir * 40, boss.y + 118);
      if (boss.actTime > 0.7 + boss.count * 0.75) {
        boss.count++;
        const a = angleTo(front + boss.dir * 40, boss.y + 118);
        for (let i = -1; i <= 1; i++) enemyFire(front + boss.dir * 40, boss.y + 118, a + i * 17, 215);
        hear(ctx, 'enemyshot', { volume: 0.6 });
      }
      if (boss.count >= (angry ? 3 : 2)) rest(1.2);
    } else if (boss.act === 'saw') {
      if (boss.actTime <= dt * 1.5) { sparks.burst(EFFECT.warn, boss.x + boss.dir * 112, boss.y + 34, { scale: 1.3 }); hear(ctx, 'alarm', { volume: 0.35 }); }
      if (!boss.saw && boss.count === 0 && boss.actTime > 0.75) {
        boss.count = 1;
        boss.saw = { x: boss.x + boss.dir * 120, vx: boss.dir * 350, t: 0, look: new Look(ctx, 'boss1_saw', 5.8, [[0, 0, circle(31, PAL.steelLight)], ...[0, 30, 60].map((a): Piece => [0, 0, rect(54, 54, PAL.steelLight, 2), a]), [0, 0, circle(20, PAL.steel)], [0, 0, circle(8, PAL.lampHot)], [0, 12, rect(5, 14, PAL.steelDark, 2)]], false, ['saw']) };
        hear(ctx, 'saw', { volume: 0.7 });
      }
      if (!boss.saw && boss.count) rest(0.9);
    } else if (boss.act === 'rollers') {
      if (boss.count < 2 && passes(0.65 + boss.count * 0.8 - boss.actTime, dt)) sparks.burst(EFFECT.warn, boss.x + boss.dir * 122, boss.y + 24);
      if (boss.actTime > 0.65 + boss.count * 0.8) {
        boss.count++;
        const f = addFoe('roller', clamp(boss.x + boss.dir * 130, arena + 40, arena + W - 40), boss.y, true);
        f.dir = boss.dir;
        hear(ctx, 'clank');
      }
      if (boss.count >= 2) rest(1.4);
    } else if (boss.act === 'charge') {
      if (boss.actTime < 1) { boss.vx = 0; return; }
      if (boss.count === 0) { boss.count = 1; boss.vx = boss.dir * 540; hear(ctx, 'saw'); }
      boss.x += boss.vx * dt;
      if (r.chance(dt * 26)) sparks.burst(EFFECT.exhaust, boss.x - boss.dir * 100, boss.y + 12);
      if (boss.x < arena + 130 || boss.x > arena + W - 130) { boss.x = clamp(boss.x, arena + 130, arena + W - 130); boss.vx = 0; sparks.burst('dust', boss.x + boss.dir * 110, boss.y + 10, { scale: 2 }); hear(ctx, 'boom'); rest(1.5); }
    }
  };

  const waterer = (dt: number): void => {
    const angry = boss.hp < boss.max * 0.45;
    if (boss.act === 'enter') { boss.y = approach(boss.y, arenaY + 272, 190 * dt); if (boss.y <= arenaY + 272) act(''); return; }
    // It slides along its ceiling rail all the time, except while the water beam is on.
    const lane = arenaMid() + Math.sin(boss.count + boss.t * (angry ? 0.75 : 0.5)) * 230;
    if (boss.act !== 'beam') boss.x += (lane - boss.x) * ease(2.2, dt);
    boss.pods.forEach((hp, i) => {
      if (hp <= 0 || boss.act === 'beam') return;
      const p = podAt(i), before = boss.t - dt, every = 1.9;
      if (passes(every - ((boss.t + i * 0.95) % every), dt)) sparks.burst(EFFECT.warn, p.x, p.y - 34, { scale: 0.8 });
      if (Math.floor((boss.t + i * 0.95) / every) !== Math.floor((before + i * 0.95) / every)) { enemyFire(p.x, p.y - 34, angleTo(p.x, p.y - 34), 230); hear(ctx, 'enemyshot', { volume: 0.5 }); }
    });
    if (boss.act === '') {
      boss.wait -= dt;
      if (boss.wait > 0) return;
      const plan = angry ? ['ring', 'beam', 'rain', 'ring', 'drones'] : ['rain', 'beam', 'drones'];
      act(plan[boss.step++ % plan.length]);
      boss.beamX = 0;
    }
    boss.actTime += dt;
    const rest = (s: number): void => { act(''); boss.wait = s; };
    if (boss.act === 'rain') {
      // Falling drops leave one gap to stand in; the gap moves with every row.
      const row = Math.floor(boss.actTime / 0.75);
      if (boss.actTime <= dt * 1.5) sparks.burst(EFFECT.warn, boss.x, boss.y - 50, { scale: 1.6, color: '#7cc8f0' });
      if (row > boss.beamX && row <= 4) {
        boss.beamX = row;
        const gap = r.int(1, 7);
        for (let i = 0; i < 9; i++) if (Math.abs(i - gap) > 1) fire('drop', arena + 60 + i * 105, boss.y - 60 + (i % 2) * 24, -90, 90, { g: 260, life: 4 });
        hear(ctx, 'steam', { volume: 0.4 });
      }
      if (boss.actTime > 4.2) rest(0.9);
    } else if (boss.act === 'beam') {
      const [aim, wide, core] = boss.beam, on = boss.actTime > 1.1 && boss.actTime < 2.1;
      if (boss.actTime < 0.75) boss.x += clamp(body.x - boss.x, -330 * dt, 330 * dt);
      if (!wide.visible && on) { hear(ctx, 'steam'); }
      aim.visible = boss.actTime < 1.1;
      aim.alpha = 0.25 + 0.75 * Math.min(1, boss.actTime / 1.1);
      wide.visible = core.visible = on;
      for (const a of boss.beam) { a.x = boss.x; a.y = boss.y - 50 - 350; }
      wide.scaleX = 1 + Math.sin(boss.t * 9) * 0.05;
      if (on) { if (Math.abs(body.x - boss.x) < 42) hurt(boss.x); if (r.chance(dt * 40)) sparks.burst(EFFECT.spray, boss.x + r.range(-30, 30), arenaY + 6); }
      if (boss.actTime > 2.2) { for (const a of boss.beam) a.visible = false; rest(1); }
    } else if (boss.act === 'drones') {
      if (boss.actTime <= dt * 1.5) for (const s of [-1, 1]) sparks.burst(EFFECT.warn, arenaMid() + s * (W / 2 - 24), arenaY + 190, { scale: 1.4 });
      if (boss.actTime < 0.7) return;
      for (const s of [-1, 1]) { const f = addFoe('drone', arenaMid() + s * (W / 2 + 40), arenaY + 190, true); f.dir = -s; }
      rest(2.6);
    } else if (boss.act === 'ring') {
      const n = Math.floor(boss.actTime / 0.8);
      if (boss.beamX < 3 && passes((boss.beamX + 1) * 0.8 - boss.actTime, dt)) sparks.burst(EFFECT.warn, boss.x, boss.y - 20, { scale: 1.7 });
      if (n > boss.beamX && n <= 3) {
        boss.beamX = n;
        for (let i = 0; i < 11; i++) enemyFire(boss.x, boss.y - 20, 180 + (i + (n % 2) / 2) * 18, 175);
        hear(ctx, 'enemyshot');
      }
      if (boss.actTime > 3) rest(1);
    }
  };

  const bossStep = (dt: number): void => {
    if (!boss.on) return;
    boss.t += dt;
    boss.flash -= dt;
    if (boss.dead) {
      // It sinks to one side, bursts in several places and then falls apart.
      boss.end += dt;
      if (boss.end < 2 && r.chance(dt * 11)) boom(boss.x + r.range(-100, 100), boss.y + (data.stage ? r.range(-40, 40) : r.range(10, 120)), 1.2);
      if (boss.end >= 2 && boss.look) {
        for (let i = 0; i < 4; i++) boom(boss.x + (i - 1.5) * 55, boss.y + 40, 2);
        boss.look.kill();
        boss.look = null;
        for (const [i, p] of boss.podLooks.entries()) if (boss.pods[i] > 0) p.kill();
        boss.podLooks = [];
        for (const a of [...bossBar, bossName]) a.visible = false;
        hear(ctx, 'win');
      }
      if (boss.look) boss.look.place(boss.x, boss.y - boss.end * (data.stage ? 26 : 5), data.stage ? 1 : boss.dir, boss.end * -4);
      return;
    }
    // A pod drifts by now and then: a heart when the gardener is weak, otherwise the next seed weapon.
    if (Math.floor(boss.t / 11) !== Math.floor((boss.t - dt) / 11)) addFoe('pod', arenaMid() + r.range(-160, 160), arenaY + 190, false, hearts <= 2 ? 0 : 1 + (Math.floor(boss.t / 11) % 3));
    if (mode !== 'dead') { if (data.stage === 0) crusher(dt); else waterer(dt); }
    // Before a charge it rears back, like someone taking a run-up; hits push it a little.
    const back = boss.act === 'charge' && boss.actTime < 1 ? Math.sin((Math.min(1, boss.actTime * 1.2) * Math.PI) / 2) : 0;
    const racing = boss.act === 'charge' && boss.actTime >= 1 ? 1 : 0;
    boss.tilt += (back * 7 - racing * 5 + (data.stage ? clamp((arenaMid() + Math.cos(boss.count + boss.t * 0.5) * 115 - arenaMid()) * -0.03, -4, 4) : Math.sin(boss.t * 2) * 0.8) - boss.tilt) * ease(7, dt);
    boss.jolt *= Math.exp(-9 * dt);
    if (back && r.chance(dt * 20)) sparks.burst(EFFECT.exhaust, boss.x - boss.dir * 70, boss.y + 150, { scale: 0.8 });
    const pulse = 1 + Math.sin(boss.t * 6) * 0.03;
    boss.look!.place(boss.x - boss.dir * back * 22 + boss.jolt * 4, boss.y, data.stage ? 1 : boss.dir, boss.tilt, 1, data.stage ? 1 : pulse);
    boss.look!.alpha = boss.flash > 0 ? 0.88 : 1;
    boss.podLooks.forEach((p, i) => { if (boss.pods[i] > 0) { const q = podAt(i); p.place(q.x, q.y); } });
    if (boss.saw) {
      const s = boss.saw;
      s.t += dt;
      s.x += s.vx * dt;
      if (s.x < arena + 34 || s.x > arena + W - 34) { s.vx = -s.vx; s.x = clamp(s.x, arena + 34, arena + W - 34); }
      s.look.place(s.x, boss.y + 30, 1, -Math.sign(s.vx) * s.t * 720);
      if (Math.abs(body.x - s.x) < 38 && pose.foot < boss.y + 54) hurt(s.x);
      if (r.chance(dt * 30)) sparks.burst('sparks', s.x, boss.y + 4, { amount: 0.15, scale: 0.7 });
      if (s.t > 0.5 && Math.sign(s.vx) !== boss.dir && Math.abs(s.x - boss.x) < 120) { s.look.kill(); boss.saw = null; }
    }
    if (data.stage === 0 && Math.abs(body.x - boss.x) < 98 && pose.foot < boss.y + 98) hurt(boss.x);
    const share = Math.max(0, boss.hp / boss.max);
    bossBar[1].scaleX = Math.max(0.001, share);
    hud.find((h) => h.a === bossBar[1])!.x = -200 * (1 - share);
  };

  // ── Frame steps ──
  const steer = (dt: number): void => {
    const s = mode === 'play' && stun <= 0 ? ctx.input.stick('move') : { x: 0, y: 0 };
    const sx = s.x > 0.35 ? 1 : s.x < -0.35 ? -1 : 0, sy = s.y > 0.45 ? 1 : s.y < -0.45 ? -1 : 0;
    const ground = mover.grounded && body.vy <= 0, lock = ctx.input.down('lock') && ground;
    if (sx) pose.face = sx;
    pose.lying = ground && sy < 0 && sx === 0 && !lock && mode === 'play' && stun <= 0;
    pose.aim = sy > 0 ? (sx ? 45 : 90) : sy < 0 && !pose.lying ? (sx || lock ? -45 : -90) : 0;
    if (stun <= 0) body.vx = approach(body.vx, lock || pose.lying ? 0 : sx * RUN, (ground ? 2600 : 1900) * dt);

    const pressed = mode === 'play' && ctx.input.pressed('jump');
    buffer = pressed ? BUFFER : buffer - dt;
    const foot = body.y - BODY_H / 2;
    if (buffer > 0 && stun <= 0 && mode === 'play') {
      if (sy < 0 && !sx && ground && floorAt(body.x, foot + 4, false, BODY_W / 2) > floorAt(body.x, foot + 4, true, BODY_W / 2)) {
        // Down and jump on a walkway: slip below its top, so it no longer holds.
        body.y -= 5;
        body.vy = -120;
        buffer = 0;
      } else if (mover.jump(JUMP)) {
        buffer = 0;
        rising = true;
        hero.sx = 0.82;
        hero.sy = 1.2;
        hear(ctx, 'jump', { volume: 0.5 });
        sparks.burst('dust', body.x, foot + 3, { scale: 0.6, amount: 0.6 });
      }
    }
    // Letting go early makes a short hop.
    if (rising && body.vy > 0 && !ctx.input.down('jump')) { body.vy *= 0.5; rising = false; }
    if (body.vy <= 0) rising = false;
    if (body.vy < -FALL_MAX) body.vy = -FALL_MAX;
  };

  const moveLifts = (dt: number): void => {
    for (const l of lifts) {
      l.phase += dt * 1.05;
      const s = Math.sin(l.phase) * l.reach, x = l.vertical ? l.x : l.x + s, y = l.vertical ? l.y + s : l.y, dx = x - l.a.x, dy = y - l.a.y;
      const riding = mover.grounded && body.vy <= 0 && Math.abs(body.y - BODY_H / 2 - l.a.y - 6) < 3 && Math.abs(body.x - l.a.x) < (l.a.width + BODY_W) / 2;
      l.a.x = x;
      l.a.y = y;
      const top = tops.find((q) => q.a === l.a)!;
      top.l = x - l.a.width / 2;
      top.r = x + l.a.width / 2;
      top.y = y + 6;
      if (riding) { body.x += dx; body.y += dy; }
    }
  };

  /** The player's hit box is flat while lying down. */
  const touches = (x: number, y: number, w: number, h: number): boolean => {
    const cy = pose.lying ? pose.foot + 11 : pose.foot + 27, hh = pose.lying ? 9 : 22, hw = pose.lying ? 20 : 10;
    return Math.abs(body.x - x) < hw + w / 2 && Math.abs(cy - y) < hh + h / 2;
  };

  const moveFoes = (dt: number): void => {
    const playing = mode === 'play';
    for (const f of foes) {
      if (f.dead) continue;
      const spec = FOES[f.kind], gap = Math.abs(f.x - ctx.camera.x), seen = gap < W / 2 + 90;
      f.look.visible = seen;
      if (f.barrel) f.barrel.visible = seen;
      if (!seen) { if (f.wave && gap > W) giveUp(f); continue; }
      f.t += dt;
      f.flash -= dt;
      f.cool -= dt;
      const dist = body.x - f.x, near = Math.abs(dist) < W / 2;
      if (!spec.air) {
        // Ground machines: walk, turn at edges and steps; those of a wave jump over them.
        let vx = 0;
        if (f.kind === 'roller') vx = f.dir * (f.wave ? 165 : 95);
        if (f.kind === 'walker') {
          if (f.t % 0.6 < dt) f.dir = dist > 0 ? 1 : -1;
          vx = Math.abs(dist) < 190 || f.cool < 0.45 ? 0 : f.dir * (f.wave ? 85 : 55);
          if (near && playing && passes(f.cool, dt)) sparks.burst(EFFECT.warn, f.x + f.dir * 34, f.y + 42, { scale: 0.6 });
          if (f.cool <= 0 && near && playing) { f.cool = r.range(2.3, 3.2); f.kick = 1; enemyFire(f.x + f.dir * 38, f.y + 42, f.dir > 0 ? 0 : 180, 235); hear(ctx, 'enemyshot', { volume: 0.4 }); }
        }
        const floor = floorAt(f.x, f.y + 4), ahead = f.x + f.dir * 30, step = groundAt(ahead), landed = f.y <= floor + 0.5 && f.vy <= 0;
        if (vx && landed && (step > f.y + 6 || floorAt(ahead, f.y + 4) < f.y - 8)) {
          if (f.wave && step > -Infinity) { if (step > f.y + 6) f.vy = Math.sqrt(2 * GRAVITY * (step - f.y + 26)); } else if (f.wave) f.vy = 700;
          else { f.dir = -f.dir; vx = 0; }
        }
        f.moving = vx !== 0;
        if (!(groundAt(f.x + Math.sign(vx) * 24) > f.y + 6)) f.x += vx * dt;
        f.vy -= GRAVITY * dt;
        f.y += f.vy * dt;
        if (f.vy <= 0 && f.y <= floor) { f.y = floor; f.vy = 0; }
        if (f.y < -120) { giveUp(f); continue; }
      }
      if (f.kind === 'turret') {
        const want = angleTo(f.x, f.y + 32);
        f.aim += (((want - f.aim + 540) % 360) - 180) * ease(5, dt);
        if (near && playing && passes(f.cool, dt)) sparks.burst(EFFECT.warn, f.x + Math.cos((f.aim * Math.PI) / 180) * 32, f.y + 32 + Math.sin((f.aim * Math.PI) / 180) * 32, { scale: 0.6 });
        if (f.cool <= 0 && near && playing) {
          f.cool = r.range(1.7, 2.3);
          f.kick = 1;
          const a = (f.aim * Math.PI) / 180;
          enemyFire(f.x + Math.cos(a) * 30, f.y + 32 + Math.sin(a) * 30, f.aim, 225);
          hear(ctx, 'enemyshot', { volume: 0.4 });
        }
      }
      if (f.kind === 'drone') {
        if (!f.wave) f.dir = dist > 20 ? 1 : dist < -20 ? -1 : f.dir;
        f.x += f.dir * (f.wave ? 125 : 60) * dt;
        f.y = f.home + Math.sin(f.t * 2.4) * 24;
        if (Math.abs(dist) < 200 && playing && passes(f.cool, dt)) sparks.burst(EFFECT.warn, f.x, f.y - 24, { scale: 0.5, color: '#7cc8f0' });
        if (f.cool <= 0 && Math.abs(dist) < 200 && playing) { f.cool = r.range(1.6, 2.3); f.kick = 1; sparks.burst(EFFECT.spray, f.x, f.y - 26); fire('drop', f.x, f.y - 26, -90, 60, { g: 480, life: 3 }); }
      }
      if (f.kind === 'pod') { f.x += Math.sin(f.t * 1.1) * 40 * dt; f.y = f.home + Math.sin(f.t * 2) * 16; }

      const beat = Math.sin(f.t * 13);
      f.look.play(f.kind === 'walker' && !f.moving ? 'stand' : 'move');
      f.kick *= Math.exp(-7 * dt);
      f.jolt *= Math.exp(-10 * dt);
      // Machines lean, breathe with their engine, draw back before they fire and jerk back when they do.
      const wind = f.kind === 'walker' && near && playing && f.cool < 0.45 ? 1 - Math.max(0, f.cool) / 0.45 : 0;
      const lean = f.kind === 'drone' ? -7 + Math.cos(f.t * 2.4) * 5 - f.kick * 8 : f.kind === 'walker' ? wind * 9 + f.kick * 10 - (f.moving ? 3 + Math.sin(f.t * 12.5) * 2 : 0)
        : f.kind === 'roller' ? Math.sin(f.t * 7) * 1.6 : f.kind === 'pod' ? Math.sin(f.t * 2) * 9 : 0;
      const face = f.kind === 'turret' ? 1 : f.dir, puffing = f.kind === 'turret' ? 1 - f.kick * 0.1 : f.kind === 'pod' ? 1 : 1 + Math.sin(f.t * (f.kind === 'roller' ? 9 : 5)) * 0.018;
      if ((f.puff = (f.puff ?? r.range(0.2, 0.9)) - dt) <= 0 && (f.kind === 'roller' || f.kind === 'walker')) {
        f.puff = r.range(0.5, 0.8);
        sparks.burst(EFFECT.exhaust, f.x - f.dir * 16, f.y + (f.kind === 'roller' ? 58 : 84), { scale: 0.5 });
      }
      f.look.place(f.x + f.jolt * 6, f.y, face, lean + f.jolt * face * -4, 2 - puffing, puffing, (role) =>
        role === 'blade' ? [0, 0, f.t * 700] : role === 'rotor' ? [0, 0, beat * 5] : role === 'wing' ? [0, 0, beat * 22]
          : role === 'legA' ? [Math.sin(f.t * 8) * 7, Math.max(0, Math.cos(f.t * 8)) * 5, 0] : role === 'legB' ? [-Math.sin(f.t * 8) * 7, Math.max(0, -Math.cos(f.t * 8)) * 5, 0]
            : role === 'shearA' ? [0, 0, f.cool < 0.45 ? 16 : beat * 9] : role === 'shearB' ? [0, 0, f.cool < 0.45 ? -16 : -beat * 9] : null);
      if (f.kind === 'turret') {
        const barrel = (f.barrel ??= put(ctx, 0, 0, 5.9, rect(34, 13, PAL.brass, 3)));
        const a = (f.aim * Math.PI) / 180;
        barrel.x = f.x + Math.cos(a) * (22 - f.kick * 9);
        barrel.y = f.y + 32 + Math.sin(a) * (22 - f.kick * 9);
        barrel.angle = f.aim;
        barrel.visible = true;
      }
      f.look.alpha = f.flash > 0 ? 0.8 : 1;
      if (f.kind !== 'pod' && playing && touches(f.x, spec.air ? f.y : f.y + spec.h / 2, spec.w - 14, spec.h - 10)) hurt(f.x);
    }
  };

  const runWaves = (dt: number): void => {
    for (const w of waves) {
      if (w.left <= 0 || body.x < w.x || mode !== 'play') continue;
      w.cool -= dt;
      if (w.cool > 0) continue;
      w.cool = 0.85;
      const x = ctx.camera.x + w.side * (W / 2 + 50), floor = groundAt(x);
      if (w.kind !== 'drone' && floor === -Infinity) { w.side = -w.side; continue; }
      const f = addFoe(w.kind, x, w.kind === 'drone' ? ctx.camera.y + r.range(40, 130) : floor, true);
      f.dir = -w.side;
      w.left--;
      // Two from ahead, then one from behind.
      w.side = w.left % 3 === 1 ? -1 : 1;
    }
  };

  const moveShots = (dt: number): void => {
    const weak = weakSpots();
    for (let i = shots.length - 1; i >= 0; i--) {
      const s = shots[i];
      s.life -= dt;
      s.vy -= s.g * dt;
      s.x += s.vx * dt;
      s.y += s.vy * dt;
      const ground = groundAt(s.x);
      if (s.y < ground) {
        if (s.bounces > 0 && s.y > ground - 40) { s.bounces--; s.y = ground + 2; s.vy = Math.abs(s.vy) * 0.72; hear(ctx, 'land', { volume: 0.25 }); }
        else { s.life = 0; sparks.burst(EFFECT.splat, s.x, s.y, s.mine ? {} : { color: PAL.shot }); }
      }
      if (Math.abs(s.x - ctx.camera.x) > W / 2 + 40 || Math.abs(s.y - ctx.camera.y) > H / 2 + 60) s.life = 0;
      if (s.life > 0) for (const p of props) if (hitProp(p, s)) { s.life = 0; break; }
      if (s.life > 0 && s.mine && (s.trail = (s.trail ?? 0) - dt) <= 0) { s.trail = s.kind === 'pea' ? 0.05 : 0.035; sparks.burst(EFFECT.wake, s.x, s.y, WAKES[s.kind]); }
      if (s.life > 0 && s.mine) {
        for (const f of foes) {
          const spec = FOES[f.kind], cy = spec.air ? f.y : f.y + spec.h / 2;
          if (f.dead || s.done.has(f) || Math.abs(s.x - f.x) > spec.w / 2 + s.r || Math.abs(s.y - cy) > spec.h / 2 + s.r) continue;
          s.done.add(f);
          damage(f, s.dmg, s.x, s.y);
          if (!s.pierce) { s.life = 0; break; }
        }
        if (s.life > 0 && !s.done.has(boss)) for (const w of weak) {
          if (Math.abs(s.x - w.x) > w.w / 2 + s.r || Math.abs(s.y - w.y) > w.h / 2 + s.r) continue;
          // One hit per shot on the machine, the best spot first; a vine passes on without hitting again.
          s.done.add(boss);
          hitBoss(w, s.dmg, s.x, s.y);
          if (!s.pierce) s.life = 0;
          break;
        }
      } else if (s.life > 0 && mode === 'play' && touches(s.x, s.y, 9, 9)) { hurt(s.x); s.life = 0; }
      for (const q of s.parts) { q.x = s.x; q.y = s.y; q.visible = s.life > 0; }
      if (s.life <= 0) { shots.splice(i, 1); idle[s.kind].push(s); }
    }
  };

  const breakPot = (p: Prop): void => {
    p.hp = 0;
    const i = scenery.findIndex((s) => s.a === p.a);
    if (i >= 0) scenery.splice(i, 1);
    p.a.kill();
    p.top!.a.kill();
    tops.splice(tops.indexOf(p.top!), 1);
    hear(ctx, 'boom', { volume: 0.35 });
    sparks.burst(EFFECT.crock, p.x, p.y + 30);
    // A hurt gardener finds a heart in it, a healthy one some points.
    if (hearts <= 3) dropPickup(0, p.x, p.y + 40);
    else { score += 50; say(p.x, p.y + 70, '+50', PAL.gold); }
    showHud();
  };
  /** A shot against the garden; true when the thing stopped it. */
  const hitProp = (p: Prop, s: Shot): boolean => {
    if (p.hp <= 0 || s.done.has(p)) return false;
    const [hw, h] = p.kind === 'pot' ? [24, 64] : p.kind === 'pipe' ? [22, 194] : [26, 184];
    if (Math.abs(s.x - p.x) > hw + s.r || s.y < p.y || s.y > p.y + h) return false;
    s.done.add(p);
    if (p.kind === 'plant') {
      p.v += Math.sign(s.vx) * -60;
      if (p.cool <= 0) { p.cool = 0.25; sparks.burst(EFFECT.rustle, s.x, s.y); }
      return false;
    }
    if (p.kind === 'pipe') {
      sparks.burst(EFFECT.strike, s.x, s.y);
      hear(ctx, 'clank', { volume: 0.25 });
      if (s.mine && p.cool <= 0) { p.cool = 3.5; p.leak = 1.2; p.done.clear(); hear(ctx, 'steam', { volume: 0.35 }); }
      return false;
    }
    p.hp -= s.dmg;
    p.v += Math.sign(s.vx) * -90;
    sparks.burst(EFFECT.rustle, p.x, p.y + 44);
    if (p.hp <= 0) breakPot(p);
    return !s.pierce;
  };
  const tendProps = (dt: number): void => {
    for (const p of props) {
      if (p.hp <= 0 || Math.abs(p.x - ctx.camera.x) > W / 2 + 100) continue;
      p.cool -= dt;
      if (p.leak > 0) {
        // Steam from a pipe that was hit: it scalds every machine that comes near, never the gardener.
        p.leak -= dt;
        if (r.chance(dt * 34)) sparks.burst(EFFECT.steam, p.x + r.range(-34, 34), p.y + r.range(24, 110), { scale: 1.2 });
        for (const f of foes) if (!f.dead && !p.done.has(f) && Math.abs(f.x - p.x) < 90 && f.y < p.y + 170) { p.done.add(f); damage(f, 3, f.x, f.y + 30); }
      }
      if (p.kind === 'pipe') continue;
      const dx = Math.abs(body.x - p.x), near = dx < 44 && pose.foot < p.y + 120 && pose.foot > p.y - 20;
      const push = near && p.kind === 'plant' ? -clamp(body.vx / RUN, -1, 1) * (1 - dx / 44) * 16 : 0;
      if (push && Math.abs(body.vx) > 120 && p.cool <= 0) { p.cool = 0.5; sparks.burst(EFFECT.rustle, p.x, p.y + 50); }
      p.v += ((push - p.angle) * 60 - p.v * 7) * dt;
      p.angle += p.v * dt;
      const deg = p.angle + (p.kind === 'plant' ? Math.sin(t * 1.1 + p.x) * 1.4 : 0), a = (deg * Math.PI) / 180, half = p.a.height / 2;
      p.a.angle = deg;
      p.a.x = p.x - Math.sin(a) * half;
      p.a.y = p.y + Math.cos(a) * half;
    }
  };

  const touchThings = (dt: number): void => {
    for (const p of pickups) {
      if (p.taken) continue;
      p.t += dt;
      p.vy -= 700 * dt;
      p.y += p.vy * dt;
      const floor = floorAt(p.x, p.y + 10) + 26;
      if (p.y < floor) { p.y = floor; p.vy = 0; }
      if (p.y < -60) p.taken = true;
      p.look.place(p.x, p.y + Math.sin(p.t * 4) * 3, 1, 0, 1 + Math.sin(p.t * 5) * 0.06, 1 + Math.sin(p.t * 5) * 0.06);
      if (mode !== 'play' || !touches(p.x, p.y, 40, 44)) continue;
      p.taken = true;
      p.look.kill();
      if (p.kind === 0) {
        hear(ctx, 'heart');
        sparks.burst(EFFECT.bloom, p.x, p.y, { scale: 0.7, amount: 0.6 });
        if (hearts < HEARTS) { hearts++; say(p.x, p.y + 30, '+1', PAL.heart, 28); } else { score += 200; say(p.x, p.y + 30, '+200', PAL.gold); }
      } else {
        level = weapon === p.kind ? 2 : Math.max(1, weapon ? level : 1);
        weapon = p.kind;
        hear(ctx, 'pickup');
        say(p.x, p.y + 34, WEAPON_NAMES[weapon][lang] + (level > 1 ? ' +' : ''), PAL.text, 26);
        sparks.burst('pickup', p.x, p.y, { scale: 1.2, color: ['#ffffff', SEED_COLORS[weapon]], glow: false });
      }
      showHud();
    }
    for (const j of jets) {
      j.t += dt;
      // Two puffs announce the jet, then it blows for a second.
      const beat = j.t % 2.7, on = beat > 1.55, near = Math.abs(j.x - ctx.camera.x) < W / 2 + 40;
      if (on && !j.on && near) hear(ctx, 'steam', { volume: 0.3 });
      j.on = on;
      j.column.visible = on && near;
      if (on && near) { j.column.scaleX = 0.94 + 0.06 * Math.sin(j.t * 9); if (r.chance(dt * 26)) sparks.burst(EFFECT.steam, j.x, j.y + r.range(20, 130)); }
      if (!on && beat > 1.05 && near && r.chance(dt * 16)) sparks.burst(EFFECT.steam, j.x, j.y + 14, { scale: 0.45 });
      if (on && mode === 'play' && touches(j.x, j.y + 70, 24, 128)) hurt(j.x);
    }
    for (const c of flags) {
      if (c.on || mode !== 'play' || Math.abs(body.x - c.x) > 34 || Math.abs(pose.foot - c.y) > 90) continue;
      c.on = true;
      from = c.x;
      c.off.visible = false;
      c.lit.visible = true;
      hearts = HEARTS;
      hear(ctx, 'flag');
      say(c.x, c.y + 120, TEXT.flag[lang], PAL.text, 22);
      sparks.burst(EFFECT.bloom, c.x, c.y + 90);
      showHud();
    }
  };

  const camp = body.x;
  let begun = false;

  const falling = (dt: number): void => {
    const foot = body.y - BODY_H / 2;
    if (mode === 'play' && foot < -90) {
      hear(ctx, 'land');
      hurt(body.x, true);
      if (hearts > 0) setMode('fallen');
    }
    if (mode === 'fallen' && (modeTime += dt) > 0.55) {
      setMode('play');
      body.x = safe.x;
      body.y = safe.y + BODY_H / 2 + 60;
      body.vx = body.vy = 0;
      invuln = SAFE_TIME;
    } else if (mode === 'fallen') { body.vy = 0; body.y = -200; }
    // Remember solid ground well inside its edges as the place to come back to.
    if (mode === 'play' && mover.grounded && body.vy <= 0) {
      const s = tops.find((q) => q.solid && body.x > q.l + 40 && body.x < q.r - 40 && Math.abs(q.y - foot) < 3);
      if (s && !jets.some((j) => Math.abs(j.x - body.x) < 60)) safe = { x: body.x, y: s.y };
    }
  };

  const moveCamera = (dt: number, snap = false): void => {
    // Smoothed twice, so the view starts moving softly after a turn instead of being thrown to the other side.
    lead += (pose.face * 80 - lead) * (snap ? 1 : ease(3, dt));
    look += (lead - look) * (snap ? 1 : ease(3, dt));
    const locked = boss.on, k = (rate: number): number => (snap ? 1 : ease(rate, dt));
    const wantX = locked ? arenaMid() : clamp(body.x + look, W / 2, map.width - W / 2);
    // One base for the height: the floor, bridge or lift under the hero, over a pit the last safe place.
    const foot = body.y - BODY_H / 2, under = floorAt(body.x, foot + 30), base = under > 0 ? under : Math.min(safe.y, foot + 60);
    const wantY = locked ? arenaY + 126 : Math.max(H / 2, base + 126 + Math.max(0, foot - base - 170));
    camX += (wantX - camX) * k(locked ? 3 : 7);
    camY += (wantY - camY) * k(3.5);
    // Whatever happens, the hero stays inside the picture; only a fall into a pit leaves it.
    camX = clamp(camX, body.x - W / 2 + 10, body.x + W / 2 - 10);
    camY = Math.max(H / 2, clamp(camY, foot - 96, foot + 180));
    ctx.camera.x = camX;
    ctx.camera.y = camY;
    for (const h of hud) { h.a.x = camX + h.x; h.a.y = camY + h.y; }
    for (const s of scenery) { const on = Math.abs(s.x - camX) < W / 2 + s.r + 30; if (on !== s.on) { s.on = on; s.a.visible = on; } }
  };

  const finish = (won: boolean): void => {
    if (finished) return;
    finished = true;
    ctx.goto('result', { won, stage: data.stage, score, kills, hits, time: elapsed, hearts, retries: data.retries ?? 0, from } satisfies ResultData);
  };

  ctx.world.spawn({
    x: 0, y: 0,
    update(_self: Actor, dt: number) {
      t += dt;
      if (ctx.input.pressed('pause')) pause();
      // Nothing comes for a player who is still reading: the machines wait for the first step or shot.
      begun ||= data.from !== undefined || Math.abs(body.x - camp) > 30 || ctx.input.down('fire');
      if (mode === 'play' && begun) elapsed += dt;
      invuln -= dt;
      stun -= dt;
      moveLifts(dt);
      steer(dt);
      falling(dt);
      if (!boss.on && body.x > arena + 170) { startBoss(); act('enter'); }

      const grounded = mover.grounded && body.vy <= 0;
      if (grounded && !wasGrounded) { hero.sx = 1.15; hero.sy = 0.85; hear(ctx, 'land', { volume: 0.35 }); sparks.burst('dust', body.x, body.y - BODY_H / 2 + 3, { scale: 0.7, amount: 0.7 }); }
      wasGrounded = grounded;
      if (grounded && Math.abs(body.vx) > 180 && (tread -= dt) <= 0) { tread = 0.17; sparks.burst(EFFECT.tread, body.x - pose.face * 12, body.y - BODY_H / 2 + 3); }
      Object.assign(pose, { x: body.x, foot: body.y - BODY_H / 2, vx: body.vx, vy: body.vy, grounded, hurt: stun > 0 });
      if (mode === 'dead') { pose.lying = true; pose.hurt = false; body.vx = 0; }
      if (mode === 'won' && boss.end > 2.2) { pose.win = true; pose.aim = 90; }
      hero.step(pose, dt);
      hero.alpha = mode === 'fallen' ? 0 : invuln > 0 && mode === 'play' ? 1 - 0.45 * Math.min(1, invuln * 3) : 1;

      shoot(dt);
      runWaves(begun ? dt : 0);
      moveFoes(begun ? dt : 0);
      bossStep(dt);
      moveShots(dt);
      touchThings(dt);
      tendProps(dt);
      moveCamera(dt);
      showSigns(dt);
      for (const b of boards) { b.a.x = b.on.x; b.a.y = b.on.y - 6; b.a.visible = b.on.visible; }
      sky(dt);
      if (mode === 'dead' || mode === 'won') {
        modeTime += dt;
        if (modeTime > (mode === 'dead' ? 1.6 : 4.6)) finish(mode === 'won');
      }
    },
  });
  showHud();
  moveCamera(0, true);
  sky(0);
}

// ───────── Entry ─────────

/** Cut by tools/fonts.mjs to the characters used here; see fonts.json. */
/** `num`: the 0 of the Chinese font looks like a box. */
const FONTS = {
  num: 'fonts/sign.ttf',
  sign: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/sign-zh.ttf' },
  title: { ja: 'fonts/sign.ttf', en: 'fonts/sign.ttf', zh: 'fonts/title-zh.ttf' },
};

export default defineGame({
  screen: { width: W, height: H, orientation: 'landscape' },
  assets: { fonts: FONTS, images: IMAGES, sheets: SHEETS, sounds: SOUNDS, music: MUSIC },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    fire: { kind: 'button', label: 'Fire', keys: ['KeyJ', 'KeyX', 'Enter'] },
    jump: { kind: 'button', label: 'Jump', keys: ['Space', 'KeyZ'] },
    lock: { kind: 'button', label: 'Aim', keys: ['KeyK', 'KeyC', 'ShiftLeft'] },
    pause: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP'] },
  },
  start: 'title',
  scenes: {
    // Menus are tapped directly, so the touch pads would only cover them.
    title: { enter: enterTitle, controls: 'none' },
    play: { enter: enterPlay, controls: ['move', 'fire', 'jump', 'lock'] },
    result: { enter: enterResult, controls: 'none' },
  },
});
