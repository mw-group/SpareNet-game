"""Run with node blender.mjs make.py  (optional 'review' makes a turn sheet as well)."""
import sys, time, struct, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import bpy
import numpy as np
from mathutils import Vector, Matrix
import math
from math import radians
from checks import check_contact,check_crossings,check_spacing
from shape import make, X,Y,Z
tic=time.monotonic()
out=ROOT/'out';tmp=ROOT/'tmp'
out.mkdir(exist_ok=True);tmp.mkdir(exist_ok=True)
source=(ROOT/'refs/parts.jpg').read_bytes()
digest=lambda b:hashlib.sha256(b).hexdigest()
def log(*a):print('%.2f'%(time.monotonic()-tic),*a,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def obj(name,m):
    o=bpy.data.objects.new(name,m)
    sc.collection.objects.link(o)
    return o

def mesh(name,v,f,uv=None,mat=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in v],[],f)
    if uv is not None:
        layer=me.uv_layers.new(name='UVMap')
        for t,w in zip(me.polygons,uv):
            for j,(x,y) in zip(t.loop_indices,w):
                layer.data[j].uv=(x/1024,1-y/1024)
    if mat:me.materials.append(mat)
    me.update()
    return me

def export(path,ob):
    # Deterministic glTF export. Explicitly reuse the source bytes, even the EXIF/JFIF header.
    me=ob.data
    pp=[];uv=[];nn=[];ff=[]; idx={}
    for t in me.polygons:
        for j in t.loop_indices:
            coord=me.vertices[me.loops[j].vertex_index].co
            x,y,z=coord
            u,v=me.uv_layers.active.data[j].uv
            nx,ny,nz=t.normal
            key=(x,y,z,u,v,nx,ny,nz)
            if key not in idx:
                idx[key]=len(pp)
                pp.append((x,z,-y));nn.append((nx,nz,-ny));uv.append((u,1-v))
            ff.append(idx[key])
    views=[];acc=[];bin=bytearray()
    def pad():
        bin.extend(bytes(-len(bin)%4))
    def view(data):
        pad()
        views.append(dict(buffer=0,byteOffset=len(bin),byteLength=len(data)))
        bin.extend(data)
        return len(views)-1
    for values,typ in [(pp,'VEC3'),(nn,'VEC3'),(uv,'VEC2'),(ff,'SCALAR')]:
        ind=typ=='SCALAR'
        a=np.array(values,dtype='<u2' if ind else '<f4')
        acc.append(dict(bufferView=view(a.tobytes()),componentType=5123 if ind else 5126,
                    count=len(values),type=typ,min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist()))
    vi=view(source);pad()
    doc=dict(asset=dict(version='2.0',generator='Steelyard | Blender '+bpy.app.version_string),
        scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='hard')],
        meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],
        materials=[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),
            metallicFactor=0.0,roughnessFactor=1.0))],
        images=[dict(name='parts',bufferView=vi,mimeType='image/jpeg')],textures=[dict(source=0)],
        accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(bin))])
    raw=json.dumps(doc,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    path.write_bytes(struct.pack('<4s4I',b'glTF',2,len(bin)+len(raw)+28,len(raw),0x4e4f534a)+raw+
        struct.pack('<I4s',len(bin),b'BIN\0')+bin)

def inspect(path,shape):
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+n])
    def bytesat(i):
        v=doc['bufferViews'][i];start=n+28+v['byteOffset']
        return data[start:start+v['byteLength']]
    image=bytesat(doc['images'][0]['bufferView'])
    assert image==source
    log(path.name,'SHA-256',digest(image))
    f=np.frombuffer(bytesat(3),'<u2').reshape(-1,3)
    p=np.frombuffer(bytesat(0),'<f4').reshape(-1,3)[:,[0,2,1]]*[1,-1,1]
    w=np.frombuffer(bytesat(2),'<f4').reshape(-1,2)[f]*1024.
    np.testing.assert_allclose(w,shape.uv,atol=.00015)
    xyz=p[f]
    assert p[:,2].min()>=-1e-6
    assert np.allclose(p[p[:,0].argmax()],[1.05,0,.50],atol=1e-6)
    check_crossings(xyz)
    gap=check_spacing(w)
    hanging=check_contact(xyz,shape.parts)
    log('UV island gap %.2f px, ground clearance %.2f mm'%(gap,hanging*1000))
    assert np.all((w>0)&(w<1024))
    uv=w[:,1:]-w[:,:1]
    abc=xyz[:,1:]-xyz[:,:1]
    scales=1/np.linalg.svd(np.linalg.inv(uv)@abc,compute_uv=False)
    assert scales.min()>=100 and scales.max()<=300 and max(scales[:,1]/scales[:,0])<=1.50
    keys,inv=np.unique(p,axis=0,return_inverse=True)
    topo=inv[f]
    edges={};heads=list(range(len(keys)))
    def parent(i):
        while heads[i]!=i:i=heads[i]
        return i
    for face in topo:
        for i,j in zip(face,np.roll(face,-1)):
            assert (i,j) not in edges
            edges[i,j]=1
            heads[parent(i)]=parent(j)
    shells=len(set(map(parent,range(len(keys)))))
    open_edges=[(i,j) for i,j in edges if (j,i) not in edges]
    assert all(keys[i,2]==keys[j,2]==0 for i,j in open_edges)
    assert len(f)<=(40 if shape.far else 180) and (not shape.far or not open_edges)
    log('triangles',len(f),'shells',shells,'ground boundary',len(open_edges),'extent',np.ptp(p,axis=0),'density',scales.min(),scales.max(),'stretch',max(scales[:,1]/scales[:,0]))
    assert shells==3
    return len(f),shells,hanging
def load():
    result=[];stats=[]
    for far in (False,True):
        shape=make(far)
        path=out/('sw-find-pole'+('-far' if far else '')+'.glb')
        m=mesh('hard',shape.xyz,shape.faces,shape.uv)
        ob=obj('hard',m)
        export(path,ob)
        stats.append(inspect(path,shape))
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(m)
        # The only meshes made available for proof rendering are Blender's imports from disk.
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(path),import_pack_images=True)
        ob=next(x for x in bpy.context.selected_objects if x.type=='MESH')
        me=ob.data
        assert len(me.polygons)==len(shape.faces)
        assert max(abs(ob.matrix_world[i][i]-1) for i in range(4))<1e-5
        mat=me.materials[0]
        tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
        mat.node_tree.nodes.active=tex
        assert list(tex.image.size)==[1024,1024]
        result.append(me)
        bpy.data.objects.remove(ob,do_unlink=True)
    return result,stats
models,stats=load()
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading
sh.light='FLAT';sh.color_type='TEXTURE'
sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False
sh.show_object_outline=False
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.display.render_aa='16'
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.film_transparent=False
def srgb(rgb):
    return [((v/255+.055)/1.055)**2.4 if v>10 else v/3294.6 for v in rgb]
paper=(233,229,216)
sc.world=bpy.data.worlds.new('Proof')
sc.world.color=srgb(paper)
sh.background_type='WORLD'
def clear():
    for ob in list(sc.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
def render(filename,w,h):
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(filename)
    bpy.ops.render.render(write_still=True)
    log(filename.name)
    clear()
def camera(w):
    data=bpy.data.cameras.new('Proof')
    data.type='ORTHO';data.ortho_scale=w
    ob=obj('Proof',data)
    ob.location=(0,0,3500)
    data.clip_end=9000;data.clip_start=1
    sc.camera=ob
    return ob
def put(i,x,y,az,el,pixels):
    me=models[i]
    ob=obj('View',me)
    a=radians(az);e=radians(el)
    M=Matrix.Rotation(e-math.pi/2,4,'X')@Matrix.Rotation(a,4,'Z')
    M=M@Matrix.Scale(pixels,4)
    v=np.array([M@v.co for v in me.vertices])
    off=(v.max(0)+v.min(0))/2
    ob.matrix_world=Matrix.Translation(Vector((x,y,0))-Vector(off))@M
def review():
    camera(1800)
    for i,(a,b) in enumerate([(0,8),(180,24),(34,34),(-54,38),(88,17),(-90,22),(0,65),(180,8)]):
        put(int(i>5),-450+900*(i%2),630-420*(i//2),a,b,[380,380,411,468,523,500,383,380][i])
    render(tmp/'review.png',1800,1680)
log('reimported')
if 'review' in sys.argv:review()
from proof import sheet
sheet(globals())
(out/'notes.md').write_text(f"""# The steelyard

| File | Triangles | Loose shells | Weight clearance |
| --- | ---: | ---: | ---: |
| sw-find-pole.glb | {stats[0][0]} | {stats[0][1]} | {stats[0][2]*1000:.1f} mm |
| sw-find-pole-far.glb | {stats[1][0]} | {stats[1][1]} | {stats[1][2]*1000:.1f} mm |

The wrap, loose end and point share the shaft surface. The other shells are the hanging weight and the stone rest. Only the close rest omits its floor face. All three far shells are closed.

Both files use one hard mesh and one set material. The original 1024 × 1024 JPEG and the two embedded images match byte for byte. All three SHA-256 checks gave `{digest(source)}`.

The sheet uses flat, unlit renders of both GLBs imported back into Blender. The camera is 2 m high, with an 18 mm lens at 4 m and a 26.5 mm lens at 12 m on a 36 mm sensor.

**Weakest view** — End-on at 12 m on pale slabs, the shaft foreshortens into the stone. The far mesh keeps the pale wrap and the marked weight but loses the loose cloth end, red tie and open ring.

Rebuild with `node blender.mjs make.py` from the project folder.
""",encoding='utf8')
