"""Rebuild in this directory with node blender.mjs make.py"""
import os,sys
sys.dont_write_bytecode=True
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
import bpy
from mathutils.bvhtree import BVHTree
from collections import Counter
from steps import *
from glb import *
from prints import reels
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)
src=GLB()
def checkmesh(src,samples):
    m,h=src.meshes
    fn=np.array(names)[m.W[m.F].sum(1).argmax(1)]
    fs=m.F.tolist();hs=h.F.tolist()
    cross=Counter();tool=Counter()
    for t,(P,Q) in samples:
        a=BVHTree.FromPolygons(P.tolist(),fs,all_triangles=True)
        b=BVHTree.FromPolygons(Q.tolist(),hs,all_triangles=True)
        c=[(i,j) for i,j in a.overlap(a) if i<j and not set(fs[i])&set(fs[j])]
        pairs=Counter(tuple(sorted([str(fn[i]),str(fn[j])])) for i,j in c)
        inter=Counter(str(fn[i]) for i,j in a.overlap(b))
        cross.update(pairs);tool.update(inter)
        if pairs or inter:print(t,pairs,inter,c[:1])
    print('body',cross,'hammer',tool)
    return sum(cross.values()),sum(tool.values())
def main():
    from bake import bake
    from audit import asset,audit,transition,notes
    from sheet import sheet
    if args and args[-1]=='sheet':
        sheet(GLB(DEST))
        return
    result=bake(src)
    asset(src,result)
    samples=[];rows=[]
    for clip in clips:
        row=audit(result,src,clip)
        times=np.unique(np.r_[np.arange(0,36.01,.125),np.round(result.tracks[clip][0],4)])
        batch=[(t,result.points(result.sample(clip,t))) for t in times]
        assert checkmesh(result,batch)==(0,0)
        samples.append([group for t,group in batch if t%3==0 and t<36])
        row.update(blend=0.,grip=0.)
        for advance in [False,True]:
            groups,low,offset=transition(src,result,clip,advance)
            assert low>=-15 and checkmesh(result,groups)==(0,0)
            row['blend']=min(row['blend'],low)
            row['grip']=max(row['grip'],offset)
        rows.append(row)
    reels(result,samples,'reels')
    sheet(result)
    notes(rows)
if __name__=='__main__':main()
