# Chapter 5: what goes into the other files

`chapter5.ts` stands by itself. Paste the blocks below; the block headings name the file.

## words.ts, NAMES

```ts
  netta: ['Netta the Netmender', '網屋のネッタ', '补网的内塔'], joren: ['Old Joren', 'ヨーレンじいさん', '约伦老爹'], pim: ['Pim', 'ピム', '皮姆'], boatman: ['Boatman', '船頭', '船夫'],
  oldbridge: ['The Old Bridge', '古い橋', '旧桥'], oath: ['The Oath Without an Owner', '主なき誓い', '无主的誓言'],
```

## foes.ts, FOES

```ts
  // ───────── chapter 5 ─────────
  umbrella: {
    name: ['Borrowed Umbrella', '借りっぱなしの傘', '借走的伞'], promise: ['"I\'ll bring it back tomorrow."', '「あした返すね」', '“明天就还你。”'],
    hp: 78, pic: 'f-umbrella', tall: 190, xp: 2, coins: 8,
    moves: [{ k: 'hit', n: 12, at: 'turn' }, { k: 'guard', n: 10 }, { k: 'hit', n: 14, at: 'weak' }],
  },
  leakboat: {
    name: ['Leaky Boat', '水もり舟', '漏水的小船'], promise: ['"I\'ll see to it in spring."', '「春になったら直すから」', '“等开春我就修。”'],
    hp: 120, pic: 'f-leakboat', tall: 170, xp: 3, coins: 12,
    moves: [{ k: 'hit', n: 8, at: 'all' }, { k: 'hit', n: 17, at: 'strong' }, { k: 'mend', n: 12 }],
  },
  oldbridge: {
    name: ['The Old Bridge', '古い橋', '旧桥'], promise: ['"The bridge will hold."', '「橋はもつ」', '“桥不会断。”'],
    hp: 380, pic: 'f-oldbridge', tall: 330, xp: 7, coins: 90, boss: true, memory: 'm-oldbridge',
    told: ['One post did hold. Number four hundred and six. A girl was hanging on to it. She is standing on that rope over there, building the next one.', '一本、もったよ。四百六番。女の子が、つかまってた。その子が、いま、あそこで、つぎの橋をつくってる。', '有一根撑住了，四百零六号。一个小姑娘抱着它活了下来。她就在那边，在造下一座桥。'],
    moves: [
      { k: 'hit', n: 10, at: 'all' }, { k: 'hit', n: 19, at: 'turn' },
      { k: 'word', rounds: 2, want: 85, say: ['"Nobody falls. I will hold it all."', '「ダレモ、落トサナイ。ゼンブ、支エル」', '“谁也不会掉下去。全由我来撑。”'], then: { all: 26 } },
      { k: 'guard', n: 20 }, { k: 'hit', n: 22, at: 'strong' }, { k: 'snag', n: 1 },
    ],
  },
  halfword: {
    name: ['Half a Word', '言いかけ', '半句话'], promise: ['"I\'ll alw…"', '「ずっと、いっし……」', '“我永远……”'],
    hp: 60, pic: 'f-halfword', tall: 120, lift: 30, xp: 1, coins: 5,
    moves: [{ k: 'hit', n: 12, at: 'turn' }, { k: 'snag', n: 1 }, { k: 'hit', n: 14, at: 'weak' }],
  },
  drawer: {
    name: ['Stuck Drawer', '開かずの引き出し', '打不开的抽屉'], promise: ['"I\'ll explain it to you later."', '「あとで、ちゃんと説明するから」', '“以后再跟你解释。”'],
    hp: 170, pic: 'f-drawer', tall: 200, xp: 3, coins: 14,
    moves: [{ k: 'guard', n: 26 }, { k: 'hit', n: 26, at: 'strong' }, { k: 'hit', n: 12, at: 'all' }],
  },
  oath: {
    name: ['The Oath Without an Owner', '主なき誓い', '无主的誓言'], promise: ['"What is tied here I will keep until it is fetched."', '「取りにくる日まで、わたしが預かる」', '“我替你们保管，直到有人来取。”'],
    hp: 680, pic: 'f-oath', tall: 350, xp: 12, coins: 120, boss: true, memory: 'm-oath',
    told: ['Master Ansel gave you away, but his fingers go on tying you every day, in the empty air. The knot-house has a keeper again. I will keep you until you are fetched.', 'アンセル師匠は、あなたたちを手ばなした。でも、あの指は、いまも毎日、何もないところで結んでるよ。結び屋には、また結び手がいる。取りにくる日まで、わたしが預かる。', '安塞尔师父放下了你们，可他的手指每天还在空气里打着你们的结。结屋又有结匠了。在有人来取以前，由我替你们保管。'],
    moves: [
      { k: 'hit', n: 12, at: 'all' }, { k: 'hit', n: 23, at: 'turn' }, { k: 'snag', n: 2 },
      { k: 'word', rounds: 3, want: 165, say: ['"Nobody will ever wait again."', '「モウ、ダレモ、待タナクテイイ」', '“再也没有人需要等。”'], then: { all: 32 } },
      { k: 'hit', n: 14, at: 'all' }, { k: 'guard', n: 26 }, { k: 'hit', n: 27, at: 'strong' }, { k: 'mend', n: 28 }, { k: 'hit', n: 20, at: 'weak' },
    ],
  },
```

## goods.ts, GOODS

```ts
  splice: { kind: 'charm', gives: { shell: 4, power: 2 }, name: ['Rope Splice', '綱の継ぎ目', '缆绳接头'], note: ['Covered for 4 in every round. Power +2.', '毎ラウンド、守り+4。力+2。', '每回合自带 4 点防护，力量 +2。'] },
  keephook: { kind: 'charm', gives: { word: 1, mend: 6 }, name: ["Ansel's Hook", 'アンセルの掛け金', '安塞尔的挂钩'], note: ['A kept word brings one more knot. Healing +6.', '守った約束ごとに、結び目がもう1つ。回復+6。', '每次说到做到多得 1 个结，治疗 +6。'] },
  pricetag: { kind: 'charm', gives: { knots: 1, power: 3 }, name: ['Price Tag', '値札', '价签'], note: ['Eleven coins and a goose. Every fight begins with one more knot. Power +3.', '銅貨十一枚と、ガチョウ一羽。戦いのはじめに結び目+1。力+3。', '十一个铜板，外加一只鹅。每场战斗开始时多 1 个结，力量 +3。'] },
```

## look.ts, SIZES

```ts
  // Chapter 5.
  'bg-bank': [2160, 720], 'bg-workshop': [1440, 720], 'bg-bay': [2160, 720], 'bg-bridge': [2160, 720], 'bg-gate': [1440, 720],
  'n-lune': [180, 276], 'n-netta': [190, 256], 'n-joren': [180, 250], 'n-pim': [120, 180], 'n-boatman': [190, 264], 'p-lune': [360, 420],
  'f-umbrella': [170, 200], 'f-leakboat': [270, 180], 'f-oldbridge': [420, 340], 'f-halfword': [150, 130], 'f-drawer': [200, 210], 'f-oath': [420, 360],
```

## make-manifest.py

```python
# ── chapter 5 ──
place("bg-bank", 2160, "A wide lonely river bank on a pale winter morning after a flood: behind the shingle a broad calm grey river with mist, bare old willows leaning over it, one big willow at the left with driftwood and broken planks caught in its branches, a flat boulder in the middle, at the far right in the distance a bay with small wooden houses on tall legs.", "smooth pale grey river pebbles with a little snow")
place("bg-workshop", 1440, "The inside of a bridge builder's wooden workshop: on the back wall a long shelf with twelve small wooden model bridges at the left middle, big sheets of plain paper with drawings of beams, saws and planes on hooks, a low bed of folded sailcloth and an iron stove with a pot at the far left, one thick old dark weathered wooden post standing upright from floor to ceiling right of the middle, a workbench, a door with a window at the far right, winter light.", "wooden floor boards with wood shavings")
place("bg-bay", 2160, "One wide row of a small fishing village in a curved bay in winter: wooden houses standing on tall thin legs above dark water, joined by a broad wooden quay, nets hung up to dry, stacked fish baskets, moored boats, snow on the roofs, smoke from chimneys, a net mender's open stall left of the middle, high dark river water close under the quay, at the far right the first wooden pillars and ropes of a new bridge.", "broad weathered wooden quay planks with a little snow")
place("bg-bridge", 2160, "The broad deck of a brand new wooden bridge, the viewer stands on the bridge itself and looks across it. Directly behind the deck runs a sturdy new light wood railing with thick grey tarred ropes stretched along it up to tall new posts, behind the railing a very wide wild dark river in flood under a stormy evening sky. At the far left the bridge begins at a stone bank with one big old kerb stone, at the far right the bank with a road to a distant city with towers.", "new light brown bridge planks laid side by side, a little snow in the cracks")
place("bg-gate", 1440, "A deep vaulted stone hall below a city: right of the middle an enormous ancient double gate of dark wood and stone, half open, behind it wide snowy stairs lead up into pale blue light, snow has blown in over the threshold, thick empty wooden shelves along the wall at the left, long pale grey cut threads lying in the corners.", "old grey flagstones with a little snow")
folk("n-lune", (180, 276), "A strong tall young woman of twenty with sunburnt cheeks and short black curly hair tied with a cloth band, a carpenter's pencil behind her ear, a heavy cream wool jersey with rolled up sleeves, brown work trousers with leather knees, a coil of grey rope over one shoulder and a wooden mallet in her belt, a direct look.")
folk("n-netta", (190, 256), "A broad merry net mender woman of fifty with a grey-blond plait, a moss green shawl, a striped slate blue apron and a big wooden netting needle, one hand on her hip.")
folk("n-joren", (180, 250), "A thin old fisherman of eighty-five with a white chin beard, a flat brown cap, a thick dark blue jacket and one hand on his right knee, listening to it with a raised finger.")
folk("n-pim", (120, 180), "A seven-year-old village girl with two short dark plaits, a much too large oilskin coat in ochre and rubber boots, curious face.")
folk("n-boatman", (190, 264), "A sleepy young river boatman of twenty-five with a stubbly chin, a grey wool cap, a long brown coat, a leather bag and a small round bread wrapped in a cream cloth in his hands.")
face("p-lune", "Portrait of a strong young woman of twenty with sunburnt cheeks and short black curly hair tied with a cloth band, a carpenter's pencil behind one ear, a heavy cream wool jersey. Direct, open look, the beginning of a smile.", "n-lune")
foe("f-umbrella", (170, 200), "An old borrowed umbrella that has come alive and walks: a half closed patched dark blue cloth canopy like a ragged cloak, two small shy button eyes in the shade of its rim, two bent wires like thin bird legs with little shoes, the wooden crook handle on top like a curl of hair.", align="bottom")
foe("f-leakboat", (270, 180), "A small old wooden rowing boat that has come alive and drags itself along on its two oars like on crutches, a hole in its side from which water runs like a tear, two knothole eyes at the bow, river weed.", align="bottom")
foe("f-oldbridge", (420, 340), "A huge broken piece of an old wooden bridge that has come alive and rises out of the water like a tired giant: long dark weathered beams as shoulders and arms, broken posts like a crown, a face of two dark gaps between the planks, torn grey ropes and river weed hanging down, water running off. Sad and faithful, not frightening.", align="bottom")
foe("f-halfword", (150, 130), "A little floating creature made of one short piece of pale grey cord whose end is cut off cleanly, curled up like a small bird, with one single button eye and an open mouth as if it had been interrupted.")
foe("f-drawer", (200, 210), "A stubborn old wooden cabinet of drawers that has come alive and stands on four short bent legs, all drawers shut tight, one brass keyhole like a squinting eye and a brass handle like a tight closed mouth.", align="bottom")
foe("f-oath", (420, 360), "A gigantic soft heap of thousands of cut cords and loose knots in pale grey, cream, slate blue and moss green, piled up into the shape of a stooping figure with many long rope arms, held together by one single thicker old brown cord wound round its middle, two hollow dark places for eyes. Lost and gentle, not frightening.", align="bottom")
```

## chapters.ts, check-story.mjs

- `CHAPTERS` gets `CHAPTER5`. Chapter 4 ends with `{ go: 'bank', at: 200 }`; chapter 5 ends at the right edge of `gate` with `{ end: true }`, to be replaced by the first place of chapter 6.
- `bg-archive` (chapter 4) is used again for `archive5`, darker.

## For chapter 6

- Kept words of this chapter: `bakerletter`, `bridgename`; also `doranWord`, `piriWord`, `letter5`, `name5`.
- Pell has said he will deliver the letter "when we are back". It must be read under the round window in the attic.
- Corvin tried to cut the red cord once. It could not be cut, because it is not his promise.
- Iori has told the cut cords below the archive she will fetch them home (only with `oathcalm`).
