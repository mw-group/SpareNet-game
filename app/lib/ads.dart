// Advertising in the app. A game never shows an ad itself: it asks the app (see screens/play.dart), and the
// app shows one of two kinds over the whole screen: a break between two rounds, or an ad the player chose
// to watch for a reward. Who delivers them is hidden behind [Ads], so the screens and the tests do not
// know AdMob.
import 'dart:async';
import 'dart:convert';
import 'dart:io' show Platform;

import 'package:flutter/foundation.dart';
import 'package:google_mobile_ads/google_mobile_ads.dart';

import 'config.dart';

abstract class Ads {
  /// Whether an ad for a reward is loaded and could start at once.
  ValueListenable<bool> get rewardReady;

  /// A full-screen ad if one is loaded and due. [shown] is called when it covers the screen.
  /// Completes when the game may go on, shown or not.
  Future<void> showBreak({VoidCallback? shown});

  /// An ad for a reward. Completes with true only when it was watched to the end.
  Future<bool> showReward({VoidCallback? shown});

  /// Whether the law where this player lives asks for a way to change the choice about advertising later.
  Future<bool> privacyChoice();

  /// Shows that choice again.
  Future<void> showPrivacyChoice();
}

/// No advertising at all: tests, and builds made with `--dart-define=ADS=off`.
class NoAds implements Ads {
  const NoAds();
  static final ValueNotifier<bool> _never = ValueNotifier(false);

  @override
  ValueListenable<bool> get rewardReady => _never;
  @override
  Future<void> showBreak({VoidCallback? shown}) async {}
  @override
  Future<bool> showReward({VoidCallback? shown}) async => false;
  @override
  Future<bool> privacyChoice() async => false;
  @override
  Future<void> showPrivacyChoice() async {}
}

/// The ad places of one store's app.
class AdUnits {
  const AdUnits(this.breakUnit, this.rewardUnit);
  final String breakUnit, rewardUnit;

  // Google's own sample places: they always deliver a test ad and never earn or cost anything.
  static const _testAndroid = AdUnits('ca-app-pub-3940256099942544/1033173712', 'ca-app-pub-3940256099942544/5224354917');
  static const _testIos = AdUnits('ca-app-pub-3940256099942544/4411468910', 'ca-app-pub-3940256099942544/1712485313');
  // The places "game-break" and "game-reward" of the two Nendory apps in AdMob.
  static const _liveAndroid = AdUnits('ca-app-pub-5484814111303663/8147172926', 'ca-app-pub-5484814111303663/3986079403');
  static const _liveIos = AdUnits('ca-app-pub-5484814111303663/8803291810', 'ca-app-pub-5484814111303663/6344649437');

  static AdUnits pick({required bool ios, required bool test}) => test ? (ios ? _testIos : _testAndroid) : (ios ? _liveIos : _liveAndroid);
}

/// What the build says about advertising: 'off', 'test' or 'live'. Unsaid, a debug build shows test ads
/// and a release build real ones.
String adsMode({String said = Config.ads, bool debug = kDebugMode}) => said == 'off' || said == 'test' || said == 'live' ? said : (debug ? 'test' : 'live');

/// The advertising of this build, started in the background.
Ads startAds() {
  final mode = adsMode();
  if (mode == 'off' || !(Platform.isIOS || Platform.isAndroid)) return const NoAds();
  return AdMobAds(AdUnits.pick(ios: Platform.isIOS, test: mode == 'test'), gap: const Duration(seconds: Config.adsGap))..start();
}

class AdMobAds implements Ads {
  AdMobAds(this.units, {this.gap = const Duration(seconds: 120)});
  final AdUnits units;

  /// The shortest time between two ads; a break that comes sooner is skipped.
  final Duration gap;

  final ValueNotifier<bool> _ready = ValueNotifier(false);
  InterstitialAd? _break;
  RewardedAd? _reward;
  DateTime? _last;
  bool _started = false, _showing = false;

  @override
  ValueListenable<bool> get rewardReady => _ready;

  Future<void> start() async {
    if (_started) return;
    _started = true;
    try {
      // Where the law asks for it, the player is asked first; nothing is requested from the ad network before the answer.
      if (!await _consent()) return;
      await MobileAds.instance.initialize();
    } catch (_) {
      return; // No advertising on this device; games go on without.
    }
    _loadBreak();
    _loadReward();
  }

  /// Google's own form (set up in AdMob under "Privacy & messaging"): the consent question in Europe and,
  /// on an iPhone, the explanation before the system's question about tracking. It is shown only where and
  /// when it is due. True when ads may be requested. When Google cannot say whether a form is due (no line,
  /// or no form set up in AdMob), the answer of an earlier start counts, and without one ads go on as for
  /// a player who was never asked.
  Future<bool> _consent() async {
    final asked = Completer<bool>();
    ConsentInformation.instance.requestConsentInfoUpdate(
      ConsentRequestParameters(),
      () => ConsentForm.loadAndShowConsentFormIfRequired((_) { if (!asked.isCompleted) asked.complete(true); }),
      (_) { if (!asked.isCompleted) asked.complete(false); },
    );
    final known = await asked.future.timeout(const Duration(seconds: 60), onTimeout: () => false);
    return !known || await ConsentInformation.instance.canRequestAds();
  }

  @override
  Future<bool> privacyChoice() async {
    try {
      return await ConsentInformation.instance.getPrivacyOptionsRequirementStatus() == PrivacyOptionsRequirementStatus.required;
    } catch (_) {
      return false;
    }
  }

  @override
  Future<void> showPrivacyChoice() {
    final done = Completer<void>();
    ConsentForm.showPrivacyOptionsForm((_) { if (!done.isCompleted) done.complete(); });
    return done.future;
  }

  /// A failed load is tried again later, each time after a longer wait, so a phone without a line is left in peace.
  void _again(int tries, void Function(int tries) load) => Timer(Duration(seconds: 30 * (1 << tries.clamp(0, 5))), () => load(tries + 1));

  void _loadBreak([int tries = 0]) {
    InterstitialAd.load(
      adUnitId: units.breakUnit,
      request: const AdRequest(),
      adLoadCallback: InterstitialAdLoadCallback(onAdLoaded: (ad) => _break = ad, onAdFailedToLoad: (_) => _again(tries, _loadBreak)),
    );
  }

  void _loadReward([int tries = 0]) {
    RewardedAd.load(
      adUnitId: units.rewardUnit,
      request: const AdRequest(),
      rewardedAdLoadCallback: RewardedAdLoadCallback(
        onAdLoaded: (ad) {
          _reward = ad;
          _ready.value = true;
        },
        onAdFailedToLoad: (_) => _again(tries, _loadReward),
      ),
    );
  }

  @override
  Future<void> showBreak({VoidCallback? shown}) {
    final ad = _break;
    if (ad == null || _showing || (_last != null && DateTime.now().difference(_last!) < gap)) return Future.value();
    _break = null;
    _showing = true;
    final done = Completer<void>();
    void end() {
      _showing = false;
      ad.dispose();
      _loadBreak();
      if (!done.isCompleted) done.complete();
    }

    ad.fullScreenContentCallback = FullScreenContentCallback(
      onAdShowedFullScreenContent: (_) {
        _last = DateTime.now();
        shown?.call();
      },
      onAdDismissedFullScreenContent: (_) => end(),
      onAdFailedToShowFullScreenContent: (_, __) => end(),
    );
    ad.show().catchError((_) => end());
    return done.future;
  }

  @override
  Future<bool> showReward({VoidCallback? shown}) {
    final ad = _reward;
    if (ad == null || _showing) return Future.value(false);
    _reward = null;
    _ready.value = false;
    _showing = true;
    var earned = false;
    final done = Completer<bool>();
    void end() {
      _showing = false;
      ad.dispose();
      _loadReward();
      if (!done.isCompleted) done.complete(earned);
    }

    ad.fullScreenContentCallback = FullScreenContentCallback(
      onAdShowedFullScreenContent: (_) {
        // A player who has just watched an ad by choice is not given a break right after it.
        _last = DateTime.now();
        shown?.call();
      },
      onAdDismissedFullScreenContent: (_) => end(),
      onAdFailedToShowFullScreenContent: (_, __) => end(),
    );
    ad.show(onUserEarnedReward: (_, __) => earned = true).catchError((_) => end());
    return done.future;
  }
}

/// What a game asks about advertising: `{"mw":"ad","data":{"kind":"break","id":3}}`. The kinds are 'break',
/// 'reward' and 'ask' (is a rewarded ad ready?). Null when the message is about something else.
({String kind, int id})? adSaid(String text) {
  try {
    final m = jsonDecode(text);
    if (m is Map && m['mw'] == 'ad' && m['data'] is Map) {
      final kind = m['data']['kind'], id = m['data']['id'];
      if ((kind == 'break' || kind == 'reward' || kind == 'ask') && id is int && id >= 0) return (kind: kind as String, id: id);
    }
  } catch (_) {/* not ours */}
  return null;
}

/// The line of script that tells the game how its request stands: 'show' (the ad covers the screen now),
/// 'done' (go on; [ok] says whether a reward was earned) or 'ready' ([ok]: a rewarded ad could start).
String adAnswer(int id, String state, {bool ok = false}) => 'window.__mwAd&&window.__mwAd($id,${jsonEncode(state)},$ok)';
