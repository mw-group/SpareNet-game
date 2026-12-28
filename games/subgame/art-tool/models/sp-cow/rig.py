import json,struct, numpy as np
def read(file):
    with open(file,'rb') as f:
        f.seek(12)
        j=json.loads(f.read(struct.unpack('<II',f.read(8))[0]))
        buf=f.read(struct.unpack('<II',f.read(8))[0])
    return j,buf
j,buf=read('refs/sp-moves.glb')
def acc(i,g=j,b=buf):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
    return np.frombuffer(b,{5126:'f',5123:'H',5121:'B',5125:'I'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'MAT4':16,'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]).reshape(a['count'],-1)
ns=j['nodes']
ids={n['name']:i for i,n in enumerate(ns)}
bones=j['skins'][0]['joints']
names=[ns[i]['name'] for i in bones]
par={c:i for i,n in enumerate(ns) for c in n.get('children',[])}
def local(shift,q,s):
    x,y,z,w=q
    M=np.eye(4);M[:3,3]=shift;M[:3,:3]=np.array([[1-2*y*y-2*z*z,2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*x*x-2*z*z,2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*x*x-2*y*y]])*s
    return M
C=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]])
def frames(a):
    return max(j['accessors'][s['input']]['count'] for s in a['samplers'])
acts={a['name']:a for a in j['animations']}
def pose(name=None,fr=0):
    d={}
    if name:
        a=acts[name]
        for c in a['channels']:
            t=c['target'];arr=acc(a['samplers'][c['sampler']]['output'])
            d[t['node'],t['path']]=arr[min(len(arr)-1,fr)].astype(float)
    out={41:C}
    for i in bones:
        n=ns[i]
        out[i]=out[par[i]]@local(*[d.get((i,k),n.get(k,v)) for k,v in [('translation',[0]*3),('rotation',[0,0,0,1]),('scale',[1]*3)]])
    return np.array([out[i] for i in bones])
rest=pose()
inv=np.linalg.inv(rest)
