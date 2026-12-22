# SpareNets Game

一句话生成游戏的服务（game.sparenets.com）。

- `engine/api/`：中间引擎的接口定义，一个核心（core.ts）加按游戏类型分的模块。游戏代码只依赖这里。
- `engine/cocos/`：接口在 Cocos 4 上的实现（底座）。只有这里会 import 引擎。类型检查和构建都要在 Cocos 工程里做。
- `examples/`：用接口写的示例游戏，用来检验接口。
- `docs/`：设计说明。

现在的阶段：核心和平台跳跃模块的 Cocos 实现已写完，用 `examples/jump.ts` 在无界面浏览器里跑通（键盘和手机触屏）。格子模块的实现用 `examples/slide.ts`（2048 玩法）跑通（键盘和触屏滑动）。

## 怎么构建一个游戏（目前是手工步骤）

1. 用 cocos-cli 建一个 2D 工程，把引擎自带的空 2D 场景放到 `assets/main.scene`。
2. 把 `engine/api`、`engine/cocos` 拷到工程的 `assets/engine/`，游戏文件拷成 `assets/game/main.ts`。
3. `cocos build --platform web-mobile`。Linux 上要套一层 `xvfb-run`。
