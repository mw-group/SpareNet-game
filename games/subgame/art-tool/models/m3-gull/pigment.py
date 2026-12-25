"""Gouache pass. All colours in display sRGB. Geometry, paint coordinates and
occlusion are evaluated only during authoring, with a single albedo at runtime."""
import numpy as np, bpy, os
from numpy import exp, maximum as mx, minimum as mn, sin, cos, pi, sqrt
from atelier import sample_mesh,expand
import sculpt as S
def sat(x):return np.clip(x,0,1)
def fade(x,a,b):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def lerp(x,y,t):
    t=sat(np.asarray(t))[...,None]
    return np.asarray(x)*(1-t)+np.asarray(y)*t
def col(t,k):return np.asarray(t)[...,None]*np.array(k)
def blob(x,y):return exp(-x*x-y*y)
def oval(x,y,r=1,blur=.1):return fade(np.hypot(x,y),r+blur,r-blur)
def rect(x,y,w,h,r):
    a=abs(x)-w+r;b=abs(y)-h+r
    return np.hypot(mx(a,0),mx(b,0))+mn(mx(a,b),0)-r
def sample(a,x,y):
    x=np.clip(x-.5,0,a.shape[1]-1.001);y=np.clip(y-.5,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    u=(x-i)[...,None];v=(y-j)[...,None]
    return (1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])
def study():
    im=bpy.data.images.load(os.path.abspath('design.png'))
    a=np.empty(im.size[0]*im.size[1]*4,'f');im.pixels.foreach_get(a)
    return a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255
def gold(a,b,t):
    return lerp([139,60,17],[255,179,39],.57+.39*cos(a)+.28*t)+col(fade(b,.6,1),[54,82,102])
def badges(C,x,y,back,depth):
    # Stitched crossbody harness, buckle with raised rolled edges and a pin
    dx=x+.10;dy=y-.831
    u=dx*.80-dy*.60;v=dx*.6+dy*.80
    # Carry the return run under the tail rather than over the tail fan.
    rear=fade(depth,-.223,.059)
    v=v*(1-rear)+rear*(y-(.618-.432*x+.711*x*x+.136*fade(x,.016,-.321)))*.928
    u=u*(1-rear)+rear*.352*np.arctan2(x,depth)
    w=abs(v)
    C=lerp(C,[86,46,50],fade(abs(v+.016),.098,.044)*.53)
    leather=lerp([98,43,30],[166,87,45],.56+5*v+.05*sin(u*100))
    leather+=col(exp(-((w-.044)/.0028)**2),[58,56,34])-col(fade(w,.043,.055),[55,30,26])
    leather=lerp(leather,[241,173,94],fade(abs(w-.035),.0026,.0015)*fade(cos(345*u),-.55,-.16))
    leather=lerp(leather,[38,18,27],oval(((u+.02)%.049-.0245)/.005,v/.005)*fade(u,.084,.10)*(1-back))
    C=lerp(C,leather,fade(w,.054,.05))
    plain=C
    d=rect(u,v,.059,.072,.019)
    C=lerp(C,[50,24,20],fade(d,.013,.003)*fade(d,-.034,-.016)*.86)
    wire=-abs(d+.009)
    g=gold(d*110,fade(v,-.04,.055)*.52+.48*exp(-((d+.005)/.003)**2),v*6)
    g+=col(blob((u+.044)/.009,(v-.054)/.012),[112,122,126])
    C=lerp(C,g,fade(wire,-.012,-.0085))
    return lerp(lerp(C,[255,185,68],fade(rect(u-.031,v,.031,.006,.005),.002,-.002)),plain,back)
def feathers(u,v):
    # Broken scallops, second brush along the upper lip and to either side
    i=np.floor(v);d=(u+i*.5+.06*sin(i*2))%1-.5
    f=(v%1)-.66+.37*(2*d)**2
    q=exp(-(f/.081)**2)*.70+exp(-((f-.11)/.23)**2)*.36
    return q-.52*exp(-((f+.15)/.15)**2)-.22*exp(-((d+.12)/.26)**2)
def eyes(C,x,y,z,front):
    h=abs(x);s=np.sign(x)
    # The mask follows the gentle upsweep at the outer canthus.
    a=(h-.125)/.078;b=(z-1.261-.011*a)/.061
    C=lerp(C,[255,145,94],blob((h-.181)/.069,(z-1.173)/.036)*.62)
    C=lerp(C,[136,69,44],oval(a,b-.12,1.21,.48)*.70)
    C=lerp(C,[255,232,187],oval(a,b+.04,1.16,.21))
    lid=b+.06-.27*mx(a,0)**2
    mask=oval(a,lid,1.02,.055)
    C=lerp(C,[53,24,28],mask)
    scl=lerp([255,247,224],[173,105,72],fade(b,.06,.85))
    C=lerp(C,scl,oval(a,lid+.086,.899,.046))
    i=(h-.115)/.054;j=(z-1.256)/.053
    d=np.hypot(i,j);disc=oval(i,j,1,.048)*mask
    C=lerp(C,[67,29,12],disc)
    iris=lerp([111,43,12],[255,190,22],fade(j,.5,-.74))
    iris+=col(fade(-j,.50,.89)*.58+.044*cos(np.arctan2(j,i)*22),[34,65,38])
    C=lerp(C,iris,oval(i,j,.88,.045)*mask)
    C=lerp(C,[26,16,24],oval(i+.093,j-.086,.644,.046)*mask)
    C=lerp(C,[72,50,62],oval(i+.07,j-.29,.44,.28)*.55*mask)
    C=lerp(C,[255,255,242],oval(i*s+.315,j-.316,.235,.039))
    C=lerp(C,[255,246,166],oval(i*s-.284,j+.28,.092,.04))
    # sculpted sweep, higher on the bird's left
    t=(h-.047)/.177
    k=sat(t)
    level=1.303+.042*fade(k,.05,.74)-.033*fade(k,.73,1)+.007*s
    thick=.021+.009*sin(k*pi)-.018*fade(k,.61,1)
    rel=(z-level)/thick
    brow=np.hypot(rel,(t-k)*9)
    C=lerp(C,[70,29,19],fade(np.hypot(rel+.42,(t-k)*9),1.65,.8)*.63*fade(t,1.07,.98))
    hair=lerp([39,20,28],[98,53,36],sat(.45+rel*.57+.09*sin(k*8+rel*14)))
    hair+=col(blob((k-.65)/.25,(rel-.42)/.32),[32,21,14])
    C=lerp(C,hair,fade(brow,1.145,.91)*fade(t,1.034,.958))
    for X,Z in ((.158,1.174),(.187,1.159),(.199,1.18)):
        C=lerp(C,[193,96,51],oval((h-X)/.005,(z-Z)/.005)*.7)
    return C
def edgecoords(u):
    outline=np.array(S.outline)
    arc=np.r_[0,np.linalg.norm(np.diff(outline,axis=0),axis=1).cumsum()]
    return np.array([np.interp(u*arc[-1],arc,p) for p in outline.T])
def plumage(study,u,v,k):
    # Registration to the inked feather edges on the concept. Reuse the
    # silhouette on the other fan but vary the postmarks.
    w=sample(study,u,v)
    # Preserve the brisk pen strokes after the engine downsamples the atlas.
    ink=fade(w[:,0]-w[:,2],26,49)*fade(w[:,0],149,204)*fade(w[:,1],207,151)
    w=lerp(w,[113,57,35],ink*.37)
    if k=='R':
        # Blue postage stamp on starboard instead of carmine.
        swap=(u>143)&(u<239)&(v>170)&(v<255)&(w[:,1]<.76*w[:,0])
        w[swap]=w[swap][:,::-1]*[.83,1.17,1.06]
    return w
def paint(obj,uvs,quality):
    tex=sample_mesh(obj,uvs,quality)
    art=np.zeros((1024,1024,3),'f')
    raw=study()
    for n,tag in enumerate(S.charts):
        mask=tex[:,:,9]==n
        x,y,z,nx,ny,nz,ao,u,v=tex[mask,:9].T
        r=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-7
        nx=nx/r;ny=ny/r;nz=nz/r
        h=abs(x);a=np.arctan2(x,-y)
        sun=sat(.51-.224*nx-.218*ny+.38*nz)
        sky=sat(.46+.6*nz)
        light=sat(sun*.91+.08*sky-.52*ao)
        shine=sat(-.35*nx-.78*ny+.54*nz)
        noise=sin(x*188+y*82+z*33+sin(z*145+x*55)*1.5)*sin(z*106-y*202)+sin(x*89+y*152-z*128)*.55
        C=lerp([113,88,97],[253,233,194],light)
        if tag in ('face','nape','down','train','trim') or tag.startswith(('leg','root','ruff')):
            # honey-cream in sun and a coloured bounce under the breast
            C=lerp([158,128,134],[255,251,227],fade(light,-.13,.91))
            C+=col(blob(nz+.54,nx+.56)*.62,[6,5,19])
            dark=fade(y+.139-.035*cos(8*a),-.17,.15)*fade(z,.36,.72)*fade(z,1.225,1.012)
            q=feathers(a*3.35+z*1.27,-z*7.48+.36*sin(4*a))
            C=lerp(C,lerp([53,49,78],[151,172,202],light),dark)
            C-=col(q*(.365+dark*.38)*fade(z,1.12,.903),[29,26,22])
            C-=col(ao,[43,48,41])
            C-=col(blob((x-.36)/.171,(z-.563)/.216)*fade(y,-.048,-.207),[96,91,75])
            C-=col(blob((x+.02)/.181,(z-.98)/.112)*fade(y,-.27,-.421),[34,49,43])
            if tag in ('down','face','nape','train') or tag.startswith('root'):
                harness=badges(C,x,z,fade(y,-.34,-.077),y)
                C=lerp(C,harness,fade(z,1.139,1.081)*fade(z,.392,.434)*fade(h,.523,.418))
            if tag.startswith('ruff'):
                C-=col(fade(v,.17,.78),[3,8,7])
                C-=col(fade(ao,.18,.49),[26,22,22])
            C-=col(fade(z,1.302,1.395)*.55,[105,123,116])
            if tag=='face':
                C=lerp(C,eyes(C,x,y,z,1),fade(y,-.403,-.516))
                # smiling crease curling up from the bill
                lip=oval((h-.168)/.038,(z-1.158+.023*((h-.178)/.042)**2)/.008,1,.37)
                C=lerp(C,[255,145,37],blob((h-.171)/.034,(z-1.159)/.019)*fade(y,-.478,-.532))
                C=lerp(C,[119,38,16],lip*fade(y,-.47,-.534))
                C-=col(blob((h-.123)/.066,(z-1.067)/.018)*fade(y,-.46,-.535),[48,56,50])
            body=C
            if tag.startswith('leg'):
                leg=lerp([146,46,24],[255,159,26],light)
                leg+=col(.5*sin(z*193+sin(a*2))+.5,[21,19,10])
                C=lerp(C,leg,fade(z,.284,.267))
        if tag.startswith(('upper','lower','edge','root')):
            if tag.startswith('edge'):U,V=edgecoords(u)
            elif tag.startswith('root'):
                U=537-79*(1-v);V=np.interp(u,[0,.4,.5,.9,1],[193,412,412,193,193])
            else:U=u;V=v
            C=plumage(raw,U,V,tag[-1])
            # Remove warm paper at tiny notches and shade the rolled shaft
            lead=np.interp(U,[13,39,65,91,135,190,268,335,405,461,503,537],[205,107,81,68,58,52,55,68,89,128,170,193])
            offset=V-lead
            C=lerp(C,[40,36,55],fade(C[:,1],195,230)*fade(U,78,34))
            C=lerp(C,[40,36,55],fade(C[:,1],186,230)*fade(U,150,80)*fade(V,198,217))
            C=lerp(C,[41,37,58],fade(C[:,1],190,231)*fade(offset,24,7)*fade(U,266,205))
            C=lerp(C,[74,68,90],fade(C[:,1],189,222)*fade(V,292,380))
            mantle=lerp([44,40,59],[209,208,212],fade(U,152,410))
            mantle+=col(exp(-((offset-8)/12)**2)*fade(U,145,357),[29,24,11])
            C=lerp(C,mantle,fade(offset,32,5)*fade(U,116,230))
            spots=0
            for X,Y,rx,ry,skew in [(165,68,17,7,-.1),(68,89,18,6,-.29),(46,185,15,7,-.8),(78,290,14,7,-.9),(162,355,15,7,-1.05),(251,393,12,7,-1.10),(325,413,10,6,-1.15)]:
                p=cos(skew)*(U-X)+sin(skew)*(V-Y)
                q=-sin(skew)*(U-X)+cos(skew)*(V-Y)
                spots=mx(spots,oval(p/rx,q/ry,1,.16))
            C=lerp(C,[245,223,187],spots*.92)
            if tag.startswith('lower'):C=C*[.95,.956,1]+[3,4,3]
            if tag.startswith('edge'):
                C=lerp([37,32,51],mantle,fade(offset,21,5)*fade(U,136,270))
                C+=col(sin(pi*v)*fade(offset,96,19),[9,10,14])
            C=C*[.97,1,1.04]+col(light-.36,[18,21,27])-col(ao,[38,43,31])
            if tag.startswith('root'):
                C=lerp(body,C,fade(v,.04,.986))
        elif tag in ('train','trim'):
            t=(x+.24)/.48*5
            q=feathers(t,y*8)
            f=fade(y+.024*(2*(t%1)-1)**2,.595,.61)
            C=lerp(lerp([107,97,122],[251,243,222],light),lerp([31,27,49],[82,89,123],light),f)
            C-=col(q,[36,37,34])
            C+=col(oval((t%1-.5)/.176,(y-.695+x*x*1.28)/.021),[166,147,97])
            C=lerp(body,C,fade(y+.04*x*x,.528,.578))
        elif tag.startswith(('web','sole')):
            C=lerp([158,46,23],[255,148,17],light)
            p=(h-.177)*.97+y*.233;q=-(h-.177)*.233+y*.97
            d=mn(abs(p),abs(abs(p)+.62*(q+.015)))
            C+=col(exp(-(d/.024)**2)*fade(q,0,-.139)*fade(nz,-.16,.74),[52,52,25])
            C-=col(fade(d,.018,.046)*fade(q,.025,-.103),[49,35,12])
        elif tag in ('hook','chin'):
            hook=tag=='hook'
            d=-y
            C=lerp([185,65,17],[255,164,21],light)
            C+=col(shine**7,[44,48,49])
            C=lerp(C,lerp([149,34,22],[255,86,19],light)+col(shine**7,[76,87,75]),fade(d+.018*nz,.818,.938)*(.96 if hook else .34))
            if hook:
                Y=(d-.725+.17*(z-1.193))/.018
                H=(z-1.181+.19*(h-.091))/.008
                C+=col(blob(Y,H+1.1),[39,64,32])
                C=lerp(C,[104,35,11],oval(Y,H,1,.33)*fade(h,.076,.103))
                C+=col(blob((h-.042)/.03,(d-.824)/.046)*sky,[41,53,26])
            # Plummy shadow inside, dark upper bite line
            q=fade(u,.59,.624)*fade(u,1,.961)
            C=lerp(C,lerp([48,14,25],[144,48,39],v),q*.96)
            C=lerp(C,[97,32,11],fade(mn(abs(u-.60),mn(u,1-u)),.025,.003)*.87)
            C=lerp(C,[226,123,44],fade(v,.14,.01)*.27)
            if not hook:
                contour=h-.069-1.17*(z-1.049)-.15*fade(d,.542,.719)
                C=lerp(C,lerp([121,77,75],[255,220,195],light),fade(contour,-.012,.032)*fade(d,.674,.557))
            C+=col(blob((d-.75)/.094,(z-1.177)/.014)*sat(1.4-ny),[14,13,6])
        elif tag=='bramble':
            # A pair of crossing cords. Recesses are plum, the sunlit strand is wine.
            theta=u*2*pi*5
            q=(v-.381)/.348
            tc=sin(theta)*.455
            r1=abs(q-tc);r2=abs(q+tc)
            r=np.where(cos(theta)>0,r1,r2)
            first=fade(r,.61,.52)
            far=np.where(cos(theta)>0,r2,r1)
            other=fade(far,.622,.15)
            twine=.5+.5*sin(23*q+6*theta+3*sin(theta*3))
            C=lerp([49,21,46],[132,35,62],other*light*1.35)
            f=fade(r,.612,.172)
            strand=lerp([55,17,43],[192,48,76],(.26+.77*light)*f)
            strand+=col((.34+.66*light)*first*(.31*twine+exp(-((r-.23)/.095)**2)*.49),[89,44,44])
            C=lerp(C,strand,first)
            C-=col(ao,[41,26,23])
            C=lerp(C,lerp([59,19,42],[145,41,69],light)*(.85+.22*cos(theta*2+q*9))[:,None],fade(v,.686,.864))
            # Curved, braided nest of vine continuing over the crown.
            radius=np.hypot(x,(y+.387)*1.11)
            sweep=np.arctan2(y+.387,x)
            curl=radius*92+2*sweep+1.7*sin(sweep*3+radius*15)
            grain=.5+.5*sin(3*curl-sweep*7)
            glint=fade(sin(curl),-.89,.73)*fade(radius,0,.066)
            detail=lerp([55,17,41],[129,36,64],.14+.77*glint)
            detail+=col(glint*(.17*grain+.41*fade(cos(curl-.5),.62,1)),[101,46,54])
            C=lerp(C,detail,fade(v,.669,.841))
        elif tag.startswith('leaf'):
            C=lerp([30,70,37],[138,177,37],light)*(.58+.46*fade(v,.02,.56))[:,None]
            C+=col((abs(cos(u*2*pi))**23*.92+fade(cos(29*v+cos(2*pi*u)*3),.45,1)*.21),[86,74,28])
        elif tag.startswith('thorn'):
            C=lerp([164,65,21],[255,192,43],light)+col(shine**5,[41,56,72])
            foot=lerp([60,17,43],[149,41,64],light)
            C=lerp(foot,C,fade(v,.161,.381))
            C+=col(blob((v-.495)/.236,(u-.575)/.088),[43,53,32])
        elif tag=='pouch' or tag.startswith('mail'):
            p,q=x-.386,y+.347
            d=.65*p-.76*q;w=.76*p+.65*q
            h=z-.526-.09*d
            X=w*.984+h*.177;Y=h*.984-w*.177
            if tag=='pouch':
                C=lerp([58,25,30],[157,77,40],light)
                C+=col(blob((abs(X)-.17)/.014,Y/.28),[57,41,20])
                C+=col(fade(abs(Y-.095),.008,.002)*fade(sin(273*X),-.5,.1),[91,76,42])
                # Match the courier's winged letter insignia on the folded leather
                a=(X+.172)/.348;b=(.132-Y)/.284
                px=876+a*115+23*b;py=378-29*a+99*b
                flap=sample(raw,px,py)
                C=lerp(C,flap,fade(d,.049,.071)*fade(Y,-.153,-.136)*fade(abs(X),.197,.146))
                da=rect(d+.001,Y+.012,.063,.118,.037)
                side=fade(abs(X),.166,.189)
                C+=col(side*exp(-((da+.006)/.006)**2),[43,31,16])
                C-=col(side*exp(-((da-.006)/.007)**2),[33,28,13])
                C=lerp(C,[238,169,81],side*fade(abs(da+.016),.004,.002)*fade(cos(Y*259+d*231),-.48,-.05))
                C=lerp(C,[48,20,24],fade(v,.83,.956))
            else:
                t=X/.153;b=Y-.173
                C=lerp([201,147,93],[255,244,202],light+.23)
                C-=col(fade(v,.354,0),[104,108,91])
                if tag=='mail1':
                    line=b-abs(t+.05)*.071+.009
                    C-=col(exp(-((line+.008)/.008)**2)+exp(-((line+.016)/.026)**2)*.25,[88,85,66])
                    C+=col(exp(-(line/.005)**2),[18,21,19])
                    r=np.hypot(X+.01,b+.002)/.051
                    wax=lerp([113,14,18],[244,46,22],sat(.65+b/.112-X/.18))
                    wax+=col(exp(-((r-.812)/.067)**2),[83,71,38])-col(exp(-((r-.649)/.084)**2),[88,30,14])
                    letter=rect(X+.01,b+.002,.022,.014,.003)
                    wax-=col(fade(abs(letter),.003,.001),[91,24,9])
                    wax+=col(oval((X+.028)/.009,(b-.024)/.006),[88,68,49])
                    wax-=col(oval((X+.01)/.022,(b-.58*abs(X+.01)+.009)/.003),[82,23,7])
                    C=lerp(C,[103,57,27],fade(r,1.27,.871))
                    C=lerp(C,wax,fade(r,1.045,.929))
                else:
                    C=lerp(C,[177,47,30],fade(cos((X+Y)*74),-.37,.14)*fade(v,.68,.776))
        C+=col(noise,[3.8,3,2.9])
        art[mask]=C
    art+=np.random.default_rng(424).normal(0,1.21,(1024,1024,1))
    active=tex[:,:,9]>=0
    art[~active]=[104,82,88]
    return expand(art,active,7)
