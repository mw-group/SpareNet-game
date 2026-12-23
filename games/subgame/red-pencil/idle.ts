// The Red Pencil, things in the rooms that are no clue: a word about each, so that a curious finger is never ignored.
// They must be true in every case. Places are pixels from the middle of the room picture.
import type { Room, T } from './types';

export interface Idle { id: string; x: number; y: number; w: number; h: number; text: T }

export const IDLE: Record<Room, Idle[]> = {
  hall: [
    { id: 'clock', x: 38, y: 60, w: 84, h: 230, text: ['The clock is wound by hand and does not care about power cuts. It agrees with your watch to the minute.', '手で巻く柱時計。停電などおかまいなしだ。あなたの腕時計と、一分もちがわない。', '手上发条的座钟，停不停电都照走。和你的手表对过，一分不差。'] },
    { id: 'lamp', x: -255, y: 140, w: 110, h: 110, text: ['The flame stands quite still. No draught, then: the front door is shut tight.', '炎はまっすぐ立っている。すきま風はない。玄関はぴったり閉まっている。', '火苗直直地立着，没有一丝风，大门关得很严。'] },
    { id: 'counter', x: -250, y: -100, w: 220, h: 130, text: ['A bell for calling, a jar of sweets, a pair of reading glasses. Everything lies at right angles.', '呼び鈴、飴のびん、老眼鏡。どれもきっちり直角に置いてある。', '按铃、糖罐、老花镜，样样摆得横平竖直。'] },
  ],
  hearth: [
    { id: 'kettle', x: -15, y: -10, w: 110, h: 170, text: ['The kettle hums to itself. The iron fish above it has been listening for a hundred years.', '鉄瓶がひとりで鳴っている。上の鉄の魚は、もう百年も聞き役だ。', '铁壶自顾自地哼着。上头那条铁鱼，已经听了一百年。'] },
    { id: 'fire', x: -20, y: -112, w: 240, h: 70, text: ['Warm on the face, cold on the back. You hold out your ink-stained fingers for a moment.', '顔は熱く、背中は寒い。インクのしみた指を、少しだけかざす。', '脸上烤得热，背后还是凉。你把沾着墨水的手指伸过去烘了一会儿。'] },
    { id: 'window', x: 135, y: 165, w: 390, h: 190, text: ['Snow on the branches, snow on the roofs. The road is somewhere under it.', '枝にも屋根にも雪。道は、そのどこかの下にある。', '树枝上是雪，屋顶上是雪。路就在雪底下的某个地方。'] },
  ],
  kitchen: [
    { id: 'lamp', x: 110, y: 185, w: 130, h: 150, text: ['The lamp hangs exactly above the chopping board. A cook decided that, not an electrician.', 'ランプは、まな板の真上に下がっている。決めたのは電気屋ではなく、料理人だ。', '灯正好挂在砧板上方。这是厨师定的位置，不是电工。'] },
    { id: 'ladles', x: 40, y: 60, w: 130, h: 110, text: ['Three ladles, smallest to largest. You would not dare to hang them back wrongly.', 'おたまが三つ、小さい順に。まちがえて戻す勇気はない。', '三把勺子，从小排到大。你可不敢挂错顺序。'] },
    { id: 'shelf', x: -185, y: 125, w: 250, h: 180, text: ['Bowls for twenty guests. Most of them have dust in them.', '二十人分の器。その多くは、うっすら埃をかぶっている。', '够二十位客人用的碗，大多积着一层薄灰。'] },
  ],
  library: [
    { id: 'books', x: 60, y: 110, w: 280, h: 330, text: ['You read three spines and find two misprints. You put the pencil away again. You are on holiday.', '背表紙を三冊読んで、誤植を二つ見つけた。えんぴつはしまう。休暇中なのだ。', '你看了三本书的书脊，发现两个错字。你把铅笔收了回去，毕竟是在度假。'] },
    { id: 'lamp', x: -222, y: 10, w: 80, h: 120, text: ['Good light for reading. Somebody trims this wick with care.', '本を読むのにいい明かりだ。芯の手入れが行きとどいている。', '很适合读书的灯光。灯芯有人细心修剪。'] },
    { id: 'window', x: -165, y: 145, w: 110, h: 190, text: ['One lit window across the yard. It belongs to this house, too.', '庭の向こうに、明かりのついた窓が一つ。あれもこの宿の窓だ。', '院子对面有一扇亮着的窗，那也是这家旅馆的。'] },
  ],
  upstairs: [
    { id: 'door', x: 285, y: 50, w: 150, h: 380, text: ['A lamp behind paper. You can hear somebody not sleeping.', '障子ごしのランプ。だれかが眠れずにいる気配がする。', '纸门后点着灯。听得出里面的人还没睡着。'] },
    { id: 'window', x: 0, y: 65, w: 190, h: 150, text: ['Down there is the roof of the porch, with more snow on it than on your whole street at home.', '下に見えるのは玄関の屋根。家の近所じゅうの雪を集めても、かなわない。', '底下是门廊的屋顶。光那上面的雪，就比你家整条街的还多。'] },
    { id: 'table', x: -200, y: -95, w: 110, h: 120, text: ['A small table for things that are on their way upstairs. Tonight it is empty.', '二階へ運ぶ途中の物を置く小机。今夜は何ものっていない。', '一张小桌，用来放正要搬上楼的东西。今晚上面是空的。'] },
  ],
  yard: [
    { id: 'store', x: -30, y: 70, w: 270, h: 200, text: ['The old storehouse. Its walls are thicker than those of the inn, and it has only one small door.', '古い蔵だ。壁は宿よりも厚く、入り口は小さな戸が一つきり。', '老仓库。墙比旅馆的还厚，只有一扇小门。'] },
    { id: 'wood', x: 270, y: 30, w: 170, h: 150, text: ['Firewood for the whole winter. Something in there has yellow eyes, and then it has not.', '冬じゅうの薪。奥で黄色い目が光って、すぐに消えた。', '够烧一冬的柴。里头有双黄眼睛亮了一下，又不见了。'] },
    { id: 'window', x: -325, y: 90, w: 120, h: 220, text: ['From out here the inn looks like a lantern somebody has put down in the snow.', '外から見る宿は、雪の中に置かれた行灯のようだ。', '从外面看，旅馆像一盏被人搁在雪地里的灯笼。'] },
  ],
  store: [
    { id: 'chest', x: -285, y: -90, w: 160, h: 350, text: ['Winter kimonos, summer curtains, forty years of receipts. Moth balls guard all of it.', '冬の着物、夏ののれん、四十年分の領収書。番をしているのは樟脳だ。', '冬天的和服、夏天的门帘、四十年的收据，都由樟脑丸看守。'] },
    { id: 'lantern', x: -105, y: -165, w: 80, h: 130, text: ['Your own lantern. The dark behind the shelves is glad to keep its distance.', '自分で持ってきた手提げランプ。棚の奥の暗がりは、近づいてこない。', '你自己提来的灯。架子后头的黑暗识趣地没有靠过来。'] },
    { id: 'window', x: 30, y: 165, w: 170, h: 100, text: ['Barred, and no wider than a book. Only the snow gets a look inside.', '格子のはまった、本ほどの小窓。のぞけるのは雪だけだ。', '装着栅栏的小窗，只有雪能往里张望。'] },
  ],
};
