from math import *
# Right, down and face normal of each of the six ball charts
frames=[((1,0,0),(0,0,-1),(0,-1,0)),
        ((0,1,0),(0,0,-1),(1,0,0)),
        ((-1,0,0),(0,0,-1),(0,1,0)),
        ((0,-1,0),(0,0,-1),(-1,0,0)),
        ((1,0,0),(0,-1,0),(0,0,1)),
        ((1,0,0),(0,1,0),(0,0,-1))]
import numpy as np
def xyz(k,u,v):
    a,b,c=np.array(frames[k])
    q=c+np.tan((u-.5)*pi/2)[...,None]*a+np.tan((v-.5)*pi/2)[...,None]*b
    return q/np.linalg.norm(q,axis=-1,keepdims=True)
def patches(q):
    ico=[]
    for i in (-1,1):
        for j in (-1,1):
            for k in range(3):
                ico.append(np.roll([0,i,j*(1+sqrt(5))/2],k))
    from itertools import combinations
    pts=np.array(ico)/np.linalg.norm(ico[0])
    # Turn the pattern so there is a pentagon off axis in the hero view.
    for i,j,th in [(0,1,.29),(0,2,.53),(1,2,.27)]:
        pts[:,[i,j]]=pts[:,[i,j]]@np.array([[cos(th),-sin(th)],[sin(th),cos(th)]])
    normals=list(pts/((2+1/sqrt(5))/3))
    for a,b,c in combinations(pts,3):
        if min(a@b,a@c,b@c)>0:
            normals.append((a+b+c)/((a+b+c)@a))
    normals=np.array(normals)
    scores=(q.reshape(-1,3)@normals.T).reshape(q.shape[:-1]+(32,))
    f,g=np.moveaxis(np.argpartition(scores,-2,axis=-1)[...,-2:],-1,0)
    a,b=normals[f],normals[g]
    d=(q*(b-a)).sum(-1)/np.linalg.norm(b-a,axis=-1)
    t=np.cross(a,b)
    along=np.arcsin((q*t).sum(-1)/np.linalg.norm(t,axis=-1))
    return g,d,along
stalls=[-8.05,-2.7,2.7,8.05]
lamps=[-10.6,-5.4,0,5.4,10.6]
columns=[-10.75,-5.375,0,5.375,10.75]
sidestacks=[(5.38,.05,3),(4.22,-.075,2),(-3.596,.04,2),(-4.844,-.092,3),(-5.941,.057,1)]
