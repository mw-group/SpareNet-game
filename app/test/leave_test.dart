import 'package:flutter_test/flutter_test.dart';
import 'package:nendory/screens/play.dart';

void main() {
  test('a game says whether the player may leave', () {
    expect(leaveSaid('{"mw":"leave","data":{"ok":true,"scene":"title"}}'), true);
    expect(leaveSaid('{"mw":"leave","data":{"ok":false,"scene":"play"}}'), false);
  });
  test('other messages and broken text say nothing', () {
    expect(leaveSaid('{"mw":"score","data":{"ok":true}}'), null);
    expect(leaveSaid('{"mw":"leave","data":{"ok":"yes"}}'), null);
    expect(leaveSaid('{"mw":"leave"}'), null);
    expect(leaveSaid('not json'), null);
    expect(leaveSaid('[1,2]'), null);
  });
}
