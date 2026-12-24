// Gravewake (prototype), every word the player reads, in Chinese, Japanese and English, each written by itself.
// The story is in docs/souls-story/STORY.md. Nothing is said outright: the keeper only talks about his own work,
// and what happened is told by the things one picks up.

export type Lang = 'zh' | 'ja' | 'en';
type Line = Record<Lang, string>;

export const WORDS: Record<string, Line> = {
  title: { zh: '余命', ja: '余命', en: 'Gravewake' },
  sub: { zh: '战斗原型 · 墓园到不夜集门前', ja: '戦闘の試作 · 墓地から不夜の市の門まで', en: 'Combat prototype · from the graveyard to the market gate' },
  start: { zh: '醒来', ja: '目を覚ます', en: 'Wake' },
  note: { zh: '书名和画面都是暂定的，这一版只看手感。', ja: '題名も見た目も仮のものです。この版では手ごたえだけを見てください。', en: 'Title and looks are placeholders. This build is about how the fight feels.' },

  keys: {
    zh: 'WASD 走 · 鼠标右键或 K 弹刀：敌人打到的前一瞬按下，按住不放是普通防御 · 左键或 J 斩 · L 盾反 · 空格 翻滚 · R 喝药 · 鼠标中键或 F 锁定敌人，再按一次松开 · E 互动 · 鼠标转镜头 · Esc 放开鼠标',
    ja: 'WASD 移動 · 右クリックか K で弾き：当たる直前に押す。押し続けると普通の防御 · 左クリックか J 斬る · L 盾パリィ · スペース 回避 · R 薬 · マウス中ボタンか F でロックオン、もう一度で解除 · E 調べる · マウスで視点 · Esc でマウス解放',
    en: 'WASD move · right mouse button or K deflects: press just before a blow lands, held it is a plain guard · left button or J cuts · L shield parry · Space roll · R flask · middle mouse button or F locks on, again lets go · E use · mouse turns the view · Esc frees the mouse',
  },
  touch: {
    zh: '左手走。防御在敌人打到的前一瞬按下就是弹刀；盾反要更早一点举盾。',
    ja: '左手で移動。防御は当たる直前に押すと弾きになります。盾パリィはもう少し早めに。',
    en: 'Left thumb moves. Guard pressed just before a blow lands deflects it; the shield parry wants to be raised a little earlier.',
  },

  cut: { zh: '斩', ja: '斬る', en: 'Cut' }, guard: { zh: '弹刀', ja: '弾き', en: 'Deflect' }, parry: { zh: '盾反', ja: 'パリィ', en: 'Parry' },
  roll: { zh: '滚', ja: '回避', en: 'Roll' }, heal: { zh: '药', ja: '薬', en: 'Flask' }, use: { zh: '互动', ja: '調べる', en: 'Use' },
  lock: { zh: '盯住', ja: '注目', en: 'Lock' }, move: { zh: '走', ja: '移動', en: 'Move' }, cam: { zh: '镜头', ja: '視点', en: 'View' }, menu: { zh: '暂停', ja: '中断', en: 'Pause' },

  soil: { zh: '墓土', ja: '墓の土', en: 'Grave soil' },
  flasks: { zh: '药', ja: '薬', en: 'Flasks' },
  deaths: { zh: '醒来', ja: '目覚め', en: 'Wakings' },

  husk: { zh: '枯客', ja: '枯れ客', en: 'Husk' },
  collector: { zh: '收账人', ja: '取り立て人', en: 'Collector' },
  scale: { zh: '讨债的秤', ja: '取り立ての秤', en: 'The Scales That Collect' },

  staggered: { zh: '对方失去了平衡 — 斩进去', ja: '相手が体勢を崩した — 斬り込め', en: 'It lost its balance — cut in' },
  immortal: { zh: '无敌', ja: '無敵', en: 'Invincible' },
  immortalOn: { zh: '无敌模式：开', ja: '無敵モード：オン', en: 'Invincible: on' },
  immortalOff: { zh: '无敌模式：关', ja: '無敵モード：オフ', en: 'Invincible: off' },
  deflected: { zh: '弹开', ja: '弾いた', en: 'Deflected' },
  parried: { zh: '盾反 — 斩进去', ja: '盾で崩した — 斬り込め', en: 'Parried — cut in' },
  broken: { zh: '它跪下了 — 斩，送他走', ja: '膝をついた — 斬って、送れ', en: 'It kneels — cut, and lay it to rest' },
  heroBroken: { zh: '架势被打崩了', ja: '構えを崩された', en: 'Your guard is broken' },
  grabbed: { zh: '抓技挡不住，只能滚开', ja: '掴みは防げない。転がって避けろ', en: 'A grab cannot be guarded. Roll out of it' },
  tired: { zh: '气用尽了', ja: '息が切れた', en: 'Out of breath' },
  laid: { zh: '躺下了', ja: '横たわった', en: 'Laid down' },
  again: { zh: '它又站了起来', ja: 'それはまた立ち上がった', en: 'It gets up once more' },
  died: { zh: '你死了', ja: 'あなたは死んだ', en: 'You died' },
  woke: { zh: '又醒了一次。碑林里多了一块碑。', ja: 'また目が覚めた。墓地に碑がひとつ増えている。', en: 'Awake again. There is one more stone in the yard.' },
  dropped: { zh: '身上的墓土留在了倒下的地方', ja: '持っていた土は倒れた場所に残った', en: 'The soil you carried stayed where you fell' },
  picked: { zh: '捡回了上一次丢下的', ja: '前に落としたものを拾った', en: 'Picked up what you left last time' },
  rested: { zh: '在坟边坐了一会儿。药满了。路上的东西也都站起来了。', ja: '墓のそばで少し休んだ。薬は満ちた。道の者たちもまた立ち上がった。', en: 'You sat by the grave a while. The flasks are full. Everything on the road stands again.' },
  closed: { zh: '雾在身后合上了', ja: '霧が背後で閉じた', en: 'The mist closes behind you' },

  askGrave: { zh: '在坟边坐下', ja: '墓のそばに座る', en: 'Sit by the grave' },
  askKeeper: { zh: '和守墓人说话', ja: '墓守と話す', en: 'Talk to the keeper' },
  askTag: { zh: '捡起来', ja: '拾う', en: 'Pick it up' },
  ok: { zh: '嗯', ja: 'うん', en: 'Yes' },
  resume: { zh: '继续', ja: '続ける', en: 'Go on' },
  toTitle: { zh: '回标题', ja: 'タイトルへ', en: 'To the title' },
  paused: { zh: '暂停', ja: '中断', en: 'Paused' },

  keeper: { zh: '老守墓人', ja: '老いた墓守', en: 'The old keeper' },
  keeper1: {
    zh: '你醒了。坟留不住人了，也不是你一个。\n往有灯的地方走吧，那里的人最怕黑。',
    ja: '起きたか。墓はもう人を留めておけん。お前だけじゃない。\n灯りのあるほうへ行け。あそこの連中がいちばん闇を怖がる。',
    en: 'You are awake. The graves hold nobody any more, and you are not the only one.\nWalk towards the lamps. The people there fear the dark most.',
  },
  keeper2: {
    zh: '路上那些干瘪的，从前是来这儿赊日子的。日子赊完了，人还得走路。\n背秤的那个你别硬挡。他伸手要抓的时候，躲开。',
    ja: '道にいる干からびた連中は、昔ここへ日々を借りに来た者だ。日々を使い果たしても、歩かにゃならん。\n秤を背負ったやつは力で受けるな。手を伸ばしてきたら、よけろ。',
    en: 'Those dried ones on the road once came here to borrow days. The days ran out, and still they must walk.\nDo not stand against the one with the scales on his back. When he reaches for you, be elsewhere.',
  },
  keeper3: {
    zh: '又回来了。没事，我再埋一次就是。\n你那块碑，我每次都重刻。',
    ja: 'また戻ったか。かまわん、もう一度埋めるだけだ。\nお前の碑は、毎回彫り直しておる。',
    en: 'Back again. Never mind, I shall bury you once more.\nYour stone I cut anew every time.',
  },
  keeper4: {
    zh: '集市的灯灭了一盏？好。土松了一点。\n这一版的路就到这里。',
    ja: '市の灯りがひとつ消えたか。よし。土が少しやわらいだ。\nこの版の道はここまでだ。',
    en: 'One lamp of the market has gone out? Good. The earth is a little looser.\nThis build of the road ends here.',
  },

  tag: { zh: '编号牌', ja: '番号札', en: 'Number tag' },
  tagText: {
    zh: '薄铁片，打着一串数字。\n数字的写法你认得，和你手臂上的一样。',
    ja: '薄い鉄の札。数字が打ってある。\nその数字の書き方には見覚えがある。あなたの腕にあるものと同じだ。',
    en: 'A thin iron tag with a row of numbers punched in.\nYou know this way of writing numbers. It is the one on your arm.',
  },
  won: { zh: '秤砣', ja: '秤の錘', en: 'The Weight' },
  wonText: {
    zh: '称第一笔买卖用的砣。卖主是个父亲，买的是药钱，卖了十年。\n它躺下了，这一次没有再站起来。\n原型到此为止。可以继续在路上走走。',
    ja: '最初の取引を量った錘。売り手は父親で、欲しかったのは薬代。売ったのは十年。\nそれは横たわり、今度は立ち上がらなかった。\n試作はここまでです。このまま道を歩き回れます。',
    en: 'The weight of the first bargain. The seller was a father, the price was medicine, and he sold ten years.\nIt lay down, and this time it did not get up.\nThe prototype ends here. You may walk the road a little longer.',
  },
};

export const say = (lang: Lang, key: string): string => WORDS[key]?.[lang] ?? key;
export const langOf = (code: string): Lang => (code.startsWith('zh') ? 'zh' : code.startsWith('ja') ? 'ja' : 'en');
