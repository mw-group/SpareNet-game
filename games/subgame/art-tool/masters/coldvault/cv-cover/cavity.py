"""Ray projection of long range visibility from the Blender source meshes.
The texture set uses shared trims, so all occurrences of a trim vote into
the same continuous irradiance field. Height textures carry local detail.
"""
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from math import pi,cos,sin,sqrt
import numpy as np
from layout import sizes,pack
def capture():
    boxes=pack()
    rng=np.random.default_rng(64713)
    # compactly supported cubic basis functions sampled over the atlas
    step=16
    weight=np.zeros((258,258),'f')
    amount=np.zeros_like(weight)
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH':continue
        print('Source visibility',obj.name,flush=True)
        deps=bpy.context.evaluated_depsgraph_get()
        evaluated=obj.evaluated_get(deps)
        polys=evaluated.data
        tree=BVHTree.FromPolygons([v.co for v in polys.vertices],[p.vertices[:] for p in polys.polygons])
        src=obj.data
        uvs=src.uv_layers.active.data
        points=[];dirs=[]
        for i in range(24):
            t=i*2.39996323;s=sqrt((i+.5)/24)
            dirs.append((s*cos(t),s*sin(t),sqrt(1-s*s)))
        for tri in src.loop_triangles:
            if tri.area<.000012 or tri.normal.z<-.91:continue
            a,b,c=(src.vertices[i].co.copy() for i in tri.vertices)
            u,v,w=(uvs[i].uv.copy()*4096 for i in tri.loops)
            # Reject small fitting faces mapped into generic stock.
            if abs((v-u).cross(w-u))>tri.area*14e6:continue
            n=tri.normal
            S=n.orthogonal().normalized();T=n.cross(S)
            rays=[S*x+T*y+n*z for x,y,z in dirs]
            ns=max(1,int(1+tri.area*2220))
            uv=rng.random((ns,2))
            for i,(du,dv) in enumerate(uv.tolist()):
                if du+dv>1:du=1-du;dv=1-dv
                p=a+(b-a)*du+(c-a)*dv
                q=u+(v-u)*du+(w-u)*dv
                origin=p+n*.004
                blocked=0.
                for R in rays[i%3::3]:
                    dist=tree.ray_cast(origin,R,.23)[3]
                    if dist!=None:blocked+=(1-dist/.23)**1.3
                key=(int(q.y/step)+1,int(q.x/step)+1)
                strength=tri.area/ns*2200
                weight[key]+=strength
                amount[key]+=strength*(blocked/8+.24*max(0,1-p.z/.125))
    # Evaluate the smooth occlusion contribution at full-resolution texel centres.
    lut=np.zeros((258,4096),dtype='f')
    for i in range(258):
        f=np.absolute(np.arange(4096,dtype='f')+.5-(i-.5)*step)/step
        lut[i]=np.where(f<1,(4-6*f*f+3*f**3)/6,np.maximum(0,2-f)**3/6)
    out=np.zeros((4096,4096),'f')
    for y in range(0,4096,256):
        a=lut[:,y:y+256].T
        out[y:y+256]=(a@amount@lut)/(.96+(a@weight@lut))
    np.save('hd/visibility.npy',out)
    return out
