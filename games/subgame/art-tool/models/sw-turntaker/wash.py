"""Short-range ambient shadow from triangle solid angles in two poses."""
from forms import *
def dot(a,b):return np.einsum('...i,...i->...',a,b)
def baked(models,name):
    pose=evaluate(name,0)
    points=[];origins=[];axes=[];surfaces=[];normals=[]
    for m in models:
        p=m.deform(pose)
        a,b,c=p[m.F].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        area=np.maximum(1e-8,np.linalg.norm(n,axis=1))
        n/=area[:,None]
        vn=np.zeros_like(p)
        for f in m.F.T:np.add.at(vn,f,n)
        vn/=np.maximum(1e-8,np.linalg.norm(vn,axis=1))[:,None]
        origins.append((a+b+c)/3)
        axes.append(n)
        points.append(p);surfaces.append(.5*area)
        normals.append(vn)
    patches=np.concatenate(origins);planes=np.concatenate(axes);area=np.concatenate(surfaces)
    for m,p,n in zip(models,points,normals):
        shadow=np.zeros(len(p))
        for start in range(0,len(p),64):
            loc=slice(start,start+64)
            d=patches-p[loc,None]
            d2=dot(d,d)
            i,j=np.where(d2<.095)
            v=d[i,j];r=d2[i,j]+.00013
            pr=np.maximum(0,dot(v,n[start+i]))*np.maximum(0,-dot(v,planes[j]))
            c=(.45*area[j]+r*pi)
            strength=pr/r*area[j]/c*np.exp(-r/.031)
            np.add.at(shadow,start+i,strength)
        light=np.clip(n@unit(V(-.55,-.23,.9)),-.9,.9)
        shade=.978-.36*(1-np.exp(-shadow*1.52))+.086*light
        yield shade
def shadows(models,out):
    mask=np.full_like(out,-1.)
    for m,x,y in zip(models,baked(models,'carries'),baked(models,'carries2')):
        val=(x*.58+y*.42)
        for tri,uv in zip(m.F,m.UV):
            a,b,c=uv-.5
            lo=np.ceil(uv.min(0)-.5).astype(int);hi=np.floor(uv.max(0)-.5).astype(int)
            y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
            p,q=np.linalg.inv(np.column_stack((a-c,b-c)))@(np.stack((x,y))-c[:,None])
            g=(p>=-1e-6)&(q>=-1e-6)&(p+q<=1.000001)
            mask[y[g],x[g]]=val[tri[0]]*p[g]+val[tri[1]]*q[g]+val[tri[2]]*(1-p[g]-q[g])
    for _ in range(4):
        prev=mask.copy()
        for i,j in [(1,0),(-1,0),(0,1),(0,-1)]:
            uz=np.roll(prev,(i,j),(0,1))
            ok=(mask<0)&(uz>=0)
            mask[ok]=uz[ok]
    mask[mask<0]=1
    return out*(1+(mask-1)*np.clip((239-out)/44,.10,1))

