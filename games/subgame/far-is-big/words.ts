// All texts, each language written by itself. {n} and {m} are filled in.
import type { Kind, Tool } from './rules';
import type { Lang } from './stage';

export type Line = [en: string, ja: string, zh: string];
const l = (en: string, ja: string, zh: string): Line => [en, ja, zh];
export const say = (t: Line, lang: Lang, n: string | number = '', m: string | number = ''): string => t[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2].replace(/\{n\}/g, String(n)).replace(/\{m\}/g, String(m));

export const WORDS = {
  title: l('Far Is Big', 'はなれて、どーん', '飞远了才算数'), sub: l('A shot starts as small as a grain of rice.\nStep back. Give it room to grow.', '出たばかりの弾は、米つぶサイズ。\nさあ、下がって下がって。', '子弹出膛只有米粒大，飞一步长一斤。\n想打得重，先往后退。'),
  play: l('Play', 'あそぶ', '开始'), doors: l('Doors', 'ドアをえらぶ', '选门'), goIn: l('Go in', 'はいる', '进屋'), again: l('Again', 'もう一回', '再来'), next: l('Next door', 'つぎのドア', '下一扇门'), goOn: l('Go on', 'つづける', '接着打'), pause: l('A short rest', 'ひと休み', '歇一下'), leave: l('To the doors', 'ドアにもどる', '回到走廊'),
  two: l('Bring two', 'ふたつ持っていく', '带两样'), heavy: l('Heavy round', 'おもたい二周目', '重的一遍'), light: l('First round', '一周目', '第一遍'), heavyIs: l('Everything weighs two more.', 'みんな、二つぶん重い。', '所有虫子都重了两斤。'),
  shop: l('Aunt Ma', 'マーおばさん', '麻婶'), fresh: l('Aunt Ma has something for you', 'マーおばさんが、なにか持ってる', '麻婶那儿有新东西'), have: l('Yours', '持ってる', '已有'), on: l('In use', 'つけてる', '正用着'), few: l('Not enough rice yet.', 'お米が、まだたりない。', '米还不够。'), none: l('Nothing new yet. Open a few more doors.', 'まだ、なにもないよ。先のドアを開けておいで。', '还没有新东西，再开几扇门吧。'),
  big: l('Biggest shot {n}', 'いちばん大きい弾 {n}', '最大的一颗 {n}'), most: l('Most in one shot {n}', '一発でいちばん {n}ひき', '一颗打开最多 {n} 只'), new: l('New best', '新記録', '新纪录'), shots: l('{n} shots · stamp for {m} or fewer', '{n}発・{m}発までならスタンプ', '打了 {n} 颗 · {m} 颗以内盖章'), stampAt: l('Stamp for {n} shots or fewer', '{n}発までならスタンプ', '{n} 颗以内盖章'),
  won: l('Clean floor.', 'かたづいた。', '收拾干净了。'), lost: l('They got you.', 'やられた。', '被挤倒了。'), still: l('The door’s still open.', 'ドアはあいてるよ。', '门还开着。'), extra: l('One more heart for the next try.', 'つぎは、ハートがひとつ多い。', '下一回多给一颗心。'), left: l('{n} left', 'のこり{n}', '还剩 {n} 只'),
  end: l('Twenty bowls', 'どんぶり、二十杯', '二十只碗'), after: l('The heavy round is open.', '「おもたい二周目」があいた。', '“重的一遍”开了。'),
  // Hints, each at the moment it is needed.
  walk: l('Walk with the left thumb. Drag on the right, let go: shot.', '左の親指で歩く。右をひっぱって、はなすと発射。', '左手拖着走。右手拖出方向，松手就打。'), walkKeys: l('WASD to walk, mouse to aim, click to shoot.', 'WASDで歩く。マウスでねらって、クリック。', 'WASD 走，鼠标瞄准，点一下就打。'), walkPad: l('Left stick walks, right stick aims, A shoots.', '左スティックで歩く。右でねらって、Aで発射。', '左摇杆走，右摇杆瞄，A 键打。'),
  close: l('Too close. Take a few steps back.', '近すぎ。すこし下がって。', '太近了，退几步。'), back: l('Press again to call it back.', 'もう一度押すと、弾がもどる。', '再点一下，收回来。'), glass: l('It only minds shots that hit a wall first.', '壁に当てた弾しか、きかないみたい。', '它只怕先碰过墙的。'), oil: l('Oily one. Bounced shots slide right off.', '油の虫。はね返った弾は、すべっちゃう。', '油皮的，弹过墙的打上去会滑掉。'),
  gourd: l('{n}. That needs the long way round.', '{n}。いちばん遠まわりで。', '{n} 斤，得绕最远的路。'), twin: l('Two of them in there.', 'なかに、ふたりいる。', '里头还有两只。'), wall: l('A wall is a longer way. It keeps growing.', '壁に当てれば、もっと飛べる。大きくなるよ。', '先打墙，路就长了，一路还在长。'),
} satisfies Record<string, Line>;
export type Word = keyof typeof WORDS;

export const ROOM_NAMES: Line[] = [
  l('Opening up', 'ドアをあける', '开门'), l('Beans', '豆', '豆子'), l('Potatoes', 'じゃがいも', '土豆'), l('One post', '柱が一本', '一根柱子'), l('Glass ones', '鏡の虫', '镜子虫'), l('Two posts', '柱が二本', '两根柱子'), l('Quick feet', '急ぎ足', '急脚'), l('One is two', 'ひとつで、ふたつ', '一开二'), l('The gap', 'すきま', '一道缝'), l('Four posts', '柱が四本', '四根柱子'),
  l('The pumpkin', 'かぼちゃ', '大南瓜'), l('Slow, then double', 'おそいのと、わかれるの', '慢的和分家的'), l('Two boards', '横の板', '横墙'), l('Hall of mirrors', '鏡の間', '镜子房'), l('Two pumpkins', 'かぼちゃ、ふたつ', '两个南瓜'), l('Nothing but feet', '足、足、足', '满屋急脚'), l('Everyone splits', 'みんな、わかれる', '分家大会'), l('Pumpkin in the door', '戸口のかぼちゃ', '南瓜堵门'), l('All at once', 'いっぺんに', '三样一起'), l('The last room', 'さいごの部屋', '最后一间'),
];
export const KIND_NAMES: Record<Kind, Line> = { rice: l('Rice', '米つぶ', '米粒'), bean: l('Bean', '豆', '豆子'), dash: l('Quick-feet', '急ぎ足', '急脚'), spud: l('Potato', 'じゃがいも', '土豆'), glass: l('Glass one', '鏡の虫', '镜子虫'), oil: l('Oily one', '油の虫', '油皮虫'), twin: l('Peanut', '落花生', '一开二'), gourd: l('Pumpkin', 'かぼちゃ', '大南瓜') };
export const TOOL_WORDS: Record<Tool, { name: Line; text: Line }> = {
  big: { name: l('One size up', 'ひとまわり大', '大一号'), text: l('A shot leaves as if it had flown two steps.', '弾が、二歩ぶん育って出てくる。', '子弹一出膛就算飞过两步。') }, shoes: { name: l('Running shoes', '走るくつ', '跑鞋'), text: l('You walk faster, and have one more heart.', '足がはやくなり、ハートがひとつふえる。', '走得更快，还多一颗心。') },
  bounce: { name: l('One more wall', 'もう一枚の壁', '多弹一次'), text: l('A shot may touch two walls.', '壁に、二回まで当てられる。', '子弹能弹两次墙。') }, fast: { name: l('In a hurry', 'いそぎの弾', '快一些'), text: l('Shots fly a good deal faster.', '弾が、ぐっとはやく飛ぶ。', '子弹飞得快多了。') },
};
export const TAIL_WORDS: Record<string, Line> = { wheat: l('Wheat', '麦の穂', '麦穗'), paper: l('Paper strips', '紙きれ', '纸条'), bubble: l('Bubbles', 'あぶく', '泡泡'), wool: l('Wool', '毛糸', '毛线'), rail: l('Railway', '線路', '铁轨'), bone: l('Fishbone', '魚の骨', '鱼骨') };
/** Yon, who measures everything, and Aunt Ma outside the door. */
export const YON: Line[] = [
  l('Six steps. Not enough. Seven.', '六歩。たりない。七歩。', '六步，不够。七步。'), l('I’m not running away. I’m making room.', '逃げてるんじゃない。場所をあけてるだけ。', '我没逃，我在腾地方。'), l('That one was a pot. I’m sure it was a pot.', 'いまの、鍋だった。ぜったい鍋。', '刚才那颗有锅那么大，真的。'),
  l('The room is sixteen steps. I walked it twice.', 'この部屋は十六歩。二回はかった。', '这屋子十六步，我量过两遍。'), l('A wall is just a road that turns.', '壁って、曲がり角みたいなものだ。', '墙嘛，就是路拐了个弯。'), l('Nobody waits for a shot. I do.', '弾を待つ人って、いないよね。ぼくは待つ。', '没人肯等一颗子弹，我肯。'),
];
export const MA: Line[] = [
  l('Mind the floor. The rest you can break.', '床だけは大事にして。あとは好きにしな。', '地板别弄坏，别的随你。'), l('Popcorn again. Well, I’ll fetch a bowl.', 'またポップコーンかい。どれ、どんぶりを取ってこよう。', '又是爆米花。行，我去拿碗。'), l('You went in at that thing from a hand’s width away. Why?', 'なんで目の前で撃つのさ。', '你干吗贴着它打？'),
  l('In my day we used a broom.', 'わたしのころは、ほうきだったよ。', '我那会儿，用扫帚就行。'), l('Take your time in there. I’ve got salt.', 'ゆっくりおやり。塩はあるから。', '慢慢来，盐我带着呢。'), l('That hat was my husband’s. It never fitted him either.', 'その帽子は亭主のでね。あの人にも大きかった。', '那顶草帽是我老伴的，他戴也大。'),
];
export const ENDING: { who: 'ma' | 'yon'; line: Line }[] = [
  { who: 'ma', line: l('Twenty rooms, twenty bowls. I’ve run out of bowls.', '二十部屋で、二十杯。もう、どんぶりがないよ。', '二十间屋，二十碗。我家没碗了。') }, { who: 'yon', line: l('Open your mouth. No, stay there. I’ll go back a bit.', '口あけて。だめ、そこにいて。ぼくが下がるから。', '张嘴。别动，我往后退几步。') },
  { who: 'ma', line: l('There. That was far enough.', 'うん。これだけ離れりゃ、じゅうぶんだ。', '这回够远了。') },
];
