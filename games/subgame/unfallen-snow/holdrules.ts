// The Unfallen Snow, the last trial without drawing: ten years of snow come down on one cord held by four.
// It cannot be beaten, only held until everybody has come. No chance in it: every weight is shown before it falls.
//
// A round: cords arrive, one from everybody whose promise was kept on the way, and the player ties each to one of the
// four. Then the snow presses on all four places. Where it is heavier than what holds there, it sinks by the difference.
// Each of the four can once say the words he has learned to say.

import type { Line } from './words';

export interface Helper {
  id: string;
  /** Story flags that bring this one; '' comes always. */
  when: string;
  /** The first of these pictures that exists. */
  pic: string[];
  name: Line;
  say: Line;
}
/** In the order of the story. Five come always; Winter himself is the last. */
export const HELPERS: Helper[] = [
  { id: 'tove', when: '', pic: ['n-tove'], name: ['Granny Tove', 'トヴェばあ', '朵婆婆'], say: ['Both hands, girl.', '両手で持ちな。', '两只手抓好。'] },
  { id: 'miller', when: 'untied', pic: ['n-hobb'], name: ['Hobb and Marn', 'ホブとマルン', '霍布和玛恩'], say: ['It\'s still chipped, by the way.', '言っとくが、まだ欠けてるぞ。', '顺便说一句，还是缺了一块。'] },
  { id: 'kit', when: 'kit', pic: ['f-strawman'], name: ['Old Straw', 'わらの番人', '稻草老头'], say: ['NEW HAT.', 'アタラシイ、帽子。', '新……帽子。'] },
  { id: 'bell', when: 'bellcalm', pic: ['f-ferrybell'], name: ['The Ferry Bell', '渡しの鐘', '渡铃'], say: ['Ding. Ding. …Ding.', 'カン。カン。……カン。', '叮。叮。……叮。'] },
  { id: 'sisters', when: 'sisters', pic: ['n-sister'], name: ['Ada and Ide', 'アダとイデ', '艾妲和伊德'], say: ['Pull, you deaf goose!', 'ひっぱるのよ、耳の遠いガチョウ！', '用力拉呀，你这只聋鹅！'] },
  { id: 'baker', when: 'baker', pic: ['n-baker'], name: ['Hedda the Baker', 'パン屋のヘッダ', '面包师海妲'], say: ['Three o\'clock. I was up anyway.', '三時だもの。どうせ起きてたわ。', '三点了，反正我也起来了。'] },
  { id: 'shears', when: 'shearscalm', pic: ['f-shears'], name: ['The Great Shears', '大ばさみ', '大剪'], say: ['THIS ONE. NOT CUT.', 'コレハ、切リマセン。', '这一根，不剪。'] },
  { id: 'lune', when: '', pic: ['n-lune'], name: ['Lune', 'ルネ', '露涅'], say: ['Got it. Got you, too.', 'つかんだ。あんたたちも、つかんでる。', '抓住了。你们也都抓住了。'] },
  { id: 'marit', when: 'marit', pic: ['n-marit'], name: ['Marit', 'マリット', '玛丽特'], say: ['She does have my nose!', 'ほんとに、あたしの鼻だったよ！', '鼻子真的像我！'] },
  { id: 'aldo', when: 'aldo', pic: ['n-aldo'], name: ['Aldo', 'アルド', '阿尔多'], say: ['I came out again. You see?', 'ほら、出てきたろう？', '你看，我出来了吧？'] },
  { id: 'snowman', when: 'snowcalm', pic: ['f-snowman'], name: ['The Night Watch', '夜番の雪だるま', '守夜雪人'], say: ['HERE. …ALL THE TIME.', 'ココニ……ズット、イルヨ。', '在……这里。一直……在。'] },
  { id: 'lock', when: 'lockcalm', pic: ['f-gatelock'], name: ['The Seventh Lock', '七つめの錠', '第七把锁'], say: ['ONE MORE NIGHT, THEN. GLADLY.', 'モウ、ヒト晩。ヨロコンデ。', '那就……再守一夜。乐意。'] },
  { id: 'boatman', when: 'bakerletter', pic: ['n-boatman'], name: ['The Boatman', '船頭', '船夫'], say: ['Somebody looked cold, I heard.', '寒そうな人が、いるんだって？', '听说这儿有人看着冷？'] },
  { id: 'bridge', when: 'bridgecalm', pic: ['f-oldbridge'], name: ['The Old Bridge', '古い橋', '旧桥'], say: ['THIS TIME.', 'コンドコソ。', '这一回。'] },
  { id: 'pim', when: 'bridgename', pic: ['n-pim', 'n-lune'], name: ['Crescent Bay', '三日月浜のみんな', '月牙湾的大家'], say: ['With both hands!', '両手で、だよ！', '要用两只手！'] },
  { id: 'corvin', when: '', pic: ['n-corvin'], name: ['Corvin', 'コルヴィン', '柯文'], say: ['May I?', 'わたしも、よろしいですか。', '我也可以吗？'] },
  { id: 'ansel', when: 'oathcalm', pic: ['n-ansel'], name: ['Master Ansel', 'アンセル師匠', '安塞尔师父'], say: ['Twice round, Saya. And tuck the end in.', '二重に巻いて、端は中へ。……サヤ。', '绕两圈，线头塞进去。……纱夜。'] },
  { id: 'saya', when: '', pic: ['h-saya'], name: ['Saya', 'サヤ', '纱夜'], say: ['I\'m here.', 'ここにいるよ。', '我在。'] },
  { id: 'winter', when: '', pic: ['n-winter'], name: ['Winter', '冬', '冬'], say: ['Can I hold it, too?', 'ぼくも、持っていい？', '我也可以来拉吗？'] },
];

/** How heavy the snow is on the four places, round by round. */
export const WEIGHT: number[][] = [
  [3, 5, 2, 3], [5, 3, 4, 3], [3, 4, 6, 5], [6, 4, 4, 6], [4, 8, 5, 4], [7, 5, 7, 5], [5, 6, 6, 10], [8, 8, 9, 7],
];
export const TOP = 12;
export type SayId = 'whole' | 'stand' | 'back' | 'arrive';
/** Whose word it is: the places are Iori, Doran, Piri, Pell. */
export const SAYS: SayId[] = ['whole', 'stand', 'back', 'arrive'];

export class Hold {
  round = 0;
  height = TOP;
  strong: number[];
  /** Who is tied to which place. */
  tied: string[][] = [[], [], [], []];
  said: boolean[] = [false, false, false, false];
  now: SayId | '' = '';
  /** Piri's word: every place holds two more in the round after it. */
  private more = 0;
  /** Who comes in which round. */
  private list: Helper[][] = WEIGHT.map(() => []);

  /** How many came because of a promise kept: for them the snow is a little heavier in the end, though never by as much as they hold. */
  private extra = 0;

  /** `tries`: how often it has come down already; each time everybody holds a little better. */
  constructor(came: (when: string) => boolean, tries = 0) {
    this.strong = [4, 4, 4, 4].map((n) => n + tries);
    const all = HELPERS.filter((h) => came(h.when)), last = all.pop();
    this.extra = all.filter((h) => h.when).length;
    // Spread evenly, in the order of the story; Winter comes when everybody is there.
    all.forEach((h, i) => this.list[Math.floor((i * (WEIGHT.length - 1)) / all.length)].push(h));
    if (last) this.list[WEIGHT.length - 1].push(last);
  }
  get weight(): number[] { const more = Math.round((this.extra * this.round * 0.15) / (WEIGHT.length - 1)); return WEIGHT[this.round].map((n) => n + more); }
  coming(): Helper[] { return this.list[this.round]; }
  /** Those who come always are strong; everybody else helps as much as he can. */
  worth(h: Helper): number { return h.when ? 1 : 2; }
  holding(i: number): number { return this.strong[i] + this.more; }
  tie(h: Helper, i: number): void { this.tied[i].push(h.id); this.strong[i] += this.worth(h); }
  say(i: number): void { if (!this.said[i] && !this.now) { this.said[i] = true; this.now = SAYS[i]; } }
  /** By how much the snow would sink now, at each place. */
  over(): number[] {
    const w = this.weight, o = w.map((n, i) => Math.max(0, n - this.holding(i)));
    if (this.now === 'whole') return [0, 0, 0, 0];
    if (this.now === 'stand') {
      // Whoever has strength left lends it to the others.
      let spare = w.reduce((s, n, i) => s + Math.max(0, this.holding(i) - n), 0) + 3;
      return o.map((n) => { const t = Math.min(n, spare); spare -= t; return n - t; });
    }
    return o;
  }
  /** The snow presses. True when it was held to the end; false when it has come down; null while it goes on. */
  press(): boolean | null {
    const n = this.over().reduce((a, b) => a + b, 0);
    this.height = Math.min(TOP, this.height - n + (n ? 0 : 1));
    this.more = this.now === 'back' ? 2 : 0;
    if (this.height > 0 && this.now === 'arrive') this.height = Math.min(TOP, this.height + 4);
    this.now = '';
    if (this.height <= 0) { this.height = 0; return false; }
    if (this.round === WEIGHT.length - 1) return true;
    this.round++;
    return null;
  }
}
