"""Blender 5.1: node blender.mjs make.py
Then run python3 -B verify.py and python3 -B plate.py for notes and sheet.
No re-export of the character. Only replace the animation part of the GLB.
"""
from pathlib import Path
import sys,os,importlib.util
here=Path(__file__).resolve().parent
os.chdir(here)
sys.dont_write_bytecode=True
sys.path[:0]=[str(here),str(here/'refs')]
import bpy, numpy as np
from mathutils import Matrix,Quaternion,Vector
from steps import *

spec=importlib.util.spec_from_file_location('legacy',here/'refs/make.py')
legacy=importlib.util.module_from_spec(spec)
spec.loader.exec_module(legacy)
os.chdir(here)
sc=bpy.context.scene
sc.render.fps=30
sc.frame_start=0
sc.frame_end=14
A=np.array([[-1.,0.,0.],[0.,0.,1.],[0.,1.,0.]]) # rig to glTF
B=np.array([[1.,0.,0.],[0.,0.,-1.],[0.,1.,0.]]) # glTF to Blender
flip=legacy.flip
g,buf=legacy.load_glb('refs/sw-trimmer.glb')
ids={n['name']:i for i,n in enumerate(g['nodes'])}
sk=g['skins'][0]

def chunk(index):
    data=g['bufferViews'][index]
    i=data.get('byteOffset',0)
    return bytes(buf[i:i+data['byteLength']])

def read(i):
    sp=g['accessors'][i]
    ty={5126:'<f4',5121:'u1',5123:'<u2'}[sp['componentType']]
    return np.frombuffer(chunk(sp['bufferView']),ty).reshape(sp['count'],-1)

def import_original():
    # The original vertex splits and joint indices are retained for playback.
    prim=g['meshes'][0]['primitives'][0]
    attr=lambda n:read(prim['attributes'][n])
    P=attr('POSITION')@B.T
    F=read(prim['indices']).reshape(-1,3)
    uv=attr('TEXCOORD_0')[F]*512.
    W=np.zeros((len(P),len(names)))
    for j,idx in enumerate(sk['joints']):
        n=g['nodes'][idx]['name']
        W[:,names.index(n)]=(attr('WEIGHTS_0')*(attr('JOINTS_0')==j)).sum(1)
    path=here/'tmp'/'Trimmer.jpg'
    path.write_bytes(chunk(g['images'][0]['bufferView']))
    tex=bpy.data.images.load(str(path))
    tex.pack()
    mat=bpy.data.materials.new(g['materials'][0]['name'])
    mat.use_nodes=True
    node=mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image=tex
    mat.node_tree.nodes.active=node
    mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mat.use_backface_culling=True
    ob=legacy.body(P,F,uv,mat)
    arm=legacy.rig(ob,W)
    bind=np.linalg.inv(read(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float))
    for idx,m in zip(sk['joints'],bind):
        n=g['nodes'][idx]['name']
        bp=np.array(arm.data.bones[n].matrix_local)
        assert np.max(abs(bp[:3]-B@m[:3]))<2.e-6, n
        assert np.max(abs(bp[:3,3]-flip@start(n)))<2.e-6, n
    return ob,arm,mat

def discard_clips():
    # The legacy animation views form the complete tail of the buffer.
    anim=set(i for a in g['animations'] for s in a['samplers'] for i in [s['input'],s['output']])
    tail=min(anim)
    assert anim==set(range(tail,len(g['accessors'])))
    views={g['accessors'][i]['bufferView'] for i in anim}
    assert views==set(range(min(views),len(g['bufferViews'])))
    del buf[g['bufferViews'][min(views)]['byteOffset']:]
    del g['bufferViews'][min(views):]
    del g['accessors'][tail:]
    g['animations']=[]

def access(data,kind):
    ar=np.array(data,dtype='<f4')
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=ar.nbytes))
    buf.extend(ar.tobytes())
    sp=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(ar),componentType=5126)
    if kind=='SCALAR':sp.update(min=[float(ar.min())],max=[float(ar.max())])
    g['accessors'].append(sp)
    return len(g['accessors'])-1

def times(d):
    # Exact contact events, 30 Hz frames and an extra 10 samples per frame
    # through the IK arcs. Two very close keys preserve the loop tangent.
    events=[u for k in sides for pair in flights(k,d) for u in pair]
    fixed=np.r_[events,beats(d),.04,DURATION-.04]
    grid=[t for t in np.linspace(0,DURATION,133) if min(abs(t-fixed))>.022]
    return np.unique(np.round(np.r_[grid,fixed],6))

def bake(arm,label,d):
    ts=times(d)
    poses=[pose(t,d) for t in ts]
    assert max(max(f.error.values()) for f in poses)<1.e-7
    action=bpy.data.actions.new(label)
    action.use_fake_user=True
    arm.animation_data.action=action
    clip=dict(name=label,channels=[],samplers=[])
    g['animations'].append(clip)
    src=access(ts/30,'SCALAR')
    def add(n,path,ar):
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=ids[n],path=path)))
        dest=access(ar,'VEC4' if path=='rotation' else 'VEC3')
        clip['samplers'].append(dict(input=src,output=dest,interpolation='LINEAR'))
    for n,(parent,h,_) in bones.items():
        pb=arm.pose.bones[n]
        pb.rotation_mode='QUATERNION'
        rest=pb.bone.matrix_local
        if parent:rest=arm.data.bones[parent].matrix_local.inverted()@rest
        else:rest=Matrix(B.T).to_4x4()@rest
        rot=rest.to_quaternion().normalized()
        basis=flip@np.array(pb.bone.matrix_local.to_3x3())
        def orientation(f):
            if not parent:return Quaternion()
            return Matrix(basis.T@f.rot(parent).T@f.rot(n)@basis).to_quaternion().normalized()
        qs=[orientation(f) for f in poses]
        for i in range(1,len(qs)):
            if qs[i].dot(qs[i-1])<0:qs[i].negate()
        # Give the two adjacent SLERP segments equal angular velocities.
        seam=qs[0].rotation_difference(qs[1]).slerp(qs[-2].rotation_difference(qs[-1]),.5)
        qs[1]=qs[0]@seam
        qs[-2]=qs[-1]@seam.inverted()
        rs=[];xs=[]
        xyz=np.array([f.at(n) for f in poses])
        tangent=.5*(xyz[1]-xyz[-2])
        xyz[1]=xyz[0]+tangent
        xyz[-2]=xyz[0]-tangent
        for t,q,point in zip(ts,qs,xyz):
            pb.rotation_quaternion=q
            pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
            value=(rot@pb.rotation_quaternion).normalized()
            if n=='root':rs.append(g['nodes'][ids[n]]['rotation'])
            else:rs.append([value.x,value.y,value.z,value.w])
            if n=='hips':
                pb.location=Vector(basis.T@(point-h))
                pb.keyframe_insert('location',frame=float(t),group=n)
                xs.append(list(rest.translation+rot@pb.location))
        add(n,'rotation',rs)
        if xs:add(n,'translation',xs)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    assert len(fc.keyframe_points)==len(ts), (fc.data_path,len(fc.keyframe_points),len(ts))
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
    print('Baked',label,len(ts),action.frame_range[:],flush=True)
    arm.animation_data.action=None

def workbench(ob,arm,mat):
    # Evaluate the actual armature modifier in Blender for a close proof.
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    vertices=[];faces=[];uv=[]
    for j,label in enumerate(ACTIONS):
        arm.animation_data.action=bpy.data.actions[label]
        for i,(t,az,el) in enumerate([(0,0,0),(1.6,10,8),(3.3,0,0),(4.9,88,0),(9.9,180,0),(11.5,-40,12)]):
            sc.frame_set(int(t),subframe=t-int(t))
            mesh=ob.evaluated_get(dep).data
            points=np.empty(len(mesh.vertices)*3,'f')
            mesh.vertices.foreach_get('co',points)
            P=points.reshape(-1,3)@flip
            a,b=np.radians([az,el])
            cam=v(np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b))
            horiz=v(-np.cos(a),np.sin(a),0)
            q=P@np.stack([horiz,np.cross(cam,horiz),cam]).T
            q-=(q.min(0)+q.max(0))*.5
            q+=( (i-2.5)*.962,(.5-j)*1.45,0 )
            fs=np.array([tuple(p.vertices) for p in mesh.polygons])
            faces.append(fs+len(vertices)*len(P))
            vertices.append(q)
            tc=np.empty(len(mesh.loops)*2,'f')
            mesh.uv_layers.active.data.foreach_get('uv',tc)
            uv.append((tc.reshape(-1,3,2)*[1,-1]+[0,1])*512)
        arm.animation_data.action=None
    ob.hide_render=True
    legacy.body(np.concatenate(vertices),np.concatenate(faces),np.concatenate(uv),mat,'Inspection')
    cam=bpy.data.cameras.new('Proof')
    cam.type='ORTHO';cam.ortho_scale=5.772
    sc.camera=bpy.data.objects.new('Proof',cam)
    sc.collection.objects.link(sc.camera)
    sc.camera.location=(0,0,6)
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=2886;sc.render.resolution_y=1450;sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.display.render_aa='16'
    d=sc.display.shading
    d.light='FLAT';d.color_type='TEXTURE';d.show_cavity=False;d.show_shadows=False;d.show_specular_highlight=False
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.filepath=str(here/'tmp/workbench.png')
    bpy.ops.render.render(write_still=True)

def main():
    ob,arm,mat=import_original()
    discard_clips()
    arm.animation_data_create()
    for label,d in ACTIONS.items():bake(arm,label,d)
    legacy.save_glb(g,buf,'out/sw-side-trimmer.glb')
    arm.animation_data.action=bpy.data.actions['scurries-left']
    sc.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=str(here/'tmp/Scurries.blend'))
    workbench(ob,arm,mat)
if __name__=='__main__':main()
