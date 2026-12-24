// Every word of the game in three languages.
import type { Ctx } from '../../../engine/api/core';
export type Lang = 'en' | 'ja' | 'zh';
export type T = Record<Lang, string>;
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang; return l.startsWith('zh') ? 'zh' : l.startsWith('ja') ? 'ja' : 'en'; };
const t = (en: string, ja: string, zh: string): T => ({ en, ja, zh });
export const fill = (s: T, lang: Lang, ...n: (string | number)[]): string => n.reduce<string>((q, v, i) => q.replace(`{${i}}`, String(v)), s[lang]);

export const TITLE: Record<Lang, [string, string]> = { en: ['Two Coats', 'Into One'], ja: ['二着で', '一着'], zh: ['两件', '并一件'] };
export const TEXT = {
  tagline: t('Shape from the left. Color from the right.', 'かたちは左から、色は右から。', '款式听左边的，颜色听右边的。'),
  start: t('Open the shop', '店をあける', '开门'), days: t('Ten days', '十日間', '十天'), book: t('Sample book', '見本帳', '样衣册'), window: t('Shop window', 'ショーウィンドウ', '橱窗'), shop: t('Haberdashery', '道具を買う', '买东西'), endless: t("Somebody else's rail", 'よその店のコート', '别人家的横杆'),
  back: t('Back', 'もどる', '返回'), go: t('Start', 'はじめる', '开始'), next: t('Next day', 'つぎの日へ', '下一天'), again: t('Again', 'もう一度', '再来'), on: t('Go on', 'つづける', '继续'), leave: t('Leave', 'やめる', '不玩了'), pause: t('A short rest', 'ひとやすみ', '歇一会儿'), restart: t('Rail again', 'この列をやり直す', '这根重来'),
  day: t('Day {0}', '{0}日目', '第 {0} 天'), rail: t('Rail {0} of 3', '{0}列目／3', '第 {0} 根／3'), pass: t('Goal {0}', '目標 {0}', '过关 {0}'), full: t('Full {0}', '満点 {0}', '满分 {0}'), best: t('Best {0}', '最高 {0}', '最好 {0}'), empty: t('Empty rails', '空にした列', '空了的横杆'),
  sold: t('All', '全部', '买齐'), later: t('Something new after day {0}', '{0}日目のあとに新しい品', '第 {0} 天以后有新东西'),
  // The first minute.
  push: t('Push this one into its neighbor.', 'となりへ、そっと押してみて。', '把它往旁边那件上推。'), give: t('Now hand it to the customer.', 'できたら、お客さんへ。', '做好了，拖到客人身上。'), rule: t('The left coat gives the shape, the right one the color.', '左のコートのかたちに、右のコートの色。', '左边那件给款式，右边那件给颜色。'),
  direct: t('One coat is already right. Just hand it over.', 'そのままで、ぴったりの服もあります。', '有一件正好，不用并，直接送。'), trims: t('Every trim stays on. Every one.', 'かざりは、ぜんぶ残ります。', '装饰一样都不会掉。'), ends: t("Look at the two ends. The middle's just there for its trims.", '両はしを見て。まんなかは、かざりだけの役目。', '看两头，中间的只管出装饰。'), plain: t('Plain cloth: no shape, no color. It takes the other one\'s.', '生地だけの服。かたちも色も、相手のものになる。', '素坯：没有款式和颜色，听另一件的。'),
  any: t('"Any color" really means any color.', '「何色でも」なら、色は気にしない。', '“随便什么颜色”，颜色就不用管。'), scissors: t('Scissors snip every trim off the coat to their left.', 'ハサミは、左のコートのかざりを全部はずす。', '剪刀把左边那件的装饰全拆掉。'), jacket: t('A new shape: the blouson, tight at the hem.', '新しいかたち、ブルゾン。すそがきゅっと細い。', '新款式：夹克，下摆是收紧的。'), rush: t('A clock: serve someone behind them first and they leave.', '時計の人は、後ろの人を先にすると帰ってしまう。', '带钟的客人：先送了后面的人，他就走。'), brass: t('A new trim: four brass buttons.', '新しいかざり、金ボタン四つ。', '新装饰：四颗铜扣。'), last: t('Twenty-odd coats, eight people. Start with the last one.', '二十着あまりに、お客さん八人。最後の人から考えて。', '二十多件，八位客人。先想最后那位。'),
  hookTip: t('Spare hook: carry one coat to another gap.', '予備のフック：一着だけ、べつの場所へかけられる。', '多余的挂钩：可以把一件挂到别处。'),
  sorry: t('Say sorry  −10', 'おことわり −10', '说对不起 −10'), want: t('any color', '何色でも', '颜色随意'), left: t('I am off.', 'では、失礼。', '那我走了。'),
  // What a customer says.
  cut: t('That is not the shape I asked for.', 'かたちが、ちがいます。', '款式不对，我要的不是这样。'), color: t('Lovely, but the wrong color.', 'すてき。でも色がちがう。', '好看，可是颜色不对。'), perfect: t("Perfect. I'll button it on the stairs.", 'ぴったり。ボタンは階段でとめます。', '正好，扣子我下楼再扣。'), served: t("You served them first. I'm off.", '先にあちらを？ では、失礼。', '先给别人做了？那我走了。'), train: t('My train leaves in a coat and a half.', '電車が出るまで、コート一着半。', '离开车还有一件半大衣的工夫。'),
  pinned: t("I pinned one for the last customer. You don't have to look.", '最後の人の一着に、ピンをとめました。', '我别了一枚针：这件留给最后那位。'), dont: t("Don't sew it because you can.", '縫えるからって、縫わないの。', '别因为能缝就缝。'), swing: t('Empty rail. Listen to it swing.', 'からっぽ。ほら、ゆれる音。', '空了，听它晃。'), none: t('Not a coat left.', '一着も残っていません。', '一件不剩。'), over: t('{0} left on the rail.', '{0}着、残りました。', '横杆上还剩 {0} 件。'), who: t('Who hangs scissors on a coat rail?', 'コートの棒にハサミをかけたのは誰？', '谁把剪刀挂在衣架上的？'), cape: t('It was a red cape a second ago!', 'さっきまで赤いマントだったのに！', '刚才还是红斗篷呢！'),
  won: t("Good day's sewing.", 'よく縫いました。', '今天缝得不错。'), lost: t('Same rail tomorrow.', 'あしたも同じ服です。', '明天还是这几根横杆。'), think: t('Think it over: the same people come again.', '同じお客さんが来ます。考えておいて。', '客人也还是这些，想想再来。'), bell: t('Three empty rails! A bell for the door.', '三列とも空っぽ。入り口に鈴を。', '三根全空！门口挂上一只铜铃。'), points: t('Points', '点数', '分数'), pay: t('Thread', '糸', '线轴'), fresh: t('New in the book', '見本帳に追加', '画进样衣册'),
  end1: t('Ten days, and every coat has gone home with somebody.', '十日たって、コートはみんな、だれかと帰りました。', '十天过去，每件大衣都跟着一个人回家了。'), end2: t('The boss hangs up her tape measure. "Two of anything make a third."', '店主はメジャーをかけて言う。「二つあれば、三つめができるの」', '店主挂起软尺：“有了两样，就能有第三样。”'), end3: t('Next door, there is another full rail…', 'おとなりにも、服のいっぱいかかった棒があるらしい…', '听说隔壁那家，也挂着满满一横杆……'),
  bookTip: t('{0} of 240 shapes, colors and trims', '240種のうち {0}種', '240 种里有 {0} 种'), pick: t('Choose a coat for the dummy', '人台に着せる服をえらぶ', '给人台选一件'), dressTip: t('Tap a dummy to dress it. People walk by and remember.', '人台をえらんで着せかえ。通る人がまねをします。', '点人台换衣服，路过的人会学着穿。'), nothing: t('Coats you have made come into this book.', '作ったコートが、ここにのります。', '做过的大衣都会画在这里。'),
  size: t('{0} coats', '{0}着', '{0} 件'), emptied: t('Emptied! Next time: {0} coats.', '空っぽ！ つぎは {0}着。', '空了！下一根 {0} 件。'), same: t('The next one has {0} coats again.', 'つぎも {0}着です。', '下一根还是 {0} 件。'), endTip: t('A new rail every time. The first person wants a coat missing from your book.', '毎回ちがう列。最初の人は、見本帳にない服をほしがる。', '每次一根新的。第一位客人要的，是样衣册里还缺的。'), record: t('Longest emptied: {0}', '最高記録 {0}着', '最多空过 {0} 件'),
};
export const CUTS: T[] = [t('Long coat', 'ロングコート', '长大衣'), t('Short coat', 'ショートコート', '短外套'), t('Cape', 'マント', '斗篷'), t('Blouson', 'ブルゾン', '夹克')];
/** "I asked for no belt" and "Where is my belt?", by trim: collar, belt, pockets, buttons. */
export const NO: T[] = [t('I asked for no fur collar.', '毛のえりは、いらないと言いました。', '我说过不要毛领。'), t('I asked for no belt.', 'ベルトは、いらないと言いました。', '我说过不要腰带。'), t('I asked for no pockets.', 'ポケットは、いらないと言いました。', '我说过不要口袋。'), t('I asked for no brass buttons.', '金ボタンは、いらないと言いました。', '我说过不要铜扣。')];
export const WHERE: T[] = [t('Where is my fur collar?', '毛のえりは、どこですか。', '我的毛领呢？'), t('Where is my belt?', 'ベルトは、どこですか。', '我的腰带呢？'), t('Where are my pockets?', 'ポケットは、どこですか。', '我的口袋呢？'), t('Where are my brass buttons?', '金ボタンは、どこですか。', '我的铜扣呢？')];
export const GOODS: Record<'hook' | 'bench' | 'book', { name: T; tip: T }> = {
  hook: { name: t('Spare hook', '予備のフック', '多余的挂钩'), tip: t('Carry a coat to another place, once a rail (then twice)', '一列に一度（つぎは二度）、服をかけかえられる', '每根横杆能把一件（两件）挂到别处') },
  bench: { name: t('Bench', '長いす', '长椅'), tip: t('Three (then four) people at once: choose who is first', '三人（つぎは四人）が並ぶ。だれからでもいい', '同时坐三位（四位）客人，先做谁都行') },
  book: { name: t('Order book', '予約帳', '预约本'), tip: t('See what the next two (then four) people want', 'つぎの二人（つぎは四人）の注文が見える', '往后多看两位（四位）客人要什么') },
};
