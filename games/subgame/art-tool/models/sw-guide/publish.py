"""Author one-key poses and retain those exact keys in glTF."""
import bpy,os,struct,json
from mathutils import Matrix
from rig import *

def unpack(path):
    data=open(path,'rb').read()
    n=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+n]),bytearray(data[28+n:])
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def activate(arm,name):
    arm.animation_data_create()
    arm.animation_data.action=bpy.data.actions.get(name)
    if name=='rest':
        for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
def make_keys(arm):
    for name in actions:
        action=bpy.data.actions.new(name)
        action.use_fake_user=True
        arm.animation_data.action=action
        p=pose(name)
        for n,(parent,a,b) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            Q=pb.bone.matrix_local.to_3x3()
            R=Matrix(p.d[n][1].tolist())
            P=Matrix(p.d[parent][1].tolist()) if parent else Matrix.Identity(3)
            pb.rotation_quaternion=(Q.transposed()@P.transposed()@R@Q).to_quaternion()
            d=p.d[n][0]-(p.transform(parent,a) if parent else a)
            pb.location=Q.transposed()@P.transposed()@Vector(d*.001)
            pb.keyframe_insert('rotation_quaternion',frame=0,group=n)
            pb.keyframe_insert('location',frame=0,group=n)
        arm.animation_data.action=None
    activate(arm,'rest')
def publish(arm,stem):
    activate(arm,'rest')
    path='tmp/'+stem+'.glb'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path),export_format='GLB',export_animations=False,export_rest_position_armature=True,export_skins=True,export_normals=True,export_texcoords=True,export_attributes=False,export_yup=True,export_image_format='AUTO',export_jpeg_quality=95,export_all_influences=False)
    g,buf=unpack(path)
    # Ink and the emissive lantern must address the same atlas in the engine.
    textures=[]
    for mat in g['materials']:
        ref=mat['pbrMetallicRoughness']['baseColorTexture']
        tex=g['textures'][ref['index']]
        if tex not in textures:textures.append(tex)
        ref['index']=textures.index(tex)
        mat['doubleSided']=True
        mat['extensions']={'KHR_materials_unlit':{}}
        if mat['name']=='hair_cut':mat.update(alphaMode='MASK',alphaCutoff=.5)
    g['textures']=textures
    g['extensionsUsed']=['KHR_materials_unlit']
    if not bpy.data.actions.get('lamp'):make_keys(arm)
    ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
    def store(a,t):
        b=np.array(a,dtype='<f').tobytes();buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)))
        buf.extend(b)
        acc=dict(type=t,count=1,componentType=5126,bufferView=len(g['bufferViews'])-1)
        if t=='SCALAR':acc.update(min=[0],max=[0])
        g['accessors'].append(acc)
        return len(g['accessors'])-1
    t=store([0],'SCALAR')
    g['animations']=[]
    for name in actions:
        pose_data=pose(name)
        channels=[];samplers=[]
        for n,(parent,a,b) in bones.items():
            R=arm.data.bones[n].matrix_local.to_3x3()
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',(0,0,0,1))
            q=Quaternion((w,x,y,z))
            P=Matrix(pose_data.d[parent][1].tolist()) if parent else Matrix.Identity(3)
            delta=R.transposed()@P.transposed()@Matrix(pose_data.d[n][1].tolist())@R
            r=q@delta.to_quaternion()
            d=pose_data.d[n][0]-(pose_data.transform(parent,a) if parent else a)
            loc=Vector(node.get('translation',(0,0,0)))+q@(R.transposed()@P.transposed()@Vector(d*.001))
            for key,val,fmt in [('rotation',[r.x,r.y,r.z,r.w],'VEC4'),('translation',list(loc),'VEC3')]:
                channels.append(dict(sampler=len(samplers),target=dict(node=ids[n],path=key)))
                samplers.append(dict(input=t,output=store(val,fmt),interpolation='STEP'))
        g['animations'].append(dict(name=name,channels=channels,samplers=samplers))
    pack(g,buf,'out/'+stem+'.glb')
    print('publish',stem,len(g['skins'][0]['joints']),[(x['name'],x['mimeType']) for x in g['images']],flush=True)
from mathutils import Vector,Quaternion
