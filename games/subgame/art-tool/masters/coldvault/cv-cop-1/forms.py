def cubic(x):
    t=x.clip(0,1)
    return t*t*(3-2*t)
def G(t):return np.exp(-t*t)
def lookup(x,*coords):return np.interp(x,coords[::2],coords[1::2])
# Positive distances are inside the pattern. All dimensions in drafting units.
def band(a,b=1):return cubic(.5+a/b)
def bell(t,w):return G(t/w)
def box(x,y,a,b,r):
    p=abs(x)-(a-r);q=abs(y)-(b-r)
    return r-np.hypot(p.clip(0),q.clip(0))-np.minimum(np.maximum(p,q),0)
def clipstep(v,l,h,w):return band(v-l,w)*band(h-v,w)
def panel(x,y,v,s,c):
    a=abs(x)
    dy=v-275-1.85*(a/63)**2
    front=band(abs(c)-.48,.1)
    patch=box(x,dy,64,15.8,2)
    strip=box(x,((v-308)%28)-14,57.5,7,1.9)
    molle=np.minimum(strip,41-abs(v-350))
    shoulder=box(a-(54-.23*(v-226)),v-218,12,20,3.2)
    return patch,molle,shoulder,front
def beltparts(x,v,s,c,t):
    g=np.arctan2(abs(s),c)*20/pi
    h=(g+2.5)%5-2.5
    hd=(abs(g-10)<2.5)
    # UV length follows the leather around the bottom, avoiding a second
    # imprint on the interior of the return.
    b=(t-258)*1.28
    pouch=np.minimum(box(h*12,b-26,18.2,27.5,6),np.minimum(g-3,17-g)*14)
    flap=np.minimum(box(h*12,b-10,15.8,18,12.9),pouch)
    stud=np.hypot(h*12,b-22.8)
    buckle=box(x,v-425.7,23.5,15,3.4)
    return g,h,b,pouch,flap,stud,buckle
def legparts(x,y,v,s,c):
    ctr=69.75+(v-710)*.127
    local=abs(x)-ctr
    knee=box(local*(1+.002*(v-720)),v-720,33.5,43,25)
    guard=box(local,v-720,29.2,37,22)
    strap=np.minimum(9-abs((v+.095*(y-765)-686)%32-16),31-abs(v-717))
    strap=np.minimum(strap,(.63-c)*40)
    pocket=box(y-765-.035*(v-585),v-586,47,55,7)
    flap=box(y-765,v-546,48,15,4)
    lt=y-763+.084*(v-579)
    case=box(lt,v-584,26-6*cubic((v-582)/51),49,9)
    return guard,knee,strap,pocket,flap,case
def sleeveparts(s,c,t):
    pc=box(c*46,t-438,24,35,4.5)
    lip=box(c*47,t-413,25,9,3.5)
    return pc,lip
def ocular(dx,z):
    # aperture at the limbus with skin folding over the upper lid
    a=(abs(dx)-88)/43
    k=(1-a*a).clip(0)
    line=439-a*2.6
    top=line-19*k**.72
    bottom=line+12*k**.73
    inside=np.minimum(bottom-z,z-top)
    return k,top,bottom,inside
def chinband(dy,z,t):
    u=dy-(1283-.30*(z-556)-.0012*(z-556)**2)
    l=26-abs(u)
    return np.maximum(l,(t-337)*2.3*band(1215-dy,68)-32)
def stepfold(q):
    return .84*G((q-5.5)/6.3)-.76*G((q+1)/3.85)
def sculpt(r,x,y,v,s,c,m,n,nx,ny,nz,u,t):
    z=x*0;shift=np.zeros((len(x),3))
    X=abs(x);C=abs(c);d=np.sign(x)
    if r=='body':
        patch,molle,shoulder,front=panel(x,y,v,s,c)
        guard=clipstep(t,40,241,5)
        z+=front*guard*(1.56*band(patch,3)+3.5*band(molle,3.1)*(.82+.18*np.sin(x*.112)**2)
                 +4.6*band(shoulder,4)+1.48*bell(shoulder-2,1.55))
        z+=band(.55-C,.2)*clipstep(v,340,393,9)*band(7-abs((v-317)%25-12.5),3)*2.6
        z+=band(38-t,5)*(.76*bell(t-16,2)-.88*bell(t-22-2*s,2))
        z+=.9*np.sin(14*s+c*5+v*.16)*bell(v-236,23)*band(t-35,6)
        g,h,b,p,flap,pin,clasp=beltparts(x,v,s,c,t)
        z+=clipstep(t,261,306,6)*(3.15*band(flap,4)+1.7*bell(pin,3.1)-1.55*bell(p+1,2.8)
             +band(c-.76,.1)*(3.4*band(clasp,3)+1.8*bell(clasp-1.6,2.8)))
        z+=band(t-306,9)*(2.1*stepfold(v-496+.47*X+6*np.sin(y*.15))+
                  1.65*stepfold(v-533+.25*X-14*np.sin(s*6))+1.3*bell(X-10,4)*band(c-.75,.17))
    elif r.startswith('leg'):
        pad,knee,strap,pc,lip,case=legparts(x,y,v,s,c)
        front=band(c-.36,.22)
        z+=front*(3.2*band(knee,3)+4.6*band(pad,4)-.9*bell(pad+1,2))
        z+=2.45*band(strap,3)
        z+=band(s-.38,.24)*(3.9*band(pc,4)+3.25*band(lip,3)+1.5*bell(pc-3,1.7))
        if r=='leg.R':
            z+=band(s-.43,.25)*(5.3*band(case,5)+1.55*bell(case-3,2))
            z+=clipstep(v,558,643,5)*band(10-abs((v+.17*(y-763)-560)%40-20),4)*2.64*band(s+.16,.28)
        # Gathered fabric. Short ridges paired with narrower valleys.
        for mid,slope,amp,depth,axis in [(563,14,2.1,1.2,-.4),(609,-22,2,1,-.5),(630,-7,3,.92,.5),(654,10,3.9,1,0),(668,-7,2.8,1,0),(781,17,2.2,.82,.3),(806,-19,2.9,1,-.2),(826,9,4,1,.3),(845,-6,2.8,.8,-.2),(857,-11,2.3,.77,0)]:
            q=(v-mid+s*slope+4*c*d+3.5*np.sin(s*4+mid*.45+c*4))*depth
            z+=amp*stepfold(q)*bell(s-axis,1.12)*clipstep(v,549,865,10)*(1-band(knee,13)*front)
        z+=1.15*bell(abs(s)-.41,.21)*np.sin(10*c+v*.20)*clipstep(v,547,665,18)
        # boot tongue, welt, flex at ankle and tread
        off=X-87.5-(v-900)*.078-(775-y).clip(0)*.081
        tongue=band(15-abs(off),3)*band(c-.5,.15)*clipstep(t,737,860,6)
        z+=tongue*(1.6*bell(abs(off)-12,2.5)+1.7*bell((t-740+.32*off)%13-6,2.1)+1.5*bell((t-740-.32*off)%13-6,2.1))
        z+=1.3*stepfold(v-909+7*s*d)*band(t-752,9)
        z+=1.7*bell(t-930,4)+1.2*bell(t-912,3)
        z-=1.86*bell((y+d*x*.3)%16-7,2.1)*clipstep(t,936,959,7)
    elif r.startswith('sleeve'):
        pc,lip=sleeveparts(s,c,t)
        z+=band(s-.42,.25)*(3.6*band(pc,3)+3.2*band(lip,2.4))
        z+=1.65*bell(t-381,4)*band(s+.55,.5)+1.2*bell(t-637,4)+1.23*bell(t-680,4)
        for j,(mid,a,k,amp) in enumerate([(439,17,27,1.3),(473,-13,-12,3.1),(496,6,17,3.5),(515,-11,0,3.3),(540,12,11,3),(562,-6,8,2.8),(591,8,9,2.8),(613,-6,3,2.45)]):
            z+=amp*stepfold(t-mid+a*s+k*c+3*np.sin(4*s+5*c+j+d))*(.72+.28*np.cos(3*s-2*c+j))*clipstep(t,391,628,11)
    elif r.startswith('glove'):
        z+=band(s-.28,.25)*(1.92*band(box(c*29,t-750,19,21,8),4)+1.95*bell(t-776,6)*(.55+.45*np.sin(6*c+1.6)**2))
    elif r.startswith('mitt'):
        z+=band(s-.05,.4)*.78*clipstep(t,809,858,5)*np.sin((t-812)*.35)
    elif r=='hat':
        f=(v-36)/.19
        a=X/.19
        L=box(a,f-179,34,45,7)
        z+=band(c-.77,.15)*(2.4*band(L,7)+1.95*bell(np.hypot(a,f-157),13))*clipstep(t,35,98,8)
        z+=1.42*bell(t-111,4)-.84*bell(t-101,2.4)
        z+=band(-c-.01,.17)*1.84*bell((np.arctan2(abs(s),-c)+.29)%.58-.29,.046)*bell(t-94,3.3)
    elif r=='glass1':
        shift[:,0]-=d*bell(np.hypot(y-766,v-97),10.2)*(1.45 if lite else 3.23)
    elif r=='face':
        e=(v-36)/.19
        a=X/.19
        k,top,bot,g=ocular(a,e)
        eyes=band(145-a,13)*band(a-29,12)
        z+=eyes*(1.14*bell(e-top+3,5.8)+.85*bell(e-bot-2,6)-.6*bell(e-top+13,5)+.77*band(g,6))
        z+=.51*bell(a-93,57)*bell(e-387,19)-1.16*bell(a-30,12)*bell(e-552,8)
        z+=bell(a,62)*(.68*bell(e-654,10)-.8*bell(e-640,4)+.63*bell(e-626,7))
        z+=1.27*band(chinband((y-770)/.19+1340,e,t),8)*clipstep(t,143,327,18)
        z+=band(y-799,15)*(.50*np.sin(10*s+1.1*np.cos(8*c)+.6*v)+.6*np.sin(21*c+4.2*s-.28*v))*clipstep(t,147,333,22)
    elif r=='mic':
        z-=.95*bell((n+2)%4-2,.97)*band(box(m,n+1,10,12,3),2)*band(c-.78,.2)
    return z,shift
