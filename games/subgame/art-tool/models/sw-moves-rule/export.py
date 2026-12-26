"""Use the supplied Blender publisher's bind convention and GLB packer.
The approved bind, normals, UV seams and JPEG payloads stay bit-identical."""
from motions import *
from copy import deepcopy
try:
    import bpy
    from mathutils import Matrix
except ImportError:
    bpy=None
def quat(R):
    if bpy:
        q=Matrix(R.tolist()).to_quaternion()
        return [q.x,q.y,q.z,q.w]
    a=np.argmax([*R.diagonal(),R.trace()])
    if a==3:
        u=(1+R.trace())**.5
        return np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1],u*u])/(2*u)
    b,c=(a+1)%3,(a+2)%3
    q=np.zeros(4);q[a]=.5*(1+R[a,a]-R[b,b]-R[c,c])**.5
    q[b]=(R[a,b]+R[b,a])/(4*q[a])
    q[c]=(R[a,c]+R[c,a])/(4*q[a])
    q[3]=(R[c,b]-R[b,c])/(4*q[a])
    return q
def packer():
    # Standalone function from the reference publisher. Its top-level imports
    # reference the original build's private sample.py and inspectglb.py.
    import ast
    code=ast.parse(open('refs/publish.py').read())
    code.body=[k for k in code.body if isinstance(k,ast.FunctionDef) and k.name=='pack']
    ns=dict(json=json,struct=struct)
    exec(compile(code,'refs/publish.py','exec'),ns)
    return ns['pack']
def build(output):
    ready=readysrc()
    w=Reader('refs/sw-rule.glb')
    g=deepcopy(ready.g)
    g['asset']['generator']='Blender 5.1 / Rule / 30 fps'
    g['nodes'][29]['name']='sw-rule'
    g['meshes'][1]['name']='sw-rule'
    g['animations']=[]
    g['accessors']=g['accessors'][:7]
    g['bufferViews']=[]
    buf=bytearray()
    def block(data):
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)))
        buf.extend(data)
        return len(g['bufferViews'])-1
    for i in range(8):
        v=deepcopy(ready.g['bufferViews'][i])
        v['byteOffset']=len(buf)+(-len(buf)%4)
        g['bufferViews'][block(ready.block(i))]=v
    g['materials'][1]=deepcopy(w.g['materials'][0])
    g['materials'][1]['pbrMetallicRoughness']['baseColorTexture']['index']=1
    g['images'][1]=dict(name='Washi_Rule',mimeType='image/jpeg',bufferView=block(w.block(4)))
    def acc(A,kind,ctype=5126,bounds=False):
        a=np.asarray(A,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[ctype])
        x=dict(bufferView=block(a.tobytes()),componentType=ctype,type=kind,count=len(a))
        if bounds or kind=='SCALAR': x.update(min=a.min(0).reshape(-1).tolist(),max=a.max(0).reshape(-1).tolist())
        g['accessors'].append(x)
        return len(g['accessors'])-1
    grip=ready.ids['gripR']
    m=np.linalg.inv(ready.bind[grip])
    ps=w.arr(0)@m[:3,:3].T+m[:3,3];ns=w.arr(1)@m[:3,:3].T
    js=np.zeros((len(ps),4));js[:,0]=ready.joints.index(grip)
    ws=np.zeros_like(js);ws[:,0]=1
    assert [acc(ps,'VEC3',bounds=True),acc(ns,'VEC3'),acc(w.arr(2),'VEC2'),acc(js,'VEC4',5121),acc(ws,'VEC4'),acc(w.arr(3),'SCALAR',5123)]==list(range(7,13))
    # For each deformation R in rig space, reconstruct local TRS against
    # the exported joint frames. Includes the glTF Y-up conversion.
    D={n:C@np.linalg.inv(ready.bind[ready.ids[n]])[:3,:3] for n in bones}
    exact=ready.clips['pole-ready'][1]
    for n in info:
        a=dict(name='rule-'+n,channels=[],samplers=[])
        g['animations'].append(a)
        ts=times(n);source=acc(ts,'SCALAR')
        def channel(j,path,values):
            a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=j,path=path)))
            a['samplers'].append(dict(input=source,output=acc(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        poses=[costume(n,t) for t in ts]
        for k,(parent,_,_) in bones.items():
            j=ready.ids[k]
            for path in (['rotation','translation'] if k in ('hips','root','skirtF') else ['rotation']):
                values=[]
                for t,f in zip(ts,poses):
                    if k=='root' or t==ts[-1] or (t==0 and n in ('light1','heavy')):
                        val=exact[j,path][0]
                    elif path=='translation':val=exact[j,path][0] if k=='skirtF' else D[parent].T@f.pos(k)
                    elif k.startswith(('grip','toe','fingers','back','belt')) and k!='gripR':val=exact[j,path][0]
                    else:val=np.asarray(quat(D[parent].T@f.rot(parent).T@f.rot(k)@D[k]))
                    if path=='rotation' and values and val@values[-1]<0:val=-val
                    values.append(val)
                channel(j,path,values)
        print(n,len(ts),'stations')
    packer()(g,buf,output)
if __name__=='__main__':build('tmp/test.glb')
