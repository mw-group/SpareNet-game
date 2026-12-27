// The player's own corner: language, the games played on this device, and what is still to come.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../ads.dart';
import '../api.dart';
import '../notes.dart';
import '../config.dart';
import '../state.dart';
import '../texts.dart';
import '../theme.dart';
import '../widgets.dart';

class MeScreen extends StatelessWidget {
  const MeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final state = Scope.of(context), t = state.t;
    Widget heading(String text, {Widget? action}) => Padding(
          padding: const EdgeInsets.fromLTRB(16, 22, 8, 8),
          child: Row(children: [Expanded(child: Text(text, style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w700))), if (action != null) action]),
        );
    return Scaffold(
      appBar: AppBar(title: Text(t('tab.me'))),
      body: ListView(padding: const EdgeInsets.only(bottom: 32), children: [
        heading(t('me.account')),
        Padding(padding: const EdgeInsets.symmetric(horizontal: 16), child: Text(t('me.accountSoon'), style: const TextStyle(color: dim, height: 1.5))),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 0),
          child: Align(alignment: Alignment.centerLeft, child: OutlinedButton.icon(onPressed: () => launchUrl(Uri.parse(Config.site), mode: LaunchMode.externalApplication), icon: const Icon(Icons.open_in_new, size: 18), label: Text(t('me.website')))),
        ),
        heading(t('me.language')),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 16),
          child: SegmentedButton<String>(
            showSelectedIcon: false,
            segments: [for (final l in Texts.langs) ButtonSegment(value: l, label: Text(Texts.names[l]!))],
            selected: {state.lang},
            onSelectionChanged: (s) => state.setLang(s.first),
          ),
        ),
        _Push(notes: Scope.notesOf(context), heading: heading),
        _AdChoice(ads: Scope.adsOf(context), heading: heading),
        heading(t('me.history'), action: state.recent.isEmpty ? null : TextButton(onPressed: state.clearRecent, child: Text(t('me.clear')))),
        if (state.recent.isEmpty)
          Padding(padding: const EdgeInsets.symmetric(horizontal: 16), child: Text(t('me.noHistory'), style: const TextStyle(color: dim)))
        else
          SizedBox(
            height: 420,
            child: Loaded<List<Game>>(
              load: () => Scope.apiOf(context).games(limit: 100),
              builder: (context, games, _) {
                final byId = {for (final g in games) g.id: g};
                final played = [for (final id in state.recent) if (byId[id] != null) byId[id]!];
                return GridView.builder(
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(maxCrossAxisExtent: 240, mainAxisSpacing: 16, crossAxisSpacing: 12, childAspectRatio: 0.98),
                  itemCount: played.length,
                  itemBuilder: (_, i) => GameCard(played[i]),
                );
              },
            ),
          ),
      ]),
    );
  }
}

/// Notifications: the state on this phone and the button that asks. Not shown in a build that cannot send any.
class _Push extends StatefulWidget {
  const _Push({required this.notes, required this.heading});
  final Notes notes;
  final Widget Function(String text, {Widget? action}) heading;

  @override
  State<_Push> createState() => _PushState();
}

class _PushState extends State<_Push> {
  bool? _allowed;
  bool _known = false, _asked = false;

  @override
  void initState() {
    super.initState();
    widget.notes.pushAllowed().then((a) { if (mounted) setState(() { _allowed = a; _known = true; }); });
  }

  Future<void> _ask() async {
    final ok = await widget.notes.askPush(Scope.of(context).lang);
    if (mounted) setState(() { _allowed = ok; _asked = true; });
  }

  @override
  Widget build(BuildContext context) {
    if (!_known || _allowed == null) return const SizedBox.shrink();
    final t = Scope.of(context).t;
    // After a "no" the system does not ask again, so the button gives way to a word on where to change it.
    final text = _allowed! ? t('me.pushOn') : (_asked ? t('me.pushOff') : t('me.pushAbout'));
    return Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
      widget.heading(t('me.push'), action: _allowed! || _asked ? null : TextButton(key: const Key('push-ask'), onPressed: _ask, child: Text(t('me.pushAsk')))),
      Padding(padding: const EdgeInsets.symmetric(horizontal: 16), child: Text(text, style: const TextStyle(color: dim, height: 1.5))),
    ]);
  }
}

/// The way back to the choice about advertising, where the law asks for one.
class _AdChoice extends StatelessWidget {
  const _AdChoice({required this.ads, required this.heading});
  final Ads ads;
  final Widget Function(String text, {Widget? action}) heading;

  @override
  Widget build(BuildContext context) {
    final t = Scope.of(context).t;
    return FutureBuilder<bool>(
      future: ads.privacyChoice(),
      builder: (context, due) => due.data != true
          ? const SizedBox.shrink()
          : Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              heading(t('me.privacy')),
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16),
                child: Align(alignment: Alignment.centerLeft, child: OutlinedButton(key: const Key('ad-choice'), onPressed: ads.showPrivacyChoice, child: Text(t('me.adChoice')))),
              ),
            ]),
    );
  }
}
