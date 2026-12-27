"""Colour only. Brush distances in mm, so fresh paint and edge breaks
continue across UV cuts, including underneath the bill and inside the eye."""
import numpy as np
from numpy import sin,cos,pi,abs,minimum as mn,maximum as mx,where as W

# Two scales of wet pooling, then shorter broken runs of the bristles.
tile=np.random.default_rng(911).uniform(-1,1,(512,512)).astype('f')
def clip(a):return np.clip(a,0,1)
def mix(a,b,q):return a+(b-a)*clip(q)
def S(a,lo,hi):
    q=clip((a-lo)/(hi-lo))
    return q*q*(3-2*q)
def band(a,w,d=1):return S(abs(a),w+d,w-d)
def N(x,y=0):
    x=x+1024;y=y+1024
    i=x.astype(np.int32);j=np.asarray(y,dtype=np.int32)
    u=x-i;v=y-j
    return ((tile[i&511,j&511]*(1-u)+tile[(i+1)&511,j&511]*u)*(1-v)+
            (tile[i&511,(j+1)&511]*(1-u)+tile[(i+1)&511,(j+1)&511]*u)*v)
def wash(u,v):
    a=N(u*.063,v*.026);b=N((u+1.8*a)*.151,v*.041)
    c=N((u+a)*.42,v*.12)
    return 16*a+12*b+7*c+4*N(u*.93,v*.18)+4*N(u*.78,v*.81)
def rag(u,v):return N(u*.315,v*.09)*.75+N(u*1.04,v*.26)*.48+N(u*.89,v*.93)*.37
def loaded(u,v):
    return clip(.53+N(u*.19,v*.052)*1.3+N(u*.92,v*.11)*.73+N(u*.67,v*.95)*.45)
def plane(u,stops,values):return np.interp(u,stops,values)

def drag(across,along,start,end,width,fade=1):
    # footprint of a flat brush. Stagger the bristles at the lift,
    # retain a denser strip of pigment along one side.
    t=(along-start)/(end-start)
    w=width*(.90-.32*t)
    n=N(across*.93,along*.043)
    fray=rag(across,along)
    return (S(t-.084*n+.066*fray,-.025,.12)*S(t+.104*fray,.99,.68)*
            band(across+fray*.82,w,mn(1.9,width*.43))*
            clip(.72+.27*n+.21*fray-.19*t)*fade)

def linen(x,y,z,bottom,top,turns,phase):
    # Overlapping cloth tapes. Creases sit on the lower lip of each turn.
    a=np.arctan2(z,x)
    side=-.48*cos(a)-.87*sin(a)
    v=(y-bottom)/(top-bottom)
    arc=18*abs(a)+6*sin(a)
    h=v*turns
    wav=.135*sin(.85*h+phase)+.038*sin(2*a+.51*h)+.015*sin(5*a-1.1*h)
    wind=h+wav+.28*sin(a+.14*h)+a/pi
    def fold(t,offset):
        t=t%1
        low=plane(t,[0,.055,.135,.24,.47,.84,.94,1],[.28,.21,.58,.89,1,.97,1.35,.48])
        # compressed folds in a cloth band, no white along its seams
        dry=wash(t*18+offset,arc)*.7+13*N(arc*.045,np.floor(h))
        co=plane(side,[-1,-.57,-.39,.08,.5,.84,1],[21,29,34,40,53,63,77])
        return (co+7*sin(5*t+h*.72)+dry+7*N(arc*.044,h))*low+6
    c=fold(wind+.012*N(arc*.62,y*.32),0)
    # Last two broad turns laid in the opposite direction to tuck away the end.
    end=mn(top-y,y-bottom)
    cross=h+.11*sin(a-.17*h)-a/pi+.095*sin(2*a-.6*h)
    overlap=h-turns*.64-.57*sin(a+phase)+.07*cos(a*2)
    c=mix(c,fold(cross,61),S(overlap,-.025,.02))
    c*=1-.55*band(overlap+.055,.055,.045)
    lip=end+1.2*sin(2*a+phase)+.48*sin(5*a+h)
    c=mix(c,fold(lip/14,134)*1.03,S(lip,14.2,12.9))
    c*=1-.48*band(lip-14,.83,1)
    c=mix(c,17+N(y*.2,z*.17)*5,S(lip,3,0))
    c+=S(side,.82,1)*loaded(arc,y)*19
    # Reflected skylight catches the outer fibres, never the seam centres.
    w=clip((abs(z)-13.1)*.24)
    c+=w*(.32+.68*loaded(arc*2,y*.57))*(20+18*S(side,-.6,.42))
    c+=28*band(lip-11.65,.8,1.3)*S(side,-.35,.4)
    c+=12*band(lip-4,.8,1.3)
    lift=S(abs(z)+1.1*rag(z,y),14.7,18.5)
    c+=lift*(11+28*loaded(arc,y*.69))*(.48+.52*S(side,-.96,-.2))
    c+=S(side,.62,.85)*band(lip-9,1.7,1.4)*loaded(y,arc)*51
    c*=.82+.18*S(end,0,9)
    return c

def blade(x,y,z,side,q):
    w=mx(.15,45*(1560-y)/1480)
    f=clip((y-80)/1480)
    p=z/w
    u=p*36+side*143
    wobble=rag(u,y)
    texture=wash(u+.018*y+2*sin(y*.043)+.9*wobble,y)
    light=mix(233,175,S(p,-.06,.08))
    c=light+texture*1.04+8*N(z*.096,y*.008)-4*side
    c-=28*band(p-.12,.034,.059)
    for a,b,tilt,tone,width in [(0,22,.052,-35,4.9),(54,8,-.066,-22,7),(104,-11,.087,14,7.6),(205,-21,.044,-35,4.2),(250,9,.04,40,7.7),(354,16,-.055,48,6),(436,-18,.061,-30,8),(528,9,.038,-31,6),(620,28,-.11,37,8),(721,-17,.085,-24,4),(820,10,-.06,-38,3.7),(974,-22,.1,-30,3),(1090,19,-.09,40,7),(1303,10,-.055,-36,6)]:
        c+=tone*drag(p*36-b-(y-a)*tilt,y,a+side*19,a+190,width)
    c=mix(c,246+texture*.58,band(p+.07+wobble*.015,.044,.02))
    c=mix(c,242+texture*.52,band(p+.05,.084,.045)*(.78+.3*N(y*.072,z)))
    # Drag a brush along each of the ground bevels with varying pressure.
    d=(1-abs(p))*39
    brush=d+1.7*wobble+2.2*N(d*.18,y*.033)+1.6*N(u*.35,y*.012)
    c=mix(c,244+texture*.46,S(brush,16,8)*.87)
    steel=84-19*p+wash(d,y)*1.57
    c=mix(c,steel,S(brush,7.25,5.6))
    c=mix(c,248+texture*.28,S(d+.79*wobble,3.3,.8)*(.25+.75*loaded(u,y*.55)))
    # Slower, soot-coloured wash where the white pointer sinks into its neck.
    base=y-80+abs(z)*.13
    c*=.64+.36*S(base+4*wobble,-16,26)
    sweep=y-72-.099*mx(abs(z)-12,0)**1.71
    c=mix(c,79+texture*1.48,S(sweep+wobble*2,8,-.5))
    c=mix(c,215+texture,band(sweep+1.9*wobble-5.3,1.65,1.87)*.88)
    c=mix(c,68+texture,S(y+.67*wobble,78,70))
    # Individually inked divisions, aligned across both faces. A clear wet
    # footprint at the scale edge, a broken chisel lift towards the middle.
    tick=np.round((y-120)/25)
    major=tick%4==0
    half=tick%4==2
    strength=N(tick*23+side,61.)
    length=W(major,1.41,W(half,.78,.41))*(.98-.1*f)+strength*.044
    t=(1-p)/length
    dy=y-(120+tick*25)+strength*(t-.5)*1.36+N(p*4+tick,side*12)*.54
    radius=W(major,7.6,W(half,4.4,2.65))*(1-.44*f)
    tip=(t-1)*w*length+N(y*.64,z*.07)*1.4
    cut=mx(abs(dy)+rag(y,z)*.84-radius*(1.08-.16*t),tip)
    a=(tick>=0)&(tick<=56)
    c=mix(c,53+texture*.36,S(cut,2.2,-1.2)*.39*a)
    c=mix(c,20+texture*.45+11*loaded(y,z)*clip(t)**3,S(cut,.7,-.58)*a*S(p,.987,.86))
    return c
def eye(x,y,z,turn,i):
    a=np.arctan2(z,y+360)
    u=abs(a)*45+sin(a)*7.5
    l=np.cos(a+.78)
    dr=rag(i*10,u)
    value=plane(i,[0,.35,.91,1.22,1.94,2.2,3,3.26,3.83,4.15,4.9,5.25,5.9,6.15,7,7.25,7.78,8],
                   [132,162,179,87,80,128,109,71,64,96,51,24,29,50,137,81,94,132])
    c=value+43*l+wash(10*i,u)*1.38
    c+=57*drag((i-7.43)*10+.036*(u-36),u,21,124,2.1)
    c-=34*drag((i-7.53)*10-.054*(u-54),u,16,88,2.45)
    c+=60*drag((i-3.27)*10+.044*(u-90),u,49,116,1.8)
    c=mix(c,26-11*l+wash(i*10,u)*.52,band(i-5.5,.63,.27))
    c=mix(c,223+wash(i*10,u),band(i-6.88,.12,.29)*S(l,.33,-.4))
    c=mix(c,239+wash(i*10,u)*.6,band(i-4.05,.085,.21)*S(l,.14,-.92))
    outer=mn(abs(i),abs(i-8))
    c=mix(c,242+dr*8,(band(outer,.35,.34)+band(i-2.64,.26,.34))*S(l,-.4,.87)*(.29+.78*loaded(i*10,u)))
    c=mix(c,222+dr*12,band(i-1.47,.56,.23)*S(l,-.22,.95)*loaded(i*10,u))
    c-=26*band(i+dr*.07-7.24,.048,.075)
    sweep=mn(abs(i-.17),abs(i-2.81))
    c=mix(c,245+dr*12,band(sweep,.18,.21)*loaded(i*10,u*.7)*S(l,-.74,.29))
    c=mix(c,214+dr*18,band(i-1.2,.53,.23)*loaded(i*10,u)*S(l,-.55,.04)*.53)
    c*=1-.18*band(i-5.6,.68,.26)
    c-=17*band(i-3.73,.12,.1)*S(l,.37,-.6)
    # Three strips run over the crown and return through the hole.
    s=a*45+sin(i*.7854)*1.64+sin(i*1.57+.1)*.52
    c*=.46+.54*S(abs(s),19,27)
    for j in [-1,1,0]:
        f=s-j*12.3
        fabric=(62+wash(f,i*11)*.95+18*sin(i*.7854+.3*j)+27*band(f+3,1,1.6)-42*band(f-5,1.6,1.3))
        c=mix(c,fabric*(.64+.36*S(i,5.87,7.2)),band(f,6.8,.74))
    lip=abs(z)+5*sin(a)-17
    c=mix(c,28+wash(z,y)*.74,band(lip,2,.9)*S(y,-342,-325)*.87)
    return c

def cord(c,x,y,z):
    # One knotted loop, cut tail laid against the haft. The frayed fibres,
    # like the corresponding occlusion shadow, are in the paint layer.
    a=np.arctan2(z,-x)
    s=17*a
    def strand(col,d,h,weight,mask):
        col=mix(col,31,band(d-1.4,weight+1.5,1.4)*mask*.8)
        val=plane(d/weight,[-1,-.75,-.31,0,.28,.71,1],[41,116,187,159,133,78,27])
        val+=27*sin(h*1.4-d*.81)+N(h,d)*13
        return mix(col,val,band(d,weight,.73)*mask)
    for dy in [-4,1]:
        c=strand(c,y-638+dy+1.72*sin(a+.3)+.5*sin(a*3-.35),s,3.22,1)
    d=s-6.1+3.1*sin((y-583)*.1)-.042*(637-y)
    c=strand(c,d,y,2.24,((y>=590+.65*d)&(y<638)))
    for off in (-1,0,1):
        c=mix(c,43+25*off,band(d-off*(1.45+.29*(590-y)),.52,.68)*((y<592)&(y>585.7+1.5*off)))
    r=(s-4.3)*.9+(y-638)*.46
    t=(y-638)*.86-(s-4.3)*.49
    c=strand(c,r,t,4.27,S(abs(t),8.2,6.4))
    c=strand(c,t-r*.45,r,3.24,S(abs(r),7.4,5.7))
    return c

def haft(x,y,z,u,v):
    a=np.arctan2(z,-x)
    l=cos(a+1.1)
    p=16*abs(a)+5*sin(a)
    br=rag(p,y)
    texture=wash(p+sin(y*.05)+br*.48,y)
    c=plane(l+.022*br,[-1,-.87,-.49,-.37,.09,.31,.79,1],[90,133,164,178,202,216,230,236])+texture*.96
    c=mix(c,247+.34*texture,S(l,.48,.89)*(.4+loaded(p,y)*.62))
    c=mix(c,240+texture*.48,band(l+.018*br+.61,.094,.117)*loaded(p,y*.76)*.72)
    c-=37*drag(z-12+.021*(y-461),y,196,536,5.5)
    c+=29*drag(z+.052*(y-220)+6,y,123,369,6)
    c-=26*drag(z-.067*(y-500)+5,y,435,687,4.7)
    c-=21*drag(z+.056*(y-380)-6,y,328,443,4.4)
    # A darker flat follows the receding side of the oval. The chalk edge
    # beside it is broken into a few long, broad strokes of light.
    shade=S(z+br*1.55,7.4,12.5)
    c=mix(c,91+texture*1.14+10*N(p*.08,y*.026),shade*(.92-.42*S(x,-3,-15)))
    c=mix(c,236+texture*.52,S(z+.93*br,15.2,17.9)*(.14+.67*loaded(p,y*.63)))
    c=mix(c,248+texture*.31,S(z+br,-12,-16)*(.61+.54*loaded(p,y)))
    c-=53*band(l+.96,.072,.08)*S(z,9,15)
    # A clot of ink under the socket gives way to dry white paint.
    c*=.55+.45*S(abs(y-720)+br*2,60,94)
    c*=.77+.23*S(abs(y+145)+br*2,33,59)
    c*=1-.33*band(y-98+br,15,16)
    c=mix(c,33+texture*.62,(band(y-661+br,2,1.1)+band(y-781+br,1.5,1)))
    ring=plane(l+.022*br,[-1,-.68,-.51,-.03,.36,.46,.89,1],[97,107,149,195,213,230,242,244])+texture*.9
    ring*=.65+.35*S(y+br*2,666,708)
    ring+=23*drag(z+.075*(y-715)+4,y,686,767,4)
    ring-=31*drag(z-.088*(y-710)-3,y,674,750,6)
    ring=mix(ring,230+texture,band(y-669+br,1.8,1.45)*.75)
    ring=mix(ring,247+texture*.4,band(y-771+br,4,3)*.74)
    c=mix(c,ring,band(y-720,56,.97))
    c=mix(c,237+texture*.52,S(y,831,838))
    knob=plane(y+.9*br,[-360,-354,-347,-342,-335,-331,-327,-321,-317],[63,81,132,170,221,219,183,137,107])
    knob+=texture+.26*z+44*l
    c=mix(c,knob,S(y,-317,-321))
    for low,high,n,phase in [(-315,-185,7,.43),(-111,100,10,2.1)]:
        region=(y>low-3)&(y<high+3)
        c[region]=mix(c[region],linen(x[region],y[region],z[region],low,high,n,phase),
                      band(y[region]+br[region]*1.1-(low+high)/2,(high-low)/2,.84))
    r=(y>579)&(y<653)
    c[r]=cord(c[r],x[r],y[r],z[r])
    return c

def wing(x,y,z,side,q):
    # Pull outwards in a fan from the root to the grind. The belly is a
    # separate dark stone-ground plane, darkest against the enamel.
    h=y-720
    edge=170-W(y>728,18*((y-728)/84)**2,39*((y-728)/116)**2)-z
    u=h*89/(z+39)+side*171
    top=plane(z,[10,34,74,111,148,170],[762,756,760,779,808,817])-y
    heel=y-plane(z,[10,33,65,89,109,131,170],[678,687,675,656,631,612,603])
    ragged=rag(u,z)
    wash1=wash(u+ragged*.72+1.5*sin(.056*z),z)
    c=221+wash1*1.09+N(z*.03,u*.06)*8
    c-=22*S(u-side*171,-4,-36)
    c=mix(c,242+wash1*.54,S(u-side*171,1,32)*.9)
    c=mix(c,153+wash1*1.12,S(heel+ragged*2,43,7)*.74)
    b=u-side*171
    # Loaded light pulled towards the toe. Dry turn coming back from the heel.
    c-=43*drag(b+7+.038*(z-70),z,12,127,6.7)
    c+=51*drag(b+1-.12*(z-61),z,34,144,6.6)
    c+=36*drag(b+17+.072*(z-82),z,58,166,6.4)
    c-=35*drag(b-11-.18*(z-69),z,29,119,4.8)
    c-=45*drag(heel-11-.087*(z-47),z,41,112,4.8)
    c+=63*drag(heel-18+.08*(z-68),z,62,126,5)
    c+=51*drag(heel-7+.043*(z-62),z,22,103,3.2)
    c-=26*drag(top-11-.14*z,z,77,180,5.1)
    c=mix(c,77+wash1,S(heel+ragged,7,1))
    c=mix(c,247+wash1*.37,S(top+ragged*2,16,2)*.88)
    c=mix(c,244+wash1*.49,S(heel+ragged*1.34,4,0)*loaded(u,z))
    c*=.59+.41*S(z+2*ragged,23,52)
    d=edge+rag(edge,y)*1.51
    ground=plane(d,[0,4,11,19,23,26],[123,98,71,52,25,28])+wash(edge,y)*1.22
    ground+=S(h,-3,92)*23
    ground+=54*drag(edge-10+.065*(y-749),y,697,798,4.6)
    ground+=29*drag(edge-12-.062*(y-690),y,629,699,4.2)
    c=mix(c,ground,S(d,26,24))
    c=mix(c,238+wash1*.42,band(d-27,.88,1.4)*(.24+.77*loaded(d,y)))
    c=mix(c,245+wash1*.28,S(d,6.4,.61)*(.21+.92*loaded(d,y*.76)))
    c+=30*drag(d-20-.017*h,y,658,749,2.9)
    c-=23*drag(b-21+.055*z,z,54,161,4.9)
    return c

def bill(x,y,z,side,q):
    # Measure height in the cross-section even as the bill turns down.
    t=W(side<.5,plane(q,[0,.17,.29,.87,1],[0,0,.086,.91,1]),
          plane(q,[0,.17,.29,.87,1],[1,1,.91,.086,0]))
    s=-z+mx(0,711-y)*.73
    v=52*t
    br=rag(v,s)
    dr=wash(v+sin(s*.064),s)
    c=plane(t+br*.017,[0,.07,.14,.32,.41,.7,.83,.9,1],[15,17,25,34,47,53,77,107,150])+dr*.95
    c+=18*S(s,137,216)
    c+=49*drag(v-34+.07*(s-104),s,36,186,5.3)
    c-=32*drag(v-28+.058*(s-46),s,24,159,4.2)
    c+=26*drag(v-20+.092*(s-113),s,65,194,4.7)
    c=mix(c,193+dr,S(t+.034*br,.83,.96)*.78)
    c=mix(c,243+dr*.62,S(t+br*.053,.85,.98)*(.13+loaded(v,s*.85)))
    c=mix(c,132+dr,S(t+.03*br,.12,.027)*loaded(v,s)*.64)
    # The broad upper facet is still blackened iron with a broken rim on
    # either shoulder. Avoid a white stripe across the tip in rear views.
    qtop=(side>.5)&(q<.17)
    across=q/.17
    lit=band(across-.51,.23,.19)*qtop
    c=mix(c,95+dr*1.31,lit)
    c=mix(c,52+dr,S(s,147,209)*S(t,.55,1)*.45)
    c*=.62+.38*S(-z+br,18,48)
    return c

def paint(label,coords):
    x,y,z,u,v=coords.T
    if label=='binding':c=linen(x,y,z,-302,70,18,.69)
    elif label=='end':c=W(y>0,208+z*1.4,64-z*1.5)+wash(x,z)
    elif label=='peentip':c=86+wash(x,z)
    elif label=='spine':c=W(y>720,237,97)+wash(x,z)
    elif label=='grind':c=95+wash(x,z)
    else:c=globals()[label](x,y,z,u,v)
    if label=='wing' or label=='bill' or label=='spine':
        # painted socket has a rolled edge visible on both broad faces
        d=abs(z)+.55*rag(z,y)
        f=cos(np.arctan2(z,-x)+1.1)
        ferrule=plane(f,[-1,-.6,-.25,.35,.68,1],[106,132,179,222,229,238])+wash(z,y)*.85
        ferrule*=.64+.36*S(y,661,710)
        ferrule=mix(ferrule,50+wash(z,y),S(d,16.3,22.8))
        ferrule=mix(ferrule,218+wash(z,y),band(d-16.7,1.33,.96)*.74)
        c=mix(c,ferrule,S(d,26.4,23.8))
    if label in ('wing','bill','haft','spine'):
        # Continuous turns at the rims of the pressed socket.
        d=abs(y-720)+rag(y,z)*.7
        w=band(d-43,1.8,1.37)*S(abs(z),29,24)
        c=mix(c,54+wash(y,x),w*.81)
        c=mix(c,230+wash(y,z),band(d-46,1,1.6)*S(abs(z),29,24)*.86)
    return np.clip(c,9,248)

def atlas(m,aa=2):
    # Evaluate the stroke field on the actual triangle surfaces in texture space.
    n=512*aa
    field=np.zeros((n,n,5),dtype='f')
    mask=np.zeros((n,n),np.uint8)
    labels=list(dict.fromkeys(k for k,p in m.faces))
    for key,p in m.faces:
        a=np.array(p)
        t=a[:,1:3]*aa
        i,j=np.floor(t.min(0)).astype(int)
        b,d=np.ceil(t.max(0)).astype(int)
        yy,xx=np.mgrid[j:d,i:b]
        pts=np.array([xx.ravel()+.5,yy.ravel()+.5,np.ones(xx.size)]).T
        wts=pts@np.linalg.inv(np.c_[t,np.ones(3)])
        ids=wts.min(1)>-1e-7
        v=yy.ravel()[ids];u=xx.ravel()[ids]
        mask[v,u]=labels.index(key)+1
        field[v,u]=wts[ids]@np.c_[m.v[a[:,0].astype(int)]*1000,a[:,3:]]
    canvas=np.zeros((n,n),'f')
    for i,k in enumerate(labels):
        valid=mask==i+1
        canvas[valid]=paint(k,field[valid])
    # Extrude actual edge texels before filtering. No wrap to opposite borders.
    for i in range(aa*10):
        padded=np.pad(canvas,1)
        total=np.zeros_like(canvas)
        count=np.zeros_like(mask)
        for y,x in [(1,0),(1,2),(0,1),(2,1),(0,0),(2,2),(0,2),(2,0)]:
            t=padded[y:y+n,x:x+n]
            total+=t;count+=t>0
        canvas=np.where(canvas==0,total/np.maximum(count,1),canvas)
    gray=canvas.reshape(512,aa,512,aa).mean((1,3))
    gray[gray==0]=61
    # A warm black, neutral middle wash, chalk light.
    return np.uint8(np.clip((gray[:,:,None]*[1.01,.995,.968])+[1,0,1],0,255))

if __name__=='__main__':
    import form
    from PIL import Image
    for m in [form.needle(),form.axe()]:
        Image.fromarray(atlas(m)).save('tmp/'+m.name+'.jpg',quality=97,subsampling=0)
