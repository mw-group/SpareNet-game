"""Sample pose controls in the supplied rig's axes. Units on the animator's controls are frames, mm, degrees."""
import os,sys,json,struct
sys.path.insert(0,os.path.abspath('refs'))
from motion import *
from rig import cs
from pathlib import Path
from functools import lru_cache
from collections import OrderedDict

def read(path):
    b=Path(path).read_bytes();t=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+t]),bytearray(b[28+t:])
g,buf=read('refs/sw-trimmer.glb')
def access(i):
    a=g['accessors'][i]; w=g['bufferViews'][a['bufferView']]
    return np.frombuffer(buf,'<f4',w.get('byteLength')//4,w.get('byteOffset',0)).astype(float).reshape(a['count'],-1)
ids={obj['name']:i for i,obj in enumerate(g['nodes'])}
skin=g['skins'][0]
S=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
bind={g['nodes'][n]['name']:np.linalg.inv(B.reshape(4,4).T) for n,B in zip(skin['joints'],access(skin['inverseBindMatrices']))}
def quat(R):
    # Largest diagonal of the outer product determines the sign convention.
    a,b,c=R
    A=np.array([[a[0]-b[1]-c[2],a[1]+b[0],a[2]+c[0],c[1]-b[2]],
                [a[1]+b[0],b[1]-a[0]-c[2],b[2]+c[1],a[2]-c[0]],
                [a[2]+c[0],b[2]+c[1],c[2]-a[0]-b[1],b[0]-a[1]],
                [c[1]-b[2],a[2]-c[0],b[0]-a[1],np.trace(R)]])+np.eye(4)
    return unit(A[np.argmax(A.diagonal())])
def rot(q):
    x,y,z,w=unit(q)
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],
                     [2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],
                     [2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
def source():
    an=g['animations'][0];assert an['name']=='snips'
    take={(g['nodes'][ch['target']['node']]['name'],ch['target']['path']):access(an['samplers'][ch['sampler']]['output'])[0] for ch in an['channels']}
    w={};f=Pose()
    for n,(pn,_,_) in bones.items():
        a=np.eye(4)
        a[:3,:3]=rot(take[n,'rotation'])
        a[:3,3]=take.get((n,'translation'),g['nodes'][ids[n]].get('translation',[0]*3))
        w[n]=w[pn]@a if pn else a
        f.d[n]=(S@w[n][:3,3],rot(quat(S@w[n][:3,:3]@bind[n][:3,:3].T@S)))
    return f,take
idle,first=source()
def result(f,n):
    p=bones[n][0]
    return quat(bind[p][:3,:3].T@S@f.rot(p).T@f.rot(n)@S@bind[n][:3,:3]) if p else first['root','rotation']

class Track:
    def __init__(self,keys):
        self.time=np.array([t for t,_ in keys])
        self.v=np.array([q for t,q in keys],float)
        self.m=np.zeros_like(self.v)
        if len(keys)<3:return
        h=np.diff(self.time)[:,None];assert h.min()>0
        d=np.diff(self.v,axis=0)/h
        a,b=d[:-1],d[1:]
        self.m[1:-1]=np.where(a*b>0,np.sign(a)*np.minimum(np.abs((a+b)/2),1.65*np.minimum(abs(a),abs(b))),0.)
    def __call__(self,t):
        if t<=self.time[0]:return self.v[0]
        if t>=self.time[-1]:return self.v[-1]
        j=np.searchsorted(self.time,t);i=j-1;h=self.time[j]-self.time[i];u=(t-self.time[i])/h
        return mix(self.v[i],self.v[j],smooth(u))+u*(1-u)*h*((1-u)*self.m[i]-u*self.m[j])
def rows(keys):return Track([(row[0],row[1:]) for row in keys])

# hips xyz, pitch, yaw, mid pitch, upper pitch, yaw, bank, gaze pitch, yaw, bank
home=(-6,-40,742,1,-2,.3,.5,2.5,.45,3,-3,16)
def trunk(b):
    x,y,z,p,a,q,r,u,l,h,g,c=b
    return Pose(v(x,y,z)/1000,yaw(a)@pitch(p),yaw((u+a)*.5)@pitch(q)@lean(l*.42),
               yaw(u)@pitch(r)@lean(l),yaw(.54*g+.18*u)@pitch(min(r+10,.4*h+.26*r-1.2))@lean(.48*c+.15*l),yaw(g)@pitch(h)@lean(c))
def foot0(s):return (85,-49+s*94,71,14,0,14.7,0)
def foot(f,k,vals):
    s=sides[k]
    x,y,z,a,p,u,b=vals
    f.leg(k,v(s*x,y,z)/1000,yaw(s*a)@pitch(p),yaw(s*u)@pitch(-b)@Y)
# Arms: solve at the uneven control times. Interpolate the rotation of the blade
# bearing separately from its two hinge angles to keep the steel in one plane.
def unpack(f,k):
    s=sides[k]
    H=f.rot('fore'+k)@hub(k)
    def angle(n):
        d=f.rot(n+k)@delta(n+k)
        return degrees(atan2(s*d@H[:,0],-d@H[:,2]))
    a,b=angle('cut'),angle('edge')
    return np.r_[quat(f.rot('shoulder'+k)),quat(f.rot('arm'+k)),quat(H),(a+b)*.5,(a-b)*.5]
def solve(f,k,param):
    if isinstance(param,Pose):return unpack(param,k)
    if isinstance(param,np.ndarray):return param
    W,pl,tip,o,reach,rise,roll=param
    s=sides[k]
    f.attach('shoulder'+k,f.rot('chest')@yaw(-s*reach)@lean(-s*rise))
    W=f.chain('arm'+k,'fore'+k,v(*W)*[s,1,1]/1000,v(*pl)*[s,1,1],-Y,154)
    A=f.at('arm'+k);E=f.at('fore'+k)
    U=minimal(delta('arm'+k),E-A);d=unit(W-E)
    f.d['arm'+k]=A,U
    # Transport the bearing with the upper arm, then remove twist about its shaft.
    ref=minimal(U@delta('fore'+k),d)@U@hub(k)
    if np.isscalar(tip):
        H=ref@yaw(s*roll)
        swing=tip
    else:
        goal=unit(v(*tip)*[s,1,1])
        raw=goal-d*(d@goal)
        b=1 if (raw@ref[:,0])*s>0 else -1
        if roll:b*=roll
        H=plane(d,raw*b*s)
        swing=b*degrees(acos(np.clip(d@goal,-1,1)))
    return np.r_[quat(f.rot('shoulder'+k)),quat(U),quat(H),swing,o]
def a(x,y,z,tip,o=0,pl=(1,-.35,.35),r=12,h=0,roll=0):
    return (x,y,z),pl,tip,o,r,h,roll
def pack(f,k,w):
    s=sides[k]
    f.attach('shoulder'+k,rot(w[:4]));f.attach('arm'+k,rot(w[4:8]))
    H=rot(w[8:12]);f.attach('fore'+k,H@hub(k).T)
    for n,h in [('cut',1),('edge',-1)]:
        f.attach(n+k,H@lean(-s*(w[12]+h*(w[13]-15)))@hub(k).T)
def align(items):
    for i in range(1,len(items)):
        for j in (0,4,8):
            cur=items[i][1][j:j+4]
            if cur@items[i-1][1][j:j+4]<0:cur*=-1
    return Track(items)
def mod(param,idx,val):
    arr=list(param);arr[idx]=val;return tuple(arr)
def echo(f,k,op,shift=0):
    w=unpack(f,k);w[13]=op;w[12]+=shift;return w

acts=OrderedDict()
class Act:
    def __init__(self,name,duration,body,feet,arms,begin=idle,end=idle,travel=None,adjust=None,face=None):
        self.name=name; self.N=duration;self.begin=begin;self.end=end;self.adjust=adjust
        self.travel=travel
        acts[name]=self
        self.body=rows(body);self.face=rows(face) if face else None
        self.feet={};self.arms={}
        for k,s in sides.items():
            self.feet[k]=rows([(t,*params) for t,params in feet(s)])
            keys=[]
            if begin:keys.append((0,unpack(begin,k)))
            for t,ctrl in arms(k,s):
                q=solve(self.core(t),k,ctrl)
                keys.append((t,q.copy()))
            if end:keys.append((duration,unpack(end,k)))
            self.arms[k]=align(keys)
    def core(self,t):
        b=self.body(t).copy()
        if self.face:b[-3:]=self.face(t)
        return trunk(b)
    def dist(self,t):
        if not self.travel:return 0
        m,start,stop=self.travel
        return m*sat((t-start)/(stop-start))
    def __call__(self,t):
        if t<=0 and self.begin:return self.begin
        if t>=self.N and self.end:return self.end
        f=self.core(t)
        for k in sides:
            track=self.feet[k];vals=track(t).copy()
            j=track.time.searchsorted(t)
            if 0<j<len(track.time) and track.v[j-1,2]==track.v[j,2]==71:
                vals=mix(track.v[j-1],track.v[j],(t-track.time[j-1])/(track.time[j]-track.time[j-1]))
            foot(f,k,vals)
            pack(f,k,self.arms[k](t))
        if self.adjust:self.adjust(f,t)
        return f
def planted(s):return [(0,foot0(s))]
