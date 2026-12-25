# Nendory App（iOS / Android）

原生程序，包名 `group.metaware.nendory`。界面是 Flutter 自己画的，只有游戏本身在 WebView 里运行，所以新游戏上架不用发新版 App。

## 结构

- `lib/config.dart` 网站地址和游戏地址
- `lib/api.dart` 向网站要数据（游戏列表、单个游戏、排行榜、游玩次数）
- `lib/state.dart` 本机状态：语言、玩过的游戏，存在手机上
- `lib/texts.dart` 所有界面文字（英、日、中），画面里不写死文字
- `lib/theme.dart` 颜色和主题，`lib/widgets.dart` 各画面共用的部件
- `lib/screens/` 首页、搜索、排行、游戏页、我的、游戏画面
- `lib/links.dart` 游戏画面里的链接分流：游戏地址留在画面里，其它交给手机
- `lib/ads.dart` 广告（AdMob）：游戏之间的插屏广告和玩家自己选择看的激励广告

游戏画面按游戏的横竖屏锁定方向、隐藏系统栏，左上角有关闭按钮。

## 运行

先开好一个 iOS 模拟器（`open -a Simulator`）或 Android 模拟器，然后：

```
./run.sh                 # 打开 https://nendory.com
./run.sh local-ios       # iOS 模拟器，连本机网站（先在 ../web 里 npm run dev）
./run.sh local-android   # Android 模拟器，连本机网站
./run.sh check           # 只做代码分析和单元测试
```

第一次运行时脚本会用本机的 Flutter 生成 `ios/` 和 `android/` 两个目录，再由 `tool/platform.dart` 写入应用名、联网权限、启动底色和占位图标。这两个目录生成后要提交进 git。

## 广告

游戏自己不显示广告。游戏调用 `ctx.platform.ads.break()` 或 `reward()` 时，引擎把请求交给 App，App 用 AdMob 显示全屏广告，结束后告诉游戏继续（激励广告还告诉它有没有看完）。广告盖住画面期间游戏停住并静音。没有广告可放、或者离上一次广告不到 120 秒时，游戏立刻继续。

- 调试版（`flutter run`）用 Google 的示例广告位，永远是测试广告。正式版（release）用 AdMob 里 Nendory 两个应用的广告位 game-break、game-reward。
- 构建参数：`--dart-define=ADS=off` 关掉，`ADS=test` 强制测试广告，`ADS=live` 强制正式广告；`--dart-define=ADS_GAP=120` 两次广告的最短间隔（秒）。
- 两个应用的 AdMob 编号写在 `android/app/src/main/AndroidManifest.xml` 和 `ios/Runner/Info.plist` 里，`tool/platform.dart` 重新生成平台目录时会补上。
- 游戏要用带这个功能的引擎重新构建后才会向 App 要广告；旧的游戏包在 App 里不出广告。

## 状态

- 已验证（云端 Linux，Flutter 3.44.4）：代码分析无问题，测试 15 项通过（文字表、本机状态、链接分流、四个画面的点按流程，数据是测试里的假数据）。
- 未验证：iOS 和 Android 的编译、任何模拟器或真机上的运行、连真实网站取数据、WebView 里的游戏。
- 没做：登录（所以需要登录的分级游戏在 App 里还不能玩，分数、点赞、好友、评论也没有）、联机房间的邀请链接、广告的同意弹窗（欧洲地区要求的 UMP）和 iOS 的跟踪许可询问、订阅会员免广告（App 里没有登录，认不出会员）、内购、推送、Cocos 原生运行库和热更新包、正式图标（现在是纯色占位）。
