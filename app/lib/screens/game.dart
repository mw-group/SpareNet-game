// One game: its picture, what it is, the button that starts it, and its leaderboard.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';

import '../api.dart';
import '../state.dart';
import '../theme.dart';
import '../widgets.dart';
import 'play.dart';

class GameScreen extends StatelessWidget {
  const GameScreen({super.key, required this.game});

  /// What the list already knew about the game; shown at once.
  final Game game;

  @override
  Widget build(BuildContext context) {
    final state = Scope.of(context), t = state.t, g = game, net = Scope.apiOf(context);
    final canPlay = g.playable && !g.gated;
    void play() {
      state.notePlayed(g.id);
      Scope.notesOf(context).event('game_open', {'game': g.id});
      net.played(g.id);
      Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => PlayScreen(game: g)));
    }

    return Scaffold(
      appBar: AppBar(title: Text(g.title)),
      body: ListView(padding: const EdgeInsets.fromLTRB(16, 4, 16, 32), children: [
        AspectRatio(aspectRatio: 16 / 10, child: Cover(g, radius: 22)),
        const SizedBox(height: 16),
        Text(g.title, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w800)),
        if (g.creator.isNotEmpty) Padding(padding: const EdgeInsets.only(top: 2), child: Text(t('game.by', {'name': g.creator}), style: const TextStyle(color: dim))),
        const SizedBox(height: 12),
        Wrap(spacing: 8, runSpacing: 8, children: [
          Pill(t.category(g.category)),
          Pill(t('game.minutes', {'n': g.minutes})),
          Pill(t(g.portrait ? 'game.portrait' : 'game.landscape')),
          Pill(g.rating == 'all' ? t('game.forAll') : t('game.ages', {'n': g.rating})),
          if (g.players >= 2) Pill(t('game.players', {'n': g.players})),
          if (g.online) Pill(t('game.online'), strong: true),
        ]),
        const SizedBox(height: 16),
        SizedBox(
          height: 52,
          child: FilledButton.icon(onPressed: canPlay ? play : null, icon: const Icon(Icons.play_arrow_rounded, size: 26), label: Text(t('game.play'), style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w700))),
        ),
        if (!canPlay) Padding(padding: const EdgeInsets.only(top: 10), child: Text(t(g.gated ? 'game.gated' : 'game.notBuilt'), style: const TextStyle(color: dim))),
        const SizedBox(height: 16),
        Text(g.blurb, style: const TextStyle(fontSize: 15.5, height: 1.5)),
        const SizedBox(height: 24),
        Text(t('game.board'), style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w700)),
        const SizedBox(height: 8),
        SizedBox(
          height: 260,
          child: Loaded<List<RankRow>>(
            load: () => net.rank(g.id),
            builder: (context, rows, _) => rows.isEmpty
                ? Align(alignment: Alignment.topLeft, child: Text(t('game.noScores'), style: const TextStyle(color: dim)))
                : ListView(physics: const NeverScrollableScrollPhysics(), children: [
                    for (var i = 0; i < rows.length && i < 6; i++)
                      Padding(
                        padding: const EdgeInsets.symmetric(vertical: 7),
                        child: Row(children: [
                          SizedBox(width: 28, child: Text('${i + 1}', style: const TextStyle(fontWeight: FontWeight.w800, color: dim))),
                          Expanded(child: Text(rows[i].name, maxLines: 1, overflow: TextOverflow.ellipsis)),
                          Text('${rows[i].score}', style: const TextStyle(fontFeatures: [FontFeature.tabularFigures()], fontWeight: FontWeight.w600)),
                        ]),
                      ),
                  ]),
          ),
        ),
      ]),
    );
  }
}
