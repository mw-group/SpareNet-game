def arch(s,d,c,b,spring,r,little=False,high=False):
    steps=6 if little else 8
    n=steps+3
    for j,(sh,inset) in enumerate([(0,0),(.085,.103),(.302 if not little else .215,.093),(.375 if not little else .265,-.092)]):
        a=r-sh
        y=b+sh*.78
        p=[(a,y)]+[(cos(t*pi/steps)*a,spring+sin(t*pi/steps)*a*1.075) for t in range(steps+1)]+[(-a,y)]
        B=[side(s,c+x,d+inset,z) for x,z in p]
        if not j:outer=B
        else:
            for i in range(n):
                t=(i+1)%n
                P=[A[i],A[t],B[t],B[i]]
                if j==3:quad(P,'shade',.88,.07,.16,.773)
                elif i in (0,n-2):
                    u=.464 if i==0 else .114
                    w=(.098 if j==1 else .085)*(1 if not i else -1)
                    v0,v1=(.874,.026) if i==0 else (.026,.874)
                    mapped(P,'wall' if j>1 else 'shade',[(u,v0),(u,v1),(u+w,v1),(u+w,v0)])
                else:
                    quad(P,'cap' if j>1 else 'shade',.015 if j>1 else .23,.865,.448,.62 if i<n-1 else .816)
        A=B
    cut(B,[],lambda p:(un(s,p),p[2]),lambda p:uv('well',.5+(un(s,p)-c)/(2*a),1-(p[2]-y)/(spring+a*1.075-y)))
    return outer

def banner(s):
    def facep(u,v,rim):
        x=(u-.5)*1.585
        z=19.428-3.47*v-.563*max(0,(v-.70)/.30)*(1-abs(2*u-1))
        bulge=.135+.033*cos(2*pi*u+v*6.2)+.02*cos(12*u-v*6) if rim else 0
        return side(s,x,2.042+bulge,z)
    V=[0,.107,.7,1]
    U=[0,.25,.5,.75,1]
    G=[[facep(u,v,True) for u in U] for v in V]
    for j in range(len(V)-1):
        for i in range(4):
            a,b=G[j],G[j+1]
            quad([a[i],a[i+1],b[i+1],b[i]],'flag',V[j],V[j+1],U[i],U[i+1])
    order=[(i,0) for i in range(5)]+[(4,j) for j in range(1,len(V))]+[(i,len(V)-1) for i in range(3,-1,-1)]+[(0,j) for j in range(len(V)-2,0,-1)]
    R0=[facep(U[i],V[j],False) for i,j in order]
    R1=[G[j][i] for i,j in order]
    for i in range(len(order)):
        quad([R0[i-1],R0[i],R1[i],R1[i-1]],'gold' if 1<=i<=4 or 8<=i<=11 else 'deep',1,.32)
    return R0
def watch():
    start('tower')
    last=None
    for storey,(d,z,t) in enumerate([(4,-2.005,7),(3,7,14),(2.042,14,20.4)]):
        levels=[(z,.03),(.002 if not storey else z+.409,.082),(.57 if not storey else z+.58,.086),(.709 if not storey else z+.688,0),(t-.925,0),(t-.795,.071),(t-.645,.006),(t-.506,.101),(t-.107,.096),(t,.01)]
        rows=[]
        for j,(h,r) in enumerate(levels):
            L=[]
            for s in range(4):
                T=[]
                for i in range(4):
                    sign=-1 if i<2 else 1
                    atEnd=i in (0,3)
                    a=d+r
                    w=a-(.265 if atEnd else (.863 if storey!=2 else .724)+.031*cos(j+s*4))
                    y=a if atEnd else (a if j not in (3,4) else d)
                    if j in (3,4) and atEnd:y+=.081 if j==3 else .055
                    T.append(side(s,sign*w,y,h))
                L+=T
            if last:
                # Carry the two vines around the mitres. Subdivide the long
                # faces to keep the individual leaf shapes and mortar legible.
                vines={}
                fractions=[0,.48,.737,1] if storey else [0,.247,.489,.732,1]
                if j==4 and storey<2:
                    for ix in (2,3,4,5,10,11,12,13):
                        line=[last[ix]]
                        for o,frac in enumerate(fractions[1:-1]):
                            a,b=last[ix],L[ix]
                            frac+=.025*sin(ix*2+storey+o*1.37)
                            p=np.array(a)+(np.array(b)-a)*frac
                            if ix%8 in (3,4):
                                p+=np.sign(p)*(.08+.032*cos(o*4+ix*3))*np.array([1,1,0])
                            else:
                                axis=(ix//4)%2
                                p[axis]+=np.sign(p[axis])*(.043*cos(ix*1.42+o*5.+storey))
                                p[1-axis]+=np.sign(p[1-axis])*.045
                            line.append(tuple(p))
                        vines[ix]=line+[L[ix]]
                for i in range(16):
                    k=(i+1)%16;P=[last[i],last[k],L[k],L[i]]
                    if j==4 and i%4==1:
                        s=i//4
                        if storey==2:
                            holes=[banner(s)]
                        elif storey==1:
                            holes=[arch(s,d,0,8.04,9.982,.801,False,True)]
                        else:
                            holes=[arch(s,d,0,.793,2.427,1.048)]
                            if s%2==0:
                                for sg in (-1,1):holes.append(arch(s,d,sg*2.005,.85,2.172,.743,True))
                        if storey<2:
                            sg=1 if s in (0,2) else -1
                            if storey:
                                holes.append(tuft(s,d,sg*1.443,9.936,1.167,3.104,True))
                            elif s%2:
                                holes.append(tuft(s,d,-1.943,1.125,1.91,4.865,True))
                            else:
                                holes.append(tuft(s,d,2.318,3.209,1.559,2.778,True))
                        def chart(p):
                            return uv('wall',.5+un(s,p)/(d-.670)*.48,(h-p[2])/(h-levels[j-1][0]))
                        if k in vines:P=P[:2]+vines[k][1:-1]+P[2:]
                        if i in vines:P+=vines[i][-2:0:-1]
                        cut(P,holes,lambda p:(un(s,p),p[2]),chart)
                    elif j==0:quad(P,'pave',.474,.011,.01,.221 if i%4==3 else .989)
                    elif j==4:
                        if i in vines and k in vines:
                            span=[.02,.4,.636,.997]
                            idx=i%8-2
                            for u,(low,high) in enumerate(zip(fractions,fractions[1:])):
                                G=[vines[i][u],vines[k][u],vines[k][u+1],vines[i][u+1]]
                                if u==0 or (storey and u==1 and idx==2):
                                    quad(G,'wall',1-low,1-high,.463+span[idx]*.347,.463+span[idx+1]*.347)
                                elif u==1 and idx!=1 or u==2 and storey and idx==2:
                                    if idx==2:G=G[1::-1]+G[3:1:-1]
                                    mapped([G[0],G[1],G[3]],'wall',[(.52,1-low),(.66,1-low),(.52,1-high)])
                                    mapped([G[1],G[2],G[3]],'ivy',[(.63,.989),(.66,.02),(.21,.01)])
                                else:
                                    quad(G,'ivy',.966,.044,span[idx],span[idx+1])
                        else:quad(P,'wall',1,0,.762,.856 if i%4==3 else .91)
                    elif j==1 and not storey:quad(P,'wall',.991,.584,0,1 if i%4==1 else .192)
                    else:
                        k0=['','foot','foot','cap','','shade','cap','shade','cap','cap'][j]
                        a0,b0={1:(1,.344),2:(.994,.022),8:(1,.181),9:(.24,.0)}.get(j,(.981,.011))
                        quad(P,k0,a0,b0,0,1 if i%4==1 else .173)
            last=L;rows.append(L)
    c=(0,0,20.4)
    for i in range(len(last)):
        P=[last[i-1],last[i],c]
        mapped(P,'pave',[(.5+p[0]/4.105,.5-p[1]/4.105) for p in P])
    end()
watch()
