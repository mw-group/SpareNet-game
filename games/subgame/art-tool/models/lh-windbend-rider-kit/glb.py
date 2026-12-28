import struct,json,numpy as np
class GLB:
 def __init__(self,f):
    b=open(f,'rb').read()
    n=struct.unpack_from('<I',b,12)[0]
    self.j=json.loads(b[20:20+n])
    self.d=b[n+28:]
 def arr(self,i):
    a=self.j['accessors'][i]
    v=self.j['bufferViews'][a['bufferView']]
    t={5126:'f',5121:'B',5123:'H',5125:'I'}[a['componentType']]
    n={'VEC4':4,'VEC3':3,'VEC2':2,'SCALAR':1,'MAT4':16}[a['type']]
    ar=np.frombuffer(self.d,dtype=t,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*n).reshape(-1,n)
    return ar.astype(float)/np.iinfo(t).max if a.get('normalized') else ar
 def duration(self,a):
    return max(self.arr(s['input']).max() for s in a['samplers'])
def details(g):
 j=g.j
 for a in j['animations']:
    print(a['name'],g.duration(a),', '.join('%s.%s:%d'%(j['nodes'][c['target']['node']]['name'],c['target']['path'][0],len(g.arr(a['samplers'][c['sampler']]['input']))) for c in a['channels']))
 for m in j['meshes']:
    p=m['primitives'][0]; attr=p['attributes']
    vs=g.arr(attr['POSITION'])[:,[0,2,1]]*[1,-1,1]
    col=(g.arr(attr['COLOR_0'])[:,:3]**(1/2.2)*255).astype(int)
    joints=g.arr(attr['JOINTS_0'])
    idx=g.arr(p['indices']).reshape(-1,3)
    par=list(range(len(vs)))
    def root(i):
        while par[i]!=i:i=par[i]
        return i
    ids={}
    for i,v in enumerate(vs):
        k=tuple(v)
        par[i]=ids.setdefault(k,i)
    for a,b,c in idx:
        par[root(b)]=root(a);par[root(c)]=root(a)
    r=np.array([root(i) for i in range(len(vs))])
    for i in sorted(set(r)):
        vv=vs[r==i]
        print(j['nodes'][j['skins'][0]['joints'][joints[i,0]]]['name'],len(vv),'#%02x%02x%02x'%tuple(col[i]), *[np.round(f,3) for f in (vv.min(0),vv.max(0))])
if __name__=='__main__':details(GLB('refs/rider-kit.glb'))
