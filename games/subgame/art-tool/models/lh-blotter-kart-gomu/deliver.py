"""Export the Blender mesh, retaining the sampled actions and bind data
from the reference without a second round of resampling or key reduction."""
import bpy,math,struct,json,os
from mathutils import Matrix,Vector
import numpy as np
from collections import Counter,defaultdict
from pathlib import Path
target='out/lh-blotter-kart-gomu.glb'
def read(path):
    a=Path(path).read_bytes()
    n=struct.unpack_from('<I',a,12)[0]
    return json.loads(a[20:20+n]),a[28+n:]
def dump(path,d,b):
    d['buffers']=[{'byteLength':len(b)}]
    a=json.dumps(d,separators=(',',':')).encode()
    a+=b' '*(-len(a)%4)
    b+=b'\0'*(-len(b)%4)
    Path(path).write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(a)+len(b),len(a),0x4e4f534a)+a+struct.pack('<I4s',len(b),b'BIN\0')+b)
def view(d,b,i):
    v=d['bufferViews'][i]
    offset=v.get('byteOffset',0)
    return b[offset:offset+v['byteLength']]
def raw(d,b,i):
    acc=d['accessors'][i]
    return view(d,b,acc['bufferView'])
def write(ref,ob):
    d,old=read(ref)
    data=bytearray()
    def buffer(payload,target=0):
        data.extend(b'\0'*(-len(data)%4))
        v=dict(buffer=0,byteOffset=len(data),byteLength=len(payload))
        if target:v['target']=target
        data.extend(payload)
        d['bufferViews'].append(v)
        return len(d['bufferViews'])-1
    srcviews=d['bufferViews']
    d['bufferViews']=[]
    for v in srcviews[5:]:
        off=v.get('byteOffset',0)
        buffer(old[off:off+v['byteLength']])
    d['accessors']=d['accessors'][5:]
    for a in d['accessors']:a['bufferView']-=5
    d['skins'][0]['inverseBindMatrices']-=5
    for anim in d['animations']:
        for s in anim['samplers']:
            s['input']-=5;s['output']-=5
            acc=d['accessors'][s['input']]
            times=np.frombuffer(raw(d,data,s['input']),'<f4')
            acc.update(min=[float(times.min())],max=[float(times.max())])
    def accessor(values,ct,kind,bounds=False,indices=False):
        a=np.asarray(values,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[ct])
        index=buffer(a.tobytes(),34963 if indices else 34962)
        info=dict(bufferView=index,componentType=ct,count=len(a),type=kind)
        if bounds:info.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        d['accessors'].append(info)
        return len(d['accessors'])-1
    # Split at the UV border only. Keep the welded normals.
    me=ob.data
    vmap={};vs=[];ns=[];uv=[];js=[];ws=[];ix=[]
    names=[d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
    def yup(v):return (v.x,v.z,-v.y)
    for loop in me.loops:
        i=loop.vertex_index
        u,v=me.uv_layers.active.uv[loop.index].vector
        key=(i,u,v)
        if key not in vmap:
            vmap[key]=len(vs)
            point=me.vertices[i]
            vs.append(yup(point.co));ns.append(yup(point.normal));uv.append((u,1-v))
            weights=[(names.index(ob.vertex_groups[g.group].name),g.weight) for g in point.groups if g.weight>0]
            assert 0<len(weights)<=4 and abs(sum(w for _,w in weights)-1)<1e-5
            j,w=zip(*(weights+[(0,0)]*(4-len(weights))))
            js.append(j);ws.append(w)
        ix.append(vmap[key])
    prim=d['meshes'][0]['primitives'][0]
    prim['attributes']=dict(POSITION=accessor(vs,5126,'VEC3',True),NORMAL=accessor(ns,5126,'VEC3'),TEXCOORD_0=accessor(uv,5126,'VEC2'),JOINTS_0=accessor(js,5121,'VEC4'),WEIGHTS_0=accessor(ws,5126,'VEC4'))
    prim['indices']=accessor(ix,5123,'SCALAR',indices=True)
    d['images']=[dict(name='Gomu',mimeType='image/jpeg',bufferView=buffer(Path('atlas.jpg').read_bytes()))]
    d['textures']=[dict(source=0)]
    d['extensionsUsed']=['KHR_materials_unlit']
    d['materials'][0]=dict(name='solid',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.),extensions={'KHR_materials_unlit':{}})
    d['asset']={'version':'2.0','generator':'Blender 5.1 / Gomu'}
    dump(target,d,data)
    verify(ref)
def stats(path):
    d,b=read(path)
    joints=[d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
    objects=[m['name'] for m in d['meshes']]
    actions={}
    for a in d['animations']:
        samplers=[(raw(d,b,s['input']),raw(d,b,s['output']),s.get('interpolation','LINEAR')) for s in a['samplers']]
        t=np.concatenate([np.frombuffer(s[0],'<f4') for s in samplers])
        actions[a['name']]=(float(min(t)),float(max(t)),a['channels'],samplers)
    return d,b,joints,objects,actions
def verify(ref):
    o,r,bones,objects,anims=stats(ref)
    d,b,joints,meshes,acts=stats(target)
    assert o['nodes']==d['nodes'] and bones==joints and objects==meshes
    assert raw(o,r,o['skins'][0]['inverseBindMatrices'])==raw(d,b,d['skins'][0]['inverseBindMatrices'])
    assert anims==acts
    p=d['meshes'][0]['primitives'][0]
    t=d['accessors'][p['indices']]['count']//3
    x=d['accessors'][p['attributes']['POSITION']]
    print('File readback',t,'triangles',x['min'],x['max'],joints,meshes,[(k,v[:2]) for k,v in acts.items()])
    assert t<=3500 and abs(x['max'][1]-1.59912109375)<1e-6
def pose(arm,ob,act,frame):
    sc=bpy.context.scene
    arm.data.pose_position='POSE'
    ad=arm.animation_data
    ad.use_nla=False
    if ad.action!=act:
        ad.action=None
        for bone in arm.pose.bones:bone.matrix_basis=Matrix.Identity(4)
        ad.action=act
        ad.action_slot=act.slots[0]
    sc.frame_set(int(frame),subframe=float(frame%1))
    bpy.context.view_layer.update()
    return ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
def check(arm,ob,g):
    actions={a.name:a for a in bpy.data.actions}
    tested=0; bad=0
    assert bpy.context.scene.render.fps==24
    for name,action in actions.items():
        report=defaultdict(list)
        for q in range(round(action.frame_range[0]*4),round(action.frame_range[1]*4)+1):
            f=q*.25
            tested+=1
            ev=pose(arm,ob,action,f)
            v=[p.co[:] for p in ev.data.vertices]
            hits=g.diagnose(v)
            bad+=len(hits)
            for s,n in Counter((g.T[i],g.T[j]) for i,j in hits).items():
                report[s].append((f,n))
        for pair,ff in report.items():
            print(name,pair,len(ff),'frames, worst',max(ff,key=lambda a:a[1]))
        print(name,'animated')
    arm.data.pose_position='REST'
    print('Pose tests',tested,'triangle contacts',bad)
    assert bad==0
    return tested
def views(arm,ob,sc,items):
    obs=[]
    for x,z,name,f,az,el,scale in items:
        if name:
            ev=pose(arm,ob,bpy.data.actions[name],f)
        else:
            arm.data.pose_position='REST'
            bpy.context.view_layer.update()
            ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        geo=bpy.data.meshes.new_from_object(ev)
        cp=bpy.data.objects.new('Gomu view',geo)
        sc.collection.objects.link(cp)
        cp.matrix_world=Matrix.Translation((x,0,z))@Matrix.Scale(scale,4)@Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')@Matrix.Translation((0,0,-.91))
        obs.append(cp)
    ob.hide_render=True
    return obs
