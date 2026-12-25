"""Export the sampled Blender actions. Put back the exact reference key data
after export, to avoid round-off in bone translations and rotations."""
import json,struct,os,bpy,rig,numpy as np
from inspectglb import read
from preserve import clips,curves,stream,region

def export(obj,arm,src,dest):
    file='tmp/sampled.glb'
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);arm.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(file),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    ref,r=read(src);g,d=read(file)
    print('timings',clips(ref),clips(g))
    assert clips(g)==clips(ref)
    assert g['skins'][0]['joints']==ref['skins'][0]['joints']
    assert [x['name'] for x in g['nodes']]==[x['name'] for x in ref['nodes']]
    assert curves(g).keys()==curves(ref).keys()
    maxerr=0
    for key,s in curves(g).items():
        before=curves(ref)[key]
        values=stream(g,d,s['output'])
        orig=stream(ref,r,before['output'])
        if len(orig)==2:values=values[[0,-1]]
        dif=np.max(abs(values-orig),axis=1)
        if key[-1]=='rotation':dif=np.minimum(dif,np.max(abs(values+orig),axis=1))
        maxerr=max(maxerr,float(dif.max()))
    print('Largest key difference before restoring',maxerr)
    assert maxerr<.002
    assert len(g['materials'])==len(g['meshes'])==1
    p=g['meshes'][0]['primitives'][0]
    p['material']=0
    m=g['meshes'][0];m['name']='body'
    ref['meshes']=[m]
    assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert set(p['attributes'].values())|{p['indices']}==set(range(6))
    data=bytearray()
    def view(chunk,base):
        view=dict(base,byteOffset=len(data),byteLength=len(chunk))
        data.extend(chunk);data.extend(b'\0'*(-len(data)%4))
        return view
    for i in range(len(ref['bufferViews'])):
        if i<6:
            ac=g['accessors'][i]
            j=ac['bufferView']
            ref['accessors'][i]=dict(ac,bufferView=i)
            block=d[region(g,j)];base=g['bufferViews'][j]
        else:
            block=r[region(ref,i)];base=ref['bufferViews'][i]
        ref['bufferViews'][i]=view(block,base)
    jpeg=open('tmp/atlas.jpg','rb').read()
    assert jpeg[:2]==b'\xff\xd8' and len(jpeg)<260000
    ref['images']=[dict(name='Joost',mimeType='image/jpeg',bufferView=len(ref['bufferViews']))]
    ref['bufferViews'].append(view(jpeg,dict(buffer=0)))
    ref['textures']=[dict(source=0,sampler=0)]
    ref['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]
    ref['materials']=[dict(name='body',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))]
    ref['buffers'][0]['byteLength']=len(data)
    meta=json.dumps(ref,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(data),len(meta),b'JSON'));f.write(meta)
        f.write(struct.pack('<I4s',len(data),b'BIN\x00'));f.write(data)
    validate(src,dest)
def validate(src,dest):
    ref,r=read(src);g,d=read(dest)
    print('File',os.stat(dest).st_size,'JPEG',g['bufferViews'][g['images'][0]['bufferView']]['byteLength'])
    print('Read back original and delivered GLB durations')
    for source in (ref,g):
        print({n:round(t1-t0,6) for n,(t0,t1) in clips(source).items()})
    assert os.stat(dest).st_size<500000
    assert g['nodes']==ref['nodes'] and g['skins']==ref['skins']
    assert len(g['skins'][0]['joints'])==18
    assert g['animations']==ref['animations'] and clips(ref)==clips(g)
    for i in range(6,len(ref['accessors'])):assert np.array_equal(stream(g,d,i),stream(ref,r,i))
    assert len(g['meshes'])==len(g['materials'])==len(g['images'])==1
    assert len(g['meshes'][0]['primitives'])==1
    assert 'cameras' not in g and 'extensionsRequired' not in g
    p=g['meshes'][0]['primitives'][0]
    att={k:stream(g,d,i) for k,i in p['attributes'].items()}
    faces=stream(g,d,p['indices']).reshape(-1,3)
    print(len(faces),'triangles',len(att['POSITION']),'vertices after UV splits')
    assert len(faces)<=3500
    assert np.max(abs(att['WEIGHTS_0'].sum(1)-1))<1e-5
    assert np.max(abs(np.linalg.norm(att['NORMAL'],axis=1)-1))<.0001
    assert np.max(abs(att['POSITION'][:,1].max()-1.94))<.000001
    assert abs(att['POSITION'][:,1].min())<.000001
    root=att['WEIGHTS_0'][att['JOINTS_0']==0]
    assert np.all((root==1)|(root==0))
    # Glue UV boundaries by position to check geometric shells in the delivered data.
    loc,ind=np.unique(att['POSITION'],axis=0,return_inverse=True)
    tris=ind.ravel()[faces]
    ed=np.concatenate([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
    assert len(np.unique(ed,axis=0))==len(ed)
    assert np.all(np.unique(np.sort(ed,1),axis=0,return_counts=True)[1]==2)
    adj=[set() for _ in loc]
    for a,b in ed:adj[a].add(b)
    seen=set();pieces=[]
    for k in range(len(loc)):
        if k in seen:continue
        chunk=[k];seen.add(k)
        for i in chunk:
            for j in adj[i]-seen:chunk.append(j)
            seen.update(adj[i])
        pieces.append(len(chunk))
    print('Verified bones, inverse binds and every animation sampler. Closed shells',pieces)
    assert len(pieces)==2
