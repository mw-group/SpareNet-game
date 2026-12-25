import numpy as np,sys
sys.path.insert(0,'refs')
from preserve import *
ref,buf=read('refs/m2-goat.glb')
ns=ref['skins'][0]['joints']
names=[ref['nodes'][i]['name'] for i in ns]
def getposes():
    binds=stream(ref,buf,6).reshape(-1,4,4).transpose(0,2,1)
    space=np.array([[1000.,0,0,0],[0,0,-1000,0],[0,1000,0,0],[0,0,0,1]])
    par={j:i for i,n in enumerate(ref['nodes']) for j in n.get('children',[])}
    poses={}
    for act in ref['animations']:
        samp=act['samplers'];n=max(ref['accessors'][s['input']]['count'] for s in samp)
        curves={}
        for c in act['channels']:
            t=c['target'];v=stream(ref,buf,samp[c['sampler']]['output'])
            if len(v)!=n:v=np.linspace(v[0],v[-1],n)
            curves[t['node'],t['path']]=v
        mats={16:np.eye(4)}; out=[]
        for i,b in enumerate(ns):
            x,y,z,w=curves[b,'rotation'].T
            m=np.tile(np.eye(4),(n,1,1))
            m[:,:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                       [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                       [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]).transpose(2,0,1)*curves[b,'scale'][:,None,:]
            m[:,:3,3]=curves[b,'translation']
            mats[b]=mats[par[b]]@m
            out.append((space@mats[b]@binds[i]@np.linalg.inv(space))[:,:3])
        poses[act['name']]=np.stack(out,axis=1)
    return poses
if __name__=='__main__':
 import sculpt as S
 M=getposes()['graze'][4]
 print(names)
 for group in [S.B,S.N,S.H]:
    for r in group:
        i=r[0];p=S.P(i)
        print(i,p.round().astype(int),[(mat@np.r_[p,1]).round().astype(int)[1:].tolist() for mat in M[1:4]],(sum(w*M[names.index(b)] for b,w in S.weights[i].items())@np.r_[p,1]).round().astype(int)[1:])
 for m in M[1:4]:print(m.round(2))
