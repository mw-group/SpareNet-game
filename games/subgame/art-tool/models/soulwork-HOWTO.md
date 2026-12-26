# 魂系的怪：从任务单到装进游戏

写给接手做怪的线程（07，12-26 23:00）。下面的命令都在 iMac 上，用 Desktop Commander 跑；`device_bash` 可以读和写文件，但删不掉东西，**git 不能用它跑**（会留下删不掉的锁）。先进到 `games/subgame/art-tool`，再 `export PATH=$HOME/.local/bin:/opt/homebrew/bin:$PATH`。

## 一，任务单

- 身体：`models/soulwork-batch2.py`，一只怪一段 `brief(名字, 是谁和样子, 在哪里看见, 面数, 骨架和动作, 样张, 参考)`。改完 `python3 soulwork-batch2.py`，写出 `sw-名字.json`。
- 出招：照 `models/soulwork-foundryfoes.py` 的样子另写一个文件（低盘的可以叫 `soulwork-lowfoes.py`），`python3 soulwork-lowfoes.py paving`，写出 `sw-moves-paving.json`。**身体收下、进了 `models/` 以后才写得出来**，因为它把那副骨架和脚本当参考带过去。
- 出招要写清：长度、HIT 几秒到几秒、STEP 几米从几秒到几秒、预备的姿势停在几秒到几秒不动、打在脚前几米、从哪个姿势开始、停在哪个姿势。时间和步子抄 `soulwork/content/foes.ts`。游戏推着人走，动作里 root 不动。
- 每只都要有：`notice`、每一招、`hurt`、`open`（停在最后）、`killed`（接 open 的最后）、`rise`、`die`。

## 二，排队和跑

- `build/answer-isle/pool3.mjs` 一个队同时三件，`pool2.mjs` 两件，`pool1.mjs` 一件，都读同一个 `queue.txt`。**02 请另抄一份自己的文件夹和队**（例如 `build/x/low/`，把 `pool1.mjs` 抄过去；里面的 `/../../model.mjs` 要指得到 `art-tool/model.mjs`），不要用我的 `queue.txt`，不然我的工人会把您的拿走。
- `queue.txt` 一行一件：`sw-paving`；重做写 `sw-paving|哪里不好，要怎样`，全在一行里，不能有竖线。
- 开工：`nohup node pool1.mjs > pool1.out 2>&1 < /dev/null &`。进度看 `pool.log`，有 `done 名字 0` 才算完；**没写 done 以前文件还会变，不要拿**。一件 15 到 40 分钟。空等一小时工人自己走。
- 同一个名字不能同时跑两次。要中途停，只停自己开的那三个进程（pool、model.mjs、codex），按进程号停。
- 余额：`node build/x/quota.mjs`，每件前后看。身体或出招一次约 1% 到 1.5%。
- `ioclasscount IOSurfaceRootUserClient` 超过 700 就停，告诉 00（上限 1020，过了 Blender 全都开不了）。

## 三，收

1. 看 `build/codex-model/名字/out/notes.md` 和 `sheet.png`。它自己写的毛病多半是真的。
2. `node faces.mjs build/codex-model/名字/out/名字.glb`：面数，藏在里面的面应该是 0。
3. 自己另拍，不要只信样张：`view/look.mjs` 在云上的容器里跑（把 `view/` 抄过去，`npm i three@0.170`，模型放 `view/m/`），用法写在文件头。**先看背影和黑影**：`BLACK=1 node look.mjs pose sw-paving a.jpg 2.6 1,17 stoops:0.3:180 stoops:0.3:90 stoops:0.3:215`。再看每一招的预备和打中两个时刻。`reach` 量打到多远，跟 `foes.ts` 对。
4. 收下并存进 git：`zsh build/answer-isle/keepsw.sh "魂系：……" 名字 …`，抄进 `models/名字/`，也抄进 `build/sw-third/`。只存自己的路径，说明写中文。
5. 把出招并进身体：`node clips.mjs build/sw-third/sw-paving.glb build/x/a.glb build/codex-model/sw-moves-paving/out/sw-moves-paving.glb`，再抄回 `build/sw-third/sw-paving.glb`。它照骨头的名字对，会删掉多余的关键帧，大约小一半。说有 STEP 的就先过一遍 `build/x/guide/linear.mjs 进 出`。
6. 告诉 10：文件、段名、几个循环、哪些网格要显隐。10 装、登记、打包，我们不碰。

## 四，踩过的坑

- **第一遍出来的往往是个普通人**：头发整齐，背带，靴子。任务单里现在写了，还是要先看背影。从头到背要不对称，脸也不能是一张平常的脸。
- 布料会长出又长又白的亮条，像湿皮子：`DULL` 那段一定要在。
- 重做时先写"哪些一点都不许动"（骨架、动作、大小），再按 1) 2) 3) 写哪里、几厘米、像什么。写数字，第二遍多半就过。只说"更好看"没有用。
- 骨架没变，身体重做和出招可以同时跑。
- 脚要照怪走路的速度往后退，不然在游戏里打滑：任务单里写明 `planted feet travel backwards at exactly … m/s`。
- 两个人的怪（轮着背的）我写成一副骨架，名字前加 `a-`、`b-`，不超过 46 根骨头。先试身体，再写出招。
- 大怪身体大约要 40 分钟。背上的山 `hill` 是 root 的孩子，靠动作跟着胸口走，倒下时才滑得下来。第一遍先给 00 看。
