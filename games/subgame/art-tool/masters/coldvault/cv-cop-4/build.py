"""Offline driver. Every Blender stage goes through the supplied scheduler."""
import os,sys,subprocess,shutil
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for path in ('out','tmp','tmp/approved','jobs'):Path(path).mkdir(exist_ok=True)
os.environ['TMPDIR']=str(root/'tmp')
def call(*args):
    print(' '.join(args),flush=True)
    subprocess.run(args,check=True)
def blender(stage):call('node','blender.mjs','make.py',stage)
def baseline():
    # The original distance mesh used a global decimation pass. Recreate it before
    # replacing the head so that even the reduction of the clothing stays identical.
    blender('base')
    call(sys.executable,'maps.py','0')
    for name in ['low.npz','far.npz','pages.json']:
        shutil.copyfile('tmp/'+name,'tmp/approved/'+name)
def revised():
    blender('bake')
    blender('inspecthead')
    call(sys.executable,'maps.py','1')
    call(sys.executable,'package.py')
    call(sys.executable,'unchanged.py')
    call(sys.executable,'verify.py')
def proof():
    for stage in ('test','neckcheck','spacing','action','far','look','sheet'):
        blender(stage)
    call(sys.executable,'sheet.py')
    call(sys.executable,'proof.py')
    call(sys.executable,'notes.py')
if __name__=='__main__':
    call('clang++','-std=c++17','-O3','-shared','-fPIC','raster.cpp','-o','tmp/raster.so')
    baseline()
    revised()
    proof()
