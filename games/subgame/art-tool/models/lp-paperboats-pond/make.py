import bpy, sys, os, math, json
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import numpy as np
print(root,sys.argv,sys.version,np.__version__,bpy.app.version)
import struct
from inspect_glb import read, names
from paint import atlas
import models
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
limits=dict(zip(names,[1020,1210,540,1110,1110,2930,680,660]))
def encode():
    path=str(root/'tmp/pond.jpg')
    im=bpy.data.images.new('Pond',1024,1024,alpha=False,float_buffer=False)
    values=np.ones((1024,1024,4),np.float32)
    values[:,:,:3]=atlas()
    im.pixels.foreach_set(values.ravel())
    im.file_format='JPEG'
    im.filepath_raw=path
    im.save(quality=98)
    bpy.data.images.remove(im)
    return Path(path).read_bytes()
def pack(name,objects,ref,tex):
    # Store Blender's triangulated loop data directly, keeping the original names
    # and exactly the same JPEG bitstream even when material slots differ.
    buf=bytearray()
    j={'asset':{'version':'2.0','generator':'Blender 5.1 / Paperboats Pond'},'scene':0,'scenes':[{'nodes':list(range(len(objects)))}],
       'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'materials':[],'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]}
    def view(data):
        while len(buf)%4:buf.append(0)
        j['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':len(data)})
        buf.extend(data)
        return len(j['bufferViews'])-1
    def acc(x,ty='VEC3',bounds=False):
        i=ty=='SCALAR'
        a=np.asarray(x,dtype='<u2' if i else '<f4')
        obj={'bufferView':view(a.tobytes()),'componentType':5123 if i else 5126,'count':len(a),'type':ty}
        if bounds:obj.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        j['accessors'].append(obj)
        return len(j['accessors'])-1
    for m in ref['materials']:
        j['materials'].append({'name':m['name'],'doubleSided':True,'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.8,'baseColorTexture':{'index':0}}})
    def gl(v):return (v[0],v[2],-v[1])
    count=0
    for k,ob in enumerate(objects):
        me=ob.data
        rows={}
        faces=[]
        for t in me.loop_triangles:
            for i in t.loops:
                loop=me.loops[i]
                idx=loop.vertex_index
                x,y=me.uv_layers.active.data[i].uv
                row=(gl(me.vertices[idx].co),gl(me.vertices[idx].normal),(x,1-y))
                faces.append(rows.setdefault(row,len(rows)))
        pos,nor,u=zip(*rows)
        p={'attributes':{'POSITION':acc(pos,bounds=True),'NORMAL':acc(nor),'TEXCOORD_0':acc(u,'VEC2')},'indices':acc(faces,'SCALAR'),'material':ref['meshes'][k]['primitives'][0]['material']}
        j['meshes'].append({'name':ob.name,'primitives':[p]})
        j['nodes'].append({'mesh':k,'name':ob.name})
        count+=len(faces)//3
    print(name,count,'/',limits[name],flush=True)
    assert count<=limits[name]
    j['images']=[{'name':'pond','mimeType':'image/jpeg','bufferView':view(tex)}]
    j['buffers']=[{'byteLength':len(buf)}]
    def chunk(data,tag,pad):
        data+=pad*(-len(data)%4)
        return struct.pack('<I4s',len(data),tag)+data
    data=chunk(json.dumps(j,separators=(',',':')).encode(),'JSON'.encode(),b' ')+chunk(buf,b'BIN\0',b'\0')
    Path('out',name+'.glb').write_bytes(struct.pack('<4sII',b'glTF',2,len(data)+12)+data)
def build(name,tex):
    ref,obs,_=read('refs/'+name+'.glb')
    nets=getattr(models,{'padFlower':'flower'}.get(name,name))()
    assert [o.name for o in nets]==list(obs)
    objects=[]
    seam={}
    for o in nets[::-1]:
        old=o.p
        v=obs[o.name][0]['POSITION'][:,[0,2,1]]*[1,-1,1]
        o.fit(v.min(0),v.max(0))
        if name=='lantern':
            if o.name=='hard-light':seam={tuple(k):p for k,p in zip(old,o.p)}
            else:o.p=[seam.get(tuple(k),p) for k,p in zip(old,o.p)]
    if name=='rock':
        # Match the inner edge of the foam to the actual waterline of the stone.
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector
        a,b=nets
        tree=BVHTree.FromPolygons(a.p,a.faces)
        for k in range(32):
            v=Vector(b.p[k])
            v.z=0
            v.normalize()
            loc,normal,idx,d=tree.ray_cast(v*2+Vector((0,0,.022)),-v)
            inside=2-d+.026
            for da in (-.093,-.061,.061,.093):
                u=Vector((v.x*math.cos(da)-v.y*math.sin(da),v.y*math.cos(da)+v.x*math.sin(da),0))
                for h in (.012,.032):
                    d=tree.ray_cast(u*2+Vector((0,0,h)),-u)[3]
                    inside=max(inside,(2-d)*math.cos(da)+.024)
            r=np.linalg.norm(b.p[64+k][:2])
            for j,t in [(0,0),(128,0),(96,.63)]:
                b.p[j+k][:2]=np.array(v[:2])*(inside*(1-t)+t*r)
    for o in nets:
        me=bpy.data.meshes.new(o.name)
        me.from_pydata(o.p,[],o.faces)
        uv=me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv',np.array([c for lst in o.uvs for c in lst],dtype=np.float32).ravel())
        for p in me.polygons:p.use_smooth=True
        assert not me.validate(verbose=True)
        me.update()
        me.calc_loop_triangles()
        ob=bpy.data.objects.new(o.name,me)
        bpy.context.collection.objects.link(ob)
        objects.append(ob)
    pack(name,objects,ref,tex)
    for ob in objects:
        me=ob.data
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(me)
bpy.ops.wm.read_factory_settings(use_empty=True)
if 'render' not in args:
    tex=encode()
    for n in names:
        if n in args or not set(names).intersection(args):
            build(n,tex)
if 'qa' in args or not set(names+['render']).intersection(args):
    import qa
    qa.compare(limits)
if 'render' in args or not set(names+['qa']).intersection(args):
    import gallery
    gallery.layout()
    if 'proof' in args:gallery.review()
if 'import-test' in args:
    for n in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(root/'out'/(n+'.glb')))
        expected=read('refs/'+n+'.glb')[1]
        objects=list(bpy.context.scene.objects)
        assert {o.name for o in objects}==set(expected)
        for obj in objects:
            assert obj.type=='MESH' and obj.data.uv_layers.active
            assert obj.active_material.name==expected[obj.name][2]
            assert not obj.data.color_attributes and not obj.data.shape_keys
            tex=[k.image for k in obj.active_material.node_tree.nodes if k.type=='TEX_IMAGE']
            assert len(tex)==1 and tuple(tex[0].size)==(1024,1024)
            assert np.allclose(np.array(obj.matrix_world),np.eye(4))
        print('Reopened',n,sum(len(o.data.polygons) for o in objects))
