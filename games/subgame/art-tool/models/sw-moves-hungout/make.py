"""Run with node blender.mjs make.py. Uses only the reference and sibling scripts.
After the bake, use python3 -B sheet.py to lay out the unlit sheet and check the file.
Optional argument -- test [motion ...] runs a deformation check without exporting.
"""
import sys,os
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Matrix,Vector,Quaternion
from motions import *
from player import File,source,output,C
import json,struct
from collections import Counter,defaultdict
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[s for s in args if s!="--"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=120
pl=File()
def frames(n):
    extras={'drop':[16.5,28.5,31.5],'slap':[9.6,16.2,19.5,23.4],'killed':[31.5],'drop-hold':[16.5]}
    t=list(np.arange(0,lengths[n],1.))+[lengths[n]]+extras.get(n,[])
    if n in ('drop','slap','hurt','killed','open','rise'):
        a,b={'drop':(24,30),'slap':(16,25),'hurt':(0,13.5),'killed':(15,45),'open':(2,20),'rise':(4,20)}[n]
        t+=list(np.arange(a,b,.25))
    return np.array(sorted(set(t)),float)
def collisions(pl):
    F=pl.faces.tolist();shared=[set(f) for f in F]
    labels=[pl.joints[i] for i in pl.W[pl.weld][pl.faces].sum(1).argmax(1)]
    def pairs(V):
        tree=BVHTree.FromPolygons(V[pl.weld].tolist(),F,all_triangles=True)
        return [(i,j) for i,j in tree.overlap(tree) if i<j and shared[i].isdisjoint(shared[j])]
    def count(Vs,times):
        by=defaultdict(list);total=0
        for v,t in zip(Vs,times):
            bad=pairs(v)
            total+=len(bad)
            for i,j in bad:by[tuple(sorted([labels[i],labels[j]]))].append((t,i,j))
        print('intersections',total)
        for k,values in by.items():
            times=sorted(set(v[0] for v in values))
            print('  ', '/'.join(k),len(values),'f',*['%g'%v for v in times][:17],'- %g'%times[-1],values[0][1:])
        return total
    return count
def inspect(pl,n,times,V):
    low=V[:,:,2].min(1)
    d=np.linalg.norm(np.diff(V,axis=0),axis=2)*30/np.diff(times)[:,None]
    i,j=np.unravel_index(np.argmax(d),d.shape)
    print(n, len(V),'floor %.4f @%.2f'%(min(low),times[low.argmin()]),'max %.2f @%.2f'%(d[i,j],(times[i]+times[i+1])*.5),pl.joints[pl.W[j].argmax()])
    if n in ('open','die','killed','rise'):
        print('ground',np.round(low[::4],3))
    if n in ('slap','drop'):
        for n1 in ['handR','handL','belly','thigh','footR']:
            group=np.where(pl.W[:,pl.joints.index(n1)]>.75)[0]
            if len(group):
                q=d[:,group].max(1);ii=np.argmax(q)
                print(n1,'%5.2f'%q.max(),'f%.2f'%np.mean(times[ii:ii+2]),'pos',np.round(V[ii+1,group].mean(0),3))
    return collide(V,times)
collide=collisions(pl)
if args and args[0]=='test':
    for name in args[1:] or lengths:
        times=frames(name);poses=[action(name,t) for t in times]
        inspect(pl,name,times,pl.solved(poses))
        if name=='slap':
            for t in [13,19,20,21,21.5,22,23,27]:
                p=action(name,t)
                print(t,'wrist + tips',np.round(p.P['handR'],3),np.round(p.P['handR']+p.R['handR']@(-.14*Z),3))
        if name=='drop':
            for t in [19,26,27,27.5,28,28.5,30]:
                p=action(name,t);v=pl.solved([p])[0]
                print(t, 'belly/hip',np.round(p.P['belly'],3),np.round(p.P['thigh'],3),'width',np.ptp(v[:,0]))
else:
    from bake import build
    build(pl,frames,inspect)
