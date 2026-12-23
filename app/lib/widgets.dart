// Pieces every screen uses: a game's picture, a game card, a row of cards with a heading,
// and the frame that shows "loading", "failed, try again" or the loaded thing.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';

import 'api.dart';
import 'screens/game.dart';
import 'state.dart';
import 'theme.dart';

/// The game's cover. Until it has loaded, and when there is none, the game's two colours are shown instead.
class Cover extends StatelessWidget {
  const Cover(this.game, {super.key, this.radius = 16});
  final Game game;
  final double radius;

  @override
  Widget build(BuildContext context) => ClipRRect(
        borderRadius: BorderRadius.circular(radius),
        child: DecoratedBox(
          decoration: BoxDecoration(gradient: LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [hex(game.coverA), hex(game.coverB)])),
          child: Image.network(game.cover, fit: BoxFit.cover, width: double.infinity, height: double.infinity, gaplessPlayback: true,
              errorBuilder: (_, __, ___) => const SizedBox.expand(),
              frameBuilder: (_, child, frame, sync) => sync ? child : AnimatedOpacity(opacity: frame == null ? 0 : 1, duration: const Duration(milliseconds: 220), child: child)),
        ),
      );
}

void openGame(BuildContext context, Game game) => Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => GameScreen(game: game)));

/// 12345 → 12.3K, as on the site.
String compact(int n) => n >= 1000000 ? '${(n / 1000000).toStringAsFixed(1)}M' : n >= 1000 ? '${(n / 1000).toStringAsFixed(1)}K' : '$n';

/// A picture with the title and one line of text under it.
class GameCard extends StatelessWidget {
  const GameCard(this.game, {super.key, this.width});
  final Game game;
  final double? width;

  @override
  Widget build(BuildContext context) => SizedBox(
        width: width,
        child: InkWell(
          borderRadius: BorderRadius.circular(16),
          onTap: () => openGame(context, game),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, mainAxisSize: MainAxisSize.min, children: [
            AspectRatio(aspectRatio: 16 / 10, child: Cover(game)),
            const SizedBox(height: 8),
            Text(game.title, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w600)),
            const SizedBox(height: 2),
            Text(game.blurb, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 12.5, color: dim)),
          ]),
        ),
      );
}

/// A heading and, under it, cards that are pushed sideways.
class Shelf extends StatelessWidget {
  const Shelf({super.key, required this.title, required this.games, this.cardWidth = 168});
  final String title;
  final List<Game> games;
  final double cardWidth;

  @override
  Widget build(BuildContext context) {
    if (games.isEmpty) return const SizedBox.shrink();
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Padding(padding: const EdgeInsets.fromLTRB(16, 22, 16, 10), child: Text(title, style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w700))),
      SizedBox(
        height: cardWidth * 10 / 16 + 52,
        child: ListView.separated(
          scrollDirection: Axis.horizontal,
          padding: const EdgeInsets.symmetric(horizontal: 16),
          itemCount: games.length,
          separatorBuilder: (_, __) => const SizedBox(width: 12),
          itemBuilder: (_, i) => GameCard(games[i], width: cardWidth),
        ),
      ),
    ]);
  }
}

/// A small label, like the pills on the site.
class Pill extends StatelessWidget {
  const Pill(this.text, {super.key, this.strong = false});
  final String text;
  final bool strong;

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
        decoration: BoxDecoration(color: strong ? const Color(0x337C5CFF) : card, borderRadius: BorderRadius.circular(999), border: Border.all(color: strong ? accent : line)),
        child: Text(text, style: TextStyle(fontSize: 12.5, color: strong ? Colors.white : dim)),
      );
}

/// Shows something that has to be fetched: a spinner while waiting, a notice with "try again" when it failed.
class Loaded<T> extends StatefulWidget {
  const Loaded({super.key, required this.load, required this.builder});
  final Future<T> Function() load;
  final Widget Function(BuildContext context, T value, Future<void> Function() reload) builder;

  @override
  State<Loaded<T>> createState() => _LoadedState<T>();
}

class _LoadedState<T> extends State<Loaded<T>> {
  T? _value;
  Object? _error;
  bool _busy = true;

  @override
  void initState() {
    super.initState();
    _run();
  }

  Future<void> _run() async {
    if (_value == null) setState(() { _busy = true; _error = null; });
    try {
      final v = await widget.load();
      if (mounted) setState(() { _value = v; _busy = false; _error = null; });
    } catch (e) {
      // What is already on the screen stays when a later refresh fails.
      if (mounted) setState(() { _busy = false; if (_value == null) _error = e; });
    }
  }

  @override
  Widget build(BuildContext context) {
    final t = Scope.of(context).t;
    final value = _value;
    if (value != null) return widget.builder(context, value, _run);
    if (_busy) return const Center(child: SizedBox(width: 26, height: 26, child: CircularProgressIndicator(strokeWidth: 2.5)));
    final e = _error;
    final text = e is ApiError && e.status != 0 ? t('common.error', {'code': e.status}) : t('common.offline');
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(32),
        child: Column(mainAxisSize: MainAxisSize.min, children: [
          const Icon(Icons.cloud_off_outlined, size: 40, color: dim),
          const SizedBox(height: 12),
          Text(text, textAlign: TextAlign.center, style: const TextStyle(color: dim)),
          const SizedBox(height: 16),
          FilledButton(onPressed: _run, child: Text(t('common.retry'))),
        ]),
      ),
    );
  }
}

/// A numbered row for lists by rank: place, picture, title, and something at the right.
class RankTile extends StatelessWidget {
  const RankTile({super.key, required this.place, required this.game, required this.trailing});
  final int place;
  final Game game;
  final String trailing;

  static const _medal = [Color(0xFFFFC94D), Color(0xFFC8D0DC), Color(0xFFD98B4A)];

  @override
  Widget build(BuildContext context) => InkWell(
        onTap: () => openGame(context, game),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
          child: Row(children: [
            SizedBox(width: 30, child: Text('$place', textAlign: TextAlign.center, style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: place <= 3 ? _medal[place - 1] : dim))),
            const SizedBox(width: 10),
            SizedBox(width: 96, height: 60, child: Cover(game, radius: 12)),
            const SizedBox(width: 12),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text(game.title, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 15.5, fontWeight: FontWeight.w600)),
                const SizedBox(height: 3),
                Text(game.blurb, maxLines: 1, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 12.5, color: dim)),
              ]),
            ),
            const SizedBox(width: 8),
            Text(trailing, style: const TextStyle(fontSize: 12.5, color: dim)),
          ]),
        ),
      );
}
