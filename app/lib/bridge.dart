// Messages from the page to the shell. The page calls
//   window.NendoryShell.postMessage(JSON.stringify({ type: 'screen', full: true, orientation: 'landscape' }))
// and the shell answers, where there is an answer, by calling window.__nendoryShell(reply) in the page.
// Kept free of Flutter so it can be tested alone.
import 'dart:convert';

sealed class ShellMessage {
  const ShellMessage();

  /// Null when the text is not a message this shell knows. Unknown messages are ignored, never an error:
  /// the site may be newer than the installed app.
  static ShellMessage? parse(String text) {
    Object? raw;
    try {
      raw = jsonDecode(text);
    } on FormatException {
      return null;
    }
    if (raw is! Map) return null;
    final id = raw['id'] is String ? raw['id'] as String : null;
    switch (raw['type']) {
      case 'screen':
        final o = raw['orientation'];
        return ScreenMessage(
          full: raw['full'] == true,
          orientation: o == 'portrait' || o == 'landscape' ? o as String : null,
        );
      case 'hello':
        return HelloMessage(id);
      case 'ad_break':
      case 'ad_reward':
        return AdMessage(id, reward: raw['type'] == 'ad_reward');
      case 'buy':
        final p = raw['productId'];
        return p is String && p.isNotEmpty ? BuyMessage(id, p) : null;
      default:
        return null;
    }
  }
}

/// The game page went full screen or came back, and which way the game wants the phone held.
class ScreenMessage extends ShellMessage {
  const ScreenMessage({required this.full, this.orientation});
  final bool full;
  final String? orientation;
}

/// The page asks what this shell can do.
class HelloMessage extends ShellMessage {
  const HelloMessage(this.id);
  final String? id;
}

class AdMessage extends ShellMessage {
  const AdMessage(this.id, {required this.reward});
  final String? id;
  final bool reward;
}

class BuyMessage extends ShellMessage {
  const BuyMessage(this.id, this.productId);
  final String? id;
  final String productId;
}

/// What the shell tells the page about itself. Advertisements and purchases are not connected yet,
/// and the page is told so instead of being left waiting.
Map<String, Object?> capabilities(String platform) => {
      'shell': 1,
      'platform': platform,
      'ads': false,
      'purchases': false,
    };

/// The script that hands a reply to the page.
String replyScript(String? id, Map<String, Object?> data) =>
    'window.__nendoryShell && window.__nendoryShell(${jsonEncode({'id': id, ...data})});';
