"""node blender.mjs make.py [round]"""
import os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode=True
sys.path.insert(0,os.getcwd())
from bake import *
import review
if __name__=='__main__':
    r=sys.argv[-1] if sys.argv[-1].isnumeric() else '4'
    os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
    write()
    poses=read()
    review.review(poses,r,5 if int(r)<3 else 12)
