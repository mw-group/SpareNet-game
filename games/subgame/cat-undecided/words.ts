// The Cat Has Not Decided, every word in three languages, each written for itself.
export type Lang = 'en' | 'ja' | 'zh';
export type Line = [string, string, string];
export const pick = (line: Line, lang: Lang): string => line[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

export const WORDS: Record<string, Line> = {
  title: ['The Cat\nHasn\'t Decided', 'ねこはまだ\n決めてない', '猫还没决定'],
  subtitle: ['It answers first and hides afterwards', '答えてから、かくれる場所を決めるねこ', '它先回答你，再决定躲在哪'],
  start: ['Knock on the door', 'ドアをノックする', '敲敲门'],
  goOn: ['Next house', 'つぎの家へ', '下一栋'],
  street: ['The street', '通り', '这条街'],
  help: ['How to play', '遊びかた', '怎么玩'],
  turn: ['Be the cat', 'ねこになる', '换你当猫'],
  own: ['Build a house', '家を建てる', '自己盖房子'],
  first: ['Ask until one tail is left. Touch a card', 'しっぽが一本になるまで聞こう。まずカードを', '问到只剩一条尾巴。先点一张卡'],
  pickCard: ['Which question?', 'どれを聞く？', '问哪一句？'],
  tight: ['No question to spare from here on', 'ここからは、むだに聞けない', '从这栋起，一句也浪费不得'],
  flaps: ['This one slips through a cat flap after question 2', 'このねこは二つ聞いたら、となりへ抜けることがある', '这只猫会溜：问完第二句，它能钻一次猫洞'],
  flaps2: ['Slips after question 2 and again after 4', '二つ目と四つ目のあと、となりへ抜ける', '第二句、第四句问完，它都能溜一次'],
  yes: ['Yes', 'はい', '是'], no: ['No', 'いいえ', '不是'],
  nRooms: ['# rooms', '#部屋', '剩 # 间'], oneRoom: ['1 room', '1部屋', '剩 1 间'], noRooms: ['no room', '部屋なし', '没有房间'],
  nParts: ['# can split', '分けるカード#', '# 张分得开'], onePart: ['1 can split', '分けるカード1', '1 张分得开'], found1: ['found', '見つかる', '就找到了'],
  ask: ['Ask', '聞く', '问它'],
  more: ['+1 question', 'もう一回聞ける', '多问一句'],
  slipped: ['It may have slipped next door', 'となりへ行ったかも', '它可能溜到隔壁了'],
  left: ['# questions left', 'あと#回聞ける', '还能问 # 句'], left1: ['One question left', 'あと1回聞ける', '只剩一句了'],
  sneeze: ['The old cat sneezes on one card. That one is right', '年よりのねこが、くしゃみ。そのカードは当たりだ', '老猫对着一张卡打喷嚏，那张是对的'],
  gone: ['It was never there', 'そこにはいなかった', '它压根不在那儿'],
  took: ['and it took a dried fish', 'にぼしも一ぴき、持っていった', '还叼走一条小鱼干'],
  found: ['Nowhere left to choose', 'もう選べない', '它没得选了'],
  awake: ['Eyes wide open: found without help', '目がまんまる。自分だけで見つけた', '眼睛睁圆了：没靠小鱼干'],
  asleep: ['Found with a fish. Its eyes stay shut in the book', 'にぼしで見つけた。目はとじたまま', '靠小鱼干找到的，册子上它闭着眼'],
  again: ['Again', 'もう一度', '再来一次'], next: ['Next house', 'つぎの家', '下一栋'], back: ['Back', 'もどる', '返回'], ok: ['Got it', 'わかった', '知道了'],
  look: ['Look back', 'ふりかえる', '倒着看'], from: ['Ask again from here', 'ここから聞きなおす', '从这句重新问'],
  asked: ['Question #: it said ~', '#つ目：答えは~', '第 # 句：它说“~”'],
  still: ['needs # more', 'あと#回いる', '还差 # 句'], stillNone: ['found', '見つかる', '就找到了'], never: ['never', '分けきれない', '问不出来'], empty: ['no room', '部屋なし', '没有房间'],
  late: ['From here on it was too late: # left', 'ここで手おくれ。残りは#回', '从这句起就来不及了，只剩 # 句'], fine: ['Still in time: # left', 'まだ間に合う。残りは#回', '这句没问错，还剩 # 句'],
  already: ['It was too late before this', 'もう前の質問で手おくれだった', '前面那句就已经来不及了'],
  pause: ['Shh', 'しーっ', '嘘，歇会儿'], resume: ['Go on', 'つづける', '接着问'], restart: ['Start this house again', 'この家をはじめから', '这栋从头来'],
  catHow: ['Answer so that it takes long. You can choose until the last moment', '長く見つからないように答えよう。決めるのは最後でいい', '怎么答能让它问得久？反正你也还没决定'],
  catAsks: ['It asks: ~?', '聞かれた：~？', '它问：~？'], catEnd: ['You held out for # questions', '#回もちこたえた', '你撑了 # 句'], catBest: ['Nobody can do more', 'これより長くは無理', '再久谁也做不到了'], catMore: ['# would be possible', '#回までいける', '其实能撑 # 句'],
  catPick: ['Where do you want to hide?', 'どの家にかくれる？', '想躲在哪栋？'],
  ownNote: ['Choose a thing, then touch rooms', 'ものを選んで、部屋にさわる', '先选东西，再点房间'],
  needs: ['Best play needs # questions', 'いちばん上手で#回', '最聪明也要问 # 句'], cannot: ['These cards cannot find it', 'このカードでは見つからない', '这些卡找不出猫来'], tooMany: ['Ten cards at most', 'カードは十まで', '最多十张卡'],
  code: ['Tell this to a friend', '友だちにつたえよう', '把这个告诉朋友'], enter: ['Enter a code', '番号を入れる', '输入短码'], badCode: ['That code opens no door', 'その番号では開かない', '这个短码打不开门'], play: ['Play it', '遊ぶ', '玩这栋'], friend: ['A friend\'s house', '友だちの家', '朋友的房子'], make: ['Finished', 'できあがり', '盖好了'], sizeOf: ['Size', '大きさ', '大小'],
  close: ['Good night', 'おやすみ', '晚安'],
  help1: ['Ask with a card. The cat answers truly, and rooms that do not fit go dark.', 'カードで聞く。ねこは本当のことを答え、合わない部屋は暗くなる。', '用卡片提问。猫说的都是真话，不合的房间就关灯。'],
  help2: ['But it has not chosen a room yet. It says whatever leaves you the harder side.', 'でも、まだ部屋を決めていない。あなたが困るほうの答えを選ぶ。', '可是它还没决定在哪间，总挑让你更难找的那边回答。'],
  help3: ['So look at both sides of a card before you ask: how many rooms, how many cards can still split them.', '聞く前に両方を見よう。何部屋のこるか、分けられるカードは何まいか。', '所以问之前两边都要看：剩几间房，还有几张卡分得开它们。'],
  help4: ['Some cats slip next door through a flap. Dark rooms can light up again.', 'となりへ抜けるねこもいる。消えた部屋が、また明るくなる。', '有的猫会从猫洞溜到隔壁，关了灯的房间又会亮起来。'],
};
/** What stands on a card. */
export const FEATURE: Line[] = [['Window', '窓', '有窗'], ['Rug', 'じゅうたん', '有地毯'], ['Fish', '魚のにおい', '有鱼味'], ['Warm', 'あたたかい', '很暖和'], ['Curtain', 'のれん', '有门帘'], ['Creaks', '床が鳴る', '地板响'], ['Box', '箱がある', '有纸箱']];
export const COLUMN: Line = ['Column #', '左から#', '左数第#列'];
export const FLOOR: Line = ['Floor #', '#階', '#楼'];
export const HAN = ['一', '二', '三', '四', '五'];

/** What the five cats say when they are found: the old black one, the twins, the fat white one, the grey one, the calico. */
export const TALK: Line[][] = [
  [['I never lied. I just had not made up my mind.', 'うそはついてない。決めてなかっただけ。', '我没说谎，我只是还没想好。'], ['Good question. I dislike it.', 'いい質問だ。気に入らない。', '问得好，我不喜欢。'], ['Fine. This room. It was always going to be this room.', 'わかった、この部屋だ。はじめからそのつもりだった。', '行，就这间，我本来就打算在这间。']],
  [['Two tails, one cat. Count again.', 'しっぽは二本、ねこは一ぴき。数えなおして。', '两条尾巴一只猫，你再数数。'], ['My brother says it was his turn to hide. I have no brother.', 'かくれる番は弟だったって。弟なんていないけど。', '弟弟说这回轮到他躲。我没有弟弟。']],
  [['I have not moved. I never move.', '動いてない。動いたことがない。', '我没动过，我从来不动。'], ['You asked well. Now carry me.', 'よく聞いた。じゃあ、抱っこ。', '问得不错，抱我下去吧。']],
  [['I was next door. Then I was not.', 'となりにいた。もういない。', '刚才在隔壁，后来不在了。'], ['You watched the flap. Rude.', 'ねこ穴を見てたね。失礼な。', '你盯着猫洞看，真没礼貌。']],
  [['Doors are for cats.', 'ドアはねこのためにある。', '门就是给猫开的。'], ['You closed that room? I went back in.', 'あの部屋、消したの？戻ったよ。', '那间你关灯了？我又回去了。'], ['Two flaps shut. You looked first. Hm.', '二つともふさがれた。先に見てたね。ふうん。', '两边的洞都堵上了，你是先看过的，哼。']],
];
export const ENDING: Line[] = [
  ['Twenty-four houses, five cats.', '二十四軒に、ねこが五ひき。', '二十四栋房子，五只猫。'],
  ['Tonight they are all at home.', '今夜は、みんな家にいる。', '今晚它们都在家。'],
  ['Which home, they have not decided.', 'どの家かは、まだ決めていない。', '在哪一家，还没决定。'],
];
