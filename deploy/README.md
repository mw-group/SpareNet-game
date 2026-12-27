# 部署到 Cloudflare

三个 Worker，各管一件事：

| 目录 | 名字 | 做什么 | 地址 |
|---|---|---|---|
| `site/` | sparenets-game-site | 网站页面（`web/dist`）和接口（`server/app.ts`），上线前要输密码 | nendory.com |
| `play/` | sparenets-game-play | 运行游戏，联机房间（`/net/`），围观直播（`/live/`），关口（`/gate/`），给游戏的设置（`config.json`）；不带登录和付款 | 买域名之前用免费的 workers.dev 地址 |
| `builder/` | sparenets-game-builder | 生成服务：在容器里跑完整的生成流程（`gen/`），包括编译 | 没有对外地址 |

用到的资源：R2 桶 `game-projects`（私有，工作台里每个游戏的工程文件）、`game-builds`（编译好的游戏），D1 数据库 `game-db`。

## 数据怎么放

- `game-projects/studio/<游戏>/<路径>`：一个工作台游戏的全部文件，`.gen/` 里是生成过程的记录。
- `game-builds/<游戏>/<版本>/…`：编译结果，写好后不再改。
- `game-builds/<游戏>/current`：内容是现在发布的版本号。发布只改这一个文件。
- `game-builds/.engine/<引擎哈希>.js`、`.m.js`、`.m0.js` 到 `.m11.js`、`.mixes.json`：游戏共用的引擎文件（原样的、改短名字的、12 份重混淆的和它们的清单）。没有任何地址能直接取到，只由关口凭通行证给。对照表 `<引擎哈希>.m.json`、`.m<n>.json` 只留在本机，不上传。

## 生成服务

1. 网站把任务写进 D1 的 `jobs`，再叫醒 `builder`（service binding，没有公网地址）。另外每 5 分钟检查一次有没有漏掉的任务。
2. `builder` 启动一个容器，运行 `gen/hosted.ts`，把排队的任务一个个做完。约 90 秒没有新任务，容器自己退出，不再计费。同时只有一个容器。
3. 容器没有外网，也没有任何密钥。它只能访问三个内部地址，都由 `builder/src/index.ts` 回答：`gen.internal`（数据库和两个桶）、`anthropic.internal`、`openai.internal`（转给模型服务，密钥在这一步才加上）。

容器放在北美，因为模型服务会拒绝来自亚洲部分地区的请求。没有 `ANTHROPIC_API_KEY` 时任务一直排队；没有 `OPENAI_API_KEY` 时游戏用图形画，不生成图片。

## 联机房间

规则和协议在 `server/rooms.ts`，本机开发服务器（`server/relay.ts`）和线上（`play/src/net.ts`）用的是同一份。线上每个房间是一个 Durable Object，只存在内存里，人走光就结束。重新发布 `play/` 会断开正在进行的对局。

用量：现在引擎用 HTTP，每个玩家每秒最多 20 次请求。免费额度是整个账号每天 10 万次，和 sparenets.com 共用，两人连续对战约 40 分钟就用完。`/net/socket` 是省请求的 WebSocket 入口，线上已经有，引擎还没有用。对外开放之前，引擎要改用它，或者开通 Workers Paid。

## 围观直播

规则和协议在 `server/shows.ts`，本机开发服务器和线上（`play/src/live.ts`）用的是同一份。不传视频，只转发画面数据。线上每场直播是一个 Durable Object，只存在内存里，玩家停止或 15 秒没有发送就结束。重新发布 `play/` 会断开正在进行的直播。

用量：玩家每秒最多约 15 次请求，播一小时约 5.4 万次，每次都同时算一次 Worker 请求和一次 Durable Object 请求。观看的人每次进入只算一次。

## 关口和游戏内容

规则在 `server/gate.ts`，本机开发服务器和线上（`play/src/index.ts`）用的是同一份。每天日本时间 0:00 有一次定时任务，换签名密钥、清理旧记录。

主密钥 `GATE_MASTER` 由本人在 `deploy/play` 里用 `wrangler secret put GATE_MASTER` 放一次，以后不能换。没有它，`node release.mjs` 会在改动线上之前停下；`--site` 可以照常发布，这时游戏的设置里不写关口地址。

有 `content/` 的游戏，关卡等内容在编译时放进 `.data/content/<游戏>.json`。`upload.mjs` 把它按版本写进 D1 的 `game_content`，然后才切换到新版本，并把这款游戏的级别从“无”“弱”改成“中”（“强”不动）。内容改了就是新版本。

## 引擎由关口下发

上架的游戏包里不带引擎，页面向关口要通行证再取引擎（`docs/引擎保护方案.md`）。关口平时发重混淆的那几份，每周换一份；这几份启动时要关口放行，所以关口连不上时游戏打不开。

打引擎文件要用一个不进仓库的工具，每台电脑装一次：`npm i --prefix .tools/obfuscator javascript-obfuscator@5.12.3`（在仓库根目录）。

`release.mjs` 的顺序：

1. 只在本机：打引擎文件，打不带引擎的游戏包（放在 `.work/online/`，和 `dist/` 分开），用 `tools/enginecheck.mjs` 在无界面浏览器里逐款检查。有一款不过，线上什么都不动。通过的会记下来，重跑不再检查。
2. 发布 `play/`、网站、数据库。
3. 上传引擎文件，把各份混淆版的对照表写进 D1 的 `game_engine_names`（只给后台还原报错用，没有接口往外发），像游戏一样向线上关口取一次，并确认直接取不到。不通就停下，游戏不换。
4. 逐款上传游戏并切换。

`node release.mjs --prepare` 只做第 1 步，不需要登录，可以提前跑。

引擎有版本号（`tools/engine-versions.json`，`node tools/engine-version.mjs` 看各版各有几款）。引擎改了，已经上架的游戏不重打，继续用自己那一版。只有这些游戏会用现在的引擎重打并重查：自己的文件改过的、没有合格的包的、点名升级的。

```
node release.mjs --upgrade meteor,hyakki
node release.mjs --upgrade all
```

`.work/online/.engine/` 里旧版引擎的文件做不出第二次，不要删；少了的话，用那一版的游戏会换成现在的引擎重打。

回退，从轻到重：

- 后台设置 `gate_engine_form` 改成 `names`（只改短名字，没有重混淆和启动时的放行检查）或 `plain`（给原样的引擎文件），或 `gate_engine_pass` 改成 `off`（不看通行证）。马上生效。
- `node release.mjs --engine-inside`：发布带引擎的游戏包，和以前一样。

线上只留每款正在用的版本，旧版本要本人说了才删，删了不能恢复：`node clean.mjs` 只列清单，`node clean.mjs --delete` 才删。它不碰名单以外的游戏、数据库和本机文件。2026-12-27 23:59 删过一次（376 个旧版本），所以退不回第 10 次发布以前的包，只能用上面的办法。

线上生成的游戏（`builder/`）也不带引擎，草稿和上架的一样向关口取。容器镜像里只放引擎的清单（`builder/.engine/<哈希>.json`，发布时自动放，不进仓库），不放引擎文件和对照表。`--builder` 发布时先在本机打好这一版引擎、编号、上传并向线上关口取一次，通了才换镜像。镜像里编译出来的引擎和清单对不上时，镜像做不出来，发布停下。换镜像之前生成的游戏还带着引擎，照常能玩，重新生成一次就换成新的。

旧的引擎文件不要手工删：还在用它的游戏会打不开。`clean.mjs` 会先看所有游戏和生成服务在用哪几版。

## 广告

设置写在 `web/.env.local`（格式见 `web/.env.example`），发布时网站、游戏和 `ads.txt` 都跟着它。没有这个文件就没有广告。改了以后运行 `node release.mjs --site`，游戏不用重新编译。`ads.txt` 不经网站密码，Google 可以读到。

## 本机测试（不需要登录，不碰 Cloudflare）

```
cd deploy && npm install
npm run check
npm test               # 网站、游戏运行和联机；要先在 web/ 里 npm run build
npm run test:builder   # 生成服务，用不花钱的替身模型；要先启动 Docker，并跑过 node release.mjs --builder --prepare
```

## 发布网站和游戏

一条命令，重复运行也安全。它会建好桶 `game-builds` 和数据库 `game-db`、写入首发游戏、发布 `play/` 和 `site/`、让你输入访问用的用户名和密码，再编译并上传游戏：

```
cd deploy && node release.mjs
```

`wrangler` 用 `deploy/` 里装的，没有就用 `portal/` 里的，登录是同一个。在终端里运行时会问访问用的用户名和密码；不在终端里运行时不问，网站保持关闭，要另外在 `deploy/site` 里运行 `wrangler secret put GATE_USER` 和 `GATE_PASS`。

游戏只在自己的文件改过或点名升级时才重新编译，内容和线上相同就不再上传，所以中断后重跑会接着做。

只更新网站用 `node release.mjs --site`。它会把 `database_id` 写进 `site/wrangler.jsonc`（不是密钥，要提交）。

没设密码时网站一律回答 503，不会意外公开。正式开放时把 `site/wrangler.jsonc` 的 `GATE` 改成 `off` 再发布。

本机编译好的一款游戏（`dist/<游戏>`，带引擎）可以用 `node upload.mjs <游戏>` 单独上线；不带引擎的加 `--dir ../.work/online/<游戏>`，有内容的再加 `--content ../.data/content/<游戏>.json`。全部传完才切换到新版本。脚本、模型、WAV 等文件先压缩好再上传，因为 Cloudflare 不会自动压缩 `.bin` 和 `.wav`。

上传有两条路。运行过 `node set-key.mjs`（由本人在终端里输入 R2 密钥，只能读写 `game-builds` 这一个桶）的电脑走 R2 的 S3 接口，不受下面的限制。没有密钥时用 `wrangler`，它受账号每 5 分钟 1,200 次请求的限制，所以每秒只传 3.5 个文件。密钥存在 `~/.sparenet/r2-game-builds.json`，不在仓库里。

## 发布生成服务

需要 Workers Paid，本机要启动 Docker：

```
node release.mjs --site --builder
```

第一次发布之后，在 `deploy/builder` 里放密钥：`wrangler secret put ANTHROPIC_API_KEY` 和 `wrangler secret put OPENAI_API_KEY`。

`engine/`、`gen/`、`prompts/`、`server/` 或 `tools/build.mjs` 改了以后，要加 `--builder` 重新发布，线上生成才会用新版本。正在做的任务最多有 30 分钟时间做完。

## 还没定或没做的

- 发布时会自动给线上已有的表补上 `schema.sql` 里新增的列和新表（`shared/migrate.mjs`）。改名、删除或修改已有的列不会处理，要另外写步骤。
- 银行卡充值：在 `deploy/site` 里用 `wrangler secret put` 放 `STRIPE_KEY`（Stripe 的 secret key）和 `STRIPE_NOTICE_SECRET`（webhook 签名密钥）后开通，不放就显示“尚未开通”。通知地址 `https://nendory.com/api/pay/notice` 不经网站密码，只认 Stripe 的签名。
- 给 App 发通知：在 `deploy/site` 里运行 `wrangler secret put FIREBASE_SERVICE_KEY < 服务账号文件.json`（Firebase 的服务账号 JSON，整份），由本人放。不放时管理页显示“还没开通”。
- 素材上传：接口还没有。头像存在 D1 里，不需要 R2。
- 线上管理员：`server/config.ts` 的 `SUPER_ADMINS` 里的账号，登录后自动成为超级管理员。
- 游戏运行域名：买好以后在 `play/wrangler.jsonc` 加 `routes`，把 `workers_dev` 改成 `false`。
- 游戏运行地址没有密码：浏览器不允许在内嵌页面里弹密码框。不能被搜索引擎收录，也只能嵌在我们的网站里，但知道地址的人可以直接打开。
