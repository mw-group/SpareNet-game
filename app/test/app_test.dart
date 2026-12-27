import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:nendory/ads.dart';
import 'package:nendory/api.dart';
import 'package:nendory/main.dart';
import 'package:nendory/notes.dart';
import 'package:nendory/state.dart';

/// Answers like the site, without a network.
class FakeApi extends Api {
  FakeApi(this.all);
  final List<Game> all;

  @override
  Future<List<Game>> games({String sort = 'popular', String? category, String? words, bool featured = false, int? players, int limit = 100}) async =>
      [for (final g in all) if ((category == null || g.category == category) && (words == null || words.isEmpty || g.title.toLowerCase().contains(words.toLowerCase()))) g];

  @override
  Future<List<RankRow>> rank(String id) async => const [RankRow('nova', 340)];

  @override
  Future<void> played(String id) async {}
}

/// A phone that can show notifications and has not been asked yet.
class FakeNotes extends Notes {
  FakeNotes() : super.none();
  bool allowed = false;
  int asked = 0;
  String? askedIn;

  @override
  Future<bool?> pushAllowed() async => allowed;
  @override
  Future<bool> askPush([String? lang]) async { asked++; askedIn = lang; return allowed = true; }
}

/// A player who lives where the choice about advertising must stay within reach.
class FakeAds extends NoAds {
  int shown = 0;

  @override
  Future<bool> privacyChoice() async => true;
  @override
  Future<void> showPrivacyChoice() async { shown++; }
}

Game game(String id, String title, {String category = 'arcade', bool featured = false, int players = 1, bool online = false, String rating = 'all'}) => Game.fromJson({
      'id': id, 'title': title, 'blurb': 'About $title', 'category': category, 'orientation': 'landscape', 'cover': ['#203040', '#102030'],
      'featured': featured, 'playable': true, 'minutes': 3, 'players': players, 'online': online, 'rating': rating, 'plays': 10, 'likes': 1, 'creator': 'Studio', 'created': '2026-12-0${id.length % 9 + 1}',
    });

void main() {
  final games = [game('meteor', 'Meteor', featured: true), game('windbend', 'Windbend', category: 'sports', players: 4, online: true), game('tallow', 'Tallow Hollow', category: 'shooter', rating: '15')];

  Future<AppState> open(WidgetTester tester, {String lang = 'en_US', Notes notes = const Notes.none(), Ads ads = const NoAds()}) async {
    final state = AppState(file: File('${Directory.systemTemp.createTempSync().path}/s.json'), deviceLang: lang);
    await tester.pumpWidget(NendoryApp(state: state, api: FakeApi(games), notes: notes, ads: ads));
    await tester.pumpAndSettle();
    return state;
  }

  testWidgets('home shows the listed games, in the language of the device', (tester) async {
    await open(tester, lang: 'ja_JP');
    expect(find.text('いま人気'), findsOneWidget);
    expect(find.text('Meteor'), findsWidgets);
    expect(find.text('ホーム'), findsOneWidget);
  });

  testWidgets('search narrows by words and genre', (tester) async {
    await open(tester);
    await tester.tap(find.text('Search'));
    await tester.pumpAndSettle();
    await tester.enterText(find.byType(TextField), 'wind');
    await tester.pump(const Duration(milliseconds: 400));
    await tester.pumpAndSettle();
    expect(find.text('Windbend'), findsOneWidget);
    expect(find.text('Tallow Hollow'), findsNothing);
  });

  // The facts lie below the fold of the small test screen, so they are looked for off the screen too.
  testWidgets('a game page shows its facts; a rated game cannot be started yet', (tester) async {
    await open(tester);
    await tester.tap(find.text('Ranking'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('Windbend').hitTestable());
    await tester.pumpAndSettle();
    expect(find.text('Up to 4 players', skipOffstage: false), findsOneWidget);
    expect(find.text('Online play', skipOffstage: false), findsOneWidget);
    expect(tester.widget<FilledButton>(find.byType(FilledButton, skipOffstage: false).first).onPressed, isNotNull);
    await tester.pageBack();
    await tester.pumpAndSettle();
    await tester.tap(find.text('Tallow Hollow').hitTestable());
    await tester.pumpAndSettle();
    expect(find.text('Ages 15+', skipOffstage: false), findsOneWidget);
    expect(tester.widget<FilledButton>(find.byType(FilledButton, skipOffstage: false).first).onPressed, isNull);
  });

  testWidgets('the language can be changed and is used at once', (tester) async {
    final state = await open(tester);
    await tester.tap(find.text('Me'));
    await tester.pumpAndSettle();
    await tester.tap(find.text('中文'));
    await tester.pumpAndSettle();
    expect(state.lang, 'zh');
    expect(find.text('首页'), findsOneWidget);
  });

  testWidgets('notifications are asked for with a button, once', (tester) async {
    final notes = FakeNotes();
    await open(tester, notes: notes);
    await tester.tap(find.text('Me'));
    await tester.pumpAndSettle();
    expect(find.text('Calls from friends and news about new games.'), findsOneWidget);
    await tester.tap(find.byKey(const Key('push-ask')));
    await tester.pumpAndSettle();
    expect(notes.asked, 1);
    expect(find.text('Notifications are on.'), findsOneWidget);
    expect(find.byKey(const Key('push-ask')), findsNothing);
  });

  testWidgets('a build without notifications or a due choice shows neither', (tester) async {
    await open(tester);
    await tester.tap(find.text('Me'));
    await tester.pumpAndSettle();
    expect(find.text('Notifications'), findsNothing);
    expect(find.text('Privacy'), findsNothing);
  });

  testWidgets('where the law asks for it, the choice about advertising can be opened again', (tester) async {
    final ads = FakeAds();
    await open(tester, ads: ads);
    await tester.tap(find.text('Me'));
    await tester.pumpAndSettle();
    await tester.tap(find.byKey(const Key('ad-choice')));
    await tester.pumpAndSettle();
    expect(ads.shown, 1);
  });
}
