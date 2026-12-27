"""Stage dressing for the two scale tests. All the props are instanced from disk."""
from proof import *
from math import pi
paper=(244,237,226)
swatches=dict(plate=(9,9,246,244),iron=(35,33,215,208),door=(267,10,502,245),dark=(265,897,491,1010),pale=(10,893,240,1009),
              work=(13,267,499,341),rail=(12,650,496,676),band=(10,554,499,581),salt=(14,600,498,631),
              seam=(13,699,495,726),tread=(12,458,498,532),bare=(302,28,489,208),rope=(535,248,554,402),
              head=(13,278,60,327),stripe=(12,793,498,821),black=(35,702,250,724),heel=(55,841,402,869))
def face(pts,tex='iron',fade=0,turn=0):
    if isinstance(tex,str):tex=swatches[tex]
    if len(tex)==4:
        u,v,r,t=tex
        st=np.roll([(u,v),(r,v),(r,t),(u,t)],turn,axis=0)
    for i in range(1,len(pts)-1):
        ids=[0,i,i+1]
        scene.append((np.array(pts)[ids],st[ids] if len(tex)==4 else tex,fade))
def model(k,x,y,z,angle=0):
    c=cos(angle);s=sin(angle)
    for p,u in load('sw-'+k):
        scene.append((p@np.array([[c,s,0],[-s,c,0],[0,0,1]])+[x,y,z],u))
def beam(a,b,w,d,tex='band',top='stripe',side='dark',fade=0,cap='head',roll=0):
    a,b=np.array(a),np.array(b)
    dr=normalize(b-a)
    axis=[0,0,1] if abs(dr[2])<.98 else [0,1,0]
    ex=normalize(np.cross(dr,axis))
    ey=np.cross(ex,dr)
    f=ex*cos(roll)+ey*sin(roll)
    g=ey*cos(roll)-ex*sin(roll)
    pts=[[p+f*q*w/2+g*r*d/2 for q,r in [(1,1),(-1,1),(-1,-1),(1,-1)]] for p in (a,b)]
    for j,m in enumerate((top,side,side,tex)):
        k=(j+1)%4
        face([pts[0][j],pts[1][j],pts[1][k],pts[0][k]],m,fade,0 if j!=3 else 2)
    for f in pts:face(f,cap,fade)
def floor(x0,y0,x1,y1,z,unit=1.25,fade=.34):
    nx=max(1,round((x1-x0)/unit));ny=max(1,round((y1-y0)/unit))
    X=np.linspace(x0,x1,nx+1);Y=np.linspace(y0,y1,ny+1)
    for j,(a,b) in enumerate(zip(X,X[1:])):
        for i,(c,d) in enumerate(zip(Y,Y[1:])):
            face([(a,d,z),(b,d,z),(b,c,z),(a,c,z)],'plate',fade+(.024 if (i+j)%3 else -.011),((i*3+j)%2)*2)
    for a,b in [((x0,y0,z-.112),(x1,y0,z-.112)),((x1,y0,z-.112),(x1,y1,z-.112)),((x1,y1,z-.112),(x0,y1,z-.112)),((x0,y1,z-.112),(x0,y0,z-.112))]:
        beam(a,b,.075,.216,'work','stripe','tread',max(0,fade-.32))
def railing(a,b,z,wash=0,interval=1.25):
    n=max(1,round(np.linalg.norm(np.subtract(a,b))/interval))
    path=np.linspace(a,b,n+1)
    for x,y in path:
        beam((x,y,z),(x,y,z+.95),.108,.105,'seam','band','dark',wash)
        beam((x,y,z),(x,y,z+.13),.172,.165,'tread','work','iron',wash)
    for c,d in zip(path,path[1:]):
        for h in (.45,.879):beam((*c,z+h),(*d,z+h),.064,.064,'seam','stripe','rail',wash)
def link(center,radius,section,length,turn,fade=.68,hatch=True):
    # A stadium path with chamfered oval stock, in the vertical plane.
    x,y,z=center
    a=np.array([cos(turn),sin(turn),0])
    b=np.array([sin(turn),-cos(turn),0])
    h=np.array([0,0,1])
    pts=[]
    for v in (1,-1):
        for t in np.linspace(0,pi,19):
            n=v*(a*cos(t)+h*sin(t))
            p=radius*n+v*h*length
            pts.append((p,n))
        for t in np.linspace(1,-1,max(2,round(length*4)))[1:-1]:
            pts.append((-v*radius*a+t*v*h*length,-v*a))
    def section_at(p,n):
        return [center+p+section*(n*cos(t)+b*sin(t)) for t in np.arange(12)*(pi/6)+pi/12]
    rings=[section_at(p,n) for p,n in pts]
    for i,f in enumerate(rings):
        g=rings[(i+1)%len(rings)]
        for j,t in enumerate(['iron','tread','bare','iron','dark','heel','bare','dark','iron','bare','tread','bare']):
            q=(j+1)%12
            if j==2 and i%5==2:t='door'
            if j in (3,9) and i%4==1:t='salt'
            if j==1 and i%6==1:t='stripe'
            face([f[j],g[j],g[q],f[q]],t,fade+(.045 if j==2 else 0),i%2*2)
    if not hatch:return
    for s in [-1,1]:
        for off in [-length*.66,length*.47]:
            c=center+a*radius*s+b*section*.969+h*off
            width=section*.29;height=width*1.47
            corners=[c+a*u*width+h*v*height for u,v in [(-1,1),(1,1),(1,-1),(-1,-1)]]
            face(corners,'dark',fade-.02)
            for i,p in enumerate(corners):
                beam(p,corners[i-1],width*.29,width*.29,'work','stripe','work',fade)
            beam(c-a*width*1.56-h*(height+.08),c+a*width*1.56-h*(height+.08),.43,.154,'band','rail','band',fade)
def cable(a,b,r):
    v=normalize(np.subtract(b,a));u=normalize(np.cross(v,[0,0,1]));w=np.cross(v,u)
    d=np.linalg.norm(np.subtract(b,a))
    for i in range(6):
        ds=[(cos(j*pi/3)*u+sin(j*pi/3)*w)*r for j in [i,i+1]]
        for p,q in zip(np.linspace(a,b,round(d*2)),np.linspace(a,b,round(d*2))[1:]):
            face([p+ds[0],p+ds[1],q+ds[1],q+ds[0]],['rope','rope','dark','heel','seam','bare'][i])
def contact(x,y,z,rx,ry,tone=(79,71,66)):
    points=[(x+rx*cos(i*pi/9),y+ry*sin(i*pi/9),z+.003) for i in range(18)]
    face(points,tone)
def man(x,y,z,cam):
    # A plain cut silhouette in a travel coat. All drawing coordinates are metres.
    a=normalize(np.array([y-cam[0][1],cam[0][0]-x,0]))
    ink=(30,28,26)
    def part(seq):
        pts=np.array([np.array((x,y,z+v))+a*u for u,v in seq])
        # monotone ribbons, top to bottom
        for j in range(0,len(pts)-3,2):face(pts[[j,j+1,j+3,j+2]],ink)
    def slices(seq):part([(x,h) for h,l,r in seq for x in (l,r)])
    contact(x,y,z,.37,.134,(81,73,68))
    slices([(1.8,-.029,-.015),(1.776,-.099,.091),(1.72,-.117,.119),(1.653,-.106,.098),(1.587,-.081,.087),(1.54,-.053,.06),(1.495,-.071,.078)])
    for u,h,dx,dz in [(-.067,1.775,-.079,-.081),(-.086,1.739,-.057,-.104),(.067,1.764,.085,-.036),(.08,1.749,.062,-.086),(.081,1.686,.042,-.071),(-.055,1.754,-.062,.031),(.009,1.77,.076,.022)]:
        face([(x+a[0]*p,y+a[1]*p,z+q) for p,q in [(u-.026,h),(u+dx,h+dz),(u+.043,h-.045)]],ink)
    slices([(1.559,-.114,.11),(1.53,-.155,.15),(1.499,-.162,.14),(1.44,-.26,.246),(1.372,-.285,.277),(1.31,-.218,.212),(1.13,-.159,.147),(1.045,-.153,.141),(1.014,-.174,.156),(.94,-.185,.18),(.836,-.234,.203),(.8,-.185,.159)])
    for s in (-1,1):
        def arm(rows):slices([(h,s*u-r,s*u+r) for h,u,r in rows])
        arm([(1.449,.222,.037),(1.384,.242,.061),(1.324,.256,.068),(1.285,.263,.047),(1.153,.288,.046),(1.10,.284,.051),(1.025,.272,.047),(.978,.266,.041),(.965,.271,.029),(.929,.264,.042),(.861,.259,.034),(.839,.25,.018)])
        arm([(.889,.088,.089),(.793,.097,.084),(.637,.121,.068),(.564,.116,.054),(.505,.124,.073),(.467,.12,.057),(.442,.12,.071),(.372,.123,.067),(.188,.129,.045),(.113,.13,.054),(.067,.145,.069),(.045,.155,.077),(0,.157,.075)])
    for u,v,d in [(-.215,.862,-.069),(-.123,.841,.028),(.165,.848,.077),(.037,.844,-.032)]:
        face([(x+a[0]*p,y+a[1]*p,z+h) for p,h in [(u-.029,v),(u+d,v-.108),(u+.048,v)]],ink)
def outside():
    global scene
    scene=[]
    cam=((4.38,-5.48,2.02),(.22,.05,1.04),1.198)
    floor(-5,-3.18,.06,1.54,0,1.38)
    link((-5.66,.62,2.35),2.2,1.24,1.88,-.27,.0)
    # Riveted steel jambs and a single shutter just above the gallery.
    A=np.array([-2.327,-.356,1.176])
    D=np.array([.337,.942,0]);N=np.array([.942,-.337,0]);H=np.array([0,0,1])
    for offset in (-.662,.662):
        p=A+D*offset
        beam(p-1.19*H,p+2.14*H,.121,.135,'band','band','tread')
    corners=[A+u*D+v*H for u,v in [(-.42,.48),(.42,.48),(.42,-.48),(-.42,-.48)]]
    face(corners,'door')
    for i,q in enumerate(corners):
        beam(q,corners[i-1],.124,.092,'work','rail','seam')
    for h in [-.26,.26]:
        beam(A-D*.407+H*h+N*.044,A+D*.407+H*h+N*.044,.072,.056,'band','seam','heel')
    beam(A-D*.548-H*.555,A+D*.548-H*.555,.29,.095,'work','stripe','salt')
    railing((-2.92,1.48),(.012,1.48),0)
    railing((.013,-3.16),(.013,-1.77),0)
    beam((.012,-1.74,0),(.012,-1.74,.98),.13,.13,'seam','band')
    # stepped brackets and a cablehead at the edge
    beam((.012,-1.74,.05),(.012,-1.74,.195),.21,.207,'band','salt','tread')
    link((-6.51,9.85,1.72),2.29,.794,1.43,-.19,.565)
    link((-6.51,9.85,7.53),2.2,.836,1.43,1.38,.75)
    link((2.05,11.67,-1.08),2.45,.911,1.53,-.52,.49)
    link((2.05,11.67,5.24),2.45,.911,1.53,1.05,.54)
    
    x,y,z=1.405,.526,.277
    model('ropechair',x,y,z)
    cable((x,y-4.42,z+1.623+.198*4.42),(x,y+11.9,z+1.623-.198*11.9),.025)
    man(-.375,-.362,0,cam)
    return scene,cam
def tower():
    global scene
    scene=[]
    cam=((2.28,-8.72,4.29),(.16,1.69,1.72),1.015)
    floor(-4.12,-3.46,4.27,0,0,1.17)
    floor(-1.03,0,4.27,3.84,0,1.17)
    floor(-4.19,6.4,.18,8.82,3.5,1.31,.22)
    model('brokensteps-low',-1.96,1.50,0)
    model('brokensteps-high',-1.96,4.9,1.7)
    for x in (-4.34,-.30):
        for y in (6.6,8.61):
            beam((x,y,-6),(x,y,5.44),.248,.256,'tread','work','dark',.075)
            for z in (-.27,2.93,3.24,4.88):
                beam((x,y,z),(x,y,z+.186),.356,.356,'band','band','iron',.055)
    beam((-4.16,6.49,3.31),(.142,6.49,3.31),.27,.318,'work','dark','iron')
    beam((-4,6.55,2.2),(-3.29,6.55,3.28),.153,.16,'tread','rail','iron',.12)
    beam((-.014,6.53,2.20),(-.62,6.53,3.27),.153,.156,'work','stripe','iron',.12)
    railing((-4,8.6),(-.03,8.6),3.5,.08)
    railing((-4,6.45),(-3.02,6.45),3.5,.04)
    railing((-.961,6.45),(.051,6.45),3.5,.04)
    railing((-4.07,-3.42),(-4.07,-.121),0,.01)
    railing((-1,3.79),(4.14,3.79),0,.12)
    link((-11.87,12.34,1.467),3.26,1.326,1.57,-.314,.713)
    link((-11.87,12.34,9.34),3.26,1.326,1.57,1.257,.75)
    link((1.38,11.82,3.39),2.45,.931,1.51,-.21,.69)
    link((1.38,11.82,-3.22),2.45,.931,1.51,1.36,.7)
    xx,yy=1.998,1.856
    begin=len(scene)
    model('grips',xx,yy,2.348)
    for k,p in enumerate([-1.165,-.409,.354,1.161]):
        x=xx+p;y=yy+.123
        contact(x,y,0,.41,.283,(107,97,90))
        # Scale blocks deliberately left plain
        beam((x,y,0),(x,y,1.80),.49,.405,(133,123,116),(140,129,120),(108,99,94),0,(185,174,161))
    for u in [-1,1]:
        x=xx+u
        beam((x,yy-.047,2.348),(x,yy-.047,3.07),.064,.098,'band','heel','iron')
    for u in [-1.66,1.66]:
        beam((xx+u,yy+.452,.015),(xx+u,yy+.452,3.218),.125,.163,'tread','band','dark')
        beam((xx+u,yy-.074,3.109),(xx+u,yy+.51,3.109),.149,.137,'band','stripe','iron')
    beam((xx-1.79,yy-.06,3.112),(xx+1.79,yy-.06,3.112),.146,.171,'band','stripe','seam')
    rotation=-.366
    around=np.array([xx,yy,0])
    mat=np.array([[cos(rotation),sin(rotation),0],[-sin(rotation),cos(rotation),0],[0,0,1]])
    for j in range(begin,len(scene)):
        p,*rest=scene[j]
        scene[j]=((p-around)@mat+around,*rest)
    for x,y,a in [(-.438,.252,-.365),(1.903,.095,.36),(3.288,.874,2.35)]:
        contact(x,y,0,.617,.324)
        model('scrapings',x,y,.004,a)
    man(.445,-.472,0,cam)
    return scene,cam
if __name__=='__main__':
    for fun in (outside,tower):
        s,cam=fun()
        print(fun.__name__,len(s),flush=True)
        render(s,1120,630,bg=paper,ss=2,cam=cam).save('tmp/'+fun.__name__+'.png')
