# Guide for the game threads

The site is Nendory (local: http://127.0.0.1:37820). Each game lives in `games/subgame/<id>/` and is written in
TypeScript against `engine/api` only. P02-Game-00 looks at every game and lists it on the site. P02 owns
`engine/ tools/ web/ server/ docs/`.

## 1. Rules (the user's, no exceptions)

- Work only in your own folder `games/subgame/<id>/`, plus your list in `art-tool/manifests/` and your brief in
  `art-tool/sound/briefs/`. An engine fault or wish goes to P02, a tool fault to P02-Game-00.
- Nothing is pushed or published. Every finished piece is committed at once, locally, only your own paths
  (`git commit -m "…" -- <paths>`), message in Chinese, no word about AI. If `.git/index.lock` exists, wait and try again.
- No installs or downloads. No paid services, no API keys: never read `~/keys`, never run `tools/generate.mjs`.
  Pictures and sounds come from Codex through our tools, which use the user's subscription.
- No screen control, no screenshots, no windows on his screen (Blender only with `-b`). Do not stop his processes,
  his `npm run dev` above all. Do not route project files through the Claude cloud's shared folder.
- Only the genre may be known. Places, people, names, levels, numbers, music and look are ours. Search the web once
  for each title. No real brands, teams or persons.
- Code comments in English. Player texts in en, ja and zh, each written by itself, not translated word by word.
- No shaking, trembling, blinking or fast swaying: it tires the user's eyes. No camera shake.
- No gambling, no paid items, no blood. No emoji in the interface.

## 2. Work on the Mac

- Desktop Commander `start_process` is the Mac shell; at most about 170 s a call, longer jobs with `nohup … &` and a log.
  `export PATH=/Users/vinson/.nvm/versions/node/v24.11.1/bin:$HOME/.local/bin:$PATH`
- Ten threads share this Mac: put `nice -n 10` before builds, Blender and long scripts, build only your own game,
  bake at full quality only once at the end, and play-test in the cloud, not on the Mac.
- Type check: `node_modules/.bin/tsc --noEmit -p .` (look at the lines about your folder)
- Build: `node tools/build-all.mjs <id>` → `dist/<id>`, http://127.0.0.1:37820/play/<id>/
  `node tools/stale.mjs` shows builds made with an older engine.
- Manual: `manual.json` (en, ja, zh) → `node tools/manual.mjs <id>`; cover: `cover.png`.
- Fonts: `fonts.json` → `node tools/fonts.mjs games/subgame/<id>` after every change of texts; read its "NOT in this font" lines.
- Pictures: `node games/subgame/art-tool/draw.mjs --game <id> --only a,b --wait` (first come, first served; up to six games draw at once, each game one run at a time, four pictures of it at once; the user has quota enough, so give the whole list in one run).
- Heavy work takes turns, or the owner's Mac becomes slow for him (load 115 and full swap at 19:58 on 12-23): start every Blender run, sound render and long check with `node games/subgame/art-tool/heavy.mjs <command> [arguments]` (two at once on the whole machine, low priority, waits by itself). One short job per turn: put the loop outside of it, not inside. Look at a game in the cloud browser, not on the Mac. Build only when there is something to look at.
- Sounds: `art-tool/sound/README.md`; brief → `compose.mjs` → `install.mjs`.
- **ALL new 3D models are made by Codex** (the user, 12-24 01:51 JST: "以后3d模型都让codex 去弄"), with `art-tool/model.mjs`: sculpted, one
  continuous surface, painted texture, never boxes and balls stacked by a script of your own. Samples and budgets: `bramblepost/MODELS.md`.
  The older scripts in `art-tool/blender` stay only for the games that already use them.
- Models: `docs/blender-models.md`, `art-tool/blender/*.py`,
  `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P script.py`
- Engine news and the open wish list: `engine/NEWS.md`, read it before each build. Wishes go to P02 in one message
  (which game, the wished interface, how urgent); the result appears in that file, not as a reply.
- Engine: `docs/middle-engine.md` and `engine/api/*.ts`. Online play: `engine/api/net.ts`.

Good examples to read: `market-kickabout` (3D, online, menus, touch, gamepad), `bathhouse-rally` (one-finger control,
two on a phone), `paper-duel` (cards, turns, long rules), `midnight-yatai` (portrait look, buttons, fonts), `tallow-hollow` (3D world,
checkpoints, texts), `hyakki` (many figures at once), `windbend` (roads, loading in parts).

## 3. Test

Copy the build to your cloud container and play it there in headless Chrome: real clicks and swipes (hold the button
120 ms), keys, a simulated gamepad, phone sizes 390x844 and 844x390. Play to the very end, result panel included.
Rules get a script (`check-….mjs`) that proves the game can be won and is neither trivial nor unfair.
Online: two or more pages, `?lag=120&jitter=60&loss=0.2`, a reload, a guest and the host leaving; all pages must agree.
Say plainly what was not tested (real phone, real gamepad, sound by ear, real people).

## 4. What we learned

Look
- First of all the thing that matters must be seen at once: ball, hero, goal large and in contrast to the ground.
  A calm, plain ground; detail only where the eye should go. The own figure is always wholly in the picture and never
  covers what the player has to see.
- In menus one strong mark for what is chosen, the same colour for all choices. Nothing greyed that is not locked.
- Buttons and panels have material (drawn, nine-slice), titles have a font with character, particles are soft and few.
- Tell Codex the object first, then the neutral style, then "only this object, no people, no scenery". Mood words get painted.
  Look at two or three pictures of each kind before drawing the rest.
- Jointed figures: one body for all poses, only the limbs turn. Never carry a leftover time step to the next frame.

Play
- The first minute explains itself by doing. Help is short, large, for the device in the hand (`ctx.input.device`), and leaves
  as soon as the player has done it. Never punish somebody who only reads.
- Easy is really easy: a beginner succeeds in the first round. Hard can be won by a good player about one time in three.
- Every action has an answer: something moves, sounds, leaves a trace. Things in the way do something.
- Everything works with one finger, keys and gamepad, the menus too.

Sound (the user's words: the brief must say what the game needs, not talk as if to an instrument)
- Describe the place, the mood, what happens, what the player should feel and how often it is heard. No instruments, no synthesis.

Phones
- Title seen within 5 MB; music, other places and later figures afterwards (`assets.later`, `ctx.load`).
- Under about 150 draw calls and 100k triangles; script under 8 ms with the CPU slowed 4 times
  (`art-tool/build/measure/measure.mjs`). 15 minutes of play and ten changes of scene without growing memory.
- A finger covers what lies under it: keep important things away from it.

## 5. Reports

The user is written to in Chinese, short, with Japan time. To P02-Game-00 write only (messages between threads are limited to
120 a day): 1. title, place and first playable build, before the polish; 2. ready to list, with players / online / orientation /
category / one English sentence for the list, what was tested and what not; 3. when you cannot go on.

## 6. The orders

All ordered by the user on 12-23. First playable, look by 00, polish, listing.

### 01 Desk karts, then draw and guess
Sent to 01 directly.

### 02 The tower
Sent to 02 directly.

### 03 Cooking on the ferry
Sent to 03 directly.

### 04 Detective story (category story)
A snowed-in inn on the night the power fails: look through rooms, question guests, lay statements beside findings and catch the
contradiction. Three cases of about 20 minutes, built as data so that more can follow. Fair: everything needed can be found, a
script proves exactly one solution for each case, a wrong accusation costs something but never leads into a dead end, hints on
request. The writing is the heart: every guest has a voice of their own. No blood, fit for people of 12.

### 05 Formula adventure (category puzzle)
The user's own idea: chests open only with the right maths formula, the strongest weapon lies behind the hardest question. A small
dungeon adventure in which the questions are part of the action (a lock, a bridge, a spell to be completed), not a school test.
Level by school grade, from first arithmetic to upper secondary, chosen by the player. Every question is made and checked by program,
never guessed; after a mistake a short, kind explanation, and the same kind of question comes back later. Formulas set properly
(fractions, roots, powers), readable on a phone. It must differ from 02's tower: real-time movement, rooms, action.

### 06 Rice terraces (category strategy)
Tower defence in which water is the weapon: lead it downhill from terrace to terrace through channels, gates, dams and water wheels
and drive back swarms of insects that eat the rice. The water really flows, can be saved up and can run dry; rice that stands dry
suffers too. About 15 maps, and two people together on one device or online.

### 07 The island (category casual)
A small island to run: planting, fishing, repairing the pier, visitors, trading. Ten minutes a day are enough; things grow by the
clock while one is away, staying away is never punished, nothing can be bought. A quiet story in the people who come, goals for some weeks,
weather and seasons. The island visibly changes through what the player does. Decide early how saved time is kept honest.

### 08 Festival taiko (category arcade)
Hit in time with the music of a summer festival. Our own music only, composed by Codex's programs, so that the exact time of each beat is
known. 8 to 10 songs of 60 to 90 seconds in clearly different moods, three difficulties, a calm timing setting for slow Bluetooth sound,
two people side by side. FIRST make one song with its game and report: the user listens before the others are made.

### 09 Story RPG (category story)
The user: "设计一款RPG游戏 有完整的故事". A role-playing game with a complete story from beginning to end, about 3 to 4 hours: a party of three
or four people who each want something, towns, wilds, turn-based fights with a good idea of their own (not only attack and heal),
equipment, a few side stories, a turn in the middle, an ending that answers the beginning. FIRST write the story, the people and the map as
`story.md` in your folder and send the user a summary of at most 15 lines in Chinese; go on building at once with the first chapter (about
30 minutes) while he reads. The rest in chapters, each playable and committed. Saves at will, texts with a log to read back, fights that can be
sped up. A script plays the fights through: no point of the story may need grinding.

### 10 Open world action RPG (category action)
The user: "在来一款ARPG游戏 开放世界". A 3D world without borders between its parts which one may walk in any direction from the first
minute: fight in real time (light, heavy, dodge, one tool), climb, glide or ride, find things, camps, small ruins with a task, villages with people,
day and night, weather. What one sees in the distance can be reached. Something to discover about every 40 seconds of walking. First step: one region
of about 400 x 400 m with everything working (movement, fight, two kinds of enemy, one ruin, one village, map, save), at the numbers of section 4 for
phones: ground in tiles with levels of detail, things far away as simple forms, loading in parts without a halt. Agree with P02 at once what the
3D stage must be able to do. Then four or five regions with a story line of about 3 hours. Feeling comes first: running, jumping and hitting must be fun
on an empty meadow before the world is filled.

## 7. Since 20:55 on 12-23

- 01 lightens the listed 3D games for phones (windbend, blotter-rally, tidelight, paper-boats, snowball-run, saltwind, tallow-hollow)
  and rebuilds all listed games with the present engine. Whoever else needs one of these folders asks 01 first.
- 06 plays the new games as a stranger and leaves its findings in `games/subgame/<id>/outsider.md`. The maker answers in that file
  behind each point (done with commit, or why not), before saying "ready".
- A game is listed only with its cover in git and copied into the build.
- New figures made with `sculpt.py`: `save(path, true_time=True)`, else every clip lasts 1.25 times as long as written. Older figures stay as they are, their speeds were tuned by eye.
- `node games/subgame/art-tool/play/play.mjs dist/<id>` plays any build by itself and writes a report; read its "not known" lines too.
