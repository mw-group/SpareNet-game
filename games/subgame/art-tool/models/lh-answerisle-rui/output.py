import os,bpy,numpy as np,json,struct,math
from readref import read
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from collections import Counter
dest='out/lh-answerisle-rui.glb'
source='refs/rui.glb'
def export(body):
    # The reference already has sampled actions. Preserve each buffer view raw
    # instead of re-sampling the quaternions via the Blender animation exporter.
    g,ac,data=read(source)
    mesh=body.data
    joint_names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    gj=[joint_names.index(k.name) for k in body.vertex_groups]
    mesh.calc_loop_triangles()
    vertices={};positions=[]; normals=[];uv=[];joints=[];weights=[];tri=[]
    def yup(p):return (p.x,p.z,-p.y)
    for t in mesh.loop_triangles:
        for li,vi in zip(t.loops,t.vertices):
            u,v=mesh.uv_layers.active.data[li].uv
            key=(vi,u,v)
            if key not in vertices:
                vertices[key]=len(vertices)
                vert=mesh.vertices[vi]
                positions.append(yup(vert.co));normals.append(yup(vert.normal))
                uv.append((u,1-v))
                links=sorted([(g.weight,gj[g.group]) for g in vert.groups],reverse=True)
                assert 1<=len(links)<=4
                links+=[(0,0)]*(4-len(links))
                total=sum(x for x,i in links)
                joints.append([i for x,i in links]); weights.append([x/total for x,i in links])
            tri.append(vertices[key])
    bin=bytearray()
    def buf(bytes_,target=None):
        view={'buffer':0,'byteOffset':len(bin),'byteLength':len(bytes_)}
        if target:view['target']=target
        bin.extend(bytes_)
        bin.extend(b'\0'*(-len(bin)%4))
        return view
    def acc(idx,values,dtype='f'):
        ar=np.array(values,dtype=dtype)
        n=ar.shape[1] if ar.ndim==2 else 1
        a={'bufferView':idx,'componentType':dict(B=5121,H=5123,f=5126)[dtype],
          'type':'VEC%d'%n if n>1 else 'SCALAR','count':len(ar)}
        if idx==0:
            a.update(min=ar.min(axis=0).tolist(),max=ar.max(axis=0).tolist())
        b=buf(ar.tobytes(),34963 if idx==4 else 34962)
        if idx==len(g['accessors']):
            g['accessors'].append(a);g['bufferViews'].append(b)
        else:
            g['accessors'][idx]=a;g['bufferViews'][idx]=b
        return idx
    acc(0,positions);acc(1,normals);acc(2,joints,'B');acc(3,weights);acc(4,tri,'H')
    for i,b in enumerate(g['bufferViews'][5:],5):
        j=b.get('byteOffset',0)
        g['bufferViews'][i]=buf(data[j:j+b['byteLength']])
    prim=g['meshes'][0]['primitives'][0]
    del prim['attributes']['COLOR_0']
    prim['attributes']['NORMAL']=1
    prim['attributes']['TEXCOORD_0']=acc(len(g['accessors']),uv)
    g['images']=[{'name':'Rui','mimeType':'image/jpeg','bufferView':len(g['bufferViews'])}]
    g['bufferViews'].append(buf(open('tmp/paint.jpg','rb').read()))
    g['textures']=[{'source':0}]
    mat=g['materials'][0];mat['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    mat.pop('doubleSided',None)
    g['buffers']=[{'byteLength':len(bin)}]
    g['asset']={'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Rui'}
    raw=json.dumps(g,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(bin),len(raw),b'JSON'))
        f.write(raw);f.write(struct.pack('<I4s',len(bin),b'BIN\0'));f.write(bin)
def poses(rig,body,env):
    sc=env['sc'];rig.data.pose_position='POSE'
    ad=rig.animation_data
    ad.use_nla=False
    def pose(name,t):
        ad.action=None
        for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
        ad.action=bpy.data.actions[name]
        ad.action_slot=ad.action.slots[0]
        f=t*sc.render.fps
        sc.frame_set(int(f),subframe=f-int(f))
        bpy.context.view_layer.update()
    mesh=body.data;mesh.calc_loop_triangles()
    tris=[list(q.vertices) for q in mesh.loop_triangles]
    tags=[{body.vertex_groups[max(mesh.vertices[i].groups,key=lambda g:g.weight).group].name for i in tri} for tri in tris]
    def posed():
        return body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    def collision():
        p=[v.co.copy() for v in posed().vertices]
        bvh=BVHTree.FromPolygons(p,tris,all_triangles=True)
        return [(i,j) for i,j in bvh.overlap(bvh) if i<j and set(tris[i]).isdisjoint(tris[j])]
    actions=[('walk',.21,148,25),('wave',.96,6,0),('fish',1.0,-38,8),('pick',.295,51,4),('sit',1.10,16,2),('cheer',.427,-18,1),('talk',1.5,-13,0),('work',.53,32,5),('stand',1.55,0,0),('reel',.54,17,7)]
    for j,(name,t,az,el) in enumerate(actions):
        pose(name,t)
        coll=collision()
        print(name, len(coll),Counter(tuple(sorted(tags[i]|tags[k])) for i,k in coll))
        if 'detail' in env['args'] and coll:
            print('Hit indices',sorted({v for i,k in coll for v in tris[i]+tris[k]}))
        ps=np.array([v.co[:] for v in posed().vertices])
        lo=ps.min(axis=0);hi=ps.max(axis=0)
        print('bounds',lo.round(3),hi.round(3))
        env['render']('tmp/pose%d'%j,az,el,470,590,2.04,focus=(0,0,.5*(lo[2]+hi[2])))
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
