"""Section lofts and machined recesses. All dimensions in mm, UV coordinates in pixels."""
def capsule(x,y,w,h,r,n,slant=0):
    pts=[]
    for k,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for j in range(n+1):
            th=(k+j/n)*pi*.5
            dx=(w*.5-r)*a+r*cos(th);dy=(h*.5-r)*b+r*sin(th)
            pts.append((x+dx+slant*dy,y+dy))
    return pts
def circle(x,y,r,n):
    return [(x+r*cos(a*2*pi/n),y+r*sin(a*2*pi/n)) for a in range(n)]
def insidepath(p,path):
    x,y=p
    return sum(1 for a,b in zip(path,path[1:]+path[:1]) if (a.y>y)!=(b.y>y) and x<a.x+(y-a.y)*(b.x-a.x)/(b.y-a.y))%2
def patch(s,loops,fn,inds=(1,2)):
    paths=[[V((s.p[i][inds[0]],s.p[i][inds[1]],0)) for i in row] for row in loops]
    flat=sum(loops,[])
    pts=[p.xy for path in paths for p in path]
    edges=[]
    for path in paths:
        i=len(edges)
        edges.extend([(i+j,i+(j+1)%len(path)) for j in range(len(path))])
    vo,eo,fo,orig,_,_=geometry.delaunay_2d_cdt(pts,edges,[],3,.00001)
    if len(vo)!=len(pts):print("CDT mismatch",s.name,len(vo),len(pts))
    for tri in fo:
        p=sum((vo[i] for i in tri),V((0,0)))/len(tri)
        if sum(insidepath(p,path) for path in paths)%2==0:continue
        s.cap([flat[orig[i][0]] for i in tri],fn)
def edge_band(s,aa,bb,fn):
    for i in range(len(aa)):
        s.cap([aa[i-1],aa[i],bb[i],bb[i-1]],fn)
def press(s,fn,vec,path,profile):
    # Projected patterns narrow at each depth, giving the paint a continuous lip.
    # affine inset keeps tightly rounded sheared caps convex
    cx,cy=np.mean(path,axis=0)
    w,h=np.ptp(path,axis=0)/2
    def shrink(amount):
        return [(cx+(a-cx)*(1-amount/w),cy+(b-cy)*(1-amount/h)) for a,b in path]
    for j,(offset,z) in enumerate(profile):
        ids=[s.vert(vec(u,v,z)) for u,v in (shrink(offset) if offset else path)]
        if j:edge_band(s,last,ids,fn)
        else:rim=ids
        last=ids
    s.cap(ids,fn)
    return rim
def upper(s,level):
    low=level==1;hi=level<0
    num=6 if hi else 2 if low else 3
    stations=[(-68,.84),(-65,1),(-58,1),(-26,1),(-21,1),(0,1),(47,1),(129,1),(139,1),(146,1.07),(160,1.07),(173,.96),(176,1),(182,1),(187,1.11),(193,1.13),(199,1.04),(205,1.04),(350,1.04),(366,1.04),(370,1.03),(374,.85)]
    stations=[(d,r) for d,r in stations if d not in ((-21,0,47,129,176,187,350) if low else (350,))]
    side=[(11,22),(14,19),(17.8,16),(19.6,13),(20,11),(20,-13),(18,-15.5),(14,-17.88)]
    if low:side=[(11,22),(14,19),(20,11),(20,-13),(14,-17.88)]
    n=len(side);mat=2 if low else 4
    def sideuv(sign):
        return lambda x,d,z:(16+(d+68)*9,16+sign*508+(27-z)*8.75)
    def bottom(x,d,z):return (16+(d+68)*9,1374+x*5.45)
    sections=[]
    for i,(d,scale) in enumerate(stations):
        section=[(x*(scale if j else 1),d,z+(max(-8,min(0,(180-d)*.6)) if j>=n-2 and z<-13 else 0)) for j,(x,z) in enumerate(side)]
        ring=[s.vert(p) for p in section+[(-x,d,z) for x,d,z in reversed(section)]]
        sections.append(ring)
        if not i or i==len(stations)-1:
            s.cap(ring,lambda x,d,z:(3025+2*x,3710+2*z))
        if not i:continue
        last=sections[-2];a=stations[i-1][0]
        for j in range(1,len(ring)-2):
            k=j+1;f=[last[j],ring[j],ring[k],last[k]]
            face=sideuv(int(j>=n))
            if j==n-1:s.cap(f,bottom);continue
            if j in (mat,2*n-2-(mat)) and a==205:
                sign=1 if j<n else -1
                # deep breather pockets on the two handguard faces
                loops=[f]
                def vec(y,z,h):return ((20.8+h)*sign,y,z)
                for m in range(9):
                    for mid in (6.4,-8.5):
                        path=capsule(214+16.55*m,mid,12.7,5.65,2.56,num,.09)
                        profile=[(0,0),(1.45,-4.6)] if low else [(0,0),(.72,-.48),(1.35,-6.6),(1.85,-7.05)]
                        loops.append(press(s,face,vec,path,profile))
                patch(s,loops,face)
            elif j in (mat,2*n-2-(mat)) and a<146:
                continue
            else:s.cap(f,face)
    # Receiver slots and their countersunk borders
    end=next(i for i,v in enumerate(stations) if v[0]==146)-1
    start=1
    for sg in (1,-1):
        j=mat if sg==1 else 2*n-2-mat
        fn=sideuv(int(sg<0))
        for L,R in ((0,start),(end,end+1)):
            s.cap([sections[L][j],sections[R][j],sections[R][j+1],sections[L][j+1]],fn)
        outer=[r[j] for r in sections[start:end+1]]+[r[j+1] for r in sections[start:end+1][::-1]]
        paths=[outer]
        if sg<0:
            path=capsule(35,1.6,169,16.4,6.9,num)
            profile=[(0,0),(1.8,-3.65)] if low else [(0,0),(1.2,-1.4),(1.6,-3.2),(2.25,-3.65)]
        else:
            path=capsule(88,2,89,17.5,2.25,max(3,num))
            profile=[(0,0),(1,-1),(1.7,-9)]
        paths.append(press(s,fn,lambda y,z,h:(sg*(20+h),y,z),path,profile))
        if not low:
            for y in ([-57,128] if sg<0 else [-57,32]):
                paths.append(press(s,fn,lambda y,z,h:(sg*(20+h),y,z),circle(y,1.5,5,20),[(0,0),(.56,.9),(1.1,1.25),(1.8,1.25),(2.15,.9)]))
        patch(s,paths,fn)
    # Transverse lugs, radiused chamfers at their crowns
    steps=[(-57.4,-26.6)]+[(p-3.18,p+3.18) for p in np.linspace(-20,330,35)]+[(337.2,365.8)]
    def rack(low):
        pts=[(-68,22)]
        for L,R in steps:
            if low:pts.extend([(L,22),(L+.8,26),(R-.8,26),(R,22)])
            else:pts.extend([(L,22),(L+.46,22.6),(L+.68,25.35),(L+1.3,26),(R-1.3,26),(R-.68,25.35),(R-.46,22.6),(R,22)])
        return pts+[(374,22)]
    pts=rack(low)
    row=[[sections[0][-1],sections[0][0]]]+[[s.vert((x,t,z)) for x in (-11,11)] for t,z in pts[1:-1]]+[[sections[-1][-1],sections[-1][0]]]
    for j,below in [(0,-2),(1,1)]:
        flat=[section[below] for section in sections[::-1]]+[e[j] for u,e in enumerate(row) if pts[u][1]==22]
        patch(s,[flat],sideuv(1-j))
        stride=4 if low else 8
        for l in range(len(steps)):s.cap([row[1+l*stride+u][j] for u in range(stride)],sideuv(1-j))
    master=rack(False)
    length=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(master,master[1:])])]
    uvpath=16+length*3978/length[-1]
    if level==0:np.save('tmp/rack.npy',np.stack((np.array(master)[:,0],uvpath)))
    if low:uvpath=np.r_[uvpath[0],uvpath[1:-1].reshape(-1,8)[:,[0,3,4,7]].flatten(),uvpath[-1]]
    for k in range(1,len(row)):
        s.face(row[k-1]+row[k][::-1],[(uvpath[i],1146+s.p[v].x*10) for i in (k-1,k) for v in (row[i] if i==k-1 else row[i][::-1])])
    used=sorted(set(v for f in s.f for v in f));lookup={v:i for i,v in enumerate(used)}
    s.f=[[lookup[v] for v in f] for f in s.f]
    s.p=[s.p[v] for v in used];s.weights=[s.weights[v] for v in used]
def contour(s,paths,depth,bev,uv,level,axis=0,at=0,reliefs=()):
    paths=[list(reversed(p)) if (area(p)>0)!=(i==0) else p for i,p in enumerate(paths)]
    ends=[[],[]];prev=0
    def vec(p,h):
        if axis==1:
            shape=max(0,min(1,(42-p[1])/15))
            return (p[0],at+h*(1+shape*1.35),p[1]+.11)
        return (h+at,*p)
    def face(sign):return lambda x,d,z:uv(x if axis else d,z,sign)
    for ii,path in enumerate(paths):
        rounded=[(0,1),(1,0)] if level==1 else [(0,1),(.11,.53),(.41,.185),(1,0)]
        if level<0:rounded=[(1-cos(i*pi/14),1-sin(i*pi/14)) for i in range(8)]
        rings=[(sign*(depth-bev*v),inset(path,bev*u) if u else path) for sign in (-1,1) for u,v in (rounded[::-1] if sign<0 else rounded)]
        for j,(h,curve) in enumerate(rings):
            ids=[s.vert(vec(p,h)) for p in curve]
            if j==0:ends[0].append(ids)
            if j==len(rings)-1:ends[1].append(ids)
            if j and j!=len(rounded):edge_band(s,prev,ids,face(int(h<0)))
            elif j:
                ll=np.array([(V(b)-V(a)).length for a,b in zip(path,path[1:]+path[:1])])
                ac=np.r_[0,np.cumsum(ll)]/sum(ll)
                for k,p in enumerate(path):
                    l=(k+1)%len(ids);q=path[l]
                    f=[prev[k],prev[l],ids[l],ids[k]]
                    if s.name=='gun-lower' and abs(q[0]-p[0])==78:
                        bottom=[];top=[]
                        for a,b,c in [s.p[l] for l in f]:
                            b=109+(36 if b>109 else -36);a=12.6 if a>0 else -12.6
                            bottom.append(s.vert((a,b,-65-(b-70)*5/78)))
                            top.append(s.vert((a,b,-29)))
                        s.band(f,bottom,16,3670,492,12)
                        s.band(bottom,top,16,3660,492,48)
                        s.face(top,rect(3044,3720,44,22))
                    else:
                        bx={'gun-lower':(14,3490,2780,190),'gun-stock':(14,3704,2780,202),'gun-aperture':(14,3930,1170,148),'gun-foresight':(1208,3930,1050,148)}.get(s.name,(2670,3930,390,148))
                        if ii:bx=(2290,3930,354,148)
                        if s.name=='gun-stock' and abs(p[1]-q[1])>105:
                            s.face(f,rect(15,3704,648,202))
                            continue
                        if s.name=='gun-stock' and not ii:bx=(690,3704,2104,202)
                        s.face(f,page(bx,rect(ac[k],0,ac[k+1]-ac[k],1)))
            prev=ids
    for j,sets in enumerate(ends):
        sign=2*j-1
        fn=face(1-j)
        for path,profile in reliefs:
            sets.append(press(s,fn,lambda u,v,h:vec((u,v),sign*(depth+h)),path,profile))
        patch(s,sets,fn,(0 if axis else 1,2))
def lathe(s,rings,n,box,axis=1,at=(0,0),flute=False):
    dif=np.array([math.dist(a,b) for a,b in zip(rings,rings[1:])])
    u=np.r_[0,np.cumsum(dif)]/sum(dif)
    for i,(d,r) in enumerate(rings):
        ang=np.arange(n)*2*pi/n
        def radius(j):
            if flute=='wheel' and 1<i<len(rings)-2:return r-(j%2)*.72
            if flute=='crown' and i in (4,5):return r-(3.7 if j%(n//6)<n//12 else 0)
            return r
        pts=[(radius(j)*sin(a),radius(j)*cos(a)) for j,a in enumerate(ang)]
        ids=[s.vert((p+at[0],d,q+at[1]) if axis else (d,p+at[0],q+at[1])) for p,q in pts]
        if i:
            for j in range(n):
                k=(j+1)%n
                s.face([prev[j],ids[j],ids[k],prev[k]],page(box,rect(u[i-1],j/n,u[i]-u[i-1],1/n)))
        if i==len(rings)-1 or not i:
            a0,b0=(2952,3945) if axis==0 else (2930,3590)
            s.face(ids,[(a0+p/r*86,b0+q/r*86) for p,q in pts])
        prev=ids
def gun(level):
    parts=[]
    def part(name,bone='gun'):
        s=Shell('gun-'+name,bone);parts.append(s);return s
    low=level==1;hi=level<0
    upper(part('upper'),level)
    path=[(-53,-18),(151,-18),(153,-26),(149,-62),(151,-68),(148,-70),(70,-65),(68,-67),(63,-70),(26,-70),(19,-75),(13,-89),(10,-92),(8,-106),(1,-123),(0,-134),(3,-140),(1,-146),(-5,-150),(-41,-145),(-46,-140),(-44,-126),(-26,-73),(-21,-68),(-19,-58),(-25,-50),(-46,-44)]
    inside=[(25,-40),(60,-40),(65,-45),(64,-58),(60,-63),(26,-63),(21,-58),(21,-45)]
    reliefs=[]
    if not low:
        for p,y,r in [(-26,-29,5.8),(9,-32,5.7),(44,-29,3.1),(65,-29,7.35),(138,-29,5.5)]:
            reliefs.append((circle(p,y,r,32 if hi else 20),[(0,0),(.36,.8),(.79,1.7),(1.5,1.91),(1.95,1.91),(2.23,1.46)]))
        reliefs.append((capsule(107,-45,55,25,4,4),[(0,0),(1,-1.1),(1.5,-2.1),(2.2,-2.45)]))
        reliefs.append((capsule(-15,-109,30,68,6,4,.3),[(0,0),(1,1.25),(2,1.87),(3,2)]))
    contour(part('lower'),[path,inside],15.8,1.55,lambda d,z,j:(14+(d+53)*7.1,1488+j*1002+(-18-z)*7.35),level,reliefs=reliefs)
    contour(part('trigger','trigger'),[[(35,-40.15),(41,-40.15),(38,-49),(39,-54),(44,-57),(40,-57),(34,-54),(33,-50)]],4,.85,lambda a,b,j:(2810+(a-31)*6,3750+(-40-b)*5),level)
    contour(part('carrier','slide'),[[(47.7,7.8),(128.3,7.8),(128.3,-3.8),(47.7,-3.8)]],3,.92,lambda a,b,j:(3110+(a-47)*9,3930+(8-b)*11),level,at=15.7)
    lathe(part('handle','lever'),[(-38,5.7),(-37,6.8),(-36,7),(-25,7),(-24,6.85),(-22,4),(-17.5,4)],12 if low else 48,(3810,3500,252,376),0,(71,2),'wheel')
    s=part('magazine','mag')
    rings=[(109,-32,33,11,0),(109,-56,34,12,0),(109,-73,34,12,0),(110,-104,33,12,3),(113,-126,33,12,9),(119,-148,33,12,15),(127,-169,33,12,21),(139,-194,33,12,27),(140,-197,35,13,27),(143,-203,35,13,27),(144,-205,33,12,27)]
    if not low:
        rings=[v for a,b in zip(rings,rings[1:]) for v in (a,tuple((q+k)/2 for q,k in zip(a,b)))] + [rings[-1]]
    for i,(d,z,w,r,t) in enumerate(rings):
        def channel(sign):
            line=[(r*sign,-w+4)]
            if not low:
                depth=min(1,max(0,(-z-56)/13),max(0,(194+z)/12))
                for mid in [-22,-8,7,22]:
                    for off,inset0 in [(-4,0),(-3,.45),(-2,1.6),(-1.4,1.8),(1.4,1.8),(2,1.6),(3,.45),(4,0)]:
                        line.append(((r-depth*inset0)*sign,mid+off))
            return line+[(sign*r,w-4)]
        ring=channel(1)+[(r-3,w),(-r+3,w)]+channel(-1)[::-1]+[(-r+3,-w),(r-3,-w)]
        ids=[s.vert((a,d+b*cos(radians(t)),z+b*sin(radians(t)))) for a,b in ring]
        v=1488+6.63*(-32-z)
        if i:
            for j,(a,b) in enumerate(ring):
                k=(j+1)%len(ids);f=[prev[j],prev[k],ids[k],ids[j]]
                def line(ring):
                    a,b=ring[j];c,e=ring[k]
                    if a*c<0:return [3702+v*9.25+(251 if b>0 else 0) for v in (a,c)]
                    return [2816+q*6.7+(492 if a<0 else 0) for q in (b,e)]
                x,y=line(last);q,l=line(ring)
                s.face(f,[(x,v0),(y,v0),(l,v),(q,v)])
        if not i:s.face(ids,[(1096+b*8,2180+a*9) for a,b in ring])
        elif i==len(rings)-1:s.face(ids,[(1096+b*8,3180+a*9) for a,b in ring])
        v0=v;prev=ids;last=ring
    n=20 if low else 72 if hi else 40
    lathe(part('buffer'),[(-125.88,15),(-122,15),(-120,14.4),(-118,15),(-92,15),(-90,13.9),(-87,14),(-85,15),(-83,18),(-81,18),(-80,17.2),(-78,18),(-70,18),(-68.13,16)],n,(2582,3134,518,328))
    p=[(-267,13),(-262,22),(-139,22),(-127,16),(-126,-14),(-140,-21),(-161,-23),(-164,-36),(-177,-44),(-193,-48),(-244,-101),(-250,-111),(-264,-113),(-269,-103)]
    window=[(-238,-31),(-199,-31),(-198,-36),(-237,-74),(-241,-69)]
    reliefs=[]
    if not low:
        for i in range(10):
            reliefs.append((capsule(-230+8.5*i,7,4.6,13,2,3,-.41),[(0,0),(.6,1.25),(1.3,1.7)]))
        reliefs.append((capsule(-215,-19,33,9,4.15,4),[(0,0),(1,-1.2),(1.7,-3.5)]))
        reliefs.append((capsule(-180,-31,20,10,3.5,4),[(0,0),(.8,1.4),(1.8,2.3)]))
    contour(part('stock'),[p,window],20,2.95,lambda d,z,j:(1519+(d+270)*7.12,1488+j*1002+(23-z)*7.12),level,reliefs=reliefs)
    lathe(part('barrel'),[(374.11,12),(380,14),(386,14),(388,10),(431,10),(433,12),(441,12),(443,9),(451,9)],n,(3124,3134,526,328))
    lathe(part('crown'),[(451.12,11),(454,14),(456,14),(459,14),(461,14),(489,14),(491,14),(494,14),(497,12),(497,8),(493,7),(475,7)],24 if low else 72,(3674,3134,394,328),flute='crown')
    p=[(-19,26),(19,26),(19,36),(11,40),(8,46)]
    count=12 if low else 48 if hi else 28
    p+=[(11*cos(pi*i/count),54+11*sin(pi*i/count)) for i in range(count+1)]
    p+=[(-8,46),(-11,40),(-19,36)]
    hole=circle(0,54,6.7,16 if low else 88 if hi else 48)
    contour(part('aperture'),[p,hole],6,.85,lambda r,z,j:(2796+j*464+10.8*r,2674+(66-z)*10.55),level,1,-42)
    for j in (-1,1):
        lathe(part('drum'+str(j)),[(j*19.14,5),(j*20,6.4),(j*21,7.8),(j*27.5,7.8),(j*28.5,7.5),(j*29,6.6)],20 if low else 64,(3110+341*(j>0),3490,316,414),0,(-42,32),'wheel')
    p=[(-18,26),(18,26),(18,40),(12,60),(9,62),(8,59),(11,43),(8,40),(2,40),(1.3,54),(-1.3,54),(-2,40),(-8,40),(-11,43),(-8,59),(-9,62),(-12,60),(-18,40)]
    contour(part('foresight'),[p],6,.75,lambda r,z,j:(3738+11*r,2674+(63-z)*11.5),level,1,352)
    if low:
        whole=Shell('w-rifle-carbine')
        for sub in parts:whole.join(sub)
        parts=[whole]
    return [s.mesh() for s in parts]
