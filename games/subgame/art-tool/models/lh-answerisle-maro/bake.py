"""Local skylight, contact and reflected light, baked once into the colour map."""
import numpy as np
from math import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
from sculpt import charts
def illuminate(me):
    bvh=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons],all_triangles=True)
    sky=[]
    for k in range(128):
        a=2.399963*k;z=1-2*(k+.5)/128
        r=sqrt(1-z*z)
        sky.append(Vector((r*cos(a),r*sin(a),z)))
    result=[]
    for v in me.vertices:
        n=v.normal
        o=v.co+.0015*n
        contact=0
        for ray in sky:
            w=n.dot(ray)
            if w<=0:continue
            dist=bvh.ray_cast(o,ray,.136)[3]
            if dist!=None:contact+=w*(1-dist/.136)**2
        occlusion=contact/32
        light=n.z*.85-n.x*.24-.14*n.y
        z=v.co.z
        mult=1.+.118*light-.48*occlusion
        if z>1.25:mult=1.+.052*light-.22*occlusion
        if 1.12<z<=1.25:mult=1.+.062*light-.24*occlusion
        if 1.02<z<=1.12:mult=1.+.073*light-.39*occlusion
        if .33<z<.58 and abs(v.co.x)>.35:mult-=.22*occlusion
        result.append((mult,occlusion,light))
    return np.asarray(result)
def bake(me,tex):
    li=illuminate(me)
    edges=defaultdict(list)
    vals=np.zeros((1024,1024,3),'f')
    mask=np.zeros((1024,1024),bool)
    raw=me.uv_layers.active.data
    for p in me.polygons:
        ii=p.vertices[:]
        uvs=np.array([(raw[i].uv.x,1-raw[i].uv.y) for i in p.loop_indices])*1024
        for k,i in enumerate(ii):
            j=ii[k-1]
            e=np.array([uvs[k],uvs[k-1]])
            edges[min(i,j),max(i,j)].append(e if i<j else e[::-1])
        x0,y0=np.floor(uvs.min(axis=0)).astype(int);x1,y1=np.ceil(uvs.max(axis=0)).astype(int)
        y,x=np.mgrid[y0:y1,x0:x1]
        b=uvs[1]-uvs[0];c=uvs[2]-uvs[0];d=b[0]*c[1]-b[1]*c[0]
        assert abs(d)>1e-5
        sx=x+.5-uvs[0,0];sy=y+.5-uvs[0,1]
        u=(sx*c[1]-sy*c[0])/d;v=(sy*b[0]-sx*b[1])/d
        good=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)
        X=x[good];Y=y[good]
        vals[Y,X]=np.stack([1-u[good]-v[good],u[good],v[good]],-1)@li[ii,:]
        mask[Y,X]=1
    # Copy adjacent lock colours into the ear UVs and soften the sideburn join.
    ref=tex.copy()
    for a,b in edges.values():
        if np.sum((a-b)**2)<.01:continue
        def ear(e):return min(e[:,0])>=769 and min(e[:,1])>260 and max(e[:,1])<348
        if ear(b):a,b=b,a
        if not ear(a):continue
        center=np.array([829 if a[0,0]<894 else 959,303])
        a=a-center
        t0,t1=np.arctan2(a[:,1]/39,a[:,0]/59)
        t1=t0+(t1-t0+pi)%(2*pi)-pi
        x,y=center
        Y,X=np.mgrid[y-39:y+39,x-59:x+59]
        dy,dx=(Y-y+.5)/39,(X-x+.5)/59
        t=((np.arctan2(dy,dx)-t0+pi)%(pi*2)-pi)/(t1-t0)
        r=np.hypot(dx,dy)
        valid=(t>=0)&(t<1)&(r>.695)
        U,V=(b[0]+t[valid,None]*(b[1]-b[0])).astype(int).T
        f=np.clip((r[valid]-.70)*4.25,0,1)[:,None]
        tex[Y[valid],X[valid]]=tex[Y[valid],X[valid]]*(1-f)+ref[V,U]*f
    l,occ,light=vals[mask].T
    tex[mask]=tex[mask]*l[:,None]+np.clip(light,0,1)[:,None]**3*[5,4,2]+occ[:,None]*[5,0,3]
    # Gutter extrusion into the unused texels of every chart.
    print('texel coverage',mask.mean())
    for k in range(6):
        grow=np.zeros_like(mask)
        for dx,dy in ((1,0),(-1,0),(0,-1),(0,1),(1,-1),(-1,1),(-1,-1),(1,1)):
            valid=np.roll(mask,(dy,dx),axis=(0,1))&(~mask)&(~grow)
            y,x=np.nonzero(valid)
            tex[y,x]=tex[(y-dy)%1024,(x-dx)%1024]
            grow|=valid
        mask|=grow
