// Every word of the game in Japanese, English and Chinese.

import type { FighterId } from './fighters';

export interface Words { ja: string; en: string; zh: string }
const w = (ja: string, en: string, zh: string): Words => ({ ja, en, zh });

export const TEXT = {
  title: w('からくり番付', 'Karakuri Clash', '机关擂台'),
  sub: w('夜の小屋で、人形たちが腕くらべ。', 'At night, the puppets settle who is best.', '夜里的戏台上，木偶们一较高下。'),
  ladder: w('ひとりで番付', 'Climb the board', '一个人闯榜'),
  duo: w('ふたりで勝負', 'Two players', '两个人对打'),
  train: w('けいこ', 'Practice', '练习'),
  help: w('あそびかた', 'How to play', '玩法'),
  best: w('いちばん', 'Best', '最好成绩'),
  choose: w('人形をえらぶ', 'Choose your puppet', '选一个木偶'),
  choose1: w('1P がえらぶ', 'Player 1 chooses', '1P 选木偶'),
  choose2: w('2P がえらぶ', 'Player 2 chooses', '2P 选木偶'),
  chooseFoe: w('あいてをえらぶ', 'Choose the other one', '选对手'),
  level: w('つよさ', 'Level', '难度'),
  back: w('もどる', 'Back', '返回'),
  start: w('はじめ', 'Start', '开始'),
  round: w('番目', 'Round', '回合'),
  fight: w('勝負！', 'Fight!', '开打！'),
  ko: w('一本！', 'Down!', '倒下！'),
  time: w('時間！', 'Time!', '时间到！'),
  draw: w('引き分け', 'Draw', '平手'),
  wins: w('の勝ち', ' wins', '获胜'),
  hits: w('連打', 'hits', '连击'),
  ready: w('奥義 ↓＋技', 'Finale: ↓ + Art', '绝招 ↓＋技'),
  next: w('つぎの相手', 'Next one', '下一个对手'),
  again: w('もういちど', 'Again', '再来一次'),
  toTitle: w('タイトルへ', 'Title', '回标题'),
  other: w('えらびなおす', 'Other puppets', '重新选'),
  resume: w('つづける', 'Go on', '继续'),
  paused: w('ひとやすみ', 'Paused', '暂停'),
  champion: w('番付のいちばん上！', 'Top of the board!', '登上榜首！'),
  lost: w('あと少し！', 'So close!', '就差一点！'),
  board: w('今夜の番付', "Tonight's board", '今晚的榜单'),
  shadow: w('影の', 'Shadow ', '影子'),
  score: w('得点', 'Score', '得分'),
  moves: w('技の一覧', 'Moves', '招式表'),
  dummy: w('相手', 'Partner', '对手'),
  stand: w('立つだけ', 'stands', '站着'),
  guard: w('ふせぐ', 'blocks', '防守'),
  jump: w('とぶ', 'jumps', '跳'),
  spar: w('たたかう', 'fights', '对打'),
  keys: w('キーボードかコントローラーで', 'With a keyboard or gamepads', '需要键盘或手柄'),
};

export const LEVELS: Words[] = [w('入門', 'Beginner', '入门'), w('やさしい', 'Easy', '简单'), w('ふつう', 'Normal', '普通'), w('むずかしい', 'Hard', '困难'), w('達人', 'Master', '大师')];

/** Labels of the touch buttons and of the move list. */
export const BUTTONS = { light: w('打', 'Hit', '打'), kick: w('蹴', 'Kick', '踢'), heavy: w('強', 'Heavy', '重'), special: w('技', 'Art', '技') };

export interface Role { name: Words; what: Words; special: Words; special2: Words; super: Words; stage: Words }

export const ROLES: Record<FighterId, Role> = {
  sao: {
    name: w('竿', 'Sao', '竿'), what: w('長い竿で遠くから。ふところは弱い。', 'A long pole reaches far. Weak up close.', '长竿打得远，被贴身就吃亏。'),
    special: w('節ぬき', 'Bamboo Thrust', '穿节刺'), special2: w('水車', 'Water Wheel', '大水车'), super: w('千本竹', 'Thousand Canes', '千竿林'), stage: w('月夜の竹やぶ', 'Moonlit Bamboo', '月下竹林'),
  },
  tsubame: {
    name: w('燕', 'Tsubame', '燕'), what: w('いちばん速い。手数で押す。', 'The fastest. Wins with many blows.', '速度最快，靠连打取胜。'),
    special: w('紙つむじ', 'Paper Whirl', '纸旋风'), special2: w('軒すべり', 'Eave Skim', '掠檐'), super: w('紙吹雪', 'Paper Blizzard', '漫天纸雪'), stage: w('瓦の屋根', 'Tiled Roofs', '瓦屋顶'),
  },
  iwao: {
    name: w('岩', 'Iwao', '岩'), what: w('重くて遅い。つかめば強い。', 'Heavy and slow. Do not let him grab you.', '又重又慢，被他抓住就惨了。'),
    special: w('歯車がかえ', 'Gear Hug', '齿轮抱'), special2: w('荷車おし', 'Cart Rush', '推大车'), super: w('大木だおし', 'Timber Drop', '倒大树'), stage: w('木どりの作業場', 'Timber Workshop', '木工作坊'),
  },
  hibana: {
    name: w('火花', 'Hibana', '火花'), what: w('火の玉で近よらせない。', 'Balls of sparks keep everyone away.', '放火球，不让人靠近。'),
    special: w('線香玉', 'Sparkler Ball', '线香火球'), special2: w('立ち花', 'Fountain', '冲天花'), super: w('三尺玉', 'Three Great Shells', '三连大花'), stage: w('川べりの花火', 'River Fireworks', '河边烟花'),
  },
};
export const THEATRE: Words = w('夜の小屋', 'The Night Theatre', '夜戏台');

export const HOW: Words[] = [
  w('← → で歩く。二度すばやく押すと走る。↑ でとぶ、↓ でしゃがむ。', '← → walk, tap twice to dash. ↑ jumps, ↓ crouches.', '← → 走路，快速按两下冲刺。↑ 跳，↓ 蹲。'),
  w('相手と反対へ押しているあいだ、ふせぐ。足もとの技はしゃがんでふせぐ。', 'Hold away from the other one to block. Block low blows crouching.', '按住远离对手的方向就是防守，扫腿要蹲着防。'),
  w('打 → 蹴 → 強 → 技 とつながる。近くで → ＋ 強 は投げ。', 'Hit, Kick, Heavy, Art run into each other. Close up, → + Heavy throws.', '打 → 踢 → 重 → 技 可以连起来。靠近时 → ＋ 重 是投技。'),
  w('技だけ、→ ＋ 技、たまったら ↓ ＋ 技 で奥義。', 'Art, → + Art, and with a full gauge ↓ + Art for the finale.', '技、→ ＋ 技，气满后 ↓ ＋ 技 放绝招。'),
  w('1P：WASD と F G H T　2P：矢印 と J K L I　コントローラー2台でも。', 'Player 1: WASD and F G H T. Player 2: arrows and J K L I. Two gamepads work too.', '1P：WASD 和 F G H T　2P：方向键和 J K L I　也可以接两个手柄。'),
];
