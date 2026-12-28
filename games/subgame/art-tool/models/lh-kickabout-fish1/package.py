import numpy as np
import struct,json,os,bpy
from collections import Counter
from mathutils import Matrix
src='refs/fish1.glb'
dst='out/lh-kickabout-fish1.glb'
def read(path):
    with open(path,'rb') as f:b=f.read()
    length=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+length]),b[length+28:]
def write(g,b):
    g['buffers']=[{'byteLength':len(b)}]
    j=json.dumps(g,separators=(',',':')).encode('utf8')
    j+=b' '*(-len(j)%4)
    b+=b'\0'*(-len(b)%4)
    with open(dst,'wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,len(j)+len(b)+28,len(j),0x4e4f534a)+j+struct.pack('<2I',len(b),0x004e4942)+b)
def unpack(ref,i):
    g,b=ref;a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    dt={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']]
    return np.frombuffer(b,dt,count=a['count']*{'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
def export(P,W,F,uv,me):
    # Keep the input skin and sampled animation channels byte-exact. Replace only the geometry accessors.
    g,srcbuf=read(src)
    views=g['bufferViews']
    b=bytearray()
    def view(i,bs,target=None):
        b.extend(b'\x00'*(-len(b)%4))
        v={'byteLength':len(bs),'byteOffset':len(b),'buffer':0}
        if target:v['target']=target
        if i==len(views):views.append(v)
        else:views[i]=v
        b.extend(bs)
    for i in range(6,len(views)):
        v=views[i];o=v.get('byteOffset',0)
        view(i,srcbuf[o:o+v['byteLength']])
    joints=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    # Split only along UV seams, with shared normals and identical skin weights
    points,idx=np.unique(np.column_stack((F.ravel(),uv.reshape(-1,2))),axis=0,return_inverse=True)
    vid=points[:,0].astype(int)
    normals=np.zeros((len(P),3),'f')
    me.vertices.foreach_get('normal',normals.ravel())
    coords=np.array(P*.001,dtype='f')
    rot=np.array([[1,0,0],[0,0,-1],[0,1,0]],'f')
    J=np.zeros((len(P),4),'B')
    weights=np.zeros((len(P),4),'f')
    for i,bind in enumerate(W):
        for k,(joint,w) in enumerate(sorted(bind.items(),key=lambda kv:-kv[1])):
            J[i,k]=joints.index(joint);weights[i,k]=w
    assert np.allclose(weights.sum(1),1)
    data=[(coords@rot)[vid],(normals@rot)[vid],points[:,1:].astype('f'),J[vid],weights[vid],idx.ravel().astype('uint16')]
    for i,a in enumerate(data):
        view(i,a.tobytes(),34962 if i<5 else 34963)
        acc={'bufferView':i,'count':len(a),'componentType':[5126,5126,5126,5121,5126,5123][i],'type':['VEC3','VEC3','VEC2','VEC4','VEC4','SCALAR'][i]}
        if i==0:acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'][i]=acc
    prim=g['meshes'][0]['primitives'][0];attr=prim['attributes']
    del attr['COLOR_0']
    attr['TEXCOORD_0']=2
    g['images']=[{'bufferView':len(views),'mimeType':'image/jpeg','name':'Wax'}]
    with open('tmp/wax.jpg','rb') as f:view(len(views),f.read())
    g['textures']=[{'source':0,'sampler':0}]
    g['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    g['materials'][0]['doubleSided']=False
    g['asset']['generator']='Blender 5.1 / Market bakery'
    write(g,b)
def apply_action(sc,arm,act,frame):
    arm.data.pose_position='POSE'
    an=arm.animation_data
    an.use_nla=False
    an.action=bpy.data.actions[act]
    an.action_slot=an.action.slots[0]
    sc.frame_set(frame)
    bpy.context.view_layer.update()
def inspect_actions(sc,arm,P,W,F,charts,check):
    with open('tmp/contacts.txt','w') as out:
        for action in bpy.data.actions:
            hits=Counter()
            worst={}
            for frame in range(1,int(action.frame_range[1])+1):
                apply_action(sc,arm,action.name,frame)
                bone={b.name:np.array(b.matrix@b.bone.matrix_local.inverted())[:3] for b in arm.pose.bones}
                M=np.stack([sum(bone[n]*w for n,w in skin.items()) for skin in W])
                pos=np.einsum('ijk,ik->ij',M,np.column_stack([P,np.ones(len(P))*1e3]))
                pairs=check(pos,F,charts,False)
                groups=Counter()
                for i,j in pairs:
                    a,v=charts[i];b,w=charts[j]
                    if a>b:i,j,a,b,v,w=j,i,b,a,w,v
                    hits[a,b]+=1;groups[a,b]+=1
                    print(action.name,frame,a,b,*v.mean(0).round(1),*w.mean(0).round(1),i,j,file=out)
                for k,v in groups.items():
                    worst[k]=max(worst.get(k,(0,0)),(v,frame))
            print(action.name,worst,flush=True)

def compare(check,staging):
    refs=[read(src),read(dst)]
    base,g=[r[0] for r in refs]
    def bones(doc):
        return [doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    def names(doc,key):
        return [item['name'] for item in doc[key]]
    def times(r):
        result={}
        for a in r[0]['animations']:
            data=np.concatenate([unpack(r,s['input']).ravel() for s in a['samplers']])
            result[a['name']]=(float(data.min()),float(data.max()))
        return result
    assert names(base,'meshes')==names(g,'meshes')==['body']
    assert names(base,'materials')==names(g,'materials')==['wax']
    assert bones(base)==bones(g)
    for key in ['skins','nodes','animations','scenes']:
        assert g[key]==base[key],key
    for i in range(6,len(base['accessors'])):
        assert base['accessors'][i]==g['accessors'][i]
        assert np.array_equal(unpack(refs[0],i),unpack(refs[1],i))
    old,new=map(times,refs)
    assert old==new
    assert not g.get('cameras') and not g.get('extensionsUsed')
    assert len(g['images'])==len(g['textures'])==len(g['materials'])==1
    assert g['images'][0]['mimeType']=='image/jpeg'
    prim=g['meshes'][0]['primitives'][0]
    assert not prim.get('targets') and set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    P,N,U,J,W,I=(unpack(refs[1],i) for i in range(6))
    assert np.allclose(np.linalg.norm(N,axis=1),1,atol=2e-5)
    assert np.allclose(W.sum(1),1) and J.max()<len(bones(g))
    height=np.ptp(P[:,1])
    assert abs(height-np.ptp(unpack(refs[0],0)[:,1]))<.00001
    assert P[:,1].min()==0
    assert 0<=U.min() and U.max()<=1
    I=I.reshape(-1,3).astype(int)
    assert len(I)<=3800
    A,B,C=U[I].transpose(1,0,2)
    d=B-A;e=C-A
    area=np.abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])*.5
    assert np.min(area)>1e-9
    # Verify manifold and connectedness after welding exported UV splits
    points,inv=np.unique(P,axis=0,return_inverse=True)
    F=inv.ravel()[I]
    n=len(points)
    links=[set() for _ in range(n)]
    directed=Counter()
    for tri in F:
        for a,b in zip(tri,tri[[1,2,0]]):
            links[a].add(b)
            directed[a,b]+=1
    assert all(v==1 and directed[b,a]==1 for (a,b),v in directed.items())
    components=0;seen=set()
    for k in range(n):
        if k in seen:continue
        seen.add(k);todo=[k];components+=1
        for v in todo:
            for j in links[v]-seen:
                todo.append(j)
                seen.add(j)
    assert components==1
    small=np.linalg.norm(points[F]-np.roll(points[F],1,1),axis=2).min()*1000
    assert small>8
    assert not check(points*1e3,F,None,False)
    # Count actual UV islands and determine the smallest gutter between bounding boxes
    ux=[set() for _ in range(len(U))]
    for a,b,c in I:
        ux[a].update([b,c]);ux[b].update([a,c]);ux[c].update([a,b])
    seen=set();islands=[]
    for i in range(len(U)):
        if i in seen:continue
        todo=[i];seen.add(i)
        for j in todo:
            for k in ux[j]-seen:
                todo.append(k);seen.add(k)
        islands.append((U[todo].min(0),U[todo].max(0)))
    gap=min(np.linalg.norm(np.maximum(0,np.maximum(a-d,c-b)))*1024
            for i,(a,b) in enumerate(islands) for c,d in islands[i+1:])
    print(len(islands),'islands',gap,'px gutter',area.sum(),'coverage')
    assert gap>=8
    # Re-import the finished binary and test the actual evaluated, skinned mesh
    sc,arm,ob=staging()
    assert sorted(names(g,'animations'))==sorted(bpy.data.actions.keys())
    im=ob.data.materials[0].node_tree.nodes.active.image
    assert tuple(im.size)==(1024,1024)
    frames=0;hits=0
    # Map Blender's imported vertex order back to geometric vertex indices
    _,rep,inv=np.unique(np.array([v.co[:] for v in ob.data.vertices]),axis=0,return_index=True,return_inverse=True)
    faces=inv.ravel()[np.array([p.vertices[:] for p in ob.data.polygons])]
    for action in bpy.data.actions:
        for frame in range(int(action.frame_range[0]),int(action.frame_range[1])+1):
            apply_action(sc,arm,action.name,frame)
            evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            a=np.empty(len(evaluated.data.vertices)*3,'f')
            evaluated.data.vertices.foreach_get('co',a)
            points=a.reshape(-1,3)[rep].astype(float)*1e3
            contacts=check(points,faces,None,False)
            if contacts:print(action.name,frame,contacts[:4])
            hits+=len(contacts)
            frames+=1
    print('Skinned frames',frames,'intersections',hits)
    assert not hits
    report=['# Fish1 · Market bakery','',
      f'{len(I):,} triangles in {components} continuous closed shell. One embedded 1024 × 1024 JPEG base colour atlas at quality 98. The {len(islands)} UV islands use {area.sum():.1%} of the atlas with at least {gap:.0f} px between islands.',
      '',
      f'Height matches at {height:.6f} m. The original soles reached 5.49 mm below the pitch. I grounded the boots and added that height to the crown, keeping every joint in place.',
      '',
      '## File comparison','',
      'Read `refs/fish1.glb` and `out/lh-kickabout-fish1.glb` after export. Both contain mesh `body`, material `wax` and armature `fish1`. All bone names, parent relationships, rest transforms and inverse bind matrices match.',
      '',
      ', '.join('`'+b+'`' for b in bones(g))+'.',
      '',
      'The original sampled channels, interpolation, key times and values match exactly. Durations below run from the first key to the last, in seconds.',
      '',
      '| Motion | Reference | Export |','|---|---:|---:|']
    for act,(a,b) in old.items():
        x,y=new[act]
        report.append(f'| {act} | {b-a:.6f} | {y-x:.6f} |')
    report+=['',f'The reimport passed all {frames} integer frames at 24 fps with no detected intersections between triangles that share no vertices. The maximum number of joint weights per vertex is {np.count_nonzero(W,axis=1).max()}.',
             '','## Limits','',
             'The rolled cuffs compress at the deepest sprint bend. The split apron follows the thighs, so its hem moves more stiffly than loose canvas. The ponytail follows the head on the original rig.',
             '','Rebuild with `node blender.mjs make.py` from the project directory. The built-in image tool supplied `concept.png` and `portrait.png`. Their prompts are in `concept-prompt.txt` and `portrait-prompt.txt`.']
    with open('out/notes.md','w') as f:f.write('\n'.join(report)+'\n')
