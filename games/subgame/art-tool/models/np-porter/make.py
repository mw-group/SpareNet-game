# Rebuild with node blender.mjs make.py. The two painted model sheets are source art.
import bpy, bmesh, os, sys, numpy as np, math, json, struct
from mathutils import Vector, Matrix, Quaternion, Euler
from math import sin, cos, pi, sqrt, atan2, acos, radians, exp
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
(base/'tmp').mkdir(exist_ok=True)
(base/'out').mkdir(exist_ok=True)
def include(name):
    exec(compile((base/name).read_text(),name,'exec'),globals())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.view_settings.view_transform='Standard'
S=.00174
V=[]; W=[]; F=[]; charts=[]
def vert(p,w):
    V.append(p)
    W.append(w)
    return len(V)-1
def xyz(p):
    x,y,h=p
    return (x*S,y*S,(1008-h)*S)
def weight(*a):
    r={k:v for k,v in zip(a[::2],a[1::2]) if v>1e-6}
    return {k:v/sum(r.values()) for k,v in r.items()}
def mixbone(a,b,t):
    t=max(0,min(t,1))
    return weight(a,1-t,b,t)
def torw(h):
    if h<245: return mixbone('chest','neck',.18*(245-h)/60)
    if h<379:return mixbone('chest','spine',(h-266)/113)
    return mixbone('spine','hips',(h-379)/154)
def suffix(s):return '.L' if s>0 else '.R'
rect={
 'face':(6,6,572,344),'coat':(590,6,428,344),
 'leg1':(6,362,254,447),'leg-1':(272,362,254,447),
 'boot1':(6,821,254,197),'boot-1':(272,821,254,197),
 'arm1':(538,362,234,348),'arm-1':(784,362,234,348),
 'hand1':(538,722,234,151),'hand-1':(784,722,234,151),
 'crown':(538,886,128,132),'sole1':(678,886,143,60),'sole-1':(678,958,143,60),
 'thumb1':(833,886,86,132),'thumb-1':(931,886,86,132)}
def triangle(k, ids, coords):
    x,y,w,h=rect[k]
    F.append(ids)
    charts.append((k,[(x+w*i,y+h*j) for i,j in coords]))
def shift(v,n):
    i=n%len(v)
    return v[i:]+v[:i]
def band(k,a,b,v1,v2,skip=(),ua=None,ub=None):
    n=len(a);m=len(b)
    if ua is None:ua=[i/n for i in range(n+1)]
    if ub is None:ub=[i/m for i in range(m+1)]
    i=j=0
    while i<n or j<m:
        u=ua[i];t=ub[j]
        if i<n and (j==m or ua[i+1] < ub[j+1]-1e-6 or (abs(ua[i+1]-ub[j+1])<1e-6 and math.dist(V[a[(i+1)%n]],V[b[j%m]])<math.dist(V[a[i%n]],V[b[(j+1)%m]]))):
            if i not in skip:
                triangle(k,(a[i%n],a[(i+1)%n],b[j%m]),[(u,v1),(ua[i+1],v1),(t,v2)])
            i+=1
        else:
            if j not in skip:
                triangle(k,(a[i%n],b[(j+1)%m],b[j%m]),[(u,v1),(ub[j+1],v2),(t,v2)])
            j+=1
def cap(k,a,mid,func):
    for i,p in enumerate(a):
        q=a[(i+1)%len(a)]
        triangle(k,(p,q,mid),[func(V[j]) for j in (p,q,mid)])
def pinch(k,a,v,mid):
    n=len(a)
    for i,p in enumerate(a):
        triangle(k,(p,a[(i+1)%n],mid),[(i/n,v),((i+1)/n,v),((i+.5)/n,1)])
def circ(n,f,t0=0):
    return [f(t0+2*pi*i/n,i) for i in range(n)]
def sp(x,p):return math.copysign(abs(x)**p,x)
def total(name):print(name,len(V),len(F))
include('tailor.py')
include('sculpt.py')
total("completed")
mesh=bpy.data.meshes.new('body')
mesh.from_pydata([xyz(p) for p in V],[],F)
mesh.update()
uv=mesh.uv_layers.new(name='Paint')
for poly,(_,uvs) in zip(mesh.polygons,charts):
    for i,(u,v) in zip(poly.loop_indices,uvs):
        uv.data[i].uv=(u/1024,1-v/1024)
bm=bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
print('non-manifold edges',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume(signed=True))
assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
bm.to_mesh(mesh)
bm.free()
mesh.update()
for p in mesh.polygons:p.use_smooth=True
body=bpy.data.objects.new('body',mesh)
scene.collection.objects.link(body)
def active(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
active(body)
include('paint.py')
if Path('performance.py').exists() and 'test' not in args:include('performance.py')
include('stage.py')
