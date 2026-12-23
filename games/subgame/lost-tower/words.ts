// The Lost-Property Tower: every word of buttons, hints, names and rules, in English, Japanese and Chinese.
// What the people of the tower say stands in story.ts.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = [en: string, ja: string, zh: string];
export const pick = (line: Line, lang: Lang): string => line[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

export const WORDS: Record<string, Line> = {
  title: ['The Lost-Property\nTower', 'わすれもの\n魔王の塔', '失物魔王塔'],
  subtitle: ['Climb up. Beat the Demon King.\nBring the princess home.', '塔をのぼり、大魔王をたおして、\nお姫さまを連れて帰ろう。', '一层一层打上去，\n打倒大魔王，把公主接回家。'],
  start: ['New climb', 'はじめから', '新的冒险'], resume: ['Continue', 'つづきから', '继续'], level: ['How hard?', 'むずかしさ', '选择难度'],
  level0: ['Easy', 'やさしい', '轻松'], level1: ['Normal', 'ふつう', '普通'], level2: ['Hard', 'むずかしい', '困难'],
  about0: ['Monsters hit softly. Good for a first climb.', '敵の力がひかえめ。初めての人に。', '怪物出手轻，适合第一次玩。'],
  about1: ['Think about which door comes first.', 'どの扉から開けるか、よく考えて。', '先开哪扇门，要想一想。'],
  about2: ['Every key and every bottle counts.', '鍵も薬も、ひとつもむだにできない。', '每把钥匙、每瓶药都要算着用。'],
  over: ['The climb you saved will be replaced.', '前のつづきは上書きされます。', '会覆盖上次的自动存档。'],
  help: ['How to play', 'あそびかた', '玩法说明'], back: ['Back', 'もどる', '返回'], ok: ['OK', 'わかった', '知道了'], close: ['Close', 'とじる', '关闭'],
  help1: ['Tap a place to walk there. Walk into\na monster to fight it.', '行きたい場所をタップ。\n敵にぶつかると戦いになる。', '点一下想去的地方就会走过去，\n撞上怪物就开打。'],
  help2: ['The number under a monster is the life\nthe fight will cost you. It is never wrong.', '敵の下の数字は、戦いで減る体力。\nかならずその通りになる。', '怪物脚下的数字，就是打它要掉的血。\n说多少就是多少。'],
  help3: ['Attack ends fights sooner. Defence makes\nevery blow hurt less.', '攻撃が上がると早く倒せる。\n防御が上がると痛みが減る。', '攻击高，打得快；\n防御高，每一下掉血少。'],
  help4: ['Keys are few. The shape on the lock\ntells you which key fits.', '鍵は数が少ない。錠前の形と\n同じ形の鍵で開く。', '钥匙不多。锁上的图案\n和钥匙的图案一样才能打开。'],
  help5: ['Something went wrong? The arrow takes back\nas many moves as you like.', '失敗したら矢印ボタン。\n何手でもやり直せる。', '走错了没关系，按箭头可以\n一步一步退回去。'],
  zone0: ['Cloakroom Cellars', '預かり所の地下', '衣帽间地窖'], zone1: ['Toy Loft', 'おもちゃの屋根裏', '玩具阁楼'], zone2: ['Unreturned Books', '返らなかった本の間', '未还书库'],
  zone3: ['Hall of Stopped Clocks', '止まった時計の広間', '停摆大厅'], zone4: ['The King\'s Collection', '魔王の宝物庫', '魔王宝库'], floor: ['Floor #', '#階', '第 # 层'],
  atk: ['Attack', '攻撃', '攻击'], def: ['Defence', '防御', '防御'], hp: ['Life', '体力', '生命'], gold: ['Gold', 'お金', '金币'], light: ['Sparks', '灯', '灯火'],
  key0: ['Brass key', '真ちゅうの鍵', '黄铜钥匙'], key1: ['Green key', '緑の鍵', '绿钥匙'], key2: ['Violet key', '紫の鍵', '紫钥匙'],
  need0: ['You need a brass key.', '真ちゅうの鍵がいる。', '需要黄铜钥匙。'], need1: ['You need a green key.', '緑の鍵がいる。', '需要绿钥匙。'], need2: ['You need a violet key.', '紫の鍵がいる。', '需要紫钥匙。'],
  shut: ['It will not open. Somebody is guarding it.', '開かない。だれかが守っている。', '打不开，有怪物守着它。'],
  walled: ['This is as far as the tower goes today.', '今日のところ、塔はここまで。', '塔今天只盖到这里。'],
  crack: ['The cracked wall falls. A secret room!', 'ひびの入った壁がくずれた。かくし部屋だ！', '有裂缝的墙塌了，是密室！'],
  sword: ['A better sword!', 'よい剣だ！', '拿到一把好剑！'], shield: ['A better shield!', 'よい盾だ！', '拿到一面好盾！'],
  button: ['An old coat button of dark red horn. Somebody must miss it.', '赤い角の古いボタン。だれかがさがしているはず。', '一颗暗红色的旧大衣扣子。应该有人在找它。'],
  feather: ['A light feather! It carries you to any floor you have seen.', '軽い羽根だ！ 行ったことのある階へ飛べる。', '一根轻飘飘的羽毛！能飞到去过的楼层。'],
  nofeather: ['You have nothing that flies yet.', 'まだ飛ぶものを持っていない。', '还没有能飞的东西。'],
  strong: ['It is too strong for you now.', '今はまだ、かなわない。', '现在还打不过它。'],
  scratch: ['Your sword cannot scratch it. Attack # more.', '剣が通らない。攻撃があと # いる。', '砍不动它。攻击还差 #。'],
  missing: ['Attack # short', '攻撃があと # 足りない', '攻击还差 #'],
  nothing: ['There is nothing to take back.', 'もどせる手がない。', '没有可以退的步了。'],
  undone: ['Back to: #', '# の前にもどった', '退回到：#'],
  book: ['Monster book', '魔物図鑑', '怪物图鉴'], booknone: ['No monsters are left on this floor.', 'この階に魔物はもういない。', '这一层没有怪物了。'],
  costs: ['costs #', '-# 体力', '掉血 #'], nocost: ['costs nothing', '無傷', '不掉血'], cannot: ['cannot win', '勝てない', '打不过'],
  sooner: ['Attack +# saves a blow', '攻撃 +# で一手早い', '攻击 +# 可少挨一下'],
  quick: ['Strikes first', '先に攻撃する', '抢先出手'], twice: ['Strikes twice', '二回攻撃する', '每次打两下'], sharp: ['Half your defence', '防御が半分になる', '防御只算一半'], lord: ['Lord of this place', 'この場所の主', '这一带的首领'],
  fly: ['Fly to', 'どこへ飛ぶ？', '飞到哪一层'], saves: ['Bookmarks', 'しおり', '存档'], auto: ['Automatic', '自動', '自动'], empty: ['Empty', 'からっぽ', '空'], saveit: ['Save here', 'ここに記録', '存在这里'], load: ['Load', 'よみこむ', '读取'],
  savedit: ['Saved.', '記録した。', '存好了。'], paused: ['Menu', 'メニュー', '菜单'], toTitle: ['Title', 'タイトルへ', '回标题'],
  buy: ['Buy', '買う', '购买'],    leave: ['Leave', '立ち去る', '离开'],
  next: ['Next', 'つぎへ', '继续'],
  stuck: ['I cannot find a way up from here any more. Shall I take you back to where I still saw one?', 'ここから上へ行く道が、もう見つからないの。まだ道が見えていたところまで、もどる？', '从这里往上，我再也找不到路了。要不要带你回到还看得见路的地方？'],
  goback: ['Take me back', 'もどる', '带我回去'], stay: ['I will try', 'このまま行く', '我再试试'],

  buttons: ['Coat buttons: # of 5', '上着のボタン：5 個中 # 個', '大衣扣子：5 颗里的 # 颗'],
  named: ['Now you know the name of the Demon King.', '大魔王の名前がわかった。', '你知道大魔王的名字了。'],
  fetched: ['Fetched', 'お迎え、あり', '已领走'], brought: ['Brought Home', 'おかえり', '带她回家'], fin: ['The end', 'おしまい', '完'],
  again: ['There is another end: find all five buttons, then talk to the old king.', '別の結末もある。ボタンを五つ集めて、老いた王と話してみよう。', '还有另一个结局：找齐五颗扣子，再去和老国王谈谈。'],
  strength: ['Difficulty', 'むずかしさ', '难度'], time: ['Time', '時間', '用时'], beaten: ['Monsters sent home', '帰った魔物', '送回家的怪物'], 

};

/** Names of the monsters. */
export const NAMES: Record<string, Line> = {
  mitten: ['Lone Mitten', 'かたっぽミトン', '单只手套'], brolly: ['Brolly Bat', 'こうもりがさ', '雨伞蝠'], scarf: ['Scarf Snake', 'マフラーへび', '围巾蛇'],
  hat: ['Haughty Hat', 'いばりんぼハット', '傲慢礼帽'], boot: ['Puddle Boot', '水たまりブーツ', '水坑雨靴'], case: ['Snapping Suitcase', 'かみつきトランク', '咬人皮箱'],
  stand: ['The Old Coat Stand', '古株のコート掛け', '老衣帽架'],
  top: ['Rushing Top', 'せっかちごま', '急性子陀螺'], soldier: ['Tin Soldier', 'すずの兵隊', '锡兵'], jack: ['Jack-in-the-Box', 'びっくり箱', '吓人盒'], horse: ['Rocking Horse', '木馬', '摇摇木马'],
  kite: ['Torn Kite', 'やぶれだこ', '破风筝'], blocks: ['Block Golem', '積み木ゴーレム', '积木巨人'], bear: ['One-Eyed Bear', '片目のくま', '独眼熊'],
  blot: ['Ink Blot', 'インクのしみ', '墨渍'], worm: ['Bookworm', '本の虫', '书虫'], quill: ['Quill Bird', '羽根ペン鳥', '羽毛笔鸟'], lamp: ['Reading Lamp', '読書灯', '台灯怪'], flap: ['Flapping Book', 'はばたく本', '扑翅书'],
  globe: ['Grim Globe', 'しかめっつら地球儀', '黑脸地球仪'], index: ['The Index', '大目録', '总目录'],
  watch: ['Watch Beetle', '懐中時計むし', '怀表甲虫'], metronome: ['Metronome', 'メトロノーム', '节拍器'], fiddle: ['Fiddle Spider', 'バイオリンぐも', '提琴蜘蛛'], horn: ['Trumpet Goose', 'ラッパがちょう', '小号鹅'],
  cymbals: ['Cymbal Clam', 'シンバル貝', '铜钹蚌'], drum: ['Kettledrum', 'ティンパニ', '定音鼓'], clock: ['The Stopped Clock', '止まった大時計', '停摆的大钟'],
  crab: ['Crown Crab', 'かんむりがに', '王冠蟹'], mask: ['Masked Cape', '仮面マント', '假面斗篷'], chain: ['Chain Serpent', '首飾りへび', '项链蛇'], mirror: ['Hand Mirror', '手鏡', '照人镜'],
  armour: ['Empty Armour', 'からっぽの鎧', '空心铠甲'], queen: ['Chess Queen', 'チェスの女王', '国际象棋皇后'],
  hobb: ['Hobb the Toymaker', 'おもちゃ職人ホブ', '玩具匠霍布'], odile: ['Odile the Librarian', '司書オディール', '管理员奥迪尔'], tock: ['Tock the Clock-Mender', '時計直しのタク', '修钟人阿嗒'],
  moth: ['Auntie Moth', '蛾のおばさん', '蛾婆婆'], lantern: ['The Old Lantern', '古い街灯', '老路灯'], king: ['The Old King', '老いた王さま', '老国王'], cook: ['A Cook', 'コックさん', '厨师'], bram: ['Bram the Cook', 'コックのブラム', '厨师布拉姆'],
  linnet: ['Princess Linnet', 'リネット姫', '琳奈公主'], gloam: ['Demon King Gloam', '大魔王グロウム', '大魔王格洛姆'], pim: ['Pim', 'ピム', '皮姆'], letter: ['A letter folded into a bird', '鳥の形に折った手紙', '折成小鸟的信'],
};
