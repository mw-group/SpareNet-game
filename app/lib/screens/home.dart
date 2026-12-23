// The first screen: the editors' picks on top, then rows of games. Everything comes from the listed games.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';

import '../api.dart';
import '../config.dart';
import '../state.dart';
import '../widgets.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text(Config.name, style: TextStyle(fontWeight: FontWeight.w800, letterSpacing: 0.3))),
        body: Loaded<List<Game>>(
          load: () => Scope.apiOf(context).games(limit: 100),
          builder: (context, games, reload) => RefreshIndicator(onRefresh: reload, child: _Shelves(games: games)),
        ),
      );
}

class _Shelves extends StatelessWidget {
  const _Shelves({required this.games});
  final List<Game> games;

  @override
  Widget build(BuildContext context) {
    final state = Scope.of(context), t = state.t;
    final byId = {for (final g in games) g.id: g};
    final featured = games.where((g) => g.featured).toList();
    final recent = [for (final id in state.recent) if (byId[id] != null) byId[id]!];
    final fresh = [...games]..sort((a, b) => b.created.compareTo(a.created));
    final genres = <String, List<Game>>{};
    for (final g in games) {
      genres.putIfAbsent(g.category, () => []).add(g);
    }
    final bigGenres = genres.entries.where((e) => e.value.length >= 2).toList()..sort((a, b) => b.value.length.compareTo(a.value.length));
    return ListView(padding: const EdgeInsets.only(bottom: 24), children: [
      if (featured.isNotEmpty) _Featured(games: featured, title: t('home.featured')),
      Shelf(title: t('home.recent'), games: recent.take(12).toList()),
      if (games.isNotEmpty) Padding(padding: const EdgeInsets.fromLTRB(16, 22, 16, 4), child: Text(t('home.popular'), style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w700))),
      for (var i = 0; i < games.length && i < 5; i++) RankTile(place: i + 1, game: games[i], trailing: compact(games[i].plays)),
      Shelf(title: t('home.new'), games: fresh.take(12).toList()),
      Shelf(title: t('home.together'), games: games.where((g) => g.players >= 2).toList()),
      Shelf(title: t('home.upright'), games: games.where((g) => g.portrait).take(12).toList()),
      for (final e in bigGenres) Shelf(title: t.category(e.key), games: e.value.take(12).toList()),
    ]);
  }
}

/// The editors' picks, one large picture at a time, pushed sideways.
class _Featured extends StatelessWidget {
  const _Featured({required this.games, required this.title});
  final List<Game> games;
  final String title;

  @override
  Widget build(BuildContext context) => SizedBox(
        height: 220,
        child: PageView.builder(
          controller: PageController(viewportFraction: 0.9),
          itemCount: games.length,
          itemBuilder: (context, i) {
            final g = games[i];
            return Padding(
              padding: const EdgeInsets.fromLTRB(6, 8, 6, 0),
              child: InkWell(
                borderRadius: BorderRadius.circular(22),
                onTap: () => openGame(context, g),
                child: Stack(fit: StackFit.expand, children: [
                  Cover(g, radius: 22),
                  // The lower part is darkened so that the title can be read on any picture.
                  DecoratedBox(decoration: BoxDecoration(borderRadius: BorderRadius.circular(22), gradient: const LinearGradient(begin: Alignment.center, end: Alignment.bottomCenter, colors: [Colors.transparent, Color(0xCC000000)]))),
                  Positioned(left: 16, right: 16, bottom: 14, child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(title.toUpperCase(), style: const TextStyle(fontSize: 11.5, letterSpacing: 1.2, color: Colors.white70, fontWeight: FontWeight.w600)),
                    const SizedBox(height: 4),
                    Text(g.title, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800)),
                    Text(g.blurb, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 13.5, color: Colors.white70)),
                  ])),
                ]),
              ),
            );
          },
        ),
      );
}
