// What the app asks the site's API for, and the shapes of the answers.
// Only plain reading is here so far (lists, one game, its ranking, counting a play); nothing needs an account.
import 'dart:convert';
import 'dart:io';

import 'config.dart';

class Game {
  const Game({
    required this.id, required this.title, required this.blurb, required this.category, required this.portrait,
    required this.coverA, required this.coverB, required this.featured, required this.playable, required this.minutes,
    required this.players, required this.online, required this.rating, required this.plays, required this.likes,
    required this.creator, required this.created, required this.gated,
  });

  final String id, title, blurb, category, coverA, coverB, rating, creator, created;
  final bool portrait, featured, playable, online;

  /// The game asks for an account with a year of birth (age rating); the app cannot open it yet.
  final bool gated;
  final int minutes, players, plays, likes;

  factory Game.fromJson(Map<String, dynamic> j) {
    final cover = (j['cover'] as List?) ?? const [];
    String text(String key, [String or = '']) => j[key] is String ? j[key] as String : or;
    int number(String key, [int or = 0]) => j[key] is num ? (j[key] as num).toInt() : or;
    return Game(
      id: text('id'), title: text('title'), blurb: text('blurb'), category: text('category'),
      portrait: j['orientation'] == 'portrait',
      coverA: cover.isNotEmpty ? '${cover[0]}' : '#30364a', coverB: cover.length > 1 ? '${cover[1]}' : '#10131a',
      featured: j['featured'] == true, playable: j['playable'] == true, minutes: number('minutes', 3),
      players: number('players', 1), online: j['online'] == true, rating: text('rating', 'all'),
      plays: number('plays'), likes: number('likes'), creator: text('creator'), created: text('created'),
      gated: j['gate'] != null || (text('rating', 'all') != 'all'),
    );
  }

  String get cover => '${Config.playBase}/$id/cover.png';
  String get playUrl => '${Config.playBase}/$id/';
}

class RankRow {
  const RankRow(this.name, this.score);
  final String name;
  final int score;
}

class ApiError implements Exception {
  const ApiError(this.status);

  /// The HTTP status, or 0 when the site could not be reached at all.
  final int status;
  @override
  String toString() => 'ApiError($status)';
}

class Api {
  Api({String? site, HttpClient? client}) : _base = '${site ?? Config.site}/api', _http = client ?? (HttpClient()..connectionTimeout = const Duration(seconds: 10));

  final String _base;
  final HttpClient _http;

  Future<Map<String, dynamic>> _send(String method, String path, {Object? body}) async {
    try {
      final request = await _http.openUrl(method, Uri.parse('$_base$path'));
      request.headers.set(HttpHeaders.acceptHeader, 'application/json');
      if (method == 'POST') {
        request.headers.contentType = ContentType.json;
        request.write(jsonEncode(body ?? const {}));
      }
      final answer = await request.close();
      final text = await answer.transform(utf8.decoder).join();
      if (answer.statusCode != 200) throw ApiError(answer.statusCode);
      final value = jsonDecode(text);
      return value is Map<String, dynamic> ? value : const {};
    } on ApiError {
      rethrow;
    } catch (_) {
      throw const ApiError(0);
    }
  }

  /// Listed games. `sort` is popular, new, liked or name; `words` searches titles, texts and creators.
  Future<List<Game>> games({String sort = 'popular', String? category, String? words, bool featured = false, int? players, int limit = 100}) async {
    final query = <String, String>{
      'sort': sort, 'limit': '$limit',
      if (category != null) 'category': category,
      if (words != null && words.trim().isNotEmpty) 'q': words.trim(),
      if (featured) 'featured': '1',
      if (players != null) 'players': '$players',
    };
    final j = await _send('GET', '/games?${Uri(queryParameters: query).query}');
    return [for (final g in (j['games'] as List? ?? const [])) if (g is Map<String, dynamic>) Game.fromJson(g)];
  }

  Future<Game> game(String id) async => Game.fromJson(((await _send('GET', '/games/$id'))['game'] as Map<String, dynamic>?) ?? const {});

  Future<List<RankRow>> rank(String id) async {
    final j = await _send('GET', '/games/$id/rank');
    return [for (final r in (j['rank'] as List? ?? const [])) if (r is Map) RankRow('${r['name'] ?? ''}', (r['score'] as num?)?.toInt() ?? 0)];
  }

  /// One play is counted each time someone starts a game. A failure here must never stop the game.
  Future<void> played(String id) async {
    try { await _send('POST', '/games/$id/play'); } catch (_) {}
  }

  /// Statistics of play, as the game hands them over (see engine/cocos/analytics.ts). The game's name is ours,
  /// not the one in the notes. A failure here must never disturb the game.
  Future<void> track(String id, Map<String, dynamic> notes) async {
    try { await _send('POST', '/track', body: {...notes, 'game': id}); } catch (_) {}
  }
}
