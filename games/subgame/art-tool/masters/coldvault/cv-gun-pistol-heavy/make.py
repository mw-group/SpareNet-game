import sys,os,subprocess,time
import bpy,bmesh,math,mathutils as mu,numpy as np
from math import sin,cos,pi,radians
sys.path.insert(0,os.getcwd())
arg=[v for v in sys.argv[sys.argv.index('--')+1:] if v!='--'] if '--' in sys.argv else []
def py(*cmd): subprocess.run(['/opt/homebrew/bin/python3',*cmd],check=True)
def reset():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.context.preferences.filepaths.file_preview_type='NONE'
def code(name):
 exec(compile(open(name+'.py').read(),name+'.py','exec'),globals())
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
if 'compile' in arg: reset();py('cleanbuild.py')
if 'part' in arg or 'build' in arg or not arg:
 reset()
 code('casting')
 code('intersect')
 code('unwrap')
if 'build' in arg or 'bake' in arg or not arg:
 py('finish.py','bake')
if not arg or any(x in arg for x in ('build','bake','rig')):
 py('deliver.py')
 py('verify.py')
 py('framing.py')
if 'proof' in arg or 'sheet' in arg or not arg:
 code('studio')
if 'sweep' in arg or not arg:code('sweep')
if 'readback' in arg:code('importer')
