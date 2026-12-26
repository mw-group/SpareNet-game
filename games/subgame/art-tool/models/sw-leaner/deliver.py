"""Publish a Blender cage using an explicit GLB skin and action baker.
Keep the full joint order, even for joints that have constant curves."""
import numpy as np,json,struct
from motion import bones,flip,v,X,Y,Z,O,I,sides,unit,skinning,idle,walk,tests
from pathlib import Path
gltf=np.array([[1.,0,0],[0,0,1],[0,-1,0]])@flip
names=list(bones)
def quat(a):
    # Quaternion of a 3x3 orthogonal frame, xyzw
    d=np.array([a[0,0],a[1,1],a[2,2],a.trace()])
    K=np.array([[2*d[0]-d[3],a[1,0]+a[0,1],a[2,0]+a[0,2],a[2,1]-a[1,2]],
                [0,2*d[1]-d[3],a[2,1]+a[1,2],a[0,2]-a[2,0]],
                [0,0,2*d[2]-d[3],a[1,0]-a[0,1]],[0,0,0,d[3]]])
    i=K.diagonal().argmax()
    return unit((K+K.T+np.diag(1-K.diagonal()))[i])
def rest(n):
    parent,a,b=bones[n]
    y=unit(b-a)
    ref=Z if abs(y[1])>.65 or n=='root' else Y
    x=unit(np.cross(y,ref));z=np.cross(x,y)
    return np.stack([x,y,z],axis=1)
R={n:rest(n) for n in names}
def frames(name):
    N,fn=(90,idle) if name=='idle' else (36,walk)
    t=np.arange(N+1,dtype=float)
    return t,[fn(i) for i in t]
def keys(n,poses):
    p,a,b=bones[n]
    ref=R[p].T if p else gltf
    Q=[]
    for f in poses:
        q=quat(ref@(f.r(p).T if p else I)@f.r(n)@R[n])
        if Q and q@Q[-1]<0:q=-q
        Q.append(q)
    Q=np.array(Q)
    # Centre the tangent in quaternion space. Exactly matching angular
    # increments to and from the boundary, including after linear sampling.
    center=Q[0]
    assert center@Q[-1]>.99999
    if len(Q)==37 and n.startswith(('leg','shin','foot','toe')):
        # Preserve the supported leg exactly. Continue its increment to the
        # other side of the seam, on the outgoing or incoming free foot.
        if n.endswith('R'):Q[-2]=2*(Q[1]@center)*center-Q[1]
        else:Q[1]=2*(Q[-2]@center)*center-Q[-2]
        return Q
    diff=(Q[1]-Q[-2])*.5
    diff-=center*(diff@center)
    Q[1]=unit(center+diff);Q[-2]=unit(center-diff)
    return Q
def shift(poses):
    d=np.stack([R['root'].T@f.a('hips') for f in poses])
    dif=(d[1]-d[-2])*.5
    d[1]=d[0]+dif;d[-2]=d[0]-dif
    return d
def save(m,d,texture):
    dst=Path('out/sw-leaner.glb')
    P,F,N,ix,UV=[d[k] for k in ('P','F','N','ix','UV')]
    W,pose=skinning(m,ix)
    hits=np.argsort(-W,axis=1)[:,:4]
    weights=np.take_along_axis(W,hits,axis=1)
    assert np.allclose(weights.sum(1),1)
    # glTF uses a single index stream: split only at seams.
    uv=np.stack([UV[:,:,0],1-UV[:,:,1]],axis=-1)
    rows,ind=np.unique(np.column_stack([F.ravel(),uv.reshape(-1,2)]),axis=0,return_inverse=True)
    sel=rows[:,0].astype(int)
    data=bytearray()
    g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Leaner action baker'),scene=0,
           scenes=[dict(name='Scene',nodes=[0])],nodes=[dict(name='sw-leaner',children=[1,2]),dict(name='body',mesh=0,skin=0)],
           skins=[],meshes=[],images=[],animations=[],textures=[dict(source=0,sampler=0)],
           samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
           extensionsUsed=['KHR_materials_unlit'],materials=[dict(name='Grey office',extensions={'KHR_materials_unlit':{}},
           pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.,roughnessFactor=1.))],
           accessors=[],bufferViews=[])
    def block(buf):
        data.extend(b'\0'*(-len(data)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(buf)))
        data.extend(buf)
        return len(g['bufferViews'])-1
    def accessor(a,kind,ctype=5126,bounds=False):
        a=np.asarray(a,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[ctype])
        spec=dict(componentType=ctype,type=kind,count=len(a),bufferView=block(a.tobytes()))
        if bounds:spec.update(min=np.atleast_1d(a.min(0)).tolist(),max=np.atleast_1d(a.max(0)).tolist())
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    cb=gltf@flip
    attr=dict(POSITION=accessor(P[sel]@cb.T,'VEC3',bounds=True),NORMAL=accessor(N[sel]@cb.T,'VEC3'),
              TEXCOORD_0=accessor(rows[:,1:],'VEC2'),JOINTS_0=accessor(hits[sel],'VEC4',5121),
              WEIGHTS_0=accessor(weights[sel],'VEC4'))
    g['meshes'].append(dict(name='body',primitives=[dict(attributes=attr,indices=accessor(ind.ravel(),'SCALAR',5123),material=0,mode=4)]))
    g['images'].append(dict(bufferView=block(texture),mimeType='image/jpeg',name='Ash and paper'))
    idx={n:i+2 for i,n in enumerate(names)}
    inv=[]
    for n,(p,a,b) in bones.items():
        ref=R[p].T if p else gltf
        loc=ref@(a-(bones[p][1] if p else O))
        node=dict(name=n,translation=loc.tolist(),rotation=quat(ref@R[n]).tolist())
        if p:g['nodes'][idx[p]].setdefault('children',[]).append(idx[n])
        g['nodes'].append(node)
        mat=np.eye(4);mat[:3,:3]=R[n].T@gltf.T;mat[:3,3]=-R[n].T@a
        inv.append(mat.T)
    g['skins'].append(dict(name='sw-leaner',joints=list(idx.values()),inverseBindMatrices=accessor(inv,'MAT4'),skeleton=idx['root']))
    for name in ('idle','walk'):
        times,poses=frames(name)
        a=dict(name=name,channels=[],samplers=[])
        g['animations'].append(a)
        tid=accessor(times/30,'SCALAR',bounds=True)
        def write(path,values):
            a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=idx[n],path=path)))
            a['samplers'].append(dict(input=tid,interpolation='LINEAR',output=accessor(values,'VEC4' if path=='rotation' else 'VEC3')))
        for n in names:
            write('rotation',keys(n,poses))
            if n=='hips':write('translation',shift(poses))
    data.extend(b'\0'*(-len(data)%4))
    g['buffers']=[dict(byteLength=len(data))]
    j=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    j+=b' '*(-len(j)%4)
    dst.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(j),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
    print(dst,len(sel),'seam vertices',len(F),'triangles',len(names),'joints')
    np.savez('tmp/hard.npz',**{k:pose(P,f)[sel] for k,f in tests().items()})

def blender_skin(ob,m,ix):
    import bpy
    from mathutils import Vector,Quaternion
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-leaner',bpy.data.armatures.new('sw-leaner'))
    bpy.context.collection.objects.link(arm);arm.select_set(True)
    bpy.context.view_layer.objects.active=arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        j=arm.data.edit_bones.new(n)
        j.head=flip@a;j.tail=flip@b;j.align_roll(Vector(flip@R[n][:,2]))
        if p:j.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent=arm
    ob.modifiers.new('sw-leaner','ARMATURE').object=arm
    W,_=skinning(m,ix)
    for u,n in enumerate(names):
        g=ob.vertex_groups.new(name=n)
        for i in np.where(W[:,u]>0)[0]:g.add([int(i)],float(W[i,u]),'REPLACE')
    for p in ob.data.polygons:p.use_smooth=True
    sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=90
    arm.animation_data_create()
    for name in ('walk','idle'):
        times,poses=frames(name)
        act=bpy.data.actions.new(name);act.use_fake_user=True;arm.animation_data.action=act
        for n in names:
            b=arm.pose.bones[n];b.rotation_mode='QUATERNION'
            p=bones[n][0]
            basis=Quaternion(np.roll(quat((R[p].T if p else gltf)@R[n]),1)).inverted()
            for t,q in zip(times,keys(n,poses)):
                b.rotation_quaternion=basis@Quaternion(np.roll(q,1))
                b.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
            if n=='hips':
                for t,x in zip(times,shift(poses)):
                    b.location=R[n].T@(R[p]@x-bones[n][1])
                    b.keyframe_insert('location',frame=float(t),group=n)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
    sc.frame_set(0)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(Path('tmp/leaner.blend').resolve()))
