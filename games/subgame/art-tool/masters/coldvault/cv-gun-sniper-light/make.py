"""Rebuild with node blender.mjs make.py -- all. Stages: model, bake, export, render, sheet."""
import bpy, mathutils, os, sys, json, struct, math, subprocess, time
import numpy as np
from math import *
from mathutils import Vector, Matrix, Quaternion
from collections import defaultdict
sys.path.insert(0,os.getcwd())
args=[x for x in sys.argv[sys.argv.index('--')+1:] if x!='--'] if '--' in sys.argv else []
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
def run(stage):
 return not args or 'all' in args or stage in args
def do(script):
 exec(compile(open(script+'.py').read(),script+'.py','exec'),globals())
def host(*cmd):
 subprocess.run(['/opt/homebrew/bin/python3',*cmd],check=True)
if run('model'):do('model')
if run('bake'):
 subprocess.run(['clang','-O3','-ffast-math','ray.c','-o','tmp/ray'],check=True,env=dict(os.environ,TMPDIR=os.path.abspath('tmp')))
 subprocess.run(['tmp/ray'],check=True)
 host('surface.py')
if run('export'):
 do('rig')
 host('notes.py')
if run('render') or run('proof'):do('studio')
if run('sheet'):
 host('sheet.py')
 host('notes.py')
if run('verify'):host('verify.py')
