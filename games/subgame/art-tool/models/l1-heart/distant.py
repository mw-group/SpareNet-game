"""Bake the fluted surface into an azimuthal map. Correct for the inset of the letters."""
from forms import *
def bake(pixels,models,lod,samples=3):
    w=136*samples;h=110*samples
    surface=np.zeros((h,w,3)); depth=np.zeros((h,w))
    z,r,n,v,dx=map(np.array,zip(*LOD))
    for model in models:
        X,Y,Z=np.array(model.p).T
        X=X-np.interp(Z,z,dx)
        a=np.arctan2(X,-Y)
        rad=np.hypot(X,Y)
        parallax=np.clip(1-rad/np.interp(Z,z,r),-.1,.56)
        sector=(a+pi/4)%(pi/2)-pi/4
        bend=np.clip((pi/4-abs(sector))/.287,0,1)
        angle=a-bend*(sector-np.arcsin(np.sin(sector)*(1-parallax)))
        u=((angle/TAU+.125)%1)*w
        t=(np.interp(Z,z,v,left=397,right=507)-397)*samples
        for f,uv in zip(model.f,model.uv):
            ids=list(f)
            U=u[ids];V=t[ids];D=rad[ids]
            if np.ptp(U)>w*.5:U=U+w*(U<w*.5)
            x0=int(U.min());x1=int(U.max())+1
            y0=int(V.min());y1=min(h,int(V.max())+1)
            den=(U[1]-U[0])*(V[2]-V[0])-(U[2]-U[0])*(V[1]-V[0])
            if abs(den)<.001 or y0>=y1:continue
            yy,xx=np.mgrid[y0:y1,x0:x1]
            a=xx+.5-U[0];b=yy+.5-V[0]
            p=(a*(V[2]-V[0])-b*(U[2]-U[0]))/den
            q=(b*(U[1]-U[0])-a*(V[1]-V[0]))/den
            xx%=w
            d=D[0]*(1-p-q)+p*D[1]+q*D[2]
            mask=(p>=0)&(q>=0)&(p+q<=1)&(d>depth[yy,xx])
            if not mask.any():continue
            coords=(np.stack((1-p-q,p,q),-1)[mask]@np.array(uv)).astype(int)
            depth[yy[mask],xx[mask]]=d[mask]
            surface[yy[mask],xx[mask]]=pixels[coords[:,1],coords[:,0]]
    # dilation into any uncovered texels at the tip of the crook
    good=depth>0
    for _ in range(15):
        if good.all():break
        for i in [1,0]:
            for j in [1,-1]:
                use=(~good)&np.roll(good,j,i)
                surface[use]=np.roll(surface,j,i)[use]
                good|=use
    surface[~good]=[146,54,91]
    tile=surface.reshape(110,samples,136,samples,3).mean((1,3))
    # Directional colour along the bent axis of the crook
    t=np.arange(136)*TAU/136
    for q in range(16):
        light=np.sin(t+q*.18)
        band=np.array([146,56,97])+light[:,None]*[41,28,26]+(q/16)*np.array([28,18,12])
        g=min(1,q/5.)
        tile[94+q]=(1-g)*tile[94+q]+g*band
    # Preserve the warm side of the thorns when a shell facet turns edge on.
    yy,xx=np.mgrid[397:507,371:507]+.5
    for i in range(8):
        tip=next(uv[2] for tri,uv in zip(lod.f,lod.uv) if tri[2]==len(lod.p)-8+i)
        x=(xx-tip[0]+68)%136-68
        y=yy-tip[1]
        local=x-.115*y*(-1 if i%2 else 1)
        amount=.91*np.exp(-((local/2.91)**2+((y+.62)/5.26)**2))
        highlight=np.clip(.82+y*.12-local*.094,0,1)[...,None]
        peach=np.array([131,47,79])+highlight*np.array([124,114,54])
        tile+=amount[...,None]*(peach-tile)
    pixels[392:,366:]=np.pad(np.pad(tile,((0,0),(5,5),(0,0)),mode='wrap'),((5,5),(0,0),(0,0)),mode='edge')
