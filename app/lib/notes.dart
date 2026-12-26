// What the app notes for its makers (Firebase): how it is used, and what went wrong when it stops.
// Nothing here may ever disturb the app: without Firebase's settings file, or when Firebase does not
// start, the app runs as before and notes nothing. A debug build sends nothing.
import 'package:firebase_analytics/firebase_analytics.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_crashlytics/firebase_crashlytics.dart';
import 'package:flutter/foundation.dart';

class Notes {
  const Notes.none() : _analytics = null;
  const Notes._(this._analytics);
  final FirebaseAnalytics? _analytics;

  /// Something a player did, such as opening a game. Names are lower case with underscores; the data
  /// holds short words and numbers only, and nothing about the player in person.
  void event(String name, [Map<String, Object> data = const {}]) {
    _analytics?.logEvent(name: name, parameters: data).catchError((_) {/* never the app's trouble */});
  }
}

Future<Notes> startNotes() async {
  try {
    await Firebase.initializeApp();
    const live = !kDebugMode;
    await FirebaseCrashlytics.instance.setCrashlyticsCollectionEnabled(live);
    await FirebaseAnalytics.instance.setAnalyticsCollectionEnabled(live);
    FlutterError.onError = FirebaseCrashlytics.instance.recordFlutterFatalError;
    PlatformDispatcher.instance.onError = (error, stack) {
      FirebaseCrashlytics.instance.recordError(error, stack, fatal: true);
      return true;
    };
    return Notes._(FirebaseAnalytics.instance);
  } catch (_) {
    return const Notes.none();
  }
}
