from pathlib import Path
import os,sys,subprocess,shutil
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
from diagnostics import inspect,proximity
from core import Model
from votive import cluster,chalice,great
from joinery import pew,stone
from foundry import bell
from chapel import altar,tomb
models={'altar':altar,'tomb':tomb,'bell':bell,'pew':pew,'stone':stone,'candles':cluster,'great':great,'candle':chalice}
args=sys.argv[sys.argv.index('--')+1:]
python=shutil.which('python3')
def run(*args):subprocess.run([python,*args],check=True)
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
run('surfaces.py')
for name,fn in models.items():
 if args and name not in args:continue
 m=Model(name);fn(m)
 inspect(m)
 m.build()
 proximity(m)
if not args or "sheet" in args or "check" in args:
 from studio import render_pair,distances
 for name in models:
  render_pair(name)
  if "check" in args:distances()
 run('sheet.py')
 if 'check' in args:run('-c','import review; review.distance_sheet()')
 if not args:run('validation.py')
