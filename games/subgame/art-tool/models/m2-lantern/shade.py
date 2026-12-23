# Short diffuse rays and a broad warm key light. Sample at texel centres
# to retain the contact shadows between the flowers, leaf planes and cage.
from mathutils import Vector
import numpy as np
from math import pi,sin,cos,sqrt
def lamp(tree):
    rays=[]
    light=Vector((-.46,-.57,.738)).normalized()
    x=light.orthogonal().normalized()
    y=x.cross(light)
    for j in range(15):
        a=j*2.39996
        d=sqrt((j+.5)/15)*.63
        rays.append((light+(x*cos(a)+y*sin(a))*d).normalized())
    diffuse=[]
    for j in range(29):
        a=j*2.39996;h=(j+.5)/14.5-1;d=sqrt(1-h*h)
        diffuse.append(Vector((d*cos(a),d*sin(a),h)))
    def query(q):
        p=Vector(q[2:5]);n=Vector(q[5:8]).normalized()
        o=p+n*.0038
        weight=.1;blk=0
        for d in rays:
            s=d.dot(n)
            if s<.05:continue
            weight+=s
            h,_,_,l=tree.ray_cast(o,d,.54)
            if h:blk+=s*(1-l/.54)**1.2
        occ=0
        for d in diffuse:
            s=d.dot(n)
            if s<.05:continue
            h,_,_,l=tree.ray_cast(o,d,.115)
            if h:occ+=s*(1-l/.115)**2
        return blk/(weight+1.15),occ/7.25
    return query
def local(tile,w,h,tree):
    # Filter before transferring to the supersampled paint grid.
    data=tile.reshape(h,2,w,2,-1)
    num=data[:,:,:,:,-1].sum((1,3))
    px=data.sum((1,3))/np.maximum(num[:,:,None],1)
    direct=np.zeros((h,w,2))
    valid=num>0
    direct[valid]=np.array(list(map(lamp(tree),px[valid])))
    def blur(a):
        base=a*4
        for axis in [0,1]:
            base=base+np.roll(a,1,axis)+np.roll(a,-1,axis)
        return base/8
    for _ in range(2):
        direct=blur(direct*valid[:,:,None])/np.maximum(.01,blur(valid.astype(float))[:,:,None])
    return direct.repeat(2,axis=0).repeat(2,axis=1)
