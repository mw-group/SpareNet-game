// What the app remembers on the device: the language, and the games played lately.
// It is kept in one small file. The file lies in the app's own temporary folder, because that needs no
// extra package; the system may clear it when the device runs out of room.
import 'dart:convert';
import 'dart:io';

import 'package:flutter/widgets.dart';

import 'ads.dart';
import 'api.dart';
import 'notes.dart';
import 'texts.dart';

class AppState extends ChangeNotifier {
  AppState({File? file, String? deviceLang}) : _file = file ?? File('${Directory.systemTemp.path}/nendory-state.json'), _lang = Texts.pick(deviceLang);

  final File _file;
  String _lang;
  List<String> _recent = [];

  String get lang => _lang;
  Texts get t => Texts(_lang);

  /// Ids of the games played on this device, newest first.
  List<String> get recent => List.unmodifiable(_recent);

  static const int _kept = 50;

  Future<void> load() async {
    try {
      final j = jsonDecode(await _file.readAsString());
      if (j is! Map) return;
      if (j['lang'] is String && Texts.langs.contains(j['lang'])) _lang = j['lang'] as String;
      if (j['recent'] is List) _recent = [for (final x in j['recent'] as List) if (x is String) x].take(_kept).toList();
      notifyListeners();
    } catch (_) {
      // No file yet, or one that cannot be read: start fresh.
    }
  }

  Future<void> _save() async {
    try { await _file.writeAsString(jsonEncode({'lang': _lang, 'recent': _recent})); } catch (_) {}
  }

  void setLang(String lang) {
    if (lang == _lang || !Texts.langs.contains(lang)) return;
    _lang = lang;
    notifyListeners();
    _save();
  }

  void notePlayed(String id) {
    _recent = [id, ..._recent.where((x) => x != id)].take(_kept).toList();
    notifyListeners();
    _save();
  }

  void clearRecent() {
    _recent = [];
    notifyListeners();
    _save();
  }
}

/// Hands the state and the way to the site down to every screen; a screen that reads the state is rebuilt when it changes.
class Scope extends InheritedNotifier<AppState> {
  const Scope({super.key, required AppState state, required this.api, this.ads = const NoAds(), this.notes = const Notes.none(), required super.child}) : super(notifier: state);
  final Api api;
  final Ads ads;
  final Notes notes;

  static AppState of(BuildContext context) => context.dependOnInheritedWidgetOfExactType<Scope>()!.notifier!;
  static Api apiOf(BuildContext context) => context.getInheritedWidgetOfExactType<Scope>()!.api;
  static Notes notesOf(BuildContext context) => context.getInheritedWidgetOfExactType<Scope>()!.notes;
  static Ads adsOf(BuildContext context) => context.getInheritedWidgetOfExactType<Scope>()!.ads;
}
