// The Unfallen Snow, everything that can be carried: things to use, things to wear, and memories.

import type { HeroId } from './rules';
import type { Line } from './words';

export interface Good {
  name: Line;
  note: Line;
  kind: 'use' | 'weapon' | 'coat' | 'charm' | 'key';
  /** Who can wear it; anyone when left out. */
  who?: HeroId;
  price?: number;
  gives?: { hp?: number; power?: number; guard?: number; knots?: number; mend?: number; shell?: number; word?: number };
  use?: { heal?: number; all?: number; raise?: number; knots?: number; shell?: number };
}

export const GOODS: Record<string, Good> = {
  // ───────── to use in a fight ─────────
  tea: { kind: 'use', price: 8, use: { heal: 28 }, name: ['Ginger Tea', 'しょうが茶', '姜茶'], note: ['Gives one person 28 life.', 'ひとりの体力を28回復。', '一个人恢复 28 点体力。'] },
  soup: { kind: 'use', price: 20, use: { all: 24 }, name: ['Pot of Soup', '鍋いっぱいのスープ', '一锅热汤'], note: ['Gives everyone 24 life.', '全員の体力を24回復。', '所有人恢复 24 点体力。'] },
  salts: { kind: 'use', price: 16, use: { raise: 0.5 }, name: ['Waking Salts', '気つけ塩', '醒神盐'], note: ['Someone who has fallen gets up again.', '倒れた仲間が起きあがる。', '倒下的同伴重新站起来。'] },
  cordage: { kind: 'use', price: 14, use: { knots: 2 }, name: ['Good Cord', '上等のひも', '好绳子'], note: ['Two knots at once.', '結び目がすぐに2つ。', '马上得到 2 个结。'] },
  shawl: { kind: 'use', price: 14, use: { shell: 8 }, name: ['Thick Shawl', '厚手のショール', '厚披肩'], note: ['Everyone is covered for 8 this round.', 'このラウンド、全員の守り+8。', '这回合所有人多 8 点防护。'] },

  // ───────── to wear ─────────
  needle1: { kind: 'weapon', who: 'iori', gives: {}, name: ['Apprentice Needle', '見習いの編み針', '学徒织针'], note: ['Worn smooth by nine years of practice.', '九年の練習で、つるつるになった。', '练了九年，磨得很光滑。'] },
  needle2: { kind: 'weapon', who: 'iori', price: 60, gives: { power: 3 }, name: ['Ash Needle', 'トネリコの針', '白蜡木针'], note: ['Power +3', '力 +3', '力量 +3'] },
  mallet1: { kind: 'weapon', who: 'doran', gives: {}, name: ['Post Mallet', '杭打ち槌', '桥桩锤'], note: ['It has driven nine hundred posts.', '九百本の杭を打ってきた。', '打过九百根桥桩。'] },
  mallet2: { kind: 'weapon', who: 'doran', price: 70, gives: { power: 3 }, name: ['Banded Mallet', '鉄輪の槌', '铁箍锤'], note: ['Power +3', '力 +3', '力量 +3'] },
  coat1: { kind: 'coat', gives: {}, name: ['Everyday Coat', 'ふだんの外套', '平常外套'], note: ['Warm enough for a village without snow.', '雪のない村なら、これで足りる。', '在没有雪的村子里够暖了。'] },
  coat2: { kind: 'coat', price: 45, gives: { hp: 8 }, name: ['Felted Coat', 'フェルトの外套', '毡外套'], note: ['Life +8', '体力 +8', '体力 +8'] },
  button: { kind: 'charm', price: 40, gives: { shell: 2 }, name: ['Horn Button', '角ボタン', '牛角扣'], note: ['Covered for 2 in every round.', '毎ラウンド、守り+2。', '每回合自带 2 点防护。'] },
  thimble: { kind: 'charm', gives: { mend: 5 }, name: ["Granny's Thimble", 'ばあばの指ぬき', '婆婆的顶针'], note: ['Healing +5', '回復 +5', '治疗 +5'] },
  millring: { kind: 'charm', gives: { power: 2 }, name: ['Millstone Ring', '石うすの輪', '磨盘环'], note: ['Power +2', '力 +2', '力量 +2'] },
  bellrope: { kind: 'charm', gives: { word: 1 }, name: ['Bell Rope', '鐘のひも', '铃绳'], note: ['A kept word brings one more knot.', '守った約束ごとに、結び目がもう1つ。', '每次说到做到，多得 1 个结。'] },
  spool1: { kind: 'weapon', who: 'piri', gives: {}, name: ['Spools and Thimbles', '糸巻きと指ぬき', '线轴和顶针'], note: ['"Borrowed." Every single one.', 'ぜんぶ「借りもの」。ひとつ残らず。', '“借来的”，一个不落。'] },
  spool2: { kind: 'weapon', who: 'piri', price: 60, gives: { power: 3 }, name: ['Leaded Spools', '重い糸巻き', '灌铅线轴'], note: ['Power +3', '力 +3', '力量 +3'] },
  glove: { kind: 'charm', gives: { shell: 3 }, name: ['The Cutler\'s Glove', '刃物師の手袋', '刀匠的手套'], note: ['Covered for 3 in every round.', '毎ラウンド、守り+3。', '每回合自带 3 点防护。'] },
  apron: { kind: 'charm', gives: { hp: 12 }, name: ['Baker\'s Apron', 'パン屋の前かけ', '面包师的围裙'], note: ['Life +12', '体力 +12', '体力 +12'] },
  tassel: { kind: 'charm', gives: { knots: 1 }, name: ['Faded Tassel', '色あせた房', '褪色的穗子'], note: ['Every fight begins with one more knot.', '戦いのはじめに結び目+1。', '每场战斗开始时多 1 个结。'] },
  stamp1: { kind: 'weapon', who: 'pell', gives: {}, name: ['Date Stamp', '日付印', '日戳'], note: ['Still set to the day of the last round.', '最後の配達の日のまま。', '日期还停在最后一趟那天。'] },
  stamp2: { kind: 'weapon', who: 'pell', price: 75, gives: { power: 3 }, name: ['Brass Seal', '真ちゅうの印', '黄铜印章'], note: ['Power +3', '力 +3', '力量 +3'] },
  needle3: { kind: 'weapon', who: 'iori', price: 110, gives: { power: 6 }, name: ['Whalebone Needle', 'くじら骨の針', '鲸骨针'], note: ['Power +6', '力 +6', '力量 +6'] },
  mallet3: { kind: 'weapon', who: 'doran', price: 120, gives: { power: 6 }, name: ['Ironwood Mallet', '鉄木の槌', '铁木锤'], note: ['Power +6', '力 +6', '力量 +6'] },
  coat3: { kind: 'coat', price: 90, gives: { hp: 16 }, name: ['Sledge Coat', 'そり乗りの外套', '雪橇外套'], note: ['Life +16', '体力 +16', '体力 +16'] },
  coal: { kind: 'charm', gives: { mend: 5, shell: 2 }, name: ['Warm Coal', 'あたたかい炭', '温热的煤块'], note: ['Healing +5. Covered for 2 in every round.', '回復+5。毎ラウンド、守り+2。', '治疗 +5，每回合自带 2 点防护。'] },
  spool3: { kind: 'weapon', who: 'piri', price: 115, gives: { power: 6 }, name: ['Silver Bobbins', '銀のボビン', '银线轴'], note: ['Power +6', '力 +6', '力量 +6'] },
  stamp3: { kind: 'weapon', who: 'pell', price: 115, gives: { power: 6 }, name: ['Express Stamp', '速達印', '加急印章'], note: ['Power +6', '力 +6', '力量 +6'] },
  button2: { kind: 'charm', price: 95, gives: { shell: 4 }, name: ['Silver Button', '銀ボタン', '银扣子'], note: ['Covered for 4 in every round.', '毎ラウンド、守り+4。', '每回合自带 4 点防护。'] },
  bolt: { kind: 'charm', gives: { shell: 5, hp: 8 }, name: ['Orla\'s Bolt', 'オルラのかんぬき', '奥拉的锁舌'], note: ['Life +8. Covered for 5 in every round.', '体力+8。毎ラウンド、守り+5。', '体力 +8，每回合自带 5 点防护。'] },
  splice: { kind: 'charm', gives: { shell: 4, power: 2 }, name: ['Rope Splice', '綱の継ぎ目', '缆绳接头'], note: ['Covered for 4 in every round. Power +2.', '毎ラウンド、守り+4。力+2。', '每回合自带 4 点防护，力量 +2。'] },
  keephook: { kind: 'charm', gives: { word: 1, mend: 6 }, name: ["Ansel's Hook", 'アンセルの掛け金', '安塞尔的挂钩'], note: ['A kept word brings one more knot. Healing +6.', '守った約束ごとに、結び目がもう1つ。回復+6。', '每次说到做到多得 1 个结，治疗 +6。'] },
  pricetag: { kind: 'charm', gives: { knots: 1, power: 3 }, name: ['Price Tag', '値札', '价签'], note: ['Eleven coins and a goose. Every fight begins with one more knot. Power +3.', '銅貨十一枚と、ガチョウ一羽。戦いのはじめに結び目+1。力+3。', '十一个铜板，外加一只鹅。每场战斗开始时多 1 个结，力量 +3。'] },
};
