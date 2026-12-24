// Every sentence, in English, Japanese and Chinese, each written for itself.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 0 | 1 | 2;
export type Line = [en: string, ja: string, zh: string];
export const langOf = (ctx: Ctx): Lang => { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' ? 1 : l === 'zh' ? 2 : 0; };
export const say = (l: Line, lang: Lang, ...x: (string | number)[]): string => l[lang].replace(/\{(\d)\}/g, (_, i: string) => String(x[+i] ?? ''));

export const T = {
  title: ['Between the Cries', '売り声のすきま', '叫卖声的缝'], under: ['Everyone here is louder than you. Good thing they breathe.', 'みんな、あなたより声が大きい。でも、息はする。', '这里谁的嗓门都比你大。好在他们也要喘气。'],
  start: ['Lift the lid', 'ふたを開ける', '掀开笼盖'], how: ['How to play', 'あそびかた', '怎么玩'], back: ['Back', 'もどる', '返回'], more: ['Other streets', 'ほかの通り', '别的街'], day: ['Day {0}', '{0}日め', '第 {0} 天'], next: ['Next day', 'つぎの日', '下一天'], again: ['Same day again', 'もういちど、この日', '这一天再来'], stall: ['My stall', 'じぶんの店', '我的摊子'],
  paused: ['Everyone holds their breath', 'みんな、息をとめている', '全街屏住呼吸'], resume: ['Go on', 'つづける', '继续'], quit: ['Pack up', '店をたたむ', '收摊'],
  today: ['Next to you today', 'きょうの、おとなり', '今天的隔壁'], hear: ['Tap to hear them', 'おすと、声がきける', '点一下，听他喊'], round: ['{0} beats', '{0}拍でひとまわり', '{0} 拍一轮'], basket: ['Ten to take along', '持っていく十句', '带哪十句'], basketN: ['{0} of 10', '{0}／10', '{0}／10'], grey: ['Grey: longer than any gap today', '灰色は、きょうのすきまより長い', '灰的：比今天最大的缝还长'], need: ['Call {0} people over', '{0}人よぶ', '要招来 {0} 人'],
  h0: ['He cries three beats. The next five are yours', '三拍さけぶ。あとの五拍は、あなたの', '他喊三拍，后面五拍是你的'], h1: ['Now! Tap a cry', 'いま！ どれかをおす', '现在！点一句'], h2: ['The longer the cry, the more people. It has to fit', '長いほど、人がくる。はみ出したら、だめ', '越长招来的人越多，可得塞得下'], h3: ['Start right behind him: half as many again', 'おわった瞬間につづけると、五わり増し', '他刚说完就接上，多来一半'],
  drown: ['Nobody heard a word', 'ひとことも聞こえなかった', '一个字也没人听见'], tail: ['Right on his heels!', 'つづきを、いただき', '接得正好'], breath: ['Breathing in', '息つぎ', '换气'], swap: ['Swap one', '一句かえる', '换一句'], swapping: ['Which one goes? It costs two beats', 'どれをかえる？ 二拍かかる', '换哪句？要花两拍'],
  won: ['Sold out before the goose sat down', 'がちょうが座るまえに、売り切れ', '鹅还没坐下，卖完了'], lost: ['You ate the last four yourself', 'のこり四つは自分で食べた', '剩的四个自己吃了'], came: ['{0} came, {1} needed', '{0}人きた（目標 {1}人）', '来了 {0} 人，要 {1} 人'], left: ['Gaps you left empty, in beats', '使わなかったすきま（拍）', '没用上的缝，有几拍'], gift: ['A regular brings {0}', '常連さんが、{0}をくれた', '常客带来了{0}'], teach: ['And teaches you a line of six beats', '六拍のせりふも、おしえてくれた', '还教了你一句六拍的'],
  shop: ['Something for the stall', '店のために', '给摊子添点什么'], buy: ['Take it', '買う', '要了'], got: ['Have it', 'ある', '有了'], learn: ['Learn a line', 'せりふを、おぼえる', '学一句'], coins: ['{0} coins', '{0}枚', '{0} 枚'], none: ['Nothing left to buy. Just shout.', 'もう買うものはない。あとは声だけ。', '没什么可添的了，剩下全靠喊。'],
  box: ['A higher crate', '高い木箱', '站高一点的木箱'], boxL: ['Every cry brings 12% more', 'どの声も、人が12％ふえる', '每句多招 12%'], tea: ['Throat tea', 'のどのお茶', '润喉茶'], teaL: ['Lines of 3 and more: one beat less breath', '三拍からは、息つぎが一拍みじかい', '三拍以上换气少 1 拍'], teaL2: ['Lines of 2 and more: one beat less again', '二拍からも、さらに一拍みじかい', '两拍以上再少 1 拍'], mind: ['A better memory', '物おぼえ', '记性'], mindL: ['Five lines at hand instead of four', '手もとに、五句', '手里有五句'], cheek: ['Cheek', 'あつかましさ', '接话的胆子'], cheekL: ['A bit early or late still counts as right behind', 'すこしずれても「つづき」になる', '接话早点晚点也算'],
  end: ['The whole street waits for you', '通りぜんぶが、あなたを待っている', '整条街等着你喊那一句'], end1: ['The choir comes to its last “Aaah”. Then, for once, nobody makes a sound.', '合唱団の、さいごの「あー」。そして、だれも、なにも言わない。', '合唱队唱完最后一个“啊——”。头一回，谁也没出声。'], end2: ['“Buns.” You did not even shout it.', '「まんじゅう」。さけびも、しなかった。', '“包子。”你都没用喊的。'],
  week: ['This week’s street', '今週の通り', '这周的街'], weekL: ['The same three neighbours for everybody. Your best: {0}', 'だれにとっても、おなじ三人。最高 {0}人', '这一周谁来都是这三位。你最多 {0} 人'], own: ['Build a street', '通りをつくる', '自己编街'], ownL: ['Choose three neighbours and who is how many beats ahead.', '三人をえらんで、何拍はやいかを決める。', '挑三位邻居，定谁早走几拍。'], ahead: ['{0} ahead', '{0}拍はやい', '早 {0} 拍'], test: ['Try it', '店を出す', '出摊'], rate: ['Somebody ordinary would call {0} people here.', 'ふつうの人なら、{0}人くらい。', '一般人在这儿大概招 {0} 人。'], tight: ['Too noisy: there is hardly a gap.', 'うるさすぎて、すきまがない。', '太吵了，几乎没有缝。'], days: ['Any day again', 'すきな日を、もういちど', '回到哪一天'],
  how1: ['Your neighbours cry in rounds. The ribbon shows what has been cried, never what comes. Listen for the beats where all of them are silent.', 'おとなりは、きまった拍でさけぶ。下の帯にのこるのは、もうさけんだ分だけ。みんなが黙る拍を、聞いておぼえる。', '隔壁各按各的圈子喊。带子上只有喊过的，不预告。听出他们都闭嘴的那几拍。'],
  how2: ['Tap a line to cry it. The squares on it are its beats: all must fall into the gap, or nobody hears a word. Then you need breath.', 'せりふをおすと、さけぶ。四角の数が拍の数。すきまからはみ出すと、だれにも聞こえない。そのあとは息つぎ。', '点一句就喊。上面几个方块就是几拍，全塞进缝里才有人听见，漏出来就白喊。喊完要换气。'],
  how3: ['Long lines call more people. Starting right behind a neighbour brings half as many again.', '長いほど、人がくる。おとなりが言いおわった瞬間につづけると、五わり増し。', '越长招的人越多。隔壁话音刚落就接上，多来一半。'],
  keysK: ['1 to 5: cry　Q, then a number: swap　Esc: pause', '1〜5：さけぶ　Qのあと数字：かえる　Esc：とめる', '1 到 5：喊　Q 再按数字：换　Esc：停'], keysP: ['A, X, B, Y, RB: cry　LB, then a button: swap', 'A・X・B・Y・RB：さけぶ　LBのあと：かえる', 'A X B Y RB：喊　LB 再按：换'], keysT: ['Tap a line. “Swap one” changes a line you do not want', 'せりふをおす。いらない一句は「かえる」で', '点哪句喊哪句，不想要的用“换一句”'],
} satisfies Record<string, Line>;

export const WHO: { name: Line; cry: Line; talk: Line }[] = [
  { name: ['Big Hai, fish', '魚屋の大海', '卖鱼的大海'], cry: ['Straight out of the sea—', 'とれたての——', '刚捞上来的——'], talk: ['FRESH FISH! ...sorry, did that spill your soup?', 'しんせーん！……ごめん、スープこぼれた？', '新鲜的鱼！……对不住，汤洒了没？'] },
  { name: ['The knife grinder', '研ぎ屋', '磨刀的'], cry: ['Scissors— / Knives—', 'はさみー／ほうちょうー', '磨剪子——／磨菜刀——'], talk: ['Twelve beats. My father did it in thirteen.', '十二拍。おやじは十三拍だった。', '十二拍一轮。我爹那会儿是十三拍。'] },
  { name: ['The tofu girl', 'とうふ屋の子', '豆腐姑娘'], cry: ['Toot.', 'プー。', '嘟。'], talk: ['Toot means tofu. Everyone knows.', 'プーは、とうふ。みんな知ってる。', '嘟就是豆腐，谁不知道。'] },
  { name: ['The fruit man', '果物屋', '卖水果的'], cry: ['Sweet or free!', 'あまくなきゃタダ！', '不甜不要钱'], talk: ['Nobody has ever said it was not sweet. They would have to finish it first.', '「あまくない」って言われたことはない。ぜんぶ食べてからじゃないとね。', '从来没人说不甜，得先吃完才能说。'] },
  { name: ['Mrs Gu, cloth', '布屋の顧さん', '卖布的顾太太'], cry: ['A coat to last until your grandson weds—', 'お孫さんの結婚式まで着られる——', '做一件能穿到你孙子结婚的——'], talk: ['Five beats. Not four. Five.', '五拍です。四拍ではなく。', '五拍，不是四拍。'] },
  { name: ['The goose', 'がちょう', '鹅'], cry: ['Honk.', 'ガー。', '嘎。'], talk: ['Honk. (The goose is not for sale. The goose is the boss.)', 'ガー。（売り物じゃない。店主だ。）', '嘎。（鹅不卖，鹅是老板。）'] },
  { name: ['The tinker', '鋳かけ屋', '补锅的'], cry: ['Clang, clang, clang', 'カン、カン、カン', '当，当，当'], talk: ['Three knocks. The fourth one makes the hole.', '三回まで。四回めで穴があく。', '敲三下。第四下就又漏了。'] },
  { name: ['The sweet seller', 'あめ屋', '卖糖的'], cry: ['Does it stick?', '歯につく？', '粘牙不粘牙？'], talk: ['Nine to a round. I gave one away once, and it stayed like that.', 'ひとまわり九拍。一つまけたら、そのまんま。', '九拍一轮。有回多送了一颗，就这么定下来了。'] },
  { name: ['The choir', '合唱団', '合唱队'], cry: ['Aaaaaah—', 'あーーーー', '啊————'], talk: ['We only rehearse. For sixteen beats we look for the page.', '練習です。十六拍は、ページをさがしています。', '我们在排练。那十六拍是在找谱子。'] },
  { name: ['The rag man', '廃品回収', '收废品的'], cry: ['Ting-a-ling', 'チリン、チリン', '叮铃'], talk: ['I never shout. The bell does. I am very shy.', '声は出さない。鈴まかせ。はずかしがりなので。', '我从来不喊，铃替我喊，我怕生。'] },
];
export const CRY: Line[] = [
  ['Buns!', 'まんじゅう！', '包子！'], ['Hot!', 'あつあつ！', '热的！'], ['Fresh from the pot.', 'いま、ふけたよ。', '刚出笼。'], ['Thin skin, look.', '皮がうすいよ。', '皮薄哎。'], ['Pork or greens.', '肉も、野菜も。', '肉的菜的。'], ['Not him. Me.', 'あっちじゃなく、こっち。', '别看他，看我。'],
  ['And then you bite—', 'がぶっと、いくと——', '一口咬下去——'], ['Won’t burn your tongue.', '舌は、やけないよ。', '不烫嘴的。'], ['One for the little one.', '子どもに、ひとつ。', '给孩子带一个。'], ['He’s eating one too.', 'おとなりも、食べてるよ。', '隔壁那位也在吃。'], ['My mum eats these.', 'うちの母も、食べてる。', '我妈也吃这个。'], ['Gone when I say three.', '三つかぞえたら、ないよ。', '数到三就没了。'],
  ['Eat first, quarrel later.', 'けんかは、食べてからでも。', '吃了再吵架不迟。'], ['More filling than I have words.', '口数より、具が多いよ。', '馅儿比我话还多。'], ['You’ve walked past three times. I saw.', '三回とおったね。見てたよ、ぜんぶ。', '你走过去三回了，我都看见了。'], ['Skip it now, dream of it tonight.', 'いま買わないと、夜、夢に出る。', '今天不买，今晚想。'], ['Yesterday’s are not here. Not here at all.', 'きのうの残りは、ここにはないよ。ほんとに。', '昨天没卖完的不在这儿啊。'], ['He’s right. And he’s even righter with a bun.', 'その人の言うとおり。まんじゅうがあれば、もっとそのとおり。', '他说得对，配着包子就更对了。'],
];
/** What the regulars bring, one for each day. */
export const GIFTS: Line[] = [
  ['spring onions', 'ねぎ', '一把葱'], ['a louder lid', 'よく鳴るふた', '一个更响的笼盖'], ['a paper fan', 'うちわ', '一把扇子'], ['a goldfish', '金魚', '一条金鱼'], ['a stool with three legs', '三本足のいす', '三条腿的凳子'], ['a whetstone', '砥石', '一块磨刀石'], ['a pear', '梨', '一个梨'], ['chilli', 'とうがらし', '一串辣椒'], ['a small bell', '小さい鈴', '一只小铃铛'],
  ['a red ribbon', '赤いリボン', '一根红绳'], ['a goose feather', 'がちょうの羽', '一根鹅毛'], ['a melon slice', 'すいか', '一牙西瓜'], ['a tofu horn', 'とうふのラッパ', '豆腐喇叭'], ['one goose egg', 'がちょうの卵', '一只鹅蛋'], ['a coat button', 'ボタン', '一颗大衣扣'], ['a sweet', 'あめ', '一颗糖'], ['a mended ladle', 'なおしたおたま', '补好的勺'], ['a kite', '凧', '一只风筝'], ['a pot with a patch', 'つぎはぎの鍋', '打补丁的锅'],
  ['a new apron', '新しい前かけ', '一条新围裙'], ['a page of music', '楽譜、一まい', '一页谱子'], ['a lantern', 'ちょうちん', '一盏灯笼'], ['a teacup', '湯のみ', '一只茶杯'], ['a cat', '猫', '一只猫'], ['a flower', '花', '一朵花'],
];
