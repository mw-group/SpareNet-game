from workshop import *
spans=[(-600,-150),(150,650),(650,1100),(1100,1550),(1550,2000)]
# y of the chisel bite, width either side, depth. Two independent standards.
cuts={-1:[(-340,17,13),(298,19,13),(537,12,8),(776,20,14),(1015,13,9),(1254,23,15),(1493,12,8),(1732,17,14)],
       1:[(-252,14,9),(405,19,12),(695,13,9),(963,21,13),(1213,14,7),(1451,18,12),(1647,13,8),(1831,19,13)]}
def paint():
    V,U=np.mgrid[0:512,0:512]+.5
    col=np.minimum(U//92,4).astype(int)
    x=(U-47-col*92)*57/42
    y=np.choose(col,[hi-(V-8)*(hi-lo)/(408 if i==0 else 496) for i,(lo,hi) in enumerate(spans)])
    dx=x+wash(x/5,y/39)*.77
    grit=wash(x/2,y/2,7);b=wash(x/7,y/28,15)
    streak=wash(x/2.4,y/69,20)
    dry=grain(x,y)*.63+grit*7+b*11+streak*7
    # metal, lead oxide in the centre, narrow light where the edge was stoned
    g=97+dry*.75+21*wash(x/25,y/147,25)-31*fog(x-15,13)+22*fog(dx+19,8)
    g-=31*pulse(dx,19,31,4)
    g+=13*band(dx+7,2,1.3)
    g+=24*band(dx-28,2.3,1.6)
    g+=16*sat(.3*streak+.6)*band(dx+18,1.2,1)
    g-=36*band(x+25,1.8,2)
    g+=23*band(x-2,1,2)
    g=mix(g,178+19*b+streak*9+30*fog(x+39,4)+dry*.73,sat((-dx-25)/1.5))
    g+=52*pulse(dx+b*1.35,-46,-33,3)+20*band(dx+28,1.2,1.6)
    g=mix(g,81+dry+40*fog(dx-38,3),sat((dx-30)/2))
    g+=87*band(dx-43.5,2.2,1.8)
    # Scraped lead in the long planes. Bright interruptions on the dark spine.
    g+=sat(.45+b*.43)*band(dx-40,3.5,3)*81
    g-=110*sat(wash(x/6,y/19,5)-.72)*band(dx+34,7.5,2.5)
    for seed,(x1,y1,x2,y2,w,light) in enumerate([
        (-15,187,-9,326,6,39),(13,244,-7,389,2,52),(-16,536,-14,686,4,35),
        (1,538,-8,683,2,32),(19,750,15,954,7,-41),(-22,1060,5,1179,5,33),
        (-15,1088,9,1176,3,39),(-13,1390,11,1672,6,-33),(-7,1505,-5,1622,3,48),
        (8,1914,-8,1739,4,60),(-19,1838,-5,1690,2,29),(-2,-179,1,-356,2,41)]):
        g+=light*swipe(x,y,x1,y1,x2,y2,w,30+seed)
    # Deliberately diverging rulers: a uniform 239 mm versus ever shorter intervals.
    # The large punched cuts break the silhouette. Smaller tooth marks are in ink.
    for side,major in [(-1,[-459,-340,-101,59,298,537,776,1015,1254,1493,1732,1971]),
                       (1,[-497,-252,68,405,695,963,1213,1451,1647,1831,2015])]:
        edge=45-side*x
        for k in range(len(major)-1):
            start,stop=major[k:k+2]
            count=10 if side<0 else 8
            f=(y-start)*count/(stop-start)
            j=np.rint(f)
            d=(f-j)*(stop-start)/count
            active=(y>=start)&(y<stop)
            big=(j==0)|(j==count);mid=(j==count/2)
            length=np.where(big,37 if side<0 else 34,np.where(mid,27,18))
            width=np.where(big,3.6,np.where(mid,2.35,1.85))
            fade=pulse(edge,3,length,1.4)*active
            g=mix(g,226+dry*.67,band(d+width+1.4,1.15,1.4)*fade)
            g=mix(g,19+dry*.39,band(d+grit*.45,width,1.35)*fade)
            if side==1:
                g+=71*band(edge-31,1.2,1.1)*band(d,1.75,1.2)*mid*active
        for c,w,dep in cuts[side]:
            # opposed planes of a V cut 
            d=y-c
            lower=d*.71-edge+dep
            gate=pulse(edge,-2,dep+4,3)*band(d,w+2,2)
            g=mix(g,19+dry*.35,sat((dep-edge+4-abs(d)*.68))*gate)
            g+=161*band(lower+5,2.2,2)*gate*sat(-d)
            g+=111*band(d*.70+edge-dep-3,1.7,2)*gate*sat(d)
            g+=46*fog(np.hypot(d,edge-dep-6),6)
    for yy in [357,1105,1560,-297]:
        g-=22*pulse(x,-31,20,2)*band(y-yy-.41*x,1.5,1)
    # the slant is an oblique chisel face 
    d=1855+(x+45)*145/90-y
    g-=52*band(d+b*1.5-38,2,2)
    g=mix(g,203+dry+24*wash(x/2,d/5,67)+31*sat(-x/35),sat((37-d+b*1.4)/3.1))
    g+=41*band(d,10,3)
    # two long side rails
    side=abs(x)-45
    g=mix(g,np.where(x>0,74,176)+dry+34*band(side-3,2,1)+65*band(side-10,2,1),sat(side+.4))
    for sign,notches in cuts.items():
        for c,w,dep in notches:
            g=mix(g,np.where(y>c,31,184)+dry,band(y-c,w,2)*sat(side+.5)*sat(sign*x))
    # Burnished forged sockets and proof stamp at both shoulders.
    shoulder=abs(y)-150
    collar=45+dry*.6+44*sat(-x/20)+34*fog(x-27,6)
    collar-=28*band(shoulder-15,5,2)
    collar+=133*band(shoulder-34,3,1.1)+82*band(shoulder-4,2,1.3)
    collar+=42*band(shoulder-43,2,1.2)
    g=mix(g,collar,sat(49-shoulder))
    g-=38*sat((67-shoulder)/22)*sat(shoulder-48)
    for yy in (242,-443):
        g=mix(g,62+dry*.61,band(x-2.5,27,5)*band(y-yy,45,8))
        g=seal(g,x-2.5,y-yy,20,213+dry)
    shoe=37+dry*.52+19*streak+37*fog(dx+32,8)
    shoe+=92*band(abs(dx)-38,2.8,1.7)+58*band(y+517,3,2)+71*band(y+586,2.4,2)
    shoe-=19*band(y+532,5,4)
    shoe=pin(shoe,x,y+551,11)
    g=mix(g,shoe,sat((-y-503)/2))
    g+=83*band(y+504,1.6,2)+23*band(y+509,1.5,1)
    g=np.where((col==0)&(V>425),np.where(V<466,40+dry*.71,225+dry*.65),g)
    # Grip atlas, cloth folded in opposing diagonals.
    t=(U-465)/40
    L=(V-8)*300/496
    grain3=grain(t*64,L)*.52
    g1=wrap(t,L,64,24)+grain3*.49
    g2=wrap(t,300-L,64,31)*.84+grain3
    strap=sat((L+24*t-63)/2)*sat((149-28*t-L)/2)+sat((L+37*t-247)/2)
    g1=mix(g1,g2,strap)
    g1-=24*band(L+t*24-61,3,2)
    g1+=52*band(L-t*23-12,2,1.6)*sat(grain3*.05+.4)
    g1+=31*band(abs(L-150)-143,3,2)
    return np.where(U>=461,g1,g)

def rule():
    body=Surface('sw-rule')
    # independent paths along the two arrises. The middle stays dead straight
    # even when the pitches and the lengths of the teeth disagree.
    rows=[]
    def row(y,outer=45,inner=(-25,30),d=11,end=6):
        rows.append([(x,y if type(y)!=list else y[j],dep) for j,(x,dep) in enumerate([(-outer,end),(inner[0],d),(inner[1],d),(outer,end)])])
    row(-600,40,(-30,30),9,6)
    row(-588,45,(-33,33))
    row(-516,45,(-33,33))
    row(-503)
    row(-199)
    row(-173,32,(-18,18),14,7)
    for y,r in [(-150,20),(-137,20),(-109,19),(98,19),(131,20),(150,20)]:
        row(y,r*.92388,(-r*.38268,r*.38268),r*.92388,r*.38268)
    row(173,32,(-18,18),14,7)
    row(199)
    for y in (650,1100,1550):row(y)
    row([1818,1850,1939,1963])
    row([1855,1887,1976,2000],45,(-25,30),7,6)
    def pair(p):
        x,y,d=p
        return [body.point((x,y,d)),body.point((x,y,-d))]
    grid=[[pair(p) for p in r] for r in rows]
    def uv(i,j,span,side=None):
        x,y,z=body.v[i]
        if span is None:
            return (465+40*j/3,8+(150-y)*496/300)
        low,high=spans[span]
        X=x
        if side is not None:
            X=side*(45+(12 if z<0 else 0))
        return (47+92*span+X*42/57,8+(high-y)*(408 if span==0 else 496)/(high-low))
    for a,b in zip(grid,grid[1:]):
        lo=body.v[a[0][0]][1];hi=body.v[b[0][0]][1]
        mid=(lo+hi)/2
        span=next((i for i,(l,h) in enumerate(spans) if l<=mid<=h),None)
        strips=[]
        for j in range(4):
            strip=[a[j]]
            if j==0 or j==3:
                side=-1 if j==0 else 1
                for yy,w,d in cuts[side]:
                    lo=body.v[a[j][0]][1];hi=body.v[b[j][0]][1]
                    if lo<yy<hi:
                        assert yy-w>=lo and yy+w<=hi,(lo,hi,yy)
                        strip.extend([pair((45*side,yy-w,6)),pair(((45-d)*side,yy,6)),pair((45*side,yy+w,6))])
            strip.append(b[j]);strips.append(strip)
        for j in [0,3]:
            side=-1 if j==0 else 1
            for u,v in zip(strips[j],strips[j][1:]):
                ids=u+v[::-1]
                if span==None:
                    tex=[(465+(0 if j==0 else 32)+(8 if body.v[k][2]<0 else 0),uv(k,j,None)[1]) for k in ids]
                else:
                    tex=[uv(k,j,span,side) for k in ids]
                body.poly(ids,tex)
        for j in range(3):
            left=strips[j];right=strips[j+1]
            for face in range(2):
                chain1=[p[face] for p in left];chain2=[p[face] for p in right]
                def ply(ids):
                    tex=[]
                    for k in ids:
                        J=j if k in chain1 else j+1
                        if span==None:
                            tex.append((465+8+(24*J/3),uv(k,J,span)[1]))
                        else:tex.append(uv(k,J,span))
                    body.poly(ids,tex)
                if len(chain1)==len(chain2):
                    ply([chain1[0],chain2[0],chain2[-1],chain1[-1]])
                else:
                    from mathutils.geometry import tessellate_polygon
                    border=chain1+chain2[::-1]
                    outline=[Vector((*body.v[k][:2],0)) for k in border]
                    for tri in tessellate_polygon([outline]):
                        ply([border[i if isinstance(i,int) else outline.index(i)] for i in tri])
    for row,offset in [(grid[0],446),(grid[-1],488)]:
        for a,b in zip(row,row[1:]):
            ids=a+b[::-1]
            body.poly(ids,[(47+body.v[k][0]*.82,offset+body.v[k][2]*1.24) for k in ids])
    mat=material('Washi_Rule',paint())
    obj=body.build(mat)
    glb('sw-rule',[obj],mat)
    return obj
