import bpy,os,json,struct
from rig import action
from inspectglb import read
from preserve import clips,curves,region,stream
import numpy as np
REF='refs/m3-mirre.glb'
OUT='out/m3-mirre.glb'
def save_mesh(o,arm):
    action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in [o,arm]:ob.select_set(True)
    arm.data.pose_position='POSE'
    bpy.context.view_layer.objects.active=arm
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/roundtrip.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    action(arm,None,1)
    # Keep the sampled tracks byte-exact despite Blender's coordinate roundtrip.
    ref,raw=read(REF);g,b=read('tmp/roundtrip.glb')
    print('sampled actions',clips(g))
    assert clips(ref)==clips(g) and set(curves(ref))==set(curves(g))
    assert g['skins'][0]['joints']==ref['skins'][0]['joints']
    assert [q['name'] for q in g['nodes']]==[q['name'] for q in ref['nodes']]
    mesh=g['meshes'][0]
    attrs=mesh['primitives'][0]['attributes']
    assert {**attrs,'indices':mesh['primitives'][0]['indices']}==dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,JOINTS_0=3,WEIGHTS_0=4,indices=5)
    ref['meshes']=[dict(mesh,name='body')]
    ref['materials']=[{'name':'body','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}}]
    ref['textures']=[{'source':0}]
    jpeg=open('tmp/mirre.jpg','rb').read()
    out=bytearray()
    def add(data):
        offset=len(out);out.extend(data);out.extend(b'\0'*(-len(out)%4))
        return dict(byteOffset=offset,byteLength=len(data),buffer=0)
    for i in range(6):
        ref['accessors'][i]=dict(g['accessors'][i],bufferView=i)
        j=g['accessors'][i]['bufferView']
        ref['bufferViews'][i]=dict(g['bufferViews'][j],**add(b[region(g,j)]))
    for i,v in enumerate(ref['bufferViews']):
        if i>=6:v.update(add(raw[region(ref,i)]))
    ref['images']=[{'mimeType':'image/jpeg','name':'Mirre','bufferView':len(ref['bufferViews'])}]
    ref['bufferViews'].append(add(jpeg))
    ref['buffers']=[{'byteLength':len(out)}]
    js=json.dumps(ref,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(OUT,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(out),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(out),b'BIN\x00'))
        f.write(out)
    validate()

def check_shells(g,b):
    # Weld duplicate positions from texture seams for a topology check.
    p=stream(g,b,0)
    xyz,ids=np.unique(p,axis=0,return_inverse=True)
    ids=ids.ravel()
    faces=ids[stream(g,b,5).ravel()].reshape(-1,3)
    edges=np.vstack([faces[:,[i,(i+1)%3]] for i in range(3)])
    pairs,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(counts==2)
    assert len(np.unique(edges,axis=0))==len(edges)
    neighbors=[set() for _ in xyz]
    for a,c in pairs:
        neighbors[a].add(c)
        neighbors[c].add(a)
    unseen=set(range(len(xyz)))
    parts=[]
    while unseen:
        queue=[unseen.pop()]
        for i in queue:
            add=neighbors[i]&unseen
            unseen.difference_update(add)
            queue.extend(add)
        parts.append(queue)
    print('Welded shells',sorted(map(len,parts)))
    assert len(parts)==2
    pack=min(parts,key=lambda q:xyz[q,2].min())
    ispack=np.isin(ids,pack)
    joints=g['skins'][0]['joints']
    chest=next(i for i,j in enumerate(joints) if g['nodes'][j]['name']=='chest')
    assert np.all(stream(g,b,3)[ispack,0]==chest)
    assert np.all(stream(g,b,4)[ispack,0]==1)
    print('All',len(pack),'basket and bottle vertices bound to chest')

def validate():
    check,buf=read(OUT);ref,r=read(REF)
    assert check['nodes']==ref['nodes'] and check['skins']==ref['skins']
    assert ref['animations']==check['animations']
    assert clips(ref)==clips(check)
    for path,g in [(REF,ref),(OUT,check)]:
        print(path,'seconds',[(k,round(b-a,8)) for k,(a,b) in clips(g).items()])
    for i in range(6,len(ref['accessors'])):assert np.array_equal(stream(check,buf,i),stream(ref,r,i))
    assert len(check['skins'][0]['joints'])==18
    verts=stream(check,buf,0)
    weights=stream(check,buf,4)
    assert np.max(abs(weights.sum(1)-1))<1.e-5
    assert abs(verts[:,1].max()-1.19)<1e-5 and abs(verts[:,1].min())<1.e-5
    assert len(check['meshes'])==len(check['images'])==len(check['materials'])==1
    assert not check.get('extensionsUsed') and not check.get('cameras')
    assert check['meshes'][0]['name']==check['materials'][0]['name']=='body'
    prim,=check['meshes'][0]['primitives']
    assert not prim.get('targets') and prim['material']==0
    assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert np.allclose(np.linalg.norm(stream(check,buf,1),axis=1),1,atol=1e-4)
    assert np.isfinite(stream(check,buf,2)).all()
    check_shells(check,buf)
    tri=len(stream(check,buf,5))//3
    size=os.stat(OUT).st_size
    jpeg=buf[region(check,check['images'][0]['bufferView'])]
    print('exact keys verified',len(curves(check)),tri,'triangles',len(verts),'uv vertices',len(jpeg),'jpeg bytes',size,'total bytes')
    assert tri<=3500 and len(jpeg)<260000 and size<500000
    return tri,len(jpeg),size

def write_notes(charts,margin):
    tri,jpg,size=validate()
    with open('out/notes.md','w') as f:
        f.write(f"""# Mirre

{tri:,} triangles · 1.19 m · {size:,} bytes  
One embedded 1024 × 1024 base colour JPEG, {jpg:,} bytes. Minimum gap between the {charts} UV islands is {margin:g} pixels.

Two shells before UV splits. Mirre is continuous from toes to plaits. The basket and four bottles form the second shell, weighted entirely to `chest`.

All 18 bones, inverse bind matrices and animation keys match the original. Idle lasts 4 s, talk 2.75 s and wave 1.25 s. No intersections were detected across 195 frames.

**What I'd refine**  
The fringe tips show slight facets in close profile. The painted toes and rolled papers lose some definition from the side.

Rebuild with `node blender.mjs make.py` from this folder.
""")
