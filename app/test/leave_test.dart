import 'package:flutter_test/flutter_test.dart';
import 'package:nendory/ads.dart';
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
  test('a game asks for an ad', () {
    expect(adSaid('{"mw":"ad","data":{"kind":"break","id":3}}'), (kind: 'break', id: 3));
    expect(adSaid('{"mw":"ad","data":{"kind":"reward","id":4}}'), (kind: 'reward', id: 4));
    expect(adSaid('{"mw":"ad","data":{"kind":"ask","id":0}}'), (kind: 'ask', id: 0));
    expect(adSaid('{"mw":"ad","data":{"kind":"banner","id":1}}'), null);
    expect(adSaid('{"mw":"ad","data":{"kind":"break","id":"1"}}'), null);
    expect(adSaid('{"mw":"ad","data":{"kind":"break","id":-1}}'), null);
    expect(adSaid('{"mw":"leave","data":{"ok":true}}'), null);
    expect(adSaid('not json'), null);
  });
  test('the game is answered in a line of script', () {
    expect(adAnswer(3, 'show'), 'window.__mwAd&&window.__mwAd(3,"show",false)');
    expect(adAnswer(4, 'done', ok: true), 'window.__mwAd&&window.__mwAd(4,"done",true)');
    expect(adAnswer(0, 'ready', ok: true), 'window.__mwAd&&window.__mwAd(0,"ready",true)');
  });
  test('a game says where it wants a strip of advertising', () {
    expect(bannerSaid('{"mw":"ad","data":{"kind":"banner","id":0,"where":"bottom"}}'), 'bottom');
    expect(bannerSaid('{"mw":"ad","data":{"kind":"banner","id":0,"where":"top"}}'), 'top');
    expect(bannerSaid('{"mw":"ad","data":{"kind":"banner","id":0,"where":"none"}}'), 'none');
    expect(bannerSaid('{"mw":"ad","data":{"kind":"banner","id":0,"where":"left"}}'), null);
    expect(bannerSaid('{"mw":"ad","data":{"kind":"banner","id":0}}'), null);
    expect(bannerSaid('{"mw":"ad","data":{"kind":"break","id":3}}'), null);
    expect(bannerSaid('not json'), null);
  });
  test('each store has its own place for the strip, and a test build never uses a real one', () {
    final places = {for (final ios in [true, false]) for (final test in [true, false]) AdUnits.pick(ios: ios, test: test).bannerUnit};
    expect(places.length, 4);
    expect(AdUnits.pick(ios: true, test: true).bannerUnit, startsWith('ca-app-pub-3940256099942544/'));
    expect(AdUnits.pick(ios: false, test: true).bannerUnit, startsWith('ca-app-pub-3940256099942544/'));
    expect(AdUnits.pick(ios: true, test: false).bannerUnit, startsWith('ca-app-pub-5484814111303663/'));
    expect(AdUnits.pick(ios: false, test: false).bannerUnit, startsWith('ca-app-pub-5484814111303663/'));
  });
  test('what a build shows: test ads while developing, real ones when released, none when switched off', () {
    expect(adsMode(said: '', debug: true), 'test');
    expect(adsMode(said: '', debug: false), 'live');
    expect(adsMode(said: 'off', debug: false), 'off');
    expect(adsMode(said: 'test', debug: false), 'test');
    expect(adsMode(said: 'nonsense', debug: false), 'live');
    expect(AdUnits.pick(ios: true, test: true).breakUnit.startsWith('ca-app-pub-3940256099942544/'), true);
    expect(AdUnits.pick(ios: false, test: false).rewardUnit, 'ca-app-pub-5484814111303663/3986079403');
    expect(AdUnits.pick(ios: true, test: false).breakUnit, 'ca-app-pub-5484814111303663/8803291810');
  });
  test('without advertising a game goes on at once and earns nothing', () async {
    const ads = NoAds();
    await ads.showBreak();
    expect(await ads.showReward(), false);
    expect(ads.rewardReady.value, false);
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
