// Everything that is said, in three languages, each written on its own.
import type { Good, Id } from './rules';

export type Lang = 'en' | 'ja' | 'zh';
export type Line = Record<Lang, string>;
const l = (en: string, ja: string, zh: string): Line => ({ en: en, ja: ja, zh: zh });

export const WORDS: Record<string, Line> = {
  title: l('Keep Them Ticking', 'とまるな時計店', '别让钟停'), tagline: l('Every clock wants a tug on its own beat.', '時計はみんな、せっかちとのんびり。', '有的急，有的慢，绳子只有三根。'),
  start: l('Open the shop', '店をあける', '开门'), street: l('The nights', '夜を選ぶ', '选一夜'), shop: l('For the shop', '店のもの', '店里的东西'), book: l('Clock book', '時計帳', '钟谱'), settings: l('Sound delay', '音のずれ', '声音校准'),
  hang: l('Hold a rope to hang it', 'ひもを長押しして掛ける', '按住一根绳，把它挂上'), hangGo: l('Let go on the beat', '拍にあわせて、はなす', '合着拍子松手'), pull: l('Tug when the hand points up', '針が真上にきたら、引く', '指针朝上的时候拉一下'),
  gone: l('Let it go next door', 'おとなりへどうぞ', '让它去隔壁'), empty: l('Nobody was due', 'まだ早い', '谁都没到点'), near: l('Almost', 'おしい', '差一点'), late: l('Missed', 'すぎた', '过了'),
  stop1: l('One stopped. Two more and we close', 'ひとつ止まった。あとふたつで閉店', '停了一只，再停两只就得关门'), stop2: l('Two stopped. Hold on to the rest', 'ふたつ止まった。あとは守って', '停了两只，守住剩下的'),
  dawn: l('Dawn. All paid', '夜明け。お代いただきました', '天亮了，工钱都结了'), short: l('Short by # coins', 'あと#枚', '还差 # 枚'), closed: l('Closed early', '早じまい', '提前关门'), last: l('Nobody else comes. Ringing together pays more', 'もう客は来ない。そろえば、お代が増える', '不再来客人了，一起响给得更多'),
  night: l('Night #', '#夜目', '第 # 夜'), goal: l('Goal #', '目標 #', '目标 #'), coins: l('# coins', '#枚', '# 枚铜钱'), best: l('Best #', '最高 #', '最多 #'), toShop: l('+# for the shop', '店に +#', '归店里 +#'),
  chorus: l('# together', '#つ、そろった', '# 只合鸣'), most: l('Most together: #', 'いちばんそろった数 #', '最多一起响 #'), stopped: l('Stopped: #', '止まった数 #', '停了 #'),
  again: l('Once more', 'もう一度', '再来一夜'), next: l('Next night', '次の夜へ', '下一夜'), back: l('Back', '戻る', '回去'), go: l('Go on', 'つづける', '接着来'), pause: l('A short rest', 'ひとやすみ', '歇一会儿'), leave: l('Close the shop', '店をしめる', '关店'),
  yours: l('Yours', 'ある', '有了'), shopCoins: l('Shop box: #', '店の箱 #', '店里的钱 #'), locked: l('First the night before', 'まず、前の夜を', '先过前一夜'),
  every: l('every # beats', '#拍ごと', '# 拍一回'), every35: l('3 beats, then 5', '3拍、つぎに5拍', '3 拍、5 拍轮着'), pays: l('pays #', '#枚', '# 枚'), winds: l('# notches', 'ぜんまい#', '发条 # 格'), meets: l('Rings with', 'いっしょに鳴る', '和谁合鸣'), beats: l('# beats', '#拍', '# 拍'), stamp: l('Brass stamp', '真鍮の判', '铜章'), unmet: l('Not met yet', 'まだ会っていない', '还没见过'),
  long: l('No dawn', '明けない夜', '不天亮的夜'), longNote: l('Clocks keep coming until three have stopped.', '三つ止まるまで、客は来つづける。', '客人一直来，停三只才结束。'), held: l('You lasted # beats', '#拍、もった', '撑了 # 拍'), rank: l('Ranking', '順位', '排行'),
  own: l('A night of your own', '自分の夜', '自己写一夜'), ownNote: l('Up to seven clocks. The word below brings the same night to a friend.', '時計は七つまで。下の合言葉で、友だちも同じ夜。', '最多七只钟。把下面的短码告诉朋友，就是同一夜。'), play: l('Play', 'はじめる', '开始'), clear: l('Clear', '消す', '清空'), enter: l('A friend\'s word', '友だちの合言葉', '朋友的短码'), wrong: l('No night has that word', 'その合言葉の夜はない', '没有这个短码'),
  tune: l('Tap with the steps. Eight times.', '足音にあわせて、八回。', '跟着脚步声点八下。'), tuned: l('Delay: # ms', 'ずれ：#ミリ秒', '差 # 毫秒'), less: l('Earlier', '早く', '早一点'), more: l('Later', '遅く', '晚一点'), tap: l('Tap', 'たたく', '点'),
  mouse: l('J, K and L tug the three ropes', 'J・K・Lで、三本のひも', 'J、K、L 是三根绳'), oil: l('Hold a rope for a beat: the lowest clock goes home', 'ひもを一拍長押し：下の時計を返す', '按住一整拍，最下面那只还给客人'),
  end: l('The tower goes again', '塔の時計が、また動く', '钟楼又走起来了'),
};
export const STREETS: { name: Line; tale: Line }[] = [
  { name: l('Well Lane', '井戸小路', '井巷'), tale: l('Grandpa hurt his leg. He says from the back room: "Four beats is a kitchen. Start with that."', 'おじいちゃんは足をくじいた。奥の部屋から声がする。「四拍は台所だ。そこから始めな。」', '爷爷扭了脚，隔着里屋的门说：“四拍的是厨房钟，从它开始。”') },
  { name: l('The Docks', '船着き場', '码头'), tale: l('A sailor says: the tower used to call them home. One night it did not.', '船乗りが言う。昔は塔の鐘で帰ってきた。ある晩、鳴らなかった。', '船员说，从前听着钟楼回港。有一晚，它没有响。') },
  { name: l('Theatre Street', '芝居通り', '剧院街'), tale: l('The dancer remembers: that night your grandpa ran past in his apron, without a coat.', '踊り子はおぼえている。あの晩、前かけのまま、上着も着ずに走っていったって。', '跳舞的人记得，那晚你爷爷系着围裙跑过去，外套都没穿。') },
  { name: l('Station Front', '駅前', '车站前'), tale: l('The station master kept a ticket. "He was here to meet someone. The last train was late."', '駅長は切符を取ってあった。「人を迎えに来たんだ。終列車が遅れてな。」', '站长留着一张票：“他是来接人的，末班车晚点了。”') },
  { name: l('Under the Tower', '塔の下', '钟楼下'), tale: l('Grandpa, very quietly: "It was your grandmother. I forgot to wind it. I never told her."', 'おじいちゃんが、小さな声で。「おばあちゃんを迎えに行った。巻くのを忘れた。言えなかった。」', '爷爷小声说：“是去接你奶奶。我忘了上弦，一直没告诉她。”') },
];
export const FINAL: Line = l('You pull the rope he did not pull that night. Far up, something turns over, clears its throat, and strikes.', 'あの晩、引かれなかったひもを、引く。ずっと上のほうで、なにかが寝返りをうち、せきばらいをして、鳴った。', '那晚他没拉的一下，你替他拉了。高高的上面，有个东西翻了个身，清了清嗓子，响了。');
/** Yu, twelve, quick mouth, careful heart. */
export const YU: Line[] = [
  l('Four beats, four beats, six. No, eight. Hang on.', 'よん、よん、ろく。ちがう、はち。ちょっと待って。', '四拍，四拍，六……不对，八。等一下。'), l('If two of them ring together, Grandpa says they\'re friends.', 'いっしょに鳴る時計はなかよしだって、おじいちゃんが。', '爷爷说，一起响的钟是好朋友。'), l('I\'m not letting go of the sleepy one. It tries so hard.', 'ねぼすけの時計は返さない。がんばってるもん。', '懒钟我不还，它已经很努力了。'), l('Three and six on one rope. I drew it on my hand.', '三と六は同じひも。手にも書いといた。', '三拍和六拍挂一根，我写在手上了。'),
];
export const GRANDPA: Line[] = [
  l('Don\'t look at them all. Listen for the one that\'s missing.', 'ぜんぶ見るな。足りない音を聞け。', '别都盯着看，听听少了谁。'), l('Seven is a rude number. Give it its own rope.', '七は礼儀知らずだ。ひもを一本やれ。', '七拍的不懂礼貌，单给它一根绳。'), l('Hang it two beats later and they meet every time. Try.', '二拍おそく掛けてみな。毎回そろう。', '晚两拍挂，它俩回回碰头，你试试。'), l('You may let one go. Next door needs clocks too.', 'ひとつ、ゆずってもいい。となりだって時計屋だ。', '放走一只也行，隔壁也是开钟表店的。'), l('That tower stopped on my watch. Twenty years.', '塔の時計はな、わしの番で止まった。二十年になる。', '钟楼是在我当班时停的，二十年了。'),
];
export const CLOCKS: Record<Id, { name: Line; line: Line }> = {
  watch: { name: l('Pocket watch', '懐中時計', '怀表'), line: l('"I\'m late, I\'m late."', '「おくれる、おくれる」', '“要迟到了，要迟到了。”') }, tea: { name: l('Tea clock', 'お茶時計', '茶钟'), line: l('"It has steeped."', '「いい色になりました」', '“茶泡好了。”') },
  ball: { name: l('Ball clock', '舞踏時計', '舞会钟'), line: l('"One two three, one two three."', '「いち、に、さん」', '“一二三，一二三。”') }, kitchen: { name: l('Kitchen clock', '台所時計', '厨房钟'), line: l('"Soup first."', '「まず、スープ」', '“先喝汤。”') },
  doctor: { name: l('Doctor\'s clock', 'お医者の時計', '医生钟'), line: l('"Breathe in. Now."', '「はい、吸って」', '“吸气，好。”') }, twin: { name: l('Two-faced clock', '両面時計', '双面钟'), line: l('"Short. Lo-o-ong."', '「みじかく。なが～く」', '“短，长——”') },
  ship: { name: l('Ship\'s clock', '船時計', '船钟'), line: l('"She rolls."', '「ゆれるぞ」', '“船要晃了。”') }, rain: { name: l('Raindrop clock', '雨だれ時計', '雨滴钟'), line: l('"…"', '「…」', '“……”') },
  mantel: { name: l('Mantel clock', '置き時計', '座钟'), line: l('"All in good time."', '「あわてず、さわがず」', '“不急，不急。”') }, station: { name: l('Station clock', '駅の時計', '站台钟'), line: l('"Exactly."', '「定刻」', '“准点。”') },
  night: { name: l('Night-shift clock', '夜番時計', '夜班钟'), line: l('"Is it still today?"', '「まだ今日？」', '“还是今天吗？”') }, floor: { name: l('Longcase clock', 'のっぽ時計', '落地钟'), line: l('"I see far from here."', '「ここは眺めがいい」', '“我这儿看得远。”') },
  lazy: { name: l('Lazy clock', 'ねぼすけ時計', '懒钟'), line: l('"Five more beats."', '「あと五拍…」', '“再睡五拍……”') }, grand: { name: l('Grandfather clock', 'おじいさん時計', '祖父钟'), line: l('"In my day, twelve was short."', '「昔は、十二拍なんてすぐだった」', '“我们那会儿，十二拍算短的。”') },
  tower: { name: l('Tower clock', '塔の時計', '塔钟'), line: l('"The whole town listens."', '「町じゅうが聞いている」', '“全城都听着呢。”') },
};
export const GOOD: Record<Good, { name: Line; text: Line }> = {
  tongue: { name: l('Polished clapper', 'みがいた舌', '擦亮的铃舌'), text: l('A new clock clicks just before its first three times.', '新しい時計は、はじめの三回だけ「こつ」と教える。', '新钟头三次快到点时，轻轻“嗒”一声。') }, rope: { name: l('Third rope', '三本目のひも', '第三根绳'), text: l('One more hand\'s worth of clocks.', '分けかたが、ひとつ増える。', '能多分一类。') },
  oil: { name: l('Loosening oil', 'ゆるめ油', '松油'), text: l('Hold a rope for a beat to give its lowest clock back. Costs 5.', 'ひもを一拍長押しで、下の時計を返せる。5枚かかる。', '按住一整拍，把最下面那只还给客人，赔 5 枚。') }, spring: { name: l('Spare spring', '予備のぜんまい', '备用发条'), text: l('Every clock has one notch more.', 'どの時計も、ぜんまいがひとつ多い。', '所有的钟多一格发条。') },
  chalk: { name: l('Chalk board', '黒板', '粉笔牌'), text: l('Counts the beats left for one rope. Tap the board to move it.', '一本のひもの残り拍を書く。ふれると場所を変える。', '写着一根绳上还剩几拍，点它换绳。') }, bell: { name: l('Door bell', '玄関のベル', '门铃'), text: l('Shows who comes next, sixteen beats ahead.', '十六拍前に、次の客がわかる。', '提前十六拍看见下一位客人。') },
  wood: { name: l('Singing wood', '鳴り木', '合鸣木'), text: l('Three or more together pay half as much again.', '三つ以上そろうと、さらに半分増える。', '三只以上一起响，再多一半。') }, spring2: { name: l('Second spring', '二巻き目のぜんまい', '第二盘发条'), text: l('And one notch more.', 'さらにひとつ多い。', '再多一格发条。') },
  shelf: { name: l('Waiting shelf', '待ち棚', '暂存柜'), text: l('Tap the waiting clock to put it by for later.', '待っている時計にふれると、棚に置ける。', '点一下柜台上的钟，先放着，以后再挂。') }, lamp: { name: l('Night lamp', '夜の灯', '夜灯'), text: l('The chalk counts for all three ropes.', '黒板が、三本ぶんになる。', '三根绳都有粉笔牌。') },
};
/** Grandpa is only heard through his door, so his name stands before his words. */
export const behind = (t: Line): Line => l(`Grandpa: “${t.en}”`, `おじいちゃん「${t.ja}」`, `爷爷：“${t.zh}”`);
