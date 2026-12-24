// One Longer, One Shorter: every word, in three languages, each written for itself.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const w = (en: string, ja: string, zh: string): Line => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; };
export const say = (l: Line, lang: Lang, ...values: (string | number)[]): string => values.reduce<string>((a, v, i) => a.replace('#' + (i + 1), String(v)), l[lang]);

/** The title in two lines: the letters of the first grow, those of the second shrink. */
export const TITLE: Record<Lang, [string, string]> = { en: ['One Longer,', 'One Shorter'], ja: ['一歩のばして、', '一歩ちぢめて'], zh: ['大一步，', '小一步'] };
export const T = {
  under: w("You can't jump far unless you've been getting there.", '大きく跳ぶには、そこまでの歩幅がいる。', '想迈大步，得一步一步大起来。'),
  go: w('Step off', 'ふみ出す', '下脚'), rivers: w('Rivers', '川', '河'), today: w('River of the day', 'きょうの川', '今日的河'), help: w('How it goes', 'あそびかた', '怎么走'), yes: w('Got it', 'わかった', '知道了'), close: w('Close', 'とじる', '关上'), title: w('Title', 'タイトル', '标题'),
  rule: w('Same, one longer, or one shorter', 'おなじか、ひとつ長く、ひとつ短く', '一样长，或长一格，或短一格'),
  up: w('Swipe up: one longer', '上にはらう。ひとつ長く', '往上划：长一格'), down: w('Swipe down: one shorter', '下にはらう。ひとつ短く', '往下划：短一格'), upKey: w('Up: one longer', '↑ ひとつ長く', '按 ↑：长一格'), downKey: w('Down: one shorter', '↓ ひとつ短く', '按 ↓：短一格'), same: w('Do nothing: the same again', 'なにもしなければ、おなじ歩幅', '不动：还是这么长'), done: w("That's all there is to it.", 'それだけ。あとは川が教えてくれる。', '就这么一条规矩，剩下的河会教你。'),
  lily: w('Lily pads only hold small steps, three or less', '蓮の葉は、三つまでの小さな一歩だけ', '荷叶只托得住小步，三格以内'), moss: w('Mossy: the next step stays the same', 'こけの石。つぎも同じ歩幅で', '青苔滑，下一步还得这么长'), most: w('Steps may grow to #1 now', '歩幅は、#1まで伸ばせる', '最大能迈到 #1 格了'),
  across: w('Across!', 'わたれた！', '过来了！'), wet: w('Wet to the knees', 'ひざまで、ずぶぬれ', '湿到膝盖了'),
  back1: w('That very step: #1 instead of #2.', 'いまの一歩。#2でなく、#1だった。', '就错在这一步：该迈 #1 格，迈了 #2 格。'), back: w('It was over #3 steps ago: #1 there, not #2.', '#3歩まえに決まっていた。そこは #2でなく、#1。', '#3 步以前就定了：那里该迈 #1 格，你迈了 #2 格。'),
  sink: w('Too long a step for a lily pad', '蓮の葉には、大きすぎた', '这一步太大，荷叶托不住'), on: w('Get up', '立ちあがる', '爬起来'), see: w('Go on', 'つぎへ', '接着'), put: w('Set a stone here', 'ここに石を置く', '在这儿垫一块'), noUse: w('A stone here would lead nowhere', 'ここに置いても、その先がない', '垫在这儿，再往前也没路'),
  river: w('River #1', '#1本目', '第 #1 条'), again: w('Again', 'もう一度', '再来'), next: w('Next river', 'つぎの川', '下一条'), steps: w('#1 steps', '#1歩', '#1 步'), least: w('shortest #1', '最短 #1歩', '最少 #1 步'), dry: w('Dry feet', '足、ぬれず', '干脚'), short: w('The shortest way', 'いちばん短い道', '最少的步数'), dryHow: w('No fall, no stone of your own', '一度も落ちず、自分の石もなしで', '一次不掉，也没有自己垫的石头'),
  out: w('Take my stones out  +#1', '自分の石をひろう  +#1', '把垫的石头捡回来  +#1'), got: w('+1 pebble for the walk', '歩いたので、小石 +1', '走了一趟，小石子 +1'),
  paused: w('A breather', 'ひと息', '喘口气'), resume: w('Go on', 'つづける', '接着走'), redo: w('From the start', 'はじめから', '从头走'), two: w('Two buttons', '二つのボタン', '用两个按钮'),
  left: w('#1 walks left, #2 stones', 'あと #1回、石は #2つ', '还能走 #1 趟，石头 #2 块'), none: w('That was the last walk. Tomorrow there is another river.', 'きょうはここまで。あしたは、べつの川。', '今天的趟数走完了，明天换一条河。'), had: w('across in #1 steps', '#1歩でわたった', '#1 步过去的'), days: w('The last days', 'この一週間', '前几天的'), locked: w('Opens after river 6', '六本目のあとで', '走过第 6 条就有'), end: w('Twenty-four rivers, both shoes on.', '二十四本、くつは両方ある。', '二十四条河，两只鞋都还在。'),
  touch: w('Swipe up or down while he is in the air. Tapping a ring works too.', '宙にいるあいだに、上か下へはらう。輪を直接タップしてもいい。', '人在空中时往上划、往下划。直接点落点的圈也行。'), keys: w('Up and down arrows while he is in the air. Clicking a ring works too.', '宙にいるあいだに ↑ か ↓。輪をクリックしてもいい。', '人在空中时按 ↑ 或 ↓。直接点落点的圈也行。'), pad: w('Stick up or down, or RB and LB, while he is in the air.', '宙にいるあいだに、スティックの上下か、RB と LB。', '人在空中时推摇杆上下，或按 RB、LB。'),
  banks: w('Two sandbanks: from there you go on. The third fall ends the walk.', '砂州が二つ。落ちてもそこから。三度めで、おしまい。', '每条河两处沙洲，掉了从那儿接着走，第三次掉就得重来。'), pay: w('Every walk brings a pebble. Two make a stone where you fell.', '一回歩くと小石ひとつ。二つで、落ちた場所に石を置ける。', '走一趟得一颗小石子，两颗能在掉下去的地方垫一块石头。'),
};
export const RIVER: Line[] = [
  w('Doorstep Brook', '門まえの小川', '门前溪'), w('Washing Place', '菜あらい場', '洗菜渡'), w('Duck Bend', 'あひる曲がり', '鸭子湾'), w('Below the Mill', '水車の下', '水车下'), w('Old Piers', '古い橋げた', '旧桥墩'), w('Willow Shade', 'やなぎの影', '柳影'),
  w('Lotus Mouth', '蓮池の口', '荷塘口'), w('Little Pads', '小さな蓮', '小荷'), w('Frog Talk', 'かえるの声', '蛙声'), w('Water Chestnuts', 'ひしの実', '菱角荡'), w("Boatman's", '船頭のうち', '船家'), w('Deep in Lotus', '蓮の奥', '藕花深处'),
  w('Greenstone', '青石の瀬', '青石滩'), w('Shady Side', '日かげ', '背阴'), w('Moss Point', 'こけの岩', '苔矶'), w('Upstream', '上流', '上游'), w('Hurry Water', '早瀬', '急水'), w('Heron Bar', 'さぎの州', '鹭洲'),
  w('After Rain', '雨あがり', '雨后'), w('The Fork', '二またの川', '双汊'), w('Lamps at Night', 'いさり火', '渔火'), w('Big Crossing', '大わたし', '大渡'), w('Nameless', '名もない瀬', '无名滩'), w('The Mouth', '海のとば口', '入海口'),
];
/** Grandmother Seven has seen everything and has a word for everything. */
export const PO: Line[] = [
  w('You decided to fall three steps ago.', '落ちるのは、三歩前に決まってたよ。', '三步以前你就注定要掉了。'), w('Small feet for lily pads, dear.', '蓮の葉は、そうっとね。', '踩荷叶要小步，乖。'), w("The bridge? They'll build it. Someday.", '橋？ そのうちできるさ。', '桥啊，总有一天会修的。'),
  w('Look at the far stone. The near one looks after itself.', '遠い石をごらん。近い石は、勝手に来るから。', '看远的那块，近的自己会来。'), w('My washing was clean, too.', 'せっかく、すすいだのに。', '我这衣服刚漂干净的。'), w('School starts at eight. The river does not know that.', '学校は八時。川は、知ったこっちゃない。', '八点上学，河可不管。'), w('Big steps are for people who can stop.', '大または、止まれる人のもの。', '收得住的人，才迈大步。'),
];
export const DU: Line[] = [
  w('Three, four, five... uh-oh.', 'さん、し、ご……あ。', '三，四，五……坏了。'), w("It's fine. The books float.", '平気。教科書、うくし。', '没事，课本会浮。'), w('I put that stone there!', 'あの石、ぼくが置いたんだ。', '那块石头是我垫的！'), w('Four, four, four, four. Hear that?', 'し、し、し、し。きこえた？', '四、四、四、四，听见没有？'), w("I'm not late. I'm early for tomorrow.", 'ちこくじゃない。あしたには早い。', '没迟到，明天的还早呢。'), w('Both shoes. Look.', 'くつ、両方ある。ほら。', '两只鞋都在，你看。'),
];
