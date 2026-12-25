"""Round trip through the Blender exporter and retain the authored action
streams (including quaternion signs and constant-key compression) exactly."""
import bpy,os,json,struct,copy
import numpy as np
from inspectglb import read
from preserve import region,clips,curves,stream
import rig

def export(o,arm):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in [o,arm]:ob.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/sampled.glb'),use_selection=True,
        export_format='GLB',export_apply=False,export_yup=True,export_force_sampling=True,
        export_animation_mode='ACTIONS',export_animations=True,export_frame_step=2,
        export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,
        export_anim_single_armature=True,export_texcoords=True,export_normals=True,
        export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,
        export_image_format='AUTO',export_loglevel=-1)
    rig.action(arm,None,1)
    g,b=read('tmp/sampled.glb')
    ref,r=read('refs/m5-arm.glb')
    print('Sampled',g['meshes'],g['skins'],g['materials'],g['images'])
    print('Clip check',clips(g)==clips(ref),clips(g))
    assert clips(g)==clips(ref) and set(curves(g))==set(curves(ref))
    assert len(g['meshes'])==len(g['skins'])==len(g['images'])==len(g['materials'])==1
    assert [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]==[ref['nodes'][i]['name'] for i in ref['skins'][0]['joints']]
    # Reuse the reference indices for the original hierarchy, animation and
    # inverse binds. Rebuild the entire BIN chunk so no previous mesh survives.
    assert set(g['meshes'][0]['primitives'][0]['attributes'])=={'NORMAL','POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    data=copy.deepcopy(ref)
    data['meshes']=g['meshes']
    data['meshes'][0]['name']='arm'
    data['materials']=[{'name':'body','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0}}]
    data['textures']=[{'source':0}]
    data['bufferViews']=[]
    data['accessors']=[]
    binary=bytearray()
    def append(view,raw):
        binary.extend(b'\0'*(-len(binary)%4))
        view=dict(view,byteOffset=len(binary),byteLength=len(raw),buffer=0)
        binary.extend(raw);data['bufferViews'].append(view)
        return len(data['bufferViews'])-1
    def accession(src,buf,i):
        a=src['accessors'][i];v=a['bufferView']
        j=append(src['bufferViews'][v],buf[region(src,v)])
        data['accessors'].append(dict(a,bufferView=j))
    prim=g['meshes'][0]['primitives'][0]
    assert sorted([prim['indices'],*prim['attributes'].values()])==list(range(6))
    for i in range(6):accession(g,b,i)
    for i in range(6,len(ref['accessors'])):accession(ref,r,i)
    jpg=open('tmp/briar.jpg','rb').read()
    assert len(jpg)<=300000 and jpg[:2]==b'\xff\xd8'
    data['images']=[{'name':'Briar','mimeType':'image/jpeg','bufferView':append({},jpg)}]
    data['buffers']=[{'byteLength':len(binary)}]
    binary+=b'\0'*(-len(binary)%4)
    data['asset']=g['asset']
    js=json.dumps(data,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    dest='out/m5-arm.glb'
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(binary),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(binary),b'BIN\0'))
        f.write(binary)
    verify(dest)
def verify(path):
    a,r=read('refs/m5-arm.glb')
    g,b=read(path)
    assert a['nodes']==g['nodes'] and a['skins']==g['skins']
    assert clips(a)==clips(g) and curves(a)==curves(g)
    assert g['animations']==a['animations']
    print('Animation | reference (s) | output (s)')
    for k,(start,end) in clips(a).items():
        x,y=clips(g)[k]
        print(k,round(end-start,6),round(y-x,6))
    for i in range(6,len(a['accessors'])):
        assert np.array_equal(stream(a,r,i),stream(g,b,i))
    prim=g['meshes'][0]['primitives'][0]
    def att(s):return stream(g,b,prim['attributes'][s])
    p=att('POSITION')
    assert np.max(np.abs(np.ptp(p,axis=0)/np.ptp(stream(a,r,0),axis=0)-1))<.05
    assert np.allclose(np.linalg.norm(att('NORMAL'),axis=1),1,atol=.0001)
    assert np.allclose(att('WEIGHTS_0').sum(1),1,atol=.00001)
    assert att('JOINTS_0').max()<=7
    assert np.max(att('TEXCOORD_0'))<=1 and np.min(att('TEXCOORD_0'))>=0
    assert 'cameras' not in g and len(g['materials'])==1
    assert os.path.getsize(path)<700000
    tr=len(stream(g,b,prim['indices']))//3
    assert tr<=3000
    print('Verified all bind matrices, all original sample times and data.',tr,'triangles,',len(p),'UV-split vertices,',os.path.getsize(path),'bytes')

def bound_check(o,arm):
    """Check skinning after the glTF importer has split vertices on UV seams."""
    from mathutils.bvhtree import BVHTree
    from make import readpose
    m=o.data
    assert o.parent==arm and len(arm.data.bones)==8 and len(bpy.data.actions)==10
    assert not m.shape_keys and len(m.color_attributes)==0 and len(m.uv_layers)==1
    assert len(m.materials)==1 and m.materials[0].name=='body'
    im=next(n.image for n in m.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    p=readpose(o)
    unique,keep,reidx=np.unique(p,axis=0,return_index=True,return_inverse=True)
    reidx=reidx.ravel()
    ids=np.array([[reidx[j] for j in poly.vertices] for poly in m.polygons])
    edge=np.concatenate([ids[:,[j-1,j]] for j in range(3)])
    assert {tuple(q) for q in edge}=={tuple(q[::-1]) for q in edge}
    e,cnt=np.unique(np.sort(edge,axis=1),return_counts=True,axis=0)
    assert (cnt==2).all()
    adj=[set() for v in unique]
    for a,b in e:
        adj[a].add(b);adj[b].add(a)
    seen={0};group=[0]
    for i in group:
        for j in adj[i]:
            if j not in seen:group.append(j);seen.add(j)
    assert len(seen)==len(unique)
    print('One welded surface.',len(unique),'positions,',len(e),'edges,',len(ids),'triangles')
    assert max(len(v.groups) for v in m.vertices)<=4
    def measure(p):return np.linalg.norm(p[e[:,1]]-p[e[:,0]],axis=1)
    rest=measure(unique);assert rest.min()>=.03
    polys=ids.tolist()
    fcount=0
    for act in bpy.data.actions:
        lo=100;hi=0
        for frame in range(round(act.frame_range[0]),round(act.frame_range[1])+1):
            rig.action(arm,act.name,frame)
            pose=readpose(o);p=pose[keep]
            # Coincident seam duplicates must never open as the pose changes.
            assert np.allclose(pose,p[reidx],atol=.000002,rtol=0)
            assert np.isfinite(pose).all()
            e_ratio=measure(p)/rest/arm.pose.bones['b0'].scale.x
            lo=min(lo,e_ratio.min());hi=max(hi,e_ratio.max())
            tree=BVHTree.FromPolygons(p.tolist(),polys,all_triangles=True)
            assert not any(i<j and not set(polys[i]).intersection(polys[j]) for i,j in tree.overlap(tree))
            fcount+=1
        print('skin',act.name,'edge ratio after root scale',round(float(lo),3),round(float(hi),3))
    print('All',fcount,'reimported frames checked for finite positions, open seams and surface crossings.')
    rig.action(arm,None,1)

def notes():
    g,b=read('out/m5-arm.glb')
    jpeg=b[region(g,g['images'][0]['bufferView'])]
    n=len(stream(g,b,g['meshes'][0]['primitives'][0]['indices']))//3
    with open('out/notes.md','w') as f:
        f.write(f"""# The Unopened · one arm

{n:,} triangles in one connected shell. No loose pieces. One 1024 × 1024 JPEG base colour texture ({len(jpeg):,} bytes) on `body`. The GLB is {os.path.getsize('out/m5-arm.glb'):,} bytes.

All ten actions match the reference names, durations and samples. The root continues below the floor as in the original. The sheet shows the arm at rest in `idle` above eight motion frames. The grey traveller stands 1.6 m tall.

**What I’d improve**  
The curl is still a little angular close up. Some underside thorns sink into the floor during the slam, and the original `wilt` animation narrows the vine as it sinks.

Rebuild with `node blender.mjs make.py`.
""")
