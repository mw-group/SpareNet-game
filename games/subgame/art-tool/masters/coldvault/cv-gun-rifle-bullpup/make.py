"""Build with node blender.mjs make.py. Optional stages after -- are geo, maps, world, export, render sheet, audit, verify, layout."""
import os,sys,bpy,subprocess,shutil
sys.path.insert(0,os.getcwd())
from geometry import build
from exportmesh import dump,clay
args=set(sys.argv[sys.argv.index('--')+1:])-{'--'}
all_stages=not args
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
os.environ['TMPDIR']=os.path.abspath('tmp')
os.environ['PYTHONDONTWRITEBYTECODE']='1'
def run(*cmd):
 print('Running',*cmd,flush=True)
 subprocess.run(cmd,check=True)
def py(script):run(shutil.which('python3'),script+'.py')
def cpp(code):
 out='tmp/'+code+'_run'
 run('clang++','-O3','-std=c++17',code+'.cpp','-o',out)
 run(out)
if all_stages or args.intersection({'clay','geo','high'}):
 dump(build(True),'high')
 P=build(False);dump(P,'low')
 if 'clay' in args:clay(P)
 py('atlas')
if all_stages or 'world' in args:
 from reduce import reduce
 reduce();py('fixuv')
if all_stages or 'audit' in args:import audit
if all_stages or 'maps' in args:
 py('bakeprep');cpp('bake')
if all_stages or args.intersection({'maps','paint'}):
 cpp('paint');py('maps')
if all_stages or 'export' in args:py('package')
if all_stages or 'verify' in args:py('verify')
if all_stages or 'render' in args:
 if all_stages:sys.argv.append('sheet')
 import render
if all_stages or 'layout' in args:
 py('sheet');py('notes')

if all_stages or 'import-check' in args:import check_import
