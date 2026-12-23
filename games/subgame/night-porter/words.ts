// Seven Keys Till Dawn, the words of buttons, hints and panels in English, Japanese and Chinese. The longer texts are in story.ts.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = readonly [en: string, ja: string, zh: string];
export const pick = (l: Line, lang: Lang): string => l[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

/** # is replaced by a number or a name. */
export const WORDS: Record<string, Line> = {
  title: ['Seven Keys Till Dawn', '夜明けまで、七つの鍵', '七把钥匙到天亮'],
  subtitle: ['One night at the Hotel Alderhorn', 'ホテル・アルダーホルンの一夜', '奥德霍恩旅馆的一夜'],
  start: ['Begin the night', '夜勤をはじめる', '开始值夜'], resume: ['Back on duty', 'つづきから', '继续值夜'], settings: ['Settings', '設定', '设置'], ears: ['Best with headphones. Nothing here will startle you with noise.', 'ヘッドホン推奨。大きな音で驚かすことはありません。', '建议戴耳机。游戏里不会突然发出巨响。'],
  choose: ['Which night?', 'どの夜にしますか', '选哪一夜？'], back: ['Back', '戻る', '返回'], on: ['on', 'オン', '开'], off: ['off', 'オフ', '关'],
  easy: ['Quiet night', '静かな夜', '平静的夜'], normal: ['Long night', '長い夜', '漫长的夜'], hard: ['Darkest night', 'いちばん暗い夜', '最黑的夜'],
  easyText: ['Fewer things go wrong. The bell names the rooms you missed.', '異変は少なめ。見落とした部屋をベルが教えてくれます。', '出错的地方较少，铃会告诉你漏了哪个房间。'],
  normalText: ['The bell tells you only the floor. The house forgives some mistakes.', 'ベルが教えるのは階だけ。少しの失敗は許されます。', '铃只告诉你在哪一层，出一些差错还能挽回。'],
  hardText: ['The bell says only whether all is well. The house forgives little.', 'ベルは良し悪しだけを告げます。失敗はほとんど許されません。', '铃只说有没有问题，几乎不容出错。'],
  turnSpeed: ['Turning speed', '見まわす速さ', '转头速度'], bob: ['Swaying walk', '歩くときの揺れ', '走路晃动'],
  paused: ['A short rest', 'ひとやすみ', '歇一会儿'], go: ['Go on', 'つづける', '继续'], again: ['From the last bell', '前のベルから', '从上次摇铃重来'], leave: ['Title', 'タイトルへ', '回到标题'], book: ['House book', '宿の帳面', '旅馆手册'],
  click: ['Click to go on', 'クリックでつづける', '点一下继续'],
  // The heading at the upper left, and what lies in the hand.
  hour: ['# o’clock', '#時', '#点'], evening: ['Before the night: put the house in order', '夜の前に：宿をととのえる', '入夜之前：把旅馆收拾妥当'], rounds: ['Walk the rounds. What is not as it should be?', '見回り。いつもと違うところは？', '巡夜。哪里和平时不一样？'], ring: ['All done. Ring the bell on the desk.', '終わったら受付のベルを鳴らす', '都做好了，去按柜台上的铃'],
  bring: ['Bring it to its owner’s bedside', '持ち主の枕元へ届ける', '放到失主的床头去'], guestsWait: ['The guests are waiting at the desk', '受付でお客様がお待ちです', '客人们在柜台等候'],
  // The five things of the first hour.
  c_fire: ['Light the fire in the lounge', '談話室の暖炉に火を入れる', '点燃休息室的炉火'], c_bolt: ['Bolt the front door', '玄関にかんぬきをかける', '插好大门的门闩'], c_candle2: ['Put out the candle in the dining room', '食堂のろうそくを消す', '吹灭餐厅里的蜡烛'],
  c_nightlamp3: ['Put out the lamp in room 3', '3号室のあかりを消す', '关掉3号房的台灯'], c_seat5: ['Straighten the chair in room 5', '5号室の椅子をもどす', '把5号房的椅子放回原位'],
  // What a hand would do.
  a_door_open: ['Open the door', 'ドアを開ける', '开门'], a_door_shut: ['Shut the door', 'ドアを閉める', '关门'],
  a_lamp_on: ['Light the lamp', 'あかりをつける', '开灯'], a_lamp_off: ['Put out the lamp', 'あかりを消す', '关灯'],
  a_bed: ['Make the bed', 'ベッドをととのえる', '铺好床'], a_wardrobe_open: ['Open the wardrobe', '衣装だんすを開ける', '打开衣柜'], a_wardrobe_shut: ['Shut the wardrobe', '衣装だんすを閉める', '关上衣柜'],
  a_mirror: ['Turn the mirror back to the window', '鏡を窓へ向ける', '把镜子转回朝窗'], a_window_open: ['Open the window', '窓を開ける', '开窗'], a_window_shut: ['Shut the window', '窓を閉める', '关窗'],
  a_seat: ['Put the chair back', '椅子をもどす', '把椅子放回去'], a_chair: ['Turn the armchair back', '肘掛け椅子をもどす', '把扶手椅摆回去'], a_art: ['Straighten the picture', '絵をまっすぐに直す', '把画摆正'],
  a_fire_on: ['Light the fire', '火を入れる', '点燃炉火'], a_fire_off: ['Cover the fire', '火を落とす', '压灭炉火'], a_radio_on: ['Switch the radio on', 'ラジオをつける', '打开收音机'], a_radio_off: ['Switch the radio off', 'ラジオを消す', '关掉收音机'],
  a_clock: ['Set the clock going', '時計を動かす', '让座钟重新走'], a_bolt_shut: ['Bolt the door', 'かんぬきをかける', '插上门闩'], a_bolt_open: ['Draw the bolt', 'かんぬきを外す', '拉开门闩'],
  a_trunk: ['Take the trunk back down', 'トランクを玄関へもどす', '把行李箱搬回大厅'], a_piano_open: ['Open the piano', 'ピアノのふたを開ける', '打开琴盖'], a_piano_shut: ['Close the piano', 'ピアノのふたを閉じる', '合上琴盖'],
  a_candle_on: ['Light the candle', 'ろうそくをともす', '点上蜡烛'], a_candle_off: ['Put out the candle', 'ろうそくを消す', '吹灭蜡烛'], a_hat: ['Hang up the hat', '帽子を片づける', '把帽子挂起来'],
  a_table: ['Lay it on the bedside table', '枕元の台に置く', '放到床头柜上'], a_bell: ['Ring the bell', 'ベルを鳴らす', '按铃'], a_lift: ['Take the lift', 'エレベーターに乗る', '乘电梯'],
  a_knock: ['Somebody knocks from inside', '中から誰かがノックしている', '里面有人在敲门'], a_shoes: ['Shoes before the door', 'ドアの前に靴がある', '门口有一双鞋'], a_phone: ['The telephone', '電話が鳴っている', '电话在响'], a_name: ['A fresh name in the register', '宿帳に新しい名前', '登记簿上多了一个新名字'],
  a_laid: ['A place is laid for one', 'ひとり分の食器が並んでいる', '桌上摆好了一人份的餐具'], a_blank: ['A door without a number', '番号のないドア', '一扇没有门牌的门'], a_ball: ['A ball', 'ボールがある', '一个皮球'], a_guest: ['Somebody is standing there', '誰かが立っている', '有人站在那里'],
  a_leave: ['Go out into the snow', '雪の中へ出ていく', '走进雪里'], take: ['Take it', '拾う', '捡起来'],
  // The lift.
  whichFloor: ['Which floor?', '何階へ？', '去几楼？'], floor0: ['Ground floor', '1階　ロビー', '1楼　大厅'], floor1: ['First floor: rooms 1 to 4', '2階　1～4号室', '2楼　1至4号房'], floor2: ['Second floor: rooms 5 to 7', '3階　5～7号室', '3楼　5至7号房'],
  // The bell.
  bellTitle: ['The bell', '受付のベル', '柜台的铃'], bellWell: ['The house is still. All is as it should be.', '宿は静かです。すべて、あるべき姿です。', '旅馆很安静，一切如常。'],
  bellLeft: ['# things in this house are not as they should be.', '宿の中で、#か所がいつもと違います。', '旅馆里还有 # 处不对。'], bellOne: ['One thing in this house is not as it should be.', '宿の中で、一か所がいつもと違います。', '旅馆里还有 1 处不对。'],
  bellWhere: ['Look here: #', 'この場所をもう一度：#', '再去看看：#'], bellHard: ['Something in this house is not as it should be.', '宿のどこかが、いつもと違います。', '旅馆里有什么地方不对。'],
  bellFirst: ['Finish the evening list first. It stands at the upper left.', '先に左上の仕事を終わらせましょう。', '请先做完左上角的几件事。'], bellLost: ['Something that belongs to a guest is still lying about.', 'お客様の忘れ物が、まだどこかにあります。', '还有一件客人的失物没有找到。'], bellHand: ['You are still carrying something that belongs to a guest.', 'お客様の忘れ物を、まだ手に持っています。', '你手里还拿着客人的东西。'],
  pass: ['Let the hour pass', '次の時刻へ', '等到下一个钟点'], passAnyway: ['Let it pass all the same', 'それでも次の時刻へ', '就这样到下一个钟点'], search: ['Look again', 'もう一度見て回る', '再去看看'], warn: ['Whatever is left wrong makes the house uneasy.', '見すごすほど、宿は落ち着きをなくします。', '放着不管，旅馆会越来越不安。'],
  // Short messages.
  right: ['Better so.', 'これでよし。', '这样就对了。'], wrongNow: ['It has grown colder.', '空気が冷たくなった。', '周围更冷了。'], notHere: ['This is not the owner’s room. Look in the house book under “Guests”.', '持ち主の部屋ではないようです。帳面の「お客様」を見てみましょう。', '失主住的不是这间。翻翻手册里的“客人”。'], whichThing: ['What do you lay down?', 'どれを置きますか', '放下哪一件？'],
  saved: ['The bell marks the hour. Your night is kept.', 'ベルが時を刻みました。ここまでを記録しました。', '铃声报时，进度已保存。'], uneasy1: ['The house is restless.', '宿がざわついている。', '旅馆有些不安。'], uneasy2: ['The house is very restless. Your lamp burns low.', '宿がひどくざわついている。あかりが暗い。', '旅馆非常不安，你的灯也暗了。'],
  close: ['Close', '閉じる', '合上'], next: ['Turn the page', 'めくる', '翻页'],
  // The house book.
  t_plan: ['Plan', '見取り図', '平面图'], here: ['You are here', '現在地', '你在这里'], lift: ['lift', 'EV', '电梯'], arrive: ['Snow since noon. The last guests have left…', '昼からの雪。最後のお客様が発ちました……', '中午起一直在下雪，最后一批客人走了……'],
  t_rules: ['House rules', '宿の決まり', '店规'], t_order: ['How it should be', 'いつもの姿', '平时的样子'], t_guests: ['Guests', 'お客様', '客人'], newRule: ['New in the house book', '帳面に書き足されていた', '手册里多了一条'],
  // The last hour.
  whichKey: ['Which key do you give?', 'どの鍵を渡しますか', '给哪一把钥匙？'], room: ['Room #', '#号室', '#号房'], looksUp: ['The guest looks at the key and nods.', 'お客様は鍵を見て、うなずいた。', '客人看了看钥匙，点了点头。'], looksDown: ['The guest looks at the key for a long time and takes it without a word.', 'お客様は鍵を長いあいだ見つめ、黙って受け取った。', '客人看了钥匙很久，一言不发地收下了。'],
  // The ends.
  e_dawn: ['Checked out', 'お見送り', '退房'], e_stay: ['Until next winter', 'また次の冬に', '明年冬天再见'], e_eight: ['The eighth key', '八つ目の鍵', '第八把钥匙'], e_down: ['Down the road', '雪道を下りて', '下山'],
  leaveSure: ['Leave the house now, in the middle of the night? Then nobody waits here any more.', '夜のさなかに、宿を出ていきますか。もう誰も、ここで待っていないことになります。', '真的要在半夜离开吗？那样，这里就再没有人等候了。'], leaveYes: ['Leave', '出ていく', '离开'], leaveNo: ['Stay on duty', '夜勤をつづける', '留下值夜'],
  tally: ['Set right: #   Missed: $\nBrought home: %/7', '直した：#　見すごした：$\n届けた忘れ物：%/7', '处理妥当：#　漏掉：$\n归还失物：%/7'], endsSeen: ['Endings seen: # of 4', '見た結末：#／4', '看过的结局：#/4'],
  hintDawn: ['Another end is waiting: bring all seven things home and give every guest the right key.', '別の結末もあります。七つの忘れ物をすべて届け、全員に正しい鍵を渡してみましょう。', '还有别的结局：把七件失物全部归还，并给每位客人正确的钥匙。'], hintEight: ['You can go on from the last bell. Ring only when the house is still.', '前のベルからやり直せます。宿が落ち着いてからベルを鳴らしましょう。', '可以从上次摇铃重来。等一切都对了再按铃。'], hintMore: ['Other nights end differently. Try the darkest one.', '別の夜には別の結末が。いちばん暗い夜にも挑んでみましょう。', '换一夜，结局也会不同。可以试试最黑的夜。'],
};

/** Names of the places, for the bell. */
/** What a new porter is shown at the edge until he has done it once: walking, looking, using, hurrying, the book. */
export const HELP: Record<'keys' | 'touch' | 'pad', Line[]> = {
  keys: [['W A S D  walk', 'W A S D　歩く', 'W A S D　走动'], ['Mouse  look around', 'マウス　見まわす', '鼠标　转头'], ['E  use, open, take', 'E　調べる・開ける・取る', 'E　动手、开门、拿东西'], ['Shift  hurry', 'Shift　急ぐ', 'Shift　快走'], ['B  house book and plan', 'B　帳面と見取り図', 'B　旅馆手册和平面图']],
  touch: [['Stick on the left  walk', '左のスティック　歩く', '左边摇杆　走动'], ['Drag on the right  look around', '右側をなぞる　見まわす', '右边拖动　转头'], ['“Use”  open, take', '「調べる」　開ける・取る', '“动手”　开门、拿东西'], ['“Hurry”  walk faster', '「急ぐ」　早足', '“快走”　走快些'], ['Book above  rules and plan', '右上の本　決まりと見取り図', '右上的书　店规和平面图']],
  pad: [['Left stick  walk', '左スティック　歩く', '左摇杆　走动'], ['Right stick  look around', '右スティック　見まわす', '右摇杆　转头'], ['A  use, open, take', 'A　調べる・開ける・取る', 'A　动手、开门、拿东西'], ['X  hurry', 'X　急ぐ', 'X　快走'], ['Y  house book and plan', 'Y　帳面と見取り図', 'Y　旅馆手册和平面图']],
};
export const PLACES: Record<string, Line> = {
  lobby: ['lobby', 'ロビー', '大厅'], lounge: ['lounge', '談話室', '休息室'], dining: ['dining room', '食堂', '餐厅'], hall0: ['ground floor corridor', '1階の廊下', '1楼走廊'], cloak: ['cloakroom', 'クローク', '衣帽间'], office: ['porter’s room', '番人の部屋', '门房'], linen: ['linen room', 'リネン室', '布草间'],
  hall1: ['first floor corridor', '2階の廊下', '2楼走廊'], alcove1: ['first floor alcove', '2階の窓辺', '2楼窗边'], hall2: ['second floor corridor', '3階の廊下', '3楼走廊'], alcove2: ['second floor alcove', '3階の窓辺', '3楼窗边'],
  room1: ['room 1', '1号室', '1号房'], room2: ['room 2', '2号室', '2号房'], room3: ['room 3', '3号室', '3号房'], room4: ['room 4', '4号室', '4号房'], room5: ['room 5', '5号室', '5号房'], room6: ['room 6', '6号室', '6号房'], room7: ['room 7', '7号室', '7号房'],
  storey0: ['ground floor', '1階', '1楼'], storey1: ['first floor', '2階', '2楼'], storey2: ['second floor', '3階', '3楼'],
};
