import os, sys, struct, json, math
from copy import deepcopy
from pathlib import Path
import numpy as np
from math import cos,sin,pi,radians,atan2
class File:
 def __init__(self,name):
    d=Path(name).read_bytes()
    l=struct.unpack_from('<I',d,12)[0]
    self.g=g=json.loads(d[20:20+l])
    self.bin=d[28+l:]
    self.nodes=g['nodes']
    if g.get('skins'):
        self.skin=g['skins'][0]
        self.joints=[self.nodes[i]['name'] for i in self.skin['joints']]
        self.ibm=self.fetch(self.skin['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1)
 def raw(self,i):
    v=self.g['bufferViews'][i];a=v.get('byteOffset',0)
    return self.bin[a:a+v['byteLength']]
 def fetch(self,i):
    a=self.g['accessors'][i]
    w=dict(VEC2=2,VEC3=3,VEC4=4,MAT4=16,SCALAR=1)[a['type']]
    dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
    return np.frombuffer(self.raw(a['bufferView']),dtype,count=a['count']*w,offset=a.get('byteOffset',0)).reshape(-1,w)
 def mesh(self,i):
    p=self.g['meshes'][i]['primitives'][0]
    return dict(f=self.fetch(p['indices']).astype(int).reshape(-1,3),**{k:self.fetch(v) for k,v in p['attributes'].items()})
hero=File('refs/sw-hero.glb')
game=File('refs/hero.glb')
assert hero.joints==game.joints
bones=hero.joints
pivot=dict(zip(bones,np.linalg.inv(hero.ibm)[:,:3,3]*1000))
sides=[(-1,'R'),(1,'L')]
clips='ready run roll roll-heavy light1 heavy drink down sit-down climb great-light1 great-heavy great-ready maul-heavy pole-poke guard kill die'.split()
def duration(name):
 clip=next(c for c in game.g['animations'] if c['name']==name)
 return max(float(game.fetch(s['input'])[-1,0]) for s in clip['samplers'])*30
def quat(q):
    x,y,z,w=q/np.linalg.norm(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def pose(name,f):
 ns=[dict(n) for n in game.nodes]
 clip=next(c for c in game.g['animations'] if c['name']==name)
 for ch in clip['channels']:
    s=clip['samplers'][ch['sampler']]
    assert s.get('interpolation','LINEAR')=='LINEAR'
    ts=game.fetch(s['input']).ravel()
    values=game.fetch(s['output']).astype(float)
    i=max(0,min(len(ts)-2,np.searchsorted(ts,f/30)-1))
    a=values[i]; b=values[min(i+1,len(ts)-1)]
    t=np.clip((f/30-ts[i])/(ts[i+1]-ts[i]),0,1) if len(ts)>1 else 0
    path=ch['target']['path']
    if path=='rotation':
        d=a@b
        if d<0:b=-b;d=-d
        if d<.9995:
            r=np.arccos(d)
            a=(a*np.sin((1-t)*r)+b*np.sin(t*r))/np.sin(r)
            t=0
    ns[ch['target']['node']][path]=a*(1-t)+b*t
 world=np.zeros((len(ns),4,4))
 def rec(i,par):
    n=ns[i]
    m=np.eye(4);m[:3,3]=n.get('translation',[0,0,0])
    m[:3,:3]=quat(n.get('rotation',[0,0,0,1]))*n.get('scale',[1,1,1])
    world[i]=par@m
    for c in n.get('children',[]):rec(c,world[i])
 for i in game.g['scenes'][game.g.get('scene',0)]['nodes']:rec(i,np.eye(4))
 T=world[game.skin['joints']]@game.ibm
 T[:,:3,3]*=1000
 return T
def stand(sw=0):
    trans={n:np.eye(4) for n in bones}
    def bend(joint,angle,axis,parent):
        p=pivot[joint]
        a=radians(angle)*.5
        r=quat(np.r_[np.asarray(axis)*sin(a)/np.linalg.norm(axis),cos(a)])
        m=np.eye(4);m[:3,:3]=r;m[:3,3]=p-r@p
        trans[joint]=trans[parent]@m
    for s,k in sides:
        bend('arm'+k,-(31+sw)*s,[0,0,1],'chest')
        bend('fore'+k,-6*s,[0,0,1],'arm'+k)
        bend('hand'+k,2*s,[0,0,1],'fore'+k)
        bend('hand'+k,51*s,pivot['grip'+k]-pivot['hand'+k],'hand'+k)
        for end in ['grip','fingers']:trans[end+k]=trans['hand'+k]
        bend('leg'+k,3.6*s,[0,0,1],'hips')
        bend('shin'+k,-1.7*s,[0,0,1],'leg'+k)
        bend('foot'+k,-1.9*s,[0,0,1],'shin'+k)
        bend('toe'+k,8*s,[0,1,0],'foot'+k)
    return np.array(list(trans.values()))
def weight(x):
 return {x:1.} if isinstance(x,str) else x
def mix(a,b,t):
 return a*(1-t)+b*t
def blend(x,y,t):
 a=weight(x);b=weight(y)
 return {k:v for k in sorted(a.keys()|b.keys()) if (v:=mix(a.get(k,0),b.get(k,0),t))>1.e-6}
def sp(a,p):return math.copysign(abs(a)**p,a)
def sat(t):return min(1,max(0,t))
def smooth(t):return sat(t)**2*(3-2*sat(t))
def skin(p,w,T):
 return (w@T[:,:3].reshape(len(T),12)).reshape(-1,3,4)@np.c_[p,np.ones(len(p))][:,:,None]
def old(i):
 m=hero.mesh(i)
 w=np.zeros((len(m['POSITION']),len(bones)))
 np.add.at(w,(np.arange(len(w))[:,None],m['JOINTS_0']),m['WEIGHTS_0'])
 return m['POSITION'].astype(float)*1000,w,m['f']
if __name__=='__main__':
 print(np.max(abs(hero.ibm-game.ibm)),np.linalg.inv(game.ibm)[-1])
 for n in clips:
  print(n,round(duration(n),1))
  for t in np.linspace(0,duration(n),8):
   T=pose(n,t)
   def angle(k):
    D=np.linalg.inv(T[1])@T[bones.index(k)]
    return round(math.degrees(atan2(D[2,1],D[1,1])))
   print(*(angle(k) for k in ('legL','legR','skirtF','skirtB')),end=' / ')
  print()
