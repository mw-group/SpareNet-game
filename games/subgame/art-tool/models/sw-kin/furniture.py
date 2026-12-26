from model import *
def table():
    m=Surface('table')
    # linen. Turn the edge over softly before the long drop.
    top=(209,393,114,114)
    linen=(353,271,154,112)
    for k in range(3):
        row=[]
        for j in range(18):
            t=pi*j/9
            r=[493,500+5*sin(7*t),503+26*cos(7*t+.6)+12*cos(5*t)][k]
            z=[740,703+9*cos(6*t),67+26*sin(5*t+.2)+21*sin(7*t)+7*cos(2*t)][k]
            row.append(m.add([r*sin(t),-r*cos(t),z]))
        if k==0:rim=row;holes=[]
        else:
            for j in range(0,18,6):
                m.sew(loop(prev)[j:j+7],loop(row)[j:j+7],strip(linen,0 if k==1 else .08,6),strip(linen,.08 if k==1 else 1,6))
        prev=row
    for i in range(6):
        r=rot(Z,pi*i/3)
        def place(x,y,z):return m.add(r@V(x,y,z))
        # rim bevel and shadow are fired onto the plate
        base=[];plate=[]
        for j in range(10):
            t=j*pi/5
            if j<3:base.append(place(75*sin(j*2*pi/3),-338-75*cos(j*2*pi/3),740))
            plate.append(place(118*sin(t),-338-118*cos(t),762))
        m.band(base,plate,(333,485,82,21),1,0)
        m.face(plate,radial_uv((333,393,82,82),10))
        # Earthenware cup. Replace one bay with the hollow ear.
        ox,oy=110,-191
        def vertex(w,d,h):return place(ox-.5*w-.866*d,oy+.866*w-.5*d,740+h)
        def hoop(rad,z,n):return [vertex(rad*cos(2*(j-.5)*pi/n),rad*sin(2*(j-.5)*pi/n),z) for j in range(n)]
        bottom=hoop(36,0,5);lip=hoop(47,93,7)
        holes.extend([base,bottom])
        cup=(459,189,48,31)
        m.sew(loop(bottom)[1:],loop(lip)[1:],strip(cup,1,4),strip(cup,0,6))
        m.face(lip,radial_uv((459,230,48,31),7))
        # relief on the side. Bind the inner and outer curves to shared vertices.
        low=[vertex(32,y,20) for y in (-19,19)]
        high=[vertex(42,y,73) for y in (-17,17)]
        def bridge(s1,s2,v1,v2):
            m.sew(s1,s2,strip(cup,v1,1),strip(cup,v2,1))
        bridge(low,high,.78,.215)
        outside=[bottom[:2],[vertex(77,y,19) for y in (-11,11)],[vertex(81,y,82) for y in (-11,11)],lip[:2]]
        inside=[low,[vertex(62,y,34) for y in (-9,9)],[vertex(64,y,65) for y in (-9,9)],high]
        for j in range(3):
            def section(h):
                a,b=outside[h];c,d=inside[h]
                return [a,b,d,c]
            m.band(section(j),section(j+1),cup,1-j/3,1-(j+1)/3)
        # split the two neighbouring panels along the handle roots
        for j,adj in [(0,7),(1,2)]:
            # sew two previously coincident straight edge paths by adding the two root segments
            for h in range(len(m.f)):
                tri=m.f[h]
                if bottom[j] in tri and lip[j] in tri:
                    k=tri.index(bottom[j]);l=tri.index(lip[j])
                    u,v=map(np.array,(m.uv[h][k],m.uv[h][l]))
                    ls=[bottom[j],low[j],high[j],lip[j]]
                    for seg in [2,1,0]:
                        tr=tri.copy();uv=m.uv[h].copy();tr[k],tr[l]=ls[seg:seg+2]
                        uv[k],uv[l]=[tuple(u*(1-q)+v*q) for q in (0,.215,.785,1)[seg:seg+2]]
                        if seg:m.face(tr,uv)
                        else:m.f[h]=tr;m.uv[h]=uv
                    break
    # Cut away the linen under the foot of each cup and plate.
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    paths=[rim]+holes;ids=sum(paths,[])
    pts=[Vector(m.v[i][:2]) for i in ids]
    edges=[(ids.index(i),ids.index(j)) for path in paths for i,j in zip(path,loop(path)[1:])]
    _,_,tris,vertmap,_,_=delaunay_2d_cdt(pts,edges,[],0,.000001)
    for face in tris:
        face=[ids[vertmap[j][0]] for j in face]
        if any(set(face)<=set(h) for h in holes):continue
        m.face(face,[(266+113*m.v[j][0],450-113*m.v[j][1]) for j in face])
    return m
def chair():
    # One mortised frame. The legs grow directly into the seat's corner cells.
    m=Surface('chair')
    def add(x,y,z):
        return m.add(rot(Z,pi+pi/6)@V(x,y+767,z))
    wood=(357,189,92,72)
    def grid(z):
        return [[add(x*(1-.076*y/191),y,z) for x in (-197,-151,151,197)] for y in (-193,-148,148,193)]
    b=grid(386);t=grid(433)
    def cell(g,x,y):return [g[y][x],g[y][x+1],g[y+1][x+1],g[y+1][x]]
    def plank(g,x,y):
        def uv(a,b):return (357+[0,10,82,92][a],189+[0,9,63,72][b])
        m.face(cell(g,x,y),[uv(x,y),uv(x+1,y),uv(x+1,y+1),uv(x,y+1)])
    for x in range(3):
        for y in range(3):
            if x==1 or y==1:plank(b,x,y)
            if x==1 or y!=2:plank(t,x,y)
    def outer(g):return g[0]+[g[j][3] for j in (1,2)]+g[3][::-1]+[g[j][0] for j in (2,1)]
    for j in range(0,12,3):
        m.sew(loop(outer(b))[j:j+4],loop(outer(t))[j:j+4],strip(wood,.33,3,[0,.102,.898,1]),strip(wood,0,3,[0,.102,.898,1]))
    posts=[]
    for x in [0,2]:
        s=x-1
        for y in [0,2]:
            def box(w,d,h,p,q):return [add(s*w+u*p,(y-1)*d+l*q,h) for u,l in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            foot=box(193 if y==0 else 175,195,0,16,17)
            m.face(foot,radial_uv(wood,4,.13))
            m.band(foot,cell(b,x,y),wood,1,.01)
        post=box(167,194,682,24,21);crest=box(173,198,766,27,20)
        m.band(cell(t,x,2),post,wood,1,.02)
        m.band(post,crest,wood,.95,.1,skip=[1 if s<0 else 3])
        m.face(crest,radial_uv(wood,4,.35))
        posts.append((post,crest))
    prev=[posts[0][0][1],posts[0][0][2],posts[0][1][2],posts[0][1][1]]
    end=[posts[1][0][0],posts[1][0][3],posts[1][1][3],posts[1][1][0]]
    center=[add(0,d,h) for d,h in [(182,703),(224,703),(227,795),(187,795)]]
    for j,row in enumerate([center,end]):
        m.band(prev,row,wood,j*.5,(j+1)*.5)
        prev=row
    return m
