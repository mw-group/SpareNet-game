"""Paint a dry edge light where an upper or outboard facet turns away.
Depth into the projected silhouette, sampled from the actual cloth outline."""
from form import *
def edge(m,name,axis,sign,height):
    ids=np.where(m.names==name)[0]
    A=m.p[m.f[ids]]
    bounds=A[:,:,height].reshape(-1)
    x0=bounds.min();n=750
    xs=np.linspace(x0,bounds.max(),n)
    ys=np.full(n,-5.);zs=np.zeros(n);other=3-axis-height
    B=A[:,:,[height,axis,other]]
    for a,b in zip(B.reshape(-1,3),B[:,[1,2,0]].reshape(-1,3)):
        if a[0]>b[0]:a,b=b,a
        if b[0]-a[0]<1e-6:continue
        j,k=np.searchsorted(xs,[a[0],b[0]])
        y=mix(a[1],b[1],(xs[j:k]-a[0])/(b[0]-a[0]))
        zs[j:k]=np.where(y*sign>ys[j:k],mix(a[2],b[2],(xs[j:k]-a[0])/(b[0]-a[0])),zs[j:k])
        ys[j:k]=np.maximum(ys[j:k],y*sign)
    return lambda p: (np.interp(p[:,height],xs,ys)-p[:,axis]*sign,abs(np.interp(p[:,height],xs,zs)-p[:,other]))
def edgepaint(m,name,p,val,uv,ink):
    import paint;paint.src=ink
    from paint import brush,soft,c,peak,band
    x,y,z=p.T
    s=-1 if name.endswith('R') else 1
    u,v=uv.T
    def stroke(axis,sign,height,gate,w=.006,brightness=1,seed=1):
        depth,reach=edge(m,name,axis,sign,height)(p)
        r=p[:,height]+seed
        bristle=brush(r*6,depth*37+.24*np.sin(22*r))*.48+brush(depth*140,r*12)*.3
        rag=bristle+21*np.sin(r*59)+31*np.cos(26*r+.6)+9*np.sin(99*r)
        a=soft(depth,w*1.44+rag*.000045,w*.54+rag*.000045)
        b=soft(rag,-37,-3)*soft(depth,-.008,-.002)
        return a*b*gate*brightness*soft(reach,.022,.010)
    if name=='ball':
        gate=soft(z,.55,.70)
        strength=stroke(0,-1,2,gate,.008,.81)+stroke(0,1,2,gate,.008,.70,.053)
        strength+=stroke(2,1,0,soft(z,.93,1.057),.008,.97,.192)
        strength+=stroke(2,1,1,soft(z,.94,1.065),.006,.73,-.07)
        strength+=stroke(1,1,2,soft(z,.72,.95),.006,.56,.09)
    elif name.startswith('arm'):
        strength=stroke(0,s,2,band(v,.6,7,.7),.006,.48,s*.03)
        strength+=stroke(2,1,0,band(v,.54,2.0,.42),.007,.81,s*.1)
        strength+=stroke(2,1,1,band(v,6.7,8,.6),.008,.53,s*.13)
    elif name.startswith('leg'):
        strength=stroke(2,1,0,soft(z,.518,.6),.008,1,.07*s)
        strength+=stroke(0,s,2,band(v,5,11.2,.8),.005,.57,.093*s)
        strength+=stroke(1,-1,2,band(v,6.5,11.2,.65),.004,.18,.131*s)
    elif name=='coat':
        strength=stroke(0,1,2,band(v,1,3.8,.7),.007,.42)+stroke(0,-1,2,band(v,1,3.8,.7),.006,.42)
    elif name=='head':
        strength=stroke(2,1,0,soft(z,.687,.754),.007,.42)+stroke(0,-1,2,soft(v,1.7,3.7),.005)
    else:return val
    return mix(val,245+.21*brush(x*7+z*5,y*4),c(strength))
