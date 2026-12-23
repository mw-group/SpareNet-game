// Answer Isle: the words outside the story. Each language is written for itself.
import type { Ctx } from '../../../engine/api/core';
import type { Weather, Who, WorkId } from './data';

export type Lang = 'en' | 'ja' | 'zh';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }
export type T3 = Record<Lang, string>;
const t = (en: string, ja: string, zh: string): T3 => ({ en, ja, zh });

export const UI = {
  title: t('Answer Isle', 'こたえ島', '回铃岛'),
  subtitle: t('Ten minutes by the sea, every day', '一日十分、海のそばで', '每天十分钟，住在海边'),
  start: t('Go ashore', '島へわたる', '上岛'), go: t('Back to the island', '島へもどる', '回到岛上'),
  day: t('Day {0}', '{0}日目', '第 {0} 天'), away: t('While you were away', 'るすのあいだに', '你不在的时候'),
  ripeN: t('Beds that are ripe: {0}', '実った畑：{0}', '熟了的地：{0} 块'), doneW: t('Finished: {0}', 'できあがり：{0}', '修好了：{0}'), calm: t('Nothing was lost. It never is.', 'なにもなくなっていない。いつものとおり。', '什么都没少。这里从来不会少。'),
  bag: t('Bag', 'かばん', '背包'), book: t('To do', '手帳', '记事本'), shelf: t('Collection', '図鑑', '图鉴'), far: t('Map', '地図', '地图'),
  empty: t('Nothing in it yet', 'まだからっぽ', '还是空的'), wishes: t('Wishes today', '今日のたのまれごと', '今天的委托'), works: t('Repairs', 'なおすもの', '可以修的'), noWork: t('Nothing to mend today', '今日はなおすものがない', '今天没有要修的'),
  noWish: t('Visitors come when the pier stands', '桟橋ができたら、人がくる', '码头修好以后，才会有人来'), thanks: t('Done', 'わたした', '送到了'),
  sell: t('Sell', '売る', '卖出'), buy: t('Buy', '買う', '买材料'), all: t('Sell all', '全部売る', '全部卖掉'), half: t('Enough today: half price', '今日はもうたっぷり。半値', '今天收够了，半价'),
  build: t('Mend it', 'なおす', '动手修'), wait: t('Being built, still {0}', '工事中　あと{0}', '还在修，剩 {0}'), busy: t('First finish the other site', 'さきに、いまの工事を', '先等手上的工程完成'), once: t('done at once', 'すぐできる', '马上完成'),
  seeds: t('What shall grow here?', 'なにを植える？', '种点什么？'), poor: t('Not enough coins', 'お金がたりない', '钱不够'), short: t('Still missing something', 'まだたりないものがある', '还缺东西'),
  min: t('{0} min', '{0}分', '{0} 分钟'), hour: t('{0} h', '{0}時間', '{0} 小时'),
  pause: t('A pause', 'ひと休み', '歇一会儿'), resume: t('Go on', 'つづける', '继续'), help: t('How it works', 'あそびかた', '玩法'), always: t('Always daylight: {0}', 'いつも昼：{0}', '总是白天：{0}'), on: t('on', 'オン', '开'), off: t('off', 'オフ', '关'), toTitle: t('To the title', 'タイトルへ', '回到标题'), ok: t('All right', 'わかった', '好的'),
  evening: t('The ferry whistles', '船の汽笛', '渡轮鸣笛'), enough: t('Tomorrow on the island is your own tomorrow.', '島のあしたは、あなたのあした。', '岛上的明天，就是你的明天。'),
  stroll: t('Today is done. Stay and wander as you like.', '今日はおしまい。あとは気ままに。', '今天的事做完了，随便走走吧。'), more: t('Stay a little', 'もう少しいる', '再待一会儿'), bye: t('Until tomorrow', 'また明日', '明天见'),
  deeds: t('Things done today: {0}', '今日したこと：{0}', '今天做了 {0} 件事'),
  bite: t('Now!', 'いま！', '就是现在！'), hold: t('Hold to reel in, let go when it pulls', '長おしで巻く。引いたらはなす', '按住收线，它一拉就松开'), waits: t('Wait until the float goes down', '浮きがしずむまで待つ', '等浮标沉下去'), slip: t('It slipped off', 'にげられた', '让它溜了'), first: t('The first one!', 'はじめて！', '第一次钓到！'),
  lowTide: t('The water is low. Look on the beach', '潮が引いた。浜になにかある', '退潮了，去沙滩看看'), needWell: t('The well has no water yet', '井戸にはまだ水がない', '井里还没有水'), tooHigh: t('Too deep now. Low water in {0} min', 'いまは深い。あと約{0}分で引く', '现在水太深，约 {0} 分钟后退潮'),
  tideLow: t('Low water, about {0} min more', '引き潮。あと約{0}分', '现在是退潮，还有约 {0} 分钟'), tideHigh: t('High water. Low in {0} min', '満ち潮。あと約{0}分で引く', '现在是涨潮，约 {0} 分钟后退'),
  end: t('Thank you for answering', 'こたえてくれて、ありがとう', '谢谢你的回应'), endText: t('The island is on the timetable again. Life goes on, as long as you like.', '島は時刻表にもどった。暮らしは、好きなだけつづく。', '小岛回到了时刻表上。日子还会继续，想过多久都行。'),
  decor: t('Make it nicer', '島をかざる', '装饰小岛'), stands: t('set up', '出ている', '摆着'), stored: t('put away', 'しまってある', '收着'),
  ring: t('Pull the rope', '綱を引く', '拉绳'), next: t('Go on', 'つぎへ', '继续'),
};
export const ANSWERS: T3[] = [
  t('Nobody answers.', 'だれも、こたえない。', '没有人回应。'), t('One voice answers.', 'ひとつ、返事があった。', '有一声回应。'), t('{0} answers, each in its own way.', '{0}つ、それぞれの返事。', '有 {0} 声回应，各有各的响法。'), t('The bell answers.', '鐘が、こたえる。', '钟声回应了。'),
];

/** What the hero does with a thing: on the action button. */
export const DO = {
  talk: t('Talk', '話す', '说话'), pick: t('Pick up', 'ひろう', '捡起'), plant: t('Plant', '植える', '种'), water: t('Water', '水やり', '浇水'), reap: t('Harvest', 'とる', '收获'), wait: t('Growing', '育ち中', '还在长'), fish: t('Fish', '釣る', '钓鱼'),
  build: t('Mend', 'なおす', '修'), board: t('Read', '読む', '看告示'), row: t('Row back', '舟でもどる', '划回去'), pluck: t('Pick', 'もぐ', '摘'), shelf: t('Home', '家', '家'), sell: t('Trade', '売り買い', '买卖'), ring: t('Bell', '鐘', '敲钟'),
};
export type Deed = keyof typeof DO;

/** The line at the top: one thing that would be good to do next. */
export const GOAL = {
  oto: t('Say hello to the old lady', 'おばあさんにあいさつする', '去跟老奶奶打声招呼'), wood: t('Gather planks on the beach  {0}/5', '浜で板をひろう　{0}/5', '在沙滩捡木板 {0}/5'), pier: t('Mend the pier', '桟橋をなおす', '去修码头'), scene: t('{0} has something to tell you', '{0}が話したそうにしている', '{0}有话想说'),
  plant: t('Plant something in the garden', '畑になにか植える', '去菜地种点东西'), reap: t('Something is ripe', '実ったものがある', '有东西熟了'), fish: t('Try fishing from the pier', '桟橋で釣りをしてみる', '去码头钓鱼试试'), wish: t('Bring {1} to {0}', '{0}に{1}をとどける', '把{1}交给{0}'),
  work: t('You can mend {0}', '{0}をなおせる', '可以修{0}了'), save: t('To mend {0}: still {1}', '{0}まで、あと{1}', '修{0}还差{1}'), bell: t('Fog. Everyone is on the hill', '霧だ。みんな丘の上にいる', '起雾了，大家都在山上'), rest: t('Nothing more to do. Enjoy the sea', '今日はもう、のんびりと', '没别的事了，看看海吧'), day: t('Come back tomorrow for a new day', 'あした来れば、新しい一日', '明天再来，就是新的一天'),
  shell: t('Sandbank in the west: {0}', '西の砂州でひろう：{0}', '去西边沙洲捡{0}'), tide: t('In {1} min on the west sandbank: {0}', '{0}は西の砂州に。潮が引くまで約{1}分', '{0}在西边沙洲，约 {1} 分钟后退潮'),
  angle: t('Catch for {0}: {1}', '{0}にたのまれた魚：{1}', '给{0}钓{1}'), grow: t('For {0}, still growing: {1}', '{0}にわたす{1}は、まだ育ち中', '等{1}长好，交给{0}'), drift: t('Something lies on the beach', '浜になにか落ちている', '沙滩上有东西，去捡吧'),
};

export const ADORN: T3 = t('Coins to spare? Your house has ideas', 'コインがたまった。家で島のかざりを選べる', '金币有富余，回家挑件装饰吧');
export const HELP: Record<'touch' | 'keys' | 'pad', T3> = {
  touch: t('Tap a place to walk there, tap a thing to use it', '行きたいところや、ものをタップ', '点哪里就走到哪里，点东西就去动手'),
  keys: t('Arrow keys walk, Space uses what is near. Clicking works too', '矢印キーで歩き、スペースで使う。クリックでも', '方向键走路，空格动手，也可以点击'),
  pad: t('Left stick walks, A uses what is near', '左スティックで歩き、Aで使う', '左摇杆走路，A 键动手'),
};
export const RULES: T3[] = [
  t('Plants and repairs go on by the clock while you are away. What is ripe waits for you.', '畑も工事も、るすのあいだに時計どおり進む。実ったものは待っている。', '你不在的时候，庄稼和工程照着时钟继续。熟了的会等你。'),
  t('Each day you visit is one day of the island. Nobody minds if you stay away.', '来た日が、島のつぎの一日になる。来なくても、だれも困らない。', '你哪天来，岛上就过到新的一天。不来也没关系。'),
  t('Low water leaves things on the beach and bares the west sandbank. The little glass at the top shows the tide.', '潮が引くと、浜にものが残り、西の砂州が出る。上の小さなガラス管が、潮の高さ。', '退潮时，沙滩上会留下东西，西边的沙洲也会露出来。上面的小玻璃管就是潮水的高低。'),
];

export const SEASONS: T3[] = [t('Spring', '春', '春'), t('Summer', '夏', '夏'), t('Autumn', '秋', '秋'), t('Winter', '冬', '冬')];
export const WEATHERS: Record<Weather, T3> = { sun: t('sunny', '晴れ', '晴'), cloud: t('cloudy', 'くもり', '多云'), rain: t('rain', '雨', '雨'), wind: t('windy', '風', '有风'), fog: t('fog', '霧', '雾'), snow: t('snow', '雪', '雪') };

export const NAMES: Record<Who, T3> = {
  oto: t('Oto', 'オト', '阿音婆'), maro: t('Maro', 'マロ', '马洛'), bibi: t('Bibi', 'ビビ', '碧碧'), teo: t('Teo', 'テオ', '提欧'), ines: t('Ines', 'イネス', '伊内丝'), rui: t('Rui', 'ルイ', '瑞伊'), pell: t('Pell', 'ペル', '佩尔'), lune: t('Lune', 'ルネ', '露内'),
};
export const ITEMS: Record<string, T3> = {
  'x-flowers': t('flower box', '花の箱', '花箱'), 'x-pond': t('little pond', '小さな池', '小池塘'), 'x-scarecrow': t('scarecrow', 'かかし', '稻草人'), 'x-swing': t('swing', 'ブランコ', '秋千'), 'x-parasol': t('beach chairs', 'パラソル', '遮阳伞'), 'x-hammock': t('hammock', 'ハンモック', '吊床'),
  'x-garland': t('lanterns', 'ちょうちん', '灯笼串'), 'x-telescope': t('telescope', '望遠鏡', '望远镜'), 'x-birdbath': t('bird bath', '小鳥の水場', '小鸟水盆'), 'x-signpost': t('signpost', '道しるべ', '路标'), 'x-pinwheels': t('pinwheels', '風ぐるま', '风车'), 'x-castle': t('sand castle', '砂のお城', '沙堡'),
  wood: t('plank', '板', '木板'), stone: t('stone', '石', '石头'), rope: t('rope', '綱', '绳子'), glass: t('sea glass', 'シーグラス', '海玻璃'), coins: t('coins', 'コイン', '金币'),
  radish: t('radish', 'はつか大根', '小萝卜'), pea: t('peas', 'えんどう', '豌豆'), strawberry: t('strawberry', 'いちご', '草莓'), cucumber: t('cucumber', 'きゅうり', '黄瓜'), tomato: t('tomato', 'トマト', '番茄'), melon: t('melon', 'メロン', '甜瓜'),
  mushroom: t('mushroom', 'きのこ', '蘑菇'), sweetpotato: t('sweet potato', 'さつまいも', '红薯'), pumpkin: t('pumpkin', 'かぼちゃ', '南瓜'), leek: t('leek', 'ねぎ', '大葱'), spinach: t('spinach', 'ほうれん草', '菠菜'), snowcabbage: t('snow cabbage', '雪キャベツ', '雪下白菜'),
  sandgoby: t('sand goby', 'はぜ', '虾虎鱼'), horsemackerel: t('horse mackerel', 'あじ', '竹荚鱼'), rockfish: t('rockfish', 'かさご', '石头鱼'), flounder: t('flounder', 'かれい', '比目鱼'), bream: t('sea bream', 'たい', '真鲷'), flyingfish: t('flying fish', 'とびうお', '飞鱼'),
  octopus: t('octopus', 'たこ', '章鱼'), squid: t('squid', 'いか', '乌贼'), mackerel: t('mackerel', 'さば', '青花鱼'), yellowtail: t('yellowtail', 'ぶり', '鰤鱼'), seahorse: t('seahorse', 'たつのおとしご', '海马'), moonfish: t('moonfish', '月魚', '月光鱼'),
  clam: t('clam', 'あさり', '蛤蜊'), crab: t('crab', 'かに', '螃蟹'), kelp: t('kelp', 'こんぶ', '海带'), orange: t('orange', 'みかん', '橘子'),
  bottle: t('letter in a bottle', '手紙のびん', '瓶中信'), tincar: t('tin car', 'ブリキの車', '铁皮小汽车'), button: t('coat button', 'コートのボタン', '大衣纽扣'), compass: t('compass', '羅針盤', '指南针'), teacup: t('teacup', '湯のみ', '茶杯'), whistle: t('whistle', '笛', '哨子'),
  photo: t('faded photo', '色あせた写真', '褪色的照片'), key: t('key', 'かぎ', '钥匙'), marble: t('marble', 'ビー玉', '玻璃弹珠'), boot: t('one boot', '片方のくつ', '一只旧鞋'),
};
/** What is mended, and what changes by it. */
export const WORK_WORDS: Record<WorkId, [T3, T3]> = {
  pier: [t('the pier', '桟橋', '码头'), t('Boats can land, and one can fish from its end', '船が着く。先で釣りもできる', '船能靠岸，还能在尽头钓鱼')],
  beds: [t('new beds', '新しい畑', '新菜地'), t('Eight more beds for the garden', '畑が八つふえる', '菜地多出八块')],
  well: [t('the well', '井戸', '水井'), t('A bed that is watered gives one more', '水をやると、ひとつ多くとれる', '浇过水的地会多收一个')],
  stall: [t('the food stall', '屋台', '小食摊'), t('Everything sells for more, and a cook will come', '売り値が上がる。料理人もくる', '东西卖得更贵，还会来一位厨师')],
  guest: [t('the guest house', '宿', '客房'), t('Guests can stay the night', '泊まる人がくる', '客人可以住下来')],
  benches: [t('the benches', 'ベンチ', '长椅'), t('A place to sit and look at the sea', '海を見ながらすわれる', '可以坐着看海')],
  lamps: [t('the lamps', '街灯', '路灯'), t('The paths are lit in the evening', '夕方の道が明るくなる', '傍晚的小路亮起来')],
  orchard: [t('the orange trees', 'みかん畑', '橘子树'), t('Three trees that bear again and again', '何度も実る木が三本', '三棵树，摘了还会再结')],
  bridge: [t('the footbridge', '橋', '木桥'), t('To the islet at any tide', 'いつでも小島へわたれる', '涨潮时也能去小岛')],
  bath: [t('the hot bath', '足湯', '温泉池'), t('Warm water for tired feet, and more talk', '足をあたためて、話もはずむ', '泡泡脚，话也多起来')],
  glass: [t('the glasshouse', '温室', '温室'), t('Four beds where everything grows in every season', '一年じゅう、なんでも育つ畑が四つ', '四块地，四季什么都能种')],
  pump: [t('the wind pump', '風車', '风车'), t('It waters all beds by itself', '畑にひとりでに水がいく', '自动给所有菜地浇水')],
  raised: [t('the bell in the mud', '泥の中の鐘', '泥里的钟'), t('Everybody pulls, and it comes up', 'みんなで引き上げる', '大家一起，把它拉上来')],
  frame: [t('the bell frame', '鐘の枠', '钟架'), t('The bell hangs on the hill again', '鐘が丘にもどる', '钟重新挂在山上')],
};

/** What people say when there is nothing special. The last one of each is for rain, snow and fog. */
export const CHAT: Record<Who, T3[]> = {
  oto: [t('Sit down for a moment. The sea does not run away.', 'すこしすわりな。海はにげないよ。', '坐一会儿吧。海又不会跑。'), t('Your radishes look at me when I pass.', 'あんたの大根、通るたびにこっちを見てるよ。', '我路过的时候，你那些萝卜都在看我。'), t('I counted the planks of the pier. I do that instead of sheep.', '桟橋の板を数えたよ。羊のかわりさ。', '我数了数码头的木板。别人数羊，我数这个。'), t('Good weather for soup.', '汁ものによい天気だ。', '这种天气，适合喝汤。')],
  maro: [t('Eleven minutes on the water, and nobody asks me anything. I like my work.', '海の上に十一分。だれもなにも聞いてこない。いい仕事だよ。', '在海上十一分钟，没人问我任何事。我喜欢这份工作。'), t('She pulls a little to the left today. The boat. Not my wife.', '今日はすこし左にまがる。船の話だよ。女房じゃない。', '今天有点往左偏。我说的是船，不是我太太。'), t('From out there your island looks like a loaf of bread.', '沖から見ると、この島はパンみたいだ。', '从海上看，这座岛像一块面包。'), t('In this weather I steer by the smell of soup.', 'こんな日は、汁のにおいをたよりに舵をとる。', '这种天气，我靠汤的香味认路。')],
  bibi: [t('If it is broken, it is old. If it is very broken, it is antique!', 'こわれてたら中古。ひどくこわれてたら、骨とう品！', '坏了的叫旧货。坏得厉害的，叫古董！'), t('I sold a chair today and bought it back. I missed it.', '今日いすを売って、買いもどしちゃった。さみしくて。', '我今天卖了把椅子，又买回来了。想它。'), t('Show me what you have. No, slowly. I enjoy this part.', '見せて見せて。あ、ゆっくりね。ここが楽しいんだから。', '给我看看你有什么。慢点儿，我最喜欢这一步。'), t('Rain is free water. Do you want to buy some?', '雨はただの水。ねえ、買わない？', '雨是免费的水。你要买点吗？')],
  teo: [t('I found a crab with one big hand. He won.', '片手だけ大きいカニがいたよ。負けた。', '我碰到一只大钳子螃蟹。它赢了。'), t('Can you walk the path without stepping on a shadow? I can.', '影をふまないで道を歩ける？ ぼくはできる。', '你能不踩到影子走完这条路吗？我能。'), t('Running on the pier is not allowed. So I walk very fast.', '桟橋は走っちゃだめなんだ。だから、すごく速く歩いてる。', '码头上不准跑。所以我走得特别快。'), t('This puddle is deeper than yesterday. I checked.', 'この水たまり、きのうより深い。たしかめた。', '这个水坑比昨天深。我试过了。')],
  ines: [t('That nail is not crooked. It is thinking.', 'そのくぎは曲がってるんじゃない。考えてるの。', '那根钉子没歪。它在想事情。'), t('Do you hear the pier? It creaks in a different place every day.', '桟橋の音、聞こえる？ 毎日ちがうところがきしむの。', '你听码头，每天吱呀响的地方都不一样。'), t('I will finish it tomorrow. I even wrote it down.', '明日しあげるつもり。ちゃんと書いておいた。', '明天就做完。我都记下来了。'), t('Wet wood is honest. It shows every mistake.', 'ぬれた木は正直ね。失敗がぜんぶ見える。', '湿木头很老实，哪里做错了都看得见。')],
  rui: [t('Smell that. No, not with your nose. With your stomach.', 'においをかいで。鼻じゃなくて、おなかで。', '闻闻看。别用鼻子，用肚子闻。'), t('A gull stole a dumpling. I am a little proud.', 'カモメに団子をとられた。ちょっと、うれしい。', '海鸥偷了我一个丸子。我有点得意。'), t('Salt from here, water from here. Only the cook is from somewhere else.', '塩もここ、水もここ。よそから来たのは料理人だけだ。', '盐是这儿的，水是这儿的，只有厨子是外来的。'), t('Come under the roof. Soup counts as an umbrella.', '屋根の下へおいで。汁も、かさのうちさ。', '到棚子底下来。热汤也算一把伞。')],
  pell: [t('The tide is moving nicely today. I am almost relaxed.', '今日の潮はきれいに動いています。めずらしく、くつろいでいます。', '今天的潮水走得很漂亮。我几乎放松下来了。'), t('I have numbered the puddles. That one is forty.', '水たまりに番号をつけました。あれは四十番です。', '我给水坑编了号。那个是四十号。'), t('A snail needs one whole tide to cross this stone. Did you know?', 'この石をわたるのに、貝は潮ひとつぶんかかるんですよ。', '你知道吗，螺要花一整个潮汐才能爬过这块石头。'), t('Do not worry about my notebook. It is waterproof. I am not.', '手帳のご心配はいりません。防水です。わたしはちがいますが。', '请别担心我的笔记本，它防水。我不防。')],
  lune: [t('Stand on my left. Good. Now the sea is louder than you.', '左がわに立って。そう。これで海のほうが、あなたより大きい。', '站我左边。好。现在海的声音比你大了。'), t('Your steps are in three-four time. Did you know?', 'あなたの足音、三拍子なのよ。知ってた？', '你走路是三拍子的，你知道吗？'), t('I used to dislike gulls. They are only flat, not mean.', '昔はカモメがきらいだった。音が低めなだけで、わるい子じゃないの。', '我以前不喜欢海鸥。它们只是音偏低，不是坏。'), t('Everything is softer today. I like that.', '今日はなにもかも、音がやわらかい。好きよ。', '今天什么声音都软软的。我喜欢。')],
};
export const THANKS: Record<Who, T3> = {
  oto: t('Hm. Good. Take this, and do not argue.', 'ふん、いいね。とっときな。文句は聞かないよ。', '嗯，不错。拿着，别跟我推。'), maro: t('That goes into the log, under "good things".', '日誌の「よかったこと」に書いておくよ。', '这得写进日志，记在“好事”那一页。'), bibi: t('Oh! I would have paid double. Do not tell me I said that.', 'わあ！ 倍でも買ったのに。いまのは聞かなかったことにして。', '哇！出双倍我都买。刚才那句当没听见。'), teo: t('For me? All of it?', 'ぼくに？ ぜんぶ？', '给我的？全部？'),
  ines: t('Exactly what I needed. I think. Yes.', 'ちょうどほしかったもの。たぶん。うん、そう。', '正是我要的。大概。嗯，没错。'), rui: t('Look at that! Tonight nobody goes to bed hungry.', 'いいのが来た！ 今夜はだれもひもじくないぞ。', '瞧瞧这个！今晚谁也不会饿着睡。'), pell: t('Thank you. I shall enter it as a very good sample.', 'ありがとうございます。とてもよい標本、と記録します。', '谢谢。我会记成“非常好的样本”。'), lune: t('It even sounds fresh.', '音まで新鮮だわ。', '连声音都是新鲜的。'),
};
/** Once, when the tide first matters: called over from wherever she is, then what the screen has for it. */
export const TIDE: Record<'low' | 'high' | 'glass', T3> = {
  low: t('The water is out! Go and look at the sandbank in the west. Kelp, clams, crabs. The sea takes it back soon.', '潮が引いたよ！ 西の砂州を見ておいで。こんぶに、あさりに、かに。ぐずぐずしてると、海がしまっちまうよ。', '退潮了！去西边沙洲看看，海带、蛤蜊、螃蟹都有。别磨蹭，海一会儿就收回去。'),
  high: t('Kelp? Clams? They are on the sandbank in the west, and that is under water now. Wait a little. The sea always goes out again.', 'こんぶも、あさりも、西の砂州だよ。いまは水の下。まあ待ちな。潮は、かならず引くから。', '海带、蛤蜊都在西边沙洲上，现在泡在水里呢。等等吧，潮水总会退的。'),
  glass: t('The little glass at the top shows how high the water stands. Touch it to see when the tide turns.', '上の小さなガラス管は、潮の高さ。さわると、いつ潮が変わるかわかる。', '上面的小玻璃管，是潮水的高低。点一下，就知道还要等多久。'),
};
/** The evening in the fog, when the bell answers. */
export const FINALE: T3[] = [
  t('The bell says one word, and the whole island says it too.', '鐘がひとこと。それを、島じゅうがくりかえす。', '钟说了一个字，整座岛都跟着说了一遍。'),
  t('Out in the fog a light turns round. It does not turn away.', '霧の沖で、明かりがひとつ、むきをかえる。遠ざからない。', '雾里有一盏灯转了方向。它没有转身离开。'),
  t('The ferry comes in at night, for the first time in twenty-two years. Somebody is standing at the bow.', '二十二年ぶりに、夜の船が着く。へさきに、だれか立っている。', '二十二年来第一次，渡轮在夜里靠岸。船头站着一个人。'),
  t('Oto lets go of the rope. "You are late," she says. "I know," says her daughter.', 'オトが綱をはなす。「おそかったね」。「うん」と、娘が言う。', '阿音婆松开绳子。“你来晚了。”她说。“我知道。”女儿说。'),
];

export const fill = (s: string, ...v: (string | number)[]): string => s.replace(/\{(\d)\}/g, (_, i) => String(v[+i] ?? ''));
