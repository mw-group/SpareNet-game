"""Build with node blender.mjs make.py [-- check|full]."""
import sys,os
sys.path.insert(0,os.getcwd())
import bpy
from export import *
from mathutils.bvhtree import BVHTree
from collections import defaultdict
def clashes(path):
    r=Reader(path)
    a,b=r.meshes
    ids=a['J'][np.arange(len(a['P'])),a['W'].argmax(1)]
    tags=np.array(r.names)[ids]
    section=Reader('refs/sw-rule.glb').arr(0)[b['F'],1].mean(1)
    for name,(ts,_) in r.clips.items():
        inside=defaultdict(list);lows=[]
        for t in np.sort(np.r_[ts,(ts[1:]+ts[:-1])/2]):
            f=r.pose(name,t)
            va,vb=r.skin(f)
            low=min(va[:,2].min(),vb[:,2].min())
            lows.append((round(1000*low,2),round(float(t),4),'rule' if vb[:,2].min()<va[:,2].min() else tags[va[:,2].argmin()]))
            ta=BVHTree.FromPolygons(va.tolist(),a['F'].tolist(),all_triangles=True)
            tb=BVHTree.FromPolygons(vb.tolist(),b['F'].tolist(),all_triangles=True)
            hits=ta.overlap(tb)
            hits=set((tags[a['F'][i,0]],'tip' if section[j]>.11 else 'butt' if section[j]<-.11 else 'handle') for i,j in hits)
            for tag,end in hits:
                if tag in ('fingersR','handR') and end=='handle':continue
                inside[str(tag)+' '+end].append(round(float(t),3))
            # Check cloth center lines against deformed torso and thighs
            for k in ('cape1','cape2','skirtF','skirtB'):
                p=f.pos(k);d=f.rot(k)@(bones[k][2]-bones[k][1])
                x,N,i,l=ta.ray_cast(p,d,float(norm(d)))
                if x and l>.008:inside[k+' vs '+str(tags[a['F'][i,0]])].append(round(float(t),3))
        print(name,'low',min(lows))
        for key,vs in inside.items():
            spans=[[vs[0]]]
            for t in vs[1:]:
                if t>spans[-1][-1]+.036:spans.append([])
                spans[-1].append(t)
            print(key,' '.join('%.3f..%.3f'%(l[0],l[-1]) for l in spans))
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    os.makedirs('out',exist_ok=True)
    os.makedirs('tmp',exist_ok=True)
    path='out/sw-moves-rule.glb'
    if 'sheet' not in sys.argv:
        build(path)
        clashes(path)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['sw-human']
    print('Blender import:',len(arm.data.bones),'bones',len(bpy.data.actions),'actions')
    assert len(arm.data.bones)==32 and len(bpy.data.actions)==6
    if 'sheet' not in sys.argv:
        from checks import check
        check(path,True)
    if 'check' not in sys.argv:
        from render import printsheet
        printsheet(path)
        # Compose the type at double resolution using the host Python's Pillow.
        import subprocess,shutil
        python=shutil.which('python3') or '/opt/homebrew/bin/python3'
        if os.path.exists('/opt/homebrew/bin/python3'):python='/opt/homebrew/bin/python3'
        subprocess.run([python,'sheet.py'],check=True)
if __name__=='__main__':main()
