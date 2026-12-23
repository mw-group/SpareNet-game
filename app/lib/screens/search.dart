// Finding a game: words, a genre, and the order of the list.
import 'dart:async';

// ignore: deprecated_member_use
import 'package:flutter/material.dart';

import '../api.dart';
import '../state.dart';
import '../theme.dart';
import '../widgets.dart';

// The same genres, in the same order, as server/taxonomy.ts.
const categories = [
  'arcade', 'action', 'shooter', 'puzzle', 'runner', 'racing', 'sports', 'strategy', 'rpg', 'arpg', 'adventure',
  'simulation', 'board', 'rhythm', 'dressup', 'raising', 'horror', 'sandbox', 'party', 'educational', 'casual',
];
const _sorts = ['popular', 'new', 'liked', 'name'];

class SearchScreen extends StatefulWidget {
  const SearchScreen({super.key});

  @override
  State<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends State<SearchScreen> {
  final _words = TextEditingController();
  Timer? _wait;
  String? _category;
  String _sort = 'popular';

  /// Changes with every new question, so that the list below is fetched again.
  int _ask = 0;

  @override
  void dispose() {
    _wait?.cancel();
    _words.dispose();
    super.dispose();
  }

  void _again() => setState(() => _ask++);

  /// Typing asks only once the fingers have rested for a moment.
  void _typed(String _) {
    _wait?.cancel();
    _wait = Timer(const Duration(milliseconds: 350), _again);
  }

  @override
  Widget build(BuildContext context) {
    final t = Scope.of(context).t;
    Widget chip(String label, String? id) => Padding(
          padding: const EdgeInsets.only(right: 8),
          child: ChoiceChip(label: Text(label), selected: _category == id, showCheckmark: false, onSelected: (_) { _category = id; _again(); }),
        );
    return Scaffold(
      appBar: AppBar(
        titleSpacing: 16,
        title: TextField(
          controller: _words,
          onChanged: _typed,
          textInputAction: TextInputAction.search,
          onSubmitted: (_) => _again(),
          decoration: InputDecoration(
            hintText: t('search.hint'), prefixIcon: const Icon(Icons.search), isDense: true, filled: true, fillColor: card,
            border: OutlineInputBorder(borderRadius: BorderRadius.circular(999), borderSide: BorderSide.none),
          ),
        ),
        actions: [
          PopupMenuButton<String>(
            icon: const Icon(Icons.sort),
            initialValue: _sort,
            onSelected: (v) { _sort = v; _again(); },
            itemBuilder: (_) => [for (final s in _sorts) PopupMenuItem(value: s, child: Text(t('sort.$s')))],
          ),
        ],
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(52),
          child: SizedBox(
            height: 52,
            child: ListView(scrollDirection: Axis.horizontal, padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6), children: [
              chip(t('search.all'), null),
              for (final c in categories) chip(t.category(c), c),
            ]),
          ),
        ),
      ),
      body: Loaded<List<Game>>(
        key: ValueKey(_ask),
        load: () => Scope.apiOf(context).games(sort: _sort, category: _category, words: _words.text),
        builder: (context, games, reload) => games.isEmpty
            ? Center(child: Padding(padding: const EdgeInsets.all(32), child: Text(t('search.none'), textAlign: TextAlign.center, style: const TextStyle(color: dim))))
            : GridView.builder(
                padding: const EdgeInsets.all(16),
                gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(maxCrossAxisExtent: 240, mainAxisSpacing: 16, crossAxisSpacing: 12, childAspectRatio: 0.98),
                itemCount: games.length,
                itemBuilder: (_, i) => GameCard(games[i]),
              ),
      ),
    );
  }
}
