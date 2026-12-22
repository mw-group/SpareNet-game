// Decides what happens to an address the page wants to open. Kept free of Flutter so it can be tested alone.

enum LinkTarget {
  /// Stays in the shell's own web view.
  inside,

  /// Handed to the phone: the browser, the mail app, the dialler.
  outside,

  /// Not opened at all.
  blocked,
}

class Links {
  Links({required String site, String play = ''})
      : _hosts = {
          for (final a in [site, play])
            if (a.isNotEmpty && Uri.tryParse(a)?.host.isNotEmpty == true) Uri.parse(a).host.toLowerCase(),
        };

  final Set<String> _hosts;

  /// Sign-in goes through these: the pages must stay inside, or the session never reaches the shell.
  static const _signIn = ['supabase.co', 'accounts.google.com', 'access.line.me', 'appleid.apple.com'];

  LinkTarget target(String address, {bool mainFrame = true}) {
    final uri = Uri.tryParse(address);
    if (uri == null) return LinkTarget.blocked;
    switch (uri.scheme) {
      case 'about':
      case 'blob':
      case 'data':
        return mainFrame && uri.scheme == 'data' ? LinkTarget.blocked : LinkTarget.inside;
      case 'http':
      case 'https':
        break;
      case 'mailto':
      case 'tel':
        return LinkTarget.outside;
      default:
        return LinkTarget.blocked;
    }
    // What a page loads into its own frames (the game, an advertisement) is its own business.
    if (!mainFrame) return LinkTarget.inside;
    final host = uri.host.toLowerCase();
    if (_hosts.contains(host)) return LinkTarget.inside;
    if (_signIn.any((s) => host == s || host.endsWith('.$s'))) return LinkTarget.inside;
    return LinkTarget.outside;
  }
}
