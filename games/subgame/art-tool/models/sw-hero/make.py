import os,sys,struct,json,math
import bpy,bmesh
import numpy as np
from math import sin,cos,pi,sqrt,radians
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
sys.dont_write_bytecode=True
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
sys.path[:0]=[root,root+'/refs']
from rig import bones,rest,unit,sides,X,Y,Z,smooth
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def run(file):exec(compile(open(file).read(),file,'exec'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
v=lambda *a:np.array(a,float)
MIR=np.diag([-1,-1,1])
GL=v([-1,0,0],[0,0,1],[0,1,0])
def mix(a,b,w):return a*(1-w)+b*w
def clamp(x):return max(0,min(1,x))
def blend(*pairs):
    out=Counter()
    for w,b in pairs:
        if isinstance(b,str):out[b]+=w
        else:
            for k,r in b.items():out[k]+=r*w
    d={k:w for k,w in out.most_common(4) if w>1e-5}
    return {k:r/sum(d.values()) for k,r in d.items()}
def lerp(a,b,t):return blend((1-t,a),(t,b))
def wt(k):return {k:1} if isinstance(k,str) else k
def coss(t,a=1):return math.copysign(abs(cos(t))**a,cos(t))
def sins(t,a=1):return math.copysign(abs(sin(t))**a,sin(t))
def ring(n):return ((j,j*2*pi/n) for j in range(n))
islands={}
def chart(name,w,h):
    islands[name]=(w,h)
    return name
class Model:
    def __init__(self,n):
        self.name=n; self.p=[];self.w=[];self.f=[];self.tex=[];self.group=[]
    def pt(self,p,b):
        self.p.append(np.array(p,float));self.w.append(wt(b));return len(self.p)-1
    def face(self,idx,uv,key,rev=False):
        if rev:idx=idx[::-1];uv=uv[::-1]
        if len(idx)==3:
            self.f.append(list(idx));self.group.append(key);self.tex.append(uv);return
        a,b,c,d=[self.p[i] for i in idx]
        tr=((0,1,2),(2,3,0)) if np.linalg.norm(a-c)<np.linalg.norm(b-d) else ((0,1,3),(1,2,3))
        for tri in tr:self.face([idx[i] for i in tri],[uv[i] for i in tri],key)
    def strip(self,key,a,b,y0,y1,rev=False,start=0,skip=(),open=False,fray=0,offset=None):
        n=len(a)-open
        for k in range(n):
            i=(k+start)%len(a);j=(i+1)%len(a)
            if i in skip:continue
            uv=[(k/n,y0),((k+1)/n,y0),((k+1)/n,y1),(k/n,y1)]
            indices=[a[i],a[j],b[j],b[i]]
            if fray and i%3!=1:
                r=.22+.55*(.5+.5*sin(i*82))
                ind=self.pt(mix(self.p[a[i]],self.p[a[j]],r)+v(6*sin(i*pi/14),6*cos(i*pi/14),-fray*(.52+.48*cos(i*4.9)**2)),lerp(self.w[a[i]],self.w[a[j]],r))
                uv.insert(1,((k+r)/n,y0-.048))
                indices.insert(1,ind)
                for tri in ((0,1,4),(4,1,3),(1,2,3)):self.face([indices[l] for l in tri],[uv[l] for l in tri],key,rev)
            else:self.face(indices,uv,key,rev)
    def cap(self,key,a,rev=False,w=36,h=36):
        chart(key,w,h)
        coords=[(.5+.5*sin(t),.5+.5*cos(t)) for j,t in ring(len(a))]
        for i in range(1,len(a)-1):
            self.face([a[0],a[i],a[i+1]],[coords[0],coords[i],coords[i+1]],key,rev)
    def make(self):
        self.label='part-'+self.name if self.name in ('head','body','hands','legs') else self.name
        me=bpy.data.meshes.new(self.label);obj=bpy.data.objects.new(self.label,me)
        bpy.context.collection.objects.link(obj)
        used=sorted(set(i for f in self.f for i in f));ids={a:i for i,a in enumerate(used)}
        self.p=[self.p[i] for i in used];self.w=[self.w[i] for i in used];self.f=[[ids[i] for i in f] for f in self.f]
        me.from_pydata(np.array(self.p)@MIR*.001,[],self.f)
        assert len(me.polygons)==len(self.tex)
        for p in me.polygons:p.use_smooth=True
        for b in allbones:obj.vertex_groups.new(name=b)
        for i,w in enumerate(self.w):
            for k,r in w.items():obj.vertex_groups[k].add([i],r,'REPLACE')
        me.uv_layers.new(name='Ink')
        me.update()
        self.obj=obj
        self.N=np.array([x.normal[:] for x in me.vertices])@MIR
        self.F=np.array(self.f)
        print(self.name,'triangles',len(self.f),flush=True)
def tube(m,key,path,n,axis,uv=(64,80),caps=True):
    # elliptical sweep along a meridian
    chart(key,*uv)
    out=[]
    for i,(p,a,b,w) in enumerate(path):
        T=unit(path[min(i+1,len(path)-1)][0]-path[max(i-1,0)][0])
        B=unit(np.cross(T,axis));A=np.cross(B,T)
        loop=[m.pt(p+a*A*cos(t)+b*B*sin(t),w) for j,t in ring(n)]
        if i:m.strip(key,out[-1],loop,(i-1)/(len(path)-1),i/(len(path)-1))
        out.append(loop)
    if caps:
        m.cap(key+'0',out[0],True,18,18)
        m.cap(key+'1',out[-1],False,18,18)
    return out
cloth={'cape1':('chest',(0,.13,1.42),(0,.16,1.05)),'cape2':('cape1',(0,.16,1.05),(0,.18,.62)),'skirtF':('hips',(0,-.11,.98),(0,-.13,.55)),'skirtB':('hips',(0,.12,.98),(0,.15,.55))}
allbones=[*bones,*cloth]
models={n:Model(n) for n in ('head','body','hands','legs','sword')}
run('mantle.py')
run('sculpt.py')
run('gear.py')
run('detail.py')
for m in models.values():m.make()
run('checks.py')
if 'check' in args:quit()
run('paint.py')
run('bind.py')
if not args or {'props','sheet','verify'}.intersection(args):run('props.py')
run('show.py')
if 'verify' in args or not args:run('verify.py')
if 'sheet' in args or not args:run('report.py')
