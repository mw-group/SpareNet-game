// The animals in the book: name, what they like, and one line about them. The platform keeps this file; it is not part of
// the built game.

import type { T } from '../words';

const t = (en: string, ja: string, zh: string): T => ({ en, ja, zh });

const words: Record<string, [T, T, T]> = {
  ladybird: [t('Ladybird', 'てんとうむし', '瓢虫'), t('three flowers', '花が三つ', '三朵花'), t('Counts her spots every morning. Still seven.', '毎朝、星の数をかぞえる。今日も七つ。', '每天早上数一遍自己的点，还是七个。')],
  snail: [t('Snail', 'かたつむり', '蜗牛'), t('damp earth and two plants', 'しめった土と、草花を二つ', '湿润的泥土和两株植物'), t('Is never late, because it never says when.', '着く時間を言わないから、遅刻しない。', '从不说几点到，所以从不迟到。')],
  worm: [t('Earthworm', 'みみず', '蚯蚓'), t('much damp earth', 'たっぷりのしめった土', '一大片湿土'), t('Keeps the earth loose for everybody else.', 'みんなのために土をほぐしている。', '替大家把土松得软软的。')],
  minnow: [t('Minnow', 'めだか', '小银鱼'), t('a pond', '池', '一个池塘'), t('Turns when the others turn.', 'みんなが曲がると、いっしょに曲がる。', '别的鱼转弯，它也转弯。')],
  butterfly: [t('Blue butterfly', 'あおいちょう', '蓝蝴蝶'), t('six flowers', '花が六つ', '六朵花'), t('Tries every flower and then the first one again.', '花をひととおり試して、最初の花にもどる。', '把花尝一遍，又回到第一朵。')],
  dragonfly: [t('Dragonfly', 'とんぼ', '蜻蜓'), t('a pond with a reed or an iris', '池と、水ぎわの草', '池塘和水边的草'), t('Stops in mid-air to think.', '考えごとは空中で止まってする。', '想事情的时候停在半空。')],
  frog: [t('Frog', 'かえる', '青蛙'), t('a pond with two reeds', '池と、水ぎわの草を二つ', '池塘和两丛水边的草'), t('Practises the same note until it is right.', '同じ音を、合うまで練習する。', '一个音练到准为止。')],
  robin: [t('Robin', 'こまどり', '知更鸟'), t('a tree and two flowers', '木が一本と花が二つ', '一棵树和两朵花'), t('Inspects every hole you dig.', '掘った穴は、かならず見にくる。', '你挖的每个坑，它都要来看看。')],
  bee: [t('Bumblebee', 'まるはなばち', '熊蜂'), t('five flowers and an apple, cherry or willow tree', '花が五つと、りんご、桜、柳のどれか', '五朵花，加上苹果树、樱花树或柳树'), t('Too heavy to fly, says the book. She has not read it.', '本では「重くて飛べない」。本人は読んでいない。', '书上说它太重飞不起来，它没看过那本书。')],
  mouse: [t('Field mouse', 'のねずみ', '田鼠'), t('a house and some grass', '家と、少しの草', '一间小屋和一点草地'), t('Has moved into the kitchen, just for the winter.', '冬のあいだだけ、と台所に住みついた。', '住进了厨房，说只住一个冬天。')],
  hedgehog: [t('Hedgehog', 'はりねずみ', '刺猬'), t('grass, and a fern, mushroom, heather or hazel to hide', '草と、かくれるためのしだ、きのこ、ヒース、はしばみ', '草地，还有能躲的蕨、蘑菇、石南或榛树'), t('Snores. Denies it.', 'いびきをかく。本人はみとめない。', '会打呼噜，但不承认。')],
  duck: [t('Mallard', 'まがも', '绿头鸭'), t('wide open water', 'ひろい水面', '宽阔的水面'), t('Goes round the lake once before breakfast.', '朝ごはんの前に、湖をひとまわり。', '早饭前先绕湖一圈。')],
  squirrel: [t('Squirrel', 'りす', '松鼠'), t('two trees, one of them oak, hazel or pine', '木が二本。一本はなら、はしばみ、松', '两棵树，其中一棵是橡树、榛树或松树'), t('Knows where every nut is, except the last one.', '木の実の場所はぜんぶ覚えている。最後の一つ以外は。', '每颗坚果藏在哪儿都记得，除了最后一颗。')],
  newt: [t('Newt', 'いもり', '蝾螈'), t('a pond with two water weeds', '池と、水草を二つ', '池塘和两丛水草'), t('Wears its best colour underneath.', 'いちばんきれいな色は、おなかにかくしている。', '最漂亮的颜色藏在肚子上。')],
  goldfish: [t('Goldfish', 'きんぎょ', '金鱼'), t('a good pond with a water lily', '大きめの池と、すいれん', '大一点的池塘和一朵睡莲'), t('Thinks the glass is where the world ends. It is right.', 'ガラスが世界の果てだと思っている。そのとおり。', '以为玻璃就是世界的尽头。它没想错。')],
  mole: [t('Mole', 'もぐら', '鼹鼠'), t('deep earth under grass', '草の下の、深い土', '草地下面深深的泥土'), t('Has a wonderful flat. Nobody has seen it.', 'りっぱな部屋がある。だれも見たことがない。', '有一套很好的房子，谁也没见过。')],
  lizard: [t('Sand lizard', 'すなとかげ', '沙蜥'), t('dry sand or stones with a cactus, dune grass or stonecrop', 'かわいた砂か石と、サボテンなど', '干沙地或石头，加上仙人掌、沙草或景天'), t('Charges in the sun until noon.', '昼まで、日なたで充電中。', '上午都在太阳底下充电。')],
  crab: [t('Shore crab', 'いそがに', '岸蟹'), t('sand at the edge of water', '水ぎわの砂', '水边的沙地'), t('Gets there too, only sideways.', '横向きだけど、ちゃんと着く。', '横着走，也一样能到。')],
  hare: [t('Brown hare', 'のうさぎ', '野兔'), t('much open grass', 'ひろい草原', '一大片草地'), t('Runs first, asks afterwards.', 'まず走る。わけは後できく。', '先跑再说，原因以后再问。')],
  cat: [t('Tabby cat', 'とらねこ', '虎斑猫'), t('a house with a bench or a well', '家と、ベンチか井戸', '小屋和长椅，或者一口井'), t('Owns the box, as far as she knows.', 'この箱は自分のものだと思っている。', '在她看来，这个箱子是她的。')],
  heron: [t('Grey heron', 'あおさぎ', '苍鹭'), t('a pond with four reeds', '池と、水ぎわの草を四つ', '池塘和四丛水边的草'), t('Stands so still that you forget it is there.', 'あまりに動かないので、いることを忘れる。', '站得太安静，让人忘了它在。')],
  kingfisher: [t('Kingfisher', 'かわせみ', '翠鸟'), t('a good pond with a willow or birch', '大きめの池と、柳か白樺', '大一点的池塘，加上柳树或白桦'), t('Blue for one second, then gone.', '一秒だけ青くて、もういない。', '蓝光一闪，就不见了。')],
  turtle: [t('Pond turtle', 'ぬまがめ', '池龟'), t('a good pond with a sandy edge and a lily or weed', '砂の岸がある大きめの池と、水草かすいれん', '有沙岸的大池塘，加上睡莲或水草'), t('Has seen boxes come and go.', '箱がいくつも変わるのを見てきた。', '见过不少箱子来来去去。')],
  otter: [t('Otter', 'かわうそ', '水獭'), t('a large deep lake with a willow', '大きくて深い湖と、柳', '又大又深的湖和一棵柳树'), t('Works two hours a day and plays the rest.', '働くのは一日二時間。あとは遊び。', '一天干两个小时活，其余时间都在玩。')],
  firefly: [t('Firefly', 'ほたる', '萤火虫'), t('a night with grass and water', '夜と、草と、水', '夜晚、草地和水'), t('Talks with light, mostly about the other fireflies.', '光でおしゃべり。だいたい、うわさ話。', '用光聊天，聊的多半是彼此。')],
  owl: [t('Tawny owl', 'ふくろう', '灰林鸮'), t('a night and an oak or pine', '夜と、ならか松の木', '夜晚，还有橡树或松树'), t('Asks who, never waits for the answer.', '「だれ？」と聞くが、答えは待たない。', '总问“谁”，从不等回答。')],
  snowhare: [t('Snow hare', 'ゆきうさぎ', '雪兔'), t('snow on the ground', '積もった雪', '地上的积雪'), t('Is there. Look for the ears.', 'ちゃんといる。耳をさがして。', '它在的，找找耳朵。')],
  penguin: [t('Penguin', 'ペンギン', '企鹅'), t('snow beside a pond', '池のそばの雪', '池塘边的雪'), t('Dressed for dinner since breakfast.', '朝から晩ごはん用の服を着ている。', '从早饭起就穿好了晚宴的衣服。')],
  fox: [t('Arctic fox', 'ほっきょくぎつね', '北极狐'), t('much snow and two pines', 'たくさんの雪と松が二本', '很多雪和两棵松树'), t('Sleeps in its own scarf.', '自分のしっぽをマフラーにして眠る。', '睡觉时拿自己的尾巴当围巾。')],
};

export default words;
