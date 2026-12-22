#!/bin/sh
# Runs the app on a simulator, an emulator or a connected phone. A device must already be running:
# Flutter picks it, and asks which one when there are several.
#   ./run.sh                 opens https://nendory.com
#   ./run.sh local-ios       iOS simulator, opens the site running on this Mac (cd ../web && npm run dev)
#   ./run.sh local-android   Android emulator, the same
#   ./run.sh check           only the checks, nothing is started
# Anything after the first word goes to `flutter run`, for example: ./run.sh local-android -d emulator-5554
set -e
cd "$(dirname "$0")"

if ! command -v flutter >/dev/null 2>&1; then
  echo "没有找到 flutter 命令。请先安装 Flutter，或者把它的 bin 目录加进 PATH。"
  exit 1
fi

mode="${1:-}"
case "$mode" in
  ""|-*) mode="" ;;
  local-ios|local-android|check) shift ;;
  *) echo "不认识的参数：$mode。可用：local-ios、local-android、check，或者不带参数。"; exit 1 ;;
esac

# The ios/ and android/ folders are made by the Flutter on this machine, so they fit its version.
if [ ! -d ios ] || [ ! -d android ]; then
  flutter create --org group.metaware --project-name nendory --platforms ios,android .
  rm -f test/widget_test.dart
fi
flutter pub get
dart run tool/platform.dart

case "$mode" in
  check) flutter analyze && flutter test ;;
  # An iOS simulator shares the Mac's own 127.0.0.1; an Android emulator reaches the Mac at 10.0.2.2.
  local-ios) exec flutter run --dart-define=SITE=http://127.0.0.1:37820 "$@" ;;
  local-android) exec flutter run --dart-define=SITE=http://10.0.2.2:37820 "$@" ;;
  *) exec flutter run "$@" ;;
esac
