// Every word of the game in Japanese, English and Chinese.

import type { SolidKind } from './bump';
import type { End, PlaneId } from './flight';
import type { Sky } from './missions';
import type { FieldId } from './world';

export interface Words { ja: string; en: string; zh: string }
const w = (ja: string, en: string, zh: string): Words => ({ ja, en, zh });

export const TEXT = {
  title: w('しおかぜ飛行クラブ', 'Saltwind Flyers', '海风飞行社'),
  sub: w('小さな飛行機で、島から島へ。', 'Small aeroplanes, from island to island.', '开着小飞机，从一座岛飞到另一座岛。'),
  jobs: w('クラブの仕事', 'Club jobs', '飞行任务'),
  free: w('自由に飛ぶ', 'Free flight', '自由飞行'),
  help: w('操縦のしかた', 'How to fly', '怎么飞'),
  back: w('もどる', 'Back', '返回'),
  go: w('出発', 'Take off', '出发'),
  next: w('つぎの仕事', 'Next job', '下一个任务'),
  again: w('もういちど', 'Once more', '再飞一次'),
  list: w('仕事の一覧', 'All jobs', '任务列表'),
  retry: w('ここから続ける', 'Go on from here', '从这里继续'),
  resume: w('つづける', 'Carry on', '继续'),
  restart: w('はじめから', 'Start over', '重新开始'),
  leave: w('やめる', 'Leave', '离开'),
  pause: w('ひとやすみ', 'Paused', '休息一下'),
  easy: w('やさしい操縦', 'Easy handling', '轻松操纵'),
  real: w('ほんものの操縦', 'Real handling', '真实操纵'),
  easyNote: w('手をはなすと水平にもどり、高さをたもつ。', 'Let go and the wings level and the height is kept.', '松开手，飞机会自己放平，保持高度。'),
  realNote: w('助けなし。失速に気をつけて。', 'No help. Mind the stall.', '没有辅助，要小心失速。'),
  upClimb: w('↑ で上昇', '↑ climbs', '↑ 爬升'),
  upDive: w('↑ で下降', '↑ dives', '↑ 下降'),
  onGround: w('滑走路から', 'On the runway', '从跑道起飞'),
  inAir: w('空から', 'In the air', '从空中开始'),
  par: w('目標', 'Goal', '目标'),
  best: w('最高', 'Best', '最好'),
  locked: w('前の仕事をおえると開く', 'Finish the jobs before', '先完成前面的任务'),
  balloons: w('金の風船', 'Gold balloons', '金气球'),
  seconds: w('秒', ' s', '秒'),
  doneStar: w('仕事をはたした', 'Job done', '完成任务'),
  quickStar: w('時間内に', 'In time', '在时间内'),
  carefulStar: w('ていねいに', 'With care', '飞得细心'),
  points: w('点', ' points', '分'),
  ring: w('輪', 'Ring', '圆环'),
  over: w('ゲームオーバー', 'Game over', '游戏结束'),
  toJobs: w('仕事の一覧へ', 'Back to the jobs', '回到任务'),
  stall: w('失速！ {down} で機首を下げて', 'Stall! Press {down}', '失速！按 {down} 低头'),
  far: w('ここから先は海だけ。もどろう。', 'Only sea from here on. Turn back.', '前面只有大海了，往回飞吧。'),
  good: w('届いた！', 'Delivered!', '送到了！'),
  missed: w('はずれた。もういちど。', 'Missed. Try again.', '没落准，再来一次。'),
} satisfies Record<string, Words>;

/** Words on the round touch buttons. */
export const BUTTONS: Record<string, Words> = {
  gasUp: w('▲', '▲', '▲'), gasDown: w('▼', '▼', '▼'), flaps: w('翼', 'Flap', '襟翼'), view: w('視点', 'View', '视角'), drop: w('投下', 'Drop', '投放'),
};

export const TOUCH: [number, Words][] = [
  [0.8, w('羽のような着陸', 'Light as a feather', '像羽毛一样轻')], [1.8, w('いい着陸', 'A good landing', '落得很稳')], [3, w('すこし強かった', 'A little firm', '有点重')], [99, w('ドスン！', 'Thump!', '咚的一声！')],
];
export const ENDS: Record<Exclude<End, null | 'crash'>, Words> = {
  sea: w('海におりてしまった。ボートがむかえに来る。', 'Down in the sea. The boat is on its way.', '落到海里了，小船来接你。'),
  hard: w('着陸が強すぎた。', 'That landing was too hard.', '落地太重了。'),
};
/** What the aeroplane crashed into. */
export const CRASHES: Record<SolidKind | 'land' | 'sea', Words> = {
  house: w('建物にぶつかった。', 'You flew into a building.', '撞上了建筑物。'),
  tower: w('管制塔にぶつかった。', 'You flew into the control tower.', '撞上了塔台。'),
  lighthouse: w('灯台にぶつかった。', 'You flew into the lighthouse.', '撞上了灯塔。'),
  mill: w('風車にぶつかった。', 'You flew into the windmill.', '撞上了风车。'),
  tree: w('木にぶつかった。', 'You flew into a tree.', '撞上了树。'),
  rock: w('岩にぶつかった。', 'You flew into a rock.', '撞上了岩石。'),
  needle: w('岩の柱にぶつかった。', 'You flew into a rock needle.', '撞上了石柱。'),
  land: w('地面にぶつかった。', 'You flew into the ground.', '撞上了地面。'),
  sea: w('海にぶつかった。', 'You flew into the sea.', '撞进了海里。'),
};

export const PLANE: Record<PlaneId, { name: Words; note: Words }> = {
  clover: { name: w('クローバー', 'Clover', '三叶草'), note: w('練習機。ゆっくりで、すなお。', 'The trainer. Slow and honest.', '教练机。慢，听话。') },
  walnut: { name: w('ウォルナット', 'Walnut', '胡桃'), note: w('双発の貨物機。重くて安定。', 'The freighter. Heavy and steady.', '双发货机。又重又稳。') },
  pepper: { name: w('ペッパー', 'Pepper', '辣椒'), note: w('はやくて身軽。着陸もはやい。', 'Quick and nimble. It lands fast too.', '又快又灵，落地也快。') },
};

export const PLACE: Record<FieldId, Words> = {
  anchor: w('いかり島', 'Anchor Isle', '锚岛'), sands: w('すなはま島', 'Long Sands', '长滩岛'), meadow: w('そらの牧場', 'High Meadow', '天空牧场'),
  combs: w('くしの谷', 'The Combs', '梳子谷'), lantern: w('とうだい岬', 'The Lantern', '灯塔岬'), cinder: w('けむり山', 'Cinder Peak', '烟山'),
};

export const SKY: Record<Sky, Words> = {
  noon: w('晴れ', 'Fair', '晴天'), morning: w('朝', 'Morning', '清晨'), evening: w('夕方', 'Evening', '傍晚'), dusk: w('日暮れ', 'Dusk', '黄昏'), night: w('夜', 'Night', '夜晚'), rain: w('雨', 'Rain', '下雨'), storm: w('あらし', 'Storm', '暴风雨'),
};

export const JOBS: Record<string, { name: Words; note: Words }> = {
  first: { name: w('はじめての空', 'First sky', '第一次上天'), note: w('離陸して、四つの輪をくぐる。着陸はまだいい。', 'Take off and fly through four rings. Landing comes later.', '起飞，穿过四个圆环。先不用降落。') },
  light: { name: w('灯台ひとまわり', 'Round the light', '绕灯塔一圈'), note: w('灯台をまわって、いかり島へもどって着陸。', 'Round the lighthouse and land at home again.', '绕过灯塔，再回锚岛降落。') },
  soft: { name: w('やさしく着陸', 'Soft landing', '轻轻落地'), note: w('滑走路は目の前。ゆっくり、まっすぐ、やさしく。', 'The runway lies ahead. Slow, straight and gentle.', '跑道就在前面。慢一点、直一点、轻一点。') },
  mail: { name: w('島への手紙', 'Island mail', '送信到海岛'), note: w('郵便袋をのせて、すなはま島へ。', 'Take the mail bag to Long Sands.', '带上邮包，飞到长滩岛。') },
  meadow: { name: w('空からの贈りもの', 'From above', '从天而降'), note: w('牧場に荷物を落とし、高原におりる。', 'Let a parcel fall at the farm, then land on the plateau.', '把包裹投到牧场，再降落在高原上。') },
  needles: { name: w('針の岩', 'The needles', '针岩'), note: w('高い岩のあいだの輪を、はやい機で。', 'Rings between tall rocks, with the quick one.', '开快飞机，穿过高高岩石之间的圆环。') },
  combs: { name: w('くしの谷', 'The combs', '梳子谷'), note: w('二つの尾根のあいだの、短い草の滑走路へ。', 'A short grass strip between two ridges.', '降落在两道山脊之间的短草地跑道。') },
  cargo: { name: w('重い荷物', 'Heavy load', '重货'), note: w('双発機で、海辺から高い牧場まで。', 'With the freighter from the shore up to the plateau.', '开双发货机，从海边一直飞上高原。') },
  quiet: { name: w('しずかな空', 'Quiet air', '安静的天空'), note: w('エンジンが止まった。滑空して帰ろう。', 'The engine has stopped. Glide home.', '发动机停了，滑翔回家。') },
  rain: { name: w('雨と横風', 'Crosswind', '雨和侧风'), note: w('横からの風の中で着陸する。', 'Land in the rain while the wind blows from the side.', '下着雨，在侧风里降落。') },
  night: { name: w('夜の灯り', 'Night lights', '夜里的灯光'), note: w('滑走路の灯りだけをたよりに。', 'Only the lights of the runway show the way.', '只靠跑道的灯光降落。') },
  storm: { name: w('嵐がくる前に', 'Before the storm', '赶在暴风雨前'), note: w('けむり山へ薬を届け、嵐の前に帰る。', 'Take medicine to Cinder Peak and be back before the storm.', '把药送到烟山，赶在暴风雨前回来。') },
};

/**
 * The words with the names of what the player has in the hands: {up} and {down} for climbing and diving, and the keys
 * for power, flaps and parcel. `flip`: pull back to climb.
 */
export function keyed(text: Words, lang: keyof Words, flip: boolean, device: 'keys' | 'touch' | 'pad' = 'keys'): string {
  let t = text[lang];
  const put = (from: string | RegExp, to: string): void => { t = t.replace(from, to); };
  if (device === 'keys') { put('{up}', flip ? '↓' : '↑'); put('{down}', flip ? '↑' : '↓'); put(/([WS])／[▲▼]/g, '$1'); put(/([WS]) or [▲▼]/g, '$1'); put(/ ?／投下| or Drop|／投放/, ''); return t; }
  // A stick is not pressed but pushed, so the sentence changes a little with it.
  for (const [key, up] of [['{up}', !flip], ['{down}', flip]] as const) {
    if (lang === 'ja') { const w = up ? '上' : '下'; put(`${key} を少し`, `スティックを少し${w}へ`); put(`${key} で`, `スティックを${w}に倒して`); put(key, `スティック${w}`); }
    if (lang === 'en') { const w = up ? 'up' : 'down'; put(new RegExp(`([Pp])ress \\${key}`), `$1ush the stick ${w}`); put(key, `stick ${w}`); }
    if (lang === 'zh') { const w = up ? '上' : '下'; put(`轻按 ${key}`, `摇杆轻轻往${w}推`); put(`按 ${key}`, `把摇杆往${w}推`); put(key, `摇杆往${w}`); }
  }
  if (device === 'touch') { put(/[WS]／([▲▼])/g, '$1'); put(/[WS] or ([▲▼])/g, '$1'); put('Fで', '「翼」で'); put('F for flaps', 'Flap for flaps'); put('F 放襟翼', '“襟翼”按钮放襟翼'); put(/Space ?／投下/, '「投下」'); put('Space or Drop', 'Drop'); put('按空格／投放', '按“投放”'); return t; }
  const right = { ja: ['右スティック上', '右スティック下'], en: ['the right stick up', 'right stick down'], zh: ['右摇杆向上', '右摇杆向下'] }[lang];
  put(/W／▲|W or ▲/, right[0]); put(/S／▼|S or ▼/, right[1]); put('Fで', 'Bで'); put('F for flaps', 'B for flaps'); put('F 放襟翼', 'B 放襟翼'); put(/Space ?／投下|Space or Drop|空格／投放/, 'RB');
  return t;
}

/** What the club's radio says at each step. */
export const TIPS: Record<string, Words> = {
  takeoff: w('W／▲でエンジン全開。速くなったら {up} で機首を上げる。', 'Hold W or ▲ for full power. When it runs fast, press {up} to climb.', '按住 W／▲ 把油门加满，跑快了就按 {up} 抬头。'),
  pull: w('もう飛べる。{up} で機首を上げよう。', 'Fast enough. Press {up} to lift off.', '速度够了，按 {up} 抬头。'),
  takeoff2: w('エンジン全開。灯台の向こうをまわって帰ろう。', 'Full power. Round behind the lighthouse and home.', '油门加满，从灯塔后面绕回来。'),
  rings: w('光る輪をくぐろう。かたむけると曲がる。', 'Fly through the bright ring. Lean to turn.', '穿过发亮的圆环。把飞机侧过来就会转弯。'),
  round: w('ゆっくり右へ。高さをたもって。', 'Gently round to the right, and keep the height.', '慢慢往右转，保持高度。'),
  home: w('緑の輪が降り道。S／▼で減速、Fでフラップ。', 'Green rings show the way down. S or ▼ to slow, F for flaps.', '绿色圆环是下降的路。S／▼ 减速，F 放襟翼。'),
  approach: w('S／▼で減速、Fでフラップ。地面の近くで {up} を少し。', 'S or ▼ to slow, F for flaps. Near the ground a little {up}.', 'S／▼ 减速，F 放襟翼。快到地面时轻按 {up}。'),
  mail: w('郵便をのせた。離陸して東へ。', 'The mail is on board. Take off and head east.', '邮包装好了。起飞，往东飞。'),
  sands: w('滑走路は砂浜。少し短いよ。', 'The strip is on the beach, and a little shorter.', '跑道在沙滩上，稍微短一点。'),
  drop: w('光の柱へ低く飛び、少し手前で Space／投下。', 'Fly low to the beam and press Space or Drop a little early.', '低低地飞向光柱，提前一点按空格／投放。'),
  plateau: w('牧場の滑走路は海から240メートル上。', 'The strip lies 240 metres above the sea.', '牧场的跑道比海面高 240 米。'),
  needles: w('岩に気をつけて。先の輪を見て曲がる。', 'Keep clear of the rocks. Look ahead to the next ring.', '别碰到岩石。看着前面的圆环提前转弯。'),
  valley: w('谷はまっすぐ。早めに減速、フラップ全開。', 'The valley is straight. Slow early, flaps full.', '山谷是直的。早点减速，襟翼放到底。'),
  cargo: w('重いから長く走る。フラップは1段。', 'It is heavy and needs a long run. One step of flaps.', '飞机很重，要跑得长一些。襟翼放一档。'),
  high: w('まず高さをとってから、高原へ。', 'First gain height, then on to the plateau.', '先爬高，再飞向高原。'),
  quiet: w('エンジンが止まった！ {down} で機首を少し下げ、速さをたもつ。', 'The engine has stopped! A little {down} keeps the speed.', '发动机停了！轻按 {down} 低头，保持速度。'),
  cross: w('風は左から。少し風上へ向けて降りよう。', 'The wind is from the left. Point a little into it.', '风从左边来。机头稍微偏向风。'),
  lights: w('赤二つ、白二つなら、ちょうどいい高さ。', 'Two red and two white lights: the height is right.', '两盏红灯、两盏白灯，高度就刚好。'),
  medicine: w('急ぎの薬だ。西のけむり山へ。', 'Medicine, and it is urgent. West to Cinder Peak.', '急用的药。往西飞去烟山。'),
  cinder: w('滑走路は山のふもと。海側から入ろう。', 'The strip lies below the mountain. Come in from the sea.', '跑道在山脚下，从海那边进来。'),
  back: w('嵐が近い。すぐ帰ろう。', 'The storm is close. Home, quickly.', '暴风雨快到了，马上回去。'),
  before: w('風が強い。あわてず降りて。', 'Strong wind now. No hurry on the way down.', '风大了。别着急，慢慢降落。'),
  free: w('すきな島へ。金の風船が24個かくれている。', 'Go where you like. 24 gold balloons are hidden out there.', '想去哪就去哪。群岛里藏着 24 个金气球。'),
};

export const HOW: [Words, Words][] = [
  [w('矢印キー／スティック', 'Arrow keys / stick', '方向键／摇杆'), w('← → 傾き、{up} 上昇、{down} 下降', '← → lean, {up} climb, {down} dive', '← → 侧倾，{up} 爬升，{down} 下降')],
  [w('W・S／▲▼', 'W and S / ▲▼', 'W、S／▲▼'), w('エンジンを強く、弱く。地上のSはブレーキ', 'More or less power; on the ground S brakes', '加油门、减油门；在地上按 S 是刹车')],
  [w('A・D', 'A and D', 'A、D'), w('方向舵。地上で向きを変える', 'Rudder, and steering on the ground', '方向舵，在地上转向')],
  [w('F', 'F', 'F'), w('フラップ。着陸のとき、ゆっくり飛べる', 'Flaps: fly slower for landing', '襟翼：降落时能飞得更慢')],
  [w('C', 'C', 'C'), w('外からの目と操縦席を切りかえる', 'Outside view or cockpit', '切换外面和驾驶舱视角')],
  [w('Space', 'Space', '空格'), w('荷物を落とす', 'Let the parcel go', '投放包裹')],
];
export const LANDING: Words[] = [
  w('① エンジンを半分にして、緑の輪を追う', '1  Half power, follow the green rings', '① 油门收到一半，跟着绿色圆环飞'),
  w('② フラップ全開。赤と白の灯りが二つずつ', '2  Flaps full; two red and two white lights', '② 襟翼放到底，看到两盏红灯两盏白灯'),
  w('③ 滑走路の上でエンジンを切り、{up} を少し', '3  Over the runway cut the power, then a little {up}', '③ 到跑道上方收掉油门，轻按 {up}'),
];
