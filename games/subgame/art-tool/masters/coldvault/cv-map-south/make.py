"""Blender 5.1: node blender.mjs make.py -- [high | final | quick | review | inspect]
No options rebuilds everything. 'high' builds the high reliefs and transfers;
'final' reuses those transfers. 'review' also reuses the last vertex bake.
'inspect' imports the delivered master and renders three PBR close-ups."""
import sys,os
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
os.makedirs('tmp/hd',exist_ok=True)
if 'inspect' in args:
 import inspect_master

elif 'high' in args or not os.path.isfile('tmp/hd/service_orm.jpg') or not set(args)&{'quick','final','review','dock'}:
 import relief
 relief.foundry()
if 'high' not in args and 'inspect' not in args:
 exec(compile(open('lighting.py').read(),'lighting.py','exec'))
