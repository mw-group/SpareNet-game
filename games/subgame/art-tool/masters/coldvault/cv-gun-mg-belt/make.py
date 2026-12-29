"""Run with node blender.mjs make.py -- [geometry|export|render|all]"""
import bpy, bmesh, os, sys, math, numpy as np, json, struct, collections
from mathutils import Vector,Matrix,Quaternion
from math import sin,cos,pi,radians,sqrt,atan2
sys.path.insert(0,os.getcwd())
os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
mode=sys.argv[-1] if sys.argv[-1] not in ('make.py','--') else 'all'
def clean():
 bpy.ops.wm.read_factory_settings(use_empty=True)
def link(me,name):
 obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj)
 return obj
def run(file):exec(compile(open(file).read(),file,'exec'),globals())
if mode in ('geometry','all','test'):
 clean()
 run('form.py')
 run('unwrap.py')
if mode in ('all','bake'):
 run('surface.py')
if mode in ('export','all','world'):
 run('motion.py')
 run('pack.py')
if mode in ('render','all','preview','pose','inspect','player','products','lights','world'):
 run('studio.py')
if mode in ('render','all','sheet','world'):
 import subprocess,shutil
 subprocess.run(['/opt/homebrew/bin/python3','sheet.py'],check=True)
 shutil.copyfile('notes-source.md','out/notes.md')
