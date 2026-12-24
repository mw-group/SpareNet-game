// Every word of the game in English, Japanese and Chinese.
import type { Ctx } from '../../../engine/api/core';
import type { Gear, Kind } from './rules';

export type Lang = 'en' | 'ja' | 'zh';
export type Words = Record<Lang, string>;
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }
const w = (en: string, ja: string, zh: string): Words => ({ en, ja, zh });

export const TEXT = {
  title: w('One Lap Later', '撃ったら一周', '子弹绕一圈'),
  tagline: w('A miss comes back, twice as hot.', 'はずした豆は、熱くなって帰ってくる。', '打空的豆子，会更烫地飞回来。'),
  start: w('Play', 'はじめる', '开始'), map: w('Star map', '星の地図', '星图'), shop: w('Workshop', '改造', '改装'), endless: w('Round and round', 'まわりつづける', '一直转'), rank: w('Ranking', 'ランキング', '排行榜'),
  back: w('Back', 'もどる', '返回'), go: w('Land', 'おりる', '降落'), again: w('Again', 'もう一回', '再来一次'), next: w('Next star', 'つぎの星', '下一颗'),
  pause: w('Hold on', 'ひとやすみ', '歇一下'), resume: w('Go on', 'つづける', '接着打'), retry: w('Start over', 'はじめから', '重来'), leave: w('Leave this star', '星をはなれる', '离开这颗星'),
  fireHint: w('Shoot!', '撃って！', '开枪！'), turnHint: w('Behind you! Turn and shoot', 'うしろだ！むいて撃つ', '在身后！转身再打'), jumpHint: w('Behind you! Jump!', 'うしろ！とんで！', '身后！跳！'),
  won: w('This one is safe.', 'この星は、もう安心。', '这颗保住了。'), lost: w('Down to the core.', '芯だけになっちゃった。', '啃得只剩核了。'), faint: w('Knocked flat.', 'のびちゃった。', '被打趴下了。'),
  cores: w('Cores', '種', '果核'), longest: w('Longest bean', 'いちばん飛んだ豆', '飞得最远的豆子'), reds: w('Hit by red beans', '赤豆でたおした', '红豆打掉'), time: w('Time', '時間', '用时'), laps: w('Laps held', 'もった周', '撑了几圈'), best: w('Best', '最高', '最好'),
  record: w('A new record!', '新記録！', '新纪录！'),
  peelBadge: w('Not a bite lost', '皮をかじらせない', '一块没少'), ownBadge: w('Never hit by my own bean', '自分の豆にあたらない', '没打着自己'), redBadge: w('Three by red beans', '赤豆で三びき', '三颗红豆'),
  buy: w('Fit it', '取り付ける', '装上'), full: w('All fitted', '取り付けずみ', '装满了'), on: w('In use', '使う', '用着'), off: w('Take off', 'はずす', '先摘掉'),
  shut: w('After star {n}', '星{n}のあとで', '第 {n} 颗以后有'), locked: w('Save the star before it first', '前の星を先に守ろう', '先保住前一颗'), endlessShut: w('Opens after the twelfth star', '十二の星のあとに開く', '十二颗都保住以后开放'),
  coat: w('A new coat for Xiaoman!', 'シャオマンに新しい上着！', '小满有新外套了！'), coatHint: w('Tap Xiaoman to change her coat', 'シャオマンをたたくと着がえ', '点小满换外套'),
  ending: w('Twelve stars, all in one piece. Now one that never stops.', '十二の星、ぜんぶ無事。つぎは、止まらない星へ。', '十二颗都好好的。还有一颗，永远转不停。'),
  all: w('All 36 badges. Leaves grow on every star.', '記章36こ、ぜんぶ。どの星にも葉がのびた。', '36 枚徽章全齐，每颗星都长出了叶子。'),
  back2: w('Everything turns round!', 'ぜんぶ逆まわり！', '全都反着转！'), small: w('The star shrinks!', '星がちぢむ！', '星球变小了！'), swap: w('High is low, low is high!', '上と下が入れかわる！', '高低换位置！'), calm: w('Back to normal', 'もとどおり', '恢复原样'),
  keys: w('← → walk   Space jump   J shoot', '← → 歩く　Space とぶ　J 撃つ', '← → 走　空格 跳　J 打'), pad: w('Stick walks   A jumps   X shoots', 'スティックで歩く　A とぶ　X 撃つ', '摇杆走　A 跳　X 打'), touch: w('Tap an arrow to turn, hold to walk', '矢印は、たたくと向き、おすと歩く', '箭头点一下转身，按住走路'),
  star: w('Star {n}', '星 {n}', '第 {n} 颗'),
} satisfies Record<string, Words>;
export const fill = (t: Words, lang: Lang, n: number | string): string => t[lang].replace('{n}', String(n));

export const STARS: Words[] = [
  w('Little Orange', 'こみかん', '小橘'), w('Green Plum', '青うめ', '青梅'), w('Hawthorn', 'さんざし', '山楂'), w('Big Pomelo', '大ぶんたん', '大柚'), w('Chestnut', 'くり', '栗子'), w('Pomegranate', 'ざくろ', '石榴'),
  w('Grape', 'ぶどう', '葡萄'), w('Ice Pear', '氷なし', '冰梨'), w('Walnut', 'くるみ', '核桃'), w('Kumquat', 'きんかん', '金枣'), w('Blackberry', 'ブラックベリー', '黑莓'), w('Moon Persimmon', '月の柿', '月柿'),
];
/** Said the first time a kind lands, and shown on the star map. */
export const KINDS: Record<Kind, { name: Words; tip: Words }> = {
  fuzz: { name: w('Fuzzball', 'けだま虫', '毛团虫'), tip: w('Two hits and it is gone.', '二発でおしまい。', '打两下就没了。') },
  shield: { name: w('Shield Bug', 'たて虫', '圆盾虫'), tip: w('Its back is soft. Shoot the other way.', '背中はやわらかい。逆を向いて撃とう。', '它的背是软的，朝反方向打。') },
  flea: { name: w('Hopper', 'のみ虫', '跳蚤虫'), tip: w('Beans pass under it while it hops.', 'とんでいる間は、豆が下をぬける。', '它跳起来时，豆子从脚下过去。') },
  drill: { name: w('Drill Bug', 'ドリル虫', '钻头虫'), tip: w('It hides while you are near. Shoot, then walk away.', '近いと、もぐる。撃ったら離れよう。', '你在旁边它就不出来，打完走开。') },
  lamp: { name: w('Lamp Bug', 'ちょうちん虫', '浮灯虫'), tip: w('It floats. Jump, then shoot.', '浮いている。とんでから撃とう。', '它飘着，跳起来再打。') },
  clump: { name: w('Huddle', 'だんご虫', '抱团虫'), tip: w('Beat it and it falls into two.', 'たおすと、二ひきに分かれる。', '打散了变成两只。') },
  sucker: { name: w('Gulper', 'すいこみ虫', '吸弹虫'), tip: w('It eats white beans. Only hot ones hurt.', '白い豆は食べてしまう。熱い豆だけがきく。', '白豆它会吃掉，只怕飞久了的豆子。') },
  gnaw: { name: w('The Big Gnawer', '大かじり王', '大啃王'), tip: w('Hit the pink side. It changes every four seconds.', 'ピンクの側をねらえ。四秒でかわる。', '打粉红的那一面，四秒换一次。') },
  mirror: { name: w('The Mirror Beetle', 'かがみ虫', '镜甲虫'), tip: w('Mirrors throw beans back, hotter. Only red breaks them.', '鏡は豆を熱くしてはね返す。割れるのは赤だけ。', '镜子把豆子弹回来，更烫。只有红豆打得碎。') },
  moth: { name: w('The Moon Moth', '月の蛾', '月亮蛾'), tip: w('High, then low. Wings shut means it is about to change.', '上と下を行き来する。羽をとじたら、かわる合図。', '一会儿高一会儿低，翅膀合上就要换了。') },
};
export const PARTS_TEXT: Record<keyof Gear, { name: Words; tip: Words }> = {
  chain: { name: w('String of beans', 'つらね撃ち', '连珠'), tip: w('One press, one more bean, close together. The third step lets one more fly.', '一回で豆がもう一つ、くっついて出る。三段目は、飛ばせる数が一つふえる。', '按一次多出一颗，紧挨着。第三级能多飞一颗。') },
  soles: { name: w('Soft soles', 'ふわふわ靴', '软底鞋'), tip: w('You stay in the air a little longer.', 'とんでいる時間が、すこし長くなる。', '跳起来多飘一会儿。') },
  laps: { name: w('One more lap', 'もう一周', '飞得更久'), tip: w('Beans fly one lap longer. More red ones, more to jump.', '豆がもう一周とぶ。赤がふえて、よけるのもふえる。', '豆子多飞一圈。红豆多了，要跳的也多了。') },
  peel: { name: w('Thick peel', '厚い皮', '厚果皮'), tip: w('One more piece of peel.', '皮が一まいふえる。', '果皮多一块。') },
  glove: { name: w('Bean glove', '豆とりグローブ', '接豆手套'), tip: w('Shoot just as a bean comes back: you catch it, still hot.', '豆がもどった瞬間に撃つと、熱いまま受けとめる。', '豆子飞回来那一下按“打”，接住，还是烫的。') },
  back: { name: w('Backhand', 'うしろ撃ち', '反手'), tip: w('Hold shoot: one bean each way.', '撃つをおしたままで、前と後ろに一つずつ。', '按住“打”，前后各出一颗。') },
  fork: { name: w('Fork', '二また豆', '分岔'), tip: w('Half way round a bean splits: one low, one high. Second step: the high one dives.', '半周で上と下に分かれる。二段目は、上の豆が虫にとびこむ。', '飞过半圈分成高低两颗。第二级，高的那颗会往下扎。') },
};
export const SCALE_SAYS: Words[] = [
  w('Cores first, thanks later.', '種が先、お礼はあと。', '先交果核，再说谢谢。'), w('Thick peel buys you time. Time is what you waste most.', '皮が厚けりゃ時間が買える。あんたが一番むだにしてるやつだ。', '果皮厚一点就多一点时间，你最会浪费的就是时间。'),
  w('I weighed your boots. Mostly mud.', '靴をはかった。ほとんど泥だ。', '称过你的鞋了，大半是泥。'), w('Too many beans? Take a part off. It costs nothing.', '豆が多すぎる？　はずしな。ただだ。', '豆子太多？摘掉一样，不要钱。'),
];
export const XIAOMAN_SAYS: Words[] = [
  w('That was my own bean. Nobody saw.', '今の、自分の豆だ。見てないよね。', '刚才那颗是我自己的。没人看见吧。'), w('Turn your back on it. Trust the bean.', '背中を向けて、豆を信じる。', '背过身去，相信豆子。'), w('Three in the air. Four. Oh no, five.', '三つ飛んでる。四つ。あ、五つ。', '天上三颗……四颗……完了，五颗。'),
];
