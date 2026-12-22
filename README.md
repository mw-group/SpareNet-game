# SpareNets Game

一句话生成游戏的服务（game.sparenets.com）。

- `engine/api/`：中间引擎的接口定义，一个核心（core.ts）加按游戏类型分的模块。游戏代码只依赖这里。
- `examples/`：用接口写的示例游戏，用来检验接口。
- `docs/`：设计说明。

现在的阶段：中间引擎接口第 0 版（核心、平台跳跃、格子）。底座（Cocos 4）的实现还没有写。
