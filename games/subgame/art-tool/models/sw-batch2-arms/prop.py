from math import tau
from brush import *
import forge as F
def plank(b):
    x=b.x;y=b.y
    # A different bias on each sawn face. Grain swerves around the heartwood.
    t=x*4+.08
    i=np.floor(t).astype(int)%4;u=t%1
    knots=[(.146,.604,.020,.038),(.707,.331,.014,.024),(.57,.68,.014,.03),(.307,.807,.017,.035),(.912,.563,.025,.044)]
    u0=x+.005*b.flow+.007*sin(15*y+60*x)+.003*b.wash
    for a,c,w,h in knots:
        d=((x-a)/w)**2+((y-c)/h)**2
        u0-=(x-a)*.93*exp(-d*.44)
    line=noise(380*u0,7*y,99);cut=noise(60*u0,5*y,34)
    pigment=noise(142*u0,y*10,16)
    z=np.array([77,53,91,64])[i]+cut*23+line*10+pigment*13+11*b.flow+b.ink*.61
    z+=go(pigment+line*.3,.44,.18)*11
    z-=go(abs(line-.3),.9,.14)*18
    z+=go(y,.81,.18)*19
    # axe work at the shoulders and darkened flats below them
    notch=.36+.04*sin(t*tau+.35)+.011*b.rag+.017*cut
    z+=band(y,notch-.081,notch,.02)*(25+19*b.fiber+10*cut)
    z=mix(z,24+11*b.flow+.43*b.ink+7*line+16*cut,go(notch-y,.082,.071)*.84)
    z+=band(y,.147,.227,.06)*17
    z-=13*stripe(y,.243,.037,.04)
    for a,c,w,h in knots:
        r=sqrt(((x-a)/w)**2+((y-c)/h)**2)+b.rag*.18+.12*cut
        z+=21*stripe(r,1.33,.1,.18)-25*stripe(r,1,.087,.17)
        z=mix(z,27+b.ink*.58,go(.54-r,0,.15))
        z+=stripe(r,.65,.117,.24)*42*go(a-x,0,.015)
    # bleached horns and the striking edge of the saddle
    k=y+.014*b.rag+.013*line+.008*pigment
    z=mix(z,z*.43+148+19*b.flow,go(k,.94,.009))
    z+=go(k,.982,.02)*39
    # axe-rounded arrises, broken into bristles
    for j,c in enumerate([0,.25,.50,.75]):
        d=near(x,c-.019)+.0029*b.rag+.002*b.flow
        z+=stripe(d,0,.024,.005)*(17+13*b.flow)
        z+=stripe(d,.019,.004,.003)*29
        paint=go(b.cloud+.63*b.wash+.56*b.flow+.26*b.rag,-.34,.41)
        z=mix(z,(195 if j in (0,2) else 232)+.73*b.ink,
              stripe(d,(-.005 if j%2 else .007),.011+.006*b.fiber+.005*b.rag,.004)*paint)
        z+=stripe(d,-.014,.0027,.002)*go(b.wash,.01,.2)*76
    # Through checks with a light splintered bank. Keep the branches angular.
    for path in [
        [(.604,.951,.5),(.61,.851,1.2),(.605,.782,.4),(.618,.645,.9),(.621,.586,.1),(.634,.511,0)],
        [(.611,.836,.46),(.63,.802,.33),(.641,.732,0)],
        [(.55,.498,0),(.56,.447,.51),(.558,.367,.06)],
        [(.15,.992,.97),(.147,.878,.45),(.164,.775,1),(.15,.657,.43),(.147,.605,.4),(.119,.53,0)],
        [(.164,.774,.32),(.177,.726,.41),(.183,.566,0)],
        [(.343,.901,0),(.323,.833,.65),(.306,.805,.7),(.319,.708,1),(.305,.663,.08),(.303,.602,0)],
        [(.408,.733,0),(.398,.513,.61),(.409,.429,.15),(.398,.36,0)],
        [(.854,.817,0),(.858,.682,.75),(.883,.575,.45),(.884,.483,1),(.859,.401,0)],
        [(.886,.492,.71),(.897,.47,.37),(.909,.436,0)],
        [(.707,.99,.6),(.695,.875,.32),(.7,.784,0)],
        [(.052,.609,0),(.072,.536,.54),(.07,.402,.52),(.08,.31,0)]]:
        m=b.stroke(path,3.55,.3)
        z+=np.roll(m,2,axis=1)*(58+17*pigment)
        z=mix(z,14+6*cut,m*.96)
    # short bars of chalk, rubbed through along the grain
    for j in range(5):
        X=.653+.003*cos(4*j);Y=.882-.029*j-(.016 if j>2 else 0)
        w=[.052,.038,.045,.052,.029][j]
        m=b.stroke([(X,Y,.96),(X+w*.4,Y+.004,.87),(X+w,Y+.014,.56)],2.91,.49)
        z=mix(z,243+b.ink*.57,m*go(line+b.rag,-.91,.25))
    # forged ferrule
    l=y+.002*b.rag
    shoe=28+27*band(u,.12,.36,.05)+38*stripe(u,.07,.074,.045)+b.ink*.58+15*b.fiber
    shoe+=stripe(l,.072,.006,.004)*84+stripe(l,.012,.005,.004)*29
    shoe+=stripe(u,.08,.032,.012)*98*go(b.grit,-.23,.33)
    shoe+=stripe(l,.081,.002,.004)*78
    z=mix(z,shoe,go(.085-l,0,.003))
    z=mix(z,14,stripe(l,.087,.006,.004))
    for j in range(4):z=rivet(z,b,.105+j*.25,.043,6.8)
    return z
def end(b,kind):
    x=b.x;y=b.y
    r=sqrt((x+.53)**2+(.92*y-.47)**2)
    if kind=='bottom':return 32+b.ink*.56
    if kind=='inside':return 105+34*b.flow+b.ink+70*y+13*b.fiber-65*go(.19-y,0,.25)
    if kind=='bed':return 85+23*b.flow+b.ink+42*(.8-x)+11*b.fiber
    return 189+b.ink+15*sin(48*r+b.rag)+45*go(.12-x,0,.07)
def build():
    a=Sheet(933)
    a.cut('b',5,5,502,417,plank)
    for k,x,w in [('bottom',5,74),('c1',89,50),('c2',149,50),('bed',209,68),('i1',287,104),('i2',401,106)]:
        a.cut(k,x,432,w,75,end,'inside' if k[0]=='i' else k)
    sew(a,'b','b',1,5)
    b=F.Body('prop',a)
    xs=[0,.051,.159,.21,.25,.46,.5,.551,.659,.71,.75,.96,1]
    prev=None
    def contour(r,u,w,x0,z0,h,j):
        result=[]
        for i,(x,z) in enumerate([(-u,-r),(-w,-r),(w,-r),(u,-r),(r,-u),(r,u),(u,r),(w,r),(-w,r),(-u,r),(-r,u),(-r,-u)]):
            e=0 if j<4 else min(2.5,r*.047)
            result.append(b.vert(x0+x+e*sin(i*5+j),h+(0 if j<5 or j==13 else 4*sin(i*2+j)),z0+z+e*cos(3*i+j)))
        return result
    for j,(h,r,u,w,x0,z0,t) in enumerate([
        (-450,43,33,16,0,0,0),(-436,50,39,18,0,0,.016),(-399,49,37,17,0,0,.071),
        (-389,44,35,16,0,0,.083),(-384,36,25,12,0,0,.093),(-351,35,23,10,0,0,.12),
        (-211,39,25,12,2,0,.18),(0,35,23,11,0,0,.242),(71,39,28,14,0,0,.284),
        (150,61,40,19,-2,0,.308),(251,81,66,31,0,1,.35),(577,85,70,34,3,0,.499),
        (1135,83,64,31,-2,-2,.766),(1444,85,68,35,0,0,.94)]):
        row=contour(r,u,w,x0,z0,h,j)
        if not prev:b.planar(row,'bottom',lambda x,y,z:(.5+x/88,.5+z/88))
        else:b.bridge(prev,row,'b',last,t,xs)
        prev=row;last=t
    b.face([row[i] for i in [1,2,7,8]],'bed',[(0,0),(1,0),(1,1),(0,1)])
    for j,idx in enumerate([[2,3,4,5,6,7],[8,9,10,11,0,1]]):
        prev=[row[i] for i in idx]
        v=.94;u=0
        for m,(h,d,r,t,l) in enumerate([(1460,39,84,.95,.15),(1537,42,83,.99,.86),(1550,46,77,1,1)]):
            side=1-2*j
            row2=[b.vert(side*(x+1.33*sin(i*9+m)),h-2*j-2.5*(1+sin(i*1.9+m+j)),side*(z+1.1*cos(i*7+m))) for i,(x,z) in enumerate([(d,-r),(r-14,-r),(r,-r+14),(r,r-14),(r-14,r),(d,r)])]
            for i in range(6):
                k=(i+1)%6
                if i==5:b.face([prev[5],prev[0],row2[0],row2[5]],'i'+str(j+1),[(1,u),(0,u),(0,l),(1,l)])
                else:
                    f=xs[idx[i]];g=xs[idx[i]+1]
                    b.face([prev[i],prev[k],row2[k],row2[i]],'b',[(f,v),(g,v),(g,t),(f,t)])
            prev=row2;v=t;u=l
        b.planar(row2,'c'+str(j+1),lambda x,y,z:((abs(x)-43)/37,.5+z/159))
    return [b.fix()]
