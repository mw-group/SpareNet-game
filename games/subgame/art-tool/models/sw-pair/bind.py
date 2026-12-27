"""Build a conventional Blender skin and bake the IK performances to LINEAR glTF samplers."""
from action import *
from mathutils import Matrix,Vector,Quaternion
import json,os,bpy,struct
from tests import report
flip=np.diag([-1.,-1.,1.])
def load(path):
    raw=open(path,'rb').read()
    n=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+n]),bytearray(raw[28+n:])
def save(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def skeleton(pair):
    arm=bpy.data.objects.new('sw-pair',bpy.data.armatures.new('sw-pair'))
    bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    B=arm.data.edit_bones
    root=B.new('root');root.head=O;root.tail=flip@(.16*Y);root.align_roll(Vector(Z))
    for p in pair:
        S=p.scale
        for n,(parent,h,t) in bones.items():
            if n=='root':continue
            b=B.new(p.pre+n)
            b.head=flip@h*S;b.tail=flip@t*S
            b.align_roll(Vector(flip@rest[n][1][:,1]))
            b.parent=B['root' if parent=='root' else p.pre+parent]
        k='L' if p.L else 'R'
        b=B.new(p.pre+'cuff');b.parent=B[p.pre+'hand'+k]
        pos,R=rest['hand'+k]
        center=pos-.001*R[:,0]
        b.head=flip@center*S;b.tail=flip@(center+.052*R[:,0])*S
        b.align_roll(Vector(flip@R[:,1]))
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in pair:
        p.ob.parent=arm;p.ob.modifiers.new('sw-pair','ARMATURE').object=arm
        p.ob.hide_render=False
    bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=180
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/bind.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    return arm
def run(pair,mat,img):
    arm=skeleton(pair)
    g,buf=load('tmp/bind.glb')
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    g['materials'][0]['extensions']={'KHR_materials_unlit':{}}
    g['extensionsUsed']=['KHR_materials_unlit']
    g['materials'][0]['pbrMetallicRoughness'].update(metallicFactor=0,roughnessFactor=1)
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    hero,_=load('refs/sw-hero.glb')
    master={hero['nodes'][j]['name'] for j in hero['skins'][0]['joints']}-{'root'}
    assert all({p.pre+n for n in master}|{p.pre+'cuff'}<=set(ids) for p in pair)
    print('rig',len(arm.data.bones),len(g['skins']),g['materials'])
    g['animations']=[]
    def put(a,kind):
        v=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name,length in lengths.items():
        loop=name not in ['held','looks']
        times=np.arange(length+1,dtype=float)
        if loop:times=np.unique(np.r_[times,.05,length-.05])
        if name=='held':times=np.unique(np.r_[times,np.arange(96,120,.5)])
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=put(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=put(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
            if name=='stand' and n!='root':
                g['nodes'][ids[n]][path]=list(values[0])
        act=bpy.data.actions.new(name);act.use_fake_user=True
        slot=act.slots.new('OBJECT',arm.name)
        strip=act.layers.new(name).strips.new(type='KEYFRAME')
        curves=strip.channelbag(slot,ensure=True).fcurves
        def keys(n,attr,values):
            data=np.array(values)
            for i in range(data.shape[1]):
                c=curves.new('pose.bones["'+n+'"].'+attr,index=i)
                c.keyframe_points.add(len(times))
                c.keyframe_points.foreach_set('co',np.column_stack([times,data[:,i]]).astype('f').ravel())
                for pt in c.keyframe_points:pt.interpolation='LINEAR'
                c.update()
        for p in pair:
            poses=[pose(p,name,t) for t in times]
            if loop or name=='looks':poses[-1]=poses[0]
            report(p,name,poses)
            for n in [*bones,'cuff']:
                full='root' if n=='root' else p.pre+n
                if n=='root' and not p.L:continue
                node=g['nodes'][ids[full]]
                x,y,z,w=node.get('rotation',[0,0,0,1])
                base=Quaternion((w,x,y,z))
                prev=None;rotations=[];translations=[];local=[];delta=[]
                a=flip@R[full]
                for i,f in enumerate(poses):
                    if n=='root' or n=='cuff':q=Quaternion()
                    else:
                        par=bones[n][0]
                        q=Matrix(a.T@f.rot(par).T@f.rot(n)@a).to_quaternion()
                    if prev and q.dot(prev)<0:q.negate()
                    local.append(tuple(q));prev=q
                    qb=base@q;rotations.append([qb.x,qb.y,qb.z,qb.w])
                    if n=='hips':
                        t=a.T@(f.pos(n)-rest[n][0])*p.scale
                        delta.append(t)
                        translations.append(list(Vector(node.get('translation',[0,0,0]))+base@Vector(t)))
                channel(full,'rotation',rotations);keys(full,'rotation_quaternion',local)
                if translations:
                    keys(full,'location',delta);channel(full,'translation',translations)
        print('baked',name,len(times),flush=True)
    save(g,buf,'out/sw-pair.glb')
    for p in pair:p.ob.hide_render=True
    if 'quick' not in sys.argv:
        import sheet
        sheet.render(pair,img)
