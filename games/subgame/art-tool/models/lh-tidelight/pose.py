import json,struct
import numpy as np
def readfile(f):
    data=open(f,'rb').read()
    l=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+l]),data[28+l:]
def acc(d,b,k):
    a=d['accessors'][k];v=d['bufferViews'][a['bufferView']]
    return np.frombuffer(b,{5126:'<f',5123:'<H',5125:'<I',5121:'B'}[a['componentType']],a['count']*dict(VEC2=2,VEC3=3,VEC4=4,SCALAR=1,MAT4=16)[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
def mat(n):
    x,y,z,w=n.get('rotation',(0,0,0,1))
    m=np.eye(4)
    m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*n.get('scale',1)
    m[:3,3]=n.get('translation',(0,0,0))
    return m
Q=np.array([(1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)])
def pose(d,b,a=None,t=0):
    nodes=[dict(n) for n in d['nodes']]
    if a:
        for ch in a['channels']:
            s=a['samplers'][ch['sampler']];o=ch['target']
            T=acc(d,b,s['input'])[:,0];X=acc(d,b,s['output']);i=min(len(T)-1,max(1,np.searchsorted(T,t)))
            l=len(T)
            if l==1:r=X[0]
            else:
                f=np.clip((t-T[i-1])/(T[i]-T[i-1]),0,1);u,v=X[i-1],X[i]
                if o['path']=='rotation':
                    dot=u@v
                    if dot<0:v=-v;dot=-dot
                    q=np.arccos(min(1,dot))
                    r=(u*np.sin(q*(1-f))+v*np.sin(q*f))/np.sin(q) if dot<.9995 else ((1-f)*u+f*v)
                    r/=np.linalg.norm(r)
                else:r=u*(1-f)+v*f
            nodes[o['node']][o['path']]=r
    world={}
    def rec(i,m):
        n=nodes[i];m=m@mat(n);world[i]=m
        for j in n.get('children',[]):rec(j,m)
    for i in d['scenes'][0]['nodes']:rec(i,Q)
    skin=d['skins'][0]
    return {nodes[i]['name']:world[i]@m.T@Q.T for i,m in zip(skin['joints'],acc(d,b,skin['inverseBindMatrices']).reshape(-1,4,4))}
def check(f):
    d,b=readfile(f)
    for a in d['animations']:
        print(a['name'],acc(d,b,a['samplers'][0]['input'])[:10].T)
        for t in [0]+([.19,.4] if a['name'] in ['run','cheer','stumble'] else []):
            M=pose(d,b,a,t)
            for k,p in zip(['hips','head','pack','tail2','foreL','foreR','shinL','shinR'],[(0,0,.6),(0,0,1.77),(0,.42,1.43),(.55,.85,1),(-.62,-.05,.64),(.62,-.05,.64),(-.17,0,.08),(.17,0,.08)]):
                print(k,' '.join(map(str,np.rint(1000*(M[k]@[*p,1])[:3]).astype(int))),round(np.rad2deg(np.arctan2(M[k][2,1],M[k][2,2]))))
