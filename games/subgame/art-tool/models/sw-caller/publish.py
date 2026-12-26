"""Bake the control rig to an indexed glTF asset with a single skin and atlas."""
import json,struct,numpy as np
import controls as C
from pathlib import Path
B=C.bones
Q=np.array([[1.,0,0],[0,0,1],[0,-1,0]])
def quat(r):
    # Largest component first, also stable for an exact half turn
    x,y,z=r.diagonal();t=x+y+z
    k=np.argmax([x,y,z,t])
    if k==3:
        q=[r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1],1+t]
    else:
        q=[0.]*4;j=(k+1)%3;l=(k+2)%3
        q[k]=1+2*r[k,k]-t
        q[j]=r[k,j]+r[j,k];q[l]=r[k,l]+r[l,k];q[3]=r[l,j]-r[j,l]
    return C.unit(np.array(q))
def local(name,pose=None):
    parent,p,t,r=B[name]
    if parent:_,a,_,d=B[parent]
    else:a=C.origin;d=Q.T
    sa=s=1.
    if pose:
        p,fr,s=pose.parts[name];r=fr@r
        if parent:
            a,fr,sa=pose.parts[parent];d=fr@d
    return (d.T@(p-a)*(.001/sa),quat(d.T@r),np.full(3,s/sa))
def bake():
    times=np.arange(121,dtype=float)
    poses=[C.idle(t) for t in times]
    clips={}
    for name in B:
        tracks=[]
        for i,values in enumerate(zip(*(local(name,f) for f in poses))):
            v=np.array(values)
            if i==1:
                for j in range(1,len(v)):
                    if np.dot(v[j-1],v[j])<0:v[j]*=-1
                mid=v[0];d=(v[1]-v[-2])*.5;d-=mid*np.dot(d,mid)
                v[1]=C.unit(mid+d);v[-2]=C.unit(mid-d)
            else:
                d=(v[1]-v[-2])*.5
                v[1]=v[0]+d;v[-2]=v[0]-d
            assert np.allclose(v[-1],v[0])
            v[-1]=v[0]
            tracks.append(v)
        clips[name]=tracks
    return times,clips
def output(models,data):
    g=dict(asset=dict(version='2.0',generator='Caller | Blender 5.1 / ink'),scene=0,
        scenes=[dict(name='Caller',nodes=[0])],nodes=[dict(name='sw-caller',children=[1,len(B)+1,len(B)+2])],
        accessors=[],bufferViews=[],meshes=[],textures=[dict(source=0,sampler=0)],
        samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
        materials=[dict(name='India ink',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.,roughnessFactor=1.))])
    buf=bytearray()
    def view(b,target=None):
        buf.extend(b'\0'*(-len(buf)%4))
        o=dict(buffer=0,byteOffset=len(buf),byteLength=len(b))
        if target:o['target']=target
        buf.extend(b);g['bufferViews'].append(o)
        return len(g['bufferViews'])-1
    def acc(a,kind,dtype='<f4',bounds=False,target=None):
        v=np.ascontiguousarray(a,dtype=dtype)
        o=dict(bufferView=view(v.tobytes(),target),componentType={'<f4':5126,'<u2':5123,'u1':5121}[dtype],count=len(v),type=kind)
        if bounds:o.update(min=np.atleast_1d(v.min(0)).tolist(),max=np.atleast_1d(v.max(0)).tolist())
        g['accessors'].append(o)
        return len(g['accessors'])-1
    g['images']=[dict(name='Sumi',mimeType='image/jpeg',bufferView=view(Path('tmp/ink.jpg').read_bytes()))]
    ids={n:i+1 for i,n in enumerate(B)}
    binds=[]
    for name,(parent,p,t,r) in B.items():
        translation,rotation,scale=local(name)
        node=dict(name=name,translation=translation.tolist(),rotation=rotation.tolist())
        children=[ids[n] for n in B if B[n][0]==name]
        if children:node.update(children=children)
        g['nodes'].append(node)
        inverse=np.eye(4)
        inverse[:3,:3]=r.T@Q.T
        inverse[:3,3]=-r.T@p*.001
        binds.append(inverse.T)
    g['skins']=[dict(name='sw-caller',skeleton=1,joints=list(ids.values()),inverseBindMatrices=acc(binds,'MAT4'))]
    for num,(m,(P,N,F,UV,tags),name) in enumerate(zip(models,data,['body','stool'])):
        # Only split exported vertices when the UV chart or the normal changes.
        indices=[];seen={};verts=[];coords=[];ns=[]
        for tri,uv in zip(F,UV):
            normal=C.unit(np.cross(P[tri[1]]-P[tri[0]],P[tri[2]]-P[tri[0]]))
            for i,a in zip(tri,uv):
                n=normal if name=='stool' else N[i]
                key=(i,*np.round(a,4),*np.round(n,6))
                if key not in seen:
                    seen[key]=len(verts);verts.append(i);coords.append(a);ns.append(n)
                indices.append(seen[key])
        J=np.zeros((len(verts),4),int);W=np.zeros_like(J,dtype=float)
        for k,i in enumerate(verts):
            for j,(bone,value) in enumerate(sorted(m.w[i].items(),key=lambda q:-q[1])):
                J[k,j]=ids[bone]-1;W[k,j]=value
        assert np.allclose(W.sum(1),1)
        attr=dict(POSITION=acc(P[verts]@Q.T*.001,'VEC3',bounds=True,target=34962),
                  NORMAL=acc(np.array(ns)@Q.T,'VEC3',target=34962),
                  TEXCOORD_0=acc(np.array(coords)/512,'VEC2',target=34962),
                  JOINTS_0=acc(J,'VEC4','u1',target=34962),WEIGHTS_0=acc(W,'VEC4',target=34962))
        g['meshes'].append(dict(name=name,primitives=[dict(attributes=attr,material=0,indices=acc(indices,'SCALAR','<u2',target=34963))]))
        g['nodes'].append(dict(name=name,skin=0,mesh=num))
    times,clip=bake()
    anim=dict(name='idle',channels=[],samplers=[]);g['animations']=[anim]
    ts=acc(times/30,'SCALAR',bounds=True)
    for name,values in clip.items():
        for track,kind,path in zip(values,['VEC3','VEC4','VEC3'],['translation','rotation','scale']):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(path=path,node=ids[name])))
            anim['samplers'].append(dict(input=ts,output=acc(track,kind),interpolation='LINEAR'))
    buf+=b'\0'*(-len(buf)%4)
    g['buffers']=[dict(byteLength=len(buf))]
    desc=json.dumps(g,separators=(',',':'),allow_nan=False).encode('utf-8')
    desc+=b' '*(-len(desc)%4)
    with open('out/sw-caller.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(buf)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(buf),b'BIN\x00')+buf)
    print('GLB',len(B),'joints',len(times),'samples',len(buf)+len(desc)+28,'bytes')
