// The game itself. Games are web pages, so this screen is a web view and nothing else: it takes the
// whole screen but for the camera cut-out, the round corners and the home bar, turns the phone the way the game was made for, and gives everything back on leaving.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'package:webview_flutter_android/webview_flutter_android.dart';
import 'package:webview_flutter_wkwebview/webview_flutter_wkwebview.dart';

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

  void _retry() {
    setState(() { _failure = null; _ready = false; });
    _web.loadRequest(Uri.parse(widget.game.playUrl));
  }

  @override
  Widget build(BuildContext context) {
    final t = Scope.of(context).t;
    return Scaffold(
      backgroundColor: Colors.black,
      body: Stack(children: [
        // The game keeps clear of the top and the bottom here; the sides are kept clear for every screen in main.dart.
        Positioned.fill(child: SafeArea(child: WebViewWidget(controller: _web))),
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
        // The way out. Small and faint, in the corner a game uses least; iPhones have no back button.
        Positioned(
          top: 0, left: 0,
          child: SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(6),
              child: Material(
                color: const Color(0x66000000),
                shape: const CircleBorder(),
                child: IconButton(tooltip: t('play.close'), visualDensity: VisualDensity.compact, icon: const Icon(Icons.close, size: 20, color: Colors.white70), onPressed: () => Navigator.of(context).maybePop()),
              ),
            ),
          ),
        ),
      ]),
    );
  }
}
