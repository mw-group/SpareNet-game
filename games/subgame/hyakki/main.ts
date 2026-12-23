// Hyakki: Night Parade. A top-down survival action game.
//
// One thumb moves the young talisman master, attacks are automatic. Survive five minutes
// until dawn, or defeat the Lord of the Night that appears after four.
//
// Everything on the field is pooled: actors are created once, then hidden and reused, and
// every kind has a hard cap. The game moves all actors and checks all contacts itself, so
// a level-up or pause menu freezes the field simply by not stepping it.
import { defineGame, type Actor, type Color, type Ctx, type ShapeDef, type TextDef } from '../../../engine/api/core';
import { fx, type Emitter, type Fx } from '../../../engine/api/fx';
import { skin, type Bar, type Face, type Skin, type SkinStyle } from '../../../engine/api/skin';
import * as E from './effects';

const W = 540;
const H = 960;
const RUN_SECONDS = 300;
const BOSS_AT = 240;
const HIDDEN = 99999;

const LAYER = { ground: -30, decor: -20, aura: -5, gem: 2, warn: 4, foe: 10, hero: 20, shot: 25, dark: 28, spark: 30, hud: 50, shade: 60, box: 64, label: 66 };

const PAL = {
  ground: '#1b2738', paving: '#263449', grass: '#2c4a48', stone: '#5a6880', glow: '#ffc76a22', flame: '#ffd68a',
  ink: '#10131f', paper: '#fff6df', red: '#d8433b', gold: '#f3c04b', text: '#fdf6e3', dim: '#aab4cc',
  hp: '#ff6a5a', xp: '#6fe0c8', soot: '#3b3226',
};

// Pictures and the size they are shown at. The files (assets/img/<name>.png) hold more pixels than
// that, so they stay sharp on phones. A figure whose name is in READY is drawn with its picture,
// every other one with the coloured shapes below. See art.md.
const SIZES: Record<string, [number, number]> = {
  hero: [64, 80], lantern: [48, 56], boss: [230, 230], wisp: [44, 44], umbrella: [60, 64], wall: [80, 88], crow: [60, 44], ink: [52, 52],
  shiki: [36, 40], stoneLantern: [108, 120], peach: [36, 36], paving: [128, 64], grass: [32, 28],
  shot: [46, 22], bullet: [30, 30], gem: [26, 28], gemBig: [40, 42], lily: [58, 62], jizo: [56, 72], mossrock: [76, 56], stump: [70, 60], ground: [512, 512],
  sigil: [200, 200], 'w-enso': [124, 124], 'stroke-ink': [540, 92], 'stroke-red': [760, 150], light: [250, 250], dark: [W * 1.4, H * 1.2], red: [W * 1.4, H * 1.2], 'sky-night': [540, 960], 'sky-day': [540, 960],
};
const ICON: [number, number] = [84, 84];
const READY: string[] = [
  'hero', 'boss', 'lantern', 'wisp', 'umbrella', 'wall', 'crow', 'ink', 'shiki', 'stoneLantern', 'peach', 'paving', 'grass', 'sky-night', 'sky-day',
  'icon-ofuda', 'icon-haste', 'icon-power', 'icon-pierce', 'icon-barrier', 'icon-shiki', 'icon-thunder', 'icon-sandal', 'icon-bell', 'icon-sake', 'icon-peach',
];
READY.push(
  'shot', 'bullet', 'gem', 'gemBig', 'lily', 'jizo', 'mossrock', 'stump', 'ground', 'btn-main', 'btn-side', 'card', 'panel', 'plaque', 'bar',
  'w-enso', 'w-bolt', 'w-blot', 'w-smoke', 'w-petal', 'w-scrap', 'sigil', 'stroke-ink', 'stroke-red', 'light', 'dark', 'red',
);
const IMAGES: Record<string, string> = Object.fromEntries(READY.map((name) => [name, `img/${name}.png`]));
function picture(name: string, scale = 1): { image: string; size: { width: number; height: number } } {
  const [width, height] = SIZES[name] ?? ICON;
  return { image: name, size: { width: width * scale, height: height * scale } };
}

// ───────── Look: letters, lacquer, paper ─────────

// Brush letters for titles and names, a firm book face for everything that must be read quickly.
// Chinese has its own pair, because the Japanese faces lack its simplified characters. Its brush also has the bolder Latin letters.
const FONTS: Record<string, Record<string, string>> = {
  brush: { ja: 'fonts/brush.ttf', en: 'fonts/brush-zh.ttf', zh: 'fonts/brush-zh.ttf' },
  text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' },
};
const SHADE = { color: '#080a16', dy: -2, blur: 3 };
type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
const GILT: Letters = { gradient: ['#fff6cf', '#e2a63c'], outline: { color: '#2a1408', width: 4 }, shadow: SHADE };

/** Nine-part pictures. `file` is how many picture pixels make one shown pixel. */
const plate = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
const PLATES: Record<string, Face> = {
  main: plate('btn-main', [44, 24, 44, 24]), side: plate('btn-side', [44, 24, 44, 24]), card: plate('card', [40, 34, 40, 34], 2), panel: plate('panel', [46, 50, 46, 50], 2), plaque: plate('plaque', [22, 18, 22, 18]), frame: plate('bar', [22, 10, 22, 10]),
  mark: { color: '#ffe9a6', color2: '#f0b545', radius: 20 },
};
const STYLE: SkinStyle = { panels: PLATES, bar: { back: { color: '#0a0c18', radius: 4 }, fill: { color: '#a5f5df', color2: '#36a894', radius: 4, gloss: 0.4 }, padding: 1 },
  controls: { alpha: 0.75, button: { color: '#1b2140', color2: '#0a0c1c', border: { color: '#e0b054', width: 3 }, edge: 0, gloss: 0.2, text: { font: 'text', color: '#ffe3a0' } } } };
// The bar over the hero is too low for a picture frame.
const SMALL_BAR: SkinStyle = { bar: { back: { color: '#12141fd8', radius: 5, border: { color: '#e0b054', width: 1.5 } }, fill: { radius: 3, gloss: 0.4 }, padding: 2.5 } };
let sk: Skin;
let small: Skin;
let fire: Fx;
/** Every scene starts with its own set of plates and effects. */
function dress(ctx: Ctx): void {
  // The last skin of a scene also dresses the touch buttons, so the main one comes last.
  small = skin(ctx, SMALL_BAR); sk = skin(ctx, STYLE); fire = fx(ctx, { layer: LAYER.spark, limit: 420 });
}

// ───────── Text ─────────

const TEXT = {
  ja: {
    title: '百鬼夜行', subtitle: '夜明けまで、生きのびろ', start: 'はじめる', best: 'ベスト', rank: 'ランキング',
    hintMove: '指でドラッグ / 矢印キーで移動', hintAttack: 'お札は自動で飛ぶ。よけて生きのびよう', hintGem: '魂を集めると強くなる',
    level: 'Lv', choose: 'ひとつ選ぶ', isNew: 'NEW', pause: 'ひと休み', resume: 'つづける', retry: 'もう一度', home: 'タイトルへ',
    dawnIn: '夜明けまで', bossWarn: '夜の主が来る', bossName: '夜の主', swarm: '妖の群れ', elite: '大妖怪', win: '夜明け', winBoss: '夜の主を祓った',
    lose: '力尽きた', revive: '広告を見て復活', giveUp: 'あきらめる', reviveTitle: 'まだ戦える？',
    kills: '祓った数', time: '生存', score: 'スコア', newBest: '新記録',
  },
  zh: {
    title: '百鬼夜行', subtitle: '活到天亮', start: '开始', best: '最高分', rank: '排行榜',
    hintMove: '手指拖动 / 方向键移动', hintAttack: '符咒会自动飞出，躲开妖怪活下去', hintGem: '收集魂魄会变强',
    level: 'Lv', choose: '选择一项', isNew: 'NEW', pause: '歇一会儿', resume: '继续', retry: '再来一次', home: '回到标题',
    dawnIn: '距离天亮', bossWarn: '夜之主来了', bossName: '夜之主', swarm: '妖怪成群', elite: '大妖怪', win: '天亮了', winBoss: '祓除了夜之主',
    lose: '力竭倒下', revive: '看广告复活', giveUp: '放弃', reviveTitle: '还能再战？',
    kills: '祓除', time: '存活', score: '得分', newBest: '新纪录',
  },
  en: {
    title: 'HYAKKI', subtitle: 'Survive the night parade', start: 'Start', best: 'Best', rank: 'Ranking',
    hintMove: 'Drag, or use the arrow keys, to move', hintAttack: 'Talismans fly on their own. Stay alive', hintGem: 'Collect souls to grow stronger',
    level: 'Lv', choose: 'Choose one', isNew: 'NEW', pause: 'Paused', resume: 'Resume', retry: 'Try again', home: 'Title',
    dawnIn: 'Until dawn', bossWarn: 'The Lord of the Night comes', bossName: 'Lord of the Night', swarm: 'A swarm gathers', elite: 'A great yokai', win: 'Dawn breaks', winBoss: 'The Lord is banished',
    lose: 'You fell', revive: 'Watch an ad to revive', giveUp: 'Give up', reviveTitle: 'Fight on?',
    kills: 'Banished', time: 'Survived', score: 'Score', newBest: 'New best',
  },
};
type Words = typeof TEXT.en;
type Lang = keyof typeof TEXT;

function langOf(ctx: Ctx): Lang {
  const l = ctx.platform.lang.slice(0, 2);
  return l === 'ja' || l === 'zh' ? l : 'en';
}

// ───────── Upgrades ─────────

type UpId = 'ofuda' | 'haste' | 'power' | 'pierce' | 'barrier' | 'shiki' | 'thunder' | 'bell' | 'sandal' | 'sake' | 'peach';
interface Upgrade { seal: string; color: Color; max: number; name: Record<Lang, string>; desc: Record<Lang, string> }

const UPGRADES: Record<UpId, Upgrade> = {
  ofuda: { seal: '符', color: '#d8433b', max: 5, name: { ja: '重ね符', zh: '叠符', en: 'More Talismans' }, desc: { ja: '一度に飛ぶお札が1枚ふえる', zh: '每次多飞出一张符', en: 'Throw one more at a time' } },
  haste: { seal: '速', color: '#3f8fd8', max: 5, name: { ja: '早書き', zh: '疾书', en: 'Swift Brush' }, desc: { ja: 'お札を投げる間隔が短くなる', zh: '出符间隔变短', en: 'Throw talismans faster' } },
  power: { seal: '力', color: '#c96a2b', max: 5, name: { ja: '濃い墨', zh: '浓墨', en: 'Dark Ink' }, desc: { ja: 'すべての攻撃が強くなる', zh: '所有攻击变强', en: 'All attacks hit harder' } },
  pierce: { seal: '貫', color: '#7a55c7', max: 3, name: { ja: '貫き符', zh: '贯穿符', en: 'Piercing' }, desc: { ja: 'お札が妖怪を1体多く貫く', zh: '符咒多贯穿一只妖怪', en: 'Pass through one more yokai' } },
  barrier: { seal: '界', color: '#2f9e94', max: 5, name: { ja: '結界', zh: '结界', en: 'Barrier' }, desc: { ja: 'まわりの妖怪を焼き、遅くする', zh: '灼烧并减慢身边的妖怪', en: 'Burns and slows those near you' } },
  shiki: { seal: '式', color: '#b34a86', max: 5, name: { ja: '式神', zh: '式神', en: 'Paper Spirits' }, desc: { ja: '紙の式神がまわりを守る', zh: '纸式神环绕护身', en: 'Spirits circle and strike' } },
  thunder: { seal: '雷', color: '#b8932a', max: 5, name: { ja: '雷符', zh: '雷符', en: 'Thunder' }, desc: { ja: '妖怪の上に雷が落ちる', zh: '天雷劈向妖怪', en: 'Lightning strikes yokai' } },
  bell: { seal: '鈴', color: '#5a8f3c', max: 3, name: { ja: '魂寄せの鈴', zh: '引魂铃', en: 'Soul Bell' }, desc: { ja: '遠くの魂を引きよせる', zh: '从更远处吸引魂魄', en: 'Draw souls from farther away' } },
  sandal: { seal: '足', color: '#4d6fb5', max: 3, name: { ja: '韋駄天の草履', zh: '疾行草鞋', en: 'Swift Sandals' }, desc: { ja: '足が速くなる', zh: '移动变快', en: 'Move faster' } },
  sake: { seal: '酒', color: '#a8573f', max: 4, name: { ja: 'お神酒', zh: '神酒', en: 'Sacred Sake' }, desc: { ja: '最大体力がふえ、少し回復', zh: '体力上限提高并恢复一些', en: 'More max health, heals a little' } },
  peach: { seal: '桃', color: '#d67a94', max: 99, name: { ja: '魔除けの桃', zh: '辟邪桃', en: 'Charm Peach' }, desc: { ja: '体力を半分回復する', zh: '恢复一半体力', en: 'Restore half your health' } },
};
const WEAPONS: UpId[] = ['barrier', 'shiki', 'thunder'];

// ───────── Figures (drawn with shapes until the pictures exist) ─────────

interface Part { x?: number; y?: number; a?: number; sx?: number; sy?: number; shape: ShapeDef }
const box = (width: number, height: number, color: Color, radius = 0, at: Partial<Part> = {}): Part => ({ ...at, shape: { kind: 'rect', width, height, color, radius } });
const dot = (radius: number, color: Color, x = 0, y = 0, at: Partial<Part> = {}): Part => ({ ...at, x, y, shape: { kind: 'circle', radius, color } });

const FIGURES: Record<string, Part[]> = {
  hero: [
    box(30, 14, '#b9362f', 5, { y: -17 }), box(36, 26, '#f7f3e8', 9, { y: -3 }), box(8, 22, '#d9d3c2', 4, { x: -18, y: -4, a: -14 }), box(8, 22, '#d9d3c2', 4, { x: 18, y: -4, a: 14 }),
    dot(13, '#ffdcb8', 0, 16), box(18, 16, '#1a1c2b', 4, { y: 32 }), box(26, 5, '#1a1c2b', 2, { y: 25 }), dot(2.2, '#1a1c2b', 0, 15), dot(2.2, '#1a1c2b', 9, 15),
  ],
  lantern: [box(34, 40, '#f07a3c', 15), box(34, 4, '#c65424', 2, { y: 8 }), box(20, 6, '#3a2a30', 2, { y: 21 }), box(18, 5, '#3a2a30', 2, { y: -21 }), dot(8, '#fff6df', 3, 4), dot(4, '#2a1a22', 5, 4), box(9, 13, '#ff8fa3', 4, { x: 3, y: -13 })],
  wisp: [dot(16, '#3fa9e055'), dot(12, '#58c6f0'), dot(7, '#d9f8ff', 0, -2), dot(2, '#12324a', -1, 0), dot(2, '#12324a', 5, 0)],
  umbrella: [box(5, 26, '#d9b483', 2, { y: -16 }), box(48, 26, '#9a5bd0', 13, { y: 7 }), box(48, 6, '#7440a8', 3, { y: -3 }), dot(7, '#fff6df', 3, 9), dot(3.5, '#2a1a22', 5, 9)],
  wall: [box(66, 74, '#8b93a8', 9), box(48, 7, '#5d6580', 3, { y: 16 }), dot(5, '#ffe08a', -12, 6), dot(5, '#ffe08a', 14, 6), box(26, 5, '#5d6580', 2, { x: 2, y: -14 }), box(4, 18, '#6f7790', 2, { x: -22, y: -20, a: 24 })],
  crow: [box(30, 9, '#6f82cf', 4, { x: -11, y: 6, a: -28 }), box(30, 9, '#6f82cf', 4, { x: -9, y: -7, a: 26 }), dot(12, '#8d9ee6'), box(13, 6, '#f3c04b', 2, { x: 15 }), dot(2.5, '#1a1c2b', 5, 3)],
  ink: [box(36, 28, '#2f7f86', 9, { y: -4 }), box(42, 8, '#4fb0b3', 3, { y: 11 }), dot(8, '#141826', -6, 16), dot(4, '#fff27a', -3, -2), dot(4, '#fff27a', 9, -2)],
  boss: [
    box(22, 58, '#c9b48c', 9, { x: -44, y: 80, a: 24 }), box(22, 58, '#c9b48c', 9, { x: 44, y: 80, a: -24 }), dot(88, '#8a5ad8'), dot(79, '#3a2466'),
    dot(29, '#fff6df', 0, 12), dot(14, '#d8433b', 0, 10), dot(6, '#1a0f22', 0, 10),
    dot(9, '#ffe08a', -46, 30), dot(9, '#ffe08a', 46, 30), dot(7, '#ffe08a', -54, -4), dot(7, '#ffe08a', 54, -4), box(70, 16, '#170c26', 8, { y: -42 }), box(9, 14, '#fff6df', 3, { x: -22, y: -39 }), box(9, 14, '#fff6df', 3, { x: 22, y: -39 }),
  ],
  shot: [box(26, 13, '#fff6df', 2), box(14, 3, '#d8433b', 1), box(3, 9, '#d8433b', 1, { x: 6 })],
  shiki: [dot(17, '#ff9ed022'), box(9, 22, '#fff6df', 3), box(26, 8, '#fff6df', 3, { y: 3 }), dot(6, '#fff6df', 0, 13), dot(1.8, '#d8433b', 0, 13)],
  bullet: [dot(11, '#ff5ca855'), dot(7, '#ff5ca8'), dot(3, '#ffe3f0')],
  gem: [dot(10, '#6fe0c833'), box(10, 10, '#6fe0c8', 2, { a: 45 }), dot(2, '#eafffa')],
  gemBig: [dot(17, '#f3c04b33'), box(17, 17, '#f3c04b', 3, { a: 45 }), dot(4, '#fffbe6')],
  peach: [dot(18, '#ff9ab033'), dot(11, '#ff9ab0'), box(10, 5, '#7cc46a', 2, { x: 6, y: 12, a: 25 })],
  stoneLantern: [dot(54, PAL.glow, 0, 14), box(12, 34, PAL.stone, 2, { y: -12 }), box(30, 22, PAL.stone, 4, { y: 14 }), box(12, 11, PAL.flame, 2, { y: 14 }), box(40, 8, '#6d7c96', 3, { y: 28 })],
  paving: [box(66, 44, PAL.paving, 8), box(40, 30, PAL.paving, 7, { x: 58, y: -12 })],
  grass: [box(4, 16, PAL.grass, 2, { x: -7, a: 18 }), box(4, 21, PAL.grass, 2, { y: 2 }), box(4, 15, PAL.grass, 2, { x: 7, a: -18 })],
};

/** A drawn thing made of several shapes, or of one picture. Created once, then moved and hidden. */
class Figure {
  private parts: { actor: Actor; p: Part }[];
  private shown = true;
  constructor(ctx: Ctx, name: string, layer: number, tag?: string) {
    const list: (Part | null)[] = IMAGES[name] ? [null] : FIGURES[name];
    this.parts = list.map((p, i) => ({
      p: p ?? { shape: { kind: 'circle', radius: 1, color: '#ffffff' } },
      actor: ctx.world.spawn({ x: HIDDEN, y: 0, ...(p ? { shape: p.shape } : picture(name)), layer: layer + i * 0.01, tags: tag && i === 0 ? [tag] : undefined }),
    }));
  }
  /** `flip` is 1 or -1 and mirrors the figure left to right. */
  put(x: number, y: number, flip = 1, sx = 1, sy = 1, angle = 0): void {
    const rad = (angle * Math.PI) / 180, cos = Math.cos(rad), sin = Math.sin(rad);
    for (const { actor, p } of this.parts) {
      const ox = (p.x ?? 0) * flip * sx, oy = (p.y ?? 0) * sy;
      actor.x = x + ox * cos - oy * sin;
      actor.y = y + ox * sin + oy * cos;
      actor.angle = angle + (p.a ?? 0) * flip;
      actor.scaleX = (p.sx ?? 1) * sx * flip;
      actor.scaleY = (p.sy ?? 1) * sy;
    }
    if (!this.shown) this.show(true);
  }
  alpha(v: number): void { for (const q of this.parts) q.actor.alpha = v; }
  show(on: boolean): void {
    this.shown = on;
    for (const { actor } of this.parts) {
      actor.visible = on;
      // Hidden actors are parked far away so nothing can tap or find them on the field.
      if (!on) actor.x = HIDDEN;
    }
  }
}

/** Fixed number of reusable items. `take` returns null when all are in use. */
class Pool<T extends { on: boolean }> {
  readonly items: T[] = [];
  constructor(private cap: number, private make: () => T) {}
  take(): T | null {
    let it = this.items.find((i) => !i.on);
    if (!it) {
      if (this.items.length >= this.cap) return null;
      it = this.make();
      this.items.push(it);
    }
    it.on = true;
    return it;
  }
  get used(): number { let n = 0; for (const i of this.items) if (i.on) n++; return n; }
}

// ───────── Menus ─────────

/** A column of tappable boxes, also usable with up/down and Enter. */
class Menu {
  private boxes: { box: Actor; extras: Actor[]; x: number; y: number; fn: () => void; keep: boolean }[] = [];
  private others: Actor[] = [];
  private cursor: Actor;
  private sel = 0;
  /** Starts true: a direction held since before the menu opened must not move the cursor. */
  private held = true;
  private wait = 0.3;
  private done = false;
  constructor(private ctx: Ctx, private cx: number, private cy: number, w: number, h: number, private direct = true) {
    this.cursor = sk.panel({ x: HIDDEN, y: 0, width: w + 16, height: h + 16, style: 'mark', layer: LAYER.box - 1 });
    this.cursor.visible = false;
  }
  shade(color: Color): void { this.add(this.ctx.world.spawn({ x: this.cx, y: this.cy, shape: { kind: 'rect', width: W * 1.4, height: H * 1.2, color }, layer: LAYER.shade })); }
  text(y: number, text: string, size: number, color: Color = PAL.text, x = 0, more: Letters = {}): Actor {
    const a = this.ctx.world.spawn({ x: this.cx + x, y: this.cy + y, text: { text, size, color, align: 'center', font: 'text', shadow: SHADE, ...more }, layer: LAYER.label });
    this.add(a);
    return a;
  }
  panel(y: number, width: number, height: number): void { this.add(sk.panel({ x: this.cx, y: this.cy + y, width, height, style: 'panel', layer: LAYER.box - 2 })); }
  picture(x: number, y: number, name: string, scale: number): void { this.add(this.ctx.world.spawn({ x: this.cx + x, y: this.cy + y, ...picture(name, scale), layer: LAYER.box })); }
  add(a: Actor): void { this.others.push(a); }
  item(y: number, w: number, h: number, style: string, fn: () => void, extras: Actor[], delay = 0, keep = false): void {
    const a = sk.panel({ x: this.cx, y: this.cy + y, width: w, height: h, style, layer: LAYER.box });
    const it = { box: a, extras, x: this.cx, y: this.cy + y, fn, keep };
    const index = this.boxes.length;
    this.boxes.push(it);
    a.onTap(() => { if (this.wait <= 0) { this.sel = index; this.choose(); } });
    // Boxes slide in from below, one after another.
    for (const q of [a, ...extras]) {
      const y0 = q.y;
      q.y = y0 - 50; q.alpha = 0;
      this.ctx.time.after(delay, () => { if (q.alive) void q.tween({ y: y0, alpha: 1 }, 0.22, 'back'); });
    }
  }
  button(y: number, label: string, fn: () => void, primary = false, delay = 0, keep = false): void {
    const t = this.ctx.world.spawn({ x: this.cx, y: this.cy + y, text: { text: label, size: 31, align: 'center', font: 'brush', ...GILT, outline: { color: primary ? '#5a1410' : '#0c1024', width: 4 } }, layer: LAYER.label });
    this.item(y, 330, 72, primary ? 'main' : 'side', fn, [t], delay, keep);
  }
  update(dt: number): void {
    if (this.done) return;
    this.wait -= dt;
    const v = this.ctx.input.stick('move').y;
    if (Math.abs(v) < 0.4) this.held = false;
    else if (!this.held) {
      this.held = true;
      if (this.cursor.visible) this.sel = (this.sel + (v < 0 ? 1 : this.boxes.length - 1)) % this.boxes.length;
      this.cursor.visible = true;
      sfx(this.ctx, 'tap', 0.4);
    }
    if (this.cursor.visible) { const b = this.boxes[this.sel]; this.cursor.x = b.x; this.cursor.y = b.y; }
    if (this.ctx.input.pressed('menu') && this.wait <= 0) {
      if (this.direct || this.cursor.visible) this.choose();
      else this.cursor.visible = true;
    }
  }
  private choose(): void {
    if (this.done) return;
    sfx(this.ctx, 'pick', 0.7);
    const it = this.boxes[this.sel];
    for (const a of [it.box, ...it.extras]) void a.tween({ scaleX: 1.06, scaleY: 1.06 }, 0.09, 'out');
    if (it.keep) {
      // The action opens something outside the game, so the menu stays.
      this.wait = 0.4;
      this.ctx.time.after(0.12, () => { for (const a of [it.box, ...it.extras]) if (a.alive) void a.tween({ scaleX: 1, scaleY: 1 }, 0.09); });
      it.fn();
      return;
    }
    this.done = true;
    this.ctx.time.after(0.12, () => { this.close(); it.fn(); });
  }
  close(): void {
    this.done = true;
    for (const b of this.boxes) { b.box.kill(); for (const e of b.extras) e.kill(); }
    for (const a of this.others) a.kill();
    this.cursor.kill();
  }
}

// ───────── Sound ─────────

const lastPlayed: Record<string, number> = {};
let soundClock = 0;
/** Plays a sound, but never the same one twice within `gap` seconds. */
function sfx(ctx: Ctx, name: string, volume = 1, gap = 0.05): void {
  if (soundClock - (lastPlayed[name] ?? -9) < gap) return;
  lastPlayed[name] = soundClock;
  ctx.audio.play(name, { volume });
}

type Piece = 'night1' | 'night2' | 'night3' | 'night4' | 'battle';
/** Seconds of four bars: the pieces of the night go over into each other only there. */
const FOUR_BARS: Record<Piece, number> = { night1: 960 / 112, night2: 960 / 112, night3: 960 / 112, night4: 960 / 112, battle: 960 / 138 };
/** How long the drum roll in 'swell' and in 'boss' leads up to its stroke. */
const SWELL = 60 / 56, ENTRY = 0.95, MUSIC = 0.45;
/** Plays the music of a run: another piece every minute, denser each time. The music goes on while the game is paused, so it has its own clock. */
class Score {
  private now: Piece | null = null;
  private since = 0;
  private next: { piece: Piece; at: number; rolled: boolean } | null = null;
  constructor(private ctx: Ctx) {}

  private start(piece: Piece, at = Date.now() / 1000): void { this.now = piece; this.since = at; this.next = null; this.ctx.audio.music(piece, { volume: MUSIC }); }
  stop(): void { this.now = null; this.next = null; this.ctx.audio.music(null); }
  /** The boss enters on the stroke of his own sound. */
  boss(): void { this.next = { piece: 'battle', at: Date.now() / 1000 + ENTRY, rolled: true }; }

  update(piece: Piece): void {
    const t = Date.now() / 1000;
    if (!this.now) { this.start(piece); return; }
    if (this.next) {
      if (!this.next.rolled && t >= this.next.at - SWELL) { this.next.rolled = true; sfx(this.ctx, 'swell', 0.6); }
      if (t >= this.next.at) this.start(this.next.piece, t);
    } else if (piece !== this.now) {
      const four = FOUR_BARS[this.now];
      this.next = { piece, at: this.since + Math.ceil((t + SWELL - this.since) / four) * four, rolled: false };
    }
  }
}

// ───────── Yokai ─────────

type Kind = 'lantern' | 'wisp' | 'umbrella' | 'wall' | 'crow' | 'ink' | 'boss';
interface KindDef { hp: number; speed: number; r: number; hurt: number; soul: number; cap: number; color: Color }
const KINDS: Record<Kind, KindDef> = {
  lantern: { hp: 16, speed: 66, r: 20, hurt: 8, soul: 1, cap: 30, color: '#f07a3c' },
  wisp: { hp: 9, speed: 108, r: 14, hurt: 6, soul: 1, cap: 26, color: '#58c6f0' },
  umbrella: { hp: 24, speed: 210, r: 21, hurt: 10, soul: 2, cap: 16, color: '#9a5bd0' },
  wall: { hp: 95, speed: 40, r: 35, hurt: 15, soul: 5, cap: 8, color: '#8b93a8' },
  crow: { hp: 14, speed: 250, r: 14, hurt: 9, soul: 1, cap: 14, color: '#8d9ee6' },
  ink: { hp: 26, speed: 62, r: 19, hurt: 8, soul: 3, cap: 8, color: '#4fb0b3' },
  boss: { hp: 3600, speed: 62, r: 82, hurt: 20, soul: 0, cap: 1, color: '#8a5ad8' },
};

interface Stage { from: number; every: number; cap: number; mix: Partial<Record<Kind, number>> }
const STAGES: Stage[] = [
  { from: 0, every: 0.95, cap: 14, mix: { lantern: 1 } },
  { from: 25, every: 0.7, cap: 22, mix: { lantern: 3, wisp: 2 } },
  { from: 60, every: 0.55, cap: 28, mix: { lantern: 3, wisp: 2, umbrella: 2 } },
  { from: 105, every: 0.46, cap: 33, mix: { lantern: 3, wisp: 2, umbrella: 2, crow: 2, ink: 1 } },
  { from: 150, every: 0.4, cap: 38, mix: { lantern: 3, wisp: 3, umbrella: 2, crow: 2, ink: 1, wall: 1 } },
  { from: 200, every: 0.33, cap: 44, mix: { lantern: 3, wisp: 3, umbrella: 3, crow: 2, ink: 2, wall: 2 } },
  { from: BOSS_AT, every: 0.9, cap: 18, mix: { lantern: 2, wisp: 3 } },
];
/** One-off moments between the steady stages. */
const MOMENTS: { at: number; what: 'ring' | 'flock' | 'elite' | 'boss'; kind: Kind; count: number }[] = [
  { at: 50, what: 'ring', kind: 'lantern', count: 12 },
  { at: 85, what: 'elite', kind: 'umbrella', count: 1 },
  { at: 120, what: 'flock', kind: 'crow', count: 8 },
  { at: 145, what: 'elite', kind: 'lantern', count: 1 },
  { at: 175, what: 'ring', kind: 'wisp', count: 18 },
  { at: 210, what: 'elite', kind: 'wall', count: 1 },
  { at: BOSS_AT, what: 'boss', kind: 'boss', count: 1 },
];

interface Foe {
  on: boolean; id: number; kind: Kind; fig: Figure; x: number; y: number; vx: number; vy: number; kx: number; ky: number;
  hp: number; full: number; size: number; r: number; age: number; punch: number; act: number; step: number; orb: number; slow: boolean; flip: number; elite: boolean;
}
interface Shot { on: boolean; fig: Figure; x: number; y: number; vx: number; vy: number; angle: number; life: number; pierce: number; hit: number[] }
interface Bullet { on: boolean; fig: Figure; x: number; y: number; vx: number; vy: number; life: number }
interface Gem { on: boolean; fig: Figure; kind: 'gem' | 'gemBig' | 'peach'; x: number; y: number; value: number; pull: number; age: number }
interface Decor { fig: Figure; x: number; y: number; flip: number; light?: Actor }

interface Outcome { win: boolean; bossDown: boolean; time: number; kills: number; level: number; score: number }

const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
const clock = (s: number): string => { const n = Math.max(0, Math.ceil(s)); return Math.floor(n / 60) + ':' + ('0' + (n % 60)).slice(-2); };
/** Moves `v` into the window of width `span` centred on `mid`, so scenery repeats endlessly. */
const wrap = (v: number, mid: number, span: number): number => v - Math.round((v - mid) / span) * span;

const DECOR_W = 900;
const DECOR_H = H + 200;
function makeDecor(ctx: Ctx): Decor[] {
  const list: Decor[] = [];
  const put = (name: string, n: number, layer: number): void => {
    for (let i = 0; i < n; i++) {
      list.push({ fig: new Figure(ctx, name, layer), x: ctx.random.range(-DECOR_W / 2, DECOR_W / 2), y: ((i + ctx.random.range(0.1, 0.9)) / n - 0.5) * DECOR_H, flip: ctx.random.chance(0.5) ? 1 : -1,
        light: name === 'stoneLantern' ? ctx.world.spawn({ x: HIDDEN, y: 0, ...picture('light'), layer: LAYER.decor - 1 }) : undefined });
    }
  };
  put('paving', 7, LAYER.decor);
  put('grass', 9, LAYER.decor + 1);
  put('lily', 7, LAYER.decor + 1.2);
  put('mossrock', 4, LAYER.decor + 1.4);
  put('stump', 2, LAYER.decor + 1.6);
  put('jizo', 2, LAYER.decor + 1.8);
  put('stoneLantern', 4, LAYER.decor + 2);
  // Dimmed, so that souls and yokai stand out against the scenery.
  for (const d of list) if (!d.light) d.fig.alpha(0.78);
  return list;
}
function placeDecor(list: Decor[], cx: number, cy: number): void {
  for (const d of list) { d.x = wrap(d.x, cx, DECOR_W); d.y = wrap(d.y, cy, DECOR_H); d.fig.put(d.x, d.y, d.flip); if (d.light) { d.light.x = d.x; d.light.y = d.y + 6; } }
}

// ───────── The run ─────────

class Run {
  private t: Words;
  private lang: Lang;
  private mode: 'play' | 'menu' | 'dying' | 'over' = 'play';
  private menu: Menu | null = null;
  private time = 0;
  private freeze = 0;

  private hero: Figure;
  private x = 0;
  private y = 0;
  private vx = 0;
  private vy = 0;
  private flip = 1;
  private walk = 0;
  private hp = 100;
  private safe = 0;
  private revived = false;

  private level = 1;
  private xp = 0;
  private queued = 0;
  private kills = 0;
  private bossDown = false;
  private music: Score;
  private up: Record<UpId, number> = { ofuda: 1, haste: 0, power: 0, pierce: 0, barrier: 0, shiki: 0, thunder: 0, bell: 0, sandal: 0, sake: 0, peach: 0 };

  private foes: Record<Kind, Pool<Foe>>;
  private live: Foe[] = [];
  private shots: Pool<Shot>;
  private bullets: Pool<Bullet>;
  private gems: Record<'gem' | 'gemBig' | 'peach', Pool<Gem>>;
  private shikis: Figure[] = [];
  private aura: Actor;
  private ground: { a: Actor; x: number; y: number }[] = [];
  private dark: Actor;
  private red: Actor;
  private flies: Emitter;
  private gloom: Emitter | null = null;
  private bellTimer = 1;
  private tailTimer = 0;
  private decor: Decor[];
  private hpBar: Bar;
  private padRing: Actor;
  private padKnob: Actor;
  private charge: Actor;

  private pad: { x: number; y: number } | null = null;
  private shotTimer = 0.4;
  private auraTimer = 0;
  private boltTimer = 1;
  private spawnTimer = 0.6;
  private moment = 0;
  private nextId = 1;
  private hintStep = 0;
  private hintTime = 0;
  private moved = 0;

  /** Everything fixed to the screen, with its place measured from the middle. */
  private hud: { a: Actor; dx: number; dy: number }[] = [];
  private timeText: Actor;
  private levelText: Actor;
  private killText: Actor;
  private banner: Actor;
  private bannerPlate: Actor;
  private bannerLeft = 0;
  private xpBar: Bar;
  private bossBar: Bar;
  private bossFrame: Actor;
  private bossName: Actor;
  private shownSecond = -1;

  constructor(private ctx: Ctx) {
    this.lang = langOf(ctx);
    this.t = TEXT[this.lang];
    const w = ctx.world;
    for (let i = 0; i < 12; i++) this.ground.push({ a: w.spawn({ x: 0, y: 0, ...picture('ground', 1.004), layer: LAYER.ground }), x: (i % 3) * 512, y: Math.floor(i / 3) * 512 });
    this.decor = makeDecor(ctx);
    // Drawn at radius 100 and scaled to the real size.
    this.aura = w.spawn({ x: 0, y: 0, ...picture('sigil'), layer: LAYER.aura });
    this.aura.visible = false;
    this.dark = w.spawn({ x: 0, y: 0, ...picture('dark'), layer: LAYER.dark });
    this.red = w.spawn({ x: 0, y: 0, ...picture('red'), layer: LAYER.dark + 0.1 });
    this.red.alpha = 0;
    this.flies = fire.emitter(E.FIREFLIES, { x: 0, y: 0, rate: 5, layer: LAYER.dark + 0.5 });
    this.hero = new Figure(ctx, 'hero', LAYER.hero, 'hero');
    this.hpBar = small.bar({ x: 0, y: 0, width: 62, height: 11, value: 1, color: PAL.hp, layer: LAYER.hero + 1 });
    this.padRing = w.spawn({ x: HIDDEN, y: 0, ...picture('w-enso'), layer: LAYER.hud - 2 });
    this.padKnob = w.spawn({ x: HIDDEN, y: 0, shape: { kind: 'circle', radius: 22, color: '#fff2d266' }, layer: LAYER.hud - 1 });
    this.padRing.alpha = 0.35;
    this.charge = w.spawn({ x: HIDDEN, y: 0, ...picture('stroke-red'), layer: LAYER.warn });
    this.charge.visible = false;

    const foe = (kind: Kind) => new Pool<Foe>(KINDS[kind].cap, () => ({
      on: false, id: 0, kind, fig: new Figure(ctx, kind, LAYER.foe + Object.keys(KINDS).indexOf(kind) * 0.5, 'foe'), x: 0, y: 0, vx: 0, vy: 0, kx: 0, ky: 0,
      hp: 1, full: 1, size: 1, r: 1, age: 0, punch: 0, act: 0, step: 0, orb: 0, slow: false, flip: 1, elite: false,
    }));
    this.foes = { lantern: foe('lantern'), wisp: foe('wisp'), umbrella: foe('umbrella'), wall: foe('wall'), crow: foe('crow'), ink: foe('ink'), boss: foe('boss') };
    this.shots = new Pool<Shot>(36, () => ({ on: false, fig: new Figure(ctx, 'shot', LAYER.shot), x: 0, y: 0, vx: 0, vy: 0, angle: 0, life: 0, pierce: 0, hit: [] }));
    this.bullets = new Pool<Bullet>(44, () => ({ on: false, fig: new Figure(ctx, 'bullet', LAYER.shot + 1, 'bullet'), x: 0, y: 0, vx: 0, vy: 0, life: 0 }));
    const gem = (kind: Gem['kind'], cap: number) => new Pool<Gem>(cap, () => ({ on: false, fig: new Figure(ctx, kind, LAYER.gem, 'gem'), kind, x: 0, y: 0, value: 1, pull: 0, age: 0 }));
    this.gems = { gem: gem('gem', 50), gemBig: gem('gemBig', 8), peach: gem('peach', 4) };

    const pin = (a: Actor, dx: number, dy: number): Actor => { this.hud.push({ a, dx, dy }); return a; };
    const board = (dx: number, dy: number, width: number, height: number): void => { pin(sk.panel({ x: 0, y: 0, width, height, style: 'plaque', layer: LAYER.hud }), dx, dy); };
    const word = (dx: number, dy: number, text: string, size: number, color: Color, more: Letters = {}): Actor => pin(w.spawn({ x: 0, y: 0, text: { text, size, color, align: 'center', font: 'text', shadow: SHADE, ...more }, layer: LAYER.hud + 2 }), dx, dy);
    const top = Math.min(ctx.screen.height, H * 1.2) / 2;
    // A bar lies inside its gold frame, clear of the ornaments at both ends.
    const frame = (dy: number, width: number, height: number): Actor => pin(sk.panel({ x: 0, y: 0, width, height, style: 'frame', layer: LAYER.hud }), 0, dy);
    frame(top - 17, W - 16, 24);
    this.xpBar = sk.bar({ x: 0, y: 0, width: W - 58, height: 13, value: 0, layer: LAYER.hud + 1 });
    pin(this.xpBar.actor, 0, top - 17);
    board(-W / 2 + 66, top - 56, 116, 46);
    board(W / 2 - 92, top - 56, 168, 46);
    board(0, top - 72, 158, 78);
    this.levelText = word(-W / 2 + 66, top - 56, this.t.level + ' 1', 25, PAL.gold);
    this.killText = word(W / 2 - 92, top - 56, this.t.kills + ' 0', 24, PAL.text);
    this.timeText = word(0, top - 60, clock(RUN_SECONDS), 40, PAL.text, { gradient: ['#ffffff', '#ffdf9a'] });
    word(0, top - 93, this.t.dawnIn, 19, '#e6d9b8');
    this.bossFrame = frame(top - 156, 440, 28);
    this.bossBar = sk.bar({ x: 0, y: 0, width: 394, height: 16, value: 1, color: '#b06cf0', layer: LAYER.hud + 1 });
    pin(this.bossBar.actor, 0, top - 156);
    this.bossName = word(0, top - 130, this.t.bossName, 25, PAL.text, { font: 'brush', gradient: ['#ffffff', '#cda6ff'], outline: { color: '#180c30', width: 4 } });
    this.showBoss(false);
    this.bannerPlate = pin(w.spawn({ x: 0, y: 0, ...picture('stroke-ink'), layer: LAYER.hud }), 0, 268);
    this.bannerPlate.alpha = 0.9;
    this.banner = word(0, 268, ' ', 27, PAL.gold, { gradient: ['#fff6cf', '#f0bf5c'] });
    ctx.platform.event('level_start');
    this.music = new Score(ctx);
    this.hint(this.t.hintMove, 60);
  }

  // ───── derived numbers ─────

  private get maxHp(): number { return 100 + this.up.sake * 20; }
  private get power(): number { return 1 + this.up.power * 0.22; }
  private get speed(): number { return 185 * (1 + this.up.sandal * 0.1); }
  private get reach(): number { return 78 + this.up.bell * 48; }
  private get auraSize(): number { return 82 + this.up.barrier * 13; }
  private get need(): number { return 3 + Math.floor(this.level * 2.2 + this.level * this.level * 0.18); }
  private get score(): number { return this.kills * 10 + Math.floor(this.time) * 10 + (this.bossDown ? 3000 : 0); }

  private hint(text: string, seconds: number): void { this.banner.setText(text); this.banner.scaleX = this.banner.scaleY = Math.min(1, 425 / Math.max(1, this.banner.width)); this.showBanner(true); this.bannerLeft = seconds; }
  private showBanner(on: boolean): void { this.banner.visible = this.bannerPlate.visible = on; }

  // ───── frame ─────

  update(dt: number): void {
    soundClock += dt;
    if (this.mode !== 'over' && this.mode !== 'dying') this.music.update(this.time >= BOSS_AT && !this.bossDown ? 'battle' : (['night1', 'night2', 'night3', 'night4'] as const)[Math.min(3, Math.floor(this.time / 60))]);
    if (this.mode === 'menu') { this.menu?.update(dt); return; }
    if (this.mode === 'over') return;
    if (this.freeze > 0) { this.freeze -= dt; return; }
    if (this.mode === 'dying') return;
    if (this.ctx.input.pressed('menu')) { this.openPause(); return; }

    this.time += dt;
    this.steer(dt);
    this.direct(dt);
    this.moveFoes(dt);
    this.fight(dt);
    this.moveShots(dt);
    this.moveBullets(dt);
    this.moveGems(dt);
    this.draw(dt);
    if (this.mode !== 'play') return;
    if (this.time >= RUN_SECONDS) this.finish(true);
    else if (this.queued > 0) this.openLevelUp();
  }

  private steer(dt: number): void {
    const { input, camera } = this.ctx;
    let { x: ix, y: iy } = input.stick('move');
    // Besides the engine's stick, dragging anywhere on the field works as a stick that starts under the finger.
    const p = input.pointer, px = p.x - camera.x, py = p.y - camera.y;
    if (p.pressed) this.pad = { x: px, y: py };
    if (!p.down) this.pad = null;
    if (this.pad) {
      let dx = px - this.pad.x, dy = py - this.pad.y;
      const len = Math.hypot(dx, dy);
      // The origin trails a finger that has gone too far, so reversing direction is instant.
      if (len > 62) { const k = 1 - 62 / len; this.pad.x += dx * k; this.pad.y += dy * k; dx -= dx * k; dy -= dy * k; }
      if (len > 8) { ix = dx / 46; iy = dy / 46; }
    }
    const len = Math.hypot(ix, iy);
    if (len > 1) { ix /= len; iy /= len; }
    const k = 1 - Math.exp(-dt * 16);
    this.vx += (ix * this.speed - this.vx) * k;
    this.vy += (iy * this.speed - this.vy) * k;
    this.x += this.vx * dt;
    this.y += this.vy * dt;
    if (Math.abs(ix) > 0.15) this.flip = ix > 0 ? 1 : -1;
    const v = Math.hypot(this.vx, this.vy);
    this.walk += v * dt * 0.06;
    this.safe -= dt;

    // Tutorial lines follow what the player has actually done.
    if (len > 0.3) this.moved += dt;
    this.hintTime += dt;
    if (this.hintStep === 0 && this.moved > 1) { this.hintStep = 1; this.hintTime = 0; this.hint(this.t.hintAttack, 4); }
    else if (this.hintStep === 1 && this.hintTime > 5) { this.hintStep = 2; this.hint(this.t.hintGem, 4); }
    if (this.bannerLeft > 0) { this.bannerLeft -= dt; if (this.bannerLeft <= 0) this.showBanner(false); }
  }

  // ───── waves ─────

  private direct(dt: number): void {
    const m = MOMENTS[this.moment];
    if (m && this.time >= m.at) {
      this.moment++;
      const r = this.ctx.random;
      if (m.what === 'ring') {
        this.hint(this.t.swarm, 2.2);
        for (let i = 0; i < m.count; i++) { const a = (i / m.count) * Math.PI * 2; this.addFoe(m.kind, this.x + Math.cos(a) * 430, this.y + Math.sin(a) * 430); }
      } else if (m.what === 'flock') {
        this.hint(this.t.swarm, 2.2);
        const side = r.chance(0.5) ? 1 : -1;
        for (let i = 0; i < m.count; i++) this.addFoe(m.kind, this.x + side * (340 + i * 26), this.y + (i - m.count / 2) * 46);
      } else if (m.what === 'elite') {
        this.hint(this.t.elite, 2.2);
        const p = this.edge();
        this.addFoe(m.kind, p.x, p.y, true);
      } else {
        this.hint(this.t.bossWarn, 3);
        this.ctx.platform.event('boss_start');
        sfx(this.ctx, 'boss', 1);
        this.music.boss();
        // Ink rises where he comes in, and goes with him for a moment.
        this.addFoe('boss', this.x, this.y + 640);
        this.gloom = fire.emitter(E.GLOOM, { x: this.x, y: this.y + 640, rate: 16, layer: LAYER.foe - 1 });
        this.gloomLeft = 6;
        this.showBoss(true);
        this.bossBar.value = 1;
      }
    }
    this.spawnTimer -= dt;
    if (this.spawnTimer > 0) return;
    let stage = STAGES[0];
    for (const s of STAGES) if (this.time >= s.from) stage = s;
    this.spawnTimer = stage.every;
    if (this.live.length >= stage.cap) return;
    const kinds = Object.keys(stage.mix) as Kind[];
    let roll = this.ctx.random.next() * kinds.reduce((n, k) => n + stage.mix[k]!, 0);
    const kind = kinds.find((k) => (roll -= stage.mix[k]!) < 0) ?? kinds[0];
    const p = this.edge();
    this.addFoe(kind, p.x, p.y);
  }

  /** A point just outside the screen, more often on the side the player is heading to. */
  private edge(): { x: number; y: number } {
    const r = this.ctx.random, hw = W / 2 + 50, hh = H / 2 + 50;
    let a = r.range(0, Math.PI * 2);
    if (Math.hypot(this.vx, this.vy) > 60 && r.chance(0.35)) a = Math.atan2(this.vy, this.vx) + r.range(-0.7, 0.7);
    const c = Math.cos(a), s = Math.sin(a), k = Math.min(hw / Math.max(0.001, Math.abs(c)), hh / Math.max(0.001, Math.abs(s)));
    return { x: this.ctx.camera.x + c * k, y: this.ctx.camera.y + s * k };
  }

  private addFoe(kind: Kind, x: number, y: number, elite = false): Foe | null {
    const f = this.foes[kind].take();
    if (!f) return null;
    const d = KINDS[kind];
    const grow = kind === 'boss' ? 1 : 1 + this.time / 105;
    f.id = this.nextId++;
    f.x = x; f.y = y; f.vx = f.vy = f.kx = f.ky = 0;
    f.elite = elite;
    f.size = elite ? 1.9 : 1;
    f.r = d.r * f.size;
    f.hp = f.full = d.hp * grow * (elite ? (kind === 'wall' ? 7 : 14) : 1);
    f.age = this.ctx.random.range(0, 3);
    f.punch = 0; f.act = kind === 'boss' ? 2.5 : this.ctx.random.range(0.4, 1.2); f.step = 0; f.orb = 0; f.slow = false;
    if (kind === 'crow') {
      const a = Math.atan2(this.y - y, this.x - x);
      f.vx = Math.cos(a) * d.speed; f.vy = Math.sin(a) * d.speed;
    }
    this.live.push(f);
    return f;
  }

  // ───── yokai behaviour ─────

  private moveFoes(dt: number): void {
    const r = this.ctx.random;
    const live = this.live;
    for (const f of live) {
      const d = KINDS[f.kind];
      f.age += dt; f.act -= dt; f.orb -= dt; f.punch = Math.max(0, f.punch - dt * 6);
      const dx = this.x - f.x, dy = this.y - f.y, dist = Math.hypot(dx, dy) || 1, ux = dx / dist, uy = dy / dist;
      let v = d.speed * (f.elite ? 0.85 : 1) * (f.slow ? 0.62 : 1);
      if (f.kind === 'boss') this.moveBoss(f, dt, ux, uy, dist);
      else if (f.kind === 'umbrella') {
        // Rests, then hops.
        if (f.act <= 0) { f.step = f.step ? 0 : 1; f.act = f.step ? 0.42 : 0.6; f.vx = ux * v; f.vy = uy * v; }
        if (!f.step) { f.vx = f.vy = 0; }
      } else if (f.kind === 'ink') {
        // Keeps its distance and spits.
        const k = dist > 270 ? 1 : dist < 190 ? -0.8 : 0;
        f.vx = ux * v * k; f.vy = uy * v * k;
        if (f.act <= 0 && dist < 420) { f.act = 2.8; f.punch = 1; this.addBullet(f.x, f.y, Math.atan2(dy, dx), 165); }
      } else if (f.kind === 'wisp') {
        const side = Math.sin(f.age * 5) * 0.75;
        f.vx = (ux - uy * side) * v; f.vy = (uy + ux * side) * v;
      } else if (f.kind !== 'crow') { f.vx = ux * v; f.vy = uy * v; }
      const fade = Math.exp(-dt * 9);
      f.kx *= fade; f.ky *= fade;
      f.x += (f.vx + f.kx) * dt;
      f.y += (f.vy + f.ky) * dt;
      f.slow = false;
      if (Math.abs(f.vx) > 4) f.flip = f.vx > 0 ? 1 : -1;

      // Yokai left far behind come back in from the edge; a crow that has passed is gone.
      if (f.kind !== 'boss' && (Math.abs(dx) > 520 || Math.abs(dy) > 720)) {
        if (f.kind === 'crow') this.drop(f);
        else { const p = this.edge(); f.x = p.x; f.y = p.y; }
      }
      if (f.on && dist < f.r * 0.85 + 13) this.hurt(d.hurt * (f.elite ? 1.4 : 1), ux, uy);
      if (this.mode !== 'play') return;
    }
    // Neighbours push each other apart so a crowd surrounds instead of stacking.
    for (let i = 0; i < live.length; i++) {
      const a = live[i];
      if (a.kind === 'crow' || a.kind === 'boss' || !a.on) continue;
      for (let j = i + 1; j < live.length; j++) {
        const b = live[j];
        if (b.kind === 'crow' || b.kind === 'boss' || !b.on) continue;
        const dx = b.x - a.x, dy = b.y - a.y, gap = (a.r + b.r) * 0.86, q = dx * dx + dy * dy;
        if (q >= gap * gap || q < 0.01) continue;
        const l = Math.sqrt(q), push = ((gap - l) / l) * Math.min(1, dt * 9) * 0.5;
        a.x -= dx * push; a.y -= dy * push; b.x += dx * push; b.y += dy * push;
      }
    }
    if (r.chance(dt * 0.02) && this.hp < this.maxHp * 0.4 && !this.gems.peach.used) { const p = this.edge(); this.addGem('peach', (p.x + this.x) / 2, (p.y + this.y) / 2, 0); }
    this.live = live.filter((f) => f.on);
  }

  /** The boss walks, then alternates three attacks. Each is announced before it can hurt. */
  private moveBoss(f: Foe, dt: number, ux: number, uy: number, dist: number): void {
    const angry = f.hp < f.full * 0.45;
    // step: 0 walk, 1 wind up for a charge, 2 charge, 3 wind up for a burst
    if (f.step === 0) {
      const v = KINDS.boss.speed * (angry ? 1.35 : 1) * (dist > 420 ? 2.2 : 1);
      f.vx = ux * v; f.vy = uy * v;
      if (f.act > 0) return;
      const n = Math.floor(f.age * 7) % 3;
      if (n === 0) {
        f.step = 1; f.act = 0.95;
        f.vx = f.vy = 0; f.kx = f.ky = 0;
        const a = Math.atan2(uy, ux);
        this.charge.visible = true;
        this.charge.angle = (a * 180) / Math.PI;
        this.charge.x = f.x + ux * 350; this.charge.y = f.y + uy * 350;
        this.bossAim = a;
        sfx(this.ctx, 'charge', 0.8);
      } else if (n === 1) { f.step = 3; f.act = 0.7; f.vx = f.vy = 0; }
      else {
        for (let i = 0; i < 5; i++) { const a = (i / 5) * Math.PI * 2; this.addFoe('wisp', f.x + Math.cos(a) * 120, f.y + Math.sin(a) * 120); }
        f.punch = 1; f.act = angry ? 2 : 2.8;
      }
    } else if (f.step === 1) {
      this.charge.alpha = 0.55 + 0.2 * Math.sin(this.time * 9);
      f.punch = 0.5;
      if (f.act <= 0) { f.step = 2; f.act = 0.75; this.charge.visible = false; this.charge.x = HIDDEN; }
    } else if (f.step === 2) {
      f.vx = Math.cos(this.bossAim) * 760; f.vy = Math.sin(this.bossAim) * 760;
      if (f.act <= 0) { f.step = 0; f.act = angry ? 1.6 : 2.4; }
    } else {
      f.punch = 1 - Math.max(0, f.act) / 0.7;
      if (f.act <= 0) {
        const n = angry ? 16 : 12, turn = this.ctx.random.range(0, 1);
        for (let i = 0; i < n; i++) this.addBullet(f.x, f.y, ((i + turn) / n) * Math.PI * 2, 150);
        f.step = 0; f.act = angry ? 1.7 : 2.6;
      }
    }
  }
  private bossAim = 0;
  private gloomLeft = 0;

  private hurt(amount: number, ux: number, uy: number): void {
    if (this.safe > 0 || this.mode !== 'play') return;
    this.hp -= amount;
    this.safe = 0.7;
    this.vx += ux * 260; this.vy += uy * 260;
    fire.burst(E.HURT, this.x, this.y);
    this.red.alpha = 0.7;
    this.freeze = 0.04;
    sfx(this.ctx, 'hurt', 0.9);
    if (this.hp <= 0) this.fall();
  }

  // ───── the hero's attacks ─────

  private fight(dt: number): void {
    const { random } = this.ctx;
    this.shotTimer -= dt;
    if (this.shotTimer <= 0) {
      const near = this.nearest(this.up.ofuda, 430);
      if (near.length) {
        this.shotTimer = 0.62 * Math.pow(0.87, this.up.haste);
        for (let i = 0; i < this.up.ofuda; i++) {
          const f = near[i % near.length];
          // Extra talismans on the same target fan out a little.
          const fan = near.length > i ? 0 : (i % 2 ? 1 : -1) * 0.16 * Math.ceil((i - near.length + 1) / 2);
          this.addShot(Math.atan2(f.y - this.y, f.x - this.x) + fan);
        }
        sfx(this.ctx, 'shot', 0.45, 0.09);
      } else this.shotTimer = 0.1;
    }

    if (this.up.barrier) {
      const size = this.auraSize;
      this.auraTimer -= dt;
      const tick = this.auraTimer <= 0;
      let burnt = false;
      if (tick) this.auraTimer = 0.45;
      for (const f of this.live) {
        if (!f.on || Math.hypot(f.x - this.x, f.y - this.y) > size + f.r) continue;
        f.slow = true;
        if (tick) { burnt = true; this.strike(f, (4 + this.up.barrier * 3) * this.power, 0); }
      }
      if (burnt) fire.burst(E.rim(size), this.x, this.y, { layer: LAYER.aura + 0.1 });
    }

    if (this.up.shiki) {
      const n = this.up.shiki;
      while (this.shikis.length < n) this.shikis.push(new Figure(this.ctx, 'shiki', LAYER.shot + 2));
      for (let i = 0; i < n; i++) {
        const a = this.time * 2.7 + (i / n) * Math.PI * 2, x = this.x + Math.cos(a) * 104, y = this.y + Math.sin(a) * 104;
        this.shikis[i].put(x, y, 1, 1, 1, Math.sin(this.time * 9 + i) * 14);
        for (const f of this.live) {
          if (f.on && f.orb <= 0 && f.kind !== 'boss' && Math.hypot(f.x - x, f.y - y) < f.r + 17) { f.orb = 0.4; this.strike(f, (11 + n * 2) * this.power, 170); }
          else if (f.on && f.kind === 'boss' && random.chance(dt * 2.2) && Math.hypot(f.x - x, f.y - y) < f.r + 17) this.strike(f, (11 + n * 2) * this.power, 0);
        }
      }
    }

    if (this.up.bell) {
      this.bellTimer -= dt;
      if (this.bellTimer <= 0) { this.bellTimer = 3.2; fire.burst(E.wave(this.reach), this.x, this.y, { layer: LAYER.aura + 0.2 }); }
    }

    if (this.up.thunder) {
      this.boltTimer -= dt;
      if (this.boltTimer <= 0) {
        this.boltTimer = 2.5 - this.up.thunder * 0.2;
        const seen = this.live.filter((f) => f.on && Math.abs(f.x - this.x) < W / 2 && Math.abs(f.y - this.y) < H / 2);
        for (let i = 0; i < 1 + Math.floor(this.up.thunder / 2) && seen.length; i++) this.bolt(random.pick(seen));
      }
    }
  }

  private nearest(n: number, reach: number): Foe[] {
    const list: { f: Foe; d: number }[] = [];
    for (const f of this.live) { const d = Math.hypot(f.x - this.x, f.y - this.y) - f.r; if (f.on && d < reach) list.push({ f, d }); }
    return list.sort((a, b) => a.d - b.d).slice(0, n).map((q) => q.f);
  }

  private addShot(angle: number): void {
    const s = this.shots.take();
    if (!s) return;
    s.x = this.x + Math.cos(angle) * 18; s.y = this.y + Math.sin(angle) * 18;
    s.vx = Math.cos(angle) * 540; s.vy = Math.sin(angle) * 540;
    s.angle = (angle * 180) / Math.PI;
    s.life = 0.95; s.pierce = this.up.pierce; s.hit = [];
  }

  private moveShots(dt: number): void {
    // A little light stays behind every flying charm.
    this.tailTimer -= dt;
    const tail = this.tailTimer <= 0;
    if (tail) this.tailTimer = 0.045;
    for (const s of this.shots.items) {
      if (!s.on) continue;
      s.life -= dt; s.x += s.vx * dt; s.y += s.vy * dt;
      let gone = s.life <= 0;
      for (const f of this.live) {
        if (gone) break;
        const r = f.r + 9;
        if (!f.on || Math.abs(f.x - s.x) > r || Math.abs(f.y - s.y) > r || s.hit.indexOf(f.id) >= 0) continue;
        s.hit.push(f.id);
        this.strike(f, 10 * this.power, 120, s.vx / 540, s.vy / 540);
        fire.burst(E.HIT, s.x + s.vx * 0.012, s.y + s.vy * 0.012);
        sfx(this.ctx, 'hit', 0.45, 0.06);
        if (s.pierce-- <= 0) gone = true;
      }
      if (gone) { s.on = false; s.fig.show(false); } else { s.fig.put(s.x, s.y, 1, 1, 1, s.angle); if (tail) fire.burst(E.TAIL, s.x - s.vx * 0.03, s.y - s.vy * 0.03, { layer: LAYER.shot - 0.5 }); }
    }
  }

  private bolt(f: Foe): void {
    const { x, y } = f;
    fire.burst(E.BOLT, x, y + 268);
    fire.burst(E.THUNDER, x, y);
    sfx(this.ctx, 'thunder', 0.7, 0.1);
    for (const g of this.live) if (g.on && Math.hypot(g.x - x, g.y - y) < 62 + g.r) this.strike(g, (24 + this.up.thunder * 9) * this.power, 60);
  }

  private strike(f: Foe, damage: number, knock: number, ux?: number, uy?: number): void {
    if (!f.on) return;
    f.hp -= damage;
    f.punch = 1;
    if (knock && f.kind !== 'boss') {
      const dx = ux ?? (f.x - this.x), dy = uy ?? (f.y - this.y), l = Math.hypot(dx, dy) || 1, k = knock / (f.elite ? 6 : f.kind === 'wall' ? 3 : 1);
      f.kx += (dx / l) * k; f.ky += (dy / l) * k;
    }
    if (f.kind === 'boss') this.bossBar.value = Math.max(0, f.hp / f.full);
    if (f.hp > 0) return;
    this.kills++;
    this.killText.setText(this.t.kills + ' ' + this.kills);
    fire.burst(f.kind === 'boss' ? E.BANISH : E.dissolve(KINDS[f.kind].color, f.r * 2), f.x, f.y);
    sfx(this.ctx, 'kill', 0.55, 0.07);
    this.drop(f);
    if (f.kind === 'boss') {
      this.bossDown = true;
      this.finish(true);
      return;
    }
    if (f.elite) { this.freeze = 0.06; this.addGem('gemBig', f.x, f.y, this.need); this.addGem('peach', f.x + 34, f.y, 0); }
    else {
      this.addGem('gem', f.x, f.y, KINDS[f.kind].soul);
      if (this.ctx.random.chance(0.008)) this.addGem('peach', f.x + 20, f.y, 0);
    }
  }

  private drop(f: Foe): void { f.on = false; f.fig.show(false); }

  private addBullet(x: number, y: number, angle: number, speed: number): void {
    const b = this.bullets.take();
    if (!b) return;
    b.x = x; b.y = y; b.vx = Math.cos(angle) * speed; b.vy = Math.sin(angle) * speed; b.life = 5;
  }

  private moveBullets(dt: number): void {
    for (const b of this.bullets.items) {
      if (!b.on) continue;
      b.life -= dt; b.x += b.vx * dt; b.y += b.vy * dt;
      const near = Math.hypot(b.x - this.x, b.y - this.y) < 19;
      if (near && this.safe <= 0) this.hurt(9, b.vx / 200, b.vy / 200);
      if (near || b.life <= 0) { b.on = false; b.fig.show(false); } else b.fig.put(b.x, b.y);
    }
  }

  // ───── souls and levels ─────

  private addGem(kind: Gem['kind'], x: number, y: number, value: number): void {
    const g = this.gems[kind].take();
    if (!g) {
      // At the cap the value goes to a soul already on the field, so nothing is lost.
      if (kind === 'gem') this.ctx.random.pick(this.gems.gem.items).value += value;
      return;
    }
    g.x = x; g.y = y; g.value = value; g.pull = 0; g.age = 0;
  }

  private moveGems(dt: number): void {
    const reach = this.reach;
    for (const pool of [this.gems.gem, this.gems.gemBig, this.gems.peach]) for (const g of pool.items) {
      if (!g.on) continue;
      g.age += dt;
      const dx = this.x - g.x, dy = this.y - g.y, d = Math.hypot(dx, dy) || 1;
      if (g.pull > 0 || d < reach) {
        g.pull += dt * 1500;
        const v = Math.min(d, (140 + g.pull) * dt);
        g.x += (dx / d) * v; g.y += (dy / d) * v;
      }
      if (d < 24) {
        g.on = false; g.fig.show(false);
        if (g.kind === 'peach') { this.heal(30); continue; }
        fire.burst(E.SOUL, this.x, this.y, { scale: g.kind === 'gemBig' ? 1.7 : 1 });
        this.gain(g.value);
        sfx(this.ctx, 'soul' + (1 + (this.xp % 3)), 0.55, 0.04);
        continue;
      }
      const s = Math.min(1, g.age * 6) * (1 + 0.1 * Math.sin(g.age * 6));
      g.fig.put(g.x, g.y, 1, s, s);
    }
  }

  private heal(n: number): void {
    this.hp = Math.min(this.maxHp, this.hp + n);
    fire.burst(E.HEAL, this.x, this.y);
    sfx(this.ctx, 'heal', 0.8);
  }

  private gain(n: number): void {
    this.xp += n;
    while (this.xp >= this.need) { this.xp -= this.need; this.level++; this.queued++; }
    this.xpBar.value = this.xp / this.need;
    this.levelText.setText(this.t.level + ' ' + this.level);
  }

  // ───── drawing ─────

  private draw(dt: number): void {
    const cam = this.ctx.camera;
    const k = 1 - Math.exp(-dt * 9);
    cam.x += (this.x - cam.x) * k;
    cam.y += (this.y - cam.y) * k;
    for (const g of this.ground) { g.a.x = g.x = wrap(g.x, cam.x, 1536); g.a.y = g.y = wrap(g.y, cam.y, 2048); }
    this.dark.x = this.red.x = this.flies.x = cam.x; this.dark.y = this.red.y = this.flies.y = cam.y;
    if (this.red.alpha > 0) this.red.alpha = Math.max(0, this.red.alpha - dt * 1.6);
    for (const h of this.hud) { h.a.x = cam.x + h.dx; h.a.y = cam.y + h.dy; }
    placeDecor(this.decor, cam.x, cam.y);

    const moving = Math.min(1, Math.hypot(this.vx, this.vy) / 120), hop = Math.sin(this.walk) ** 2; // one soft low wave a step, no kink
    if (this.mode === 'play') this.hero.put(this.x, this.y + hop * 2.5 * moving, this.flip, 1, 1 + Math.sin(this.time * 2.6) * 0.01 * (1 - moving), -this.vx * 0.02);
    this.hero.alpha(this.safe > 0 ? 0.75 + 0.2 * Math.sin(this.time * 12) : 1);
    const v = clamp(this.hp / this.maxHp, 0, 1);
    this.hpBar.actor.x = this.x; this.hpBar.actor.y = this.y - 50;
    this.hpBar.value = v;

    if (this.up.barrier) {
      this.aura.visible = true;
      this.aura.x = this.x; this.aura.y = this.y;
      this.aura.scaleX = this.aura.scaleY = this.auraSize / 92;
      this.aura.angle = this.time * 9;
      this.aura.alpha = 0.5;
    }

    for (const f of this.live) {
      if (!f.on) continue;
      const bob = f.kind === 'umbrella' ? (f.step ? 0.14 : -0.1) : Math.sin(f.age * (f.kind === 'boss' ? 2 : 4)) * 0.03;
      const p = 1 + f.punch * (f.kind === 'boss' ? 0.04 : 0.2);
      const lift = f.kind === 'umbrella' && f.step ? Math.sin((1 - f.act / 0.42) * Math.PI) * 20 : 0;
      const turn = f.kind === 'crow' ? (Math.atan2(f.vy, f.vx) * 180) / Math.PI - (f.flip < 0 ? 180 : 0) : 0;
      f.fig.put(f.x, f.y + lift, f.flip, f.size * p * (1 - bob), f.size * p * (1 + bob), turn);
    }

    if (this.gloom) {
      const boss = this.live.find((f) => f.kind === 'boss');
      if (boss) { this.gloom.x = boss.x; this.gloom.y = boss.y - 30; }
      if ((this.gloomLeft -= dt) <= 0 || !boss) { this.gloom.stop(); this.gloom = null; }
    }

    const showPad = !!this.pad;
    this.padRing.visible = this.padKnob.visible = showPad;
    if (this.pad) {
      const p = this.ctx.input.pointer;
      const camX = cam.x, camY = cam.y;
      this.padRing.x = this.pad.x + camX; this.padRing.y = this.pad.y + camY;
      const dx = this.lastPointer.x - this.pad.x, dy = this.lastPointer.y - this.pad.y, l = Math.max(1, Math.hypot(dx, dy) / 46);
      this.padKnob.x = this.padRing.x + dx / l; this.padKnob.y = this.padRing.y + dy / l;
      if (!p.down) this.padRing.visible = this.padKnob.visible = false;
    }

    const left = Math.ceil(RUN_SECONDS - this.time);
    if (left !== this.shownSecond) { this.shownSecond = left; this.timeText.setText(clock(left)); }
  }
  private lastPointer = { x: 0, y: 0 };
  /** Pointer in screen coordinates. Must be read before the camera moves in this frame. */
  readPointer(): void {
    const { input, camera } = this.ctx;
    this.lastPointer.x = input.pointer.x - camera.x; this.lastPointer.y = input.pointer.y - camera.y;
  }

  // ───── menus ─────

  private showBoss(on: boolean): void { this.bossFrame.visible = this.bossBar.actor.visible = this.bossName.visible = on; }

  private openMenu(w: number, h: number, direct: boolean): Menu {
    this.mode = 'menu';
    this.pad = null;
    this.padRing.visible = this.padKnob.visible = false;
    this.showBanner(false);
    this.showBoss(false);
    this.menu = new Menu(this.ctx, this.ctx.camera.x, this.ctx.camera.y, w, h, direct);
    this.menu.shade('#080a18c4');
    return this.menu;
  }
  private resume(): void {
    this.menu = null; this.mode = 'play';
    this.showBoss(this.live.some((f) => f.on && f.kind === 'boss'));
    if (this.bannerLeft > 0) this.showBanner(true);
  }

  private openPause(): void {
    sfx(this.ctx, 'tap');
    const m = this.openMenu(330, 72, true);
    m.text(155, this.t.pause, 54, PAL.text, 0, { font: 'brush', ...GILT });
    m.button(55, this.t.resume, () => this.resume(), true);
    m.button(-32, this.t.retry, () => this.ctx.goto('play'), false, 0.04);
    m.button(-119, this.t.home, () => this.ctx.goto('title'), false, 0.08);
    // The seals collected so far.
    const got = (Object.keys(this.up) as UpId[]).filter((id) => id !== 'peach' && this.up[id] > 0);
    got.forEach((id, i) => {
      const x = ((i % 5) - (Math.min(5, got.length - Math.floor(i / 5) * 5) - 1) / 2) * 76, y = 325 - Math.floor(i / 5) * 80;
      m.picture(x, y, 'icon-' + id, 0.68);
      m.text(y - 42, String(this.up[id]), 21, PAL.gold, x);
    });
  }

  private openLevelUp(): void {
    this.queued--;
    sfx(this.ctx, 'level', 0.8);
    const { random } = this.ctx;
    const open = random.shuffle((Object.keys(UPGRADES) as UpId[]).filter((id) => id !== 'peach' && this.up[id] < UPGRADES[id].max));
    const picks = open.slice(0, 3);
    // Early on, always offer at least one attack the player does not have yet.
    const fresh = open.filter((id) => WEAPONS.indexOf(id) >= 0 && !this.up[id]);
    if (this.level <= 4 && fresh.length && !picks.some((id) => fresh.indexOf(id) >= 0)) picks[random.int(0, 2)] = fresh[0];
    if (picks.length < 3) picks.push('peach');

    const m = this.openMenu(486, 132, false);
    const title = m.text(322, this.t.level + ' ' + this.level, 58, PAL.gold, 0, { font: 'brush', ...GILT });
    title.scaleX = title.scaleY = 0.4;
    void title.tween({ scaleX: 1, scaleY: 1 }, 0.3, 'back');
    m.text(266, this.t.choose, 25, '#e6d9b8');
    picks.forEach((id, i) => {
      const u = UPGRADES[id], y = 158 - i * 150, w = this.ctx.world, cx = this.ctx.camera.x, cy = this.ctx.camera.y + y;
      const label = (x: number, dy: number, text: string, size: number, color: Color): Actor => w.spawn({ x: cx + x, y: cy + dy, text: { text, size, color, align: 'center', font: size > 26 ? 'brush' : 'text' }, layer: LAYER.label });
      const icon = IMAGES['icon-' + id]
        ? [w.spawn({ x: cx - 178, y: cy, ...picture('icon-' + id), layer: LAYER.box + 1 })]
        : [w.spawn({ x: cx - 178, y: cy, shape: { kind: 'circle', radius: 42, color: u.color }, layer: LAYER.box + 1 }), label(-178, 0, u.seal, 44, PAL.paper)];
      const extras = [
        ...icon,
        label(42, 22, u.name[this.lang], 34, '#241a12'),
        label(42, -24, u.desc[this.lang], 21, PAL.soot),
      ];
      if (id !== 'peach') extras.push(label(178, 34, this.up[id] ? this.t.level + ' ' + (this.up[id] + 1) : this.t.isNew, 20, this.up[id] ? '#1d7566' : '#b5301f'));
      m.item(y, 486, 132, 'card', () => this.take(id), extras, i * 0.05);
    });
  }

  private take(id: UpId): void {
    this.up[id]++;
    if (id === 'sake') this.heal(35);
    if (id === 'peach') this.heal(this.maxHp / 2);
    this.resume();
    // A short safe moment and a push outwards, because the player's eyes were on the cards.
    this.safe = Math.max(this.safe, 0.6);
    for (const f of this.live) {
      const dx = f.x - this.x, dy = f.y - this.y, d = Math.hypot(dx, dy) || 1;
      if (f.kind !== 'boss' && d < 170) { f.kx += (dx / d) * 420; f.ky += (dy / d) * 420; }
    }
    fire.burst(E.RISE, this.x, this.y);
  }

  // ───── ending ─────

  private fall(): void {
    this.mode = 'dying';
    this.hero.show(false);
    this.hpBar.actor.visible = false;
    this.freeze = 0.12;
    fire.burst(E.FALL, this.x, this.y);
    this.music.stop();
    sfx(this.ctx, 'over', 0.9);
    this.ctx.time.after(1.2, () => {
      if (!this.revived && this.ctx.platform.ads.rewardReady) this.openRevive();
      else this.leave(false);
    });
  }

  private openRevive(): void {
    const m = this.openMenu(330, 72, false);
    m.text(155, this.t.reviveTitle, 48, PAL.text, 0, { font: 'brush', ...GILT });
    m.text(95, this.t.dawnIn + ' ' + clock(RUN_SECONDS - this.time), 26, PAL.gold);
    m.button(0, this.t.revive, () => {
      void this.ctx.platform.ads.reward().then((ok) => { if (ok) this.revive(); else this.leave(false); });
    }, true);
    m.button(-90, this.t.giveUp, () => this.leave(false), false, 0.05);
  }

  private revive(): void {
    this.revived = true;
    this.hp = this.maxHp * 0.6;
    this.hpBar.actor.visible = true;
    for (const f of this.live) if (f.kind !== 'boss' && !f.elite) { fire.burst(E.dissolve(KINDS[f.kind].color, f.r * 2), f.x, f.y); this.drop(f); }
    this.live = this.live.filter((f) => f.on);
    for (const b of this.bullets.items) if (b.on) { b.on = false; b.fig.show(false); }
    this.safe = 2.5;
    this.resume();
    this.heal(0);
  }

  private finish(win: boolean): void {
    if (this.mode === 'over') return;
    this.mode = 'over';
    this.showBoss(false); this.showBanner(false); this.charge.visible = false;
    this.pad = null; this.padRing.visible = this.padKnob.visible = false;
    this.music.stop();
    sfx(this.ctx, 'dawn', 0.9);
    fire.emitter(E.PETALS, { x: this.ctx.camera.x + 120, y: this.ctx.camera.y + 200, rate: 26, layer: LAYER.label });
    // Daylight washes over the field and the remaining yokai fade.
    for (const f of this.live) if (f.on) f.fig.alpha(0.35);
    const cam = this.ctx.camera;
    const light = this.ctx.world.spawn({ x: cam.x, y: cam.y, shape: { kind: 'rect', width: W * 1.4, height: H * 1.2, color: '#ffd9a0' }, layer: LAYER.shade });
    light.alpha = 0;
    void light.tween({ alpha: 1 }, 1.6, 'in');
    this.ctx.time.after(1.8, () => this.leave(win));
  }

  private leave(win: boolean): void {
    this.mode = 'over';
    const o: Outcome = { win, bossDown: this.bossDown, time: Math.min(RUN_SECONDS, this.time), kills: this.kills, level: this.level, score: this.score };
    this.ctx.goto('result', o);
  }
}

// ───────── Title and result ─────────

/** Night sky with a moon, hills and the parade walking past. */
class Backdrop {
  private walkers: { fig: Figure; x: number; y: number; kind: string; s: number }[] = [];
  private time = 0;
  constructor(ctx: Ctx, day: boolean) {
    fire.emitter(day ? E.PETALS : E.EMBERS, { x: day ? 130 : 0, y: day ? 240 : -300, rate: day ? 9 : 7, layer: -10 });
    const rect = (y: number, h: number, color: Color, layer: number): void => { ctx.world.spawn({ x: 0, y, shape: { kind: 'rect', width: W * 1.1, height: h, color }, layer }); };
    const disc = (x: number, y: number, radius: number, color: Color, layer: number): void => { ctx.world.spawn({ x, y, shape: { kind: 'circle', radius, color }, layer }); };
    const sky = day ? 'sky-day' : 'sky-night';
    if (IMAGES[sky]) ctx.world.spawn({ x: 0, y: 0, ...picture(sky), layer: -30 });
    else this.drawSky(rect, disc, day);
    const kinds = ['lantern', 'umbrella', 'wisp', 'ink', 'wall', 'crow'];
    if (!day) kinds.forEach((kind, i) => this.walkers.push({ fig: new Figure(ctx, kind, -20 + i), x: -320 + i * 125, y: -282 + (kind === 'crow' ? 110 : kind === 'wisp' ? 40 : 0), kind, s: kind === 'wall' ? 1.1 : 1.35 }));
  }
  private drawSky(
    rect: (y: number, h: number, color: Color, layer: number) => void,
    disc: (x: number, y: number, radius: number, color: Color, layer: number) => void,
    day: boolean,
  ): void {
    rect(0, H, day ? '#f0a878' : '#141a33', -30);
    rect(-290, 820, day ? '#f6c08a' : '#1c2547', -29);
    disc(120, 300, 98, day ? '#fff0c022' : '#ffe9b01c', -28);
    disc(120, 300, 72, day ? '#fff3cf' : '#ffe9b0', -27);
    disc(-190, -330, 240, day ? '#a8684f' : '#22305a', -26);
    disc(170, -390, 270, day ? '#8d5548' : '#1b2749', -25);
    rect(-502, 394, day ? '#5a3a3f' : '#10172c', -24);
  }
  update(dt: number): void {
    this.time += dt;
    this.walkers.forEach((w, i) => {
      w.x += dt * 32;
      if (w.x > 370) w.x -= 750;
      const hop = Math.sin(this.time * 2.4 + i) ** 2;
      w.fig.put(w.x, w.y + hop * 7, 1, w.s, w.s);
    });
  }
}

let backdrop: Backdrop | null = null;
let screenMenu: Menu | null = null;
let run: Run | null = null;

function updateScreen(dt: number): void { soundClock += dt; backdrop?.update(dt); screenMenu?.update(dt); }

export default defineGame({
  screen: { width: W, height: H, orientation: 'portrait' },
  assets: {
    images: IMAGES,
    fonts: FONTS,
    sounds: Object.fromEntries([
      ...['shot', 'hit', 'kill', 'soul1', 'soul2', 'soul3', 'tap', 'pick', 'hurt'].map((n) => [n, `sfx/${n}.wav`]),
      ...['level', 'heal', 'thunder', 'boss', 'charge', 'swell', 'dawn', 'over'].map((n) => [n, `sfx/${n}.mp3`]),
    ]),
    music: Object.fromEntries(['title', 'night1', 'night2', 'night3', 'night4', 'battle'].map((n) => [n, `sfx/${n}.mp3`])),
  },
  actions: {
    move: { kind: 'stick', label: 'Move', keys: 'both' },
    // Pause during a run, confirm in menus.
    menu: { kind: 'button', label: 'II', keys: ['Escape', 'KeyP', 'Enter'] },
  },
  start: 'title',
  scenes: {
    title: {
      controls: 'none',
      enter(ctx: Ctx) {
        const t = TEXT[langOf(ctx)];
        ctx.audio.music('title', { volume: 0.55 });
        dress(ctx);
        backdrop = new Backdrop(ctx, false);
        const m = (screenMenu = new Menu(ctx, 0, 0, 330, 72));
        const title = m.text(180, t.title, 118, PAL.paper, 0, { font: 'brush', gradient: ['#fffbe8', '#f2b45a'], outline: { color: '#3a0f12', width: 7 }, shadow: { color: '#060812', dy: -5, blur: 10 } });
        title.scaleX = title.scaleY = 0.7;
        void title.tween({ scaleX: 1, scaleY: 1 }, 0.5, 'back');
        m.text(90, t.subtitle, 28, PAL.gold);
        const best = ctx.save.get<number>('best', 0);
        if (best > 0) m.text(46, t.best + ' ' + best, 24, '#d9dff0');
        m.button(-40, t.start, () => ctx.goto('play'), true, 0.15);
        m.button(-125, t.rank, () => ctx.platform.rank.show(), false, 0.2, true);
      },
      update(_ctx: Ctx, dt: number) { updateScreen(dt); },
    },

    play: {
      // A finger anywhere steers, so only the pause button is drawn.
      controls: ['menu'],
      enter(ctx: Ctx) { dress(ctx); run = new Run(ctx); },
      update(_ctx: Ctx, dt: number) { run?.readPointer(); run?.update(dt); },
      leave() { run = null; },
    },

    result: {
      controls: 'none',
      async enter(ctx: Ctx, data?: unknown) {
        const t = TEXT[langOf(ctx)];
        const o = (data as Outcome | undefined) ?? { win: false, bossDown: false, time: 0, kills: 0, level: 1, score: 0 };
        ctx.audio.music(null);
        // The title piece comes back once the last phrase of the run has died away.
        ctx.time.after(5.5, () => ctx.audio.music('title', { volume: 0.5 }));
        screenMenu = null;
        dress(ctx);
        backdrop = new Backdrop(ctx, o.win);
        const before = ctx.save.get<number>('best', 0);
        if (o.score > before) ctx.save.set('best', o.score);
        ctx.platform.rank.submit(o.score);
        ctx.platform.event('game_over', { win: o.win, boss: o.bossDown, score: o.score, time: Math.floor(o.time), kills: o.kills, level: o.level });
        await ctx.platform.ads.break();

        const m = (screenMenu = new Menu(ctx, 0, 0, 330, 72));
        const ink = PAL.text;
        m.panel(145, 480, 450);
        const head = m.text(306, o.win ? t.win : t.lose, 62, PAL.gold, 0, { font: 'brush', ...GILT, ...(o.win ? {} : { gradient: ['#ffd9cc', '#e2483a'] as [Color, Color] }) });
        head.scaleX = head.scaleY = 0.5;
        void head.tween({ scaleX: 1, scaleY: 1 }, 0.4, 'back');
        if (o.bossDown) m.text(258, t.winBoss, 24, PAL.gold);
        m.text(206, t.score, 23, '#e6d9b8');
        const score = m.text(152, '0', 68, ink, 0, { gradient: ['#ffffff', '#ffdf9a'] });
        if (o.score > before) m.text(96, t.newBest, 26, PAL.gold); else m.text(96, t.best + ' ' + before, 23, '#e6d9b8');
        [[t.time, clock(o.time)], [t.kills, String(o.kills)], [t.level, String(o.level)]].forEach(([name, value], i) => {
          m.text(42, name, 21, '#e6d9b8', (i - 1) * 134);
          m.text(4, value, 34, ink, (i - 1) * 134);
        });
        // The score counts up.
        let shown = 0;
        const stop = ctx.time.every(0.04, () => {
          shown = Math.min(o.score, shown + Math.max(10, Math.ceil(o.score / 22)));
          if (score.alive) score.setText(String(shown));
          if (shown >= o.score) stop();
        });
        m.button(-130, t.retry, () => ctx.goto('play'), true, 0.2);
        m.button(-214, t.rank, () => ctx.platform.rank.show(), false, 0.25, true);
      },
      update(_ctx: Ctx, dt: number) { updateScreen(dt); },
    },
  },
});
