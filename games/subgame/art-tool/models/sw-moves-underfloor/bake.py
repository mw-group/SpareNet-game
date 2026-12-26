"""Bake the control solution on the reference armature. The original GLB
through the end of the mesh data is immutable, including the JPEG and IBMs.
"""
import json,struct,os
import bpy
from mathutils import Vector,Matrix,Quaternion
from score import *
ref='refs/sw-underfloor.glb'
dest='out/sw-moves-underfloor.glb'
def read(name):
    raw=open(name,'rb').read()
    magic,v,size,l=struct.unpack_from('<4sIII',raw)
    assert size==len(raw) and magic==b'glTF' and v==2
    g=json.loads(raw[20:20+l])
    blob=bytearray(raw[28+l:])
    def acc(i):
        a=g['accessors'][i];view=g['bufferViews'][a['bufferView']]
        typ={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        off=view.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(blob,dtype=typ,offset=off,count=view['byteLength']//np.dtype(typ).itemsize).reshape(a['count'],-1)
    return g,blob,acc

def skeleton():
    arm=bpy.data.objects.new('sw-underfloor',bpy.data.armatures.new('sw-underfloor'))
    bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(pa,a,b) in bones.items():
        x=arm.data.edit_bones.new(n);x.head=a;x.tail=b
        x.align_roll(Vector(Y if abs(unit(b-a)@Y)<.9 else Z))
        if pa:x.parent=arm.data.edit_bones[pa]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.animation_data_create()
    return arm

def publish():
    g,raw,acc=read(ref)
    idx=g['animations'][0]['samplers'][0]['input']
    first=g['accessors'][idx]['bufferView']
    data=raw[:g['bufferViews'][first]['byteOffset']]
    g['bufferViews']=g['bufferViews'][:first];g['accessors']=g['accessors'][:idx]
    g['animations']=[]
    arm=skeleton()
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    nodes={n['name']:i for i,n in enumerate(g['nodes'])}
    def access(vals,kind):
        a=np.asarray(vals,dtype='<f4')
        spec=dict(bufferView=len(g['bufferViews']),componentType=5126,type=kind,count=len(a))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes))
        data.extend(a.tobytes())
        if kind=='SCALAR':spec.update(min=[float(a[0])],max=[float(a[-1])])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    for label,fn in moves.items():
        times=keys(label)
        frames=[fn(t) for t in times]
        time=access(np.array(times)/30,'SCALAR')
        action=bpy.data.actions.new(label);action.use_fake_user=True
        arm.animation_data.action=action
        a=dict(name=label,samplers=[],channels=[]);g['animations'].append(a)
        for n,(parent,bind,tail) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][nodes[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1]);basis=Quaternion((w,x,y,z))
            trans=Vector(node.get('translation',[0,0,0]))
            q0=None;locations=[];rotations=[]
            for t,f in zip(times,frames):
                o,r=f.d[n];p,U=f.d.get(parent,(O,I))
                q=Matrix(R[n].T@U.T@r@R[n]).to_quaternion().normalized()
                if q0 and q.dot(q0)<0:q.negate()
                q0=q
                delta=R[n].T@(U.T@(o-p)-bind+(bones[parent][1] if parent else O))
                delta[abs(delta)<1e-7]=0
                pb.location=delta;pb.rotation_quaternion=q
                for prop in ['rotation_quaternion','location']:pb.keyframe_insert(prop,frame=t,group=n)
                u=(basis@q).normalized()
                rotations.append([u.x,u.y,u.z,u.w])
                locations.append(list(trans+basis@Vector(delta)))
            for path,values,kind in [('rotation',rotations,'VEC4'),('translation',locations,'VEC3')]:
                a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=nodes[n],path=path)))
                a['samplers'].append(dict(input=time,output=access(values,kind),interpolation='LINEAR'))
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
        arm.animation_data.action=None
        print('Baked',label,action.frame_range[:])
    g['buffers'][0]['byteLength']=len(data)
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    with open(dest,'wb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON'))
        out.write(j+struct.pack('<I4s',len(data),b'BIN\0')+data)
