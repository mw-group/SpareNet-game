"""Bake the turnaround's ink washes onto anatomically registered panels.
All samples are sRGB values. Edge wear, cast shadows, the lay of the cable
and dry-brush highlights are evaluated on the 3D surface before padding."""
import os
from sculpt import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=1024
def sat(a):return np.clip(a,0,1)
def soft(x):
    x=sat(x);return x*x*(3-2*x)
def source():
    global ink,slate
    revised=bpy.data.images.load(os.path.abspath('concept-revision.png'))
    buf=np.empty(2172*724*4,'f');revised.pixels.foreach_get(buf)
    slate=buf.reshape(724,2172,4)[::-1,:,1]*255
    im=bpy.data.images.load(os.path.abspath('concept.png'))
    w,h=im.size
    a=np.empty(w*h*4,'f');im.pixels.foreach_get(a)
    ink=a.reshape(h,w,4)[::-1,:,1]*255
    print('painting from',w,h,ink.min(),ink.max())
def brush(x,y,pigment=None):
    if pigment is None:pigment=ink
    x=np.clip(x,0,2170);y=np.clip(y,0,722)
    a=x.astype(int);b=y.astype(int)
    return mix(mix(pigment[b,a],pigment[b,a+1],x-a),mix(pigment[b+1,a],pigment[b+1,a+1],x-a),y-b)
def rail(t,f,keys):
    k=np.array(keys)
    y,l,r=[np.interp(t,k[:,0],col) for col in k.T[1:]]
    return brush(mix(l,r,sat(f)),y)
def noise(x,y):
    a=np.floor(x);b=np.floor(y)
    def n(u,v):
        m=np.sin(u*17.313+v*41.568)*3419.131
        return (m-np.floor(m))-.5
    return mix(mix(n(a,b),n(a+1,b),x-a),mix(n(a,b+1),n(a+1,b+1),x-a),y-b)
def paper(c,dist,jag,amount=1):
    return mix(c,248+7*jag,soft((.025-dist+jag*.017)*180)*amount)

def rim(c,u,d,t,jag,amount=1):
    # Narrow broken double arc at the two turns of the outer plane.
    dist=abs(d+.287-.08*np.sin(t*17)-.083*jag)
    # On the shaded side use a few short dabs instead of a second parallel stroke.
    amount=amount*sat(.69+.46*np.sin(17*t+2*u)+.61*jag)
    c=paper(c,abs(d-.55-.11*jag)*.22,jag,.69*soft((u-.64)*5)*soft((np.sin(37*t)+jag-.61)*2.5))
    return paper(c,.265*dist,jag,amount*soft((u-.64)*5))

def bristle(c,x,y,z,u,d,t,amount=1):
    # Three sizes of marks at the turn of the muscle. A split brush skips the
    # hollows. The dry tails taper out at different heights on the two arms.
    travel=t/1.85
    ax=d+.16+.115*np.sin(t*1.26+x*2.4)+.06*np.sin(t*3.3)
    grain=noise(ax*26+travel,travel*13)
    scatter=noise(ax*6,travel*2.7+x*6)
    skips=noise(ax*2+12*x,travel*2.8)+.16*np.sin(4.4*t+2*x)-.079
    skips-=.33*soft((np.sin(3.68*t+.8*y)+.1)*4)
    spread=np.abs(ax+.064*scatter+.04*grain)
    body=soft((u-.61)*4.6)
    dab=soft((.165+.16*scatter+.095*grain-spread)*9)
    press=soft((skips+.16+scatter*.67+grain*.35)*3.7)
    c=mix(c,227+34*grain,.47*dab*press*body*amount)
    glint=soft((.099+.105*scatter+.087*grain-spread)*19)
    c=mix(c,250+9*grain,glint*body*amount*soft((skips+.11+grain*.73)*5))
    far=soft((.14-np.abs(d-.50+.10*scatter)+.14*grain)*14)
    return mix(c,242+20*grain,.77*far*body*amount*soft((scatter+.62*skips-.145)*5))

def spill(c,u,d,z,x,y):
    # Cast metal left in the furrows of the wrist. Use a polar rather than
    # frontal mask, so it winds continuously across the forearm seams.
    a=np.arctan2(u,-d)
    grit=noise(7*a,34*z+6*x)
    pool=.377+.012*np.sin(7*a)+.017*grit
    tone=30+grit*19
    for i,(at,h,width,lean) in enumerate([(-2.51,.108,.235,-.27),(-1.48,.145,.22,.34),
        (-.75,.084,.25,-.11),(-.26,.136,.203,.26),(.14,.066,.21,.06),
        (.69,.136,.206,-.26),(1.46,.134,.207,-.34),(2.02,.071,.27,-.08),(2.85,.13,.22,.18)]):
        r=sat((z-.36)/h)
        f=(a-at-r*lean+.04*grit+.06*np.sin(r*4+i*4+x))/width
        h=h*(1+.15*np.sin(x*2+i*34))
        lip=.367+h*soft(1.1-np.abs(f)*.79)**.44+.015*grit
        pool=np.maximum(pool,lip)
        tone+=soft((1-np.abs(f+.32))*2)*sat(1.5-np.abs(f+.32)*2)*54*soft((z-.35)*19)
        tone+=96*soft((.27-np.abs(f+.61))*8)*soft((grit+.14)*7)*soft((z-.376)*14)
    c*=.62+.38*soft((z-pool)*48)
    c+=soft((.022-abs(z-pool-.025))*66)*31
    return mix(c,tone,soft((pool-z)*100+.48))


def cinch(col,p,g,jag):
    # Contact ink follows the actual 3D cords onto the clay and stone.
    near=np.full(len(p),1.)
    for line in wrap:
        path=np.array(line,float)[:,:3]*.001
        for x,y in zip(path,np.roll(path,1,axis=0)):
            h=y-x
            mask=np.all((p>np.minimum(x,y)-.12)&(p<np.maximum(x,y)+.12),axis=1)
            if not np.any(mask):continue
            d=p[mask]-x
            f=sat((d@h)/(h@h))
            near[mask]=np.minimum(near[mask],np.linalg.norm(d-f[:,None]*h,axis=1))
    dist=near+.006*jag
    if g<10 or g==14:
        col+=26*soft((.022-abs(dist-.062))*56)
    col*=1-.63*soft((.062-dist)*27)
    return col

def wash(g,P,N,A,flat,ao):
    x,y,z=P.T;nx,ny,nz=N.T
    u,d,t=A.T;xx=abs(x)
    side=np.sign(x)
    grain=noise(119*x+64*y,173*z-y*71)
    broad=noise(14*x-9*z+23*y,13*z+3*x)
    dry=noise(52*x+47*y+18*z,26*z-7*x)
    jag=dry+.75*grain+.6*broad
    lit=-nx*.36-ny*.39+nz*.83
    if g==6:
        # Independent paintings of the biceps, triceps and long extensor plane.
        r=(u+1)/2
        row=663-z*300
        front=rail(row,r,[(166,244,427,456),(249,249,422,493),(283,283,448,552),
          (315,315,484,587),(350,350,501,605),(379,379,524,629),
          (418,418,548,672),(460,460,573,686),(504,504,591,690),(558,550,600,696)])
        rear=rail(row,r,[(170,242,1887,1919),(246,246,1878,1935),(298,298,1921,2018),
          (342,342,1957,2056),(382,382,1978,2076),(420,420,2000,2111),
          (461,461,2024,2132),(505,505,2034,2140),(557,551,2048,2143)])
        outer=rail(row,.5+d*.5,[(178,216,969,1045),(251,251,933,1073),(290,290,944,1084),
          (333,333,973,1096),(378,378,1009,1119),(414,414,1006,1142),
          (452,452,990,1131),(502,502,976,1093),(555,550,968,1070)])
        col=mix(front,rear,soft((d+.24)*2))
        col=mix(col,outer,soft((u-.48)*2.2))
        col=col*.91+5+lit*27-25*sat(-u)+broad*12
        col-=33*soft((-u-.5)*3)*soft((z-.8)*5)
        col-=31*soft((.41-z)*19)
        col=bristle(col,x,y,z,u,d,t)
        col=spill(col,u,d,z,x,y)
        # broad accents on the high plane of each scapula
        crest=abs(z-1.49+1.25*(xx-.528)**2+.027*dry)
        col=paper(col,crest*1.41,jag,soft((z-1.31)*9)*sat(.91-.68*nx)*sat(.54+2*jag))
        col+=13*noise(38*x+21*z,9*z-13*y)*sat((z-.41)*4)
    elif g in [4,5]:
        row=663-z*304
        f=.5+u*.49
        front=rail(row,f,[(410,440,433,463),(450,459,437,490),(488,488,410,507),(522,522,438,517),
          (558,558,448,513),(579,579,446,514),(607,607,448,503),(624,624,441,512),
          (642,642,430,538),(667,658,429,550)])
        outer=rail(row,.5+.5*d,[(423,423,1205,1277),(455,455,1219,1290),(499,499,1182,1271),
          (529,529,1172,1259),(554,554,1181,1269),(591,591,1219,1291),(609,609,1213,1295),
          (630,630,1167,1307),(653,653,1135,1315),(666,658,1133,1314)])
        back=rail(row,f,[(395,422,1876,1939),(465,465,1896,1959),(507,507,1886,1966),
          (544,544,1896,1964),(578,578,1897,1957),(610,610,1905,1949),(643,643,1897,1981),(670,657,1881,1992)])
        col=mix(front,back,soft((d+.2)*2.5))
        col=mix(col,outer,soft((u-.51)*2.4))
        if g==5:
            # the broad toe plane seen from above
            col=mix(col,rail(y,f,[(-.19,660,432,543),(-.12,651,430,542),(.02,639,434,533),
                (.15,621,446,508),(.35,610,449,502)]),sat(nz*2)*sat((.23-y)*5))
        col=.86*col+9+22*lit-15*sat(-u)
        col*=.45+.55*soft(z/.043)
        col=bristle(col,x,y,z,u,d,t,soft((z-.09)*11))
    elif g==1:
        flank=rail(z,sat((y+.79)*.82),[(.73,452,1115,1216),(.85,422,1102,1241),(.99,369,1062,1261),
               (1.13,326,1075,1255),(1.31,293,1042,1222),(1.58,234,1003,1127)])
        pec=rail(z,sat((xx-.112)*2.43),[(.74,443,430,458),(.85,419,433,487),(.98,396,438,514),
            (1.14,355,448,501),(1.27,302,451,527),(1.39,268,434,509),(1.59,228,402,466)])
        back=rail(z,sat(xx*1.93),[(.79,402,1813,1922),(.97,370,1811,1937),
            (1.15,328,1824,1966),(1.29,285,1826,1991),(1.45,251,1825,1943),(1.6,216,1822,1892)])
        col=mix(pec,flank,soft((y+.49)*2.8))
        col=mix(col,back,soft((y+.02)*4.1))
        mantle=rail(z-.09*abs(x)*np.cos(12*y),sat(.09+xx*1.52+y*.07),[(.92,383,433,494),
             (1.106,342,440,523),(1.22,304,431,538),(1.34,267,408,500),(1.49,231,379,472),(1.61,218,390,452)])
        col=mix(col,mantle,soft((-y-.18)*4)*soft((z-.97)*6))
        col=.86*col+23*lit+12
        col-=27*soft((.29-xx)*6)*soft((-y-.37)*5)
        col-=19*soft((.12-xx)*10)*soft((-y-.41)*4)
    elif g==2:
        # The small face is part of the same mass as the hanging locks.
        row=664-z*305
        front=rail(row,sat(.50+(x+.009)*1.84),
            [(241,268,344,380),(278,278,321,406),(302,302,303,419),(338,338,291,430),
             (369,369,285,433),(408,408,291,429),(451,451,303,421),(498,492,318,413),(548,510,328,407)])
        profile=rail(row,.5-.48*d,[(245,285,824,854),(299,310,801,883),(348,348,787,893),
                       (407,407,799,890),(455,455,812,881),(496,496,826,864),(535,512,836,856)])
        col=mix(profile,front,soft((d-.09)*2.45))
        col=col*1.08+11*lit-7
        col*=1-.42*sat(-d)
        col*=.54+.46*soft((z-.414)*3)
        col=rim(col,abs(u),d,z,jag,.92*soft((z-.56)*3))
        col=paper(col,abs(z-1.256)+.7*abs(y+1.077),jag,.9)
    elif g==3:
        row=663-z*306
        col=rail(row,sat(.5+x*1.27),[(349,338,1698,1915),(378,378,1702,1912),
            (408,408,1711,1903),(459,459,1722,1899),(508,508,1766,1857),(580,567,1798,1838)])
        col=col*.83+lit*17-4-13*sat((-y+.18)*4)
        col+=12*noise(u*21,z*3)
    elif g==7:
        # Knuckles have been swallowed by the casting. Traces of four
        # ridges remain in the charred face, interrupted by the big bruise.
        ax,ay,az=flat.T
        f=np.where(abs(ay)>abs(ax),u,d)
        ref=brush(95+55*f,590+94*sat(1-z/.344)+3*f,slate)
        col=np.minimum(ref,99)*.62-6
        col+=az*19-ax*11-ay*3+15*broad+10*dry
        wear=noise(x*16+z*6,y*20+z*12)
        col+=31*wear+14*soft((wear+dry-.29)*8)+9*noise(x*22+y*22+z*27,z*13)
        col*=.56+.44*soft(z/.09)
        v=(u+.92+.15*broad+z*.28+.05*np.sin(17*z+x*8))*2.14
        k0=np.abs(v-np.floor(v)-.5)
        lobe=soft((.41-k0)*8)*soft((z-.139+.042*np.cos(v*4))*12)*soft((.371-z)*17)
        col+=(-8+31*lobe)*soft((-d-.72)*6)
        # One edge alone is worn through to white.
        dist=np.sqrt((u+.877)**2+(d+.877)**2)*.223
        scar=soft((.021+.014*broad+.014*jag-dist)*80)
        col=mix(col,245+20*dry,scar*sat(.93+1.14*broad+jag*.55+.22*np.cos(25*z)))
        gouge=abs((z-.22)-.206*(u+.85)-.016*dry)
        col+=soft((.015-gouge)*90)*sat((-d-.75)*7)*soft((-.27-u)*5)*127
        col+=soft((.012-abs(gouge-.027))*120)*sat((-d-.76)*7)*soft((-.43-u)*4)*75
        # Dull torn metal on the shoulder of the fist, not a white cap.
        chip=soft((.045-abs(.323-z+.025*jag+.032*u))*40)
        col+=chip*(17+51*soft((broad+.5*dry+.06)*4))*soft((.69-az)*2)
        col=mix(col,35+dry*25+broad*31,soft((z-.332)*23))
    elif g==8:
        col=28+12*broad+11*lit
    elif g==14:
        crest=soft(1-abs(t-.91+.23*broad))
        dye=brush(1680+220*sat(xx*2.2),284-38*crest+17*x+8*dry,slate)
        col=(101+70*crest+.51*(dye-120)+18*lit+11*broad+11*dry)
        col-=71*soft((t-.91)*1.7)
        col+=23*soft((.085-abs(t-.81+.1*dry))*12)
    elif g in (10,11,12):
        ax,ay,az=flat.T
        f=np.where(abs(ay)>abs(ax),u,d)
        if g==10:
            val=t%4
            idx=t//4
            # Split surfaces read as broken dark wedges with bright facets
            # along one torn arris. Washes come from the new concept.
            b=soft((val-.83)*.8)
            s=68+234*sat(.5+.39*f+.05*np.sin(4*idx))
            ref=brush(s,279-.29*s+26*(1-b),slate)
            rake=noise(12*x-17*z+13*y,40*z-7*x-10*y)
            flakes=noise(15*x+9*y+14*z,17*z+7*x-4*y)
            wedges=soft((rake+flakes-.11+broad*.3)*6)
            col=25+np.minimum(118,ref)*.29+dry*13+rake*15+25*flakes
            col+=-ax*11-ay*4+az*24
            col+=10*np.sin(idx*4)+16*wedges
            col*=.65+.35*soft((val-.14)*1.5)
            col-=18*soft((.65-np.abs(val-3.92))*2)
            col+=23*soft((val-1.8)*5)
            col+=26*wedges*soft((val-1.5)*2)
            # Splintered edges, bright on the oblique cuts, ink black
            # where they return under the next slab.
            col+=soft((rake-.21)*10)*soft((val-1.1)*2)*30
            col-=soft((.067-np.abs(val-.61+.32*rake))*12)*19
            cut=np.abs(val-2.46-.38*flakes-.43*dry)
            brushmark=soft((.56-cut+.39*rake+grain*.49)*3)
            col=mix(col,247+10*jag,brushmark*soft((flakes+.75*dry+.233)*3.8))
            col+=soft((.13-np.abs(val-2.83+.25*rake))*10)*soft((.28+dry+flakes)*4)*65
            # The buried plate catches light only on a few exposed chips.
            lip=soft((.21-abs(t-2.90+.15*dry+.17*flakes))*7)
            iron=40+16*dry+34*flakes+9*rake-8*ax-4*ay+16*az
            iron*=.50+.5*soft((t-1.85)*4)
            iron+=19*wedges+14*soft((t-2.28)*4)
            iron=mix(iron,236+18*grain,lip*soft((flakes+.6*dry+.045)*4))
            iron-=19*soft((t-3.11)*3)
            col=mix(col,iron,soft((4.2-t)*4))
            col*=1-.21*soft((.25-az)*3)*soft((1.2-val)*2)
        else:
            col=44+brush(430+71*u,82-22*u+14*d,slate)*.37+19*noise(6*x,z*40+13*y)+22*broad
            col+=27*soft((noise(4*x+y*6,11*y-x*4)-.18)*7)
            col+=11*noise(x*17+y*9,z*19+x*3)
            col=paper(col,np.minimum(1-abs(u),1-abs(d))*.4,jag,.74*sat(.66+jag))
    elif g==13:
        angle=np.arctan2(d,u)
        phase=t*18.2+angle*3/(2*pi)+dry*.044
        strand=phase%1
        col=153+40*np.sin(strand*3.55)+32*lit-132*soft((strand-.78)*5)
        col+=12*np.cos(phase*33+u*2)+32*soft((.24-abs(strand-.33))*6)
    elif g==15:
        # Two crossing turns in the binding.
        along=(x-.363)*.8+(y+.794)*.6
        perp=z-1.226
        a=perp+.54*along
        b=perp-.51*along
        high=soft((.022-abs(a))*225)
        delta=mix(b,a,high)
        phase=mix(along+.65*b,along-1.1*a,high)*18
        strand=(phase+delta*11)%1
        col=176+49*np.sin(strand*4.14)-118*soft((strand-.76)*4.4)+lit*27
        col*=.35+.65*soft((.024-abs(delta))*70)
        col+=high*12
    if g in (1,6):
        # Brush outwards from the crack under the burden, following
        # the ridges of the shoulder rather than tracing the silhouette.
        h=1.507-.44*(xx-.42)**2-.58*(y+.274)**2+.017*broad
        crease=h-z-.013*dry
        outer=soft((xx-.24)*7)*soft((.73-xx)*9)
        col*=1-.5*soft((.014-abs(crease-.056))*96)*outer
        col+=38*soft((.027-abs(crease-.088))*45)*outer
        col=mix(col,233+15*grain,soft((.026-abs(crease-.091)+.022*dry)*59)*outer*soft((jag+.15)*2))
        col*=1-.40*soft((z-1.433)*12)*soft((.58-xx)*5)
    if g in (1,10,12,14):col=cinch(col,P,g,jag)
    # ink pooling and blocky paper grain
    col=col*(1-.68*ao)+4.5*dry+4.5*grain
    return np.clip(col,9,253)

def ambient(arrays):
    polys=[];xyz=[]
    for P,N,F,*_ in arrays:
        polys.extend((F+len(xyz)).tolist());xyz.extend(P.tolist())
    tree=BVHTree.FromPolygons(xyz,polys,all_triangles=True)
    count=58;k=np.arange(count)
    h=2*(k+.5)/count-1
    a=2.399963*k
    rays=np.stack([np.sqrt(1-h*h)*np.cos(a),np.sqrt(1-h*h)*np.sin(a),h],axis=1)
    for P,N,F,*_ in arrays:
        occ=[]
        for p,n in zip(P,N):
            o=Vector(p+n*.003)
            total=0
            for ray,weight in zip(rays,rays@n):
                if weight<.06:continue
                _,_,idx,dist=tree.ray_cast(o,Vector(ray),.44)
                if idx!=None:total+=weight*(1-dist/.44)
            occ.append(min(1,total*4/count))
        yield np.array(occ)

def bake(objects):
    source();canvas=np.zeros((S,S));mask=np.zeros((S,S),bool)
    arrays=[data(o) for o in objects]
    for (P,N,F,A,G,uv,W),AO in zip(arrays,ambient(arrays)):
        slots={}
        # Smooth the painted transition across the shoulder loops, using the
        # torso projection on both sides of the socket.
        socket=np.intersect1d(F[G==6],F[G==1])
        edge=np.zeros(len(P))
        edge[socket]=1.
        A[np.intersect1d(F[G==1],F[G==14]),2]=0
        for tri,uv1,g in zip(F,uv,G):
            a,b,c=uv1*S-.5;M=np.column_stack([a-c,b-c])
            if abs(np.linalg.det(M))<1e-8:continue
            lo=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int)
            hi=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
            j,i=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
            w=np.linalg.inv(M)@(np.stack([i,j])-c[:,None])
            w=np.vstack([w,1-w.sum(0)]).T
            ok=w.min(1)>-1.e-6
            if not np.any(ok):continue
            w=w[ok];i=i[ok];j=j[ok]
            f=P[tri];n=unit(np.cross(f[1]-f[0],f[2]-f[0]))
            attrs=A[tri].copy()
            if g==13 and attrs[:,2].min()==0 and attrs[:,2].max()>.30:
                # Terminal section, unwrap the pitch in 3D as well.
                end=attrs[:,2]>0
                length=np.linalg.norm(f[~end].mean(0)-f[end].mean(0))
                attrs[~end,2]=attrs[:,2].max()+length
            slots.setdefault(g,[]).append(np.column_stack((j,i,w@f,w@N[tri],w@attrs,np.tile(n,(len(i),1)),w@AO[tri],w@edge[tri])))
        for g,group in slots.items():
            V=np.vstack(group)
            j,i=V[:,:2].T.astype(int)
            normal=V[:,5:8]
            normal/=np.maximum(1.e-7,np.linalg.norm(normal,axis=1,keepdims=True))
            gray=wash(g,V[:,2:5],normal,V[:,8:11],V[:,11:14],V[:,14])
            if g==13:
                knot=(V[:,4]<1.285)&(V[:,4]>1.16)&(V[:,3]<-.69)
                knot&=(abs((V[:,2]-.363)*.6-(V[:,3]+.794)*.8)>.026)
                gray[knot]=wash(15,V[knot,2:5],normal[knot],V[knot,8:11],V[knot,11:14],V[knot,14])
            if g==6:
                match=wash(1,V[:,2:5],normal,V[:,8:11],V[:,11:14],V[:,14])
                gray=mix(gray,match,soft(V[:,15]*1.3))
            canvas[j,i]=gray
            mask[j,i]=True
    print('coverage',mask.mean())
    for k in range(12):
        patch=mask.copy()
        for d in (1,-1):
            for axis in (0,1):
                fill=~mask&np.roll(patch,d,axis)
                canvas[fill]=np.roll(canvas,d,axis)[fill];mask|=fill
    canvas[~mask]=63
    warm=np.sin(np.pi*canvas/255)**.7
    rgb=np.stack([canvas+6*warm,canvas+.7*warm,canvas-3.7*warm,np.full_like(canvas,255)],-1)
    im=bpy.data.images.new('Kiln ash',width=S,height=S,alpha=False)
    im.pixels.foreach_set(np.clip(rgb/255,0,1).astype('f').ravel())
    im.filepath_raw=os.path.abspath('tmp/ash.jpg');im.file_format='JPEG';im.save(quality=98)
    im=bpy.data.images.load(im.filepath_raw)
    mat=bpy.data.materials.new('Ash');mat.use_nodes=True;nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=im
    mat.node_tree.links.new(tex.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    for ob in objects:ob.data.materials.append(mat)
