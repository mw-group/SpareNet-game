"""Rebuild with node blender.mjs make.py. Optional stages are paint, pack, render, check, audit and sheet."""
import os,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
os.chdir(root)
import bpy
from form import build
from core import stand
from fitcheck import rest,audit,carry
from tailor import native,pack,render
from quality import integrity,mixtures,summary
args=sys.argv[sys.argv.index('--')+1:]
Path('out').mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
def stage(s):return not args or s in args
def run(task,*options):subprocess.run(['python3','-B',task+'.py',*options],check=True)
M=build()
bpy.ops.wm.read_factory_settings(use_empty=True)
if stage('paint') or not Path('tmp/ink.jpg').exists():run('pigment')
if stage('pack') or not Path('out/sw-plate.glb').exists():
    for m in M:native(m)
    pack(M)
counts,coverage=integrity(M)
if stage('check'):
    rest(M,None,True)
    rest(M,stand(-2),True)
    assert not any(hits for _,_,hits in mixtures(M))
if stage('audit'):
    stats=audit(M,True)
    contacts=carry(M)
    from fitcheck import extended
    summary(counts,coverage,stats,contacts,extended(M))
if stage('render'):render(M)
if stage('sheet'):run('show','4')
