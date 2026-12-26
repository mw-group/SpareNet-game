from roll import *
P,W,F,U=A.meshes[0]
tags=np.array(list(bones))[W[F].mean(1).argmax(1)]
def through(T,a,b):
    m=T[:,0];e=T[:,1]-m;r=T[:,2]-m
    def dot(a,b):return np.einsum('ij,ij->i',a,b)
    h=np.cross(b-a,r);q=a-m;w=np.cross(q,e)
    d=dot(e,h);x=dot(q,h);y=w@(b-a);z=dot(r,w)
    d=np.where(abs(d)<1e-12,1.e-12,d)
    x/=d;y/=d;z/=d
    return (x>=0)&(y>=0)&(x+y<=1)&(z>0)&(z<1),z
def report(n,src=None,dt=.25):
    hits={};minh={k:[] for k in cloth}
    for t in np.arange(0,18.62,dt):
        f=pose(n,t) if not src else src.pose(n+'-roll',t)
        Q=A.points(f);T=Q[F]
        for k in cloth:
            a=f.pos(k);b=a+f.rot(k)@(bones[k][2]-bones[k][1])
            minh[k].append((min(a[2],b[2]),t))
            mask,z=through(T,a,b)
            for tag,w in zip(tags[mask],z[mask]):hits.setdefault((k,str(tag)),[]).append((round(float(t),2),float(w)))
    print(n,[(k,round(float(min(val)[0]),3),float(min(val)[1])) for k,val in minh.items()])
    for k,val in hits.items():
        print(k,[(float(x[0]),float(x[-1])) for x in np.split([v[0] for v in val],np.where(np.diff([v[0] for v in val])>dt*1.1)[0]+1)],'max depth',round(max(w for _,w in val),3))
if __name__=='__main__':
 for n in names:report(n)
