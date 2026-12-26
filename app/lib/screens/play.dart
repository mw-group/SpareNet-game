// The game itself. Games are web pages, so this screen is a web view and nothing else: it takes the
// whole screen but for the camera cut-out, the round corners and the home bar, turns the phone the way the game was made for, and gives everything back on leaving.
// ignore: deprecated_member_use
import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'package:webview_flutter_android/webview_flutter_android.dart';
import 'package:webview_flutter_wkwebview/webview_flutter_wkwebview.dart';

import '../ads.dart';
import '../api.dart';
import '../config.dart';
import '../links.dart';
import '../state.dart';
import '../theme.dart';

class PlayScreen extends StatefulWidget {
  const PlayScreen({super.key, required this.game});
  final Game game;

  @override
  State<PlayScreen> createState() => _PlayScreenState();
}

class _PlayScreenState extends State<PlayScreen> {
  late final WebViewController _web;
  final _links = Links(site: Config.site, play: Config.playBase);
  bool _ready = false;
  String? _failure;
  // Whether a swipe may close the game now. The game says so itself (title screen, paused); until it has said
  // anything, as while it loads or when the page failed, the way out is open.
  bool _mayLeave = true;
  double _pulled = 0;
  Ads? _ads;
  // Where the game wants a strip of advertising: 'top', 'bottom' or 'none'.
  String _strip = 'none';

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_ads != null) return;
    _ads = Scope.adsOf(context);
    _ads!.rewardReady.addListener(_tellReady);
  }

  @override
  void initState() {
    super.initState();
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.immersiveSticky);
    SystemChrome.setPreferredOrientations(widget.game.portrait ? [DeviceOrientation.portraitUp] : [DeviceOrientation.landscapeLeft, DeviceOrientation.landscapeRight]);
    // Sound must be able to start without a tap on the page: the player already pressed Play in the app.
    final PlatformWebViewControllerCreationParams params = WebViewPlatform.instance is WebKitWebViewPlatform
        ? WebKitWebViewControllerCreationParams(allowsInlineMediaPlayback: true, mediaTypesRequiringUserAction: const {})
        : const PlatformWebViewControllerCreationParams();
    _web = WebViewController.fromPlatformCreationParams(params)
      ..setJavaScriptMode(JavaScriptMode.unrestricted)
      ..setBackgroundColor(Colors.black)
      ..addJavaScriptChannel('NendoryShell', onMessageReceived: (m) => _onGameMessage(m.message))
      ..setNavigationDelegate(NavigationDelegate(
        onNavigationRequest: _onNavigation,
        onPageFinished: (_) { if (mounted) setState(() => _ready = true); },
        onWebResourceError: (e) {
          // Only a failure of the page itself replaces the page: a picture that fails is the game's matter.
          if ((e.isForMainFrame ?? false) && mounted) setState(() { _failure = e.description; _ready = true; });
        },
      ));
    final platform = _web.platform;
    if (platform is AndroidWebViewController) platform.setMediaPlaybackRequiresUserGesture(false);
    _web.loadRequest(Uri.parse(widget.game.playUrl));
  }

  @override
  void dispose() {
    _ads?.rewardReady.removeListener(_tellReady);
    SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
    SystemChrome.setPreferredOrientations(DeviceOrientation.values);
    super.dispose();
  }

  /// A game stays on the play address; anything else it wants to open goes to the phone's browser.
  NavigationDecision _onNavigation(NavigationRequest request) {
    switch (_links.target(request.url, mainFrame: request.isMainFrame)) {
      case LinkTarget.inside:
        return NavigationDecision.navigate;
      case LinkTarget.outside:
        launchUrl(Uri.parse(request.url), mode: LaunchMode.externalApplication);
        return NavigationDecision.prevent;
      case LinkTarget.blocked:
        return NavigationDecision.prevent;
    }
  }

  /// What the game tells the app. Its word on whether the player may leave: `{"mw":"leave","data":{"ok":true}}`;
  /// its statistics of play: `{"mw":"track","data":{...}}`, passed on to the site; a short shake of the phone:
  /// `{"mw":"vibrate","data":{"strength":"medium"}}`; a request for an ad: `{"mw":"ad","data":{"kind":"break","id":1}}`;
  /// where it wants a strip of advertising: `{"mw":"ad","data":{"kind":"banner","id":0,"where":"bottom"}}`.
  /// Anything else is ignored.
  void _onGameMessage(String text) {
    final strip = bannerSaid(text);
    if (strip != null) {
      if (strip != _strip && mounted) setState(() => _strip = strip);
      return;
    }
    final ad = adSaid(text);
    if (ad != null) { _onAd(ad.kind, ad.id); return; }
    final shake = vibrateSaid(text);
    if (shake != null) {
      switch (shake) {
        case 'heavy': HapticFeedback.heavyImpact();
        case 'medium': HapticFeedback.mediumImpact();
        default: HapticFeedback.lightImpact();
      }
      return;
    }
    final notes = trackSaid(text);
    if (notes != null) { Scope.apiOf(context).track(widget.game.id, notes); return; }
    final ok = leaveSaid(text);
    if (ok != null && ok != _mayLeave && mounted) setState(() { _mayLeave = ok; _pulled = 0; });
  }

  void _tell(String script) { if (mounted) _web.runJavaScript(script).catchError((_) {/* the page is gone */}); }

  void _tellReady() => _tell(adAnswer(0, 'ready', ok: _ads?.rewardReady.value ?? false));

  /// The game asked for an ad. It is told when the ad covers the screen, so that it stands still and silent,
  /// and when it may go on, with or without a reward. With no ad to show it goes on at once.
  Future<void> _onAd(String kind, int id) async {
    final ads = _ads;
    if (ads == null || kind == 'ask') { _tellReady(); return; }
    void shown() => _tell(adAnswer(id, 'show'));
    var earned = false;
    try {
      if (kind == 'reward') { earned = await ads.showReward(shown: shown); } else { await ads.showBreak(shown: shown); }
    } catch (_) {/* no ad this time */}
    // An ad brings the system bars back; the game takes the whole screen again.
    if (mounted) SystemChrome.setEnabledSystemUIMode(SystemUiMode.immersiveSticky);
    _tell(adAnswer(id, 'done', ok: earned));
  }

  void _retry() {
    setState(() { _failure = null; _ready = false; _mayLeave = true; _strip = 'none'; });
    _web.loadRequest(Uri.parse(widget.game.playUrl));
  }

  @override
  Widget build(BuildContext context) {
    final t = Scope.of(context).t;
    return Scaffold(
      backgroundColor: Colors.black,
      body: Stack(children: [
        // The game keeps clear of the top and the bottom here; the sides are kept clear for every screen in main.dart.
        // A strip of advertising the game asked for stands above or below the game, never on it.
        Positioned.fill(
          child: SafeArea(
            child: Column(children: [
              if (_strip == 'top') KeyedSubtree(key: const Key('strip-top'), child: (_ads ?? const NoAds()).banner()),
              Expanded(key: const Key('game'), child: WebViewWidget(controller: _web)),
              if (_strip == 'bottom') KeyedSubtree(key: const Key('strip-bottom'), child: (_ads ?? const NoAds()).banner()),
            ]),
          ),
        ),
        if (!_ready) const Positioned.fill(child: ColoredBox(color: Colors.black, child: Center(child: SizedBox(width: 26, height: 26, child: CircularProgressIndicator(strokeWidth: 2.5))))),
        if (_failure != null)
          Positioned.fill(
            child: ColoredBox(
              color: ink,
              child: Center(
                child: Column(mainAxisSize: MainAxisSize.min, children: [
                  Text(t('play.failed'), style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w600)),
                  const SizedBox(height: 8),
                  Text(_failure!, style: const TextStyle(color: dim), textAlign: TextAlign.center),
                  const SizedBox(height: 18),
                  FilledButton(onPressed: _retry, child: Text(t('common.retry'))),
                ]),
              ),
            ),
          ),
        // The way out: a swipe in from the left edge, as everywhere on an iPhone, and only when the game says a
        // player may leave. In the middle of play the strip is not there at all, so every touch is the game's.
        if (_mayLeave || _failure != null)
          Positioned(
            left: 0, top: 0, bottom: 0,
            width: MediaQuery.paddingOf(context).left + leaveStrip,
            child: GestureDetector(
              key: const Key('leave-strip'),
              behavior: HitTestBehavior.translucent,
              onHorizontalDragStart: (_) => _pulled = 0,
              onHorizontalDragUpdate: (d) => _pulled += d.delta.dx,
              onHorizontalDragEnd: (d) {
                if (_pulled >= leavePull || (d.primaryVelocity ?? 0) > 700) Navigator.of(context).maybePop();
                _pulled = 0;
              },
              // A faint mark says where to pull.
              child: Align(
                alignment: Alignment.centerRight,
                child: Container(width: 4, height: 44, margin: const EdgeInsets.only(right: 8), decoration: BoxDecoration(color: const Color(0x59FFFFFF), borderRadius: BorderRadius.circular(2))),
              ),
            ),
          ),
      ]),
    );
  }
}

/// How wide the strip at the left edge is that takes the swipe, and how far a finger must go.
const double leaveStrip = 28;
const double leavePull = 70;

/// What a message of the game says about leaving: true or false, or null when it is about something else.
bool? leaveSaid(String text) {
  try {
    final m = jsonDecode(text);
    if (m is Map && m['mw'] == 'leave' && m['data'] is Map && m['data']['ok'] is bool) return m['data']['ok'] as bool;
  } catch (_) {/* not ours */}
  return null;
}

/// How strong a shake the game asks for ('light', 'medium' or 'heavy'), or null when the message is something else.
/// Whether the player wants shakes at all is settled inside the game before it asks.
String? vibrateSaid(String text) {
  try {
    final m = jsonDecode(text);
    if (m is Map && m['mw'] == 'vibrate') {
      final s = m['data'] is Map ? m['data']['strength'] : null;
      return s == 'heavy' || s == 'medium' ? s as String : 'light';
    }
  } catch (_) {/* not ours */}
  return null;
}

/// The statistics inside a game's message, or null when the message is something else.
Map<String, dynamic>? trackSaid(String text) {
  try {
    final m = jsonDecode(text);
    if (m is Map && m['mw'] == 'track' && m['data'] is Map && m['data']['events'] is List) return Map<String, dynamic>.from(m['data'] as Map);
  } catch (_) {/* not ours */}
  return null;
}
