"""Compact glTF 2.0 writer for this rig. Keep the original JPEG and every sampled pose."""
import pathlib
C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
def make_glb():
    data=bytearray()
    views=[];accessors=[]
    def view(blob,usage=None):
        while len(data)%4:data.append(0)
        info={'buffer':0,'byteOffset':len(data),'byteLength':len(blob)}
        if usage:info['target']=usage
        data.extend(blob)
        views.append(info)
        return len(views)-1
    def acc(val,typ,comp=5126,usage=None,bounds=False):
        a=np.asarray(val,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[comp])
        assert np.isfinite(a).all()
        v=view(a.tobytes(),usage)
        info={'bufferView':v,'type':typ,'componentType':comp,'count':len(a)}
        if bounds:
            info.update(min=a.reshape(len(a),-1).min(axis=0).tolist(),max=a.reshape(len(a),-1).max(axis=0).tolist())
        accessors.append(info)
        return len(accessors)-1
    def qu(q):
        q=q.normalized()
        return [q.x,q.y,q.z,q.w]
    # Split only the UV seams. All the seam duplicates share normals and skin.
    pos=[];norm=[];skin=[];wgt=[];uv0=[];indices=[];seen={}
    for poly in mesh.polygons:
        assert len(poly.loop_indices)==3
        for li in poly.loop_indices:
            i=mesh.loops[li].vertex_index
            u,v=mesh.uv_layers.active.data[li].uv
            key=(i,u,v)
            if key not in seen:
                seen[key]=len(pos)
                vtx=mesh.vertices[i]
                pos.append(tuple(C@vtx.co))
                norm.append(tuple(C.to_3x3()@vtx.normal.normalized()))
                uv0.append((u,1-v))
                pairs=sorted(weights[i].items(),key=lambda entry:-entry[1])
                skin.append(([names.index(b) for b,_ in pairs]+[0]*4)[:4])
                wgt.append(([w for _,w in pairs]+[0.]*4)[:4])
            indices.append(seen[key])
    attr={'POSITION':acc(pos,'VEC3',usage=34962,bounds=True),
          'NORMAL':acc(norm,'VEC3',usage=34962),
          'TEXCOORD_0':acc(uv0,'VEC2',usage=34962),
          'JOINTS_0':acc(skin,'VEC4',comp=5121,usage=34962),
          'WEIGHTS_0':acc(wgt,'VEC4',usage=34962)}
    prim={'attributes':attr,'indices':acc(indices,'SCALAR',5123,34963),'material':0,'mode':4}
    nodes=[{'name':'body','mesh':0,'skin':0}]
    bind={k:C@rig.data.bones[k].matrix_local for k in names}
    local={k:bind[parent[k]].inverted()@bind[k] if parent[k] else bind[k] for k in names}
    for k in names:
        tr=local[k]
        node={'name':k,'translation':list(tr.translation),'rotation':qu(tr.to_quaternion())}
        ch=[j+1 for j,nm in enumerate(names) if parent[nm]==k]
        if ch:node['children']=ch
        nodes.append(node)
    inv=acc([np.array(bind[k].inverted()).T.ravel() for k in names],'MAT4')
    skins=[{'name':'Guest','joints':list(range(1,1+len(names))),'skeleton':1,'inverseBindMatrices':inv}]
    animations=[]
    for clip,n in duration.items():
        time=acc(np.arange(n+1)/30,'SCALAR',bounds=True)
        rot={b:[] for b in names};tran=[]
        for f in range(n+1):
            q,delta=channels(clip,f)
            tran.append(tuple(local['hips']@delta))
            for k in names:
                r=local[k].to_quaternion()@q[k]
                val=qu(r)
                if f and np.dot(val,rot[k][-1])<0:val=[-v for v in val]
                rot[k].append(val)
        samplers=[];target=[]
        def track(i,path,rows):
            sampler={'input':time,'output':acc(rows,'VEC4' if path=='rotation' else 'VEC3'),'interpolation':'LINEAR'}
            target.append({'sampler':len(samplers),'target':{'node':i,'path':path}})
            samplers.append(sampler)
        track(1,'translation',tran)
        for j,b in enumerate(names):
            track(1+j,'rotation',rot[b])
        animations.append({'name':clip,'channels':target,'samplers':samplers})
    jpeg=open(imagefile,'rb').read()
    assert jpeg.startswith(b'\xff\xd8')
    img={'name':'Guest • pigment','bufferView':view(jpeg),'mimeType':'image/jpeg'}
    while len(data)%4:data.append(0)
    meta={'asset':{'version':'2.0','generator':'Blender '+bpy.app.version_string+' / np-boy'},
          'scene':0,'scenes':[{'nodes':[0,1]}],
          'nodes':nodes,'meshes':[{'name':'body','primitives':[prim]}],
          'skins':skins,'animations':animations,
          'extensionsUsed':['KHR_materials_unlit'],
          'materials':[{'name':mat.name,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.0,'roughnessFactor':1.0},
                        'extensions':{'KHR_materials_unlit':{}}}],
          'textures':[{'sampler':0,'source':0}],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}],
          'images':[img],'accessors':accessors,'bufferViews':views,'buffers':[{'byteLength':len(data)}]}
    raw=json.dumps(meta,separators=(',',':'),allow_nan=False).encode('utf8')
    raw+=b' '*(-len(raw)%4)
    glb=struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(data),len(raw),b'JSON')+raw+struct.pack('<I4s',len(data),b'BIN\0')+data
    pathlib.Path('out/np-boy.glb').write_bytes(glb)
    print('GLB',len(glb),len(pos),'vertices including seams',len(indices)//3,'triangles',flush=True)
make_glb()
from audit import audit
def checker(pos,faces,clip,fr):
    from mathutils.bvhtree import BVHTree
    if not hasattr(checker,'polys'):checker.polys=faces.tolist()
    t=checker.polys
    tree=BVHTree.FromPolygons(pos.tolist(),t,all_triangles=True)
    count=0
    for i,j in tree.overlap(tree):
        if i>=j or not set(t[i]).isdisjoint(t[j]):continue
        if not count:print('Intersect',clip,fr,pos[t[i]].mean(axis=0),pos[t[j]].mean(axis=0))
        count+=1
    return count
stats=audit(check=checker if 'fast' not in args else None)
