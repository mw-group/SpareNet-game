"""Test similarly oriented surface patches for overlap within 4 cm."""
import numpy as np
def parallel_hits(v,f):
    # Project onto the plane perpendicular to the mean normal. The two triangular
    # projections must overlap with positive area, even if only at a thin sliver.
    t=v[f].astype(float)
    a=t[:,1]-t[:,0]
    b=t[:,2]-t[:,0]
    normals=np.cross(a,b)
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    lo=t.min(1);hi=t.max(1)
    def dot(a,b):return (a*b).sum(-1)
    hits=[]
    for start in range(0,len(f),128):
        w=slice(start,start+128)
        valid=((hi[w,None]+.04>lo)&(lo[w,None]-.04<hi)).all(-1)
        i,j=np.where(valid)
        i+=start
        keep=(i<j)&(dot(normals[i],normals[j])>.90)
        i=i[keep];j=j[keep]
        d=normals[i]+normals[j]
        d/=np.linalg.norm(d,axis=1)[:,None]
        A=t[i];B=t[j]
        gap=dot((B-A[:,0:1]),normals[i,None,:])/dot(d,normals[i])[:,None]
        keep=(gap.min(1)<.04)&(gap.max(1)>-.04)
        for p,q in ((A,B),(B,A)):
            axes=np.cross(d[:,None],np.roll(p,-1,axis=1)-p)
            proj=dot(axes[:,:,None,:],q[:,None]-p[:,:,None,:])
            keep&=(proj.max(2)>1.e-10).all(1)
        for ia,ib,direction in zip(i[keep],j[keep],d[keep]):
            A=t[ia];B=t[ib];N=normals[ia]
            polygon=list(B)
            for p,q in zip(A,np.roll(A,-1,axis=0)):
                axis=np.cross(direction,q-p)
                clipped=[]
                for ix,b2 in enumerate(polygon):
                    b1=polygon[ix-1]
                    x1=(b1-p)@axis;x2=(b2-p)@axis
                    if x1*x2<0:clipped.append(b1+(b2-b1)*(x1/(x1-x2)))
                    if x2>=0:clipped.append(b2)
                polygon=clipped
            if polygon:
                steps=(np.asarray(polygon)-A[0])@N/(direction@N)
                if min(steps)<.04 and max(steps)>-.04:hits.append((ia,ib,min(abs(steps))))
    return hits
if __name__=='__main__':
    from glb import *
    for n in names:
        pts=[];faces=[]
        for key,(v,f,c) in read('out/'+n+'.glb').items():
            faces.extend(f+len(pts));pts.extend(v)
        t=np.array(pts)[faces]
        hits=parallel_hits(np.array(pts),np.array(faces))
        print(n,len(hits))
        for i,j,d in hits[:3]:print(t[[i,j]].round(3),d)
