"""Fetches the recorded instruments the music is played with: single notes from two libraries whose LICENSE is CC0 1.0, only the instruments
that the score uses. Writes them down in instruments.json. Run again it takes only what is missing: python3 instruments.py"""
import concurrent.futures as c, json, os, subprocess, time, urllib.parse as u
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, 'raw', 'music')
WANT = {
  'VSCO-2-CE': ['Strings/Cello Section/', 'Strings/Viola Section/', 'Strings/Violin Section/', 'Strings/Solo Contrabass/SusVib/', 'Strings/Solo Contrabass/Spic/', 'Strings/Solo Contrabass/Pizz/', 'Strings/Solo Contrabass/Trem/', 'Strings/Harp/',
    'Brass/F Horn/sus/', 'Brass/F Horn/stac/', 'Brass/F Horn/mute/', 'Brass/Tenor Trombone/sus/', 'Brass/Tenor Trombone/stac/', 'Brass/Tuba/', 'Woodwinds/Bassoon/sus/',
    'VSCO 1 Percussion/drums/other/ethnic/giant/', 'VSCO 1 Percussion/varWood/', 'VSCO 1 Percussion/varMetal/various/', 'Miscellania Raw/Misc 2/NepaleseBells/'],
  'VCSL': ['Aerophones/Edge-blown Aerophones/Baroque Bass Recorder/Sus', 'Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/Sus', 'Chordophones/Zithers/Dan Tranh/', 'Chordophones/Zithers/Psaltery, Bowed and Plucked/', 'Chordophones/Composite Chordophones/Strumstick/',
    'Idiophones/Struck Idiophones/Anvil/', 'Idiophones/Struck Idiophones/Brake Drum/', 'Idiophones/Struck Idiophones/Gong 1/', 'Idiophones/Struck Idiophones/Suspended Cymbal 1/', 'Idiophones/Struck Idiophones/Slit Drum/', 'Idiophones/Struck Idiophones/Woodblock/',
    'Idiophones/Struck Idiophones/Hand Bells, Nepalese/', 'Idiophones/Struck Idiophones/Vibraphone/Bowed/', 'Membranophones/Struck Membranophones/Bass Drum 1/', 'Membranophones/Struck Membranophones/Bass Drum 2/', 'Membranophones/Struck Membranophones/Frame Drum/',
    'Membranophones/Struck Membranophones/Timpani 1/', 'Membranophones/Struck Membranophones/Legacy Toms/tenor_lower/']}
get = lambda url, *more: subprocess.run(['curl', '-sL', '--fail', '--retry', '3', '-m', '600', *more, url], capture_output=True)


def take(job):
  repo, path, size = job; to = os.path.join(RAW, repo, path); os.makedirs(os.path.dirname(to), exist_ok=True)
  if not os.path.exists(to) or os.path.getsize(to) != size:
    if get(f'https://raw.githubusercontent.com/sgossner/{repo}/master/{u.quote(path)}', '-o', to + '.part').returncode or os.path.getsize(to + '.part') != size: return print('failed', path)
    os.rename(to + '.part', to)
  return dict(file=f'{repo}/{path}', size=size)


if __name__ == '__main__':
  book = []; about = {'VSCO-2-CE': 'Versilian Studios: Sam Gossner, Simon Dalzell, Elan Hickler', 'VCSL': 'Versilian Studios LLC and contributors'}
  for repo, want in WANT.items():
    lic = get(f'https://raw.githubusercontent.com/sgossner/{repo}/master/LICENSE').stdout.decode()
    if 'CC0 1.0 Universal' not in lic[:200]: print('NOT CC0, left out:', repo); continue
    tree = json.loads(get(f'https://api.github.com/repos/sgossner/{repo}/git/trees/master?recursive=1').stdout)['tree']
    jobs = [(repo, x['path'], x['size']) for x in tree if x['path'].lower().endswith('.wav') and any(x['path'].startswith(w) for w in want)]
    with c.ThreadPoolExecutor(8) as e: got = [x for x in e.map(take, jobs) if x]
    book.append(dict(page=f'https://github.com/sgossner/{repo}', license='CC0 1.0', author=about[repo], taken=time.strftime('%Y-%m-%d'), files=len(got), wanted=len(jobs), size=sum(x['size'] for x in got), folders=want, list=sorted(x['file'] for x in got)))
    print(repo, len(got), 'of', len(jobs), sum(x['size'] for x in got) // 1000000, 'MB')
  json.dump(book, open(os.path.join(HERE, 'instruments.json'), 'w'), indent=1)
