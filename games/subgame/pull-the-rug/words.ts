// Every word of the game: English, Japanese, Chinese, each written for itself.
export type Line = [string, string, string];
export const WORDS: Record<string, Line> = {
  title: ['Pull the Rug', 'じゅうたん返し', '抽地毯的人'],
  sub: ['A butler never touches a guest.', '執事は、お客様に触れません。', '管家从不碰客人'],
  go: ['Good evening', '開宴', '开门迎客'], on: ['On duty', 'つづきから', '接着当班'], help: ['House rules', '館の心得', '管家守则'],
  rooms: ['Ten rooms, all still lit', '明かりの消えない十の部屋', '十间屋，灯都还亮着'], quiet: ['The house is quiet', '館は静かになった', '整座宅子都静了'],
  shop: ['Pantry', '配膳室', '储物间'], long: ['Endless ball', '終わらない舞踏会', '散不了的舞会'], morning: ['The morning after', '翌朝', '第二天早上'],
  enter: ['Go in', '入る', '进屋'], pack: ['Pick three rugs', '敷物を三枚えらぶ', '挑三卷地毯'], twice: ['No more than two of a kind', '同じものは二枚まで', '同一种最多两卷'], full: ['Three are all you can carry', '三枚で手いっぱい', '背上只放得下三卷'], fewer: ['You can carry three', '三枚まで持てます', '还能再背一卷'],
  shut: ['That door is still locked', 'その扉はまだ開かない', '这扇门还锁着'], secs: ['{0} s', '{0}秒', '{0} 秒'], best: ['{0} at one pull', '一度に{0}名', '一抽 {0} 位'], bellHow: ['Empty in under {0} s: silver bell', '{0}秒以内で銀の鈴', '{0} 秒内清空，得银铃'],
  lay: ['Roll out', '敷く', '铺'], pull: ['Pull!', '引く！', '抽！'], waves: ['{0} of {1}', '{0}/{1}', '{0}/{1}'], sent: ['{0} gone', '{0}名', '{0} 位'],
  // The first evening
  t1: ['Roll out a rug toward the door', '扉に向けて敷物を敷く', '朝门口铺一卷地毯'], t1b: ['Tap here', 'ここを押す', '点这里'], t1k: ['Press Space', 'スペースキー', '按空格'], t1p: ['Press A', 'Ａボタン', '按 A'],
  t2: ['Let them come to you', '向こうから来ます', '等他们自己走过来'], t3: ['Both of them are on it. Pull!', '二人とも乗りました。引く！', '两位都踩上来了，抽！'],
  t4: ['Off they go. More at once is better', 'お帰りです。まとめて引くほど効きます', '请回吧。一次踩上来的人越多越灵'],
  t5: ['Drag anywhere to walk', '画面をなぞると歩きます', '在屏幕上拖动就能走'], t5k: ['Walk with the arrow keys', '矢印キーで歩きます', '用方向键走路'], t5p: ['Walk with the left stick', '左スティックで歩きます', '用左摇杆走路'],
  // What is new in each room
  n1: ['A pillar hurts more than a wall', '壁より柱のほうが痛い', '撞柱子比撞墙更管用'], n2: ['Two doors. Walk around and gather them', '扉は二つ。歩き回って集めましょう', '两扇门。绕着走，把人引到一处'],
  n3: ['The big one needs company to fall hard', '大きな方は、連れと一緒に滑らせる', '大块头要跟别人挤在一起滑才管用'], n4: ['Hasty ones run straight at you', 'せっかちさんは、まっすぐ走ってきます', '急性子会直奔你来'],
  n5: ['Cushions: only a real knock counts', 'クッション持ちは、強くぶつけないと帰らない', '抱靠垫的，撞狠了才算数'], n6: ['No pillars here. Let them hit each other', '柱がない。お客同士をぶつけましょう', '这里没有柱子，让他们互相撞'],
  n7: ['Four doors. Keep one rug behind you', '扉は四つ。背中側にも一枚', '四扇门。背后也留一卷'], n8: ['Big ones and cushions together', '大きな方とクッションが一緒です', '大块头和靠垫一起来了'], n9: ['The host will not go to bed', 'ご主人が寝てくれません', '主人自己也不肯睡'], n10: ['An empty room winds the clock on by {0} s', '部屋が空くと時計が{0}秒もどる', '清空一拨，钟往回拨 {0} 秒'],
  // During the evening
  four: ['Four! Good night, all.', '四名様、おやすみなさい。', '四位，晚安'], five: ['Five! Mind the step.', '五名様、足もとにお気をつけて。', '五位，慢走'], six: ['Six at once!', '六名様、まとめて！', '六位，一起走'], more: ['{0}! The whole dance floor!', '{0}名様、フロアごと！', '{0} 位！舞池都空了'],
  mind: ['Mind the glasses!', 'グラスが！', '当心杯子！'], host0: ["It's my house!", 'わしの家だぞ！', '这是我家！'], host1: ['Now I have wheels!', 'こんどは車輪つきだ！', '这回我有轮子！'], wind: ['+{0} s', '＋{0}秒', '+{0} 秒'],
  // The end of it
  clear: ['Lights out.', '消灯。', '关灯'], midnight: ["Midnight. They're still here.", '零時。まだいらっしゃる。', '十二点了，人还在'], dropped: ['No glasses left.', 'グラスがなくなりました。', '杯子全没了'],
  again: ['Again', 'もう一度', '再来一次'], next: ['Next door', '次の扉', '下一扇门'], doors: ['Corridor', '廊下', '回走廊'], later: ['Cook sets the clock back {0} s and finds one more glass', '料理長が時計を{0}秒もどし、グラスを一つ出してくれた', '厨娘把钟拨慢了 {0} 秒，又找出一只杯子'], still: ['Cook has done what she could: {0} s more', '料理長の助けは{0}秒まで', '厨娘已经帮到头了：多 {0} 秒'],
  tip: ['Tip', '心づけ', '小费'], fast: ['Before the bell', '鈴より早く', '手脚快'], time: ['Time', 'かかった時間', '用时'], most: ['Best pull', '一度に', '一抽最多'], people: ['{0}', '{0}名', '{0} 位'], silver: ['Silver bell', '銀の鈴', '银铃'], longEnd: ['{0} guests sent home', '{0}名を見送った', '送走了 {0} 位'], record: ['Best yet', '新記録', '新纪录'], bestIs: ['Best {0}', '最高 {0}', '最多 {0}'],
  pause: ['One moment', '少々お待ちを', '稍等片刻'], resume: ['Carry on', 'つづける', '继续'], leave: ['Leave the room', '部屋を出る', '离开这间屋'],
  // Pantry
  glass: ['One more glass', 'グラスを一つ追加', '多一只杯子'], glassT: ['on the tray', 'トレイに載せる', '托盘上多一只'], wax: ['Floor wax', '床用ワックス', '地板蜡'], waxT: ['they slide a fifth farther', '二割よけいに滑る', '滑得远两成'], cord: ['Leather cord', '革ひも', '细皮绳'], cordT: ['rugs unroll a fifth faster', '二割早く広がる', '铺得快两成'], fringe: ['Heavy fringe', '重い房飾り', '重流苏'], fringeT: ['bumping into each other counts more', 'ぶつかり合いがよく効く', '人撞人更管用'], soles: ['Soft soles', '柔らかい靴底', '软底鞋'], solesT: ['you walk a little faster', '少し早く歩ける', '走路快一点'], done: ['All three', '三つとも', '齐了'], poor: ['Not enough tips yet', '心づけが足りない', '小费还不够'],
  // The morning
  m1: ['The host comes with a tray of his own. “I was told there was dancing.”', 'ご主人が自分でお茶を運んできた。「踊っていたそうだな」', '主人自己端着茶来了。“听说昨晚有人跳舞？”'], m2: ['“The keys are yours. And the big carpet in the hall… I have always wondered.”', '「鍵は君のものだ。それと大広間の敷物だが、ずっと気になっていてな」', '“钥匙归你了。还有大厅那块最大的地毯……我一直想知道。”'], m3: ['Go on. Once.', 'どうぞ。一度だけ。', '抽吧，就这一次'], m4: ['Nobody was there. It was wonderful.', '誰もいない。すばらしかった。', '屋里一个人也没有，真痛快'], close: ['Close the curtains', 'カーテンを閉める', '拉上窗帘'], opened: ['The endless ball is open: down the corridor', '廊下の奥に「終わらない舞踏会」が開いた', '走廊尽头开了一扇新门：散不了的舞会'],
};
export const RUGNAMES: Record<string, [Line, Line]> = {
  mat: [['Doormat', '玄関マット', '门垫'], ['Down in a blink, holds two', 'すぐ敷ける。二人まで', '一眨眼就铺好，站两个人']],
  runner: [['Runner', '廊下用', '走廊毯'], ['Long and narrow, slides far', '細長く、遠くまで滑る', '又窄又长，滑得最远']],
  square: [['Square', '四角', '方毯'], ['Good for most evenings', 'たいていの夜はこれで', '大多数时候都好用']],
  long: [['Long rug', '長方形', '长毯'], ['Wide and long, for halls', '広い部屋向き', '适合宽敞的大厅']],
  big: [['Great rug', '大判', '大毯'], ['Holds a crowd, slow to unroll', '大勢乗れるが、敷くのが遅い', '站得下一大群，铺得慢']],
};
export const ROOMNAMES: Line[] = [
  ['Entrance', '玄関', '门厅'], ['Long Corridor', '長い廊下', '长走廊'], ['Two Doors', '二つ扉の間', '两扇门'], ['Fat Kitchen', '大きな台所', '胖厨房'], ['Stair Landing', '踊り場', '楼梯口'],
  ['Cushion Room', 'クッションの間', '靠垫厅'], ['Ballroom', '舞踏の間', '舞池'], ['Four Doors', '四つ扉の間', '四扇门'], ['Back Kitchen', '勝手口', '厨房后门'], ['Great Hall', '大広間', '大客厅'],
];
export const GUESTNAMES: Record<string, Line> = { plain: ['guest', 'お客', '客人'], large: ['big one', '大きな方', '大块头'], hasty: ['hasty one', 'せっかち', '急性子'], pillow: ['cushion', 'クッション', '抱靠垫的'], host: ['the host', 'ご主人', '主人'], chair: ['host on wheels', '車輪のご主人', '坐轮椅沙发的主人'] };
/** What they say on their way out. */
export const BYE: Line[] = [
  ['Lovely floor.', 'いい床でした。', '地板真不错。'], ['I seem to be going.', 'どうやら、帰るようです。', '我好像是要回家了。'], ['Same time next year?', '来年も同じ頃に？', '明年还是这个时候？'], ['My compliments to the carpet.', '絨毯によろしく。', '替我向地毯问好。'],
  ['Was that a waltz?', '今のはワルツ？', '刚才那是圆舞曲吗？'], ['I meant to do that.', 'わざとですよ。', '我是故意的。'], ['Whee. I mean, good night.', 'ひゃあ。いえ、おやすみ。', '哇哦。我是说，晚安。'], ['Is it late?', 'もう遅い時間？', '已经很晚了吗？'], ['Please thank the pillar.', '柱にお礼を。', '替我谢谢那根柱子。'], ['My hat went first.', '帽子が先に帰った。', '我的帽子先走了。'],
];
/** The pages of the house rules: words, then the key words of the picture beside them. */
export const HELP: [Line, string][] = [
  [['Never touch a guest. Move what is under them.', 'お客様には触れない。動かすのは、足の下のもの。', '不碰客人，只动他们脚下的东西。'], 'touch'],
  [['One button: far from a rug it rolls one out toward the nearest guest, at the end of a rug it pulls.', 'ボタンは一つ。敷物から離れていれば、近いお客へ向けて敷く。端に立っていれば、引く。', '只有一个键：离毯子远，就朝最近的客人铺一卷；站在毯子一头，就抽。'], 'button'],
  [['They slide away from you. The more slide together, the harder each one falls. Walls and pillars help.', 'お客はあなたと反対へ滑る。一緒に滑る人が多いほどよく効く。壁や柱も手伝ってくれる。', '人往你的反方向滑。一起滑的人越多，每个人摔得越重。墙和柱子也帮忙。'], 'slide'],
  [['Whoever holds you gets a dance, and you lose a glass. Step away when the red ring closes.', 'つかまると一曲踊らされ、グラスを一つ失う。赤い輪が出たら離れること。', '被搂住就得陪跳一圈，少一只杯子。看见红圈就走开。'], 'dance'],
  [['Send everybody home before midnight. Tips buy better things in the pantry.', '零時までに全員お見送り。心づけで、配膳室の道具がよくなる。', '钟敲响以前把人全部送走。小费可以在储物间换好东西。'], 'clock'],
];
export const HELPKEYS: Line = ['Drag to walk, tap to roll out or pull. Keys: arrows, Space, X for the next rug, Esc. Gamepad: stick, A, X, B.', 'なぞって歩く、軽く押して敷く・引く。キー：矢印、スペース、Ｘで次の敷物、Esc。パッド：スティック、Ａ、Ｘ、Ｂ。', '拖动走路，轻点铺或抽。键盘：方向键、空格，X 换一卷，Esc 暂停。手柄：摇杆、A、X、B。'];
