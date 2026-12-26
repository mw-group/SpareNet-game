// Puts this app's settings into the ios/ and android/ folders that `flutter create` made.
// Safe to run again: every step first looks whether it is already done.
//   dart run tool/platform.dart
import 'dart:io';
import 'dart:typed_data';

const ink = [0x0B, 0x0D, 0x12];
// The two Nendory apps in AdMob. Without these lines in the platform folders the app stops at its start.
const admobAndroid = 'ca-app-pub-5484814111303663~2675675190';
const admobIos = 'ca-app-pub-5484814111303663~9238406082';
var changed = 0;

void edit(String path, String Function(String) change) {
  final file = File(path);
  if (!file.existsSync()) {
    stderr.writeln('missing: $path');
    exitCode = 1;
    return;
  }
  final before = file.readAsStringSync(), after = change(before);
  if (after != before) {
    file.writeAsStringSync(after);
    changed++;
    stdout.writeln('changed: $path');
  }
}

/// The step could not find the place it changes: the folders come from another Flutter version than expected.
String fail(String path, String what, String text) {
  stderr.writeln('$path: $what not found, left as it is');
  exitCode = 1;
  return text;
}

void main() {
  const manifest = 'android/app/src/main/AndroidManifest.xml';
  edit(manifest, (s) {
    s = s.replaceFirst(RegExp(r'android:label="[^"]*"'), 'android:label="Nendory"');
    if (s.contains('android.permission.INTERNET')) return s;
    final at = s.indexOf('<application');
    if (at < 0) return fail(manifest, '<application', s);
    // The whole app is a web view: without this a release build shows nothing.
    return '${s.substring(0, at)}<uses-permission android:name="android.permission.INTERNET"/>\n    ${s.substring(at)}';
  });

  edit(manifest, (s) {
    if (s.contains('com.google.android.gms.ads.APPLICATION_ID')) return s;
    final at = s.indexOf('</application>');
    if (at < 0) return fail(manifest, '</application>', s);
    return '${s.substring(0, at)}    <meta-data android:name="com.google.android.gms.ads.APPLICATION_ID" android:value="$admobAndroid"/>\n    ${s.substring(at)}';
  });

  const debug = 'android/app/src/debug/AndroidManifest.xml';
  edit(debug, (s) {
    if (s.contains('usesCleartextTraffic')) return s;
    final at = s.lastIndexOf('</manifest>');
    if (at < 0) return fail(debug, '</manifest>', s);
    // Debug builds only: a site on the developer's own machine is plain http. Release builds keep https only.
    return '${s.substring(0, at)}    <application android:usesCleartextTraffic="true"/>\n${s.substring(at)}';
  });

  final colors = File('android/app/src/main/res/values/colors.xml');
  if (!colors.existsSync()) {
    colors.writeAsStringSync('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ink">#0B0D12</color>\n</resources>\n');
    changed++;
    stdout.writeln('created: ${colors.path}');
  }
  for (final dir in ['drawable', 'drawable-v21']) {
    final path = 'android/app/src/main/res/$dir/launch_background.xml';
    if (File(path).existsSync()) edit(path, (s) => s.replaceAll('@android:color/white', '@color/ink').replaceAll('?android:colorBackground', '@color/ink'));
  }

  const plist = 'ios/Runner/Info.plist';
  edit(plist, (s) {
    final name = RegExp(r'(<key>CFBundleDisplayName</key>\s*<string>)[^<]*');
    if (!name.hasMatch(s)) return fail(plist, 'CFBundleDisplayName', s);
    s = s.replaceFirstMapped(name, (m) => '${m[1]}Nendory');
    if (s.contains('NSAppTransportSecurity')) return s;
    // Lets a simulator open a site on the developer's own machine (plain http on the local network only).
    return s.replaceFirst('<key>CFBundleDisplayName</key>',
        '<key>NSAppTransportSecurity</key>\n\t<dict>\n\t\t<key>NSAllowsLocalNetworking</key>\n\t\t<true/>\n\t</dict>\n\t<key>CFBundleDisplayName</key>');
  });

  edit(plist, (s) {
    if (!s.contains('NSUserTrackingUsageDescription')) {
      // The sentence the system shows with its question about tracking.
      s = s.replaceFirst('<key>CFBundleDisplayName</key>', '<key>NSUserTrackingUsageDescription</key>\n\t<string>This identifier is used to show you ads that fit you better.</string>\n\t<key>CFBundleDisplayName</key>');
    }
    if (s.contains('GADApplicationIdentifier')) return s;
    // The app's id in AdMob, and Google's name in Apple's own way of counting installs that came from an ad.
    return s.replaceFirst('<key>CFBundleDisplayName</key>',
        '<key>GADApplicationIdentifier</key>\n\t<string>$admobIos</string>\n\t<key>SKAdNetworkItems</key>\n\t<array>\n\t\t<dict>\n\t\t\t<key>SKAdNetworkIdentifier</key>\n\t\t\t<string>cstr6suwn9.skadnetwork</string>\n\t\t</dict>\n\t</array>\n\t<key>CFBundleDisplayName</key>');
  });

  // Older Flutter versions make the project for iOS 13, which a newer Xcode refuses to build (its lowest is 15).
  edit('ios/Runner.xcodeproj/project.pbxproj', (s) => s.replaceAllMapped(RegExp(r'IPHONEOS_DEPLOYMENT_TARGET = (\d+)\.(\d+);'), (m) => int.parse(m[1]!) < 15 ? 'IPHONEOS_DEPLOYMENT_TARGET = 15.0;' : m[0]!));
  final pods = File('ios/Podfile');
  if (pods.existsSync()) {
    edit(pods.path, (s) => s.replaceFirstMapped(RegExp(r"^#? *platform :ios, '(\d+)[^']*'", multiLine: true), (m) => int.parse(m[1]!) < 15 ? "platform :ios, '15.0'" : m[0]!));
  }

  const launch = 'ios/Runner/Base.lproj/LaunchScreen.storyboard';
  edit(launch, (s) => s.replaceFirst('<color key="backgroundColor" red="1" green="1" blue="1" alpha="1"', '<color key="backgroundColor" red="0.043" green="0.051" blue="0.071" alpha="1"'));

  // The icons that come with a new project carry the Flutter mark. The real ones are made from tool/icon.png
  // by tool/icons.py and kept in git; only without that picture are they replaced by plain dark squares.
  var icons = 0;
  final roots = File('tool/icon.png').existsSync() ? <String>[] : ['android/app/src/main/res', 'ios/Runner/Assets.xcassets/AppIcon.appiconset'];
  for (final root in roots) {
    final dir = Directory(root);
    if (!dir.existsSync()) continue;
    for (final f in dir.listSync(recursive: true).whereType<File>()) {
      final name = f.uri.pathSegments.last;
      if (!(name == 'ic_launcher.png' || name.startsWith('Icon-App-'))) continue;
      final bytes = f.readAsBytesSync();
      if (bytes.length < 24) continue;
      final data = ByteData.sublistView(bytes);
      final plain = square(data.getUint32(16), data.getUint32(20));
      if (bytes.length == plain.length) continue;
      f.writeAsBytesSync(plain);
      icons++;
    }
  }
  if (icons > 0) {
    changed++;
    stdout.writeln('changed: $icons icons');
  }
  stdout.writeln(exitCode == 0 ? (changed == 0 ? 'platform folders already set' : 'platform folders set') : 'platform folders NOT fully set, see above');
}

/// A PNG of one colour, without transparency (the App Store refuses icons that have any).
Uint8List square(int width, int height) {
  final raw = BytesBuilder();
  final row = Uint8List(1 + width * 3);
  for (var x = 0; x < width; x++) {
    row.setRange(1 + x * 3, 4 + x * 3, ink);
  }
  for (var y = 0; y < height; y++) {
    raw.add(row);
  }
  final head = ByteData(13)
    ..setUint32(0, width)
    ..setUint32(4, height)
    ..setUint8(8, 8)
    ..setUint8(9, 2);
  final out = BytesBuilder()..add([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]);
  void chunk(String type, List<int> body) {
    final typed = [...type.codeUnits, ...body];
    out.add((ByteData(4)..setUint32(0, body.length)).buffer.asUint8List());
    out.add(typed);
    out.add((ByteData(4)..setUint32(0, crc(typed))).buffer.asUint8List());
  }

  chunk('IHDR', head.buffer.asUint8List());
  chunk('IDAT', zlib.encode(raw.toBytes()));
  chunk('IEND', const []);
  return out.toBytes();
}

int crc(List<int> bytes) {
  var c = 0xFFFFFFFF;
  for (final b in bytes) {
    c ^= b;
    for (var k = 0; k < 8; k++) {
      c = (c & 1) != 0 ? 0xEDB88320 ^ (c >> 1) : c >> 1;
    }
  }
  return c ^ 0xFFFFFFFF;
}
