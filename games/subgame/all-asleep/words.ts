// All texts, each language written by itself. {n} and {m} are filled in.
import type { Charm, Kind } from './rules';
import type { Lang } from './stage';

export type Line = [en: string, ja: string, zh: string];
const l = (en: string, ja: string, zh: string): Line => [en, ja, zh];
export const say = (t: Line, lang: Lang, n: string | number = '', m: string | number = ''): string => t[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2].replace(/\{n\}/g, String(n)).replace(/\{m\}/g, String(m));

export const WORDS = {
  title: l('All Asleep\nat Once', 'みんな寝たら\n勝ち', '全都睡着\n才算'), sub: l('One dart, one yawn.\nThe path opens when every last one is asleep at the same time.', '一匹ねむらせるのは簡単。\nむずかしいのは、全員いっぺんに寝ていること。', '哄睡一只不难。\n难的是哄到最后一只时，第一只还没醒。'),
  play: l('Walk home', '帰り道へ', '回家'), goOn: l('Walk on', 'つづきから', '接着走'), nights: l('Nights', '夜をえらぶ', '选一晚'), cold: l('Cold nights', '寒い夜', '冷夜'), warm: l('The first eight', 'はじめの八晩', '头八晚'), pillows: l('Pillows', 'まくら', '枕头'),
  blow: l('Blow', '吹く', '吹'), put: l('Put it here', 'ここに置く', '放这儿'), pick: l('Pick one', 'ひとつ選ぶ', '挑一样'), whistle: l('Reed whistle', '竹笛を吹く', '吹竹哨'), whistleIs: l('This clearing again, biscuits too. Once a night.', 'この広場をはじめから。クッキーももどる。一晩に一回。', '这片空地从头来，饼干也退回来。一晚一次。'), dusk: l('Back to dusk', '夕方から', '从傍晚来'), more: l('You set out with {n} more.', 'つぎは、お守りをもう{n}つ持って出る。', '再出门时，多带 {n} 样护身。'),
  pause: l('Shh, a rest', 'しーっ、ひと休み', '嘘，歇一下'), back: l('Go on', 'つづける', '接着来'), leave: l('Leave for tonight', '今夜はここまで', '今晚先到这儿'), who: l('Who is who', 'だれがだれ', '谁是谁'),
  won: l('All of them. Tiptoe.', 'みんな寝た。そーっとね。', '全睡着了，踮着脚走。'), lost: l('Somebody is still looking at you.', 'まだひとり、こっちを見てる。', '还有一只看着你。'), noDart: l('No darts left.', '矢が、もうない。', '镖吹完了。'), noCake: l('The biscuits are gone.', 'クッキーが、もうない。', '饼干没了。'),
  dawn: l('It is getting light', '夜が明ける', '天快亮了'), nextNight: l('Next night', 'つぎの夜', '下一晚'), quiet: l('Nobody woke, all night.', '一晩じゅう、だれも起きなかった。', '一整晚，一声没醒。'), some: l('Woken on the way: {n}. A quiet night earns a seal.', '起きたのは、のべ{n}匹。だれも起こさなければ、しるしがもらえる。', '路上醒了 {n} 回。一回都不醒，盖一枚章。'),
  night: l('Night {n}', '第{n}夜', '第 {n} 晚'), coldNight: l('Cold night {n}', '寒い夜 {n}', '冷夜 {n}'), chill: l('Cold {n}', '冷え{n}', '冷 {n} 度'), sleeps: l('sleeps {n}', '{n}拍', '睡 {n} 拍'), step: l('One beat to walk', '歩くのに一拍', '先走一拍'),
  price: l('5 sweets', 'あめ 5つ', '5 颗糖'), use: l('Use', '使う', '枕上'), used: l('In use', '使ってる', '正枕着'), few: l('Not enough sweets yet.', 'あめが、まだたりない。', '糖还不够。'), pillowIs: l('Tap a sleeper, choose a pillow.', '寝ている子をえらんで、まくらをえらぶ。', '点一只，给它挑枕头。'),
  end: l('Home', 'ただいま', '到家了'), after: l('Eight cold nights are open.', '「寒い夜」が、八晩あいた。', '八个冷夜开了。'),
  // Hints, each when it is needed.
  first: l('The dart puts the first one to sleep. Blow!', '矢は、最初に当たった子をねむらせる。さあ、吹いて。', '镖碰到第一只，它就睡。吹吧！'), behind: l('Sleepers lie low. The dart flies over.', '寝ている子は低い。矢は上を通る。', '睡着的趴得低，镖从上面过。'), noise: l('Thud. The neighbours sleep a little less.', 'ぽすっ。となりの眠りが浅くなった。', '“噗”的一声，旁边的少睡两拍。'), number: l('The number is how many beats it still sleeps. All must sleep at once.', '数字は、あと何拍寝ているか。全員いっぺんに寝たら通れる。', '数字是还能睡几拍。要全都同时睡着。'),
  slant: l('You can blow at a slant too. Tap an animal to aim at it.', 'ななめにも吹ける。動物をタップすると、ねらえる。', '也能斜着吹。点一只动物，就瞄准它。'), slantKeys: l('Left and right walk. Q, up and E turn the pipe.', '左右で歩く。Q・上・Eで筒の向き。', '左右走动，Q、上、E 转竹筒。'), slantPad: l('Stick walks. LB, up and RB turn the pipe.', 'スティックで歩く。LB・上・RBで筒の向き。', '摇杆走动，LB、上、RB 转竹筒。'),
  chillIs: l('Cold night. Nobody sleeps long.', '寒い夜。みんな眠りが浅い。', '天冷，谁都睡不长。'), fire: l('Put the fire where it helps the most.', '火ばちは、いちばん役に立つ所へ。', '火盆放哪，暖着谁？'), blocked: l('Somebody awake is in the way.', '手前に、起きてる子がいる。', '前面有醒着的挡着。'), nobody: l('No one awake on this line.', 'この先に、起きてる子はいない。', '这条线上没有醒着的。'), spikes: l('Not from the front. Slant it.', '正面はだめ。ななめから。', '正面不行，斜着来。'), never: l('Too cold to sleep here. It needs the fire.', '寒くて、寝つけない。火のそばじゃないと。', '太冷了，不挨着火睡不着。'), woke: l('It woke and came a step closer.', '起きた。一歩、近づいてきた。', '它醒了，往前跳了一格。'), cake: l('From the first row they come for a biscuit.', 'いちばん前の子が起きると、クッキーを取られる。', '最前一行的醒了，会叼走饼干。'), drowsy: l('Drowsy. One more within four beats.', 'うとうと。四拍のうちに、もう一本。', '犯困了，四拍里再来一镖。'),
} satisfies Record<string, Line>;
export type Word = keyof typeof WORDS;

export const NIGHT_NAMES: Line[] = [l('Mushroom Slope', 'きのこの坂', '蘑菇坡'), l('Raccoon Ground', 'たぬきのなわばり', '狸的地盘'), l('Deer Wood', '鹿の通る林', '鹿过的林子'), l('The Sheepfold', '羊小屋のうら', '羊圈后面'), l('The Thorns', 'いばらのやぶ', '刺丛'), l('The Owl’s Tree', 'ふくろうの木', '猫头鹰的树'), l('Bear Hollow', '熊のくぼ地', '熊睡的洼地'), l('Our Gate', 'うちの前', '家门口')];
export const KIND_NAMES: Record<Kind, Line> = { hare: l('Hare', 'うさぎ', '兔子'), tanuki: l('Raccoon dog', 'たぬき', '狸'), deer: l('Deer', '鹿', '鹿'), owl: l('Owl', 'ふくろう', '猫头鹰'), hog: l('Hedgehog', 'はりねずみ', '刺猬'), sheep: l('Sheep', '羊', '羊'), bear: l('Bear', '熊', '熊') };
export const KIND_TEXT: Record<Kind, Line> = {
  hare: l('No tricks.', 'くせはない。', '没有脾气。'), tanuki: l('Sleeps the shortest. Best left for last.', '眠りが、いちばん短い。あとまわしに。', '睡得最短，留到后面哄。'), deer: l('Needs two darts, close together.', '矢が二本いる。間をあけずに。', '要两镖，挨得近才行。'), owl: l('Hoots when it wakes. Sleepers near by lose two beats.', '起きると鳴く。まわりの眠りが二拍へる。', '醒来会叫，两格里睡着的都少两拍。'),
  hog: l('Spikes in front. Only a slanted dart works.', '正面は針。ななめの矢だけきく。', '正面全是刺，只能斜着吹。'), sheep: l('Its yawn is catching: neighbours sleep two beats longer.', 'あくびがうつる。となりの眠りが二拍のびる。', '哈欠会传染，旁边睡着的多睡两拍。'), bear: l('Two darts. Its snoring wears the neighbours out twice as fast.', '矢は二本。いびきで、となりの数字が倍の速さでへる。', '要两镖。打起呼噜，旁边的数掉得快一倍。'),
};
export const CHARM_WORDS: Record<Charm, { name: Line; text: Line }> = {
  herb: { name: l('Thick herbs', '濃い草', '厚草药'), text: l('Everybody sleeps one beat longer.', 'みんな、一拍ながく寝る。', '每只多睡一拍。') }, soft: { name: l('Soft tips', 'やわらか矢じり', '软镖头'), text: l('A landing dart costs neighbours one beat, not two.', '矢の音でへるのが、二拍から一拍に。', '镖落地，旁边只少一拍。') }, long: { name: l('Long pipe', '長い筒', '长竹筒'), text: l('One dart puts two in a line to sleep.', '一本の矢で、列の二匹がねむる。', '一镖连着哄两只。') }, strong: { name: l('Strong brew', '強い煎じ薬', '浓草药'), text: l('Deer and bear need only one dart.', '鹿も熊も、一本でねむる。', '鹿和熊一镖就睡。') },
  shoes: { name: l('Felt shoes', 'フェルトの靴', '软底鞋'), text: l('Walking up to three columns costs no beat.', '三列まで、歩いても拍がすすまない。', '挪三列以内不花时间。') }, spare: { name: l('Spare darts', '予備の矢', '备用镖'), text: l('Two more darts in every clearing.', 'どの広場でも、矢が二本ふえる。', '每片空地多两镖。') }, song: { name: l('Lullaby', '子守うた', '摇篮曲'), text: l('Once a clearing: all sleepers get two more beats.', '広場ごとに一回、寝ている子が二拍のびる。', '每片空地一次，睡着的都多两拍。') },
};
/** Said at the start of a clearing: Moss (m) and Reed the cricket (r). */
export const TALK: [who: 'm' | 'r', line: Line][] = [
  ['m', l('Two mushrooms, seven animals. Not my best evening.', 'きのこ二つに、動物が七匹。ついてないなあ。', '两朵蘑菇，七只动物，今天真不走运。')], ['r', l('Short sleepers last. My grandmother told me that.', '眠りの短い子はあと。おばあちゃんの教えだよ。', '睡得短的放后头，我奶奶说的。')], ['m', l('Shh. Not you. You were already perfect.', 'しーっ。きみじゃない。きみは寝てていいの。', '嘘。不是说你，你睡得很好。')], ['r', l('A yawning sheep is worth three darts.', 'あくびする羊は、矢三本ぶん。', '一只打哈欠的羊，抵三支镖。')],
  ['r', l('You blow, I count. That was the deal.', 'きみが吹いて、わたしが数える。そういう約束。', '你吹，我数。说好了的。')], ['m', l('If I yawn too, please wake me.', 'わたしがあくびしたら、起こしてね。', '要是我也打哈欠，记得叫醒我。')], ['r', l('Look where the front one jumps when it wakes.', '起きたらどこへ跳ぶか、先に見ておくこと。', '先看好，它醒了会跳到哪一格。')], ['m', l('Good night. Good night. Good night to you too.', 'おやすみ。おやすみ。そっちも、おやすみ。', '晚安。晚安。你也晚安。')],
];
export const SORRY: Record<string, [who: 'm' | 'r', line: Line]> = { tanuki: ['m', l('I should have let the raccoon stay up.', 'たぬきは最後にすればよかった。', '该把狸留到最后的。')], owl: ['r', l('You woke the owl. Everybody heard the owl.', 'ふくろうを起こしたね。みんな聞いてたよ。', '你把猫头鹰弄醒了，全林子都听见了。')], bear: ['r', l('Nobody sleeps long next to that snoring.', 'あのいびきの横じゃ、だれも寝られない。', '挨着那个呼噜，谁也睡不长。')], '': ['r', l('The far ones or the loud ones first. Choose.', '遠い子が先か、うるさい子が先か。どっちかだよ。', '先哄远的，还是先哄吵的，得选一头。')] };
export const ENDING: [who: 'm' | 'r', line: Line][] = [['m', l('Bed. Bed, bed, bed.', 'ふとん。ふとんだ。', '床。是床。')], ['r', l('Moss? You have visitors.', 'コケ？ お客さんだよ。', '阿苔？你有客人。')], ['r', l('Well. This time it’s our turn to tiptoe.', 'さて。こんどは、こっちが忍び足だね。', '这回轮到我们踮脚了。')]];
