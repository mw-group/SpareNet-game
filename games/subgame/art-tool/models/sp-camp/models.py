begin('flag',500)
ski=[(0,0,-.1,.314,.244),(0,0,.018,.324,.251),(-.008,0,.109,.246,.195),(-.018,0,.153,.136,.072),(-.026,0,.245,.13,.066),(-.06,0,1.02,.119,.062),(-.094,0,1.93,.146,.073),(-.103,0,2.26,.177,.078),(-.09,0,2.437,.172,.082),(-.03,0,2.56,.16,.086),(.058,0,2.635,.148,.087),(.167,0,2.664,.135,.085),(.279,0,2.641,.113,.08),(.346,0,2.58,.097,.077),(.36,0,2.5,.081,.068),(.338,0,2.438,.065,.061),(.286,0,2.412,.042,.048),(.248,0,2.438,.026,.032)]
r=curl(ski,p=.58,start=(0,0,1))
for j in [1,2,3]:
    for i,v in enumerate(r[j]):v[2]+=.025*cos(2.44*i+.8*j)
loft('ski',(154,420),r,[0,.033,.071,.095,.128,.33,.572,.66,.715,.759,.795,.83,.862,.893,.92,.944,.965,.979],['0',(.235,0,2.47)])
def fabric(fun,count,key,size):
    rings=[]
    for i in range(count):
        r=[]
        for k in range(10):
            d=[0,.065,.5,.935,1][k if k<5 else 9-k]
            r.append(fun(i/(count-1),d,(-1 if k<5 else 1)*(.54 if k in [0,4,5,9] else 1)))
        rings.append(r if key!='banner' else [r[k] for k in (0,1,3,4,5,6,8,9)])
    loft(key,size,rings,np.linspace(0 if key=='flag' else .021,.979,count),ends='01' if key=='flag' else '11',mat='team')
def waving(t,d,s):
    h=.96+.145*sin(4*t)+.09*t
    return (.048+1.861*t-(.20*(1-abs(d*2-1))+.086*abs(2*d-1)**9)*t**6+.043*sin(d*6+4*t)*t,
      .19*sin(7.9*t-.31+.64*d)*t**.48+.026*sin(17*t+d*3)*t+(.032+.008*t)*s,
      1.655+h*(.5-d)+.119*sin(6.55*t)-.053*t+.07*sin(t*11+d*4)*t)
fabric(waving,10,'flag',(320,269))

begin('arch',1000)
# Continuous snowbanks, pinched in and out around the vault.
centers=[]
for z,w,h in [(-.1,.433,.52),(.059,.45,.55),(.278,.425,.478),(.484,.341,.376),(.757,.406,.43),(.997,.354,.388)]:
    centers.append((-1.877-.045*(z<.4)-.031*(z<.15),0,z,w,h))
for j in range(13):
    a=(j-6)*pi/13.7
    centers.append((1.86*sin(a),.02*cos(a*4),1.055+1.55*cos(a),.358+.036*cos(j*2.91),.425+.035*cos(j*2.91)))
centers+= [(-x,y,z,w,h) for x,y,z,w,h in centers[5::-1]]
arc=curl(centers,12,.923)
for j,row in enumerate(arc):
    for i,v in enumerate(row):
        if j in [0,24]:continue
        f=1+.025*sin(i*2.618+j*1.41)+.026*cos(i*1.57+.75*j)
        row[i]=vec(centers[j][:3])*(1-f)+v*f
        if j not in [1,23]:
            row[i][0]+=.022*sin(j*2+i*3.14)
            row[i][2]+=.024*sin(1.57*i+j*2)
loft('arch',(226,562),arc,ends='00')
def swag(s):
    r=[]
    for i in range(15):
        a=(i-7)*pi/14
        w=[.059,.15,.192,.158,.207,.161,.173,.23,.173,.161,.207,.158,.192,.15,.059][i]
        c=arc[i+5][9 if s==-1 else 3].copy()
        thick=.115 if i not in [0,14] else .064
        c[1]+=s*thick*.81
        r.append(ring(c,[w*sin(a),0,w*cos(a)],(0,-thick,0),5,.89,-.25*s))
    loft('fir',(105,451),r,np.linspace(.018,.982,15))
swag(-1);swag(1)
def banner(t,d,s):
    bow=sin(pi*t)
    return ((t-.5)*(2.529-.26*d),-.658-.111*bow-.063*sin(7*t)*d+.045*s,
             2.308-.109*bow-d*(.32+.291*bow)+.027*sin(t*9.42))
fabric(banner,6,'banner',(191,291))

begin('lamp',500)
data=[(0,0,-.1,.222,.209),(0,0,.075,.235,.224),(0,0,.166,.158,.154),(0,0,.32,.15,.143),(-.008,0,.38,.114,.113),(-.03,0,1.09,.108,.11),(-.018,0,1.947,.134,.134),(.009,0,2.113,.145,.148),(.147,0,2.251,.139,.137),(.402,0,2.291,.111,.115),(.61,0,2.301,.103,.115),(.74,0,2.254,.094,.098),(.778,0,2.137,.064,.065)]
r=curl(data,p=.8,start=(0,0,1),end=(0,0,-1))
loft('post',(133,396),r,[0,.04,.08,.145,.174,.403,.674,.744,.796,.867,.919,.952,.987],ends='00')
# Plump ribbed honey lantern, turned metal foot and frosting cap
r=[]
for j,(z,w) in enumerate([(1.306,.075),(1.374,.116),(1.459,.258),(1.625,.332),(1.799,.305),(1.82,.38),(1.947,.313),(2.038,.143),(2.137,.074)]):
    row=ring([.778,0,z],[w,0,0],[0,w,0],10,1,.0)
    if j==8:
        shoulder=assets['lamp'].parts[0].rows[-1]
        row=[shoulder[i] for i in (4,3)]+[(shoulder[3]+shoulder[2])*.5]+[shoulder[i] for i in (2,1,0,7)]+[(shoulder[7]+shoulder[6])*.5]+[shoulder[i] for i in (6,5)]
    if j==6:
        for i,p in enumerate(row):p[2]+=.023*sin(i*2.5+.8)
    r.append(row)
loft('light',(341,183),r,[.045,.128,.26,.44,.626,.693,.819,.904,.981],[(.778,0,1.253),'0'],mat='amber_shine')
r=[]
for j in range(10):
    a=(j/10-.25)*2*pi
    c,s=cos(a),sin(a)
    w=.134+.007*cos(j*pi)
    r.append(ring([-.03+c*.261,s*.261,1.043+s*.084],[w*c,w*s,0],[0,0,-.17-.032*cos(j*pi)],6))
loft('wreath',(95,248),r,np.linspace(0,1,11),loop=True)

begin('bench',450)
# Along the seat. Each station traces the whole side profile including the folded throw.
r=[]
xs=[-.8,-.744,-.61,-.39,-.153,.049,.106,.288,.497,.553,.735,.8]
for j,x in enumerate(xs):
    edge=(abs(x)/.8)**6
    b=float(6<=j<=8)
    ripple=.012*sin(32*x+1.1)
    snow=.052*(1-.55*b)+ripple
    h=.883-.09*edge+.051*cos(x*5+1.18)+ripple
    w=.039*b
    skirt=b*(.164+.024*cos(x*17))
    row=[(.235,.313),(.318+w,h-.132),(.333+w,h+.028),(.292+w,h+.079+snow),(.182-w,h+.092+snow),(.125-w,h+.031),(.111-w,h-.095),
         (.078-w,.457+snow),(-.07,.469+snow+w),(-.217,.461+snow+w),(-.283-w,.42+snow+w),(-.292-w,.39-skirt),(-.277-w,.324-skirt),(-.205,.31),(0,.304)]
    r.append([(x,y*(1-.123*(j in [0,11])),z+(.043 if i<7 and j not in [0,11] else 0)-(.038 if j in [0,11] and 7<=i<=10 else 0)) for i,(y,z) in enumerate(row)])
seat=loft('seat',(412,325),r,(np.array(xs)+.8)/1.6,ends='00')
# Broad end-grain panels receive the same carved stamp
from mathutils.geometry import tessellate_polygon
for side in [0,-1]:
    code='end'
    offset=len(seat.pos)+side*15 if side else 0
    for tri in tessellate_polygon([[Vector(v) for v in r[side]]]):
        tri=list(tri)
        vs=vec([r[side][i] for i in tri])
        if np.cross(vs[1]-vs[0],vs[2]-vs[0])[0]*(1 if side else -1)<0:tri.reverse()
        seat.fs.append([offset+i for i in tri])
        seat.uv.append((code,[((r[side][i][1]+.315)/.63,(r[side][i][2]-.284)/.73) for i in tri]))
tiles['end']=P(key='end',size=(85,99))
# Open sockets in the underside. The foot lofts end on their eight boundary edges.
sockets=(2,9)
keep=[i for i in range(len(seat.fs)) if not any(i//15 in (j-1,j) and i%15 in (13,14) for j in sockets)]
seat.fs=[seat.fs[i] for i in keep]
seat.uv=[seat.uv[i] for i in keep]
for x,j in zip([-.58,.608],sockets):
    r=[]
    for k,(z,w,h) in enumerate([(-.1,.129,.221),(.051,.13,.221),(.158,.083,.148)]):
        r.append(ring([x*(1.036 if k<2 else 1),0,z],[w,0,0],[0,h,0],8,.62))
    r.append([seat.rows[j+dj,q] for dj,q in [(1,14),(1,0),(0,0),(-1,0),(-1,14),(-1,13),(0,13),(1,13)]])
    loft('leg',(172,68),r,[0,.273,.56,1],ends='00')

begin('fire',600)
# Glacial stones. Shape their buried edges to the next stone's azimuth.
for j in range(8):
    a=(j-2)*pi/4
    h=.201+.027*sin(4.01*j+1)
    r=[]
    for k,(z,w,l) in enumerate([(-.10,.121,.141),(.049,.137,.1515),(.72*h,.124,.149),(.957*h,.084,.106)]):
        row=[]
        for i in range(7):
            t=(i/7+.051)*2*pi
            u=math.copysign(abs(cos(t))**.8,cos(t))
            v=math.copysign(abs(sin(t))**.79,sin(t))
            x=.363+w*u
            y=l*v*(x/.363)**1.04
            row.append((cos(a)*x-sin(a)*y,sin(a)*x+cos(a)*y,z+(.013*sin(i*1.74+j) if k else 0)))
        r.append(row)
    loft('rock'+str(j%4),(115,76),r,[0,.32,.6,.835],['0',(.363*cos(a),.363*sin(a),h+.009)],index=j)
r=[ring([0,0,z],[w,0,0],[0,w,0],8) for z,w in [(-.10,.229),(.096,.229),(.159,.207)]]
loft('coals',(155,69),r,[0,.424,.695],['0',(0,0,.179)],mat='ember_shine')
# two split logs form a cradle, third rests across them
for j,(x,y,z,a,t,l) in enumerate([(-.089,.025,.283,-.98,.187,.256),(.081,-.04,.264,-.98,-.15,.226),(0,.003,.423,.59,-.097,.307)]):
    # first two parallel axes separated along their normal
    if j<2:
        x=(j-.5)*.17;y=(j-.5)*.114
    axis=vec([cos(a)*cos(t),sin(a)*cos(t),sin(t)])
    A=vec([-sin(a),cos(a),0]);B=np.cross(axis,A)
    r=[]
    for k,(f,w) in enumerate([(-1,.07),(-.888,.086),(.913,.082),(1,.07)]):
        if j==2:w*=.943
        row=ring([x,y,z]+axis*f*l,A*w,B*w,7,.914,.13*j)
        for i,p in enumerate(row):p+=axis*.008*cos(i*3.57+j)
        r.append(row)
    loft('log'+str(j%2),(119,191),r,[.128,.176,.824,.872],mat='ember_shine')
begin('sledge',600)
for x in [-.239,.239]:
    path=[(.542,.116,.033,.027),(.51,.095,.057,.046),(.419,.07,.071,.05),(.13,.062,.068,.049),(-.222,.062,.068,.049),(-.36,.091,.075,.052),(-.453,.16,.072,.052),(-.488,.246,.071,.052),(-.474,.327,.064,.052),(-.414,.377,.057,.05),(-.353,.385,.05,.047),(-.299,.358,.045,.043),(-.277,.313,.037,.037),(-.29,.278,.026,.028)]
    r=curl([(x,y,z,w,h) for y,z,w,h in path],6,.38,(1,0,0))
    for j,(_,_,w,h) in enumerate(path):
        c=np.mean(r[j],axis=0)
        a=r[j][0]-c
        r[j]=ring(c,a,(h,0,0),6,.45,.5)
        if j in [2,3,4]:
            for i in (0,5):r[j][i][2]=-.1
    rail=loft('runner',(82,356),r,[.015,.044,.102,.286,.495,.585,.66,.716,.774,.821,.866,.91,.948,.976])
    for j in [4,3]:
        rail.fs.pop(6*j+5);rail.uv.pop(6*j+5)
    for sign,y in [(-1,-.072),(1,.295)]:
        r=[ring([x*f,y+sign*g,z],[.048,0,0],[0,w,0],4,1,.5) for f,g,z,w in [(1,.04,.112,.101),(.961,.018,.18,.069),(.925,0,.264,.088)]]
        loft('peg',(91,54),r,[0,.45,1],ends='00')
r=[]
for j,(y,w,h) in enumerate([(-.201,.248,.036),(-.168,.298,.059),(.104,.305,.06),(.471,.297,.059),(.512,.246,.038)]):
    r.append(ring([0,y,.308+.01*(j in (0,4))],[w,0,0],[0,0,-h],10,.37,.5))
loft('deck',(266,180),r,[.055,.101,.455,.891,.943])
r=[]
tow=[(-.193,-.478,.236),(-.146,-.484,.225),(-.124,-.523,.173),(-.09,-.576,.096),(-.052,-.616,.043),(0,-.626,.026)]
tow+=[(-x,y,z) for x,y,z in tow[4::-1]]
for j,c in enumerate(tow):
    tangent=vec(tow[min(j+1,10)])-vec(tow[max(0,j-1)])
    if j in (0,10):tangent=[1,0,0]
    if j in (1,9):tangent=[.133,tangent[1],tangent[2]]
    A=unit(np.cross([0,0,1],tangent))
    r.append(ring(c,A*.020,np.cross(unit(tangent),A)*.020,5))
loft('tow',(43,180),r,np.linspace(0,1,11),ends='00')

begin('bunting',300)
def line(x):
    return vec([x,.094*cos(x*1.78),1.956+.644*(x/2.5)**2])
r=[]
for j in range(12):
    x=(j/11-.5)*5
    w=.056 if j in (0,11) else .037
    r.append(ring(line(x),[0,w,0],unit([-.206*x,0,1])*w,5,1,.12))
loft('cord',(38,360),r,np.linspace(.012,.988,12))
for j in range(7):
    x=(j-3)*.703
    r=[]
    h=.73-.013*(j-3)**2+.061*cos(j*pi)
    for k,(f,w) in enumerate([(0,.316),(.245,.286),(.87,.076)]):
        row=[]
        for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            xx=x+dx*w+.089*f*sin(j*4.21)+.07*x*f
            p=line(xx)
            p[2]-=h*f+.028
            p[1]+=.034*dy+.13*f*cos(j*5+.83)+.053*f*dx
            row.append(p)
        r.append(row[::-1])
    tip=line(x+.089*sin(j*4.21)+.07*x)
    tip+=vec([0,.13*cos(j*5+.83),-h-.028])
    loft('pennant'+str(j%2),(250,116),r,[.02,.252,.874],['1',tuple(tip)],mat='team')
