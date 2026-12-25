// The Unfallen Snow, the last trial: who comes, and how heavy the snow is.
// The platform keeps this (docs/内容迁移说明.md); it is not in the game's files.
import type { Helper, Trials } from '../holdrules';

/** In the order of the story. Five come always; Winter himself is the last. */
const helpers: Helper[] = [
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
const weight: number[][] = [
  [3, 5, 2, 3], [5, 3, 4, 3], [3, 4, 6, 5], [6, 4, 4, 6], [4, 8, 5, 4], [7, 5, 7, 5], [5, 6, 6, 10], [8, 8, 9, 7],
];

const hold: Trials = { helpers, weight };
export default hold;
