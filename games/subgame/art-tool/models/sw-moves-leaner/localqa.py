"""Narrow phase tri tests for edits between Blender sessions."""
from stage import *
from collections import Counter
idx=J[:,0]
# Triangle groups for collisions away from shared shoulder/hip seams.
parts=np.array([('torso' if n in ('hips','spine','shirt','chest','neck','head') else n) for n in names])
ftags=parts[np.sort(idx[F],axis=1)[:,1]]
groups={'body':np.where(ftags=='torso')[0]}
for k in sides:
    groups['arm'+k]=np.where(np.isin(ftags,[n+k for n in ['arm','fore','hand','fingers']]))[0]
    groups['leg'+k]=np.where(np.isin(ftags,[n+k for n in ['leg','shin','foot','toe']]))[0]
weld=np.unique(P,axis=0,return_inverse=True)[1].ravel()
groupid=[(a,b) for a,b in [('armR','body'),('armL','body'),('armL','legL'),('armR','legR'),('armR','legL'),('armL','legR'),('armL','armR'),('legL','legR'),('legR','body'),('legL','body')]]
def hits(q,only=None,show=False):
    pq=q[F];low=pq.min(1);high=pq.max(1);orig=P[F].mean(1)
    ret=Counter()
    for a,b in groupid:
        if only and a not in only:continue
        ii,jj=groups[a],groups[b]
        def trim(a,b):return a[((low[a]<=high[b].max(0))&(high[a]>=low[b].min(0))).all(1)]
        i=trim(ii,jj)
        if not len(i):continue
        j=trim(jj,i)
        if not len(j):continue
        x,y=np.nonzero((low[i,2,None]<=high[j,2])&(high[i,2,None]>=low[j,2])&(low[i,0,None]<=high[j,0])&(high[i,0,None]>=low[j,0])&(low[i,1,None]<=high[j,1])&(high[i,1,None]>=low[j,1]))
        h=i[x];k=j[y]
        ok=(np.linalg.norm(orig[h]-orig[k],axis=1)>.115)&(~(weld[F[h,:,None]]==weld[F[k,None,:]]).any(axis=(1,2)))
        h,k=h[ok],k[ok]
        if not len(h):continue
        def cross(A,B):
            A1,A2,A3=A.transpose(1,0,2)
            n=np.cross(A2-A1,A3-A1)
            ds=((B-A1[:,None,:])*n[:,None,:]).sum(2)
            f=np.roll(ds,1,axis=1)
            u=(ds*f<0)
            ii,jj=np.nonzero(u)
            if not len(ii):return ii
            r=(ds[ii,jj]/(ds[ii,jj]-f[ii,jj]))[:,None]
            Q=B[ii,jj]*(1-r)+B[ii,jj-1]*r
            edge=np.roll(A[ii],-1,axis=1)-A[ii]
            ok=((np.cross(edge,Q[:,None,:]-A[ii])*n[ii,None,:]).sum(2)>=0).all(1)
            return ii[ok]
        ids=np.unique(np.r_[cross(pq[h],pq[k]),cross(pq[k],pq[h])])
        if show and len(ids):
            print(a,b,len(ids),orig[h[ids]].mean(0).round(2),orig[k[ids]].mean(0).round(2),pq[h[ids]].mean((0,1)).round(2))
        ret.update((str(ftags[z]),str(ftags[u])) for z,u in zip(h[ids],k[ids]))
    return ret
if __name__=='__main__':
 for name in (sys.argv[1:2] or lengths):
    ret={}
    if len(sys.argv)>2:tms=[float(t) for t in sys.argv[2:]]
    else:tms=range(int(lengths[name]+1))
    for t in tms:
        f=get_pose(name,t)
        if len(sys.argv)>2: print(name,t)
        q=skin(f)
        for pair,count in hits(q,show=len(sys.argv)>2).items():
            ret.setdefault('-'.join(pair),[]).append((t,count))
    print(name)
    for k,x in ret.items():
        ranges=[]
        for t,c in x:
            if not ranges or t-ranges[-1][-1]>1:ranges.append([t])
            else:ranges[-1].append(t)
        print(k,max(z for _,z in x),','.join(str(int(r[0]))+('-'+str(int(r[-1])) if r[-1]>r[0] else '') for r in ranges))
