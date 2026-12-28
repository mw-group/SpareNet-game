from model import *
def leafbud(m,root,vec,width,tilt):
    # The ridge flows along a folded blade, with a broader arch above than below.
    d=V(vec)
    across=d.cross(V((0,-.76,.96))).normalized()
    up=across.cross(d).normalized()
    base=center([m.verts[i] for i in root])
    if (m.verts[root[0]]-base).dot(across)>0:root=root[2:]+root[:2]
    if (m.verts[root[1]]-base).dot(up)<0:root=root[::-1];root=root[-1:]+root[:-1]
    def blade(t,b,h):
        c=base+d*t+up*(tilt*sin(t*pi))
        return [m.p(c+across*(x*width*b)+up*(z*width*h)) for x,z in [(-1,-.12),(0,.52),(1,-.12),(0,-.44)]]
    old=root;t0=0
    for t,b,h in [(.3,.78,.82),(.62,1,1),(.86,.58,.58)]:
        row=blade(t,b,h)
        for i in range(4):
            j=(i+1)%4
            X=[0,.5,1,.5]
            m.poly([old[i],old[j],row[j],row[i]],[uv('leaf',X[i],t0),uv('leaf',X[j],t0),uv('leaf',X[j],t),uv('leaf',X[i],t)])
        old=row;t0=t
    end=m.p(base+d)
    for i in range(4):
        j=(i+1)%4
        m.poly([old[i],old[j],end],[uv('leaf',X[i],t0),uv('leaf',X[j],t0),uv('leaf',.5,1)])
def sprout(m,base,c):
    x,y,z=c
    # taper and roll the branch first toward the viewer, then out along the trunk
    prev=base
    for i,(dx,dy,h,r,a) in enumerate([(.014,-.009,.04,.085,.18),(.038,-.036,.088,.074,.45),(.07,-.052,.157,.063,.22),(.076,-.053,.224,.052,.45),(.122,-.041,.275,.044,.72),(.17,-.039,.304,.038,.42)]):
        row=m.ring(8,lambda j,b:(x+dx+r*cos(b)*cos(a),y+dy+r*sin(b),z+h*.885-r*cos(b)*sin(a)))
        between(m,prev,row,'twig',i/6,(i+1)/6)
        prev=row
    # three leaf blades grow from one rosette
    A,B,C,D,E,F,G,H=prev
    L=m.p(center([m.verts[l] for l in prev])+V((.007,-.009,.036)))
    # split the top into three four-sided mouths with two short shared seams
    leafbud(m,[A,B,C,L],(.153,.095,.055),.065,.034)
    leafbud(m,[C,D,E,L],(-.055,.035,.116),.062,.014)
    leafbud(m,[E,F,G,L],(-.109,-.148,.024),.069,.041)
    leafbud(m,[G,H,A,L],(.141,-.128,-.038),.068,.032)
def mushroom(m,base,c,seed):
    x,y,z=c
    prev=base
    v=0
    lean=.034*cos(seed*3)
    for dz,r,t in [(.021,.046,.12),(.062,.039,.28),(.076,.086,.39),(.084,.118,.45),(.101,.126,.503),(.139,.106,.69),(.167,.064,.847)]:
        def fn(i,a):
            b=r*(1+.052*sin(3*a+seed))
            return (x+lean*dz/.18+b*cos(a),y+b*sin(a),z+dz-.16*b*cos(a)*cos(seed*3)+.003*sin(4*a+seed))
        row=m.ring(len(base),fn)
        between(m,prev,row,'cap',v,t)
        prev=row;v=t
    tip(m,prev,m.p((x+lean,y,z+.183)),'cap',v,1)
def half(m,old,dst,tile,ra,rb,phi):
    for i in range(0,len(old),2):
        a,b,c=old[i],old[i+1],cycle(old,i+2)
        d,e=dst[i//2],cycle(dst,i//2+1)
        p,q,r=[rad(tile,j,len(old),ra,phi) for j in range(i,i+3)]
        s,t=[rad(tile,j,len(dst),rb,phi) for j in (i//2,i//2+1)]
        m.poly([a,b,d],[p,q,s]);m.poly([b,e,d],[q,t,s]);m.poly([b,c,e],[q,r,t])
def saddle(m,old,c,mode,seed,wide):
    x,y,z=c
    n=len(old)
    # ring starts from bottom left of a 4x4 patch
    phi=-3*pi/4
    coords=[m.verts[i].copy() for i in old]
    for i,k in enumerate(old):
        v=coords[i]
        a=phi+tau*i/n
        amp=1+.153*sin(5*a+seed)+.116*cos(3*a+seed)
        dx,dy=cos(a)*amp,sin(a)*amp
        v.x=lerp(v.x,x+(.237 if mode else .202)*dx,.84)
        # Let the low points hang over both sides of the bark
        t=.224+(.73 if mode else .65)*dy
        v.y=lerp(v.y,.353*sin(t),.82)
        v.z=lerp(v.z,.4+.34*cos(t),.92)
        m.verts[k]=v
    v0=1
    for j,(s,h,radial) in enumerate([(1,.018,.955),(.922,.057,.793),(.69,.076,.593)]):
        row=[]
        for i,v in enumerate(coords):
            a=phi+tau*i/n
            pt=V(c).lerp(v,s)
            pt.z=lerp(z-.06+h,v.z+h,s**2.3)+(.003 if j==0 else .012)*sin(5*a+seed)
            pt.y+=[.009,.027,.018][j]*sin(a)
            row.append(m.p(pt))
        disk(m,old,row,'moss',v0,radial,phi)
        v0=radial;old=row
    if mode==0:
        disk(m,row,m.p((x,y,z+.022)),'moss',v0,0,phi)
        return
    # align first vertex with +X
    r=.121 if mode==2 else .064
    new=m.ring(n//2,lambda i,a:(x+r*cos(a+phi),y+r*sin(a+phi),z+.012*sin(3*a)))
    half(m,old,new,'moss',v0,r/.26,phi)
    new=new[3:]+new[:3]
    if mode==2:sprout(m,new,c)
    else:mushroom(m,new,c,seed)
def make_log(wide):
    m=Sculpt('hard')
    halfwidth=3.384 if wide else 1.034
    N=48 if wide else 16
    n=16
    # arch the cylinder, twist the cross sections, flare and chip the cut faces
    patches=[(4,1),(12,2)] if not wide else [(4,1),(9,0),(14,1),(20,0),(25,1),(34,2),(39,0),(44,1)]
    cells=set()
    for pos,mode in patches:
        cells|={(i,j) for i in range(pos-2,pos+2) for j in range(7,11)}
    rows=[]
    for i in range(N+1):
        def shape(j,a):
            t=i/N; x=(2*t-1)*(halfwidth-.048)
            w=2*pi*i/16
            A=a+.072*sin(w*2+.3)+.046*sin(3*w-a)+.027*cos(2*a+w)
            r=.34+.012*sin(w*2+a)+.014*sin(5*a+w+.6)+.013*cos(8*a+w*.667)+.009*sin(3*w-2*a)
            r+=.013*cos(t*4*pi)
            y=-r*sin(A)+.013*sin(w-1.4)
            z=.399-r*cos(A)+.011*cos(w+.3)
            x+=.024*cos(a*3+w)+.014*sin(5*a+2*w)
            return (x,y,z)
        row=[]
        for j in range(n):
            unused=all((k,l) in cells for k in (i-1,i) for l in (j-1,j))
            row.append(None if unused else m.p(shape(j,j*tau/n)))
        rows.append(row)
        if i:
            for j in range(n):
                if (i-1,j) in cells:continue
                k=(j+1)%n
                a,b=rows[i-1],rows[i]
                u=((i-1)%16)/16;d=j/n
                m.poly([a[j],a[k],b[k],b[j]],[uv('bark',u,d),uv('bark',u,d+1/n),uv('bark',u+1/16,d+1/n),uv('bark',u+1/16,d)])
    for side,old in [(-1,rows[0]),(1,rows[-1])]:
        mid=center([m.verts[i] for i in old])
        def end(j,a):
            d=m.verts[old[j]]-mid
            d.x=d.x*.39+side*(.043+.008*sin(a*4))
            d.y*=.946;d.z*=.946
            return mid+d
        row=m.ring(n,end)
        disk(m,old,row,'cut',.999,.922,-pi/2)
        c=mid+V((.049*side,0,0))
        row2=[m.p(c.lerp(m.verts[i],.81)+V((.009*side,0,0))) for i in row]
        disk(m,row,row2,'cut',.922,.768,-pi/2)
        disk(m,row2,m.p(c),'cut',.768,0,-pi/2)
    m.obj='soft'
    for j,(pos,mode) in enumerate(patches):
        rim=[rows[pos-2+i][7] for i in range(4)]+rows[pos+2][7:11]+[rows[pos+2-i][11] for i in range(4)]+rows[pos-2][11:7:-1]
        c=((pos/N*2-1)*(halfwidth-.048),.108,.784 if mode==2 else .766+.014*sin(j))
        saddle(m,rim,c,mode,j,wide)
    # reproject bark after shaping each socket
    for f,tex,g in zip(m.faces,m.uv,m.groups):
        if g!='hard' or tex[0][0]>.411:continue
        for k,i in enumerate(f):
            X,Y,Z=m.verts[i]
            u,v=tex[k]
            if not .34<v*1024/404<.73:continue
            b=math.atan2(-Y,.4-Z)/tau%1
            tex[k]=u,lerp(v,uv('bark',0,b)[1],.8)
    m.fit((-halfwidth,-.3666,.036),(halfwidth,.3705 if wide else .3565,1.1697 if wide else 1.1685))
    # A shared boundary is fitted once, before separating the gameplay objects.
    ids=sorted(set(i for f,k in zip(m.faces,m.groups) if k=='soft' for i in f))
    if wide:L,H=(-3.0837,-.1001,.5221),(3.0432,.3489,1.1697)
    else:L,H=(-.7279,-.1125,.5063),(.7701,.3565,1.1685)
    B=np.array([m.verts[i] for i in ids])
    C=(B-B.min(0))*(np.array(H)-L)/np.ptp(B,axis=0)+L
    C[:,2]=B[:,2]+(C[:,2]-B[:,2])*np.clip((.738-B[:,2])/.166,0,1)
    for i,p in zip(ids,C):m.verts[i]=V(p)
    return m
