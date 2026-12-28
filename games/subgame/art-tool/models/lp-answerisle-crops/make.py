"""Rebuild with node blender.mjs make.py. Optional actions after the script name:
ref, paint, build, test, turn, close, plants, tiles, check, sheet, importcheck.
The model geometry and the shared atlas are generated from scratch.
"""
from pathlib import Path
import sys,os,math,json,struct
import bpy, numpy as np
from mathutils import Vector,Matrix

ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args:args=['ref','paint','build','turn','tiles','check','sheet','importcheck']
Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)
limits={
    'c-cucumber':950,'c-leek':540,'c-melon':540,'c-mushroom':640,
    'c-pea':950,'c-pumpkin':540,'c-radish':870,'c-snowcabbage':420,
    'c-spinach':830,'c-strawberry':1340,'c-sweetpotato':930,
    'c-tomato':1450,'sprout':260,'young':520,
}
names=list(limits)
def read(path):
    b=Path(path).read_bytes()
    i=20+struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:i]); data=b[i+8:]
    def stream(idx):
        view=g['bufferViews'][idx]; p=view.get('byteOffset',0)
        return data[p:p+view['byteLength']]
    def acc(idx):
        a=g['accessors'][idx];typ={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
        v=np.frombuffer(stream(a['bufferView']),typ,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        return v/np.iinfo(v.dtype).max if a.get('normalized') else v
    prim=g['meshes'][0]['primitives'][0]
    attr={k:acc(i) for k,i in prim['attributes'].items()}
    attr['POSITION']=attr['POSITION'][:,[0,2,1]]*[1,-1,1]
    return g,attr,acc(prim['indices']).reshape(-1,3),stream
refs={n:read(f'refs/{n}.glb') for n in names}
def newscene(w,h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0;sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    cam=bpy.data.cameras.new('ortho')
    cam.type='ORTHO';cam.ortho_scale=max(w,h)/256
    sc.camera=bpy.data.objects.new('ortho',cam)
    sc.collection.objects.link(sc.camera);sc.camera.location=(0,0,12)
    return sc
def emission(tex=None):
    m=bpy.data.materials.new('flat')
    ns=m.node_tree.nodes;link=m.node_tree.links.new;ns.clear()
    out=ns.new('ShaderNodeOutputMaterial');e=ns.new('ShaderNodeEmission')
    if tex is None:
        t=ns.new('ShaderNodeVertexColor');t.layer_name='paint'
    else:
        t=ns.new('ShaderNodeTexImage');t.image=tex
    link(t.outputs['Color'],e.inputs['Color']);link(e.outputs[0],out.inputs[0])
    return m
def display(n,mat,ref):
    g,a,f,s=refs[n] if ref else read(f'out/{n}.glb')
    me=bpy.data.meshes.new(n);me.from_pydata(a['POSITION'].tolist(),[],f.tolist())
    me.materials.append(mat)
    if ref:
        col=me.color_attributes.new(name='paint',type='FLOAT_COLOR',domain='POINT')
        for c,d in zip(col.data,a['COLOR_0']): c.color=(*d[:3],1)
    else:
        lyr=me.uv_layers.new(name="UVMap")
        for k,uv in enumerate(a['TEXCOORD_0'][f.ravel()]):lyr.data[k].uv=(uv[0],1-uv[1])
    return me
def rot(az,el):
    return Matrix.Rotation(math.radians(el-90),3,'X') @ Matrix.Rotation(math.radians(-az),3,'Z')
def place(sc,mesh,x,y,scale,az,el,center=None):
    M=rot(az,el)
    xyz=np.array([v.co for v in mesh.vertices])@np.array(M).T
    ctr=(xyz.min(0)+xyz.max(0))/2 if center is None else M@Vector(center)
    ob=bpy.data.objects.new(mesh.name,mesh);sc.collection.objects.link(ob)
    ob.matrix_world=Matrix.Translation(Vector((x-sc.render.resolution_x/2,sc.render.resolution_y/2-y,0))/256-Vector(ctr)*scale/256) @ M.to_4x4() @ Matrix.Scale(scale/256,4)
def render(sc,path):
    sc.render.filepath=str(ROOT/path);bpy.ops.render.render(write_still=True)
def reference():
    sc=newscene(1520,2240);mt=emission()
    for i,n in enumerate(names):
        mesh=display(n,mt,True)
        for j,(az,el) in enumerate([(0,31),(155,50)]):
            place(sc,mesh,(i%2*2+j+.5)*380,(i//2+.5)*320,200,az,el)
    render(sc,'tmp/references.png')
if 'ref' in args: reference()

def bake():
    import paint
    a=paint.atlas()
    im=bpy.data.images.new('Orchard',1024,1024,alpha=False)
    im.pixels.foreach_set(a.ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=97
    sc.render.image_settings.color_mode='RGB'
    im.save_render(filepath=str(ROOT/'tmp/orchard.jpg'),scene=sc)
if 'paint' in args:bake()
def store(me,name):
    # Export Blender loop data as one indexed primitive. The material has one
    # unlit sRGB input. Preserve the JPEG payload byte for byte in each asset.
    import io
    data=io.BytesIO();views=[];acc=[]
    def add(b):
        views.append(dict(buffer=0,byteLength=len(b),byteOffset=data.tell()))
        data.write(b);data.write(b'\x00'*(-len(b)%4))
        return len(views)-1
    def attribute(a,kind,ctype=5126):
        x=dict(bufferView=add(a.tobytes()),componentType=ctype,count=len(a),type=kind)
        if kind!='SCALAR':
            x.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(x)
        return len(acc)-1
    unique={};xyz=[];norm=[];uv=[];idx=[]
    def axis(v):return (v.x,v.z,-v.y)
    for loop,tex in zip(me.loops,me.uv_layers.active.data):
        k=loop.vertex_index,*tex.uv
        if k not in unique:
            unique[k]=len(xyz)
            vert=me.vertices[loop.vertex_index]
            xyz.append(axis(vert.co));norm.append(axis(vert.normal))
            uv.append((tex.uv.x,1-tex.uv.y))
        idx.append(unique[k])
    at=dict(POSITION=attribute(np.array(xyz,'<f4'),'VEC3'),NORMAL=attribute(np.array(norm,'<f4'),'VEC3'),TEXCOORD_0=attribute(np.array(uv,'<f4'),'VEC2'))
    prim=dict(attributes=at,indices=attribute(np.array(idx,'<u2'),'SCALAR',5123),material=0)
    img=add(Path('tmp/orchard.jpg').read_bytes())
    mat=dict(name='solid',doubleSided=True,extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.75))
    tree=dict(asset=dict(version='2.0',generator='Blender 5.1 / Kitchen Garden'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],meshes=[dict(name='hard',primitives=[prim])],materials=[mat],images=[dict(name='Orchard',mimeType='image/jpeg',bufferView=img)],textures=[dict(source=0)],extensionsUsed=['KHR_materials_unlit'],accessors=acc,bufferViews=views,buffers=[dict(byteLength=data.tell())])
    j=json.dumps(tree,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    Path(f'out/{name}.glb').write_bytes(struct.pack('<4sIIII',b'glTF',2,len(j)+28+data.tell(),len(j),0x4E4F534A)+j+struct.pack('<II',data.tell(),0x004E4942)+data.getvalue())
def build():
    from form import Garden
    from mathutils.bvhtree import BVHTree
    import bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name in names:
        g=Garden().build(name,refs[name][1]['POSITION'])
        me=bpy.data.meshes.new('hard');me.from_pydata(g.xyz.tolist(),[],g.tris)
        me.update()
        tex=me.uv_layers.new()
        for i,f in enumerate(g.coords):
            for j,t in enumerate(f):tex.data[3*i+j].uv=t
        bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm)
        overlaps=[(x,y) for x,y in tree.overlap(tree) if x<y and not set(g.tris[x]).intersection(g.tris[y])]
        info=dict()
        for i,j in overlaps: info[(g.keys[i],g.keys[j])]=info.get((g.keys[i],g.keys[j]),0)+1
        short=min(e.calc_length() for e in bm.edges)
        bad=sum(not e.is_contiguous for e in bm.edges)
        print(name,len(g.tris),'/',limits[name],'winding',bad,'min',round(short,4),'cross',info,overlaps[:4])
        if overlaps:
            with open('tmp/'+name+'.txt','w') as f:
                for x,y in overlaps:print(x,g.keys[x],g.tris[x],y,g.keys[y],g.tris[y],file=f)
        assert not me.validate() and not bad
        store(me,name)
        bm.free();bpy.data.meshes.remove(me)
def testview(views,path,selection=names,cell=(330,320),columns=2,scale=200,samples=6):
    w,h=cell
    sc=newscene(w*columns*len(views),h*math.ceil(len(selection)/columns));sc.cycles.samples=samples
    sc.render.film_transparent=False;sc.world=bpy.data.worlds.new('Cream')
    sc.world.color=(.95,.905,.785)
    mt=emission(bpy.data.images.load(str(ROOT/'tmp/orchard.jpg')))
    for i,n in enumerate(selection):
        mesh=display(n,mt,False)
        for j,(az,el) in enumerate(views):
            place(sc,mesh,(i%columns*len(views)+j+.5)*w,(i//columns+.5)*h,scale,az,el)
    render(sc,path)
if 'build' in args:build()
if 'test' in args:testview([(18,27),(209,49)],'tmp/garden.png')
if 'close' in args:
    testview([(0,11),(-39,36),(155,35),(234,21)],'tmp/close.png',['c-pumpkin','c-melon','c-snowcabbage'],(475,432),1,390,9)
if 'turn' in args:
    for i in range(2):
        testview([(0,0),(90,2),(180,0),(270,2),(48,37),(-132,49)],'tmp/turn%d.png'%i,names[i*7:i*7+7],(304,278),1,194,7)
    testview([(15,43),(183,33)],'tmp/play.png',names,(155,128),2,87,12)
if 'plants' in args:
    for i,selection in enumerate([['c-tomato','c-pea','c-cucumber'],['c-leek','c-radish','c-mushroom','c-strawberry'],['c-sweetpotato','c-spinach','young','sprout']]):
        testview([(-29,15),(30,52),(139,35)],'tmp/group%d.png'%i,selection,(540,490),1,354,10)
if 'check' in args:
    import audit
    rows,digest=audit.run(read,refs,limits,True)
if 'tiles' in args:
    from form import Garden
    from paint import tiles
    for name in refs:
        m=Garden().build(name,refs[name][1]['POSITION'])
        for i,(k,face) in enumerate(zip(m.keys,m.coords)):
            x,y,w,h=tiles[k]
            if any(not(x<=u*1024<=x+w and y<=v*1024<=y+h) for u,v in face):
                raise ValueError((name,k,i,face,'UV out of tile'))
if 'sheet' in args:
    import plate
    plate.compose(sys.modules[__name__])
if 'importcheck' in args:
    for name in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(ROOT/'out'/f'{name}.glb'))
        ob,=bpy.context.scene.objects
        assert ob.name=='hard' and ob.type=='MESH' and ob.data.materials[0].name=='solid'
        assert ob.matrix_world==Matrix.Identity(4)
        assert len(ob.data.polygons)<=limits[name] and len(ob.data.uv_layers)==1
        assert not ob.data.color_attributes and not ob.data.shape_keys
        images=[node.image for node in ob.data.materials[0].node_tree.nodes if node.type=='TEX_IMAGE']
        assert len(images)==1 and tuple(images[0].size)==(1024,1024)
        print(name,'reimported')
if 'check' in args:
    import audit
    audit.notes(rows,digest,'importcheck' in args)
