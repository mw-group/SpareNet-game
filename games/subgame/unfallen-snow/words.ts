// The Unfallen Snow, the words of the interface. The story itself is in chapter1.ts and the files after it.

export type Lang = 'en' | 'ja' | 'zh';
export type Line = [en: string, ja: string, zh: string];
export const pick = (l: Line, lang: Lang): string => l[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

/** Who speaks. */
export const NAMES: Record<string, Line> = {
  iori: ['Iori', 'イオリ', '伊织'], doran: ['Doran', 'ドラン', '多朗'], piri: ['Piri', 'ピリ', '琵莉'], pell: ['Pell', 'ペル', '佩尔'],
  tove: ['Granny Tove', 'トヴェばあ', '朵婆婆'], saya: ['Saya', 'サヤ', '纱夜'], corvin: ['Corvin', 'コルヴィン', '柯文'], lune: ['Lune', 'ルネ', '露涅'], winter: ['Winter', '冬', '冬'],
  miller: ['Hobb the Miller', '粉屋のホブ', '磨坊主霍布'], marn: ['Marn', 'マルン', '玛恩'], kit: ['Kit', 'キット', '小吉'], clerk: ['Release Clerk', '解約司の役人', '解约司的小吏'],
  shop: ['Peddler Osk', '行商のオスク', '货郎奥斯'], fisher: ['Old Bettan', 'ベタンじいさん', '贝坦老爹'], bell: ['The Ferry Bell', '渡しの鐘', '渡铃'], queue: ['Man in the Queue', '列の男', '排队的人'], baker: ['Hedda the Baker', 'パン屋のヘッダ', '面包师海妲'], wim: ['Wim', 'ヴィム', '维姆'], ansa: ['Ansa', 'アンサ', '安莎'], ansel: ['Master Ansel', 'アンセル師匠', '安塞尔师父'],
  ada: ['Ada', 'アダ', '艾妲'], ide: ['Ide', 'イデ', '伊德'], buyer: ['Dripping Customer', 'びしょぬれの客', '湿透的客人'], stamp: ['Stamp Toad', 'はんこ蛙', '盖章蟾蜍'], shears: ['The Great Shears', '大ばさみ', '大剪'],
  marit: ['Marit', 'マリット', '玛丽特'], aldo: ['Aldo', 'アルド', '阿尔多'], snowman: ['The Night Watch', '夜番の雪だるま', '守夜雪人'],
  porter: ['Ulla the Porter', '門番のウラ', '门房乌拉'], gatelock: ['The Seventh Lock', '七つめの錠', '第七把锁'], hourglass: ['Hourglass', '砂時計', '沙漏'],
  netta: ['Netta the Netmender', '網屋のネッタ', '补网的内塔'], joren: ['Old Joren', 'ヨーレンじいさん', '约伦老爹'], pim: ['Pim', 'ピム', '皮姆'], boatman: ['Boatman', '船頭', '船夫'],
  oldbridge: ['The Old Bridge', '古い橋', '旧桥'], oath: ['The Oath Without an Owner', '主なき誓い', '无主的誓言'],
  straw: ['Old Straw', 'わらの番人', '稻草老头'],
};

/** Kept here because the fonts for names and titles are cut from this file and foes.ts (fonts.json). */
export const CHAPTER_NAMES: Line[] = [
  ['The Village Without Snow', '雪のない村', '没有雪的村子'],
  ['Light as Air', '身軽になる日', '一身轻'],
  ['The Letter That Could Not Be Sent', '届けられない手紙', '寄不出的信'],
  ['Sevenlocks', '七つ堰の都', '七闸城'],
  ['Tied Again', '結びなおす', '重新打结'],
  ['Mount Hush', 'しずまり山', '默山'],
  ['The First Snow', '初雪', '第一场雪'],
];

export const WORDS: Record<string, Line> = {
  title: ['The Unfallen Snow', 'まだ降らない雪', '未落的雪'],
  subtitle: ['A story about keeping your word', '約束をめぐる物語', '一个关于承诺的故事'],
  start: ['Begin', 'はじめる', '开始'], resume: ['Continue', 'つづきから', '继续'], restart: ['Start over', '最初から', '从头开始'],
  sure: ['Start over?', '最初からはじめる？', '从头开始吗？'], sureText: ['The story so far will be lost.', 'ここまでの記録は消えます。', '现在的进度会消失。'],
  yes: ['Yes', 'はい', '是'], no: ['No', 'いいえ', '否'], ok: ['OK', 'OK', '好'], close: ['Close', 'とじる', '关闭'], back: ['Back', 'もどる', '返回'],
  chapter: ['Chapter #', '第#章', '第 # 章'],
  menu: ['Menu', 'メニュー', '菜单'], goOn: ['Go on', 'つづける', '继续'], party: ['Company', '仲間', '同伴'], bag: ['Bag', '持ち物', '行囊'], log: ['Read back', '会話ログ', '对话记录'], options: ['Settings', '設定', '设置'],
  saved: ['Saved', '記録した', '已保存'], toTitle: ['To the title', 'タイトルへ', '回到标题'],
  level: ['Level #', 'レベル #', '等级 #'], life: ['Life', '体力', '体力'], power: ['Power', '力', '力量'], cover: ['Cover', '守り', '防护'], coins: ['# coins', '#枚', '# 个铜板'],
  weapon: ['Tool', '道具', '工具'], coat: ['Coat', '外套', '外套'], charm: ['Charm', 'お守り', '护身物'], none: ['Nothing', 'なし', '没有'], worn: ['Worn by #', '#が使用中', '#正在用'], put: ['Wear', '身につける', '换上'], off: ['Take off', 'はずす', '取下'],
  buy: ['Buy', '買う', '买'], poor: ['Not enough coins', 'お金が足りない', '铜板不够'], have: ['You have #', '所持 #', '已有 #'], shopTitle: ['What would you like?', '何にする？', '要点什么？'], sold: ['Thank you!', 'まいど！', '多谢！'],
  force: ['Strength of the foes', '敵の強さ', '敌人的强度'], force0: ['Gentle', 'やさしい', '轻松'], force1: ['Normal', 'ふつう', '普通'], force2: ['Harsh', 'きびしい', '艰难'],
  speed: ['Text speed', '文字の速さ', '文字速度'], speed0: ['Slow', 'おそい', '慢'], speed1: ['Normal', 'ふつう', '普通'], speed2: ['At once', 'すぐに', '立刻'],
  auto: ['Auto', 'オート', '自动'], skip: ['Skip', 'スキップ', '跳过'], talk: ['Talk', '話す', '说话'], look: ['Look', '調べる', '看看'], enter: ['Go in', '入る', '进去'], leave: ['Go', '進む', '走'],
  got: ['Got: #', '#を手に入れた', '得到了 #'], gotCoins: ['Got # coins', '#枚もらった', '得到 # 个铜板'], joins: ['# goes with you', '#が仲間になった', '#和你同行'], memory: ['A memory: #', '思い出：#', '往事：#'],
  helpWalk: ['Tap where you want to go. Tap people to talk.', '行きたい場所をタップ。人をタップで話す。', '点哪里就走到哪里，点人可以说话。'],
  helpWalkKeys: ['Walk with the arrow keys. Enter: talk or look.', '矢印キーで歩く。Enterで話す・調べる。', '方向键走路，回车说话或查看。'],
  helpWalkPad: ['Walk with the stick. A: talk or look.', 'スティックで歩く。Aで話す・調べる。', '摇杆走路，按 A 说话或查看。'],
  // ───────── fights ─────────
  arts: ['Arts', '技', '技艺'], vow: ['Give a word', '約束する', '许诺'], item: ['Bag', '持ち物', '行囊'], tell: ['Remind it', '思い出させる', '提起往事'], endRound: ['End round', 'ラウンド終了', '结束回合'],
  round: ['Round #', 'ラウンド #', '第 # 回合'], knots: ['Knots', '結び目', '结'],
  kept: ['Word kept', '約束を守った', '说到做到'], broken: ['Word broken', '約束を破った', '没能做到'], foeBroken: ['Its word is broken!', '約束が破れた！', '它食言了！'], foeKept: ['It keeps its word', '約束が果たされた', '它说到做到'],
  miss: ['Nothing there', 'からぶり', '扑空'], again: ['Once more', 'もう一度', '再来一次'], open: ['Open', 'すきあり', '破绽'], held: ['Held', '押さえた', '按住了'], fooled: ['Fooled', 'だまされた', '上当了'], mirrored: ['Return to sender', '差出人へ返送', '退回寄件人'], joined: ['Tied together', 'つながった', '连在一起'], away: ['"I\'ll be back"', '「もどってくる」', '“我会回来”'], returns: ['Back!', 'もどった！', '回来了！'], steal: ['Pinched!', 'いただき！', '到手！'],
  won: ['Untied', 'ほどけた', '解开了'], lost: ['Everything unravels', 'ほどけてしまった', '全散开了'], retry: ['Try again', 'もう一度', '再来一次'], easier: ['Again, gentler', 'やさしくして再挑戦', '调轻松些再来'],
  gain: ['Experience +#', '経験 +#', '经验 +#'], levelUp: ['The company reaches level #', '仲間がレベル#になった', '队伍升到 # 级'], newArt: ['New: #', '新しい技：#', '新招式：#'], promised: ['It had once said', 'かつての約束', '它曾经答应过'],
  within: ['# rounds left', 'あと#ラウンド', '还有 # 回合'], breakIt: ['Take # from it first, and it cannot keep this.', 'その前に#減らせば、果たせない。', '在那之前打掉它 # 点，它就做不到。'],
  chooseFoe: ['Choose a foe', '相手をえらぶ', '选一个对手'], chooseAlly: ['Choose a companion', '仲間をえらぶ', '选一个同伴'], chooseWho: ['Whose turn?', '誰が動く？', '谁来？'],
  fast: ['×#', '×#', '×#'],
  helpFight: ['The mark over a foe shows whom it will hit this round, and how hard. Nothing is left to chance. Each of you acts once, then it is their turn.', '敵の上の印は、このラウンドに誰をどれだけたたくか。運で決まることはひとつもない。ひとり1回ずつ動くと、敵の番になる。', '敌人头上写着这回合要打谁、打多少，这里没有任何运气。每人行动一次，然后轮到敌人。'],
  helpVow: ['Once a round, one of you may give a word. It costs no turn. Keep it, and you gain knots for strong arts. Break it, and whoever gave it is weak for a round.', '1ラウンドに一度、ひとりが約束できる。手番は使わない。守れば結び目が増えて、強い技に使える。破れば、言った人の力が次のラウンド半分になる。', '每回合可以有一个人许一个诺，不占行动。做到了得到结，结能放厉害的招式；没做到，许诺的人下回合力量减半。'],
  helpFoeVow: ['Foes give words too. Take enough from it before the time is up, and it will break its word.', '敵も約束をする。期限までに十分たたけば、約束を破らせることができる。', '敌人也会许诺。在期限之前打掉它足够的体力，它就会食言。'],
  // ───────── the end of what there is ─────────
  toBe: ['The road goes on', '道はつづく', '路还长着'], fin: ['The End', 'おしまい', '完'], toBeText: ['This is as far as the story is written for now.', '物語はいま、ここまで。', '故事现在写到这里。'],
};

/** Arts and words: name and what they do. '#' becomes the number they have now. */
export const ARTS: Record<string, [name: Line, note: Line]> = {
  strike: [['Strike', 'たたく', '打'], ['A plain blow.', 'ふつうの一撃。', '普通的一下。']],
  guard: [['Guard', '身を守る', '防守'], ['Takes # off what hits you this round.', 'このラウンド、受ける力を#減らす。', '这回合替自己挡下 # 点。']],
  stitch: [['Stitch', 'つくろう', '缝补'], ['Gives one companion # life.', 'ひとりの体力を#回復。', '一个同伴恢复 # 点体力。']],
  hold: [['Hold the Thread', '糸を押さえる', '按住线头'], ['A light blow, and the foe hits half as hard this round.', '軽くたたき、このラウンド相手の力を半分にする。', '轻打一下，这回合它的力气减半。']],
  undo: [['Undo', 'ほどく', '解结'], ['One very strong blow.', 'とても強い一撃。', '非常重的一击。']],
  join: [['Tie Together', 'つなぐ', '系在一起'], ['For two rounds, half of every blow also reaches the other foes.', '2ラウンドの間、一撃の半分がほかの敵にも届く。', '两回合内，每一击有一半也落在其他敌人身上。']],
  cover: [['Step In', 'かばう', '挡在前面'], ['Covers one companion for #.', 'ひとりの守り+#。', '替一个同伴挡下 # 点。']],
  drive: [['Drive the Post', '杭を打つ', '打桩'], ['A strong blow. A word the foe has given is put off by a round.', '強い一撃。相手の約束を1ラウンド遅らせる。', '重重一击，还让它许的诺推迟一回合。']],
  bridge: [['Human Bridge', '橋になる', '人桥'], ['Covers everyone for #.', '全員の守り+#。', '替所有人挡下 # 点。']],
  point: [['Look There!', 'あっち見て！', '看那边！'], ['A light blow; every blow on this foe counts half as much again this round.', '軽い一撃。このラウンド、その敵への攻撃が1.5倍。', '轻打一下，这回合它受到的伤害加半。']],
  needles: [['Needle Rain', '針の雨', '针雨'], ['Hits every foe.', '敵全員をたたく。', '打到所有敌人。']],
  pocket: [['Pickpocket', 'くすねる', '顺手牵羊'], ['A quick touch that steals a knot. Once a fight.', '結び目を1つくすねる。戦いごとに一度。', '摸走一个结，每场战斗一次。']],
  mail: [['Morning Post', '朝の配達', '早班邮件'], ['Gives everyone # life.', '全員の体力を#回復。', '所有人恢复 # 点体力。']],
  return: [['Return to Sender', '差出人へ返送', '退回寄件人'], ['The foe gets its own blow back this round.', 'このラウンド、相手の攻撃は本人に返る。', '这回合它的攻击打回它自己身上。']],
  express: [['By Express', '速達', '加急'], ['A companion who has acted may act again.', '動きおわった仲間が、もう一度動ける。', '行动过的同伴可以再行动一次。']],
};
export const VOWS_TEXT: Record<string, [name: Line, note: Line]> = {
  whole: [['"Nobody gets hurt."', '「だれも傷つけさせない」', '“谁也不会受伤。”'], ['Kept if no companion loses life this round.', 'このラウンド、だれの体力も減らなければ守れる。', '这回合没有同伴掉体力就算做到。']],
  mine: [['"I\'ll set this one free."', '「この子は、わたしがほどく」', '“这一个，我来解开。”'], ['Kept if the foe you choose falls this round.', 'えらんだ敵をこのラウンド中に倒せば守れる。', '选中的敌人在这回合倒下就算做到。']],
  tome: [['"All of it, to me."', '「ぜんぶ、おれに来い」', '“都冲我来。”'], ['Every single blow goes to Doran. Kept if he still stands.', 'ひとり狙いの攻撃はすべてドランへ。立っていれば守れる。', '所有单打都落在多朗身上，他没倒下就算做到。']],
  stand: [['"I won\'t let go."', '「放さない」', '“我不会放手。”'], ['Doran takes every blow, even those meant for all. Kept if he still stands.', '全体攻撃も、すべてドランが受ける。立っていれば守れる。', '打所有人的攻击也由多朗一个人扛，他没倒下就算做到。']],
  bluff: [['"Behind you!"', '「うしろ、うしろ！」', '“你背后！”'], ['A lie. The foe you choose hits thin air. No knots, no harm. Again after 3 rounds.', 'うそ。えらんだ敵の攻撃は空を切る。得も損もない。3ラウンドごと。', '骗人的。选中的敌人会扑空，不得结也不受罚，隔 3 回合才能再骗。']],
  back: [['"I\'ll come back."', '「もどってくる」', '“我会回来。”'], ['Piri is gone this round and returns with a blow of 2.5 times. Kept if nobody has fallen.', 'このラウンド消えて、次に2.5倍の一撃でもどる。だれも倒れていなければ守れる。', '琵莉这回合离开，下回合带着 2.5 倍的一击回来。没人倒下就算做到。']],
  arrive: [['"It will arrive."', '「かならず届きます」', '“一定送到。”'], ['Kept if Pell is not hurt this round. Then everyone is healed as the next one begins.', 'ペルが傷つかなければ守れる。次のはじめに全員回復。', '佩尔这回合没受伤就算做到，下回合开始时所有人恢复。']],
};
