import 'package:flutter_test/flutter_test.dart';
import 'package:nendory/texts.dart';

void main() {
  test('every language has every text', () {
    final keys = Texts.tables['en']!.keys.toSet();
    for (final lang in Texts.langs) {
      expect(Texts.tables[lang]!.keys.toSet(), keys, reason: lang);
      expect(Texts.tables[lang]!.values.where((v) => v.trim().isEmpty), isEmpty, reason: lang);
    }
  });

  test('places in a text are filled', () {
    expect(const Texts('en')('game.minutes', {'n': 5}), '5 min');
    expect(const Texts('ja')('game.players', {'n': 4}), '最大4人');
    expect(const Texts('zh').category('sports'), '体育');
  });

  test('the starting language follows the device, English otherwise', () {
    expect(Texts.pick('ja_JP'), 'ja');
    expect(Texts.pick('zh_Hans_CN'), 'zh');
    expect(Texts.pick('fr_FR'), 'en');
    expect(Texts.pick(null), 'en');
  });
}
