// Every word of the game in Japanese, English and Chinese.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'en' | 'zh';
export type Words = Record<Lang, string>;

export function langOf(ctx: Ctx): Lang {
  const l = ctx.platform.lang.slice(0, 2);
  return l === 'ja' || l === 'zh' ? l : 'en';
}

export const TEXT = {
  title: { ja: 'もちなげ', en: 'Mochi Toss', zh: '年糕投石' },
  tagline: { ja: 'もちでくっつけて、おむすびをお弁当箱へ。', en: 'Stick it together, then let the rice ball roll home.', zh: '用年糕把路粘牢，让饭团滚回便当盒。' },
  keys: {
    ja: 'ねらう：マウス / 矢印　　なげる：Space　　ころがす：Enter',
    en: 'Aim: mouse / arrows    Throw: Space    Roll: Enter',
    zh: '瞄准：鼠标 / 方向键　　投：Space　　放饭团：Enter',
  },
  pad: { ja: 'ねらう：スティック　　なげる：A　　ころがす：Y', en: 'Aim: stick    Throw: A    Roll: Y', zh: '瞄准：摇杆　　投：A　　放饭团：Y' },
  touch: { ja: 'ねらう所をタップして、「なげる」ボタン', en: 'Tap where to aim, then the Throw button', zh: '点一下要瞄准的地方，再点“投”按钮' },
  toss: { ja: 'なげる', en: 'Throw', zh: '投' },
  high: { ja: '高く', en: 'High', zh: '高抛' },
  low: { ja: '低く', en: 'Low', zh: '低抛' },
  undo: { ja: 'もどす', en: 'Undo', zh: '撤回' },
  go: { ja: 'ころがす', en: 'Roll!', zh: '放饭团' },
  stop: { ja: 'やめる', en: 'Stop', zh: '停下' },
  hint: { ja: 'ヒント', en: 'Hint', zh: '提示' },
  far: { ja: 'とどかない', en: 'Out of reach', zh: '够不到' },
  empty: { ja: 'もちはもうない　ころがしてみよう', en: 'No mochi left. Let it roll!', zh: '年糕用完了，放饭团试试' },
  lost: { ja: 'おしい！　もちはそのまま', en: 'So close! Your mochi stay.', zh: '差一点！年糕还在原处' },
  won: { ja: 'ただいま！', en: 'Home at last!', zh: '到家啦！' },
  used: { ja: '使ったもち', en: 'Mochi used', zh: '用掉年糕' },
  tries: { ja: 'ころがした回数', en: 'Rolls', zh: '滚了几次' },
  newBest: { ja: '新記録', en: 'New best', zh: '新纪录' },
  ending: { ja: 'お弁当ができた。お月見に行こう！', en: 'Lunch is packed. Off to see the moon!', zh: '便当装好了，去赏月吧！' },
  best: { ja: '最高', en: 'Best', zh: '最高' },
  next: { ja: 'つぎへ', en: 'Next', zh: '下一关' },
  again: { ja: 'もう一度', en: 'Again', zh: '再来一次' },
  rank: { ja: 'ランキング', en: 'Ranking', zh: '排行榜' },
  toTitle: { ja: 'タイトルへ', en: 'Title', zh: '回标题' },
  paused: { ja: 'ひとやすみ', en: 'Paused', zh: '暂停' },
  resume: { ja: 'つづける', en: 'Resume', zh: '继续' },
  clear: { ja: 'もちを全部とる', en: 'Clear mochi', zh: '清掉年糕' },
} satisfies Record<string, Words>;

export const NAMES: Words[] = [
  { ja: 'ゆれる板', en: 'The Balanced Board', zh: '摇晃的木板' },
  { ja: 'すべる板', en: 'The Slippery Board', zh: '打滑的木板' },
  { ja: 'シーソー', en: 'Seesaw', zh: '跷跷板' },
  { ja: '石の先まわり', en: 'Stones First', zh: '抢先的石头' },
  { ja: 'ちょうちん橋', en: 'Lantern Bridge', zh: '灯笼吊桥' },
  { ja: 'かたむく柱', en: 'The Leaning Pillar', zh: '歪柱子' },
  { ja: 'ふみきり', en: 'The Barrier', zh: '拦路杆' },
  { ja: '風車の羽根', en: 'Windmill Sail', zh: '风车叶片' },
  { ja: '落ちる橋', en: 'Catch the Bridge', zh: '接住落桥' },
  { ja: '空とぶ板', en: 'The Floating Board', zh: '飞走的木板' },
  { ja: '一本の綱', en: 'One Last Rope', zh: '最后一根绳' },
  { ja: '板とふみきり', en: 'Board and Barrier', zh: '木板和拦路杆' },
  { ja: '柱と石', en: 'Pillar and Stone', zh: '柱子和石头' },
  { ja: '落ちる橋、とぶ板', en: 'Falling, Floating', zh: '落桥与飞板' },
  { ja: 'お弁当への道', en: 'The Long Way Home', zh: '回家的长路' },
];

/** One line for the levels that show something new. */
export const TIPS: (Words | null)[] = [
  { ja: '板と柱のさかいめに、もちをなげてくっつけよう', en: 'Throw a mochi where the board meets the post: it glues them', zh: '把年糕投到木板和柱子相接的地方，粘住它们' },
  { ja: 'つるつるの板はすべり落ちる', en: 'This board is slippery and slides away', zh: '木板很滑，会自己溜走' },
  { ja: 'もちには重さもある', en: 'Mochi are heavy, too', zh: '年糕也有重量' },
  { ja: '石が先にお弁当箱へ入ってしまう', en: 'The stones will be in the lunch box first', zh: '石头会抢先掉进便当盒' },
  { ja: 'ちょうちんは上へ引っぱる', en: 'The lantern pulls upwards', zh: '灯笼往上拉' },
  { ja: '箱はどこで折れる？', en: 'Where will the boxes give way?', zh: '箱子会从哪里倒？' },
  { ja: '反対がわを重くしよう', en: 'Make the other end heavier', zh: '让另一头更重' },
  { ja: 'まわらないようにとめよう', en: 'Stop it from turning', zh: '别让它转' },
  { ja: 'もちは、あとからぶつかったものもくっつける', en: 'A mochi also catches what bumps into it later', zh: '年糕也能粘住后来撞上它的东西' },
  { ja: 'ちょうちんが板をもっていく', en: 'The lanterns carry the board away', zh: '灯笼会把木板带走' },
  { ja: '綱は一本しか残っていない', en: 'Only one rope is left', zh: '只剩一根绳子了' },
  null, null, null, null,
];
