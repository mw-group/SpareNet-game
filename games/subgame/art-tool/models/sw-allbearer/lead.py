from form import *
HILL=v(0,1.6,0)
def brick(m,center,dims,R,wt,label,t=.07,taper=.09):
    # rounded mould corners on the lower courses, crisp top course
    width,depth,height=dims
    rows=[];ex=width/2;ey=depth/2
    for i,(z,q) in enumerate([(0,.93),(.15,1),(.84,1-taper),(1,.94-taper)]):
        r=[]
        for j,(x,y) in enumerate([(-1+t,-1),(1-t,-1),(1,-1+t),(1,1-t),(1-t,1),(-1+t,1),(-1,1-t),(-1,-1+t)]):
            alt=(0 if label=="lump" else .013)*sin(j*15+center[1]*62)
            r.append(m.add(center+R@v(x*ex*(q+alt),y*ey*(q-alt),height*z),wt))
        rows.append(r)
    # contiguous strip, caps separately, the bevel shares the topmost paint
    m.region(label,122,26,'bar');m.strip(rows,t=[0,.21,.77,1])
    if label=='lump':
        for r,tag in [(rows[0],'base'),(rows[-1],'metal')]:
            m.region(tag+'lump',65,53,tag)
            for i in range(1,7):
                m.tri([r[0],r[i],r[i+1]],[(.5+.5*sin(j*pi/4),.5-.5*cos(j*pi/4)) for j in (0,i,i+1)])
    else:
        m.cap(rows[0],20,'base');m.cap(rows[-1],48,'metal')
def pipe(m,key,points,radii,wt,n,tag,l=78,wid=23):
    P=np.array(points);rings=[];normal=Y
    for i,(p,rad) in enumerate(zip(P,radii)):
        d=unit(P[min(len(P)-1,i+1)]-P[max(0,i-1)])
        u=unit(normal-d*(normal@d));b=np.cross(u,d)
        ring=[]
        for j in range(n):
            a,h=polar(j,n)
            ring.append(m.add(p+rad*(a*u+h*b),wt))
        rings.append(ring)
    m.region(key,wid,l,tag);m.strip(rings)
    m.cap(rings[0],10,'base');m.cap(rings[-1],10,'metal')
def hill():
    m=Mesh('hill')
    rows=[]
    for i,(z,wid,d,y) in enumerate([(0,.465,.495,.085),(.095,.593,.685,.045),(.248,.842,.892,0),(.405,.914,.953,0),(.541,.866,.94,0),(.609,.793,.855,0)]):
        r=[]
        for j in range(16):
            a,b=polar(j,16)
            x=wid*np.sign(a)*abs(a)**.727;dy=d*np.sign(b)*abs(b)**.671
            if 2<=i<=4:
                x+=.021*sin(1.9*j+i);dy+=.032*sin(1.38*j-i)
            # Slumped lips of the lead at the seat of each keepsake
            if j in [11,12] and i in [3,4,5]:x-=[.077,.172,.285][i-3]
            if i==5 and j in [15,0,1]:dy-=.069
            dz=.025*sin(j*1.69-i)*(0<i<5)
            if j==8 and i in [3,4]:dy=.974
            r.append(m.add(HILL+v(x,dy+y,z+dz),'hillC'))
        rows.append(r)
    lower=[]
    for k,r in enumerate(rows):
        if k==3 or k==4:
            g=[]
            for j,(a,b) in enumerate(zip(rows[k-1],r)):
                u,q=polar(j,16)
                pos=(m.V[a]+m.V[b])*.5
                if k==3:pos+=v(u,q,.4*sin(3*j))*(.047 if j%2 else .031)
                else:pos-=v(u,q,.4*sin(3*j))*(.044 if j%2 else .057)
                if j==8:pos[1]=min(pos[1],HILL[1]+.969)
                g.append(m.add(pos,'hillC'))
            lower.append(g)
        lower.append(r)
    m.region('heel',301,71,'footing');m.strip(lower,t=[0,.19,.365,.452,.545,.607,.791,1])
    m.cap(rows[0],64,'base');m.cap(rows[-1],70,'base')
    rnd=random.Random(184)
    # hand-laid courses
    for layer,(z,wid,d,x,y,layout) in enumerate([
        (.615,1.54,1.389,.005,.163,[2,3]),
        (.921,1.611,1.614,-.037,.03,[3,2]),
        (1.217,1.333,1.298,.061,.072,[2,2]),
        (1.507,1.018,.892,.162,.141,[2])]):
        for row,num in enumerate(layout):
            for j in range(num):
                a=wid/num;b=d/len(layout)
                ctr=HILL+v(x+a*(j-.5*(num-1)),y+b*(row-.5*(len(layout)-1)),z)
                brick(m,ctr,(a-.024,b-.022,.292-.006*layer),rz(rnd.uniform(-1.85,1.85)),'hillA' if layer>=3 else 'hillB','cast'+str(len(m.V)),[.337,.195,.123,.078][layer],.109)
    # sunken lead sash, tilted over the back of the heel
    C=HILL+v(.11,1.032,.425)
    R=rx(89)@rz(-4)
    r=[]
    for w0,d0,h in [(.397,.31,.052),(.42,.338,0),(.393,.317,-.041),(.349,.272,-.041),(.327,.254,-.017)]:
        r.append([m.add(C+R@v(a*w0,b*d0,h),'hillC') for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))])
    m.region('sash',136,21,'sash');m.strip(r)
    m.cap(r[0],21,'base')
    m.region('glass',81,66,'window');m.quad(r[-1],[(0,0),(1,0),(1,1),(0,1)])
    # fluted folds, handle and crooked ferrule along the near side
    B=HILL+v(.04,-.845,.735)
    R=ry(-4)@rz(1)
    rings=[]
    for i,(t,d) in enumerate([(-.775,.018),(-.675,.022),(-.574,.086),(-.129,.126),(.33,.157),(.413,.085),(.475,.047)]):
        r=[]
        for j in range(10):
            a,b=polar(j,10);q=d*(1.0 if j%2 or i<2 else .792)
            r.append(m.add(B+R@v(t+(.063*b if i==4 else 0),a*q,b*q),'hillC'))
        rings.append(r)
    m.region('brolly',87,135,'umbrella');m.strip(rings)
    m.cap(rings[0],10,'base');m.cap(rings[-1],13,'base')
    pipe(m,'crook',[B+R@v(a,0,h) for a,h in [(.479,0),(.71,0),(.8,.022),(.857,.089),(.856,.16),(.792,.213),(.721,.201),(.687,.142)]],[.026,.041,.042,.04,.044,.043,.04,.033],'hillC',6,'handle')
    # kettle and lid with an integral pouring lip
    K=HILL+v(-1.004,.124,.726)
    rows=[]
    for z,d in [(-.126,.126),(-.093,.189),(-.046,.213),(.077,.217),(.133,.176),(.144,.189),(.215,.081),(.219,.037),(.27,.048)]:
        rows.append([m.add(K+.84*d*v(*polar(j,10),0)+Z*z*.84,'hillC') for j in range(10)])
    m.region('pot',151,77,'kettle');m.strip(rows,5,10,skip=lambda i,j:i==2 and j in [9,0])
    m.cap(rows[0],22,'base');m.cap(rows[-1],14,'metal')
    r=[[rows[2][j] for j in (9,0,1)]+[rows[3][j] for j in (1,0,9)]]
    for d,h,rad in [(.269,.031,.069),(.345,.092,.051),(.384,.168,.042),(.414,.205,.053)]:
        r.append([m.add(K+.84*v(rad*sin((j-1)*pi/3),-d-.6*rad*cos((j-1)*pi/3),h-.8*rad*cos((j-1)*pi/3)),'hillC') for j in range(6)])
    m.region('lip',37,39,'handle');m.strip(r)
    m.cap(r[-1],13,'base')
    pipe(m,'bail',[K+.84*v(.247*cos(j*pi/8),0,.061+.361*sin(j*pi/8)) for j in range(9)],[.019]*9,'hillC',5,'handle')
    m.V=[HILL+(a-HILL)*v(.941,.966,1) for a in m.V]
    return m.finish()
def lump():
    m=Mesh('lump')
    # Eight-corner mould with a clipped top
    brick(m,O,(.8,.45,.386),I,'root','lump',.106,.115)
    return m.finish()
if __name__=='__main__':
    from inspectmesh import report
    m=hill();report(m);lump()
