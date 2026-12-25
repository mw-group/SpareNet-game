"""Cupped rose. The sculpt and albedo share a polar pattern taken about
the inclined axis of the bud. The upper edge of each petal disappears
behind the next one, leaving an unbroken surface beneath the roof."""
import math
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

# angle, radius: shoulder, broad sweep and tucked tip, from outer to inner
PETALS = (
    ((-1.16,-.75,-.42,.00,.47,.93,1.25,1.89,2.39,2.77),
     (1.28,.92,.691,.519,.452,.415,.429,.497,.656,1.26)),
    ((1.19,1.64,2.15,2.88,3.61,4.18,4.83,5.41,5.98,6.43),
     (1.27,.84,.622,.456,.319,.424,.514,.589,.834,1.29)),
    ((-2.77,-2.1,-1.45,-1.0,-.47,.04,.51,.95,1.41),
     (.918,.57,.421,.409,.353,.282,.266,.373,.84)),
    ((-.45,.06,.62,1.24,1.8,2.45,3.07,3.6,4.17),
     (.746,.458,.319,.231,.215,.274,.387,.56,.83)),
    ((2.03,2.71,3.36,4.13,4.62,5.13,5.66,6.32),
     (.687,.369,.214,.186,.189,.237,.29,.57)),
    ((-1.9,-1.37,-.83,-.27,.31,.92,1.54,2.1,2.82),
     (.47,.255,.175,.137,.095,.105,.162,.261,.47)),
    ((.01,.88,1.63,2.29,2.99,3.53,4.13,4.79,5.48),
     (.456,.195,.096,.077,.088,.104,.114,.159,.41)),
    ((2.64,3.24,4.0,4.59,5.57,6.15,6.86,7.64,8.59),
     (.151,.121,.083,.066,.047,.031,.018,.006,0.0)),
)
WIDTHS=(.32,.36,.303,.201,.164,.142,.085,.098)
# cubic Hermite spans with horizontal tangents on rolled tips
def coefficients(t,r):
    t=np.array(t)
    r=np.array(r)
    h=np.diff(t)
    s=np.diff(r)/h
    dr=np.r_[s[0],np.where(s[1:]*s[:-1]>0,(s[1:]+s[:-1])/2,0),s[-1]]
    p=h*dr[:-1];q=h*dr[1:]
    return t,h,np.stack([r[:-1],p,3*np.diff(r)-2*p-q,-2*np.diff(r)+p+q],1)
CURVES=[coefficients(*k) for k in PETALS]

def crest(a,i):
    t,h,coef=CURVES[i]
    u=(a-.5*(t[0]+t[-1])+np.pi)%(np.pi*2)-np.pi+.5*(t[0]+t[-1])
    idx=np.clip(np.searchsorted(t,u)-1,0,len(h)-1)
    x=(u-t[idx])/h[idx]
    c=coef[idx]
    rad=((c[...,3]*x+c[...,2])*x+c[...,1])*x+c[...,0]
    return np.where((u<t[0])|(u>t[-1]),1.6,rad)

def polar(p):
    # The crown tips toward the back, allowing the heart to be seen from a low angle.
    x=-p[0]/.76
    y=(p[1]+.018)/.752
    z=(p[2]-1.018)/.727
    b=.97319*y-.23*z
    return math.atan2(x,b),math.atan2(math.hypot(x,b),.23*y+.97319*z)*2/math.pi

def pos(a,r,d):
    phi=r*math.pi*.5
    x=math.sin(a)*math.sin(phi)
    b=math.cos(a)*math.sin(phi)
    y=.97319*b+.23*math.cos(phi)
    z=.97319*math.cos(phi)-.23*b
    return Vector((-(.76+d)*x,-.018+(.752+d)*y,1.018+(.727+d)*z))

def cap(m,grid):
    # boundary follows both eye sockets. No faces lie beneath the petals.
    rim=grid[5][4:25]+[grid[t][-4] for t in [6,7]]+grid[8][-4:]+grid[8][:5]+[grid[t][4] for t in [7,6]]
    ids=list(rim)
    def point(a,r):
        return Vector((math.sin(a)*r,math.cos(a)*r))
    points=[point(*polar(m.p[v])) for v in rim]
    outer=len(rim)
    def limit(a):
        u=point(a,1)
        for j in range(outer):
            v,w=points[(j-1)%outer],points[j]
            if v.cross(u)*w.cross(u)<=0 and v.dot(u)>0:
                return v.cross(w)/(u.cross(w-v))

        raise ValueError(a)

    def sculpt(a,r,depth,space):
        uv=point(a,r)
        if min((p-uv).length for p in points)<space or r>limit(a)-.044:return
        points.append(uv)
        ids.append(m.v(pos(a,r,depth)))
    sculpt(0,0,-.007,.02)
    for i,count in enumerate((17,19,11,10,8,6,3)):
        # Paired loops at the lip, separated by a short, rounded return.
        aa=np.linspace(*[PETALS[i][0][j] for j in (0,-1)],201,endpoint=True)
        rr=crest(aa,i)
        top=np.array([limit(a) for a in aa])
        for k in range(i):top=np.minimum(top,crest(aa,k))
        valid=np.where(rr<top-.035)[0]
        aa=aa[valid]
        rr=rr[valid]
        length=np.r_[0,np.cumsum(np.hypot(np.diff(aa)*rr[1:],np.diff(rr)))]
        for t in np.linspace(0,length[-1],count):
            a=float(np.interp(t,length,aa))
            r=float(crest(a,i))
            h=min(1,r/.33)
            d=.028*h
            sculpt(a,r+.009,d,.049 if i<5 else .042)
            sculpt(a,r-.042*h-.009,-d*.46,.035 if i<5 else .033)
    for a in np.arange(-math.pi,math.pi,.402):
        r=.5*(limit(a)+min(float(crest(a,j)) for j in (0,1)))
        sculpt(a,r,.006,.153)
    edges=[(i,(i+1)%outer) for i in range(outer)]
    vs,es,fs,orig,_,_=delaunay_2d_cdt(points,edges,[list(range(outer))],1,.00001,True)
    print('rose vertices',len(vs)-outer,'rim',outer)
    assert all(len(s)==1 for s in orig) and len(vs)==len(ids)
    m.chart('rose',355,307)
    def uv(p):
        return (.5+p.x/2.1,.498+p.y/1.735)
    for f in fs:
        indices=[orig[j][0] for j in f]
        m.face([ids[j] for j in indices],[uv(points[j]) for j in indices])
