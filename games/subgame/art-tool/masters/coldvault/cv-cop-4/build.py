"""Offline driver. Every Blender stage goes through the supplied scheduler."""
import os,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for path in ('out','tmp','jobs'):Path(path).mkdir(exist_ok=True)
os.environ['TMPDIR']=str(root/'tmp')
def call(*args):
    print(' '.join(args),flush=True)
    subprocess.run(args,check=True)
def blender(stage):call('node','blender.mjs','make.py',stage)
if __name__=='__main__':
    call('clang++','-std=c++17','-O3','-shared','-fPIC','raster.cpp','-o','tmp/raster.so')
    blender('bake')
    call(sys.executable,'maps.py')
    call(sys.executable,'package.py')
    blender('test')
    blender('spacing')
    blender('action')
    blender('far')
    blender('sheet')
    call(sys.executable,'sheet.py')
    call(sys.executable,'notes.py')
