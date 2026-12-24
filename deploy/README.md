# 部署到 Cloudflare

三个 Worker，各管一件事：

| 目录 | 名字 | 做什么 | 地址 |
|---|---|---|---|
| `site/` | sparenets-game-site | 网站页面（`web/dist`）和接口（`server/app.ts`），上线前要输密码 | nendory.com |
| `play/` | sparenets-game-play | 运行游戏，联机房间（`/net/`），给游戏的广告设置（`config.json`）；不带登录和付款 | 买域名之前用免费的 workers.dev 地址 |
| `builder/` | sparenets-game-builder | 从队列取任务，在容器里编译游戏 | 没有对外地址 |

用到的资源：R2 桶 `game-projects`（私有，工程文件）、`game-builds`（编译好的游戏），队列 `game-jobs`，D1 数据库 `game-db`。

## 数据怎么放

- `game-projects/blobs/<sha256>`：文件内容，相同内容只存一份。
- `game-projects/games/<游戏>/<版本>.json`：这个版本由哪些文件组成，`{ "files": { "main.ts": "<sha256>", "assets/a.png": "<sha256>" } }`。
- `game-projects/games/<游戏>/<版本>.build.json`：编译状态。`state` 是 `building`、`ready` 或 `failed`；`seconds` 是用掉的容器秒数，扣费用；`fault` 说明失败原因在游戏代码（`game`）还是我们这边（`service`）。
- `game-builds/<游戏>/<版本>/…`：编译结果，写好后不再改。
- `game-builds/<游戏>/current`：内容是现在发布的版本号。发布和回退只改这一个文件。

网站要编译一个版本：先存好前两项，再往队列 `game-jobs` 发 `{ "game": "...", "version": "..." }`。游戏和版本名只能用小写字母、数字和 `-`。

## 联机房间

规则和协议在 `server/rooms.ts`，本机开发服务器（`server/relay.ts`）和线上（`play/src/net.ts`）用的是同一份。线上每个房间是一个 Durable Object，只存在内存里，人走光就结束。重新发布 `play/` 会断开正在进行的对局。

用量：现在引擎用 HTTP，每个玩家每秒最多 20 次请求。免费额度是整个账号每天 10 万次，和 sparenets.com 共用，两人连续对战约 40 分钟就用完。`/net/socket` 是省请求的 WebSocket 入口，线上已经有，引擎还没有用。对外开放之前，引擎要改用它，或者开通 Workers Paid。

## 广告

设置写在 `web/.env.local`（格式见 `web/.env.example`），发布时网站、游戏和 `ads.txt` 都跟着它。没有这个文件就没有广告。改了以后运行 `node release.mjs --site`，游戏不用重新编译。密码保护打开时，Google 读不到 `ads.txt`。

## 本机测试（不需要登录，不碰 Cloudflare）

```
cd deploy && npm install
npm run check
npm test               # 网站、游戏运行和联机；要先在 web/ 里 npm run build
npm run test:builder   # 编译服务；要先启动 Docker
```

## 发布网站和游戏

一条命令，重复运行也安全。它会建好桶 `game-builds` 和数据库 `game-db`、写入首发游戏、发布 `play/` 和 `site/`、让你输入访问用的用户名和密码，再编译并上传游戏：

```
cd deploy && node release.mjs
```

`wrangler` 用 `deploy/` 里装的，没有就用 `portal/` 里的，登录是同一个。在终端里运行时会问访问用的用户名和密码；不在终端里运行时不问，网站保持关闭，要另外在 `deploy/site` 里运行 `wrangler secret put GATE_USER` 和 `GATE_PASS`。

游戏只在自己的文件或引擎改过时才重新编译，内容和线上相同就不再上传，所以中断后重跑会接着做。

只更新网站用 `node release.mjs --site`。它会把 `database_id` 写进 `site/wrangler.jsonc`（不是密钥，要提交）。

没设密码时网站一律回答 503，不会意外公开。正式开放时把 `site/wrangler.jsonc` 的 `GATE` 改成 `off` 再发布。

本机编译好的游戏（`dist/<游戏>`）用 `node upload.mjs <游戏>` 上线，全部传完才切换到新版本。脚本、模型、WAV 等文件先压缩好再上传，因为 Cloudflare 不会自动压缩 `.bin` 和 `.wav`。

## 发布编译服务

需要 Workers Paid 和 Docker，网站接上生成功能之前用不到：

```
npx wrangler r2 bucket create game-projects
npx wrangler queues create game-jobs
(cd builder && npx wrangler deploy)
```

引擎（`engine/`）或 `tools/build.mjs` 改了以后，要重新发布 `builder/`，线上编译才会用新版本。

## 还没定或没做的

- 发布时会自动给线上已有的表补上 `schema.sql` 里新增的列和新表（`shared/migrate.mjs`）。改名、删除或修改已有的列不会处理，要另外写步骤。
- 银行卡充值：在 `deploy/site` 里用 `wrangler secret put` 放 `STRIPE_KEY`（Stripe 的 secret key）和 `STRIPE_NOTICE_SECRET`（webhook 签名密钥）后开通，不放就显示“尚未开通”。通知地址 `https://nendory.com/api/pay/notice`；密码保护打开时 Stripe 的通知进不来，充值要等作者从付款页回到网站时才到账。
- 生成任务（`gen/worker.ts`）的线上运行：需要 Workers Paid，还没做。
- 素材上传：接口还没有。头像存在 D1 里，不需要 R2。
- 线上第一个管理员：登录一次以后，要在 D1 里把他的 `role` 改成 `admin`。

- 游戏运行域名：买好以后在 `play/wrangler.jsonc` 加 `routes`，把 `workers_dev` 改成 `false`。
- 网站还不能发起编译：接上生成功能时，在 `site/wrangler.jsonc` 加上桶 `game-projects` 和队列 `game-jobs`。
- 游戏运行地址没有密码：浏览器不允许在内嵌页面里弹密码框。不能被搜索引擎收录，也只能嵌在我们的网站里，但知道地址的人可以直接打开。
