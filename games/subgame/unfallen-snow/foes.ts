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
    moves: [{ k: 'hit', n: 3, at: 'all' }, { k: 'mend', n: 8 }, { k: 'hit', n: 5, at: 'weak' }],
  },
  signpost: {
    name: ['Turned Signpost', 'そっぽ道しるべ', '指错路的路牌'], promise: ['"You can\'t miss it."', '「まっすぐ行けば着くよ」', '“一直走，准能到。”'],
    hp: 32, pic: 'f-signpost', tall: 240, xp: 2, coins: 7,
    moves: [{ k: 'guard', n: 8 }, { k: 'hit', n: 9, at: 'strong' }, { k: 'hit', n: 7, at: 'weak' }],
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
};
