"""One continuous set of brush coordinates around the scalp."""
import numpy as np
from numpy import abs,sin,cos,exp,sqrt,pi
def sm(a,b,v):
    t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def spline(s,t,pts):
    # piecewise cubic Hermite
    pts=np.asarray(pts)
    t=np.asarray(t)
    idx=np.searchsorted(t,s).clip(1,len(t)-1)-1
    slopes=np.diff(pts)/np.diff(t)
    tangents=np.r_[slopes[0],.5*(slopes[:-1]+slopes[1:]),slopes[-1]]
    dx=t[idx+1]-t[idx]
    u=np.clip((s-t[idx])/dx,0,1)
    return pts[idx]+(3-2*u)*u*u*(pts[idx+1]-pts[idx])+u*(1-u)*dx*((1-u)*tangents[idx]-u*tangents[idx+1])
def guides(x,d,t):
    # Azimuth around an oblique, curved axis through the parting and nape.
    # All brush strokes are continuous in 3D across UV islands, up to the neck.
    z=315-t
    p=.65*d+.76*z
    h=.65*z-.76*d
    shift=spline(p,[-336,-292,-224,-116,34,189,282,316],[-161,-122,-77,-33,13,52,59,59])
    ho=spline(p,[-336,-282,-173,0,172,235,296,334],[-55,-39,-19,1,-22,-57,-89,-87])
    shift-=sm(417,559,t)*sm(26,-159,d)*66
    ho-=sm(409,563,t)*sm(26,-132,d)*46
    u=x-shift
    v=h-ho
    # Ease the root of the part out along the forehead, away from a single point.
    v+=sm(193,266,d)*sm(190,62,abs(u))*(175-t-v)
    return np.arctan2(np.hypot(u,v),p)*180/pi,np.arctan2(u,v)*180/pi
def mix(a,b,t):
    t=np.asarray(t)[...,None]
    return np.asarray(a)*(1-t)+np.asarray(b)*t
def bell(x):
    return exp(-x*x)

def strokes(angle,travel):
    # Clusters split and rejoin. A few taper fine, others have a wide edge.
    q=angle+.22*sin(angle*.71+travel*.067)+.42*sin(angle*.37-travel*.093)+.9*sin(angle*.12+travel*.091)
    p=travel*pi/180
    return (.045*cos(q*1.31+sin(5*p)+2*sin(q*.28))+
            .033*sin(q*1.96-.81*sin(q*.63+4*p)+2.3*sin(9*p+q*.07))+
            .05*sin(q*2.94+2.1*sin(6*p+q*.49))+
            .043*cos(q*4.22-.6*sin(q*.64-12*p))+
            .034*sin(q*6.08+.14*travel+1.4*cos(q*.51+.17*travel))+
            .029*cos(q*7.25+.8*sin(q*1.76-travel*.2))+
            .055*sin(q*.84+sin(3*p+q*.13)))

def silver(f,reflection,detail,shade):
    # Grey stays warm at the core, picking up red from adjacent locks.
    arc=bell((f-.02)/.92)
    value=.105+.454*arc+.156*bell((f+.46)/.36)+.11*bell((f-.27)/.29)-.098*bell((f-.57)/.12)
    value+=detail*.77+.038*sin(f*18+detail*2)+reflection
    rgb=mix([74,39,32],[255,232,208],value)
    return rgb*shade[...,None]

def brush(x,d,t):
    p,a=guides(x,d,t)
    # The strands change course with the comb, first up and out, then
    # down behind the ears. Broader intervals on the right for the grey.
    line=spline(p,[0,14,33,47,64,86,108,128,147,161,180],
                 [72,74,97,106,100,91,76,58,37,24,58])
    lineR=spline(p,[0,19,43,65,89,112,140,161,180],
                 [53,67,86,89,83,86,97,108,111])
    root=spline(p,[0,24,44,70,96,123,148,166,180],[0,-1,1,3,-4,-4,7,10,12])
    R=a>root
    m=abs(a-root)
    r=sm(0,70,m)
    span=np.where(R,lineR-root,line+root)
    j=m-(span-83)*r
    j+=sm(102,150,p)*sm(74,49,m)*(m*83/np.maximum(span,42)-j)
    j+=sm(0,23,m)*sm(83,39,j)*(3.7*sin(p*.088+.36+j*.04)+2.1*sin(p*.054-j*.087))*np.where(R,1,-.68)
    j+=sm(82,135,p)*sm(0,33,m)*sm(81,39,m)*(1.6*sin(j*.092+.078*p)+cos(j*.156-.03*p))
    j+=sm(115,143,p)*sm(166,148,p)*np.where(R,3.4,-1.2)*sm(0,14,m)
    # Define the gesture of each large lock with a tapered dark underside,
    # a curved crest, and broken reflected light.
    bandsR=[0,26,41,69,87,106,118,144,183,208]
    bandsL=[0,31,48,71,92,106,122,144,181,206]
    q=np.where(R,np.interp(j,bandsR,np.arange(len(bandsR))),np.interp(j,bandsL,np.arange(len(bandsL))))
    i=np.floor(q)
    f=q-i
    strands=np.where(R,j,-j)
    stroke=strokes(strands,p)
    stroke+=.077*sin(.67*strands+1.07*sin(.061*p+strands*.176))*sm(70,99,p)*sm(151,120,p)
    fl=.035*sin(1.9*i+.057*p)
    c=f-.51-fl
    crest=bell((c+.085)/.36)
    wave=sin(.078*p+cos(i*.9)+.94*i)
    taper=.85+.15*wave
    groove=np.minimum(abs(f),abs(1-f))
    # Local occlusion and a catchlight that follows each curl
    val=.36+(.205*crest+.08*bell((c+.26)/.17)+.038*bell((c-.15)/.078))*taper
    val-=.11*bell(groove/.141)+.069*bell(groove/.041)
    val+=.06*cos(.56*j+.06*p)+.031*cos(.28*j-.085*p)+.095*wave
    val+=1.22*stroke*sm(3,28,p)*sm(169,139,p)
    val+=.235*bell((p-30-7*sin(j*.13))/14)*sm(0,27,j)*sm(88,60,j)*(1-.67*R)*(.39+.61*crest)
    val+=.165*bell((p-96-9*sin(j*.088))/19)*(.22+.78*crest)
    val+=.048*sin(.155*p+.15*j)
    val-=.136*sm(61,97,j)*sm(152,90,p)
    val+=.065*cos(.42*j+1.9*sin(.032*p)+.02*p)
    # A few brighter brushes on the high waves, broken across the tips.
    halo=bell((p-40+8*cos(.115*j))/11)*sm(19,57,j)*sm(79,65,j)
    val+=halo*(.1+.066*stroke)*(.72-.69*R)
    val+=.118*bell((p-111-8*sin(.051*j))/15)*crest
    val+=.054*sm(82,107,p)*cos(.074*p+j*.42)*sm(145,119,p)
    val-=.14*sm(17,74,m)*sm(25,9,p)
    # Visible part at the front. Avoid continuing it down the back.
    val-=.043*sm(104,138,p)*sm(165,148,p)
    part=exp(-m*(.21+.16*sm(29,54,p)))
    val=val-.235*part*sm(65,42,p)+.15*part*sm(47,83,p)
    val+=.53*bell(m/(.71+.61*sm(40,12,p)))*sm(60,40,p)*sm(1,14,p)
    val-=.10*bell(m/5.5)*sm(59,36,p)
    val+=.04*bell((m-10)/5)*sm(60,30,p)
    light=.89+.1*sm(318,61,t)+.097*sm(0,-210,x)-.1*sm(162,340,x)
    light*=1-.23*sm(330,570,t)-.15*sm(86,116,j)
    light*=1-.37*sm(17,1,p)-.1*sm(128,164,p)
    warm=mix([53,12,12],[224,89,44],np.clip(val,0,1))
    warm+=np.maximum(val-.56,0)[:,None]*[15,54,38]
    warm=warm*light[:,None]
    # Centre this lock in angular space. Increase its width around the
    # roots to compensate for convergence and let the red show underneath.
    extent=spline(p,[0,16,35,66,95,126,149,167],[10,13,13,9.4,7.8,8.5,13,21])
    # This sweep bends round the occiput to catch the outer strand of
    # the braid. The colour reaches the nape just behind her ear.
    line=spline(p,[0,14,33,47,64,86,103,116,129,138,146,154,160,167,180],
                 [72,74,97,106,100,91,81,69,52,36,22,11,-1,-10,-18])
    extent+=sm(116,158,p)*4-2.6*bell((p-142)/10)
    f=(a+line)/extent
    detail=strokes((a+line)*1.28,p)
    edge=abs(f)+.37*detail
    silvercol=silver(f,.09*bell((p-49)/15)+.06*bell((p-101)/12),detail,light)
    mask=sm(1.24,.74,edge)*sm(9,22,p)*sm(180,169,p)*sm(-5,-49,x)
    return mix(warm,silvercol,mask)

def connect(u,v,col):
    # Continue behind her ear into the first crossing of the existing plait.
    s=v*450
    mid=spline(s,[0,19,37,57,89],[.927,.925,.875,.803,.72])
    arc=(u-mid+.5)%1-.5
    f=arc/(.065+.041*sm(0,30,s))
    detail=strokes(f*10,s+150)
    ribbon=silver(f,.065*bell((s-31)/17),detail,.619+.17*sm(0,34,s))
    return mix(col,ribbon,sm(1.22,.59,abs(f)+.33*detail)*sm(79,44,s))
