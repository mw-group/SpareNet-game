import 'package:flutter_test/flutter_test.dart';
import 'package:nendory/bridge.dart';

void main() {
  test('screen messages', () {
    final m = ShellMessage.parse('{"type":"screen","full":true,"orientation":"landscape"}') as ScreenMessage;
    expect(m.full, true);
    expect(m.orientation, 'landscape');
    final back = ShellMessage.parse('{"type":"screen","full":false,"orientation":"sideways"}') as ScreenMessage;
    expect(back.full, false);
    expect(back.orientation, null);
  });

  test('requests carry their id', () {
    expect((ShellMessage.parse('{"type":"hello","id":"a1"}') as HelloMessage).id, 'a1');
    final ad = ShellMessage.parse('{"type":"ad_reward","id":"a2"}') as AdMessage;
    expect(ad.reward, true);
    expect(ad.id, 'a2');
    final buy = ShellMessage.parse('{"type":"buy","id":"a3","productId":"coins_100"}') as BuyMessage;
    expect(buy.productId, 'coins_100');
  });

  test('what the shell does not know is ignored', () {
    expect(ShellMessage.parse('not json'), null);
    expect(ShellMessage.parse('[1,2]'), null);
    expect(ShellMessage.parse('{"type":"future_thing"}'), null);
    expect(ShellMessage.parse('{"type":"buy","id":"a"}'), null);
  });

  test('replies are safe to put into a page', () {
    final s = replyScript('a"); alert(1); ("', {'bought': false});
    expect(s.contains(r'a\"); alert(1); (\"'), true);
    expect(replyScript(null, capabilities('ios')).contains('"platform":"ios"'), true);
  });
}
