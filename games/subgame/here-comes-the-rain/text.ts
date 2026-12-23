// All words of the game, in three languages.
import type { Ctx } from '../../../engine/api/core';
import type { HelperKind, ToolKind } from './rules';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

export interface Words {
  title: string; subtitle: string; start: string; rank: string; map: string; pause: string; resume: string; retry: string; next: string;
  shower: string; call: string; coming: string; last: string; win: string; lose: string; allDone: string; full: string; upgrade: string; sell: string; revive: string; reviveTitle: string; giveUp: string;
  tools: Record<ToolKind, [string, string]>;
  helpers: Record<HelperKind, [string, string]>;
  roofs: string[];
  tips: Record<number, string[]>;
}

export const TEXT: Record<Lang, Words> = {
  ja: {
    title: '雨がくる', subtitle: '屋根の上で、町を雨から守ろう', start: 'はじめる', rank: 'ランキング', map: '屋根をえらぶ', pause: 'ひと休み', resume: 'つづける', retry: 'もう一度', next: '次の屋根',
    shower: '雨', call: '雨をよぶ', coming: 'つぎ', last: '最後の雨', win: '町はぬれなかった！', lose: '町がびしょぬれ…', allDone: '全部の屋根を守った！', full: '最大', upgrade: '強化', sell: '売る',
    revive: '広告を見てふきとる', reviveTitle: 'まだ間に合う？', giveUp: 'おわる',
    tools: {
      umbrella: ['かさ', 'しずくをすばやく受けとめる。氷と泥は苦手'], sponge: ['スポンジ', 'まわりの水をおそくする。泥をよく吸う'],
      stove: ['ストーブ', 'まわりの水をまとめて蒸発させる。氷に強い'], fan: ['せんぷうき', '先頭の水を吹きもどす'],
    },
    helpers: { cat: ['猫', 'しずくに飛びついて、はじき返す'], chimney: ['えんとつ', '熱いけむりで近くの水をかわかす。氷に強い'], skylight: ['天窓', '開くと、まわりの道具が7秒のあいだ2倍速く働く'], plant: ['植木ばち', 'つるをのばして、先頭の水を飲む'] },
    roofs: ['パン屋の屋根', '猫のいる屋根', '水車の屋根', 'えんとつの屋根', 'ふたつの雲', 'どろんこ雨', 'うずまきといっしょ', 'わかれ道', 'あらしの一滴', 'ふたつの水車', '時計塔', '町でいちばん高い屋根'],
    tips: {
      1: ['下のかさを選んで、といのそばに置こう', '置いた道具をタップすると強くできる', '植木ばちやえんとつもタップすると助けてくれる'], 2: ['スポンジで水をおそくしよう', '起きている猫をタップしてみよう'],
      3: ['門をタップすると水の道が変わる', '水車をまわすとコイン。でも近道だから注意！'], 4: ['大きなしずくは割れて霧になる。ストーブが効く'], 5: ['雲がふたつ。氷にはストーブ！'],
      6: ['泥はかさをすべり落ちる。スポンジで吸おう'], 7: ['せんぷうきで水を吹きもどそう'], 9: ['最後に、あらしの一滴が落ちてくる'], 10: ['門も水車もふたつある'],
    },
  },
  zh: {
    title: '雨来了', subtitle: '守住屋顶，别让小镇淋湿', start: '开始', rank: '排行榜', map: '选择屋顶', pause: '歇一会儿', resume: '继续', retry: '再来一次', next: '下一个屋顶',
    shower: '雨', call: '让雨下吧', coming: '下一场', last: '最后一场', win: '小镇没有淋湿！', lose: '小镇湿透了……', allDone: '所有屋顶都守住了！', full: '已满级', upgrade: '升级', sell: '卖掉',
    revive: '看广告擦干', reviveTitle: '还来得及吗？', giveUp: '结束',
    tools: {
      umbrella: ['雨伞', '接水滴又快又准，怕冰和泥'], sponge: ['海绵', '让周围的水变慢，最会吸泥水'],
      stove: ['暖炉', '把周围的水一起烤干，专治冰雹'], fan: ['风扇', '把最前面的水吹回去'],
    },
    helpers: { cat: ['猫', '扑向最前面的水，把它拍回去'], chimney: ['烟囱', '喷一口热烟，把附近的水烤干，专治冰雹'], skylight: ['天窗', '打开后，周围的工具在7秒内快一倍'], plant: ['花盆', '伸出藤蔓，喝掉最前面的水'] },
    roofs: ['面包店屋顶', '有猫的屋顶', '水车屋顶', '烟囱屋顶', '两朵云', '泥水雨', '螺旋水槽', '岔路口', '暴风雨的一滴', '两架水车', '钟楼', '镇上最高的屋顶'],
    tips: {
      1: ['选下面的雨伞，放到水槽旁边', '点一下放好的工具可以升级', '花盆和烟囱点一下也会来帮忙'], 2: ['用海绵让水慢下来', '猫醒着的时候，点它一下'],
      3: ['点闸门，水就换一条路走', '水冲过水车会给金币，但那是近路，小心！'], 4: ['大水滴会碎成水雾，暖炉很管用'], 5: ['有两朵云。冰雹要用暖炉！'],
      6: ['泥水会从雨伞上滑走，用海绵吸'], 7: ['用风扇把水吹回去'], 9: ['最后会落下一滴暴风雨'], 10: ['这里有两个闸门、两架水车'],
    },
  },
  en: {
    title: 'Here Comes the Rain', subtitle: 'Guard the roofs, keep the town dry', start: 'Play', rank: 'Ranking', map: 'Choose a roof', pause: 'Paused', resume: 'Resume', retry: 'Try again', next: 'Next roof',
    shower: 'Shower', call: 'Bring the rain', coming: 'Next', last: 'Last shower', win: 'The town stayed dry!', lose: 'The town is soaked…', allDone: 'Every roof is safe!', full: 'Max', upgrade: 'Upgrade', sell: 'Sell',
    revive: 'Watch an ad to mop up', reviveTitle: 'Still time?', giveUp: 'Finish',
    tools: {
      umbrella: ['Umbrella', 'Quick catches. Weak against ice and mud'], sponge: ['Sponge', 'Slows water nearby. Great against mud'],
      stove: ['Stove', 'Dries everything around it. Melts ice'], fan: ['Fan', 'Blows the first drops back'],
    },
    helpers: { cat: ['Cat', 'Leaps at the first drop and bats it back'], chimney: ['Chimney', 'One hot puff dries the water nearby. Melts ice'], skylight: ['Roof window', 'Opens: tools around it work twice as fast for 7 seconds'], plant: ['Flower pot', 'Reaches out and drinks the first drop'] },
    roofs: ['Bakery Roof', 'Cat Roof', 'Wheel Roof', 'Chimney Roof', 'Two Clouds', 'Muddy Rain', 'The Spiral', 'Crossroads', 'One Drop of Storm', 'Twin Wheels', 'Clock Tower', 'Highest Roof'],
    tips: {
      1: ['Pick the umbrella below and put it next to the gutter', 'Tap a tool on the roof to upgrade it', 'Tap the flower pot or the chimney and they lend a hand'], 2: ['A sponge slows the water down', 'Tap the cat while it is awake'],
      3: ['Tap the gate to send the water the other way', 'Water on the wheel pays coins, but it is a short cut!'], 4: ['Big drops burst into mist. A stove helps'], 5: ['Two clouds. Use a stove against ice!'],
      6: ['Mud slides off umbrellas. Soak it up with sponges'], 7: ['Use the fan to blow water back'], 9: ['A drop of storm falls at the end'], 10: ['Two gates and two wheels'],
    },
  },
};
