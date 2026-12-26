// Every text the app shows, in English, Japanese and Chinese. Screens never write a text themselves:
// they ask for it by key, so a new language is one more table here.
class Texts {
  const Texts(this.lang);
  final String lang;

  static const List<String> langs = ['en', 'ja', 'zh'];
  static const Map<String, String> names = {'en': 'English', 'ja': '日本語', 'zh': '中文'};

  /// The language to start with on a device set to `device` (for example "ja_JP").
  static String pick(String? device) {
    final code = (device ?? '').toLowerCase();
    for (final l in langs) {
      if (code.startsWith(l)) return l;
    }
    return 'en';
  }

  /// The text for `key`, with `{name}` places filled from `vars`.
  String call(String key, [Map<String, Object> vars = const {}]) {
    var s = tables[lang]?[key] ?? tables['en']![key] ?? key;
    vars.forEach((name, value) => s = s.replaceAll('{$name}', '$value'));
    return s;
  }

  String category(String id) => call('cat.$id');

  static const Map<String, Map<String, String>> tables = {
    'en': {
      'tab.home': 'Home', 'tab.search': 'Search', 'tab.rank': 'Ranking', 'tab.me': 'Me',
      'home.featured': 'Picked for you', 'home.recent': 'Played recently', 'home.popular': 'Popular now', 'home.new': 'New arrivals',
      'home.together': 'Play together', 'home.upright': 'One hand, upright',
      'search.hint': 'Search games', 'search.all': 'All', 'search.none': 'No game fits. Try other words.',
      'sort.popular': 'Popular', 'sort.new': 'Newest', 'sort.liked': 'Most liked', 'sort.name': 'By name',
      'rank.title': 'Most played', 'rank.plays': '{n} plays',
      'game.play': 'Play', 'game.by': 'by {name}', 'game.minutes': '{n} min', 'game.players': 'Up to {n} players', 'game.online': 'Online play',
      'game.ages': 'Ages {n}+', 'game.forAll': 'All ages', 'game.board': 'Leaderboard', 'game.noScores': 'No scores yet.',
      'game.notBuilt': 'This game cannot be played yet.', 'game.gated': 'This game needs an account with a year of birth. Signing in comes to the app in a later version.',
      'game.portrait': 'Upright', 'game.landscape': 'Sideways',
      'play.close': 'Close', 'play.failed': 'The game could not be opened',
      'me.language': 'Language', 'me.history': 'Played on this device', 'me.clear': 'Clear', 'me.noHistory': 'Games you play appear here.',
      'me.push': 'Notifications', 'me.pushAbout': 'Calls from friends and news about new games.', 'me.pushAsk': 'Turn on', 'me.pushOn': 'Notifications are on.', 'me.pushOff': 'Notifications are off. You can turn them on in the settings of your phone.',
      'me.privacy': 'Privacy', 'me.adChoice': 'Advertising choices',
      'me.website': 'Open the website', 'me.account': 'Account', 'me.accountSoon': 'Signing in comes in a later version. Until then scores, likes and friends are on the website.',
      'common.retry': 'Try again', 'common.offline': 'The site could not be reached', 'common.error': 'Something went wrong ({code})',
      'cat.arcade': 'Arcade', 'cat.action': 'Action', 'cat.shooter': 'Shooting', 'cat.puzzle': 'Puzzle', 'cat.runner': 'Runner', 'cat.racing': 'Racing',
      'cat.sports': 'Sports', 'cat.strategy': 'Strategy', 'cat.rpg': 'RPG', 'cat.arpg': 'Action RPG', 'cat.adventure': 'Adventure', 'cat.simulation': 'Simulation',
      'cat.board': 'Board & Card', 'cat.rhythm': 'Rhythm', 'cat.dressup': 'Dress Up', 'cat.raising': 'Raising', 'cat.horror': 'Horror', 'cat.sandbox': 'Sandbox',
      'cat.party': 'Party', 'cat.educational': 'Educational', 'cat.casual': 'Casual',
    },
    'ja': {
      'tab.home': 'ホーム', 'tab.search': 'さがす', 'tab.rank': 'ランキング', 'tab.me': 'マイページ',
      'home.featured': 'おすすめ', 'home.recent': '最近遊んだゲーム', 'home.popular': 'いま人気', 'home.new': '新着',
      'home.together': 'いっしょに遊ぶ', 'home.upright': '片手でたて持ち',
      'search.hint': 'ゲームを検索', 'search.all': 'すべて', 'search.none': '見つかりませんでした。別の言葉でお試しください。',
      'sort.popular': '人気順', 'sort.new': '新着順', 'sort.liked': 'いいね順', 'sort.name': '名前順',
      'rank.title': 'よく遊ばれているゲーム', 'rank.plays': '{n} 回プレイ',
      'game.play': 'プレイ', 'game.by': '作者 {name}', 'game.minutes': '{n} 分', 'game.players': '最大{n}人', 'game.online': 'オンライン対戦',
      'game.ages': '{n}歳以上', 'game.forAll': '全年齢', 'game.board': 'リーダーボード', 'game.noScores': 'まだスコアがありません。',
      'game.notBuilt': 'このゲームはまだ遊べません。', 'game.gated': 'このゲームは生年を登録したアカウントが必要です。アプリでのログインは今後のバージョンで対応します。',
      'game.portrait': 'たて持ち', 'game.landscape': 'よこ持ち',
      'play.close': '閉じる', 'play.failed': 'ゲームを開けませんでした',
      'me.language': '言語', 'me.history': 'この端末で遊んだゲーム', 'me.clear': '消去', 'me.noHistory': '遊んだゲームがここに表示されます。',
      'me.push': '通知', 'me.pushAbout': 'フレンドからの通話や新しいゲームのお知らせが届きます。', 'me.pushAsk': 'オンにする', 'me.pushOn': '通知はオンです。', 'me.pushOff': '通知はオフです。端末の設定からオンにできます。',
      'me.privacy': 'プライバシー', 'me.adChoice': '広告の設定',
      'me.website': 'ウェブサイトを開く', 'me.account': 'アカウント', 'me.accountSoon': 'ログインは今後のバージョンで対応します。それまでスコア、いいね、フレンドはウェブサイトでご利用ください。',
      'common.retry': 'もう一度', 'common.offline': 'サイトに接続できませんでした', 'common.error': 'エラーが発生しました（{code}）',
      'cat.arcade': 'アーケード', 'cat.action': 'アクション', 'cat.shooter': 'シューティング', 'cat.puzzle': 'パズル', 'cat.runner': 'ラン', 'cat.racing': 'レース',
      'cat.sports': 'スポーツ', 'cat.strategy': 'ストラテジー', 'cat.rpg': 'RPG', 'cat.arpg': 'アクションRPG', 'cat.adventure': 'アドベンチャー', 'cat.simulation': 'シミュレーション',
      'cat.board': 'ボード・カード', 'cat.rhythm': 'リズム', 'cat.dressup': 'きせかえ', 'cat.raising': '育成', 'cat.horror': 'ホラー', 'cat.sandbox': 'サンドボックス',
      'cat.party': 'パーティー', 'cat.educational': '学習', 'cat.casual': 'カジュアル',
    },
    'zh': {
      'tab.home': '首页', 'tab.search': '搜索', 'tab.rank': '排行', 'tab.me': '我的',
      'home.featured': '推荐', 'home.recent': '最近玩过', 'home.popular': '现在热门', 'home.new': '新上架',
      'home.together': '一起玩', 'home.upright': '单手竖屏',
      'search.hint': '搜索游戏', 'search.all': '全部', 'search.none': '没有找到，换个词试试。',
      'sort.popular': '按人气', 'sort.new': '按上架时间', 'sort.liked': '按点赞', 'sort.name': '按名字',
      'rank.title': '玩得最多的游戏', 'rank.plays': '玩过 {n} 次',
      'game.play': '开始游戏', 'game.by': '作者 {name}', 'game.minutes': '{n} 分钟', 'game.players': '最多{n}人', 'game.online': '联网对战',
      'game.ages': '{n} 岁以上', 'game.forAll': '全年龄', 'game.board': '排行榜', 'game.noScores': '还没有分数。',
      'game.notBuilt': '这个游戏现在还不能玩。', 'game.gated': '这个游戏需要登记了出生年份的账号。App 里的登录会在后面的版本加上。',
      'game.portrait': '竖屏', 'game.landscape': '横屏',
      'play.close': '关闭', 'play.failed': '游戏打不开',
      'me.language': '语言', 'me.history': '在这台设备上玩过', 'me.clear': '清空', 'me.noHistory': '玩过的游戏会显示在这里。',
      'me.push': '通知', 'me.pushAbout': '好友来电和新游戏的消息会通知你。', 'me.pushAsk': '开启', 'me.pushOn': '通知已开启。', 'me.pushOff': '通知已关闭，可以在手机的设置里打开。',
      'me.privacy': '隐私', 'me.adChoice': '广告选项',
      'me.website': '打开网站', 'me.account': '账号', 'me.accountSoon': '登录会在后面的版本加上。在那之前，分数、点赞和好友请在网站上使用。',
      'common.retry': '再试一次', 'common.offline': '连不上网站', 'common.error': '出错了（{code}）',
      'cat.arcade': '街机', 'cat.action': '动作', 'cat.shooter': '射击', 'cat.puzzle': '益智', 'cat.runner': '跑酷', 'cat.racing': '竞速',
      'cat.sports': '体育', 'cat.strategy': '策略', 'cat.rpg': '角色扮演', 'cat.arpg': 'ARPG', 'cat.adventure': '冒险', 'cat.simulation': '模拟经营',
      'cat.board': '棋牌游戏', 'cat.rhythm': '音乐节奏', 'cat.dressup': '装扮', 'cat.raising': '养成', 'cat.horror': '恐怖', 'cat.sandbox': '沙盒创造',
      'cat.party': '派对', 'cat.educational': '教育', 'cat.casual': '休闲',
    },
  };
}
