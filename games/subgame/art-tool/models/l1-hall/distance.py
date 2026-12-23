# Supersampled orthographic and cylindrical projections of the finished near meshes.
def bake(name,key,X,Y,w,h,project,mask=None):
    tile(key,X,Y,w,h,None)
    P,U=soup[name]
    if mask:
        sel=mask(P.mean(1))
        P=P[sel];U=U[sel]
    Q=project(*P.transpose(2,0,1))
    Q=np.stack(Q,axis=2)
    Z=4
    W,H=(w-10)*Z,(h-10)*Z
    A=np.zeros((H,W,3),'f');depth=np.full((H,W),-100.,'f')
    if key in ('Fm','Fl'):
        crosses=Q[:,:,0].ptp(axis=1)>.5 if hasattr(Q[:,:,0],'ptp') else np.ptp(Q[:,:,0],axis=1)>.5
        Q[crosses,:,0]+=(Q[crosses,:,0]<.5)
        other=Q[crosses].copy();other[:,:,0]-=1
        Q=np.concatenate([Q,other]);U=np.concatenate([U,U[crosses]])
    Q[:,:,:2]*=[W,H]
    for q,u in zip(Q,U):
        x0,y0=np.maximum(0,np.floor(q[:,:2].min(0)).astype(int))
        x1,y1=np.minimum((W,H),np.ceil(q[:,:2].max(0)).astype(int))
        if x0>=x1 or y0>=y1:continue
        a,b,c=q
        d=b-a;e=c-a;det=d[0]*e[1]-d[1]*e[0]
        if abs(det)<1e-7:continue
        y,x=np.ogrid[y0:y1,x0:x1]
        x=x+.5-a[0];y=y+.5-a[1]
        l=(x*e[1]-y*e[0])/det;m=(y*d[0]-x*d[1])/det
        z=a[2]+d[2]*l+e[2]*m
        dest=depth[y0:y1,x0:x1]
        valid=(l>=-1e-6)&(m>=-1e-6)&(l+m<=1.00001)&(z>=dest)
        if not valid.any():continue
        dest[valid]=z[valid]
        f=u[0]+l[valid,None]*(u[1]-u[0])+m[valid,None]*(u[2]-u[0])
        A[y0:y1,x0:x1][valid]=get(atlas,f[:,0]-.5,f[:,1]-.5)
    valid=depth>-99
    for i in range(18):
        if valid.all():break
        for axis,step in [(0,1),(1,1),(0,-1),(1,-1)]:
            b=~valid & np.roll(valid,step,axis)
            A[b]=np.roll(A,step,axis)[b];valid[b]=True
    small=np.sqrt((A**2).reshape(h-10,Z,w-10,Z,3).mean((1,3)))
    atlas[Y:Y+h,X:X+w]=np.pad(small,((5,5),(5,5),(0,0)),mode='edge')
bake('tower','Ft',800,816,76,172,lambda x,y,z:(.5+x/8.2,(20.4-z)/22.405,-y))
bake('tower','Fp',800,988,44,36,lambda x,y,z:(.5+x/4.03,.5+y/4.03,z))
def unpitch(x,y,z):
    a=radians(20)
    return (x*cos(a)+z*sin(a)+.114)/1.332,(5.738-(z*cos(a)-x*sin(a)))/4.209,-y
bake('sails','Fs',844,988,32,36,unpitch)
bake('hall','Fh',876,816,74,47,lambda x,y,z:(.5-x/10.235,(6.966-z)/7.97,y),lambda p:p[:,1]>4)
bake('hall','Fw',950,816,74,47,lambda x,y,z:(.5+y/11.215,(5-z)/6.005,x),lambda p:p[:,0]>4)
bake('hall','Fc',876,863,77,30,lambda x,y,z:(.5-x/7.785,(4.96-z)/4.85,y),lambda p:p[:,1]<-3.3)
bake('hall','Fg',953,863,71,30,lambda x,y,z:(.5-x/7.78,.5-y/8.78,z),lambda p:p[:,2]<.18)
for n,k,y,h,t in [('mill','Fm',893,65,11.08),('light','Fl',958,66,14.15)]:
    bake(n,k,876,y,148,h,lambda x,y,z:(.5+np.arctan2(x,-y)/(2*pi),(t-z)/(t+1),np.hypot(x,y)))
def farwatch():
    start('tower-far')
    last=None
    for j,(r,z) in enumerate([(4.05,-2.005),(4.108,6.56),(4.108,7),(3.054,7),(3.087,13.63),(3.087,14),(2.094,14),(2.133,20.4)]):
        B=[side(s,sg*(r-.216),r,z) for s in range(4) for sg in (-1,1)]
        if j in (3,6):
            loopbridge(last,B,'Fp')
        elif last:
            for i in range(8):
                P=[last[i-1],last[i],B[i],B[i-1]]
                s=i//2
                if i%2:face(P,[uv('Ft',.5+un(s,p)/8.245,(20.4-p[2])/22.405) for p in P])
                else:quad(P,'Ft',(20.4-last[0][2])/22.405,(20.4-z)/22.405,.5-r*.119,.5-r*.112)
        else:planar(B,'Fp')
        last=B
    planar(B,'Fp')
    end()
farwatch()
def farhall():
    start('hall-far')
    H={}
    for inner in (False,True):
        w=3.935 if inner else 5.104;d=w+.5
        g=1.326 if inner else 1.02
        for z in [.11,5.]:
            H[inner,z]=[(-w,-d,z),(w,-d,z),(w,d,z),(g,d,z),(-g,d,z),(-w,d,z)]
        A=H[inner,.11];B=H[inner,5.]
        if inner:
            planar(A,'Fg')
            # Meet the same ceiling contour at either LOD, including the
            # tighter corners on the pigeonhole side.
            B[:]=[(x,y,5.) for x,y in [(-3.795,-4.4),(3.795,-4.4),(3.69,4.4),
                                         (g,4.4),(-g,4.4),(-3.69,4.4)]]
            ends={i:(np.sign(B[i][0])*3.9,np.sign(B[i][1])*4.19,5.) for i in (0,1,2,5)}
            ceiling_edge=[B[0],B[1],ends[1],ends[2]]+B[2:]+[ends[5],ends[0]]
            for i,p in ends.items():
                mapped([A[i],B[i],p],'Fw',[(.033,.814),(.014,0),(.048,0)])
        else:
            # The top of the lintel shares its front edge with the crest.
            B[3:5]=[(1.84,d,5.),(-1.84,d,5.)]
            low=[(x,y,-1.005) for x,y,z in A]
            for j in (0,1,2,4,5):
                k=(j+1)%6
                quad([low[j],low[k],A[k],A[j]],'Fw',1,.81)
        D=[(x,d,4.79 if inner else 4.49) for x,_,_ in A[3:5]]
        H[inner,1]=D
        for j in [0,1,2,4,5]:
            k=(j+1)%6
            P=[A[j],A[k]]+(([D[0]]) if j==2 else [])+[B[k],B[j]]+([D[1]] if j==4 else [])
            if inner and j in (1,5):P=[A[j],A[k],ends[k],ends[j]]
            if j in (2,4):face(P,[uv('Fh',.5-p[0]/10.235,(6.966-p[2])/7.97) for p in P])
            elif j==0 and inner:face(P,[uv('Fc',.5-p[0]/7.87,(5-p[2])/4.89) for p in P])
            else:quad(P,'Fw',.814,.0)
        P=D+B[3:5][::-1]
        face(P,[uv('Fh',.5-p[0]/10.235,(6.966-p[2])/7.97) for p in P])
    last=None
    for A,D in [(H[0,.11],H[0,1]),(None,None),(H[1,.11],H[1,1])]:
        if A:
            A=A[3:5]
        else:
            A=[(1.304,5.39,.11),(-1.304,5.39,.11)]
            D=[(1.304,5.39,4.79),(-1.304,5.39,4.79)]
        W=[A[0],A[1],D[1],D[0]]
        U=[(x,y,-1.005) for x,y,z in A]
        if last:
            for j in (1,2,3):
                k=(j+1)%4
                quad([last[j],last[k],W[k],W[j]],'Fw')
            for j in (0,1):
                quad([base[j],U[j],W[j],last[j]],'Fw',1,.81)
        else:slot=[]
        slot.append(U)
        last=W;base=U
    quad(U+A[::-1],'Fw',1,.81)
    planar(low[:3]+[s[0] for s in slot]+[s[1] for s in slot[::-1]]+low[5:],'Fg')
    rim=H[0,5]
    back=[(1.84,5.26,5.),(-1.84,5.26,5.)]
    cut(rim[:4]+back+rim[4:],[ceiling_edge],lambda p:p[:2],lambda p:uv('Fg',.5+p[0]/10.25,.5+p[1]/11.25))
    # One uninterrupted back from the coping to the crown, including the
    # splayed shoulders. Keep the front and back UVs on solid masonry.
    A=back[::-1]+rim[3:5]
    for w,y0,y1,z in [(1.416,5.39,5.81,5.46),(1.416,5.39,5.81,6.758),
                      (1.27,5.39,5.74,6.951)]:
        B=[(-w,y0,z),(w,y0,z),(w,y1,z),(-w,y1,z)]
        for i in range(4):
            P=[A[i-1],A[i],B[i],B[i-1]]
            if i==3:face(P,[uv('Fh',.5-p[0]/10.235,(6.966-p[2])/7.97) for p in P])
            elif i==1:face(P,[uv('Fw',.59+p[0]*.089,.073+(6.951-p[2])*.174) for p in P])
            else:quad(P,'Fw',.11,.021,.22,.265)
        A=B
    planar(B,'Fg');end()
farhall()
def farround(light):
    start('light-far' if light else 'mill-far')
    if light:
        n,H,key=8,14.15,'Fl'
        prof=[(-1,2.86),(5,2.817),(5,1.762),(10.791,1.582),(11.2,2.042)]
    else:
        n,H,key=10,11.08,'Fm'
        prof=[(-1,3.243),(.768,3.059),(7.754,2.434),(8.074,2.799),(9.565,2.417),(10.426,1.313)]
    def v(h):return (H-h)/(H+1)
    def turn(i,r,z):
        a=i*2*pi/n
        return (r*sin(a),-r*cos(a),z)
    for j,(z,r) in enumerate(prof):
        B=[turn(i,r,z) for i in range(n)]
        if not j:
            planar(B,'Fp')
        else:
            for i in range(n):
                if j==1 and i in [n-1,0]:continue
                if not light and j==4 and i in [n-1,0]:continue
                l=(i+1)%n;P=[A[i],A[l],B[l],B[i]]
                a=(i/n+.5)%1
                if z==A[i][2]:quad(P,'Fp')
                else:quad(P,key,v(A[i][2]),v(z),a,a+1/n)
            if j==1:
                # Sloping threshold and the return tucked into the terrain
                r0=3.41 if light else 3.79
                D=[(-.786,-r0,.114),(.786,-r0,.114),(0,-r0,-.156)]
                mapped(D,'Fp',[(0,0),(1,0),(.5,.42)])
                for i,k in [(-1,0),(1,1)]:
                    u=.5+i/n
                    mapped([A[i],A[0],D[2]],key,[(u,1),(.5,1),(.5,.945)])
                    mapped([A[i],D[2],D[k]],'Fp',[(0,.88),(.8,.96),(.9,.603)])
                    mapped([A[i],D[k],B[i]],key,[(u,1),(.5+i*.039,v(.114)),(u,v(z))])
                    mapped([B[i],D[k],B[0]],key,[(u,v(z)),(.5+i*.039,v(.114)),(.5,v(z))])
                mapped([B[0],D[0],D[1]],key,[(.5,v(z)),(.46,v(.114)),(.54,v(.114))])
            if not light and j==4:
                D=[(x,-2.65,h) for x,h in [(-.174,8.401),(.174,8.401),(.174,8.799),(-.174,8.799)]]
                E=[(x,-3.4,h) for x,_,h in D]
                cut([A[-1],A[0],A[1],B[1],B[0],B[-1]],[D],lambda p:(p[0],p[2]),lambda p:uv('Fm',.5+atan2(p[0],-p[1])/(2*pi),v(p[2])))
                loopbridge(D,E,'Fm',.862,.957)
                quad(E,'Fm',.771,.883,.473,.514)
        A=B
    if light:
        B=circle(8,1.397,12.807)
        low=[];high=[]
        for s in range(4):
            L=[side(s,x,d,11.2) for x,d in [(-.169,.879),(.169,.879),(.0,1.135)]]
            M=[(x,y,12.807) for x,y,z in L]
            loopbridge(L,M,'Fl',v(11.2),v(12.807),1)
            low.append(L);high.append(M)
        for R0,holes in [(A,low),(B,high)]:
            cut(R0,holes,lambda p:p[:2],lambda p:uv('Fp',.5+p[0]/4.12,.5+p[1]/4.12))
        A=B
    for i in range(n):
        a=(i/n+.5)%1
        mapped([A[i],A[(i+1)%n],(0,0,H)],key,[(a,v(A[i][2])),(a+1/n,v(A[i][2])),(a+.5/n,0)])
    end()
farround(False)
farround(True)
def farfan():
    start('sails-far')
    # The two sides share an outer rim. The front ridge and the convex rear
    # of the bronze boss supply the volume of the closed shell.
    for j in (0,1):
        C=[rotor(s,0,.15 if j else -.35,.36) for s in range(4)]
        quad(C,'Fs',.96,.84,0,.13)
        for s in range(4):
            r=lambda x,z:rotor(s,x,-.031,z)
            a,b,c,d,e,g=[r(x,z) for x,z in [(-.166,.166),(-.095,5.92),(1.18,5.715),(.98,1.507),(.115,1.505),(.166,.166)]]
            h=C[s]
            mapped([g,h,C[(s+1)%4]],'Fs',[(.0,1),(.1,.856),(.116,.986)])
            mapped([h,e,g],'Fs',[(0,.937),(.115,.082),(.14,.968)])
            if j:
                mapped([a,b,e,h],'Fs',[(.02,.98),(.024,.023),(.105,.719),(.12,.976)])
                quad([b,c,d,e],'Fs',.005,.989)
            else:
                tip=rotor(s,.086,-.204,5.437)
                mapped([a,b,tip,h],'Fs',[(.003,.994),(.005,.0),(.129,.112),(.124,.981)])
                mapped([h,tip,e],'Fs',[(.01,1),(.005,.07),(.117,.71)])
                for i in range(3):
                    P=[b,c,d,e]
                    V=[(0,.006),(.988,.022),(.943,.99),(.114,.99)]
                    mapped([P[i],P[i+1],tip],'Fs',[V[i],V[i+1],(.126,.117)])
    end()
farfan()
