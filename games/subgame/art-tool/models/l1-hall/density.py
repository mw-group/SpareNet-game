# Local UV fitting for short return faces. Keep the original palette and grain
# direction wherever the neighbouring patch has enough space.
from math import copysign
def refine_uv():
    if model.endswith('-far'):return
    for f in bm.faces:
        links=list(f.loops)
        P=np.array([l.vert.co[:] for l in links])
        area=f.calc_area()*2.
        T=np.array([(l[tex].uv.x*1024,(1.-l[tex].uv.y)*1024) for l in links])
        x,y=T.mean(0)
        key=next((key for key,(x0,y0,w,h) in TILES.items() if x0-.1<=x<=x0+w+.1 and y0-.1<=y<=y0+h+.1),None)
        if not key:raise ValueError(('no tile',T))
        def measure(T):
            a,b=T[1:]-T[0]
            return abs(a[0]*b[1]-a[1]*b[0])/max(area,1e-11)
        def fit(T,k,ratio):
            xx,yy,w,h=TILES[k]
            r=T.mean(0);V=r+(T-r)*ratio
            V+=np.minimum([0,0],np.array([xx+w,yy+h])-V.max(0))
            V+=np.maximum([0,0],np.array([xx,yy])-V.min(0))
            if np.all(V.max(0)<=[xx+w+.0001,yy+h+.0001]):return V
        d=measure(T)
        if d>=70.12**2:continue
        V=None
        if d>144:V=fit(T,key,71.25/sqrt(d))
        if V is None or (key in ('door0','door1') and d<2200) or (key=='sash' and d<1800):
            if key in ('door0','door1','sash'):
                key='deep' if d<1000 else 'oak'
            if key=='walk':key='pave'
            # Lay out the triangle in the plane of the face, along the longest trim edge.
            I=np.argmax(np.linalg.norm(P-np.roll(P,-1,axis=0),axis=1))
            e=P[(I+1)%3]-P[I];e=e/np.linalg.norm(e)
            g=np.cross(f.normal[:],e)
            U=np.stack((P@e,P@g),axis=1)
            for fallback in [key,{'oak':'deep','deep':'oak','clay':'clay','shade':'wall','cap':'wall','band':'gold','foot':'wall'}.get(key,'pave'),'wall']:
                xx,yy,w,h=TILES[fallback]
                V=fit(U-U.mean(0)+[xx+w*.5,yy+h*.5],fallback,74)
                if V is not None:break
                # Long asymmetric cut: scale on both axes to match the trim's aspect.
                span=np.ptp(U,axis=0)
                V=fit((U-U.mean(0))*[w,h]/np.maximum(span,.00001)+[xx+w*.5,yy+h*.5],fallback,.999)
                if V is not None and measure(V)>=71**2:break
                V=None
            if V is None:raise ValueError(('small patch',model,key,P))
        for loop,t in zip(links,V):loop[tex].uv=(float(t[0]/1024),float(1-t[1]/1024))
