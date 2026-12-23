// The Unfallen Snow, the foes: promises nobody remembers, still at work. Each does its moves in this order, over and over.

import type { Line } from './words';

export type Move =
  /** A blow. 'weak' goes for the hero with least life, 'strong' for the one with most, 'turn' for one after the other. */
  | { k: 'hit'; n: number; at: 'weak' | 'strong' | 'turn' | 'all' }
  /** A word of its own: comes true after `rounds`, unless it takes `want` damage before. */
  | { k: 'word'; rounds: number; want: number; say: Line; then: { all?: number; heal?: number; knots?: number } }
  | { k: 'guard'; n: number }
  | { k: 'mend'; n: number }
  /** Takes knots off the cord. */
  | { k: 'snag'; n: number }
  | { k: 'rest' };

export interface FoeDef {
  name: Line;
  /** What it once promised, shown when it comes to rest. */
  promise: Line;
  hp: number;
  /** Picture and its height on screen. */
  pic: string; tall: number;
  /** Floats above the ground by this much. */
  lift?: number;
  moves: Move[];
  xp: number; coins: number;
  boss?: boolean;
  /** The flag of the memory that can be told to it, and what is said then. */
  memory?: string;
  told?: Line;
}

export const FOES: Record<string, FoeDef> = {
  // ───────── chapter 1 ─────────
  looseend: {
    name: ['Loose End', 'ほどけ糸', '线头'], promise: ['"I\'ll only be a minute."', '「すぐ戻るよ」', '“我去去就来。”'],
    hp: 11, pic: 'f-looseend', tall: 96, lift: 14, xp: 1, coins: 3,
    moves: [{ k: 'hit', n: 4, at: 'turn' }, { k: 'hit', n: 5, at: 'weak' }],
  },
  strawman: {
    name: ['Old Straw', 'わらの番人', '稻草老头'], promise: ['"I\'ll watch the field till you\'re back."', '「帰るまで畑を見てるよ」', '“你回来之前，田我看着。”'],
    hp: 24, pic: 'f-strawman', tall: 250, xp: 2, coins: 6,
    moves: [{ k: 'hit', n: 6, at: 'turn' }, { k: 'hit', n: 8, at: 'turn' }, { k: 'guard', n: 6 }],
  },
  lantern: {
    name: ['Unlit Lantern', 'ともらず', '不亮的灯'], promise: ['"I\'ll leave a light on."', '「明かりをつけておくね」', '“我给你留着灯。”'],
    hp: 17, pic: 'f-lantern', tall: 150, lift: 40, xp: 1, coins: 5,
    moves: [{ k: 'hit', n: 3, at: 'all' }, { k: 'mend', n: 5 }, { k: 'hit', n: 5, at: 'weak' }],
  },
  signpost: {
    name: ['Turned Signpost', 'そっぽ道しるべ', '指错路的路牌'], promise: ['"You can\'t miss it."', '「まっすぐ行けば着くよ」', '“一直走，准能到。”'],
    hp: 28, pic: 'f-signpost', tall: 240, xp: 3, coins: 7,
    moves: [{ k: 'guard', n: 6 }, { k: 'hit', n: 8, at: 'strong' }, { k: 'hit', n: 6, at: 'weak' }],
  },
  ferrybell: {
    name: ['The Ferry Bell', '渡しの鐘', '渡铃'], promise: ['"Ring, and I\'ll come for you. Any hour."', '「鳴らせば迎えにいく。何時でも」', '“铃一响，我就来接你。什么时辰都来。”'],
    hp: 118, pic: 'f-ferrybell', tall: 330, xp: 6, coins: 40, boss: true, memory: 'm-bell',
    told: ['The girl you waited for crossed long ago. She taught her children your ring.', '待っていた娘さんは、とっくに渡ったよ。あなたの鳴らし方を、子どもに教えてた。', '你等的那个姑娘早就过河了。她还把你的铃声教给了孩子。'],
    moves: [
      { k: 'hit', n: 8, at: 'turn' }, { k: 'hit', n: 5, at: 'all' },
      { k: 'word', rounds: 2, want: 26, say: ['"Three rings, and the river comes with me."', '「三つ鳴れば、川ごと迎えにいく」', '“响三声，我就带着整条河来接你。”'], then: { all: 15 } },
      { k: 'hit', n: 7, at: 'weak' }, { k: 'hit', n: 9, at: 'strong' }, { k: 'snag', n: 1 },
    ],
  },

  // ───────── chapter 2 ─────────
  snippet: {
    name: ['Snippet', 'ちょきん鳥', '剪子雀'], promise: ['"Just the ends."', '「毛先だけね」', '“只剪一点点。”'],
    hp: 24, pic: 'f-snippet', tall: 100, lift: 60, xp: 2, coins: 5,
    moves: [{ k: 'hit', n: 7, at: 'weak' }, { k: 'snag', n: 1 }, { k: 'hit', n: 8, at: 'turn' }],
  },
  stamptoad: {
    name: ['Stamp Toad', 'はんこ蛙', '盖章蟾蜍'], promise: ['"You will have your answer tomorrow."', '「明日、お返事します」', '“明天给您答复。”'],
    hp: 58, pic: 'f-stamptoad', tall: 130, xp: 3, coins: 9,
    moves: [{ k: 'guard', n: 8 }, { k: 'word', rounds: 2, want: 30, say: ['"Your case will be closed."', '「あなたの件は、これにて終了」', '“您的案子，就此了结。”'], then: { all: 13 } }, { k: 'hit', n: 11, at: 'strong' }],
  },
  coatstand: {
    name: ['Waiting Stand', '待ちぼうけの外套掛け', '等人的衣帽架'], promise: ['"I\'ll just hang this here. I\'m not staying."', '「ちょっと掛けとくだけ。すぐ帰るから」', '“我挂一下就走。”'],
    hp: 64, pic: 'f-coatstand', tall: 262, xp: 3, coins: 10,
    moves: [{ k: 'hit', n: 10, at: 'turn' }, { k: 'mend', n: 12 }, { k: 'hit', n: 7, at: 'all' }],
  },
  shears: {
    name: ['The Great Shears', '大ばさみ', '大剪'], promise: ['"Never a finger."', '「指だけは、けっして切らない」', '“绝不剪到手。”'],
    hp: 230, pic: 'f-shears', tall: 340, xp: 8, coins: 60, boss: true, memory: 'm-shears',
    told: ['In forty years nobody was cut. Ines has closed her shop. You may close, too.', '四十年、だれの指も切らなかった。イネスは店をたたんだよ。あなたも、もう閉じていい。', '四十年，你没有剪伤过一个人。伊内丝已经关了铺子，你也可以合上了。'],
    moves: [
      { k: 'hit', n: 13, at: 'turn' }, { k: 'snag', n: 2 },
      { k: 'word', rounds: 2, want: 52, say: ['"Everything will be cut to one length."', '「スベテ、同ジ長サニ、切リソロエマス」', '“全部剪成一样长。”'], then: { all: 20 } },
      { k: 'hit', n: 9, at: 'all' }, { k: 'guard', n: 12 }, { k: 'hit', n: 16, at: 'strong' },
    ],
  },

  // ───────── chapter 3 ─────────
  milestone: {
    name: ['Wandering Milestone', 'さまよう一里塚', '走路的里程碑'], promise: ['"We\'re nearly there."', '「もうすぐ着くよ」', '“快到了。”'],
    hp: 70, pic: 'f-milestone', tall: 130, xp: 3, coins: 9,
    moves: [{ k: 'guard', n: 14 }, { k: 'hit', n: 15, at: 'strong' }, { k: 'hit', n: 12, at: 'turn' }],
  },
  kite: {
    name: ['Stringless Kite', '糸なし凧', '没线的风筝'], promise: ['"We\'ll fly it when it gets warmer."', '「あたたかくなったら、あげようね」', '“等天暖和了，我们去放。”'],
    hp: 40, pic: 'f-kite', tall: 170, lift: 70, xp: 2, coins: 7,
    moves: [{ k: 'hit', n: 9, at: 'weak' }, { k: 'hit', n: 6, at: 'all' }, { k: 'snag', n: 1 }],
  },
  lateletters: {
    name: ['Late Letters', '遅れた手紙', '迟到的信'], promise: ['"I\'ll write as soon as I arrive."', '「着いたらすぐ、手紙を書くね」', '“我一到就给你写信。”'],
    hp: 48, pic: 'f-lateletters', tall: 150, lift: 40, xp: 3, coins: 6,
    moves: [{ k: 'hit', n: 7, at: 'all' }, { k: 'word', rounds: 2, want: 26, say: ['"More soon."', '「くわしくは、また」', '“余言后叙。”'], then: { heal: 24, knots: 2 } }, { k: 'hit', n: 12, at: 'turn' }],
  },
  snowman: {
    name: ['The Night Watch', '夜番の雪だるま', '守夜雪人'], promise: ['"I\'ll wait here."', '「ここで待ってる」', '“我在这儿等。”'],
    hp: 400, pic: 'f-snowman', tall: 330, xp: 10, coins: 80, boss: true, memory: 'm-snowman',
    told: ['Aldo came back. He lives where the light is. He was going to come out again; it was only a very long minute.', 'アルドは帰ってきたよ。あの明かりのところに住んでる。ちゃんと出ていくつもりだったって。ただ、すごく長い「すぐ」だったって。', '阿尔多回来了，就住在亮灯的那边。他本来是要出来的，只是那个“马上”，实在是长了点。'],
    moves: [
      { k: 'hit', n: 11, at: 'all' }, { k: 'hit', n: 18, at: 'turn' },
      { k: 'word', rounds: 3, want: 95, say: ['"I…will…look…for…you."', '「サガシニ……イクカラ」', '“我……去……找……你。”'], then: { all: 27 } },
      { k: 'guard', n: 20 }, { k: 'hit', n: 20, at: 'strong' }, { k: 'mend', n: 24 }, { k: 'hit', n: 14, at: 'weak' },
    ],
  },
};
