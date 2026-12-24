// Everything that is said in Aim Below, in three languages, each written for itself.
export interface Line { en: string; ja: string; zh: string }
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });

export const WORDS = {
  title: l('Aim Below', 'ずらして狙え', '往下瞄一点'),
  sub: l('The lamps on the lake floor are never where you see them.', '水の底の灯りは、見えている場所にはない。', '湖底的灯，不在你看见的地方。'),
  start: l('Set out', '舟を出す', '开船'), on: l('Go on', 'つづきへ', '接着走'), lakes: l('The lakes', '湖の地図', '湖图'), river: l('Drift down the river', '川をくだる', '顺着河漂'),
  throwHelpTouch: l('Drag the boat to drift. Press in the water, aim, let go to throw.', '舟を引くと、前へ進む。水の中を押さえて狙い、はなすと投げる。', '拖船头，船往前漂。在水里按住瞄准，松手就掷。'),
  throwHelpKeys: l('Drag the boat to drift. Aim with the mouse, click to throw.', '舟を引くと、前へ進む。マウスで狙い、クリックで投げる。', '拖船，船往前漂。鼠标瞄准，点一下掷。'),
  throwHelpPad: l('Left stick drifts, right stick aims, A throws.', '左スティックで進み、右で狙い、Aで投げる。', '左摇杆漂船，右摇杆瞄准，A 键掷。'),
  over: l('It went over the top. Try lower.', '上を通りすぎた。もう少し下。', '从顶上过去了，低一点。'),
  under: l('It went underneath. Try higher.', '下をくぐった。もう少し上。', '从底下过去了，高一点。'),
  wide: l('Nothing there. Look where it ended.', '何もない。竿の先を見て。', '那里没有灯。看看竿子停在哪儿。'),
  stone: l('It hit the stone.', '石に当たった。', '碰到石头了。'),
  ice: l('No way in here. Throw from the side.', 'ここは入らない。よこから。', '这里下不去，从旁边掷。'),
  two: l('Two lamps, one pole. Look for the line.', '灯りふたつに、竿は一本。線をさがして。', '两盏灯，一根竿，找那条线。'),
  forward: l('Boats go one way. So do I.', '舟は前にしか行かん。わしもだ。', '船只往前走，我也是。'),
  allLit: l('All lit. {n} poles.', 'ぜんぶ灯った。竿は{n}本。', '全亮了，用了 {n} 根。'), oneLit: l('All lit. One pole!', 'ぜんぶ灯った。竿は一本。', '全亮了，只用一根。'),
  none: l('Out of poles. The lamps will wait.', '竿がなくなった。灯りは待ってるよ。', '竿子没了。灯不急。'),
  gift: l('One more pole next time.', '次は竿を一本多く。', '下回多给你一根竿。'),
  best: l('Nobody could do it with fewer.', 'これより少ない竿では、だれにもできない。', '再少一根，谁也做不到。'),
  least: l('It can be done with {n}.', '{n}本でもできる。', '最少 {n} 根就够。'),
  next: l('Next lake', '次の湖', '下一片湖'), again: l('This lake again', 'この湖をもう一度', '这片湖重来'), drain: l('Drain the lake', '水をぬいて見る', '抽干看看'), map: l('The lakes', '湖の地図', '湖图'), resume: l('Back to the boat', '舟にもどる', '回到船上'), paused: l('A rest', 'ひと休み', '歇一会儿'),
  drained: l('The bright lamp is the real one. The grey one is what your eyes told you.', '明るいほうが、ほんとの灯り。灰色は、目に見えていた灯り。', '亮的是真的灯，灰的是眼睛看见的。'), drainedMove: l('Move the boat and watch the grey ones.', '舟を動かすと、灰色だけが浮き沈みする。', '动一动船，看灰的那些怎么跟着浮沉。'), done: l('Enough', 'もういい', '看够了'),
  lamps: l('Lamps', '灯り', '灯'), poles: l('Poles', '竿', '竿'), take: l('Take one along', 'ひとつ持っていく', '带一样'), sail: l('Set out', '舟を出す', '开船'),
  shut: l('After lake {n}', '{n}番目の湖のあとで', '过了第 {n} 片湖再来'), costs: l('{n} drops of oil', '油 {n}滴', '{n} 滴灯油'), poor: l('Not enough oil yet. Every lamp gives a drop.', '油が足りない。灯りひとつで一滴。', '灯油不够。点亮一盏得一滴。'),
  flags: l('Flags for the boat', '舟の旗', '船旗'), flagsShut: l('Flags after lake 12', '旗は12番目の湖のあとで', '过了第 12 片湖有旗子'),
  end1: l('The lakes run into one river now.', '湖はみんな、一本の川になった。', '湖都连成了一条河。'),
  end2: l('Grandpa looked into the water for a long time.', 'じいちゃんは、長いこと水の中を見ていた。', '外公往水里看了很久。'),
  end3: l('“So that is how deep it was. Fifty years I have rowed over it.”', '「そんなに深かったのか。五十年、その上をこいでおった」', '“原来那么深啊。我划了五十年。”'),
  home: l('Home', 'うちへ', '回家'), faster: l('Hold to row', '押しているあいだ、こぐ', '按住就划快一点'),
};
export type Word = keyof typeof WORDS;

export const WATER_NAMES: Record<string, Line> = { clear: l('Clear water', 'まみず', '清水'), sugar: l('Sugar water', '砂糖水', '糖水'), moon: l('Moonwater', '月あかりの水', '月光水'), hollow: l('Hollow water', 'うつろの水', '空心水') };
export const WATER_LIES: Record<string, Line> = { clear: l('looks shallower than it is', 'ほんとより浅く見える', '看着比真的浅'), sugar: l('looks much shallower', 'ずっと浅く見える', '看着浅得多'), moon: l('lies more than any other', 'いちばん大きくだます', '骗得最厉害'), hollow: l('looks deeper than it is', 'ほんとより深く見える', '看着比真的深') };
/** What Grandpa says when a kind of water comes for the first time. */
export const WATER_FIRST: Record<string, Line> = {
  clear: l('When I was a boy I threw at the fish too. The fish were very happy.', 'わしも子どものころ、見えた魚に投げてな。魚は大よろこびだった。', '我小时候也照着鱼掷，鱼高兴得很。'),
  sugar: l('Sugar water. Lower still. Don’t drink it.', '砂糖水だ。もっと下だぞ。飲むなよ。', '糖水，还要再低。别喝。'),
  moon: l('The moon got into this one. Forget what you learned.', '月が入りこんどる。おぼえた分は忘れろ。', '月亮掉进来了。前头学的先忘掉。'),
  hollow: l('This water lies the other way.', 'この水は、逆にうそをつく。', '这水反过来骗人。'),
};
/** What Liao says when she misses, and when a lamp burns. */
export const MISSED: Line[] = [l('I hit exactly where it wasn’t.', '灯りのない所に、ぴったり当たった。', '我正好打中它不在的地方。'), l('Fine. Lie to me. But lie the same way twice.', 'うそをついてもいいよ。でも、二度とも同じうそでね。', '骗我可以，两次得骗得一样。'), l('The pole looks broken. It isn’t.', '竿が折れて見える。折れてないのに。', '竿子看着折了，其实没折。')];
export const HIT: Line[] = [l('There. Now I can see how deep it really is.', 'ほら。ほんとはこんなに深かったんだ。', '亮了。原来这么深。'), l('Somebody opened a window.', 'だれか、窓をあけた。', '有人推开窗了。'), l('So you were down there.', 'そこにいたのか。', '原来你在那儿。')];
export const TWICE: Line = l('Two at once!', '一本で、ふたつ！', '一竿两盏！'), THRICE: Line = l('Three at once!', '一本で、みっつ！', '一竿三盏！');

export const TOOL_NAMES: Record<string, Line> = { lead: l('Lead line', 'なまりの糸', '铅线'), spare: l('One more pole', 'もう一本', '多一根'), flame: l('Big flame', '大きな火', '大火头') };
export const TOOL_TEXTS: Record<string, Line> = {
  lead: l('Shows where the deepest lamp really is.', 'いちばん深い灯りの、ほんとの場所がわかる。', '最深那盏灯，一开始就画出真的位置。'),
  spare: l('One pole more in every lake.', 'どの湖でも、竿が一本多い。', '每片湖多带一根竿。'),
  flame: l('Lights a lamp from a little farther off.', '少しはなれていても、灯りがつく。', '离灯远一点也能点亮。'),
};
export const say = (line: Line, lang: 'en' | 'ja' | 'zh', n: string | number = ''): string => line[lang].replace('{n}', String(n));
