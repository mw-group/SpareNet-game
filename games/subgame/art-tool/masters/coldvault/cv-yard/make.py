"""Rebuild with node blender.mjs make.py . Add -- quick for contact proofs."""
import bpy, bmesh, os, sys, json, struct, subprocess, math, random
import numpy as np
from math import *
from mathutils import Vector, Matrix
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'draft' in args:args.extend(['reuse','quick'])
if 'roundtrip' in args:
    exec(compile(Path('roundtrip.py').read_text(),'roundtrip.py','exec'))
    sys.exit(0)
py='/opt/homebrew/bin/python3'
for d in ['tmp','out']:Path(d).mkdir(exist_ok=True)
def runfile(f):exec(compile(Path(f).read_text(),f,'exec'),globals())
if not (set(args)&{"reuse","layout","project","cached"} and Path('tmp/sculpt.npy').exists() and Path('tmp/uv.json').exists()):
    subprocess.run([py,'atlas.py'],check=True)
subprocess.run([py,'layouts.py'],check=True)
tiles=json.load(open('tmp/uv.json'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
matnames=['Depot','Depot_cut','Depot_shine','Depot_trim']
mats=[bpy.data.materials.new(n) for n in matnames]
for m in mats:m.use_nodes=True
spec={
'van-police':(2.10,5.4,2.5,2600),'truck-robbers':(2.10,5.6,2.3,2600),'car-wreck':(1.7,4.4,1.35,1800),
'gate':(5,.36,3,900),'fence':(3,.27,2.6,300),'booth':(1.8,1.8,2.6,1400),
'lamp':(1.5,.56,5,400),'lamp-work':(.99,.94,1.7,500),'barrier-arm':(4,.45,1.22,400),
'rock-a':(2.6,1.99,1.9,500),'rock-b':(1.8,1.28,1,400),'scrub':(1.23,1.12,1,200)}
spec={k:(*v[:3],v[3]*8) for k,v in spec.items()}
subset=set(args)&spec.keys()
stats={};high={};bakes={}
objs={}
def uv(k,u,v):
    x,y,w,h,(l,t,r,b)=tiles[k]
    U=max(0,min(1,(u-l)/(r-l)));V=max(0,min(1,(v-t)/(b-t)))
    return ((x+.6+U*(w-1.2))/4096,1-(y+.6+V*(h-1.2))/4096)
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
    n=sides(n)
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
def write_glb(me):
    # Pages are indexed once per GLB, including surfaces with separate shaders.
    paths=[p for g in layouts.pages(asset) for p in files(g)]
    G={'asset':{'version':'2.0','generator':'Blender / Yard'},'scene':0,'scenes':[{'nodes':[0]}],
       'nodes':[{'name':asset,'mesh':0}],'meshes':[{'name':asset,'primitives':[]}],
       'buffers':[{}],'bufferViews':[],'accessors':[],'materials':[],'images':[],'textures':[{'source':j} for j in range(len(paths))]}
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
    uvdata=me.uv_layers.active.data;me.calc_tangents()
    for mat in sorted(set(f.material_index for f in me.polygons)):
        lookup={};tri=[];coords=[];normals=[];st=[];tangents=[]
        for f in me.polygons:
            if f.material_index!=mat:continue

            for i in f.loop_indices:
                vi=me.loops[i].vertex_index;u,v=uvdata[i].uv
                loop=me.loops[i];N=gl(loop.normal);tang=(*gl(loop.tangent),-loop.bitangent_sign)
                key=(vi,*N,u,v,*tang)
                if key not in lookup:
                    lookup[key]=len(coords);coords.append(gl(me.vertices[vi].co));normals.append(N);st.append((u,1-v));tangents.append(tang)
                tri.append(lookup[key])
        G['meshes'][0]['primitives'].append({'attributes':{'POSITION':acc(coords,3),'NORMAL':acc(normals,3),'TANGENT':acc(tangents,4),'TEXCOORD_0':acc(st,2)},'indices':acc(tri,1),'material':len(G['materials'])})
        offset=3 if mat==3 else 0
        mm={'name':matnames[mat],'normalTexture':{'index':offset+1},'occlusionTexture':{'index':offset+2},'pbrMetallicRoughness':{'baseColorTexture':{'index':offset},'metallicRoughnessTexture':{'index':offset+2},'metallicFactor':1,'roughnessFactor':1}}
        if mat==1:mm.update(alphaMode='MASK',alphaCutoff=.45,doubleSided=True)
        if mat==2:mm.update(emissiveTexture={'index':offset},emissiveFactor=[1,1,1])
        G['materials'].append(mm)
    for file in paths:
        G['images'].append({'bufferView':chunk(file.read_bytes()),'mimeType':('image/jpeg' if file.suffix=='.jpg' else 'image/png'),'name':file.stem})
    G['buffers'][0]['byteLength']=len(data)
    j=json.dumps(G,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    Path('out/'+asset+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(j)+len(data)+28,len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)

for f in ['remap.py','geometry.py','bridge.py','baking.py','materials.py','fittings.py','yard_detail.py']:
    if Path(f).exists():runfile(f)
for HIGH in ([False] if set(args)&{'draft','layout','reuse'} else [True,False]):
    for f in ['vehicles.py','station.py','wild.py']:runfile(f)
    if HIGH and 'masters' in args:
        try:bpy.context.preferences.filepaths.file_preview_type='NONE'
        except (AttributeError,TypeError):pass
        bpy.ops.wm.save_as_mainfile(filepath=str(root/'tmp/high.blend'),copy=True)
if 'layout' in args:sys.exit()
if bakes:
    for name,v in bakes.items():np.save('tmp/'+name+'-projected',np.vstack(v))
if 'project' in args:sys.exit()
def files(g):
    stem='tmp/'+g
    return [root/(stem+'-'+kind+('.png' if kind=='base' and g=='yard' else '.jpg')) for kind in ['base','normal','orm']]
needed=sorted({g for nm in objs for g in layouts.pages(nm)})
if 'reuse' not in args or 'resolve' in args:
    # Raw page buffers are optional intermediates, never build inputs.
    cached=bool({'reuse','cached'} & set(args))
    paint=[g for g in needed if not cached or not all(Path(f'tmp/{g}-{k}.npy').exists() for k in ('base','normal','orm'))]
    if paint:subprocess.run([py,'paint.py',*paint],check=True)
    subprocess.run([py,'resolve.py',*needed],check=True)
page_mats={}
for asset,ob in objs.items():
    write_glb(ob.data)
    for mat in sorted({f.material_index for f in ob.data.polygons}):
        g=layouts.pages(asset)[int(mat==3)]
        if (g,mat) not in page_mats:
            page_mats[g,mat]=bpy.data.materials.new(g+'_'+matnames[mat])
        ob.data.materials[mat]=page_mats[g,mat]
if 'audit' in args:sys.exit()
images={}
for g in needed:
    images[g]=[bpy.data.images.load(str(p)) for p in files(g)]
    for im in images[g][1:]:im.colorspace_settings.name='Non-Color'
setup(False)
runfile('proof.py')
if 'check' in args:runfile('roundtrip.py')
