"""Ship galley - build and verify the complete prop set in Blender 5.1.

    node blender.mjs make.py
    node blender.mjs make.py -- refs
    node blender.mjs make.py -- angles reuse

The default build fits the lofts to the reference bounds, paints the shared atlas,
bakes occlusion, writes and reads back every GLB, and renders the unlit sheet
and a separate 7.5 m play-distance proof. It needs only the source modules here
and refs/*.glb. The optional reuse flag skips the bake when reviewing views.
"""
import bpy, os, sys, json, struct
import numpy as np
from mathutils import Vector, Matrix
from math import pi, cos, sin, radians
folder=os.path.dirname(os.path.abspath(__file__))
os.chdir(folder)
for subdir in ("out","tmp"):os.makedirs(subdir,exist_ok=True)
if folder not in sys.path: sys.path.insert(0,folder)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(folder, args)
limits=dict(pot=970, pan=550,plate=600,dirty=990,board=320,rack=380,sink=720,bin=460,back=280,crate=470,barrel=740,bollard=720,buoy=920)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global sc
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=6
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.resolution_percentage=100
    sc.render.image_settings.color_mode='RGB'
    sc.world=bpy.data.worlds.new('world')
    sc.world.color=(.61,.727,.732)
def add(name,dat):
    o=bpy.data.objects.new(name,dat)
    sc.collection.objects.link(o)
    return o
def render(path,w,h,scale):
    cam=bpy.data.cameras.new('View')
    view=add('View',cam)
    view.location=(0,0,12)
    sc.camera=view
    cam.type='ORTHO'
    cam.ortho_scale=scale*max(w,h)/w
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(view,do_unlink=True)
def emit(m):
    if not m.use_nodes:m.use_nodes=True
    t=m.node_tree
    t.nodes.clear()
    e=t.nodes.new('ShaderNodeEmission')
    t.links.new(e.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return t,e
def title(s,x,y,h,mat):
    f=bpy.data.curves.new('name','FONT')
    f.body=s
    f.size=h
    f.align_x='CENTER'
    f.align_y='CENTER'
    f.materials.append(mat)
    o=add(s,f)
    o.location=(x,y,1.5)
    return o
def position(o,x,y,az,alt,w,h,scale=0):
    m=Matrix.Rotation(radians(alt-90),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
    pts=np.array([m@v.co for v in o.data.vertices])
    ext=pts.max(0)-pts.min(0)
    s=float(scale or min(w/ext[0],h/ext[1]))
    o.matrix_world=Matrix.Translation(Vector((x,y,0))-s*Vector((pts.max(0)+pts.min(0))/2))@Matrix.Scale(s,4)@m
    return s
def reference():
    reset()
    mat=bpy.data.materials.new('Ink')
    emit(mat)[1].inputs[0].default_value=(.04,.09,.11,1)
    for i,name in enumerate(limits):
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/'+name+'.glb'))
        ob=bpy.context.selected_objects[0]
        t,e=emit(ob.active_material)
        attr=t.nodes.new('ShaderNodeVertexColor')
        attr.layer_name=ob.data.color_attributes[0].name
        t.links.new(attr.outputs[0],e.inputs[0])
        x=(i%3-1)*2.18
        y=(2-i//3)*1.18+.08
        other=add('other',ob.data)
        position(ob,x-.52,y,26,46 if name!='buoy' else 16,.97,.92)
        position(other,x+.52,y,207,16,.97,.92)
        title(name,x,y-.542,.12,mat)
    render('tmp/refs.png',1650,1490,6.54)
if 'refs' in args: reference()
import form,paint,bmesh
def readfile(fn):
    d=open(fn,'rb').read()
    n=struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:n+20]),d[n+28:]
def geom(g,buf,k):
    a=g['accessors'][k]
    bv=g['bufferViews'][a['bufferView']]
    d={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
    return np.frombuffer(buf[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']],d).reshape(a['count'],-1)
def glpos(g,d):
    p=geom(g,d,g['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    return p[:,[0,2,1]]*[1,-1,1]
def bounds(p):
    return np.array([p.min(0),p.max(0)])
def fit(p,q):
    a,b=bounds(p)
    u,v=bounds(q)
    return (p-a)*((v-u)/(b-a))+u
def model(name,material):
    src,buf=readfile('refs/'+name+'.glb')
    f=form.Form()
    if name in ('back','crate'):form.tray(f,name=='back')
    elif name in ('plate','dirty'):form.dish(f,name=='dirty')
    else:getattr(form,name)(f)
    points=fit(np.array(f.points),glpos(src,buf))
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(points.tolist(),[],[k for k,pic,uv in f.faces])
    mesh.update()
    uvmap=mesh.uv_layers.new()
    for face,(k,pic,uv) in zip(mesh.polygons,f.faces):
        for id,(u,v) in zip(face.loop_indices,uv):
            assert min(u,v,1-u,1-v)>-1.e-6,(name,pic,u,v)
            uvmap.data[id].uv=paint.atlasuv(pic,u,v)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context="VERTS")
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    for e in bm.edges:e.smooth=e.calc_face_angle(0)<radians(55)
    for face in bm.faces:face.smooth=True
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    mesh.calc_loop_triangles()
    mesh.materials.append(material)
    print(name,len(mesh.loop_triangles),len(mesh.vertices))
    return add(name,mesh)
def bake(objects):
    rgba=np.ones((1024,1024,4),'f')
    pixels=paint.atlas(3)/255.
    if 'flat' not in args:
        import studio
        if 'cached' in args:light=np.load('tmp/shade.npy')
        else:
            light=studio.lightmap(objects,72)
            np.save('tmp/shade.npy',light)
        pixels*=1+np.where(light>0,light*.38,light)
    rgba[:,:,:3]=np.clip(pixels,0,1)
    im=bpy.data.images.new('Supper',1024,1024,alpha=False,float_buffer=True)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    sc.view_settings.view_transform='Raw'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=98
    im.save_render(os.path.abspath('tmp/galley.jpg'),scene=sc)
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    bpy.data.images.remove(im)
def emission(col):
    m=bpy.data.materials.new('Paint')
    t,e=emit(m)
    e.inputs[0].default_value=(*col,1)
    return m
def world(col):
    if not sc.world.use_nodes:sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(*col,1)
def sheet(objects,mode='preview'):
    world((.677,.807,.805))
    ink=emission((.045,.112,.147))
    for i,(name,ob) in enumerate(objects.items()):
        if mode=='preview':
            x=(i%3-1)*2.18
            y=(2-i//3)*1.15+.08
            other=add('other',ob.data)
            position(ob,x-.52,y,22,43 if name!='buoy' else 12,.97,.89)
            position(other,x+.52,y,205,19 if name!='dirty' else 35,.96,.89)
            title(name,x,y-.512,.109,ink)
        elif mode=='angles':
            y=(6-i)*.93
            title(name,-2.768,y,.115,ink)
            for j,az in enumerate([0,90,180,270,25]):
                other=ob if j==0 else add('other',ob.data)
                position(other,(j-2)*1.088+.27,y,az,6 if j<4 else 73,.97,.855)
    if mode=='preview':render('tmp/render.png',1890,1665,6.54)
    elif mode=='angles':render('tmp/angles.png',1330,2680,6.)
def main():
    reset()
    mat=bpy.data.materials.new('Galley')
    t,e=emit(mat)
    node=t.nodes.new('ShaderNodeTexImage')
    t.links.new(node.outputs[0],e.inputs[0])
    objs={name:model(name,mat) for name in limits}
    import checks
    for name,ob in objs.items():checks.check(name,ob)
    if 'reuse' not in args:bake(objs)
    node.image=bpy.data.images.load(os.path.abspath('tmp/galley.jpg'))
    if 'angles' in args:sheet(objs,'angles')
    elif 'preview' not in args:finish(objs)
    else:sheet(objs)
def export(name,ob,jpeg):
    # Write Blender's evaluated loop triangles directly for bit identical texture
    # payloads and stable slot names including the unused solid slot.
    mesh=ob.data
    ref,_=readfile('refs/'+name+'.glb')
    g={'asset':{'version':'2.0','generator':'Supper / Blender 5.1'},
       'scene':0,'scenes':[{'nodes':[0]}],
       'nodes':[{'name':ref['nodes'][0]['name'],'mesh':0}],
       'extensionsUsed':['KHR_materials_unlit'],
       'meshes':[],'materials':[],'accessors':[],'bufferViews':[],
       'textures':[{'source':0,'sampler':0}],
       'samplers':[{'magFilter':9729,'minFilter':9987}]}
    for src in ref['materials']:
        g['materials'].append({'name':src['name'],'doubleSided':True,
            'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0},
            'extensions':{'KHR_materials_unlit':{}}})
    data=bytearray()
    def buffer(raw,target=None):
        b={'buffer':0,'byteOffset':len(data),'byteLength':len(raw)}
        if target:b['target']=target
        g['bufferViews'].append(b)
        data.extend(raw)
        data.extend(bytes(-len(data)%4))
        return len(g['bufferViews'])-1
    def field(data,kind,idx=False,minmax=False):
        val=np.asarray(data,'<u2' if idx else '<f4')
        a={'bufferView':buffer(val.tobytes(),34963 if idx else 34962),'type':kind,
           'componentType':5123 if idx else 5126,'count':len(data)}
        if minmax:a.update(min=val.min(axis=0).tolist(),max=val.max(axis=0).tolist())
        g['accessors'].append(a)
        return len(g['accessors'])-1
    def vec(p):return p.x,p.z,-p.y
    pool={}
    inds=[]
    for t in mesh.loop_triangles:
        for i,j in zip(t.vertices,t.loops):
            uv=mesh.uv_layers[0].data[j].uv
            token=(vec(mesh.vertices[i].co),vec(mesh.corner_normals[j].vector),(uv.x,1-uv.y))
            inds.append(pool.setdefault(token,len(pool)))
    pts,norms,uvs=zip(*pool.keys())
    attr=dict(POSITION=field(pts,'VEC3',minmax=True),NORMAL=field(norms,'VEC3'),TEXCOORD_0=field(uvs,'VEC2'))
    prim={'attributes':attr,'indices':field(inds,'SCALAR',True),'material':0,'mode':4}
    g['meshes']=[{'name':ref['meshes'][0]['name'],'primitives':[prim]}]
    g['images']=[{'name':'Galley','mimeType':'image/jpeg','bufferView':buffer(jpeg)}]
    g['buffers']=[{'byteLength':len(data)}]
    header=json.dumps(g,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    with open('out/'+name+'.glb','wb') as file:
        file.write(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(data),len(header),b'JSON'))
        file.write(header)
        file.write(struct.pack('<I4s',len(data),b'BIN\0'))
        file.write(data)

def audit(jpeg):
    import hashlib
    lines=['# Supper galley','','All 13 files use the same embedded 1024 × 1024 sRGB JPEG, saved at quality 98. The base colour includes painted reflections and a baked occlusion pass. Repeated trims share UVs. Separate atlas tiles have 10 pixels of gutter, with five pixels of colour bleed per side.','',
           'The table compares the written GLBs to the supplied files. Each row gives the Blender object and mesh name, material slots in reference order, the local box in metres (Blender XYZ), and the largest absolute difference across its six limits. Each origin is the identity node at (0, 0, 0). Shells are counted after welding coincident positions across UV and normal splits.','',
           '| GLB | Object / mesh | Materials | Triangles / limit | Shells | Minimum XYZ | Maximum XYZ | Max error (mm) | Origin |',
           '| --- | --- | --- | ---: | ---: | --- | --- | ---: | --- |']
    def names(g):
        return [[x['name'] for x in g[k]] for k in ['nodes','meshes','materials']]
    def fmt(a):return ', '.join(f'{v:.4f}' if abs(v)>.00005 else '0' for v in a)
    def origin(g):
        return [(node.get('translation',[0,0,0]),node.get('rotation',[0,0,0,1]),node.get('scale',[1,1,1])) for node in g['nodes']]
    def sources(g):
        return [p['material'] for m in g['meshes'] for p in m['primitives']]
    for name,limit in limits.items():
        ref,rd=readfile('refs/'+name+'.glb')
        g,d=readfile('out/'+name+'.glb')
        assert names(ref)==names(g) and sources(ref)==sources(g)
        assert origin(g)==origin(ref) and g['nodes'][0].keys()=={'name','mesh'}
        assert len(g['images'])==len(g['textures'])==1
        iv=g['bufferViews'][g['images'][0]['bufferView']]
        off=iv['byteOffset']
        assert d[off:off+iv['byteLength']]==jpeg and jpeg[:2]==b'\xff\xd8'
        assert len(g['meshes'])==1
        p=g['meshes'][0]['primitives'][0]
        a=p['attributes']
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
        pts=glpos(g,d)
        uv=geom(g,d,a['TEXCOORD_0'])
        assert uv.min()>=0 and uv.max()<=1
        assert np.max(abs(np.linalg.norm(geom(g,d,a['NORMAL']),axis=1)-1))<1e-4
        order=geom(g,d,p['indices']).reshape(-1,3)
        assert len(order)<=limit
        vp,inv=np.unique(pts,axis=0,return_inverse=True)
        faces=inv.reshape(-1)[order]
        import checks
        checks.clearance(vp,faces)
        adjacent=[set() for _ in vp]
        edges={}
        for i,j,k in faces:
            for u,v in ((i,j),(j,k),(k,i)):
                adjacent[u].add(v)
                adjacent[v].add(u)
                edges[u,v]=edges.get((u,v),0)+1
        assert all(c==1 and edges.get((v,u),0)==1 for (u,v),c in edges.items())
        remaining=set(range(len(vp)))
        shells=0
        while remaining:
            shells+=1
            work=[remaining.pop()]
            while work:
                discover=adjacent[work.pop()]&remaining
                remaining-=discover
                work.extend(discover)
        assert shells==1
        q=bounds(pts)
        error=np.abs(q-bounds(glpos(ref,rd))).max()*1000
        assert error<.001
        obj,mesh,slots=names(g)
        lines.append(f"| {name} | {obj[0]} / {mesh[0]} | {', '.join(slots)} | {len(order)} / {limit} | {shells} | {fmt(q[0])} | {fmt(q[1])} | {error:.4f} | match |")
    lines+=['','All names, primitive assignments, origins and boxes match. The dirty plate and sink use wax, retaining their unused solid slot. The barrel starts 20 mm above zero, the bin extends through deck level, and the buoy hangs about its centre, as in the originals. Blender Z up converts to glTF Y up. The mesh checks found no boundary edges, non-manifold edges, zero-area faces, edges shorter than 1 cm or intersections between non-adjacent triangles. A second test found no pairs of triangles without a shared vertex closer than 5 mm.','',
            'JPEG SHA-256','`'+hashlib.sha256(jpeg).hexdigest()+'`','',
            '## Art review','','The skillet lip and brass rails look more angular in close side views than I would like. The crate handholds are painted recesses. Fine details such as the little compass on the plate soften at phone scale.','']
    open('out/notes.md','w').write('\n'.join(lines))
def finish(objs):
    jpeg=open('tmp/galley.jpg','rb').read()
    for name,ob in objs.items():export(name,ob,jpeg)
    audit(jpeg)
    print('All thirteen exports verified.')
    if 'verify' not in args:proof()

def load_exports():
    reset()
    collection={}
    for name in limits:
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+name+'.glb'))
        ob=bpy.context.selected_objects[0]
        collection[name]=ob
        mat=ob.active_material
        image=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
        assert tuple(image.size)==(1024,1024)
        t,e=emit(mat)
        tex=t.nodes.new('ShaderNodeTexImage')
        tex.image=image
        t.links.new(tex.outputs[0],e.inputs[0])
    return collection

def ingame():
    objects=load_exports()
    world((.64,.793,.784))
    sc.cycles.samples=12
    for i,(name,o) in enumerate(objects.items()):
        row=i//7
        origin=((i%7-(3 if row==0 else 2.5))*1.03, .75 if row==1 else -.75,0.)
        o.location=origin
        if name=='buoy':o.location.z=.37
        o.rotation_euler.z=radians(-16)
    cam=bpy.data.cameras.new('Play')
    cam.angle=radians(56)
    view=add('Play',cam)
    sc.camera=view
    sc.render.resolution_x=1440
    sc.render.resolution_y=540
    tilt=radians(49)
    view.location=(0,-7.5*cos(tilt),7.5*sin(tilt))
    view.rotation_euler.x=pi/2-tilt
    sc.render.filepath=os.path.abspath('tmp/game.png')
    bpy.ops.render.render(write_still=True)
def backdrop(w,h,shadows):
    nx,ny=800,int(800*h/w)
    yy,xx=np.mgrid[0:ny,0:nx].astype('f')
    yy=(yy+.5)/ny*h-h/2
    xx=(xx+.5)/nx*w-w/2
    fade=(.68-.38*(xx/4)**2+.22*(yy/h))
    pale=np.array([.85,.912,.876])
    sea=np.array([.587,.755,.774])
    color=sea+(pale-sea)*fade[...,None]
    for cx,cy,rx,ry,amount in shadows:
        d=((xx-cx)/rx)**2+((yy-cy)/ry)**2
        value=np.exp(-d)*amount
        color*=1-value[...,None]*np.array([1.10,1,.944])
    im=bpy.data.images.new('Studio',nx,ny,float_buffer=True)
    im.colorspace_settings.name='Non-Color'
    pixels=np.ones((ny,nx,4),'f')
    pixels[:,:,:3]=color
    im.pixels.foreach_set(pixels.ravel())
    im.update()
    floor=bpy.data.meshes.new('Backdrop')
    floor.from_pydata([(x*w/2,y*h/2,-2.5) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))],[],[(0,1,2,3)])
    uv=floor.uv_layers.new()
    for p,pt in zip(uv.data,[(0,0),(1,0),(1,1),(0,1)]):p.uv=pt
    mat=emission((1,1,1))
    t,e=emit(mat)
    node=t.nodes.new('ShaderNodeTexImage')
    node.image=im
    node.extension='EXTEND'
    t.links.new(node.outputs[0],e.inputs[0])
    floor.materials.append(mat)
    add('Studio',floor)
def proof():
    ingame()
    collection=load_exports()
    w=8.0
    h=10.28
    ink=emission((.036,.123,.144))
    # first three-quarter view and reverse view, each designed to reveal a different detail
    views=[
       ('pot',-23,26,144,52),('pan',-17,47,151,26),
       ('plate',-10,51,206,27),('dirty',17,49,150,31),
       ('board',21,50,156,27),('sink',-23,40,146,31),
       ('rack',28,37,158,22),('bin',-17,22,204,38),
       ('back',26,44,159,27),('crate',-25,41,218,24),
       ('barrel',27,28,176,44),('bollard',-26,30,137,14),('buoy',-19,11,223,28)]
    shadows=[]
    for i,(name,a,aa,b,bb) in enumerate(views):
        row=min(5,i//2)
        last=i>=10
        spacing=(7.84/3 if last else 3.88)
        cy=h/2-.766-row*1.687
        mid=spacing*((i-11) if last else (i%2-.5))
        marker=title(name,mid,cy-.765,.193,ink)
        marker.data.space_character=1.08
        marker.data.offset=.0018
        for j,(az,alt) in enumerate([(a,aa),(b,bb)]):
            ob=collection[name] if not j else add('reverse',collection[name].data)
            x=mid+spacing*(j-.5)*.47
            y=cy+.014
            position(ob,x,y,az,alt,1.084 if last else 1.644,1.24 if last else 1.19)
            p=np.array([ob.matrix_world@v.co for v in ob.data.vertices])
            bottom=p.min(0)[1]
            full=(p.max(0)-p.min(0))[:2]
            if name in ('bollard','buoy','barrel'):
                shadows.extend([(x+.032,bottom+.026,full[0]*.366,.056,.202),(x,bottom+.058,full[0]*.451,.108,.075)])
            else:
                sy=full[1]*.329
                if name in ('rack','sink','bin'):sy*=.78
                dx=(x+.025)
                dy=bottom+sy*.83
                if name=='bin' and j==1:dx+=.032
                shadows.extend([(dx,dy,full[0]*.401,sy+.022,.158),(dx,dy-.012,full[0]*.328,sy*.98,.284)])
    backdrop(w,h,shadows)
    sc.cycles.samples=32
    sc.cycles.use_adaptive_sampling=False
    render('out/sheet.png',1600,round(1600*h/w),w)
if 'refs' not in args:main()
