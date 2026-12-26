from measure import *
def patch(g,t,p,R,out,c):
    # Probe along normal to carrier back, on a fine grid near sternum.
    n=c.n;u=mate[c].n
    sample=np.mgrid[-.08:.0801:.04,-.12:.251:.02].reshape(2,-1)
    offset=p[n+'chest'];A=R[n+'chest']
    levels=[]
    for key in [n,u]:
        rest,F,*_=g.chars[key[0]]
        m=c if key==n else mate[c]
        x=rest[:,0]+(.995 if m==A0 else -.995)
        y=-rest[:,2];z=rest[:,1]-m.h
        valid=(np.abs(x)<.24)&(z>.07)&(z<m.neck+.04)&(y*(1 if key==n else -1)>.045)
        tri=F[valid[F].all(axis=1)]
        pos=(out[key[0]]-offset[:,None])@A
        a,b,d=[pos[:,tri[:,k]] for k in range(3)]
        e=b-a;f=d-a
        det=e[:,:,0]*f[:,:,2]-e[:,:,2]*f[:,:,0]
        i=(sample[0][None,None]-a[:,:,0,None])
        j=(sample[1][None,None]-a[:,:,2,None])
        r=(i*f[:,:,2,None]-j*f[:,:,0,None])/det[:,:,None]
        s=(-i*e[:,:,2,None]+j*e[:,:,0,None])/det[:,:,None]
        depth=a[:,:,1,None]+r*e[:,:,1,None]+s*f[:,:,1,None]
        mask=(r>=0)&(s>=0)&(r+s<=1)
        if key==n:levels.append(np.where(mask,depth,-np.inf).max(1))
        else:levels.append(np.where(mask,depth,np.inf).min(1))
    gap=(levels[1]-levels[0]).min(1)
    return gap
A0=A
if __name__=='__main__':
 g=File('out/sw-moves-turntaker.glb')
 for name in clips:
    t,p,R,out=decode(g,name);c=B if name.endswith('2') else A
    if name in ['kneel','die','die2']:continue
    gaps=patch(g,t,p,R,out,c)
    print(name,'min',gaps.min().round(3),t[gaps.argmin()],'max',gaps.max().round(3),t[gaps.argmax()],'at times',gaps[(t%5)==0].round(3))
