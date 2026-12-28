def birdbath():
    S=Surface();W=Surface()
    rows=[(.279,.0,0),(.316,.034,.09),(.312,.096,.13),(.263,.116,.18),
          (.23,.195,.25),(.14,.306,.37),(.116,.475,.48),(.159,.593,.57),(.21,.634,.62),
          (.355,.66,.69),(.468,.743,.78),(.52,.841,.84),(.494,.9,.905),(.445,.898,.951),(.43,.848,1)]
    rings=[]
    for i,(r,z,v) in enumerate(rows):
        n=12 if i<=8 else 24
        pts=[]
        for j in range(n):
            a=j*tau/n
            w=cos(8*a)
            pts.append(((r+(.012*(w-1) if i in (10,11,12) else 0))*cos(a),(r+(.012*(w-1) if i in (10,11,12) else 0))*sin(a),
                         z+(.015*w if 10<=i<=12 else 0)))
        rings.append(S.line(pts))
    S.strip(rings,'bath',[r[2] for r in rows],reps=2)
    bowl=rings # The open edge of the bowl meets the meniscus. Only water is emissive.
    water=W.ring(24,.43,.848)
    inside=W.ring(12,.343,.86)
    center=W.v((0,0,.849))
    for i in range(12):
        j=(i+1)%12
        a,b,c=water[2*i],water[2*i+1],water[(2*i+2)%24]
        for inds in [[a,b,inside[i]],[b,inside[j],inside[i]],[b,c,inside[j]],[inside[i],inside[j],center]]:
            W.f(inds,'water',[W.pos[h][:2]*(.5/.43)+.5 for h in inds])
    for red in [True,False]:
        tile='robin' if red else 'bluebird'
        dir=unit([.81,-.59] if red else [-.772,-.636])
        side=np.array([-dir[1],dir[0]])
        center=np.array([-.357,.179] if red else [.351,-.203])
        rings=[]
        for row,(z,l,w,shift,tail) in enumerate([
            (.927,.116,.099,0,.004),(.974,.147,.125,0,.069),
            (1.012,.125,.114,.014,.072),(1.052,.107,.108,.045,0),(1.107,.093,.093,.048,0),(1.143,.052,.058,.047,0)]):
            pts=[]
            for j in range(10):
                a=j*tau/10-pi
                t=mx(0,-cos(a))**3.85
                p=center+dir*(shift+l*cos(a)-tail*t)+side*(w*sin(a)+tail*.2*sin(a)*mx(0,-cos(a)))
                p[0]+=(1 if red else -1)*(.039*min(1,tail/.012)+.44*tail)*t**.48
                p[1]+=tail*t*.962
                pts.append(pt(p,z+tail*t*.744))
            rings.append(S.line(pts))
        from mathutils.bvhtree import BVHTree
        basin=BVHTree.FromPolygons(S.pos,S.faces[:468],all_triangles=True)
        perch=(np.array([-.400,.224]) if red else np.array([.395,-.224]))
        z=basin.ray_cast((*perch,1.25),(0,0,-1))[0].z
        S.disk(rings[0],S.v(pt(perch,z+.00005)),tile,.16,0,flip=True)
        ys=[.16,.34,.49,.63,.795,.922]
        S.strip(rings,tile,ys)
        S.disk(rings[-1],S.v(pt(center+dir*.049,1.151)),tile,.922,1)
        # inset beak directly into the face, replacing the adjacent cheek triangles
        apex=rings[3][5]
        orig=S.pos[apex].copy()
        short=.425
        borders={}
        for k,f in enumerate(S.faces.copy()):
            if apex not in f:continue
            i=f.index(apex)
            p,q=f[(i+1)%3],f[(i+2)%3]
            u0,u1,u2=[S.tex[3*k+(i+j)%3] for j in range(3)]
            for h in (p,q):
                if h not in borders:borders[h]=S.v(interp(orig,S.pos[h],short))
            c,d=borders[p],borders[q]
            tc,td=interp(u0,u1,short),interp(u0,u2,short)
            S.faces[k]=[c,p,q]
            S.tex[3*k:3*k+3]=[tc,u1,u2]
            S.faces.append([c,q,d]);S.tex.extend([tc,u2,td])
            S.f([apex,c,d],'post',[(.234,.98),(.15,.924 if S.pos[c][2]<1.051 else .965),(.372,.924 if S.pos[d][2]<1.051 else .965)])
        S.pos[apex]+=np.array((*dir,-.19))*.041
    # Match perimeter exactly to the original water mesh
    for j in range(24):
        u=S.pos[bowl[-1][j]]
        u[:2]=arc(j,24)*.43017578125
        u[2]=.84521484375*1.151/1.14990234375
    for j,x in [(12,-.5234375),(0,.52001953125)]:S.pos[bowl[11][j]][0]=x
    return S,W

def supports(S,tall):
    for sign in (-1,1):
        n=8
        if tall:
            spec=[(.088,0,0),(.093,.16,.096),(.098,.23,.154),(.075,.279,.191),(.062,2.34,.748),(.082,2.608,.89),(.074,2.632,.902),(.1,2.66,.922),(.069,2.716,.96),(.074,2.751,.972),(.047,2.78,.99)]
            height=2.80
        else:
            spec=[(.106,-.006,0),(.113,.123,.095),(.117,.17,.16),(.095,.206,.192),(.084,1.185,.74),(.095,1.268,.785),(.116,1.29,.80),(.118,1.416,.887),(.092,1.444,.91),(.119,1.476,.923),(.099,1.541,.954)]
            height=1.57
        def x(z):return sign*(2.1 if tall else 1.487+.077*z)
        rings=[S.ring(n,r,z,(x(z),0),0) for r,z,t in spec]
        S.strip(rings,'post',[t for r,z,t in spec])
        S.disk(rings[-1],S.v((x(height),0,height)),'post',spec[-1][2],1)
def garland():
    S=Surface();L=Surface()
    supports(S,True)
    def z(x):return 2.18+.42*(x/2.1)**2
    from mathutils.bvhtree import BVHTree
    poles=BVHTree.FromPolygons(S.pos,S.faces,all_triangles=True)
    knots=[]
    def spiral(x):
        pts=[]
        for i in range(4):
            y=.021*cos(i*pi/2)
            h=z(x)+.021*sin(i*pi/2)
            xx=x
            if abs(x)>2:
                d=np.sign(x)
                xx=poles.ray_cast((2*d,y,h),(d,0,0))[0].x-d*.00013
            pts.append((xx,y,h))
        return S.line(pts)
    last=spiral(-2.027)
    for j,x in enumerate([-1.75,-1.05,-.35,.35,1.05,1.75]):
        left,right=spiral(x-.029),spiral(x+.029)
        S.band(last,left,'rope',0,1)
        S.band(left[:3],right[:3],'rope',0,.167,loop=False)
        # The shaded socket comes out of a six sided opening in the braid.
        cap=[right[3],right[0],left[0],left[3],left[2],right[2]]
        lip=S.ring(10,.066,z(x)-.06,(x,0))
        S.band(lip,cap,'timber',.01,.116)
        last=right
        if j in [0,1,3,4]:
            last=spiral(x+.35)
            S.band(right,last,'rope',0,1)
        spec=[(.058,-.404,.096),(.146,-.354,.272),(.18066,-.247,.50),(.17,-.145,.70),(.127,-.095,.815),(.066,-.06,.923)]
        rings=[L.line([(x+r*cos(t*tau/10),r*sin(t*tau/10)*(1+.106*g(h+.247,.108)),z(x)+h) for t in range(10)]) for r,h,v in spec]
        knots+=list(zip(lip,rings[-1]))
        k=['sun','melon','mint'][j%3]
        L.strip(rings,k,[v for r,h,v in spec],reps=2)
        L.disk(rings[0],L.v((x,0,z(x)-.42)),k,.096,0,reps=2,flip=True)
    S.band(last,spiral(2.027),'rope',0,1)
    # One matched boundary even though the two meshes have separate draw calls.
    def fit(T,name):
        q=refs['garland'][name]['pos'];p=np.array(T.pos)
        T.pos=list((p-p.min(0))*np.ptp(q,0)/np.ptp(p,0)+q.min(0))
    fit(S,'hard');fit(L,'hard-light')
    for i,j in knots:S.pos[i]=L.pos[j]
    return S,L
def rounded(a,b,rad,m=3):
    out=[]
    for j,(x,y) in enumerate([(a,b),(-a,b),(-a,-b),(a,-b)]):
        for i in range(m):
            t=pi/2*(j+i/(m-1))
            out.append([x-np.sign(x)*rad+rad*cos(t),y-np.sign(y)*rad+rad*sin(t)])
    return np.array(out)
def hammock():
    S=Surface()
    supports(S,False)
    def bed(x,y):
        return .435+.417*(x/1.104)**2+.119*(y/.43)**2*(1-.4*(x/1.1)**2)
    # closed woven sling with rolled edge
    rows=[]
    cross=[(-1,.0,.05),(-.90,.023,.094),(-.52,.011,.27),(0,.015,.5),(.52,.011,.73),(.90,.023,.906),(1,.0,.95),(.89,-.045,.998),(0,-.04,.5),(-.89,-.045,.002)]
    for j in range(13):
        a=j/6-1
        half=.413+.017*a**2
        row=[]
        for t,h,v in cross:
            y=t*half
            x=a*(1.077+.036*abs(t)**2)
            row.append(S.v((x,y,bed(x,y)+h)))
        rows.append(row)
        if j==0:continue
        for i in range(10):
            k=(i+1)%10
            u0=(j-1)/12;u1=j/12
            b0=cross[i][2];b1=cross[k][2]
            if i in (7,8):
                b0=.698+(b0-.5)*.256
                b1=.698+(b1-.5)*.256
            S.f([rows[j-1][i],row[i],row[k],rows[j-1][k]],'sling',[(u0,b0),(u1,b0),(u1,b1),(u0,b1)])
    for j,sign in [(0,-1),(12,1)]:
        row=rows[j]
        for seq in [[0,1,9],[1,2,9],[2,8,9],[2,3,8],[3,4,8],[4,7,8],[4,5,7],[5,6,7]]:
            S.f([row[k] for k in seq],'sling',[(.01 if k<7 else .038,cross[k][2]) for k in seq],sign>0)
        from mathutils.bvhtree import BVHTree
        scene=BVHTree.FromPolygons(S.pos,S.faces,all_triangles=True)
        for t in [-3,-1,1,3]:
            def end(post):
                cy=t*(.0206 if post else .112)
                cz=1.352 if post else bed(1.077+.036*(cy/.43)**2,cy)-.001
                dx=sign if post else -sign
                pts=[]
                for m in range(4):
                    y=cy+.017*cos(m*pi/2)
                    h=cz+.016*sign*sin(m*pi/2)
                    xx=scene.ray_cast((sign*1.304,y,h),(dx,0,0))[0].x
                    pts.append((xx-dx*.00033,y,h))
                return S.line(pts)
            S.band(end(False),end(True),'rope',0,1)
    # plump stuffed pillow lies along the slant of the sling
    rings=[];maps=[]
    for scale,h in [(.789,.026),(1,.066),(.982,.113),(.731,.154)]:
        pts=[];tc=[]
        for a,b in rounded(.25,.213,.078):
            a*=scale;b*=scale
            x=-.625+a+.108*b+.403*(h-.018);y=b-.108*a
            pts.append((x,y,bed(x,y)+h))
            factor=.887/scale if h<.031 else 1
            tc.append((a/.5*factor+.5,b/.426*factor+.5))
        rings.append(S.line(pts));maps.append(tc)
    for j in range(len(rings)-1):
        for i in range(12):
            k=(i+1)%12
            S.f([rings[j][i],rings[j][k],rings[j+1][k],rings[j+1][i]],'pillow',[maps[j][i],maps[j][k],maps[j+1][k],maps[j+1][i]])
    for j,x,h in [(0,-.625,.021),(-1,-.556,.197)]:
        p=S.v((x,0,bed(x,0)+h))
        for i in range(12):
            k=(i+1)%12
            S.f([rings[j][i],rings[j][k],p],'pillow',[maps[j][i],maps[j][k],(.5,.5)],j==0)
    return S

def flowers():
    S=Surface()
    rows=[(1.161,.314,.01,.069),(1.194,.341,.036,.075),(1.25,.4,.269,.089),(1.244,.395,.303,.08),
          (1.215,.373,.32,.071),(1.15,.316,.311,.061),(1.139,.307,.28,.055)]
    rings=[S.line([pt(p,z) for p in rounded(a,b,rad)]) for a,b,z,rad in rows]
    for j in range(len(rows)-1):
        for i in range(12):
            k=(i+1)%12
            t='edging'
            u0,u1=0,1
            v0,v1=[(0,.09),(.09,.125),(.125,.228),(.228,.37),(.37,.78),(.78,1)][j]
            if i%3==2 and j<3:
                t='box' if i in (2,8) else 'end'
                v0,v1=[(0,.089),(.089,.89),(.89,1)][j]
            elif i%3!=2:u0,u1=(i*.081,(i+1)*.081)
            S.f([rings[j][i],rings[j][k],rings[j+1][k],rings[j+1][i]],t,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    p=S.v((0,0,.28))
    for i in range(12):
        inds=[rings[-1][i],rings[-1][(i+1)%12],p]
        S.f(inds,'soil',[S.pos[k][:2]/[2.28,.615]+.5 for k in inds])
    for row in range(2):
        for i in range(8):
            n=i+8*row
            x=(i-3.5)*.29+.018*sn(n*6.817)+.117*(row-.5)
            y=(row-.5)*.328+.018*cs(n*4)
            z=[[.552,.493,.545,.531,.551,.504,.529,.529],[.654,.612,.66,.602,.69,.61,.628,.594]][row][i]
            tile='bloom'+str([[0,1,2,3,0,1,2,3],[1,3,0,2,3,0,2,1]][row][i])
            r=.158+.007*cos(n*2.74)
            theta=sin(n*2.76+.54)*.339
            phi=[.548,-.118][row]+.196*cos(n*4.315)
            o=np.array((x,y,z))
            d=np.array((sin(theta),-sin(phi)*cos(theta),cos(phi)*cos(theta)))
            U=unit(np.cross([0,1,0],d));V=np.cross(d,U)
            base=np.array((x*.965,y*.912,.28))
            phase=(pi/2 if row else -pi/2)+.172*sin(4.135*n)
            root=S.ring(3,.03,.2801,base[:2],phase-pi/3)
            stem=[]
            for l in range(3):
                ang=phase+tau*l/3
                rad=np.array((cos(ang),sin(ang),0))
                side=np.array((-sin(ang),cos(ang),0))
                length=(.222 if l==0 else .153)+.012*sin(4*n+l)
                h=(.139 if l==0 else .176)+.024*cs(n*3.71+l)+.049*row
                w=.119 if l==0 else .082
                N=unit(-h*rad+[0,0,length])
                A=root[l];B=root[(l+1)%3];C=S.v(base+rad*.022+[0,0,.072])
                stem.extend([A,C])
                mid=base+rad*length*.55+[0,0,h*.758]
                R=S.line([mid+w*side,mid+.029*N,mid-w*side,mid-.027*N])
                tip=S.v(base+rad*length+[0,0,h])
                for q in range(4):
                    rj=(q+1)%4
                    S.f([R[q],R[rj],tip],'leaf',[([1,.5,0,.5][q],.577),([1,.5,0,.5][rj],.577),(.5,1)])
                S.f([B,C,R[1],R[0]],'leaf',[(1,0),(.5,.16),(.5,.577),(1,.577)])
                S.f([C,A,R[2],R[1]],'leaf',[(.5,.16),(0,0),(0,.577),(.5,.577)])
                S.f([A,B,R[3]],'leaf',[(0,0),(1,0),(.5,.577)])
                S.f([A,R[3],R[2]],'leaf',[(0,0),(.5,.577),(0,.577)])
                S.f([R[3],B,R[0]],'leaf',[(.5,.577),(1,0),(1,.577)])
            tilt=.345*sin(n*5.1)
            # Clock the calyx so it follows both the leaf whorl and petal valleys.
            start=phase-pi/3
            rot=round((start-tilt)*6/tau)
            az=start*.61+(tilt+rot*tau/6)*.39
            b=S.line([o+.024*(cos(j*tau/3+az)*U+sin(j*tau/3+az)*V)-d*.052 for j in range(3)])
            S.band(stem,b,'leaf',.095,.57)
            under=[];tips=[];inner=[];tc=[]
            for j in range(18):
                t=j*tau/18+.345*sin(n*5.1)
                v=U*cos(t)+V*sin(t)
                valley=j%3==0
                rr=(.70 if valley else 1)*(.987+.021*cos(j*2+n*3.42))
                if not valley:under.append(S.v(o+v*r*rr*.858-d*.008))
                tips.append(S.v(o+v*r*rr*.922+d*(.007 if valley else .033)))
                tc.append(np.array(arc(j,18))*rr*.49+.5)
                if valley:inner.append(S.v(o+v*r*.322+d*.033))
            us=[under[(j+2*rot-1)%12] for j in range(12)]
            S.band(b,us,tile,.036,.173,reps=3)
            for j in range(6):
                k=(j+1)%6
                p,q,r=under[j*2-1],under[j*2],under[j*2+1]
                a0,a1,a2=tips[3*j:3*j+3]
                t0,t1,t2=tc[3*j:3*j+3]
                tu,tv,tw=[(x-.5)*.822+.5 for x in (tc[j*3-1],t1,t2)]
                S.f([p,q,a0],tile,[tu,tv,t0])
                S.f([q,a1,a0],tile,[tv,t1,t0])
                S.f([q,r,a2,a1],tile,[tv,tw,t2,t1])
                S.f([r,tips[k*3],a2],tile,[tw,tc[k*3],t2])
            apex=S.v(o+d*.057)
            for j in range(6):
                A,B,C,D=[(3*j+k)%18 for k in range(4)]
                h=(j+1)%6
                a,b=inner[j],inner[h]
                uv1,uv2=arc(j,6)*.15+.5,arc(h,6)*.15+.5
                for ids,uvs in [([tips[A],tips[B],a],[tc[A],tc[B],uv1]),
                   ([tips[B],tips[C],b,a],[tc[B],tc[C],uv2,uv1]),([tips[C],tips[D],b],[tc[C],tc[D],uv2]),
                   ([a,b,apex],[uv1,uv2,(.5,.5)])]:
                    S.f(ids,tile,uvs)
    return S

def chaise(S,cx,k):
    # Loft the cushion into a bent wooden chair frame. Continuous side rails turn
    # down into four splayed legs from openings in their undersides.
    spine=[(-.944,.269,0,.029),(-.918,.277,0,.074),(-.856,.278,0,.113),
         (-.761,.279,-.032,.165),(-.325,.255,-.039,.387),(-.121,.253,.087,.493),
         (-.025,.272,.413,.548),(.037,.33,.792,.603),(.143,.491,1.03,.727),
         (.361,.857,1.042,.941),(.386,.896,1.042,.968),(.409,.907,1.042,.998)]
    section=[(-.317,-.033),(-.317,.037),(-.3,.058),(-.263,.061),(-.249,.082),(-.202,.10),(0,.092),
      (.202,.10),(.249,.082),(.263,.061),(.30,.058),(.317,.037),(.317,-.033),
      (.304,-.054),(.234,-.054),(-.234,-.054),(-.304,-.054)]
    rows=[];n=len(section)
    for j,(y,z,a,t) in enumerate(spine):
        row=[]
        for i,(x,h) in enumerate(section):
            if j in (0,len(spine)-1):x*=.937;h*=.454
            if i==6:h+=.019*sn(7*t)
            if j==6 and 3<=i<=9:h*=.704
            yy=y-sin(a)*h
            zz=z+cos(a)*h
            if j in [6,7] and i in [13,14,15,16]:
                yy=.004 if j==6 else .091
                zz=.207 if j==6 else .222
            row.append(S.v((cx+x,yy,zz)))
        rows.append(row)
        if j==0:continue
        v0,v1=spine[j-1][3],t
        for i in range(n):
            l=(i+1)%n
            inds=[rows[j-1][i],rows[j-1][l],row[l],row[i]]
            if i in (13,15) and j in (3,7):
                sy=1 if j==7 else -1
                da=np.mean([S.pos[p] for p in inds],0)
                leg=S.line([(da[0]+(S.pos[h][0]-da[0])*.86,da[1]+.082*sy+(S.pos[h][1]-da[1])*.75,-.01) for h in inds])
                S.band(inds,leg,'timber',.66,.0)
                continue
            if 3<=i<=8:
                u0=.5+section[i][0]/.526
                u1=.5+section[l][0]/.526
                tile=k
            elif i==14:tile='slats';u0,u1=0,1
            else:
                tile='timber'
                u0,u1={0:(.2,.52),1:(.52,.61),2:(.61,.82),9:(.82,.61),10:(.61,.52),11:(.52,.2),12:(.2,.12),13:(.12,.017),15:(.017,.12),16:(.12,.2)}[i]
            S.f(inds,tile,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    for j in [0,len(rows)-1]:
        ring=rows[j]
        h=S.v(np.mean([S.pos[i] for i in ring],0))
        for i in range(n):
            l=(i+1)%n
            pts=[(section[p][0]*1.5+.5,(section[p][1]+.06)*3) for p in (i,l)]
            S.f([ring[i],ring[l],h],'edging',pts+[(.5,.179)],j==0)
def parasol():
    S=Surface()
    phase=-pi/2-pi/12
    pole=[(.062,-.01,0),(.062,.039,.036),(.048,.092,.205),(.043,1.694,.72),(.058,1.819,.76),
          (.053,1.885,.799),(.096,1.907,.858),(.123,1.97,.908),(.146,2,.927)]
    rings=[S.ring(12,r,z,phase=phase) for r,z,v in pole]
    S.strip(rings,'post',[v for r,z,v in pole])
    def edge(r,z,scallop,bulge,drop):
        pts=[]
        for j in range(72):
            f=sin((j%6)*pi/6)
            rad=r-scallop*(1-f)
            pts.append(pt(rad*arc(j,72,phase),z+bulge*f-drop*f))
        return S.line(pts)
    def sector(b,t,y0,y1,back=False):
        for i in range(12):
            def section(r):
                n=len(r)//12
                return [r[(i*n+j)%len(r)] for j in range(n+1)]
            S.band(section(b),section(t),'lining' if back else ['coral','milk'][i%2],y0,y1,loop=False)
    last=rings[-1]
    for r,z,c,b,d,vy,ty,under in [
        (.615,1.949,.015,.027,0,1,.595,True),(.966,1.80,.03,.033,0,.595,.266,True),
        (1.126,1.703,.062,.008,.086,.266,.017,True),
        (1.168,1.724,.071,.005,.093,0,.063,False),
        (1.174,1.779,.069,.005,.093,.063,.144,False),
        (1.137,1.816,.065,.01,.079,.144,.207,False),
        (.996,1.864,.027,.027,.023,.207,.317,False),
        (.792,1.94,.009,.037,0,.317,.473,False),
        (.539,2.02,.005,.026,0,.473,.689,False),
        (.305,2.076,.004,.015,0,.689,.879,False)]:
        row=edge(r,z,c,b,d)
        sector(last,row,vy,ty,under)
        last=row
    finial=[(.091,2.108,.914),(.109,2.12,.926),(.095,2.15,.94),(.072,2.154,.951),(.063,2.186,.976),(.036,2.198,.991)]
    rings=[S.ring(12,r,z,phase=phase) for r,z,v in finial]
    sector(last,rings[0],.879,1)
    S.strip(rings,'post',[v for r,z,v in finial])
    S.disk(rings[-1],S.v((0,0,2.2)),'post',.991,1)
    chaise(S,-.738,'lagoon');chaise(S,.738,'lemon')
    return S

def castle():
    from mathutils.geometry import tessellate_polygon
    S=Surface()
    # Four half-exposed drums grow up out of a spreading continuous apron.
    # At the height of the curtain wall the section branches five ways.
    corners=[(1,1),(-1,1),(-1,-1),(1,-1)]
    bases=[[],[]];outer=[];top=[];deck=[]
    for i,(sx,sy) in enumerate(corners):
        phase=i*pi/2-pi/3
        bottom=S.line([pt(np.array([sx*.472,sy*.363])+arc(j,12,phase)*.226,.192+.003*cs(j*2.78+i)) for j in range(8)])
        outer+=bottom
        for m,(r,z) in enumerate([(.267,-.009765625),(.254,.13)]):
            center=np.array([sx*.472,sy*.383])
            points=[]
            for j in range(8):
                off=arc(min(3,max(0,j-2)),12,i*pi/2)*r
                p=center+off
                if j in (0,1,6,7):
                    k=np.argmin(abs(off))
                    p[k]*=[.47,.733,1,1,1,1,.733,.47][j]
                if sy==-1 and p[1]<-.57:p[1]-=.06
                points.append(pt(p,z))
            bases[m]+=S.line(points)
        c=np.array([sx*.49,sy*.381])
        foot=S.ring(12,.176,.6,c,phase)
        top+=foot[:8]
        deck+=[foot[j] for j in [0,11,10,9,8,7]]
        rings=[foot]
        for r,z,q in [(.212,.642,.005),(.204,.786,.071),(.123,.792,.058)]:
            rings.append(S.line([pt(c+arc(j,12,phase)*r,z-(q if j%3==1 else 0)+.008*cs(j*1.7+i)) for j in range(12)]))
        S.strip(rings,'tower',[.586,.652,.81,.892],reps=4)
        S.disk(rings[-1],S.v(pt(c,.738)),'tower',.892,1,reps=4)
    for j in range(32):
        k=(j+1)%32
        u0,u1=(0,1) if j%8==7 else ((j%8)*.14,(j%8+1)*.14)
        for bottom,upper,v0,v1 in [(bases[0],bases[1],0,.296),(bases[1],outer,.296,.528)]:
            S.f([bottom[j],bottom[k],upper[k],upper[j]],'sand',[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    for i in range(32):
        j=(i+1)%32
        if i%8==7:
            if i==23:
                tile='gate';v0=0;v1=1
            else:
                tile='sand';v0=.53;v1=1
            u0=0;u1=1
        else:
            tile='tower';v0=0;v1=.586
            u0=(i%8)%3/3;u1=u0+1/3
        S.f([outer[i],outer[j],top[j],top[i]],tile,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
    keep=[(.275,.60,0),(.221,1.048,.475),(.278,1.085,.511),(.279,1.139,.561),(.188,1.209,.698),(.032,1.449,1)]
    rings=[S.ring(12,r,z,(0,.042)) for r,z,t in keep]
    hole=rings[0][::-1]
    contour=deck+hole
    for tri in tessellate_polygon([[Vector(S.pos[p]) for p in path] for path in [deck,hole]]):
        ids=[contour[j] for j in tri]
        a,b,c=[S.pos[j] for j in ids]
        S.f(ids,'deck',[(.5+S.pos[j][0]*.86,.5+S.pos[j][1]) for j in ids],np.cross(b-a,c-a)[2]<0)
    S.strip(rings,'keep',[t for r,z,t in keep],reps=2)
    pole=[S.ring(6,r,z,(0,.042)) for r,z in [(.021,1.467),(.022,1.833)]]
    S.band(rings[-1],pole[0],'timber',.14,.21)
    S.band(*pole,'timber',.21,.91)
    S.disk(pole[-1],S.v((0,.042,1.85)),'post',.941,1)
    # a windswept flag, rolled into its leading edge
    last=None
    for i in range(6):
        t=i/5;x=.0221+t*.364;y=.042+.041*sn(tau*t)
        z=1.804-.051*t+.034*sn(tau*t+.38)
        row=S.line([(x,y+d,z+off*(.221-.052*t)) for d,off in [(-.008,-1),(.008,-1),(.008,0),(-.008,0)]])
        if last:
            for j in range(4):
                k=(j+1)%4
                v0,v1=[(0,.06),(0,1),(1,.94),(1,0)][j]
                S.f([last[j],last[k],row[k],row[j]],'flag',[(t-.2,v0),(t-.2,v1),(t,v1),(t,v0)])
        last=row
    S.f(last,'flag',[(.944,0),(1,0),(1,1),(.944,1)])
    # Pail
    p=(.95,-.3)
    spec=[(.142,0,0),(.19,.263,.57),(.19,.315,.677),(.155,.312,.731),(.121,.044,.964)]
    rings=[S.ring(10,r,z,p) for r,z,t in spec]
    S.strip(rings,'pail',[t for r,z,t in spec],reps=2)
    S.disk(rings[-1],S.v(pt(p,.045)),'pail',.964,1)
    # Three fan cockles lying on the front bank
    from mathutils.bvhtree import BVHTree
    bank=BVHTree.FromPolygons(S.pos,S.faces,all_triangles=True)
    def seat(x,y,off):
        p=bank.ray_cast((x,y,.219),(0,0,-1))[0]
        return (x,y,p.z+off)
    for i,x in enumerate([-.258,0,.258]):
        base=S.v(seat(x,-.539,.006))
        ridge=S.v((x,-.611,.238))
        edge=S.line([seat(x+.088*cos(pi*j/6),-.586-.105*sin(pi*j/6),(.0006 if j in (2,4) else .005)+.007*(j%2)) for j in range(7)])
        def uvp(p):
            q=S.pos[p]
            return ((q[0]-x)/.194+.5,(-q[1]-.533)/.158)
        for j in range(6):
            f=[edge[j+1],edge[j],ridge]
            S.f(f,'shell',[uvp(k) for k in f])
        for f in [[edge[0],base,ridge],[base,edge[-1],ridge]]:
            S.f(f,'shell',[uvp(k) for k in f])
    return S
