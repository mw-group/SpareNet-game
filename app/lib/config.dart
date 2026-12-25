// Addresses the app works with. Both can be replaced at build time, for example to point a
// simulator at a site running on the developer's own machine:
//   flutter run --dart-define=SITE=http://127.0.0.1:37820
class Config {
  static const String site = String.fromEnvironment('SITE', defaultValue: 'https://nendory.com');

  /// Where the games themselves are served from. Empty means "the site's own /play".
  static const String play = String.fromEnvironment('PLAY', defaultValue: '');

  static String get playBase => play.isEmpty ? '$site/play' : play;

  /// Advertising: 'off', 'test' (Google's sample ads) or 'live'. Unsaid, a debug build tests and a release build is live.
  static const String ads = String.fromEnvironment('ADS', defaultValue: '');

  /// The shortest time between two ads, in seconds.
  static const int adsGap = int.fromEnvironment('ADS_GAP', defaultValue: 120);

  static const String name = 'Nendory';
}
