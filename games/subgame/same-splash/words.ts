// All words of One Splash, each language written by itself.
import type { Ctx } from '../../../engine/api/core';
export type Lang = 'en' | 'ja' | 'zh'; export type Words = Record<Lang, string>;
const w = (en: string, ja: string, zh: string): Words => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l.startsWith('zh') ? 'zh' : l.startsWith('ja') ? 'ja' : 'en'; };
export const say = (x: Words, l: Lang, a?: string | number, b?: string | number): string => x[l].replace('#1', String(a)).replace('#2', String(b));

export const TITLE = w('One Splash', 'ふたりでひとしぶき', '一朵水花');
export const NAME = [w('Mimi', 'みつ', '小满子'), w('Ashore', 'きし', '阿岸')], COACH = w('Coach Low', 'ロウ先生', '娄老师');
/** Sixteen meets: the name, and who says what after getting through. */
export const MEET: { name: Words; who: 0 | 1 | 2; end: Words }[] = [
  { name: w('The town pool', '町のプール', '社区泳池'), who: 0, end: w('We only made one splash!', 'しぶき、ひとつだった！', '就一朵！水花就一朵！') },
  { name: w('Summer class', '夏の教室', '暑期班'), who: 1, end: w('Long legs. Long story.', '足が長いと、話も長くなる。', '腿长，说来话长。') },
  { name: w('School team trials', '学校代表えらび', '校队选拔'), who: 2, end: w('You two. Same time tomorrow.', 'そこのふたり。あしたも同じ時間。', '你们俩，明天老时间。') },
  { name: w('Between the schools', '学校対抗', '校际赛'), who: 0, end: w('I was straight! And so was he, for once!', 'わたしはまっすぐ！ あっちも、めずらしく！', '我直了！他也直了，难得！') },
  { name: w('City juniors', '市のジュニア大会', '市少年赛'), who: 1, end: w('I opened when I heard you open.', 'きみがひらく音がしたから、ひらいた。', '听见你打开，我才打开的。') },
  { name: w('City open', '市民オープン', '市公开赛'), who: 2, end: w('Toes were nearly pointed. Nearly.', 'つま先、もう少しだった。もう少し。', '脚尖差一点点就绷直了。差一点。') },
  { name: w('Province heats', '県予選', '省预赛'), who: 0, end: w('Two dives and done! What do we do with the afternoon?', '二本で終わり！ 午後、どうする？', '跳两次就完了！下午干嘛去？') },
  { name: w('Province final', '県決勝', '省决赛'), who: 1, end: w('Don\'t wait for me. Wait with me.', '待たなくていい。いっしょに待とう。', '别等我，咱俩一块儿等。') },
  { name: w('The regionals', '地方大会', '大区赛'), who: 2, end: w('One sound. My voice is gone, but I heard one sound.', '音、ひとつ。声はかれたけど、耳は聞いた。', '就一声。我嗓子没了，耳朵还在。') },
  { name: w('Open-air pool in the rain', '雨の屋外プール', '雨天的露天池'), who: 0, end: w('Wet before we even jumped. That\'s cheating.', '飛ぶまえから、びしょぬれ。ずるい。', '还没跳就湿透了，这算作弊。') },
  { name: w('National heats', '全国予選', '全国预赛'), who: 1, end: w('It is quieter up there than people think.', '上は、みんなが思うより静かだよ。', '上头比你们想的安静。') },
  { name: w('National semi-final', '全国準決勝', '全国半决赛'), who: 2, end: w('Pick the dive you can land, not the one you can brag about. You did.', '自慢できる技じゃなく、決まる技。それでいい。', '挑跳得直的，别挑说出来好听的。你们挑对了。') },
  { name: w('National final', '全国決勝', '全国决赛'), who: 0, end: w('Three and a half. Easy. ...Was it?', '三回転半。楽勝。……だったよね？', '三周半，简单。……是吧？') },
  { name: w('Seaside invitation', '海辺の招待試合', '海边邀请赛'), who: 1, end: w('Salt water. You float up faster. I timed it.', '海の水は、早く浮く。はかってみた。', '海水浮得快一点，我数过。') },
  { name: w('World cup', 'ワールドカップ', '世界杯'), who: 2, end: w('I shouted "toes" in front of the whole world. No regrets.', '世界のまえで「つま先！」と叫んだ。くいはない。', '当着全世界喊了一声脚尖，不后悔。') },
  { name: w('The last dive', '最後の一本', '最后一跳'), who: 0, end: w('Listen. ...That was one. That was really one.', '聞いて。……ひとつだった。ほんとに、ひとつ。', '你听。……是一声，真的是一声。') },
];
export const RULE = { sum: w('Three dives', '三本の合計', '三跳相加'), must: w('First dive: 3 m, 2½ turns', '一本目は三メートル二回転半', '第一跳必须是三米两周半'), two: w('Only two dives', '二本だけ', '只跳两次'), double: w('The third counts twice', '三本目は二倍', '第三跳算双份'), lot: w('The first is drawn by lot', '一本目はくじ引き', '第一跳抽签') };
/** The same rules, short enough for the list of pools. */
export const SHORT = { ...RULE, must: w('First one is set', '一本目は指定', '第一跳指定'), double: w('Third ×2', '三本目は二倍', '第三跳算双份'), lot: w('One by lot', '一本はくじ', '第一跳抽签') };
export const LOST = [w('Again. From the top. Literally.', 'もう一回。上から。文字どおり、上から。', '再来，从头来。上头。'), w('Toes! Toes! TOES!', 'つま先！ つま先！ つまさきッ！', '脚尖！脚尖！脚——尖！'), w('Water is only hard if you ask it to be.', '水がかたいのは、かたく入った時だけ。', '水不硬，是你们硬要它硬。')];
export const T = {
  under: w('Two divers, two speeds, one sound.', 'ふたり、ちがう速さ、音はひとつ。', '两个人，两样快，只响一声。'), begin: w('Up the ladder', '台にのぼる', '上台'), pools: w('Pools', 'プール', '泳池'), help: w('How to dive', '飛びかた', '怎么跳'), close: w('Close', '閉じる', '关上'), practice: w('Practice', '練習', '练习台'), own: w('Your own three', 'じぶんの三本', '自己编三跳'), caps: w('Caps', '帽子', '泳帽'),
  l0: w('Mimi first. Hold: she tucks and spins fast', 'まず、みつ。おすと、かかえて速くまわる', '先是小满子。按住就抱紧，转得快'), l0stop: w('Now let go! She opens and turns slowly', 'はなして！ のびて、ゆっくりまわる', '松开！她打开，转得慢'), l1: w('Once more. The needle shows how she would enter if you let go now', 'もう一回。いまはなすと、どう入るかを針が見せる', '再来。针指着：现在松开，会怎么入水'), l2: w('Both together. Left thumb, right thumb. The tall one needs longer', 'ふたりいっしょ。左の指と右の指。高いほうは、もう少し長く', '两个一起，左手一个，右手一个。高的那位要多抱一会儿'), l0k: w('Mimi first. Hold F: she tucks and spins fast', 'まず、みつ。Fをおすと、かかえて速くまわる', '先是小满子。按住 F 就抱紧，转得快'), l2k: w('Both together: F and J. The tall one needs longer', 'ふたりいっしょ、FとJ。高いほうは、もう少し長く', '两个一起，F 和 J。高的那位要多抱一会儿'),
  m: w('#1 m', '#1 m', '#1 米'), turns: w('#1½ turns', '#1回転半', '#1周半'), line: w('To get through: #1', '通過ライン #1', '晋级线 #1'), start: w('Climb', 'のぼる', '开始'), avg: w('avg #1', '平均#1', '平均 #1'), none: w('new', 'まだ', '还没跳'), drawn: w('By lot', 'くじ', '抽签'), dive: w('Dive #1', '#1本目', '第 #1 跳'), pick: w('Tap a place above, then a dive', '上の枠、それから技をタップ', '先点上面的位置，再点动作'), pickOne: w('Which dive?', 'どの技？', '练哪个动作？'), openIt: w('Open', 'ひらく', '打开'), stamps: w('Three straight dives open the next square', 'まっすぐ三回で、となりの枠がひらく', '一个动作跳直三次，旁边一格就开'),
  opened: w('New dive: #1', '新しい技：#1', '学会了：#1'), canOpen: w('A new square can be opened', '新しい枠をひらける', '可以开一格新动作了'), short: w('#1 more to go', 'あと #1点', '还差 #1 分'), safe: w('Already through', 'もう通過', '已经够了'), swap: w('Change the last dive', '最後の技をかえる', '换最后一跳'), together: w('Together', 'そろい', '合拍'), hard: w('× #1', '× #1', '× #1'), straight: w('Straight!', 'まっすぐ！', '直！'), medal: w('A bronze medal, and a new cap', '銅メダル。新しい帽子も', '一枚铜牌，还有一顶新泳帽'),
  early: w('#1 let go #2 s early', '#1、#2秒はやい', '#1早松了 #2 秒'), late: w('#1 let go #2 s late', '#1、#2秒おそい', '#1晚松了 #2 秒'), good: w('One splash!', 'しぶき、ひとつ！', '一朵水花！'), apart: w('Two splashes', 'しぶき、ふたつ', '两朵水花'), belly: w('Ouch', 'いたっ', '哎哟'),
  pass: w('Through to the next pool', 'つぎのプールへ', '去下一个泳池'), fail: w('That one stung', 'おなか、いたい', '肚皮好疼'), again: w('Dry off, climb up', 'ふいて、またのぼる', '擦干，再上去'), next: w('Next meet', 'つぎの大会', '下一场'), redo: w('Once more', 'もう一度', '再跳一次'), done: w('Done', 'おわり', '好了'), title: w('To the start page', 'はじめの画面へ', '回标题'), near: w('#1 straight #2 more time(s), and the next square opens', '#1をあと#2回まっすぐで、となりがひらく', '#1再直 #2 次，旁边一格就开了'), all: w('You did it, all sixteen. Now make up your own three', '十六、ぜんぶ飛んだ。つぎは、じぶんの三本を', '十六场都跳完了，可以自己编三跳了'),
  paused: w('On the edge of the pool', 'プールサイド', '池边歇会儿'), resume: w('Back up', 'つづける', '接着跳'), leave: w('Leave this meet', 'この大会をやめる', '不跳这场了'), skip: w('Skip the lesson', '練習をとばす', '跳过教学'),
  flip: w('Mimi stands: #1', 'みつの場所：#1', '小满子站：#1'), left: w('left', '左', '左边'), right: w('right', '右', '右边'), turnsMode: w('One finger: #1', '指一本で：#1', '一根手指：#1'), on: w('on', 'オン', '开'), off: w('off', 'オフ', '关'), second: w('Now #1, along with the first', 'つぎは#1。さっきのふたりめに合わせて', '现在是#1，跟上刚才那位'),
  how: w('Both divers must turn as many times as the dive says and enter the water straight. Held they spin fast, open they turn slowly. Mimi is quicker, so Ashore has to stay tucked a little longer. Let go too early and they fall flat, too late and they go over. A short second hold can still mend it.', '技の回数だけまわって、まっすぐ水に入ります。おせば速く、はなせばゆっくり。みつは速いので、きしは少し長くかかえます。早くはなすと足りず、おそいと行きすぎ。入るまえに、もう一度ちょっとおして直せます。', '两个人都要转够周数，笔直入水。按住转得快，松开转得慢。小满子转得快，阿岸要多抱一会儿。松早了会趴着，松晚了会仰着。入水以前还能再点一小下补救。'),
  how2: w('Three marks: the short one, the tall one, both together. Their mean, times the difficulty.', '点は三つ：低いほう、高いほう、ふたりのそろい。その平均に、むずかしさをかけます。', '打三份分：矮的、高的、合不合拍。平均以后乘上难度。'), touch: w('Left half: left diver · Right half: right diver. Two people can take one each', '左半分で左の人、右半分で右の人。ふたりで分けてもいい', '左半屏管左边，右半屏管右边。两个人可以一人管一位'), keys: w('F: left diver · J: right diver · Esc: pause', 'F：左の人・J：右の人・Esc：ひと休み', 'F 管左边 · J 管右边 · Esc 停'), pad: w('Left on the stick or X: left diver · A: right diver. Or one gamepad each', '左の人：スティック左かX・右の人：A。ふたりで一台ずつでも', '左边：摇杆往左或 X · 右边：A。也可以一人一个手柄'),
  capWhat: w('Every bronze medal brings a cap. For a medal the mean of the three marks must reach 9.', '銅メダル一枚で、帽子がひとつ。三つの点の平均が9以上で、メダル。', '一枚铜牌一顶泳帽。三份分平均到 9，就有铜牌。'), poolWhat: w('Pool for practice and your own three', '練習と「じぶんの三本」のプール', '练习和自己编三跳用的泳池'),
  height: w('Board', '高さ', '高度'), many: w('Turns', '回転', '周数'), way: w('Way', '向き', '方向'), front: w('forward', '前', '向前'), back: w('backward', '後ろ', '向后'), code: w('Your three as a word: #1', 'この三本のあいことば：#1', '这三跳的暗号：#1'), enter: w('A friend\'s word', '友だちのあいことば', '朋友的暗号'), take: w('Take it', '使う', '照着跳'), wrong: w('No such word', 'そのことばは、ちがうみたい', '没有这个暗号'), total: w('#1 points', '#1点', '#1 分'), best: w('Best #1', 'いちばん #1', '最好 #1'),
};
