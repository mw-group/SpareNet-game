// Every word of the game, in English, Japanese and Chinese, each written for itself.
export type T = [string, string, string];
export const say = (t: T, lang: number, ...v: (string | number)[]): string => t[lang].replace(/\{(\d)\}/g, (_m, i) => String(v[Number(i)]));

export const PIECE: T[] = [
  ['Straw hat', '麦わら帽', '草帽'], ['Gold chain', '金のくさり', '金链'], ['Yellow waistcoat', '黄色いベスト', '黄马甲'], ['Yellow stage robe', '黄色い舞台衣装', '黄戏袍'], ['Straw sandals', 'わらじ', '草鞋'],
  ['Top hat', 'シルクハット', '黑礼帽'], ['Black tailcoat', '黒い上着', '黑礼服'], ['Black cloak', '黒マント', '黑斗篷'], ['Black trousers', '黒ズボン', '黑裤'], ['Black boots', '黒ブーツ', '黑靴'],
  ['Flower crown', '花かんむり', '花冠'], ['Red scarf', '赤いマフラー', '红围巾'], ['Red robe', '赤いローブ', '红袍'], ['Red skirt', '赤いスカート', '红裙'], ['Red gloves', '赤い手ぶくろ', '红手套'], ['Red slippers', '赤いくつ', '红绣鞋'],
  ['White kerchief', '白い頭巾', '白头巾'], ['White bow tie', '白い蝶ネクタイ', '白领结'], ['White shirt', '白シャツ', '白衬衫'], ['White dress', '白いドレス', '白长裙'], ['White trousers', '白ズボン', '白裤'], ['White gloves', '白い手ぶくろ', '白手套'], ['White shoes', '白いくつ', '白布鞋'],
  ['Blue hood', '青いずきん', '蓝风帽'], ['Blue jacket', '青い上着', '蓝短褂'], ['Blue long coat', '青い長着', '蓝大褂'], ['Blue overalls', '青いつなぎ', '蓝工装'], ['Blue waders', '青い長ぐつズボン', '蓝胶靴'],
  ['Green shawl', '緑のショール', '绿披肩'], ['Green body warmer', '緑のちゃんちゃんこ', '绿坎肩'], ['Green straw cape', '緑のみの', '绿蓑衣'], ['Green bloomers', '緑のちょうちんズボン', '绿灯笼裤'],
];
export const ROLE: T[] = [
  ['Fisher', '漁師', '渔夫'], ['Bride', '花よめ', '新娘'], ['Doctor', '医者', '医生'], ['Captain', '船長', '船长'], ['Farmer', '農婦', '农妇'], ['Robber', 'どろぼう', '强盗'], ['King', '王さま', '国王'], ['Gardener', '庭師', '园丁'], ['Waiter', '給仕', '侍者'],
  ['Rain guest', '雨の客', '雨客'], ['Snow girl', '雪むすめ', '雪姑娘'], ['Dancer', '踊り子', '舞女'], ['General', '将軍', '将军'], ['Ghost', '幽霊', '幽灵'], ['Florist', '花売り', '卖花女'], ['Postman', '配達人', '邮差'], ['Cook', '料理人', '厨子'], ['Miller', '粉屋', '磨坊主'],
  ['Magician', '手品師', '魔术师'], ['Shepherd', '羊かい', '牧羊人'], ['Moon', '月', '月亮'], ['Sun', '太陽', '太阳'], ['Fox', 'きつね', '狐狸'], ['Old tree', '古木', '老树'], ['Smith', 'かじ屋', '铁匠'], ['Singer', '歌手', '歌女'], ['Night', '夜の神', '夜神'],
];
export const PARTS: T[] = [['head', '頭', '头'], ['neck', '首', '颈'], ['body', '胴', '身'], ['arms', 'うで', '臂'], ['legs', '足', '腿'], ['feet', 'くつ', '脚']];
export const COLORS: Record<string, T> = { y: ['yellow', '黄', '黄'], k: ['black', '黒', '黑'], r: ['red', '赤', '红'], w: ['white', '白', '白'], b: ['blue', '青', '蓝'], g: ['green', '緑', '绿'] };

/** Name of the play, and what the paper wrote the next morning. */
export const PLAY: [T, T][] = [
  [['The Sick Ship', '船が病気', '病船'], ['“The ship lived. The captain was very good, both of him.”', '「船は助かった。船長は二人ともよかった」', '“船救活了。船长演得好，两位都好。”']],
  [['The Vegetable Plot', '菜園', '菜园'], ['“One cabbage was moved to tears.”', '「キャベツが一つ、泣いた」', '“有一棵白菜看哭了。”']],
  [['Setting Sail', '出航', '出海'], ['“He watered the sea. We believed it.”', '「海に水をやった。信じてしまった」', '“他给大海浇了水，我们居然信了。”']],
  [['A Country Wedding', '村の結婚式', '乡下婚礼'], ['“The bride also served the soup.”', '「花よめがスープも運んだ」', '“新娘子还顺便端了汤。”']],
  [['The Inn in the Snow', '雪の夜の食堂', '雪夜小馆'], ['“Everybody on stage was hungry, and so were we.”', '「舞台も客席も、腹がへった」', '“台上的人都饿，台下的也饿。”']],
  [['Dinner for a King', '王さまの夕食', '国王等开饭'], ['“Long live the soup.”', '「スープばんざい」', '“汤万岁。”']],
  [['The Fox at the Wedding', 'きつねの横どり', '狐狸抢亲'], ['“The fox got the loudest applause and stole it.”', '「一番の拍手も、きつねが持ち去った」', '“掌声最响的是狐狸，它也一起叼走了。”']],
  [['The Leaking Restaurant', '雨もりレストラン', '漏雨的饭馆'], ['“Bring an umbrella. Order the fish.”', '「かさを持って、魚をたのもう」', '“去看的话带把伞，点那条鱼。”']],
  [['A Letter at Night', '夜の手紙', '夜里的信'], ['“The postman delivered. Nobody was there. Somebody signed.”', '「だれもいないのに、受け取りのサインがあった」', '“屋里没有人，信却有人签收了。”']],
  [['The General Is Lost', '迷子の将軍', '将军迷路'], ['“He asked a sheep for the way. Good acting by the sheep.”', '「羊に道を聞く。羊の芝居がいい」', '“他向一只羊问路。那只羊演得好。”']],
  [['The Wrong Orders', 'まちがい命令', '送错的军令'], ['“Attack the kitchen! At last a sensible war.”', '「台所へ突撃。やっとまともな戦だ」', '“命令是攻打厨房。总算有场像样的仗。”']],
  [['A Letter in the Loot', '盗品の中の手紙', '赃物里有封信'], ['“The robber can read. The whole house was surprised.”', '「どろぼうは字が読めた。客席がどよめいた」', '“强盗居然识字，全场吃了一惊。”']],
  [['Pirates, Sort Of', '船どろぼう', '劫船'], ['“They took the ship and then did not know where to put it.”', '「船を盗んだが、置く場所がなかった」', '“船是抢到了，没地方放。”']],
  [['The Ghost’s Request', '幽霊のリクエスト', '幽灵点歌'], ['“The encore came from under the floor.”', '「アンコールは床下から」', '“喊再来一首的，在地板下面。”']],
  [['Sun, Moon and Crown', '月と日と王冠', '日月争王'], ['“The sun did not want to leave. We know such guests.”', '「太陽が帰らない。いるよね、そういう客」', '“太阳赖着不走。这种客人我们家也有。”']],
  [['The Seasick King', '王さまの船よい', '国王晕船'], ['“A king, a bucket, a masterpiece.”', '「王と、おけと、名作と」', '“一位国王，一只木桶，一出好戏。”']],
  [['The Letter up the Sleeve', '袖から手紙', '变出来的信'], ['“The letter came out of an ear. It was a bill.”', '「耳から出た手紙は、請求書だった」', '“信从耳朵里变出来，是张账单。”']],
  [['The Thaw', '雪どけ', '化雪'], ['“By the end our shoes were wet. That was the roof.”', '「終わるころ足がぬれていた。屋根のせいだ」', '“演完大家鞋都湿了。那是屋顶漏。”']],
  [['The Fox Enlists', 'きつね入隊', '狐狸参军'], ['“Best general we ever had. Feathers everywhere.”', '「歴代一の将軍。羽根だらけだが」', '“历任最好的将军，就是满地鸡毛。”']],
  [['The Tree Says No', '木がことわる', '树下抢亲'], ['“The tree had one line and it was enough.”', '「木のせりふは一つ。それで十分だった」', '“老树只有一句词，够了。”']],
  [['Songs in the Barn', '納屋の歌声', '谷仓里的歌声'], ['“The cows have asked for tickets.”', '「牛から切符の申しこみがあった」', '“牛也来买票了。”']],
  [['The Fox Sees a Doctor', 'きつね、医者へ', '狐狸看病'], ['“Say aah. The doctor counted the teeth twice.”', '「あーんして。医者は歯を二度数えた」', '“医生让它张嘴，把牙数了两遍。”']],
  [['The Lost Voice', '声が出ない', '嗓子哑了'], ['“The singer had no voice. We sang for her.”', '「歌手の声が出ない。客席が歌った」', '“歌女没了嗓子，我们替她唱。”']],
  [['Garden at Midnight', '真夜中の庭', '午夜菜园'], ['“Something ate the carrots. We suspect the second act.”', '「にんじんが食べられた。第二幕があやしい」', '“胡萝卜少了，第二幕嫌疑最大。”']],
  [['A Sheep in the Hat', '帽子から羊', '帽子里有羊'], ['“It was a large hat. It was a larger sheep.”', '「大きな帽子。羊はもっと大きかった」', '“帽子很大，羊更大。”']],
  [['Four Seasons of a Farm', '牧場の四季', '牧场的四季'], ['“A year in ten minutes. Our knees felt it.”', '「十分で一年。ひざにきた」', '“十分钟过完一年，膝盖有感觉。”']],
  [['The King in the Field', '王さま、畑へ', '国王下田'], ['“His Majesty planted a fish. Let us wait for spring.”', '「陛下は魚を植えた。春を待とう」', '“陛下种了一条鱼，等春天看看。”']],
  [['The King Who Was a Tree', '木になった王さま', '国王变成树'], ['“He ruled better as a tree.”', '「木になってからの方が名君だ」', '“变成树以后，他管得比从前好。”']],
  [['Iron at Three O’Clock', '三時のかじ屋', '三更打铁'], ['“Nobody slept. Nobody wanted to.”', '「だれも寝なかった。寝たくなかった」', '“没有人睡，也没有人想睡。”']],
  [['Supper on the Ghost Ship', '幽霊船の夕飯', '幽灵船开饭'], ['“The stew passes right through you. Second helping, please.”', '「シチューは体を通りぬける。おかわり」', '“炖菜会从身子里穿过去。再来一碗。”']],
  [['The Old Tree Rejoices', '古木の祝い', '老树的喜事'], ['“A hundred rings, and one more tonight.”', '「年輪が今夜、一つふえた」', '“一百圈年轮，今晚又添一圈。”']],
  [['Sing Until Morning', '朝まで歌う', '唱亮一夜'], ['“We walked home by the light of the last song.”', '「最後の歌の明かりで帰った」', '“最后一首歌还亮着，我们照着它回了家。”']],
  [['A Banquet in the Rain', '雨の宴会', '雨中宫宴'], ['“The soup never got empty.”', '「スープは最後まで減らなかった」', '“汤一直喝不完。”']],
  [['The Mill Mystery', '粉ひき小屋の謎', '磨坊疑案'], ['“Seven suspects, one pair of shoes.”', '「容疑者は七人、くつは一足」', '“七个嫌疑人，一双鞋。”']],
  [['A Year in One Night', '一夜で四季', '四季一夜'], ['“Eight people bowed. We counted one coat hook.”', '「八人がおじぎした。楽屋のフックは一つ」', '“八个人谢幕，后台只有一个挂钩。”']],
  [['The Farewell', 'さよなら公演', '告别演出'], ['“Nine of them. We will miss every one.”', '「九人とも、さびしくなる」', '“九位，我们每一位都会想念。”']],
];
export const SEASON: T[] = [['Spring', '春', '春'], ['Summer', '夏', '夏'], ['Autumn', '秋', '秋'], ['Winter', '冬', '冬']];

/** Name and what it is good for. */
export const GOODS: Record<string, [T, T]> = {
  mirror: [['Mirror', 'かがみ', '镜子'], ['See two scenes of each play before the curtain rises.', '開演前に、二つの幕だけ先に見られます。', '开演前，每出戏可以先照见两幕。']],
  chest1: [['Brown chest', '茶色い衣装箱', '棕色衣箱'], ['Four more costumes for tours and your own plays.', '旅公演と自作に、衣装が四つふえます。', '巡演和自排戏多四件衣服。']],
  chest2: [['Blue chest', '青い衣装箱', '蓝色衣箱'], ['The last three costumes.', '残りの衣装三つ。', '最后三件衣服。']],
  notes: [['Notes', 'ふせん', '便签'], ['Pin the number of a scene to a costume.', '衣装に、幕の番号をはれます。', '给衣服别上第几幕穿。']],
  prompt: [['Olga the prompter', 'プロンプターのオルガ', '提词员奥尔加'], ['Once in each play she points at something that is too early.', '一公演に一度、まだ早い衣装を教えてくれます。', '每出戏能问一次，她会指出哪件还早。']],
  gown0: [['Party gown', 'パーティー衣装', '彩纸礼服'], ['For the final bow.', '最後のおじぎに。', '谢幕的时候穿。']],
  gown1: [['Peacock gown', 'くじゃくの衣装', '孔雀礼服'], ['Slightly too wide for the door.', 'ドアにつかえます。', '进门要侧着身。']],
  gown2: [['Button suit', 'ボタンだらけ', '纽扣礼服'], ['Twelve buttons, none of them needed.', 'ボタン十二こ。どれも飾り。', '十二颗扣子，一颗也用不上。']],
  gown3: [['Starry coat', '星空のコート', '星空大衣'], ['It is heavier than it looks.', '見た目より重い。', '比看上去重。']],
  poster0: [['Poster: Three Faces', 'ポスター・三つの顔', '海报：三张脸'], ['For the lobby.', 'ロビーにはります。', '贴在前厅。']],
  poster1: [['Poster: The Hat', 'ポスター・帽子', '海报：那顶帽子'], ['For the lobby.', 'ロビーにはります。', '贴在前厅。']],
  poster2: [['Poster: The Crown', 'ポスター・王冠', '海报：王冠'], ['For the lobby.', 'ロビーにはります。', '贴在前厅。']],
};

/** What Pip says on a good evening, in turn. */
export const PIP: T[] = [
  ['I am not fat. I am the whole second act.', '太ったんじゃない。第二幕を着てるだけ。', '我没胖，我穿着第二幕呢。'],
  ['One more bow, then soup.', 'もう一回おじぎしたら、スープ。', '再谢一次幕，就去喝汤。'],
  ['Pull gently, that is a king.', 'そっとね、それ王さまだから。', '轻点扯，那是国王。'],
  ['Underneath I am quite slim.', 'いちばん下は、わりとやせてます。', '最里头那个我，还挺瘦的。'],
  ['Somebody in there is still talking.', 'まだ中でだれか、しゃべってる。', '里面还有一位没说完呢。'],
  ['My left sleeve plays the villain.', '悪役は、左のそでです。', '反派是我左边那只袖子演的。'],
];
export const OLGA: T[] = [['Not that one. Not yet.', 'それは、まだ。', '那件，还早。'], ['Think of who comes last.', '最後に出る人のことを。', '想想谁最后上场。'], ['I saw nothing. Go on.', '見なかったことに。続けて。', '我什么都没看见，接着演。']];
export const APPLAUSE: T[] = [['Bravo!', 'いいぞ！', '好！'], ['Again!', 'もう一度！', '再来！'], ['So it’s him!', 'あの人か！', '原来是他！'], ['Ooh!', 'おおっ', '哟！']];

export const W: Record<string, T> = {
  title: ['One Actor,\nNine Roles', 'ひとり\n九役', '一人\n九役'],
  intro: ['Put them all on. Peel them all off.', 'ぜんぶ着て、一枚ずつ脱ぐ。', '全穿上，再一层层脱。'],
  start: ['To the theatre', '劇場へ', '去剧院'],
  season: ['{0}: finish six plays to open the next season', '{0}：六つ演じると、次の季節へ', '{0}：演完六出，下一季开张'],
  bill: ['The season', '演目', '戏单'], locked: ['Finish six plays of {0} first.', '先に「{0}」を六つ演じます。', '先把“{0}”演完六出。'], firstLast: ['Play this one first.', 'まずは、これから。', '先演这一出。'],
  shop: ['Backstage shop', '楽屋の店', '后台小铺'], album: ['Album', 'アルバム', '相册'], tour: ['Tour', '旅公演', '巡演'], own: ['My own play', '自作', '自排戏'],
  bought: ['Yours', '購入ずみ', '有了'], wear: ['Wear', '着る', '穿它'], worn: ['Worn', '着用中', '穿着'], later: ['After play {0}', '{0}公演のあと', '演完 {0} 出后'], poor: ['{0} more stars', '星があと{0}つ', '还差 {0} 颗星'],
  albumNone: ['Finish all nine plays of a season, and everybody comes for a photograph.', '季節の九演目を終えると、みんなで記念写真。', '一季九出都演完，大家就来拍合影。'],
  last: ['The last role goes on first.', '最後の役から着ます。', '最后上场的，最先穿。'],
  now: ['Now dress for {0}.', '次は「{0}」を着ます。', '现在穿“{0}”。'], ready: ['Everything is on. Curtain up!', '準備できました。開演！', '都穿好了，开演！'],
  hands2: ['Only two hands between scenes.', '場面転換で脱げるのは二枚まで。', '换一场最多脱两件。'], hands3: ['Three pieces at most between scenes.', '場面転換で脱げるのは三枚まで。', '换一场最多脱三件。'],
  blank: ['Pale parts may wear anything.', '白っぽいところは、何でもいい。', '浅色的地方穿什么都行。'],
  both: ['One costume can serve two scenes.', '一着で二つの幕に使えます。', '一件衣服可以管两幕。'],
  curtain: ['Curtain up', '開演', '开演'], back: ['Back to rehearsal', 'けいこに戻る', '回去排练'],
  first: ['The play opens with: {0}. Not to be seen yet.', '最初の「{0}」が、まだ見えていません。', '第一幕是“{0}”，现在还没露出来。'],
  lacks: ['The play opens with: {0}. Still missing: {1}.', '最初は「{0}」。まだ、{1}がありません。', '第一幕是“{0}”，{1}，还没有。'],
  extra: ['{0}: not needed here. Tap it to take it off.', '{0}は、いりません。ふれると脱げます。', '{0}用不着，点它就脱下来。'],
  under: ['Take off first: {0}.', '上に{0}があります。', '外面还压着{0}。'],
  peel: ['Peel until you see: {0}.', '「{0}」まで脱ぎます。', '脱到露出“{0}”。'], beat: ['On the beat they clap louder.', '太鼓に合うと、拍手が大きい。', '踩着鼓点脱，掌声更响。'],
  who: ['Wait, who are you?', 'あれ、だれの役？', '咦，你演的是谁？'], keep: ['Nothing is lost. The clothes stay on.', '衣装はそのまま。もう一度。', '衣服都还穿着，再排一次。'],
  bow: ['{0} of you, take a bow.', '{0}人そろって、おじぎ。', '{0}位一起谢幕。'], used: ['{0} pieces, {1} needed', '{0}着（最少{1}着）', '用了 {0} 件，参考 {1} 件'],
  s1: ['Played to the end', '最後まで演じた', '演完'], s2: ['{0} pieces or fewer', '{0}着まで', '不超过 {0} 件'], s3: ['Right the first time', '一度で成功', '一次演成'],
  next: ['Next play', '次の演目', '下一出'], again: ['Once more', 'もう一度', '再演一次'], list: ['Playbill', '演目へ', '看戏单'],
  mirrorAsk: ['Which scene shall the mirror show?', 'どの幕をかがみで見る？', '照哪一幕？'], mirrorSee: ['Scene {0}: {1}', '第{0}幕：{1}', '第 {0} 幕：{1}'], mirrorOff: ['The mirror is tired. Two scenes for each play.', 'かがみは一公演に二回まで。', '镜子累了，每出戏只照两幕。'],
  mirrorGood: ['Exactly.', 'ぴったり。', '正好。'], mirrorBad: ['That is not {0}.', '「{0}」になっていません。', '这可不是“{0}”。'],
  noteAsk: ['Choose a scene, then tap costumes.', '幕をえらび、衣装にふれます。', '先选一幕，再点衣服。'], noteOn: ['Notes for scene {0}: tap costumes.', '第{0}幕のふせん。衣装にふれます。', '第 {0} 幕的便签，点衣服别上。'],
  olgaOff: ['Olga has gone for tea.', 'オルガはお茶に行きました。', '奥尔加喝茶去了。'],
  menu: ['Pause', 'ひと休み', '歇一会儿'], go: ['Go on', '続ける', '接着演'], leave: ['Playbill', '演目へ', '回戏单'], clear: ['Take everything off', 'ぜんぶ脱ぐ', '全脱掉'],
  tourOn: ['Stop {0}', '{0}か所め', '第 {0} 站'], tourText: ['Every town wants a play nobody has seen. {0} in a row without a slip, best {1}.', '町ごとに、だれも見たことのない芝居。続けて成功{0}、最高{1}。', '每座城都要一出没人见过的戏。连演不出错 {0} 站，最好 {1} 站。'], tourGo: ['Travel on', '次の町へ', '去下一座城'],
  ownText: ['Tap roles in the order they appear, two to nine.', '出る順に役をえらびます（二〜九人）。', '按出场次序点角色，两位到九位。'], ownNo: ['No clothes in the world can do that. Change the order.', 'これは、どうしても演じられません。順番をかえて。', '这个次序怎么穿都演不了，换一换。'], ownYes: ['It works with {0} pieces.', '{0}着で演じられます。', '{0} 件就能演。'], ownGo: ['Rehearse', 'けいこ開始', '去排练'],
  newSeason: ['{0} begins.', '{0}の公演が始まります。', '{0}天的戏开张了。'], tourOpen: ['The tour is open.', '旅公演ができます。', '可以去巡演了。'],
  end: ['Nine roles, one actor, no understudy.', '九人の役を、ひとりで。代役なし。', '九个角色，一位演员，没有替身。'],
  empty: ['Tap a costume to put it on.', '衣装にふれると着ます。', '点一件衣服，穿上。'],
};
