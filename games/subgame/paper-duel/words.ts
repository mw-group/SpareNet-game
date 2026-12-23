// Every word of the game in English, Japanese and Chinese.

import type { Card, Move } from './rules';
import { cardOf, costOf, strengthOf, valueOf } from './rules';

export type Lang = 'en' | 'ja' | 'zh';
export type Line = [en: string, ja: string, zh: string];

export const WORDS: Record<string, Line> = {
  title: ['Paper Duel', '折り紙の決闘', '纸上对决'],
  subtitle: ['Fold small animals, face what paper fears', '紙の動物を折って、紙の天敵に立ち向かう', '折出小动物，对付纸最怕的东西'],
  start: ['New duel', 'はじめる', '开始对决'],
  resume: ['Continue', 'つづきから', '继续上次'],
  ranking: ['Ranking', 'ランキング', '排行榜'],
  level: ['Level #', 'レベル #', '难度 #'],
  locked: ['Win level # to open the next', 'レベル # に勝つと次が開く', '通过难度 # 后开启下一级'],
  best: ['Best #', 'ベスト #', '最高 #'],
  help: ['How to play', '遊び方', '玩法'],
  help1: ['Cards cost folds. You have 3 folds a turn.', 'カードは「折り」を使う。\n1ターンに3折り。', '出牌要用“折数”，每回合有 3 折。'],
  help2: ['Animals stay on the desk and act\nevery time you end your turn.', '動物は机に残り、ターンの終わりに\n毎回はたらく。', '小动物会留在桌上，\n每次结束回合都会行动。'],
  help3: ['Red marks show where the enemy will hit.\nAn animal there takes the blow for you.', '赤い印は敵がねらう場所。\nそこにいる動物が身代わりになる。', '红色标记是敌人要打的位置，\n那里的动物会替你挡下。'],
  help5: ['On an animal: heart = its strength,\npaper dart = its hit, shield = cover for you.', '動物の札：ハートは体力、\n紙飛行機は攻撃、盾は守り。', '小动物身上：红心是体力，\n纸飞机是攻击，盾牌是保护。'],
  help4: ['Fold a new animal over an old one: it gains\na crease, and each crease adds 1 to its work.', '動物の上に折り重ねると折り目が付き、\n1つにつき はたらきが +1。', '把新动物折在旧动物上会多一道折痕，\n每道折痕让它的行动 +1。'],
  ok: ['Got it', 'わかった', '知道了'],
  endTurn: ['End turn', 'ターン終了', '结束回合'],
  choose: ['Choose a card. Tap an animal or the enemy to read about it.', 'カードを選ぼう。動物や敵をタップすると説明が出る。', '请选一张牌。点动物或敌人可以看说明。'],
  toPlace: ['Now tap a place on the desk.', '机の場所をタップ。', '再点桌上的一个位置。'],
  toAnimal: ['Now tap an animal.', '動物をタップ。', '再点一只动物。'],
  toUse: ['Tap the card again to use it.', 'もう一度タップで使う。', '再点一次这张牌就使用。'],
  poor: ['Not enough folds this turn.', '折りが足りない。', '这回合折数不够了。'],
  noAnimal: ['There is no animal on the desk.', '机に動物がいない。', '桌上没有动物。'],
  noRoom: ['The desk has no free place.', '机に空きがない。', '桌上没有空位。'],
  empty: ['Fold here', 'ここに折る', '折在这里'],
  folds: ['Folds', '折り', '折数'],
  heart: ['Heart', '心', '心'],
  deck: ['Deck #', '山札 #', '牌堆 #'],
  used: ['Used #', '捨て札 #', '弃牌 #'],
  battle: ['Battle #', '第 # 戦', '第 # 战'],
  last: ['Last battle', '最後の戦い', '最后一战'],
  strength: ['Strength', '強さ', '强度'],
  crease: ['Creases', '折り目', '折痕'],
  yourTurn: ['Your turn', 'あなたの番', '你的回合'],
  blocked: ['Blocked', '防いだ', '挡住'],
  skipped: ['It cannot move!', '動けない！', '它动不了！'],
  won: ['You won!', '勝利！', '赢了！'],
  offer: ['Take one card', 'カードを1枚えらぶ', '选一张牌'],
  skip: ['Take none', 'とらない', '都不要'],
  take: ['Take this card', 'このカードをとる', '就拿这张'],
  desk: ['A quiet desk', 'しずかな机', '安静的书桌'],
  deskText: ['Do one thing before you go on.', '先へ進む前に、ひとつだけ。', '出发前可以做一件事。'],
  rest: ['Rest: heart +#', '休む：心 +#', '休息：心 +#'],
  improve: ['Improve a card', 'カードを強化する', '强化一张牌'],
  remove: ['Throw a card away', 'カードを1枚すてる', '扔掉一张牌'],
  pickImprove: ['Which card gets better?', 'どれを強化する？', '强化哪一张？'],
  pickRemove: ['Which card goes?', 'どれをすてる？', '扔掉哪一张？'],
  yes: ['Yes, this one', 'これにする', '就这张'],
  back: ['Back', 'もどる', '返回'],
  lost: ['The paper gave out', '紙が尽きた…', '纸用尽了…'],
  reached: ['You reached battle #', '第 # 戦まで進んだ', '打到了第 # 战'],
  more: ['Watch an ad: rise with # heart', '広告を見て 心 # で復活', '看广告，以 # 点心复活'],
  clear: ['Every enemy is beaten!', 'すべての敵に勝った！', '打败了所有敌人！'],
  opened: ['Level # is open', 'レベル # が開いた', '难度 # 已开启'],
  score: ['Score #', 'スコア #', '得分 #'],
  record: ['New best!', '新記録！', '新纪录！'],
  again: ['Play again', 'もう一度', '再来一局'],
  toTitle: ['Title', 'タイトルへ', '回到标题'],
  paused: ['Paused', 'ひとやすみ', '暂停'],
  goOn: ['Continue', 'つづける', '继续'],
  giveUp: ['Give up this duel', 'この決闘をやめる', '放弃这局'],
};

/** Name and effect of every card. # is the card's number, % its strength. */
export const CARD_WORDS: Record<string, { name: Line; text: Line }> = {
  crane: { name: ['Crane', 'つる', '纸鹤'], text: ['Each turn: # damage.', '毎ターン：# ダメージ。', '每回合：造成 # 点伤害。'] },
  frog: { name: ['Frog', 'かえる', '青蛙'], text: ['Each turn: guard # for you.', '毎ターン：自分に守り #。', '每回合：给你 # 点防护。'] },
  dog: { name: ['Dog', 'いぬ', '小狗'], text: ['Very sturdy. Each turn: # damage.', 'とても丈夫。毎ターン：# ダメージ。', '非常结实。每回合：# 点伤害。'] },
  fish: { name: ['Goldfish', 'きんぎょ', '金鱼'], text: ['Free to fold. Each turn: # damage.', '折り 0。毎ターン：# ダメージ。', '不花折数。每回合：# 点伤害。'] },
  butterfly: { name: ['Butterfly', 'ちょう', '蝴蝶'], text: ['Draw a card when folded. Each turn: # damage.', '折ったとき1枚引く。毎ターン：# ダメージ。', '折出时抽一张牌。每回合：# 点伤害。'] },
  fox: { name: ['Fox', 'きつね', '狐狸'], text: ['Each turn: # damage, 4 more when alone on the desk.', '毎ターン：# ダメージ。机に1匹だけなら +4。', '每回合：# 点伤害。桌上只有它时再 +4。'] },
  rabbit: { name: ['Rabbit', 'うさぎ', '兔子'], text: ['Each turn: # damage, twice.', '毎ターン：# ダメージを2回。', '每回合：# 点伤害，两次。'] },
  snail: { name: ['Snail', 'かたつむり', '蜗牛'], text: ['Each turn: # damage, then it gains a crease.', '毎ターン：# ダメージ。そのあと折り目 +1。', '每回合：# 点伤害，然后折痕 +1。'] },
  wasp: { name: ['Wasp', 'はち', '黄蜂'], text: ['Fragile. Each turn: # damage.', 'もろい。毎ターン：# ダメージ。', '很脆弱。每回合：# 点伤害。'] },
  hedgehog: { name: ['Hedgehog', 'はりねずみ', '刺猬'], text: ['When it is hit, the enemy takes # damage.', '攻撃されると、敵に # ダメージ。', '被打中时，敌人受到 # 点伤害。'] },
  swan: { name: ['Swan', 'はくちょう', '天鹅'], text: ['Each turn: # damage.', '毎ターン：# ダメージ。', '每回合：# 点伤害。'] },
  turtle: { name: ['Turtle', 'かめ', '乌龟'], text: ['Very sturdy. Each turn: guard # for you.', 'とても丈夫。毎ターン：自分に守り #。', '非常结实。每回合：给你 # 点防护。'] },
  penguin: { name: ['Penguin', 'ペンギン', '企鹅'], text: ['Each turn: mends every animal by #, guard # for you.', '毎ターン：動物みんなを # 直し、自分に守り #。', '每回合：修补所有动物 # 点，给你 # 点防护。'] },
  owl: { name: ['Owl', 'ふくろう', '猫头鹰'], text: ['Each turn: # damage, and one more card next turn.', '毎ターン：# ダメージ。次のターン1枚多く引く。', '每回合：# 点伤害，下回合多抽一张牌。'] },
  peacock: { name: ['Peacock', 'くじゃく', '孔雀'], text: ['Animals beside it work with # more. Each turn: # damage.', 'となりの動物の はたらき +#。毎ターン：# ダメージ。', '旁边的动物行动 +#。每回合：# 点伤害。'] },
  whale: { name: ['Whale', 'くじら', '鲸鱼'], text: ['Each turn: # damage.', '毎ターン：# ダメージ。', '每回合：# 点伤害。'] },
  dragon: { name: ['Dragon', 'りゅう', '龙'], text: ['Each turn: # damage. Creases count double.', '毎ターン：# ダメージ。折り目の効果は2倍。', '每回合：# 点伤害。折痕效果翻倍。'] },
  plane: { name: ['Paper plane', '紙ひこうき', '纸飞机'], text: ['# damage.', '# ダメージ。', '造成 # 点伤害。'] },
  hat: { name: ['Paper hat', 'かぶと', '纸头盔'], text: ['Guard # for you until your next turn.', '次の自分の番まで守り #。', '到你下回合前，获得 # 点防护。'] },
  crease: { name: ['Sharp crease', '折り目', '压折痕'], text: ['An animal gains creases: +#.', '動物1匹に折り目 +#。', '一只动物折痕 +#。'] },
  tape: { name: ['Tape', 'テープ', '胶带'], text: ['An animal gains # strength. Draw a card.', '動物1匹の強さ +#。1枚引く。', '一只动物强度 +#，抽一张牌。'] },
  glue: { name: ['Glue', 'のり', '胶水'], text: ['The enemy hits for # less this turn. Guard 3.', 'このターン敵の攻撃 -#。守り 3。', '这回合敌人的攻击 -#，获得 3 点防护。'] },
  confetti: { name: ['Confetti', '紙ふぶき', '纸屑'], text: ['# damage, four times.', '# ダメージを4回。', '造成 # 点伤害，四次。'] },
  unfold: { name: ['Unfold', 'ひらく', '拆开'], text: ['Take an animal off the desk: damage equal to its strength ×#.', '動物1匹を机からもどし、強さ ×# のダメージ。', '收回一只动物，造成其强度 ×# 的伤害。'] },
  letter: { name: ['Letter', '手紙', '信'], text: ['Draw # cards.', '# 枚引く。', '抽 # 张牌。'] },
  press: { name: ['Press', 'おす', '压一下'], text: ['An animal acts at once. Times: #.', '動物1匹がすぐにはたらく（# 回）。', '一只动物立刻行动 # 次。'] },
  carbon: { name: ['Carbon paper', 'カーボン紙', '复写纸'], text: ['Copies an animal to a free place, with # more creases.', '動物1匹を空いた場所に写す。折り目 +#。', '把一只动物复写到空位，折痕 +#。'] },
  parade: { name: ['Parade', '行進', '列队'], text: ['Every animal acts at once.', '動物みんながすぐにはたらく。', '所有动物立刻行动一次。'] },
  spare: { name: ['Spare sheet', '予備の紙', '备用纸'], text: ['# more folds this turn. Once a battle.', 'このターン 折り +#。1戦に1回。', '这回合折数 +#。每战一次。'] },
  gold: { name: ['Gold sheet', '金の紙', '金箔纸'], text: ['Heart +#. Once a battle.', '心 +#。1戦に1回。', '心 +#。每战一次。'] },
  weight: { name: ['Paperweight', '文ちん', '镇纸'], text: ['The enemy loses its next action. Once a battle.', '敵は次の行動ができない。1戦に1回。', '敌人失去下一次行动。每战一次。'] },
  soggy: { name: ['Soggy sheet', 'ぬれた紙', '湿纸'], text: ['Does nothing. Use it to get rid of it.', '何も起きない。使えば消える。', '没有效果，打出后消失。'] },
};

export const ENEMY_WORDS: Record<string, { name: Line; text: Line }> = {
  drizzle: { name: ['Drizzle', 'こさめ', '小雨'], text: ['Falls everywhere and leaves soggy sheets.', 'どこにでも降り、ぬれた紙を残す。', '到处下，还会留下湿纸。'] },
  candle: { name: ['Candle', 'ろうそく', '蜡烛'], text: ['Its flame keeps growing.', '炎がだんだん大きくなる。', '火苗会越来越旺。'] },
  ink: { name: ['Ink bottle', 'インクびん', '墨水瓶'], text: ['Splashes two places, hides behind glass.', '2か所にはね、ガラスで身を守る。', '一次溅两处，还有玻璃护身。'] },
  scissors: { name: ['Scissors', 'はさみ', '剪刀'], text: ['A cut halves strength and undoes creases.', '切られると強さは半分、折り目は消える。', '被剪到会强度减半、折痕消失。'] },
  wind: { name: ['Gust', 'かぜ', '大风'], text: ['Blows an animal back into your hand.', '動物を手札に吹きもどす。', '会把动物吹回你手里。'] },
  bookworm: { name: ['Bookworm', 'しみ', '蛀虫'], text: ['Eats paper and heals itself.', '紙を食べて回復する。', '吃纸来恢复自己。'] },
  cat: { name: ['Cat', 'ねこ', '猫'], text: ['Two paws, then one great leap.', '両手でパンチ、次に大ジャンプ。', '先两爪齐下，再猛扑一次。'] },
  kettle: { name: ['Kettle', 'やかん', '水壶'], text: ['Steam reaches every place.', '湯気はどこにでも届く。', '蒸汽哪里都到得了。'] },
  shredder: { name: ['Shredder', 'シュレッダー', '碎纸机'], text: ['It never stops for long. Hit hard when it jams.', 'めったに止まらない。詰まったら好機。', '几乎不停。卡纸时就是机会。'] },
};

export const pick = (line: Line, lang: Lang): string => line[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

export function cardName(c: Card, lang: Lang): string {
  return pick(CARD_WORDS[c.id].name, lang) + (c.up ? '+' : '');
}

/** The full text of a card: cost and strength first, then what it does. */
export function cardText(c: Card, lang: Lang): string {
  const what = pick(CARD_WORDS[c.id].text, lang).replace(/#/g, String(valueOf(c)));
  return cardOf(c.id).animal ? pick(WORDS.strength, lang) + ' ' + strengthOf(c) + (lang === 'en' ? '. ' : '。') + what : what;
}

/** "Folds 2" for a card. */
export const costText = (c: Card, lang: Lang): string => pick(WORDS.folds, lang) + ' ' + costOf(c);

/** What the enemy is about to do, in words. */
export function planText(p: Move, extra: number, lang: Lang): string {
  const n = Math.max(0, p.n + extra);
  const where: Line = p.at.length === 3 ? ['every place', 'すべての場所', '所有位置'] : p.at.length === 2 ? ['two places', '2か所', '两个位置'] : ['one place', '1か所', '一个位置'];
  const lines: Record<Move['kind'], Line> = {
    hit: [`Hits ${where[0]}\nfor ${n}`, `${where[1]}に\n${n} ダメージ`, `攻击${where[2]}\n${n} 点`],
    cut: [`Cuts ${where[0]}\nand hits for ${n}`, `${where[1]}を切って\n${n} ダメージ`, `剪${where[2]}\n再打 ${n} 点`],
    blow: ['Blows an animal\nback to your hand', '動物を手札に\n吹きもどす', '把一只动物\n吹回手牌'],
    grow: [`Grows stronger\nby ${p.n}`, `攻撃が ${p.n}\n強くなる`, `攻击力\n提高 ${p.n}`],
    soak: ['Leaves a\nsoggy sheet', 'ぬれた紙を\n1枚まぜる', '往牌堆里\n混入湿纸'],
    shield: ['Covers itself', '身を守る', '保护自己'],
    rest: ['Jammed!\nIt does nothing', '紙づまり！\n何もしない', '卡纸了！\n什么也不做'],
  };
  const more: Line = p.eats ? ['\nand eats', '\n食べて回復', '\n并吃掉回血'] : p.soak ? ['\n+ soggy sheet', '\n＋ぬれた紙', '\n＋湿纸'] : ['', '', ''];
  return pick(lines[p.kind], lang) + pick(more, lang);
}

/** Break every line that is wider than `room` (in heights of the letters) into even parts. */
export function wrap(text: string, room: number): string {
  const wide = (t: string): number => Array.from(t).reduce((sum, ch) => sum + (ch.charCodeAt(0) > 0x2e7f ? 1 : 0.52), 0);
  return text.split('\n').map((line) => {
    const parts = Math.ceil(wide(line) / room);
    let rest = line, out = '';
    for (let n = parts; n > 1; n--) {
      const goal = wide(rest) / n;
      let at = -1, off = Infinity;
      for (let i = 0; i < rest.length - 1; i++) {
        if (!/[ 。，、]/.test(rest[i])) continue;
        const d = Math.abs(wide(rest.slice(0, i + 1)) - goal);
        if (d < off) { off = d; at = i; }
      }
      if (at < 0) break;
      out += rest.slice(0, at + 1) + '\n';
      rest = rest.slice(at + 1);
    }
    return out + rest;
  }).join('\n');
}
