// Nendory for iOS and Android: a thin shell around the site.
// The shell owns what a web page cannot do well on a phone (turning the screen, hiding the system bars,
// the Android back button, links that belong in another app) and, later, advertisements and purchases.
// Everything else is the site itself, so a new game needs no new version of the app.
import 'dart:io' show Platform;

// The older import is kept on purpose: it also works with Flutter versions from before the split of the material library.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'package:webview_flutter_android/webview_flutter_android.dart';
import 'package:webview_flutter_wkwebview/webview_flutter_wkwebview.dart';

import 'bridge.dart';
import 'config.dart';
import 'links.dart';

const _ink = Color(0xFF0B0D12);
const _accent = Color(0xFF7C5CFF);

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  SystemChrome.setSystemUIOverlayStyle(SystemUiOverlayStyle.light.copyWith(statusBarColor: Colors.transparent, systemNavigationBarColor: _ink));
  runApp(const NendoryApp());
}

class NendoryApp extends StatelessWidget {
  const NendoryApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: Config.name,
        debugShowCheckedModeBanner: false,
        theme: ThemeData(brightness: Brightness.dark, scaffoldBackgroundColor: _ink, colorScheme: const ColorScheme.dark(primary: _accent, surface: Color(0xFF161A22))),
        home: const Shell(),
      );
}

class Shell extends StatefulWidget {
  const Shell({super.key});

  @override
  State<Shell> createState() => _ShellState();
}

class _ShellState extends State<Shell> {
  late final WebViewController _web;
  final _links = Links(site: Config.site, play: Config.play);

  /// The first page has been drawn: until then the name of the app is shown over the web view.
  bool _ready = false;

  /// What went wrong with the page itself, when it could not be loaded.
  String? _failure;
  bool _full = false;

  @override
  void initState() {
    super.initState();
    // The web view is created with the app, behind the opening screen, so the site is already loading
    // while the app is still appearing.
    final PlatformWebViewControllerCreationParams params = WebViewPlatform.instance is WebKitWebViewPlatform
        ? WebKitWebViewControllerCreationParams(allowsInlineMediaPlayback: true, mediaTypesRequiringUserAction: const {})
        : const PlatformWebViewControllerCreationParams();
    _web = WebViewController.fromPlatformCreationParams(params)
      ..setJavaScriptMode(JavaScriptMode.unrestricted)
      ..setBackgroundColor(_ink)
      ..addJavaScriptChannel('NendoryShell', onMessageReceived: (m) => _onMessage(m.message))
      ..setNavigationDelegate(NavigationDelegate(
        onNavigationRequest: _onNavigation,
        onPageStarted: (_) => setState(() => _failure = null),
        onPageFinished: (_) => setState(() => _ready = true),
        onWebResourceError: (e) {
          // Only a failure of the page itself replaces the page: a picture or a frame that fails is the page's matter.
          if (e.isForMainFrame ?? false) setState(() { _failure = e.description; _ready = true; });
        },
        onHttpAuthRequest: _onAuth,
      ));
    final platform = _web.platform;
    if (platform is AndroidWebViewController) platform.setMediaPlaybackRequiresUserGesture(false);
    _start();
  }

  Future<void> _start() async {
    // The site can tell the app from a browser by the end of this text.
    final agent = await _web.getUserAgent();
    await _web.setUserAgent('${agent ?? ''} NendoryApp/1'.trim());
    await _web.loadRequest(Uri.parse(Config.site));
  }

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

  void _onMessage(String text) {
    final message = ShellMessage.parse(text);
    switch (message) {
      case ScreenMessage():
        _screen(message);
      case HelloMessage():
        _web.runJavaScript(replyScript(message.id, capabilities(Platform.isIOS ? 'ios' : 'android')));
      case AdMessage():
        // Not connected yet: the page is told at once that nothing was shown.
        _web.runJavaScript(replyScript(message.id, {'shown': false, 'rewarded': false}));
      case BuyMessage():
        _web.runJavaScript(replyScript(message.id, {'bought': false}));
      case null:
        break;
    }
  }

  /// A game in full screen gets the whole glass and the way of holding the phone it was made for.
  void _screen(ScreenMessage m) {
    setState(() => _full = m.full);
    if (m.full) {
      SystemChrome.setEnabledSystemUIMode(SystemUiMode.immersiveSticky);
      SystemChrome.setPreferredOrientations(switch (m.orientation) {
        'landscape' => [DeviceOrientation.landscapeLeft, DeviceOrientation.landscapeRight],
        'portrait' => [DeviceOrientation.portraitUp],
        _ => DeviceOrientation.values,
      });
    } else {
      SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
      SystemChrome.setPreferredOrientations(DeviceOrientation.values);
    }
  }

  /// While the site is closed to the public it asks for a visitor name and password.
  Future<void> _onAuth(HttpAuthRequest request) async {
    final user = TextEditingController(), pass = TextEditingController();
    final go = await showDialog<bool>(
      context: context,
      barrierDismissible: false,
      builder: (context) => AlertDialog(
        title: Text(request.host),
        content: Column(mainAxisSize: MainAxisSize.min, children: [
          TextField(controller: user, autocorrect: false, decoration: const InputDecoration(labelText: 'Name')),
          TextField(controller: pass, obscureText: true, decoration: const InputDecoration(labelText: 'Password')),
        ]),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('Cancel')),
          FilledButton(onPressed: () => Navigator.pop(context, true), child: const Text('Open')),
        ],
      ),
    );
    if (go == true) {
      request.onProceed(WebViewCredential(user: user.text, password: pass.text));
    } else {
      request.onCancel();
    }
  }

  Future<void> _back() async {
    if (_full) {
      // Leaving full screen is the page's own doing: it puts its layout back and tells the shell.
      await _web.runJavaScript('window.dispatchEvent(new Event("nendory-back"));');
    } else if (await _web.canGoBack()) {
      await _web.goBack();
    } else {
      await SystemNavigator.pop();
    }
  }

  @override
  Widget build(BuildContext context) {
    final page = Stack(children: [
      WebViewWidget(controller: _web),
      if (_failure != null) _Failure(detail: _failure!, onRetry: () { setState(() { _failure = null; _ready = false; }); _web.loadRequest(Uri.parse(Config.site)); }),
      if (!_ready) const _Opening(),
    ]);
    return PopScope(
      canPop: false,
      onPopInvokedWithResult: (didPop, _) { if (!didPop) _back(); },
      child: Scaffold(body: _full ? page : SafeArea(child: page)),
    );
  }
}

class _Opening extends StatelessWidget {
  const _Opening();

  @override
  Widget build(BuildContext context) => const ColoredBox(
        color: _ink,
        child: Center(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            Text(Config.name, style: TextStyle(fontSize: 34, fontWeight: FontWeight.w700, letterSpacing: 0.5)),
            SizedBox(height: 28),
            SizedBox(width: 22, height: 22, child: CircularProgressIndicator(strokeWidth: 2.5)),
          ]),
        ),
      );
}

class _Failure extends StatelessWidget {
  const _Failure({required this.detail, required this.onRetry});
  final String detail;
  final VoidCallback onRetry;

  @override
  Widget build(BuildContext context) => ColoredBox(
        color: _ink,
        child: Center(
          child: Padding(
            padding: const EdgeInsets.all(32),
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              const Text('The page could not be opened', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w600), textAlign: TextAlign.center),
              const SizedBox(height: 10),
              Text(detail, style: const TextStyle(color: Colors.white54), textAlign: TextAlign.center),
              const SizedBox(height: 24),
              FilledButton(onPressed: onRetry, child: const Text('Try again')),
            ]),
          ),
        ),
      );
}
