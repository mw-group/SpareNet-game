"""World-space controls. Construction axes match the traveller in refs/rig.py."""
from refs.rig import v,X,Y,Z,O,I,unit,norm,mix,yaw,lean,pitch,smooth,sat,axes,ik,curve,sides
from math import *
import numpy as np
bones={}
def joint(n,p,a,b):
    bones[n]=p,a,b
hip=v(0,-.075,1.452)
sp=v(0,-.066,1.63)
ch=v(0,.006,1.934)
nk=v(0,.403,2.285)
sk=v(0,.561,2.304)
joint('root',None,O,Y*.18)
for n,p,a,b in zip(('hips','spine','chest','neck','head'),('root','hips','spine','chest','neck'),(hip,sp,ch,nk,sk),(sp,ch,nk,sk,v(0,.714,2.34))):
    joint(n,p,a,b)
for k,s in sides.items():
    H=hip+s*.105*X
    K=v(s*.115,.035,.77)
    A=v(s*.13,-.045,.091)
    joint('leg'+k,'hips',H,K)
    joint('shin'+k,'leg'+k,K,A)
    joint('foot'+k,'shin'+k,A,A+.244*Y-.062*Z)
    a=v(.213*s,.251,2.224)
    e=v(.335*s,.241,1.765)
    w=v(.366*s,.435,1.366)
    joint('shoulder'+k,'chest',v(s*.035,.246,2.24),a)
    joint('arm'+k,'shoulder'+k,a,e)
    joint('fore'+k,'arm'+k,e,w)
    joint('hand'+k,'fore'+k,w,w+v(0,.032,-.252))
for i,(p,y,z) in enumerate([('spine',-.19,1.625),('spine',-.142,1.883),('chest',.054,2.261)]):
    joint('pans'+str(i+1),p,v(0,y,z),v(0,y-.15,z+.065))
for s,k in [(1,'F'),(-1,'B')]:
    a=hip+.072*s*Y
    joint('coat'+k,'hips',a,a-.58*Z)
pivot=v(.323,.252,2.409)
tilt=7.5
spar=yaw(tilt)
F=1.885;B=-1.517
joint('beam','chest',pivot,pivot+spar@Y*F)
for n,l,d in [('dish',F,.831),('poise',B,.485)]:
    a=pivot+spar@Y*l
    joint(n,'beam',a,a-d*Z)

class Pose:
    def __init__(self):
        self.d={'root':(O,I)}
        self.miss={}
    def r(self,n):return self.d[n][1]
    def a(self,n):return self.d[n][0]
    def attach(self,n,r=None):
        p,a,b=bones[n]
        self.d[n]=(self.a(p)+self.r(p)@(a-bones[p][1]),self.r(p) if r is None else r)
    def torso(self,h,r=I,st=I,c=I,ne=I,hd=I):
        self.d['hips']=(h,r)
        for n,m in zip(('spine','chest','neck','head'),(st,c,ne,hd)):
            self.attach(n,m)
        for i,u in enumerate([0,.35,1]):
            a=mix(st,c,u)
            self.attach('pans'+str(i+1),axes(*a.T[:2]))
    def solve(self,names,end,pole,ext):
        a,b,c=names
        self.attach(a)
        A=self.a(a)
        # Work against a fixed bend plane in bind space
        L,M=bones[a][1:];N=bones[b][2]
        mid,dest,u,t=ik(A,end,pole,norm(M-L),norm(N-M),158)
        _,_,u0,t0=ik(L,N,M-L,norm(M-L),norm(N-M),158)
        self.d[a]=A,u@u0.T
        self.d[b]=mid,t@t0.T
        self.d[c]=dest,ext
        self.miss[c]=norm(dest-end)
    def arm(self,k,w,r=I,pole=None,shoulder=I):
        self.attach('shoulder'+k,self.r('chest')@shoulder)
        self.solve([q+k for q in ('arm','fore','hand')],w,v(.28*sides[k],-1,-.27) if pole is None else pole,r)
    def leg(self,k,a,r=I,pole=None):
        self.solve([q+k for q in ('leg','shin','foot')],a,v(.055*sides[k],1,0) if pole is None else pole,r)
    def load(self,p=0,y=0,sw=0,lag=0):
        self.attach('beam',yaw(y)@spar@pitch(p)@spar.T)
        self.attach('dish',yaw(y+lag*.5)@pitch(sw)@lean(lag))
        self.attach('poise',yaw(y-lag*.3)@pitch(sw*.7)@lean(-lag*.82))
    def tails(self,f,b,YR=I):
        self.attach('coatF',YR@pitch(-f))
        self.attach('coatB',YR@pitch(b))
    def palette(self):
        return np.array([np.column_stack((self.r(n),self.a(n)-self.r(n)@a)) for n,(_,a,b) in bones.items()])
