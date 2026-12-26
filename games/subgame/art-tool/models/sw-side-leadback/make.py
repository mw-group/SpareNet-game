"""Rebuild the two clips, validate their decoded surfaces and print the proof.
    node blender.mjs make.py
    node blender.mjs make.py test       # raw IK and intersection diagnostics
    node blender.mjs make.py proof tag  # control-rig contact sheets only
    node blender.mjs make.py sheet      # reprint the published skin
"""
import os
import sys

base=os.path.dirname(os.path.realpath(__file__))
os.chdir(base)
sys.path[:0]=[base,os.path.join(base,'refs')]
sys.dont_write_bytecode=True
for folder in ('tmp','out'):
    os.makedirs(folder,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []

from carrier import SkinFile,Player,bake,OUTPUT
from sidestep import CLIPS,T
import preview
import diagnose

skin=SkinFile()
if 'inspect' in args:
    preview.inspect(skin)
elif 'test' in args:
    diagnose.probe(skin,.25 if 'dense' in args else 1)
elif 'proof' in args:
    preview.rushes(skin,args[-1])
elif 'sheet' in args:
    preview.sheet(SkinFile(OUTPUT))
else:
    bake(skin)
    target=SkinFile(OUTPUT)
    stats=diagnose.check(skin,target)
    diagnose.reimport(target,OUTPUT)
    diagnose.notes(stats)
    if 'bake' not in args:
        clips={name:Player(target,name) for name in CLIPS}
        views={name:[c.eval(i*T/12)[0] for i in range(12)] for name,c in clips.items()}
        preview.rushes(target,'final',views)
        preview.sheet(target)
