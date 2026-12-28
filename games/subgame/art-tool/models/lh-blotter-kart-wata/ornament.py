"""Brushwork and the stamped cloud insignia. Coordinates in atlas pixels."""
from bake import *
def cloud(x,y):
    d=np.hypot(x*.85,y+10)-12
    d=mn(d,np.hypot(abs(x)-16,y-1)-13)
    return mn(d,np.hypot(x,y-9)-12)
def wings(c,X,Y):
    x=abs(X)
    y=(Y-108)*.98
    # Three separate swept quills on either side of the cotton boll.
    t=x*.021
    r1=mx(29-x,mx(x-103+y*.69,abs(y+11+2.8*t)-5.35))
    r2=mx(29-x,mx(x-97+y*.69,abs(y+0.2+1.2*t)-3.95))
    r3=mx(26-x,mx(x-90+y*.69,abs(y-9+.8*t)-3.35))
    r=mn(r1,mn(r2,r3))
    d=cloud(X*.86,y)
    shadow=edge(r-3,4)
    c=mix(c,'6b0c0b',.66*shadow)
    c=mix(c,'6f2418',edge(r-1.6,.88))
    gold=grad(r,(-4,'ffb624'),(-2,'ffde48'),(.05,'fff9ba'),(1,'9e3111'))
    gold=add(gold,(32,43,49),bell((x-67)/9))
    c=mix(c,gold,edge(r-.56,.68))
    c=mix(c,'741016',.86*edge(d-10,4))
    c=mix(c,grad(d,(1,'ffe773'),(3,'fff193'),(5.4,'d7570b'),(6.3,'fff7aa'),(8,'ffad1b'),(9,'972005')),edge(d-8.6,.6))
    c=mix(c,'913019',edge(d-1.6,.68))
    pearl=grad(y,(-20,'fffefa'),(-5,'fff2ca'),(9,'ffd390'),(20,'cf773e'))
    pearl=mix(pearl,'bd6441',s(-4.5,.6,d)*.72)
    pearl=add(pearl,(62,58,81),blob(x-18,y+2,9,8)+blob(X+3,y-7,11,9))
    # small rolled edge in the middle of the cloud
    xx=X*.82;yy=y-2
    a=atan(yy,xx)
    z=np.hypot(xx,yy)
    q=mn(abs(z-(6+a*1.9)),abs(z-(17.94+a*1.9)))
    pearl=mix(pearl,'ce7840',bell(q/1.48)*s(16,6,z)*.88)
    c=mix(c,pearl,edge(d+.55,.7))
    return c

@lru_cache(maxsize=2)
def strokes(wool):
    # Flow lines of the locks. Cubic paths painted with a pressure profile.
    if wool:
        paths=[
        (1.2,[(297,156),(311,148),(296,130),(286,144),(267,170),(296,207),(318,183),(350,150),(314,74),(262,78)]),
        (.92,[(306,188),(293,216),(255,207),(247,165),(236,107),(277,46),(340,26)]),
        (.88,[(213,158),(209,176),(233,171),(234,147),(235,114),(200,108),(189,143),(176,189),(194,216),(218,220)]),
        (.56,[(245,147),(237,198),(212,207),(200,185)]),
        (.83,[(345,212),(359,176),(354,124),(322,108)]),
        (1.14,[(403,150),(414,137),(429,153),(419,172),(404,198),(371,174),(377,133),(383,82),(453,69),(464,143)]),
        (.82,[(372,215),(402,223),(444,193),(440,150)]),
        (.8,[(455,222),(443,177),(461,131),(484,130)]),
        (1.24,[(528,151),(517,142),(520,125),(534,128),(558,135),(545,185),(523,183),(476,178),(481,94),(545,72),(563,66),(589,71),(600,84)]),
        (.9,[(-35,218),(15,227),(10,133),(61,134),(87,135),(99,173),(72,201)]),
        (.82,[(15,200),(44,196),(34,150),(67,157)]),
        (.87,[(126,166),(115,177),(105,161),(114,145),(130,112),(164,150),(148,185),(137,213),(105,230),(88,213)]),
        (1.01,[(97,172),(79,135),(99,86),(134,85),(168,84),(177,139),(164,156)]),
        (.45,[(133,75),(187,69),(176,141),(211,104)]),
        (.40,[(401,60),(472,36),(519,58),(511,86)])]
        width,h=546,274
    else:
        paths=[
          (.76,[(-53,824),(-31,818),(-15,832),(1,821),(17,811),(16,790),(41,795),(59,799),(47,820),(40,811)]),
          (.84,[(332,820),(350,790),(373,807),(375,785)]),
          (.66,[(364,814),(372,819),(393,813),(384,797)]),
          (.68,[(40,776),(59,769),(57,791),(77,794)]),
          (.8,[(72,826),(87,805),(65,792),(84,781)]),
          (.66,[(144,785),(178,791),(151,820),(182,819)]),
          (.82,[(163,831),(193,829),(200,796),(217,804),(229,810),(213,824),(211,815)]),
          (.72,[(226,782),(260,781),(245,815),(269,815)]),
          (.56,[(191,783),(172,804),(205,808),(207,792)]),
          (.64,[(275,841),(248,842),(241,817),(222,827)]),
          (.8,[(311,821),(325,807),(307,797),(336,780)])]
        width,h=404,190
    out=np.zeros((h,width),np.float32)
    halo=np.zeros_like(out);bright=np.zeros_like(out)
    for pressure,curve in paths:
        p=np.array(curve,dtype=float)
        p[:,0]-=6
        if not wool:p[:,1]-=704
        for j in range(0,len(curve)-2,3):
            ts=np.linspace(0,1,70)[:,None]
            q=(1-ts)**3*p[j]+3*ts*(1-ts)**2*p[j+1]+3*ts**2*(1-ts)*p[j+2]+ts**3*p[j+3]
            for l,(x,y) in enumerate(q):
                u=(j/3+l/69)/(len(p)//3)
                f=s(1,.65,u)*s(0,.115,u)
                rad=(7.6 if wool else 3.8)*pressure*(.52+.48*f)
                ext=int(rad*4.1+1)
                yy,xx=np.mgrid[round(y)-ext:round(y)+ext+1,round(x)-ext:round(x)+ext+1]
                a=xx-x;b=(yy-y)*(.72 if wool else 1.06)
                ix=(yy.clip(0,h-1),xx%width)
                g=(a*a+b*b)**.5/rad
                v=f*pressure
                out[ix]=mx(out[ix],v*(.45*bell(g/1.15)+.55*bell(g/.46)))
                halo[ix]=mx(halo[ix],v*bell(g/2.48))
                bright[ix]=mx(bright[ix],v*bell(np.hypot(a-rad*.18,b-rad*1.5)/(rad*1.38)))
    return out,halo,bright

def curls(c,U,D,wool):
    shadow,halo,hi=strokes(wool)
    # Bilinear interpolation of the painted pressure masks.
    H,W=shadow.shape
    u=U-6; v=clip(D-(0 if wool else 704),0,H-1.01)
    i=np.int32(u);j=np.int32(v)
    def sample(m):
        return ((1-u+i)*(m[j,i%W]*(1-v+j)+m[j+1,i%W]*(v-j))+(u-i)*(m[j,(i+1)%W]*(1-v+j)+m[j+1,(i+1)%W]*(v-j)))
    a=sample(shadow);b=sample(halo);h=sample(hi)
    c=add(c,(-36,-59,-74),a*.72+b*.45)
    c=add(c,(54,52,57),h*.66)
    return c
