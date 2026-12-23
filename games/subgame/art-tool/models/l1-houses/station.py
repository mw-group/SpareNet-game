def posts():
    for side in (-1,1):
        x=side*4.6;y=-3.6
        for i,(z,r) in enumerate([(-.1,.158),(.231,.159),(.329,.107),(.482,.091),(1.982,.078),(2.196,.11),(2.319,.092),(2.406,.161),(2.496,.216),(2.55,.144),(2.85,.2),(3.01,.125),(3.04,.236),(3.182,.076)]):
            P=[(x+r*sin(pi*j/3),y-r*cos(pi*j/3),z) for j in range(6)]
            if i:
                for j in range(6):
                    q=[P[j-1],P[j],old[j],old[j-1]]
                    if i==10:quad(q,'window',.383,.239,.218,.522,1)
                    elif i==11:quad(q,'window',.417,.531,.168,.124,1)
                    elif i in (1,2):quad(q,'stone',.421+j*.063,.027,.066,.233)
                    elif i in (4,5):
                        quad([q[1],q[2],q[3],q[0]],'beam',0,j%3*.24+.06,.92,.202)
                    elif i in (8,13):quad(q,'cap2',j%4*.25,.91,.24,-.745)
                    elif i in (3,6):quad(q,'wheat',.33,.05,.48,.58)
                    else:quad(q,'dark',.106*j,.182,.1,.715)
            old=P
        capxy(P,'wheat')
def mail():
    # The rear mounting tenon fits a slot below the lintel
    x0,z0=1.9,3.35
    def rim(w,h,b,d):
        return [(x0+x,-d,z0+z) for x,z in geomring(0,0,w,h,b)]
    a=rim(.999,.624,.109,3.234);b=rim(1.032,.639,.109,3.336);c=rim(.961,.579,.086,3.398)
    band(a,b,'beam',loop=True);band(b,c,'wheat',.32,.36,True,.567)
    def at(p):return tex(p,'letter',.5+(p[0]-x0)/1.923,.5-(p[2]-z0)/1.159)
    prev=None
    for r,d in [(.234,3.398),(.223,3.467),(.154,3.498)]:
        row=[]
        for i in range(12):
            ang=2*pi*i/12
            p=(x0+cos(ang)*r,-d,3.3+sin(ang)*r)
            row.append(tex(p,'letter',.5+cos(ang)*r*.645,.523-sin(ang)*r*.998))
        if prev:bridge(prev,row,True)
        else:fill(list(map(at,c)),[list(map(at,raw(row)))])
        prev=row
    fill(row)
    for i,(x,z) in enumerate([(.776,2.925)]):
        r=[(1.9+f,-3.234,h) for f,h in rect2(0,2.885,.698,.079)]
        q=[(1.9+f,-D,h) for f,h in rect2(0,2.805,.712,.068)]
        band(r,q,'dark',loop=True)
        fill([tex(p,'plank',.5+(p[0]-x0)*.49,.5-(p[2]-z0)*.789) for p in a],[[tex(p,'plank',.5+(p[0]-x0)*.49,.5-(p[2]-z0)*.789) for p in r]])
    return q
def vane(a,b):
    # A brass pin rises from the unbroken tiled ridge into a folded, gilded swallow
    x=(a[3][0]+b[3][0])*.5
    base=(a[3][2]+b[3][2])*.5
    lower=[a[2],b[2],b[3],b[4],a[4],a[3]]
    for z,w,d in [(base+.116,.163,.137),(base+.204,.077,.074),(6.528,.077,.074)]:
        loop=[(x+u*w,v*d,z) for u,v in [(-1,-1),(1,-1),(1.27,0),(1,1),(-1,1),(-1.27,0)]]
        band(lower,loop,'wheat',loop=True,span=.64)
        lower=loop
    def gold(p,t=0):
        return tex(p,'letter',.067+(p[0]-x+.67)*.171,.08+t*.21+.38*(6.934-p[2]))
    # long flat tail and two folded wings
    left=(x-.68,0,6.655);beak=(x+.658,0,6.735)
    front=(x+.303,0,6.673)
    for s in (-1,1):
        root=lower[:3]+[lower[-1]] if s==-1 else [lower[4],lower[3],lower[2],lower[-1]]
        tail=(x-.558,s*.129,6.76)
        wing=(x-.219,s*.351,6.947); joint=(x+.223,s*.139,6.746)
        nape=(x+.292,s*.079,6.85)
        for q,t in [([root[3],root[0],tail,left],.92),([root[0],root[1],joint,tail],.74),([root[1],root[2],beak,joint],.49),([tail,joint,wing],.29),([wing,joint,front],.08),([joint,nape,front],.34),([joint,beak,nape],.06),([tail,wing,front],.88),([left,tail,front],.53),([front,nape,beak],.15)]:
            face([gold(p,t) for p in q])
