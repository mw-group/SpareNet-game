// Bluebreak: every word of the game in English, Japanese and Chinese.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = [en: string, ja: string, zh: string];
export const pick = (line: Line, lang: Lang): string => line[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

export const WORDS: Record<string, Line> = {
  title: ['Bluebreak', '晴れ間へ', '破晴'],
  subtitle: ['Eight storms. One small plane.', '八つの嵐に、小さな飛行機ひとつ。', '八场坏天气，一架小飞机。'],
  start: ['Fly', 'とびたつ', '起飞'], goon: ['Stage #', 'ステージ #', '第 # 关'], stages: ['Stages', 'ステージ', '选关'], two: ['Two players', 'ふたりで', '双人'], help: ['How to play', 'あそびかた', '玩法'], test: ['Bullet test', '弾幕テスト', '弹幕测试'], ranking: ['Ranking', 'ランキング', '排行榜'],
  back: ['Back', 'もどる', '返回'], ok: ['Got it', 'わかった', '知道了'], level: ['How hard?', 'むずかしさ', '选择难度'],
  level0: ['Easy', 'やさしい', '轻松'], level1: ['Normal', 'ふつう', '普通'], level2: ['Hard', 'むずかしい', '困难'],
  about0: ['Fewer bullets. A bottle opens by itself\nwhen you are hit.', '弾が少なめ。当たる寸前に\n晴れビンが自動で開く。', '子弹少。快被打中时，\n晴天瓶会自动打开。'],
  about1: ['The weather as it comes.', 'いつもの荒れもよう。', '正常的坏天气。'],
  about2: ['Thick, fast, and no mercy.', '濃くて速い。手かげんなし。', '又密又快，不留情面。'],
  name1: ['Terraces in the Rain', '雨の棚田', '雨中梯田'], name2: ['Harbour in the Fog', '霧の港', '雾港'], name3: ['Hills of Wind', '風の丘', '风丘'], name4: ['Snow Pass', '雪の峠', '雪岭'],
  name5: ['Glass Desert', 'ガラスの砂漠', '玻璃沙漠'], name6: ['City of Thunder', '雷の都', '雷城'], name7: ['Typhoon Sea', '台風の海', '台风海'], name8: ['The Weather Office', '天気局', '天气局'],
  boss1: ['Old Drizzle', 'しとしと樽', '淅沥桶'], boss2: ['The Foghorn', '霧笛の塔', '雾笛塔'], boss3: ['Madam Gale', '風車の奥方', '风车夫人'], boss4: ['The Snow Globe', '雪玉の主', '雪球殿'],
  boss5: ['The Burning Dish', '日照り鏡', '烈日镜'], boss6: ['The Storm Organ', '雷オルガン', '雷鸣琴'], boss7: ['The Eye', '台風の目', '风眼'], boss8: ['The Almanac', '大ごよみ', '大天历'],
  news1: ['It has rained for forty days.\nThe rice cannot breathe.', '雨はもう四十日。\n苗が息をできずにいる。', '雨下了四十天，\n稻苗喘不过气来。'],
  news2: ['No ship has come in for a week.\nSomebody keeps making fog.', '船が一週間入ってこない。\n誰かが霧を作りつづけている。', '一星期没有船进港，\n有东西一直在造雾。'],
  news3: ['The wind has taken the washing,\nthe roofs and two goats.', '洗濯物も屋根も、ヤギ二匹も、\n風が持っていった。', '大风卷走了衣服、屋顶，\n还有两只山羊。'],
  news4: ['Winter was over in March.\nThe pass did not hear of it.', '冬は三月に終わったはず。\n峠には知らせが届いていない。', '冬天三月就过去了，\n山口好像没接到通知。'],
  news5: ['The sun stands at noon\nand will not go home.', 'お日さまが正午で止まったまま、\n帰ろうとしない。', '太阳停在正午，\n怎么也不肯回家。'],
  news6: ['Nobody in the city has slept.\nThe thunder plays all night.', '都では誰も眠れない。\n雷が一晩じゅう鳴らしている。', '全城的人都没睡好，\n雷声响了一整夜。'],
  news7: ['A typhoon that turns on one spot.\nSomething sits in its eye.', 'ひとつ所で回りつづける台風。\n目の中に、何かがいる。', '台风在原地打转，\n风眼里坐着什么东西。'],
  news8: ['Above the clouds the great clock\nstill orders weather for everyone.', '雲の上では大時計が、\nみんなの天気を注文しつづけている。', '云层上面，那座大钟\n还在给所有人安排天气。'],
  ready: ['Stage #', 'ステージ #', '第 # 关'], comes: ['Something big is coming', '大きなものが来る', '有大家伙过来了'], sky: ['Blue sky!', '晴れた！', '天晴了！'],
  score: ['Score', 'スコア', '分数'], best: ['Best', 'ベスト', '最高'], suns: ['Suns', 'おひさま', '小太阳'], grazed: ['Close calls', 'かすり', '擦弹'], hits: ['Planes lost', '落ちた数', '损失飞机'], downed: ['Machines stopped', '止めた機械', '击落机器'],
  next: ['Next stage', '次へ', '下一关'], again: ['Again', 'もう一度', '再来一次'], toTitle: ['Title', 'タイトルへ', '回标题'], paused: ['A short break', 'ひと休み', '休息一下'], resume: ['Go on', 'つづける', '继续'],
  over: ['No plane left', '飛行機がなくなった', '飞机用完了'], carryon: ['Fly on from here', 'ここからつづける', '从这里继续'], carryhint: ['The score starts again from zero.', 'スコアは0にもどります。', '分数会从零开始算。'],
  ended: ['The whole sky is blue', '空がぜんぶ晴れた', '整片天都晴了'], endtext: ['The great clock has run down. Tomorrow\'s weather is\nnobody\'s order any more: it may simply come.', '大時計は止まった。あしたの天気は、\nもう誰の注文でもない。来たいように来る。', '大钟停了。明天的天气\n不用再听谁安排，想来什么就来什么。'],
  help1: ['Drag anywhere: the plane follows\nyour finger and fires by itself.', '画面のどこでもなぞって移動。\n弾は自動で出る。', '在屏幕任意处拖动，飞机跟着走，\n子弹自动发射。'],
  help1Keys: ['Arrow keys or WASD fly, Shift flies slowly.\nThe plane fires by itself.', '矢印かWASDで移動、Shiftでゆっくり。\n弾は自動で出る。', '方向键或 WASD 移动，按住 Shift 慢飞，\n子弹自动发射。'],
  help2: ['Only the small light in the middle\nof the plane can be hit.', '当たるのは、飛行機のまん中の\n小さな光だけ。', '只有飞机中间那个小光点\n会被打中。'],
  help3: ['A bottle of blue sky sweeps all\nbullets away: the button below.', '晴れビンは弾をぜんぶ消す。\n右下のボタンで。', '晴天瓶能清掉所有子弹，\n按右下角的按钮。'],
  help3Keys: ['A bottle of blue sky sweeps all\nbullets away: Space or X.', '晴れビンは弾をぜんぶ消す。\nスペースかXで。', '晴天瓶能清掉所有子弹，\n按空格或 X。'],
  help4: ['Every badge makes you stronger.\nIts picture shows the weapon you get.', 'バッジを取るたびに強くなる。\n絵のとおりの武器に変わる。', '每个徽章都会让火力变强，\n图案就是换上的武器。'],
  help5: ['Suns, and bullets that pass close by,\nfill the bar. Full: a new bottle.', 'おひさまと、すれすれの弾で線がのびる。\nいっぱいで晴れビンがひとつ。', '捡小太阳、贴身躲子弹都会让横条变长，\n满了就得一个晴天瓶。'],
  helpTwo: ['Two at one device: two fingers,\nor WASD and arrow keys (bottle: Space / Enter).', 'ふたりなら、指を一本ずつ。\nキーはWASDと矢印（ビンは スペース / Enter）。', '双人：每人一根手指，\n或 WASD 和方向键（晴天瓶：空格 / 回车）。'],
  bullets: ['Bullets', '弾の数', '子弹'], fps: ['Frames a second', '1秒のコマ数', '每秒帧数'], script: ['Work per frame', '1コマの計算', '每帧计算'], worst: ['Slowest 5 %', '遅い5%', '最慢的 5%'], ms: ['# ms', '# ミリ秒', '# 毫秒'],
  auto: ['Measure', 'はかる', '自动测'], measuring: ['Measuring #', '測定中 #', '正在测 #'], limit: ['Smooth up to # bullets', '# 発までなめらか', '# 发以内都流畅'], nolimit: ['Even 250 are too many here', 'ここでは250発でも重い', '这台设备 250 发也吃力'],
};
