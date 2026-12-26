from measure import *
def d2(P,tri):
    a,b,c=tri.transpose((1,0,2));u=b-a;v=c-a
    def dot(a,b):return (a*b).sum(-1)
    n=np.cross(u,v);l2=np.maximum(1e-16,dot(n,n))
    delta=P[:,None]-a
    du=dot(delta,np.cross(v,n))/l2
    dv=dot(delta,np.cross(n,u))/l2
    ds=np.where((du>=0)&(dv>=0)&(du+dv<=1),dot(delta,n)**2/l2,np.inf)
    for A,B in [(a,b),(b,c),(c,a)]:
        e=B-A;d=P[:,None]-A
        proj=np.clip(dot(d,e)/dot(e,e),0,1)
        dist=d-proj[:,:,None]*e
        ds=np.minimum(ds,dot(dist,dist))
    return np.sqrt(ds.min())
def distance(tri,other):
    return min(d2(tri.reshape(-1,3),other),d2(other.reshape(-1,3),tri))
def touch(g,name):
    data=decode(g,name)
    t,p,R,out=data
    ids=g.names
    def patch(m,bones,i,lower=0,upper=1.3):
        rest,F,uv,j,w,_=g.chars[m]
        mask=(np.isin(j,[ids[m+'-'+b] for b in bones])&(w>.24)).any(axis=1)
        cloud=out[m][i]
        mask&=(cloud[:,1]>=lower)&(cloud[:,1]<=upper)
        return cloud[F[mask[F].all(1)]]
    if name=='kneel':
        ds=[]
        for i in np.where((t>=30)&(t<=57))[0]:
            a=patch('a',['armL','chest','neck'],i,-1.4)
            b=patch('b',['handR','fingersR'],i,-1.4)
            ds.append((round(d2(b.reshape(-1,3),a)*1000,2),t[i]))
        print('shoulder gap',max(ds),'mm',ds[::5])
    else:
        l,r='LR' if name=='die' else 'RL'
        gaps=[]
        for bones,v in [(['hand','fingers'],-.7),(['arm'],.47),(['fore'],0)]:
            a=patch('a',[b+l for b in bones],-1,v)
            b=patch('b',[h+r for h in bones],-1,v)
            gaps.append(distance(a,b)*1000)
        return gaps
if __name__=='__main__':
 g=File('out/sw-moves-turntaker.glb')
 for n in ('die','die2','kneel'):print(n,touch(g,n))
