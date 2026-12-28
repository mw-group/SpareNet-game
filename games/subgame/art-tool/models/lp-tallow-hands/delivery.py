"""Write viewmodels directly from the triangulated Blender meshes.
The writer keeps the UV texture as one original embedded JPEG with no exporter transcoding.
"""
import bpy
from mathutils import Matrix, Vector
from pathlib import Path
import numpy as np
import json,struct,math,hashlib
import __main__ as app

names=['gun','gun-light','hands']
materials=['solid','lit_shine','wax']
def save(file,group):
    j=dict(asset=dict(version='2.0',generator='Blender 5.1 • Tallow'),scene=0,scenes=[dict(nodes=[0,1,2])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
    blob=bytearray()
    def raw(b):
        blob.extend(bytes((-len(blob))%4))
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(b)))
        blob.extend(b)
        return len(j['bufferViews'])-1
    def data(arr,t):
        a=np.asarray(arr,dtype='<u2' if t=='SCALAR' else '<f4')
        assert np.isfinite(a).all()
        item=dict(bufferView=raw(a.tobytes()),componentType=5123 if t=='SCALAR' else 5126,count=len(a),type=t)
        if t=='VEC3':
            item.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        j['accessors'].append(item)
        return len(j['accessors'])-1
    def yup(p):return (p.x,p.z,-p.y)
    for k,ob in enumerate(group):
        me=ob.data
        points=[];normals=[];uvs=[];idx=[];seen={}
        uv=me.uv_layers.active
        for poly in me.polygons:
            assert len(poly.vertices)==3
            for loop in poly.loop_indices:
                v=me.loops[loop].vertex_index
                s,t=uv.data[loop].uv
                key=(v,s,t)
                if key not in seen:
                    seen[key]=len(points)
                    points.append(yup(me.vertices[v].co))
                    no=me.vertices[v].normal
                    normals.append(yup(no if no.length>.01 else poly.normal))
                    uvs.append((s,1-t))
                idx.append(seen[key])
        prim=dict(attributes=dict(POSITION=data(points,'VEC3'),NORMAL=data(normals,'VEC3'),TEXCOORD_0=data(uvs,'VEC2')),indices=data(idx,'SCALAR'),material=k)
        j['meshes'].append(dict(name=['gun','gun.001','hands'][k],primitives=[prim]))
        j['nodes'].append(dict(name=names[k],mesh=k))
        j['materials'].append(dict(name=materials[k],doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.75),extensions={'KHR_materials_unlit':{}}))
    j['extensionsUsed']=['KHR_materials_unlit']
    j['images']=[dict(name='Tallow',bufferView=raw(Path('tmp/Tallow.jpg').read_bytes()),mimeType='image/jpeg')]
    j['textures']=[dict(source=0)]
    j['buffers']=[dict(byteLength=len(blob))]
    blob.extend(bytes((-len(blob))%4))
    jb=json.dumps(j,separators=(',',':')).encode('ascii')
    jb+=b' '*((-len(jb))%4)
    file.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(jb)+len(blob)+28,len(jb),b'JSON')+jb+struct.pack('<I4s',len(blob),b'BIN\0')+blob)

def read(file):
    d=file.read_bytes()
    n=struct.unpack_from('<I',d,12)[0]
    j=json.loads(d[20:n+20])
    def view(k):
        b=j['bufferViews'][k]
        i=28+n+b.get('byteOffset',0)
        return memoryview(d)[i:i+b['byteLength']]
    def data(k):
        a=j['accessors'][k]
        c={'VEC3':3,'SCALAR':1,'VEC2':2}[a['type']]
        return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*c,offset=a.get('byteOffset',0)).reshape(-1,c)
    parts={};allpoints=[];triangles=0;counts=[];boxes=[]
    jpeg=None
    if j.get('images'):
        assert len(j['images'])==len(j['textures'])==1
        jpeg=bytes(view(j['images'][0]['bufferView']))
        assert jpeg[:2]==b'\xff\xd8'
    for node in j['nodes']:
        assert set(node.keys())=={'name','mesh'}
        mesh=j['meshes'][node['mesh']]
        prim=mesh['primitives'][0]
        parts[node['name']]=(mesh['name'],j['materials'][prim['material']]['name'])
        att=prim['attributes']
        verts=data(att['POSITION']);ids=data(prim['indices']).reshape(-1,3)
        boxes.append([verts.min(0),verts.max(0)])
        allpoints.extend(verts);triangles+=len(ids)
        if jpeg:
            assert set(att)=={'POSITION','NORMAL','TEXCOORD_0'}
            assert np.allclose(np.linalg.norm(data(att['NORMAL']),axis=1),1,atol=.003)
            uv=data(att['TEXCOORD_0'])
            assert uv.min()>0 and uv.max()<1 and ids.max()<len(verts)
            assert len(mesh['primitives'])==1
            a,b,c=verts[ids].transpose(1,0,2)
            areas=np.linalg.norm(np.cross(b-a,c-a),axis=1)
            assert areas.min()>1e-11
            _,weld=np.unique(verts,axis=0,return_inverse=True)
            parent=list(range(len(verts)))
            def root(i):
                while i!=parent[i]:
                    parent[i]=parent[parent[i]];i=parent[i]
                return i
            for a,b,c in weld[ids]:
                parent[root(b)]=root(a);parent[root(c)]=root(a)
            counts.append(len(set(map(root,weld))))
    lo,hi=np.min(allpoints,axis=0),np.max(allpoints,axis=0)
    return parts,np.array([lo,hi]),triangles,counts,jpeg,np.array(boxes)

def fmt(a):
    return '('+', '.join(f'{x:.4f}' for x in a)+')'
def verify():
    lines=['# Tallow  /  First-person set','',
        'Measurements read back from the GLBs. Dimensions are in metres, in glTF X, Y, Z order. Shells are counted per object after welding identical positions across UV seams.','',
        '| File | Triangles / limit | Shells | gun + gun-light + hands | Largest size change |',
        '|---|---:|---:|---|---:|']
    extra=[]
    for name,limit in zip(app.models,[5600,3840,3260]):
        f='hold-'+name+'.glb'
        ref,rbox,_,_,_,rb=read(Path('refs')/f)
        obj,box,tris,count,jpeg,boxes=read(Path('out')/f)
        assert ref==obj and jpeg==Path('tmp/Tallow.jpg').read_bytes()
        diff=np.abs(np.diff(box,axis=0)/np.diff(rbox,axis=0)-1).max()
        print(f,tris,count,'size change',diff,'max corner delta per object in mm',np.max(np.abs(rb-boxes),axis=1)*1000)
        assert tris<=limit and diff<.02
        lines.append(f'| {f} | {tris} / {limit} | {sum(count)} | {" + ".join(map(str,count))} | {100*diff:.2f}% |')
        extra+=[f'| {name} ref | {fmt(rbox[0])} | {fmt(rbox[1])} | {fmt(rbox[1]-rbox[0])} |',
                f'| {name} new | {fmt(box[0])} | {fmt(box[1])} | {fmt(box[1]-box[0])} |']
    lines+=['','| Bounds | Minimum | Maximum | Dimensions |','|---|---|---|---|']+extra
    lines+=['','All three pairs match on node, mesh data and material names. Each has the same identity transforms and origin (0, 0, 0) as its source. Muzzles point along +Z in glTF, equivalent to Blender −Y.','','| Object | Mesh data | Material |','|---|---|---|']
    lines += [f'| {name} | {mesh} | {mat} |' for name,(mesh,mat) in obj.items()]
    lines += ['', 'One byte-identical 1024 × 1024 JPEG at quality 98, with 12 px between packed regions. Shared patterns include the hands, sleeves, and trigger guards. Each primitive has positions, normals and one UV set. No vertex colors.','', 'JPEG SHA-256  `'+hashlib.sha256(jpeg).hexdigest()+'`','',
        'The box comparison uses each complete model. To keep the pistol sight substantial at close range, I widened it from 6 to 12 mm. The sight and other individual fittings keep their roles but their local bounds differ slightly.', '',
        '## Art notes','','At very close range the curled fingertips still have angular sides. The smallest dial marks and cuff stitching soften with mipmapping. The light and metal reflections are fixed in the paint.','',
        'Rebuild with `node blender.mjs make.py`. Reference renders use `node blender.mjs make.py refs`. Reimport checks use `node blender.mjs make.py imports` and `node blender.mjs make.py clearance`.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
def finish(ms,groups):
    for m,group in zip(ms,groups):save(Path('out/hold-'+m.name+'.glb'),group)
    verify()
    sheet(groups)

def solid(name,rgb):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    t=mat.node_tree;t.nodes.clear()
    em=t.nodes.new('ShaderNodeEmission');out=t.nodes.new('ShaderNodeOutputMaterial')
    em.inputs[0].default_value=tuple((np.array(rgb)/255)**2.2)+(1.,)
    t.links.new(em.outputs[0],out.inputs[0])
    return mat
def sheet(groups):
    from studio import material
    width=1600;height=1510
    gold=solid('Gold',(255,199,117))
    hair=solid('Fine',(97,106,116))
    light=solid('Ice',(180,195,206))
    def loc(x,y,z):return ((x-width/2)*.001,(height/2-y)*.001,z)
    def text(s,x,y,sz,mat,track=1.15,align='LEFT'):
        d=bpy.data.curves.new(s,type='FONT')
        d.body=s;d.size=sz*.001;d.space_character=track;d.align_x=align;d.align_y='CENTER'
        ob=bpy.data.objects.new(s,d)
        ob.location=loc(x,y,1)
        bpy.context.collection.objects.link(ob)
        d.materials.append(mat)
    def rect(x,y,w,h,mat,z=1):
        bpy.ops.mesh.primitive_plane_add(size=1,location=loc(x+w/2,y+h/2,z))
        ob=bpy.context.object;ob.scale=(w*.001,h*.001,1);ob.data.materials.append(mat)
    v,u=np.mgrid[0:height,0:width]
    a=(u-800)/800;b=(v-height/2)/(height/2)
    g=np.exp(-.78*(a*a+b*b))*.54+.39*np.sin(2*np.pi*(v+28)/925)**2+.09
    rgb=(np.array([29,38,52])+g[...,None]*[28,32,40])/255
    im=bpy.data.images.new('Mount',width,height,alpha=False,float_buffer=False)
    pix=np.ones((height,width,4),np.float32);pix[:,:,:3]=rgb
    im.pixels.foreach_set(pix.ravel());im.update()
    rect(-1,-1,width+2,height+2,material('Slate',im),-2)
    text('TALLOW',48,42,34,gold,1.5)
    rect(251,41,885,1.2,hair)
    text('FIRST PERSON    /    1024 × 1024    /    UNLIT',1550,42,17,light,1.16,'RIGHT')
    def place(group,v,rect,angle):
        x,y,w,h=rect
        rot=Matrix.Rotation(math.radians(angle),4,'Z')@Vector(v).to_track_quat('Z','Y').inverted().to_matrix().to_4x4()
        arr=np.array([tuple(rot@p.co) for ob in group for p in ob.data.vertices])
        box=arr.max(0)-arr.min(0)
        sc=min(w/box[0],h/box[1])*.001
        ctr=rot.inverted()@Vector(tuple((arr.min(0)+arr.max(0))*.5))
        app.display(group,v,ctr,*loc(x+w/2,y+h/2,0)[:2],sc,math.radians(angle))
    for i,group in enumerate(groups):
        y=82+i*468
        text('0'+str(i+1),51,y+30,17,light,1.16)
        text('hold-'+app.models[i],95,y+29,31,gold,1.08)
        t=sum(len(o.data.polygons) for o in group)
        text(f'{t:,} TRIANGLES',96,y+59,14,light,1.15)
        place(group,(-1,.52,.30),(40,y+15,745,417),-6)
        place(group,(1,-.67,.32),(805,y+10,754,422),3)
        rect(45,y+451,1510,1.1,hair)
    for group in groups:
        for ob in group:bpy.data.objects.remove(ob,do_unlink=True)
    app.render('out/sheet.png',width,height,1.6)

def roundtrip():
    # Import the saved buffers with Blender's glTF add-on. Reuse the image
    # found on each imported material in a direct-to-camera emission node.
    from studio import material
    app.clean()
    for i,name in enumerate(app.models):
        path=app.base/f'out/hold-{name}.glb'
        bpy.ops.import_scene.gltf(filepath=str(path))
        group=list(bpy.context.selected_objects)
        assert len(group)==3
        for ob in group:
            im=next(n.image for n in ob.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
            assert tuple(im.size)==(1024,1024)
            ob.data.materials[0]=material('Test',im)
        x=(i-1)
        app.display(group,(-.46,1,.44),(0,.03,0),x,.51,.76)
        app.display(group,(.5,-1,.3),(0,-.1,0),x,-.30,.66)
        for j,meters in enumerate((3,8,20)):
            app.display(group,(-1,.2,.2),(0,.12,-.08),x-.235+.32*j,-.72,1/meters)
        for ob in group:bpy.data.objects.remove(ob,do_unlink=True)
    app.render('tmp/imports.png',1800,1080,3)
