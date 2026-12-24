// What changes from night to night: how each guest leaves, what is said about the night, what the echo learns, and the
// small things that happen in between. The words of the rules are in words.ts.
import type { Ctx } from '../../../engine/api/core';
import type { Lines } from './rules';
import type { Kept } from './state';
import { SOUND, say, type Lang, type Line } from './words';

/** The last thing the guests of each night say. It answers what the first of them said on arriving. */
export const LEAVE: Line[] = [
  ['Measured it this time. Nineteen hundred steps and one song.', '今度は測った。千九百歩と、歌ひとつ。', '这回量了：一千九百步，外加一首歌。'],
  ['Yo! … There. They all came.', '「よー！」……ほら、みんな来た。', '“哟！”……你看，全来了。'],
  ['It has stopped raining. Of course it has.', 'やんだ。ほら、そういうものさ。', '雨停了。我就知道。'],
  ['I shall draw this valley in. In ink.', '谷を、描きたしておこう。消えないペンで。', '我把山谷画上去，用擦不掉的笔。'],
  ['If he comes tomorrow, tell him I did not cry.', '明日あいつが来たら、泣いてなかったって言っといて。', '明天他要是来了，就说我没哭。'],
  ['He cried, didn\'t he? I knew it.', '兄ちゃん、泣いてたでしょ。やっぱり。', '他哭了，对吧？我就知道。'],
  ['Now she tells me it was left at the willow.', '「柳を左」だって。この子、今ごろ言うの。', '它这才肯说：柳树那儿往左。'],
  ['Delivered. Sign here, please. A shout will do.', '配達ずみ。サインは、ひと声でけっこうです。', '送到了。签收嘛，喊一声就行。'],
  ['That was the difficult part. It sang it better than I do.', 'いまのが、むずかしいところ。わたしより上手だ。', '最难的就是那段，它唱得比我好。'],
  ['Four hundred and eight, counting the one you sit on.', 'きみがすわってるのも入れて、四百八つ。', '算上你坐的这块，四百零八。'],
  ['Walk softly. They sleep with the door open.', 'そっと歩いて。蜂は、戸をあけて寝てるから。', '脚步轻点儿，蜜蜂睡觉不关门。'],
  ['“You may move now.” “I have been moving for an hour.”', '「もう動いていいよ」「とっくに動いてます」', '“可以动了。”“我早就动了。”'],
  ['“Teacher, north is behind you.” “… Class dismissed.”', '「先生、北はうしろです」「……今日はここまで」', '“老师，北在您后面。”“……下课。”'],
  ['When we get there, I shall knock first.', '着いたら、まずノックするよ。', '到了家，我先敲敲门。'],
  ['Keep that lamp lit. If it breaks, I mend it for nothing.', 'その灯、消すなよ。こわれたら、ただで直す。', '灯别灭。坏了，我白给你修。'],
  ['“Together, then?” “Together.”', '「じゃあ、いっしょに」「いっしょに」', '“那就一起走？”“一起走。”'],
  ['Honk. (It sounds like thank you.)', 'があ。（お礼らしい。）', '嘎。（听着像谢谢。）'],
  ['All aboard. Never mind what time it is.', '発車します。何時かは、さておき。', '开车啦。几点就先不管了。'],
  ['I remember now. The side with the light on.', '思い出した。灯のついてるほうだ。', '想起来了，亮着灯的那一头。'],
  ['One more for you, she says. That makes forty-one.', '「もうひとつ、どうぞ」って。四十一こめ。', '她说，再给你一个。第四十一个了。'],
  ['Mmf! (It seems to have stopped hurting.)', 'むぐ！（痛くなくなったらしい。）', '唔！（好像不疼了。）'],
  ['They will start late, so they will dance late. Good.', '始まりがおそいぶん、夜ふけまで踊れる。', '开席晚了，舞就能跳到半夜。正好。'],
  ['Wind from the west, four. And one song.', '西の風、四。それと、歌ひとつ。', '西风四级，另有歌一首。'],
  ['Nine hundred and one.', 'これで、九百一。', '这下是九百零一首了。'],
  ['… (Three taps. “That is thank you,” says the brother.)', '……（とん、とん、とん。「ありがとう、だって」と弟。）', '……（咚咚咚。弟弟说：“这是谢谢。”）'],
  ['Next time at sea, I shall miss the answer.', 'つぎに海へ出たら、返事がないのが、さびしいだろうな。', '再出海，喊了没人应，我该不习惯了。'],
  ['The other coat! He was wearing it the whole time.', 'もう一枚の上着！　この人が、ずっと着てた。', '另一件外套！一直穿在他身上。'],
  ['He has made up his mind. He is my dog now.', 'きめたらしい。今日から、うちの犬だ。', '它想好了。从今天起，是我的狗。'],
  ['“Are the lights down there stars, too?” “Yes.”', '「下に見えるのも、星？」「ああ、星だ」', '“下面那些也是星星吗？”“是。”'],
  ['“There you are.” “Somebody answered me.”', '「いた」「だれかが、返事してくれたの」', '“找到你了。”“刚才有谁应了我。”'],
];

/** The nights (from 0) on which the echo is a size larger than the evening before. */
export const GROW = [3, 6, 10, 14, 18, 23];
const SIZE = [0.78, 0.82, 0.86, 0.9, 0.93, 0.96, 1];
export const stage = (at: number): number => GROW.filter((g) => at >= g).length;
export const sizeAt = (at: number): number => SIZE[stage(at)];
export type Move = 'nod' | 'hop' | 'wag' | 'bow' | 'twirl' | 'dance' | 'tap' | 'hum';
/** New small moves: at the end of which night (from 0), and what is said about it. None falls on a night of GROW. */
export const LEARN: [no: number, move: Move, line: Line][] = [
  [1, 'nod', ['It has learned to nod.', 'うなずくのを、おぼえた。', '它学会点头了。']],
  [4, 'hop', ['It has learned to hop.', 'とびはねるのを、おぼえた。', '它学会蹦了。']],
  [8, 'wag', ['It has a tail now, and it wags.', 'しっぽが生えた。ふっている。', '它长出尾巴了，还会摇。']],
  [12, 'bow', ['It has learned to bow to its guests.', 'お客に、おじぎをするようになった。', '它学会鞠躬送客了。']],
  [16, 'twirl', ['It turned right around, all by itself.', 'くるっと、ひとりでまわった。', '它自己转了一个圈。']],
  [20, 'dance', ['It dances when somebody finds the way.', 'だれかが帰れると、おどるようになった。', '送走了人，它就跳一段。']],
  [24, 'tap', ['It taps three times. It has understood.', 'とん、とん、とん。ちゃんと、わかっている。', '它也敲三下。它听懂了。']],
  [27, 'hum', ['They are gone, and it hums the song once more.', 'みんな帰ったあと、もう一度くちずさんでいる。', '人走了，它自己又哼了一遍。']],
];
export const moves = (at: number): Move[] => LEARN.filter((l) => at > l[0]).map((l) => l[1]);
/** The first night on which it has a tail. */
export const TAIL = 8;
const BIGGER: Line[] = [
  ['It is a little bigger than yesterday.', 'きのうより、すこし大きい。', '它比昨天大了一圈。'],
  ['There is a tuft of fur on its head now.', '頭に、ふさ毛が生えてきた。', '它头上长出一撮毛。'],
  ['You have to look up at it a little.', 'すこし、見上げるくらいになった。', '看它要稍微抬头了。'],
  ['It takes up more of the rock again.', 'また大きくなって、岩がせまい。', '它又大了，石头快坐不下了。'],
  ['Its shadow reaches as far as the lamp.', '影が、灯のところまでとどく。', '它的影子够得着灯了。'],
  ['Fully grown, you think. It thinks so, too.', 'もう、おとなかな。本人も、そう思っている。', '它长成了吧。它自己也这么觉得。'],
];

/** What happened tonight. */
export interface Facts {
  used: number; stars: number; fails: number; undone: number; slept: boolean; wind: boolean; fog: boolean; ways: string[];
  /** The last place it went wrong: from, and where it should have gone. */
  turn: [number, number] | null;
  /** A line of yesterday that a song of tonight needed. */
  old: [number, number] | null;
  lines: Lines; lamps: number; songs: number; notes: number;
}
type Say = [id: string, when: (f: Facts) => boolean, lines: Line[], fill?: (f: Facts, sound: (i: number) => string) => (string | number)[]];
const thick = (w: Lines): number => w.indexOf(Math.max(...w));
/** From the rarest to the most ordinary. */
const TOLD: Say[] = [
  ['wind', (f) => f.wind, [['The wind knew it. Now the echo does, too.', '風が知っていた。もう、こだまも知っている。', '山风先会的，现在它也会了。'], ['Thank the wind for that one.', 'この歌は、風のおかげ。', '这一首，得谢谢山风。']]],
  ['far', (f) => f.ways.includes('far'), [['Two slopes sang tonight.', '今夜は、ふたつの山がうたった。', '今晚是两边山坡一起唱的。'], ['The far slope took one song. Fair enough.', '一曲は、向かいの山がひきうけた。', '对面山坡分走了一首。']]],
  ['slept', (f) => f.slept, [['It forgot everything, and then it knew.', 'ぜんぶ忘れて、また覚えた。', '全忘了，又全学会了。'], ['First a good sleep, then a good song.', 'ひと眠りしたら、うたえた。', '睡了一觉，反倒会了。']]],
  ['many', (f) => f.fails > 3, [['Wrong {0} times. The last one counts.', '{0}回まちがえた。さいごの一回で、じゅうぶん。', '唱错 {0} 次，算数的是最后一次。'], ['It never once got tired of trying.', '何度でも、いやがらずにうたった。', '错了那么多回，它一次也没嫌烦。']], (f) => [f.fails]],
  ['clap', (f) => f.ways.includes('clap'), [['One clap, and the wrong way was gone.', '手をひとつ。まちがいの道が消えた。', '拍一下手，岔路就没了。'], ['It is still looking at your hands.', 'まだ、きみの手を見ている。', '它还在看你的手。']]],
  ['both', (f) => f.ways.includes('both'), [['There and back: it knows both ways.', '行きの道も、帰りの道も、覚えた。', '去的路，回的路，它都认得。'], ['It would sing that backwards, too.', '逆さからでも、うたえそう。', '倒过来唱，它也会。']]],
  ['pebble', (f) => f.ways.includes('pebble'), [['The pebble held, and so did the song.', '小石がきいた。歌も、くずれない。', '小石子压住了，歌也稳住了。'], ['The pebble is still warm.', '小石が、まだあたたかい。', '小石子还是热的。']]],
  ['twice', (f) => f.ways.includes('twice'), [['Said twice, and well remembered.', '二度言ったら、しっかり覚えた。', '说了两遍，它记牢了。'], ['You sounded like two people.', 'きみがふたり、いるみたいだった。', '听着像有两个你。']]],
  ['whisper', (f) => f.ways.includes('whisper'), [['It hears whispers, too.', 'ないしょ声も、ちゃんと聞いている。', '悄悄话，它也听得见。'], ['A secret between you and the echo.', 'きみとこだまの、ないしょ話。', '这是你和它的悄悄话。']]],
  ['fog', (f) => f.fog, [['Nobody saw a thing. It worked anyway.', 'なにも見えないのに、うたえた。', '什么都没看见，它照样唱对了。'], ['Fog stops eyes, not voices.', '霧でも、声はとどく。', '雾再大，声音也走得到。'], ['Slowly the fog lifts.', '霧が、すこしずつ晴れていく。', '雾慢慢散了。']]],
  ['turn', (f) => !!f.turn, [['After “{0}” comes “{1}”. It has it now.', '「{0}」のつぎは「{1}」。もう、まちがえない。', '“{0}”后面是“{1}”，它记住了。'], ['It got lost at “{0}”. Not any more.', '「{0}」で、まよっていた。もう、だいじょうぶ。', '刚才一到“{0}”就迷路，现在不会了。'], ['“{0}”, then “{1}”. It keeps saying it.', '「{0}」「{1}」……まだ、くりかえしている。', '“{0}”、“{1}”……它还在嘴里念。']], (f, s) => [s(f.turn![0]), s(f.turn![1])]],
  ['undone', (f) => f.undone > 2, [['{0} steps back, then straight home.', '{0}回もどって、あとは、まっすぐ。', '退了 {0} 步，然后一口气到家。'], ['The valley does not count steps back.', 'もどした回数は、谷もかぞえない。', '退过几步，山谷不计较。']], (f) => [f.undone]],
  ['one', (f) => f.used === 1, [['One breath was enough.', 'ひと息で、たりた。', '一口气就够了。'], ['One shout. That was all it took.', 'ひと声だけ。それで、できた。', '只喊了一句，就成了。']]],
  ['old', (f) => !!f.old, [['“{0}” to “{1}”: that was left from last night.', '「{0}」から「{1}」は、きのうの残り。', '“{0}”到“{1}”，还是昨晚留下的。'], ['Yesterday lent a hand.', 'きのうのくせが、すこし手伝った。', '昨天的习惯，今天帮上了忙。'], ['It had not forgotten “{0}”, “{1}”.', '「{0}」「{1}」を、忘れていなかった。', '“{0}”、“{1}”，它一直没忘。']], (f, s) => [s(f.old![0]), s(f.old![1])]],
  ['first', (f) => !f.fails, [['Right the first time it opened its mouth.', '口をひらいたら、もう合っていた。', '一开口就唱对了。'], ['It looks as if it had always known.', 'むかしから知ってたような顔。', '看它那神气，像早就会似的。'], ['The lamp had hardly caught, and it was done.', '灯がともるより先に、うたいおえた。', '灯还没亮稳，它就唱完了。']]],
  ['full', (f) => f.stars === 3, [['Nobody needs fewer shouts.', 'これより少ない声は、ない。', '再少也没有了。'], ['Not one shout too many.', 'むだな声が、ひとつもない。', '一句都没多喊。'], ['The valley counted, and nodded.', '谷がかぞえて、うなずいた。', '山谷数了数，点点头。']]],
  ['two', (f) => f.songs > 1, [['Two songs out of one small mouth.', '小さな口ひとつで、二曲。', '一张小嘴，唱了两首。'], ['Each of them went home with their own song.', 'ふたりとも、自分の歌を聞いて帰った。', '两位都是听着自己的歌走的。'], ['The songs did not get in each other\'s way.', '二曲は、けんかしなかった。', '两首歌没有打架。']]],
  ['notes', () => true, [['{0} sounds, and each in its place.', '{0}この音が、ぜんぶそろった。', '{0} 个音，一个没错。'], ['It sang all {0} sounds without breathing in.', '{0}この音を、ひと息でうたった。', '{0} 个音，它一口气唱完。']], (f) => [f.notes]],
  ['lamps', (f) => f.lamps > 1, [['{0} lamps in the valley now.', '谷の灯は、これで{0}こ。', '山谷里有 {0} 盏灯了。'], ['From above it must look like {0} stars.', '上から見たら、{0}この星。', '从天上看，这儿有 {0} 颗星。'], ['Somebody will see one of the {0} lamps.', '{0}この灯の、どれかはきっと見つかる。', '灯有 {0} 盏，总有一盏会被看见。']], (f) => [f.lamps]],
  ['line', () => true, [['Its thickest line now: “{0}” to “{1}”.', 'いちばん太い線は「{0}」から「{1}」。', '它身上最粗的线：“{0}”到“{1}”。'], ['It mumbles “{0}”, “{1}”, and yawns.', '「{0}」「{1}」とつぶやいて、あくび。', '它嘟囔着“{0}”、“{1}”，打了个哈欠。']], (f, s) => { const i = thick(f.lines); return [s(Math.floor(i / 6)), s(i % 6)]; }],
];

/** Two different things to say about the night, and the move to go with them. Remembers in `k` what was said lately. */
export function about(ctx: Ctx, k: Kept, no: number, fresh: boolean, f: Facts, lang: Lang): { head: string; more: string; move: Move | null } {
  const sound = (i: number): string => say(SOUND[i], lang), list = TOLD.filter((t) => t[1](f));
  const age = (t: Say): number => k.recent.indexOf(t[0]), order = [...list].sort((a, b) => age(a) - age(b)); // Never said comes first, then what was said longest ago.
  const tell = (t: Say): string => {
    const n = k.said[t[0]] ?? 0; k.said[t[0]] = n + 1; k.recent = [...k.recent.filter((r) => r !== t[0]), t[0]].slice(-9);
    return say(t[2][n % t[2].length], lang, ...(t[3]?.(f, sound) ?? []));
  };
  const lesson = fresh ? LEARN.find((l) => l[0] === no) : undefined, up = fresh ? GROW.indexOf(no) : -1;
  const known = moves(Math.max(k.at, no)).filter((m) => m !== k.move), move = lesson ? lesson[1] : known.length ? ctx.random.pick(known) : null;
  k.move = move ?? ''; const first = tell(order[0]);
  if (lesson || up >= 0) return { head: say(lesson ? lesson[2] : BIGGER[up], lang), more: first, move };
  return { head: first, more: order[1] ? tell(order[1]) : '', move };
}

/** Small things that happen after some nights (from 0), three sentences each, and what stays in the valley afterwards. */
export const VISITS: Record<number, { keep: string; lines: Line[] }> = {
  2: { keep: 'umbrella', lines: [
    ['Rain. The umbrella seller has left one behind.', '雨。かさ売りが、一本わすれていった。', '下雨了。卖伞人落下了一把伞。'],
    ['It is far too small for the echo. The echo does not mind.', 'こだまには、小さすぎる。でも、気にしていない。', '伞太小，遮不住它。它不在乎。'],
    ['It listens to the drops and gives back every single one.', '雨つぶの音を、ひとつずつ返している。', '雨滴响一声，它就学一声。']] },
  5: { keep: '', lines: [
    ['The twins are back. They both shouted at once.', '双子がもどってきた。ふたりで、いっぺんに呼んだ。', '双胞胎又来了，两个人同时喊了一声。'],
    ['The echo does not know which one to answer.', 'どっちに返事をしたらいいのか、こだまは困っている。', '它不知道该先应哪一个。'],
    ['So it laughs. Nobody taught it that.', 'それで、笑った。だれも教えていないのに。', '它就笑了。这个可没人教过。']] },
  7: { keep: 'letter', lines: [
    ['A letter, to “where the voice comes back”.', '手紙がきた。「声が返ってくるところ」あて。', '来了一封信，写给“喊了会应的地方”。'],
    ['“Home safe. The table is straight. The carpenter.”', '「ぶじ着いた。机も、まっすぐできた。大工より」', '“平安到家，桌子也做正了。木匠。”'],
    ['You read it aloud. The echo repeats the last word all evening.', '読んであげたら、さいごの言葉を、ひと晩じゅう言っていた。', '你念给它听，它把最后两个字念了一晚上。']] },
  10: { keep: 'honey', lines: [
    ['A jar of honey on the rock. No note.', '岩の上に、はちみつがひとびん。手紙はない。', '石头上放着一罐蜜，没留条子。'],
    ['One bee came with it, and fell asleep on an ear.', '蜂が一ぴきついてきて、耳のうえで寝てしまった。', '跟来一只蜜蜂，趴在它耳朵上睡着了。'],
    ['That night the echo sang very, very softly.', 'その夜、こだまは、ずっと小さな声でうたった。', '那一晚，它唱得特别小声。']] },
  13: { keep: 'door', lines: [
    ['There was one door too many. It stands here now.', '戸が一枚あまった。いまは、ここに立っている。', '多出来一扇门，现在立在这儿。'],
    ['The echo knocks. Knock, knock.', 'こだまが、たたく。とん、とん。', '它去敲门。咚，咚。'],
    ['“Who is it?” it asks itself, and is delighted.', '「どなた？」と自分できいて、よろこんでいる。', '然后自己问：“谁呀？”高兴得不得了。']] },
  16: { keep: 'feather', lines: [
    ['The goose is here again, without her owner.', 'あのがちょうが、また来た。飼い主は、いない。', '那只鹅又来了，主人没跟着。'],
    ['Honk, says the goose. Honk, says the echo. For an hour.', '「があ」「があ」。一時間、それだけ。', '鹅说“嘎”，它也说“嘎”。说了一个钟头。'],
    ['She left a feather. That is how geese thank you.', '羽を一本、おいていった。がちょうのお礼は、これ。', '鹅走的时候留下一根羽毛，算是谢礼。']] },
  19: { keep: 'persimmon', lines: [
    ['The forty-first persimmon.', '四十一こめの柿。', '第四十一个柿子。'],
    ['The echo does not eat. It only likes how round it is.', 'こだまは食べない。まるいのが、気にいっただけ。', '它不吃东西，只是喜欢它那么圆。'],
    ['It rolled it to and fro until the moon was gone.', '月がしずむまで、ころがして遊んだ。', '它滚来滚去，玩到月亮落山。']] },
  21: { keep: 'flower', lines: [
    ['Music from behind the mountain. That must be the wedding.', '山のむこうから音楽。あの結婚式だ。', '山那边有音乐，准是那场婚礼。'],
    ['Somebody threw the flowers very, very far.', 'だれかが、花をずいぶん遠くまで投げた。', '有人把花扔得特别远。'],
    ['One landed by its ear. It does not dare to move.', 'ひとつが、耳のところにとまった。じっとしている。', '有一朵落在它耳边，它一动也不敢动。']] },
  23: { keep: '', lines: [
    ['It is asleep. And it is singing.', '寝ている。寝ながら、うたっている。', '它睡着了，睡着了还在唱。'],
    ['Not one of yours. You do not know this song.', 'きみが教えた歌じゃない。知らない歌だ。', '不是你教的。这首歌你没听过。'],
    ['In the morning it cannot remember.', '朝になったら、本人は覚えていない。', '早上再问，它自己不记得了。']] },
  25: { keep: 'bell', lines: [
    ['From the captain, a ship\'s bell: “Somebody should answer you, too.”', '船長から、船の鐘。「きみにも、返事をする相手がいる」', '船长送来一口船钟：“也该有谁应应你。”'],
    ['The echo shouts. The bell hums.', 'こだまが呼ぶ。鐘が、うなる。', '它喊一声，钟就嗡一声。'],
    ['It tried eleven times, and got eleven answers.', '十一回ためして、十一回とも返事があった。', '它试了十一次，次次都有回音。']] },
  28: { keep: '', lines: [
    ['Not yet morning. It is watching the path.', '夜明け前。道のほうを見ている。', '天还没亮，它望着那条路。'],
    ['It opens its mouth. Nothing comes out.', '口をひらく。なにも出てこない。', '它张开嘴，什么也没喊出来。'],
    ['It has never been the one to shout first.', 'じぶんから呼んだことは、まだ一度もない。', '它从来没有先喊过。']] },
};
/** What the visits have left in the valley so far. */
export const kept = (at: number): string[] => Object.entries(VISITS).filter(([no, v]) => at > Number(no) && v.keep).map(([, v]) => v.keep);
