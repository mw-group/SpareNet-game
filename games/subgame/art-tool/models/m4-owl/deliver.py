"""Export sampled animation, recover the exact source floats, verify on disk."""
import bpy,os,struct,json
import numpy as np
from rig import action
from preserve import read,clips,region,curves,stream
def export(o,arm):
    action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in [o,arm]:ob.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/raw.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,
        export_anim_single_armature=True,export_texcoords=True,export_normals=True,export_vertex_color='NONE',
        export_skins=True,export_influence_nb=4,export_optimize_animation_size=False,export_rest_position_armature=True,
        export_image_format='AUTO',export_jpeg_quality=98,export_loglevel=-1)
    action(arm,None,1)
def save(g,data,path):
    data+=b'\0'*(-len(data)%4)
    g['buffers']=[dict(byteLength=len(data))]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(data)+28+len(js),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
def assemble(dest='out/m4-owl.glb'):
    src,r=read('refs/m4-owl.glb')
    g,b=read('tmp/raw.glb')
    assert len(g['samplers'])==1
    assert clips(src)==clips(g) and curves(src).keys()==curves(g).keys()
    assert [n['name'] for n in g['nodes']]==[n['name'] for n in src['nodes']]
    assert src['skins'][0]['joints']==g['skins'][0]['joints']
    # Only use the reference armature, bind matrices, and its already sampled
    # actions. Keep the exported mesh streams and their skin joint indices.
    db=bytearray()
    views=[];accessors=[];lookup={}
    def append(data,view):
        db.extend(b'\0'*(-len(db)%4))
        v=dict(view,byteOffset=len(db),byteLength=len(data))
        db.extend(data);views.append(v)
        return len(views)-1
    def add(n,source=False):
        if (source,n) not in lookup:
            doc,bin=(src,r) if source else (g,b)
            a=doc['accessors'][n]
            k=a['bufferView']
            j=append(bin[region(doc,k)],doc['bufferViews'][k])
            lookup[source,n]=len(accessors)
            accessors.append(dict(a,bufferView=j))
        return lookup[source,n]
    for mesh in g['meshes']:
        mesh['name']='owl'
        for prim in mesh['primitives']:
            prim['attributes']={k:add(i) for k,i in prim['attributes'].items()}
            prim['indices']=add(prim['indices'])
    g['nodes']=src['nodes']
    g['skins']=src['skins']
    for sk in g['skins']:sk['inverseBindMatrices']=add(sk['inverseBindMatrices'],True)
    g['animations']=src['animations']
    for a in g['animations']:
        for sam in a['samplers']:
            for k in ['input','output']:sam[k]=add(sam[k],True)
    jpeg=open('tmp/paint.jpg','rb').read()
    g['images']=[{'bufferView':append(jpeg,dict(buffer=0)),'mimeType':'image/jpeg','name':'Gouache'}]
    g['textures']=[{'source':0,'sampler':0}]
    for m in g['materials']:
        m['pbrMetallicRoughness']={'baseColorTexture':{'index':0},'metallicFactor':0.}
    g['accessors']=accessors;g['bufferViews']=views
    save(g,db,dest)
def verify(dest):
    g,b=read(dest);src,r=read('refs/m4-owl.glb')
    assert g['nodes']==src['nodes']
    assert np.array_equal(stream(src,r,src['skins'][0]['inverseBindMatrices']),stream(g,b,g['skins'][0]['inverseBindMatrices']))
    assert len(g['meshes'])==1 and g['meshes'][0]['name']=='owl'
    assert set(m['name'] for m in g['materials'])=={'body','eyes_shine'}
    assert len(g['materials'])==2 and len(g['images'])==1 and len(g['textures'])==1
    assert 'cameras' not in g and 'extensionsRequired' not in g
    img=g['images'][0];pic=b[region(g,img['bufferView'])]
    assert pic[:2]==b'\xff\xd8' and len(pic)<=260000
    assert os.stat(dest).st_size<550000
    tr=0;pos=[]
    for prim in g['meshes'][0]['primitives']:
        att=prim['attributes']
        assert set(att.keys())==set(['POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'])
        positions=stream(g,b,att['POSITION']);pos.append(positions)
        weights=stream(g,b,att['WEIGHTS_0'])
        assert weights.shape[1]==4 and np.max(abs(weights.sum(1)-1))<1e-5
        assert np.allclose(np.linalg.norm(stream(g,b,att['NORMAL']),axis=1),1,atol=1e-4)
        tr+=g['accessors'][prim['indices']]['count']//3
    p=np.concatenate(pos)
    q=np.concatenate([stream(src,r,a['attributes']['POSITION']) for a in src['meshes'][0]['primitives']])
    assert np.max(abs(np.ptp(p,axis=0)/np.ptp(q,axis=0)-1))<.05 and abs(p[:,1].min())<.0001
    assert tr<=2700
    print('file',os.stat(dest).st_size,'jpeg',len(pic),'tris',tr,'gltf size',np.ptp(p,axis=0))
    assert clips(src)==clips(g)
    ref=curves(src);new=curves(g)
    assert new.keys()==ref.keys()
    for k,sa in new.items():
        for field in ['input','output']:assert np.array_equal(stream(src,r,ref[k][field]),stream(g,b,sa[field]))
    print('All',len(new),'channels identical. Clip durations in seconds, reference and delivered')
    for k,(a,z) in clips(src).items():
        i,j=clips(g)[k]
        print(k,round(z-a,6),round(j-i,6))

def notes(triangles):
    path='out/m4-owl.glb'
    g,b=read(path)
    jpg=len(b[region(g,g['images'][0]['bufferView'])])
    with open('out/notes.md','w') as f:
        f.write(f"""# The paper owl

- {triangles:,} triangles in one skinned mesh, {os.stat(path).st_size:,} bytes in the GLB
- Two connected shells before UV and material splits. The crown, thorns and leaves form one. The owl, wings, tail and feet form the other.
- One embedded 512 × 512 base colour JPEG, {jpg:,} bytes. The 25 UV islands have at least 9 pixels between them.
- The rest pose stands 1.569 m high with a 3.191 m wingspan.
- All 11 actions match the reference durations, sample times and values. The beak tip follows `mouth` with a softer blend into the cheeks.

The innermost wing folds still look angular in profile. At 12 m the little ink marks disappear before the seal and stamp frames do.

Rebuild with `node blender.mjs make.py`. The built-in image tool made `turnaround.png` from `concept-prompt.txt`. The bake uses this painting and the new mesh.
""")
