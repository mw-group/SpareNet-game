"""Check solid GLB triangles after welding positions split at seams.

Broadphase by spatial subdivision. Report strict edge crossings within
connected components, plus a 5 mm front-facing proximity sample. Masked
cards such as foliage are outside this solid-surface test.
"""
import numpy as np,json,struct,sys
from pathlib import Path
def check(k):
 d=Path('out/'+k+'.glb').read_bytes()
 n=struct.unpack_from('<I',d,12)[0];g=json.loads(d[20:20+n]);data=d[28+n:]
 def arr(k):
    a=g['accessors'][k];b=g['bufferViews'][a['bufferView']]
    return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],dtype=np.uint16 if a['componentType']==5123 else np.float32).reshape(a['count'],-1)
 pts=[]
 for p in g['meshes'][0]['primitives']:
    if g['materials'][p['material']].get('alphaMode')=='MASK':continue
    pts.append(arr(p['attributes']['POSITION'])[arr(p['indices']).reshape(-1,3)])
 t=np.concatenate(pts).astype(float)
 pos,ix=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 ix=ix.reshape(-1,3)
 t=pos[ix];low=t.min(1);high=t.max(1)
 labels=np.arange(len(pos))
 for i in range(120):
    a=labels[ix].min(1);old=labels.copy()
    np.minimum.at(labels,ix,a[:,None]);labels=labels[labels]
    if np.all(old==labels):break
 group=labels[ix].min(1)
 def pairs(ii,dep=0):
    if len(ii)<125 or dep>18:
        a,b=np.triu_indices(len(ii),1);i=ii[a];j=ii[b]
        mask=np.all((low[i]<=high[j]+.006)&(low[j]<=high[i]+.006),axis=1)
        return [i[mask]*len(t)+j[mask]]
    dim=(high[ii].max(0)-low[ii].min(0)).argmax()
    cut=np.median((high[ii,dim]+low[ii,dim])*.5);below=ii[low[ii,dim]<=cut+.003];above=ii[high[ii,dim]>=cut-.003]
    if max(len(above),len(below))==len(ii):return pairs(ii,25)
    return pairs(below,dep+1)+pairs(above,dep+1)
 ids=np.unique(np.concatenate(pairs(np.arange(len(t)))))
 i,j=ids//len(t),ids%len(t)
 sel=~np.any(ix[i][:,:,None]==ix[j][:,None,:],(1,2))
 i=i[sel];j=j[sel]
 a,b,c=t.transpose(1,0,2)
 cr=np.cross(b-a,c-a);size=np.linalg.norm(cr,axis=1)
 N=cr/size[:,None]
 dot=lambda U,V:np.einsum('ij,ij->i',U,V)
 def cast(P,D,J,offset=.00001,extent=.99999):
    n=N[J];a,b,c=t[J].transpose(1,0,2)
    det=dot(n,D);u=dot(a-P,n)/np.where(abs(det)>1e-10,det,1)
    mask=(abs(det)>1e-10)&(u>offset)&(u<extent)
    keep=np.flatnonzero(mask);Q=P[keep]+D[keep]*u[keep,None]
    for l,r in [(a,b),(b,c),(c,a)]:mask[keep]&=dot(n[keep],np.cross(r[keep]-l[keep],Q-l[keep]))>1.e-11
    return mask
 mask=group[i]==group[j];I=i[mask];J=j[mask]
 x=np.zeros(len(I),bool)
 for ii,jj in [(I,J),(J,I)]:
    for k0 in range(3):x|=cast(t[ii,k0],t[ii,(k0+1)%3]-t[ii,k0],jj)
 print(k,'self hit',sum(x),'of',len(i),len(np.unique(group)),'components')
 for u,v in list(zip(I[x],J[x]))[:2]:print(t[u].round(3),t[v].round(3))
 mask=dot(N[i],N[j])>.88
 I=np.concatenate([i[mask],j[mask]]);J=np.concatenate([j[mask],i[mask]])
 c=t[I].mean(1);x=cast(c,N[I],J,extent=.005)
 for v in range(3):x|=cast(.65*t[I,v]+.35*c,N[I],J,extent=.005)
 print('near samples',len(set(I[x])))
 for u,v in list(zip(I[x],J[x]))[:4]:print(t[u].mean(0).round(4),t[v].mean(0).round(4))
if __name__=='__main__':
 for nm in sys.argv[1:] or sorted(p.stem for p in Path('out').glob('*.glb')):check(nm)
