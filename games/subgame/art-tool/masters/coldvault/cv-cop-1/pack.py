"""Small GLB writer for this rig. Embed native-resolution maps with shared metallic, roughness and occlusion channels."""
from collections import defaultdict
turn=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
def yz(v):return v[0],v[2],-v[1]
def quat(r):return [r.x,r.y,r.z,r.w]
def toarray(m):return list(np.array(m).T.flatten().astype(float))
def glb(ob,file):
    binary=bytearray()
    views=[];attrs=[]
    def emit(content,target=None):
        while len(binary)%4:binary.append(0)
        view={'buffer':0,'byteOffset':len(binary),'byteLength':len(content)}
        if target:view['target']=target
        views.append(view)
        binary.extend(content)
        return len(views)-1
    def acc(a,typ,dt=5126,limits=False,target=None):
        a=np.array(a,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[dt])
        v=emit(a.tobytes(),target)
        d={'bufferView':v,'count':len(a),'type':typ,'componentType':dt}
        if limits:
            d.update(min=np.atleast_1d(a.min(axis=0)).tolist(),max=np.atleast_1d(a.max(axis=0)).tolist())
        attrs.append(d)
        return len(attrs)-1
    joints=list(rig.data.bones)
    names=[j.name for j in joints]
    inverse=[];nodes=[]
    for b in joints:
        g=turn@b.matrix_local
        inverse.append(toarray(g.inverted()))
        local=b.parent.matrix_local.inverted()@b.matrix_local if b.parent else g
        node={'name':b.name,'rotation':quat(local.to_quaternion()),'translation':list(local.translation)}
        if b.children:node['children']=[names.index(c.name) for c in b.children]
        nodes.append(node)
    skin={'joints':list(range(len(joints))),'inverseBindMatrices':acc(inverse,'MAT4'),'skeleton':0}
    nodes.append(dict(name='body',mesh=0,skin=0))
    # Pose-local component tracks. Rest local transforms are identical for both LODs.
    anim=dict(name='idle',channels=[],samplers=[])
    tracking=defaultdict(list)
    for frame in range(1,50,2):
        sc.frame_set(frame)
        for k,b in enumerate(joints):
            pose=rig.pose.bones[b.name]
            if not b.parent:continue
            local=pose.parent.matrix.inverted()@pose.matrix
            r=local.to_quaternion()
            if r.w<0:r.negate()
            tracking[k,'rotation'].append(quat(r))
            tracking[k,'translation'].append(list(local.translation))
    sc.frame_set(1)
    times=acc(np.linspace(0,2,25),'SCALAR',limits=True)
    for (k,track),samples in tracking.items():
        if np.max(np.ptp(samples,axis=0))<1e-5:continue
        samples[-1]=samples[0]
        anim['channels'].append({'sampler':len(anim['samplers']),'target':{'node':k,'path':track}})
        anim['samplers'].append({'input':times,'output':acc(samples,'VEC4' if track=='rotation' else 'VEC3'),'interpolation':'LINEAR'})
    # Split only at a UV seam. Keep vertex normals continuous across the seam.
    me=ob.data
    uv=me.uv_layers.active.data
    # Keep shared normals consistent even on collapsed high-curvature corners.
    ns=[v.normal.normalized() for v in me.vertices]
    for it in range(6):
        adjust=0
        for p in me.polygons:
            total=sum(ns[k].dot(p.normal) for k in p.vertices)
            if total<.02:
                for k in p.vertices:
                    ns[k]=(ns[k]+p.normal*((.035-total)*.6)).normalized()
                adjust+=1
        if not adjust:break
    primitives=[]
    for mi in [0,1,2]:
        data={};ix=[];points=[];normals=[];cut=[];indices=[];wgt=[]
        for p in me.polygons:
            if p.material_index!=mi:continue
            assert len(p.vertices)==3
            for li in p.loop_indices:
                vi=me.loops[li].vertex_index
                v=me.vertices[vi]
                key=(vi,tuple(uv[li].uv))
                if key not in data:
                    data[key]=len(points)
                    points.append(yz(v.co))
                    normals.append(yz(ns[vi]))
                    cut.append((uv[li].uv[0],1.-uv[li].uv[1]))
                    groups=sorted([(g.weight, names.index(ob.vertex_groups[g.group].name)) for g in v.groups if g.weight>1e-6],reverse=True)[:4]
                    assert groups
                    groups+=([(0,0)]*(4-len(groups)))
                    tot=sum(t for t,i in groups)
                    wgt.append([t/tot for t,i in groups])
                    indices.append([i for t,i in groups])
                ix.append(data[key])
        att={'POSITION':acc(points,'VEC3',limits=True,target=34962),'NORMAL':acc(normals,'VEC3',target=34962),
             'TEXCOORD_0':acc(cut,'VEC2',target=34962),'JOINTS_0':acc(indices,'VEC4',5121,target=34962),
             'WEIGHTS_0':acc(wgt,'VEC4',target=34962)}
        primitives.append(dict(attributes=att,indices=acc(ix,'SCALAR',5123,target=34963),material=mi))
    materials=[]
    for k,mat in enumerate(me.materials):
        ix=0 if ob==far or k==0 else 3
        d={'name':['Watch','head','Shield'][k],
           'pbrMetallicRoughness':{'baseColorTexture':{'index':ix},'metallicRoughnessTexture':{'index':ix+2}},
           'normalTexture':{'index':ix+1},'occlusionTexture':{'index':ix+2}}
        if k==2:d.update(alphaMode='BLEND',doubleSided=True)
        materials.append(d)
    images=[]
    for atlas in (['far'] if ob==far else ['body','head']):
        for channel in ['base','normal','orm']:
            name=atlas+'-'+channel
            alpha=(channel=='base' and atlas!='body')
            path=Path('tmp/'+name+('.png' if alpha else '.jpg'))
            images.append({'bufferView':emit(path.read_bytes()),'name':name,'mimeType':'image/png' if alpha else 'image/jpeg'})
    while len(binary)%4:binary.append(0)
    doc={'asset':{'version':'2.0','generator':'Canyon Vault / Blender '+bpy.app.version_string},
         'scene':0,'scenes':[{'nodes':[0,len(joints)]}],'nodes':nodes,
         'skins':[skin],'animations':[anim],
         'images':images,'textures':[{'source':k,'sampler':0} for k in range(len(images))],'samplers':[{'magFilter':9729,'minFilter':9987}],
         'materials':materials,'meshes':[{'name':'body','primitives':primitives}],
         'buffers':[{'byteLength':len(binary)}],'bufferViews':views,'accessors':attrs}
    header=json.dumps(doc,separators=(',',':'),allow_nan=False).encode()
    header+=b' '*((-len(header))%4)
    Path(file).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(binary),len(header),b'JSON')+header+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
    print('Packed',file,len(me.polygons),len(anim['channels']),len(joints),flush=True)
glb(body,'out/cv-cop-1.glb')
glb(far,'out/cv-cop-1-far.glb')

