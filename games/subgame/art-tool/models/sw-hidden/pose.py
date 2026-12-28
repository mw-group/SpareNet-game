"""Temporary two-handed poses for the turn sheet only. Bind the actual hand
frames to the shaft and solve the elbows, preserving the original bone lengths."""
from gltf import File
import numpy as np
from math import cos, sin, radians
from form import bow
def unit(v):
    return v/np.linalg.norm(v)
def rotate(axis,a):
    x,y,z=unit(axis)
    k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+sin(a)*k+(1-cos(a))*(k@k)
def aim(v,w):
    u=unit(v);t=unit(w)
    return rotate(np.cross(u,t),np.arccos(np.clip(np.dot(u,t),-1,1)))
def matrix(basis,offset):
    g=np.eye(4)
    g[:3,:3]=basis;g[:3,3]=offset
    return g
def held(hero,version):
    clip,time,hand,axis,k= [
        ('maul-ready',.0,[-.014,1.132,.548],[.21,.55,.81],.60),
        ('ready',.0,[-.066,.991,.449],[-.25,-.244,.946],.78),
        ('maul-ready',.0,[-.186,1.247,.479],[-.27,.92,.34],.76),
        ('maul-ready',.0,[-.245,1.396,.359],[-.13,.61,-.82],.41),
        ('guard',0,[-.151,1.145,.487],[-.48,.386,.774],.57),
        ('ready',0,[-.075,1.088,.532],[.29,.355,.873],.51)
    ][version]
    p=hero.pose(clip,time)
    axis=unit(axis)
    edge=unit(np.cross(np.cross(axis,[0,-1,0]),axis))
    if version==3:edge=-edge
    sword=np.stack([np.cross(axis,edge),axis,edge],axis=1)
    for side,j in [(-1,3),(1,9)]:
        g=p[j]
        grip=matrix(rotate(axis,-k*side)@sword,np.array(hand) if side<0 else np.array(hand)-axis*.24)
        delta=grip@np.linalg.inv(g)
        wrist=(delta@p[j+1])[:3,3]
        shoulder=p[j+3][:3,3]
        elbow=p[j+2][:3,3]
        diff=wrist-shoulder
        line=unit(diff)
        l=np.linalg.norm(diff)
        a=.315;b=.267
        assert l<a+b,(version,l)
        d=(l*l+a*a-b*b)/(2*l)
        pole=np.array([side*.45,.85,.163])-shoulder
        target=shoulder+line*d+unit(pole-line*np.dot(pole,line))*np.sqrt(a*a-d*d)
        for i,u,v in [(j+3,shoulder,target),(j+2,target,wrist)]:
            p[i]=matrix(aim(p[i][:3,1],v-u)@p[i][:3,:3],u)
        for i in [j-1,j,j+1]:p[i]=delta@p[i]
    return p,matrix(sword,hand)
if __name__=='__main__':
    for i in range(6):
        p,w=held(File('refs/sw-hero.glb'),i)
        print(i,w.round(2),[p[j][:3,3].round(2) for j in [4,5,10,11]])
