"""Fetches the recordings the game's sounds are cut from, and writes down where each came from. Only pages that say CC0 themselves,
nothing behind a login. Run again it takes only what is missing: python3 fetch.py"""
import concurrent.futures as c, html, json, os, re, subprocess, time, urllib.parse as u
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, 'raw'); BOOK = os.path.join(HERE, 'sources.json')
OGA = '''fantasy-weapons-and-apparel-sfx-library fantasy-sound-effects-tinysized-sfx different-steps-on-wood-stone-leaves-gravel-and-mud fantozzis-footsteps-grasssand-stone
42-snow-and-gravel-footsteps 20-sword-sound-effects-attacks-and-clashes swishes-sound-pack
swish-bamboo-stick-weapon-swhoshes 37-hitspunches 40-wet-towel-clubpoundhitattack-sounds 12-wet-towel-hittingfallingpunching-floor-sounds 10-impactshield-blocks
35-wooden-crackshitsdestructions 75-cc0-breaking-falling-hit-sfx metal-footsteps-on-concrete wood-and-metal-sound-effects-volume-2 ripping-into-meat 8-wet-squish-slurp-impacts thwack-sounds tree-chop-fall-thud
various-paper-sound-effects 20-rustles-dry-leaves water-splash-and-sand-footsteps 33-metal-clang-sounds-cast-iron-pans chain-winch-sounds'''.split()
IA = {'Red_Library_Footsteps_1': 'R10-07 R10-09 R10-18 R10-21 R10-24 R10-25 R10-14', 'Red_Library_Footsteps_2': 'R10-38 R10-39 R10-49 R10-50 R10-53 R10-54 R10-31 R10-46 R10-44 R10-56 R10-41 R10-43', 'Red_Library_Footsteps_3': 'R11-05 R11-11 R11-14 R11-22 R11-26 R11-34 R11-01 R11-02',
  'Red_Library_Footsteps_4': 'R17-22 R17-25 R19-07 R19-19 R25-21 R24-02 R30-17 R11-41 R17-11 R22-31', 'Red_Library_Weapons_Swords': 'R19-45 R26-27 R26-28 R26-29 R26-30 R26-31 R26-32 R26-33 R27-01 R27-02 R27-03 R27-07 R28-04',
  'Red_Library_Fights': 'R09-56 R09-75 R09-76 R09-79 R09-81 R09-82 R15-14 R15-18 R15-19 R15-20 R17-40 R17-49 R19-01 R19-03 R19-04 R19-06 R24-08', 'Red_Library_Impacts': 'R27-18 R28-55 R28-56 R29-27',
  'SSE_Library_FOOTSTEPS': 'FEETHmn', 'SSE_Library_FIGHT': 'FGHTBf', 'SSE_Library_WEAPONS': 'WHIP WEAPSwrd_Hitting', 'SSE_Library_ROCKS': 'ROCKCrsh', 'SSE_Library_DIRT_SAND': 'DIRT',
  'Red_Library_Foley_Props_1': 'R04-33 R10-52 R17-15 R17-17 R17-26', 'Red_Library_Foley_Props_2': 'R17-42 R17-48 R18-06 R18-13 R18-38 R18-58 R19-10 R21-42', 'Red_Library_Foley_Props_3': 'R15-08 R22-38 R22-42 R26-07 R26-10',
  'Red_Library_Foley_Props_4': 'R20-12 R22-35 R26-19 R26-22 R27-08', 'Red_Library_Foley_Props_5': 'R27-14 R27-41 R27-43 R29-08 R29-30', 'Red_Library_Metal': 'R04-50 R08-55 R09-22 R15-07 R16-30 R16-33 R16-35 R16-43 R19-46 R26-14 R27-37',
  'Red_Library_Nature_Wind': 'R03-03 R22-11 R22-15 R27-28 R22-14 R22-20 R27-27', 'SSE_Library_WIND': 'WIND_Steady WIND_Cold WIND_Jim WIND_Whistling WIND_Gusty', 'Red_Library_Fire': 'R09-61 R09-65 R09-67 R09-68', 'Red_Library_Ambience_1': 'R05-18 R09-21', 'Red_Library_Ambience_2': 'R10-03 R17-12 R21-47',
  'Red_Library_Carts': 'R17-36 R20-26', 'Red_Library_Bells_Horns_Whistles': 'R04-35 R04-36 R04-42 R04-62 R12-46 R30-18', 'Red_Library_Doors': 'R09-23 R26-04 R27-47 R30-22 R09-10 R09-20', 'SSE_Library_CLOCKS': 'CLOCK', 'SSE_Library_DOORS': 'DOORSlid_ DOORWood_Light', 'Red_Library_Crowds_Indoor_1': 'R05-14 R08-41', 'Red_Library_Crowds_Indoor_2': 'R08-17 R07-45', 'Red_Library_Crowds_Mixed': 'R05-10 R05-11 R08-40', 'Red_Library_Crowds_Men': 'R16-17 R08-58', 'SSE_Library_WATER': 'WATRFlow_Slow', 'SSE_Library_CERAMICS': 'CERM', 'SSE_Library_WOOD': 'WOODImpt_Gallows WOODImpt_Wooden WOODHandl',
  'Red_Library_Creaks': 'R04-51 R17-09 R27-16 R28-03 R29-31', 'Red_Library_Tools': 'R08-57 R17-56 R26-21', 'SSE_Library_CHAINS': 'CHAINMvmt_Hitting CHAINMvmt_Rattling'}
def curl(url, out=None):
  # A cut-off file goes on where it stopped; what never came whole keeps its .part name and is not used.
  p = subprocess.run(['curl', '-sL', '--fail', '-m', '3600' if out else '60', '-A', 'Mozilla/5.0', *(['-C', '-', '-o', out] if out else []), url], capture_output=True); return p.returncode == 0 if out else p.stdout.decode('utf8', 'ignore')
def oga(n):
  page = 'https://opengameart.org/content/' + n; s = curl(page); lic = re.findall(r"<div class='license-name'>(.*?)</div>", s)
  if lic != ['CC0']: return print('NOT CC0 ALONE, left out:', n, lic) or []
  who = html.unescape((re.search(r"class='username'><a[^>]*>(.*?)</a>|href=\"/users/[^\"]*\"[^>]*>(.*?)</a>", s) or ['', '', ''])[0]); who = re.sub('<[^>]+>', '', who.split('>', 1)[-1] if who.startswith('class') or who.startswith('href') else who)
  day = (re.search(r'\w+day, \w+ \d+, \d{4}', s) or [''])[0]; box = s[s.find('field-name-field-art-files'):]
  return [(x, dict(page=page, author=who, license='CC0 1.0', posted=day), os.path.join(n, u.unquote(x.split('/')[-1]))) for x in sorted(set(re.findall(r'href="(https://opengameart.org/sites/default/files/[^"]+\.(?:zip|7z|wav|flac|ogg|mp3))"', box)))]
def ia(n):
  d = json.loads(curl('https://archive.org/metadata/' + n)); m = d['metadata']
  if 'publicdomain/zero/1.0' not in str(m.get('licenseurl')): return print('NOT CC0, left out:', n) or []
  return [(f'https://archive.org/download/{n}/' + u.quote(f['name']), dict(page='https://archive.org/details/' + n, author='USC Cinema / Sunset Editorial collection', license='CC0 1.0', posted=str(m.get('publicdate'))[:10]), os.path.join(n, os.path.basename(f['name']))) for f in d['files'] if f['name'].endswith('.wav') and any(k in f['name'] for k in IA[n].split())]
def take(job):
  url, about, to = job; p = os.path.join(RAW, to); os.makedirs(os.path.dirname(p), exist_ok=True)
  if not os.path.exists(p): curl(url, p + '.part') and os.rename(p + '.part', p)
  if not os.path.exists(p): return print('failed', url)
  if p.endswith(('.zip', '.7z')) and not os.path.exists(p + '.d'): os.makedirs(p + '.d'); subprocess.run(['/usr/bin/bsdtar', '-xf', p, '-C', p + '.d'])
  return dict(file=to, url=url, **about, taken=time.strftime('%Y-%m-%d'), size=os.path.getsize(p))
if __name__ == '__main__':
  old = {x['file']: x for x in json.load(open(BOOK))} if os.path.exists(BOOK) else {}
  with c.ThreadPoolExecutor(6) as e:
    jobs = [j for f in [e.submit(oga, n) for n in OGA] + [e.submit(ia, n) for n in IA] for j in f.result()]
    for x in e.map(take, jobs):
      if x: old.setdefault(x['file'], x)
  json.dump([old[k] for k in sorted(old)], open(BOOK, 'w'), indent=1, ensure_ascii=False); print(len(old), 'files,', sum(x['size'] for x in old.values()) // 1000000, 'MB')
