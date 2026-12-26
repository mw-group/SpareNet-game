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
- `lib/notes.dart` Firebase：用量统计和崩溃报告
- `lib/ads.dart` 广告（AdMob）：游戏之间的插屏广告、玩家自己选择看的激励广告、游戏要求时显示的横幅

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

- 横幅：显示权在游戏。游戏调用 `ctx.platform.ads.banner('top' | 'bottom' | 'none')`，App 在游戏画面的上方或下方放一条横幅，游戏画面相应变小，横幅不盖在游戏上；广告还没到时不占位置。游戏不调用就没有横幅。重新载入游戏、离开游戏时横幅收起。宽度变化（转屏）时重新要一条合适尺寸的。
- 调试版（`flutter run`）用 Google 的示例广告位，永远是测试广告。正式版（release）用 AdMob 里 Nendory 两个应用的广告位 game-break、game-reward、game-banner。
- 构建参数：`--dart-define=ADS=off` 关掉，`ADS=test` 强制测试广告，`ADS=live` 强制正式广告；`--dart-define=ADS_GAP=120` 两次广告的最短间隔（秒）。
- 两个应用的 AdMob 编号写在 `android/app/src/main/AndroidManifest.xml` 和 `ios/Runner/Info.plist` 里，`tool/platform.dart` 重新生成平台目录时会补上。
- 游戏要用带这个功能的引擎重新构建后才会向 App 要广告；旧的游戏包在 App 里不出广告。
- 同意弹窗：启动广告前先问 Google 的同意平台（UMP）。欧洲等要求同意的地区会弹出同意表单，iPhone 上会在系统的跟踪询问前先出说明；其他地区什么都不弹。表单本身在 AdMob 的“プライバシーとメッセージ”里设置，没设置时广告照常。需要保留入口的地区，“我的”页面会多出“广告选项”按钮。

## Firebase

项目 Nendory（`nendory-f7935`，develop 账号）。Android 的配置文件是 `android/app/google-services.json`；没有这个文件时照常编译，只是不带 Firebase。

- 用量统计（Analytics）：现在记“打开游戏”（`game_open`，带游戏 id）。要记别的，在画面里调 `Scope.notesOf(context).event('名字', {...})`，不要放任何关于玩家本人的内容。
- 崩溃报告（Crashlytics）：界面和后台的未处理错误都会上报。
- 调试版不上报任何东西，正式版才上报。
- 推送（Cloud Messaging）：“我的”页面里有“通知”一栏，玩家点“开启”才弹出系统的询问，不在启动时打扰。服务器发送的部分还没有；iOS 还缺推送能力和 APNs 密钥（要在苹果开发者后台做），所以 iPhone 上现在收不到。
- iOS 的配置文件是 `ios/Runner/GoogleService-Info.plist`，已加进 Xcode 工程。iOS 的原生崩溃符号上传脚本没有加，Dart 一层的错误能上报。

## Android 正式包

```
flutter build appbundle --release      # 得到 build/app/outputs/bundle/release/app-release.aab
```

签名用的上传密钥不在仓库里，在这台 Mac 的 `~/keys/nendory-android/`（`upload.jks` 和 `key.properties`）。换机器时把这个文件夹一起带走，或者用环境变量 `NENDORY_ANDROID_KEY` 指向 `key.properties`。没有它时正式包用调试密钥签名，商店不收。

这台 Mac 上打包结束时 Flutter 会报“failed to strip debug symbols”并以失败退出，但 AAB 已经生成、已签名，里面也带了符号文件；原因是 Android SDK 缺 cmdline-tools，没有处理。

## 状态

- 已验证（云端 Linux，Flutter 3.44.4）：代码分析无问题，测试 15 项通过（文字表、本机状态、链接分流、四个画面的点按流程，数据是测试里的假数据）。
- 未验证：iOS 和 Android 的编译、任何模拟器或真机上的运行、连真实网站取数据、WebView 里的游戏。
- 没做：登录（所以需要登录的分级游戏在 App 里还不能玩，分数、点赞、好友、评论也没有）、联机房间的邀请链接、订阅会员免广告（App 里没有登录，认不出会员）、内购、推送、Cocos 原生运行库和热更新包、正式图标（现在是纯色占位）。
