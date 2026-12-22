// Addresses the shell works with. Both can be replaced at build time, for example to point a
// simulator at a site running on the developer's own machine:
//   flutter run --dart-define=SITE=http://127.0.0.1:37820
class Config {
  static const String site = String.fromEnvironment('SITE', defaultValue: 'https://nendory.com');

  /// Where the games themselves are served from. Empty means "the same host as the site".
  static const String play = String.fromEnvironment('PLAY', defaultValue: '');

  static const String name = 'Nendory';
}
