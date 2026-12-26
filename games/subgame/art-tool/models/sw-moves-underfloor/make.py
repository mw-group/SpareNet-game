import os,sys,struct,json
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base);sys.path[:0]=[base,os.path.join(base,'refs')]
sys.dont_write_bytecode=True
from score import *
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix,Quaternion
from collections import defaultdict
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0
scene.view_settings.view_transform='Standard'
m=build().finalize();b=planks()
def tree(p,m):return BVHTree.FromPolygons(p.tolist(),m.F.tolist(),all_triangles=True)
def collisions(P,Q):
    a=tree(P,m);d=tree(Q,b)
    def reg(m,i):return Counter(m.reg[j] for j in m.F[i]).most_common(1)[0][0]
    body={(reg(m,i),reg(m,j)) for i,j in a.overlap(a) if i<j and not set(m.F[i]).intersection(m.F[j])}
    boards={(reg(m,i),reg(b,j)) for i,j in a.overlap(d)}
    planks={(reg(b,i),reg(b,j)) for i,j in d.overlap(d) if i<j and reg(b,i)!=reg(b,j)}
    return body|boards|planks
def trial():
    for name,method in moves.items():
        issues=defaultdict(list)
        prev={}
        for t in keys(name):
            f=method(t);P=f.positions(m);Q=f.positions(b)
            for pair in collisions(P,Q):issues[pair].append(t)
            for n,(p,A) in f.d.items():
                if n in prev:
                    angle=180/np.pi*np.arccos(np.clip((np.trace(A@prev[n].T)-1)/2,-1,1))
                    if angle>60:issues[('jump',n)].append((t,round(float(angle))))
                prev[n]=A
            if name in ('open','rise','killed'):
                r=P[(P[:,1]<-.65)|(abs(P[:,0])>.86)]
                if len(r) and r[:,2].min()<-.015:issues['floor'].append((t,round(r[:,2].min()*1000)))
        print(name)
        for q,times in sorted(issues.items(),key=lambda i:str(i[0])):print(' ',q,times)
from bake import publish
import audit,camera
import subprocess,shutil
def finish():
    env=os.environ.copy()
    for name in ('PYTHONPATH','PYTHONHOME'):env.pop(name,None)
    py=shutil.which('python3') or '/opt/homebrew/bin/python3'
    subprocess.run([py,'-B','finish.py'],env=env,check=True)
def main():
    options=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
    if not options:options={'bake','check','film','letter'}
    if 'trial' in options:trial()
    if 'bake' in options:publish()
    if 'check' in options:
        stats=audit.run(m,b,collisions)
        assert stats['hits']==0, 'Collision in exported file'
    if 'film' in options:camera.render(m,b,camera.material(),camera.surface)
    if 'letter' in options:finish()
main()
