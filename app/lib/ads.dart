// Advertising in the app. A game never shows an ad itself: it asks the app (see screens/play.dart), and the
// app shows one of two kinds over the whole screen: a break between two rounds, or an ad the player chose
// to watch for a reward. A game may also ask for a strip of advertising above or below its picture; the
// play screen makes room for it, so it never covers the game. Who delivers them is hidden behind [Ads],
// so the screens and the tests do not know AdMob.
import 'dart:async';
import 'dart:convert';
import 'dart:io' show Platform;

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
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

  /// A strip of advertising as wide as the place it is put in. It has no height until an ad is there.
  Widget banner();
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
  @override
  Widget banner() => const SizedBox.shrink();
}

/// The ad places of one store's app.
class AdUnits {
  const AdUnits(this.breakUnit, this.rewardUnit, this.bannerUnit);
  final String breakUnit, rewardUnit, bannerUnit;

  // Google's own sample places: they always deliver a test ad and never earn or cost anything.
  static const _testAndroid = AdUnits('ca-app-pub-3940256099942544/1033173712', 'ca-app-pub-3940256099942544/5224354917', 'ca-app-pub-3940256099942544/9214589741');
  static const _testIos = AdUnits('ca-app-pub-3940256099942544/4411468910', 'ca-app-pub-3940256099942544/1712485313', 'ca-app-pub-3940256099942544/2435281174');
  // The places "game-break", "game-reward" and "game-banner" of the two Nendory apps in AdMob.
  static const _liveAndroid = AdUnits('ca-app-pub-5484814111303663/8147172926', 'ca-app-pub-5484814111303663/3986079403', 'ca-app-pub-5484814111303663/4648066564');
  static const _liveIos = AdUnits('ca-app-pub-5484814111303663/8803291810', 'ca-app-pub-5484814111303663/6344649437', 'ca-app-pub-5484814111303663/1572503201');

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
  // Whether the ad network may be asked: the player's answer is known and the network has started.
  final ValueNotifier<bool> _open = ValueNotifier(false);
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
    _open.value = true;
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

  @override
  Widget banner() => _Strip(unit: units.bannerUnit, open: _open);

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

/// One strip of advertising. It asks for an ad that fits the width it was given, in the size Google picks for
/// this screen, and asks again when the width changes (the phone was turned). Until an ad has come it takes
/// no room; an ad that does not come is not asked for again while this strip stays up.
class _Strip extends StatefulWidget {
  const _Strip({required this.unit, required this.open});
  final String unit;
  final ValueListenable<bool> open;

  @override
  State<_Strip> createState() => _StripState();
}

class _StripState extends State<_Strip> {
  BannerAd? _ad, _coming;
  int _width = 0;

  @override
  void initState() {
    super.initState();
    widget.open.addListener(_load);
  }

  @override
  void dispose() {
    widget.open.removeListener(_load);
    _coming?.dispose();
    _ad?.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    final width = _width;
    if (!mounted || width <= 0 || !widget.open.value) return;
    AnchoredAdaptiveBannerAdSize? size;
    try {
      size = await AdSize.getLargeAnchoredAdaptiveBannerAdSize(width);
    } catch (_) {/* no ad this time */}
    if (size == null || !mounted || width != _width) return;
    _coming?.dispose();
    late final BannerAd ad;
    ad = BannerAd(
      adUnitId: widget.unit,
      size: size,
      request: const AdRequest(),
      listener: BannerAdListener(
        onAdLoaded: (_) {
          if (!mounted || _coming != ad) { ad.dispose(); return; }
          final old = _ad;
          setState(() { _ad = ad; _coming = null; });
          old?.dispose();
        },
        onAdFailedToLoad: (_, __) {
          if (_coming == ad) _coming = null;
          ad.dispose();
        },
      ),
    );
    _coming = ad;
    ad.load();
  }

  @override
  Widget build(BuildContext context) => LayoutBuilder(builder: (context, box) {
        final width = box.maxWidth.isFinite ? box.maxWidth.truncate() : 0;
        if (width != _width) {
          _width = width;
          WidgetsBinding.instance.addPostFrameCallback((_) => _load());
        }
        final ad = _ad;
        if (ad == null) return const SizedBox(width: double.infinity);
        return SizedBox(
          width: double.infinity,
          height: ad.size.height.toDouble(),
          child: Center(child: SizedBox(width: ad.size.width.toDouble(), height: ad.size.height.toDouble(), child: AdWidget(ad: ad))),
        );
      });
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

/// Where a game wants its strip of advertising: 'top', 'bottom' or 'none' (take it away), from
/// `{"mw":"ad","data":{"kind":"banner","id":0,"where":"bottom"}}`. Null when the message is about something else.
String? bannerSaid(String text) {
  try {
    final m = jsonDecode(text);
    if (m is Map && m['mw'] == 'ad' && m['data'] is Map && m['data']['kind'] == 'banner') {
      final where = m['data']['where'];
      if (where == 'top' || where == 'bottom' || where == 'none') return where as String;
    }
  } catch (_) {/* not ours */}
  return null;
}

/// The line of script that tells the game how its request stands: 'show' (the ad covers the screen now),
/// 'done' (go on; [ok] says whether a reward was earned) or 'ready' ([ok]: a rewarded ad could start).
String adAnswer(int id, String state, {bool ok = false}) => 'window.__mwAd&&window.__mwAd($id,${jsonEncode(state)},$ok)';
