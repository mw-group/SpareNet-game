// Every text of the game: English, Japanese, Chinese, each written for itself. {n} and {m} are filled in.
import type { Bug, Kind } from './rules';

export type Line = [en: string, ja: string, zh: string];

export const WORDS = {
  title: ['One Gun,\nMany Towers', '大砲は\n一門だけ', '只有一门炮'],
  sub: ['The towers don’t shoot. They bend the road the shot takes.', '塔は撃たない。弾の通る道を、つくるだけ。', '塔不开火，炮不挪窝。你要修的，是那颗炮弹走的路。'],
  play: ['Play', 'はじめる', '开始'], goOn: ['Go on', 'つづける', '接着守'], map: ['Fields', '地図', '地图'], mend: ['Mend the gun', '大砲をなおす', '修炮'], coats: ['A new coat', '大砲の服', '炮衣'],
  come: ['Let them come', '来い', '放他们来'], test: ['Test shot', 'ためし撃ち', '试一炮'], testShort: ['Test', 'ためす', '试一炮'], clearShort: ['Clear', '外す', '全拆'], clear: ['Take it all down', 'ぜんぶ外す', '全拆了'], again: ['Again', 'もう一度', '再来'], next: ['Next field', 'つぎの地図', '下一张'],
  road: ['road', '道', '路'], wave: ['{n} of {m}', '{n}／{m}', '第 {n} 波，共 {m} 波'], field: ['Field {n}', '地図{n}', '第 {n} 张'], buy: ['Mend', 'なおす', '修'], wear: ['Wear it', '着せる', '穿上'], worn: ['On', '着ている', '穿着'], need: ['After field {n}', '地図{n}のあと', '守住第 {n} 张以后'],
  force: ['Force {n}', '力{n}', '力气 {n}'], purse: ['+{n} coins a wave', '波ごとに+{n}', '每波多 {n} 块'], turn: ['Turn', '向き', '换向'], away: ['Remove', '外す', '拆掉'],
  pause: ['The gun waits', 'ひとやすみ', '炮在歇着'], back: ['Back to it', 'もどる', '接着来'], over: ['This field from the start', 'この地図を最初から', '这张从头来'], leave: ['To the map', '地図へ', '回地图'], keep: ['Your towers are kept.', '塔のならびは、とってあります。', '塔的摆法替你记着。'],
  won: ['Held', '守った', '守住了'], through: ['{n} got through.', '{n}匹、通した。', '漏过去 {n} 只。'], none: ['Nobody got through.', '一匹も通さなかった。', '一只也没漏。'], lost: ['They’re in the pantry.', '台所に入られた。', '进厨房了。'],
  clean: ['Clean', 'きれい', '干净'], cleanHow: ['Let at most one through', '通すのは一匹まで', '最多漏一只'], least: ['Dearest set of towers: {n}', 'いちばん高いならび：{n}', '最贵的一套塔：{n} 块'], best: ['Your thriftiest: {n}', 'これまでの最安：{n}', '自己最省的一回：{n} 块'], more: ['{n} more coins each wave now', '波ごとに{n}枚、ふえた', '每波多给 {n} 块钱'],
  dear: ['Not enough coins', 'お金が足りない', '钱不够'], notHere: ['Nothing stands on the road', '道の上には建てられない', '路上不能盖'], rock: ['That’s a rock', 'そこは岩', '那是石头'], first: ['Not yet', 'まだ先', '还没到'], half: ['Half back while they walk', '歩いている間は、半分だけ戻る', '虫子走着的时候只退一半'],
  move: ['Move the gun', '大砲を動かす', '挪炮'], face: ['Turn the gun', '向きを変える', '转炮口'], moveHow: ['Tap an empty square for the gun.', '大砲を置くますを、タップ。', '点一格空地，把炮放过去。'], toy: ['Just for fun: not every place can hold.', 'おあそび。守りきれない場所もあります。', '随便玩的，不是放哪都守得住。'], home: ['Where it was', 'もとの場所', '放回原处'],
  handy: ['1–6 pick   Enter build   X remove   T test   Space start', '1〜6で選ぶ　Enterで建てる　Xで外す　Tでためす　スペースで開始', '1–6 选塔　回车盖　X 拆　T 试炮　空格放虫'],
  end1: ['The last shot goes all the way round the village\nand lands back in the barrel.', '最後の弾は村をひとまわりして、\n砲口に帰ってきた。', '最后一颗弹绕着村子飞了整整一圈，落回炮口。'], end2: ['“It came back by itself. No need to buy shot, then.”', '「自分で帰ってきたぞ。なら、もう弾は買わんでいい」', '“它自己回来了，那就不用再买弹了。”'], end3: ['From now on you can move the gun, on every field.', 'これからは、どの地図でも大砲を動かせます。', '从现在起，每张图都能挪炮了。'],
} satisfies Record<string, Line>;
export type Word = keyof typeof WORDS;
export function say(l: Line | readonly string[], lang: 'en' | 'ja' | 'zh', n: string | number = '', m: string | number = ''): string { return l[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2].replace('{n}', String(n)).replace('{m}', String(m)); }

export const TOWER: Record<Kind, [name: Line, what: Line]> = {
  bend: [['Bend', '曲', '弯'], ['Turns the shot a quarter. Tap again to lean it the other way.', '弾を九十度曲げる。もう一度タップで、逆向き。', '让炮弹拐一个直角。再点一下换方向。']],
  heavy: [['Heavy', '重', '重'], ['Force +8. The second on the same way gives 4, then 2.', '力+8。同じ弾に二つめは4、その次は2。', '力气加 8。同一颗弹，第二座只加 4，再后面加 2。']],
  frost: [['Frost', '氷', '冰'], ['Whoever is hit crawls for three seconds.', '当たると三秒、のろのろ歩き。', '打中的三秒里慢吞吞。']],
  fork: [['Fork', '枝', '叉'], ['Two shots, left and right, three quarters of the force each.', '左右ふたつに分かれる。力は四分の三ずつ。', '一颗变两颗，往左往右，各有七成半力气。']],
  fire: [['Fire', '火', '火'], ['Whoever is hit burns for three seconds. A shell doesn’t help.', '当たると三秒、燃える。からも役に立たない。', '打中的烧三秒，壳也挡不住。']],
  back: [['Back', '返', '回'], ['Sends the shot back the way it came, once.', '来た道を、一度だけ引きかえす。', '叫炮弹原路飞回去，只管一次。']],
};
export const BUG: Record<Bug, Line> = { w: ['walker', '歩くの', '走的'], f: ['quick', '速いの', '快的'], s: ['shell −5', 'から −5', '硬壳 −5'], b: ['big', '大きいの', '大个'], l: ['the big one', '親分', '领头的'] };

/** Said once when a field is opened: 0 old Hob, 1 Mina. */
export const TALK: [who: 0 | 1, text: Line][] = [
  [0, ['She shoots straight. The rest is your business.', 'こいつはまっすぐ撃つ。あとはそっちの仕事だ。', '它只会打直的，剩下的归你。']],
  [1, ['I painted a heavy one! It makes the shot fat.', '重い塔、塗っといたよ！弾が太るの。', '重塔我刷好漆了！炮弹吃了会变胖。']],
  [1, ['A hit that has strength left keeps flying. Rude, isn’t it?', '当たっても、力が余れば飛んでいくの。失礼よね。', '打中了还有力气，它就接着飞。真没礼貌。']],
  [0, ['Ice today. My knees could have told you.', '今日は氷だ。わしのひざは、知っていたがな。', '今天有冰塔。我的膝盖早就知道了。']],
  [0, ['Don’t ask me to turn her. I asked once.', '向きを変えろと言うなよ。わしは一度言ってみた。', '别叫我把它转个方向，我求过它一回。']],
  [1, ['One shot in, two shots out. I still only paid for one.', '一発入れて、二発出る。お代は一発ぶんね。', '进去一颗，出来两颗。钱我只付了一颗的。']],
  [1, ['It hit the rock. The rock was fine.', '岩に当たった。岩は元気。', '打石头上了，石头没事。']],
  [0, ['The hens moved out. They said it’s the noise.', '鶏は引っ越した。うるさいんだとさ。', '鸡都搬走了，说是嫌吵。']],
  [1, ['Fire! Hob, not near the paint!', '火！ホブじい、ペンキのそばはだめ！', '火！老贺，别靠近油漆！']],
  [0, ['That big one is slow. So am I, and I get everywhere.', 'あのでかいのは遅い。わしも遅いが、どこへでも行くぞ。', '那个大的走得慢。我也慢，可哪儿我都到过。']],
  [1, ['I can’t see the road. The shot can’t either. It’s even.', '道が見えない。弾も見えてない。おあいこね。', '我看不见路，炮弹也看不见。扯平了。']],
  [1, ['One gun is enough if it never gets to rest.', '休ませなければ、一門で足りるの。', '一门就够，只要不让弹歇着。']],
  [0, ['Two roads. I told them one would do.', '道が二本。一本でいいと言ったのに。', '修了两条路。我说过一条就够。']],
  [1, ['The bridge isn’t there. The posts are very proud of it.', '橋はないの。橋げただけ、いばってる。', '桥没了，桥墩还神气着呢。']],
  [0, ['Mind the hay. It took us a week and one argument.', 'わらに気をつけろ。一週間と、けんか一回ぶんだ。', '当心麦垛。堆了一星期，还吵了一架。']],
  [1, ['Rocks on both sides! Who put them there? …Oh. Me.', '両側に岩！だれが置いたの？……あ、わたしだ。', '两边都是石头！谁放的？……哦，我。']],
  [0, ['Under the mill the shot smells of flour. So does lunch.', '風車の下だと、弾が粉くさい。昼めしもだ。', '在风车底下，炮弹有股面粉味。午饭也是。']],
  [1, ['Twenty-four in one go. I counted twice, then stopped.', 'まとめて二十四匹。二回数えて、やめた。', '一口气来二十四只。我数了两遍，不数了。']],
  [0, ['This is our door. Wipe your feet, I’ll tell them.', 'ここは玄関だ。足をふけと言ってやる。', '这可是家门口。我叫它们先把脚擦干净。']],
  [1, ['Both big ones. Hob is polishing. He only polishes when he’s scared.', '親分が二匹。ホブじいがみがいてる。こわいと、みがくの。', '两只领头的一起来。老贺在擦炮，他一害怕就擦炮。']],
];
/** After a wave: when nobody came through, when somebody did. */
export const GOOD: [0 | 1, Line][] = [[1, ['Again! Do that again!', 'もう一回！いまの、もう一回！', '再来！刚才那样再来！']], [0, ['Hm. Not bad.', 'ふむ。悪くない。', '嗯，不赖。']], [1, ['Not a single one. I checked under the road.', '一匹もいない。道の下も見たよ。', '一只都没有，路底下我也看了。']], [0, ['She’s warm now.', '温まってきたな。', '炮热乎了。']], [1, ['The seeds are mine, by the way.', 'ちなみに、種はわたしのね。', '先说好，种子归我。']], [0, ['I could nap through that.', '寝ていても勝てたな。', '这一波，我打个盹都行。']]];
export const BAD: [0 | 1, Line][] = [[1, ['One waved at me!', '手をふられた！', '有一只还冲我挥手！']], [0, ['Take it down, build it better. Every coin comes back.', 'こわして、建てなおせ。お金はぜんぶ戻る。', '拆了重盖吧，钱一分不少。']], [1, ['They took a biscuit. The good kind.', 'ビスケットを取られた。いいほうの。', '叼走一块饼干，还是好的那种。']], [0, ['The shot was fine. The road was short.', '弾はよかった。道が短かった。', '弹没问题，是路短了。']]];
/** When the shot runs over the road for long. */
export const CROSS: Line = ['{n} squares of road! Did you see? {n}!', '道の上を{n}ます！見た？{n}だよ！', '在路上飞了 {n} 格！看见没？{n} 格！'];
export const TIPS: Record<'bend' | 'follow' | 'free' | 'start' | 'left' | 'second' | 'shell', Line> = {
  bend: ['Put a bend where the shot goes.', '弾の通り道に、曲がり塔を。', '把弯塔放在炮弹飞过的地方。'], follow: ['Good: along the road, not across it.', 'いいね。道をよこぎらず、道にそって。', '对，顺着路飞，不是横着穿过去。'], start: ['The line shows every shot. Let them come.', 'この線のとおりに飛ぶよ。さあ、来い。', '每一颗都照这条线飞。放他们来吧。'],
  free: ['Tear it down. You get every coin back.', 'こわしていいよ。お金はぜんぶ戻る。', '拆吧，钱一分不少。'], left: ['What’s left over keeps flying.', 'あまった力で、まだ飛ぶ。', '剩下的力气还在飞。'], second: ['The second heavy tower helps half as much.', '重い塔は、二つめから半分しか効かない。', '第二座重塔只顶半座。'], shell: ['A shell swallows five of the force. Fatten the shot.', 'からは力を五つ食べる。弾を太らせて。', '壳会吃掉五点力气，把炮弹喂胖点。'],
};
export const MEND: Record<string, [name: Line, said: Line]> = {
  b1: [['Scrape the barrel', '砲身の掃除', '刮炮膛'], ['Eleven now. I scraped the barrel. Mostly soup.', 'これで十一だ。中を掃除したら、ほとんどスープだった。', '现在是十一了。炮膛里刮出来的，多半是汤。']], x1: [['A bigger coin box', '大きな銭箱', '大木箱'], ['Fifteen more a wave. The box was under my bed.', '波ごとに十五枚。箱は、わしのベッドの下にあった。', '每波多十五块。箱子原来在我床底下。']],
  b2: [['Straighten the barrel', '砲身のゆがみ直し', '敲直炮管'], ['Twelve. She was only a little crooked. Like me.', '十二だ。ちょっと曲がっていただけさ。わしと同じだ。', '十二。它就歪了一点点，跟我一样。']], b3: [['New powder spoon', '新しい火薬さじ', '新药勺'], ['Thirteen. The old spoon had a hole.', '十三。前のさじには、穴があいていた。', '十三。旧勺子有个洞。']],
  b4: [['Grease the wheels', '車輪に油', '给轮子上油'], ['Fourteen. The butter was Mina’s idea.', '十四。バターは、ミナの思いつきだ。', '十四。抹黄油是小满的主意。']], x2: [['A second coin box', '二つめの銭箱', '第二只木箱'], ['Fifteen more. This one was under Mina’s bed.', 'もう十五枚。こっちはミナのベッドの下だ。', '再多十五块。这只在小满床底下。']],
  b5: [['Polish the inside', '内側をみがく', '把里头也擦亮'], ['Fifteen. You could see your face in there. Don’t.', '十五だ。中に顔がうつるぞ。のぞくなよ。', '十五。里头能照见脸。别伸头去照。']],
};
export const COAT: Record<string, Line> = { c1: ['Strawberry', 'いちご', '草莓'], c2: ['Night sky', '夜空', '夜空'], c3: ['Bumblebee', 'まるはなばち', '熊蜂'], c4: ['Harlequin', 'ひしがた', '菱格'] };
