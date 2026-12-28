"""Lofted rings, ruled surfaces, punched panels and Blender mesh handoff."""
import bpy,bmesh,numpy as np,os,struct,json
from mathutils import Vector
from math import *
from atlas import boxes
faces=[]
def lerp(a,b,u):
    return tuple(s+(t-s)*u for s,t in zip(a,b))
def rect(l=0,b=0,r=1,t=1):
    return [(l,b),(r,b),(r,t),(l,t)]
def face(v,tex,uv=None,lit=False):
    if uv is None:uv=rect() if len(v)==4 else [(0,0),(1,0),(.5,1)]
    if isinstance(tex,tuple):tex,sub=tex;uv=[(sub[0]+(sub[2]-sub[0])*x,sub[1]+(sub[3]-sub[1])*y) for x,y in uv]
    if tex is None:return
    assert len(v)==len(uv),tex
    faces.append(([tuple(round(float(x),6) for x in p) for p in v],tex,uv,lit))
def span(a,b,i):
    j=(i+1)%len(a)
    return [a[i],a[j],b[j],b[i]]
def strip(a,b,t,closed=True,wrap=0,v0=0,v1=1,lit=False,skip=()):
    for i in range(len(a)-int(not closed)):
        if i in skip:continue
        tex=t[i%len(t)] if isinstance(t,list) else t
        uv=rect((i%wrap)/wrap,v0,(i%wrap+1)/wrap,v1) if wrap else rect(0,v0,1,v1)
        face(span(a,b,i),tex,uv,lit)
def rail(a,b,t,**kw):
    strip(a,b,t,False,**kw)
def roofcap(loop,t):
    mnx=min(p[0] for p in loop);mxx=max(p[0] for p in loop)
    mny=min(p[1] for p in loop);mxy=max(p[1] for p in loop)
    face(loop,t,[((x-mnx)/(mxx-mnx),(y-mny)/(mxy-mny)) for x,y,z in loop])
def square(x,y,z,cx=0,cy=0):
    return [(cx+i,cy+j,z) for i,j in rect(-x,-y,x,y)]
def ring(x,y,z,b=.12,cx=0,cy=0):
    return [(cx+i,cy+j,z) for i,j in [(-x+b,-y),(x-b,-y),(x,-y+b),(x,y-b),(x-b,y),(-x+b,y),(-x,y-b),(-x,-y+b)]]
def disk(r,z,n=12,cx=0,cy=0,delta=0):
    return [(cx+r*sin(i*tau/n+delta),cy-r*cos(i*tau/n+delta),z) for i in range(n)]
def inset(v,box):
    return [lerp(lerp(v[0],v[1],u),lerp(v[3],v[2],u),w) for u,w in rect(*box)]
def shift(v,delta):
    return [tuple(a+b for a,b in zip(p,delta)) for p in v]
def punched(v,t,box,delta=None,lamp=True,trim='umber',uv=None):
    inside=inset(v,box)
    if uv is None:uv=rect()
    middle=inset(uv,box)
    for i in range(4):
        face(span(v,inside,i),t,span(uv,middle,i))
    if delta:
        inner=shift(inside,delta)
        strip(inside,inner,trim); inside=inner
    if lamp is not None:face(inside,t,middle,lamp)
    return inside
def along(v,ts):
    return [lerp(v[0],v[1],u) for u in ts],[lerp(v[3],v[2],u) for u in ts]
def panels(v,tiles,ts=None):
    if ts is None:ts=[i/len(tiles) for i in range(len(tiles)+1)]
    a,b=along(v,ts);rail(a,b,tiles)
def walls(a,b,front,side,rear,edge,ratios=None):
    for i in range(8):
        v=span(a,b,i)
        if i%2:face(v,edge)
        elif i==0:
            c,d=along(v,ratios or [0,.333,.667,1])
            for j,n in enumerate(front):
                panel=span(c,d,j)
                source=n[0] if isinstance(n,tuple) else n
                if source in ['shop','field','log']:
                    box={'field':(.305,.338,.725,.664),'shop':(.312,.35,.683,.758),'log':(.302,.36,.71,.765)}[source]
                    if isinstance(n,tuple):box=(1-box[2],box[1],1-box[0],box[3])
                    punched(panel,n,box,(0,.082,0))
                elif n=='blue':
                    punched(panel,n,(.316,.316,.675,.797),(0,.105,0),False,'rockface')
                else:face(panel,n)
        else:panels(v,rear if i==4 else side)
def bridge(a,b,t):
    # Rectangular apron: inner bevelled ring to outer four corners
    for i in range(4):
        k=2*i;j=(i+1)%4
        face([a[k],a[k+1],b[j],b[i]],t)
        face([a[k+1],a[(k+2)%8],b[j]],t)
def tip(v,p,t):
    for i in range(len(v)):face([v[i],v[(i+1)%len(v)],p],t)
def start(): faces.clear()
def build(name):
    # Stitch the sparse end loops of neighbouring charts. Insert intermediate
    # knots only where both charts actually share a geometric seam.
    coords=list(dict.fromkeys(v for poly,t,uv,l in faces for v in poly))
    points={p:i for i,p in enumerate(coords)}
    V=np.array(coords)
    def sew(poly,uv):
        loop=[];chart=[]
        for i,p in enumerate(poly):
            j=(i+1)%len(poly); q=poly[j]
            d=np.subtract(q,p); g=d@d
            if g<1e-11:continue
            f=((V-p)@d)/g
            k=np.flatnonzero((f>.00001)&(f<.99999)&(np.sum(np.square(V-p-f[:,None]*d),axis=1)<1.2e-11))
            loop.append(points[p]);chart.append(uv[i])
            for u in k[np.argsort(f[k])]:
                loop.append(int(u));chart.append(lerp(uv[i],uv[j],f[u]))
        return loop,chart
    loops=[];charts=[];lights=[]
    for poly,t,uv,lit in faces:
        loop,ch=sew(poly,uv)
        assert len(set(loop))==len(loop) and len(loop)>=3,(name,t,poly,loop)
        loops.append(loop); lights.append(int(lit))
        x,y,w,h=boxes[t]
        charts.extend([((x+.25+u*(w-.5))/1024,1-(y+.25+(1-v)*(h-.5))/1024) for u,v in ch])
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(coords,[],loops)
    mesh.update()
    layer=mesh.uv_layers.new(name='Atlas')
    layer.data.foreach_set('uv',np.array(charts,dtype='f').ravel())
    mesh.polygons.foreach_set('material_index',np.array(lights,dtype='i'))
    bm=bmesh.new();bm.from_mesh(mesh)
    # Blender tessellation retains the quads' short diagonals, handles concave gables
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    todo=set(bm.faces)
    shells=[]
    while todo:
        seed=todo.pop(); part=[seed]
        for f in part:
            for e in f.edges:
                for t in e.link_faces:
                    if t in todo:part.append(t);todo.remove(t)
        volume=sum(f.calc_area()*f.normal.dot(f.calc_center_median()-Vector((0,0,min(p[2] for p in coords)))) for f in part)
        if volume<0:bmesh.ops.reverse_faces(bm,faces=part)
        shells.append(len(part))
    faults=[e for e in bm.edges if len(e.link_faces)!=2]
    print(name,len(bm.faces),'triangles','shells',shells,'open',len(faults),'bad',sum(len(e.link_faces)>2 for e in faults),'min edge',round(min(e.calc_length() for e in bm.edges),4),'min area',min(f.calc_area() for f in bm.faces))
    with open('tmp/'+name+'.txt','w') as log:
        for e in faults:print(len(e.link_faces),*[tuple(round(x,4) for x in v.co) for v in e.verts],file=log)
        for f in bm.faces:
            if f.calc_area()<.00001:print('tiny',*[tuple(v.co) for v in f.verts],file=log)
    bm.to_mesh(mesh);bm.free();mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    write_glb(ob)
def write_glb(ob):
    # Keep an identical JPEG stream and UV layout across all exports.
    m=ob.data
    raw=bytearray()
    j=dict(asset=dict(version='2.0',generator='Windbend / Blender '+bpy.app.version_string),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],textures=[dict(source=0)],images=[],buffers=[],bufferViews=[],accessors=[])
    def payload(data):
        idx=len(j['bufferViews'])
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=len(data)))
        raw.extend(data);raw.extend(b'\0'*(-len(raw)%4))
        return idx
    def acc(vals,t):
        a=np.asarray(vals,dtype='<u2' if t=='SCALAR' else '<f4')
        d=dict(bufferView=payload(a.tobytes()),componentType=5123 if t=='SCALAR' else 5126,type=t,count=len(vals),min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
        j['accessors'].append(d)
        return len(j['accessors'])-1
    for i,n in enumerate(('hard','hard-light')):
        verts={};indices=[]
        for f in m.polygons:
            if f.material_index!=i:continue
            nx,ny,nz=f.normal
            for l in f.loop_indices:
                x,y,z=m.vertices[m.loops[l].vertex_index].co
                u,v=m.uv_layers.active.data[l].uv
                key=((x,z,-y),(nx,nz,-ny),(u,1-v))
                indices.append(verts.setdefault(key,len(verts)))
        if not indices:continue
        P,N,U=zip(*verts)
        attrs=dict(POSITION=acc(P,'VEC3'),NORMAL=acc(N,'VEC3'),TEXCOORD_0=acc(U,'VEC2'))
        j['scenes'][0]['nodes'].append(i)
        j['nodes'].append(dict(mesh=i,name=n))
        j['meshes'].append(dict(name=n,primitives=[dict(attributes=attrs,indices=acc(indices,'SCALAR'),material=i)]))
        j['materials'].append(dict(name=['solid','lit_shine'][i],pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1)))
    j['images'].append(dict(name='Windbend',mimeType='image/jpeg',bufferView=payload(open('atlas.jpg','rb').read())))
    j['buffers'].append(dict(byteLength=len(raw)))
    head=json.dumps(j,separators=(',',':')).encode();head+=b' '*(-len(head)%4)
    with open('out/'+ob.name+'.glb','wb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,28+len(head)+len(raw),len(head),b'JSON')+head+struct.pack('<I4s',len(raw),b'BIN\0')+raw)
