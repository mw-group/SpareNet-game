from studio import *
from collections import defaultdict
F=data[2]
FS={j:F[tags[F[:,0]]==j] for j in np.unique(tags).tolist()}
LIMBS=['wingL','wingR','footL','footR']
RAILS=['barL','barR','barB','barT','cross','seed','spout']
def check(a,b):
    dot=lambda x,y:np.einsum('ij,ij->i',x,y)
    e=b[:,1]-b[:,0];g=b[:,2]-b[:,0]
    flag=False
    for u in range(3):
        p=a[:,u];d=a[:,u-1]-p
        h=np.cross(d,g);det=dot(e,h)
        inv=np.where(abs(det)>1e-11,1/(det+1e-25),0)
        s=p-b[:,0];x=inv*dot(s,h)
        q=np.cross(s,e);y=inv*dot(d,q);z=inv*dot(g,q)
        flag=flag|((x>=0)&(y>=0)&(x+y<=1)&(z>=0)&(z<=1)&(inv!=0))
    return flag
def collisions(P,allparts=False):
    buckets={}
    for name,indices in FS.items():
        a=P[indices];lo=a.min((0,1));hi=a.max((0,1))
        buckets[name]=(a,lo,hi)
    hits={}
    for j,n in enumerate(LIMBS+(RAILS if allparts else [])):
        for k in (LIMBS+RAILS)[j+1:]:
            a,lo,hi=buckets[n];b,l,h=buckets[k]
            if np.any(lo>=h) or np.any(l>=hi):continue
            if not allparts and (k.startswith('foot') and n.startswith('foot')):continue
            a=a[np.all((a.max(1)>=l)&(a.min(1)<=h),1)]
            if not len(a):continue
            b=b[np.all((b.max(1)>=lo)&(b.min(1)<=hi),1)]
            if not len(b):continue
            i,r=np.where(np.all((a.max(1)[:,None]>=b.min(1))&(a.min(1)[:,None]<=b.max(1)),2))
            if not len(i):continue
            ok=check(a[i],b[r])|check(b[r],a[i])
            if any(ok):hits[n,k]=a[i[ok]]
    return hits
def ranges(ts):
    rr=[]
    for i in sorted(set(ts)):
        if rr and i-rr[-1][1]==1:rr[-1][-1]=i
        else:rr.append([i,i])
    return ','.join(str(a) if a==b else f'{a}-{b}' for a,b in rr)
def analyse(names,allparts=False,fn=sample):
    for n in names:
        reg=defaultdict(list)
        for i in range(int(TIMES[n]*30)+1):
            P=fn(n,i/30)
            for pair in collisions(P,allparts):reg['/'.join(pair)].append(i)
        print(n,'  '.join(a+' '+ranges(b) for a,b in reg.items()))
if __name__=='__main__':analyse(sys.argv[1:] or TIMES)
