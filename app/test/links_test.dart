import 'package:flutter_test/flutter_test.dart';
import 'package:nendory/links.dart';

void main() {
  final links = Links(site: 'https://nendory.com', play: 'https://play.example.dev');

  test('the site and the games stay inside', () {
    expect(links.target('https://nendory.com/game/meteor'), LinkTarget.inside);
    expect(links.target('https://NENDORY.com/'), LinkTarget.inside);
    expect(links.target('https://play.example.dev/meteor/index.html'), LinkTarget.inside);
  });

  test('sign-in pages stay inside', () {
    expect(links.target('https://abc.supabase.co/auth/v1/authorize?provider=google'), LinkTarget.inside);
    expect(links.target('https://accounts.google.com/o/oauth2/auth'), LinkTarget.inside);
    expect(links.target('https://access.line.me/oauth2/v2.1/authorize'), LinkTarget.inside);
  });

  test('other sites, mail and phone go to the phone', () {
    expect(links.target('https://example.com/'), LinkTarget.outside);
    expect(links.target('https://nendory.com.evil.example/'), LinkTarget.outside);
    expect(links.target('https://notsupabase.co/'), LinkTarget.outside);
    expect(links.target('mailto:someone@example.com'), LinkTarget.outside);
    expect(links.target('tel:0123456789'), LinkTarget.outside);
  });

  test('frames of a page may load anything on the web', () {
    expect(links.target('https://ads.example.net/frame', mainFrame: false), LinkTarget.inside);
    expect(links.target('about:blank', mainFrame: false), LinkTarget.inside);
  });

  test('other kinds of address are not opened', () {
    expect(links.target('javascript:alert(1)'), LinkTarget.blocked);
    expect(links.target('file:///etc/passwd'), LinkTarget.blocked);
    expect(links.target('intent://scan/#Intent;scheme=zxing;end'), LinkTarget.blocked);
    expect(links.target('data:text/html,<b>x</b>'), LinkTarget.blocked);
    expect(links.target('http://[bad'), LinkTarget.blocked);
  });

  test('a local site can be used for development', () {
    final local = Links(site: 'http://127.0.0.1:37820');
    expect(local.target('http://127.0.0.1:37820/play/meteor/'), LinkTarget.inside);
    expect(local.target('https://nendory.com/'), LinkTarget.outside);
  });
}
