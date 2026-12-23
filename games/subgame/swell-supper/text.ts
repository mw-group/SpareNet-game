// All words of the game, in three languages.
import type { Ctx } from '../../../engine/api/core';

export type Lang = 'ja' | 'zh' | 'en';
export function langOf(ctx: Ctx): Lang { const l = ctx.platform.lang.slice(0, 2); return l === 'ja' || l === 'zh' ? l : 'en'; }

export const TEXT = {
  zh: {
    title: '满船开饭', subtitle: '船一晃，菜就自己跑了', solo: '和帮手一起', local: '同一台设备', online: '网上一起做', rank: '排行榜', back: '返回', people: '几个人', pick: '去哪间厨房', start: '开火', loading: '厨房准备中…',
    kitchens: ['出港', '长台子', '米饭香', '洗碗轮班', '炸鱼薯条', '滚来的木桶', '船头船尾', '夜航炖锅', '环形走廊', '两间舱', '窄过道', '风浪天', '三条滑道', '虾与木桶', '船长生日'],
    tips: [
      '按菜单做：鱼和葱切好，装盘，端到窗口', '左右两间不通。把菜放在长台上，船一斜就滑过去了', '米放进锅里煮。中间台子两头是空的，东西会掉下去', '盘子用完要洗：脏盘子放进水池，站在前面就开始洗', '炸好的要快点拿，放久了会糊',
      '木桶会跟着船滚，挡住去路', '这回船前后晃，东西往里或往外滑', '炖锅要三样：煮鱼、煮土豆、切葱', '台子两头都空着，站过去空着手能接住', '面和虾都要煮，只有两条长台能传', '过道窄，互相让一让', '晃得勤，别把东西留在滑台上', '三条滑道通前后，先送要下锅的', '夜里看清木桶在哪边', '船长的大盘子要四样菜',
    ],
    steps: { first: '{walk}走到箭头那里，{act}拿{it}', take: '去箭头那里，{act}拿{it}', board: '{act}放到菜板上', cut: '站着别动，正在切', pick: '{act}拿起{it}', plate: '去拿一个盘子，{act}拿', put: '{act}放到这里', aside: '现在用不上，{act}先放在这里', onto: '{act}放进盘子', serve: '端到橙色的出菜口，{act}上菜！', send: '{act}放到白色长台上，船一歪就滑到那边去', wait: '等船歪过去，菜会自己滑到那边' },
    how: { walk: { keys: '用 WASD 或方向键', pad: '用左摇杆', touch: '按住左边拖动，', many: '' }, act: { keys: '按空格', pad: '按 A 键', touch: '点一下右边', many: '按键' } },
    things: { fish: '鱼', tomato: '番茄', potato: '土豆', leek: '葱', rice: '米', egg: '鸡蛋', prawn: '虾', noodle: '面', plate: '盘子' } as Record<string, string>,
    places: { H: '出菜口', X: '垃圾桶', O: '煮锅', A: '煎锅', S: '水池', R: '干净盘子', D: '脏盘子', B: '菜板', '=': '白台子：会滑', m: '垫子：不会滑', d: '装盘的垫子：不会滑' } as Record<string, string>,
    yours: '帮手备菜装盘，端到出菜口就靠你了', rest: '帮手在等你一起做', grab: '拿 / 放', short: '这一趟没赶上', sea: '船要晃了：白色的台子很滑，放在上面的东西会自己跑',
    keys: { keys: '左边的人 WASD 走、空格拿放；右边的人 方向键走、回车拿放', more: '；第三、第四个人接手柄', solo: 'WASD 或方向键走，空格拿和放；站在菜板前就会切', pad: '左摇杆走，A 拿和放；站在菜板前就会切', touch: '左边拖动走，右边点一下拿和放；站在菜板前就会切', many: '各用自己那一块屏幕：拖动走，点一下拿和放' },
    soon: 'n 秒后向', dirs: ['右', '左', '里', '外'], leans: '倾斜',
    pause: '歇一会儿', resume: '继续', again: '再来一次', next: '下一间', list: '选厨房', home: '回标题', time: '到港了！', served: '上菜', missed: '跑了的客人', lost: '浪费', best: '最高分', record: '新纪录！', need: '还差 n 分得一颗星', closed: '先在前一间拿到一颗星',
    you: '你', cook: 'n 号', helper: '帮手', left: 'n 走了，帮手接着做', combo: '连续 n 份', slow: '被抢先了', fell: '掉了！', caught: '接住！', burnt: '糊了！', gone: '客人等不及了',
    create: '开一条船', join: '输入房间号', code: '房间号', share: '朋友选“网上一起做”，输入房间号就能上船', connecting: '正在连接…', waiting: '等朋友上船', host: '船长', ready: '准备好了', notReady: '再等一下', allReady: '人齐了，可以开火', someWait: '还有人没准备好', hostStarts: '等船长开火', wait: '等船长回来开下一间',
    broken: '连线断了，正在重连', again2: '又连上了', lostLine: '连线断了，这一轮结束',
    troubles: { 'no-room': '没有这个房间', full: '船满了', playing: '他们已经开火了，等下一轮', offline: '连不上，请检查网络' } as Record<string, string>,
  },
  ja: {
    title: 'なみなみ食堂', subtitle: '船がかたむくと、お皿がすべってくる', solo: 'お手伝いさんと', local: '1台でいっしょに', online: 'ネットでいっしょに', rank: 'ランキング', back: 'もどる', people: '人数', pick: 'どの厨房へ', start: '火をつける', loading: '厨房を準備中…',
    kitchens: ['出港', '長い台', 'ごはんの湯気', '皿洗い当番', '魚とポテト', 'ころがる樽', '前と後ろ', '夜の煮こみ', 'ぐるり通路', 'ふたつの船室', 'せまい通路', '波の高い日', '三本のすべり台', 'えびと樽', '船長の誕生日'],
    tips: [
      '注文どおりに。魚とねぎを切って、お皿にのせて、窓口へ', '部屋は行き来できません。長い台に置けば、船がかたむいてとどきます', 'お米は鍋へ。まんなかの台は両はしが開いていて、物が落ちます', 'お皿は洗って使います。流しに入れて前に立つだけ', '揚がったら早めに取って。置きすぎるとこげます',
      '樽は船といっしょにころがって、道をふさぎます', '今度は前後にゆれます。奥と手前へすべります', '煮こみは三つ。ゆでた魚、ゆでたいも、切ったねぎ', '台の両はしは開いています。手ぶらで立つと受けとめられます', 'めんもえびもゆでて。渡せるのは長い台だけ', '通路がせまいので、ゆずりあって', 'よくゆれます。すべる台に置きっぱなしにしないで', '三本の台が前と後ろをつなぎます。火にかける物から先に', '夜です。樽の場所に気をつけて', '船長の大皿には四つの料理',
    ],
    steps: { first: '{walk}矢印まで歩き、{act}{it}を取る', take: '矢印のところで、{act}{it}を取る', board: '{act}まな板に置く', cut: 'そのまま立って、切る', pick: '{act}{it}を取る', plate: '{act}お皿を一枚取る', put: '{act}ここに置く', aside: '今は使わないので、{act}ここへ', onto: '{act}お皿にのせる', serve: 'オレンジの窓口へ運び、{act}出す', send: '{act}白い台に置く。船がかたむくと向こうへすべります', wait: '船がかたむくのを待つ。ひとりでに向こうへとどきます' },
    how: { walk: { keys: 'WASDか矢印キーで', pad: '左スティックで', touch: '左側をドラッグして', many: '' }, act: { keys: 'スペースで', pad: 'Aボタンで', touch: '右側をタップして', many: '' } },
    things: { fish: '魚', tomato: 'トマト', potato: 'じゃがいも', leek: 'ねぎ', rice: 'お米', egg: 'たまご', prawn: 'えび', noodle: 'めん', plate: 'お皿' } as Record<string, string>,
    places: { H: '窓口', X: 'ごみ箱', O: '鍋', A: 'フライパン', S: '流し', R: 'きれいなお皿', D: '使ったお皿', B: 'まな板', '=': '白い台：すべる', m: 'マット：すべらない', d: '盛りつけ台：すべらない' } as Record<string, string>,
    yours: '盛りつけまではお手伝いさん、窓口へ運ぶのはあなた', rest: 'お手伝いさんが待っています', grab: '取る・置く', short: '間に合いませんでした', sea: '船がゆれます。白い台はつるつる、置いた物がすべっていきます',
    keys: { keys: '左の人は WASD とスペース、右の人は矢印と Enter', more: '。3人目からはゲームパッドで', solo: 'WASD か矢印で歩く、スペースで取る・置く。まな板の前に立つと切ります', pad: '左スティックで歩く、Aで取る・置く。まな板の前に立つと切ります', touch: '左側をドラッグで歩く、右側をタップで取る・置く。まな板の前に立つと切ります', many: '自分の場所だけを使って、ドラッグで歩く、タップで取る・置く' },
    soon: 'n秒後に', dirs: ['右', '左', '奥', '手前'], leans: 'へかたむく',
    pause: 'ひと休み', resume: 'つづける', again: 'もう一度', next: '次の厨房', list: '厨房をえらぶ', home: 'タイトルへ', time: '着きました！', served: '出した料理', missed: '待ちきれなかった人', lost: 'むだ', best: 'ベスト', record: '新記録！', need: 'あとn点で星ひとつ', closed: 'まず前の厨房で星をひとつ',
    you: 'あなた', cook: 'n番', helper: 'お手伝い', left: 'nが抜けました。お手伝いさんが続けます', combo: 'n皿つづけて', slow: '先に取られた', fell: '落ちた！', caught: 'キャッチ！', burnt: 'こげた！', gone: 'お客さんが帰りました',
    create: '船を出す', join: 'ルーム番号を入力', code: 'ルーム番号', share: 'ともだちは「ネットでいっしょに」から番号を入力', connecting: '接続中…', waiting: 'ともだちを待っています', host: '船長', ready: '準備OK', notReady: 'ちょっと待って', allReady: 'そろいました', someWait: 'まだ準備中の人がいます', hostStarts: '船長の合図を待っています', wait: '船長が次の厨房をひらくのを待っています',
    broken: '通信が切れました。再接続中', again2: 'つながりました', lostLine: '通信が切れました',
    troubles: { 'no-room': 'そのルームはありません', full: '満員です', playing: 'もう始まっています。次の回で', offline: 'つながりません。通信を確認してください' } as Record<string, string>,
  },
  en: {
    title: 'Swell Supper', subtitle: 'The ship leans and dinner slides', solo: 'With a helper', local: 'On one device', online: 'Together online', rank: 'Ranking', back: 'Back', people: 'Cooks', pick: 'Which galley', start: 'Light the stove', loading: 'Getting the galley ready…',
    kitchens: ['Casting off', 'The long counter', 'Rice on the boil', 'Dish duty', 'Fish and chips', 'Loose barrels', 'Bow to stern', 'Night stew', 'Round the gangway', 'Two cabins', 'Tight aisle', 'Rough weather', 'Three slides', 'Prawns and barrels', "Captain's birthday"],
    tips: [
      'Follow the slips: cut fish and leek, put them on a plate, take it to the hatch', 'The rooms are not joined. Put things on the long counter and let the ship slide them over', 'Rice goes into the pot. The counter in the middle is open at its ends: things fall off', 'Plates have to be washed: put one into the sink and stand in front of it', 'Take fried things out in time, they burn if they stay',
      'Barrels roll with the ship and get in the way', 'Now she pitches: things slide away from you or towards you', 'The stew takes three: boiled fish, boiled potato, cut leek', 'The counters are open at both ends. Stand there with free hands to catch', 'Boil noodles and prawns. The long counters are the only way across', 'The aisle is narrow: make room for each other', 'She leans often. Do not leave things on smooth counters', 'Three slides join bow and stern. Send what must be cooked first', 'It is dark: mind where the barrels are', "The captain's platter takes four things",
    ],
    steps: { first: '{walk}, then {act} to take {it}', take: 'At the arrow, {act} to take {it}', board: '{act} to put it on the board', cut: 'Stand still, you are cutting', pick: '{act} to pick up {it}', plate: '{act} to take a plate', put: '{act} to put it down here', aside: 'Not needed now: {act} to leave it here', onto: '{act} to put it on the plate', serve: 'Carry it to the orange hatch, then {act} to serve', send: '{act} to put it on the white counter: the lean takes it across', wait: 'Wait for the ship to lean: it slides across by itself' },
    how: { walk: { keys: 'Walk to the arrow with WASD or arrow keys', pad: 'Walk to the arrow with the left stick', touch: 'Drag on the left to walk to the arrow', many: 'Walk to the arrow' }, act: { keys: 'press Space', pad: 'press A', touch: 'tap on the right', many: 'press your button' } },
    things: { fish: 'the fish', tomato: 'the tomato', potato: 'the potato', leek: 'the leek', rice: 'the rice', egg: 'the egg', prawn: 'the prawn', noodle: 'the noodles', plate: 'the plate' } as Record<string, string>,
    places: { H: 'Hatch', X: 'Bin', O: 'Pot', A: 'Pan', S: 'Sink', R: 'Clean plates', D: 'Dirty plates', B: 'Board', '=': 'White counter: slippery', m: 'Mat: nothing slides', d: 'Plating mat: nothing slides' } as Record<string, string>,
    yours: 'Your helper cuts and plates. Taking it to the hatch is your job', rest: 'Your helper is waiting for you', grab: 'Take / put', short: 'Not quite in time', sea: 'Here comes the swell: white counters are slippery, things on them slide away',
    keys: { keys: 'Left cook: WASD and Space. Right cook: arrows and Enter', more: '. Third and fourth: gamepads', solo: 'WASD or arrows to walk, Space to take and put. Stand at a board to cut', pad: 'Left stick to walk, A to take and put. Stand at a board to cut', touch: 'Drag on the left to walk, tap on the right to take and put. Stand at a board to cut', many: 'Everybody uses their own part of the screen: drag to walk, tap to take and put' },
    soon: 'n s, then leans ', dirs: ['right', 'left', 'away', 'near'], leans: '',
    pause: 'Paused', resume: 'Resume', again: 'Once more', next: 'Next galley', list: 'Galleys', home: 'Title', time: 'We are in port!', served: 'Served', missed: 'Guests lost', lost: 'Wasted', best: 'Best', record: 'New best!', need: 'n more for a star', closed: 'Earn a star in the galley before',
    you: 'You', cook: 'Cook n', helper: 'Helper', left: 'n has left, a helper takes over', combo: 'n in a row', slow: 'Somebody was faster', fell: 'Dropped!', caught: 'Caught!', burnt: 'Burnt!', gone: 'A guest gave up',
    create: 'Open a ship', join: 'Enter a room code', code: 'Room', share: 'Friends choose "Together online" and type in the code', connecting: 'Connecting…', waiting: 'Waiting for friends', host: 'Captain', ready: 'Ready', notReady: 'Not yet', allReady: 'Everybody is ready', someWait: 'Somebody is not ready yet', hostStarts: 'The captain will start', wait: 'Waiting for the captain to open the next galley',
    broken: 'Line is down, trying again', again2: 'Connected again', lostLine: 'The line is lost',
    troubles: { 'no-room': 'There is no such room', full: 'The ship is full', playing: 'They are cooking already, wait for the next round', offline: 'No connection, please check your network' } as Record<string, string>,
  },
};
export type Words = typeof TEXT.en;
