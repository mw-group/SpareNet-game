"""Rebuild with node blender.mjs make.py
Optional stages: refs, model, atlas, build, verify, review, sheet, import, notes.
The PNGs in tmp are inspection renders and are never build inputs.
"""
import os,sys,bpy,math,json,struct
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
from math import pi,sin,cos
root=Path(__file__).resolve().parent
os.chdir(root)
for d in ('out','tmp'):Path(d).mkdir(exist_ok=True)
sys.path.insert(0,str(root))
names='arrow-l arrow-r bollard drums lamp lantern paperlamp logs pylon gate'.split()
limits=dict(zip(names,[150,150,100,260,130,150,100,170,230,1720]))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args,root)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def place(ob):
    bpy.context.collection.objects.link(ob)
    return ob
def emissive(name,rgb=None,tex=None,attr=None):
    mat=bpy.data.materials.new(name)
    tree=mat.node_tree
    tree.nodes.clear()
    n=tree.nodes.new
    emit=n('ShaderNodeEmission')
    if rgb: emit.inputs['Color'].default_value=(*rgb,1)
    if attr:
        src=n('ShaderNodeAttribute')
        src.attribute_name=attr
    if tex:
        src=n('ShaderNodeTexImage')
        src.image=tex
        src.interpolation='Linear'
    if tex or attr:tree.links.new(src.outputs[0],emit.inputs[0])
    tree.links.new(emit.outputs[0],n('ShaderNodeOutputMaterial').inputs[0])
    return mat
def readglb(file):
    b=Path(file).read_bytes()
    jl=struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:20+jl])
    raw=b[28+jl:]
    def acc(i):
        a=g['accessors'][i]
        v=g['bufferViews'][a['bufferView']]
        return np.frombuffer(raw,dtype={5126:'<f',5123:'<H',5125:'<I',5121:'u1'}[a['componentType']],count=a['count']*{'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
    return g,raw,acc
def loadset(folder):
    result={}
    tex=None
    for key in names:
        g,raw,acc=readglb(folder+'/'+key+'.glb')
        result[key]=[]
        for m in g['meshes']:
            p=m['primitives'][0]; a=p['attributes']
            pts=acc(a['POSITION'])[:,[0,2,1]]*[1,-1,1]
            idx=acc(p['indices']).reshape(-1,3)
            me=bpy.data.meshes.new(key+m['name'])
            me.from_pydata(pts.tolist(),[],idx.tolist())
            if 'COLOR_0' in a:
                c=acc(a['COLOR_0'])/65535
                cols=me.color_attributes.new(name='Paint',type='FLOAT_COLOR',domain='CORNER')
                cols.data.foreach_set('color',np.column_stack([c,np.ones(len(c))])[idx.ravel()].astype('f').ravel())
                mat=emissive('test',attr='Paint')
            else:
                if not tex:
                    v=g['bufferViews'][g['images'][0]['bufferView']]
                    o=v['byteOffset']
                    Path('tmp/reloaded.jpg').write_bytes(raw[o:o+v['byteLength']])
                    tex=bpy.data.images.load(str(root/'tmp/reloaded.jpg'))
                uv=acc(a['TEXCOORD_0'])[idx.ravel()].copy()
                uv[:,1]=1-uv[:,1]
                me.uv_layers.new(name='UVMap').data.foreach_set("uv",uv.ravel())
                mat=emissive('atlas',tex=tex)
            me.materials.append(mat)
            me.update()
            result[key].append(me)
    return result
def camera(w,h,bg=(0.48,0.56,0.64)):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=3
    sc.cycles.use_denoising=False
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('world')
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(*bg,1)
    cam=place(bpy.data.objects.new('ortho',bpy.data.cameras.new('ortho')))
    cam.location=(0,0,100)
    cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h)/100
    cam.data.clip_end=300
    sc.camera=cam
    return sc
def show(meshes,x,y,w,h,az,el,zoom=1):
    mat=Matrix.Rotation(math.radians(el-90),4,'X') @ Matrix.Rotation(math.radians(-az),4,'Z')
    points=np.array([tuple(mat@v.co) for me in meshes for v in me.vertices])
    lo,hi=points.min(0),points.max(0)
    center=(hi+lo)/2
    s=min(w/(hi[0]-lo[0]),h/(hi[1]-lo[1]))*zoom/100
    for me in meshes:
        ob=place(bpy.data.objects.new('display',me))
        ob.matrix_world=Matrix.Translation((x/100,y/100,0))@Matrix.Scale(s,4)@Matrix.Translation(-Vector(center))@mat
def finish(sc,file):
    sc.render.filepath=str(root/file)
    bpy.ops.render.render(write_still=True)
def compare(folder):
    reset()
    models=loadset(folder)
    w,h=1800,2250
    sc=camera(w,h)
    for i,k in enumerate(names):
        for j,(az,el) in enumerate([(0,0),(57,16),(165,7)]):
            show(models[k],(i%2)*900+j*300+150-w/2,h/2-225-(i//2)*450,278,398,az,el)
    finish(sc,'tmp/'+folder+'.png')
if 'refs' in args: compare('refs')
if 'gate' in args:
    reset();models=loadset('refs');sc=camera(1600,840);show(models['gate'],0,0,1510,800,180,4);finish(sc,'tmp/gate.png')
import paint
if 'atlas' in args:paint.atlas()
import forms
def getbox(g,acc):
    pos=np.vstack([acc(p['attributes']['POSITION']) for m in g['meshes'] for p in m['primitives']])
    return np.array([pos.min(0),pos.max(0)])
def models():
    reset()
    data={}
    for k in names:
        g,_,acc=readglb('refs/'+k+'.glb')
        box=getbox(g,acc)[:,[0,2,1]].copy()
        box[:,1]=-box[::-1,1]
        me=forms.build(k,box)
        print(k,len(me.polygons),limits[k],len(me.vertices))
        data[k]=me
    return data
if 'model' in args: models()
# The binary writer consumes the evaluated, triangulated Blender meshes. This keeps the
# JPEG stream identical across exports and the nodes truly at identity.
def export(k,me,jpg):
    g={'asset':{'version':'2.0','generator':'Blender 5.1 / Windbend'},'scene':0,
       'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'extensionsUsed':['KHR_materials_unlit'],
       'materials':[],'accessors':[],'bufferViews':[],'textures':[{'source':0,'sampler':0}],
       'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]}
    buf=bytearray()
    def view(blob):
        i=len(g['bufferViews'])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(blob)))
        buf.extend(blob);buf.extend(bytes(-len(buf)%4))
        return i
    def acc(data,typ):
        a=np.array(data,'<H' if typ=='SCALAR' else '<f')
        info=dict(bufferView=view(a.tobytes()),componentType=5123 if typ=='SCALAR' else 5126,count=len(a),type=typ)
        if typ=='VEC3':
            info.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(info)
        return len(g['accessors'])-1
    tex=me.uv_layers.active.data
    def yup(p):return tuple(float(x) if x!=0 else 0.0 for x in (p[0],p[2],-p[1]))
    for idx,(nm,mat) in enumerate([('hard','solid'),('hard-light','lit_shine')]):
        pts=[];nrm=[];uv=[];ids=[];table={}
        for p in me.polygons:
            if p.material_index!=idx:continue
            assert len(p.vertices)==3
            for li in p.loop_indices:
                j=me.loops[li].vertex_index
                v=yup(me.vertices[j].co)
                n=yup(p.normal)
                u=(float(tex[li].uv[0]),float(1-tex[li].uv[1]))
                h=(j,n,u)
                if h not in table:
                    table[h]=len(pts)
                    pts.append(v);nrm.append(n);uv.append(u)
                ids.append(table[h])
        if not ids:continue
        attr={'POSITION':acc(pts,'VEC3'),'NORMAL':acc(nrm,'VEC3'),'TEXCOORD_0':acc(uv,'VEC2')}
        g['materials'].append(dict(name=mat,extensions={'KHR_materials_unlit':{}},
            pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0,roughnessFactor=1)))
        g['nodes'].append(dict(name=nm,mesh=idx))
        g['scenes'][0]['nodes'].append(idx)
        g['meshes'].append(dict(name=nm,primitives=[dict(attributes=attr,indices=acc(ids,'SCALAR'),material=idx)]))
    g['images']=[dict(bufferView=view(jpg),name='Windbend',mimeType='image/jpeg')]
    g['buffers']=[dict(byteLength=len(buf))]
    js=json.dumps(g,separators=(',',':')).encode('utf8')
    js+=b' '*(-len(js)%4)
    Path('out/'+k+'.glb').write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(buf)+len(js),len(js),0x4e4f534a)+js+struct.pack('<II',len(buf),0x004e4942)+buf)

def audit(k):
    from mathutils.bvhtree import BVHTree
    from collections import Counter
    g,raw,acc=readglb('out/'+k+'.glb')
    r,_,ref=readglb('refs/'+k+'.glb')
    def roles(g):
        result=[]
        for node in g['nodes']:
            assert set(node)=={'mesh','name'}
            mesh=g['meshes'][node['mesh']]
            result.append((node['name'],mesh['name'],[g['materials'][p['material']]['name'] for p in mesh['primitives']]))
        return result
    assert roles(g)==roles(r),(k,roles(g),roles(r))
    assert np.array_equal(getbox(g,acc),getbox(r,ref))
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    v=g['bufferViews'][g['images'][0]['bufferView']]
    o=v['byteOffset']
    assert raw[o:o+v['byteLength']]==Path('tmp/paint.jpg').read_bytes()
    pmap={};faces=[];pieces=[]
    for m in g['meshes']:
        p=m['primitives'][0];a=p['attributes']
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
        n=acc(a['NORMAL'])
        assert np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-5)
        i=acc(p['indices']).reshape(-1,3)
        xyz=acc(a['POSITION'])
        uv=acc(a['TEXCOORD_0'])[i].astype('d')
        area=np.linalg.det(uv[:,1:,:]-uv[:,0:1,:])
        assert np.all(abs(area)>1e-11)
        assert uv.min()>=0 and uv.max()<=1
        pieces.append((len(faces),len(i)))
        cross=np.cross(xyz[i[:,1]]-xyz[i[:,0]],xyz[i[:,2]]-xyz[i[:,0]])
        assert np.all(np.linalg.norm(cross,axis=1)>1e-7)
        assert np.all((cross*n[i[:,0]]).sum(1)>0)
        if k.startswith('arrow') and m['name']=='hard-light':
            # World X of the extremity at mid height compared with upper and lower tails.
            def arrow_direction(table,read):
                a=read(table['meshes'][1]['primitives'][0]['attributes']['POSITION'])
                return np.sign(a[np.abs(a[:,1]-1.25)<.01,0].min()-a[a[:,1]>1.55,0].min())
            assert arrow_direction(g,acc)==arrow_direction(r,ref)
        # Check each triangle is contained in one padded paint rectangle.
        pixels=uv*[1024,-1024]+[0,1024]
        low,high=pixels.min(axis=1),pixels.max(axis=1)
        known=np.zeros(len(i),bool)
        for x,y,w,h in paint.tiles.values():
            known|=(low[:,0]>=x+5.99)&(high[:,0]<=x+w-5.99)&(low[:,1]>=y+5.99)&(high[:,1]<=y+h-5.99)
        assert np.all(known),k
        for tri in xyz[i]:faces.append(tuple(pmap.setdefault(tuple(p),len(pmap)) for p in tri))
    pts=list(pmap.keys())
    ed=Counter((f[i-1],f[i]) for f in faces for i in range(3))
    assert all(a!=b and count==1 and ed[b,a]==1 for (a,b),count in ed.items())
    assert len(faces)<=limits[k]
    def components(tris):
        par=list(range(len(pts)))
        def find(i):
            while par[i]!=i:i=par[i]
            return i
        for f in tris:
            for i in range(3):par[find(f[i])]=find(f[i-1])
        return {find(v) for f in tris for v in f}
    shells=len(components(faces))
    separate=[len(components(faces[start:start+num])) for start,num in pieces]
    assert shells=={'logs':6,'drums':3}.get(k,1)
    tree=BVHTree.FromPolygons(pts,faces,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(faces[i]).isdisjoint(faces[j])]
    if hits:
        print('crossings',len(hits),k,hits[:6])
        for i,j in hits[:2]:print(np.array(pts)[[faces[i],faces[j]]])
    span=min(math.dist(pts[i],pts[j]) for i,j in ed)
    print('tested',k,'components',shells,'shortest',round(span,4),'light tris',len(acc(g['meshes'][-1]['primitives'][0]['indices']))//3 if len(g['meshes'])>1 else 0)
    assert not hits and span>.01
    # Check the 4 cm rule by projecting face samples both ways along the normal.
    xyz=np.array(pts)[faces].astype('d')
    directions=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    directions/=np.linalg.norm(directions,axis=1)[:,None]
    probes=((.333,.333,.334),(.9,.05,.05),(.05,.9,.05),(.05,.05,.9))
    too_close=[]
    for h,tri in enumerate(xyz):
        for sample in probes:
            c=Vector(sample@tri)
            for sign in [1,-1]:
                direction=Vector(directions[h])*sign
                position,normal,other,distance=tree.ray_cast(c+.0001*direction,direction,.03989)
                if other is not None and h!=other and directions[h]@directions[other]>.91:
                    too_close.append((h,other,round(distance,5)))
    assert not too_close,(k,too_close[:8])
    return len(faces),shells,getbox(g,acc),roles(g),separate,span
if 'build' in args or not args:
    data=models()
    jpg=paint.atlas()
    for k,me in data.items():export(k,me,jpg)
if 'verify' in args or 'notes' in args or not args:
    checked={k:audit(k) for k in names}
if 'preview' in args:
    compare('out')
def detailed(keys,w,h,angles,filename):
    reset()
    data=loadset('out')
    sc=camera(w*len(angles),h*len(keys),(.67,.726,.799))
    sc.cycles.samples=5
    for i,k in enumerate(keys):
        for j,(az,el) in enumerate(angles):
            show(data[k],(j+.5-len(angles)/2)*w,(len(keys)/2-i-.5)*h,w*.95,h*.948,az,el)
    finish(sc,'tmp/'+filename+'.png')
if 'close' in args:
    detailed(['gate'],1580,800,[(179,4)],'bridge')
    detailed(['pylon','lamp'],510,800,[(0,0),(42,-8),(108,5)],'tall')

def far():
    reset()
    data=loadset('out')
    sc=camera(1140,1650,(.35,.46,.47))
    sc.cycles.samples=10
    # Projected sizes in pixels for a 900px viewport with FOVy 60 degrees.
    for i,(k,y,d) in enumerate(zip(names,[93,198,282,372,649,801,958,1065,1360,1550],[18,18,14,15,23,21,22,17,28,55])):
        for j,dist in enumerate((d,70,150)):
            a=[172,-165,46,-25,-79,22,24,-19,-12,177][i]
            mat=Matrix.Rotation(math.radians(-83),4,'X') @ Matrix.Rotation(math.radians(-a),4,'Z')
            f=450*math.sqrt(3)/dist
            for me in data[k]:
                ob=place(bpy.data.objects.new(k,me))
                ob.matrix_world=Matrix.Translation(([-2.97,.53,3.54][j],(825-y)/100,0))@Matrix.Scale(f/100,4)@mat
    finish(sc,'tmp/distance.png')
if 'review' in args or not args:
    far()
    for i in (0,5):
        detailed(names[i:i+5],365,354,[(0,0),(90,0),(180,0),(-90,0),(-36,25)],'turn'+str(i))
def board():
    reset()
    data=loadset('out')
    w,h=1600,1740
    sc=camera(w,h,(.924,.943,.975))
    sc.render.dither_intensity=0
    sc.cycles.samples=22
    sc.cycles.use_adaptive_sampling=False
    def rgb(hexvalue):
        a=np.array(list(bytes.fromhex(hexvalue)))/255.
        return tuple(np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4))
    def flat(s):return emissive('ink',rgb(s))
    rule=flat('bccde1')
    ink=flat('0b2048');blue=flat('0b54d5');pale=flat('385887');gold=flat('ffbf00')
    def framed(x0,y0,x1,y1,mat,z=-12,tilt=0,gradient=False):
        me=bpy.data.meshes.new("plate")
        me.from_pydata([((x-w/2)/100,(h/2-y)/100,z) for x,y in [(x0+tilt,y0),(x1+tilt,y0),(x1,y1),(x0,y1)]],[],[(0,3,2,1)])
        if gradient:
            attr=me.color_attributes.new(name='wash',type='FLOAT_COLOR',domain='CORNER')
            colors=[(*rgb(c),1) for c in mat]
            attr.data.foreach_set('color',np.array([colors[i] for i in [0,1,1,0]],'f').ravel())
            mat=emissive('wash',attr='wash')
        me.materials.append(mat);place(bpy.data.objects.new('artwork',me))
    def lettering(message,x,y,size,mat,anchor='CENTER',shear=0,spacing=1.08):
        f=bpy.data.curves.new('legend','FONT')
        f.align_x=anchor;f.align_y='CENTER'
        f.size=size/100;f.body=message;f.shear=shear;f.space_character=spacing
        f.materials.append(mat)
        ob=place(bpy.data.objects.new(message,f))
        ob.location=((x-w/2)/100,(h/2-y)/100,-10)
    def legend(key,x,y):
        lettering(key,x,y,30,blue,spacing=1.08)
    def view(k,x,y,width,height,a,e):
        show(data[k],x-w/2,h/2-y,width,height,a,e)
    # Presentation follows the rider plate. All geometry above this paper uses raw emission.
    framed(-3,-3,1603,574,('ffffff','e6edf5'),-18,gradient=True)
    for i,mat in enumerate([gold,blue,blue]):framed(38+17*i,27,50+17*i,59,mat,tilt=10)
    lettering('WINDBEND',105,46,63,ink,'LEFT',.21,1.03)
    lettering('ROAD',477,46,63,blue,'LEFT',.21,1.03)
    lettering('TRACKSIDE    /    10',1557,49,27,pale,'RIGHT',0,1.2)
    framed(40,78,1560,79.45,rule)
    view('gate',465,312,842,402,178,4)
    view('gate',1246,314,604,375,-30,8)
    legend('gate',800,543)
    for y in (574,936,1253):framed(0,y,1600,y+1.58,rule)
    for x,y,n in [(800,595,910),(471,959,1226),(1024,959,1226),(398,1278,1703),(842,1278,1703),(1163,1278,1703)]:
        framed(x,y,x+1.1,n,rule)
    for i,k in enumerate(['arrow-l','arrow-r']):
        view(k,217+i*800,732,366,275,180+(1-2*i)*5,4)
        view(k,605+i*800,732,307,246,(-1+2*i)*31,10)
        legend(k,400+i*800,900)
    for k,px,x1,x2,a,e,b,f,wid,ht in [
        ('bollard',240,127,354,-28,9,134,29,202,227),
        ('drums',747,619,884,22,15,-151,25,248,226),
        ('logs',1312,1162,1436,8,6,-128,17,217,231)]:
        view(k,x1,1076,wid,ht,a,e)
        view(k,x2,1076,268 if k=='logs' else wid,ht,b,f)
        legend(k,px,1219)
    for k,px,x1,x2,a,e,b,f,wid,ht in [
        ('lamp',201,108,294,-74,-27,132,16,159,373),
        ('pylon',621,515,729,1,3,-148,7,193,373),
        ('paperlamp',1003,928,1074,2,3,143,8,119,373),
        ('lantern',1380,1278,1480,3,3,151,15,189,373)]:
        view(k,x1,1474,wid,ht,a,e)
        view(k,x2,1474,wid,ht,b,f)
        legend(k,px,1703)
    finish(sc,'out/sheet.png')
if 'sheet' in args or not args:board()

def roundtrip():
    for k in names:
        reset()
        status=bpy.ops.import_scene.gltf(filepath=str(root/'out'/(k+'.glb')),merge_vertices=False)
        assert 'FINISHED' in status
        obs=bpy.context.scene.objects
        g,raw,acc=readglb('refs/'+k+'.glb')
        assert sorted(o.name for o in obs)==sorted(n['name'] for n in g['nodes'])
        count=0
        for ob in obs:
            assert ob.type=='MESH' and ob.matrix_world==Matrix.Identity(4)
            assert ob.data.name==ob.name and ob.data.uv_layers.active is not None
            assert ob.active_material.name==('lit_shine' if ob.name=='hard-light' else 'solid')
            count+=len(ob.data.polygons)
            assert len(ob.data.color_attributes)==0 and ob.data.shape_keys is None
            imgs=[n.image for n in ob.active_material.node_tree.nodes if n.type=='TEX_IMAGE']
            assert len(imgs)==1 and tuple(imgs[0].size)==(1024,1024)
        assert count<=limits[k]
        pts=np.array([(v.co.x,v.co.z,-v.co.y) for ob in obs for v in ob.data.vertices])
        np.testing.assert_allclose(np.array([pts.min(0),pts.max(0)]),getbox(g,acc),atol=1e-5)
        print('Blender glTF import OK',k,count)
if 'import' in args or not args:roundtrip()

def write_notes(results):
    from hashlib import sha256
    digest=sha256(Path('tmp/paint.jpg').read_bytes()).hexdigest()
    lines=[
        '# Windbend Road',
        '',
        'All ten GLBs embed the same 1024 × 1024 unlit Base Color JPEG at quality 98. Each paint region has six pixels of edge extension, giving 12 pixels between regions. Repeated parts reuse UVs.',
        '',
        'JPEG SHA-256  `'+digest+'`',
        '',
        '## Reference comparison',
        '',
        'The build rereads both files in each pair. All object and mesh names, material assignments, identity transforms and origins match. All six bounds match exactly before rounding. The table gives the common glTF bounds in metres, in X, Y, Z order with Y up.',
        '',
        'Every file has `hard` with `solid`. A tick in the light column means both files also have `hard-light` with `lit_shine`. Shells count connected surfaces after joining matching positions across UV and material seams. The next column counts each mesh separately in the order `hard`, then `hard-light`.',
        '',
        '| GLB | Tris / cap | Shells | Per mesh | Light | Min (m) | Max (m) | Names, origin, box |',
        '|---|---:|---:|---|:---:|---|---|---|'
    ]
    def xyz(p):
        return ', '.join(f'{x:.3f}' if abs(x)>.0005 else '0' for x in p)
    for k,(count,shell,box,roles,separate,shortest) in results.items():
        light='✓' if len(roles)>1 else '—'
        parts=' + '.join(str(i) for i in separate)
        lines.append(f'| {k}.glb | {count} / {limits[k]} | {shell} | {parts} | {light} | {xyz(box[0])} | {xyz(box[1])} | Match |')
    lines.extend([
        '',
        'The sign diffusers face glTF −Z, as in the references. Their points face −X for `arrow-l` and +X for `arrow-r`. Viewed from −Z on the sheet, the arrows consequently appear reversed relative to their filenames.',
        '',
        'All assembled shells passed closed-edge and triangle intersection checks. Normal rays sampled on each triangle found no similarly facing surface within 4 cm. The shortest edge is %.1f cm.'%(100*min(t[-1] for t in results.values())),
        '',
        '## Art review',
        '',
        'At 150 m the streetlamp shaft is barely a pixel wide. Up close, the paper lantern’s ribbing bends across the seven-sided shade, and grain repeats on the timber stack.',
        '',
        'Rebuild from the workspace with `node blender.mjs make.py`. The script also imports every export through Blender’s glTF importer and writes unlit turnaround and distance studies to `tmp/`.'
    ])
    Path('out/notes.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
if 'notes' in args or not args:write_notes(checked)
