from paint import *
import math
# One half of a waterline from stem around the starboard quarter to transom centre.
plan=[(0,-3),(.096,-2.972),(.207,-2.886),(.368,-2.685),(.507,-2.44),(.645,-2.124),(.753,-1.744),(.814,-1.369),(.842,-.91),(.85,-.485),(.85,-.135),(.85,.25),(.85,.564),(.85,.958),(.85,1.28),(.845,1.581),(.827,1.923),(.805,2.28),(.766,2.54),(.717,2.76),(.661,2.884),(.583,2.94),(.493,3),(.32,3),(.16,3),(0,3)]
def arc(P):
    D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    return D/D[-1]
S=arc(plan)
def xpos(y):return np.interp(y,np.array(plan)[:,1],S)*850
ring_y=.53
ring_x=xpos(ring_y)
brace=[xpos(-1.93),xpos(-.697),xpos(1.60),S[21]*850]
# y = 0..102 is the clinker planking. Above that the chart crosses the rail and descends the lining.
def wave(x,y):
    # centreline of three diminishing breakers
    dist=x*0+999
    def bez(a,b,c,e,w0,w1):
        nonlocal dist
        for t in np.linspace(0,1,124):
            xx,yy=np.array([a,b,c,e]).T @ np.array([(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3])
            dist=mn(dist,np.hypot(x-xx,y-yy)-(w0*(1-t)+w1*t))
    bez((61,68),(65,86),(34,88),(33,67),2,5)
    bez((33,67),(31,26),(95,91),(120,67),5,4.1)
    bez((120,67),(137,51),(108,46),(113,60),4.1,1.4)
    bez((108,65),(56,31),(132,33),(157,47),1.9,3.6)
    bez((157,47),(186,62),(194,39),(182,40),3.6,1.3)
    bez((168,47),(138,29),(193,29),(228,52),1.5,.8)
    return dist
def paint_hull(u,v,red=False):
    x=u*850;y=v*170
    grain=wood(x,y)
    course=y/34
    w=course%1
    s=sin(pi*u)
    col=ramp(y,0,'792337',33,'be3540',35,'b42b32',67,'ed4740',68,'d93434',103,'ff6145') if red else ramp(y,0,'113048',33,'175869',35,'106070',67,'179690',68,'0b797c',102,'30b3a2')
    # broad reflection and painted bevels
    c=depth(col,11*sin(u*17)+10*sin(u*5)-22*G(x/21)+10*G((x-52)/29)+9*G((x-brace[-1])/23)-15*G((x-brace[-1]-21)/13)+grain*.72)
    c=mix(c,'241731',.31*G((w-.91)*4.8)+.45*G((w-.98)*15)+.23*G((y-101)/7))
    c=depth(c,40*G((w-.067)*26)+9*G((w-.17)*8)-24*G(w*27))
    c=wear(c,x,y,factor=.21+.77*G((w-.067)*5))
    # the embossed gilt compass on the flat stern
    a=x-850;b=(y-52)*1.02
    c=mix(c,'35172b',.6*G((a*a+(b+3)**2)/1500))
    c=star(c,a,b,41,hi=-.065)
    for i in range(3):
        c=stud(c,a+29*sin(i*tau/5),b-29*cos(i*tau/5),1.87)
    # curl and flecks
    m=(x<240)&(y>15)&(y<95)
    e=wave(x[m],y[m])
    cream=depth(V('ffdf9e' if red else 'fff2c6'),.45*grain[m]+10*sin(x[m]/46)-15*G(e))
    c[m]=mix(mix(c[m],'4e2626',smooth(1.7,0,e)*.55),cream,smooth(.65,-.37,e))
    for xx,yy,r in [(77,78,3.1),(82,86,1.7),(139,59,2.5),(149,72,2),(195,50,1.8),(216,43,2),(49,42,1.8)]:
        c=mix(c,'fff2cb',smooth(r+.5,r-.5,np.hypot(x-xx,y-yy)))
    # brass cutwater
    a=x-(7+2*sin(y/60))
    c=mix(c,brass(.48+.3*cos(.32*x-1.3)+.11*sin(.11*y)+grain*.006),smooth(1,-.5,a))
    # Interior shadow
    inside=depth(V('b83a34' if red else '196c70'),grain-13*sin(y*.3)+5*sin(x*.04))
    inside=mix(inside,'261633',.40*G((y-150)/6)+.58*G((y-171)/7))
    c=mix(c,inside,smooth(147,149,y))
    # Life belt's shadow
    dr=np.hypot(x-ring_x,y-64)
    c=mix(c,'30162a',(.53*G((dr-24)/11)+.30*G(dr/36))*smooth(106,94,y))
    # curved painted gumwood caprail and metal straps
    rail=ramp(y,101,'7d3522',104,'e67813',108,'ffac14',115,'ffcb22',120,'fff297',132,'ffdc46',138,'fff68a',142,'eea511',149,'853916') if red else ramp(y,101,'643731',104,'b57749',108,'f2c489',115,'ffebc7',120,'fffdfa',132,'fff2d6',138,'ffffee',142,'e0bd9a',149,'745449')
    rail=depth(rail,grain*.52+7*sin(.022*x))
    rail=depth(rail,11*G((y-122)/3)*noise(x/15,y/2)+14*G((y-136)/1.5)-14*G((y-118)/6)*smooth(.08,.58,noise(x/12,y/3)))
    c=mix(c,rail,smooth(101,103,y)*smooth(151,149,y))
    for h in brace+[0]:
        z=abs(x-h)/(1.08 if h!=0 else 1.6)
        e=mx(z-10,abs(y-126)-24)
        t=.36+.28*sin((y-107)*.088)+.16*sin(x*.2)+.26*G((z-8)*1.47)-.34*G((z-10)*1.47)+grain*.006
        c=mix(mix(c,'401a24',.62*smooth(4,0,e)),brass(t),smooth(.75,-.2,e))
    for h in brace+[xpos(-2.59),xpos(2.38),ring_x-26,ring_x+26]:
        c=stud(c,x-h,y-112,4.5)
    # Cream mooring lashing
    a=abs(x-ring_x)
    dist=(y-123+a*.49)
    c=mix(c,'723a26',smooth(6,3,abs(dist+1))*smooth(29,26,a))
    c=mix(c,rope(x/850,sat(dist/6+.5),225),smooth(3.7,2.7,abs(dist))*smooth(27,24,a))
    return c
def deckpaint(u,v):
    x=u*594;y=v*180
    # longitudinal sawn planks and small knots
    p=y+noise(x/117,y/19)*.44
    line=p/30
    w=line%1
    vary=13*cos(np.floor(line)*4)
    grain=wood(x,y,1.2)
    c=depth(ramp(w,0,'542a2c',.024,'8e4525',.06,'ffc96c',.13,'ef9c48',.7,'df8339',.94,'bf612c',1,'66312a'),grain*1.16+vary)
    for a,b in [(153,103),(470,20),(257,133),(324,41),(393,79),(97,50),(539,131)]:
        r=np.hypot((x-a)/3,y-b)
        c=depth(c,(-54*G(r/1.52)-26*G((r-3)/.6)+15*G((r-4)/.64))*G((x-a)/14))
    for h in (153,296,439):
        t=x-h
        c=mix(c,'63242a',.51*G((t-6)/14)+.38*G(t/12))
        q=ramp(t,-11,'47202a',-9,'ef9f54',-7,'bb652e',5,'a0512c',8,'813325',9,'603024',11,'542336')
        q=depth(q,wood(y,x)*.61)
        c=mix(c,q,smooth(11,10,abs(t)))
        c=stud(c,t,(y%30)-15,3.28)
    # projected rim occlusion
    z=-2.73069+u*5.54
    X=np.interp(z,deckpath[:,1],deckpath[:,0])
    D=mn(mn(u,1-u)*594,(X-abs(v-.5)*1.34)*120)
    c=mix(c,'48202a',.5*G(mx(0,D)/9)+.16*G(mx(0,D)/27))
    return c
def outline(x,y,k):
    return x*(1-k/.85),y-(y/3)**3*k*(1.41-.41*(y>0))
deckpath=np.array([outline(x,y,.191) for x,y in plan])
def metal(u,v):
    return brass(.38+.20*sin(tau*u+.6)+.28*sin(v*3.1-.86)+.29*G((v-.74)*12)+.55*G((u-.22)*16)*G((v-.65)*10)+.28*G((v-.16)*15)+brush(u*156,v*76)*.008)
def belt(u,v):
    a=u*tau;b=v*tau
    # the centre of the chart faces out
    x=u*152;y=v*84
    t=(u*4)%1
    c=mix(V('fff0cb'),V('fa4a29'),smooth(.218,.199,abs(t-.5)))
    n=-cos(b)
    up=sin(a)*sin(b)
    l=.45+.43*n+.47*up
    c=mix(V('6b3336'),c,.39+.56*l)
    c=depth(c,brush(x,y)*.64+39*G((n+.55*up-.92)*7)+15*cos(a-.8)+23*G((abs(t-.5)-.163)*61)-36*G((abs(t-.5)-.226)*75))
    return c
def painting():
    tile('sea',paint_hull)
    tile('fire',lambda u,v:paint_hull(u,v,True))
    tile('deck',deckpaint)
    tile('keel',lambda u,v:depth(V('582f2b'),wood(u*340,v*49)+14*sin(v*6*pi)))
    tile('float',belt)
    tile('metal',metal)
from mesh import Surface
def boat(red=False):
    m=Surface()
    k='fire' if red else 'sea'
    profile=[(.247,0,0),(.191,.049,6),(.107,.289,31),(.112,.312,34),(.067,.33,36),(.055,.362,39),(.025,.575,65),(.039,.599,68),(-.003,.619,70),(-.009,.645,73),(.003,.85,100),(.009,.865,102),(-.023,.882,104),(-.034,.918,108),(-.034,.969,115),(-.018,.992,118),(.009,1,121),(.112,1,135),(.137,.987,138),(.141,.976,142),(.146,.952,148),(.161,None,151),(.177,None,164),(.191,None,170)]
    def pt(x,y,off,h,px):
        top=1.105+.03*max(0,-y/3)**2.5+.021*max(0,y/3)**3
        # paired stations keep every lap running around both ends
        X,Y=outline(x,y,off)
        z=.075+h*(top-.075) if h!=None else (1.095 if px==170 else 1.081 if px==164 else 1.054)
        return X,Y,z
    for mirror in [-1,1]:
        P=[[pt(x*mirror,y,*pr) for x,y in plan] for pr in profile]
        for i in range(len(P)-1):
            start=2 if i==16 else 0
            m.band(k,P[i][start:],P[i+1][start:],profile[i][2]/170,profile[i+1][2]/170,S[start:],False)
        if mirror==1:
            contour=[*P[16][:3],*P[17][2::-1]]
            contour+=[(-x,y,z) for x,y,z in contour[-2:0:-1]]
            # handspun stemhead, grown out of the gunwale
            rr=[contour]
            for radius,z in [(.105,1.145),(.09,1.156),(.078,1.168),(.051,1.178),(0,1.18)]:
                rr.append([(radius*sin(tau*j/10),-2.903-radius*cos(tau*j/10),z) for j in range(10)])
            m.grid('metal',rr,[0,.20,.38,.64,.85,1],wrap=True)
        for j,tag,y0,y1,width in [(-1,'deck',-2.73069,2.809,1.34),(0,'keel',-2.652,2.753,1.22)]:
            def tuv(p):
                return ((p[1]-y0)/(y1-y0),p[0]/width+.5)
            # filled with transverse chords down the length of the floor
            if mirror>0:
                R=P[j]
                for a,b in zip(R,R[1:]):
                    if b[1]<=a[1]+.00001:break
                    f=[a,b,(-b[0],*b[1:]),(-a[0],*a[1:])]
                    if b[1]==R[-1][1]:
                        f=[a,*R[R.index(b):],*((-p[0],*p[1:]) for p in R[-2:R.index(b)-1:-1]),(-a[0],*a[1:])]
                        C=(0,(b[1]+a[1])*.5,a[2])
                        m.fan(tag,f,list(map(tuv,f)),C,tuv(C))
                    else:m.face(f,list(map(tuv,f)),tag)
        # Hanging cork lifebelt, translated outward from the gunwale
        rows=[]
        for i in range(11):
            b=tau*i/10
            R=[]
            for a in np.arange(26)*tau/26:
                t=.0695+.003*cos(4*a+pi)
                r=.216+t*sin(b)
                R.append((mirror*(.92765-t*cos(b)),ring_y+r*cos(a),.705+r*sin(a)))
            rows.append(R)
        m.grid('float',rows,wrap=True)
    return m
