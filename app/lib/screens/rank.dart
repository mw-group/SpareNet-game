// The games played most, by the real number of plays.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';

import '../api.dart';
import '../state.dart';
import '../widgets.dart';

class RankScreen extends StatelessWidget {
  const RankScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final t = Scope.of(context).t;
    return Scaffold(
      appBar: AppBar(title: Text(t('rank.title'))),
      body: Loaded<List<Game>>(
        load: () => Scope.apiOf(context).games(limit: 50),
        builder: (context, games, reload) => RefreshIndicator(
          onRefresh: reload,
          child: ListView.builder(
            padding: const EdgeInsets.symmetric(vertical: 8),
            itemCount: games.length,
            itemBuilder: (_, i) => RankTile(place: i + 1, game: games[i], trailing: t('rank.plays', {'n': compact(games[i].plays)})),
          ),
        ),
      ),
    );
  }
}
