// Every word the player sees: English, Japanese, Chinese, each written for its own readers.
import type { Id, Work } from './rules';
export type Words = [string, string, string];

export const WORDS: Record<string, Words> = {
  title: ['One Sash', 'ひとすじの襷', '一条接力带'], sub: ['Five runners, one strip of cloth, and the art of not hurrying.', '五人と一本の襷。急がないのも、走りのうち。', '五个人，一条带子，学会不着急。'], stamp: ['MADE IN THE MOUNTAINS · FIVE IN A BOX', '山の学校謹製 ・ 五人入', '山里学校 · 五人装'],
  go: ['To the start line', 'スタートへ', '去起跑线'], on: ['To the races', '大会へ', '去比赛'], help: ['How to run', '走りかた', '怎么跑'], ok: ['Good', 'よし', '好'], who: ['Who runs where', '区間を決める', '谁跑哪一段'],
  year: ['Year {0}', '{0}年目', '第 {0} 年'], locked: ['Finish in the top three before this one first', 'ひとつ前の大会で三位までに入ると開く', '前一场跑进前三，才能来这里'], cont: ['Leg {0} next', 'つづき：{0}区', '接着跑第 {0} 段'], ofRace: ['Race {0}', '第{0}戦', '第 {0} 场'], third: ['Third place runs {0}', '三位は {0}', '第三名要 {0}'],
  sash: ["Granny's sash", 'ばあちゃんの襷', '奶奶的带子'], ten: ['Ten legs', '十区の長旅', '十段长跑'], tenLock: ['Opens after the Winter Sash', '「冬の襷」のあとで開く', '跑完冬之襷就开放'], newYear: ['The next year', '次の年へ', '下一年'],
  leg: ['Leg {0}', '{0}区', '第 {0} 段'], km: ['{0} km', '{0} km', '{0} 公里'], shima: ["Teacher's order", '先生の案', '老师的排法'], start: ['Take your marks', '位置について', '各就各位'], swap: ['Tap two runners, or drag one onto another, to swap them.', 'ふたりを順にタップするか、重ねるとこうたい。', '点两个人，或者把一个拖到另一个上，就换过来。'],
  tPush: ['Hold to push on', '押しているあいだ、ペースを上げる', '按住，赶一段'], tPushK: ['Hold → to push on', '→ を押しているあいだ、ペースを上げる', '按住 →，赶一段'], tPushP: ['Hold A to push on', 'A を押しているあいだ、ペースを上げる', '按住 A，赶一段'], tBehind: ['Easier behind someone', 'うしろにつくと楽になる', '跟在后面，省力'], tLane: ['Swipe up or down to change lanes', '上下にはらうと、列をうつる', '上下滑，换一条线'], tLaneK: ['↑ ↓ change lanes', '↑ ↓ で列をうつる', '↑ ↓ 换线'],
  tEase: ['Hold the left side: breath comes back', '左がわを押すと、息がもどる', '按住左边，气会回来'], tEaseK: ['Hold ← : breath comes back', '← を押すと、息がもどる', '按住 ←，气会回来'], tEaseP: ['Hold B: breath comes back', 'B を押すと、息がもどる', '按住 B，气会回来'], tHill: ['Save some for the hill', '坂のぶんを残しておく', '给坡留一点'], tUp: ['Uphill is where breath buys the most', 'のぼりで使う息が、いちばん得', '上坡时用气最划算'], tDown: ['Ease off downhill: breath comes back fastest', 'くだりで力をぬくと、息はいちばん早くもどる', '下坡松一口，气回得最快'], tWind: ['Strong wind. Do not run alone.', '強い風。ひとりで走らない', '风大，别一个人跑'],
  last: ['Everything you have left', '残り、ぜんぶ', '剩下的，全用上'], empty: ['Out of breath', '息が切れた', '没气了'], back: ['Breathing again', '息がもどってきた', '缓过来了'], cramp: ['The one ahead has a stitch', '前の人が脇腹を押さえている', '前面的人岔气了'], over: ['Someone comes past. Take the shelter?', 'だれかが抜いていく。うしろにつく？', '有人超过去了，跟不跟？'], water: ['Water table: far lane closed', '給水所。奥の列は通れない', '供水桌，最里面那条线走不了'], bridge: ['Narrow bridge: two lanes', 'せまい橋。二列だけ', '窄桥，只剩两条线'],
  ease: ['Ease', 'ゆるめる', '松'], push: ['Push', '上げる', '赶'], sprint: ['Sprint', 'スパート', '冲'], left: ['{0} km left', 'のこり {0} km', '还有 {0} 公里'], ahead: ['{0} s to the next', '前まで {0} 秒', '前面 {0} 秒'], behind: ['{0} s behind us', 'うしろと {0} 秒', '后面 {0} 秒'], lead: ['In the lead', '先頭', '领先'], none: ['Nobody behind', 'うしろはいない', '后面没人'], place: ['{0}', '{0}位', '第 {0}'],
  hand: ['Go!', 'たのんだ！', '交给你了！'], knot: ['Nothing wasted', '使いきった', '一点没剩'], legTime: ['{0}', '区間 {0}', '这一段 {0}'], home: ['Home!', 'ゴール！', '到了！'],
  pass: ['Through to the next', '次の大会へ', '下一场见'], fail: ['{0}. We train, we come back.', '{0}。練習して、また来よう。', '{0}。练一周，再来。'], first: ['First across the line', '一番でゴール', '第一个冲线'], record: ['Our best here', 'この大会の自己最高', '这里的最好成绩'], train: ['To training', '練習へ', '去训练'], toMap: ['To the races', '大会表へ', '回赛程'], usT: ['Us', 'うちの襷', '我们'],
  lostBy: ['You missed third by {0} seconds. That is {1} centimetres in every hundred metres. Findable.', '三位まで{0}秒。百メートルにつき{1}センチ。見つかる差です。', '离第三名差 {0} 秒，摊到每一百米是 {1} 厘米，找得回来。'], early: ['On leg {0} the breath was gone with {1} metres to go.', '{0}区は、残り{1}メートルで息が切れていました。', '第 {0} 段，还剩 {1} 米的时候气就用完了。'], unused: ['On leg {0} you brought {1} per cent of your breath home. It is no use at home.', '{0}区は、息が{1}パーセント残りました。持って帰っても使えません。', '第 {0} 段带回来百分之 {1} 的气，带回家可没有用。'],
  training: ['A week of training', '一週間の練習', '一周的训练'], slots: ['{0} left', 'あと {0} 回', '还有 {0} 格'], pickWho: ['Choose a runner, then what they train.', '人をえらんで、練習をえらぶ。', '先选人，再选练什么。'], withWho: ['Together with whom?', 'だれと走る？', '和谁一起跑？'], plan: ['Teacher decides', '先生にまかせる', '老师来排'], undo: ['Take back', 'ひとつ戻す', '退一格'], done: ['Week over', '一週間おわり', '练完了'], full: ['No slots left', 'もう回数がない', '没有格子了'], two: ['Needs two slots', '二回ぶんいる', '要占两格'], tiredT: ['Tired. {0}% slower until rested.', '疲れている。休むまで {0}% 遅い。', '累了，歇好以前慢 {0}%。'],
  knots: ['{0} of 50 knots', '結び目 {0} / 50', '小结 {0} / 50'], knotHow: ['Cross the line just as your breath runs out, and Granny ties a knot for that leg.', '線を越えるとき、ちょうど息を使いきる。すると、その区間に結び目がひとつ。', '跨过线的时候，气刚好用完，奶奶就在那一段系一个小结。'], chairs: ['Chairs beside Granny: {0}', 'ばあちゃんのとなりの椅子：{0}', '奶奶旁边的椅子：{0}'], chairHow: ['One more for every race won.', '一位になるたび、ひとつふえる。', '每拿一次第一，多一把。'], names: ['Names sewn inside', '裏に縫った名前', '背面缝着的名字'],
  leave: ['Umi leaves school. Somebody new joins.', '海が卒業する。新しいひとりを迎える。', '海姐毕业了，来一个新队员。'], leaveWho: ['Who graduates this year?', '今年、卒業するのは？', '今年谁毕业？'], join: ['Who takes the empty place?', '空いた場所に、だれを迎える？', '空出来的位置给谁？'], stay: ['Everybody stays. Another year together.', '今年はだれも抜けない。もう一年いっしょに。', '今年谁也不走，再一起跑一年。'], yearIn: ['The wind has turned to other legs. The others are a little faster.', '風は別の区間へ。ほかの学校も少し速い。', '风吹到别的路段去了，别的学校也快了一点。'], begin: ['Begin the year', '新しい年へ', '开始新的一年'],
  tenSub: ['Ten legs drawn from every road so far. Seconds won against third place are added up.', 'これまでの道から十区間。三位より何秒速いかを足していく。', '从跑过的路里抽十段，比第三名快多少秒，全加起来。'], tenOver: ['{0} seconds over ten legs', '十区間で {0} 秒', '十段一共 {0} 秒'], best: ['Best: {0}', '最高 {0}', '最好 {0}'],
  pause: ['A short stop', 'ひと休み', '停一下'], goOn: ['Carry on', 'つづける', '继续'], quit: ['Leave for now', 'ここで中断', '先离开'], kept: ['The race is kept leg by leg.', 'レースは一区間ごとに残る。', '比赛按段保存。'], holdM: ['Buttons: hold', '操作：押しつづける', '操作：按住'], tapM: ['Buttons: tap on, tap off', '操作：タップで切りかえ', '操作：点一下切换'],
  end1: ['Four and a half kilometres, the last half of it uphill.', '四キロ半。後ろ半分は、のぼり。', '四公里半，后一半是上坡。'], end2: ['Badly woven, the sash held.', '織り目はばらばらでも、襷は切れなかった。', '织得乱七八糟，可是带子没有断。'], end3: ['Next year, then.', 'じゃあ、来年。', '那就明年见。'], fin: ['Winter Sash', '冬の襷', '冬之襷'],
  keys: ['Push: hold the right side, → or Space, gamepad A\nEase: hold the left side, ←, gamepad B\nLanes: swipe or ↑ ↓, stick\nSprint: tap the button, Enter, gamepad X\nPause: Esc, gamepad Y', '上げる：右がわ、→ かスペース、ゲームパッド A\nゆるめる：左がわ、←、ゲームパッド B\n列をうつる：上下にはらう、↑ ↓、スティック\nスパート：ボタン、Enter、ゲームパッド X\n一時停止：Esc、ゲームパッド Y', '赶：按住右半边、→ 或空格、手柄 A\n松：按住左半边、←、手柄 B\n换线：上下滑、↑ ↓、摇杆\n冲：点按钮、回车、手柄 X\n暂停：Esc、手柄 Y'],
};
export const HELP: [Words, string][] = [
  [['Hold the right side to push. Pushing spends breath, and the red sash below grows shorter. Let go and the runner keeps a steady pace.', '右がわを押すとペースが上がり、息がへって、下の赤い襷が短くなる。はなせば、いつもの速さにもどる。', '按住右边就赶，气会用掉，下面的红带子变短。松开手，就回到稳的速度。'], 'push'],
  [['One step behind somebody, in the same lane, you run faster for the same effort. If they are too slow, change lanes and look for the next one.', '同じ列で、人の一歩うしろにつくと、同じ力で速く走れる。おそい人なら、列をうつって次の人へ。', '在同一条线上，跟在别人身后一步，同样的力气跑得更快。他太慢，就换线去找下一个人。'], 'behind'],
  [['Uphill, breath buys the most time. Downhill, ease off and it comes back fastest. In the last 400 metres, sprint.', 'のぼりで使う息が、いちばん時間をちぢめる。くだりは力をぬいて息をもどす。最後の四百メートルはスパート。', '上坡时，同样的气换来的时间最多；下坡松一口，气回得最快。最后四百米，冲。'], 'hill'],
];
export const PLACENAMES: Words[] = [['River Bank Trial', '川べり記録会', '河堤记录会'], ['Three Schools Relay', '田んぼ三校駅伝', '田边三校赛'], ['Harbour Cup', '港カップ', '港口杯'], ['County Heats', '県予選', '县预选'], ['Tea Hill Round', '茶山めぐり', '茶山环道'], ['County Final in Rain', '雨の県決勝', '雨中的县决赛'], ['Coast Road Relay', '海岸駅伝', '海岸大赛'], ['Snow Country Invitational', '雪国招待駅伝', '雪国邀请赛'], ['National Heats', '全国予選', '全国预选'], ['The Winter Sash', '冬の襷', '冬之襷']];
export const NAMES: Record<Id, Words> = { hatsu: ['Hatsu', '初', '阿初'], umi: ['Umi', '海', '海姐'], gaku: ['Gaku', '岳', '小岳'], suzu: ['Suzu', '鈴', '小铃'], mei: ['Mei', '芽依', '芽依'], sora: ['Sora', '空', '小空'], kei: ['Kei', '慧', '阿慧'], nana: ['Nana', '奈々', '奈奈'] };
export const TRAIT: Record<Id, Words> = { hatsu: ['Starts fast: the first 400 m cost no breath. Dislikes running behind.', '出だしが速い。最初の四百は息を使わない。うしろにつくのは苦手。', '起步快，头 400 米赶不费气；不爱跟在别人后面。'], umi: ['The wind hardly slows her. Hills do.', '風にはほとんど負けない。のぼりは少し苦手。', '不怕风，上坡吃点亏。'], gaku: ['Climbs: loses only half as much uphill.', 'のぼりに強い。遅れは人の半分。', '会爬坡，上坡只吃一半的亏。'], suzu: ['Quick downhill, clever at running behind.', 'くだりが速く、人のうしろを走るのがうまい。', '下坡快，也会跟跑。'], mei: ['The deepest breath, and the last 400 m. Slow to change lanes.', '息がいちばん長く、最後の四百に強い。列をうつるのは遅い。', '气最长，最后四百米最有劲；换线慢。'], sora: ['Fast on the flat, light in the wind.', '平地が速く、風にも軽い。', '平路快，风里也轻。'], kei: ['Hills up and down, by the book.', 'のぼりもくだりも、教科書どおり。', '上坡下坡都稳，照书上来的。'], nana: ['Nobody runs behind others so well.', 'うしろを走らせたら、いちばん。', '跟在别人后面，没人比得过。'] };
export const WORKNAMES: Record<Work, Words> = { long: ['Long run', '長い距離', '长跑'], fast: ['Fast & slow', '緩急走', '快慢跑'], up: ['Uphill', 'のぼり坂', '上坡'], down: ['Downhill', 'くだり坂', '下坡'], pair: ['In a pair', 'ふたり走', '结伴跑'], wind: ['Headwind', '向かい風', '顶风跑'], rest: ['Rest', '休む', '歇'] };
export const WORKDO: Record<Work, Words> = { long: ['Faster steady pace', 'いつもの速さが上がる', '稳的速度变快'], fast: ['More breath', '息が長くなる', '气更长'], up: ['Loses less uphill', 'のぼりの遅れがへる', '上坡少吃亏'], down: ['Quicker downhill', 'くだりが速くなる', '下坡更快'], pair: ['More from running behind. Two runners, two slots.', 'うしろを走るのがうまくなる。ふたりで二回ぶん。', '跟跑更省力。两个人，占两格。'], wind: ['Loses less in the wind', '風の遅れがへる', '风里少吃亏'], rest: ['Tiredness −3', '疲れ −3', '疲劳 −3'] };
export const TEAMNAMES: Words[] = [['Hokuryo', '北陵', '北陵'], ['Minase', '水瀬', '水濑'], ['Shinonome', '東雲', '东云'], ['Kuromatsu', '黒松', '黑松'], ['Aoba', '青葉', '青叶'], ['Shiomi', '潮見', '潮见'], ['Shirakashi', '白樫', '白樫']];

/** Said after a race that went well, one for each race; year after year they move on by three. */
export const AFTER: [string, Words][] = [
  ['hatsu', ['He was in front of me. So I passed him. Was that wrong?', '前にいたから抜きました。だめでした？', '他在我前面，我就超过去了。不对吗？']],
  ['shima', ["Rest is training that doesn't look like it.", '休むのも練習です。見た目が違うだけで。', '歇着也是训练，只是看上去不像。']],
  ['umi', ["Wind's only air that's late for something.", '風なんて、急いでる空気だよ。', '风嘛，就是赶时间的空气。']],
  ['mashiro', ['You were behind me for two kilometres. I could hear you deciding.', '二キロもうしろにいたね。迷ってる足音がした。', '你在我后面跟了两公里，我听得出你在犹豫。']],
  ['granny', ['I dropped a stitch at the tea hill. Then another. Good race.', '茶山で目をひとつ落とした。もうひとつ落とした。いい競走だった。', '到茶山那儿漏了一针，后来又漏一针。跑得好。']],
  ['gaku', ['Rain only means fewer people to look at.', '雨の日は、人が少なくていいです。', '下雨嘛，看的人少，挺好。']],
  ['mashiro', ['That sash is badly woven. I like it.', 'その襷、織り目がばらばら。好きだな。', '那条带子织得真乱，我喜欢。']],
  ['suzu', ['Downhill my feet just agree with the mountain.', 'くだりは、足と山の意見が合うんです。', '下坡的时候，脚和山想的一样。']],
  ['shima', ['I have no formula for the last four hundred metres.', '最後の四百に、公式はありません。', '最后四百米，我没有公式。']],
  ['mashiro', ['Next year, then.', 'じゃあ、来年。', '那就明年见。']],
];
/** Fifteen small scenes, three for each of the first five: three races run, six trainings, in the first two on their own leg. */
export const STORIES: Partial<Record<Id, [string, Words][][]>> = {
  hatsu: [
    [['hatsu', ['My legs left before I did.', '足が先に出ちゃったんです。', '腿比我先跑出去了。']], ['shima', ['Then teach your legs to count to four hundred.', 'では、足に四百まで数えさせましょう。', '那就教你的腿数到四百。']], ['hatsu', ['They only know "one".', '足は「一」しか知りません。', '它们只会数“一”。']]],
    [['umi', ['You ran behind me the whole way today.', '今日はずっと、うしろにいたね。', '今天你一路都跟在我后面。']], ['hatsu', ['I counted the stitches on your shirt. Eighty-two.', 'シャツの縫い目を数えてました。八十二。', '我在数你衣服上的针脚，八十二针。']], ['umi', ['So that is how you hold still.', 'そうやって我慢してたのか。', '原来你是这样忍住的。']]],
    [['hatsu', ['I can wait. I hate it, but I can.', '待てます。きらいだけど、待てます。', '我能等。不喜欢，但能等。']], ['granny', ['Waiting is half of weaving, too.', '織るのも、半分は待つことさ。', '织布也一样，一半是等。']]],
  ],
  umi: [
    [['umi', ["Stand behind me. I'm wide.", 'うしろにおいで。わたし、幅あるから。', '站我后面，我挡得住。']], ['mei', ['It is quiet back here.', 'ここ、静かですね。', '这后面好安静。']]],
    [['umi', ['At home we dry fish in this wind.', 'うちじゃ、この風で魚を干すんだ。', '在我们家，这种风是拿来晒鱼的。']], ['suzu', ['And you?', '海さんは？', '那你呢？']], ['umi', ['I am still a bit damp.', 'わたしは、まだ生乾き。', '我还没干透。']]],
    [['umi', ['This is my last winter with you lot. Run properly.', 'みんなと走る最後の冬だ。ちゃんと走りな。', '这是我和你们跑的最后一个冬天，好好跑。']], ['hatsu', ['Then I will run slowly, so that it lasts.', 'じゃあ、ゆっくり走ります。長くなるように。', '那我慢点跑，让它长一些。']], ['umi', ['Do not you dare.', 'こら。', '你敢。']]],
  ],
  gaku: [
    [['gaku', ['I live up there. School is downhill, home is not.', '家は、あの上です。行きはくだり、帰りはのぼり。', '我家在那上面。上学下坡，回家上坡。']], ['shima', ['Four hundred metres of climb a day. I have checked.', '一日に四百メートルのぼる計算です。確かめました。', '每天爬四百米，我算过。']]],
    [['suzu', ['Why do you never take off that cap?', 'その帽子、どうしていつも？', '你怎么从来不摘帽子？']], ['gaku', ['It was my brother\'s. He ran leg two.', '兄のです。二区を走ってました。', '是我哥的，他以前跑第二段。']], ['suzu', ['Then it knows the way.', 'じゃあ、道を知ってるんだ。', '那它认得路。']]],
    [['gaku', ['On the hill somebody shouted my name. Not my brother\'s. Mine.', '坂で、だれかが名前を呼んだんです。兄のじゃなくて、ぼくの。', '坡上有人喊名字，喊的不是我哥，是我。']]],
  ],
  suzu: [
    [['suzu', ['I have the slowest time in the team. I looked.', 'わたしがいちばん遅いんです。表を見ました。', '队里我最慢，我看过表了。']], ['shima', ['On the flat. The world is not flat.', '平地では、です。世界は平らではありません。', '那是平路。世界不是平的。']]],
    [['suzu', ['When I follow someone I can tell when they will tire. Their shoulders say it first.', 'うしろを走ると、疲れるのがわかるんです。先に肩が言うから。', '跟在后面，我知道他什么时候会累，肩膀先说出来。']], ['hatsu', ['What do mine say?', '私の肩は？', '我的肩膀说什么？']], ['suzu', ['"Out of the way."', '「どいて」って。', '说“让开”。']]],
    [['suzu', ['I passed four people going down. I said sorry to each of them.', 'くだりで四人抜きました。四人とも、すみませんって言いました。', '下坡我超了四个人，跟每个人都说了对不起。']], ['umi', ['Good. Next time, five sorries.', 'よし。次は五回あやまりな。', '好，下回说五个。']]],
  ],
  mei: [
    [['mei', ['I do not like the crowd at the start.', 'スタートの人混みが、こわいです。', '起跑的时候人多，我怕。']], ['umi', ['Then we bring you the sash when it is quiet.', 'じゃあ、静かになってから襷を持っていくよ。', '那等安静了，我们再把带子送到你手里。']]],
    [['mei', ['I had some breath left and gave it to the bridge.', '息が残ったので、橋にあげてきました。', '气还剩一点，我留给那座桥了。']], ['shima', ['The bridge is not in our team.', '橋は、うちの部員ではありません。', '桥不是我们队的。']]],
    [['mei', ['In the last bit I could hear all four of you. You were not even there.', '最後のところで、四人の声が聞こえたんです。だれもいないのに。', '最后那一段，我听见你们四个的声音，可是你们根本不在。']], ['granny', ['It is in the weave, child.', '織りこんであるんだよ。', '都织在里面了，孩子。']]],
  ],
};
