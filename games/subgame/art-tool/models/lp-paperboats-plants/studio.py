import bpy,struct,json,math,os
from math import cos,sin,radians,pi
from mathutils import Matrix, Vector
import numpy as np
from pathlib import Path
names=['flower0','flower1','flower2','flower3','grass0','grass1','clover','mushroom','turf']
limits=dict(zip(names,[510]*4+[320,270,490,570,270]))

def readglb(path):
    src=Path(path).read_bytes()
    size=struct.unpack_from('<I',src,12)[0]
    data=json.loads(src[20:20+size])
    buf=src[28+size:]
    def acc(n):
        a=data['accessors'][n]
        v=data['bufferViews'][a['bufferView']]
        off=v.get('byteOffset',0)+a.get('byteOffset',0)
        fmt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
        size=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]
        ar=np.ndarray((a['count'],size),buffer=buf,offset=off,dtype=fmt,strides=(v.get('byteStride',size*np.dtype(fmt).itemsize),np.dtype(fmt).itemsize))
        if a.get('normalized'): ar=ar.astype(float)/np.iinfo(ar.dtype).max
        return ar
    p=data['meshes'][0]['primitives'][0]
    attr={k:acc(v) for k,v in p['attributes'].items()}
    return data,buf,attr,acc(p['indices']).reshape(-1,3)
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def emit(name):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nd=m.node_tree.nodes
    nd.clear()
    e=nd.new('ShaderNodeEmission')
    m.node_tree.links.new(e.outputs[0],nd.new('ShaderNodeOutputMaterial').inputs['Surface'])
    return m,e
def meshob(name,v,f,m):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f)
    me.update()
    ob=bpy.data.objects.new(name,me)
    me.materials.append(m)
    return ob
def setup(w,h):
    sc=bpy.context.scene
    cam=bpy.data.cameras.new("Page")
    sc.camera=bpy.data.objects.new("Page",cam)
    sc.collection.objects.link(sc.camera)
    cam.type='ORTHO'
    cam.ortho_scale=max(w,h)/100
    sc.camera.location=(w/200,h/200,50)
    sc.render.engine='CYCLES'
    sc.cycles.samples=3
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Ivory')
    sc.world.color=(.94,.9,.825)
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.954,.919,.835,1)
    return sc
def draw(ob,x,y,w,h,az,el,scale=None):
    sc=bpy.context.scene
    rot=Matrix.Rotation(radians(el-90),4,'X') @ Matrix.Rotation(-radians(az),4,'Z')
    a=np.array([list(rot@v.co) for v in ob.data.vertices])
    span=np.ptp(a,axis=0)
    mid=(a.max(axis=0)+a.min(axis=0))/2
    s=(scale or min(w/span[0],h/span[1]))/100
    t=Vector((x/100,(sc.render.resolution_y-y)/100,0))-Vector(mid)*s
    ins=ob.copy()
    sc.collection.objects.link(ins)
    ins.matrix_world=Matrix.Translation(t) @ rot @ Matrix.Scale(s,4)
    return ins
def save(path):
    sc=bpy.context.scene
    sc.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
def reference():
    clear()
    setup(1620,1320)
    m,e=emit('color')
    vc=m.node_tree.nodes.new('ShaderNodeVertexColor')
    vc.layer_name='col'
    m.node_tree.links.new(vc.outputs[0],e.inputs[0])
    for i,name in enumerate(names):
        j,buf,d,f=readglb('refs/'+name+'.glb')
        v=d['POSITION'][:,[0,2,1]]*[1,-1,1]
        col=d['COLOR_0']
        ob=meshob(name,v.tolist(),f.tolist(),m)
        c=ob.data.color_attributes.new(name='col',type='FLOAT_COLOR',domain='POINT')
        for p,rgb in zip(c.data,col):p.color=(*rgb[:3],1.)
        print(name, 'bounds',v.min(0),v.max(0))
        shells=[]
        for tri in f:
            verts=set(tuple(v[q]) for q in tri)
            for a in shells[:]:
                if a.intersection(verts):
                    verts.update(a)
                    shells.remove(a)
            shells.append(verts)
        if i not in (1,2,3):
            for a in sorted(shells,key=lambda a:-len(a))[:16]:
                p=np.array(list(a))
                print(len(a),p.mean(0).round(2),p.min(0).round(2),p.max(0).round(2))
        for k,(az,el) in enumerate([(0,9),(154,42)]):
            draw(ob,540*(i%3)+135+270*k,440*(i//3)+220,251,404,az,el)
    save('tmp/ref.png')

def writeglb(ob,ref,name):
    # Use Blender's triangulated mesh with corner UV splits. Keep the source
    # material table, including unassigned slots, and embed the JPEG byte for byte.
    me=ob.data
    vertices={}
    out=[]
    indices=[]
    for t in me.polygons:
        assert len(t.vertices)==3
        for k in t.loop_indices:
            i=me.loops[k].vertex_index
            v=me.vertices[i]
            st=me.uv_layers.active.data[k].uv
            key=(i,*st)
            if key not in vertices:
                vertices[key]=len(out)
                x,y,z=v.co
                u,b,w=v.normal
                out.append([x,z,-y,u,w,-b,st.x,1-st.y])
            indices.append(vertices[key])
    buf=bytearray()
    acc=[]
    views=[]
    def view(raw):
        buf.extend(b'\0'*(-len(buf)%4))
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(raw)))
        buf.extend(raw)
        return len(views)-1
    def attr(ar,dtype,ty):
        a=dict(bufferView=view(np.asarray(ar,dtype=dtype).tobytes()),componentType=5123 if dtype=='<u2' else 5126,count=len(ar),type=ty)
        if not acc:a.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        acc.append(a)
        return len(acc)-1
    ar=np.asarray(out,dtype=np.float32)
    attrs=dict(POSITION=attr(ar[:,:3],'<f4','VEC3'),NORMAL=attr(ar[:,3:6],'<f4','VEC3'),TEXCOORD_0=attr(ar[:,6:],'<f4','VEC2'))
    p=dict(attributes=attrs,indices=attr(indices,'<u2','SCALAR'),material=0)
    jpeg=view(Path('tmp/garden.jpg').read_bytes())
    materials=[dict(name=m['name'],pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.75),doubleSided=True,extensions={'KHR_materials_unlit':{}}) for m in ref['materials']]
    js=dict(asset=dict(version='2.0',generator='Blender '+bpy.app.version_string+' / Pond Garden'),extensionsUsed=['KHR_materials_unlit'],
            scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=ref['nodes'][0]['name'],mesh=0)],meshes=[dict(name=ref['meshes'][0]['name'],primitives=[p])],
            accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(buf))],materials=materials,textures=[dict(source=0)],
            images=[dict(name='Garden',mimeType='image/jpeg',bufferView=jpeg)])
    meta=json.dumps(js,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    buf+=b'\0'*(-len(buf)%4)
    blob=struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(buf),len(meta),b'JSON')+meta+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    Path('out/'+name+'.glb').write_bytes(blob)

def loadout(keys):
    m,e=emit('Game')
    tex=m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/garden.jpg'))
    m.node_tree.links.new(tex.outputs[0],e.inputs[0])
    obs={}
    for name in keys:
        j,buf,d,f=readglb('out/'+name+'.glb')
        ob=meshob(name,(d['POSITION'][:,[0,2,1]]*[1,-1,1]).tolist(),f.tolist(),m)
        layer=ob.data.uv_layers.new(name='UV')
        layer.data.foreach_set('uv',np.float32((d['TEXCOORD_0'][f]*[1,-1]+[0,1])).ravel())
        obs[name]=ob
    return obs

def proof(keys,fn='proof'):
    clear()
    sc=setup(1800,405*len(keys))
    sc.cycles.samples=5
    obs=loadout(keys)
    for y,k in enumerate(keys):
        for x,(az,el) in enumerate([(0,7),(90,10),(180,12),(-90,0),(35,46)]):
            draw(obs[k],360*x+180,405*y+202,328,367,az,el)
    save('tmp/'+fn+'.png')
def detail():
    clear()
    sc=setup(1800,1830)
    sc.cycles.samples=12
    obs=loadout(['flower1','mushroom','clover','grass1','flower0','turf','flower2'])
    for i,(name,az,el) in enumerate([('flower1',1,18),('flower0',25,37),('flower2',160,-18),('clover',-4,41),('mushroom',-29,-16),('mushroom',152,32),('turf',45,17),('grass1',189,31),('flower0',180,51)]):
        draw(obs[name],600*(i%3)+300,610*(i//3)+305,560,569,az,el)
    save('tmp/detail.png')

def linear(rgb):
    a=np.array([int(rgb[i:i+2],16)/255 for i in (0,2,4)])
    return (*np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92),1)
def ink(rgb):
    key='Paper '+rgb
    if bpy.data.materials.get(key):return bpy.data.materials[key]
    m,e=emit(key)
    e.inputs[0].default_value=linear(rgb)
    return m
def swatch(rgb,points):
    sc=bpy.context.scene
    obj=meshob('Paint',[(x/100,(sc.render.resolution_y-y)/100,-12) for x,y in points],[list(range(len(points)))],ink(rgb))
    sc.collection.objects.link(obj)
def caption(s,x,y,size,rgb='273650',align='CENTER',spacing=1.04):
    sc=bpy.context.scene
    data=bpy.data.curves.new('Caption','FONT')
    data.size=size/100
    data.body=s
    data.space_character=spacing
    data.align_x=align
    data.align_y='CENTER'
    data.materials.append(ink(rgb))
    ob=bpy.data.objects.new(s,data)
    sc.collection.objects.link(ob)
    ob.location=(x/100,(sc.render.resolution_y-y)/100,2)
def sheet():
    clear()
    sc=setup(1600,1550)
    sc.cycles.samples=40
    sc.render.filter_size=1.22
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=linear('faf5e9')
    obs=loadout(names)
    swatch('dcebe7',[(0,583),(1600,583),(1600,998),(0,998)])
    swatch('ce4531',[(48,47),(119,47),(105,64),(63,64)])
    swatch('fcb549',[(64,46.92),(80,46.92),(87,26)])
    swatch('f47f32',[(80,46.92),(98,46.92),(87,26)])
    caption('PAPERBOATS',142,46,33,align='LEFT',spacing=1.28)
    caption('GARDEN POND    /    PLANTS',1550,46,26,'4a7071','RIGHT',1.21)
    for i,(key,angles) in enumerate([('mushroom',[(3,2),(196,37)]),('clover',[(-1,16),(214,55)])]):
        cx=414+i*772
        for s,(az,el) in zip([-1,1],angles):
            draw(obs[key],cx+s*191,292,351,396,az,el)
        caption(key,cx,531,34)
    for i in range(4):
        k=names[i]
        cx=220+i*387
        for s,(az,el) in zip([-1,1],[(-9,33),(144,7)]):
            draw(obs[k],cx+s*93,760,165,290,az,el)
        caption(k,cx,952,32)
    for i,(key,views) in enumerate([('grass0',[(7,11),(197,28)]),('grass1',[(-6,8),(181,26)]),('turf',[(-12,10),(192,23)])]):
        cx=286+i*514
        for s,(az,el) in zip([-1,1],views):
            draw(obs[key],cx+s*118,1241,217,384,az,el)
        caption(key,cx,1494,34)
    save('out/sheet.png')

def distance():
    clear()
    sc=setup(2020,632)
    sc.cycles.samples=8
    # 55 degree vertical field of view at 540p. Rear elevated tracking angle.
    obs=loadout(names)
    for idx,dist in enumerate([4,20]):
        ppm=540/(2*math.tan(radians(55/2))*dist)
        for i,key in enumerate(['flower0','flower1','flower2','flower3','grass0','grass1','clover','mushroom','turf']):
            x=[126,348,569,793,1036,1247,1466,1746,1950][i]
            draw(obs[key],x,218 if not idx else 524,100,100,156,32,scale=ppm)
        caption(str(dist)+' m',46,36+idx*410,22)
    save('tmp/distance.png')
