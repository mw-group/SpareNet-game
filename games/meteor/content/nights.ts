// Star Catcher, the twelve nights of the star book: what falls, and the picture to fill.
// The platform keeps this (docs/内容迁移说明.md); it is not in the game's files.

import type { Night } from '../rules';

const nights: Night[] = [
  {
    place: 0, goal: 18, every: [2.4, 1.8], speed: [270, 320], mix: { rock: 1 }, wind: 0, showers: [], chain: 5, comets: false, gifts: false, fresh: 'dash',
    name: ['The Basket', 'かご座', '篮子座'],
    tale: ['The first stars are home again.\nThe basket fits them well.', '最初の星が帰っていった。\nこのかご、星にぴったり。', '第一批星星回家了。\n这个篮子，装星星正好。'],
    lines: [[[-0.95, 0], [0.95, 0], [0.55, -0.75], [-0.55, -0.75], [-0.95, 0]], [[-0.6, 0], [-0.46, 0.52], [0, 0.78], [0.46, 0.52], [0.6, 0]]],
  },
  {
    place: 0, goal: 22, every: [2, 1.5], speed: [300, 360], mix: { rock: 1 }, wind: 0, showers: [], chain: 6, comets: true, gifts: false, fresh: 'comet',
    name: ['The Kite', 'たこ座', '风筝座'],
    tale: ['High up there somebody\nis holding the string.', '空の上で、だれかが\n糸をにぎっている。', '很高很高的地方，\n有人牵着风筝线。'],
    lines: [[[0, 0.9], [0.55, 0.25], [0, -0.4], [-0.55, 0.25], [0, 0.9]], [[0, 0.9], [0, -0.4], [0.22, -0.6], [-0.1, -0.78], [0.12, -1]], [[-0.55, 0.25], [0.55, 0.25]]],
  },
  {
    place: 0, goal: 24, every: [1.9, 1.45], speed: [310, 380], mix: { rock: 4, big: 1 }, wind: 0, showers: [0.6], chain: 7, comets: true, gifts: false, fresh: 'big',
    name: ['The Cat', 'ねこ座', '小猫座'],
    tale: ['The cat blinks once.\nThen it curls up in the dark.', 'ねこは一度まばたきして、\n夜の中でまるくなった。', '小猫眨了一下眼，\n在夜里蜷成一团。'],
    lines: [[[-0.6, -0.5], [-0.75, 0.1], [-0.7, 0.85], [-0.3, 0.5], [0.3, 0.5], [0.7, 0.85], [0.75, 0.1], [0.6, -0.5], [0, -0.75], [-0.6, -0.5]], [[-0.16, -0.14], [0, -0.26], [0.16, -0.14]]],
  },
  {
    place: 1, goal: 26, every: [1.8, 1.35], speed: [320, 400], mix: { rock: 5, big: 1 }, wind: 0, showers: [], chain: 8, comets: true, gifts: true, fresh: 'gift',
    name: ['The Boat', 'こぶね座', '小船座'],
    tale: ['The boat sets sail\nwithout a drop of water.', '水が一てきもないのに、\nこぶねは出発した。', '一滴水也没有，\n小船照样出航了。'],
    lines: [[[-0.9, -0.3], [0.9, -0.3], [0.55, -0.75], [-0.55, -0.75], [-0.9, -0.3]], [[0, -0.3], [0, 0.9], [0.65, -0.08], [0, -0.08]], [[0, 0.7], [-0.5, -0.08], [0, -0.08]]],
  },
  {
    place: 1, goal: 28, every: [1.75, 1.3], speed: [330, 410], mix: { rock: 4, big: 1 }, wind: 60, showers: [], chain: 9, comets: true, gifts: true, fresh: 'wind',
    name: ['The Fish', 'さかな座', '小鱼座'],
    tale: ['It swims after the boat.\nPerhaps it is hungry.', 'こぶねを追いかけていく。\nおなかがすいたのかな。', '它跟着小船游，\n大概是肚子饿了。'],
    lines: [[[-0.9, 0], [-0.3, 0.5], [0.35, 0.18], [0.9, 0.55], [0.9, -0.55], [0.35, -0.18], [-0.3, -0.5], [-0.9, 0]], [[-0.5, 0.14], [-0.46, 0.14]]],
  },
  {
    place: 1, goal: 30, every: [1.65, 1.25], speed: [340, 430], mix: { rock: 4, big: 1.4 }, wind: -50, showers: [0.35, 0.75], chain: 10, comets: true, gifts: true,
    name: ['The Lighthouse', 'とうだい座', '灯塔座'],
    tale: ['Now even lost stars\nfind the way.', 'これで迷子の星も\n道がわかる。', '有了它，迷路的星星\n也找得到路。'],
    lines: [[[-0.4, -0.9], [-0.22, 0.35], [0.22, 0.35], [0.4, -0.9], [-0.4, -0.9]], [[-0.22, 0.35], [-0.22, 0.68], [0, 0.95], [0.22, 0.68], [0.22, 0.35]], [[0.4, 0.58], [0.95, 0.78]], [[0.4, 0.44], [0.95, 0.24]]],
  },
  {
    place: 2, goal: 30, every: [1.75, 1.3], speed: [340, 430], mix: { rock: 3, ice: 1.2 }, wind: 0, showers: [], chain: 10, comets: true, gifts: true, fresh: 'ice',
    name: ['The Fir Tree', 'もみの木座', '枞树座'],
    tale: ['It is the only tree\nthat wears its own star.', '自分の星をのせている木は、\nこの木だけ。', '只有这棵树，\n头上顶着自己的星星。'],
    lines: [[[0, 0.95], [0.42, 0.36], [0.2, 0.36], [0.62, -0.14], [0.32, -0.14], [0.8, -0.65], [-0.8, -0.65], [-0.32, -0.14], [-0.62, -0.14], [-0.2, 0.36], [-0.42, 0.36], [0, 0.95]], [[-0.12, -0.65], [-0.12, -0.95], [0.12, -0.95], [0.12, -0.65]]],
  },
  {
    place: 2, goal: 32, every: [1.65, 1.2], speed: [350, 450], mix: { rock: 3, ice: 1.2, big: 1 }, wind: 50, showers: [], chain: 11, comets: true, gifts: true, fresh: 'plum',
    name: ['The Rabbit', 'うさぎ座', '兔子座'],
    tale: ['One hop, and it was\nover the mountains.', 'ひとっとびで、\n山をこえていった。', '一蹦，\n就跳过了雪山。'],
    lines: [[[-0.45, -0.6], [-0.6, -0.15], [-0.35, 0.2], [-0.5, 0.9], [-0.2, 0.85], [-0.06, 0.25], [0.06, 0.25], [0.2, 0.85], [0.5, 0.9], [0.35, 0.2], [0.6, -0.15], [0.45, -0.6], [0, -0.8], [-0.45, -0.6]], [[-0.12, -0.3], [0, -0.4], [0.12, -0.3]]],
  },
  {
    place: 2, goal: 34, every: [1.55, 1.12], speed: [360, 470], mix: { rock: 3, ice: 2, big: 1 }, wind: 0, showers: [0.3, 0.7], chain: 12, comets: true, gifts: true,
    name: ['The Mitten', 'てぶくろ座', '手套座'],
    tale: ['There is only one.\nThe bear looks for the other.', '片方しかない。\nもう片方はどこだろう。', '只有一只。\n另一只在哪儿呢？'],
    lines: [[[-0.38, -0.88], [-0.5, 0.2], [-0.4, 0.72], [-0.05, 0.9], [0.28, 0.7], [0.34, 0.1], [0.66, 0.36], [0.85, 0.12], [0.42, -0.45], [0.38, -0.88], [-0.38, -0.88]], [[-0.42, -0.55], [0.4, -0.55]]],
  },
  {
    place: 3, goal: 34, every: [1.6, 1.15], speed: [360, 470], mix: { rock: 3, fire: 1.8 }, wind: 0, showers: [], chain: 12, comets: true, gifts: true, fresh: 'fire',
    name: ['The Key', 'かぎ座', '钥匙座'],
    tale: ['It opens the last door, \nup above the clouds.', '雲の上の、\n最後のとびらを開けるかぎ。', '它能打开云上面\n最后一扇门。'],
    lines: [[[-0.1, 0.1], [-0.28, 0.5], [-0.65, 0.5], [-0.88, 0.1], [-0.65, -0.3], [-0.28, -0.3], [-0.1, 0.1], [0.92, 0.1], [0.92, -0.35]], [[0.6, 0.1], [0.6, -0.28]]],
  },
  {
    place: 3, goal: 36, every: [1.5, 1.08], speed: [370, 490], mix: { rock: 3, fire: 1.5, ice: 1, big: 1 }, wind: 60, showers: [0.5], chain: 13, comets: true, gifts: true,
    name: ['The Whale', 'くじら座', '鲸鱼座'],
    tale: ['It blows a fountain of light.\nThe basket is all wet.', '光のしおをふいた。\nかごがびしょびしょだ。', '它喷出一柱星光，\n篮子都湿透了。'],
    lines: [[[0.7, 0.1], [0.4, -0.38], [-0.3, -0.58], [-0.8, -0.38], [-0.95, 0], [-0.72, 0.36], [-0.2, 0.45], [0.35, 0.16], [0.7, 0.1], [0.82, 0.45], [1, 0.6]], [[0.82, 0.45], [0.6, 0.66]], [[-0.4, 0.5], [-0.44, 0.78], [-0.66, 0.92]], [[-0.44, 0.78], [-0.24, 0.94]]],
  },
  {
    place: 3, goal: 40, every: [1.4, 1], speed: [380, 510], mix: { rock: 3, fire: 1.5, ice: 1.3, big: 1.2 }, wind: 0, showers: [0.25, 0.5, 0.8], chain: 15, comets: true, gifts: true,
    name: ['The Great Bear', 'おおぐま座', '大熊座'],
    tale: ['Mother Bear is back in the sky.\nGood night, little one.', 'おかあさんグマが空に帰ってきた。\nおやすみ、ちびちゃん。', '熊妈妈回到天上了。\n晚安，小熊。'],
    lines: [[[-0.97, 0.12], [-0.72, 0.4], [-0.58, 0.6], [-0.42, 0.42], [0.1, 0.56], [0.7, 0.42], [0.88, 0], [0.82, -0.8], [0.54, -0.8], [0.48, -0.28], [-0.1, -0.3], [-0.14, -0.8], [-0.42, -0.8], [-0.46, -0.14], [-0.76, -0.1], [-0.97, 0.12]]],
  },
];
export default nights;

export const batch = 3;
// A star comes every 0.85 to 1.35 seconds and most count once; nobody is this quick.
export const limits = nights.map((n) => ({ seconds: Math.floor(n.goal * 0.4) }));
