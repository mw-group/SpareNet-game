"""Orthographic emission bake for the small LOD corner, rasterized directly from Blender loop triangles."""
from sculpt import *
from palette import pack,tiles
def bake(ob,atlas,art,side,box,filter=None):
    me=ob.data
    W,H=tiles[art][2:4];W=(W-10)*3;H=(H-10)*3
    a,b,c,d=box
    pos=np.array([v.co[:] for v in me.vertices])
    if ob.name=='seamark':
        t=pi/30;pos[:,[0,2]]=pos[:,[0,2]]@np.array([[cos(t),sin(t)],[-sin(t),cos(t)]])
    pos=np.array([rotate(p,-side) for p in pos])
    x,y,z=pos.T
    p2=np.stack(((x-a)*W/(b-a),(d-z)*H/(d-c),-y),1)
    triangles=np.array([f.vertices[:] for f in me.polygons])
    points=p2[triangles]
    tex=np.array([v.uv[:] for v in me.uv_layers.active.data]).reshape((-1,3,2))
    tex[:,:,1]=1-tex[:,:,1]
    depth=np.full((H,W),-1e4)
    buf=np.zeros((H,W,3))
    mins=points[:,:,:2].min(1).astype(int).clip([0,0],[W,H])
    maxs=(points[:,:,:2].max(1)+1).astype(int).clip([0,0],[W,H])
    for i in np.flatnonzero((maxs>mins).all(1)):
        if filter and not filter(pos[triangles[i]]):continue
        l,t=mins[i];r,u=maxs[i]
        p,q,h=points[i]
        x1,y1,_=q-p;x2,y2,_=h-p
        denom=x1*y2-x2*y1
        if abs(denom)<1.e-5:continue
        yy,xx=np.ogrid[t:u,l:r]
        X=xx+.5-p[0];Y=yy+.5-p[1]
        e=(y2*X-x2*Y)/denom;f=(x1*Y-y1*X)/denom;g=1-e-f
        z=g*p[2]+e*q[2]+f*h[2]
        hit=(g>=-.00001)&(e>=-.00001)&(f>=-.00001)&(depth[t:u,l:r]<z)
        if not hit.any():continue
        depth[t:u,l:r][hit]=z[hit]
        sx,sy=((np.stack([g[hit],e[hit],f[hit]],axis=1)@tex[i])*1024).astype(int).T
        buf[t:u,l:r][hit]=atlas[sy,sx]
    use=depth>-999
    # fill silhouette edge bleed by extending nearest valid colour
    for k in range(45):
        if use.all():break
        for axis,sign in [(0,1),(1,-1),(0,-1),(1,1)]:
            mask=np.roll(use,sign,axis)&~use
            if axis==0:mask[0 if sign==1 else -1,:]=False
            else:mask[:,0 if sign==1 else -1]=False
            buf[mask]=np.roll(buf,sign,axis)[mask];use|=mask
    if not use.all():buf[~use]=buf[use].mean(0)
    pack(atlas,art,buf.reshape(H//3,3,W//3,3,3).mean((1,3)))

def simplehouse(B,obj,at):
    m=Skin(obj.name+'-far')
    a='b' if B else 'a'
    w=3.6 if B else 2.7;d=2.1 if B else 2.
    W=w+.9;D=d+1.375
    h=5.38 if B else 5.48
    for side,s in [(0,'f'),(2,'b')]:
        bake(obj,at,s+a,side,(-w,w,3,h),lambda p:np.max(-p[:,1])<d+.7)
    bake(obj,at,'s'+a,1,(-d-.33,d+.33,3,h+2.27),lambda p:np.max(-p[:,1])<w+.65)
    bake(obj,at,'r'+a,0,(-w-.45,w+.45,h-.055,h+2.19))
    def sheet(r,t,z):return [(-r,-t,z),(r,-t,z),(r,t,z),(-r,t,z)]
    under=sheet(W,D,2.79)
    # Six faceted timber uprights. Opposed, rotated end triangles give a
    # six-sided section through the shaft. The diagonal braces actually
    # span four through holes, sharing vertices with the beam above.
    holes=[];corners={}
    for sy in [-1,1]:
        yc=sy*(D-.375)
        head=[(0,yc-sy*.252,2.79),(-.229,yc+sy*.116,2.79),(.229,yc+sy*.116,2.79)]
        foot=circle(3,.267,-2,0,yc,-sy*pi/2-.41*sy)
        if sy<0:foot=[foot[0],foot[2],foot[1]]
        m.strip(foot,head,'base')
        m.lid(foot,'dark')
        ends=[]
        for sx in [-1,1]:
            x=sx*(W-.30)
            u=(sx*W,sy*D,2.79)
            h=[u,(x-sx*.214,sy*D,2.79),(sx*W,yc-sy*.23,2.79)]
            mpt=(x-sx*.205,yc+sy*.21,-2)
            f=[(x+sx*.275,yc+sy*.012,-2),mpt,(x-sx*.11,yc-sy*.23,-2)]
            # offset upper corner inboard slightly by shaping the slant of the existing post
            m.lid(f,'dark')
            for k in (0,2):
                l=(k+1)%3
                m.f([f[k],f[l],h[l],h[k]],'base',strip_uv(k/3,(k+1)/3))
            root=[(x-sx*.16,yc+sy*.091,.48),(x-sx*.147,yc-sy*.095,.45),(x-sx*.154,yc+sy*.005,.646)]
            a1,a2=head[0],head[1 if sx<0 else 2]
            tip=(sx*.425,yc-sy*.037,2.79)
            ends.append(tip)
            # inner face infill around the brace mortise
            for inds in [(0,1,5),(0,5,4),(0,4,3),(1,2,6),(1,6,5),(2,3,6),(3,4,6)]:
                pts=[[f[1],f[2],h[2],h[1],*root][idx] for idx in inds]
                m.f(pts,'base',lambda p:(.50+sy*(p[1]-yc), (p[2]+2)/4.79))
            m.strip(root,[a2,a1,tip],'base',lambda k:(k/3,(k+1)/3),(.51,.997))
            corners[u]=h[1:] if sx*sy<0 else h[:0:-1]
        holes.append([head[0],ends[0],head[1],head[2],ends[1]])
    m.panel(sum([corners[k] for k in under],[]),'dark',lambda p:(.5+p[0]/(2*W),.5+p[1]/(2*D)),holes)
    top=sheet(W,D,3); wall=sheet(w,d,3)
    m.strip(under,top,'flat',lambda i:(0,1),(.08,.39))
    m.strip(top,wall,'flat',lambda i:(.03,.96),(.3,.97))
    h=5.38 if B else 5.48
    shed=sheet(w+.277,d+.307,h)
    def height(s):return h+2.06+(.205*s*s-.155*s if B else .208*s*s)
    ridge=[((w+.44)*s,0,height(s)) for s in (-1,0,1)]
    for i in range(4):
        k=(i+1)%4
        if i%2==0:
            mm=mix(shed[i],shed[k],.5)
            mm=(mm[0],mm[1]*1.034,mm[2]-.064)
            m.f([wall[i],wall[k],shed[k],mm,shed[i]],('f' if i==0 else 'b')+a,[(0,0),(1,0),(1,1),(.5,.982),(0,1)])
            r=ridge if not i else ridge[::-1]
            for j,(p,q) in enumerate([(shed[i],mm),(mm,shed[k])]):
                m.f([p,q,r[j+1],r[j]],'r'+a,strip_uv(.5*j,.5*j+.5))
        else:
            m.f([wall[i],wall[k],shed[k],ridge[2 if i==1 else 0],shed[i]],'s'+a,[(.062,.01),(.938,.01),(1,.479),(.5,.994),(0,.479)])
    sew(m)
    return m
def seamark_far(obj,at):
    m=Skin('seamark-far')
    for side,art in [(0,'ft'),(1,'st')]:bake(obj,at,art,side,(-4,4,-3,15.22))
    def square(r,z,x=0,y=0):return [(x+a*r,y+b*r,z) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    prev=None
    for r,z in [(3.628,-3.005),(3.628,1.60),(3.43,1.60),(3.43,5.15),(4,5.15),(4,5.45),(2.545,5.45),(2.545,11.35),(3,11.35),(3,11.65)]:
        q=square(r,z)
        if not prev:m.lid(q,'dark')
        else:
            for j in range(4):
                k=(j+1)%4
                if prev[j][2]==z:
                    m.f([prev[j],prev[k],q[k],q[j]],'flat' if r<abs(prev[0][0]) else 'dark')
                else:
                    m.f([prev[j],prev[k],q[k],q[j]],'st' if j else 'ft',lambda p:(.5+(p[1] if j%2 else p[0])/8,(p[2]+3)/18.22))
        prev=q
    lo=[];hi=[]
    for side in range(4):
        x,y,_=rotate((1.6,-1.6,0),side)
        lo.append(square(.32,11.65,x,y));hi.append(square(.32,14.8,x,y))
        m.strip(lo[-1],hi[-1],'st',lambda i:(.267,.33),(.809,.971))
    b=square(2.2,14.8);c=square(2.2,15.20)
    m.panel(prev,'flat',lambda p:(.5+p[0]/6,.5+p[1]/6),lo)
    m.panel(b,'dark',lambda p:(.5+p[0]/4.4,.5+p[1]/4.4),hi)
    m.strip(b,c,'ft',lambda i:(.24,.76),(.978,1.))
    m.lid(c,'flat')
    m.turn()
    return m
def gate_far(obj,at):
    m=Skin('gate-far')
    for s,a in [(0,'fg'),(2,'bg')]:bake(obj,at,a,s,(-3.4,3.4,-1.005,5.85))
    p=[(1.29,-1.005),(3.36,-1.005),(3.36,4.9),(1.67,4.9),(1.67,5.378),(1.054,5.378),(1.054,5.85)]
    q=p+[(-x,z) for x,z in p[::-1]]+[(-1.29,2.959),(-.718,3.75),(.718,3.75),(1.29,2.959)]
    a=[(x,-.789,z) for x,z in q];b=[(x,.683,z) for x,z in q]
    for l,t in [(a,'fg'),(b,'bg')]:
        m.panel(l,t,lambda p:(.5+p[0]/6.8,(p[2]+1.005)/6.855))
    for i,(x,z) in enumerate(q):
        j=(i+1)%len(q)
        u,v=q[j]
        pts=[a[i],b[i],b[j],a[j]]
        if abs(v-z)<.01:m.f(pts,'flat' if z>4. else 'dark')
        else:
            m.f(pts,'bg',strip_uv(.043,.279,(z+1.005)/6.855,(v+1.005)/6.855))
    return m
def distant(obs,at):
    for name,base in [('flat','sand'),('dark','ink'),('base','weed')]:
        X,Y,W,H=tiles[name][:4]
        x,y,w,h=tiles[base][:4]
        a,b=np.mgrid[0:H-10,0:W-10]
        q=at[y+5+(a*(h-11)/(H-11)).astype(int),x+5+(b*(w-11)/(W-11)).astype(int)]
        if name=='base':
            x,y,w,h=tiles['wood'][:4]
            n=int((H-10)*.25)
            q[:n]=at[y+5+(a[:n]*(h-11)/n).astype(int),x+5+(b[:n]*(w-11)/(W-11)).astype(int)]
        if name=='flat':q=q*(.899-.19*a[...,None]/H)
        pack(at,name,q)
    return [simplehouse(0,obs['house-a'],at),simplehouse(1,obs['house-b'],at),seamark_far(obs['seamark'],at),gate_far(obs['gate'],at)]
