// Every word outside the talks, three languages.
import type { Ctx } from '../../../engine/api/core';
export type Lang = 'en' | 'ja' | 'zh';
export type T = Record<Lang, string>;
const t = (en: string, ja: string, zh: string): T => ({ en, ja, zh });
export const langOf = (ctx: Ctx): Lang => (ctx.platform.lang.startsWith('ja') ? 'ja' : ctx.platform.lang.startsWith('zh') ? 'zh' : 'en');
export const fill = (w: T, lang: Lang, ...v: (string | number)[]): string => w[lang].replace(/\{(\d)\}/g, (_, i) => String(v[Number(i)]));

export const TITLE = t('A Minute Later', '一分おくれの町', '晚一分钟');
export const NAME: T[] = [t('Bell', 'スズ', '小铃'), t('Joe', 'シュウさん', '老周'), t('Otto', 'カンさん', '阿宽'), t('Granny May', 'ウメさん', '梅奶奶'), t('Pip', 'ミツ', '小满')];
export const WHY: T[] = [t('Her shoelace came undone.', 'くつひもが、ほどけた。', '鞋带松了。'), t('The cat sat down at his door.', 'ネコが戸口にすわった。', '猫坐在门口。'), t('He went back for his glasses.', 'めがねをとりに、もどった。', '忘了拿眼镜。'), t('The kettle is singing.', 'やかんが鳴りだした。', '水壶响了。'), t('One sock is missing.', 'くつしたが片方ない。', '找不到另一只袜子。')];
export const SPOT: Record<string, T> = { B: t('bridge', '橋', '桥头'), K: t('bakery', 'パン屋', '面包店'), P: t('post office', '郵便局', '邮局'), T: t('clock tower', '時計台', '钟楼'), W: t('well', '井戸', '井边'), F: t('ferry', '渡し場', '渡口') };
export const YEAR: T[] = [t('Spring', '春', '春'), t('Summer', '夏', '夏'), t('Autumn', '秋', '秋'), t('Winter', '冬', '冬')];
export const THINGS: T[] = [t('Bench', 'ベンチ', '长椅'), t('Flower box', '花ばこ', '花箱'), t('Street lamp', '街灯', '路灯'), t('Washing line', 'ものほし', '晾衣绳'), t('Wind chime', 'ふうりん', '风铃'), t('Boat of flowers', '花の小舟', '花船'), t('Rain barrel', '雨水だる', '雨水桶'), t('Bird house', '鳥のいえ', '鸟屋'), t('Signpost', '道しるべ', '路牌'), t('Little table', '小さなテーブル', '小圆桌'), t('Book cart', '本の荷車', '书车'), t('Rose arch', 'バラのアーチ', '玫瑰拱门'), t('Swing', 'ぶらんこ', '秋千'), t('Fountain', 'ふんすい', '小喷泉')];
export const TEXT = {
  tagline: t('They miss each other every morning, by a minute.', '毎朝、あと一分ですれちがう。', '他们每天早上都差一分钟错过。'),
  start: t('Start', 'はじめる', '开始'), on: t('Go on', 'つづける', '继续'), house: t('Mornings', '朝をえらぶ', '选早晨'), town: t('Our town', '町をかざる', '布置小城'), daily: t('This morning', '今日の朝', '今天的早晨'), back: t('Back', 'もどる', '返回'), again: t('Once more', 'もう一度', '再来一次'), next: t('Next morning', '次の朝', '下一个早晨'), rest: t('A pause', 'ひとやすみ', '歇一会儿'), out: t('To the mornings', '朝をえらぶ', '回去选早晨'),
  play: t('Let it be morning', '朝にする', '天亮了'), day: t('Morning {0}', '{0}日目の朝', '第 {0} 个早晨'),
  cat: t('Tap his clock: he leaves a minute later.', '時計をタップ。一分おくれて出るよ。', '点他的小钟，让他晚一分钟出门。'), catHer: t('Tap her clock: she leaves a minute later.', '時計をタップ。一分おくれて出るよ。', '点她的小钟，让她晚一分钟出门。'), now: t('Now they meet. Let it be morning!', '会えそう。さあ、朝にしよう！', '碰得上了，按“天亮了”！'),
  bar: t('Drag the sun and watch the morning.', '太陽をひくと、朝が動くよ。', '拖太阳，早晨就跟着走。'), round: t('Tap a face to see the way that person walks.', '顔をタップすると、歩く道が見える。', '点头像，看这个人怎么走。'),
  shy: t('The grey cloud: these two should not meet today.', '灰色の雲の二人は、今日は会わせないで。', '灰云里的两位，今天别让他们碰见。'), blank: t('One cloud is empty. Somebody has a wish and told nobody.', '白紙の雲。だれかの、言えない願い。', '有一朵云是空白的，是谁没说出口的愿望。'),
  rain: t('Rain. The bridge is shut, today’s rounds leave it out.', '雨で橋は通れない。今日はみんな、橋ぬきの道。', '下雨，桥封了，今天大家都不走桥头。'), boat: t('The ferry comes at 3, 7 and 11 minutes and waits for nobody.', '船は3分、7分、11分。だれも待たない。', '船在第 3、7、11 分钟到，谁也不等。'),
  steps: t('New: footprints. Tap a face, the ground shows every minute.', 'あしあと。顔をタップすると、何分にどこか、わかる。', '多了脚印：点头像，地上写着几分钟在哪儿。'), pair: t('New: tap two faces, the sun bar marks when they are together.', '二人の顔をえらぶと、いっしょの時間がわかる。', '点两个头像，时间条上标出他们同在一处的时候。'), tie: t('New: a cord. It turns two chosen clocks together.', 'ひも。えらんだ二人の時計が、いっしょに回る。', '多了绳子：选两人，他们的钟一起转。'), tieNeed: t('Choose two faces first.', '先に、二人の顔をえらんでね。', '先选两个头像。'),
  close: t('So close. There is always this morning again.', 'おしい。同じ朝が、もう一度くるよ。', '就差一点。这个早晨还会再来。'), shame: t('Those two met. Not today, please.', 'あの二人が会っちゃった。今日はだめ。', '那两位碰见了，今天可别。'), off: t('Nearest way: {0} min away', 'いちばん近い答えまで {0} 分', '离最近的办法差 {0} 分钟'),
  look: t('{0} looked towards the {1} for a moment.', '{0}が、{1}のほうを見ていた。', '{0}往{1}那边看了一眼。'), star: t('Star lamps', '星あかり', '星灯'), done: t('A window is lit.', '窓に、明かりがついた。', '一扇窗亮了。'), both: t('Even the wish nobody wrote down!', '言えなかった願いまで、かなった！', '连没写出来的愿望也成全了！'),
  story: t('What they said', 'あの朝のことば', '那天的话'), shut: t('Opens when half of {0} is done.', '{0}の半分がおわると開くよ。', '{0}做完一半就开。'), wait: t('A few mornings before this one first.', 'その前の朝を、もう少し。', '先把前面几个早晨做了。'), untold: t('Not told yet.', 'まだ、だれも知らない話。', '还没有人讲过。'),
  buy: t('Choose something for the town.', '町に置くものをえらんでね。', '选一样东西添给小城。'), put: t('Tap a ring to put it there.', '輪をタップして、置いてね。', '点一个圈，放在那里。'), need: t('{0} more star lamps.', '星あかりが、あと{0}こ。', '还差 {0} 盏星灯。'), move: t('It can move any time: choose it, then a ring.', 'いつでも動かせるよ。えらんで、輪へ。', '随时可以换地方：选它，再点圈。'),
  shop: t('The bookshop is open. One new guest came.', '本屋にお客さんがひとりふえた。', '书店里多了一位客人。'), guests: t('Guests so far: {0}', 'お客さん {0}人', '客人 {0} 位'), end: t('The clock is still a minute slow.\nGood.', '時計はまだ一分おくれている。\nそれでいい。', '钟还是慢一分钟。\n这样就好。'), end2: t('The bookshop opens again. A new morning lies on the counter every day.', '本屋がまた開いた。カウンターには、毎日あたらしい朝。', '书店重新开门了，柜台上每天有一个新的早晨。'), today: t('Today’s is done. Another one tomorrow.', '今日の分はおしまい。また明日。', '今天的做完了，明天还有。'), later: t('+{0}', '+{0}', '+{0}'),
};
