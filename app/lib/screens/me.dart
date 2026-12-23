// The player's own corner: language, the games played on this device, and what is still to come.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../api.dart';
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
