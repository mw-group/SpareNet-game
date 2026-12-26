"""Run with node blender.mjs make.py. Optional flags after -- are bake, measure, review, close."""
import os,sys,subprocess,shutil
folder=os.path.dirname(os.path.abspath(__file__))
os.chdir(folder)
sys.path.insert(0,folder)
for path in ('out','tmp'):os.makedirs(path,exist_ok=True)
from bake import bake,playback,roundtrip
from render import review,feature
from measure import check

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args or 'bake' in args:
    bake()
    roundtrip()
data=playback()
if not args or 'review' in args:
    review(data)
    subprocess.run([shutil.which('python3') or '/opt/homebrew/bin/python3','sheet.py'],check=True)
if 'close' in args:feature(data)
if not args or 'measure' in args:check(data)
