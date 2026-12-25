// Every word of the game, in English, Japanese and Chinese, each written for itself.
export type T = [string, string, string];
export const say = (t: T, lang: number, ...v: (string | number)[]): string => t[lang].replace(/\{(\d)\}/g, (_m, i) => String(v[Number(i)]));

/** Name of each piece, and what grandmother knows about it. */
export const PIECE: [T, T][] = [
  [['Linen shirt', '麻の半そで', '亚麻短袖'], ['Cut from a tablecloth. The wine stain is under the pocket.', 'テーブルかけの仕立て直し。ワインのしみはポケットの裏。', '桌布改的，酒渍藏在口袋底下。']],
  [['Striped shirt', 'しまの長そで', '条纹长袖'], ['A ferryman left it here for a bowl of soup.', '渡し守が、スープのお代に置いていった。', '摆渡人拿它换了一碗汤。']],
  [['White shirt', '白いシャツ', '白衬衫'], ['Your uncle married in it. Twice.', 'おじさんが結婚式で着た。二回とも。', '你舅舅结婚穿的，两次都是。']],
  [['Flannel shirt', 'ネルのシャツ', '法兰绒格衬衫'], ['It has chopped more wood than your father.', 'お父さんより、たくさん薪を割ったシャツ。', '它劈过的柴比你爸还多。']],
  [['Turtleneck', 'タートルネック', '高领毛衣'], ['I ran out of wool, so the neck is from another year.', '毛糸が足りなくて、えりだけ次の年の糸。', '毛线不够，领子是第二年织的。']],
  [['Fisherman’s sweater', '漁師のセーター', '渔夫粗毛衣'], ['Every village has its own cable. This one means home.', '編み目は村ごとにちがう。これは「家」の柄。', '每个村的花样不同，这一种是“家”。']],
  [['Silk blouse', '絹のブラウス', '丝绸上衣'], ['I wore it to a concert and heard nothing but silk.', '音楽会で着たら、絹の音ばかり聞こえたよ。', '穿它去听音乐会，满耳朵都是绸子声。']],
  [['Warm underwear', 'あたたかい肌着', '保暖内衣'], ['Nobody sees it. That is why I made it well.', '見えない物こそ、ていねいに縫うんだよ。', '没人看得见，所以我才缝得仔细。']],
  [['Cotton trousers', '薄い綿ズボン', '薄棉布裤'], ['Let down three times. So were you.', '三回すそを出した。おまえが伸びるたびに。', '裤脚放过三次，你也长了三次。']],
  [['Jeans', 'ジーンズ', '牛仔裤'], ['The left knee knows every apple tree here.', '左ひざは、この村のりんごの木を全部知っている。', '左膝盖认得村里每一棵苹果树。']],
  [['Shorts', '半ズボン', '短裤'], ['They were long once. Then there was a fence.', '昔は長かった。さくに引っかかるまでは。', '原来是长裤，后来遇见一道篱笆。']],
  [['Dark trousers', '黒っぽいズボン', '深色长裤'], ['For good news and for bad news, the same crease.', 'いい知らせにも悪い知らせにも、同じ折り目で。', '好消息坏消息，都是这一条裤线。']],
  [['Pleated skirt', 'プリーツスカート', '百褶长裙'], ['Forty pleats. I count them when I cannot sleep.', 'ひだは四十。眠れない夜に数えたの。', '四十道褶，睡不着我就数它。']],
  [['Corduroys', 'コーデュロイ', '灯芯绒裤'], ['You could hear your grandfather come up the hill.', 'おじいさんが坂を上ってくるのが、音で分かった。', '你外公上坡，老远就听得见它响。']],
  [['Trench coat', '薄いトレンチ', '薄风衣'], ['There is still a ticket in the lining. Leave it.', '裏地に切符が一枚。そのままにしておいて。', '夹层里还有一张车票，别拿出来。']],
  [['Oilskin', '油引きの雨がっぱ', '油布雨衣'], ['Smells of tar. The rain cannot stand it.', 'タールのにおい。雨のほうが逃げていく。', '一股焦油味，雨都嫌它。']],
  [['Cardigan', 'カーディガン', '羊毛开衫'], ['One button is a coin. Guess which.', 'ボタンの一つは、じつは硬貨。どれでしょう。', '有一粒扣子其实是硬币，你猜哪一粒。']],
  [['Jacket', 'ジャケット', '西装外套'], ['Made for a taller man who never came to fetch it.', '背の高いお客の注文品。取りに来なかった。', '替一位高个子做的，他一直没来取。']],
  [['Down jacket', 'ダウンジャケット', '羽绒外套'], ['Twelve geese, and all of them forgave me.', 'がちょう十二羽ぶん。みんな許してくれた。', '十二只鹅的绒，它们都原谅我了。']],
  [['Wool coat', '長いウールコート', '长呢大衣'], ['Your grandfather’s cut. He always left room for a cake.', 'おじいさんの型紙。いつもケーキの分だけゆったり。', '你外公的裁法，总给蛋糕留点地方。']],
  [['Canvas shoes', 'ズックぐつ', '布鞋'], ['White for one whole afternoon.', '白かったのは、ある日の午後だけ。', '白过整整一个下午。']],
  [['Sandals', 'サンダル', '凉鞋'], ['They came back from the sea without you, once.', '海から、くつだけ先に帰ってきたことがある。', '有一回，它们自己先从海边回来了。']],
  [['Leather shoes', '黒い革ぐつ', '黑皮鞋'], ['Polish them and any floor becomes a ballroom.', 'みがけば、どんな床でも舞踏会。', '擦亮了，走到哪儿都是舞厅。']],
  [['Walking boots', '山歩きのブーツ', '走路靴'], ['They have been up there. Ask them about the view.', '上まで行ったくつだよ。ながめは、くつに聞いて。', '它们上去过，风景问它们。']],
  [['Silk scarf', '絹のスカーフ', '丝巾'], ['That scarf went further than I did.', 'そのスカーフ、私より遠くへ行ったね。', '这条丝巾去过的地方比我多。']],
  [['Wool scarf', '毛糸のマフラー', '羊毛围巾'], ['Too long, because I was talking.', 'おしゃべりしながら編んだら、長くなった。', '边说话边织，就织长了。']],
  [['Barso’s coat', 'バルソの上着', '巴索的外套'], ['', '', '']],
];
/** Place, and Odette's letter. */
export const PLACE: [T, T][] = [
  [['Lighthouse Town', '灯台の町', '灯塔小镇'], ['A week of mild air. Bring back a story, not a sunburn.', 'おだやかな一週間。日焼けより、話を持って帰って。', '一星期都不冷不热。带回来的该是故事，不是晒伤。']],
  [['Lemon Hill', 'レモンの坂', '柠檬坡'], ['Beach, then a dinner on day four. Sand is not a dish.', '海、そして四日目に晩餐会。砂は料理じゃないよ。', '先去海边，第四天有晚宴。沙子不算一道菜。']],
  [['Old Station Books', '旧駅の古本市', '旧车站书市'], ['Two days you work for us. Look like somebody we pay.', '二日は仕事。給料をもらっている人に見えますように。', '有两天要上班，穿得像我们发工资的人。']],
  [['Fog Harbour', '霧の港', '雾港'], ['Rain, then rain. Nothing dries there but the jokes.', '雨、また雨。乾くのは冗談だけ。', '雨接着雨，那里只有笑话是干的。']],
  [['Olive Harvest', 'オリーブの収穫', '橄榄收获'], ['You will help. Whatever you wear that day is finished.', '手伝ってもらうよ。その日の服は、真っ黒。', '要下地帮忙，那天穿的全得洗。']],
  [['Hilltop Observatory', '山の天文台', '山顶天文台'], ['Cold at last. Wear layers, and look up.', 'いよいよ寒い。重ね着して、上を見て。', '终于冷了。叠着穿，抬头看。']],
  [['Canal Wedding', '運河の結婚式', '运河婚礼'], ['Two banquets. Nobody may look better than the bride.', '宴が二つ。花嫁より目立たないこと。', '两场宴会，别抢了新娘的风头。']],
  [['Dune Station', '砂丘の駅', '沙丘驿站'], ['Thirty-three by day, twelve by night. Pack for two planets.', '昼は33度、夜は12度。星二つぶんの荷造りを。', '白天三十三度，晚上十二度，像去两个星球。']],
  [['Reindeer Camp', 'トナカイの宿', '苔原驯鹿站'], ['Below zero. Only a truly thick coat will do.', '氷点下。本当に厚い上着だけが頼り。', '零下。只有真正厚的外套管用。']],
  [['Monsoon Theatre', '雨季の劇団', '雨季剧团'], ['Smart five days of seven, wet three. Good luck, page one.', '七日のうち五日は正装、三日は雨。一面、頼んだよ。', '七天里五天要体面，三天下雨。头版靠你了。']],
  [['Slow Lake Train', '湖めぐりの鈍行', '环湖慢车'], ['Four seasons on one ticket. The dining car is formal.', '切符一枚に四つの季節。食堂車は正装で。', '一张票坐过四季，餐车要穿正式。']],
  [['Home for New Year', '年越しの里帰り', '回家过年'], ['Your grandmother will ask if you are warm. Be warm.', 'おばあさんに寒くないかと聞かれるよ。寒くないように。', '外婆会问你冷不冷。别冷。']],
  [['Anywhere', 'どこでも', '随便去哪儿'], ['I shut my eyes and put a finger on the map.', '目をつぶって、地図に指を置いたよ。', '我闭上眼，在地图上点了一下。']],
];
/** Two small things for each place: the piece, and what came of it. */
export const EVENT: [number, T][][] = [
  [[14, ['Somebody took you for the pilot and asked about the tide.', '水先案内人とまちがえられ、潮の時間を聞かれた。', '有人把你当成领航员，问你潮水。']], [0, ['The keeper lent you an old sweater. You gave it back at dusk.', '灯台守が古いセーターを貸してくれた。夕方に返した。', '灯塔管理员递来一件旧毛衣，傍晚还了回去。']]],
  [[21, ['They pulled you in to tread lemons. Your feet smelled for three days.', 'レモン踏みに引っぱりこまれ、三日も足がいいにおい。', '被拉去踩柠檬，脚香了三天。']], [24, ['A child used your scarf as a sail. It came back salty.', '子どもがスカーフを帆にした。塩つきで返ってきた。', '小孩借丝巾当帆，还回来带着盐。']]],
  [[2, ['Every customer asked you for the price.', 'お客がみんな、あなたに値段を聞いた。', '客人都来问你书价。']], [3, ['A bookseller took you for the porter, and paid in noodles.', '荷運びの人だと思われ、お礼に麺をごちそうになった。', '书商以为你是搬箱子的，请你吃了面。']]],
  [[15, ['The captain asked you to watch the fog with him. Neither of you spoke.', '船長に誘われ、ならんで霧を見た。二人とも無言で。', '船长请你一起看雾，一句话也没说。']], [20, ['You dried your shoes by the stove and heard a whole shipwreck.', 'くつを乾かしながら、難破の話を最後まで聞いた。', '在炉边烤鞋，听完一整个沉船的故事。']]],
  [[10, ['The olive net went over your knees and left a green line.', '網がひざをこすって、緑の線が一本残った。', '橄榄网从膝盖上过，留下一道绿。']], [22, ['Nobody let you climb in those. You counted baskets.', 'そのくつで木はだめ、と言われて、かごを数えた。', '大家不让你爬树，派你数筐。']]],
  [[23, ['You got to the rock where nobody goes.', 'だれも行かない岩まで、たどりついた。', '走到了别人不去的那块石头。']], [25, ['The telescope was cold. You lent it your scarf.', '望遠鏡が寒そうで、マフラーを貸した。', '望远镜太冷，围巾借给了它。']]],
  [[11, ['The groom’s brother took you for a witness. You signed.', '花婿の弟に立会人とまちがえられ、署名した。', '新郎的弟弟把你认成证婚人，你签了字。']], [9, ['They pushed you into the kitchen. You saw the back of the cake.', '台所に押しこまれ、ケーキの裏側を見た。', '被塞进厨房，见到了蛋糕没人看见的背面。']]],
  [[16, ['At night the cardigan covered somebody’s child.', '夜、カーディガンはとなりの子の毛布になった。', '夜里，开衫盖在了同车孩子身上。']], [6, ['Sand ran out of your sleeve. Exactly one cup.', 'そでから砂が出てきた。ちょうど一杯ぶん。', '沙子从袖口倒出来，正好一杯。']]],
  [[18, ['A small reindeer leaned on you and fell asleep.', '子トナカイが、もたれたまま眠ってしまった。', '小驯鹿靠着你睡着了。']], [14, ['The host said nothing and pushed you to the fire.', '主人は何も言わず、火のそばへ押してくれた。', '主人不说话，把你推到火边。']]],
  [[12, ['An actor was missing. You went on as a tree.', '役者が一人足りず、木の役で舞台に立った。', '演员少一位，你站上去当了一棵树。']], [23, ['The stage leaked. Only you could get there.', '舞台が雨もり。直しに行けたのは、あなただけ。', '舞台漏水，只有你能过去堵。']]],
  [[4, ['The conductor had one just like it when he was young.', '車掌さんが、若いころ同じのを着ていたそうだ。', '列车员说，像他年轻时那件。']], [10, ['At the pass the whole carriage took turns lending you a blanket.', '峠の駅で、車両中の人が順に毛布を貸してくれた。', '山口那站，全车人轮流借你毯子。']]],
  [[19, ['Grandmother felt the collar. “That is your grandfather’s cut.”', 'おばあさんが、えりをなでた。「おじいさんの型だね」', '外婆摸了摸领子：“这是你外公的裁法。”']], [5, ['The relatives queued up to warm their hands in your sleeves.', '親せきがならんで、そでの中で手をあたためた。', '亲戚们排队把手伸进袖子里暖。']]],
  [],
];
export const ASK: T[] = [
  ['A market has come to town.', '急に市が立つそうです。', '临时来了个集市。'], ['Dinner tonight, among lemons.', '今夜、レモンの下で晩餐会。', '今晚在柠檬树下吃晚宴。'], ['Could you mind the stall? It is work.', '店番をお願い。お仕事です。', '能帮忙看摊吗？算上班。'], ['The captain expects you at his table.', '船長の食卓に、ご招待。', '船长请你同桌吃晚宴。'], ['The harvest is in. We celebrate!', '収穫が終わった。お祝いだ！', '收完了，办庆功宴！'], ['Dinner under the open dome.', '開いたドームの下で晩餐会。', '圆顶打开，看星晚宴。'],
  ['One more wedding. Do come.', '式がもう一つ。ぜひどうぞ。', '又有一场婚宴，请来。'], ['Night market by the well.', '井戸のそばで夜市。', '井边有夜市，去逛逛。'], ['A feast in the big tent.', '大きな天幕で宴会。', '大帐篷里摆宴。'], ['Opening night. The front row is yours.', '初日です。最前列をどうぞ。', '首演，第一排留给你。'], ['Dinner in the dining car, formal.', '食堂車で晩餐会。正装で。', '餐车晚宴，请穿正式。'], ['The relatives are here. All of them.', '親せきが来た。全員。', '亲戚来了，全都来了。'], ['Something has come up.', '急なお誘いです。', '临时有个邀请。'],
];
export const PLAN: T[] = [['Stroll', '散歩', '闲逛'], ['Hike', '山歩き', '走路'], ['Work', '仕事', '上班'], ['Banquet', '晩餐会', '宴会'], ['Seaside', '海', '海边'], ['Hard work', '力仕事', '干活'], ['Rest', '休み', '歇着']];
/** The column on days when a stamp is missing: by stamp, then by reason. */
export const COLUMN: T[][] = [
  [['The neck disappeared into the shoulders.', '首が、肩の中に消えた。', '脖子缩进了肩膀里。'], ['By noon the sleeves were rolled up, and then the trousers.', '昼にはそで、次にズボンのすそをまくった。', '到中午卷了袖子，后来连裤腿也卷了。'], ['The weather laughed at these clothes.', '天気に笑われる服だった。', '天气看了这一身直笑。']],
  [['The coat drank the rain.', '上着が雨を飲んだ。', '外衣把雨喝饱了。'], ['The shoes made a sound like frogs.', 'くつが、かえるの声で鳴いた。', '鞋里像住了青蛙。'], ['Wet from both ends.', '上からも下からも、ずぶぬれ。', '从头到脚，两头都湿。']],
  [['Everybody kindly looked at the ceiling.', 'みんな、やさしく天井を見ていた。', '大家很体贴地看着天花板。'], ['Rather splendid for the occasion. The goats stared.', '場ちがいなほど立派。やぎが見ていた。', '穿得太隆重，山羊都看着。'], ['One thing spoiled the whole picture.', '一つだけ、ぶちこわしな物があった。', '有一样东西，把整身都带坏了。'], ['Those shoes and that path did not become friends.', 'そのくつと山道は、友だちになれなかった。', '那双鞋和那条路没交上朋友。'], ['Something in this photo should have been washed.', '洗っておくべき物が、写っている。', '照片里有件衣服，早该洗了。']],
  [['Readers may know this outfit from an earlier page.', 'この服装は、前のページにも出てきます。', '这一身，读者在前几页见过。']],
];
export const ODETTE: T[] = [['Four stamps! I am framing this one.', 'はんこ四つ！ 額に入れるよ。', '四个戳！这张我要裱起来。'], ['Three stamps. I have printed worse.', 'はんこ三つ。もっとひどいのも載せたよ。', '三个戳，更糟的我也登过。'], ['Two stamps. The readers will love it.', '二つ。読者は大よろこびだね。', '两个戳，读者最爱看这种。'], ['Page one! Nobody has ever looked like this.', '一面です！ こんな格好、見たことない。', '头版！从没见人这么穿过。']];
export const MILO: T[] = [['Milo: “I packed for every weather except this one.”', 'ミロ「この天気以外は全部用意した」', '米罗：“什么天气的衣服我都带了，除了今天的。”'], ['Milo: “Have you seen a brown case? Or a blue one?”', 'ミロ「茶色のかばん見なかった？ 青でも」', '米罗：“看见棕色的箱子没有？蓝的也行。”'], ['Milo: “One case? Where is the rest of you?”', 'ミロ「ひとつだけ？ 残りは？」', '米罗：“就一只？其余的呢？”']];
export const BARSO: T[] = [['Rain tomorrow. Your shirt will take its time.', '明日は雨。シャツは急がないよ。', '明天下雨，衬衫不着急干。'], ['Two on the line, no more.', 'ひもには二着まで。', '绳子上最多两件。'], ['Dry tomorrow. Yours again the day after.', '明日は晴れ。あさってには着られる。', '明天晴，后天就能穿。']];
export const GRANNY: T[] = [['Are you warm? Good. Now help me.', '寒くない？ よし、じゃあ手伝って。', '不冷吧？那来帮忙。'], ['Leave the case open. Stay a day.', 'かばんは開けたままで。もう一日おいで。', '箱子别合上，多住一天。']];
export const MEDAL: T[] = [['No medal yet', 'メダルなし', '还没有奖章'], ['Bronze', '銅', '铜戳'], ['Silver', '銀', '银戳'], ['Gold', '金', '金戳']];

export const W: Record<string, T> = {
  title: ['Seven Days,\nOne Suitcase', 'かばんひとつ、\n七日間', '一只箱子\n七天'], intro: ['A forecast that is only sure about four days', '当たる予報は、四日目まで', '天气预报只管前四天'], start: ['Set off', '旅に出る', '出发'],
  first: ['22 degrees, market day. What will you wear?', '22度、市の立つ日。何を着ようか。', '22 度，有集市。穿什么？'], tapWear: ['Tap or drag clothes onto yourself.', '服にふれるか、引っぱって着ます。', '点一下，或拖到身上。'], nowGo: ['Dressed. Step outside!', 'できあがり。出かけよう！', '穿好了，出门吧！'],
  go: ['Step outside', '出かける', '出门'], close: ['Close the case', 'かばんを閉める', '合上箱子'], day: ['{0}, day {1}', '{0}　{1}日目', '{0} 第 {1} 天'], needs: ['Still missing: {0}', '足りない物：{0}', '还缺{0}'], kind: ['', '', ''],
  wetNow: ['{0} is still on the line.', '{0}は、まだ乾いていません。', '{0}还没干。'], dirtyNow: ['{0} is dirty. Wash it tonight.', '{0}は汚れています。今夜洗って。', '{0}脏了，今晚洗吧。'], lend: ['Take my coat, one day only. It knows the way back.', '私の上着をどうぞ、一日だけ。帰り道は知ってる。', '穿我的外套吧，只借一天。它认得回来的路。'],
  about: ['{0}: washes after {1} days', '{0}：{1}日着たら洗う', '{0}：穿 {1} 天要洗'], never: ['{0}: never needs washing', '{0}：洗わなくていい', '{0}：不用洗'], lace: ['Four stamps in one day!', '一日ではんこ四つ！', '一天四个戳！'],
  evening: ['Evening', '夜へ', '到晚上'], wash: ['Wash two tonight', '今夜は二着まで洗える', '今晚能洗两件'], sleep: ['Good night', 'おやすみ', '睡觉'], clean: ['Nothing needs washing.', '洗う物はありません。', '没有要洗的。'], keep: ['Something must be left to wear tomorrow.', '明日着る物が、なくなってしまいます。', '总得留一件明天穿。'], back: ['Back on day {0}', '{0}日目に着られる', '第 {0} 天能穿'], late: ['Not dry before we leave.', '旅が終わるまで乾きません。', '走之前干不了。'],
  turned: ['This morning: {0} degrees', '今朝は{0}度', '今早 {0} 度'], open: ['Open', 'ひらく', '打开'], invited: ['A letter under the door', 'ドアの下に手紙が', '门缝下有封信'], fine: ['All right', 'わかった', '知道了'],
  room: ['{0} of {1} full', '{1}のうち{0}', '{1} 格用了 {0} 格'], looks: ['{0} looks', '組み合わせ{0}通り', '能搭 {0} 身'], over: ['It will not close. Take something out.', '閉まりません。何か出して。', '合不上了，拿掉一件。'], onYou: ['on you', '着ていく', '穿在身上'], packHint: ['Tap to pack. The largest coat travels on you.', 'ふれて入れる。一番大きい上着は着ていきます。', '点一下装进箱。最大的外套穿在身上。'],
  end: ['Home again. Nothing left to iron.', 'ただいま。アイロンは、また今度。', '到家了。熨衣服的事，以后再说。'], total: ['{0} of 28 stamps', 'はんこ {0} / 28', '28 个戳得了 {0} 个'], next: ['Next trip', '次の旅へ', '下一趟'], again: ['Same trip again', '同じ旅をもう一度', '重走这一趟'], map: ['All trips', '旅の一覧', '所有旅程'], shop: ['Wardrobe', '衣装だんす', '衣柜'],
  buy: ['Buy', '買う', '买下'], poor: ['{0} more', 'あと{0}', '还差 {0}'], own: ['Yours', '持っている', '已有'], warm: ['Warm', 'あたたかさ', '暖'], smart: ['Smart', 'きちんと度', '体面'], cells: ['Room', 'かさ', '占格'], wears: ['Wears', '着る日数', '能穿'], rainy: ['Keeps the rain out', '雨をふせぐ', '挡雨'], secret: ['Grandmother knows where it comes from.', 'この服の昔話は、おばあさんが知っている。', '它的来历，外婆知道。'],
  small: ['Handbag', '手さげかばん', '手提包'], big: ['Suitcase', '旅行かばん', '大箱子'], smallText: ['The same twelve trips with three cells less.', '同じ十二の旅を、三ます少ないかばんで。', '同样十二趟，少三格。'], any: ['Anywhere', 'どこでも', '随便去哪儿'], anyText: ['A new letter every week. It never expires.', '毎週一通の手紙。期限はありません。', '每周一封新的信，不会过期。'], locked: ['First come home from {0}.', '先に{0}の旅から帰ってきて。', '先走完{0}。'], best: ['Best {0}', '最高 {0}', '最好 {0}'],
  today: ['{0} degrees. {1}. What will you wear?', '{0}度、{1}。何を着ようか。', '{0} 度，{1}。穿什么？'], wetDay: ['Rain. ', '雨、', '下雨，'],
  menu: ['A break', 'ひと休み', '歇一会儿'], on: ['Go on', '続ける', '接着走'], fresh: ['Pack again from the start', '荷造りからやり直す', '从装箱重新来'], safe: ['Kept for you. Come back to this morning.', '保存しました。この朝から続けられます。', '已经记下了，回来还是这个早晨。'],
  resume: ['Day {0} is waiting in {1}.', '{1}で、{0}日目の朝が待っています。', '{1}第 {0} 天的早晨还等着你。'], grannyBook: ['Now she tells you about every piece. Look in the wardrobe.', '服の昔話を全部してくれた。衣装だんすを見て。', '她把每件衣服的来历都讲了，去衣柜看看。'],
};
export const KIND: T[] = [['a top', '上に着る物', '上衣'], ['', '', ''], ['trousers', '下にはく物', '裤子'], ['', '', ''], ['shoes', 'くつ', '鞋'], ['', '', '']];
