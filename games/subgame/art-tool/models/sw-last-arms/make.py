"""Build both props and the review sheet with node blender.mjs make.py."""
import os,sys,struct,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
import bpy,bmesh
import numpy as np
import form,ink,reference
from math import sin,cos,pi

Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.render.dither_intensity=0
def jpeg(m):
    path=str(ROOT/'tmp'/(m.name+'.jpg'))
    rgb=ink.atlas(m).astype('f')/255.
    rgba=np.ones((512,512,4),'f')
    rgba[:,:,:3]=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)[::-1]
    image=bpy.data.images.new(m.name,512,512,alpha=False,float_buffer=True)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    opts=scene.render.image_settings
    opts.file_format='JPEG';opts.quality=98;opts.color_mode='RGB'
    image.save_render(path,scene=scene)
    bpy.data.images.remove(image)
    return Path(path).read_bytes()

def paint_material(key,data):
    path=str(ROOT/'tmp'/(key+'-base.jpg'))
    Path(path).write_bytes(data)
    tex=bpy.data.images.load(path)
    tex.colorspace_settings.name='sRGB'
    mat=bpy.data.materials.new(key)
    if not mat.use_nodes:mat.use_nodes=True
    nodes=mat.node_tree.nodes;nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    sh=nodes.new('ShaderNodeEmission')
    im=nodes.new('ShaderNodeTexImage');im.image=tex
    im.interpolation='Linear'
    mat.node_tree.links.new(im.outputs[0],sh.inputs[0])
    mat.node_tree.links.new(sh.outputs[0],out.inputs[0])
    return mat
def mesh(name,v,t,uv,mat):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(),[],t.tolist())
    me.update()
    assert not me.validate(verbose=True)
    me.materials.append(mat)
    layer=me.uv_layers.new(name='Paper')
    data=uv.reshape(-1,2).copy(); data[:,1]=1-data[:,1]
    layer.data.foreach_set('uv',np.ascontiguousarray(data,dtype='f').ravel())
    return me

def as_glb(me,jpeg,name):
    # Write Blender's loop data directly for lossless control over the JPEG
    # payload and the unlit material. No display objects in the export.
    verts=[];tri=[];mapping={}
    layer=me.uv_layers.active.data
    for i,l in enumerate(me.loops):
        p=me.vertices[l.vertex_index].co
        n=me.vertices[l.vertex_index].normal
        a,b=layer[i].uv
        c=(p.x,p.z,-p.y,n.x,n.z,-n.y,a,1-b)
        if c not in mapping:mapping[c]=len(verts);verts.append(c)
        tri.append(mapping[c])
    ar=np.array(verts,'<f4')
    buf=bytearray()
    views=[];acc=[]
    def view(data,target=None):
        i=len(views)
        v={'buffer':0,'byteOffset':len(buf),'byteLength':len(data)}
        if target:v['target']=target
        views.append(v)
        buf.extend(data)
        buf.extend(bytes((-len(buf))%4))
        return i
    for a,k in [(ar[:,:3],'VEC3'),(ar[:,3:6],'VEC3'),(ar[:,6:],'VEC2'),(np.array(tri,'<u2'),'SCALAR')]:
        f=k=='SCALAR'
        slot={'bufferView':view(a.tobytes(),34963 if f else 34962),'count':len(a),'type':k,'componentType':5123 if f else 5126}
        if not acc:slot.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(slot)
    img=view(jpeg)
    desc={'asset':{'generator':'Blender '+bpy.app.version_string+' / paper props','version':'2.0'},'scene':0,
          'extensionsUsed':['KHR_materials_unlit'],'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':me.name}],
          'meshes':[{'name':me.name,'primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],
          'materials':[{'name':me.materials[0].name,'extensions':{'KHR_materials_unlit':{}},
                        'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}}],
          'textures':[{'source':0}],'images':[{'bufferView':img,'mimeType':'image/jpeg','name':name}],
          'accessors':acc,'bufferViews':views,'buffers':[{'byteLength':len(buf)}]}
    js=json.dumps(desc,separators=(',',':')).encode()
    js+=b' '*((-len(js))%4)
    Path('out/sw-'+name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(js),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\x00')+buf)

def build(m):
    data=jpeg(m)
    mat=paint_material('Washi_'+m.name,data)
    me=mesh(m.part,m.v[:,[0,2,1]]*[1,-1,1],m.indices(),m.uv(),mat)
    obj=bpy.data.objects.new(m.part,me)
    scene.collection.objects.link(obj)
    for p in me.polygons:p.use_smooth=True
    me.update()
    bm=bmesh.new();bm.from_mesh(me);bm.normal_update()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    assert bm.calc_volume(signed=True)>0
    assert min(t.calc_area() for t in bm.faces)>1e-8
    import mathutils
    tree=mathutils.bvhtree.BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    cuts=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
    assert not cuts,cuts[:10]
    bm.free()
    as_glb(me,data,m.name)
    print('Saved',m.name,me.name,len(me.polygons),len(data),'jpeg bytes',flush=True)
    bpy.data.objects.remove(obj,do_unlink=True)

build(form.needle())
build(form.axe())

# Each review round uses the base colours and exact triangles read back from the GLBs.
def parts(file):
    g=reference.GLB(file)
    v,t,u=g.model()
    return [(v,t,u[t],paint_material(Path(file).stem,g.image()))]
weapons=[parts('out/sw-'+key+'.glb') for key in ['spareneedle','glassaxe']]
sword,minute,rule,hook=[parts('refs/sw-'+key+'.glb') for key in ['sword','minutehand','greatrule','hookaxe']]
hero=reference.GLB('refs/sw-hero.glb')
hero_mat=paint_material('hero',hero.image())
def held(id,style):
    pose,T=reference.display(hero,style,[.24,.26][id])
    skin=hero.skin(pose)
    models=[]
    for i in range(4):
        v,t,u=hero.model(i,skin)
        models.append((v,t,u[t],hero_mat))
    for v,t,u,mat in weapons[id]:models.append((v@T[:3,:3].T+T[:3,3],t,u,mat))
    return models
def camera(yaw,pitch=0,roll=0):
    a,b,c=np.deg2rad([yaw,pitch,roll])
    # negative X gives a broad face, with +Z to the right
    return (np.array([[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]])@
            np.array([[1,0,0],[0,cos(b),-sin(b)],[0,sin(b),cos(b)]])@
            np.array([[cos(a),0,-sin(a)],[0,1,0],[sin(a),0,cos(a)]]))
jobs=[]
def panel(key,model,ppm,yaw,pitch=0,roll=0):
    R=camera(yaw,pitch,roll)
    model=[(v@R.T*ppm,t,u,mat) for v,t,u,mat in model]
    pts=np.concatenate([p[0] for p in model])
    lo=pts.min(0);hi=pts.max(0)
    dims=(hi-lo)[:2]
    jobs.append((key,model,int(np.ceil(dims[0]))+16,int(np.ceil(dims[1]))+16,ppm,lo[0],hi[1]))
for id,model in enumerate(weapons):
    for j in range(8):panel('sa'[id]+str(45*j),model,1120 if j in [0,4] else 620,45*j-90)
    for j in range(4):
        a,b=[(-7,6),(28,4),(-166,8),(6,2)][j]
        if id==1:a+=[4,-13,-2,4][j]
        panel('hero'+str(id)+str(j),held(id,j),405,a,b)
panel('regular',sword,1120,0)
for key,m in zip(('minute','rule','hook'),(minute,rule,hook)):panel(key,m,650,-90)
panel('socket',weapons[1],2850,-72,13,-9)
panel('eye',weapons[0],2160,77,-9,14)

WIDTH=4100
images={}
left=0;top=0;floor=0
for key,model,w,h,ppm,x0,y0 in sorted(jobs,key=lambda x:-x[3]):
    if left+w>WIDTH:left=0;top=floor
    for v,t,u,mat in model:
        coords=(v+[left+8-x0,-top-8-y0,0])/500.
        me=mesh(key,coords,t,u,mat)
        ob=bpy.data.objects.new(key,me)
        scene.collection.objects.link(ob)
    images[key]=dict(box=[left,top,left+w,top+h],ppm=ppm,origin=[float(8-x0),float(8+y0)])
    left+=w;floor=max(floor,top+h)
Path('tmp/layout.json').write_text(json.dumps(images,indent=2))
print('review',WIDTH,floor,flush=True)
cam=bpy.data.cameras.new('Print')
obj=bpy.data.objects.new('Print',cam);scene.collection.objects.link(obj);scene.camera=obj
cam.type='ORTHO';cam.ortho_scale=max(WIDTH,floor)/500.
obj.location=(WIDTH/1000.,-floor/1000.,20.)
scene.render.resolution_x=WIDTH;scene.render.resolution_y=floor;scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=5
scene.cycles.max_bounces=0
scene.cycles.use_denoising=False
scene.cycles.use_adaptive_sampling=False
scene.cycles.pixel_filter_type='BOX'
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.render.filepath=str(ROOT/'tmp'/'views.png')
bpy.ops.render.render(write_still=True)
print('Render plates complete.',flush=True)


# The separate interpreter uses the same local Pillow and fonts as the review
# scripts. It never needs to load Blender or start a second instance.
import subprocess
env = {k:v for k,v in os.environ.items() if k not in ('PYTHONPATH','PYTHONHOME')}
for task in ('check.py','inspect_views.py','sheet.py'):
    subprocess.run(['python3',task],cwd=str(ROOT),env=env,check=True)
print('Verified and laid out both props.',flush=True)
