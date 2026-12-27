"""Paint the three sRGB albedos, including all illumination. No view-dependent terms.
The two paper studies are source pigment for the glass wash and the salt fractures.
"""
import numpy as np
from numpy import sin, cos, pi, exp, maximum, minimum, sqrt, arctan2
from PIL import Image
from pathlib import Path
from form import profile,crystal,cord,unit,TAU
X,Y=np.meshgrid(np.arange(512)+.5,np.arange(512)+.5)
paper=np.array(Image.open('dew-study.png').convert('L')).astype(float)
rough=np.array(Image.open('concept.png').convert('L')).astype(float)
def clamp(x):return np.clip(x,0,1)
def mix(a,b,t):return a+(b-a)*clamp(t)
def gauss(x,w):return exp(-(x/w)**2)
def ramp(a,b,x):
    t=clamp((x-a)/(b-a))
    return t*t*(3-2*t)
def ink(x):return np.interp(x,[0,35,54,90,120,160,210,255],[7,17,38,82,124,177,222,251])
def brush(x,y,s=0):
    # Value noise bilinearly sampled on staggered grids makes soft torn edges.
    def rand(x,y):
        return np.mod(sin(x*19.243+y*71.933+s*25.39)*36437.128,1)*2-1
    i=np.floor(x);j=np.floor(y)
    a=x-i;b=y-j
    return mix(mix(rand(i,j),rand(i+1,j),a),mix(rand(i,j+1),rand(i+1,j+1),a),b)
def grain(x,y,s=0):
    return brush(x*.28,y*.28,s)+.63*brush(x*.83,y*.73,s+21)+.26*brush(x*2.3,y*2.1,s+25)
def wash(x,y,s=0):
    return 1.1*brush(x/18,y/19,s+4)+.75*brush(x/9,y/8,s)+.52*grain(x*.6,y*.55,s+9)
def sample(tex,x,y):
    x=np.clip(x,0,tex.shape[1]-1.01); y=np.clip(y,0,tex.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int)
    a=x-i; b=y-j
    return mix(mix(tex[j,i],tex[j,i+1],a),mix(tex[j+1,i],tex[j+1,i+1],a),b)
def save(a,name):
    im=Image.fromarray(np.uint8(np.clip(a,6,252))).convert('RGB')
    im.save('tmp/'+name+'.jpg',quality=98,subsampling=0,optimize=True)
def da(a,b=0):return (a-b+pi)%TAU-pi
def arc(a,t,w):return gauss(da(a,t),w)
def belly(x,y):
    a=TAU*(x-6)/500
    ys=np.array([q[3] for q in profile[:11]][::-1])
    b=np.interp(y,ys,[399,450,473,513,562,609,663,752,800,840,864])
    # Cylindrical reprojection of three ink studies. Blend in overlapping
    # areas with unequal arcs to keep reflected lights on the right shoulder.
    rad=np.interp(b,[399,425,449,464,480,510,550,590,620,658,699,735,772,803,832,845,864],
                    [41,50,73,99,130,163,192,209,216,219,216,205,188,163,132,121,112])
    A=np.where(cos(a)>=0,da(a),da(a,pi))
    F=abs(A)
    W=grain(x,y)
    K=wash(x,y,2)
    # Avoid picking up paper around the contour.
    g=sample(paper,np.where(cos(a)>=0,240,1137)+rad*.975*sin(A),b)
    side=sample(paper,687+rad*.788*sin(da(a,np.where(sin(a)>0,pi*.5,-pi*.5))),b)
    g=mix(g,side,.76*ramp(.95,1.44,F))
    # Deep internal reflection at the heel, with a shadow under the water.
    p=b+1.03*K+W*.48
    wl=652.5
    clean=sample(paper,240+rad*.965*sin(A),np.where(p<wl,minimum(b,649),maximum(b,659)))
    g=mix(g,clean,ramp(8,3,abs(p-wl)))
    g=ink(g)+5.1*W+5.6*K
    g+=ramp(662,709,b)*ramp(812,760,b)*(6*K+8+9*cos(3*a+.5))
    g-=ramp(661,654,p)*ramp(650,654,p)*34
    g+=ramp(626,465,b)*(4*K+8)
    g+=gauss(p-wl+3.2,1.75)*(112*clamp(.15+.35*W+cos(a*3+1)))
    g-=gauss(p-wl-4.6,5)*17
    # A broad bowed reed reflection, then a much narrower ragged rim.
    # Brush marks turn around the volume rather than mirroring on a UV seam.
    E=F+.011*K+.009*W
    dark=gauss(E-1.275-.075*cos(b*.025),.112)
    g-=dark*(34+K*9)*ramp(850,713,b)*ramp(406,516,b)
    edge=ramp(1.406,1.535,E+.052*sin((b-401)*.032+sin(a)*1.6))
    # Keep the side light high on the shoulder and pick it up again in the foot.
    lit=.115+.42*ramp(655,531,b)+.38*ramp(695,814,b)
    lit+=.19*cos((b-447)*.062)+.12*sin(b*.12+2*a)
    g=mix(g,236+K*13+W*6,edge*clamp(lit+.22*K+.15*W))
    g+=arc(a,-1.07+.15*sin(b/47),.048)*clamp(.49+W*.45+K*.3)*65
    g-=gauss(E-.99-.09*sin((b-400)*.021),.080)*ramp(742,689,p)*ramp(400,556,p)*23
    # A caustic follows the thickness of the base behind the sediment.
    curve=p-811+12*cos(a*2+.65)
    g=mix(g,180+K*19+W*11,gauss(curve,5.35)*clamp(.42+.35*cos(3*a)+K*.23))
    g=mix(g,237+K*11,gauss(curve-5,2.9)*clamp(.51+.55*sin(5*a+.1)))
    g-=gauss(p-842,7)*22
    g+=gauss(p-857,2.3)*clamp(.32+K*.32)*137
    # A few trapped bubbles at different depths. Bubbles in the paper
    # study are retained as well.
    for at,by,r in [(.41,686,4.25),(.34,694,1.8),(-1.9,614,3.2),(1.87,581,4.7),(2.8,712,3.35),(-.55,723,2.7)]:
        dx=da(a,at)*79/r;dy=(b-by)*.43/r
        rr=np.hypot(dx,dy)
        g=mix(g,18+g*.39,ramp(1.17,.83,rr)*clamp(.44+.44*(dx+dy)))
        g+=gauss(rr-.86,.16)*clamp(.55+.4*(dx-dy))*143
        g=mix(g,248,ramp(.46,.23,np.hypot(dx+.36,dy+.46)))
    # A dark reflected lip between water and the thick foot.
    g-=gauss(p-752,11)*10
    g+=gauss(p-757,2.4)*clamp(.31+K*.35+W*.3)*36
    # Broken papery rim light along the glass, stronger near the shoulder.
    r0=abs(da(a,pi*(cos(a)<0)))
    v0=clamp(.4+.44*K+.36*W+.23*sin(a*7+b*.048)+.33*ramp(624,504,b))
    lip=ramp(1.44,1.556,r0+.018*K+.012*W)
    g=mix(g,242+W*7,lip*v0*ramp(849,795,b)*.26)
    g+=gauss(r0-1.28-.065*K,.041)*v0*ramp(646,574,b)*63
    return g
def neck(x,y):
    a=TAU*(x-6)/145
    k=wash(x,y*.26,7);w=grain(x,y*.53)
    # Transfer clean columns between the ties, no shadows from hidden knots.
    A=np.where(cos(a)>=0,da(a),da(a,pi))
    q=np.interp(y,[269,280,292,301,316,415,479,506],[69,75,98,112,139,198,210,399])
    q=np.where(q>210,201+(q-210)*.12,q)
    r=np.interp(q,[69,75,96,100,114,130,155,192,220],[50,54,59,54,45,42,38,38,38])
    ang=A+.029*k
    g=ink(sample(paper,np.where(cos(a)>=0,241,1138)+r*sin(ang)*.94,q))
    g+=8*k+4*w+ramp(295,470,y)*18
    # Long reed of white slip, the cut off reflection of the mouth
    e=abs(ang)+.014*w+.042*sin(y*.043)
    g-=gauss(e-1.07,.1)*42
    g=mix(g,236+9*k,ramp(1.38,1.55,e)*clamp(.61+.30*k+.23*w))
    g+=gauss(ang+.51,.109)*clamp(.45+.37*k+.25*w)*102
    g=mix(g,62+g*.45,ramp(324,297,y)*ramp(289,297,y)*.8)
    g-=gauss(y-297-1.3*sin(a*3)-w,4)*40
    g=mix(g,240+7*k,gauss(y-278-3*sin(a*2)-w*1.3,3.2)*clamp(.53+.51*cos(a*3+.2)+w*.45))
    g-=gauss(y-268,4)*50
    # Register the same brush marks at both sides of the neck chart cut.
    transition=ramp(467,506,y)
    return mix(g,belly(6+(x-6)*500/145,12+(y-506)*.43),transition)
def stopper(x,y):
    a=TAU*(x-164)/146
    h=(y-269)/38
    n=wash(x*.95,y*.93,11);w=grain(x,y)
    src=sample(paper,241+39*sin(a),24+clamp(h)*38)
    g=ink(src)+10*n+6*w
    g-=clamp(h)*10
    g+=ramp(1.31,1.54,abs(da(a,pi*(cos(a)<0)))+.065*n)*clamp(.58+.55*n+.21*w)*91
    g+=gauss(h-.13-.034*w,.052)*clamp(.62+.7*n)*109
    g+=ramp(1.24,1.52,abs(da(a,pi*(cos(a)<0)))+.03*n)*clamp(.62+.4*n)*125
    return g
def bank(x,y):
    a=TAU*(x-164)/342
    v=(y-377)/58
    w=grain(x,y,4);n=wash(x*1.25,y*1.03,9)
    salt=sample(rough,1552+93*sin(a*2.5+.1),645+v*81)
    y0=v-.054*w-.036*n+.042*cos(6*a)+.064*sin(a*3)
    # The bank is grey cut with broken white chips. At the heel it sinks
    # back into the darker water with a transparent-looking edge.
    g=salt+29*n+13*w-25*v+15*cos(2*a-.3)
    g=mix(g,217+14*w+16*n,ramp(.39,.13,y0))
    g=mix(g,243+10*w,ramp(.15,.05,y0))
    # Dark water along the sides makes a suspended crescent at each face.
    shade=abs(da(a,pi*(cos(a)<0)))
    dark=ramp(.57,1.19,shade+.084*n)*.67
    y0=y0+.17*dark
    g-=38*gauss(shade-1.14,.14)
    glass=belly(6+(x-164)*500/342,162+v*45)
    mask=clamp(1.1-dark)*ramp(1,.56,y0)
    mask*=ramp(-.15,.02,y0+.02)
    # A grainy, uneven deposit seen through the lower wash, brightest in the middle.
    mask*=ramp(-.04,.12,v+.07*w+.055*n+.027*cos(8*a))
    mask*=1-.46*ramp(.52,1.08,shade+.067*n)
    g=mix(glass,g+27-19*v,mask)
    g+=clamp(.2+n*.21+w*.16)*gauss(y0-.26,.13)*107
    g+=gauss(y0-.42,.24)*clamp(1.05-dark)*clamp(.57+n*.19+w*.27)*69
    return g
def twist(u,v,period):
    # Project two wound strands onto a rolled section. Sharp shadowed
    # returns at the groove and dry fibres in unequal bundles on the crown.
    n=grain(u*.84,v*.8,6)
    w=wash(u,v,8)
    q=TAU*u/period+v+.15*n+.16*w
    f=da(q)/pi
    c=cos(v+.65)
    g=136+58*c+17*abs(c)+13*w+7*n
    g+=31*cos(q-.85)-58*gauss(abs(f)-.931,.19)
    g+=15*sin(q*3.1+.45*w)+6*sin(6*q+n*.85)
    g+=clamp(.4+w*.48+n*.37)*gauss(f-.61,.075)*74
    return g
def tie(x,y):
    u=x-164;v=(y-449)/55
    n=grain(x,y*.6)
    g=twist(u,(v-.5)*3.56,20.5)*.79
    g-=ramp(.55,1,v)*43
    g+=gauss(v-.12+.026*n,.06)*47
    g-=gauss(v-.95,.105)*43
    # crossing fold at the knot and two short broken ends
    w=wash(x,y*.63,6)
    f=(x-410)/25
    D=np.hypot(f,(v-.47)*1.81)+.04*n
    g-=gauss(D-1.18,.2)*75
    h=166+16*n+9*w-81*(v-.21)-68*D**2+37*cos(8*(f+.57*v))
    h-=73*gauss(f-.41*v+.46,.105)
    h+=gauss(f+.4*v+.19,.14)*62
    tie_study=sample(rough,255+12*f,196+21.5*(v-.5))
    h=mix(h,ink(tie_study),.79)
    h+=gauss(f-.55*v+.62,.061)*clamp(.47+.5*w)*85
    g=mix(g,h,ramp(1.32,.86,D))
    g=mix(g,135+54*sin(17*v+.2*f+n*.42)+w*35+22*n,ramp(459,495,x))
    g+=.8*grain(x*.4,y*.75)*9
    return g
def flask():
    g=belly(X,Y)
    for mask,fun in [((Y>=263)&(X<158),neck),((Y>=263)&(X>=158)&(X<316)&(Y<371),stopper),((Y>=371)&(X>=158)&(Y<442),bank),((Y>=442)&(X>=158),tie)]:
        g[mask]=fun(X[mask],Y[mask])
    for upper,u,v,rad in [(True,358,305,35),(False,456,318,47)]:
        dx=(X-u)/rad;dy=(Y-v)/rad
        n=grain(X,Y);k=wash(X,Y);r=np.hypot(dx,dy)+.026*n
        if upper:q=88+30*k+16*n-21*dx-12*dy+66*gauss(r-.94,.052)
        else:q=46+18*k+10*n+59*gauss(r-.8,.1)+92*gauss(r-.68,.03)*clamp(k+.4)-38*gauss(r-.56,.1)
        g=np.where((Y>=263)&(Y<371)&(X>=316)&((X<400)==upper),q,g)
    for a,b,u,v,j in [(0,263,6,506,belly),(263,512,6,151,neck),(263,313,164,310,stopper),(371,441,164,506,bank)]:
        m=(Y>=a)&(Y<b)&(X>=v-14)&(X<=v+5)
        g[m]=mix(g[m],j(X[m]+u-v,Y[m]),ramp(v-14,v,X[m]))
    save(g,'sw-flask')
def hemp():
    S=cord()
    points=np.array(S.xyz)[:96].reshape(-1,6,3).mean(axis=1)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    g=X*0.
    for i in range(5):
        left=158 if i==0 else 7
        right=356 if i==4 else 505
        m=(Y>=i*102)&((Y<(i+1)*102)|(i==4))
        x=X[m];y=Y[m]
        l=arc[3*i]+(x-left)/(right-left)*(arc[3*i+3]-arc[3*i])
        a=TAU*(y-7-i*102)/90
        f=sin(a);c=cos(a)
        # A full turn of the pair in about 14mm, stagger the ply widths.
        p=l/8.3+.049*sin(l*.65)+.112*sin(.26*l)
        W=wash(13*l+4*c,f*14,6)
        Z=grain(13*l+f,14*f+11*c,4)
        t=2*a+TAU*p+.055*Z+.077*W
        d=da(t+.19*sin(t*.5)+.1*W)/pi
        fil=d+.003*Z+.028*sin(l*.86)
        w=brush(l*.27,fil*19,8)+brush(l*.34,fil*9,3)+.55*brush(l*.34,fil*42,1)
        groove=gauss(abs(d)-.946,.157)
        sky=sin(a+.28)
        q=123+51*sky+32*cos(t-.94)-86*groove
        q+=13*W+8*Z+21*w+17*sin(t*.5)
        q+=gauss(d-.51,.15)*clamp(.44+.54*W+.3*Z)*44
        q+=clamp(w-.6)*clamp(.81+sky)*43
        q-=17*gauss(sky+.3,.25)
        q=mix(q,234+Z*7+6*W,clamp(.64+.4*W+.37*Z)*gauss(sin(a)-.18,.24))
        if i in [0,4]:
            end=0 if i==0 else 1
            dy=y-(460 if end else 52)
            dx=(x-(356 if end else 158))*(1 if end else -1)
            j=dy/(1+.012*dx)
            wisps=brush(dx*.038,j*.75,8)+brush(dx*.015,j*1.56,7)
            h=134+58*wisps+17*sin(j*1.4+.052*dx)+24*brush(dx*.18,j*.43)+.21*dx
            q=mix(q,h,ramp(-9,16,dx))
        g[m]=q
    # Clip wisps out of the last few millimetres of the split fans.
    # The central rope always remains completely opaque.
    mask=np.ones_like(g)
    for end in [0,1]:
        v0=460 if end else 52
        x=(X-(366 if end else 148))*(1 if end else -1)
        y=Y-v0
        m=(x>0)&(abs(y)<46)
        h=x[m]; v=y[m]
        d=h/10.95
        t=v/(1+.197*d)
        # Several torn strips cut into each coarse tuft. Break them
        # at different lengths and keep a fine, frayed paper-light edge.
        p=t+.24*sin(d*.8+t*.34)+.095*brush(d*1.8,t)
        q=1.47*sin(p*3.79+.42*sin(p*6+1.3*end))
        b=brush(p*1.17,d*.23,end)
        threshold=6.99+q+1.08*b+1.64*cos(p*2.11+end)
        comb=sin(p*5.34+.68*cos(p*2.57+d*.14))
        cutoff=clamp((d-threshold)*2.55)
        alpha=1-cutoff*ramp(-.46,.36,comb-.75*cos(t*.49)*.17)
        mask[m]=alpha
        h0=148+54*comb+27*cos(p*1.42)+26*b+9*grain(h*.28,v*2)+4*d
        g[m]=mix(g[m],h0,ramp(.1,2.3,d))
    rgba=np.empty((512,512,4),np.uint8)
    rgba[:,:,:3]=np.uint8(np.clip(g,7,252))[:,:,None]
    rgba[:,:,3]=np.uint8(mask*255)
    Image.fromarray(rgba).save('tmp/sw-flask-cord.png',optimize=True)
def salt():
    s=crystal()
    pos=np.array(s.xyz)
    G=X*0;painted=np.zeros_like(X,bool)
    # Work in local crystal coordinates for the body shadow. Colour is
    # evaluated per pixel, so the interior wash continues across UV charts.
    for i,(f,uv) in enumerate(zip(s.faces,s.uv)):
        a,b,c=pos[list(f)]
        n=unit(np.cross(b-a,c-a))
        U=np.array(uv); L=np.floor(U.min(axis=0)).astype(int); H=np.ceil(U.max(axis=0)).astype(int)
        rect=np.s_[L[1]:H[1],L[0]:H[0]]
        M=np.linalg.inv(np.column_stack([U,np.ones(3)]))
        x=X[rect];y=Y[rect]
        bar=np.stack([x,y,x*0+1],axis=-1)@M
        mask=bar.min(axis=-1)>=-1e-6
        if not np.any(mask):continue
        xx,yy,zz=(bar[mask]@pos[list(f)]).T
        u=xx*.65+yy*.76
        v=zz-.31*xx+.28*yy
        w=xx*.72-yy*.68
        grainy=.72*grain(u*5+zz,v*6.75+w,11)+.59*grain(6*w-3*u,zz*6+u,12)
        K=.70*wash(u*6+w*1.3,v*4.6,8)+.67*wash(5*w-3.1*zz,u*3.3+zz*3.51,12)
        chips=brush(np.floor(u*1.1+grainy*.18)*.9,np.floor(v*.86+grainy*.26)*.9,7)
        # Half-clear internal cleavage, interrupted by a dark buried inclusion.
        off=v+.8*K+.51*grainy
        internal=gauss(off+1.3+1.6*sin(u*.30),4.4)*gauss(u-1.9,13)
        value=164+n@np.array([-16,-14,43])+1.53*zz-2.36*xx+K*17
        value-=internal*(86+32*cos(w*.34))
        value+=13*grainy+9*chips
        # Use the gouache studies for the granularity of specific faces.
        def projection(s,t,corners):
            # Preserve all the brush marks within the four edges of a
            # painted cleavage face, including the scattered chips.
            P,Q,R,S=np.array(corners)
            def bilerp(k):
                return mix(mix(P[k],Q[k],s),mix(R[k],S[k],s),t)
            return sample(rough,bilerp(0),bilerp(1))
        tx=.5+xx/32;ty=.5+yy/27;tz=.5-zz/24.6
        top=projection(tx,1-ty,[(1527,518),(1674,568),(1431,612),(1563,656)])
        front=projection(tx,tz,[(1430,616),(1564,663),(1437,728),(1557,775)])
        side=projection(ty,tz,[(1568,665),(1673,577),(1562,773),(1671,689)])
        white=sample(paper,1510+3.17*yy,722+1.24*yy-3.0*zz)
        picked=top*abs(n[2])**2+front*n[1]**2+(side if n[0]>.0 else white)*n[0]**2
        washv=ink(picked)
        g=mix(value,washv,.61)+K*4.6+grainy*5.8+6
        if n[2]>.86:g-=7
        # Broken pale facets dissolve over the internal grey rather than
        # tracing all the way across a plane.
        g=mix(g,225+11*K,clamp(chips+.4*grainy+.43*K-.6)*.56)
        # Chips and interrupted dry white along arrises
        dist=np.sort(np.stack([14.82-abs(xx),11.45-abs(yy),11.15-abs(zz)]),axis=0)
        edge=dist[1]+.4*K+.24*grainy
        glint=ramp(2.18,.73,edge)*clamp(.82+.39*K+.51*grainy+.17*chips)
        g=mix(g,246+grainy*7,glint*.94)
        if np.max(abs(n))<.96:
            g+=6*grainy+4*chips
            g=mix(g,241+grainy*13,clamp(.44+K*.46+grainy*.39+n[2]*.41))
        g-=ramp(-6.3,-11.5,zz)*clamp(.51+.35*K+.3*grainy)*94
        # Small planes of secondary fracture, not drawn outlines
        for h,d,cen,width in [(-6,.121,6,2.8),(2,-.32,-1,3.2),(6,.071,4,2.9),(-2,.55,-8,2.8)]:
            j=v-h-u*d+.26*grainy+.22*K
            g+=gauss(j,.29)*gauss(u-cen,width)*39
            g-=gauss(j+.42,.34)*gauss(u-cen,width)*16
        G[rect][mask]=g
        painted[rect][mask]=True
    for step in range(30):
        total=np.zeros_like(G);n=np.zeros_like(G)
        for d in [(-1,0),(1,0),(0,-1),(0,1)]:
            total+=np.roll(G,d,(0,1));n+=np.roll(painted,d,(0,1))
        G=np.where(painted,G,total/np.maximum(n,1))
        painted|=n>0
    save(G,'sw-flask-salt')

if __name__=='__main__':
    flask();hemp();salt()
    from figures import pose
    pose('guide','give',0,True)
    pose('hero','drink',.48,True)
