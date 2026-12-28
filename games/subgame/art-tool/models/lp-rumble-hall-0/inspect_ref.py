import numpy as np, json,struct,collections,sys
def read(path):
 a=open(path,'rb').read()
 off=20+struct.unpack_from('<I',a,12)[0]
 d=json.loads(a[20:off])
 def data(idx):
    ac=d['accessors'][idx];v=d['bufferViews'][ac['bufferView']]
    n={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[ac['type']]
    return np.frombuffer(a,{5126:'<f',5123:'<H',5125:'<I'}[ac['componentType']],count=n*ac['count'],offset=off+8+v.get('byteOffset',0)+ac.get('byteOffset',0)).reshape(-1,n)
 return d,data
def components(v,t):
 a=list(range(len(v)))
 def root(i):
    while i!=a[i]:
        a[i]=a[a[i]]
        i=a[i]
    return i
 for i,j,k in t:
    a[root(i)]=a[root(j)]=root(k)
 dd={}
 for i,l in enumerate(v):
    b=tuple(l)
    if b in dd:a[root(i)]=root(dd[b])
    else:dd[b]=i
 comp=collections.defaultdict(list)
 for i,tr in enumerate(t):comp[root(tr[0])].append(i)
 return list(comp.values())
def fmt(arr):return ' '.join('%6.3f'%x for x in arr)
if __name__=='__main__':
 d,data=read('refs/hall0.glb')
 for m in d['meshes']:
    p=m['primitives'][0];v=data(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
    col=data(p['attributes']['COLOR_0'])
    col=np.clip(np.where(col<=0.0031308,12.92*col,1.055*col**(1/2.4)-.055)*255,0,255).round().astype(int)
    t=data(p['indices']).reshape(-1,3)
    cm=components(v,t)
    print(m['name'],len(cm))
    for i,c in enumerate(cm):
        ids=t[c].flatten(); pts=v[ids]
        rgb=col[ids].mean(axis=0).round().astype(int)
        print('%4d%5d'%(i,len(c)),fmt(pts.min(0)),'  ',fmt(pts.max(0)),(' #%02x%02x%02x'%tuple(rgb)))
