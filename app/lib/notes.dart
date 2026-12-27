// What the app notes for its makers (Firebase): how it is used, and what went wrong when it stops.
// Nothing here may ever disturb the app: without Firebase's settings file, or when Firebase does not
// start, the app runs as before and notes nothing. A debug build sends nothing.
import 'package:firebase_analytics/firebase_analytics.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_crashlytics/firebase_crashlytics.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/foundation.dart';

class Notes {
  const Notes.none() : _analytics = null;
  const Notes._(this._analytics);
  final FirebaseAnalytics? _analytics;

  bool get _on => _analytics != null;

  /// Something a player did, such as opening a game. Names are lower case with underscores; the data
  /// holds short words and numbers only, and nothing about the player in person.
  void event(String name, [Map<String, Object> data = const {}]) {
    _analytics?.logEvent(name: name, parameters: data).catchError((_) {/* never the app's trouble */});
  }

  /// Whether the phone lets this app show notifications: true, false, or null when this build cannot send any.
  Future<bool?> pushAllowed() async {
    if (!_on) return null;
    try {
      return _granted(await FirebaseMessaging.instance.getNotificationSettings());
    } catch (_) {
      return null;
    }
  }

  /// Asks the player, with the system's own question, to allow notifications. The system asks only once:
  /// after a "no" the answer stays false until the player changes it in the phone's settings.
  /// With `lang` a "yes" also starts following the notices in that language.
  Future<bool> askPush([String? lang]) async {
    if (!_on) return false;
    try {
      final ok = _granted(await FirebaseMessaging.instance.requestPermission());
      if (ok && lang != null) await follow(lang);
      return ok;
    } catch (_) {
      return false;
    }
  }

  /// The topics a notice can be sent to: everyone, and everyone reading one language.
  static const String everyone = 'all';
  static String readers(String lang) => 'lang_$lang';

  /// Follows the notices for everyone and for the readers of `lang`, and no other language's. Does nothing
  /// until the phone allows notifications. Notices are sent to these topics, so no list of devices is kept anywhere.
  Future<void> follow(String lang, {List<String> langs = const ['en', 'ja', 'zh']}) async {
    if (!_on) return;
    try {
      final m = FirebaseMessaging.instance;
      if (!_granted(await m.getNotificationSettings())) return;
      await m.setForegroundNotificationPresentationOptions(alert: true, badge: true, sound: true);
      await m.subscribeToTopic(everyone);
      for (final l in langs) {
        l == lang ? await m.subscribeToTopic(readers(l)) : await m.unsubscribeFromTopic(readers(l));
      }
    } catch (_) {
      // Tried again at the next start.
    }
  }

  static bool _granted(NotificationSettings s) => s.authorizationStatus == AuthorizationStatus.authorized || s.authorizationStatus == AuthorizationStatus.provisional;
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
