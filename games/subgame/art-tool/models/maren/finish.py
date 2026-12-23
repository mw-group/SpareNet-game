"""Sample the three bound Blender actions, preserving the original rig to float precision."""
import bpy,os,numpy as np,struct,json
from inspectglb import read
from preserve import stream,clips,curves,region
import rig
def export(body,arm,path):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in (body,arm):o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=True,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
def deliver(path,dest):
    ref,r=read('refs/maren.glb')
    g,b=read(path)
    assert g['skins']==ref['skins']
    assert [n['name'] for n in g['nodes']]==[n['name'] for n in ref['nodes']]
    channels=curves(ref);sampled=curves(g)
    assert clips(ref)==clips(g) and set(channels)==set(sampled)
    peak=0
    for k,sa in sampled.items():
        ra=channels[k]
        src=stream(ref,r,ra['output'])
        vals=stream(g,b,sa['output'])
        if len(src)==2 or len(vals)==2:
            if len(src)>2: assert np.max(abs(src-src[0]))<.0001
            src=src[[0,-1]];vals=vals[[0,-1]]
        else:assert np.array_equal(stream(ref,r,ra['input']),stream(g,b,sa['input'])),k
        err=abs(src-vals).max(1)
        if k[-1]=='rotation':err=np.minimum(err,abs(src+vals).max(1))
        peak=max(peak,err.max())
    print('Sampled Blender motion channels',len(channels),'max difference before restoring source precision',peak)
    assert peak<.001
    # Replace only the asset-specific accessors and their views. Keep the source
    # nodes, inverse binds, key times, quaternions and channel reduction exactly.
    assert g['meshes'][0]['primitives'][0]['attributes']==dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,JOINTS_0=3,WEIGHTS_0=4)
    assert g['meshes'][0]['primitives'][0]['indices']==5
    out=bytearray()
    data=ref
    for key in ['meshes','materials','textures','images','samplers']:
        if key in g:data[key]=g[key]
    def put(view,chunk):
        view['byteOffset']=len(out)
        view['byteLength']=len(chunk)
        out.extend(chunk)
        out.extend(bytes(-len(out)%4))
    for i,view in enumerate(data['bufferViews']):
        if i<6:
            acc=g['accessors'][i]
            v=acc['bufferView']
            data['accessors'][i]=dict(acc,bufferView=i)
            view.clear();view.update(g['bufferViews'][v])
            put(view,b[region(g,v)])
        else:put(view,r[region(data,i)])
    im=data['images'][0]
    jpeg=b[region(g,im['bufferView'])]
    assert jpeg==open('tmp/colour.jpg','rb').read()
    im['bufferView']=len(data['bufferViews'])
    view={ 'buffer':0 }
    put(view,jpeg)
    data['bufferViews'].append(view)
    data['buffers'][0]['byteLength']=len(out)
    js=json.dumps(data,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(out),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(out),b'BIN\0'))
        f.write(out)
    return verify(dest)
def verify(dest):
    g,b=read(dest)
    ref,r=read('refs/maren.glb')
    assert g['nodes']==ref['nodes'] and g['skins']==ref['skins'] and len(g['skins'][0]['joints'])==18
    assert g['animations']==ref['animations']
    assert clips(g)==clips(ref)
    for i in range(6,len(ref['accessors'])):assert np.array_equal(stream(g,b,i),stream(ref,r,i)),i
    for file,data in [('refs/maren.glb',ref),(dest,g)]:
        print(file,'loop lengths in seconds',{name:round(z-a,7) for name,(a,z) in clips(data).items()})
    assert 'cameras' not in g and 'extensionsRequired' not in g
    assert len(g['meshes'])==len(g['materials'])==len(g['images'])==len(g['textures'])==1
    assert g['meshes'][0]['name']==g['materials'][0]['name']=='body'
    assert g['images'][0]['mimeType']=='image/jpeg'
    jpeg=b[region(g,g['images'][0]['bufferView'])]
    assert len(jpeg)<=260000 and os.stat(dest).st_size<500000
    p,n,uv,j,w,f=[stream(g,b,i) for i in range(6)]
    assert len(f)<=10500 and np.allclose([min(p[:,1]),max(p[:,1])],[0,1.67])
    assert abs(w.sum(1)-1).max()<.00001 and np.max(j)<18
    assert np.allclose(np.linalg.norm(n,axis=1),1,atol=.00001)
    assert np.min(uv)>0 and np.max(uv)<1
    # Collapse UV and normal splits to verify the visible skin has one closed shell.
    unique,ix=np.unique(p,axis=0,return_inverse=True)
    ix=ix.ravel()
    assert len(unique)==len(f)//6+2
    joints=np.zeros((len(p),18))
    np.add.at(joints,(np.arange(len(p))[:,None],j),w)
    welded=np.zeros((len(unique),18))
    welded[ix]=joints
    assert np.allclose(joints,welded[ix])
    tris=ix[f.ravel()].reshape(-1,3)
    edges=np.stack([tris,np.roll(tris,1,axis=1)],axis=2).reshape(-1,2)
    assert np.min(np.linalg.norm(unique[edges[:,1]]-unique[edges[:,0]],axis=1))>=.01
    assert len(set(map(tuple,edges)))==len(edges) and set(map(tuple,edges))==set(map(tuple,edges[:,::-1]))
    assert len(unique)-len(edges)//2+len(tris)==2
    print(dest,'bytes',os.stat(dest).st_size,'JPEG',len(jpeg),'triangles',len(f)//3,'vertices split at UVs',len(p))
    return (len(f)//3,len(jpeg),os.stat(dest).st_size)
