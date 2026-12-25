"""Control rig. Blender world axes, metres. All controls and pole vectors in world
space unless specified. Angles in degrees. Joint matrices are offsets relative
to bind, so setting all controls to their defaults is an identity operation.
"""
import numpy as np
from math import sin, cos, pi, radians, sqrt
def v(*a): return np.array(a,float)
X,Y,Z=np.eye(3)
O=np.zeros(3)
I=np.eye(3)
def unit(d):return d/max(1e-9,np.linalg.norm(d))
def lerp(a,b,t):return a+t*(b-a)
def sat(t):return max(0,min(1,t))
def ramp(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def rot(axis,a):
    c,s=cos(radians(a)),sin(radians(a))
    x,y,z=unit(axis)
    return c*I+(1-c)*np.outer([x,y,z],[x,y,z])+s*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
def pitch(a):return rot(X,a)
def yaw(a):return rot(Z,a)
def roll(a):return rot(Y,a)
sides=dict(L=1,R=-1)
bones={}
def bone(n,p,a,b):bones[n]=(p,a,b)
def pivot(n):return bones[n][1]
def axis(n):return bones[n][2]-pivot(n)
def length(n):return np.linalg.norm(axis(n))

bone('root',None,O,-Y*.35)
bone('hips','root',Z*1.69,Z*2.03)
bone('spine','hips',Z*2.03,Z*2.60)
bone('chest','spine',Z*2.60,v(0,-.08,3.42))
bone('neck','chest',v(0,-.08,3.42),v(0,-.38,3.64))
bone('head','neck',v(0,-.38,3.64),v(0,-.46,4.2))
bone('jaw','head',v(0,-.55,3.68),v(0,-.84,3.51))
bone('belly1','hips',v(0,-.576,1.238),v(0,-.838,.729))
bone('belly2','belly1',v(0,-.838,.729),v(0,-1.164,.419))
bone('belly3','belly2',v(0,-1.164,.419),v(0,-1.25,.227))
bone('apron','chest',v(0,-.66,3.30),v(0,-.92,2.69))
bone('tail1','hips',v(0,-.34,1.85),v(0,-.46,1.06))
bone('tail2','hips',v(0,-.46,1.06),v(0,-.51,.26))
for k,s in sides.items():
    a=v(.96935*s,-.012,3.36)
    e=v(1.424*s,.046,2.385)
    w=v(1.86*s,-.205,1.45)
    g=w+v(.054*s,-.04,-.406)
    h=v(.676*s,0,1.69)
    knee=v(.766*s,-.165,.932)
    ankle=v(.84*s,.01,.235)
    bone('shoulder'+k,'chest',v(.183*s,0,3.364),a)
    bone('arm'+k,'shoulder'+k,a,e)
    bone('fore'+k,'arm'+k,e,w)
    bone('hand'+k,'fore'+k,w,g)
    bone('thumb'+k,'hand'+k,w+v(-.067*s,-.135,-.135),w+v(-.262*s,-.321,-.565))
    bone('fingers1'+k,'hand'+k,g,g+v(-.018*s,-.04,-.284))
    bone('fingers2'+k,'fingers1'+k,g+v(-.018*s,-.04,-.284),g+v(-.202*s,-.088,-.523))
    bone('flap'+k,'arm'+k,(a+e)*.5,v(1.09*s,.15,1.53))
    bone('leg'+k,'hips',h,knee)
    bone('shin'+k,'leg'+k,knee,ankle)
    bone('foot'+k,'shin'+k,ankle,ankle+v(.181*s,-.58,-.15))

def frame(d,pole):
    a=unit(d); b=unit(np.cross(a,pole))
    return np.column_stack([a,np.cross(b,a),b])

def two_bone(a,target,first,second,pole):
    """Cosine law with a pole vector and a fixed bend plane at bind."""
    u=unit(target-a)
    p=unit(pole-u*(u@pole))
    l,m=length(first),length(second)
    d=np.clip(np.linalg.norm(target-a),abs(l-m)+.001,l+m-.0001)
    q=(l*l+d*d-m*m)/(2*d)
    j=a+q*u+sqrt(max(0,l*l-q*q))*p
    end=a+d*u
    normal=np.cross(u,p)
    bind=np.cross(axis(second),axis(first))
    R=frame(j-a,normal)@frame(axis(first),bind).T
    S=frame(end-j,normal)@frame(axis(second),bind).T
    return j,end,R,S

class Pose:
    def __init__(self):
        self.pos={'root':O}
        self.r={'root':I}
        self.scale={'root':1.}
        self.errors={}
        for n in list(bones)[1:]:self.follow(n)
    def follow(self,n,R=None,scale=1):
        p,a,b=bones[n]
        self.pos[n]=self.pos[p]+self.scale[p]*self.r[p]@(a-pivot(p))
        self.r[n]=self.r[p] if R is None else R
        self.scale[n]=self.scale[p]*scale
    def body(self,offset=O,hip=I,spine=I,chest=I,head=I,neck=None,jaw=0,bib=I):
        self.pos['hips']=pivot('hips')+offset
        self.r['hips']=hip
        for n,R in [('spine',spine),('chest',chest),('neck',head if neck is None else neck),('head',head),('jaw',head@pitch(jaw)),('apron',chest@bib)]:self.follow(n,R)
        self.gut()
        return self
    def gut(self,a=I,b=I,c=I,scales=(1,1,1),tails=(I,I)):
        # Local offsets, scales multiply along the chain as in glTF.
        for i,R in enumerate((a,b,c)):
            n='belly'+str(i+1)
            self.follow(n,self.r[bones[n][0]]@R,scales[i])
        for i,t in enumerate(tails):self.follow('tail'+str(i+1),self.r['hips']@t)
    def solve(self,first,second,end,target,pole,orientation=None):
        self.follow(first)
        j,e,R,S=two_bone(self.pos[first],target,first,second,pole)
        self.r[first]=R
        self.follow(second,S)
        self.follow(end,orientation)
        self.errors[end]=np.linalg.norm(e-target)
    def leg(self,k,ankle,foot=I,pole=None):
        self.solve('leg'+k,'shin'+k,'foot'+k,ankle,v(.14*sides[k],-1,0) if pole is None else pole,foot)
    def arm(self,k,wrist,pole,hand=None,lift=0,reach=0,flap=I,curl=(0,0,0)):
        s=sides[k]
        self.follow('shoulder'+k,self.r['chest']@yaw(-s*reach)@roll(-s*lift))
        self.solve('arm'+k,'fore'+k,'hand'+k,wrist,pole,hand)
        self.follow('flap'+k,self.r['arm'+k]@flap)
        self.grasp(k,*curl)
    def grasp(self,k,thumb=0,proximal=0,distal=0):
        s=sides[k]; h=self.r['hand'+k]
        self.follow('thumb'+k,h@pitch(thumb)@roll(s*.4*thumb))
        self.follow('fingers1'+k,h@roll(s*proximal))
        self.follow('fingers2'+k,h@roll(s*(proximal+distal)))
    def matrices(self):
        return np.array([np.column_stack((self.r[n]*self.scale[n],self.pos[n]-self.r[n]@pivot(n)*self.scale[n])) for n in bones])
