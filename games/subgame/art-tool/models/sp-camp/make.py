"""Hearthside • rebuild with node blender.mjs make.py"""
import os, sys, bpy, math, time
from pathlib import Path
D=Path(__file__).resolve().parent
os.chdir(D)
sys.path.insert(0,str(D))
sys.dont_write_bytecode=True
import numpy as np
from math import pi,cos,sin,sqrt,atan2
from mathutils import Vector
from types import SimpleNamespace
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
out=D/'out'
out.mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
T=time.time()
def log(*a):print('%.2fs'%(time.time()-T),*a,flush=True)
P=SimpleNamespace
assets={}
tiles={}
def begin(name,lim):
    global model
    assets[name]=model=P(name=name,lim=lim,parts=[],objs=[])
def vec(x):
    return np.array(x,dtype=float)
def unit(x):
    return x/np.maximum(1.e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def ring(c,a,b,n=8,p=1,rot=0):
    def sp(x):return math.copysign(abs(x)**p,x)
    return [vec(c)+vec(a)*sp(cos((i+rot)*2*pi/n))+vec(b)*sp(sin((i+rot)*2*pi/n)) for i in range(n)]
def loft(key,size,rings,ts=None,ends='11',loop=False,mat='maple',**kw):
    # A sweep patch. Keep the circumferential seam in the shadow of the turning edge.
    rows=np.array(rings,dtype=float)
    m,n,_=rows.shape
    if ts is None: ts=np.linspace(.04 if ends[0]!='0' else 0,.96 if ends[1]!='0' else 1,m)
    ts=np.array(ts,float)
    if loop: rows=np.concatenate([rows,rows[:1]],axis=0)
    else:
        # shared single vertex for each terminal fan
        for e in [0,1]:
            if ends[e]!='0':
                cent=rows[-e].mean(axis=0) if ends[e]=='1' else vec(ends[e])
                rows=np.insert(rows,len(rows) if e else 0,cent,axis=0)
                ts=np.insert(ts,len(ts) if e else 0,1. if e else 0.)
    assert min(np.diff(ts))>0,key
    pos=[]; fs=[];uv=[];indices=[]
    for j,r in enumerate(rows):
        if loop and j==m:indices.append(indices[0]);continue
        if not loop and ((j==0 and ends[0]!='0') or (j==len(rows)-1 and ends[1]!='0')):
            indices.append([len(pos)]*n);pos.append(r[0])
        else:
            indices.append(list(range(len(pos),len(pos)+n)));pos.extend(r)
    def face(i,j):
        k=(i+1)%n
        f=[indices[j][i],indices[j][k],indices[j+1][k],indices[j+1][i]]
        a,b=ts[j:j+2]
        st=[(i/n,a),((i+1)/n,a),((i+1)/n,b),(i/n,b)]
        if f[0]==f[1]:
            f.pop(0);st.pop(0);st[0]=((i+.5)/n,a)
        elif f[2]==f[3]:
            f.pop();st.pop();st[2]=((i+.5)/n,b)
        fs.append(f);uv.append(st)
    for j in range(len(rows)-1):
        for i in range(n): face(i,j)
    if kw.get('rev'):
        fs=[f[::-1] for f in fs];uv=[u[::-1] for u in uv]
    part=P(key=key,size=size,rows=rows,ts=ts,pos=pos,fs=fs,uv=uv,n=n,mat=mat,kw=kw)
    model.parts.append(part)
    tiles.setdefault(key,part)
    return part
def curl(data,n=8,p=.55,base=(0,1,0),start=None,end=None):
    # centre, transverse radius in drawing plane, radius normal to that plane
    out=[]
    for i,(x,y,z,w,h) in enumerate(data):
        tangent=unit(vec(data[min(i+1,len(data)-1)][:3])-vec(data[max(0,i-1)][:3]))
        if not i and start:tangent=vec(start)
        if i==len(data)-1 and end:tangent=vec(end)
        out.append(ring([x,y,z],unit(np.cross(base,tangent))*w,vec(base)*h,n,p))
    return out
exec(Path('models.py').read_text())
exec(Path('fit.py').read_text())
for name,M in assets.items():
    M.tris=sum(len(f)-2 for part in M.parts for f in part.fs)
    points=np.array([pt for part in M.parts for pt in part.pos])
    log(name,M.tris,M.lim,len(M.parts),'bounds',points.min(0).round(3),points.max(0).round(3))
    assert M.tris<=M.lim,name
exec(Path('paint.py').read_text())
exec(Path('stage.py').read_text())
if 'check' in args:exec(Path('check.py').read_text())
if 'roundtrip' in args:
    for M in assets.values():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(out/(M.name+'.glb')))
        instances=list(bpy.context.scene.objects)
        assert all(o.type=='MESH' for o in instances)
        assert sum(len(o.data.loop_triangles) for o in instances)==M.tris
        for o in instances:
            assert len(o.data.uv_layers)==1 and not o.data.color_attributes
            if o.name=='team':assert o.data.materials[0].name=='team'
        print('Imported',M.name,M.tris,[(o.name,list(m.name for m in o.data.materials)) for o in instances])
