# Build Rin from tailored cross sections. All pattern dimensions below in mm.
import os, sys, math, bpy, bmesh, numpy as np
from math import pi, sin, cos, sqrt
from mathutils import Vector, Matrix, Quaternion
from collections import defaultdict, Counter
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
def runpart(f):
    exec(compile(open(f).read(),f,'exec'),globals())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def sat(v):return min(1,max(0,v))
def smooth(t):
    t=sat(t);return t*t*(3-2*t)
def lerp(x,y,t):return x+(y-x)*t
def mix(a,b,t):
    if isinstance(a,str):a={a:1}
    if isinstance(b,str):b={b:1}
    return {k:lerp(a.get(k,0),b.get(k,0),sat(t)) for k in a.keys()|b.keys()}
def stepweights(t,knots):
    for (a,b),(c,d) in zip(knots,knots[1:]):
        if t<=c:return mix(b,d,(t-a)/(c-a))
    return knots[-1][1]
def spow(x,p):return math.copysign(abs(x)**p,x)
def side(s):return "L" if s>0 else "R"
V=[]; W=[]; F=[]; UV=[]; tag=[]; lights=[]; tiles={}
def vtx(x,y,z,w):
    if isinstance(w,str):w={w:1}
    w=sorted(((k,v) for k,v in w.items() if v>.0001),key=lambda i:-i[1])[:4]
    total=sum(i for k,i in w)
    V.append((x,y,z));W.append({k:i/total for k,i in w});return len(V)-1
def tile(key,w,h):
    global cur
    cur=key
    tiles[key]=(w,h)
def face(verts,uv,l=0):
    F.append(verts); UV.append(uv); tag.append(cur);lights.append(l)
def band(a,b,y0,y1,lit=(),skip=(),u=None,open=False):
    n=len(a)-int(open)
    assert len(a)==len(b),(cur,len(a),len(b))
    u=u if u is not None else [i/n for i in range(n+1)]
    for i in range(n):
        if i in skip:continue
        j=(i+1)%len(a)
        face((a[i],a[j],b[j],b[i]),((u[i],y0),(u[i+1],y0),(u[i+1],y1),(u[i],y1)),int(i in lit))
def cap(a,b,cy=.5):
    for i in range(len(a)):
        j=(i+1)%len(a)
        def pos(i):
            t=2*pi*i/len(a);return (.5+.497*sin(t),cy-.497*cos(t))
        face((a[i],a[j],b),(pos(i),pos(j),(.5,cy)))
def rot(a,n):return a[n:]+a[:n]
def wrap(a,i,j):return [a[k%len(a)] for k in range(i,j+1)]
def ringjoin(a,b,y0,y1):
    # join two circles with different sampling densities
    n,m=len(a),len(b)
    i=j=0
    while i<n or j<m:
        x=(i+1)*m;z=(j+1)*n
        vi=[a[i%n]];uv=[(i/n,y0)]
        if x<=z:
            i+=1; vi.append(a[i%n]);uv.append((i/n,y0))
        if z<=x:
            vi.append(b[(j+1)%m]);uv.append(((j+1)/m,y1))
        vi.append(b[j%m]);uv.append((j/m,y1))
        if z<=x:j+=1
        face(tuple(vi),tuple(uv))
runpart('pattern.py')
runpart('head.py')
print(len(V),'verts',sum(len(f)-2 for f in F),'triangles',len(tiles),'charts',sum(w*h for w,h in tiles.values()))
me=bpy.data.meshes.new('body')
me.from_pydata(np.array(V)*.001,[],F);me.update()
obj=bpy.data.objects.new('body',me); sc.collection.objects.link(obj)
bm=bmesh.new();bm.from_mesh(me)
print('boundary',sum(e.is_boundary for e in bm.edges),'nonmanifold',sum(not e.is_manifold for e in bm.edges),'loose',sum(not v.link_faces for v in bm.verts))
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bm.to_mesh(me);bm.free();me.update()
if 'separate' not in sys.argv: runpart('sculpt.py');runpart('clean.py')
for p in me.polygons:p.use_smooth=True
if 'count' in sys.argv:quit()
runpart('paint.py')
runpart('rig.py')
if 'check' in sys.argv:
    runpart('check.py')
    if 'look' not in sys.argv:quit()
if 'fast' not in sys.argv:runpart('export.py')
runpart('show.py')
if 'fast' not in sys.argv:runpart('notes.py')
