from bake import *
from paint import layout
m=ms[0];tri=m.tri;mid=m.V[tri].mean(1)
uv=m.uv[tri].mean(1)*1024
uv[:,1]=1024-uv[:,1]
tags=np.full(len(uv),'',dtype='<U9')
for tag,(x,y,w,h,*_) in layout.items():
    inside=(uv[:,0]>=x)&(uv[:,0]<=x+w)&(uv[:,1]>=y)&(uv[:,1]<=y+h)
    tags[inside]=tag
limbs=np.array([t.startswith(('arm','leg','fist','sole')) for t in tags])
trunk=np.isin(tags,['coat','face','lensL','lensR','crown'])
outer=limbs&(((abs(mid[:,0])>.278)&(mid[:,2]> .8)) | (mid[:,2]<.69))
def crossing(Q,R):
    a,b,c=R.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    z=((Q-a[:,None])*n[:,None]).sum(2)
    y=np.roll(z,1,axis=1);i,j=np.where(z*y<0)
    W=Q[i,j];H=Q[i,j-1]
    h=W+(H-W)*(z[i,j]/(z[i,j]-y[i,j]))[:,None]
    u,v,w=R[i].transpose(1,0,2);t=n[i]
    sign=lambda p,q: ((np.cross(p-h,q-h)*t).sum(1)>=0)
    ids=i[sign(u,v)&sign(v,w)&sign(w,u)]
    return ids
def intersect(A,B):
    l=A.min(1);r=A.max(1);p=B.min(1);q=B.max(1)
    flag=np.all((l<q.max(0))&(r>p.min(0)),axis=1)
    other=np.all((p<r.max(0))&(q>l.min(0)),axis=1)
    x=np.where(flag)[0];y=np.where(other)[0]
    if not len(x)*len(y):return np.array([],int),np.array([],int)
    ok=np.ones((len(x),len(y)),bool)
    for j in range(3):ok&=(l[x,j,None]<q[y,j])&(r[x,j,None]>p[y,j])
    i,k=np.where(ok);i=x[i];k=y[k]
    ids=np.unique(np.r_[crossing(A[i],B[k]),crossing(B[k],A[i])])
    return i[ids],k[ids]
ranges={'rise':(3,12),'drop':(78,87),'peck':(32,46),'die2':(8,16),'chisel':(68,74)}
def report():
    for n,(lo,hi) in ranges.items():
        c=clips[n]
        for t in np.arange(lo,hi,.5):
            f=c.pose(t);P=m.pose(f)
            i,j=intersect(P[tri[outer]],P[tri[trunk]])
            if len(i):print(n,t,len(i),set(tags[outer][i].tolist()),'limb',mid[outer][i].mean(0).round(2),'coat',mid[trunk][j].mean(0).round(2),'knee',f.pos['shinR'].round(2),f.pos['shinL'].round(2))
if __name__=='__main__':report()
