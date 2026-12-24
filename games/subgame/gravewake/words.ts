// Gravewake, the words of the interface, in Chinese, Japanese and English, each written by itself.
// Names of foes, people, places and things, and everything that is told, are in lore.ts.

import { NAMES, type Lang } from './lore';

export type { Lang };
type Line = Record<Lang, string>;
const L = (zh: string, ja: string, en: string): Line => ({ zh, ja, en });

export const WORDS: Record<string, Line> = {
  title: L('余命', '余命', 'Gravewake'),
  sub: L('六个家族，六种不肯死的办法', '六つの家、六つの死なぬ方法', 'Six houses, six ways of refusing to die'),
  start: L('醒来', '目を覚ます', 'Wake'), go: L('再醒一次', 'もう一度目を覚ます', 'Wake again'), anew: L('从头开始', '最初から', 'From the beginning'),
  anewAsk: L('现在的进度会被抹掉。', 'いまの進み具合は消えます。', 'What you have done so far will be wiped out.'),
  note: L('书名和画面都是暂定的：一切都用方块搭成。', '題名も見た目も仮のものです。すべて積み木でできています。', 'Title and looks are placeholders: everything is built from plain blocks.'),

  keys: L(
    'WASD 走 · 鼠标右键或 K 弹刀：敌人打到的前一瞬按下，按住是普通防御 · 左键或 J 斩 · L 盾反 · 空格 翻滚 · R 喝药 · 鼠标中键或 F 锁定，再按松开 · E 互动 · 鼠标转镜头 · Esc 放开鼠标并暂停',
    'WASD 移動 · 右クリックか K で弾き：当たる直前に押す。押し続けると普通の防御 · 左クリックか J 斬る · L 盾パリィ · スペース 回避 · R 薬 · 中ボタンか F でロックオン、もう一度で解除 · E 調べる · マウスで視点 · Esc でマウス解放と中断',
    'WASD move · right mouse button or K deflects: press just before a blow lands, held it is a plain guard · left button or J cuts · L shield parry · Space roll · R flask · middle button or F locks on, again lets go · E use · mouse turns the view · Esc frees the mouse and pauses'),
  touch: L(
    '左手走。防御在敌人打到的前一瞬按下就是弹刀；盾反要更早一点举盾。紫色的招挡不住，滚开。',
    '左手で移動。防御は当たる直前に押すと弾きになります。盾パリィはもう少し早めに。紫の技は防げません。転がって避けてください。',
    'Left thumb moves. Guard pressed just before a blow lands deflects it; the shield parry wants raising a little earlier. Purple blows cannot be guarded: roll.'),

  soil: L('墓土', '墓の土', 'Grave soil'), flasks: L('药', '薬', 'Flasks'), level: L('等级', 'レベル', 'Level'), cost: L('需要', '必要', 'needs'),
  vigor: L('体力（命）', '体力（命）', 'Vigor (life)'), breath: L('耐力（气、负重）', '持久（息、荷）', 'Breath (stamina, load)'),
  might: L('力量（重武器）', '力（重い武器）', 'Might (heavy weapons)'), skill: L('技巧（轻武器、失衡）', '技（軽い武器、崩し）', 'Skill (light weapons, unbalancing)'),
  weapon: L('武器', '武器', 'Weapon'), armour: L('防具', '防具', 'Armour'), ring: L('戒指', '指輪', 'Ring'), core: L('核心', '核', 'Core'), tag: L('编号牌', '番号札', 'Tag'), shard: L('碎片', 'かけら', 'Shard'),
  load: L('负重', '荷', 'Load'), heavy: L('重：翻滚迟钝', '重い：回避が鈍い', 'heavy: a poor roll'), middle: L('适中', 'ふつう', 'middling'), light: L('轻：翻滚利落', '軽い：回避が鋭い', 'light: a good roll'),
  levelUp: L('把墓土化进身体（升级）', '墓の土を体に入れる（レベルを上げる）', 'Take the soil into yourself (level up)'), wear: L('换装备', '装備を替える', 'Change what you carry'),
  things: L('看看身上的东西', '持ち物を見る', 'Look at what you carry'), travel: L('去另一座坐过的坟', '座ったことのある別の墓へ', 'Go to another grave you have sat at'),
  bury: L('把核心埋进土里', '核を土に返す', 'Give the cores to the earth'), rise: L('起身', '立ち上がる', 'Get up'), back: L('返回', '戻る', 'Back'), more: L('下一页…', '次の頁…', 'Next page…'),
  work: L('磨', '研ぐ', 'Whet'), full: L('已经磨到头了', 'これ以上は研げない', 'cannot be whetted further'),

  staggered: L('对方失去了平衡 — 斩进去', '相手が体勢を崩した — 斬り込め', 'It lost its balance — cut in'),
  immortal: L('无敌', '無敵', 'Invincible'), immortalOn: L('无敌模式：开', '無敵モード：オン', 'Invincible: on'), immortalOff: L('无敌模式：关', '無敵モード：オフ', 'Invincible: off'),
  deflected: L('弹开', '弾いた', 'Deflected'), parried: L('盾反 — 斩进去', '盾で崩した — 斬り込め', 'Parried — cut in'),
  broken: L('它跪下了 — 斩，送他走', '膝をついた — 斬って、送れ', 'It kneels — cut, and lay it to rest'), heroBroken: L('架势被打崩了', '構えを崩された', 'Your guard is broken'),
  grabbed: L('抓技挡不住，只能滚开', '掴みは防げない。転がって避けろ', 'A grab cannot be guarded. Roll out of it'), tired: L('气用尽了', '息が切れた', 'Out of breath'),
  laid: L('躺下了', '横たわった', 'laid to rest'), again: L('它又站了起来', 'それはまた立ち上がった', 'It gets up once more'), died: L('你死了', 'あなたは死んだ', 'You died'),
  woke: L('又醒了一次。碑林里多了一块碑。', 'また目が覚めた。墓地に碑がひとつ増えている。', 'Awake again. There is one more stone in the yard.'),
  dropped: L('身上的墓土留在了倒下的地方', '持っていた土は倒れた場所に残った', 'The soil you carried stayed where you fell'),
  picked: L('捡回了上一次丢下的', '前に落としたものを拾った', 'Picked up what you left last time'),
  rested: L('在坟边坐下。药满了。倒下的也都站起来了。', '墓のそばに座った。薬は満ちた。倒れた者たちもまた立ち上がった。', 'You sit by the grave. The flasks are full. Everything that fell stands again.'),

  askGrave: L('在坟边坐下', '墓のそばに座る', 'Sit by the grave'), askTalk: L('说话', '話す', 'Talk'), askTake: L('捡起来', '拾う', 'Pick it up'),
  askDoor: L('开门', '戸を開ける', 'Open the door'), doorOpen: L('门开了。以后两边都能走。', '戸が開いた。これからはどちらからも通れる。', 'The door is open. From now on it can be passed from both sides.'),
  doorShut: L('从这一侧打不开', 'こちら側からは開かない', 'It does not open from this side'),
  gateShut: L('门关着。上面有六个空槽。', '門は閉じている。六つの空いた窪みがある。', 'The gate is shut. There are six empty hollows in it.'),
  liftAway: L('升降台不在这一头', '昇降台はこちら側にない', 'The lift is at the other end'), ladderUp: L('梯子还收在上面', '梯子はまだ上に巻かれている', 'The ladder is still drawn up'),
  ladderDown: L('根太密，要从下面拨开', '根が密で、下から掻き分けるしかない', 'The roots are too thick; they must be parted from below'),
  askLift: L('乘升降台', '昇降台に乗る', 'Ride the lift'), askLadder: L('爬', '登り降りする', 'Climb'), askGate: L('穿过那道门', '門をくぐる', 'Go through the gate'),
  ok: L('嗯', 'うん', 'Yes'), resume: L('继续', '続ける', 'Go on'), toTitle: L('回标题', 'タイトルへ', 'To the title'), paused: L('暂停', '中断', 'Paused'),

  endAsk: L('死在他手里。', '死は彼の手の中にある。', 'Death lies in his hand.'),
  endGive: L('掰开他的手，把死还给所有人', '手を開かせ、死を皆に返す', 'Open his hand and give death back to everyone'),
  endTake: L('把它接过来，自己攥住', '受け取り、自分で握る', 'Take it and close your own hand on it'),
  endLie: L('不碰它。回去，躺下（需要六块编号牌）', '触れない。戻って、横になる（番号札が六枚要る）', 'Leave it. Go back and lie down (needs the six tags)'),
  'end-give': L('结局：还死', '結末：死を返す', 'Ending: death given back'), 'end-take': L('结局：继位', '結末：座を継ぐ', 'Ending: the seat taken'), 'end-lie': L('结局：再躺下', '結末：もう一度横になる', 'Ending: lying down again'),
};

export const say = (lang: Lang, key: string): string => WORDS[key]?.[lang] ?? NAMES[key]?.[lang] ?? key;
export const langOf = (code: string): Lang => (code.startsWith('zh') ? 'zh' : code.startsWith('ja') ? 'ja' : 'en');
