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
  test('a game hands over its statistics', () {
    final notes = trackSaid('{"mw":"track","data":{"game":"dev","session":"abcdefgh12345678","via":"shell","events":[{"n":"open","t":1,"s":""}]}}');
    expect(notes?['session'], 'abcdefgh12345678');
    expect((notes?['events'] as List).length, 1);
    expect(trackSaid('{"mw":"leave","data":{"ok":true}}'), null);
    expect(trackSaid('{"mw":"track","data":{"events":"none"}}'), null);
    expect(trackSaid('nothing'), null);
  });
  test('a game asks for a shake of the phone', () {
    expect(vibrateSaid('{"mw":"vibrate","data":{"strength":"heavy"}}'), 'heavy');
    expect(vibrateSaid('{"mw":"vibrate","data":{"strength":"medium"}}'), 'medium');
    expect(vibrateSaid('{"mw":"vibrate","data":{"strength":"huge"}}'), 'light');
    expect(vibrateSaid('{"mw":"vibrate"}'), 'light');
    expect(vibrateSaid('{"mw":"leave","data":{"ok":true}}'), null);
    expect(vibrateSaid('not json'), null);
  });
}
