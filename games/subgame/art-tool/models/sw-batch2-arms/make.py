"""Run from this folder with node blender.mjs make.py. Units in the carving routines are millimetres."""
from pathlib import Path
import sys,os,struct,json
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
sys.dont_write_bytecode=True
import bpy,bmesh,numpy as np
from math import pi
from mathutils import Matrix,Euler
import ladle,spike,scale,iron,prop
from inspect_glb import GLB,hero_pose

def unlit(name,image):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    t=mat.node_tree
    t.nodes.clear()
    color=t.nodes.new('ShaderNodeTexImage')
    color.image=image;color.extension='EXTEND'
    e=t.nodes.new('ShaderNodeEmission')
    t.links.new(color.outputs['Color'],e.inputs['Color'])
    t.links.new(e.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return mat

def pigment(name,atlas):
    rgb=atlas.rgb()
    a=np.ones((512,512,4),np.float32)
    a[:,:,:3]=rgb/255.
    im=bpy.data.images.new(name,width=512,height=512,alpha=False,float_buffer=False)
    im.colorspace_settings.name='sRGB'
    im.pixels.foreach_set(a.ravel())
    im.update()
    file=str(ROOT/'tmp'/('sw-'+name+'.jpg'))
    im.filepath_raw=file
    im.file_format='JPEG'
    im.save(quality=97)
    return bpy.data.images.load(file,check_existing=False),Path(file).read_bytes()
def obj(name,verts,faces,uv,mat,tri=False):
    me=bpy.data.meshes.new(name)
    me.from_pydata([(x,-z,y) for x,y,z in verts],[],faces)
    me.materials.append(mat)
    me.update()
    layer=me.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',np.asarray(uv,dtype=np.float32).ravel())
    if tri:
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.to_mesh(me);bm.free();me.update()
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
    me.update()
    ob=bpy.data.objects.new(name,me)
    return ob

def export(name,items,jpeg):
    # Small deterministic GLB writer. Take the triangulation, corner normal and UV data
    # directly from Blender and use the untouched atlas for both gameplay states.
    j=dict(asset={'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Foundry'},scene=0,
         scenes=[{'nodes':list(range(len(items)))}],nodes=[],meshes=[],materials=[],accessors=[],
         bufferViews=[],buffers=[],images=[],textures=[{'source':0,'sampler':0}],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
         extensionsUsed=['KHR_materials_unlit'])
    blob=bytearray()
    def buf(data):
        i=len(j['bufferViews'])
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(data)))
        blob.extend(data);blob.extend(b'\0'*(-len(blob)%4))
        return i
    def acc(a,k,indices=False):
        arr=np.asarray(a,'<u2' if indices else '<f4')
        d=dict(bufferView=buf(arr.tobytes()),type=k,componentType=5123 if indices else 5126,count=len(arr))
        if k=='VEC3':d.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        j['accessors'].append(d);return len(j['accessors'])-1
    materials={}
    for m,ob in enumerate(items):
        me=ob.data
        material=me.materials[0].name
        if material not in materials:
            materials[material]=len(materials)
            j['materials'].append(dict(name=material,pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0,roughnessFactor=1),
                      extensions={'KHR_materials_unlit':{}}))
        p=[];n=[];uv=[];ix=[];lut={}
        me.calc_loop_triangles()
        uvs=me.uv_layers.active.data;normals=me.corner_normals
        for f in me.loop_triangles:
            for l in f.loops:
                idx=me.loops[l].vertex_index
                a,b=uvs[l].uv
                nx,ny,nz=normals[l].vector
                key=idx,a,b,nx,ny,nz
                if key not in lut:
                    lut[key]=len(p)
                    x,y,z=me.vertices[idx].co
                    p.append([x,z,-y]);n.append([nx,nz,-ny]);uv.append([a,1-b])
                ix.append(lut[key])
        j['nodes'].append(dict(mesh=m,name=ob.name))
        j['meshes'].append(dict(name=ob.name,primitives=[dict(material=materials[material],
            attributes=dict(POSITION=acc(p,'VEC3'),NORMAL=acc(n,'VEC3'),TEXCOORD_0=acc(uv,'VEC2')),indices=acc(ix,'SCALAR',True))]))
    j['images'].append(dict(name='sw-'+name,mimeType='image/jpeg',bufferView=buf(jpeg)))
    j['buffers'].append(dict(byteLength=len(blob)))
    js=json.dumps(j,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    raw=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(blob),len(js),0x4e4f534a)+js+struct.pack('<I4s',len(blob),b'BIN\x00')+blob
    Path('out/sw-'+name+'.glb').write_bytes(raw)
def models():
    assets={}
    for module,maxcount in [(ladle,560),(spike,260),(scale,600),(iron,480),(prop,420)]:
        name=module.__name__
        items=module.build()
        assert sum(x.tris for x in items)<=maxcount
        im,jpeg=pigment(name,items[0].atlas)
        mat=unlit('Washi_'+name,im)
        group=[]
        for body in items:
            ob=obj(body.name,np.asarray(body.v)*.001,body.f,[t for chart in body.uv for t in chart],
                mat if body.name!='sole' else unlit('Washi_button_glow',im),True)
            assert len(ob.data.polygons)==body.tris
            group.append(ob)
        export(name,group,jpeg)
        assets[name]=group
    return assets
def emit(scene,asset,x,z,s,angle=0,tilt=0,y=0,roll=0):
    m=Matrix.Translation((x,y,z))@Matrix.Rotation(roll*pi/180,4,'Y')@Matrix.Rotation(tilt*pi/180,4,'X')@Matrix.Rotation(angle*pi/180,4,'Z')@Matrix.Scale(s,4)
    for item in asset:
        copy=item.copy()
        scene.collection.objects.link(copy)
        copy.matrix_world=m
def render(scene,w,h,path,samples=3,mult=1):
    cd=bpy.data.cameras.new('Orthographic')
    cam=bpy.data.objects.new('Review',cd)
    scene.collection.objects.link(cam)
    cd.type='ORTHO';cd.ortho_scale=max(w,h);cd.clip_start=.1;cd.clip_end=20000
    cam.location=(w/2,-4000,h/2);cam.rotation_euler=(pi/2,0,0)
    scene.camera=cam
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU';scene.cycles.samples=samples;scene.cycles.use_denoising=False;scene.cycles.max_bounces=0
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w*mult;scene.render.resolution_y=h*mult
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.filepath=str(ROOT/path)
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.render.film_transparent=False
    scene.world=bpy.data.worlds.new('Pebble')
    scene.world.color=(.22,.214,.203)
    bpy.ops.render.render(write_still=True,scene=scene.name)
def proof(m):
    scene=bpy.data.scenes.new('Review')
    for j,a in enumerate([0,45,90,135,180,225,270,315]):
        x=142+282*j
        emit(scene,m['ladle'] if j!=7 else m['ladle'][:1],x,1910,397,a)
        emit(scene,m['prop'],x+60,1038,362,a)
        emit(scene,m['spike'],x-68,1185,991,a)
        emit(scene,m['iron'],x,165,1130,a,12 if j else 0)
    for i,ang in enumerate([65,132,240,320]):
        emit(scene,[m['scale'][0]],148+i*544,540,448,ang,-12)
        emit(scene,[m['scale'][1]],442+i*544,534,391,ang)
    render(scene,2256,2600,'tmp/proof.png',5)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    Path('out').mkdir(exist_ok=True);Path('tmp').mkdir(exist_ok=True)
    assets=models()
    proof(assets)
    from studio import plate
    plate(assets,unlit,obj,render)
