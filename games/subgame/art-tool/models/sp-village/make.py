"""Build from the three painted source plates using node blender.mjs make.py.
Add -- proof for full rotations and game distance frames. Use -- check for
mesh tests only. Coordinates throughout are in metres with Z up, front -Y.
"""
import os,sys,json,struct,math,bpy
import numpy as np
from math import pi,sin,cos,exp,sqrt
from mathutils import Vector,Matrix
ROOT=os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path.insert(0,ROOT)
import atlas as A
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
os.makedirs('out',exist_ok=True)
models={}
def lerp(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))
class Skin:
    """Each shared edge is authored once, including returns around holes."""
    def __init__(self,name):
        self.name=name
        self.verts=[];self.index={};self.faces=[];self.tex=[];self.slot=[];self.parts=[]
        models[name]=self
    def vid(self,p):
        k=tuple(round(float(c),6) for c in p)
        if k not in self.index:
            self.index[k]=len(self.verts);self.verts.append(k)
        return self.index[k]
    def face(self,p,t,uv=None,lit=False):
        if uv is None: uv=[(0,1),(1,1),(1,0),(0,0)]
        assert len(p)==len(uv)
        assert all(-.00001<=v<=1.00001 for pt in uv for v in pt),(self.name,t,uv)
        ids=[self.vid(v) for v in p]
        assert len(set(ids))==len(ids),(self.name,p)
        self.faces.append(ids)
        self.tex.extend([A.uv(t,*q) for q in uv])
        self.slot.append(int(lit));self.parts.append(t)
    def quad(self,a,b,c,d,t,u=0,r=1,v=0,s=1,lit=False):
        self.face([a,b,c,d],t,[(u,s),(r,s),(r,v),(u,v)],lit)
    def band(self,B,T,t,loop=True,v=0,s=1,U=None):
        for i in range(len(B) if loop else len(B)-1):
            j=(i+1)%len(B)
            u,r=(U[i],U[i+1]) if U is not None else (0,1)
            self.quad(B[i],B[j],T[j],T[i],t,u,r,v,s)
    def build(self):
        me=bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts,[],self.faces)
        me.update()
        assert not me.validate()
        for mat in mats[:max(self.slot)+1]:
            me.materials.append(mat)
        layer=me.uv_layers.new(name='Paint')
        layer.data.foreach_set('uv',np.array(self.tex,'f').ravel())
        me.polygons.foreach_set('material_index',np.array(self.slot,'i'))
        ob=bpy.data.objects.new(self.name,me)
        scene.collection.objects.link(ob)
        self.ob=ob;self.me=me
        me.calc_loop_triangles()
        edges={};ids=set(range(len(self.verts)))
        for i,f in enumerate(self.faces):
            for a,b in zip(f,f[1:]+f[:1]):
                edges.setdefault(tuple(sorted((a,b))),[]).append((a,b,self.parts[i]))
        err=[e for e in edges.values() if len(e)>2 or (len(e)==2 and e[0][0]==e[1][0])]
        border=[(self.verts[a],self.verts[b],e[0][2]) for (a,b),e in edges.items() if len(e)==1 and max(self.verts[a][2],self.verts[b][2])>-.099]
        assert not err, err[:3]
        if self.name=='fence':
            assert len(border)==28
            border=[]
        assert not border, border[:3]
        self.tris=len(me.loop_triangles)
        self.extent=np.ptp(self.verts,axis=0)
        shells=0
        while ids:
            seen={ids.pop()};shells+=1
            while True:
                n=len(seen)
                for a,b in edges:
                    if a in seen or b in seen:seen.update([a,b])
                if len(seen)==n:break
            ids-=seen
        self.shells=shells
        print(self.name,self.tris,'tris', 'bbox',self.extent,'shells',shells,flush=True)
def gb(x):
    return (exp(-4.8*x*x)-exp(-4.8))*1.16+.085*(1-x*x)
def eave(x,y):
    return 2.01+gb(x)+.052*(y*y-1)
def rounded(u,v,x,y,r=.17):
    # Softening the ends of a rectangular section without changing its overall size
    return u*x*(1-r*abs(u*v)**6),v*y*(1-r*abs(u*v)**6)
def ring(nx,ny):
    return [(i,0) for i in range(nx)]+[(nx,j) for j in range(ny)]+[(i,ny) for i in range(nx,0,-1)]+[(0,j) for j in range(ny,0,-1)]
def snowbake(tris):
    # Rasterise the shared roof in texture space with smoothed sculpt normals.
    u,v=A.start('roof',(532,282,492,364),2)
    n=np.zeros(u.shape+(3,));z=u*0.;g=u*0.
    N={}
    for tri in tris:
        a,b,c=[np.array(p[0]) for p in tri]
        norm=np.cross(b-a,c-a);norm/=np.linalg.norm(norm)
        for p,t,f in tri:
            N[t]=N.get(t,0.)+norm
    for k in N:N[k]/=np.linalg.norm(N[k])
    h,w=u.shape
    for tri in tris:
        xyz,uv,r=zip(*tri)
        ax,ay=np.min(uv,axis=0)
        bx,by=np.max(uv,axis=0)
        sl=np.s_[max(0,int(ay*h)-3):int(by*h)+4,max(0,int(ax*w)-3):int(bx*w)+4]
        x=u[sl];y=v[sl]
        T=np.linalg.inv(np.array([[a,b,1] for a,b in uv]))
        b=x[...,None]*T[0]+y[...,None]*T[1]+T[2]
        m=b.min(axis=-1)>-.0001
        f=b[m]
        n[sl][m]=f@np.array([N[t] for t in uv])
        z[sl][m]=f@np.array(xyz)[:,2]
        g[sl][m]=f@np.array(r)
    n/=np.maximum(1.e-6,np.linalg.norm(n,axis=-1)[...,None])
    x,y,h=n.transpose((2,0,1))
    sun=(-.69*x-.41*y+.6*h)
    a=A.snowbase(u,v)
    f=np.clip(.34+.48*sun+.24*h,0,1)
    c=A.mix(np.array([158,150,207]),np.array([255,199,176]),np.clip(f*2,0,1))
    c=A.mix(c,np.array([254,231,205]),np.clip((f-.4)*1.55,0,1))
    c=A.mix(c,np.array([98,67,128]),.54*np.exp(-g*12))
    c+=(a-[245,221,216])*.82
    c+=A.spark(u,v,1)[...,None]*71
    # outside the innermost seam extend the nearest texels
    c[:2]=c[2];c[-2:]=c[-3];c[:,:2]=c[:,2:3];c[:,-2:]=c[:,-3:-2]
    A.put('roof',c)
def roof(M,tall):
    nx=18;ny=10
    R=ring(nx,ny)
    def vertex(i,j,k):
        x=i*2/nx-1;y=j*2/ny-1
        # hand spaced snow scallops around the bargeboards
        ripple=.106*sin(13*x+4*y)+.042*cos(17*x-4*y)+.036*sin(x*8-y)
        if abs(x)>.95:ripple=.122*sin(9.5*y+3*x)+.026*cos(14*y+x)+.023*sin(8*y+x)
        dent=.045*cos(7*x+7*y)+.037*cos(12*x-3*y)+.026*sin(15*y+x)
        z=eave(x,y)
        ht=.329+.297*exp(-7.5*x*x)
        W=[2.28,2.31,2.402,2.49,2.391,2.148]
        D=[1.755,1.79,1.895,1.986,1.89,1.64]
        shape=[0,0,.45,1,1,.8][k]
        X,Y=rounded(x,y,W[k]+shape*.027*sin(8*y+6*x),D[k]+shape*.026*cos(15*x+3*y),.064)
        h=z+[0,ht+ripple*.55,ht+ripple-.036,ht+.119+ripple*.88,ht+.403+ripple*.73+dent*.8,ht+.57+dent*.82][k]
        if k==5: h+=.085*cos(3*y)*(1-x*x)-.062 + .066*cos(7*y+4*x)*x*x
        if tall: X*=.80;h=4.10+(h-2.01)*.915
        # Shape of folds and placement of islands are shared by both roofs.
        a=[0,.5,.469,.433,.397,.348][k]
        return (X,Y,h),(.5+x*a,.5-y*a),(k-1)*.25
    B=[vertex(i,j,0)[0] for i,j in R]
    tris=[];quads=[]
    for k in range(1,6):
        for l,(i,j) in enumerate(R):
            I,J=R[(l+1)%len(R)]
            q=[vertex(i,j,k-1),vertex(I,J,k-1),vertex(I,J,k),vertex(i,j,k)]
            if k==1:
                u,r=((i/nx,I/nx) if j==J==0 else (1-i/nx,1-I/nx) if j==J else (j/ny,J/ny))
                if i==I:
                    M.quad(*[p[0] for p in q],'shade',u,r)
                else:
                    u,r=[.5+.5*math.copysign(abs(t*2-1)**.77,t*2-1) for t in (u,r)]
                    M.quad(*[p[0] for p in q],'heart',u,r)
            else: quads.append(q)
    for i in range(nx):
        for j in range(ny):
            quads.append([vertex(a,b,5) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    if not tall:
        for q in quads:tris.extend([[q[0],q[1],q[2]],[q[0],q[2],q[3]]])
        snowbake(tris)
    extra={}
    for i in (0,nx):
        for j in range(ny):
            for k in (2,3):
                a,t,h=vertex(i,j,k)
                b,u,_=vertex(i,j+1,k)
                p=lerp(a,b,.5)
                z=vertex(i,j+.5,k)[0][2]
                extra[frozenset([a,b])]=((p[0],p[1],z*.83+p[2]*.17),lerp(t,u,.5))
    for q in quads:
        pts=[];uv=[]
        for i,(p,t,h) in enumerate(q):
            pts.append(p);uv.append(t)
            k=frozenset([p,q[(i+1)%4][0]])
            if k in extra:
                pt,st=extra[k];pts.append(pt);uv.append(st)
        if len(pts)==6:
            for indices in ((0,1,4,5),(1,2,3,4)): M.face([pts[i] for i in indices],'roof',[uv[i] for i in indices])
        elif len(pts)==5:
            if q[0][2]==0:ids=[(0,1,3),(1,2,3),(0,3,4)]
            else:ids=[(0,1,4),(1,3,4),(1,2,3)]
            for indices in ids:M.face([pts[i] for i in indices],'roof',[uv[i] for i in indices])
        else: M.face(pts,'roof',uv)
    return B
def join_top(M,w,e):
    a=b=0
    while a<len(w)-1 or b<len(e)-1:
        u=a/(len(w)-1);v=b/(len(e)-1)
        if abs((a+1)/(len(w)-1)-(b+1)/(len(e)-1))<.00001:
            M.quad(w[a],w[a+1],e[b+1],e[b],'shade',u,(a+1)/(len(w)-1))
            a+=1;b+=1
        elif (a+1)/(len(w)-1)<(b+1)/(len(e)-1):
            M.face([w[a],w[a+1],e[b]],'shade',[(u,1),((a+1)/(len(w)-1),1),(v,0)])
            a+=1
        else:
            M.face([w[a],e[b+1],e[b]],'shade',[(u,1),((b+1)/(len(e)-1),0),(v,0)])
            b+=1
def balcony(M,B,T):
    # Carry the floor out of the facade and turn its outside edge up into the rail.
    n=len(B)
    def edge(d,z,h=0):
        return [(p[0]*(1+h),-1.185-d+.075*(2*i/(n-1)-1)**6,z) for i,p in enumerate(B)]
    def rim(d,z,h):
        a=edge(d,z,h)
        return [(a[0][0],-1.29,z)]+a+[(a[-1][0],-1.29,z)]
    a=rim(.71,2.27,.04)
    b=rim(.77,2.45,.055)
    c=rim(.71,2.50,.02)
    d=rim(.72,3.07,.025)
    e=rim(.756,3.155,.051)
    f=rim(.67,3.235,.008)
    g=rim(.58,3.155,-.062)
    h=rim(.55,3.045,-.07)
    j=rim(.55,2.50,-.07)
    for curve in [e,f,g]:
        for ii in range(len(curve)):
            x,y,z=curve[ii]
            curve[ii]=(x,y,z+.018*sin(12*x)+.121*abs(x/1.35)**9)
    def connect(P,Q,t,v=0,s=1):
        for i in range(n+1):
            u=max(0,(i-1)/(n-1));r=i/(n-1)
            if i in (0,n):u,r=0,1
            elif t=='rail':
                u,r=[(p[0]/1.34+1)%1 if abs(p[0])>.00001 else base for p,base in [(P[i],0),(P[i+1],1)]]
            elif t=='heart':
                u,r=[(p[0]/1.394+1)%1 if abs(p[0])>.00001 else base for p,base in [(P[i],0),(P[i+1],1)]]
            M.quad(P[i],P[i+1],Q[i+1],Q[i],t,u,r,v,s)
    for i in range(n-1):
        M.quad(B[i],B[i+1],a[i+2],a[i+1],'shade',0,1)
        deck=[j[i+1],j[i+2],T[i+1],T[i]]
        if i==0:deck.append(j[0])
        if i==n-2:deck.insert(2,j[-1])
        M.face(deck,'oak',[(.5+p[0]/2.75,(-p[1]-1.1)/.7) for p in deck])
    connect(a,b,'heart');connect(b,c,'rim');connect(c,d,'rail')
    connect(d,e,'icing',.52,1);connect(e,f,'icing',0,.52)
    connect(f,g,'icing',.5,0);connect(g,h,'icing',1,.5)
    connect(h,j,'oak')
    for i in [0,-1]:
        def cap(P,t):
            uv=[(0,1),(1,1),(1,0),(0,0)] if len(P)==4 else [(0,1),(1,1),(.5,0)]
            if i==0: P=P[::-1];uv=uv[::-1]
            M.face(P,t,uv)
        cap([a[i],a[1 if i==0 else -2],B[i]],'shade')
        cap([B[i],T[i],b[i],a[i]],'post')
        cap([T[i],j[i],c[i],b[i]],'oak')
        cap([c[i],j[i],h[i],d[i]],'post')
        cap([d[i],h[i],g[i],e[i]],'icing')
        cap([e[i],g[i],f[i]],'icing')
def cottage(tall=False):
    M=Skin('hut-tall' if tall else 'hut')
    lower=roof(M,tall);lower.append(lower[0])
    if tall:
        W,D,mid=1.621,1.40,.225
        Z=[-.1,.11,.35,.7,1.51,1.93,2.27,2.50,2.83,3.23,3.74,3.96,None]
    else:
        W,D,mid=2.06,1.514,0
        Z=[-.1,.12,.383,.74,.91,1.085,1.51,1.85,None]
    for side in range(4):
        front=side==0;back=side==2
        if tall:
            U=[0,.048,.098,.202,.271,.344,.5,.656,.729,.798,.902,.952,1] if front else [0,.073,.18,.276,.5,.724,.82,.927,1]
        elif front:
            U=[0,.052,.109,.145,.245,.308,.336,.379,.41,.5,.59,.621,.664,.692,.755,.855,.891,.948,1]
        elif back: U=[0,.07,.18,.26,.5,.74,.82,.93,1]
        else:U=[0,.06,.12,.21,.325,.5,.675,.79,.88,.94,1]
        e=lower[[0,18,28,46][side]:[19,29,47,57][side]]
        def pos(i,k):
            u=U[i];s=u*2-1
            x,y=[(s,-1),(1,s),(-s,1),(-1,-s)][side]
            z=Z[k]
            if z==None:z=(4.1+(eave(x,y)-2.01)*.915 if tall else eave(x,y))
            if k==1:z+=.03*cos(10*pi*u)+.022*sin(8*pi*u)
            if k==len(Z)-2:z+=gb(x)*(.37 if tall else .235) if front or (back and not tall) else 0
            if tall:
                swell=[.089,.084,.032,.01,-.018,-.012,0.,0.,.015,.017,.026,.04,.043][k]
            else:swell=[.05,.042,-.021,.039,.064,.077,.069,.038,-.055][k]
            a,b=rounded(x,y,W+swell,D+swell,.087)
            # Project frame returns and lintels directly out of the wall grid
            relief=0
            j=min(i,len(U)-1-i)
            if not tall and front:
                if j in [6,7] and 2<=k<=7:relief=.14-swell
                if j in [2,3,4,5] and k in [4,5,6]:relief=.075
                if j in [2,3,4,5] and k==4:relief=.126
                if j==1:relief=.021
                if j>=8 and 2<=k<=7:relief=.025-swell
                if j>=7 and k==7:z+=.133
            elif not tall and not back:
                if 2<=j<=4 and k in [4,5,6]:relief=.095
                if j>=3 and k==3:relief=.124
            elif back and not tall:
                if j==2:relief=.083
            elif tall and front:
                if j in [4,5] and k in [2,3,4,5,8,9,10]:relief=.062
            elif tall:
                if j==2 and k in (3,4,8,9,10):relief=.091
                if j>=3 and k in (3,8):relief=.089
            if tall and k>1 and j==1:relief=.053
            if k==len(Z)-1:relief=0
            if front or back:b+=y*relief
            else:a+=x*relief
            return a,b+mid,z
        rows=[[pos(i,k) for i in range(len(U))] for k in range(len(Z))]
        for k,(p,q) in enumerate(zip(rows,rows[1:])):
            if front and tall and k==6:balcony(M,p[2:-2],q[2:-2])
            for i,(u,r) in enumerate(zip(U,U[1:])):
                a,b,c,d=p[i],p[i+1],q[i+1],q[i]
                center=(u+r)*.5
                if front and not tall and k==7 and i in (8,9):
                    if i==9:continue
                    # Recess the warm attic light into the barrel of the gable.
                    outside=[p[8],p[9],p[10],q[10],q[9],q[8]]
                    outuv=[(U[h],(284-v[2]*86.5)/284) for h,v in zip([8,9,10,10,9,8],outside)]
                    frame=[];glass=[]
                    for a0 in range(12):
                        angle=(a0-5)*pi/6
                        u0=.5+.062*cos(angle)
                        z=(423-194+27*sin(angle))/86.5
                        frame.append(((2*u0-1)*2.038,-1.50,z))
                        glass.append((u0,(284-86.5*z)/284))
                    for h in range(6):
                        l=(h+1)%6
                        g=2*h;w=(g+1)%12;v0=2*l
                        M.face([outside[h],outside[l],frame[w]],'hut',[outuv[h],outuv[l],glass[w]])
                        M.face([outside[h],frame[w],frame[g]],'hut',[outuv[h],glass[w],glass[g]])
                        M.face([frame[w],outside[l],frame[v0]],'hut',[glass[w],outuv[l],glass[v0]])
                    M.face(frame,'hut',glass,True)
                    continue
                if k==0:
                    M.quad(a,b,c,d,'collar',u,r,.06,.82);continue
                if tall and front and k==6 and 2<=i<len(U)-3:continue
                if k==1 and (not front or (tall and abs(center-.5)>.22)):
                    M.quad(a,b,c,d,'stones',2*u%1,((2*r-1.e-6)%1)+1.e-6);continue
                if tall and (i==0 or i==len(U)-2) and k>1:
                    v,bottom=[np.clip(1-(pt[2]-.35)/3.74,0,1) for pt in (c,a)]
                    M.quad(a,b,c,d,'post',.08 if i==0 else .4,.57 if i==0 else .92,v,bottom)
                    continue
                if not tall:
                    if front:
                        tex='hut'
                        val=lambda z: (423-86.5*z-139)/284
                        lit=(.134<center<.278 or .722<center<.866) and k in (5,6)
                    elif back:
                        tex='rear';val=lambda z:(428-86.5*z-148)/246
                        lit=False
                    else:
                        tex='side';val=lambda z:(2.044-z)/1.74
                        lit=.325<center<.675 and k in (5,6)
                else:
                    if k==11:
                        tex="gable";lit=False;val=lambda z:.99-(z-3.96)*.64
                    elif front:
                        tex='tower';lit=k in (8,9,10) and .34<center<.66
                        val=lambda z: 1-z*.242 if z<2.28 else .427-(z-2.50)*.228
                    else:
                        tex='wine';lit=k in (4,5,9,10) and .276<center<.724
                        val=(lambda z: (2.29-z)/1.94) if k<6 else (lambda z:(3.98-z)/1.71)
                        if back and k<6:
                            tex='red';lit=False
                            u,r=2*u%1,((2*r-1.e-6)%1)+1.e-6
                UV=[(s,np.clip(val(pt[2]),0,1)) for s,pt in zip((u,r,r,u),(a,b,c,d))]
                if tex=='gable':UV=[(u,1),(r,1),(r,0),(u,0)]
                if tex=='wine':UV=[((s-.5)*1.143+.5,v) for s,v in UV]
                if not tall and front:
                    UV=[(.047+.906*t if t in [0,1] else t, v) for t,v in UV]
                M.face([a,b,c,d],tex,UV,lit)
        join_top(M,rows[-1],e)
cottage()
cottage(True)
# Other fair pieces
exec(open("spans.py").read())
exec(open("stall.py").read())
exec(open('render.py').read())
