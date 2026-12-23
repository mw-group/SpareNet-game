"""Inverse texture transfer for the far pine.
Render the accepted near tree from 24 views. For each visible far triangle,
gather the corresponding near colours at the same screen locations. Match
them against the little painted swatch with a per-face affine texture fit.
This gives us a new projection while preserving every byte of the JPEG.
"""
from pathlib import Path
import numpy as np
import sculpt,proof

def targets(s):
    near=sculpt.build('pine')
    m=16
    w=np.zeros((len(s.f),m+1,m+1))
    col=np.zeros(w.shape+(3,))
    for angle in range(0,360,15):
        hits=np.full((272,272,3),-1.)
        view=(angle,272,-1.7,1,32,[0,-3.65,0])
        im=np.asarray(proof.draw(near,*view))
        proof.draw(s,*view,hits=hits)
        use=(hits[:,:,0]>=7)&(im[:,:,3]==255)&(im[:,:,1]>im[:,:,0])
        face,u,v=hits[use].T
        key=face.astype(int),np.rint(u*m).astype(int),np.rint(v*m).astype(int)
        weight=2 if angle%90==0 else 1
        np.add.at(w,key,weight)
        np.add.at(col,key,im[use,:3].astype(float)*weight)
    return w,col/np.maximum(1,w[:,:,:,None])

def fit(s):
    A=np.array(proof.tex).astype('f')[397:695,302:459]
    atlas=A@np.float32([.32,.58,.1])
    def sample(p):
        u,v=p.T
        x=np.floor(u).astype(int);y=np.floor(v).astype(int)
        a,b=u-x,v-y
        return ((1-b)*(atlas[y,x]*(1-a)+atlas[y,x+1]*a)+b*(atlas[y+1,x]*(1-a)+atlas[y+1,x+1]*a)).T
    rng=np.random.default_rng(541)
    uv=np.asarray(s.uv)*[1024,-1024]+[0,1024]
    W,C=targets(s)
    for i,ids in enumerate(s.f):
        if i<7:continue
        p=np.array(s.p)[list(ids)]
        z=p[:,2]
        u,v=np.where(W[i]>0)
        cols=C[i,u,v]@[.32,.58,.1]

        # The recessed faces see the dark pine swatch. The outward faces
        # use a corner of the same source painting used by the near tree.
        if i<15 or 23<=i<30 or 37<=i<44 or not len(u):
            uv[i]=np.array([[20,53.1],[35,50.5],[10,50.9]])+[925.5,869.5]
            continue
        w=W[i,u,v]**.72
        w/=w.sum()
        coeff=np.stack([16-u-v,u,v],1)/16
        # Keep bough highlights at their screen height even at grazing
        # angles, where a naive cylindrical projection would smear them.
        C0=(cols-100)*1.72+98
        q=coeff@z
        # Give the undersides a little extra contrast,
        # compensating for mip filtering at distance.
        C0+=np.interp(q,[1.5,1.91,2.55,2.95,3.6,4.05,4.34,5.02,5.5,6.35,7.4],
                       [2,5,-12,1,5,-7,9,-10,7,0,1])
        count=4096
        loss=np.inf
        for step in range(7):
            if not step:
                # Keep the near surface brush direction and let the edge of
                # each painted bough fall on the corresponding step.
                orientation=p[:,:2].mean(0)
                side=p[:,:2]@np.array([-orientation[1],orientation[0]])/np.linalg.norm(orientation)
                u0=rng.uniform(32,124,(count,1))
                sx=rng.uniform(46,98,(count,1))
                U=u0+sx*(side-side.mean())+rng.normal(size=(count,3))*7
                if i>=44:
                    vc=np.where(z>7,243.,102.)
                elif i>=30:
                    vc=np.interp(z,[2.68,5.2],[229,38])
                else:
                    vc=np.interp(z,[1.58,2.64],[251,97])
                V=vc+rng.normal(size=(count,3))*13+rng.normal(size=(count,1))*25
                X=np.stack((U,V),axis=2)
            else:
                X=np.repeat(elite,count//len(elite),axis=0)
                X+=rng.normal(size=X.shape)*[13.,13.]*np.exp(-.51*(step-1))
                X[:len(elite)]=elite
            X=np.clip(X,.01,[155.99,296.99])
            col=sample((coeff@X).astype('f'))
            det=np.abs(np.linalg.det(X[:,1:]-X[:,:1]))
            e=((col-C0[None])**2)@w
            e+=.006*np.mean((X[:,:,1]-vc)**2,axis=1)+.012*(np.ptp(X[:,:,0],axis=1)-131)**2
            size=max(6300.,np.ptp(z)*7300.)
            e+=.000007*np.maximum(0.,size-det)**2+1.e5*(det<80.)
            best=np.argsort(e)[:16]
            elite=X[best]
            if e[best[0]]<loss:
                loss=e[best[0]]
                uv[i]=elite[0]+[302.5,397.5]
    return uv
if __name__=='__main__':
    from hemlock import profile
    s=sculpt.Model('pine-far')
    profile(s,False)
    uv=fit(s)
    print('area minimum',np.abs(np.linalg.det(uv[:,1:]-uv[:,:1])).min())
    np.savetxt('revision/pine-uv.txt',uv.reshape(-1,6),fmt='%.4f',header='UV corners in atlas pixels, top left origin. Refit with python3 pinepaint.py')
