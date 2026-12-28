"""Build the Blender mesh, then serialise its corners with indexed seams.
Avoid per-file colour conversion and re-encoding the common JPEG."""
from assets import *
import bpy
from flora import design
from paint import atlas
from check import probe
def jpeg():
    s=bpy.context.scene
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.render.image_settings.file_format='JPEG'
    s.render.image_settings.quality=98
    s.render.image_settings.color_mode='RGB'
    c=atlas()
    rgba=np.ones((1024,1024,4),np.float32)
    rgba[:,:,:3]=linear(c)
    tex=bpy.data.images.new('Orchard',1024,1024,alpha=False,float_buffer=True)
    tex.pixels.foreach_set(rgba.ravel())
    tex.update()
    path=root/'tmp'/'island.jpg'
    tex.save_render(str(path),scene=s)
    return path.read_bytes()
def meshdata(model):
    mesh=bpy.data.meshes.new('hard')
    mesh.from_pydata(model.v.tolist(),[],model.tri.tolist())
    uv=mesh.uv_layers.new(name='Atlas')
    uv.data.foreach_set('uv',model.uv.astype('f').ravel())
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),bool))
    mesh.update()
    assert not mesh.validate(verbose=True)
    return mesh

def save(mesh,jpg,name):
    points=[];normals=[];coords=[];indices=[];cache={}
    for loop in mesh.loops:
        i=loop.vertex_index
        u,v=mesh.uv_layers.active.data[loop.index].uv
        key=(i,u,v)
        if key not in cache:
            cache[key]=len(points)
            p=mesh.vertices[i].co
            n=mesh.vertices[i].normal
            points.append((p.x,p.z,-p.y))
            normals.append((n.x,n.z,-n.y))
            coords.append((u,1-v))
        indices.append(cache[key])
    views=[];acc=[];buf=bytearray()
    def blob(b):
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)))
        buf.extend(b);buf.extend(b'\0'*(-len(buf)%4))
        return len(views)-1
    for items,kind in [(points,'VEC3'),(normals,'VEC3'),(coords,'VEC2'),(indices,'SCALAR')]:
        ind=kind=='SCALAR'
        a=np.array(items,dtype='<u2' if ind else '<f4')
        z=dict(bufferView=blob(a.tobytes()),componentType=5123 if ind else 5126,count=len(a),type=kind)
        views[-1]['target']=34963 if ind else 34962
        if not acc:z.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(z)
    im=blob(jpg)
    j=dict(asset=dict(version='2.0',generator='Blender 5.1 / Island flora'),
           extensionsUsed=['KHR_materials_unlit'],
           scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],
           meshes=[dict(name=mesh.name,primitives=[dict(indices=3,material=0,attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2))])],
           materials=[dict(name='solid',doubleSided=True,extensions=dict(KHR_materials_unlit={}),
              pbrMetallicRoughness=dict(metallicFactor=0.0,roughnessFactor=1.0,baseColorTexture=dict(index=0)))],
           textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
           images=[dict(name='Orchard',bufferView=im,mimeType='image/jpeg')],
           accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(buf))])
    meta=json.dumps(j,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,len(meta)+28+len(buf),len(meta),b'JSON')+meta+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    (root/'out'/(name+'.glb')).write_bytes(data)

def build(repaint=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    jpg=jpeg() if repaint else (root/'tmp'/'island.jpg').read_bytes()
    for name in names:
        s=design(name)
        mesh=meshdata(s)
        save(mesh,jpg,name)
        bpy.data.meshes.remove(mesh)
        f=GLB(name,'out')
        print(name,end=' ')
        probe(f)
