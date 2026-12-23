"""Rebuild all deliverables with node blender.mjs make.py
For fast iterations use node blender.mjs make.py kite horn proof
Use bake to refresh the atlas. Supply sheet to re-import and render the set.
"""
from pathlib import Path
import os,sys
import bpy,numpy as np
from mathutils import Vector,Matrix
from math import *
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))

import atlas
args=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--']
if not args or 'bake' in args or not Path('atlas.jpg').exists(): atlas.bake()
from pillar import *
from parcels import *
from village import *
from wagon import *
from practice import *
from flight import *
import publish
models={}
names=['letterbox','letterbox-far','chest','chest-open','crate','cart','well','bell','bell-cup','dummy','kite','horn']
selected=[n for n in names if n in args]
if len(args)==0 or 'all' in args or 'sheet' in args:selected=names
for name in selected:
 m=Form();extra=globals()[name.replace('-','_')](m)
 meshes=[m.mesh('hard')]
 if extra:meshes.append(extra.mesh('hard-light'))
 print(name, sum(len(me.loop_triangles) for me in meshes),'triangles')
 publish.export(name,meshes);models[name]=meshes
 if "probe" in args:
  from probe import probe,closefaces
  probe(name,meshes[0]);closefaces(name,meshes[0])
 if "hide" in args:
  from probe import hidden
  hidden(name,meshes[0])
if 'distance' in args:publish.render(models,'distance',distant=True)
if 'proof' in args:publish.render(models)
if 'sheet' in args or not args:
 import folio
 publish.render(folio.reopen(names),'out/sheet',True)
if selected==names:
 import report
 report.write()
