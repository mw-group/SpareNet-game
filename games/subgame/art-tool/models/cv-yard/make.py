"""Rebuild with node blender.mjs make.py . Add -- quick for contact proofs."""
import bpy, bmesh, os, sys, json, struct, subprocess, math, random
import numpy as np
from math import *
from mathutils import Vector, Matrix
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'roundtrip' in args:
    exec(compile(Path('roundtrip.py').read_text(),'roundtrip.py','exec'))
    sys.exit(0)
py='/opt/homebrew/bin/python3'
for d in ['tmp','out']:Path(d).mkdir(exist_ok=True)
subprocess.run([py,'atlas.py'],check=True)
tiles=json.load(open('tmp/uv.json'))
png=Path('tmp/yard.png').read_bytes()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
tex=bpy.data.images.load(str(root/'tmp/yard.png'))
matnames=['Depot','Depot_cut','Depot_shine']
def material(index):
    m=bpy.data.materials.new(matnames[index]);m.use_nodes=True
    t=m.node_tree;t.nodes.clear();new=t.nodes.new
    img=new('ShaderNodeTexImage');img.image=tex;img.interpolation='Linear'
    emit=new('ShaderNodeEmission');t.links.new(img.outputs[0],emit.inputs[0])
    sur=emit.outputs[0]
    if index==1:
        a=new('ShaderNodeMath');a.operation='GREATER_THAN';a.inputs[1].default_value=.45;t.links.new(img.outputs[1],a.inputs[0])
        mx=new('ShaderNodeMixShader');t.links.new(a.outputs[0],mx.inputs[0]);t.links.new(new('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]);t.links.new(sur,mx.inputs[2]);sur=mx.outputs[0]
    if index!=1:
        mix=new('ShaderNodeMixShader');t.links.new(new('ShaderNodeNewGeometry').outputs['Backfacing'],mix.inputs[0])
        t.links.new(sur,mix.inputs[1]);t.links.new(new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2]);sur=mix.outputs[0]
    t.links.new(sur,new('ShaderNodeOutputMaterial').inputs[0]);return m
mats=list(map(material,range(3)))
spec={
'van-police':(2.10,5.4,2.5,2600),'truck-robbers':(2.10,5.6,2.3,2600),'car-wreck':(1.7,4.4,1.35,1800),
'gate':(5,.36,3,900),'fence':(3,.27,2.6,300),'booth':(1.8,1.8,2.6,1400),
'lamp':(1.5,.56,5,400),'lamp-work':(.99,.94,1.7,500),'barrier-arm':(4,.45,1.22,400),
'rock-a':(2.6,1.99,1.9,500),'rock-b':(1.8,1.28,1,400),'scrub':(1.23,1.12,1,200)}
stats={}
objs={}
def uv(k,u,v):
    x,y,w,h,(l,t,r,b)=tiles[k]
    U=max(0,min(1,(u-l)/(r-l)));V=max(0,min(1,(v-t)/(b-t)))
    return ((x+.6+U*(w-1.2))/1024,1-(y+.6+V*(h-1.2))/1024)
def rect(k,*coords):
    l,t,r,b=coords or tiles[k][4]
    return [uv(k,x,y) for x,y in [(l,t),(r,t),(r,b),(l,b)]]
def begin(name):
    global vs,fs,ids,uvs,idx,asset,T
    asset=name;vs=[];fs=[];ids=[];uvs=[];idx={};T=lambda p:p
def vert(v):
    p=tuple(round(float(a),6) for a in T(v))
    if p not in idx:idx[p]=len(vs);vs.append(p)
    return idx[p]
def face(pts,k='tar',st=None,m=0):
    if isinstance(k,tuple):k,*bounds=k;st=rect(k,*bounds)
    if st is None:
        if len(pts)==4:st=rect(k)
        else:
            l,t,r,b=tiles[k][4]
            st=[uv(k,l+(r-l)*(.5+.47*cos(tau*i/len(pts))),t+(b-t)*(.5+.47*sin(tau*i/len(pts)))) for i in range(len(pts))]
    ids0=[];tex0=[]
    for p,c in zip(pts,st,strict=True):
        n=vert(p)
        if n not in ids0:ids0.append(n);tex0.append(c)
    if len(ids0)>=3:fs.append(ids0);uvs.extend(tex0);ids.append(m)
def proj(pts,k,fn=None,m=0):
    face(pts,k,[uv(k,*(fn(p) if fn else (p[1],p[2]))) for p in pts],m)
def band(a,b,k='trim',closed=True,split=False):
    n=len(a);assert len(b)==n
    for i in range(n if closed else n-1):
        j=(i+1)%n
        f=[a[i],a[j],b[j],b[i]]
        if callable(k):k(f,i)
        elif split:face(f,k,rect(k,i/n,0,(i+1)/n,1))
        else:face(f,k)
def swap(p,u):return (u,p[1],p[2])
def interp(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def rod(a,b,r,k='iron',n=8,cap=(True,True),r2=None):
    d=(Vector(b)-Vector(a)).normalized();u=d.orthogonal().normalized();v=d.cross(u)
    rings=[[Vector(p)+(u*cos(i*tau/n)+v*sin(i*tau/n))*rad for i in range(n)] for p,rad in [(a,r),(b,r2 or r)]]
    band(*rings,k,split=isinstance(k,str) and tiles[k][4]==[0,0,1,1])
    for c,F in zip(cap,rings):
        if c:face(F,'tar')
def ring(x,y,z,w,d,c):
    return [(x+u,y+v,z) for u,v in [(-w+c,-d),(w-c,-d),(w,-d+c),(w,d-c),(w-c,d),(-w+c,d),(-w,d-c),(-w,-d+c)]]
def levels(rings,ks,bottom='tar',top='iron'):
    if bottom:face(rings[0],bottom)
    for a,b,k in zip(rings[:-1],rings[1:],ks,strict=True):band(a,b,k)
    if top:face(rings[-1],top)
def finish():
    # Split shared edges where two panels meet midway along a longer seam.
    if asset in ('van-police','truck-robbers','car-wreck','booth'):
        V=np.array(vs)
        tex=iter(uvs.copy());uvs.clear()
        for idx0,f in enumerate(fs):
            F=[];coords=[next(tex) for _ in f]
            for i,a in enumerate(f):
                b=f[(i+1)%len(f)];u=coords[i];v=coords[(i+1)%len(f)]
                F.append(a);uvs.append(u)
                d=V[b]-V[a];t=(V-V[a])@d/(d@d)
                match=np.flatnonzero((t>1.e-5)&(t<.99999)&(np.linalg.norm((V-V[a])-t[:,None]*d,axis=1)<1.e-5))
                for j in sorted(match,key=lambda j:t[j]):
                    if j not in f:F.append(j);uvs.append(interp(u,v,t[j]))
            fs[idx0]=F
    dims=spec[asset][:3]
    verts=np.array(vs);lo=verts.min(0);hi=verts.max(0)
    verts=(verts-[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])*dims/(hi-lo)
    me=bpy.data.meshes.new(asset)
    me.from_pydata(verts.tolist(),[],fs)
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('material_index',np.array(ids,dtype=np.int32))
    me.uv_layers.new().data.foreach_set("uv",np.array(uvs,dtype='f').ravel())
    bm=bmesh.new();bm.from_mesh(me)
    for e in bm.edges:
        if len(e.link_faces)>2:print('multiple',asset,*[vs[v.index] for v in e.verts])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    for e in bm.edges:
        if len(e.link_faces)>2:print('overconnected',asset,*[vs[v.index] for v in e.verts])
    inspect(bm,vs,asset)
    small=[f for f in bm.faces if f.calc_area()<1.e-9]
    if small:print(asset,'slivers',len(small),[[tuple(round(a,3) for a in v.co) for v in f.verts] for f in small[:3]])
    todo=set(bm.verts);sizes=[]
    while todo:
        q=[todo.pop()];n=1
        while q:
            v=q.pop()
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in todo:q.append(w);todo.remove(w);n+=1
        sizes.append(n)
    print(asset,len(bm.faces),'/',spec[asset][3],'shells',len(sizes),'open',sum(1 for e in bm.edges if e.is_boundary),'multi',sum(1 for e in bm.edges if len(e.link_faces)>2))
    bm.to_mesh(me);bm.free();me.update()
    ob=bpy.data.objects.new(asset,me);scene.collection.objects.link(ob)
    objs[asset]=ob;stats[asset]=[len(me.polygons),len(sizes),dims,spec[asset][3]]
    write_glb(me)
def write_glb(me):
    # preserve exact common texture bytes, one draw per used surface type
    G={'asset':{'version':'2.0','generator':'Blender / Yard'},'extensionsUsed':['KHR_materials_unlit'],'scene':0,'scenes':[{'nodes':[0]}],
       'nodes':[{'name':asset,'mesh':0}],'meshes':[{'name':asset,'primitives':[]}],
       'buffers':[{}],'bufferViews':[],'accessors':[],'materials':[],'images':[],'textures':[{'source':0}]}
    data=bytearray()
    def chunk(raw):
        G['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':len(raw)})
        data.extend(raw);data.extend(bytes(-len(data)%4));return len(G['bufferViews'])-1
    def acc(a,size):
        a=np.array(a,dtype='<f4' if size>1 else '<u2')
        ac={'bufferView':chunk(a.tobytes()),'componentType':5126 if size>1 else 5123,'count':len(a),'type':('VEC'+str(size)) if size>1 else 'SCALAR'}
        if size==3:ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        G['accessors'].append(ac);return len(G['accessors'])-1
    def gl(v):return (v.x,v.z,-v.y)
    uvdata=me.uv_layers.active.data
    for mat in sorted(set(f.material_index for f in me.polygons)):
        lookup={};tri=[];coords=[];normals=[];st=[]
        for f in me.polygons:
            if f.material_index!=mat:continue
            N=gl(f.normal)
            for i in f.loop_indices:
                vi=me.loops[i].vertex_index;u,v=uvdata[i].uv
                key=(vi,*N,u,v)
                if key not in lookup:
                    lookup[key]=len(coords);coords.append(gl(me.vertices[vi].co));normals.append(N);st.append((u,1-v))
                tri.append(lookup[key])
        G['meshes'][0]['primitives'].append({'attributes':{'POSITION':acc(coords,3),'NORMAL':acc(normals,3),'TEXCOORD_0':acc(st,2)},'indices':acc(tri,1),'material':len(G['materials'])})
        mm={'name':matnames[mat],'extensions':{'KHR_materials_unlit':{}},'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}}
        if mat==1:mm.update(alphaMode='MASK',alphaCutoff=.45,doubleSided=True)
        G['materials'].append(mm)
    G['images'].append({'bufferView':chunk(png),'mimeType':'image/png','name':'Depot'})
    G['buffers'][0]['byteLength']=len(data)
    j=json.dumps(G,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    Path('out/'+asset+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(j)+len(data)+28,len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
def runfile(f):exec(compile(Path(f).read_text(),f,'exec'),globals())
for f in ['geometry.py','vehicles.py','station.py','wild.py','proof.py']:
    if Path(f).exists():runfile(f)
