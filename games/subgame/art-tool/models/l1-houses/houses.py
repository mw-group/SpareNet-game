names=['house-b','house-c','station','hut','stall']
# wall half widths, eave half widths, top plate, ridge, stack
spec=[(2.8,2.5,3.18,3.018,4.12,6.96,-1.54,.875,7.5,8),
      (4.4,2.6,4.78,3.111,2.56,5.18,2.42,.91,5.8,12),
      (4.,2.8,4.37,3.278,2.93,6.02,-2.20,.98,6.6,12)]
def coords(s,x,d,z):
    return [(x,-d,z),(d,x,z),(-x,d,z),(-d,-x,z)][s]
def unpack(s,p):return [p[0],p[1],-p[0],-p[1]][s],p[2]
def rect2(x,y,w,h):return [(x-w,y-h),(x+w,y-h),(x+w,y+h),(x-w,y+h)]
def frontdoor(k,loc,c,foot):
    # Hollow out a door and grow the arch, threshold and return into its edges
    sx,sz=(.91,.875) if k==3 else (1,1)
    arch=[]
    for j,(w,d,uw) in enumerate([(.889,0,.892),(.757,.041,.758),(.723,.17,.724),(.631,.219,.635),(.554,.183,.558),(.546,.111,.55)]):
        row=[]
        for dx,dz in [(1,None),(1,-10)]+[(cos(i*pi/10),sin(i*pi/10)) for i in range(11)]+[(-1,-10),(-1,None)]:
            z=.12 if dz==None else 1.389+w*dz*.975
            zz=.12 if dz==None else 1.389+uw*dz*.975
            if dz==-10:z=zz=.12+.36/sz
            row.append(tex(loc(c+dx*w*sx,.12+(z-.12)*sz,d),'door'+str(k),.5+dx*uw/1.79,(2.265-zz)/2.145))
        if j:bridge(arch[-1],row)
        arch.append(row)
    fill(arch[-1],project=lambda p,t:t)
    b=.889*sx;lt=c-b;rt=c+b
    r0=[foot(lt),foot(rt)]
    r1=[row[0][0] for row in arch];l1=[row[-1][0] for row in arch]
    edges=[]
    for w,z,depth,v in [(b,-.12,.741,1),(b,.048,.798,.714),(b-.068,.12,.743,.58)]:
        row=[]
        for x,y in [(-w,depth-.125),(-w+.13,depth),(w-.13,depth),(w,depth-.125)]:
            row.append(tex(loc(c+x,z,y),'step',.5+x/(2*b),v-(depth-y)*.29))
        if edges:bridge(edges[-1],row)
        edges.append(row)
    for j,col in [(0,l1),(-1,r1)]:
        P=[r0[j],*[e[j][0] for e in edges],col[0]]
        T=[(0,1),(.73,1),(.79,.69),(.72,.55),(0,.55)]
        face([tex(p,'step',u,v) for p,(u,v) in zip(P,T)])
    P=l1+r1[::-1]+raw(edges[-1])[::-1]
    fill([tex(p,'step',.5+(p[0]-c)/(b*2),sat((loc(c,.12,0)[1]-p[1])*.71)) for p in P],axes=(0,1))
    return [r0[0]]+raw(arch[0])[::-1]+[r0[1]]
def planter(loc,c,base):
    # Sloping oak trough, painted undercut and a billow of blooms
    seq=[]
    for i,(w,d,z,u,v) in enumerate([(.58,0,0,.484,1),(.59,.32,.014,.39,.93),(.65,.427,.166,.40,.68),(.75,.572,.243,.482,.573),(.747,.502,.371,.477,.366),(.663,.394,.452,.444,.18),(.56,.305,.17,.475,.055),(.56,0,.182,.491,0)]):
        r=[]
        for j in range(7):
            f=j/3-1
            a=sin(j*4.45+c*3)
            o=d*(1-.158*f**4)
            t=z
            if i in [3,4,5]:
                t+=a*.037-.082*f**4
                o+=.028*a
            r.append(tex(loc(c+w*f,base+t,o),'bloom',.5+u*f,v))
        if seq:bridge(seq[-1],r)
        seq.append(r)
    for j in (0,-1):
        q=[r[j][0] for r in seq]
        face([tex(p,'bloom',.11 if j==0 else .89,v) if i==7 else tex(p,'bloom',u if j==0 else 1-u,v) for i,(p,(u,v)) in enumerate(zip(q,[(.124,.983),(.02,.91),(.019,.67),(.032,.557),(.06,.4),(.15,.221),(.21,.452),(.11,.62)]))])
    return raw(seq[0])+raw(seq[-1])[::-1]
def window3(loc,c,z=1.5,top=False,small=False,sill=False):
    sx,sz=(.625,.556) if small else (.875,.88888889) if top else (1,1)
    rings=[]
    for i,(w,h,d,uw,uh) in enumerate([(1.024,.663,0,1.053,.696),(.92,.623,.044,.922,.585),(.886,.578,.128,.887,.556),(.536,.537,.152,.534,.562),(.477,.507,.21,.486,.542),(.40,.45,.1,.4,.45)]):
        row=[]
        for j,(x,y) in enumerate(rect2(0,0,1,1)):
            zz=z+y*h*sz
            if sill and y<0:zz=1.05
            if top and y<0:zz=[2.797,2.815,2.844,2.866,2.884,2.90][i]
            r=loc(c+x*w*sx,zz,.007 if top and i==5 else d)
            if small and i==5:r=coords_hut(c+x*w*sx,zz,.13)
            row.append(tex(r,'window',.5+x*uw/2.2,.5-y*uh/1.5))
        if i:
            if sill:
                bridge(rings[-1][1:]+rings[-1][:1],row[1:]+row[:1])
            else:bridge(rings[-1],row,True)
        rings.append(row)
    face(row,1)
    if not sill:return raw(rings[0])
    # shelf mitres meet the open jambs
    L=[r[0][0] for r in rings];R=[r[1][0] for r in rings]
    c=1.9
    bottom=[loc(.59,.881,0),loc(3.064,.881,0)]
    e=[]
    for j,(w,d,h) in enumerate([(1.107,.454,.893),(1.145,.557,.98),(1.065,.511,1.05)]):
        row=[loc(c+x,h,y) for x,y in [(-w,d-.121),(-w+.121,d),(w-.121,d),(w,d-.121)]]
        if j:band(row,e[-1])
        e.append(row)
    fill([tex(p,'dark',(p[0]-.5)/2.75,(-p[1]-D)*1.63) for p in bottom+e[0][::-1]],axes=(0,1))
    for j,col in [(0,L),(-1,R)]:
        q=[bottom[j],*[a[j] for a in e],col[0]]
        face([tex(p,'beam',u,v) for p,(u,v) in zip(q,[(0,1),(.68,1),(.79,.51),(.72,.0),(.0,.0)])])
    fill([tex(p,'beam',(p[0]-.57)/2.7,(-p[1]-D)/.56) for p in L+R[::-1]+e[-1][::-1]],axes=(0,1))
    return bottom+raw(rings[0])[1:]+[rings[0][0][0]]
def profile(loc,center,z,outline,charts,n):
    prev=None
    for fac,d,us in charts:
        r=[tex(loc(center+x*fac,z+y*fac,d),n,.5+u*us,.5+v*us) for x,y,u,v in outline]
        if prev:bridge(prev,r,True)
        else:outer=raw(r)
        prev=r
    fill(r,project=lambda p,t:t)
    return outer
def crest3(loc,c,z):
    P=[(-1,-.52),(-.78,-.76),(-.33,-.76),(0,-1),(.33,-.76),(.78,-.76),(1,-.52),(1,.52),(.78,.76),(.33,.76),(0,1),(-.33,.76),(-.78,.76),(-1,.52)]
    return profile(loc,c,z,[(x*.903,y*.588,x*.5,-y*.5) for x,y in P],[(1,0,1),(.99,.113,.974),(.925,.173,.932)],'crest')
def mound(loc,n,c,z,w,h,d,count,rows):
    # Lumpy contour of a single pile or rambling rose
    rim=[]
    for j in range(rows+1):
        rim.append((0,j))
    for i in range(1,count):rim.append((i,rows))
    for j in reversed(range(rows+1)):rim.append((count,j))
    rose=n=='rose'
    def at(i,j,layer):
        f=i/count*2-1;g=j/rows
        dx=w*f;dz=h*g
        a=sin(i*5.1+4.49*j+.41)
        if rose:
            # Leaves step out from the stem in alternating fans. Their colour is
            # projected in elevation to keep circular blooms on a winding vine.
            left=[-.29,-.37,-.298,-.443,-.279,-.367,-.196,-.29,-.457,-.593,-.477,-.572,-.419,-.529,-.467]
            right=[.252,.325,.384,.285,.46,.314,.29,.163,.299,.153,.052,.228,.07,.199,-.025]
            dx=(left[j]+right[j])/2+f*(right[j]-left[j])/2
            if j>1 and j<rows:dx=.7*dx+.15*((left[j-1]+left[j+1])*(1-f)+(right[j-1]+right[j+1])*(1+f))*.5
            dz=(j-1)/(rows-1)*h+.032*sin(i*5.8+j*2.1)-.048*(f*f)*g**9+(.018 if j==rows else 0)
            if j==0:dz=-.6
        else:
            dz-=h*g*(.21*f**4+.033*a)
            dx+=.036*a
        off=0 if layer==0 else d*(.702-.09*a) if layer==1 else d*(.96+.075*a-.074*f*f)
        if layer==2:
            dx-=.072*f;dz+=.048*(1-2*g)
        if j==0:
            dz=-.6
            if layer==0:dx=w*f;off=.10881
        if j==1 and layer==0:dz=0;dx=w*f;off=0
        if j==1 and layer>0:dz=.005
        if rose:
            if layer==1 and j==rows:off-=.045
            v=np.interp(dz,[-.60,1.99],[1,.002])
            if layer==0:return tex(loc(c+dx,z+dz,off),n,.56+dx*.419,v)
            return tex(loc(c+dx,z+dz,off),n,.53+dx*.784,v)
        return tex(loc(c+dx,z+dz,off),n,.5+f*[.5,.465,.42][layer],.5+(.5-g)*[1,.932,.861][layer])
    a=[at(i,j,0) for i,j in rim];b=[at(i,j,1) for i,j in rim];e=[at(i,j,2) for i,j in rim]
    if rose:
        for i in range(1,len(rim)):
            quad([a[i-1][0],a[i][0],b[i][0],b[i-1][0]],'ivy',.092,.318+(i%3)*.046,.191,.151)
        bridge(b,e)
    else:
        for i in range(1,len(rim)):
            quad([a[i-1][0],a[i][0],b[i][0],b[i-1][0]],'plank',.2,.14,.197,.53)
        bridge(b,e)
    fill(e+[at(i,0,2) for i in reversed(range(1,count))],project=lambda p,t:t,extra=[at(i,j,2) for i in range(1,count) for j in range(1,rows)])
    return raw(a)[1:-1]
def housewalls():
    global lintels
    lintels=[]
    for s in range(4):
        a,b=(D,A) if s%2 else (A,D)
        front=s==0
        aw=.738 if K==2 and front else .521 if K==0 and front else .788 if K==0 else 1.16 if K!=1 or not front else 1.267
        mid=a-aw
        # boundary of the rounded wainscot
        def loc(x,z,d=0):return coords(s,x,b+d,z)
        def across(p):return unpack(s,p)[0]
        def flooroff(x):return .0 if front and abs(x+A*.42)<.94 else .093
        def base(x,z):
            if abs(x)>a-.01:return loc(x+.056*np.sign(x),z,.056)
            f=flooroff(x)
            return loc(x,z,0 if z>.46 else f*(.82 if z>.33 else 1.17))
        def st(p,c,st):
            return tex(p,'stone',(.5+st*(across(p)-c)/3.94),(.48-p[2])*.91)
        if front:
            door=frontdoor(K,loc,-A*.42,lambda x:loc(x,-.12))
        grown=K==1 and s in (0,3)
        ml,mr=(-.62,.211) if front else (-1.299,1.299)
        def sectors():
            xs=[-a,-a+.174,-a+aw]
            if front:xs.extend([-A*.42-.889,-A*.42+.889])
            xs+=[0,mid,a-.174,a]
            if a>3.7 and not front:xs.append(1.18)
            if front and K==1:xs.append(.509)
            if grown:xs=[x for x in xs if not ml<x<mr]+[ml,mr]
            return sorted(set(xs))
        x1,x2=(-A*.42-.889,-A*.42+.889)
        xs=sectors();xs2=[]
        for x in xs:
            if xs2 and x-xs2[-1]>1.83 and not (grown and x==mr) and not(front and x==x2):xs2.append((x+xs2[-1])*.5)
            xs2.append(x)
        for m,(x,l) in enumerate(zip(xs2,xs2[1:])):
            c=(x+l)*.5
            def levels(u):
                r=[base(u,z) for z in [-.6,-.12]]
                if grown and u in (ml,mr):return r+[base(u,.48)]
                if not(front and abs(abs(u+A*.42)-.889)<.001):r.append(base(u,.37))
                else:r.append(loc(u,.12))
                r.append(base(u,.48))
                return r
            lft,rgt=levels(x),levels(l)
            if front and abs(c+A*.42)<.88:lft=lft[:2];rgt=rgt[:2]
            if grown and ml<c<mr:lft=lft[:2];rgt=rgt[:2]
            P=lft+rgt[::-1]
            fill([st(p,c,1 if (m+s)%3 else -1) for p in P],axes=(s%2,2))
        tops=[]
        for level,(low,hi,off) in enumerate([(.48,2.33,0),(2.48,H,.093)] if K==0 else [(.48,H,0)]):
            def plane(x,z,d=0):return loc(x,z,off+d)
            def cornerpoint(f,z,t):
                v=(hi-z)/(hi-low)
                ivy=(s,t) in ([(2,1),(3,-1)] if K==0 else [(2,-1),(1,1),(3,1),(0,-1)] if K==2 else [(2,1),(3,-1),(1,-1),(0,1)])
                bend=(.047+.045*cos(v*6.28)+(.058 if ivy else 0)*sin(v*pi)) if f<aw-.01 else 0
                if abs(z-.48)<.001 or z==hi:bend=0
                if f==0:
                    q=.056 if z==.48 else (.03+.66*bend if z<hi else .012)+off
                    return loc(t*(a+q),z,q)
                return plane(t*(a-f),z,bend*1.33)
            for t in (-1,1):
                ivy=(s,t) in ([(2,1),(3,-1)] if K==0 else [(2,-1),(1,1),(3,1),(0,-1)] if K==2 else [(2,1),(3,-1),(1,-1),(0,1)])
                if K==0 and not level:ivy=False
                # Post side edges meet in a shared rounded arris
                for i,g in enumerate([0,.36,.72,1]):
                    z=low+(hi-low)*g
                    q=[tex(cornerpoint(f,z,t),'ivy' if ivy else 'post',(.928 if f==aw and aw>.62 else (.229 if f==aw else f/1.42)),1-g) for f in [0,.174,aw]]
                    if K==0 and i==3 and level==0:
                        bridge(prev[:2],q[:2])
                        def block(f,z,d):return loc(t*(a-f),z,d)
                        back=raw(prev[1:])+raw(q[1:])[::-1]
                        fr=[block(f,z,d) for f,z,d in [(.157,1.951,.212),(.462,1.951,.212),(.503,2.316,.31),(.129,2.316,.31)]]
                        bottom=[block(f,1.885,.131) for f in [.181,.47]]
                        band(back[:2],bottom,'dark');band(bottom,fr[:2],'beam',.97,-.3)
                        band(back[2:],fr[2:],'beam')
                        for jj in (0,1):
                            q1=[back[jj],bottom[jj],fr[jj],fr[3-jj],back[3-jj]]
                            face([tex(p,'beam',u,v) for p,(u,v) in zip(q1,[(0,1),(.06,.9),(.11,.76),(.23,0),(0,0)])])
                        quad(fr,'wheat',0,1,1,-1)
                    elif i:bridge(prev,q)
                    prev=q
            holes=[]
            if front and K==2:holes.append(mail())
            if level:
                for x in (-1.176,1.176) if front else []:
                    holes.extend([window3(plane,x,3.3,True),planter(plane,x,2.55)])
            else:
                if s!=3:
                    holes.append(window3(plane,.42*A if front else 0,sill=front and K==2))

                if s==3 and K==2:holes.append(crest3(plane,0,1.64))

            bot=[plane(x,low) for x in xs2 if abs(x)<=mid+.001 and (not front or level or abs(x+.42*A)>.9)]
            if front and not level:bot=[p for p in bot if across(p)<x1]+door[2:-2]+[p for p in bot if across(p)>x2]
            if grown:
                moundring=mound(plane,'rose' if front else 'logs',(ml+mr)*.5,.48,(mr-ml)*.5,1.819 if front else 1.06,.326 if front else .477,4 if front else 9,14 if front else 4)
                bot=bot[:bot.index(plane(ml,low))]+moundring+bot[bot.index(plane(mr,low))+1:]
            top=[plane(x,hi) for x in xs2 if abs(x)<=mid+.001]
            if grown and not front:top.insert(2,plane(0,hi))
            # use a second full repeat on the two broad elevations
            divide=front or (a>3.7)
            cuts=[-mid,mid]
            if divide and not (front and K==1):
                div=0 if front else 1.18
                if front and K==2:div=.0
                if not front and div not in xs2:
                    top.append(plane(div,hi));bot.append(plane(div,low))
                    top.sort(key=across);bot.sort(key=across)
                cuts.insert(1,div)
            if front and K==1:
                div=.509;cuts.insert(1,div)
                

            for j,(ll,rr) in enumerate(zip(cuts,cuts[1:])):
                def col(p):
                    x=across(p)
                    return tex(p,'wall',.5+(-1 if j else 1)*(x-(ll+rr)*.5)/max(3.53,rr-ll),(hi-p[2])/(hi-low))
                ext=[p for p in bot+top[::-1] if ll-.0001<=across(p)<=rr+.0001]
                extra=[]
                for x in [ll,rr]:
                    for g in [.36,.72]:
                        if abs(x)!=mid:continue
                        p=plane(x,low+(hi-low)*g)
                        i=ext.index(plane(x,hi)) if x==rr else len(ext)
                        if x==rr:ext.insert(i,p)
                        else:extra.insert(0,p)
                sub=[[col(p) for p in r] for r in holes if ll<across(r[0])<rr]
                fill(list(map(col,ext+extra)),sub,axes=(s%2,2))
            def ends(z,t):return [cornerpoint(f,z,t) for f in [0,.174]]
            full=ends(hi,-1)+top+ends(hi,1)[::-1]
            if level:
                lower=ends(low,-1)+bot+ends(low,1)[::-1]
                upper=[loc(across(p),2.413,.181) if i not in (0,len(full)-1) else loc(np.sign(across(p))*(a+.137),2.413,.137) for i,p in enumerate(lower)]
                band(tops,upper,'beam',.87,-.73);band(upper,lower,'beam',.18,-.18)
            tops=full
        lintels.append(tops)
def lift(x):
    return (1.348*exp(-((x-1.9)/1.612)**4)) if K==2 else 0
def dip(x):return [ .168,.269,.165][K]*((x/R)**2-.68)+.023*sin(1.14*x)
def roofZ(x,y):
    r=(E-abs(y))/(E-.215)
    e=(x/R)**2
    sway=lift(x)*(1-r)**1.58 if y<0 else 0
    return (H+.315)*(1-r)+(peak-.218)*r-.456*r*(1-r)+dip(x)*(.55+.53*r)+sway+.09*e**5*r
def stack():
    old=None
    for k,(w,z,drift,v) in enumerate([(.398,None,0,.86),(.342,-.675,-.052,.53),(.335,-.291,.048,.277),(.412,-.247,.052,.256),(.397,-.068,.06,.12),(.326,-.012,.055,.065),(.233,-.023,.055,.037),(.215,-.267,.051,0)]):
        if K==0:drift*=-1.48
        pts=[]
        for i,(x,y) in enumerate(geomring(XC+drift,YC,w,w,.098)):
            zz=roofZ(x,y) if not k else HC+z+.096*(x-XC)+.023*(y-YC)
            pts.append(tex((x,y,zz),'stack',int(i/2)*.25+i%2*.201,v if k else (v+.325*(y-YC))))
        if old:
            def seam(r):
                p,(_,b)=r[0];return r+[(p,(rect['stack'][0]+rect['stack'][2],b))]
            bridge(seam(old),seam(pts))
        else:opening=raw(pts)
        old=pts
    face([tex(p,'dark',.32+.37*(p[0]-XC),.33+1.17*(p[1]-YC)) for p,t in pts])
    return opening
def roof():
    hole=stack()
    xvals=np.linspace(-R,R,N+1)
    caplines=[]
    for i,x in enumerate(xvals):
        curl=(x/R)**12
        z=roofZ(x,.215)
        p=[(x+np.sign(x)*curl*r,y,z+h+curl*j) for y,h,r,j in [
             (-.215,0,0,0),(-.236,.143,.056,.044),(-.145,.254,.074,.12),(0,.297,.054,.137),(.145,.254,.074,.12),(.236,.143,.056,.044),(.215,0,0,0)]]
        if i:
            for j in range(6):
                if K==2 and i==8 and j in [2,3]:
                    if j==2:vane(caplines[-1],p)
                    continue
                y=[0,.39,.791,1,.791,.39,0]
                quad([caplines[-1][j],p[j],p[j+1],caplines[-1][j+1]],'cap'+str(K),((i-1)%2)*.5,y[j],.5,y[j+1]-y[j])
        caplines.append(p)
    tips=[[],[]]
    for side in [-1,1]:
        rr=[[r[0 if side==-1 else -1] for r in caplines]]
        for i in range(1,6):
            row=[]
            for j,x in enumerate(xvals):
                y=side*(.215+(E-.215)*i/6)
                if side==1 and i>=2:y=YC+.477+(E-YC-.477)*(i-2)/4
                z=roofZ(x,y)+.023*sin(3.17*j+1.73*i+side)*sin(pi*j/N)
                if side==1 and abs(x-XC)<.415 and abs(y-YC)<.424:continue
                row.append((x,y,z))
            rr.append(row)
        end=[];lip=[];fas=[];under=[]
        for j in range(N*4+1):
            x=R*(2*j/(N*4)-1)
            sh=[0,.78,1,.736][j%4]
            y=side*(E+.119*sh+.026*sin(3.48+.87*j))
            z=roofZ(x,side*E)-.113*sh+.018*sin(.758*j+side)
            end.append((x,y,z))
            lip.append((x*.998,y-.033*side,z-.119))
            if j%4==0:
                fas.append((x*(1-.051/R),side*(E-.085),z-.215))
                under.append((x*(1-.145/R),side*(E-.135),z-.409))
        rr.append(end)
        chart='roof'+str(K)
        # Place a repeat boundary clear of the chimney
        cuts=[0,4,8] if N==8 else [0,4,8,12]
        for m,(l,h) in enumerate(zip(cuts,cuts[1:])):
            xmin=xvals[l];xmax=xvals[h]
            def here(r):return [p for p in r if xmin-.001<=p[0]<=xmax+.001]
            for k in (0,2,4):
                a,b,c=map(here,rr[k:k+3])
                def tile(p):
                    x,y,z=p
                    u=(x-xmin)/(xmax-xmin)
                    t=abs(y)
                    v=(6*(t-.215)/(E-.215)-k)*.5
                    if side==1:
                        t2=YC+.477
                        v=np.interp(t,[.215,t2,t2+(E-t2)/4,E],[0,1,1.5,3])-k*.5
                    if t>E-.2:v=.87+.07*sat((t-E+.025)*6.67)
                    return tex(p,chart,u if not (m+int(side>0))%2 else 1-u,v)
                holes=[list(map(tile,hole))] if side==1 and xmin<XC<xmax and k==0 else []
                fill(list(map(tile,a+[b[-1]]+c[::-1]+[b[0]])),holes,axes=(0,1),extra=list(map(tile,b[1:-1])))
            for j in range(l*4,h*4):
                quad([end[j],end[j+1],lip[j+1],lip[j]],'cap'+str(K),(j%8)/8,.655,1/8,-.552)
        def edge(t):
            for j in range(N):
                p=[tex(q,'dark',i/4,0) for i,q in enumerate(lip[j*4:j*4+5])]
                face(p+[tex(fas[j+1],'dark',1,.418),tex(fas[j],'dark',0,.418)])
        edge(side)
        band(fas,under,'beam',.38,.62)
        top=lintels[0 if side==-1 else 2][::(-side)]
        def soff(p):
            return tex(p,'dark',.5+p[0]/(2*R),.94 if abs(p[1])<D+.17 else .21)
        fill(list(map(soff,under+top[::-1])),axes=(0,1))
        for j,a in enumerate((0,-1)):tips[j].append(([r[a] for r in rr],lip[a],fas[a],under[a]))
    for idx,sg in enumerate((-1,1)):
        outer=[];mid=[];base=[];inner=[]
        s=1 if sg>0 else 3
        top=lintels[s][::sg]
        for i in range(-6,7):
            j=abs(i); row,lp,bp,up=tips[idx][int(i>0)]
            if i==0:
                outer.append((sg*R,0,roofZ(sg*R,.215)+.065))
            else:outer.append(row[j])
            x,y,z=outer[-1]
            if j==6:mid.append(lp);base.append(bp);inner.append(up)
            else:
                mid.append((x*.999,y,z-.12))
                base.append((sg*(R-.051),y,z-.234))
                inner.append((sg*(R-.145),y,z-.417))
        rim=[top[0]]+[(sg*(A+(.093 if K==0 else 0)),q[1],q[2]-.061) for q in inner[2:-2]]+[top[-1]]
        # extra stations at the spring of the gable
        def g(p):
            return tex(p,'gable',abs(p[1])/(D+.135),(1-(p[2]-H)/(peak-H)))
        for j in (0,1):
            a=top[:top.index(next(q for q in top if abs(q[1])<1e-6))+1] if j==0 else top[top.index(next(q for q in top if abs(q[1])<1e-6)):]
            r=rim[:6] if j==0 else rim[5:]
            fill(list(map(g,a+(r[:-1] if j else r[1:])[::-1])),axes=(1,2))
        band(rim,inner[1:-1],'dark')
        for j in (0,-1):
            face([tex(rim[j],'dark',.1,.1),tex(inner[j],'dark',.35,.77),tex(inner[1 if j==0 else -2],'dark',.1,.91)])
        band(inner,base);band(base,mid,'beam',.65,.35)
        band(mid[:6],outer[:6],'cap'+str(K),.64,-.38)
        band(mid[7:],outer[7:],'cap'+str(K),.64,-.38)
        tip=caplines[0 if idx==0 else -1]
        seq=mid[5:8]+[outer[7]]+tip[::-1]+[outer[5]]
        fill([tex(p,'cap'+str(K),.5+p[1]*.459,.5+(p[2]-tip[0][2])*.748) for p in seq],axes=(1,2))
def sethouse(k):
    global K,A,D,R,E,H,peak,XC,YC,HC,N
    K=k
    A,D,R,E,H,peak,XC,YC,HC,N=spec[k]
run("station")
for k in range(3):
    sethouse(k)
    start(names[k]);housewalls();roof()
    if K==2:posts()
    finish()
