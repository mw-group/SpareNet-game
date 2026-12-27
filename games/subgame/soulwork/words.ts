// Every word on the screen that belongs to no place, no thing and no person: [English, Japanese, Chinese], each written by itself.
// Names and tales of things and places come from the platform (content/items.ts, content/places.ts).

export type Line = [en: string, ja: string, zh: string];
export type Lang = 'en' | 'ja' | 'zh';
export const pick = (l: Line, lang: Lang): string => l[lang === 'en' ? 0 : lang === 'ja' ? 1 : 2];

export const WORDS: Record<string, Line> = {
  // Title
  begin: ['Begin', 'はじめる', '开始'], anew: ['Begin anew', 'はじめから', '重新开始'], goOn: ['Continue', 'つづきから', '继续'], how: ['Controls', '操作', '操作说明'],
  sure: ['Begin anew? The old journey will be lost.', '最初から始めますか。今までの旅は消えます。', '重新开始？原来的进度会消失。'], yes: ['Yes', 'はい', '是'], no: ['No', 'いいえ', '否'],
  // Pause
  pause: ['Pause', '一時停止', '暂停'], resume: ['Go on', '再開', '继续'], worn: ['Equipment', '装備', '装备'], bag: ['Belongings', '持ち物', '物品'], put: ['Set weight down', '重みを下ろす', '放下重量'], toTitle: ['Return to the title', 'タイトルへ', '回到标题'], back: ['Back', '戻る', '返回'],
  putAll: ['All of it (#)', 'すべて（#）', '全部（#）'], putHalf: ['Half of it (#)', '半分（#）', '一半（#）'], nothing: ['You carry no weight.', '重みは持っていない。', '身上没有重量。'],
  loses: ['What you left before (#) will be gone.', '前に残した重み（#）は消えます。', '之前留下的那一堆（#）会消失。'], cries: ['Words of the foes', '敵の言葉', '怪物的话'], shown: ['Shown', '表示', '显示'], hidden: ['Hidden', '非表示', '不显示'], saved: ['Your journey is saved.', '旅は記録されています。', '进度已经保存。'], notSaved: ['Your journey is not saved.', '旅は記録されていません。', '进度没有保存。'], unsaved: ['This browser cannot save. Close the page, and what you do from here on is lost.', 'このブラウザーには記録できません。ページを閉じると、ここから先の旅は残りません。', '这个浏览器存不下进度。关掉这一页，之后走的就没有了。'],
  // On the papers
  'cat-all': ['All', 'すべて', '全部'], 'cat-arms': ['Weapons', '武器', '武器'], 'cat-shields': ['Shields', '盾', '盾'], 'cat-clothes': ['Clothes', '衣', '衣'], 'cat-charms': ['Charms', '下げ物', '挂件'], 'cat-things': ['Things', '品物', '杂物'], 'cat-papers': ['Papers', '紙', '纸'],
  weighs: ['Weight #', '重さ #', '重量 #'], hold: ['Hold', '持つ', '拿上'], putOn: ['Put on', 'つける', '穿上'], hang: ['Hang on', '下げる', '挂上'], putOff: ['Take off', 'はずす', '取下'], change: ['Change', '替える', '换'], choose: ['Choose', '選ぶ', '选'], nail: ['Drive in', '打つ', '钉上'],
  empty: ['Nothing here yet.', 'まだ何もない。', '还什么都没有。'], nextPage: ['Next', '次へ', '下一页'], next: ['Go on', '続ける', '继续'], sealIt: ['Seal it', '印を押す', '按印'], carry: ['You carry #', '所持 #', '身上有 #'],
  after: ['You carry # → @', '所持 # → @', '身上 # → @'], into: ['# go into the @ for good', '#は@に沈み、もう重くない', '# 沉进@里，不再压秤'], notHere: ['Not here.', 'ここではできない。', '这里不行。'],
  // At the lamp
  go: ['Other lamps', '別の灯へ', '去别的灯'], here: ['here', '今ここ', '在这里'], handOver: ['Give it to her', '渡す', '交给她'], noMore: ['Full', 'もう入らない', '满了'], 'flask-more': ['Draughts', '飲める回数', '能喝几次'], 'flask-better': ['Healing', 'ひと口の回復', '一口的疗效'],
  lamp: ['Scale Lamp', '秤灯', '秤灯'], level: ['Take it in', '身に沈める', '沉进身体'], stand: ['Stand up', '立ち上がる', '起身'], price: ['Needs #, you carry @', '必要 #　所持 @', '需要 #，身上有 @'], mend: ['Reinforce weapons', '武器を鍛える', '强化武器'], undo: ['Take apart', 'ばらす', '拆开'], weighing: ['weight @', '重み @', '重量 @'], lackStud: ['Studs short: #', '鋲があと # 足りない', '铜钉还差 # 个'], lackWeight: ['Weight short: #', '重みがあと # 足りない', '重量还差 #'],
  'w-less': ['Protects', '軽減', '减伤'], 'w-keeps': ['Guard', '防御', '防御'], 'w-pace': ['Pace', '歩み', '脚步'],
  'd-share': ['@#%', '@#%', '@#%'], 'd-metre': ['@# m', '@# m', '@# 米'], 'd-more': ['+', '+', '+'], 'd-less': ['−', '−', '−'], 'd-same': ['same', '同じ', '一样'],
  cutLead: ['+#, filled with lead', '+#　鉛を詰める', '+#，灌铅'], cutLeadT: ['Half as heavy again, a little slower. Foes lose their footing sooner.', '五割重く、少し遅い。相手を崩しやすくなる。', '重一半，慢一点，更容易打破对方的架势。'],
  cutHollow: ['+#, hollowed out', '+#　肉を抜く', '+#，镂空'], cutHollowT: ['Half the weight, a little quicker. Foes keep their footing longer.', '重さは半分、少し速い。相手を崩しにくくなる。', '轻一半，快一点，不容易打破对方的架势。'],
  cutUndo: ['One or the other, not both. Take it apart, and it is as it was.', '選べるのは、どちらか一つ。ばらせば、もとに戻る。', '两样只能选一样。拆掉就还原。'], isLead: ['leaded', '鉛入り', '灌铅'], isHollow: ['hollow', '肉抜き', '镂空'],
  rivets: ['Studs #, weight @', '鋲 #　重み @', '铜钉 # 个，重量 @'], full: ['As good as it gets.', 'これ以上は鍛えられない。', '已经不能再强化了。'],
  bone: ['Bone', '骨', '骨'], breath: ['Breath', '息', '息'], shoulder: ['Shoulder', '肩', '肩'], arm: ['Arm', '腕', '臂'], hand: ['Hand', '手', '手'],
  boneT: ['Life', '生命', '生命'], breathT: ['Stamina', '体力', '体力'], shoulderT: ['What you can bear', '担げる重さ', '能扛多重'], armT: ['Heavy weapons hurt more', '重い武器の威力', '重武器更疼'], handT: ['Light weapons, openings and backs', '軽い武器、隙と背後', '轻武器，以及背后和破绽上的一击'],
  // The five kinds of weapons
  swap: ['Swap upgrades', '鍛えの入れ替え', '把强化换过来'], goThere: ['Go', '行く', '过去'], 'w-quick': ['Speed', '速さ', '快慢'], 'w-far': ['Reach', '間合い', '远近'], 'w-hard': ['Damage', '威力', '伤害'], 'w-heavy': ['Weight', '重さ', '重量'], 'w-now': ['Thin line: # in your hand', '細い線は、手にある「#」', '细线是手上的“#”'],
  'sort-short': ['Short sword', '短剣', '短剑'], 'sort-great': ['Greatsword', '大剣', '大剑'], 'sort-axe': ['Axe', '斧', '斧子'], 'sort-hammer': ['Hammer', '槌', '锤子'], 'sort-spear': ['Spear', '槍', '长枪'],
  // Slots
  right: ['Right', '右手', '右手'], left: ['Left', '左手', '左手'], head: ['Head', '頭', '头'], body: ['Body', '胴', '身'], arms: ['Arms', '腕', '手臂'], legs: ['Legs', '脚', '腿'], ring1: ['Charm', '下げ物', '挂件'], ring2: ['Charm', '下げ物', '挂件'], none: ['Nothing', 'なし', '空着'],
  burden: ['Burden', '重さ', '负担'], b0: ['Light', '軽い', '轻'], b1: ['Steady', '安定', '稳'], b2: ['Heavy', '重い', '沉'], b3: ['Pressed down', '潰れそう', '压住了'],
  // What the hand can do
  'do-raise': ['Lift it down', '抱き下ろす', '抱下来'],
  'do-rest': ['Rest', '休む', '休息'], 'do-rest-full': ['Rest, and take the weight in', '休んで、重みを身に沈める', '休息，把重量沉进身体'], 'do-light': ['Light the lamp', '灯をともす', '点亮秤灯'], 'do-door': ['Open', '開ける', '打开'], 'do-ladder': ['Climb', 'はしごを使う', '爬梯子'], 'do-lift': ['Step on', '乗る', '站上去'], 'do-seat': ['Sit down', '座る', '坐上去'], 'do-call': ['Pull the rope', '縄を引く', '拉绳子'], 'do-item': ['Take', '拾う', '拾取'], 'do-chest': ['Open', '開ける', '打开'], 'do-talk': ['Speak', '話す', '交谈'], 'do-read': ['Look closer', 'よく見る', '细看'], 'do-weight': ['Take up your weight', '重みを拾う', '捡回重量'],
  // What is told
  lit: ['The lamp burns', '灯がともった', '秤灯亮了'], locked: ['Locked.', '鍵がかかっている。', '锁着。'], 'other-side': ['It does not open from this side.', 'こちら側からは開かない。', '从这一边打不开。'],
  // The same of a ladder nobody has let down yet, and of a basket that is still tied up.
  'other-ladder': ['The ladder is hooked fast at the other end.', 'はしごは、向こうの端で留めてある。', '梯子在另一头扣着。'], 'other-lift': ['The rope is tied at the other end.', '縄は、向こうの端で結んである。', '绳子在另一头拴着。'], 'no-weapon': ['Your right hand is empty.', '右手に何も持っていない。', '右手空着。'], 'no-weapon-pit': ['Your right hand is empty. There is a hook down in the pit.', '右手に何も持っていない。穴の底に、鉤がある。', '右手空着。坑底有把钩子。'],
  // Each said once: when the first one falls, and with the first shield.
  'first-weight': ['The weight of what you bring down is yours.', '倒した相手の重みは、あなたのもの。', '打倒的，重量归你。'], 'first-shield': ['Shield on your left arm. Your guard holds better.', '盾は左手に。守りが堅くなる。', '盾挂上左手，防御更稳'], 'too-light': ['Nothing moves. You are too light.', '動かない。軽すぎるようだ。', '没有动静。你太轻了。'], 'too-heavy': ['Nothing moves. You are too heavy.', '動かない。重すぎるようだ。', '没有动静。你太重了。'],
  key: ['Needs: #', '必要なもの：#', '需要：#'],
  'carried-off': ['Your weight is being carried off', '重みを背負っていかれた', '你的重量被背走了'],
  // Before an empty sheet, as long as the files of the next place are on their way.
  fetching: ['Loading', '読み込んでいます', '正在载入'],
  // The same game in two pages of the browser.
  elsewhere: ['This journey is open on another page, so it stops here.\nGo on, and you carry on from wherever you got to there.', 'この旅は、別のページで開いています。こちらは、ここで止めます。\n続ければ、向こうで着いた所から歩き出せます。', '这一局在另一个页面里打开了，这里先停下。\n按继续，就从那边走到的地方接着走。'],
  died: ['Back to nought', '零に戻る', '归零'], won: ['The scale moves', '秤が動く', '大秤动了'], lost: ['The weight you dropped before (#) is gone', '前に落とした重み # は、消えた', '上一回掉的 # 斤，没有了'], regained: ['Weight regained', '重みを取り戻した', '重量捡回来了'], laid: ['# set down', '重み # を下ろした', '放下了 # 斤'], got: ['Taken: #', '# を手に入れた', '得到：#'],
  // When all the great ones of these three areas are down. The three small lines stand each by itself: a line may be left out.
  // ───────── The end of the journey (last.ts) ─────────
  holdOn: ['Hold', '長押し', '按住'], 'hold-release': ['Pull it out', '抜く', '拔出来'], 'hold-lastpin': ['Knock it loose', 'はずす', '敲开'], 'hold-ahead': ['Let him step up', 'ゆずる', '让给他'], holdRead: ['Tap to read it again', '短く押すと、もう一度読む', '点一下，再看一遍'],
  lookOn: ['Go on looking', '続きを見る', '接着看'], skip: ['Skip', '飛ばす', '跳过'], ours: ['Lighter Than the Dead', '死者より軽く', '比死者更轻'], thanks: ['Thank you for playing this far', 'ここまで遊んでくれて、ありがとう', '谢谢玩到这里'], receipt: ['Receipt', '受取証', '收条'], signed: ['Signed', '受取人', '签收'], keep: ['Keep it', 'しまう', '收好'],
  'who-bowls': ['The bowl setter', '椀を並べる人', '摆碗的'], 'who-keeper': ['The parcel keeper', '荷を預かる人', '看柜子的'], 'who-scribe': ['The letter writer', '手紙を書く人', '写信的'], 'who-ahead': ['The one who went ahead', '先を行く人', '先走一步的'], 'who-boaster': ['The one who has seen it all', '何でも見てきた人', '什么都见过的'],
  'who-measurer': ['The road measurer', '道を測る人', '量路的'], 'who-grinder': ['The knife grinder', '刃物を研ぐ人', '磨刀的'], 'who-claimer': ['The one who came to claim', '引き取りに来た人', '来认领的'], 'who-pair': ['The two on one chain', '鎖でつながった二人', '拴在一起的两个'],
  end: ['The road ahead has not been laid yet.', 'この先の道は、まだ敷かれていない。', '前面的路，还没有铺好。'],
  endTime: ['Time on the road: # h @ min', '旅した時間　#時間@分', '走了 # 小时 @ 分'], endFalls: ['Times fallen: #', '倒れた回数　#', '倒下 # 次'], endWeight: ['Weight you carry now: #', 'いま抱えている重み　#', '现在身上 # 斤'], endOn: ['Press to go on', '押して続ける', '按一下继续'],
  // Learning
  'try-lay': ['Loaded like this, you roll short and tire fast. # sets weight down', '重いと転がりが短く、息も切れる。# で重みを下ろせる', '身上太沉，滚不远，也容易累。# 可以放下重量'],
  // The same once more, after he took up what he lost.
  'buy': ['Buy', '買う', '买'], 'short': ['# short', 'あと #', '还差 #'],
  'just-lay': ['# to set weight down', '# で重みを下ろす', '# 放下重量'],
  'now-lay': ['Loaded like this, you roll short and tire fast. # sets weight down', '重いと転がりが短く、息も切れる。# で重みを下ろせる', '身上太沉，滚不远，也容易累。# 可以放下重量'],
  'try-toss': ['# to throw lead: they go and look where it falls', '# で鉛くずを投げる。落ちた所へ敵が見に行く', '# 扔碎铅，敌人会走去看'],
  'try-move': ['# to walk', '# で歩く', '# 走动'], 'try-look': ['# to look round', '# で見まわす', '# 看四周'], 'try-light': ['# to strike', '# で攻撃', '# 攻击'], 'try-heavy': ['# to strike hard: slower, but heavier', '# で強攻撃。遅いが、重い', '# 重击，慢一点，打得更重'], 'try-heavy-touch': ['#: slower, but it hits harder', '#：遅いが、重い', '#：慢一点，打得更重'], 'try-light-touch': ['#: hit whatever is in front of you', '#：目の前の相手を打つ', '#：打面前的'], 'try-guard': ['# to guard, as long as you hold it', '# を押しているあいだ、防御', '按住 #，防御'], 'try-guard-touch': ['#: hold to stop blows before you', '#：押しているあいだ、前からの攻撃を防ぐ', '#：按住，挡前面来的'], 'try-parry': ['# just before a blow lands turns it aside', '当たる寸前に # で、弾き返す', '快被打中时按 #，能弹开'], 'try-roll': ['Tap # to roll, hold it to run', '# を短く押して転がる、押し続けて走る', '轻按 # 翻滚，按住就是跑'], 'try-lock': ['# to fix your eyes on one, again to let go', '# で相手を注視する。もう一度押すと外れる', '# 盯住一个，再按放开'], 'try-lock-touch': ['#: keep it in view, again to let go', '#：相手を注視する。もう一度押すと外れる', '#：一直看着它，再按放开'], 'try-drink': ['# to drink from the flask', '# で瓶の露を飲む', '# 喝瓶子里的'],
  click: ['Click to go on', 'クリックで続ける', '点一下继续'],
  // Names of keys
  wasd: ['W A S D', 'W A S D', 'W A S D'], mouse: ['Move the mouse', 'マウス', '移动鼠标'], mouseL: ['Left button', '左クリック', '鼠标左键'], mouseR: ['Right button', '右クリック', '鼠标右键'], mouseM: ['Middle button', '中クリック', '鼠标中键'], shiftL: ['Shift + left button', 'Shift＋左クリック', 'Shift + 鼠标左键'], space: ['Space', 'スペース', '空格'], esc: ['Esc', 'Esc', 'Esc'],
  stickL: ['Left stick', '左スティック', '左摇杆'], stickR: ['Right stick', '右スティック', '右摇杆'], drag: ['Drag on the right', '画面の右側', '在右边滑动'], ring: ['The ring', '左の輪', '左边的圆圈'],
  't-toss': ['Throw', '投げる', '扔'], 't-light': ['Strike', '攻撃', '攻击'], 't-heavy': ['Heavy', '強攻撃', '重击'], 't-guard': ['Guard', '防御', '防御'], 't-roll': ['Roll', '転がる', '翻滚'], 't-lock': ['Lock', '注視', '盯住'], 't-drink': ['Drink', '飲む', '喝'], 't-use': ['Use', '調べる', '使用'],
  // The list of controls
  'h-toss': ['Throw lead scrap', '鉛くずを投げる', '扔碎铅'], 'h-move': ['Walk', '歩く', '走动'], 'h-look': ['Look', '見まわす', '看四周'], 'h-light': ['Strike', '攻撃', '攻击'], 'h-heavy': ['Strike hard', '強攻撃', '重击'], 'h-guard': ['Guard while held', '押している間、防御', '按住是防御'],
  'h-parry': ['Turning a blow aside: do not hold the guard up. Press # only as the blow is about to land. When the foe loses footing, strike at once: nothing wounds deeper.', '弾く：構えたまま待たず、攻撃が当たる寸前に#を押す。相手が体勢を崩したら、すぐに攻撃する。いちばん深く入る。', '弹开：不要一直举着。攻击快要落到身上时，再按#。敌人站不稳时马上攻击，伤得最重。'],
  'h-roll': ['Roll; hold: run', '転がる。長押しで走る', '翻滚，按住是跑'], 'h-lock': ['Fix your eyes on a foe', '相手を注視する', '盯住敌人'], 'h-drink': ['Drink from the flask', '瓶の露を飲む', '喝瓶子里的'], 'h-use': ['Open, take, speak', '開ける・拾う・話す', '打开、拾取、交谈'], 'h-lay': ['Set weight down', '重みを下ろす', '放下重量'], 'h-menu': ['Pause', '一時停止', '暂停'],
};
