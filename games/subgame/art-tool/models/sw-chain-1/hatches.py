from forge import *

def outline(cx,half,r,y,far=False,rounded=False):
    pts=[]
    for a,b in [(1,-1),(1,1),(-1,1),(-1,-1)]:
        if far: pts.append((cx+a*half,y,.8+b*half));continue
        for i in range(3 if rounded else 2):
            angle=pi/2*(i/(2 if rounded else 1))
            if a*b==-1:angle=pi/2-angle
            pts.append((cx+a*(half-r+r*cos(angle)),y,.8+b*(half-r+r*sin(angle))))
    return pts

def hatch(m):
    # Through-bore at the exact clear opening, iron leaves its sill clear.
    def loop(r,y):
        return outline(0,r,.145 if r>.7 else .079,y,m.far,not m.far)
    f=loop(.8,-.09 if m.far else -.064)
    g=loop(.62,-.09 if m.far else -.064)
    a=loop(.80,.10)
    b=loop(.62,.10)
    def inlay(ps,bolt=True):
        horizontal=abs(ps[0][0]-ps[1][0])>abs(ps[0][2]-ps[1][2])
        coords=[]
        for x,y,z in ps:
            u,v=(x,z-.8) if horizontal else (z-.8,x)
            coords.append((.5+u*.38,.02+(.8-abs(v))*5.28))
        m.f(ps,'stud' if bolt else 'black',coords)
    for i in range(len(f)):
        long=m.far or i%3==2
        if long:inlay(band(a,b,i))
        else:m.strip(band(a,b,i),'oxide',.5,.12,189,i%2)
        for u,v,t in [(f,a,'black'),(g,b,'oxide')]:
            pts=band(u,v,i)
            m.strip(pts, t if not long or t=='black' else 'rust',.47,.24,199,i%2)
        if m.far or i not in [2,8]:
            ps=band(f,g,i)
            if long:inlay(ps)
            else:m.strip(ps,'rail2',.33,.11,219,i%2)
            continue
        k=1 if i==2 else -1
        A,B=rim(f,i);C,D=rim(g,i)
        # Portion of outer and inner front edges bounded by the two corner bevels
        if A[2]>B[2]: A,B,C,D=B,A,D,C
        spans=[(.711,.889)] if k==1 else [(.335,.525),(1.075,1.265)]
        bands=[(A,C)]
        for z0,z1 in spans:
            for z in (z0,z1):bands.append(((k*.8,-.064,z),(k*.62,-.064,z)))
        bands.append((B,D))
        for j,((L,R),(U,V)) in enumerate(zip(bands,bands[1:])):
            q=[L,R,V,U]
            if not j%2:
                inlay([U,L,R,V],False)
                continue
            if k==-1:
                # Rolled hinge knuckle and bright flat leaf
                h=[(-.787,-.1,L[2]+.016),(-.637,-.1,L[2]+.016),(-.637,-.1,U[2]-.016),(-.787,-.1,U[2]-.016)]
                m.f(h,'step0',rect(.016,.04,.16,.92))
                for e in range(4):
                    m.strip(band(h,q,e),['black','iron','rail','oxide'][e],.08,.14,370)
            else:
                h=[(.788,-.084,L[2]+.019),(.631,-.083,L[2]+.019),(.631,-.083,U[2]-.019),(.788,-.084,U[2]-.019)]
                bolt=[(.793,-.1,.76),(.647,-.1,.76),(.647,-.1,.84),(.793,-.1,.84)]
                for e in range(4):
                    m.strip(band(q,h,e),'oxide',.42,.08,292)
                    m.strip(band(h,bolt,e),'black' if e!=2 else 'iron',.58,.4,342)
                m.f(bolt,'iron',rect(.11,.05,.464,.42))
    # Surface splits have to be carried through to the adjoining surfaces.
    if not m.far:
        for x in [-.8,-.62,.62,.8]:
            for j,face in enumerate(m.faces):
                ps=[m.verts[v] for v in face]
                if len(ps)!=4 or any(abs(p[0]-x)>1e-5 for p in ps):continue
                if ps[0][1]!=-.064 or ps[1][1]!=-.064 or ps[2][1]!=.1 or abs(ps[0][2]-ps[1][2])<1:continue
                cuts=[.335,.525,1.075,1.265] if x<0 else [.711,.889]
                if ps[0][2]>ps[1][2]:cuts.reverse()
                uv=m.tex[j]
                m.faces[j]=[face[0]]+[m.vertex((x,-.064,z)) for z in cuts]+face[1:]
                m.tex[j]=[uv[0]]+[lerp(uv[0],uv[1],(z-ps[0][2])/(ps[1][2]-ps[0][2])) for z in cuts]+uv[1:]
                break

def leaf(m):
    a=outline(.62,.62,.083,-.030,m.far)
    b=outline(.62,.62,.083,.05,m.far)
    def plate(points,back=False):
        m.plane(points,'gasket' if back else 'lid',0,2,1.24 if back else 0,0 if back else 1.24,1.42,.18)
    plate(b,True)
    for i in range(len(a)):
        m.strip(band(a,b,i),'rail2' if i%2==0 else 'black',.35,.62,260)
    if m.far:
        bosses=[(.44,-.05,.675),(.8,-.05,.675),(.62,-.05,.99)]
        m.f(bosses,'step0',[(.002,.92),(.11,.92),(.057,.017)])
        for seq in ([a[0],a[1],bosses[1]],[a[1],a[2],bosses[2]],[a[2],a[3],bosses[0]],[a[3],a[0],bosses[0]],[bosses[0],bosses[1],a[0]],[bosses[1],bosses[2],a[1]],[bosses[2],bosses[0],a[2]]):
            plate(seq)
        return
    def ring(radius,y):
        return [(.62+radius*cos(2*pi*(j-1.5)/8),y,.80+radius*sin(2*pi*(j-1.5)/8)) for j in range(8)]
    c=ring(.192,-.030)
    d=ring(.158,-.05)
    e=ring(.103,-.049)
    g=ring(.082,-.029)
    g[7]=g[6]
    for j in range(8):
        plate(band(a,c,j))
        for p,q,t in [(c,d,'black'),(d,e,'iron'),(e,g,'oxide')]:
            if q==g and j==6:m.f([e[j],e[7],g[j]],t,[(.4,.4),(.52,.4),(.46,.52)])
            else:m.strip(band(p,q,j),t,j/8,(j*3%8)/8,487)
    # Octagonal inset of the grip, close centre using a single fan.
    g=g[:7]
    m.f(g,'oxide',[(.49+(x-.62)*1.5,.63+(z-.8)*2.35) for x,y,z in g])

