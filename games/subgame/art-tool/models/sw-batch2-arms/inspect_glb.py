import struct, json, numpy as np
from pathlib import Path
class GLB:
 def __init__(self,f):
    b=Path(f).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    self.j=json.loads(b[20:20+n])
    self.b=b[28+n:]
 def buf(self,i):
    a=self.j["bufferViews"][i]; off=a.get("byteOffset",0);return self.b[off:off+a['byteLength']]
 def a(self,i):
    a=self.j["accessors"][i]; k={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1,'MAT4':16}[a["type"]]
    t=np.dtype({5126:"f4",5125:"u4",5123:"u2",5121:"u1"}[a["componentType"]])
    v=self.j['bufferViews'][a['bufferView']]
    return np.ndarray((a['count'],k),t,self.buf(a['bufferView']),offset=a.get('byteOffset',0),strides=(v.get('byteStride',t.itemsize*k),t.itemsize))
if __name__=='__main__':
 import sys
 for file in sys.argv[1:]:
    g=GLB(file);j=g.j
    print(file,[m['name'] for m in j['materials']],[(n.get('name'),len(n['channels'])) for n in j.get('animations',[])])
    for i,n in enumerate(j['nodes']):print(i,n)
    for m in j["meshes"]:
     for p in m['primitives']:
        a=g.a(p['attributes']['POSITION'])
        print(m.get('name'),len(a),len(g.a(p['indices']))//3,a.min(0),a.max(0),p['attributes'])

def hero_pose(hero,clip=None,t=0):
    j=hero.j
    nodes=[dict(n) for n in j['nodes']]
    if clip:
        anim=next(a for a in j['animations'] if a['name']==clip)
        for ch in anim['channels']:
            s=anim['samplers'][ch['sampler']]
            time=hero.a(s['input']).ravel()
            k=np.argmin(abs(time-t))
            nodes[ch['target']['node']][ch['target']['path']]=hero.a(s['output'])[k]
    world={}
    def evaluate(i,parent):
        n=nodes[i]
        x,y,z,w=n.get('rotation',[0,0,0,1])
        m=np.eye(4)
        m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*n.get('scale',[1,1,1])
        m[:3,3]=n.get('translation',[0,0,0])
        world[i]=parent@m
        for child in n.get('children',[]): evaluate(child,world[i])
    for i in j['scenes'][0]['nodes']: evaluate(i,np.eye(4))
    sk=j['skins'][0]
    bind=hero.a(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    transforms=np.array([world[i] for i in sk['joints']])@bind
    def pose(p):
        a={k:hero.a(v) for k,v in p['attributes'].items()}
        mat=(transforms[a['JOINTS_0']]*a['WEIGHTS_0'][:,:,None,None]).sum(1)
        return (mat[:,:3,:3]@a['POSITION'][:,:,None])[...,0]+mat[:,:3,3]
    return {n['name']:world[i] for i,n in enumerate(nodes)},pose
