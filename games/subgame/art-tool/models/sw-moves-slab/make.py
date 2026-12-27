"""node blender.mjs make.py  then  python3 sheet.py
Local, fixed reference data. The runtime glTF contains only the skinned mannequin.
"""
import os,sys,copy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh
from mathutils import Matrix,Quaternion,Vector
from motions import *
import model
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import Counter
flip=np.diag([-1.,-1.,1.])
path='out/sw-moves-slab.glb'
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)

def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30;scene.frame_start=0;scene.frame_end=90
    return scene
def texture(data,stem):
    p=os.path.abspath('tmp/'+stem+'.jpg')
    Path(p).write_bytes(data)
    img=bpy.data.images.load(p)
    mat=bpy.data.materials.new(stem);mat.use_nodes=True
    tree=mat.node_tree;tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=img;tree.nodes.active=tex;tex.select=True
    tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    return mat
def skeleton():
    # Same mesh and edit bones as model.py / publish.py. Keep the accepted atlas,
    # UV splits and exact per-loop normals in the glTF instead of unwrapping again.
    fresh()
    ob=model.mesh(model.build(),'body')
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.to_mesh(ob.data);bm.free()
    ps=np.array([v.co[:] for v in ob.data.vertices])@flip
    assert len(ob.data.polygons)==len(man['F'])
    d2=((ps[:,None]-man['P'][None,:])**2).sum(2).min(1)
    print('rebuild delta',np.sqrt(d2.max()))
    assert d2.max()<1e-9
    # Transfer the accepted loops by face and xyz. UV seams split the source indices.
    def key(x):return tuple(np.rint(x*1e5).astype(int))
    uvmap={frozenset(key(p) for p in man['P'][tri]):{key(man['P'][i]):man['U'][i] for i in tri} for tri in man['F']}
    uv=ob.data.uv_layers.active
    for p in ob.data.polygons:
        keys=[key(ps[i]) for i in p.vertices]
        data=uvmap.get(frozenset(keys))
        if data:
            for j,k in zip(p.loop_indices,keys):
                u,v=data[k]
                uv.data[j].uv=(u,1-v)
    ob.data.materials.append(texture(body.jpg,'Porcelain'))
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(name)
        b.head=flip@head;b.tail=flip@tail
        if name in ('cape1','cape2','skirtF','skirtB'): b.roll=0
        else:b.align_roll(Vector(flip@rest[name][1][:,1]))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent=arm;ob.modifiers.new('sw-human','ARMATURE').object=arm
    for p in ob.data.polygons:p.use_smooth=True
    bpy.context.view_layer.update()
    return arm
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def publish(arm):
    g=copy.deepcopy(body.g)
    # Retain the eight live buffer views only. In the source the inverse binds
    # follow the weapon data, so compact and readdress the views explicitly.
    g['meshes']=g['meshes'][:1]
    g['accessors']=g['accessors'][:7];g['bufferViews']=g['bufferViews'][:8]
    buf=bytearray()
    for view in g['bufferViews']:
        off=view['byteOffset'];view['byteOffset']=len(buf)
        buf+=body.bin[off:off+view['byteLength']]
        buf+=b'\0'*(-len(buf)%4)
    cut=body.ids['sword']
    def remap(seq):return [x-int(x>cut) for x in seq if x!=cut]
    del g['nodes'][cut]
    for node in g['nodes']:
        if 'children' in node:node['children']=remap(node['children'])
    g['scenes'][0]['nodes']=remap(g['scenes'][0]['nodes'])
    g['skins'][0]['joints']=remap(g['skins'][0]['joints'])
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    g['animations']=[]
    def access(a,kind):
        v=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    dev={n:abs(R[n]-flip@C@body.bind[body.ids[n]][:3,:3].T).max() for n in bones}
    print('bind axes error',max(dev.values()),[n for n in bones if dev[n]>.00001])
    assert max(dev.values())<3e-5
    # Remove Blender single-precision roundoff in the zero-roll cloth matrices.
    for n in list(bones)[-4:]:
        R[n]=np.array(Matrix(flip@C@body.bind[body.ids[n]][:3,:3].T).to_quaternion().to_matrix())
    arm.animation_data_create()
    for name,span in clips.items():
        times=np.arange(0,span+.001,1 if name=='slab-lie' else .125)
        if name=='slab-lie':times=np.r_[0.,.01,times[1:-1],span-.01,span]
        poses=[move(name,t) for t in times]
        # Duplicate the stationary sample on each side of the breathing seam.
        if name=='slab-lie':poses[1]=poses[-2]=poses[0]
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        a=bpy.data.actions.new(name);a.use_fake_user=True
        arm.animation_data.action=a
        for n,(parent,_,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            qprev=None;rotations=[];locations=[]
            for t,p in zip(times,poses):
                delta=p.rot(parent).T@p.rot(n) if parent else I
                q=Matrix(R[n].T@flip@delta@flip@R[n]).to_quaternion()
                if qprev and q.dot(qprev)<0:q.negate()
                qprev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qnode=(basis@q).normalized()
                rot=[qnode.x,qnode.y,qnode.z,qnode.w]
                if p is guard:
                    rot=body.clips['guard'][1][body.ids[n],'rotation'][0]
                    if rot@np.array([qnode.x,qnode.y,qnode.z,qnode.w])<0:rot=-rot
                rotations.append(rot)
                if n in ('root','hips'):
                    loc=R[n].T@flip@(p.pos(n)-rest[n][0])
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=n)
                    val=np.array(Vector(node.get('translation',(0,0,0)))+basis@Vector(loc))
                    if p is guard:val=body.clips['guard'][1][body.ids[n],'translation'][0]
                    locations.append(val)
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,a.frame_range[:])
        arm.animation_data.action=None
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    pack(g,buf,path)

def contacts(gl):
    tags=np.array(list(bones))[man['W'][man['F']].mean(1).argmax(1)]
    G,Q=rest['gripR']
    blade=((sword['P'][sword['F']].mean(1)-G)@Q[:,0])>.072
    surface=stone['P'][stone['F'],2].min(1)>.06
    def tree(P,m):return BVHTree.FromPolygons(P.tolist(),m['F'].tolist(),all_triangles=True)
    rows=[]
    for n,(ts,d) in gl.clips.items():
        hits=Counter();selfhit=Counter();clothhit=Counter()
        for t in np.unique(np.r_[ts,np.arange(0,ts[-1]+.001,.25 if n=="slab-lie" else .0625)]):
            f=gl.pose(n,t)
            P=points(man,f);A=tree(P,man)
            B=tree(points(sword,f),sword);S=tree(points(stone,f),stone)
            for msg in set(('blade' if blade[j] else 'hilt',str(tags[i])) for i,j in A.overlap(B) if blade[j] or tags[i] not in ('handR','fingersR','foreR')):hits[msg]+=1
            for msg in set(('stone' if surface[j] else 'strap',str(tags[i])) for i,j in A.overlap(S) if surface[j] or tags[i] not in ('handL','fingersL','foreL')):hits[msg]+=1
            for msg in set(tuple(sorted([str(tags[i]),str(tags[j])])) for i,j in A.overlap(A) if i<j and tags[i]!=tags[j] and bones[tags[i]][0]!=tags[j] and bones[tags[j]][0]!=tags[i]):selfhit[msg]+=1
            for b in list(bones)[-4:]:
                vec=f.rot(b)@(bones[b][2]-bones[b][1])
                co,_,idx,dist=A.ray_cast(f.pos(b),unit(vec),norm(vec))
                if co is not None:clothhit[b,str(tags[idx])]+=1
        print(n, 'contact',hits,'cloth',clothhit,'body',selfhit)
        rows.append((n,hits,clothhit,selfhit))
    Path('tmp/check.txt').write_text(str(rows))
    return rows
def camera(az,el):
    return yaw(az)@pitch(-el)@np.column_stack((-X,Z,Y))
def strips(gl):
    # Many independent views projected into a common orthographic plane.
    # No scene lights or simulated lighting. Each character uses the original atlas.
    scene=fresh()
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False
    scene.display.render_aa='16'
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_percentage=100
    materials=[texture(body.jpg,'Porcelain'),texture(slab.jpg,'Causeway')]
    cam=bpy.data.objects.new('proof',bpy.data.cameras.new('proof'))
    scene.collection.objects.link(cam);scene.camera=cam
    cam.location=(0,0,15);cam.data.type='ORTHO'
    def atlas(tag,tiles,cols,w,h):
        rows=len(tiles)//cols
        scene.render.resolution_x=w*cols;scene.render.resolution_y=h*rows
        cam.data.ortho_scale=max(w*cols,h*rows)/200
        packets=[[],[]]
        for j,(f,az,el,scale,cz,cx,show) in enumerate(tiles):
            view=camera(az,el)
            shapes=[(points(m,f)@view,m) for m in [man,sword,stone] if m is not stone or show]
            union=np.concatenate([p for p,m in shapes])
            if cx is None:cx=(union[:,0].max()+union[:,0].min())*.5
            if cz is None:cz=(union[:,1].max()+union[:,1].min())*.5
            for P,m in shapes:
                P[:,:2]=((P[:,:2]-[cx,cz])*scale+[(j%cols+.5-cols/2)*w,(rows/2-j//cols-.5)*h])/200
                packets[int(m is stone)].append((P,m))
        obs=[]
        for i,packet in enumerate(packets):
            if not packet:continue
            ps=[];fs=[];uv=[];k=0
            for P,m in packet:
                ps.append(P);fs.append(m['F']+k);uv.append(m['U'][m['F']]);k+=len(P)
            me=bpy.data.meshes.new('poses')
            me.from_pydata(np.concatenate(ps).tolist(),[],np.concatenate(fs).tolist())
            ob=bpy.data.objects.new('strip',me);scene.collection.objects.link(ob);obs.append(ob)
            me.materials.append(materials[i])
            uv=np.concatenate(uv);uv[:,:,1]=1-uv[:,:,1]
            me.uv_layers.new().data.foreach_set('uv',uv.astype('f').ravel())
            me.update()
        scene.render.filepath=os.path.abspath('tmp/'+tag+'.png')
        bpy.ops.render.render(write_still=True)
        for ob in obs:bpy.data.objects.remove(ob,do_unlink=True)
    poses=[[gl.pose(n,t) for t in np.linspace(0,d,12)] for n,d in clips.items()]
    for name,az,el in [('side',90,0),('front',0,5),('rear',218,16),('top',90,90)]:
        tiles=[]
        for i,ps in enumerate(poses):
            for f in ps:
                if name=='side':sc,z,cx=197,.91,.34
                elif name=='top':sc,z,cx=195,0,.34
                elif name=='front':sc,z,cx=194,.88,None
                else:sc,z,cx=176,.85,None
                if i in (1,2):
                    if name=='front':sc,z=410,.225
                    if name=='rear':sc,z=243,.32
                    if name=='side':sc,z,cx=211,.22,.424
                    if name=='top':sc,z,cx=211,0,.424
                tiles.append((f,az,el,sc,z,cx,True))
        atlas(name,tiles,6,472,420)
    atlas('cover',[(poses[1][0],111,40,475,None,None,True),(poses[1][0],90,90,475,None,None,True),(poses[1][0],270,9,475,None,None,True)],1,1024,560)
    atlas('game',[(f,193,12,125,.85,None,True) for ps in poses for f in ps],6,290,250)
    atlas('stance' ,[(guard,az,el,271,None,None,True) for az,el in [(0,0),(90,0),(180,0),(222,10),(270,0),(35,12)]]+[(poses[1][0],az,el,257,None,None,show) for az,el,show in [(90,90,True),(90,90,False),(270,6,True),(90,0,False),(38,20,False),(315,14,False)]],3,540,552)
def main():
    arm=skeleton()
    publish(arm)
    gl=File(path)
    rows=contacts(gl)
    from audit import check
    check(gl,rows)
    strips(gl)
    # Verify that the game's file also re-imports as four separate actions.
    fresh()
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    rig=bpy.data.objects['sw-human']
    print('reimport',[(a.name,a.frame_range[:]) for a in bpy.data.actions],len(rig.data.bones))
    assert len(rig.data.bones)==32 and len(bpy.data.actions)==4
if __name__=='__main__':main()
