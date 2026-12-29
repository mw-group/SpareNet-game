"""Sweeps, wired lights, instruments and the radial vault frame.
Build details as profiles cut into the parent patch in local chart space.
"""
from math import *
import structure as s
from structure import grid,patch,pairs,span,flat,cuts,dist,lerp,xyz
high=False
def loop(a,b,c,d,e=0):
    return [(a,c,e),(b,c,e),(b,d,e),(a,d,e)]
def frame(P,F,r,profiles,depth=0):
    a,b,c,d=r
    prev=loop(a,b,c,d,depth)
    for inset,e,st,g in profiles:
        curr=loop(a+inset,b-inset,c+inset,d-inset,e)
        for j in range(4):
            p,q,w,z=prev[j-1],prev[j],curr[j],curr[j-1]
            L=dist(p,q)
            cuts1=cuts(0,1,.392/L)
            for u,v in pairs(cuts1):
                pts=[lerp(p,q,u),lerp(p,q,v),lerp(z,w,v),lerp(z,w,u)]
                patch([P(*pt) for pt in pts],[(u*L/3,0),(v*L/3,0),(v*L/3,1),(u*L/3,1)],st,F,g)
        prev=curr
    return a+inset,b-inset,c+inset,d-inset
def pad(P,F,r,st='zinc',e=0,g=1):
    a,b,c,d=r
    if b-a<.0001 or d-c<.0001:return
    grid(lambda u,v:P(u,v,e),cuts(a,b,.392),cuts(c,d,.392),st,flat if st in ('cast','steel','ceiling') else lambda u,v:(u/3,span(d,c,v)),F,g)
def corners(n):
    return [2*pi*j/n-pi/4 for j in range(n)]
def socket(P,F,r,e,rad,st='zinc',n=16):
    a,b,c,d=r
    x=(a+b)/2;y=(c+d)/2
    A=[];B=[]
    for t in corners(n):
        u,v=cos(t),sin(t);w=max(abs(u),abs(v))
        if st=='steel':
            k=len(A)/(n/4);i=int(k);j=k-i
            V=[(1,-1),(1,1),(-1,1),(-1,-1),(1,-1)];u,v=lerp(V[i],V[i+1],j);w=1
        A.append(P(x+(b-a)*.5*u/w,y+(d-c)*.5*v/w,e))
        B.append(P(x+rad*u,y+rad*v,e))
    bridge(A,B,st,F)
    return B
def bridge(A,B,st,F,g=1,around=1,offset=0):
    n=len(A)
    for j in range(n):
        i=(j+1)%n
        u=j/n*around+offset;v=(j+1)/n*around+offset
        pp=[A[j],A[i],B[i],B[j]]
        uv=[(u,0),(v,0),(v,1),(u,1)]
        if st in ('steel','cast'):uv=[(p[0]*.25+.1*p[2],-p[1]/4+.06*p[2]) for p in pp]
        patch(pp,uv,st,F,g)
def stud(P,F,r,e,rad,small=False):
    a,b,c,d=r;x=(a+b)/2;y=(c+d)/2
    n=(24 if high else 12) if small else (32 if high else 16)
    if small:dial(P,x,y,e+.67*rad,.7*rad)
    A=socket(P,F,r,e,rad,'steel' if not small else 'rail',n)
    for R,H,st,g in ([(.89,.38,'gasket',1),(.77,.4,'zinc',1.23),(.7,.67,'oxide',1),(0,.67,'amber',1)] if small else [(1,.27,'gasket',.75),(.88,.39,'pewter',1.15),(.72,.39,'oxide',1),(.66,.73,'zinc',1.3),(.55,.81,'pewter',1.3),(.17,.81,'zinc',1.3),(0,.75,'cableblack',1)]):
        B=[]
        for t in corners(n):
            q=R*rad
            if not small and R<=.72:q*=cos(pi/6)/cos(t%(pi/3)-pi/6)
            B.append(P(x+q*cos(t),y+q*sin(t),e+H*rad))
        bridge(A,B,st,F,g)
        A=B
def bundle(P,r,F,vertical,base=0,count=None,color='zinc',radius=None,back='cableblack'):
    # Each pipe turns through two quarter-circle bends into a pair of
    # punched sockets. The exposed backing between them remains visible.
    if not vertical:
        a,b,c,d=r
        return bundle(lambda u,v,e=0:P(v,u,e),(c,d,a,b),not F,True,base,count,color,radius,back)
    a,b,c,d=r;W=b-a;L=d-c
    count=count or max(2,min(4,round(W/.119)))
    R=radius or min(.054,W/count*.305,L*.067)
    if L<.39 or R<.0155:return pad(P,F,r,back,base)
    N=24 if high else 8
    turns=10 if high else 4
    for idx,(l,h) in enumerate(pairs(cuts(a,b,W/count+.00001))):
        x=(l+h)*.5
        T=R*1.45
        lo=c+T;hi=d-T
        pad(P,F,(l,h,c+2*T,d-2*T),back,base,.84)
        A=socket(P,F,(l,h,c,c+2*T),base,R*1.28,'oxide',N)
        end=socket(P,F,(l,h,d-2*T,d),base,R*1.28,'oxide',N)
        pipe=([color,'oxide','cableblack','zinc'][idx%4] if color=='zinc' else color)
        distance=0
        def section(y,e,t,rad,st,g=1):
            nonlocal A,distance
            B=[P(x+rad*cos(q),y+rad*sin(q)*cos(t),base+e-rad*sin(q)*sin(t)) for q in corners(N)]
            travel=dist(A[0],B[0])/4
            for j in range(N):
                k=(j+1)%N
                u=distance+idx*.187;v=u+travel;w=.1+.8*j/N;z=w+.8/N
                patch([A[j],A[k],B[k],B[j]],[(u,w),(u,z),(v,z),(v,w)],st,F,g)
            distance+=travel
            A=B
        dep=max(.112,R*1.42+.069);bnd=R*1.42
        section(lo,.038,0,R*1.28,'pewter')
        section(lo,dep-bnd,0,R,pipe)
        for j in range(1,turns+1):
            a0=pi/2*j/turns
            section(lo+(1-cos(a0))*bnd,dep-bnd+bnd*sin(a0),a0,R,pipe)
        stations=cuts(lo+bnd,hi-bnd,1.53)
        for j,(f,k) in enumerate(pairs(stations)):
            for y in cuts(f,k-.061 if k<stations[-1] else k,.39)[1:]:
                section(y,dep,pi/2,R,pipe)
            if k<stations[-1]:
                for u,q,st in [(-.048,1.28,'gasket'),(-.014,1.28,'pewter'),(0,1,'gasket')]:
                    section(k+u,dep,pi/2,R*q,st,1.25)
        for j in range(1,turns+1):
            a0=pi/2*(1+j/turns)
            section(hi-(1+cos(a0))*bnd,dep-bnd+bnd*sin(a0),a0,R,pipe)
        section(hi,.038,pi,R*1.28,'oxide')
        bridge(A,[end[(N//4-j)%N] for j in range(N)],'pewter',F)
def louver(P,F,r,e,blind=False):
    # Folded slat profile with dark baffle and sealed end channels
    a,b,c,d=r
    n=max(2,round((d-c)/(.114 if blind else .076)))
    for i,(l,h) in enumerate(pairs(cuts(c,d,(d-c)/n+.0001))):
        pts=[(l,e),(l+.23*(h-l),e+.043),(l+.64*(h-l),e+.043),(h,e)]
        for j,((v,t),(w,u)) in enumerate(pairs(pts)):
            st=(['gasket','oxide','amber'] if blind else ['cableblack','zinc','skirt'])[j]
            grid(lambda x,y:P(x,y,t+(u-t)*span(v,w,y)),cuts(a,b,.395),[v,w],st,lambda x,y:(x/3,span(w,v,y)),F,([.62,1.45,.66] if blind else [.68,.98,.51])[j])
        for x in (a,b):
            patch([P(x,v,t) for v,t in pts],[(t/.45,span(l,h,v)) for v,t in pts],'gasket',F^(x==b))
def coffer(P,r,F,window_id,idx,total):
    a,b,c,d=r
    # Glass is fitted on the glazing bead and the surrounding wall folds
    # back to a shallow, closed observation bay.
    blind=s.room=='offices' and (P(a,c)[2] in (-22,-17) or P(a,c)[0] in (-30,-20))
    grade=.042 if window_id==226 else -.014
    edge=frame(P,F,r,[(.014,.04,'skirt',.9),(.034,.058,'zinc',1.1),(.074,.058,'rail',1.19),(.095,.024,'pewter',.92),(.108,grade,'gasket',.8)])
    l,h,t,z=edge
    grid(lambda x,y:P(x,y,grade),cuts(l,h,.37),cuts(t,z,.37),'glass',lambda x,y:((x+.41)/4,(d-y)/4+.093),F,1.1)
    outside=P(a,c)[2]==-10 and P(b,c)[2]==-10
    if outside:
        q=frame(P,F,edge,[(.028,.012,'skirt',.7)],grade)
        pad(P,F,q,'vent',.012,.55)
        return
    depth=.282 if window_id in [106,53,54,99] else .438
    if idx==0 or idx==total-1:depth=min(.275,depth)
    back=frame(P,F,edge,[(.04,-.106,'rail',.92),(.101,-depth,'skirt',.8)],-.014)
    l,h,t,z=back
    if blind:
        louver(P,F,back,-depth,True)
    else:
        context_bay(P,back,depth,window_id,idx,F)
        which=(idx+window_id+(1 if F else 2))%4 if s.room!='offices' else 2+(idx+window_id)%2
        if s.room=='lab' and which==2:which=3 if not F else 0
        if which in (0,3) and idx%3==1:which=2
        uv=lambda x,y:((which%2+.024+.952*span(l,h,x))/2,(which//2+.024+.952*span(z,t,y))/2)
        grid(lambda x,y:P(x,y,-depth),cuts(l,h,.39),cuts(t,z,.39),'recess',uv,F)
def windowrow(P,r,F,i):
    a,b,c,d=r
    n=max(1,round((b-a)/1.69))
    for idx,(l,h) in enumerate(pairs(cuts(a,b,(b-a)/n+.001))):coffer(P,(l,h,c,d),F,i,idx,n)
def hatch(P,r,F,st,vertical=False,level=.028,g=1):
    a,b,c,d=r
    off=min(.042,(b-a)*.16,(d-c)*.16)
    if st=='light':
        q=frame(P,F,r,[(.022,.041,'skirt',1),(.048,.063,'zinc',1.3),(.062,.038,'gasket',.83)])
        bundle(P,q,F,False,.038,2,'light',.032,'pewter')
    elif st=='vent':
        q=frame(P,F,r,[(.021,.026,'zinc',1),(.04,.026,'bolt',1.14),(.05,-.023,'gasket',.6)])
        louver(P,F,q,-.023)
    elif st=='cable':
        q=frame(P,F,r,[(.021,.027,'jamb',1),(.034,.004,'skirt',.7)])
        bundle(P,q,F,vertical,.004)
    elif st=='gauge':
        q=frame(P,F,r,[(.024,.055,'skirt',.92),(.063,.082,'rail',1.2)])
        l,h,y,Y=q
        X=l+min(.38,(h-l)*.285)
        stud(P,F,(l,X,y,Y),.082,min(X-l,Y-y)*.4,True)
        pad(P,F,(X,h,y,Y),'gauge',.082,1.06)
    else:
        q=frame(P,F,r,[(off*.47,level*.88,'skirt',.84),(off,level,'pewter',1.06)])
        a,b,c,d=q
        uv=(lambda x,h:(h/3.6,span(a,b,x))) if vertical else lambda x,h:(x/2.8,span(d,c,h))
        grid(lambda x,h:P(x,h,level),cuts(a,b,.385),cuts(c,d,.385),st,uv,F,g)
def throat(P,F):
    # Machine the ring, interrupted flange, boss and spokes in one skin
    segs=8 if high else 4
    n=32*segs
    step=2*pi/n
    def point(j,r,e):
        x,y=cos(j*step),sin(j*step)
        if r is None:return P(-5.5+x*3.2/max(abs(x),abs(y)),3.175+y*3.175/max(abs(x),abs(y)),e)
        return P(-5.5+x*r,3.175+y*r,e)
    A=[point(j,None,0) for j in range(n)]
    # Radius, stand-off, finish and patina. Interleaved wear rings flank
    # the locking channel. Everything stays behind the clearance stop.
    for r,e,st,g in [(3.10,0,'steel',1),(3.044,.019,'skirt',1.2),(3.021,.061,'gasket',.81),(2.968,.093,'zinc',1.26),(2.91,.093,'steel',.84),(2.864,.146,'skirt',.87),(2.826,.159,'pewter',1.13),(2.53,.159,'stud',1),(2.502,.124,'zinc',1.18),(2.47,.055,'gasket',1),(2.401,.055,'oxide',1.27),(2.37,.109,'brass',1.37),(2.321,.11,'ochre',1.25),(2.289,.058,'oxide',1),(2.227,.013,'gasket',1),(2.14,.012,'zinc',1),(2.097,.012,'skirt',1),(2.06,.058,'steel',.96),(2.012,.096,'steel',1.1),(1.714,.096,'steel',1),(1.67,.085,'steel',.95),(1.31,.085,'steel',.96),(.987,.085,'steel',1),(.736,.085,'steel',1),(.683,.087,'steel',1),(.64,.151,'skirt',.96),(.595,.178,'zinc',1.35),(.51,.178,'bolt',1.14),(.476,.149,'gasket',1),(.42,.145,'brass',1.1),(.38,.19,'oxide',1.3),(.34,.221,'pewter',1.26),(.287,.221,'steel',1.3),(.258,.239,'oxide',1.24),(.185,.247,'brass',1.21),(0,.247,'zinc',1.22)]:
        def rib(j):
            return min(j%(4*segs),4*segs-j%(4*segs))<=segs/4
        B=[point(j,r,e if rib(j) or r>2.06 or r<.683 else .012) for j in range(n)]
        if st=='stud':
            for k in range(32):
                start=k*segs
                def mapper(u,v,t):
                    return point(start+u/.424*segs,2.826-v,t)
                stud(mapper,F,(0,.424,0,.296),e,.102)
        elif .683<=r<=2.06:
            for j in range(n):
                t=(j+1)%n
                pp=[A[j],A[t],B[t],B[j]]
                if rib(j) and rib(t):
                    use='ochre' if r in [2.06,2.012,1.714] else 'zinc' if r!=1.67 else 'gasket'
                    patch(pp,[(0,0),(0,1),(.13,1),(.13,0)],use,F,1.32)
                elif rib(j) or rib(t):
                    patch(pp,[(0,0),(0,1),(.13,1),(.13,0)],'skirt',F,.87)
                else:
                    patch(pp,[(x/4+.375,-y/4+.30) for x,y,z in pp],'steel',F,.98)
        else:bridge(A,B,st,F,g,6 if r>1 else 1)
        A=B
def tray(P,r,F,variant):
    # Slotted upstand and return on both sides of a punched steel raceway.
    a,b,c,d=r
    q=frame(P,F,r,[(.048,.054,'gasket',.7),(.063,.23,'bolt',1.12),(.115,.246,'zinc',1),(.148,.19,'skirt',1)])
    bundle(P,q,F,True,.19,3,'zinc',.04,'vent')
def i_beam(P,r,F,kind):
    a,b,c,d=r
    if kind in (68,69):
        pad(P,F,(b-.14,b,c,d),'bolt')
        b-=.14
    for j,(u,v) in enumerate(pairs(cuts(a,b,2.56 if kind in (68,69) else 2.18))):
        q=frame(P,F,(u,v,c,d),[(.032,.027,'zinc',.98),(.069,.027,'bolt',1.15),(.089,-.024,'gasket',.77)])
        pad(P,F,q,'rib' if kind==64 else 'duct',-.024,.8)
def parapet(P,r,F):
    a,b,c,d=r
    pad(P,F,(a,b,c,c+.115),'skirt')
    for u,v in pairs(cuts(a,b,1.43)):
        q=frame(P,F,(u,v,c+.115,d-.127),[(.023,.024,'skirt',.81),(.067,.024,'bolt',1.14),(.097,-.023,'gasket',.79)])
        l,h,y,Y=q
        pad(P,F,(l,h,y,y+.138),'steel',-.023)
        pad(P,F,(l,h,Y-.138,Y),'steel',-.023)
        q=frame(P,F,(l,h,y+.138,Y-.138),[(.061,.016,'rib',1.24)],-.023)
        pad(P,F,q,'zinc',.016,.86)
    pad(P,F,(a,b,d-.127,d-.094),'gasket')
    pad(P,F,(a,b,d-.094,d),'ochre')
def pier(P,r,F,west):
    a,b,c,d=r
    # Cable drop, porcelain terminal and amber pilot on the wall plate
    # behind the loose tungsten cage.
    x=(a+b)*.5
    pad(P,F,(a,b,c,.15),'skirt')
    pad(P,F,(a,b,.15,.68),'danger')
    q=frame(P,F,(a,b,.68,5.99),[(.034,.019,'cast',1),(.061,0,'cast',.91)])
    a1,b1,c1,d1=q
    pad(P,F,(a1,b1,c1,2.82),'cast')
    pad(P,F,(a1,x-.193,2.82,3.5),'cast')
    pad(P,F,(x+.193,b1,2.82,3.5),'cast')
    q=frame(P,F,(x-.193,x+.193,2.82,3.5),[(.026,.064,'skirt',.95),(.042,.077,'zinc',1.35)])
    l,h,t,z=q
    pad(P,F,(l,h,t,3.25),'bolt',.077)
    stud(P,F,(l,h,3.25,z),.077,.079,True)
    pad(P,F,(a1,x-.09,3.5,d1),'cast')
    pad(P,F,(x+.09,b1,3.5,d1),'cast')
    bundle(P,(x-.09,x+.09,3.5,d1),F,True,0,2,'zinc',.029,'skirt')
    pad(P,F,(a,b,5.99,6.29),'bolt')
    pad(P,F,(a,b,6.29,d),'steel')

# Alternate return surfaces keep two facing rows of panes from showing
# a repeated interior. The bay centre and elevation identify each cut.
bay_bounds={}
dial_lookup={}
def context_bay(P,r,depth,i,idx,F):
    l,h,t,z=r
    # Distribution by room and by side of the partition
    options={103:([5,4,2,3,7],[6,2,7,1,5]),104:([5,2,4,0],[4,3,6,1]),105:([7,0],[5,3]),
             106:([6,1,4],[7,3,0]),99:([0,7,5],[4,1,0]),76:([7],[4]),
             58:([2,7,3,5],[3,7,0,2]),59:([3],[2])}
    row=options.get(i,([0],[1]))[int(F)]
    if i==103 and abs(P(l,t)[2]+18.5)<.001 and abs(P(h,t)[2]+18.5)<.001:row=[4,1]
    if i==104 and abs(P(l,t)[2]+15.7)<.001 and abs(P(h,t)[2]+15.7)<.001:row=[7,2]
    which=row[idx%len(row)]
    bay_bounds[(xyz(P(l,t,-depth)),xyz(P(h,z,-depth)))]=which
def dial(P,x,y,e,rad):
    # UV islands for the glass and needle, stitched on the boss face
    pos=P(x,y,e)
    num=int(abs(pos[0]*4+pos[1]*8+pos[2]*3))%4
    for angle in list(corners(12))+list(corners(24))+[None]:
        u,v=(0,0) if angle is None else (cos(angle),sin(angle))
        dial_lookup[xyz(P(x+rad*u,y+rad*v,e))]=((num*256+128+87*u)/2048,.5-.47*v)
def finish_face(p,st):
    if st=='recess':
        centre=[sum(q[k] for q,_ in p)/3 for k in range(3)]
        which=next(w for (a,b),w in bay_bounds.items() if all(min(l,h)-.00001<=x<=max(l,h)+.00001 for x,l,h in zip(centre,a,b)))
        return [(q,(u%.5+(which%2)*.5,v%.5+(which%4//2)*.5)) for q,(u,v) in p],('recess' if which<4 else 'annex')
    if st=='amber':
        if p[0][0] in dial_lookup:return [(q,dial_lookup[q]) for q,_ in p],st
        return [(q,(.594+.067*(u%3),v)) for q,(u,v) in p],st
    return p,st
