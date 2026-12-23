import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:nendory/api.dart';
import 'package:nendory/state.dart';

void main() {
  test('language and played games are kept in the file and read again', () async {
    final file = File('${Directory.systemTemp.createTempSync().path}/state.json');
    final a = AppState(file: file, deviceLang: 'ja_JP');
    expect(a.lang, 'ja');
    a.setLang('zh');
    a.notePlayed('meteor');
    a.notePlayed('hyakki');
    a.notePlayed('meteor');
    expect(a.recent, ['meteor', 'hyakki']);
    await Future<void>.delayed(const Duration(milliseconds: 50));
    final b = AppState(file: file, deviceLang: 'en_US');
    await b.load();
    expect(b.lang, 'zh');
    expect(b.recent, ['meteor', 'hyakki']);
    b.clearRecent();
    expect(b.recent, isEmpty);
  });

  test('a game is read from what the site sends', () {
    final g = Game.fromJson({'id': 'windbend', 'title': 'Windbend', 'blurb': 'Race.', 'category': 'sports', 'orientation': 'landscape', 'cover': ['#112233', '#445566'], 'featured': true, 'playable': true, 'minutes': 4, 'players': 4, 'online': true, 'rating': 'all', 'plays': 12, 'likes': 3, 'creator': 'Studio', 'created': '2026-12-23'});
    expect(g.portrait, false);
    expect(g.players, 4);
    expect(g.online, true);
    expect(g.gated, false);
    expect(g.playUrl, endsWith('/windbend/'));
    expect(Game.fromJson({'id': 'x', 'rating': '15'}).gated, true);
    expect(Game.fromJson(const {}).minutes, 3);
  });
}
