// Star Catcher, every word in English, Japanese and Chinese.
export type Lang = 'en' | 'ja' | 'zh';
export type Line = [en: string, ja: string, zh: string];
export const pick = (line: Line, lang: Lang): string => line[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

export const WORDS: Record<string, Line> = {
  title: ['Star Catcher', '星キャッチ', '接星星'],
  subtitle: ['The stars are falling.\nCatch them and hang them back up!', '星が落ちてきた。\n受けとめて、空へ返そう！', '星星掉下来了。\n接住它们，送回天上去！'],
  start: ['Play', 'あそぶ', '开始'],
  night: ['Night #', '第#夜', '第 # 夜'],
  endless: ['Endless night', '終わらない夜', '无尽之夜'],
  book: ['Star book', '星の図鑑', '星空图鉴'],
  ranking: ['Ranking', 'ランキング', '排行榜'],
  back: ['Back', 'もどる', '返回'],
  best: ['Best #', 'ベスト #', '最高 #'],
  go: ['Start', 'はじめる', '出发'],
  next: ['Next night', '次の夜へ', '下一夜'],
  again: ['Once more', 'もう一度', '再来一次'],
  paused: ['A short rest', 'ひと休み', '休息一下'],
  resume: ['Go on', '続ける', '继续'],
  tired: ['Tired out', 'へとへと', '累坏了'],
  tiredText: ['The rest of the stars wait for tomorrow.', '残りの星は、また明日。', '剩下的星星，明天再接。'],
  record: ['New best!', '新記録！', '新纪录！'],
  score: ['Score #', 'スコア #', '得分 #'],
  pictures: ['Pictures finished: #', '完成した星座：#', '完成的星座：#'],
  goal: ['Catch # stars', '星を#こ受けとめる', '接住 # 颗星星'],
  medal1: ['Finish the picture', '星座を完成させる', '完成星座'],
  medal2: ['Get hit once at most', '当たるのは1回まで', '最多被砸一次'],
  medal3: ['Catch # in a row', '続けて#こ受けとめる', '连续接住 # 颗'],
  chain: ['# in a row', '#こ連続', '连接 #'],
  through: ['Right through!', 'すりぬけた！', '穿过去了！'],
  shower: ['Meteor shower!\nRun to the gap.', '流星群だ！\nすき間へ走ろう。', '流星雨来了！\n往空隙里跑。'],
  umbrella: ['Umbrella: takes one hit', 'かさ：1回だけ守ってくれる', '小伞：替你挡一次'],
  lodestone: ['Magnet: stars come to you', '磁石：星が寄ってくる', '磁铁：星星自己过来'],
  clock: ['Watch: stones fall slowly', '時計：隕石がゆっくりに', '怀表：陨石变慢'],
  // How to play, by what the player holds.
  touch: ['Slide a finger to run.\nTap beside the bear to dash that way.', '指をすべらせて走る。\nクマの横をタップでダッシュ。', '手指左右滑动，小熊跟着跑。\n点小熊旁边，朝那边冲刺。'],
  keys: ['Arrow keys or A and D to run.\nSpace to dash.', '矢印キーか A・D で走る。\nスペースでダッシュ。', '方向键或 A、D 跑动。\n空格冲刺。'],
  pad: ['Left stick to run.\nA to dash.', '左スティックで走る。\nAでダッシュ。', '左摇杆跑动。\nA 键冲刺。'],
  // The new thing of a night.
  'new-dash': ['Stones hurt. While you dash,\nnothing can touch you.', '隕石に当たると痛い。\nダッシュ中は当たらない。', '陨石会砸伤小熊。\n冲刺的时候砸不到。'],
  'new-comet': ['The blue star flies fast\nand counts as two.', '青い星は速い。\n2こぶんになる。', '蓝色流星飞得快，\n一颗顶两颗。'],
  'new-big': ['The big one breaks apart\nwhen it lands. Keep away.', '大きな隕石は落ちると割れる。\nはなれていよう。', '大陨石落地会碎开，\n离它远一点。'],
  'new-gift': ['Catch the bubbles:\nthere is help inside.', 'あわを受けとめよう。\n役に立つものが入っている。', '接住泡泡，\n里面有帮手。'],
  'new-wind': ['Wind from the sea\ncarries the stars along.', '海風が吹いて、\n星が流される。', '海风吹来，\n星星会飘。'],
  'new-ice': ['Ice slides on after landing.\nDash through it.', '氷は落ちたあとすべってくる。\nダッシュでかわそう。', '冰陨石落地后还会滑，\n用冲刺穿过去。'],
  'new-plum': ['The pink star is rare\nand counts as three.', 'ピンクの星はめずらしい。\n3こぶんになる。', '粉色的星很少见，\n一颗顶三颗。'],
  'new-fire': ['Fire stays on the ground\nfor a while.', '火の隕石が落ちると、\nしばらく地面が燃える。', '火陨石落地后，\n地上会烧一会儿。'],
};
