# Nendory App（iOS / Android）

网站外面的一层薄壳，包名 `group.metaware.nendory`。页面和游戏都来自网站，所以新游戏上架不用发新版 App。

## 壳负责什么

- 开场页、网页打不开时的重试页
- 链接分流：站内和登录页留在壳里，其它网站、邮件、电话交给手机
- Android 返回键：全屏时先退出全屏，否则网页后退，没有可退的就离开 App
- 游戏全屏时隐藏系统栏，并按游戏的横竖屏转屏
- 网站还没公开期间的访客用户名和密码输入框
- 广告和内购的消息接口已留好，现在一律回答“未接通”

网页和壳之间的消息见 `lib/bridge.dart`，网页那一侧在 `web/src/pages/player.tsx`。

## 运行

先开好一个 iOS 模拟器（`open -a Simulator`）或 Android 模拟器，然后：

```
./run.sh                 # 打开 https://nendory.com
./run.sh local-ios       # iOS 模拟器，连本机网站（先在 ../web 里 npm run dev）
./run.sh local-android   # Android 模拟器，连本机网站
./run.sh check           # 只做代码分析和单元测试
```

第一次运行时脚本会用本机的 Flutter 生成 `ios/` 和 `android/` 两个目录，再由 `tool/platform.dart` 写入应用名、联网权限、启动底色和占位图标。这两个目录生成后要提交进 git。

## 状态

- 已验证：代码分析、单元测试、从干净目录用 run.sh 生成工程、Linux 上编译 Android 调试安装包（Flutter 3.50.4）。
- 未验证：iOS 编译、任何模拟器或真机上的运行。
- 没做：Cocos 原生运行库和热更新包、广告（AdMob）、内购、推送、正式图标（现在是纯色占位）。
