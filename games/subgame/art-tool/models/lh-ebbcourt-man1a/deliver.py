"""Export the newly bound Blender mesh with the original sampled channels verbatim."""
import bpy,os,math,struct,json,collections
import numpy as np
from mathutils import Matrix,Vector
from math import pi
dest='out/lh-ebbcourt-man1a.glb'
src='refs/man1a.glb'
def read(path):
    data=open(path,'rb').read();start=20+struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:start]),data[start+8:]
def arr(g,bin,i):
    a=g['accessors'][i];view=g['bufferViews'][a['bufferView']]
    tp={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
    n={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']]
    return np.frombuffer(bin,tp,a['count']*n,view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def export(e,me):
    g,old=read(src)
    g['asset']={'generator':'Tide Court | Blender 5.1','version':'2.0'}
    prim=g['meshes'][0]['primitives'][0]
    joints=[g['nodes'][k]['name'] for k in g['skins'][0]['joints']]
    def conv(a):return (a[0],a[2],-a[1])
    # split vertices only at UV seams, no duplicated triangles
    attributes=[[],[],[],[],[],[]];ids={}
    for f in me.polygons:
        for l in f.loop_indices:
            vi=me.loops[l].vertex_index;vert=me.vertices[vi]
            a,b=me.uv_layers.active.data[l].uv
            key=(vi,a,b)
            if key not in ids:
                ids[key]=len(ids)
                w=sorted([(p.weight,joints.index(e.obj.vertex_groups[p.group].name)) for p in vert.groups if p.weight>0],reverse=True)
                assert 0<len(w)<=4 and abs(sum(k[0] for k in w)-1)<1e-5
                w+= [(0.0,0)]*(4-len(w))
                attributes[0].append(conv(vert.co))
                attributes[1].append(conv(vert.normal))
                attributes[2].append([a[1] for a in w])
                attributes[3].append([a[0] for a in w])
                attributes[5].append((a,1-b))
            attributes[4].append(ids[key])
    texidx=len(g['accessors'])
    prim['attributes']={'POSITION':0,'NORMAL':1,'JOINTS_0':2,'WEIGHTS_0':3,'TEXCOORD_0':texidx}
    prim['indices']=4
    g['accessors'].append({})
    views=g['bufferViews'];buf=bytearray()
    def write(b):
        offset=len(buf);buf.extend(b);buf.extend(bytes((-len(buf))%4))
        return {'buffer':0,'byteOffset':offset,'byteLength':len(b)}
    for i in range(5,len(views)):
        view=views[i];a=view['byteOffset']
        view.update(write(old[a:a+view['byteLength']]))
    for i,(typ,code,dtype) in enumerate([('VEC3',5126,'<f4'),('VEC3',5126,'<f4'),('VEC4',5121,'u1'),('VEC4',5126,'<f4'),('SCALAR',5123,'<u2'),('VEC2',5126,'<f4')]):
        x=np.array(attributes[i],dtype=dtype)
        j=texidx if i==5 else i
        if i==5:views.append({})
        k=len(views)-1 if i==5 else i
        views[k]={**write(x.tobytes()),'target':34963 if i==4 else 34962}
        g['accessors'][j]=dict(bufferView=k,componentType=code,type=typ,count=len(x))
        if i==0:g['accessors'][0].update(min=x.min(axis=0).tolist(),max=x.max(axis=0).tolist())
    for a in g['animations']:
        for s in a['samplers']:
            i=s['input'];data=arr(g,buf,i)
            g['accessors'][i].update(min=[float(data.min())],max=[float(data.max())])
            del data
    g['images']=[dict(name='Tide',mimeType='image/jpeg',bufferView=len(views))]
    views.append(write(open('tmp/wax.jpg','rb').read()))
    g['textures']=[{'source':0}]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    g['buffers']=[{'byteLength':len(buf)}]
    meta=json.dumps(g,separators=(',',':')).encode()
    meta+=b' '*((-len(meta))%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,len(meta)+len(buf)+28,len(meta),0x4e4f534a))
        f.write(meta)
        f.write(struct.pack('<I4s',len(buf),b'BIN\x00'));f.write(buf)
def pose(e,clip,frame):
    a=e.arm;ad=a.animation_data
    ad.use_nla=False;ad.action=None
    for b in a.pose.bones:b.matrix_basis=Matrix.Identity(4)
    a.data.pose_position='POSE' if clip else 'REST'
    if clip:
        ac=bpy.data.actions[clip]
        ad.action=ac;ad.action_slot=ac.slots[0]
        e.s.frame_set(int(frame),subframe=frame%1)
    bpy.context.view_layer.update()
    return bpy.data.meshes.new_from_object(e.obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
def turn(e,me,angle,tilt=0):
    m=Matrix.Rotation(math.radians(tilt),4,'X')@Matrix.Rotation(math.radians(angle),4,'Z')
    a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',a)
    coords=a.reshape(-1,3)@np.array(m.to_3x3()).T
    return m,coords.min(axis=0),coords.max(axis=0)
def place(e,me,angle,cx,cy,w,h,tilt=0,scale=None):
    m,lo,hi=turn(e,me,angle,tilt)
    if scale is None:scale=min(w/(hi[0]-lo[0]),h/(hi[2]-lo[2]))
    mid=(hi+lo)*scale/2
    o=bpy.data.objects.new('Pose',me)
    e.s.collection.objects.link(o)
    o.matrix_world=Matrix.Translation((cx-mid[0],0,cy-mid[2]))@Matrix.Scale(scale,4)@m
    return o
def clear(e):
    for o in list(e.s.objects):
        if o.name.startswith('Pose'):bpy.data.objects.remove(o,do_unlink=True)
def review(e):
    e.obj.hide_render=True
    for i,a in enumerate([0,-90,180,90,-38]):
        place(e,e.obj.data,a,i*.8,.89,.8,1.8,scale=1)
    e.render_scene(2000,970,4,(1.6,.89),'tmp/check.png',8)
    clear(e)
    for i,a in enumerate([0,-62,120]):
        m=e.obj.data
        obj=place(e,m,a,i*.755,.89,.8,1.8,scale=1)
        obj.location.z=0
    e.render_scene(2096,536,2.265,(.755,1.54),'tmp/face.png',8)
    clear(e)
def moves(e):
    e.obj.hide_render=True
    for i,ac in enumerate(sorted(bpy.data.actions,key=lambda a:a.name)):
        print(i,ac.name,ac.frame_range)
        for j,f in enumerate([.16,.36,.51,.68,.87]):
            me=pose(e,ac.name,ac.frame_range[1]*f)
            place(e,me,[-28,-60,5,148,43][j],(i//7)*5.25+j,-(i%7)*1.21,.96,1.17,5)
    e.render_scene(2132,1768,10.4,(4.62,-3.63),'tmp/poses.png',4)
    clear(e)
def finish(e,me):
    export(e,me)
    reimport(e)
    import verify
    verify.validate()
    if "sheet" in e.args or not e.args:sheet(e)
    if "moves" in e.args:moves(e)
    if "detail" in e.args:detail(e)
    if "game" in e.args:distance(e)
    if 'check' in e.args:review(e)
def detail(e):
    e.obj.hide_render=True
    for i,(clip,f,a) in enumerate([('set',11,0),('block',7,-40),('cheer',21,0),('spike',9,-20),('serve',17,-20),('glad',13,-23)]):
        m=pose(e,clip,f*1.25)
        ob=place(e,m,a,i%3,-(i//3),1,1)
        m4,lo,hi=turn(e,m,a)
        b=e.arm.pose.bones['head']
        mid=m4@b.head
        ob.matrix_world=Matrix.Translation((i%3-mid.x,0,-(i//3)-mid.z-.08))@m4
    e.render_scene(1110,348,3,(1,0),'tmp/joints.png',7)
    clear(e)

def reimport(e):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    e.s=bpy.context.scene;e.s.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(dest),bone_heuristic='BLENDER')
    e.obj=bpy.data.objects['soft'];e.obj.hide_render=True
    e.arm=next(o for o in e.s.objects if o.type=='ARMATURE')
    e.arm.data.pose_position='REST'
    mat=e.obj.data.materials[0]
    n=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(n.image.size)==(1024,1024)
    e.emiss(mat,n.outputs[0])
    bpy.context.view_layer.update()
def sheet(e):
    # Same placement and neutral background as the court family lineup.
    shadows=[]
    for cx,a in [(211,0),(599,-90),(989,180),(1382,-37)]:
        place(e,e.obj.data,a,cx/450,892/450,1,2,2.6,scale=1.018)
        shadows.append((cx+(0 if a==0 or a==180 else -48 if a==-90 else 30),852,121,11,.145))
    samples=[('ready',11,26,224),('dive',10,-68,375),('run',3,56,242),('set',7,-24,222),('serve',24,29,257),('cheer',17,32,280)]
    left=0
    for name,f,angle,w in samples:
        me=pose(e,name,1.25*f)
        tilt=4
        m,lo,hi=turn(e,me,angle,tilt)
        sc=min(187,(w-16)/(hi[0]-lo[0]),348/(hi[2]-lo[2]))
        y=1282 if name!='dive' else 1247
        if name in ('cheer','run'):y-=13
        cx=left+w/2
        place(e,me,angle,cx/450,(1340-y+.5*sc*(hi[2]-lo[2]))/450,1,2,tilt,scale=sc/450)
        shadows.append((cx,1290,w*.34,8,.105 if name!='dive' else .069))
        left+=w
    assert left==1600
    e.render_scene(1600,1340,1600/450,(800/450,670/450),'tmp/trans.png',6 if 'fast' in e.args else 24)
    # Add the presentation ground behind the actual unlit pass.
    im=bpy.data.images.load(os.path.abspath('tmp/trans.png'))
    buf=np.empty(1600*1340*4,np.float32)
    im.pixels.foreach_get(buf)
    rgba=buf.reshape(1340,1600,4)[::-1]
    Y,X=np.ogrid[:1340,:1600];Y=Y.astype('f');X=X.astype('f')
    bg=np.zeros((1340,1600,3),np.float32)
    bg[:910]=np.array([242,244,238])+np.linspace(0,1,910)[:,None,None]*[7,5,1]
    bg[910:]=np.array([208,232,227])+np.linspace(0,1,430)[:,None,None]*[12,7,2]
    bg+=np.clip(1-((X-800)/720)**2,0,1)[...,None]*2.4
    for x,y,rx,ry,a in shadows:
        q=np.exp(-((X-x)/rx)**2-((Y-y)/ry)**2)
        bg+=(np.array([54,86,93])-bg)*(a*q+.34*a*q**3)[...,None]
    rgb=rgba[:,:,:3]*rgba[:,:,3:]+bg*(1-rgba[:,:,3:])/255
    buf=rgba[::-1].copy()
    rgb=rgb[::-1]
    buf[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    buf[:,:,3]=1
    final=bpy.data.images.new('Turnaround',1600,1340,alpha=False,float_buffer=True)
    final.pixels.foreach_set(buf.ravel());final.update()
    e.s.render.image_settings.color_mode='RGB'
    final.save_render(e.base+'/out/sheet.png',scene=e.s)
    clear(e)

def distance(e):
    # 900-pixel phone viewport, 55-degree vertical FOV
    for i,(clip,f,d,a,cx) in enumerate([('idle',11,3,15,192),('run',15,5,157,492),('ready',6,6,191,713),('block',7,8,162,921)]):
        me=pose(e,clip,1.25*f)
        k=900/(2*math.tan(math.radians(55/2))*d)
        angle=6 if i else 0
        m,lo,hi=turn(e,me,a,angle)
        place(e,me,a,cx/300,(30+.5*k*(hi[2]-lo[2]))/300,1,1,angle,k/300)
    e.render_scene(1040,570,1040/300,(520/300,285/300),'tmp/game.png',10)
    clear(e)
