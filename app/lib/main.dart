// Nendory for iOS and Android. The app itself is native: lists, search, ranking, a game's page and
// the settings are drawn by the app and filled from the site's API. Only a game runs in a web view,
// because games are web programs; that way a new game needs no new version of the app.
import 'dart:io' show Platform;

// The older import is kept on purpose: it also works with Flutter versions from before the split of the material library.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'ads.dart';
import 'api.dart';
import 'config.dart';
import 'notes.dart';
import 'screens/home.dart';
import 'screens/me.dart';
import 'screens/rank.dart';
import 'screens/search.dart';
import 'state.dart';
import 'theme.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  SystemChrome.setSystemUIOverlayStyle(SystemUiOverlayStyle.light.copyWith(statusBarColor: Colors.transparent, systemNavigationBarColor: card));
  final state = AppState(deviceLang: Platform.localeName);
  await state.load();
  final notes = await startNotes();
  // Notices follow the language the app is read in.
  var followed = '';
  void follow() {
    if (state.lang == followed) return;
    followed = state.lang;
    notes.follow(followed);
  }
  follow();
  state.addListener(follow);
  runApp(NendoryApp(state: state, api: Api(), ads: startAds(), notes: notes));
}

class NendoryApp extends StatelessWidget {
  const NendoryApp({super.key, required this.state, required this.api, this.ads = const NoAds(), this.notes = const Notes.none()});
  final AppState state;
  final Api api;
  final Ads ads;
  final Notes notes;

  @override
  Widget build(BuildContext context) => Scope(
        state: state,
        api: api,
        ads: ads,
        notes: notes,
        child: MaterialApp(
          title: Config.name,
          debugShowCheckedModeBanner: false,
          theme: appTheme(),
          // A phone held sideways has its camera cut-out and round corners at the left and right: every screen
          // keeps clear of them here, once. Top and bottom are left to each screen's own bars.
          builder: (context, child) => ColoredBox(color: Colors.black, child: SafeArea(top: false, bottom: false, child: child!)),
          home: const Tabs(),
        ),
      );
}

/// The four main screens and the bar that switches between them. Each keeps its place while another is shown.
class Tabs extends StatefulWidget {
  const Tabs({super.key});

  @override
  State<Tabs> createState() => _TabsState();
}

class _TabsState extends State<Tabs> {
  int _at = 0;

  @override
  Widget build(BuildContext context) {
    final t = Scope.of(context).t;
    return Scaffold(
      body: IndexedStack(index: _at, children: const [HomeScreen(), SearchScreen(), RankScreen(), MeScreen()]),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _at,
        onDestinationSelected: (i) => setState(() => _at = i),
        destinations: [
          NavigationDestination(icon: const Icon(Icons.home_outlined), selectedIcon: const Icon(Icons.home), label: t('tab.home')),
          NavigationDestination(icon: const Icon(Icons.search), label: t('tab.search')),
          NavigationDestination(icon: const Icon(Icons.emoji_events_outlined), selectedIcon: const Icon(Icons.emoji_events), label: t('tab.rank')),
          NavigationDestination(icon: const Icon(Icons.person_outline), selectedIcon: const Icon(Icons.person), label: t('tab.me')),
        ],
      ),
    );
  }
}
