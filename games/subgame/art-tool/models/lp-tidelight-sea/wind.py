from paint import *
from mesh import Surface
def sew(c,w,p,col='fff3bd',stride=15):
    # raised linen stitch with the contact darkening along its seat
    q=(p/stride+.5)%1-.5
    c=mix(c,'692e2a',.7*smooth(2.45,1.12,abs(w-1.05))*smooth(.43,.30,abs(q)))
    return mix(c,col,smooth(1.7,.73,abs(w))*smooth(.39,.28,abs(q)))
def patch(u,v):
    x=(u+v-1)*164
    z=(v-u)*164
    f=abs(x)+abs(z)
    r=164-f
    b=mn(abs(x),abs(z))
    # Watery green and buttercream panels
    mask=smooth(-.003,.003,x*z/164**2)
    c=ramp(z,-164,'167264',-74,'27a775',0,'7eca5e',120,'acdf66',164,'4c9747')
    q=ramp(z,-164,'df963c',-81,'ffdc81',0,'fff2ba',120,'fff2c6',164,'e49a47')
    c=mix(q,c,mask)
    c=depth(c,brush(x,z)+4*noise(2*u*328,v*328)+15*sin(x*.038+z*.027)+16*sin(r*.065)-28*G(b/11)-32*G(r/14))
    c=depth(c,17*sin(.34*b+.08*f)*G(b/19)+11*cos(.41*r+.075*b)*G(r/21))
    # diagonal facing & small diamonds, in the same pattern as the fisher's cap
    m=abs((b+10)%20-10)
    c=mix(c,mix('cf7129','f9ffd2',mask),.85*smooth(4.1,2.1,abs(r-26)+m)*smooth(6,18,b))
    c=mix(c,'964321',smooth(6,4,b)*.80)
    c=mix(c,'fff4b8',smooth(3.5,1.9,b))
    c=sew(c,b-6.1,f,col='ffecaa',stride=14)
    c=mix(c,'84442b',smooth(13,7,r))
    c=mix(c,'e7a056',smooth(7,4,r))
    c=sew(c,r-7,abs(x),stride=11)
    c=mix(c,'ffdc7b',.73*smooth(2.2,.73,abs(r-14)))
    # gilt sun in a vermilion leather rosette
    l=np.hypot(x,z)
    c=mix(c,'632839',smooth(43,35,l)*.59)
    c=mix(c,'ffdc83',smooth(35,33,l))
    c=mix(c,depth(V('e64424'),12*sin(l*1.1)+brush(x,z)*.7),smooth(32,31,l))
    c=sew(c,l-28,arctan2(x,z)*28,stride=8)
    c=star(c,x+z,x-z,64,4,.365)
    c=star(c,x,z,64,4,.314)
    c=stud(c,x,z,16)
    for a in [-1,1]:
        c=stud(c,x-146*a,z,7)
        c=stud(c,x,z-146*a,7)
    return c
def tie(u,v,yellow=False):
    x=abs(u-.5)*2
    t=brush(u*52,v*35)*.63+14*sin(5*v+x*3)+7*sin(13*v)
    c=ramp(v,0,'762327',.09,'ffa95e',.23,'ff5136',.39,'da2526',.58,'ff6841',.85,'ff9160',1,'b0252b') if not yellow else ramp(v,0,'c06710',.09,'ffe089',.22,'ffb821',.38,'ed8208',.69,'ffcb29',.91,'fff78a',1,'f1a021')
    c=depth(c,t-48*G((x-.20)/.13)+17*G((x-.84)*7))
    return mix(c,depth(V('ffd893'),t),smooth(.037,.013,abs(x-.835)))
def fibre(u,v):
    return rope(v,u,7)
def spar(u,v):
    c=ramp(u,0,'592338',.1,'a05430',.27,'eb9e52',.5,'b56a37',.89,'70321f',1,'55222b')
    t=v*180
    c=depth(c,wood(t,u*48))
    z=(t+10)%45-22.5
    return mix(c,rope(u,(z*.22)%1,6),smooth(6,3.8,abs(z)))
def painting():
    tile('silk',patch)
    tile('bow',tie)
    tile('lemon',lambda u,v:tie(u,v,True))
    tile('line',fibre)
    tile('stick',spar)
def makekite(n):
    m=Surface('hard','present_shine')
    # Batted, bowed silk. A diamond is four cut gores meeting at the wrapped spine.
    w=.034
    S=np.linspace(w,1-w,5)
    def point(x,z,back):
        a=abs(x);b=abs(z)
        tip=(max(a,b)-.9)/.1
        y=.101*(1-.93*a**1.65-b**1.37)+.041*sin(pi*a)*sin(pi*b)
        y+=.009*sin(8*(a+b))*sin(pi*a)
        if back:y+=.017+max(0,1-(min(a,b)-w)*4)*.023
        return (.687*x,y,.119+z*(.705 if z>0 else .94))
    def uvp(x,z):return (.5+.5*(x-z),.5+.5*(x+z))
    def poly(q,back):
        m.face([point(x,z,back) for x,z in q],[uvp(x,z) for x,z in q],'silk')
    def bind(a,b):
        f=[point(*a,0),point(*b,0),point(*b,1),point(*a,1)]
        m.face(f,[(0,.53),(.94,.53),(.94,.69),(0,.69)],'metal')
    for a in [1,-1]:
        for b in [1,-1]:
            def pp(i,j):return a*S[i],b*S[j]
            for i in range(4):
                for j in range(4-i):
                    q=[pp(i,j),pp(i+1,j),pp(i,j+1)]
                    if i+j<3:q.insert(2,pp(i+1,j+1))
                    for side in (0,1):poly(q,side)
                bind(pp(i,4-i),pp(i+1,3-i))
        for horizontal in [False,True]:
            def edge(s,index):
                return (s*w,a*S[index]) if not horizontal else (a*S[index],s*w)
            for i in range(4):
                q=[edge(-1,i),edge(1,i),edge(1,i+1),edge(-1,i+1)]
                poly(q,0)
                m.face([point(*p,1) for p in q],[(0,i/4),(1,i/4),(1,(i+1)/4),(0,(i+1)/4)],'stick')
            if horizontal or a==1:bind(edge(-1,4),edge(1,4))
            else:tail=[point(*edge(-1,4),0),point(*edge(1,4),0),point(*edge(1,4),1),point(*edge(-1,4),1)]
    Q=[(-w,-w),(w,-w),(w,w),(-w,w)]
    poly(Q,0)
    m.face([point(*p,1) for p in Q],[(.43,0),(.57,0),(.57,1),(.43,1)],'bow')
    # The bridled tail sweeps through each pinched bow knot. No intersecting ribbon cards.
    def at(t):
        return .125*sin(t*.98)-.018*t,.036*cos(.91*t)-.006,-.787-.168*t
    def sq(t,width,dy,hh):
        x,y,z=at(t)
        return [(x+width*a,y+dy*b,z+hh*a) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    R=tail
    for i in range(n):
        h=i+1
        k=['bow','lemon'][i%2]
        x,y,z=at(h)
        a=.28*cos(h*2+.7)
        L=sq(h,.026,.021,.026*a)
        T=[(xx,yy,zz+.026) for xx,yy,zz in L]
        B=[(xx,yy,zz-.026) for xx,yy,zz in L]
        m.grid('line',[R,sq(h-.53,.011,.012,0),[(x+aa*.011,y+bb*.012,z+.051) for aa,bb in [(-1,-1),(1,-1),(1,1),(-1,1)]],T],[0,.45,.86,1],wrap=True)
        for j in [0,2]:
            m.band(k,T[j:j+2],B[j:j+2],1,0,[.412,.588],False)
        for sign in [-1,1]:
            j0,j1=(0,3) if sign<0 else (1,2)
            pre=[T[j0],B[j0],B[j1],T[j1]]
            last=.59
            for dx,rad,dz,width,step in [(.045,.023,.005,.013,.64),(.106,.054,.011,.024,.89),(.133,.05,.014,.013,1.)]:
                row=[(x+sign*(dx-zs*rad*a),y+ys*width+sign*.012+dz,z+sign*a*dx+rad*zs+dz) for zs,ys in [(1,-1),(-1,-1),(-1,1),(1,1)]]
                for j in range(4):
                    b=(j+1)%4
                    def tt(l):return [1,0,.12,.88][l]
                    m.face([pre[j],pre[b],row[b],row[j]],[(last,tt(j)),(last,tt(b)),(step,tt(b)),(step,tt(j))],k)
                last=step;pre=row
            m.face(row,[(.99,.99),(.99,0),(.87,0),(.87,.99)],k)
        R=B
    m.face(R,[(.4,.1),(.6,.1),(.6,.96),(.4,.96)],k)
    return [m]
def kite():return makekite(4)
def kiteBig():return makekite(3)
