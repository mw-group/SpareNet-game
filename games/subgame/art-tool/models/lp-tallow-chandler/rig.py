"""Bind the continuous cage to the imported rig. Preserve the GLB motion sample streams
verbatim (in particular the one-frame time offset and the nonuniform melt scales)."""
import bpy,numpy as np,struct,json,os
from collections import Counter
from mathutils.bvhtree import BVHTree
import sculpture as S
src='refs/chandler.glb'
dst='out/lp-tallow-chandler.glb'
def parse(file):
    raw=open(file,'rb').read()
    assert raw[:4]==b'glTF'
    n=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+n]),raw[n+28:]
def content(doc,data,i):
    a=doc['accessors'][i]
    b=doc['bufferViews'][a['bufferView']]
    start=b.get('byteOffset',0)
    return data[start:start+b['byteLength']]
def export(arm,mesh,uvs):
    g,old=parse(src)
    doc={k:z for k,z in g.items() if k not in ['accessors','bufferViews','buffers','meshes','materials','animations','skins']}
    doc.update(accessors=[],bufferViews=[],meshes=[],animations=g['animations'],skins=g['skins'])
    data=bytearray()
    def view(raw,target=None):
        info={'buffer':0,'byteLength':len(raw),'byteOffset':len(data)}
        if target:info['target']=target
        doc['bufferViews'].append(info)
        data.extend(raw)
        data.extend(bytes(-len(data)%4))
        return len(doc['bufferViews'])-1
    def accessor(a):
        doc['accessors'].append(a)
        return len(doc['accessors'])-1
    remap={}
    def keep(i):
        if i not in remap:
            remap[i]=accessor(dict(g['accessors'][i],bufferView=view(content(g,old,i))))
        return remap[i]
    def attr(ar,typ='VEC3',ct=5126,target=34962,bounds=False):
        ar=np.asarray(ar,dtype={5123:'<u2',5126:'<f4',5121:'u1'}[ct])
        a=dict(bufferView=view(ar.tobytes(),target),componentType=ct,count=len(ar),type=typ)
        if bounds:a.update(min=ar.min(0).tolist(),max=ar.max(0).tolist())
        return accessor(a)
    sk=doc['skins'][0]
    sk['inverseBindMatrices']=keep(sk['inverseBindMatrices'])
    names=[g['nodes'][idx]['name'] for idx in sk['joints']]
    assert set(names)==set(arm.data.bones.keys())
    for act in doc['animations']:
        assert act['name'] in bpy.data.actions
        for s in act['samplers']:
            for k in ('input','output'):s[k]=keep(s[k])
    for oldmesh in [o for o in bpy.context.scene.objects if o.type=='MESH']:
        bpy.data.objects.remove(oldmesh,do_unlink=True)
    doc.update(materials=[{'name':k,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}} for k in ('wax','eyes_shine')],textures=[{'source':0}],images=[{'mimeType':'image/jpeg','name':'Gilt & tallow','bufferView':view(open('tmp/atlas.jpg','rb').read())}])
    for oldmesh in g['meshes']:
        name=oldmesh['name']
        part=bpy.data.meshes.new(name+' surface')
        obj=bpy.data.objects.new(name,part)
        bpy.context.scene.collection.objects.link(obj)
        idx={};tri=[]
        # Split only at a UV or material boundary
        for i,f in enumerate(S.faces):
            if f[3]!=name:continue
            tri.append([idx.setdefault((j,uv),len(idx)) for j,uv in zip(f[0],uvs(i))])
        part.from_pydata([mesh.vertices[j].co for j,uv in idx],[],tri)
        obj.parent=arm
        obj.modifiers.new(name='chandler',type='ARMATURE').object=arm
        gr={k:obj.vertex_groups.new(name=k) for k in names}
        tex=part.uv_layers.new(name='Pigment')
        for i,(j,uv) in enumerate(idx):
            for k,w in S.weights[j].items():gr[k].add([i],w,'REPLACE')
        uvlist=[uv for j,uv in idx]
        for loop in part.loops:tex.data[loop.index].uv=uvlist[loop.vertex_index]
        part.materials.append(mesh.materials[0])
        part.normals_split_custom_set_from_vertices([mesh.vertices[j].normal for j,uv in idx])
        def convert(vec):return [vec.x,vec.z,-vec.y]
        pos=[convert(p.co) for p in part.vertices]
        nor=[convert(mesh.vertices[j].normal) for j,_ in idx]
        st=[[x,1-y] for x,y in uvlist]
        J=[];W=[]
        for p in part.vertices:
            groups=sorted(p.groups,key=lambda a:-a.weight)
            J.append([w.group for w in groups]+[0]*(4-len(groups)))
            W.append([w.weight for w in groups]+[0]*(4-len(groups)))
        at=dict(POSITION=attr(pos,bounds=True),NORMAL=attr(nor),TEXCOORD_0=attr(st,'VEC2'),JOINTS_0=attr(J,'VEC4',5121),WEIGHTS_0=attr(W,'VEC4'))
        doc['meshes'].append(dict(name=name,primitives=[dict(attributes=at,indices=attr(np.array(tri).ravel(),'SCALAR',5123,34963),material=int(name=='glow'))]))
    doc['buffers']=[{'byteLength':len(data)}]
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(dst,'wb') as out:
        out.write(struct.pack('<4s4I',b'glTF',2,28+len(js)+len(data),len(js),0x4e4f534a))
        out.write(js);out.write(struct.pack('<I4s',len(data),b'BIN\0'));out.write(data)
def array(g,b,i):
    a=g['accessors'][i]
    return np.frombuffer(content(g,b,i),{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1)
def check(arm,mesh):
    arm.data.pose_position='POSE'
    arm.animation_data.use_nla=False
    sc=bpy.context.scene
    p=np.array([tuple(v.co)+(1,) for v in mesh.vertices])
    names=list(arm.data.bones.keys())
    w=np.array([[ww.get(k,0) for k in names] for ww in S.weights])
    counts={}
    for a in bpy.data.actions:
        arm.animation_data.action=a
        arm.animation_data.action_slot=a.slots[0]
        result=Counter()
        for frame in range(1,int(a.frame_range[1])+1,1):
            sc.frame_set(frame)
            trans=np.asarray([np.asarray(arm.pose.bones[n].matrix@arm.data.bones[n].matrix_local.inverted()) for n in names])
            P=np.einsum('ij,jkl,il->ik',w,trans,p)[:,:3]
            B=BVHTree.FromPolygons(P,[f[0] for f in S.faces],all_triangles=True)
            hit=[(i,j) for i,j in B.overlap(B) if i<j and not set(S.faces[i][0])&set(S.faces[j][0])]
            result.update((S.faces[i][1],S.faces[j][1]) for i,j in hit)
            counts[(a.name,frame)]=hit
        print(a.name,sum(result.values()),result.most_common(10))
    return counts
def clearance(mesh):
    from mathutils.geometry import closest_point_on_tri as closest
    from mathutils import Vector
    p=[v.co.copy() for v in mesh.vertices]
    polys=[list(t.vertices) for t in mesh.polygons]
    tree=BVHTree.FromPolygons(p,polys,all_triangles=True,epsilon=.004)
    pairs=set()
    for i,j in tree.overlap(tree):
        if i>=j or set(polys[i])&set(polys[j]):continue
        if mesh.polygons[i].normal.dot(mesh.polygons[j].normal)<0:continue
        for f,g in [(i,j),(j,i)]:
            tri=[p[k] for k in polys[g]]
            for k in polys[f]:
                d=(p[k]-closest(p[k],*tri)).length
                if d<.004:pairs.add((k,g,round(d,6)))
    print('clearance',len(pairs),sorted(pairs)[:14])
    assert not pairs and all(v.normal.length>.9 for v in mesh.vertices)
