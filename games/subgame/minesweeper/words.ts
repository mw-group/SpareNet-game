// All words of the game, in three languages, each written by itself.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }
/** A text may hold three: for a finger | for mouse and keys | for a gamepad. */
export function pick(ctx: Ctx, text: string): string { const all = text.split('|'); return all[{ touch: 0, keys: 1, pad: 2 }[ctx.input.device]] ?? all[1] ?? all[0]; }

export interface Words {
  title: string; sizes: [string, string, string, string]; best: (t: string) => string; noBest: string; goOn: string; pure: string; on: string; off: string;
  stats: string; settings: string; help: string; start: string; back: string; wide: string; high: string; mines: string;
  dig: string; flag: string; fresh: string; menu: string; pause: string; resume: string; hint: string; home: string; ask: string; left: string; music: string;
  won: string; lost: string; record: string; time: string; presses: string; pressesOf: (least: number, used: number) => string; uncounted: string; restCells: (n: number) => string; next: (size: string) => string; more: string; same: string; look: string;
  couldSee: string; wasGuess: string; wrongFlag: string; mayGuess: string; laying: string;
  tipFirst: string; tipFlag: string; tipChord: string; tipMove: string; hintSafe: string; hintMine: string; hintCount: string; hintWrong: string; hintNone: string; hintFirst: string; needFlags: string;
  played: string; wins: string; share: string; fastest: string; streak: string; longest: string; average: string; leave: string; helpLines: string[];
}
const ZH: Words = {
  title: '扫雷', sizes: ['初级', '中级', '高级', '自定义'], best: (t) => `最快 ${t} 秒`, noBest: '还没有纪录', goOn: '继续上一盘', pure: '不用猜的盘面', on: '开', off: '关',
  stats: '战绩', settings: '设置', help: '玩法', start: '开始', back: '返回', wide: '宽', high: '高', mines: '雷数',
  dig: '翻开', flag: '插旗', fresh: '新的一盘', menu: '菜单', pause: '暂停', resume: '继续', hint: '提示', home: '回到首页', ask: '可以标问号', left: '按钮放在左边', music: '背景音乐',
  won: '扫完了', lost: '踩到雷了', record: '新纪录！', time: '用时', presses: '点击', pressesOf: (a, b) => `${b} 次（最少 ${a} 次）`, uncounted: '用过提示或重玩的盘面，不记入战绩', restCells: (n) => `还差 ${n} 格就扫完了`, next: (s) => `试试${s}`, more: '再来一盘', same: '重玩这一盘', look: '看盘面',
  couldSee: '踩雷之前，其实有一格能确定是安全的。', wasGuess: '这一步只能靠猜，不怪你。', wrongFlag: '旁边有一面旗插错了位置。', mayGuess: '没找到完全不用猜的盘面，这一盘可能要猜。', laying: '正在布雷…',
  tipFirst: '随便点一格，第一下不会有雷。', tipFlag: '数字是周围八格里的雷数。确定有雷，就长按插旗。|数字是周围八格里的雷数。确定有雷，就按右键插旗。|数字是周围八格里的雷数。确定有雷，就按 X 插旗。', tipChord: '这个数字的旗插够了：点一下数字，周围其余的格子一起翻开。', tipMove: '拖动可以移动盘面，两指可以缩放。|拖动可以移动盘面，滚轮可以缩放。|移动光标盘面会跟着走，RB、LB 缩放。',
  hintSafe: '看蓝框里的数字：金框这一格一定安全。', hintMine: '看蓝框里的数字：金框这一格一定是雷。', hintCount: '数一数剩下的雷，金框这一格就能确定。', hintWrong: '这面旗插错了，这一格是安全的。', hintNone: '现在没有能确定的格子，只能猜一格。', hintFirst: '先随便翻开一格。', needFlags: '周围的旗子数和这个数字还不一样。',
  played: '玩过', wins: '扫完', share: '胜率', fastest: '最快（秒）', streak: '现在连胜', longest: '最长连胜', average: '平均（秒）', leave: '这一盘会保存下来，回来可以接着玩。',
  helpLines: ['翻开所有没有雷的格子就赢了。数字是它周围八格里的雷数。', '点一格翻开，长按插旗。也可以用旁边的大按钮换成“插旗”，之后点一下就是插旗。|左键翻开，右键插旗。旁边的大按钮可以把左键换成插旗。|左摇杆移动，A 翻开，X 插旗。', '数字周围的旗子插够了，再点这个数字，其余的格子会一起翻开。', '盘面放大后，拖动可以移动，两指缩放。|键盘：方向键移动，空格翻开，F 插旗，H 提示，N 新的一盘，Esc 暂停。滚轮缩放。|RB、LB 缩放，Y 提示，Start 暂停。', '“不用猜的盘面”打开时，每一步都能推理出来。'],
};
const JA: Words = {
  title: 'マインスイーパー', sizes: ['初級', '中級', '上級', 'カスタム'], best: (t) => `ベスト ${t}秒`, noBest: '記録はまだありません', goOn: '前回のつづき', pure: '運だめしなしの盤面', on: 'オン', off: 'オフ',
  stats: '成績', settings: '設定', help: '遊び方', start: 'はじめる', back: 'もどる', wide: '横', high: '縦', mines: '地雷',
  dig: '開ける', flag: '旗', fresh: '新しい盤面', menu: 'メニュー', pause: 'ひと休み', resume: 'つづける', hint: 'ヒント', home: 'トップへ', ask: '「？」の印も使う', left: 'ボタンを左に置く', music: 'BGM',
  won: 'クリア！', lost: '地雷でした', record: '自己ベスト更新！', time: 'タイム', presses: 'クリック', pressesOf: (a, b) => `${b}回（最少 ${a}回）`, uncounted: 'ヒントを使った盤面と、やり直しの盤面は成績に入りません', restCells: (n) => `あと${n}マスでした`, next: (s) => `${s}に挑戦`, more: 'もう1回', same: '同じ盤面で', look: '盤面を見る',
  couldSee: 'じつは、安全だとわかるマスがほかにありました。', wasGuess: 'ここは運にまかせるしかない場面でした。', wrongFlag: 'となりの旗がひとつ、まちがっていました。', mayGuess: '運だめしなしの盤面が見つからず、今回は勘が必要かもしれません。', laying: '地雷を置いています…',
  tipFirst: '好きなマスを開けましょう。1手目に地雷はありません。', tipFlag: '数字は、まわり8マスにある地雷の数。地雷だとわかったら長押しで旗を。|数字は、まわり8マスにある地雷の数。地雷だとわかったら右クリックで旗を。|数字は、まわり8マスにある地雷の数。地雷だとわかったらXで旗を。', tipChord: '旗がそろいました。その数字を押すと、まわりの残りをまとめて開けます。', tipMove: 'ドラッグで盤面が動き、2本指で拡大・縮小できます。|ドラッグで盤面が動き、ホイールで拡大・縮小できます。|カーソルに合わせて盤面が動きます。拡大・縮小はRBとLB。',
  hintSafe: '青い枠の数字から、金の枠のマスは安全だとわかります。', hintMine: '青い枠の数字から、金の枠のマスは地雷だとわかります。', hintCount: '残りの地雷を数えると、金の枠のマスがわかります。', hintWrong: 'この旗はまちがいです。ここは安全なマスです。', hintNone: 'いま確実にわかるマスはありません。勘で開けるしかなさそうです。', hintFirst: 'まずは好きなマスを開けましょう。', needFlags: 'まわりの旗の数が、まだこの数字と合っていません。',
  played: 'プレイ', wins: 'クリア', share: 'クリア率', fastest: 'ベスト（秒）', streak: 'いまの連勝', longest: '最多連勝', average: '平均（秒）', leave: 'この盤面は保存され、あとでつづきから遊べます。',
  helpLines: ['地雷のないマスを全部開ければクリア。数字は、まわり8マスにある地雷の数です。', 'タップで開け、長押しで旗を立てます。横の大きなボタンを「旗」にすると、タップだけで旗を立てられます。|左クリックで開け、右クリックで旗。横の大きなボタンで、左クリックを旗に切りかえられます。|左スティックで移動、Aで開ける、Xで旗。', '数字のまわりに旗がそろったら、その数字を押すと残りをまとめて開けます。', '拡大した盤面はドラッグで動かし、2本指で拡大・縮小します。|キー操作：矢印で移動、スペースで開ける、Fで旗、Hでヒント、Nで新しい盤面、Escでひと休み。ホイールで拡大・縮小。|RBとLBで拡大・縮小、Yでヒント、Startでひと休み。', '「運だめしなしの盤面」をオンにすると、どの一手も考えればわかります。'],
};
const EN: Words = {
  title: 'Minesweeper', sizes: ['Beginner', 'Intermediate', 'Expert', 'Custom'], best: (t) => `Best ${t} s`, noBest: 'No time yet', goOn: 'Continue your game', pure: 'No-guess boards', on: 'On', off: 'Off',
  stats: 'Statistics', settings: 'Settings', help: 'How to play', start: 'Start', back: 'Back', wide: 'Width', high: 'Height', mines: 'Mines',
  dig: 'Open', flag: 'Flag', fresh: 'New game', menu: 'Menu', pause: 'Paused', resume: 'Resume', hint: 'Hint', home: 'Main menu', ask: 'Allow question marks', left: 'Buttons on the left', music: 'Music',
  won: 'All clear', lost: 'That was a mine', record: 'New best time!', time: 'Time', presses: 'Clicks', pressesOf: (a, b) => `${b} (${a} at best)`, uncounted: 'Games with hints and replayed boards are not counted', restCells: (n) => (n === 1 ? 'Only 1 cell was left' : `${n} cells were left`), next: (s) => `Try ${s}`, more: 'Play again', same: 'Same board', look: 'See the board',
  couldSee: 'There was a cell you could have known to be safe.', wasGuess: 'Nothing was certain here. It took a guess.', wrongFlag: 'One of the flags beside it was in the wrong place.', mayGuess: 'No board without guessing turned up. This one may need a guess.', laying: 'Laying the mines…',
  tipFirst: 'Open any cell. The first one is never a mine.', tipFlag: 'A number counts the mines in the eight cells around it. Hold a cell to flag a mine.|A number counts the mines in the eight cells around it. Right-click to flag a mine.|A number counts the mines in the eight cells around it. Press X to flag a mine.', tipChord: 'This number has all its flags: press the number to open the rest around it.', tipMove: 'Drag to move the board, pinch to zoom.|Drag to move the board, use the wheel to zoom.|The board follows the cursor. RB and LB zoom.',
  hintSafe: 'Look at the numbers in blue: the cell in gold is safe.', hintMine: 'Look at the numbers in blue: the cell in gold is a mine.', hintCount: 'Count the mines that are left, and the cell in gold is certain.', hintWrong: 'This flag is wrong. The cell is safe.', hintNone: 'Nothing is certain right now. You will have to guess.', hintFirst: 'Open any cell first.', needFlags: 'The flags around this number do not match it yet.',
  played: 'Played', wins: 'Won', share: 'Win rate', fastest: 'Best time (s)', streak: 'Current streak', longest: 'Longest streak', average: 'Average (s)', leave: 'This game is saved. You can go on later.',
  helpLines: ['Open every cell without a mine to win. A number counts the mines in the eight cells around it.', 'Tap to open, hold to flag. Switch the large button to "Flag" and a tap sets flags instead.|Left-click to open, right-click to flag. The large button lets the left click set flags instead.|Left stick moves, A opens, X sets a flag.', 'Once a number has all its flags, press it to open the rest around it.', 'Drag to move a zoomed board, pinch to zoom.|Keys: arrows move, Space opens, F flags, H gives a hint, N starts a new game, Esc pauses. The wheel zooms.|RB and LB zoom, Y gives a hint, Start pauses.', 'With no-guess boards on, every step can be worked out.'],
};
export const TEXT: Record<Lang, Words> = { zh: ZH, ja: JA, en: EN };
