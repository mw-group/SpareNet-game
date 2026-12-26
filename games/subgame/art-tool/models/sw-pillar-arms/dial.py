from workshop import *
from mathutils.geometry import delaunay_2d_cdt
def paint():
    V,U=np.mgrid[0:512,0:512]+.5
    x=(U-167)*269/161;y=(167-V)*269/161
    r=np.hypot(x,y);a=np.arctan2(x,y)
    b=x*.72+y*.69;h=y*.72-x*.69
    # Broken bands of reflected light and the dark side of the swell.
    br=wash(b/5,h/27,27)*11+wash(b/2.6,h/32,15)*6
    rough=grain(x,y)*.67+br
    dust=wash(x*.35,y*.35,22)
    s=wash(x*.081,y*.081,9)
    cen=wash(x/83,y/83,31)*13
    arcs=wash(r/2.1,a*8,6)*7+wash(r/6,a*4.5,6)*9
    refl=fog(b,77)*sat((h-6)/80)
    g=126+cen+rough*.74+arcs+refl*78+29*fog(b+14+s*6,29)*sat(h/96)
    g+=pulse(b+s*3,-67,-47,7)*sat((h-66)/45)*22
    g-=55*fog(b+24,63)*sat((-h-35)/54)+25*fog(b-155,35)
    g+=20*fog(b-126,18)*sat((h+27)/50)
    g+=sat(dust-1.12)*14
    # Two long dry strokes where the bevel has been wiped with a rag.
    streak=wash(b/2,h/58,35)*.21
    g+=25*pulse(b+s*4,-28,18,11)*sat(streak+.78)*pulse(h,56,182,35)
    g-=19*pulse(b+s*5,58,83,9)*sat(.6-streak)*pulse(h,-227,12,34)
    g-=23*fog(r-228,30)
    # ghost fan below the socket, worn away by successive needles
    for angle,reach,w in [(-2.09,131,.019),(-2.34,194,.012),(-2.37,173,.016),(-2.85,153,.042),(-2.93,195,.011),(2.99,198,.035),(2.91,160,.012),(2.42,188,.024),(2.30,117,.011),(.068,188,.019)]:
        m=sat((reach-r+s*8)/42)
        g+=m*(-37*fog(a-angle,w)+22*fog(a-angle-w,w*.54))
    # Uneven broad ink lifts in the reflected patch. They run across the
    # turning marks, left by the rag used to wipe graphite off the face.
    for seed,(x1,y1,x2,y2,w,light) in enumerate([
        (-174,86,-61,174,9,36),(-151,84,-42,163,4,32),(-125,104,-28,155,13,21),
        (-89,17,-33,58,6,27),(-71,35,-19,72,3,44),(-68,47,-22,75,3,24),
        (81,-105,162,-33,13,-28),(46,-128,153,-48,7,-18),(93,-80,161,-21,5,29),
        (32,149,68,129,5,-24),(-188,-90,-150,-117,6,40),
        (-106,-75,-36,-29,4,-29),(49,-32,146,-141,5,-31),
        (-110,2,-61,-12,4,20),(57,76,141,59,5,-17)]):
        g+=light*swipe(x,y,x1,y1,x2,y2,w,64+seed)
    # cut graduations. Deep grooved indices have a light lip on just one side.
    def ticks(g,div,rad,length,w):
        step=2*pi/div
        arc=(((a+.5*step)%step)-.5*step)*r
        zz=rad-r
        gate=pulse(zz,-1,length,1.6)
        g=mix(g,225+rough,band(arc-1.8,w+1,1.25)*gate*.77)
        g=mix(g,15+rough*.53,band(arc+dust*.22,w,1.4)*gate)
        return g
    g-=37*band(r-193,1.7,2)+10*band(r-215,9,3)
    g+=53*band(r-191,1,1)
    g=ticks(g,100,222,14,1.52)
    g=ticks(g,20,226,29,2.3)
    g=ticks(g,4,232,50,3.5)
    g=ticks(g,40,190,12,1.32)
    g=ticks(g,10,190,39,3.5)
    g=mix(g,35+rough,band(r-170,1,1)*.58)
    # an erased zero, bright fresh filings in the cut
    filed=band(x,37+s*6+dust*2,14)*sat((y-190+dust*4)/17)
    g=mix(g,217+rough+19*wash(x/2,y/50),filed)
    g=mix(g,28+rough*.6,band(x-1,2.2,1.35)*pulse(y,170,215,3))
    g=mix(g,246,band(x+3,1,1)*pulse(y,162,215,4))
    # seal at six
    g=mix(g,163+rough*.6,band(x,24,6)*pulse(y,-231,-184,9))
    g=seal(g,x,y+207,21,19+dust*9)
    # Deep central socket with a ragged broken spindle.
    g-=88*fog(np.hypot(x-6,y+14),44)
    shine=(y-x)/50
    g=mix(g,39+shine*32+arcs+rough*.66,band(r,39,2))
    g+=band(r-38,1.6,1.3)*(65+75*shine)
    g+=band(r-34,1.3,1.25)*(36+37*shine)
    g=mix(g,13+rough*.3,band(r,28,2))
    g+=band(r-27,1.5,1)*(54-60*shine)
    g=mix(g,39+12*rough/10+69*sat(-x/9),band(r,19,1))
    g=mix(g,111+rough*1.8+54*sat((y-x)/7),band(r,10,1))
    g+=band(y-x*.49-4,1.3,1.3)*band(r,11,1)*103
    # rolled, hand burnished edge
    notch=22*band(x,52,3)*sat(1-(x/51)**2)**1.75*sat(y/80)
    d=269-r-notch
    g-=80*fog(d-26,7)
    g=mix(g,35+rough*.55,band(d-23,2.6,1.5))
    edge=137+37*sat(shine)+rough*.7+arcs*.8
    edge+=67*band(d+s*1.24-10,5.5,3.3)+33*band(d-3,2,1.1)
    edge-=58*band(d-18,2.3,2)
    # drag ink over the rolled edge in a handful of heavy skips
    scuff=wash(a*14,d/6,21)
    edge-=106*sat(scuff-.66)*pulse(d+dust,3,19,3)
    edge+=41*sat(wash(a*8,d/5,19)-.02)*pulse(d,1,15,4)
    edge+=67*filed
    edge+=35*sat(wash(a*23,d/2,16)+.2)
    g=mix(g,edge,sat(21.5-d))
    # Reverse, with brushed concentric swaths, rubbed rivet plates and shadows.
    x=(U-380)*270/125;y=(380-V)*270/125
    r=np.hypot(x,y);a=np.arctan2(x,y)
    grain2=grain(x,y)
    s=wash(x/8,y/8,8)
    arcs=13*wash(r/9,a*5,24)+6*wash(r/3,a*5,30)
    k=85+30*sat((x+y)/189)+grain2+arcs-31*fog(r-232,32)-25*fog(r,167)
    k+=37*sat(s-.35)*fog(r-169,84)
    k+=16*fog(r-162,3.1)+26*band(r-213,2,2)
    k-=32*band(r-219,2.2,2)
    for cx,cy,bw,bh in [(0,96,32,47),(131,82,38,44)]:
        dx=x-cx;dy=abs(y)-cy
        k*=1-.64*fog(dx+16,bw*1.6)*pulse(y,-cy-33,cy,32)
        plate=np.maximum(abs(dx)/bw+sat((abs(dy)/bh-.58)/.43)*.34,abs(dy)/bh)
        k=mix(k,39+grain2*.69+10*s,band(plate,1,.06))
        k+=band(plate-.92,.028,.044)*(61+39*sat((dx+y)/30))
        k=mix(k,21,band(plate-1.04,.032,.048))
        k=pin(k,dx,dy-(bh-13),8)
    for seed,(x1,y1,x2,y2,w,light) in enumerate([
        (-191,66,-84,165,13,42),(-143,156,-69,187,4,61),(-136,-131,-51,-176,11,-24),
        (62,189,138,157,7,38),(159,-91,128,-149,13,-26),(-191,0,-167,-99,6,36),
        (204,-51,204,42,7,53),(93,83,69,137,9,-29),(-173,64,-103,130,3,47)]):
        k+=light*swipe(x,y,x1,y1,x2,y2,w,91+seed)
    k=seal(k,x+121,y,28,172+s*19)
    k+=band(np.hypot(x+121,y)-37,1.7,2)*41
    d=270-r-19*band(x,55,4)*sat(1-(x/53)**2)**1.75*sat(y/80)
    k-=48*fog(d-42,6)
    k=mix(k,99+arcs+grain2+26*np.cos(a*4)+108*band(d-6+s,5,3)+61*band(d-33,3.8,2)-48*band(d-22,3,2),sat(39-d))
    k=mix(k,211+grain2*1.35+arcs+24*np.sin(a*7)+14*s,band(d-36,7,3))
    k+=59*band(d-30+s,1.5,2)
    g=np.where(np.hypot(U-380,V-380)<132,k,g)
    # grip
    u=(U-350)/152;v=(V-10)/211*288
    w=wrap(u,v,152,25)
    end=144-abs(144-v)
    w=mix(w,50+24*np.sin(u*13)+grain(u*185,v)+110*band(end-59,4,2)+69*band(end-8,2,1),sat((65-end)/2))
    w+=48*band(end-70,1.5,2)
    g=np.where((U>=342)&(V<=227),w,g)
    # dark leather strap
    u=(U-10)/187;v=(V-346)/155
    dx=(u%.5-.19)*103;dy=(v-.5)*320
    k=45+grain(dx,dy)*.61+9*wash(dx*.25,dy*.024)
    k+=31*fog(dy,60)-21*sat(abs(dy)/142)
    k+=29*band(abs(dx)-18,1.22,1)-24*band(abs(dx)-15,1.,1)
    k+=108*band(abs(dx)-15,.68,.62)*band((dy%11)-5,3,1)
    k=mix(k,18+grain(dx,dy)*.6,sat(abs(dx)-19))
    k+=56*band(dx+18,.94,.76)*sat(.35+s)+16*fog(dx+11,3)
    k=seal(k,dx,dy*.56,11,154+grain2)
    g=np.where((U<204)&(V>338),k,g)
    return g

def dial():
    obj=Surface('sw-dial')
    # Four closely spaced quadrants at the filed seat, even pitches elsewhere.
    degrees=[0,4.9,10.6,20,30,40,50,60,70,80,90,101,112,123,134,145,156,168,180]
    angles=[math.radians(a) for a in degrees+[360-a for a in degrees[-2:0:-1]]]
    def circle(n,r,z,cut=0):
        loop=[]
        for i in range(n):
            a=angles[i] if n==36 else i*2*pi/n
            d=min(a,2*pi-a)
            notch=cut*max(0,1-(d/.19)**2)**1.75
            loop.append(obj.point(((r-notch)*sin(a),(r-notch)*cos(a),z if type(z)!=list else z[i])))
        return loop
    def front(i):
        x,y,z=obj.v[i];return (167+x*161/269,167-y*161/269)
    def back(i):
        x,y,z=obj.v[i];return (380+x*125/270,380-y*125/270)
    def fan(inner,outer,uv):
        # Stitch loops of unequal density in angular order.
        n=len(inner);m=len(outer);i=j=0
        while i<n or j<m:
            t=[inner[i%n],outer[j%m]]
            if i==n or (j<m and (2*j+1)*n<=(2*i+1)*m):
                j+=1;t.append(outer[j%m])
            else:
                i+=1;t.append(inner[i%n])
            obj.poly(t,[uv(k) for k in t])
    spindle=circle(8,11,[138,132,137,131,129,130,134,135])
    hole=circle(8,17,105);bezel=circle(8,25,116);boss=circle(12,45,115)
    face=circle(36,246,91,20);lip=circle(36,269,105,22);outer=circle(36,270,66,19)
    obj.poly(spindle,[front(i) for i in spindle])
    for inner,perimeter in [(spindle,hole),(hole,bezel),(bezel,boss),(boss,face),(face,lip)]:fan(inner,perimeter,front)
    def side(i):
        x,y,z=obj.v[i]
        return (380+x*.88*125/270,380-y*.88*125/270)
    fan(outer,lip,lambda i:side(i) if i in outer else back(i))
    # Mounting openings on the underside. Each strap turns into the actual back skin.
    holes=[]
    def handle(path,profile,uvbox,steps):
        prev=None;old=None
        for l,(y,z,scale) in enumerate(path):
            if l==0:ty,tz=0,-1
            elif l==len(path)-1:ty,tz=0,1
            else:
                a=path[l-1];b=path[l+1]
                ty=b[0]-a[0];tz=b[1]-a[1];length=math.hypot(ty,tz);ty/=length;tz/=length
            loop=[]
            for x,d in profile:
                X=x*scale;Y=y-d*tz*scale;Z=z+d*ty*scale
                if l in [0,len(path)-1]:
                    Z=90-24*(X*X+Y*Y)/270**2
                loop.append(obj.point((X,Y,Z)))
            if l in [0,len(path)-1]:holes.append(loop)
            u0,v0,u1,v1=uvbox
            uv=[(u0+(u1-u0)*i,v0+(v1-v0)*([0,.18,.292,.708,.82,1][l] if len(path)==6 else l/(len(path)-1))) for i in steps]
            if prev:obj.grid(prev,loop,old,uv)
            prev=loop;old=uv
    handle([(-94,0,1.21),(-85,26,1.1),(-61,0,1),(61,0,1),(85,26,1.1),(94,0,1.21)],
           [(16*cos(i*pi/3),17*sin(i*pi/3)) for i in range(6)],(350,10,502,221),[i/6 for i in range(7)])
    handle([(-80,0,1),(-76,5,1),(-53,-37,1),(0,-53,1),(53,-37,1),(76,5,1),(80,0,1)],
           [(111,-7),(151,-7),(151,7),(111,7)],(10,346,197,501),[0,.38,.50,.88,1])
    allv=outer+sum(holes,[])
    poly=[[allv.index(i) for i in ring] for ring in [outer]+holes]
    verts=[Vector(obj.v[i][:2]) for i in allv]
    pts,_,faces,original,_,_=delaunay_2d_cdt(verts,[],poly,0,.00001)
    def inside(c,P):
        v=[verts[i] for i in P];return all((b-a).cross(c-a)>=-1e-4 for a,b in zip(v,v[1:]+v[:1])) or all((b-a).cross(c-a)<=1e-4 for a,b in zip(v,v[1:]+v[:1]))
    def inside_outline(p):
        return sum((a.y>p.y)!=(b.y>p.y) and p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x for a,b in zip(verts[:36],verts[1:36]+verts[:1]))%2
    for f in faces:
        centre=sum((pts[k] for k in f),Vector((0,0)))/3
        if any(inside(centre,p) for p in poly[1:]) or not inside_outline(centre):continue
        idx=[allv[original[i][0]] for i in f]
        uv=[side(i) if i in outer else back(i) for i in idx]
        obj.poly(idx,uv)
    mat=material('Washi_Dial',paint())
    m=obj.build(mat)
    glb('sw-dial',[m],mat)
    return m
