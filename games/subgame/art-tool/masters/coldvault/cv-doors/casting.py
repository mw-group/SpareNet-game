"""Projection of the high castings. Local contact only, never bake a sun or a
room environment. The sector, dial and cover have registered radial charts.
Generic trims use their own high relief in enamel.py."""
from mathutils.bvhtree import BVHTree
import bpy,os
from math import sin,cos,tau,sqrt
from enamel import tiles
import numpy as np
def master(objects):
    dg=bpy.context.evaluated_depsgraph_get()
    out={}
    for name,obs in objects.items():
        out[name]=sum(len(ob.evaluated_get(dg).data.loop_triangles) for ob in obs)
        print('High',name,out[name],flush=True)
    v=objects['vault-door'][1]
    tree=BVHTree.FromObject(v,dg,deform=True,cage=False)
    px,py,pz=v.location
    # Store evaluated shape counts with the high, non-destructive bevel masters.
    for i,(name,obs) in enumerate(objects.items()):
        collection=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(collection)
        for o in obs:
            bpy.context.scene.collection.objects.unlink(o)
            collection.objects.link(o)
            o.location.x+=5*(i%4)
            o.location.y+=6*(i//4)
    bpy.data.libraries.write(os.path.abspath("tmp/Castings.blend"),{bpy.context.scene},fake_user=True,compress=True)
    result={}
    for tile in ('dial','cap','well'):
        print('Casting rays',tile,flush=True)
        _,_,w,h=tiles[tile];w-=24;h-=24
        z=np.zeros((h,w),'f');block=np.zeros_like(z)
        side=1 if tile=='cap' else -1
        plane=(.229 if tile!='well' else .041)*side
        rad=.168 if tile=='dial' else .17
        raycast=tree.ray_cast
        vec=(0,-side,0)
        # Cosine weighted tangent hemisphere, with an interleaved sample pattern.
        dirs=[]
        for row in range(4):
            vecs=[]
            for k in range(8):
                a=(k*.61803399+row*.25)*tau
                r=sqrt((k+.5)*.125)
                vecs.append((r*cos(a),side*sqrt(1-r*r),r*sin(a)))
            dirs.append(vecs)
        for j in range(h):
            v=(j+.5)/h
            R=.355+.736*v
            for i in range(w):
                u=(i+.5)/w
                if tile=='well':
                    angle=(u-.5)*tau/8
                    x,y=cos(angle)*R,sin(angle)*R
                else:
                    x,y=(u-.5)*rad/.49,(.5-v)*rad/.49
                    if x*x+y*y>rad*rad:continue
                # Projection cage only spans the local fillets.
                p=(x-px,plane-py+side*.003,1.6-pz+y)
                hit=raycast(p,vec,.006)[3]
                if hit is not None:z[j,i]=(.003-hit)*1200
                acc=0.
                for direction in dirs[(i+2*j)%4]:
                    hit=raycast(p,direction,.165)[3]
                    if hit is not None:acc+=1-hit/.165
                block[j,i]=acc*.125
        result[tile]=(z,block)
    return result
