# SpareNets Game

一句话生成游戏的服务（game.sparenets.com）。

- `engine/api/`：中间引擎的接口定义，一个核心（core.ts）加按游戏类型分的模块。游戏代码只依赖这里。
- `engine/cocos/`：接口在 Cocos 4 上的实现（底座）。只有这里会 import 引擎。类型检查和构建都要在 Cocos 工程里做。
- `examples/`：用接口写的示例游戏，用来检验接口。
- `docs/`：设计说明。

现在的阶段：核心和平台跳跃模块的 Cocos 实现已写完，用 `examples/jump.ts` 在无界面浏览器里跑通（键盘和手机触屏）。格子模块的实现用 `examples/slide.ts`（2048 玩法）跑通（键盘和触屏滑动）。

## 怎么用一句话生成游戏（第一版，只生成程序）

第一次先装依赖（Anthropic 官方 SDK 和 TypeScript，装在本目录的 `node_modules/`）：

```
npm install
```

然后：

```
node tools/generate.mjs "一句话描述游戏" --name 名字
```

- 结果在 `games/名字/main.ts`，同目录的 `gen.json` 记录每次调用的 token 数和花费。
- key 从 `~/keys/game-anthropic.key` 读，不会打印。
- 模型默认 `claude-opus-5-5`，用环境变量 `GAME_MODEL` 可以换。
- 生成后自动检查：只能 import 引擎接口、不能用浏览器全局对象、TypeScript 类型检查。不通过会把错误发回给模型改，最多改两轮。
- 现在不生成图片和声音，游戏用形状和文字来画。

## 在本机装构建工具（只需一次）

```
node tools/setup-cocos.mjs
```

- 从 GitHub 下载固定版本的 Cocos 命令行工具、Cocos 4 引擎和网页模块，安装它们的 npm 包并编译。
- 全部装在本目录的 `.tools/` 里（不进 git），约 2.2 GB。Linux 上实测 4 分 37 秒。
- 需要 Node.js 22 以上、git、npm。中途失败可以重新运行，已完成的步骤会跳过。
- 卸载：删掉 `.tools` 文件夹。

装好后构建和试玩：

```
node tools/build.mjs games/名字/main.ts
node tools/play.mjs 名字
```

`play` 只在本机 127.0.0.1 上开一个网页服务，浏览器打开它打印的地址即可，按 Ctrl+C 停止。

## 怎么构建一个游戏

```
COCOS_CLI=<cocos-cli 目录> node tools/build.mjs examples/jump.ts
```

结果在 `dist/jump/`，是可以直接放到网上的网页版。第一次约 20 秒，之后约 16 秒。

- 需要从源码装好的 cocos-cli（默认找 `.tools/cocos-cli`）。Linux 上没有显示器时脚本自动套 `xvfb-run`。
- 游戏只能 import `engine/api`，import 别的东西脚本会拒绝构建。
- 图片和声音放在游戏文件旁边的 `<名字>.assets/` 目录里，或用 `--assets` 指定。
- 中间文件在 `.work/`，不进仓库。

## 网站（第一版，数据是示例）

```
cd web
npm install
npm run dev
```

浏览器打开 http://127.0.0.1:37820/ 。只在本机能访问，按 Ctrl+C 停止。

- 玩家前台 `/`、`/browse`、`/rank`、`/g/游戏名`；创作台 `/studio`；公司管理台 `/admin`。
- React 19 + Tailwind 4 + lucide 图标，Vite 开发服务器。默认黑色主题，中日英三种语言。
- 列表里的数据都在 `web/src/data.ts`，是示例。只有 meteor 是真游戏：先在上一级目录构建好 `dist/meteor`，游戏页里就能玩。
- 登录、生成、扣额度、审核还没有接后端。

