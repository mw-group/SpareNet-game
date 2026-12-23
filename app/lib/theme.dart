// The look of the app: the same dark colours as the site.
// The older import is kept on purpose: it also works with Flutter versions from before the split of the material library.
// ignore: deprecated_member_use
import 'package:flutter/material.dart';

const ink = Color(0xFF0B0D12);
const card = Color(0xFF161A22);
const line = Color(0x1FFFFFFF);
const accent = Color(0xFF7C5CFF);
const dim = Color(0xFFA0A7B8);

ThemeData appTheme() => ThemeData(
      brightness: Brightness.dark,
      scaffoldBackgroundColor: ink,
      colorScheme: const ColorScheme.dark(primary: accent, secondary: accent, secondaryContainer: Color(0x557C5CFF), onSecondaryContainer: Colors.white, surface: card),
      appBarTheme: const AppBarTheme(backgroundColor: ink, surfaceTintColor: Colors.transparent, elevation: 0, scrolledUnderElevation: 0),
      navigationBarTheme: const NavigationBarThemeData(backgroundColor: card, indicatorColor: Color(0x337C5CFF), height: 64),
      splashFactory: InkSparkle.splashFactory,
    );

/// A colour written the way the site writes it: "#a31f22".
Color hex(String text, [Color or = card]) {
  final s = text.replaceFirst('#', '');
  final v = int.tryParse(s.length == 6 ? 'FF$s' : s, radix: 16);
  return v == null ? or : Color(v);
}
