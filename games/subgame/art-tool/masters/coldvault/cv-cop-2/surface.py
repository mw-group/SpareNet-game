import numpy as np
from layout import base
from math import pi
def clamp(t):return np.clip(t,0,1)
def ramp(x,a,b):return clamp((x-a)/(b-a))
def bell(x,w):return np.exp(-(x/w)**2)
def inside(d,w=1.):return ramp(d,w,-w)
def band(x,a,b,w=1.):return inside(np.maximum(a-x,x-b),w)
def curve(x,*p):return np.interp(x,p[::2],p[1::2])
def box(x,y,w,h,r):
    a=abs(x)-w+r;b=abs(y)-h+r
    return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def wrap(u,n):return (u+n*.5)%n-n*.5
def ridge(q,w):return bell(q,w)-.6*bell(q-w*1.6,w*.6)

# garment co-ordinates in pattern space. Tangible relief in mm is evaluated
# on the subdivided cage. Tiny stitch, pore and edge relief uses texel samples.
def detail(name,u,v,p=None):
    n=base(name);s=-1 if name.endswith('R') else 1
    x=u;y=v
    d=u*0
    if n=='face':
        j=abs(u)
        # orbit, upper lids, lacrimal crease, zygoma, levator, alar cartilage
        a=curve(j,0,0,1,27,2,51,3,84,4,123,5,159,6,191,7,207,8,218)
        r=(a-84)/42;eye=v-320+3*r+1.8*np.sign(u)
        front=ramp(j,6.1,5.1)*band(v,218,684,10)
        iris=np.hypot(r,eye/13)
        brow=v-291+13*r
        d+=front*(3.7*bell(brow,15)*bell(r,1.48)-1.9*bell(eye,24)*bell(r,1.2)
               +3.35*bell(iris,1.1)+1.7*bell(eye+11-6*r*r,4.2)*bell(r,1.)
               +.9*bell(eye-11+4*r*r,3.8)*bell(r,1.)-.8*bell(eye-21,4)*bell(r,.85)
               +1.3*bell(a-19,11)*bell(v-267,31)-.87*bell(a,7)*bell(v-266,31)
               +1.8*bell(a-126,34)*bell(v-360-8*r,25)
               +2.7*bell(a-38,16)*bell(v-408,16)-2.8*bell(a-29,11)*bell(v-419,7)
               +2.4*bell(a,28)*bell(v-396,14)
               -1.7*bell(a-51-.56*(v-407),7)*bell(v-422,36)
               +1.8*bell(v-474-.09*a,8)*bell(a,56)
               -1.8*bell(v-484-.12*a,4)*bell(a,62)
               +1.22*bell(v-493-.10*a,6)*bell(a,54))
        d+=0.27*np.sin(u*9+v*.071)*np.cos(v*.05+u*3.7)*band(v,535,665,30)*ramp(j,7,5)
        # chin strap and partial ear cups
        chin=(j-8.1+.011*np.maximum(v-428,0))*40
        d+=3.7*inside(abs(chin)-8,2)*band(v,221,633,14)
        d+=4.2*bell(j-9.1,.5)*bell(v-351,74)
        # helmet plate, suspension rail, slotted lock and temple pins
        span=np.minimum(j,16-j)
        rx=span*curve(v,0,8,20,20,77,41,144,51,200,53)
        d+=3.6*inside(rx-44,5)*band(v,2,157,5)+1.34*bell(rx-42,3.9)*band(v,28,151,5)
        buckle=box(rx,v-73,34,56,10)
        d+=6.3*inside(buckle,5)*ramp(j,4,2)+3.2*inside(box(rx,v-55,31,14,5),3)*ramp(j,4,2)
        d-=2.55*inside(box(rx,v-45,21,5,4),1.6)*ramp(j,4,2)
        b=box(rx,v-126,57,20,8)
        d+=4.5*inside(b,4)*ramp(j,11,14)
        side=(j-8.93)*51
        sy=(v-121)*1.84
        cap=box(side,sy,58,26,19)
        stud=np.hypot(side-11,(v-158)*2.43)
        d+=6.7*inside(cap,4)+3.6*inside(np.hypot(abs(side)-36,sy)-10,2)
        d+=6.5*inside(stud-31,4)+5.6*bell(stud,19)
        d+=1.23*ridge(v-183,5.8)
        if p:
            p.line(rx-43,v,band(v,17,154,5),leather=False)
            p.rim(buckle,ramp(j,4,2))
            p.rim(b,ramp(j,11,14))
            p.rim(cap,1);p.rim(stud-31,1)
            p.rim(stud-21,1)
            p.rim(np.hypot(abs(side)-36,sy)-10,1,.9)
            p.rim(box(rx,v-45,21,5,4),ramp(j,4,2),.67)
            p.line(abs(chin)-7,v,band(v,220,579,14),leather=True)
            p.rim(v-180,1)
            p.gloss(inside(iris-1,.14)*front,54)
    if n=='coat':
        a=wrap(u,24);j=abs(a);m=np.minimum(j,12-j)
        # curved band of the plate carrier
        q=curve(m,0,0,1,34,2,65,3,91,4,115,5,147,6,181)
        x=q*np.sign(a);flank=ramp(m,4.4,3.95)
        # padded collar with compressed fabric
        d+=(2.9*ridge(v-155-4*np.sin(u*.67)-1.2*np.sin(u*1.7),4)
            +1.8*ridge(v-171+5*np.cos(u*.82),4)+2.3*bell(v-144,2.4))
        d+=2.4*bell(v-426,4)-3.2*bell(v-435,4.4)
        # heavy load-bearing cloth backing
        plate=box(q,v-319,89,107,15)
        d+=4.3*inside(plate,5)
        tab=box(q,v-378,78,48,7)
        d+=5.4*inside(tab,3)
        ids=box(q,v-286,85,19.8,2.2)
        d+=1.8*inside(ids,2)
        if p:
            p.line(v-147,u*18,1)
            p.line(v-150,u*18,1)
            p.line(q-2.7,v,band(v,145,184,1))
            p.line(v-185,u*18,1)
            p.line(v-423,x,1)
            p.patch(plate,x,v,'canvas',1,.55)
            p.patch(tab,x,v,'web',1,.65)
            p.patch(ids,x,v,'white',1,1)
        for vv in [339,370,401]:
            r=box(q,v-vv,74,8,1.65)
            sep=abs(wrap(x,29))
            d+=3.7*inside(r,2.)*(1-.62*bell(sep,1.75))
            if p:
                p.patch(r,x,v,'web',1,1)
                p.line(sep,v,inside(r),double=True)
                p.shade*=1-.24*inside(r)*bell(sep,1.35)
            side=box(176-q,v-vv,77,8,1.5)
            d+=2.8*inside(side,2.6)
            if p:p.patch(side,x,v,'web',1,.8)
        # shoulder harness, in the same surface as the yoke
        sec=(m-curve(v,184,3.4,196,2.94,224,2.61,270,2.79,330,3.35,363,3.87))*31
        # spread across top shoulder
        top=v-195+2*np.cos(u)
        strap=np.minimum(box(sec,v-275,13.8,89,3.5),box(160-q,top,67,5.5,3.))
        d+=10.7*inside(strap,2.6)+.8*bell(strap,1.8)
        if p:p.patch(strap,sec,v,'tan',1,1)
        for k in (243,316):
            b=box(sec,v-k,16.5,6.3,2)
            d+=3.6*inside(abs(b)-1.9,1.5)*ramp(j,6,4)
            if p:p.edge(abs(b)-1.8,'brass',ramp(j,6,4))
        # mic and armored cable
        dx=(a-2.53)*36-(v-220)*.10;dy=v-222+dx*.17
        shell=box(dx,dy,18.5,24,6)
        grille=box(dx,dy+3,14,16,3)
        cord=sec+9-(v-268)*.08;cm=band(v,236,349,4)*ramp(a,1,2)*ramp(a,6,5)
        d+=6.3*bell(cord,3.3)*cm
        d+=17.7*inside(shell,4)+3.*inside(grille,2)
        if p:
            p.edge(abs(cord)-3.1,'rubber',cm)
            p.rim(wrap(v+cord*.23,3.9),cm*inside(abs(cord)-3),.58)
            p.edge(shell,'rubber',1)
            p.edge(grille,'metal',1)
            p.metal*=1-.61*inside(grille,1)
            p.gloss(inside(grille,1),170)
            sl=box(dx,wrap(dy+3,5.2),11,1.34,1.21)
            p.edge(sl,'black',band(dy,-17,11),.24)
            p.wear+=.66*bell(sl-1,.46)*band(dy,-17,11)
            p.bump-=.56*inside(sl,.22)*band(dy,-17,11)
        # belt, three independent leather cases on each side
        belt=abs(v-464)-16
        d+=4.3*inside(belt,2.)
        if p:p.patch(belt,x,v,'leather',1,.89)
        buckle=box(x,v-464,25,14,2.2)
        d+=7*inside(buckle,1.8)*ramp(j,4,2)
        if p:
            p.edge(buckle,'metal',ramp(j,4,2))
            p.edge(box(x,v-464,15,11,1.8),'gun',ramp(j,4,2))
            p.edge(box(abs(x)-19,v-464,2,10,.9),'black',ramp(j,4,2))
            p.edge(box(x,abs(v-464)-11,6,2,1),'metal',ramp(j,4,2))
        keep=abs(q-48)-5
        d+=4*inside(keep,2)*inside(abs(v-464)-21,3)
        if p:p.patch(box(q-48,v-464,5,21,1.5),x,v,'leather',1,1)
        for i,(offset,width) in enumerate([(87,17.4),(127,20.1),(167,17.7)]):
            bx=q-offset
            by=(v-464)*1.24
            case=box(bx,by,width,28,5.4)
            flap=box(bx,by+14.-.18*abs(bx),width-1.15,14,5.)
            stud=np.hypot(bx,by+3.3)-2.6
            d+=(21.5 if i==0 else 18 if i==1 else 14)*inside(case,2.5)+6.6*inside(flap,1.7)+2.5*inside(stud,1.5)
            if p:
                p.patch(case,bx,by,'leather')
                p.patch(flap,bx,by,'leather')
                p.edge(stud,'brass',1,1.)
        jfly=x+7
        d+=2.5*inside(box(jfly,v-526,10,39,6),2)*ramp(j,3,1)
        if p:
            p.line(box(jfly,v-526,10,39,6),v,band(v,494,558,3)*ramp(j,3,1))
            p.line(v-501,x,1)
        d+=4*ridge(v-553+q*.43+3*np.sin(u*2),7.5)*band(v,504,583,7)*ramp(q,7,65)
    if n=='arm':
        a=wrap(u,12);x=(a-3)*24
        pocket=box(x,v-302,27,39,6)
        flap=box(x,v-274,29,12,5)
        stud=np.hypot(abs(x)-20,v-280)
        d+=8.6*inside(pocket,4)+6.*inside(flap,2.2)+2.1*inside(stud-2.6,1.5)
        elbow=box(wrap(a-5,12)*22,v-409,34,46,13)
        d+=3.1*inside(elbow,3)
        # Radial folds pulled toward the elbow and wrist
        for row,phase,amp,width in [(260,.3,4,10),(321,1.9,3,9),(348,1.4,5,7),(369,2.9,6,5.7),(392,2.4,4.9,7),(420,4.8,5,7),(452,3.2,4.1,8),(475,2.7,4.7,6)]:
            b=row+9*np.sin(u*1.047+phase+s*.7)+4*np.cos(u*.524+phase)
            d+=amp*ridge(v-b,width)*(.68+.31*np.sin(.524*u+phase*2+s))*(1-inside(pocket,8))
        d+=3.4*bell(v-506,3.8)-2.5*bell(v-498,3)
        if p:
            p.line(v-222-6*np.cos(u*pi/6),u*20,1)
            p.line(wrap(u-4.75,12)*21,v,band(v,226,496,2))
            p.patch(elbow,u*20,v,'canvas',1,.64)
            p.patch(pocket,x,v,'canvas',1,.75)
            p.line(abs(x)-9,v,inside(pocket,1))
            p.patch(flap,x,v,'canvas')
            p.edge(stud-2.4,'brass',1)
            p.patch(box(wrap(u-3,12)*16,v-515,81,14,3),x,v,'web',1,.75)
    if n=='leg':
        a=wrap(u,16);m=abs(a);x=a*27
        px=(u-4)*28
        pocket=box(px,v-659,44,53,8)
        flap=box(px,v-616-3*np.cos(px*.065),46,16,5)
        pleat=(abs(px)-17)
        d+=11*inside(pocket,3)+5*inside(pleat,3)*inside(pocket,4)+8.2*inside(flap,2.)
        d+=2.7*ridge(v-680+px*.35,6)*inside(pocket,5)
        d+=2.0*ridge(v-653-px*.75,4)*inside(pocket,5)
        if p:
            p.line((u-4.5)*24,v,band(v,584,999,3))
            p.patch(pocket,px,v,'canvas',1,.72)
            p.line(pleat,v,inside(pocket))
            p.shade*=1-.38*inside(pocket)*bell(pleat+3.1,3.4)
            p.patch(flap,px,v,'canvas')
        for row,amp,width,freq,phase in [(622,5,7,2,.4),(700,4.5,8,2,1.9),(727,6.8,6.6,2,3),(743,3.3,4,3,2.87),(885,4.,7,2,1.1),(922,6.7,7,2,3.4),(946,5.8,6,2,3.),(977,7.5,6,2,1.4),(988,3.5,4,3,.9)]:
            yy=row+10*np.sin(u*pi/8*freq+phase+.37*s)+3*np.sin(u*3*pi/8+s)
            d+=amp*ridge(v-yy,width)*(.66+.34*np.sin(u*pi/8+2*phase+s))*(1-inside(pocket,5))
        x=a*20
        cap=(abs(x/37)**2.38+abs((v-811)/46)**2.38)**(1/2.38)*40-40
        backing=cap-10
        for k in (783,835):
            b=abs(v-k)-7.3
            d+=4.6*inside(b,2.1)*ramp(backing,0,5)
            if p:p.patch(b,x,v,'leather')
        d+=6.9*inside(backing,2.3)+9.*inside(cap,2.4)+2.2*bell(cap+4,1.9)
        if p:
            p.patch(backing,x,v,'rubber')
            p.edge(cap,'gun',1)
            p.wear+=.9*p.weather*inside(cap)*bell(cap+8,10)
            p.rim(cap+3.8,1,.65)
            for t,w in [(0,31),(27,23)]:
                b=np.hypot(abs(x)-w,abs(v-811)-t)
                p.edge(b-2.7,'brass',1);p.edge(b-1.4,'black',1,.45)
        # leather boot, bellows tongue, toe cap, raised eyelets
        x=a*14
        tongue=box(x,v-1057,15,58,5)
        toe=v-1118+np.clip((abs(a)-1),0,3)*6
        d+=3.7*inside(4-abs(x)+12,2)*band(v,1005,1100,4)
        d+=3.8*bell(v-1009,2.)+3.1*bell(v-1148,2.3)+1.4*ridge(toe,1.8)*ramp(m,3,2.6)
        if p:
            p.line(v-1009,x,1);p.line(v-1013,x,1)
            p.patch(tongue,x,v,'leather',1,.68)
            p.line(toe,x,ramp(m,3,2.6))
            p.line(v-1142,x,1);p.line(v-1148,x,1)
            p.wear+=.81*p.weather*(bell(toe-11,11)*ramp(m,4,1)+bell(v-1144,4))
            p.line(abs(a-6)*16-7,v,band(v,1005,1141))
            p.edge(abs(v-1162)-11.5,'rubber',1)
            p.rim(wrap(x+v*.36,10),band(v,1157,1173),.78)
        for i in range(7):
            y=v-1018-i*13.3;xx=abs(x)-14.7
            d+=1.85*bell(xx,3)*bell(y,3)
            if p:
                rim=np.hypot(xx,y)
                p.edge(rim-3,'brass',1);p.edge(rim-1.82,'black',1,.3)
        k=band(v,1018,1099,1)*ramp(abs(x),16,14)
        for sign in (1,-1):
            l=wrap(v-1018-6.65-sign*x*.452,13.3)
            d+=2.45*bell(l,1.9)*k
            if p:p.edge(abs(l)-1.44,'lace',k,wear=.72)
    if n=='hand':
        a=wrap(u-4,16);x=a*12
        cuff=box(x,v-537,51,10,4)
        knuckle=box(x,v-585,35,13,5)
        d+=3.6*inside(knuckle,2.4)+2.3*inside(cuff,2.)
        if p:
            p.patch(cuff,x,v,'rubber')
            for k in (-18,0,18):p.line(x-k,v,band(v,546,604,2))
            p.patch(knuckle,x,v,'rubber')
    if n in ('thumb','fing'):
        x=(u%6-3)*7;y=v*70
        d+=1.23*bell(x,9)*band(y,12,52,5)-.66*bell(wrap(y-17,16),2)
        if p:
            p.line(abs(x)-8,y,band(y,4,57),leather=True)
            for row in (16,31,46):p.line(y-row,x,1,leather=True)
    if n=='roll':
        x=u*19;y=abs(v)*145
        b=box(x,y-79,13,11,2)
        hoop=abs(y-79)-8.9
        d+=3.4*inside(hoop,1.45)+3.7*inside(abs(b)-1.6,1.4)
        d+=1.9*ridge(y-132,4)+1.35*np.cos(x*.125+y*.11)*np.cos(y*.13)*ramp(hoop,0,8)
        if p:
            p.line(y-133,x,1)
            p.line(y-130,x,1)
            p.line(x+56,y,1)
            p.patch(hoop,x,y,'leather')
            p.edge(abs(b)-1.66,'brass',1)
            p.edge(box(x,y-79,12,1,1),'brass',1)
            p.edge(np.hypot(wrap(x-20,12),y-79)-1.52,'black',band(x,14,53))
    if n=='disk':
        r=np.hypot(u,v);spiral=wrap(r*3.45-np.arctan2(v,u)/(2*pi),1.)
        d+=(-6*bell(spiral,.14)+2*bell(spiral-.2,.16))*ramp(r,1,.84)-9*bell(r,.21)
        if p:p.rim(spiral*8,ramp(r,1,.89),1.32)
        if p:p.shade*=1-.71*bell(spiral,.155)-.32*bell(r,.23)
    if n=='sole':
        groove=wrap(u+.11*abs(v),.23)
        d-=4.6*bell(groove,.026)*ramp(abs(v),.97,.73)
        if p:p.edge(.026-abs(groove),'rubber',1,0)
    return d
