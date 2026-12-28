"""Rebuild in Blender 5.1 via node blender.mjs make.py"""
from pathlib import Path
import sys, struct, json, math
import bpy, numpy as np
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
for folder in ('tmp','out'):(ROOT/folder).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[-1] if args else 'all'
items=['egg-raw','egg-fried','fish-raw','fish-cut','fish-boiled','fish-fried','prawn-raw','prawn-boiled','prawn-fried','burnt']
def read(filename):
    b=filename.read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    j=json.loads(b[20:20+n])
    blob=b[28+n:]
    def array(i):
        a=j['accessors'][i]
        v=j['bufferViews'][a['bufferView']]
        w={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        ar=np.frombuffer(blob,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*w,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
        return ar.astype(float)/65535 if a.get('normalized') else ar
    p=j['meshes'][0]['primitives'][0]
    a={k:array(i) for k,i in p['attributes'].items()}
    a['co']=a['POSITION'][:,[0,2,1]]*[1,-1,1]
    a['faces']=array(p['indices']).reshape(-1,3)
    return j,blob,a
refs={k:read(ROOT/'refs'/(k+'.glb')) for k in items}
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.engine='CYCLES'
    sc.cycles.samples=4
    sc.cycles.use_denoising=False
    sc.cycles.device='CPU'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('Sky')
    sc.world.color=(.48,.60,.61)
    return sc
def show(sc,file,w,h):
    data=bpy.data.cameras.new('orthographic')
    cam=bpy.data.objects.new('Review',data)
    sc.collection.objects.link(cam)
    cam.location=(0,0,12)
    data.type='ORTHO'
    data.ortho_scale=max(w,h)/500
    sc.camera=cam
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(ROOT/file)
    bpy.ops.render.render(write_still=True)
def emissive(name,tex=None):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nd=m.node_tree.nodes
    nd.clear()
    src=nd.new('ShaderNodeTexImage' if tex else 'ShaderNodeVertexColor')
    if tex:src.image=tex
    em=nd.new('ShaderNodeEmission')
    link=m.node_tree.links.new
    link(src.outputs['Color'],em.inputs[0])
    link(em.outputs[0],nd.new('ShaderNodeOutputMaterial').inputs[0])
    return m
def place(me,x,y,span,az,el,scale=None):
    ob=bpy.data.objects.new('Study',me)
    bpy.context.scene.collection.objects.link(ob)
    mat=Matrix.Rotation(math.radians(el-90),3,'X')@Matrix.Rotation(math.radians(-az),3,'Z')
    vs=np.array([mat@v.co for v in me.vertices])
    sz=np.ptp(vs,axis=0)
    s=scale or span/max(sz[0],sz[1])
    ob.rotation_euler=mat.to_euler()
    ob.scale=(s,)*3
    ob.location=Vector((x/500,y/500,0))-Vector((vs.max(0)+vs.min(0))*.5)*s
def reference():
    sc=fresh()
    m=emissive('wax')
    for i,k in enumerate(items):
        a=refs[k][2]
        me=bpy.data.meshes.new(k)
        me.from_pydata(a['co'],[],a['faces'])
        me.materials.append(m)
        col=me.color_attributes.new(name='paint',type='FLOAT_COLOR',domain='POINT')
        col.data.foreach_set('color',np.column_stack([a['COLOR_0'],np.ones(len(a['co']))]).astype('f').ravel())
        for l,(az,el) in enumerate([(0,87),(0,24),(150,35)]):
            place(me,(i%5-2)*300, (2.5-(i//5*3+l))*222,.402 if l==0 else .489,az,el)
    show(sc,'tmp/reference.png',1500,1332)
if mode in ('refs','all'):reference()
def blender_mesh(k,s):
    me=bpy.data.meshes.new(k)
    me.from_pydata(s.v,[],s.faces)
    me.update()
    me.polygons.foreach_set('use_smooth',np.ones(len(s.faces),dtype=bool))
    uv=me.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv',((s.uv/1024*[1,-1])+[0,1]).astype('f').ravel())
    s.normals=np.array([v.normal[:] for v in me.vertices])
    return me
def assemble():
    from shapes import shape
    models={k:shape(k,refs[k][2]['co']) for k in items}
    meshes={}
    from mathutils.bvhtree import BVHTree
    for k,s in models.items():
        meshes[k]=blender_mesh(k,s)
        tree=BVHTree.FromPolygons(s.v,s.faces,all_triangles=True)
        hit=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(s.faces[i])&set(s.faces[j])]
        edges=np.linalg.norm(s.v[s.faces]-s.v[s.faces[:,[1,2,0]]],axis=2)
        print(k,len(s.faces),'tri, shells',len(s.shells),'shortest edge',round(edges.min()*1000,1),'mm, collisions',len(hit),hit[:5],flush=True)
    return models,meshes
def review(meshes,key,angles):
    for group in range(2):
        w=1560;h=5*224
        for i,k in enumerate(items[group*5:group*5+5]):
            me=meshes[k]
            for l,(az,el) in enumerate(angles):
                step=w/len(angles)
                place(me,step*(l+.5)-w/2,224*(2-i),.395 if el>52 else .46,az,el)
        show(bpy.context.scene,'tmp/'+key+str(group)+'.png',w,h)
        for ob in list(bpy.context.scene.objects): bpy.data.objects.remove(ob,do_unlink=True)
if mode=='form':
    sc=fresh()
    models,meshes=assemble()
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='STUDIO'
    sc.display.shading.show_cavity=True
    sc.display.shading.cavity_type='BOTH'
    sc.display.shading.color_type='SINGLE'
    review(meshes,'clay',[(0,84),(0,32),(65,27),(140,40),(-105,32),(-32,53)])
def atlas_image(sc,models,aa):
    from paint import bake
    rgb,usage=bake(models,aa)
    print('UV coverage',usage,flush=True)
    c=rgb[::-1]/255
    lin=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    im=bpy.data.images.new('Galley paint',width=1024,height=1024,alpha=False,float_buffer=True)
    im.pixels.foreach_set(np.dstack((lin,np.ones((1024,1024)))).astype('f').ravel())
    dest=ROOT/'tmp'/'galley.jpg'
    setting=sc.render.image_settings
    setting.file_format='JPEG'
    setting.quality=99
    im.save_render(filepath=str(dest),scene=sc)
    setting.file_format='PNG'
    setting.color_mode='RGB'
    return bpy.data.images.load(str(dest)),usage
def ground(sc):
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.575,.722,.715,1)
if mode in ['paint','draft']:
    sc=fresh()
    ground(sc)
    models,meshes=assemble()
    tex,usage=atlas_image(sc,models,1 if mode=='draft' else 2)
    m=emissive('wax',tex)
    for me in meshes.values():me.materials.append(m)
    review(meshes,'paint',[(0,84),(0,30),(65,29),(150,40),(-95,25),(-32,54)])

def deliver():
    from package_glb import write,compare
    sc=fresh()
    models,meshes=assemble()
    tex,usage=atlas_image(sc,models,2)
    jpg=(ROOT/'tmp/galley.jpg').read_bytes()
    assert tuple(tex.size)==(1024,1024)
    for k,me in meshes.items():
        write(me,jpg,ROOT/'out'/(k+'.glb'))
    compare(ROOT/'out',refs,read,models,usage)
if mode in ['all','export']:deliver()

def reopen():
    sc=fresh()
    ground(sc)
    result={}
    for k in items:
        bpy.ops.import_scene.gltf(filepath=str(ROOT/'out'/(k+'.glb')))
        ob=bpy.context.selected_objects[0]
        me=ob.data
        tex=next(n.image for n in me.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        assert tuple(tex.size)==(1024,1024)
        me.materials.clear()
        me.materials.append(emissive('Gallery',tex))
        result[k]=me
        bpy.data.objects.remove(ob,do_unlink=True)
    return sc,result
def game(sc,meshes):
    # Equivalent projected size at 720p with a 45 degree vertical field of view.
    for i,k in enumerate(items):
        for j,(m,az) in enumerate([(6,-18),(9,-18),(6,153),(9,153)]):
            px_per_metre=(720/2)/math.tan(math.pi/8)/m
            place(meshes[k],(i-4.5)*112,(1.5-j)*92,0,az,53,px_per_metre/500)
    sc.cycles.samples=12
    show(sc,'tmp/game.png',1120,368)
    for ob in list(sc.objects):bpy.data.objects.remove(ob,do_unlink=True)
def backdrop(sc,w,h,base):
    im=bpy.data.images.new('Gallery wall',width=w,height=h,alpha=False,float_buffer=True)
    im.pixels.foreach_set(np.dstack((base,np.ones((h,w)))).astype('f').ravel())
    me=bpy.data.meshes.new('Backdrop')
    me.from_pydata([(x*w/1000,y*h/1000,-2) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[[0,1,2,3]])
    me.uv_layers.new().data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],dtype='f'))
    me.materials.append(emissive('Sea glass',im))
    sc.collection.objects.link(bpy.data.objects.new('Wall',me))
def letter(sc,x,y,word):
    ft=bpy.data.curves.new('caption','FONT')
    ft.body=word
    ft.size=34/500
    ft.align_x='CENTER'
    ft.align_y='CENTER'
    ft.offset=.00046
    ft.space_character=1.056
    ob=bpy.data.objects.new('caption',ft)
    ob.location=(x/500,y/500,2)
    sc.collection.objects.link(ob)
    m=bpy.data.materials.new('Ocean ink')
    m.use_nodes=True
    nd=m.node_tree.nodes
    em=nd.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.031,.108,.137,1)
    m.node_tree.links.new(em.outputs[0],nd.get('Material Output').inputs[0])
    ft.materials.append(m)
def footprint(shade,pos,high,triangles):
    # Height of the underside above an imaginary ground plane, projected
    # into the review camera. Rendered separately from the unlit textures.
    x,y=np.floor(pos[:,:2].min(0)).astype(int)
    r,t=np.ceil(pos[:,:2].max(0)).astype(int)
    lowest=np.full((t-y+1,r-x+1),4096,dtype='f')
    for f in triangles:
        idx=list(f.vertices)
        tri=pos[idx,:2]-[x,y]
        l,b=np.ceil(tri.min(0)).astype(int)
        rr,tt=np.floor(tri.max(0)).astype(int)
        m=(tri[1:]-tri[0]).T
        if abs(np.linalg.det(m))<.001:continue
        v,u=np.mgrid[b:tt+1,l:rr+1]
        a,d=np.linalg.inv(m)@np.array([u.ravel()-tri[0,0],v.ravel()-tri[0,1]])
        ok=(a>=0)&(d>=0)&(a+d<=1)
        val=np.column_stack([1-a-d,a,d])[ok]@high[idx]
        j,i=v.ravel()[ok],u.ravel()[ok]
        lowest[j,i]=np.minimum(lowest[j,i],val)
    def blur(im,rad,axis):
        a=np.moveaxis(im,axis,0)
        b=np.pad(a,[(rad+1,rad),(0,0)]).cumsum(axis=0,dtype='f')
        return np.moveaxis((b[2*rad+1:]-b[:-2*rad-1])/(2*rad+1),0,axis)
    z=np.pad(lowest,64,constant_values=4096)
    mask=np.zeros_like(z)
    for sigma,gain,hgt in [(5,.34,16),(13,.305,41),(25,.225,87)]:
        world=np.exp(-z/hgt)
        for _ in range(3):
            world=blur(blur(world,sigma,1),int(sigma*.71),0)
        mask+=world*gain
    xx=max(0,x-64);yy=max(0,y-64)
    patch=shade[yy:t+65,xx:r+65]
    fy=yy-y+64;fx=xx-x+64
    patch+=mask[fy:fy+patch.shape[0],fx:fx+patch.shape[1]]
def presentation(sc,meshes):
    # Front left above the work surface and reverse three-quarters.
    angles=[((-8,33),(151,31)),((-23,54),(153,29)),((-12,60),(160,53)),((-12,47),(146,32)),((-9,44),(142,33)),((-8,38),(139,30)),((-4,49),(157,42)),((-4,49),(157,42)),((-4,49),(157,42)),((-15,44),(154,32))]
    W,H=1600,1650
    for ob in list(sc.objects):bpy.data.objects.remove(ob,do_unlink=True)
    y,x=np.mgrid[:H,:W].astype('f')
    grad=(y/H*.11+.065*np.cos((x-W*.5)*math.pi*2/W))
    base=np.array([.696,.801,.79],dtype='f')+grad[...,None]*np.array([.72,.61,.58],dtype='f')
    base[abs(x-799.5)<1]*=.868
    for i in range(1,5):base[i*330-1:i*330+1]*=.872
    shade=np.zeros((H,W),dtype='f')
    for i,k in enumerate(items):
        cx=(i%2-.5)*800
        cy=(2-i//2)*330
        letter(sc,cx,cy-121,k)
        me=meshes[k]
        for j,(az,el) in enumerate(angles[i]):
            mat=Matrix.Rotation(math.radians(el-90),3,'X')@Matrix.Rotation(math.radians(-az),3,'Z')
            pts=np.array([v.co[:] for v in me.vertices])
            v=pts@np.array(mat).T
            width,height,depth=np.ptp(v,axis=0)
            scale=min(331/width,233/height)
            xc=cx+(j-.5)*379
            yc=cy+21
            place(me,xc,yc,0,az,el,scale/500)
            # Contact shadows are in the presentation background only.
            floor=pts.copy()
            high=(pts[:,2]-pts[:,2].min())*scale
            floor[:,2]=pts[:,2].min()
            pos=(floor@np.array(mat).T-(v.max(0)+v.min(0))*.5)*scale+[xc+W/2,yc+H/2,0]
            footprint(shade,pos,high,me.polygons)
    base*=1-shade[...,None]*np.array([1.05,.949,.887],dtype='f')
    backdrop(sc,W,H,base)
    sc.cycles.samples=24
    show(sc,'out/sheet.png',W,H)
if mode in ['all','sheet','check']:
    sc,meshes=reopen()
    if mode!='sheet':
        sc.cycles.samples=8
        review(meshes,'check',[(0,3),(90,4),(180,3),(-90,4),(35,48),(-150,38)])
        game(sc,meshes)
    if mode!='check':
        presentation(sc,meshes)
        png=(ROOT/'out/sheet.png').read_bytes()
        assert png[:4]==b'\x89PNG' and struct.unpack_from('>I',png,16)[0]==1600
