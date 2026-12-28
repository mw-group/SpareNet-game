from pathlib import Path
import sys,os,bpy,numpy as np
from mathutils import Vector, Matrix
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args)
names=[p.stem for p in sorted(Path('refs').glob('*.glb'))]
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.world=bpy.data.worlds.new('World')
    s.world.color=(.035,.052,.078)
    s.render.engine='CYCLES'
    s.cycles.samples=4
    s.cycles.max_bounces=0
    s.cycles.use_denoising=False
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('view',bpy.data.cameras.new('view'))
    s.collection.objects.link(cam)
    cam.data.type='ORTHO'
    cam.location=(0,-20,0)
    cam.rotation_euler=(np.pi/2,0,0)
    s.camera=cam
    return s

def loadmodel(folder,n):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(root/folder/(n+'.glb')))
    obs=[o for o in bpy.context.selected_objects if o.type=='MESH']
    for o in obs:
        m=o.active_material
        nodes=m.node_tree.nodes
        if folder=='refs': 
            inp=nodes.new('ShaderNodeVertexColor')
            inp.layer_name=o.data.color_attributes[0].name
        else: inp=next(x for x in nodes if x.type=='TEX_IMAGE')
        em=nodes.new('ShaderNodeEmission')
        m.node_tree.links.new(inp.outputs[0],em.inputs['Color'])
        m.node_tree.links.new(em.outputs[0],next(x for x in nodes if x.type=='OUTPUT_MATERIAL').inputs['Surface'])
        o.hide_render=True
    return obs
def put(s,obs,vec,x,z,w,h):
    rot=Vector(vec).to_track_quat('Z','Y').to_matrix().transposed()
    rot=Matrix([rot[0],-rot[2],rot[1]]).to_4x4()
    pts=np.array([rot@(o.matrix_world@v.co) for o in obs for v in o.data.vertices])
    mn,mx=pts.min(0),pts.max(0)
    f=min(w/(mx[0]-mn[0]),h/(mx[2]-mn[2]))
    for o in obs:
        ob=o.copy()
        s.collection.objects.link(ob)
        ob.hide_render=False
        ob.matrix_world=Matrix.Translation(Vector((x,0,z))-Vector((mn+mx)*(.5*f)))@Matrix.Scale(f,4)@rot@o.matrix_world
def render(s,W,H,file,scale):
    s.camera.data.ortho_scale=scale*max(1,H/W)
    s.render.resolution_x=W
    s.render.resolution_y=H
    s.render.resolution_percentage=100
    s.render.filepath=str(root/file)
    bpy.ops.render.render(write_still=True)
def inspect(folder='refs'):
    s=reset()
    views=[(1,0,.05),(-.72,-1,.44),(.65,1,.52)] if folder=='refs' else [(1,0,0),(-1,0,.25),(-.68,-1,.44),(.47,1,.45),(0,-1,0),(0,1,0),(.85,-.86,.6)]
    for i,n in enumerate(names):
        obs=loadmodel(folder,n)
        for j,vec in enumerate(views):
            if folder=='refs': put(s,obs,vec,(j-1)*1.42,(2.5-i),1.35,.92)
            else: put(s,obs,vec,(-3.8,-2.3,-.8,.7,1.94,2.88,3.84)[j],(2.5-i),1.43 if j<4 else .85 if j<6 else .26,.94 if j<6 else .22)
    if folder=='refs':render(s,1440,2028,'tmp/reference.png',4.26)
    else:render(s,3185,2100,'tmp/review.png',9.1)
if 'refs' in args:inspect()

def exam(N,F):
    from mathutils.bvhtree import BVHTree
    from collections import Counter
    V=list(dict.fromkeys(x for t in F for x in t[0]))
    ids={v:i for i,v in enumerate(V)}
    I=[[ids[x] for x in t[0]] for t in F]
    tree=BVHTree.FromPolygons(V,I,all_triangles=True)
    pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(I[i]).intersection(I[j])]
    if pairs:
        print(N,'collisions',len(pairs),Counter((F[i][2],F[j][2]) for i,j in pairs))
        for i,j in pairs[:6]:print(i,j,F[i][2],F[j][2],np.round(np.array([F[i][0],F[j][0]]),1))
def stages(M):
    s=reset()
    s.render.engine='BLENDER_WORKBENCH'
    s.display.shading.light='STUDIO'
    s.display.shading.color_type='MATERIAL'
    s.display.shading.show_cavity=True
    s.display.shading.cavity_type='BOTH'
    for i,(N,F) in enumerate(M.items()):
        exam(N,F)
        mesh=bpy.data.meshes.new(N)
        V=list(dict.fromkeys(x for t in F for x in t[0]))
        ids={v:j for j,v in enumerate(V)}
        mesh.from_pydata([(x*.001,-z*.001,y*.001) for x,y,z in V],[],[[ids[x] for x in t[0]] for t in F])
        ob=bpy.data.objects.new(N,mesh)
        s.collection.objects.link(ob)
        ob.hide_render=True
        for col in [(.61,.32,.1),(.2,.7,1),(.14,.15,.22),(.25,.075,.033),(.65,.05,.03),(.09,.32,.19)]:
            mat=bpy.data.materials.new('block')
            mat.diffuse_color=(*col,1)
            mesh.materials.append(mat)
        for p,(_,uv,tex,glow) in zip(mesh.polygons,F):
            p.material_index=1 if glow else 2 if tex in ('rail','iron','drum','bore','long','twin','hammer','dark') else 3 if tex in ('stock','grip') else 4 if tex in ('braid','shell','lid','redlabel','redside') else 5 if tex.startswith('green') else 0
        for j,vec in enumerate([(1,0,0),(-.7,-1,.45),(.63,1,.48)]):
            put(s,[ob],vec,(j-1)*1.42,(2.5-i),1.35,.92)
    render(s,1440,2028,'tmp/stage.png',4.26)
if 'shapes' in args:
    import form
    stages(form.models())

import json,struct
def readglb(p):
    buf=Path(p).read_bytes()
    ln=struct.unpack_from('<I',buf,12)[0]
    g=json.loads(buf[20:20+ln])
    B=memoryview(buf)[28+ln:]
    def acc(k):
        a=g['accessors'][k]
        v=g['bufferViews'][a['bufferView']]
        size=dict(VEC3=3,VEC2=2,SCALAR=1)[a['type']]
        return np.frombuffer(B,{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],count=a['count']*size,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,size)
    return g,B,acc
def texbake(L,M):
    import paint
    studies={}
    for name in ('concept','metals','panels'):
        img=bpy.data.images.load(str(root/(name+'.png')))
        img.colorspace_settings.name='Non-Color'
        a=np.empty(img.size[1]*img.size[0]*4,dtype='f')
        img.pixels.foreach_get(a)
        studies[name]=a.reshape(img.size[1],-1,4)[::-1,:,:3]*255
    texture=paint.bake(studies,L,S=3)
    if 'flat' not in args:
        import shade
        texture=shade.contact(M,L,texture)
    image=bpy.data.images.new('Tallow',width=1024,height=1024,alpha=False,float_buffer=False)
    image.colorspace_settings.name='sRGB'
    image.pixels.foreach_set(np.dstack([texture/255,np.ones((1024,1024))]).astype('f').ravel())
    image.filepath_raw=str(root/'tmp/tallow.jpg')
    image.file_format='JPEG'
    scene=bpy.context.scene
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=98
    image.save_render(filepath=image.filepath_raw,scene=scene)
def build_model(N,F,L):
    reset()
    exam(N,F)
    tex=bpy.data.images.load(str(root/'tmp/tallow.jpg'))
    ref,_,attr=readglb('refs/'+N+'.glb')
    old=np.vstack([attr(m['primitives'][0]['attributes']['POSITION']) for m in ref['meshes']])
    verts=np.array([v for f in F for v in f[0]])
    scale=np.ptp(old,axis=0)/np.ptp(verts,axis=0)
    offset=old.min(0)-verts.min(0)*scale
    for l,node in enumerate(ref['nodes']):
        ids={}
        pts=[]
        faces=[]
        uv=[]
        for tri,st,key,is_light in F:
            if l!=is_light:continue
            idx=[]
            for v in tri:
                if v not in ids:
                    ids[v]=len(pts)
                    x,y,z=v*scale+offset
                    pts.append((x,-z,y))
                idx.append(ids[v])
            faces.append(idx)
            x,y,w,h,r=L[key]
            for u,t in st:
                if r:u,t=t,u
                uv.extend([(x+.5+u*(w-1))/1024,(y+.5+t*(h-1))/1024])
        m=ref['meshes'][node['mesh']]
        mesh=bpy.data.meshes.new(m['name'])
        mesh.from_pydata(pts,[],faces)
        mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',np.array(uv,'f'))
        mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
        mesh.set_sharp_from_angle(angle=np.radians(53))
        mesh.update()
        ob=bpy.data.objects.new(node['name'],mesh)
        bpy.context.scene.collection.objects.link(ob)
        ob.select_set(True)
        bpy.context.view_layer.objects.active=ob
        mat=bpy.data.materials.new(ref['materials'][m['primitives'][0]['material']]['name'])
        mat.use_nodes=True
        mat.use_backface_culling=True
        shader=mat.node_tree.nodes.get('Principled BSDF')
        i=mat.node_tree.nodes.new('ShaderNodeTexImage')
        i.image=tex
        mat.node_tree.links.new(i.outputs['Color'],shader.inputs['Base Color'])
        mesh.materials.append(mat)
    bpy.ops.export_scene.gltf(filepath=str(root/'out'/(N+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_texcoords=True,export_cameras=False,export_lights=False,export_apply=True,export_morph=False,export_animations=False,export_image_format='AUTO')
    deduplicate_textures(root/'out'/(N+'.glb'))

def deduplicate_textures(file):
    # Blender 5.1 emits one texture per BSDF even when both samplers and
    # embedded images are identical. Only the JSON chunk needs updating.
    data=file.read_bytes()
    end=20+struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:end])
    if len(g['textures'])==1:return
    assert all(t==g['textures'][0] for t in g['textures'])
    g['textures']=g['textures'][:1]
    for m in g['materials']:
        m['pbrMetallicRoughness']['baseColorTexture']['index']=0
    body=json.dumps(g,separators=(',',':')).encode('utf8')
    body+=b' '*(-len(body)%4)
    rest=data[end:]
    file.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(body)+20+len(rest),len(body),b'JSON')+body+rest)
if 'dedup' in args:
    for file in Path('out').glob('*.glb'):deduplicate_textures(file)
def create():
    import paint,form
    Path('out').mkdir(exist_ok=True)
    Path('tmp').mkdir(exist_ok=True)
    layout=paint.layout()
    M=form.models()
    if "reuse" not in args:reset();texbake(layout,M)
    for n,f in M.items():build_model(n,f,layout)
if 'build' in args or not args:create()
if 'view' in args or not args:inspect('out')
def pov():
    s=reset()
    s.cycles.samples=10
    for i,n in enumerate(names[:3]):
        obs=loadmodel('out',n)
        for j,v in enumerate([(-.32,1,.35),(.45,1,.43),(-.65,-.58,-.61)]):
            put(s,obs,v,(j-1)*1.2,1-i,1.16,.93)
    render(s,1920,1600,'tmp/pov.png',3.6)
if 'pov' in args:pov()

def sheet():
    s=reset()
    W,H=1600,2016
    s.cycles.samples=42
    s.cycles.use_adaptive_sampling=False
    s.cycles.filter_width=1.4
    # Small catalogue typesetting in camera plane. All items are direct GLB imports.
    def emission(rgb):
        m=bpy.data.materials.new('ink')
        m.use_nodes=True
        e=m.node_tree.nodes.new('ShaderNodeEmission')
        e.inputs['Color'].default_value=(*(np.asarray(rgb)/255)**2.2,1)
        m.node_tree.links.new(e.outputs[0],m.node_tree.nodes['Material Output'].inputs[0])
        return m
    honey=emission((255,198,112))
    grey=emission((178,195,206))
    dim=emission((133,113,85))
    def lettering(words,x,y,size,mat,align='CENTER',tracking=1.09):
        f=bpy.data.curves.new('type','FONT')
        f.body=words
        f.align_x=align
        f.align_y='CENTER'
        f.size=size/1000
        f.space_character=tracking
        f.materials.append(mat)
        o=bpy.data.objects.new('label',f)
        s.collection.objects.link(o)
        o.location=((x-W/2)/1000,-1,(H/2-y)/1000)
        o.rotation_euler=(np.pi/2,0,0)
    def panel(points,mat,back=False):
        m=bpy.data.meshes.new('lines')
        m.from_pydata([((x-W/2)/1000,1.5 if back else -.82,(H/2-y)/1000) for x,y in points],[],[list(range(len(points)))])
        o=bpy.data.objects.new('panel',m)
        s.collection.objects.link(o)
        m.materials.append(mat)
        return m
    def rule(a,b,y):
        panel([(a,y-.54),(b,y-.54),(b,y+.54),(a,y+.54)],dim)
    def diamond(x,y,w=4):
        panel([(x-w,y),(x,y-w),(x+w,y),(x,y+w)],honey)
    # Deep blue-grey brushed ground and soft contact pools
    y,x=np.mgrid[0:H:2,0:W:2].astype('f')
    def gauss(x,y,w,h):return np.exp(-(x/w)**2-(y/h)**2)
    b=gauss(x-800,y-1050,1640,1690)*.37
    for a,sy,sw,sh in [(0,359,526,304),(0,835,601,196),(0,1293,549,287)]:
        for sx in [410,1190]:
            b+=gauss(x-sx,y-sy,sw,sh)*.59
    b+=gauss(x-800,y-1762,1250,274)*.74
    for cx,w in [(142,71),(344,75),(642,117),(907,106),(1190,115),(1436,104)]:
        b-=gauss(x-cx,y-1925,w,10)*.61
        b-=gauss(x-cx,y-1927,w*1.38,19)*.23
    color=(np.array([27,36,52])+b[...,None]*[35,40,44])/255
    ground=emission((20,20,20))
    img=bpy.data.images.new('Ground',width=W//2,height=H//2,float_buffer=True)
    img.pixels.foreach_set(np.dstack([np.maximum(color[::-1],0)**2.2,np.ones(b.shape)]).astype('f').ravel())
    t=ground.node_tree.nodes.new('ShaderNodeTexImage')
    t.image=img
    ground.node_tree.links.new(t.outputs[0],ground.node_tree.nodes['Emission'].inputs[0])
    p=panel([(0,H),(W,H),(W,0),(0,0)],ground,True)
    p.uv_layers.new().data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],'f'))
    lettering("TALLOW",50,48,42,honey,'LEFT',1.52)
    rule(296,1044,49)
    diamond(296,49)
    lettering("ARMOURY     /     1024² ATLAS     /     UNLIT",1552,49,22,grey,'RIGHT',1.15)
    # Two complementary views of every asset, independently framed
    def place(obs,vec,x,y,w,h):
        put(s,obs,vec,(x-W/2)/1000,(H/2-y)/1000,w/1000,h/1000)
    def gun(n,rowY,boxY,lh,rh,left,right):
        obs=loadmodel('out',n)
        place(obs,left,412,boxY,712,lh)
        place(obs,right,1186,boxY,711,rh)
        rule(52,663,rowY);rule(937,1548,rowY)
        diamond(675,rowY,3);diamond(925,rowY,3)
        lettering(n,800,rowY-3,28,honey,tracking=1.18)
    gun('gun-arc',647,358,510,518,(1,-.52,.19),(-.814,1,.486))
    gun('gun-coach',1058,852,317,329,(1,-.594,.225),(-1,.707,.408))
    gun('gun-pistol',1561,1313,415,416,(1,-.462,.125),(-.854,1,.408))
    for n,x,centers,vectors,w,h in [
        (names[3],245,[143,346],[(.31,-1,.23),(-.96,1,.53)],177,312),
        (names[4],777,[643,910],[(.59,-1,.44),(.56,1,.60)],247,254),
        (names[5],1313,[1189,1431],[(.64,-1,.48),(.49,1,.60)],225,247)]:
        obs=loadmodel('out',n)
        for cx,vec in zip(centers,vectors):
            # calculate the actual projected height for baseline placement
            rot=Vector(vec).to_track_quat('Z','Y').to_matrix().transposed()
            dims=np.ptp(np.array([rot@(o.matrix_world@v.co) for o in obs for v in o.data.vertices]),axis=0)
            place(obs,vec,cx,1928-.5*min(h,w*dims[1]/dims[0]),w,h)
        lettering(n,x,1972,25,honey,tracking=1.12)
    render(s,W,H,'out/sheet.png',W/1000)
if 'sheet' in args or not args:sheet()
if 'verify' in args or not args:
    import verify
    verify.audit(names,readglb)

def distances():
    # 1600 px viewport at a 70 degree horizontal FOV, 3 m and 20 m.
    # Place each prop on the optical axis in its own crop to avoid skew.
    s=reset()
    s.cycles.samples=32
    f=1600/(2*np.tan(np.radians(35)))
    for i,name in enumerate(names):
        obs=loadmodel('out',name)
        vec=[(.81,-1,.35),(.95,-.35,.26),(1,-.42,.34),(.67,-1,.3),(.33,-1,.4),(.44,-1,.4)][i]
        rot=Vector(vec).to_track_quat('Z','Y').to_matrix().transposed()
        dims=np.ptp(np.array([rot@(o.matrix_world@v.co) for o in obs for v in o.data.vertices]),axis=0)
        for r,d in enumerate([3,20]):
            px=f/d
            put(s,obs,vec,(-405+(i%3)*405)/1000,(180-280*(i//3)-141*r)/1000,dims[0]*px/1000,dims[1]*px/1000)
    render(s,1215,560,'tmp/distance.png',1.215)
if 'distance' in args:distances()
def hand():
    # Perspective at 40 cm from the grip. The camera is slightly left of
    # the stock to show the action beside the sight line.
    for i,name in enumerate(names[:3]):
        s=reset()
        s.cycles.samples=16
        for o in loadmodel('out',name):o.hide_render=False
        eye=Vector((-.21,.29,.172)).normalized()*.4
        target=Vector((0,-.113,.06))
        cam=s.camera
        cam.data.type='PERSP'
        cam.data.lens=25.7
        cam.location=eye
        cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler()
        render(s,900,645,'tmp/hand-%d.png'%i,1)
if 'hand' in args:hand()
