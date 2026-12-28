from model import *
from shoals import flecks,faults,shells
from paint import funcs,step,sat,grad,mix,mul,per,noise,bell
def draw_reef(u,v):
    x=(2*u-1)*1.39;y=(2*v-1)*1.217
    r=np.sqrt((x/1.39)**2+(y/1.217)**2)
    a=np.arctan2(y+.075*x,x)/tau
    t=r+.036*noise(u,v,11,7)+.034*np.sin(tau*5*a)+.019*np.cos(tau*9*a)+.029*y
    l=.645-.165*x+.069*y+.057*np.cos(5*a*tau)-.42*step(t,.709,1.01)+.088*bell(t-.738,.035)
    l=flecks(l,u,v,4)
    for i,(cx,cy) in enumerate([(-.724,.163),(.025,.017),(.753,-.148)]):
        R=np.sqrt((x-.878*cx)**2+(y-.845*cy)**2)
        l-=.47*bell(R,.245)+.13*bell(R-.161,.029)
    col=grad(l,[(28,30,65),(61,63,104),(96,98,147),(132,138,180),(201,188,212),(250,222,199)])
    col=mix(col,[235,163,119],.53*bell(t-.927,.013))
    col=faults(col,u,v,4)
    col=shells(col,u,v,[(.212,.342,.025),(.808,.689,.022),(.499,.295,.016)])
    for j,(cx,cy,sg) in enumerate([(.32,.401,-1),(.65,.39,-1),(.51,.676,1),(.557,.707,1),(.382,.659,1)]):
        for i in range(3):
            f=(v-cy)*sg/(.249+.061*np.cos(3.97*i+j))
            w=(u-cx-(i-1)*(.035+.033*f)-.018*np.sin(4*f+3*i+2*j))/(.038-.006*i)
            a=np.sqrt(w*w+((f-.24)/.83)**2)
            col=mul(col,1-.42*step(a,1.48,.87)*step(f,-.23,.15))
            l=.54-.13*f+.127*np.cos(w*3.8)+.124*bell(w,.17)+.046*np.sin(f*9+i)-.24*step(f,.14,-.088)
            plant=grad(l,[(9,69,74),(27,131,113),(66,202,147),(191,239,128)])
            col=mix(col,plant,step(a,1.13,.84)*step(f,-.105,.061))
    return col
def bed_uv(m,i):
    p=m.verts[i]
    if 18<=i<50:
        a=(i-18)*tau/16-.868*pi
        r=.739 if i<34 else .988
        return uv('reef',.5+.5*r*cos(a),.5+.5*r*sin(a))
    return uv('reef',.5+.5*p.x/1.583,.5+.5*p.y/1.44)
def below(x,y):
    l=.149+.162*y-.068*np.cos(x*tau)+.047*noise(x,y,11,8)+.078*bell(y-.856,.056)
    return grad(l,[(28,30,65),(61,63,104),(96,98,147),(132,138,180),(201,188,212)])
funcs['kelp']=below
funcs['reef']=draw_reef
def branch_ring(m,p,w,angle):
    b=radians(angle)
    return m.ring(6,lambda i,a:(p.x+w*sin(a)*cos(b),p.y-w*cos(a)*.891,p.z-w*sin(a)*sin(b)))
def build_tree(m,root,k,anchor,tree):
    x,y,z,w=anchor
    prev=branch_ring(m,V((x,y,z)),w,0)
    # join octagonal beds to six-sided stems
    src=[0,1,2,3,4,5,6,7]
    for a,b,c,d in [(0,1,0,1),(1,2,1,2),(2,3,2,2),(3,4,2,3),(4,5,3,4),(5,6,4,5),(6,7,5,5),(7,8,5,6)]:
        I=[cycle(root,a),cycle(root,b),cycle(prev,d)]
        tex=[uv('reef',.388+.085*a/8,.79),uv('reef',.388+.085*b/8,.79),uv('reef',.388+.085*d/6,.995)]
        if c!=d:
            I.append(prev[c]);tex.append(uv('reef',.388+.085*c/6,.995))
        m.poly(I,[bed_uv(m,i) for i in I])
    def grow(row,definition,t):
        x,y,z,w,ang,*kids=definition
        v=V((x,y,z))
        b=radians(ang)
        X=V((cos(b),0,-sin(b)));Z=V((sin(b),0,cos(b)))
        if not kids:
            # swell just before each rounded finger tip
            r=branch_ring(m,v-Z*w*1.405-X*w*.095,w*1.071,ang)
            between(m,row,r,k,t,.735)
            e=branch_ring(m,v-Z*w*.329,w*.854,ang)
            between(m,r,e,k,.735,.927)
            tip(m,e,m.p(v),k,.927,1)
            return
        high=.33 if t<.15 else min(.687,t+.163)
        new=branch_ring(m,v,w,ang)
        between(m,row,new,k,t,high)
        if len(kids)==1:
            grow(new,kids[0],high)
            return
        a,r,s,d,l,p=new
        A=m.p(v+Z*w*.943+V((0,-w*.47,0)))
        B=m.p(v+Z*w*.943+V((0,w*.47,0)))
        grow([a,A,B,d,l,p],kids[0],high)
        grow([a,r,s,d,B,A],kids[1],high)
    grow(prev,tree,.06)
def make_coral():
    m=Sculpt()
    # the three crowns grow through the top face of the same wave-worn basalt shelf
    grid={}
    for i in range(7):
        for j in range(3):
            if j==1 and i%2:continue
            v=i/3-1
            X=v*(1.037-.081*abs(j-1))
            Y=.034-.127*v+(.502-.257*abs(v)**1.75)*(j-1)
            grid[i,j]=m.p((X,Y,.095-.058*v*v-.019*(j-1)**2+.012*sin(i*5+j)))
    old=[grid[i,0] for i in range(7)]+[grid[6,1]]+[grid[i,2] for i in reversed(range(7))]+[grid[0,1]]
    t=.848
    for z,r,h in [(-.217,1.164,.636),(-.534,1.279,.386),(-.805,.91,.124)]:
        def rock(i,a):
            a-=.868*pi
            d=r*(1+.043*sin(5*a+z)+.025*cos(7*a))
            x=d*cos(a)
            y=.728*d*sin(a)-.087*x
            Z=z+.067*cos(3*a+.3)+.044*sin(5*a)
            if i in (11,12,13) and h>.6:
                y+=.108;Z+=.172
            return (x,y,Z)
        row=m.ring(16,rock)
        if h>.3:
            for i in range(16):
                j=(i+1)%16
                f=[old[i],old[j],row[j],row[i]]
                m.poly(f,[bed_uv(m,k) for k in f])
        else:between(m,old,row,'kelp',.996,.241)
        t=h;old=row
    tip(m,old,m.p((0,0,-.92)),'kelp',.241,0)
    def root(i):
        return [grid[x+i,y] for x,y in [(1,0),(2,0),(2,1),(2,2),(1,2),(0,2),(0,1),(0,0)]]
    build_tree(m,root(0),'amber',(-.724,.163,.114,.186),
        (-.76,.159,.418,.178,-23,
            (-1.355,.201,.829,.118,-57),
            (-.734,.221,.64,.143,18,
                (-.841,.167,.834,.137,-8,
                    (-1.118,.213,1.088,.094,-18),
                    (-.758,.106,1.246,.124,24)),
                (-.421,.079,.947,.108,44))))
    build_tree(m,root(2),'flame',(.025,.017,.171,.216),
        (.126,.037,.619,.19,1,
            (-.135,.035,.97,.156,-21,
                (-.457,-.077,1.371,.117,-17),
                (-.086,-.025,1.474,.108,-8)),
            (.16,.082,1.043,.163,19,
                (.191,.078,1.412,.143,6,
                    (-.025,.137,1.81,.117,-13),
                    (.356,-.061,1.933,.125,13)),
                (.647,.085,1.41,.126,22))))
    build_tree(m,root(4),'pink',(.753,-.148,.115,.178),
        (.86,-.182,.429,.164,14,
            (.777,-.26,.693,.141,-12,
                (.505,-.359,1.035,.105,-25),
                (.821,-.217,1.309,.12,-12)),
            (1.051,-.141,.654,.148,33,
                (1.196,-.184,1.146,.12,23),
                (1.447,-.045,.868,.096,54))))
    m.fit((-1.365,-.9537,-.9014),(1.4426,1.0156,1.938))
    return m
