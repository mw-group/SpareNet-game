# Contoured plaques with pierced openings. Tessellate the top and back as single planes.
from mathutils.geometry import tessellate_polygon
def annulus(M,outer,hole,t,mapper):
    loops=[[Vector(M.v[i]) for i in r] for r in (outer,hole[::-1])]
    ids=outer+hole[::-1]
    for tri in tessellate_polygon(loops):
        face=[ids[i] for i in tri]
        M.face(face,t,[mapper(*M.v[i]) for i in face])
def plaque(M,outline,hole,thick,t,mapper,edge='brass',back=None,z=0):
    rings=[]
    for h in [z,z+thick]:
        a=M.ring((x,y,h) for x,y in outline)
        b=M.ring((x,y,h) for x,y in hole)
        if not back or h>z:annulus(M,a,b,t,mapper)
        else:annulus(M,a,b,*back)
        rings.append((a,b))
    for pair in zip(*rings):M.surface(*pair,edge)
    return rings
def oval(x,y,w,h,n,a=0):
    return [(x+w*cos(polar(i+a,n)),y+h*sin(polar(i+a,n))) for i in range(n)]
def trim_back(u,v):
    d=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
    return stipple(u,v,brown)*field(.75+.21*v+.12*wave(u+.12)+.1*wave(3*u+2*v))+field(8*bump(d-.04,.016))
tile('back',103,152,trim_back)
tile('plainbrass',86,120,lambda u,v:stipple(u,v,metal(.6*u+.13,v))*.88,1.6)
stamp('pear',126,194,(71,815,341,1237),(1,.96,.92))
M=Model('key',200)
curve=[(0,-90),(15,-87),(25,-79),(29,-66),(27,-49),(11,-8),(6,-2),(0,0)]
outline=curve+[(-x,y) for x,y in curve[-2:0:-1]]
plaque(M,outline,oval(0,-9.4,5.42,5.42,6),7,'pear',lambda x,y,z:(.5+x/58,1+y/90),back=('plainbrass',lambda x,y,z:(.5+x/58,1+y/90)))
# Pierced head and bit cut from the same blank
shape=[(-4,71),(-4,31),(-13,24),(-10,6),(9,5),(13,23),(3.6,31),(3.6,54),
       (14,54),(14,61),(9,61),(9,65.5),(14,65.5),(14,71)]
def keymetal(u,v):
    c=metal(u*.81+.26,v)*field(.92+.06*wave(4*u)-.18*bump(u-.5,.081)+.2*bump(u-.61,.043))
    for d in [.54,.59,.73,.79]:
        c+=field(48*bump(v-d,.02)-37*bump(v-d-.026,.013))
    return c
tile('bit',63,135,keymetal)
plaque(M,shape,oval(0,16.5,8,8,4,.5),6.4,'bit',lambda x,y,z:(.5+x/28,(y-5)/66))
def link(M,c,r,n=8,sides=3,thick=3,t='brass'):
    M.tube([(c[0],c[1]+r*cos(polar(i,n)),c[2]+r*sin(polar(i,n))) for i in range(n)],thick,sides,t,(1,0,0),loop=True,offset=.5)
M.v=[A([x,y,z+10*((y+90)/90 if y<=0 else (71-y)/66)]) for x,y,z in M.v]
link(M,(0,3.5,12.6),13,thick=2.75)
M.fit([0,160,0])

stamp('dial',178,178,(441,14,809,388),(.98,.96,.99))
stamp('relief',140,140,(850,817,1240,1235),(.94,1.014,1.107))
tile('bezel',147,37,lambda u,v:metal(u,v,silver)*field(.72+.23*v+.29*bump(v-.6,.06)-.39*bump(v-.75,.04)+.23*bump(v-.86,.03)) + field(12*wave(39*u)*bump(v-.36,.19)))
def braid(u,v):
    # Soft dark insets, curb links and a rolled end ferrule
    x=saw(4*u-.5)*2
    a=11*v
    y=saw(a)*2
    r=np.hypot(x-.21*y,y*.92)
    c=col([70,53,41])+field(31*bump(x,.72))
    c=mix(c,stop(r,[(.25,[117,94,73]),(.45,[202,176,133]),(.66,[234,212,181]),(.89,[153,129,106]),(1.02,[74,52,43])])*field(.88+.18*y-.14*x),band(r-.645,.38,.14))
    q=np.hypot((x+.11)*2,saw(a-.5)*3.6)
    c=mix(c,stop(q,[(0,silver),(.54,steel),(.71,cream),(.99,coal)]),band(q,.96,.13))
    c=mix(c,metal(u,v,silver)*field(.93-.23*wave(v*35)),band(v-.98,.029,.01))
    return c
tile('chain',83,214,braid,.68)
M=Model('watch',300)
# The two halves share the narrow rolled hinge at the left of the dial
hinge=[]
for side in (1,-1):
    def caserow(r,z):
        a=0 if side==1 else -.46
        return M.ring((23.5*side+x if side==1 else (x-23.5)*cos(a)-(z-4)*sin(a),y,z if side==1 else (x-23.5)*sin(a)+(z-4)*cos(a)+4) for x,y in oval(0,0,r,r,14))
    R=[caserow(19,0),caserow(21.8,5),caserow(20.5,9 if side==1 else 7.7)]
    j=10 if side==1 else 3
    M.surface(R[0],R[1],'bezel',0,.59,skip=[j])
    hinge.append([R[0][j],R[0][j+1],R[1][j+1],R[1][j]])
    M.surface(R[1],R[2],'bezel',.59,1,skip=[7] if side==1 else [])
    M.disc(R[0],'relief')
    M.disc(R[2],'dial' if side==1 else 'relief')
    if side==1:pin=[R[1][7],R[1][8],R[2][8],R[2][7]]
M.surface(hinge[0],nearest(M,*hinge),'bezel')
stem=M.tube([(17,24,6),(17,28.5,6)],3.8,4,'bezel',(0,0,1),offset=.5)
M.surface(nearest(M,stem[0],pin),stem[0],'bezel')

loop=M.tube([(17+7.8*cos(polar(i,9)),39.4+7.8*sin(polar(i,9)),6) for i in range(9)],3.14,3,'silver',(0,0,1),loop=True)
tail=M.tube([(30.8,42.5,6),(42,38,3),(52,24,3),(55,5,3),(51,-16,3),(39,-27,3),(21,-28,3)],3.36,4,'chain',(0,0,1),offset=.5)
M.disc(tail[-1],'silver')
def weld(shell):
    center=np.mean([M.v[i] for i in shell],axis=0)
    candidates=[f for f in M.faces if f[1]=='silver' and len(f[0])==4]
    a=min(candidates,key=lambda f:np.linalg.norm(center-np.mean([M.v[i] for i in f[0]],axis=0)))
    M.faces.remove(a);M.count-=2
    M.surface(shell,nearest(M,shell,list(a[0])),'bezel')
weld(stem[-1]);weld(tail[0])
M.fit([90,0,0])

# Spectacles. The rims have open centres so that the player always sees the table.
M=Model('glasses',250)
tile('wire',120,26,lambda u,v:metal(u,v,gold)*field(.88+.22*wave(v-.3)+.13*wave(4*u)) )
def rim(u,v):
    d=np.hypot(u-.5,v-.5)
    return metal(atan(v-.5,u-.5),v,gold)*field(.48+.84*bump(d-.464,.026))
tile('rings',72,72,rim)
for s in (-1,1):
    plaque(M,oval(s*37,0,31.5,30.5,10),oval(s*37,0,26.8,25.5,10),5,'rings',lambda x,y,z:(.5+(x-s*37)/63,.5+y/61),'wire')
ports=[]
for i in (0,40):
    k=2 if i==0 else 7
    f=[i+k,i+k+1,i+k+21,i+k+20]
    ports.append(f)
    M.faces=[face for face in M.faces if set(f)!=set(face[0])]
    M.count-=2
arc=[M.ring([(x,y+h,z) for h,z in [(-2.25,0),(2.25,0),(2.25,5),(-2.25,5)]]) for x,y in [(-3.6,7),(3.6,7)]]
M.loft([nearest(M,arc[0],ports[0])]+arc+[nearest(M,arc[-1],ports[1])],'brass')
def temples(u,v):
    c=mix(metal(u,v,gold),stipple(u,v,brown),np.clip((v-.64)*27,0,1))
    return c+field(43*bump(v-.641,.016)-28*bump(v-.59,.014)+29*bump(v-.09,.04))
tile('temple',54,95,temples)
M.tube([(-65,2,7.3),(-58,1,10),(34,-2,10),(50,-12,11)],3.38,4,'temple',ref=(0,0,1),cap='warm',offset=.5)
M.tube([(65,2,5.8),(66,4,16),(64,29,89),(60,39,115),(54,56,126)],3.5,4,'temple',ref=(1,0,0),cap='warm',offset=.5)
M.fit([140,0,0])

# Embossed door card, with the hanging pivot at the centre of the brass eyelet.
def doortag(u,v):
    c=255*(decal(u,v,(519,422,731,795))/255)**.548
    c=mix(c*col([.61,.74,.67]),c*col([1.05,.92,.72]),np.clip((c[:,:,0]-155)/47,0,1))
    return c*field(.98+.088*wave(.52*u+.52*v+.34))
tile('eye',142,266,doortag,.7)
M=Model('sign',100)
def rounded(w,h,r,n=3):
    return [(a*(w/2-r)+r*cos((j+i/n)*pi/2),b*(h/2-r)+r*sin((j+i/n)*pi/2)) for j,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for i in range(n+1)]
plaque(M,[(x,y-101.6) for x,y in rounded(100,240,15)],oval(.46,0,6.6,7.5,9),5.6,'eye',lambda x,y,z:(x/100+.5,(y+221.6)/240),'brass')
M.v=[A([x-.46,2.8-z,y]) for x,y,z in M.v]

# Silver frame, stepped sides and a folding leather easel on the reverse.
def portrait(u,v):
    x=u*300+59;y=396-v*388
    c=sample(art,x,y)
    inside=(x>113)&(x<304)&(y>69)&(y<344)
    p=sum(sample(art,x+dx,y+dy) for dx in (-2,0,2) for dy in (-2,0,2))/9.
    return mix(c*col([.89,.962,1.03]),p*col([.955,.967,1]),inside)
tile('portrait',228,303,portrait,.22)
def backframe(u,v):
    x=abs(u-.5);d=np.maximum(x*1.21,abs(v-.495))
    c=trim_back(u,v)
    c*=field(1-.47*bump(u-.51,.16)*bump(v-.42,.24))
    c+=field(26*bump(d-.326,.006)*band(saw(64*(u+v)),.32))
    c=mix(c,metal(u+.07*wave(v),v,steel),np.clip(120*(d-.347),0,1))
    return c
tile('easel',115,140,backframe)
M=Model('photo',200)
half=[(209,9),(236,16),(245,29),(255,34),(258,44),(311,44),(321,47),(326,56),(326,182),(337,186),(337,205),(346,210),(333,348),(340,351),(347,366),(353,371),(358,395),(302,395),(295,375),(209,375)]
contour=half+[(418-x,y) for x,y in half[-2:0:-1]]
def pos(x,y,t):
    return ((x-209)*.469,t*.485+(396-y)*.049,(395-y)*.466)
def frameuv(x,y):return ((x-59)/300,(396-y)/388)
F=[M.ring(pos(x,y,d) for x,y in contour) for d in (0,26)]
M.surface(*F,'bezel')
# Decompose at the opening with an inset step from frame to print
inside=[(111,67),(306,67),(306,346),(111,346)]
for k,(D,t) in enumerate([(inside,'portrait'),([(167,151),(251,151),(251,176),(167,176)],'easel')]):
    outer=F[k];inner=M.ring(pos(x,y,k*26) for x,y in D)
    uv=[frameuv(x,y) for x,y in contour+D[::-1]]
    ids=outer+inner[::-1]
    shape=[Vector((u,v,0)) for u,v in uv]
    for tri in tessellate_polygon([shape[:len(contour)],shape[len(contour):]]):
        M.face([ids[i] for i in tri],t,[uv[i] for i in tri])
    if k==0:
        step=M.ring(pos(x,y,8.8) for x,y in inside)
        M.surface(inner,step,'silver')
        M.face(step,'portrait',[frameuv(x,y) for x,y in D])
    else:
        end=M.ring([(-26,60,0),(26,60,0),(26,51,0),(-26,51,0)])
        M.surface(inner,end,'back');M.disc(end,'leather')
M.fit([140,60,180])

# Softly rolled open travel wallet
def hide(u,v):
    x=abs(u-.436)
    d=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))
    c=trim_back(u,v)*field(.92+.16*wave(u+.08)-.45*bump(x,.029))
    c+=field(27*bump(d-.032,.007)*band(saw(45*u+30*v),.32))
    return c
tile('hide',170,105,hide)
tile('ticket',295,188,lambda u,v:decal(u,v,(9,456,409,769))*col([.94,.97,.99])*field(.97+.1*wave(v-.6)+.07*wave(u+.2)-.15*bump(u-.433,.023)),.31)
M=Model('ticket',150)
# Seven transverse profiles describe each cover and the pinched spine
rows=[]
for x,d,h in [(-80,7,4),(-75,1,3),(-65,0,2),(-26,0,1),(-15,0,3),(-10,4,0),(-4,0,4),(8,0,2),(66,0,4),(76,2,5),(80,8,6)]:
    y=50-d
    rows.append(M.ring([(x,-y+3,h),(x,y-3,h),(x,y,h+3),(x,y-1,h+9),(x,-y+1,h+9),(x,-y,h+3)]))
for i,(r,s) in enumerate(zip(rows,rows[1:])):
    for j in range(6):
        f=[r[j],s[j],s[(j+1)%6],r[(j+1)%6]]
        if j in (0,3):M.flat(f,'ticket' if j==3 else 'hide',bounds=(-80,-49,160,98))
        else:M.face(f,'leather',[(i/10,.2),((i+1)/10,.2),((i+1)/10,.88),(i/10,.88)])
M.disc(rows[0],'leather');M.disc(rows[-1],'leather')
M.fit([160,100,0])

# Fanned score. Cut each common interface along the intersections of the pages,
# preserving just the exposed paper and the four visible edges of every leaf.
def music(u,v):
    c=decal(u,v,(850,12,1243,400))*col([1,.98,.96])
    s=v-.491-.025*u
    c*=field(.98+.034*wave(u*2+v)-.25*bump(s+.05,.037)-.28*bump(u-.53,.133)*bump(v-.49,.19))
    r=stipple(u,v,rose)*field(.87+.11*wave(u*3+.22)+.14*wave(8*s))
    r+=field(24*bump(abs(s)-.041,.006)-37*bump(abs(s)-.05,.008))
    return mix(c,r,band(s,.054))
tile('score',276,197,music,.6)
tile('page',156,105,lambda u,v:decal(u,v,(854,14,1238,398))*col([.83,.82,.8]),.58)
tile('paperedge',57,19,lambda u,v:cream*field(.68+.23*v+.06*wave(u*4)))
tile('bow',93,116,lambda u,v:rose*field(.87+.25*wave(u*2+.15*v)+.16*wave(u*4-.21*v)+.12*wave(v*2)-.35*bump(v,.14)-.33*bump(v-1,.12))+field(33*bump(saw(u*2+.09),.05)))
M=Model('score',200)
def page(angle):
    a=angle*pi/180
    return A([[-132,-92],[132,-92],[132,92],[-132,92]])@A([[cos(a),sin(a)],[-sin(a),cos(a)]])
L=[page(7),page(0),page(-7)]
def cross(u,v):return u[0]*v[1]-u[1]*v[0]
def mapuv(p,a):
    o=a[0];x=a[1]-o;y=a[3]-o
    return (np.dot(p-o,x)/np.dot(x,x),np.dot(p-o,y)/np.dot(y,y))
def pagepoint(p,z):return M.pt((p[0],p[1],z))
low=[[pagepoint(p,0)] for p in L[0]]
M.face([i[0] for i in low],'page',[(0,0),(1,0),(1,1),(0,1)])
for k,a in enumerate(L):
    z=4.35*(k+1);high=[[pagepoint(p,z)] for p in a]
    if k<2:
        b=L[k+1]
        new=[[pagepoint(p,z)] for p in b]
        for i in range(4):
            p=a[i];u=a[(i+1)%4]-p
            for j in range(4):
                q=b[j];v=b[(j+1)%4]-q
                t=cross(q-p,v)/cross(u,v);s=cross(q-p,u)/cross(u,v)
                if 0<t<1 and 0<s<1:
                    point=pagepoint(p+t*u,z)
                    high[i].append(point);new[j].append(point)
        for poly,rows in [(a,high),(b,new)]:
            for i,row in enumerate(rows):
                row.sort(key=lambda ind:np.linalg.norm(M.v[ind][:2]-poly[i]))
            for i in range(4):
                f=[rows[i-1][-1],rows[i][0],rows[i][1]]
                M.face(f,'page',[mapuv(M.v[ix][:2],poly) for ix in f])
    else:M.face([row[0] for row in high],'score',[(0,0),(1,0),(1,1),(0,1)])
    for i in range(4):
        j=(i+1)%4
        f=low[i]+[low[j][0],high[j][0]]+high[i][::-1]
        M.face(f,'paperedge',[(np.linalg.norm(M.v[ix][:2]-a[i])/np.linalg.norm(a[j]-a[i]),(M.v[ix][2]-z)/4.35+1) for ix in f])
    low=new
bow_start=len(M.v)
ends=[]
for s in (-1,1):
    # Loops rise and sweep back into the gathered centre
    rows=[]
    for x,y,z,w,h in [(10.2,0,28,7,2.8),(41,8,37,14,3.6),(52,10,28,14,3.6),(42,8,18,14,3),(10.2,0,18,7,2.6)]:
        rot={28:0 if x<11 else pi/2,37:.29,18:pi if x<11 else 2.83}[z]
        rows.append(M.ring([(s*(x+t*sin(rot)),y+f*w,z+t*cos(rot)) for f,t in [(-1,-h),(-1,h),(1,h),(1,-h)]]))
    M.loft(rows,'bow')
    a,b=rows[-1],rows[0]
    ends.append([[a[1],a[2]],[a[0],a[3]],[b[0],b[3]],[b[1],b[2]]])
    M.surface(ends[-1][1],ends[-1][2],'bow',.4,.68,closed=False)
for i in [0,3]:
    M.surface(ends[0][i],ends[1][i],'bow',.21,.8,closed=False)
M.loft([[left[1],right[1]] for left,right in zip(*ends)],'bow',closed=False)
center=[M.pt((0,-9,z)) for z in [15.4,21.9]]
M.loft([[left[0],right[0]] for left,right in list(zip(*ends))[2:]],'bow',closed=False)
quad=[ends[0][1][0],center[1],ends[1][1][0],ends[1][2][0],ends[0][2][0]]
M.flat(quad,'bow',(0,2))
M.face([ends[0][0][0],center[0],ends[1][0][0]],'silk',[(0,0),(.5,1),(1,0)])
# Replace the upper edge of the existing bottom face with the triangular gusset
for i,s in enumerate([-1,1]):
    side=ends[i]
    tail=[[center[0],side[0][0],side[1][0],center[1]]]
    for x,y,z,w in [(20,-36,18,10),(45,-75 if s<0 else -58,17,13)]:
        tail.append(M.ring([(s*(x-w),y-2,z-2.6),(s*(x+w),y+5,z-2.6),(s*(x+w),y+5,z+2.6),(s*(x-w),y-2,z+2.6)]))
    M.loft(tail,'bow')
    M.disc(tail[-1],'silk')
for point in M.v[bow_start:]:point[2]-=1.23
M.fit([300,220,0])
