# 部署到 Cloudflare

三个 Worker，各管一件事：

| 目录 | 名字 | 做什么 | 地址 |
|---|---|---|---|
| `site/` | sparenets-game-site | 网站页面（`web/dist`）和接口（`server/app.ts`），上线前要输密码 | game.sparenets.com |
| `play/` | sparenets-game-play | 只负责运行游戏，不带登录和付款 | 买域名之前用免费的 workers.dev 地址 |
| `builder/` | sparenets-game-builder | 从队列取任务，在容器里编译游戏 | 没有对外地址 |

用到的资源：R2 桶 `game-projects`（私有，工程文件）、`game-builds`（编译好的游戏），队列 `game-jobs`，D1 数据库 `game-db`。

## 数据怎么放

- `game-projects/blobs/<sha256>`：文件内容，相同内容只存一份。
- `game-projects/games/<游戏>/<版本>.json`：这个版本由哪些文件组成，`{ "files": { "main.ts": "<sha256>", "assets/a.png": "<sha256>" } }`。
- `game-projects/games/<游戏>/<版本>.build.json`：编译状态。`state` 是 `building`、`ready` 或 `failed`；`seconds` 是用掉的容器秒数，扣费用；`fault` 说明失败原因在游戏代码（`game`）还是我们这边（`service`）。
- `game-builds/<游戏>/<版本>/…`：编译结果，写好后不再改。
- `game-builds/<游戏>/current`：内容是现在发布的版本号。发布和回退只改这一个文件。

网站要编译一个版本：先存好前两项，再往队列 `game-jobs` 发 `{ "game": "...", "version": "..." }`。游戏和版本名只能用小写字母、数字和 `-`。

## 本机测试（不需要登录，不碰 Cloudflare）

```
cd deploy && npm install
npm run check
npm test               # 网站和游戏运行；要先在 web/ 里 npm run build
npm run test:builder   # 编译服务；要先启动 Docker
```

## 发布网站和游戏

一条命令，重复运行也安全。它会建好桶 `game-builds` 和数据库 `game-db`、写入首发游戏、发布 `play/` 和 `site/`、让你输入访问用的用户名和密码，再编译并上传游戏：

```
cd deploy && npm install && node release.mjs
```

只更新网站用 `node release.mjs --site`。它会把 `database_id` 写进 `site/wrangler.jsonc`（不是密钥，要提交）。

没设密码时网站一律回答 503，不会意外公开。正式开放时把 `site/wrangler.jsonc` 的 `GATE` 改成 `off` 再发布。

本机编译好的游戏（`dist/<游戏>`）用 `node upload.mjs <游戏>` 上线，全部传完才切换到新版本。

## 发布编译服务

需要 Workers Paid 和 Docker，网站接上生成功能之前用不到：

```
npx wrangler r2 bucket create game-projects
npx wrangler queues create game-jobs
(cd builder && npx wrangler deploy)
```

引擎（`engine/`）或 `tools/build.mjs` 改了以后，要重新发布 `builder/`，线上编译才会用新版本。

## 还没定或没做的

- 游戏运行域名：买好以后在 `play/wrangler.jsonc` 加 `routes`，把 `workers_dev` 改成 `false`。
- 网站还不能发起编译：接上生成功能时，在 `site/wrangler.jsonc` 加上桶 `game-projects` 和队列 `game-jobs`。
- 游戏运行地址没有密码：浏览器不允许在内嵌页面里弹密码框。不能被搜索引擎收录，也只能嵌在我们的网站里，但知道地址的人可以直接打开。
