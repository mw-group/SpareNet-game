// What every scene of the night is built from: sizes, pictures, letters, words, the figures and how they move, menus,
// sound and the tables of the yokai. run.ts plays the night with it.
import type { Actor, ActorDef, Color, Ctx, ShapeDef, TextDef } from '../../../engine/api/core';
import { fx, type Fx } from '../../../engine/api/fx';
import { skin, type Face, type Skin, type SkinStyle } from '../../../engine/api/skin';
import * as E from './effects';
import { hear } from './sounds';
import type { Prop } from './yard';

export const W = 540;
export const H = 960;
export const RUN_SECONDS = 300;
export const BOSS_AT = 240;
export const HIDDEN = 99999;

export const LAYER = { ground: -30, decor: -20, aura: -5, gem: 2, shadow: 3, warn: 4, foe: 10, prop: 14, hero: 20, shot: 25, dark: 28, spark: 30, hud: 50, shade: 60, box: 64, label: 66 };

export const PAL = {
  ground: '#1b2738', grass: '#2c4a48', stone: '#5a6880', glow: '#ffc76a22', flame: '#ffd68a',
  ink: '#10131f', paper: '#fff6df', red: '#d8433b', gold: '#f3c04b', text: '#fdf6e3', dim: '#aab4cc',
  hp: '#ff6a5a', xp: '#6fe0c8', soot: '#3b3226',
};

// Pictures and the size they are shown at. The files (assets/img/<name>.png) hold more pixels than
// that, so they stay sharp on phones. A figure whose name is in READY is drawn with its picture,
// every other one with the coloured shapes below. See art.md.
export const SIZES: Record<string, [number, number]> = {
  hero: [64, 80], lantern: [48, 56], boss: [230, 230], wisp: [44, 44], umbrella: [60, 64], wall: [80, 88], crow: [60, 44], ink: [52, 52],
  shiki: [36, 40], stoneLantern: [108, 120], peach: [36, 36], grass: [32, 28],
  shot: [46, 22], bullet: [30, 30], gem: [26, 28], gemBig: [40, 42], lily: [58, 62], jizo: [56, 72], mossrock: [76, 56], stump: [70, 60], ground: [512, 512],
  heroBody: [64, 66], heroBack: [64, 66], heroArm: [42, 28], heroLeg: [26, 34], hero2: [64, 80], heroBody2: [64, 66], heroBack2: [64, 66], heroArm2: [42, 28], heroLeg2: [26, 34], crowBody: [60, 34], crowWing: [34, 48], torii: [156, 146], well: [88, 84], lanternOut: [108, 120],
  'umbrella-body': [60, 64], 'umbrella-leg': [60, 64], 'wall-body': [80, 88], 'wall-left': [80, 88], 'wall-right': [80, 88], 'ink-body': [52, 52], 'ink-fan': [52, 52], 'ink-lamp': [52, 52],
  shadow: [64, 26], fire: [250, 250], jade: [250, 250], sigil: [200, 200], 'sigil-fire': [200, 200], 'w-enso': [124, 124], 'stroke-ink': [540, 92], 'stroke-red': [760, 150], light: [250, 250], dark: [W * 1.4, H * 1.2], red: [W * 1.4, H * 1.2], 'sky-night': [540, 960], 'sky-day': [540, 960],
};
export const ICON: [number, number] = [84, 84];
export const READY: string[] = [
  'hero', 'boss', 'lantern', 'wisp', 'umbrella', 'wall', 'crow', 'ink', 'shiki', 'stoneLantern', 'peach', 'grass', 'sky-night', 'sky-day',
  'icon-ofuda', 'icon-haste', 'icon-power', 'icon-pierce', 'icon-barrier', 'icon-shiki', 'icon-thunder', 'icon-sandal', 'icon-bell', 'icon-sake', 'icon-peach',
];
READY.push(
  'shot', 'bullet', 'gem', 'gemBig', 'lily', 'jizo', 'mossrock', 'stump', 'ground', 'btn-main', 'btn-side', 'card', 'panel', 'plaque', 'bar',
  'heroBody', 'heroBack', 'heroArm', 'heroLeg', 'hero2', 'heroBody2', 'heroBack2', 'heroArm2', 'heroLeg2', 'crowBody', 'crowWing', 'torii', 'well', 'lanternOut',
  'umbrella-body', 'umbrella-leg', 'wall-body', 'wall-left', 'wall-right', 'ink-body', 'ink-fan', 'ink-lamp', 'shadow', 'fire', 'jade', 'sigil-fire',
  'w-enso', 'w-bolt', 'w-blot', 'w-smoke', 'w-petal', 'w-scrap', 'sigil', 'stroke-ink', 'stroke-red', 'light', 'dark', 'red',
);
export const IMAGES: Record<string, string> = Object.fromEntries(READY.map((name) => [name, `img/${name}.png`]));
export function picture(name: string, scale = 1): { image: string; size: { width: number; height: number } } {
  const [width, height] = SIZES[name] ?? ICON;
  return { image: name, size: { width: width * scale, height: height * scale } };
}

// ───────── Look: letters, lacquer, paper ─────────

// Brush letters for titles and names, a firm book face for everything that must be read quickly.
// Chinese has its own pair, because the Japanese faces lack its simplified characters. Its brush also has the bolder Latin letters.
export const FONTS: Record<string, Record<string, string>> = {
  brush: { ja: 'fonts/brush.ttf', en: 'fonts/brush-zh.ttf', zh: 'fonts/brush-zh.ttf' },
  text: { ja: 'fonts/text.ttf', en: 'fonts/text.ttf', zh: 'fonts/text-zh.ttf' },
};
export const SHADE = { color: '#080a16', dy: -2, blur: 3 };
export type Letters = Partial<Omit<TextDef, 'text' | 'size'>>;
export const GILT: Letters = { gradient: ['#fff6cf', '#e2a63c'], outline: { color: '#2a1408', width: 4 }, shadow: SHADE };

/** Nine-part pictures. `file` is how many picture pixels make one shown pixel. */
export const plate = (image: string, edges: [number, number, number, number], file = 3): Face => ({ image, inset: edges.map((n) => n * file) as [number, number, number, number], scale: 1 / file });
export const PLATES: Record<string, Face> = {
  main: plate('btn-main', [44, 24, 44, 24]), side: plate('btn-side', [44, 24, 44, 24]), card: plate('card', [40, 34, 40, 34], 2), panel: plate('panel', [46, 50, 46, 50], 2), plaque: plate('plaque', [22, 18, 22, 18]), frame: plate('bar', [22, 10, 22, 10]),
  mark: { color: '#ffe9a6', color2: '#f0b545', radius: 20 },
};
export const STYLE: SkinStyle = { panels: PLATES, bar: { back: { color: '#0a0c18', radius: 4 }, fill: { color: '#a5f5df', color2: '#36a894', radius: 4, gloss: 0.4 }, padding: 1 },
  controls: { alpha: 0.75, button: { color: '#1b2140', color2: '#0a0c1c', border: { color: '#e0b054', width: 3 }, edge: 0, gloss: 0.2, text: { font: 'text', color: '#ffe3a0' } } } };
// The bar over the hero is too low for a picture frame.
export const SMALL_BAR: SkinStyle = { bar: { back: { color: '#12141fd8', radius: 5, border: { color: '#e0b054', width: 1.5 } }, fill: { radius: 3, gloss: 0.4 }, padding: 2.5 } };
export let sk: Skin;
export let small: Skin;
export let fire: Fx;
/** Every scene starts with its own set of plates and effects. */
export function dress(ctx: Ctx): void {
  // The last skin of a scene also dresses the touch buttons, so the main one comes last.
  small = skin(ctx, SMALL_BAR); sk = skin(ctx, STYLE); fire = fx(ctx, { layer: LAYER.spark, limit: 560 });
}

/** Middle of the pause button, from the middle of the picture. */
export const PAUSE_AT = { x: W / 2 - 58, y: -H / 2 + 56 };

// ───────── Text ─────────

export const TEXT = {
  ja: {
    title: '百鬼夜行', subtitle: '夜明けまで、生きのびろ', start: 'はじめる', best: 'ベスト', rank: 'ランキング',
    hintMove: '指でドラッグして移動|矢印キーで移動|左スティックで移動', hintAttack: 'お札は自動で飛ぶ。よけて生きのびよう', hintGem: '魂を集めると強くなる', hintLantern: '石灯籠にふれると火がともり、妖怪を焼く',
    level: 'Lv', choose: 'ひとつ選ぶ', isNew: 'NEW', pause: 'ひと休み', resume: 'つづける', retry: 'もう一度', home: 'タイトルへ',
    dawnIn: '夜明けまで', bossWarn: '夜の主が来る', bossName: '夜の主', swarm: '妖の群れ', elite: '大妖怪', win: '夜明け', winBoss: '夜の主を祓った',
    lose: '力尽きた', revive: '広告を見て復活', giveUp: 'あきらめる', reviveTitle: 'まだ戦える？',
    kills: '祓った数', time: '生存', score: 'スコア', newBest: '新記録',
    two: '1台で2人', online: 'ネットで2人', you: 'あなた', red: '赤い札使い', blue: '青い札使い', twoLine: '2人で並んで、夜明けまで', twoHint: '赤は画面の左、青は右を指でドラッグ|赤は W A S D、青は矢印キー|1人に1台、左スティック',
    helpDown: '相棒が倒れた。そばに立って起こそう', youDown: '倒れた。相棒がそばに来れば起きられる', upAgain: '起き上がった', pickOther: '相棒が選んでいます…', partnerRest: '相棒がひと休み中', cut: '通信が切れました。再接続中…', lost: '通信が途切れました', left: '相棒が抜けました。ひとりで続けます', chosen: '決定', together: '2人で祓った数', toRoom: 'ルームにもどる', leave: 'ルームを出る', bestTwo: '2人のベスト', startsIn: 'まもなく始まる', bothDown: '2人とも倒れた',
    create: 'ルームをひらく', join: 'ルーム番号を入力', code: 'ルーム番号', share: 'ともだちは「ネットで2人」から番号を入力', connecting: '接続中…', back: 'もどる', waiting: 'ともだちを待っています', host: 'ホスト', ready: '準備OK', notReady: 'ちょっと待って', sayReady: '準備ができたら下のボタン', allReady: 'そろいました', someWait: '相棒はまだ準備中', hostStarts: 'ホストの開始を待っています', empty: '空き',
    noRoom: 'そのルームはありません', full: '満員です', playing: 'もう始まっています', offline: 'つながりません。通信を確認してください',
  },
  zh: {
    title: '百鬼夜行', subtitle: '活到天亮', start: '开始', best: '最高分', rank: '排行榜',
    hintMove: '手指拖动来移动|方向键移动|左摇杆移动', hintAttack: '符咒会自动飞出，躲开妖怪活下去', hintGem: '收集魂魄会变强', hintLantern: '碰一下石灯笼，点起火来烧妖怪',
    level: 'Lv', choose: '选择一项', isNew: 'NEW', pause: '歇一会儿', resume: '继续', retry: '再来一次', home: '回到标题',
    dawnIn: '距离天亮', bossWarn: '夜之主来了', bossName: '夜之主', swarm: '妖怪成群', elite: '大妖怪', win: '天亮了', winBoss: '祓除了夜之主',
    lose: '力竭倒下', revive: '看广告复活', giveUp: '放弃', reviveTitle: '还能再战？',
    kills: '祓除', time: '存活', score: '得分', newBest: '新纪录',
    two: '同一台设备 2 人', online: '网上 2 人', you: '你', red: '红衣符师', blue: '青衣符师', twoLine: '两人并肩，活到天亮', twoHint: '红衣在屏幕左边拖动，青衣在右边|红衣用 W A S D，青衣用方向键|每人一个手柄，用左摇杆',
    helpDown: '同伴倒下了，站到旁边扶起来', youDown: '你倒下了，等同伴过来扶你', upAgain: '又站起来了', pickOther: '同伴还在选…', partnerRest: '同伴歇一会儿', cut: '连线断了，正在重连…', lost: '连线断了', left: '同伴走了，你一个人继续', chosen: '选好了', together: '两人祓除', toRoom: '回房间', leave: '离开房间', bestTwo: '两人最高分', startsIn: '马上开始', bothDown: '两人都倒下了',
    create: '开一个房间', join: '输入房间号', code: '房间号', share: '朋友选「网上 2 人」，输入房间号就能进来', connecting: '正在连接…', back: '返回', waiting: '等朋友进来', host: '房主', ready: '准备好了', notReady: '再等一下', sayReady: '准备好了就按下面的按钮', allReady: '人齐了，可以开始', someWait: '同伴还没准备好', hostStarts: '等房主开始', empty: '空位',
    noRoom: '没有这个房间', full: '房间满了', playing: '他们已经开始了', offline: '连不上，请检查网络',
  },
  en: {
    title: 'HYAKKI', subtitle: 'Survive the night parade', start: 'Start', best: 'Best', rank: 'Ranking',
    hintMove: 'Drag to move|Move with the arrow keys|Move with the left stick', hintAttack: 'Talismans fly on their own. Stay alive', hintGem: 'Collect souls to grow stronger', hintLantern: 'Touch a stone lantern: its fire burns yokai',
    level: 'Lv', choose: 'Choose one', isNew: 'NEW', pause: 'Paused', resume: 'Resume', retry: 'Try again', home: 'Title',
    dawnIn: 'Until dawn', bossWarn: 'The Lord of the Night comes', bossName: 'Lord of the Night', swarm: 'A swarm gathers', elite: 'A great yokai', win: 'Dawn breaks', winBoss: 'The Lord is banished',
    lose: 'You fell', revive: 'Watch an ad to revive', giveUp: 'Give up', reviveTitle: 'Fight on?',
    kills: 'Banished', time: 'Survived', score: 'Score', newBest: 'New best',
    two: 'Two on one device', online: 'Two online', you: 'You', red: 'Red master', blue: 'Blue master', twoLine: 'Side by side until dawn', twoHint: 'Red drags on the left half, Blue on the right|Red: W A S D, Blue: arrow keys|One gamepad each, left stick',
    helpDown: 'Partner down! Stand close to help', youDown: 'You are down. Your partner can help you up', upAgain: 'Back on your feet', pickOther: 'Your partner is choosing…', partnerRest: 'Your partner is taking a rest', cut: 'Line is down, trying again…', lost: 'The line is lost', left: 'Your partner has left. You go on alone', chosen: 'Chosen', together: 'Banished by', toRoom: 'Back to the room', leave: 'Leave the room', bestTwo: 'Best of two', startsIn: 'Starting', bothDown: 'You both fell',
    create: 'Open a room', join: 'Enter a room code', code: 'Room code', share: 'Friends choose "Two online" and enter this code', connecting: 'Connecting…', back: 'Back', waiting: 'Waiting for a friend', host: 'Host', ready: 'Ready', notReady: 'Not yet', sayReady: 'Press the button when you are ready', allReady: 'Both are ready', someWait: 'Your partner is not ready yet', hostStarts: 'The host will start', empty: 'Free',
    noRoom: 'There is no such room', full: 'The room is full', playing: 'They have started already', offline: 'No connection, please check your network',
  },
};
export type Words = typeof TEXT.en;
export type Lang = keyof typeof TEXT;

export function langOf(ctx: Ctx): Lang {
  const l = ctx.platform.lang.slice(0, 2);
  return l === 'ja' || l === 'zh' ? l : 'en';
}

// ───────── Upgrades ─────────

export type UpId = 'ofuda' | 'haste' | 'power' | 'pierce' | 'barrier' | 'shiki' | 'thunder' | 'bell' | 'sandal' | 'sake' | 'peach';
export interface Upgrade { seal: string; color: Color; max: number; name: Record<Lang, string>; desc: Record<Lang, string> }

export const UPGRADES: Record<UpId, Upgrade> = {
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
export const WEAPONS: UpId[] = ['barrier', 'shiki', 'thunder'];

// ───────── Figures (drawn with shapes until the pictures exist) ─────────

export interface Part { x?: number; y?: number; a?: number; sx?: number; sy?: number; shape: ShapeDef }
export const box = (width: number, height: number, color: Color, radius = 0, at: Partial<Part> = {}): Part => ({ ...at, shape: { kind: 'rect', width, height, color, radius } });
export const dot = (radius: number, color: Color, x = 0, y = 0, at: Partial<Part> = {}): Part => ({ ...at, x, y, shape: { kind: 'circle', radius, color } });

export const FIGURES: Record<string, Part[]> = {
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
  grass: [box(4, 16, PAL.grass, 2, { x: -7, a: 18 }), box(4, 21, PAL.grass, 2, { y: 2 }), box(4, 15, PAL.grass, 2, { x: 7, a: -18 })],
};

/** A picture that turns at a joint. `x`, `y` is the joint in the figure, `px`, `py` the same joint in the picture, both from the middle. */
export interface Joint { image: string; x: number; y: number; px: number; py: number; scale?: number }
/** A part cut out of the whole picture lies on the same canvas, so its joint is at one place in both. */
export const same = (image: string, x: number, y: number): Joint => ({ image, x, y, px: x, py: y });
/** Figures put together from pictures, from back to front. The parts are named in the comments, `pose` below moves them. */
export const RIGS: Record<string, Joint[]> = {
  // arm behind him, far leg, near leg, body, body from behind, arm before him
  hero: [
    { image: 'heroArm', x: 4, y: 2, px: -11.7, py: 1.3 }, { image: 'heroLeg', x: 8, y: -17.5, px: 0, py: 10.3, scale: 0.7 }, { image: 'heroLeg', x: 0.5, y: -17.5, px: 0, py: 10.3, scale: 0.7 },
    { image: 'heroBody', x: 0, y: 7, px: 0, py: 0 }, { image: 'heroBack', x: 2, y: 7, px: 0, py: 0 }, { image: 'heroArm', x: 9, y: 0, px: -11.7, py: 1.3 },
  ],
  // leg, body
  umbrella: [same('umbrella-leg', -0.7, -8.7), same('umbrella-body', 0, -8)],
  // left foot, right foot, body
  wall: [same('wall-left', -18, -32), same('wall-right', 17.3, -32), same('wall-body', 0, -34)],
  // fan, lamp, body
  ink: [same('ink-fan', 11.3, -1.3), same('ink-lamp', -14, 0.7), same('ink-body', 0, -20)],
  // far wing, body, near wing
  crow: [{ image: 'crowWing', x: 6, y: 3, px: 8, py: -9, scale: 0.72 }, { image: 'crowBody', x: 0, y: 0, px: 0, py: 0 }, { image: 'crowWing', x: 2, y: 1, px: 8, py: -9, scale: 0.8 }],
};
// The second hero has the same joints and blue-green clothes (make-partner.py).
RIGS.hero2 = RIGS.hero.map((j) => ({ ...j, image: j.image + '2' }));
export interface Pose { x: number; y: number; a: number; sx: number; sy: number }

/** A drawn thing made of several shapes, of one picture, or of pictures that move at their joints. Created once, then moved and hidden. */
export class Figure {
  private parts: { actor: Actor; p: Part; px: number; py: number; pose: Pose }[];
  private shown = true;
  constructor(ctx: Ctx, name: string, private layer: number, tag?: string) {
    const rig = RIGS[name] && RIGS[name].every((j) => IMAGES[j.image]) ? RIGS[name] : null;
    const list: { p: Part; look: object; px: number; py: number }[] = rig
      ? rig.map((j) => ({ p: { x: j.x, y: j.y, shape: { kind: 'circle', radius: 1, color: '#ffffff' } }, look: picture(j.image, j.scale), px: j.px * (j.scale ?? 1), py: j.py * (j.scale ?? 1) }))
      : IMAGES[name] ? [{ p: { shape: { kind: 'circle', radius: 1, color: '#ffffff' } }, look: picture(name), px: 0, py: 0 }]
        : FIGURES[name].map((p) => ({ p, look: { shape: p.shape }, px: 0, py: 0 }));
    this.parts = list.map(({ p, look, px, py }, i) => ({
      p, px, py, pose: { x: 0, y: 0, a: 0, sx: 1, sy: 1 },
      actor: ctx.world.spawn({ x: HIDDEN, y: 0, ...look, layer: layer + i * 0.01, tags: tag && i === 0 ? [tag] : undefined }),
    }));
  }
  /** Sets how a part is moved from its place at rest. Counts for the next put(). Does nothing when the figure is not made of parts. */
  pose(part: number, a: number, x = 0, y = 0, sx = 1, sy = 1): void {
    if (this.parts.length < 2) return;
    const q = this.parts[part].pose;
    q.a = a; q.x = x; q.y = y; q.sx = sx; q.sy = sy;
  }
  /** `flip` is 1 or -1 and mirrors the figure left to right. */
  put(x: number, y: number, flip = 1, sx = 1, sy = 1, angle = 0): void {
    const rad = (angle * Math.PI) / 180, cos = Math.cos(rad), sin = Math.sin(rad);
    for (const { actor, p, px, py, pose } of this.parts) {
      const turn = (p.a ?? 0) + pose.a, t = (turn * Math.PI) / 180, jx = px * pose.sx, jy = py * pose.sy;
      const lx = (p.x ?? 0) + pose.x - jx * Math.cos(t) + jy * Math.sin(t), ly = (p.y ?? 0) + pose.y - jx * Math.sin(t) - jy * Math.cos(t);
      const ox = lx * flip * sx, oy = ly * sy;
      actor.x = x + ox * cos - oy * sin;
      actor.y = y + ox * sin + oy * cos;
      actor.angle = angle + turn * flip;
      actor.scaleX = (p.sx ?? 1) * pose.sx * sx * flip;
      actor.scaleY = (p.sy ?? 1) * pose.sy * sy;
    }
    if (!this.shown) this.show(true);
  }
  /** Moves the whole figure to another draw order, only when it really changes. */
  order(layer: number): void {
    if (layer === this.layer) return;
    this.layer = layer;
    this.parts.forEach((q, i) => { q.actor.layer = layer + i * 0.01; });
  }
  alpha(v: number): void { for (const q of this.parts) q.actor.alpha = v; }
  /** Shows or hides one part. Call it after put(), which brings the whole figure back. */
  only(part: number, on: boolean): void { if (this.parts.length > 1) this.parts[part].actor.visible = this.shown && on; }
  show(on: boolean): void {
    this.shown = on;
    for (const { actor } of this.parts) {
      actor.visible = on;
      // Hidden actors are parked far away so nothing can tap or find them on the field.
      if (!on) actor.x = HIDDEN;
    }
  }
}

/** How a yokai is moving right now. `air` is the height of a hop (0..1), `duck` how low it crouches (0..1). */
export interface Motion { x: number; y: number; flip: number; size: number; age: number; punch: number; air: number; duck: number; turn: number; lean: number }
export const wave = (t: number, speed: number, shift = 0): number => Math.sin(t * speed + shift);
/** Every kind of yokai has its own way of going. All of it is slow and round; nothing trembles. */
export function animate(fig: Figure, kind: string, m: Motion): void {
  const t = m.age;
  // A hit throws the figure back and presses it together for a moment.
  const back = -m.flip * m.punch * 9;
  let sx = 1 + m.punch * 0.12, sy = 1 - m.punch * 0.12, y = 0, angle = back;
  if (kind === 'lantern') {
    // Hangs in the air and swings like a lantern on its cord.
    y = 5 + wave(t, 2.6) * 5; angle += wave(t, 2.6, 1.2) * 9; sy *= 1 + wave(t, 2.6, 0.6) * 0.04; sx *= 1 - wave(t, 2.6, 0.6) * 0.04;
  } else if (kind === 'wisp') {
    y = wave(t, 3.4) * 4; sy *= 1.02 + wave(t, 5) * 0.09; sx *= 1 - wave(t, 5) * 0.07; angle += -m.flip * 10 + wave(t, 5, 1) * 5;
  } else if (kind === 'umbrella') {
    // One leg: bends the knee, springs, lands.
    y = m.air * 26 - m.duck * 5; sy *= 1 + m.air * 0.1 - m.duck * 0.17; sx *= 1 - m.air * 0.07 + m.duck * 0.12; angle += -m.flip * m.lean * 11;
    fig.pose(0, m.lean * 24 - m.air * 14, 0, m.duck * 5 + 2);
  } else if (kind === 'wall') {
    // Trudges from one foot to the other.
    const s = wave(t, 3.2), c = Math.cos(t * 3.2);
    angle += -s * 4.5; y = s * s * 2.5;
    fig.pose(0, Math.max(0, c) * 8, -c * 4, Math.max(0, s) * 8); fig.pose(1, Math.max(0, -c) * 8, c * 4, Math.max(0, -s) * 8);
  } else if (kind === 'crow') {
    // Long beats: seen from the side the wings go from high above the back to below the belly, the body rises against them.
    const beat = wave(t, 10.5), lag = wave(t, 10.5, -0.5);
    y = -beat * 3.5; angle += m.turn;
    fig.pose(0, -14 - lag * 8, 0, 0, 1, 0.22 + beat * 0.78); fig.pose(2, 4 + lag * 10, 0, 0, 1, 0.22 + beat * 0.78);
  } else if (kind === 'ink') {
    // Glides, fans itself, swings its lamp, and draws itself together before it spits.
    y = wave(t, 2.2) * 2.5 + 2; sy *= 1 + wave(t, 2.2) * 0.03 - m.duck * 0.16; sx *= 1 - wave(t, 2.2) * 0.02 + m.duck * 0.12;
    fig.pose(0, 6 + wave(t, 3.4) * 15 + m.duck * 30); fig.pose(1, wave(t, 2.2, 1) * 9);
  } else if (kind === 'boss') {
    sx = 1 + wave(t, 1.7) * 0.025 + m.duck * 0.05 + m.punch * 0.02; sy = 1 - wave(t, 1.7) * 0.025 - m.duck * 0.09 + m.punch * 0.02;
    y = wave(t, 1.3) * 7; angle = wave(t, 0.9) * 2.5 + m.turn;
  }
  fig.put(m.x, m.y + y * m.size, m.flip, m.size * sx, m.size * sy, angle);
}

/** Fixed number of reusable items. `take` returns null when all are in use. */
export class Pool<T extends { on: boolean; out?: number }> {
  readonly items: T[] = [];
  constructor(private cap: number, private make: () => T) {}
  take(): T | null {
    // An item that is still fading out is taken only when there is no other.
    let it = this.items.find((i) => !i.on && !(i.out! > 0));
    if (!it) {
      if (this.items.length < this.cap) this.items.push((it = this.make()));
      else if (!(it = this.items.find((i) => !i.on))) return null;
    }
    it.on = true;
    return it;
  }
  get used(): number { let n = 0; for (const i of this.items) if (i.on) n++; return n; }
}

// ───────── Menus ─────────

/** The two sticks and buttons a menu listens to. Alone, both sets belong to the one who plays. */
const STICKS = ['move', 'move2'], OKS = ['ok', 'ok2'];
/** `k` is how much larger a menu is drawn where the camera stands farther off; `only` gives it to one of two players. */
export interface MenuKind { direct?: boolean; k?: number; only?: number }

/** A column of tappable boxes, also usable with up/down and Enter. */
export class Menu {
  private boxes: { box: Actor; extras: Actor[]; x: number; y: number; fn: () => void; keep: boolean }[] = [];
  private others: Actor[] = [];
  private cursor: Actor;
  private sel = 0;
  /** Starts true: a direction held since before the menu opened must not move the cursor. */
  private held = true;
  private wait = 0.3;
  private done = false;
  private direct: boolean;
  readonly k: number;
  private only: number;
  constructor(private ctx: Ctx, private cx: number, private cy: number, private w: number, private h: number, kind: MenuKind = {}) {
    this.direct = kind.direct ?? true; this.k = kind.k ?? 1; this.only = kind.only ?? -1;
    this.cursor = sk.panel({ x: HIDDEN, y: 0, width: w + 16, height: h + 16, style: 'mark', layer: LAYER.box - 1 });
    this.cursor.scaleX = this.cursor.scaleY = this.k;
    this.cursor.visible = false;
  }
  /** Puts something at a place measured from the middle of the menu. */
  private put(a: Actor, x: number, y: number): Actor { a.x = this.cx + x * this.k; a.y = this.cy + y * this.k; if (this.k !== 1) a.scaleX = a.scaleY = this.k; return a; }
  spawn(x: number, y: number, look: Partial<ActorDef>, layer: number): Actor { return this.put(this.ctx.world.spawn({ x: 0, y: 0, layer, ...look }), x, y); }
  shade(color: Color): void { this.add(this.ctx.world.spawn({ x: this.cx, y: this.cy, shape: { kind: 'rect', width: W * 1.4 * this.k, height: H * 1.2 * this.k, color }, layer: LAYER.shade })); }
  text(y: number, text: string, size: number, color: Color = PAL.text, x = 0, more: Letters = {}): Actor {
    const a = this.spawn(x, y, { text: { text, size, color, align: 'center', font: 'text', shadow: SHADE, ...more } }, LAYER.label);
    this.add(a);
    return a;
  }
  /** A text that may be no wider than `room`. */
  line(y: number, text: string, size: number, room: number, color: Color = PAL.text, x = 0, more: Letters = {}): Actor {
    const a = this.text(y, text, size, color, x, more);
    a.scaleX = a.scaleY = this.k * Math.min(1, room / Math.max(1, a.width));
    return a;
  }
  panel(y: number, width: number, height: number): void { this.add(this.put(sk.panel({ x: 0, y: 0, width, height, style: 'panel', layer: LAYER.box - 2 }), 0, y)); }
  picture(x: number, y: number, name: string, scale: number): void { this.add(this.spawn(x, y, picture(name, scale), LAYER.box)); }
  add(a: Actor): void { this.others.push(a); }
  item(y: number, w: number, h: number, style: string, fn: () => void, extras: Actor[], delay = 0, keep = false): void {
    const a = this.put(sk.panel({ x: 0, y: 0, width: w, height: h, style, layer: LAYER.box }), 0, y);
    const it = { box: a, extras, x: a.x, y: a.y, fn, keep };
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
    const t = this.spawn(0, y, { text: { text: label, size: label.length > 16 ? 26 : 31, align: 'center', font: 'brush', ...GILT, outline: { color: primary ? '#5a1410' : '#0c1024', width: 4 } } }, LAYER.label);
    this.item(y, this.w, this.h, primary ? 'main' : 'side', fn, [t], delay, keep);
  }
  update(dt: number): void {
    if (this.done || !this.boxes.length) return;
    this.wait -= dt;
    const { input } = this.ctx, v = STICKS.reduce((sum, name, i) => sum + (this.only < 0 || this.only === i ? input.stick(name).y : 0), 0);
    if (Math.abs(v) < 0.4) this.held = false;
    else if (!this.held) {
      this.held = true;
      if (this.cursor.visible) this.sel = (this.sel + (v < 0 ? 1 : this.boxes.length - 1)) % this.boxes.length;
      this.cursor.visible = true;
      sfx(this.ctx, 'tap', 0.4);
    }
    if (this.cursor.visible) { const b = this.boxes[this.sel]; this.cursor.x = b.x; this.cursor.y = b.y; }
    if ((OKS.some((name, i) => (this.only < 0 || this.only === i) && input.pressed(name)) || (this.only < 0 && input.pressed('menu'))) && this.wait <= 0) {
      if (this.direct || this.cursor.visible) this.choose();
      else this.cursor.visible = true;
    }
  }
  /** Takes the box the cursor stands on, for somebody who does not choose in time. */
  choose(): void {
    if (this.done || !this.boxes.length) return;
    sfx(this.ctx, 'pick', 0.7);
    const it = this.boxes[this.sel], { k } = this;
    for (const a of [it.box, ...it.extras]) void a.tween({ scaleX: 1.06 * k, scaleY: 1.06 * k }, 0.09, 'out');
    if (it.keep) {
      // The action opens something outside the game, so the menu stays.
      this.wait = 0.4;
      this.ctx.time.after(0.12, () => { for (const a of [it.box, ...it.extras]) if (a.alive) void a.tween({ scaleX: k, scaleY: k }, 0.09); });
      it.fn();
      return;
    }
    this.done = true;
    this.ctx.time.after(0.12, () => { this.close(); it.fn(); });
  }
  private closed = false;
  close(): void {
    this.done = true;
    if (this.closed) return;
    this.closed = true;
    for (const b of this.boxes) { b.box.kill(); for (const e of b.extras) e.kill(); }
    for (const a of this.others) a.kill();
    this.cursor.kill();
  }
}

// ───────── Sound ─────────

export const lastPlayed: Record<string, number> = {};
export let soundClock = 0;
/** The time that keeps sounds apart goes on in menus too. */
export function tick(dt: number): void { soundClock += dt; }
let hushed = false;
/** While a night is rebuilt after a reload nothing sounds. */
export function hush(on: boolean): void { hushed = on; }
/** Plays a sound, but never the same one twice within `gap` seconds. */
export function sfx(ctx: Ctx, name: string, volume = 1, gap = 0.05): void {
  if (hushed) return;
  if (soundClock - (lastPlayed[name] ?? -9) < gap) return;
  lastPlayed[name] = soundClock;
  hear(ctx, name, { volume });
}

export type Piece = 'night1' | 'night2' | 'night3' | 'night4' | 'battle';
/** Seconds of four bars: the pieces of the night go over into each other only there. */
export const FOUR_BARS: Record<Piece, number> = { night1: 960 / 112, night2: 960 / 112, night3: 960 / 112, night4: 960 / 112, battle: 960 / 128 };
/** How long the drum roll in 'swell' and in 'boss' leads up to its stroke. */
export const SWELL = 60 / 56, ENTRY = 0.95, MUSIC = 0.45;
/** Plays the music of a run: another piece every minute, denser each time. The music goes on while the game is paused, so it has its own clock. */
export class Score {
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

export type Kind = 'lantern' | 'wisp' | 'umbrella' | 'wall' | 'crow' | 'ink' | 'boss';
export interface KindDef { hp: number; speed: number; r: number; hurt: number; soul: number; cap: number; color: Color }
export const KINDS: Record<Kind, KindDef> = {
  lantern: { hp: 16, speed: 66, r: 20, hurt: 8, soul: 1, cap: 30, color: '#f07a3c' },
  wisp: { hp: 9, speed: 108, r: 14, hurt: 6, soul: 1, cap: 26, color: '#58c6f0' },
  umbrella: { hp: 24, speed: 210, r: 21, hurt: 10, soul: 2, cap: 16, color: '#9a5bd0' },
  wall: { hp: 95, speed: 40, r: 35, hurt: 15, soul: 5, cap: 8, color: '#8b93a8' },
  crow: { hp: 14, speed: 250, r: 14, hurt: 9, soul: 1, cap: 14, color: '#8d9ee6' },
  ink: { hp: 26, speed: 62, r: 19, hurt: 8, soul: 3, cap: 8, color: '#4fb0b3' },
  boss: { hp: 3600, speed: 62, r: 82, hurt: 20, soul: 0, cap: 1, color: '#8a5ad8' },
};

export interface Stage { from: number; every: number; cap: number; mix: Partial<Record<Kind, number>> }
export const STAGES: Stage[] = [
  { from: 0, every: 0.95, cap: 14, mix: { lantern: 1 } },
  { from: 25, every: 0.7, cap: 22, mix: { lantern: 3, wisp: 2 } },
  { from: 60, every: 0.55, cap: 28, mix: { lantern: 3, wisp: 2, umbrella: 2 } },
  { from: 105, every: 0.46, cap: 33, mix: { lantern: 3, wisp: 2, umbrella: 2, crow: 2, ink: 1 } },
  { from: 150, every: 0.4, cap: 38, mix: { lantern: 3, wisp: 3, umbrella: 2, crow: 2, ink: 1, wall: 1 } },
  { from: 200, every: 0.33, cap: 44, mix: { lantern: 3, wisp: 3, umbrella: 3, crow: 2, ink: 2, wall: 2 } },
  { from: BOSS_AT, every: 0.9, cap: 18, mix: { lantern: 2, wisp: 3 } },
];
/** One-off moments between the steady stages. */
export const MOMENTS: { at: number; what: 'ring' | 'flock' | 'elite' | 'boss'; kind: Kind; count: number }[] = [
  { at: 50, what: 'ring', kind: 'lantern', count: 12 },
  { at: 85, what: 'elite', kind: 'umbrella', count: 1 },
  { at: 120, what: 'flock', kind: 'crow', count: 8 },
  { at: 145, what: 'elite', kind: 'lantern', count: 1 },
  { at: 175, what: 'ring', kind: 'wisp', count: 18 },
  { at: 210, what: 'elite', kind: 'wall', count: 1 },
  { at: BOSS_AT, what: 'boss', kind: 'boss', count: 1 },
];

export interface Foe {
  on: boolean; id: number; kind: Kind; fig: Figure; x: number; y: number; vx: number; vy: number; kx: number; ky: number;
  hp: number; full: number; size: number; r: number; age: number; punch: number; act: number; step: number; orb: number; slow: boolean; flip: number; elite: boolean;
  shade: Actor; out: number; well: Prop | null;
  // For two heroes only: whom it is after, the time until it looks round again, what is left of a correction, how grown it is.
  to: number; look: number; ex: number; ey: number; born: number; orb2: number; turn: number;
}
export interface Shot { on: boolean; by: number; fig: Figure; x: number; y: number; vx: number; vy: number; angle: number; life: number; age: number; pierce: number; hit: number[] }
export interface Bullet { on: boolean; fig: Figure; x: number; y: number; vx: number; vy: number; life: number }
export interface Gem { on: boolean; key: number; fig: Figure; kind: 'gem' | 'gemBig' | 'peach'; x: number; y: number; value: number; pull: number; age: number }
export interface Decor { fig: Figure; x: number; y: number; flip: number }

export const KIND_ORDER: Record<Kind, number> = { lantern: 0, wisp: 1, umbrella: 2, wall: 3, crow: 4, ink: 5, boss: 6 };
/** Seconds an umbrella is in the air, seconds a banished yokai takes to fade, and how far the hero's feet are below his middle. */
export const HOP = 0.42, OUT = 0.26, FEET = 38, TALL = 1.1;

/** `two` is there when two have played: how many each has banished. */
export interface Outcome { two?: { kills: [number, number]; online: boolean; me: number }; win: boolean; bossDown: boolean; time: number; kills: number; level: number; score: number }

export const clamp = (v: number, lo: number, hi: number): number => Math.max(lo, Math.min(hi, v));
export const clock = (s: number): string => { const n = Math.max(0, Math.ceil(s)); return Math.floor(n / 60) + ':' + ('0' + (n % 60)).slice(-2); };
/** Moves `v` into the window of width `span` centred on `mid`, so scenery repeats endlessly. */
export const wrap = (v: number, mid: number, span: number): number => v - Math.round((v - mid) / span) * span;

export const DECOR_W = 900;
export const DECOR_H = H + 200;
/** Two at one device see more of the yard, so what lies on the ground repeats later. */
export const WIDE = 1.4;
/** What lies flat on the ground: only for the eye. */
export function makeDecor(ctx: Ctx, span = 1): Decor[] {
  const list: Decor[] = [];
  const put = (name: string, n: number, layer: number): void => {
    n = Math.round(n * span);
    for (let i = 0; i < n; i++) {
      const fig = new Figure(ctx, name, layer);
      // Dimmed, so that souls, yokai and the solid things stand out.
      fig.alpha(0.7);
      list.push({ fig, x: ctx.random.range(-DECOR_W / 2, DECOR_W / 2), y: ((i + ctx.random.range(0.1, 0.9)) / n - 0.5) * DECOR_H * span, flip: ctx.random.chance(0.5) ? 1 : -1 });
    }
  };
  put('grass', 9, LAYER.decor + 1);
  put('lily', 6, LAYER.decor + 1.2);
  return list;
}
export function placeDecor(list: Decor[], cx: number, cy: number, span = 1): void {
  for (const d of list) { d.x = wrap(d.x, cx, DECOR_W); d.y = wrap(d.y, cy, DECOR_H * span); d.fig.put(d.x, d.y, d.flip); }
}

/** A thing in the yard as it is shown: its picture, a second one for "out", a light on the ground and the ring of its fire. */
export interface Stand { p: Prop; fig: Figure; out?: Figure; light?: Actor; ring?: Actor; glow: number; show: number }
/** Seconds a stone lantern burns, its reach, and how long the things rest after they were used. */
export const BURN = 6, FIRE = 118, GATE_RUN = 4, REST = { stoneLantern: 13, torii: 16, well: 20, jizo: 40 }, WELL_FULL = 5;
