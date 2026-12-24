// All words of the game in three languages, each written by itself.
import type { Ctx } from '../../../engine/api/core';
import type { Gift } from './store';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }
/** A text may hold three: for a finger | for mouse and keys | for a gamepad. */
export function pick(ctx: Ctx, text: string): string { const all = text.split('|'); return all[{ touch: 0, keys: 1, pad: 2 }[ctx.input.device]] ?? all[1] ?? all[0]; }
export interface Words {
  title: [string, string]; line: string; start: string; go: string; street: string; help: string; close: string; pause: string; resume: string; restart: string; home: string; leave: string;
  day: (n: number) => string; names: string[]; intro: string[]; bells: string[];
  now: string; tipPull: string; tipHold: string; tipSlow: string; tipBoard: string; tipKnock: string; tipSnow: string; tipDove: string; woke: string; tipWait: string;
  won: string; lost: string; again: string; next: string; panes: string[]; seconds: (n: number) => string; pulls: (n: number, par: number) => string; quarter: (n: number) => string; got: (n: number) => string; win: string[]; lose: string[];
  lights: (n: number) => string; soon: (n: number, what: string) => string; gifts: Record<Gift, [string, string]>; shut: string;
  long: string; longLine: string; served: (n: number) => string; longEnd: string; record: string; bestIs: (n: number) => string;
  free: string; freeLine: string; rec: string; stop: string; over: string; clear: string; masters: string[]; masterLine: string[]; clap: string; clapLine: string;
  beat: string; beatLine: string; beatDone: (ms: number) => string; beatNone: string; endTitle: string; endLine: string; helpLines: string[];
}
const ZH: Words = {
  title: ['一根绳', '五口钟'], line: '一拉，五口都动。谁会响，看你什么时候拉。', start: '上楼', go: '接着敲', street: '钟楼街', help: '怎么玩', close: '知道了', pause: '歇口气', resume: '接着拉', restart: '这天重来', home: '回到首页', leave: '下楼去',
  day: (n) => `第 ${n} 天`, names: ['早市', '放学', '面包出炉', '渡口', '鸽子', '集会', '婚礼', '秋收', '初雪', '送行', '节前', '除夕'],
  intro: ['牌子上画着哪口，就敲响哪口。', '小钟荡得快，大钟荡得慢。', '米粒荡两回，三姐正好一回。一起敲。', '茶碗和老酒坛也是一对，跟着慢的拉。', '鸽子睡在钟上，那口别荡太高。', '三姐和老酒坛合不上拍。先慢的，再快的。', '三口一起响。新人走到门口再敲。', '刚响过的钟还荡着，下一块牌子用得上。', '绳子会结冰，敲成一回要抖一回雪。', '爷爷来了。三秒才荡一回，先叫他。', '四块牌子，挑个顺手的次序。', '四口一起，敲给除夕听。'], bells: ['米粒', '茶碗', '三姐', '老酒坛', '爷爷'],
  now: '拉！', tipPull: '钟往右荡、听见“嗒”的时候，\n点一下|钟往右荡、听见“嗒”的时候，\n按空格或点鼠标|钟往右荡、听见“嗒”的时候，\n按 A', tipHold: '乱了就按住，都会静下来', tipSlow: '先喂慢的那口，它忘得慢', tipBoard: '点牌子，换一块先敲|点牌子或按左右键，换一块先敲|推左摇杆，换一块先敲', tipKnock: '墙上的老师傅在敲拍子，跟着拉', tipSnow: '按住绳子，把雪抖掉', tipDove: '鸽子要落下来了，先按住让钟静一静', woke: '鸽子惊飞了，等它落回来', tipWait: '新人还在路上，先把钟荡起来',
  won: '整条街都听见了', lost: '人散了，钟还在', again: '再拉一回', next: '下一天', panes: ['都敲成了', '敲得快', '拉得少'], seconds: (n) => `用了 ${n} 秒`, pulls: (n, par) => `拉 ${n} 下（要 ${par} 下以内）`, quarter: (n) => `${n} 秒以内`, got: (n) => `敲成 ${n} 块牌子`,
  win: ['我拉的是绳子，响不响是它们商量。', '先叫爷爷，他起得慢。', '这一声，像老师傅。'], lose: ['糟了，米粒又抢话。', '别用力，用耳朵。', '乱拉的时候，它们谁也不听。'],
  lights: (n) => `亮了 ${n} / 36 扇窗`, soon: (n, what) => `再亮 ${n} 扇：${what}`, gifts: { free: ['空钟楼', '没有牌子，随便敲，还能把自己拉的一段叠起来。'], long: ['点钟的一天', '楼下不停来人，走掉三位就天黑。'], masters: ['老师傅的敲法', '空钟楼里，三张画像各教一段。'], all: ['全街的灯', '三十六扇窗全亮了。'] }, shut: '先敲好前一天',
  long: '点钟的一天', longLine: '走掉三位就天黑', served: (n) => `送走 ${n} 位`, longEnd: '天黑了', record: '这是最多的一次', bestIs: (n) => `最多 ${n} 位`,
  free: '空钟楼', freeLine: '随便敲。五口都响过，会有人鼓掌。', rec: '录一段', stop: '录好了', over: '再叠一层', clear: '清掉', masters: ['第一任', '第二任', '第三任'], masterLine: ['别用力，用耳朵。', '跟着慢的走，快的自己会来。', '我那时候有五根绳。'], clap: '五口都响了', clapLine: '“……好，这一声像我。”',
  beat: '跟着钟拍八下', beatLine: '听见一声点一下。戴蓝牙耳机时，拍子会对得更准。', beatDone: (ms) => `声音晚了 ${ms} 毫秒，已经对好`, beatNone: '声音很准，不用改', endTitle: '一年敲完了', endLine: '除夕的钟，整条街都记得。每座房子有三扇窗，没亮的，哪天都可以回去点。',
  helpLines: ['一拉，五口钟一起往右推一下。', '钟正往右荡时拉，荡得更高；往左荡时拉，反而变低。荡到星星就响。', '牌子上的几口，要在五秒之内都响过。', '按住不放，五口都静下来。', '先喂大的：它慢，也忘得慢。'],
};
const JA: Words = {
  title: ['一本の綱と', '五つの鐘'], line: '引けば、五つとも揺れる。だれが鳴るかは、間合いしだい。', start: '鐘楼へ', go: 'つづきを鳴らす', street: '鐘楼通り', help: 'あそびかた', close: 'わかった', pause: 'ひと息', resume: 'つづける', restart: 'この日をやり直す', home: '表紙へ', leave: '下におりる',
  day: (n) => `${n}日目`, names: ['朝市', '下校', 'パンの焼ける時間', '渡し場', '鳩', '寄り合い', '結婚式', '秋の実り', '初雪', '見送り', '祭りの前', '大晦日'],
  intro: ['札に描かれた鐘を、鳴らしてね。', '小さい鐘は速く、大きい鐘はゆっくり揺れる。', 'お米が二回揺れると、三姉さんが一回。いっしょに。', '茶わんと酒つぼも、いい組。遅いほうに合わせて。', '鳩が寝てる鐘は、高く揺らさないで。', '三姉さんと酒つぼは拍が合わない。遅いほうから。', '三つ同時に。ふたりが着いたら鳴らそう。', '鳴ったばかりの鐘は、まだ揺れてる。次に使えるよ。', '綱が凍るから、一組鳴らすたびに雪を落として。', 'おじいちゃんの出番。三秒に一回だから、先に起こす。', '札は四枚。鳴らしやすい順にどうぞ。', '四ついっしょに。今年さいごの鐘。'], bells: ['お米', '茶わん', '三姉さん', '酒つぼ', 'おじいちゃん'],
  now: '引く！', tipPull: '鐘が右へ揺れて「コッ」と鳴ったら、\nタップ|鐘が右へ揺れて「コッ」と鳴ったら、\nスペースかクリック|鐘が右へ揺れて「コッ」と鳴ったら、Aボタン', tipHold: '乱れたら押さえる。みんな静まる', tipSlow: '遅い鐘から先に。忘れるのも遅いから', tipBoard: '札をタップすると、先に鳴らす組を選べる|札をクリックか左右キーで、先に鳴らす組を選べる|左スティックで、先に鳴らす組を選べる', tipKnock: '壁の師匠が拍子をとっている。合わせて引こう', tipSnow: '綱を押さえて、雪を落とす', tipDove: '鳩がとまりたがってる。押さえて静かに', woke: '鳩が飛んだ。戻るまで待とう', tipWait: 'ふたりはまだ道の途中。先に揺らしておこう',
  won: '通りじゅうに届いた', lost: '人は帰った。鐘は残ってる', again: 'もう一度', next: '次の日', panes: ['ぜんぶ鳴った', '早かった', '少ない引きで'], seconds: (n) => `${n}秒`, pulls: (n, par) => `引いた数 ${n}（${par}まで）`, quarter: (n) => `${n}秒まで`, got: (n) => `鳴らした札 ${n}枚`,
  win: ['引くのはぼく。鳴るかどうかは鐘しだい。', '先におじいちゃん。起きるのが遅いから。', '今の音、師匠みたいだった。'], lose: ['あっ、またお米が口をはさんだ。', '力じゃない。耳だ。', 'むやみに引くと、だれも聞いてくれない。'],
  lights: (n) => `灯った窓 ${n} / 36`, soon: (n, what) => `あと${n}つ灯ると「${what}」`, gifts: { free: ['からの鐘楼', '札はなし。好きに鳴らして、自分の引きを重ねられます。'], long: ['鐘たのみの一日', '人が次々に来ます。三人帰ったら日暮れ。'], masters: ['師匠の鳴らし方', 'からの鐘楼で、三人の師匠がひとつずつ教えてくれます。'], all: ['通りじゅうの灯', '三十六の窓が、ぜんぶ灯りました。'] }, shut: '前の日を先に',
  long: '鐘たのみの一日', longLine: '三人帰ったら日暮れ', served: (n) => `${n}人に届いた`, longEnd: '日が暮れた', record: 'いままででいちばん', bestIs: (n) => `最高 ${n}人`,
  free: 'からの鐘楼', freeLine: '好きに鳴らそう。五つそろうと、拍手がもらえる。', rec: '録る', stop: 'ここまで', over: '重ねる', clear: '消す', masters: ['初代', '二代目', '三代目'], masterLine: ['力じゃない。耳だ。', '遅いほうに合わせな。速いのはついてくる。', '私の時代は綱が五本あった。'], clap: '五つとも鳴った', clapLine: '「……うむ、今のは私に似ていた。」',
  beat: '鐘に合わせて八回', beatLine: '音がしたらタップ。無線のイヤホンでも拍が合うようになります。', beatDone: (ms) => `音の遅れ ${ms}ミリ秒。合わせました`, beatNone: '音はぴったり。このままで大丈夫', endTitle: '一年を鳴らしきった', endLine: '大晦日の鐘は、通りのみんなが覚えています。どの家にも窓は三つ。暗い窓は、いつでも灯しに行けます。',
  helpLines: ['一回引くと、五つの鐘がいっしょに右へ押されます。', '右へ揺れているときに引けば高く、左へ揺れているときは低くなります。星まで届くと鳴ります。', '札の鐘は、五秒のうちに全部鳴らします。', '押さえつづけると、みんな静まります。', '大きい鐘から先に。ゆっくりで、忘れるのもゆっくり。'],
};
const EN: Words = {
  title: ['One Rope,', 'Five Bells'], line: 'Every pull moves them all. Your timing decides which one sings.', start: 'Climb up', go: 'Ring on', street: 'Tower Street', help: 'How to play', close: 'Got it', pause: 'Catching breath', resume: 'Keep pulling', restart: 'Start this day over', home: 'Main page', leave: 'Back downstairs',
  day: (n) => `Day ${n}`, names: ['Early market', 'School is out', 'Fresh bread', 'The ferry', 'Doves', 'Town meeting', 'The wedding', 'Harvest', 'First snow', 'Farewell', 'Before the feast', "New Year's Eve"],
  intro: ['Ring the bell that is painted on the board.', 'Small bells swing fast. Big ones take their time.', 'Grain swings twice while Sister swings once. Ring both.', 'Cup and Jug are a pair too. Follow the slow one.', 'A dove sleeps on a bell. Keep that one low.', 'Sister and Jug never agree. Slow one first.', 'Three at once, when the couple reaches the door.', 'A bell that just rang is still swinging. Use it.', 'The rope freezes. Shake off the snow after each call.', 'Here is Grandpa. Three seconds a swing, so wake him first.', 'Four boards. Pick an order that suits you.', 'Four together, for the last night of the year.'], bells: ['Grain', 'Cup', 'Sister', 'Jug', 'Grandpa'],
  now: 'Pull!', tipPull: 'Bell swinging right? Hear its tick,\nthen tap|Bell swinging right? Hear its tick,\nthen press Space or click|Bell swinging right? Hear its tick, then press A', tipHold: 'All mixed up? Hold to hush them', tipSlow: 'Feed the slow bell first. It forgets slowly too', tipBoard: 'Tap a board to ring that one first|Click a board or use left and right to choose|Left stick chooses a board', tipKnock: 'The old master is knocking the beat. Pull along', tipSnow: 'Hold the rope to shake off the snow', tipDove: 'The dove wants to land. Hold until the bell is calm', woke: 'The dove is up. Wait until it lands', tipWait: 'The couple is on the way. Get the bells swinging',
  won: 'The whole street heard it', lost: "They went home. The bells didn't", again: 'One more pull', next: 'Next day', panes: ['All rung', 'Quick', 'Few pulls'], seconds: (n) => `${n} seconds`, pulls: (n, par) => `${n} pulls (${par} or fewer)`, quarter: (n) => `within ${n} s`, got: (n) => (n === 1 ? '1 board rung' : `${n} boards rung`),
  win: ['I pull. They decide.', "Wake Grandpa first. He's slow.", 'That one sounded like the old master.'], lose: ["Oh no, Grain's talking over everyone.", 'Not arms. Ears.', 'Pull at random and none of them listens.'],
  lights: (n) => `${n} of 36 windows lit`, soon: (n, what) => `${n} more: ${what}`, gifts: { free: ['The empty tower', 'No boards. Ring as you like and layer your own pulls.'], long: ['A day of requests', 'People keep coming. Lose three and night falls.'], masters: ["The masters' ways", 'In the empty tower each portrait teaches you one.'], all: ['Every light on', 'All thirty-six windows are lit.'] }, shut: 'Ring the day before first',
  long: 'A day of requests', longLine: 'Lose three and night falls', served: (n) => `${n} served`, longEnd: 'Night has come', record: 'Your most so far', bestIs: (n) => `Best: ${n}`,
  free: 'The empty tower', freeLine: 'Ring as you like. Get all five and someone claps.', rec: 'Record', stop: 'Done', over: 'Add a layer', clear: 'Clear', masters: ['The first', 'The second', 'The third'], masterLine: ['Not arms. Ears.', 'Follow the slow one. The fast one comes along.', 'In my day we had five ropes.'], clap: 'All five rang', clapLine: '"...Yes. That one sounded like me."',
  beat: 'Tap along eight times', beatLine: 'Tap when you hear the tick. This helps with wireless headphones.', beatDone: (ms) => `Sound was ${ms} ms late. Fixed`, beatNone: 'Your sound is on time. Nothing to fix', endTitle: 'A whole year of bells', endLine: 'The street will remember that last night. Every house has three windows, and you can come back for the dark ones any day.',
  helpLines: ['One pull pushes all five bells to the right.', 'Pull while a bell swings right and it climbs. Pull while it swings left and it sinks. At the star it rings.', 'The bells on a board must all ring within five seconds.', 'Keep holding and all of them go quiet.', 'Start with the big one. It is slow, and slow to forget.'],
};
export const TEXT: Record<Lang, Words> = { zh: ZH, ja: JA, en: EN };
