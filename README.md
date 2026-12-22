# SpareNets Game

一句话生成游戏的服务（game.sparenets.com）。

- `engine/api/`：中间引擎的接口定义，一个核心（core.ts）加按游戏类型分的模块。游戏代码只依赖这里。
- `engine/cocos/`：接口在 Cocos 4 上的实现（底座）。只有这里会 import 引擎。类型检查和构建都要在 Cocos 工程里做。
- `examples/`：用接口写的示例游戏，用来检验接口。
- `docs/`：设计说明。

现在的阶段：核心和平台跳跃模块的 Cocos 实现已写完，用 `examples/jump.ts` 在无界面浏览器里跑通（键盘和手机触屏）。格子模块的实现用 `examples/slide.ts`（2048 玩法）跑通（键盘和触屏滑动）。

## 怎么构建一个游戏

```
COCOS_CLI=<cocos-cli 目录> node tools/build.mjs examples/jump.ts
```

结果在 `dist/jump/`，是可以直接放到网上的网页版。第一次约 20 秒，之后约 16 秒。

- 需要从源码装好的 cocos-cli（默认找 `.tools/cocos-cli`）。Linux 上没有显示器时脚本自动套 `xvfb-run`。
- 游戏只能 import `engine/api`，import 别的东西脚本会拒绝构建。
- 图片和声音放在游戏文件旁边的 `<名字>.assets/` 目录里，或用 `--assets` 指定。
- 中间文件在 `.work/`，不进仓库。
