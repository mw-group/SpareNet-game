"""Run with node blender.mjs make.py. Build out/ and a Blender scene in tmp/."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from choreography import *
import bpy,model,publish,copy,subprocess,shutil
from mathutils import Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from collections import defaultdict
from pathlib import Path
dest='out/sw-moves-coatstand.glb'
def exact_mesh():
    # Rebuild with the reference skinning script and check dimensions against the approved export.
    ob=model.mesh(model.build(),'body')
    P=np.array([p.co[:] for p in ob.data.vertices])*[-1,-1,1]
    approved=walk.meshes[0]['P']
    def keys(q):return {tuple(p) for p in np.round(q,5)}
    print('Body from model.py',len(P),'different vertex positions',len(keys(P)-keys(approved)))
    assert len(keys(P)-keys(approved))<10
    bpy.data.objects.remove(ob,do_unlink=True)
def setup():
    # Preserve the production triangulation, atlas, skin and original inverse binds bit for bit.
    g=copy.deepcopy(walk.g);g['animations']=[]
    g['asset']['generator']='Blender 5.1 / Coat stand motion rig'
    g['accessors']=g['accessors'][:7]
    g['bufferViews']=g['bufferViews'][:8]
    buf=bytearray(walk.bin[:g['bufferViews'][7]['byteOffset']+g['bufferViews'][7]['byteLength']])
    def view(b,**extra):
        buf.extend(bytes(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b),**extra));buf.extend(b)
        return len(g['bufferViews'])-1
    def add(arr,kind,dtype=5126,target=0,bounds=False):
        values=np.asarray(arr,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[dtype])
        a=dict(type=kind,componentType=dtype,count=len(values),bufferView=view(values.tobytes(),**(dict(target=target) if target else {})))
        if bounds or kind=='SCALAR' and dtype==5126:
            a['min']=np.atleast_1d(values.min(0)).tolist();a['max']=np.atleast_1d(values.max(0)).tolist()
        g['accessors'].append(a);return len(g['accessors'])-1
    g['images'][1]=dict(name='coatstand',mimeType='image/jpeg',bufferView=view(stand.image(0)))
    g['materials'][1]=copy.deepcopy(stand.g['materials'][0])
    g['materials'][1]['pbrMetallicRoughness']['baseColorTexture']['index']=1
    g['nodes'][29]['name']='sw-coatstand'
    rot=walk.B['gripR']
    verts=(pole@rot.T+rest['gripR'][0])@C
    J=np.zeros((len(pole),4));J[:,0]=walk.names.index('gripR')
    W=np.zeros_like(J);W[:,0]=1
    attrs={key:add(data,kind,dtype,34962,key=='POSITION') for key,data,kind,dtype in [
        ('POSITION',verts,'VEC3',5126),('NORMAL',stand.arr(1)@rot.T@C,'VEC3',5126),
        ('TEXCOORD_0',stand.arr(2),'VEC2',5126),('JOINTS_0',J,'VEC4',5121),('WEIGHTS_0',W,'VEC4',5126)]}
    g['meshes'][1]=dict(name='sw-coatstand',primitives=[dict(material=1,attributes=attrs,indices=add(stand.arr(3).ravel(),'SCALAR',5123,34963))])
    return g,buf,add
def bake():
    g,buf,add=setup()
    ref=walk.clips['pole-ready'][1]
    for i,name in enumerate(titles):
        ts=times(i)
        fs=[pose(i,t) for t in ts]
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        idx=add(ts,'SCALAR')
        def track(node,path,values):
            anim['channels'].append(dict(target=dict(node=node,path=path),sampler=len(anim['samplers'])))
            anim['samplers'].append(dict(input=idx,output=add(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,*_) in bones.items():
            j=walk.ids[n];base=g['nodes'][j];x,y,z,w=base.get('rotation',[0,0,0,1])
            q0=Quaternion((w,x,y,z))
            B=walk.B[n]
            arr=[]
            for f in fs:
                R=(f.rot(parent).T@f.rot(n)) if parent else I
                q=q0@Matrix(B.T@R@B).to_quaternion()
                q.normalize()
                arr.append([q.x,q.y,q.z,q.w])
            def save(path,data):
                data=np.array(data)
                if i<7 and (j,path) in ref:
                    data[-1]=ref[j,path][0]
                    if i in (0,3):data[0]=data[-1]
                if path=='rotation':
                    for k in range(1,len(data)):
                        if data[k]@data[k-1]<0:data[k]*=-1
                if i==7:
                    data[-1]=data[0]
                    dv=.5*(data[1]-data[-2]);a=data[0]
                    if path=='rotation':
                        dv-=a*(dv@a)
                        data[1]=unit(a+dv);data[-2]=unit(a-dv)
                    else:data[1]=a+dv;data[-2]=a-dv
                track(j,path,data)
            save('rotation',arr)
            if n=='hips':save('translation',[base['translation']+walk.B['root'].T@(f.pos(n)-rest[n][0]) for f in fs])
            if n=='root':save('translation',np.zeros((len(ts),3)))
            if n=='gripR':save('scale',np.tile(np.full(3,.000001) if i==7 else base.get('scale',[1,1,1]),(len(ts),1)))
            if n=='skirtF':
                a=np.array(base['translation'])
                # Keep the fabric outside the thigh as the planted leg flexes deeply.
                save('translation',[a+(walk.B['hips'].T@f.rot('hips').T@v(.042,.051,.009))*smooth((t-.342)/.107)*smooth((.601-t)/.103) if i==1 else a for f,t in zip(fs,ts)])
        print('Baked',name,len(ts))
    publish.pack(g,buf,dest)
def inspect(gl):
    def tree(P,F):return BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    body,staff=gl.meshes
    tags=np.array(gl.names)[body['D'][body['F']].mean(1).argmax(1)]
    axial=pole[staff['F'],1].mean(1)
    results=[]
    for i,(n,(ts,data)) in enumerate(gl.clips.items()):
        hits=defaultdict(list)
        ts=np.unique(np.round(np.r_[ts,.5*(ts[1:]+ts[:-1])],6))
        for t in ts:
            f=gl.frame(n,t)
            a,b=gl.verts(f),gl.verts(f,1)
            ta=tree(a,body['F']);tb=tree(b,staff['F'])
            for k in ('cape1','cape2','skirtF','skirtB'):
                start=f.pos(k);D=f.rot(k)@(bones[k][2]-bones[k][1])
                pt,normal,idx,dist=ta.ray_cast(start+.04*D,unit(D),norm(D)*.95)
                if pt and 'arm' not in tags[idx] and 'fore' not in tags[idx]:
                    hits[(k,'cloth '+tags[idx])].append(t)
            if i==7:continue
            contacts={(tags[p],'tail' if axial[q]<-.39 else 'shaft' if axial[q]<1.2 else 'crown') for p,q in ta.overlap(tb) if tags[p] not in ('handR','fingersR')}
            for k in contacts:hits[k].append(t)
        for (k,j),times_ in hits.items():
            print(n,k,j,len(times_),round(min(times_),3),round(max(times_),3))
            results.append([n,str(k),j,times_])
    Path('tmp/contacts.json').write_text(json.dumps(results))
def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    exact_mesh()
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(dest),bone_heuristic='BLENDER',merge_vertices=True)
    arm=bpy.data.objects['sw-human']
    print('Blender reimport',len(arm.data.bones),'bones',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    assert len(bpy.data.actions)==8
    for a in bpy.data.actions:
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=72
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/coatstand.blend'))
if __name__=='__main__':
    for path in ['tmp','out']:Path(path).mkdir(exist_ok=True)
    bake()
    inspect(Source(dest))
    if 'check' not in sys.argv:
        scene()
        if 'plates' in sys.argv:
            from workbench import plates
            plates()

        # Use the project Python with Pillow for the print sheet. No external fonts or files.
        env={k:v for k,v in os.environ.items() if k not in ('PYTHONHOME','PYTHONPATH')}
        env['PYTHONDONTWRITEBYTECODE']='1'
        py=shutil.which('python3')
        for script in ('report.py','sheet.py'):
            subprocess.run([py,script],check=True,env=env)
