# Sundial cross sections from centre front. Open branch loops for shoulders and tail root.
chart('body',396,161)
def trunk(z):
    t=smooth((z-334)/164)
    b=smooth((338-z)/110)
    return tw('hips',b,'chest',t,'spine',1-t-b)
tr=[]
for k,(z0,rx,ry,y0) in enumerate([(217,198,131,1),(264,213,168,-6),(309,219,188,-12),(359,212,191,-17),(408,195,179,-13),(450,181,164,-8),(492,168,148,-4),(533,154,137,-3),(564,135,119,-3)]):
    r=[]
    for j in range(20):
        a=2*pi*j/20
        if (k in (6,7) and min(abs(j-5),abs(j-15))<2) or k==3 and j==10:r.append(-1);continue
        z=z0
        if k==0:z+=16*abs(sin(a))-18*abs(cos(a))
        if k==4 and j in [9,10,11]:z-=18
        if k==2 and j in [9,10,11]:z-=24
        if k==8:z+=9*cos(a)
        x=rx*sin(a);y=y0-ry*cos(a)
        w=trunk(z)
        if k<=1:
            t=smooth(abs(x)/105)*(.71 if k==0 else .27)
            w=tw(w,1-t,'leg1'+('.L' if x>0 else '.R'),t)
        if k>=5:
            t=smooth((abs(x)-55)/102)
            w=tw(w,1-t,'shoulder'+('.L' if x>0 else '.R'),t)
        r.append(v([x,y,z],w))
    mark(r,k/8,.5);tr.append(r)
    if k:join(tr[k-1],r,([3,4,5,6,13,14,15,16] if k>=6 else [9,10] if k in [3,4] else []))
# Round bottom of the belly spans the inner leg roots
bridge=[v([0,y,z],'hips') for y,z in [(-67,178),(0,174),(67,178)]]
for s in [1,-1]:
    suffix='.L' if s==1 else '.R'
    chart('leg'+str(s),195,128)
    r=[tr[0][(s*j)%20] for j in range(11)]+bridge[::-1]
    last=mark(r,0,5/14)
    for k,(z,cx,cy,rx,ry) in enumerate([(194,105,-8,96,105),(153,112,-14,86,88),(114,115,-3,79,82),(100,121,-26,87,110),(91,127,-63,104,151),(68,129,-74,115,173),(34,129,-74,116,175),(12,129,-73,110,165),(1,129,-71,95,143)]):
        r=[]
        for j in range(14):
            a=(j-2)*pi/7
            if k>=3:a-=(.5*sin(a))*min((k-2)/2,1)
            x=cx+rx*sin(a);y=cy-ry*cos(a)
            d=0
            if k>=4:
                x+=(cy-y)*.079
                if j in (1,3):d=1
                if j in (0,4):x+=(-1 if j==0 else 1)*10
                y+=d*[0,0,0,0,8,19,23,17,11][k]
            zz=z
            if k>=4:zz-=d*(8 if k==4 else 3 if k<=6 else 0)
            if k==0:zz-=17*max(0,-sin(a))
            h=smooth((202-zz)/98);f=smooth((133-zz)/50);t=smooth((-y-75)/105)
            w=tw('leg1'+suffix,1-h,'leg2'+suffix,h*(1-f),'foot'+suffix,h*f*(1-t),'toe'+suffix,h*f*t)
            r.append(v([x*s,y,zz],w))
        mark(r,[.126,.25,.34,.415,.54,.645,.73,.79,.853][k],5/14);join(last,r);last=r
    cap(last,[s*128,-64,0],'foot'+suffix,1)
    # arms. Rotate section from shoulder ellipse towards wrist
    chart('arm'+str(s),164,151)
    loop=blockhole(tr[5:],3 if s==1 else 13,7 if s==1 else 17)
    if s==-1:loop=loop[4::-1]+loop[:4:-1]
    last=mark(loop,0)
    arm=[]
    for k,(x,y,z,ry,rz) in enumerate([(202,0,505,73,65),(235,-2,482,72,67),(271,-7,451,68,66),(301,-13,425,66,64),(333,-23,391,61,59),(357,-32,360,59,55),(378,-36,335,74,62),(401,-42,310,78,61)]):
        r=[]
        for j in range(14):
            if j==12 and k==6:r.append(-1);continue
            a=(j-2)*pi/7
            if k==7:
                a=[-1.02,-.53,0,.53,1.02,1.45,1.98,2.61,pi,pi+.53,pi+1.02,4.63,4.83,5.08][j]
            if k==6 and j in (11,13):a=4.712+(.59 if j==13 else -.59)
            pp=[s*(x-(.28 if k==0 else .52 if k==1 else .73)*rz*cos(a)+.1*ry*sin(a)),y+ry*sin(a),z-(.6 if k==0 else .68)*rz*cos(a)-.1*ry*sin(a)]
            w=[tw('shoulder'+suffix,.68,'arm1'+suffix,.32),tw('shoulder'+suffix,.19,'arm1'+suffix,.81),'arm1'+suffix,tw('arm1'+suffix,.46,'arm2'+suffix,.54),'arm2'+suffix,tw('arm2'+suffix,.42,'hand'+suffix,.58),'hand'+suffix,tw('hand'+suffix,.72,'fingers'+suffix,.28)][k]
            r.append(v(pp,w))
        mark(r,(k+1)/9);arm.append(r);join(last,r,[11,12] if k>=6 else []);last=r
    # thumb 
    chart('thumb'+str(s),68,51)
    last=mark(blockhole(arm[5:],11,13),0)
    for k,(x,y,z,rx) in enumerate([(360,-122,341,32),(350,-143,326,32),(349,-154,306,24)]):
        r=[]
        for j in range(8):
            a=(j-1)*pi/4
            r.append(v([s*(x+rx*(-sin(a))),y+rx*(-.08*sin(a)-.43*cos(a)),z+rx*(.90*cos(a))],tw('thumb'+suffix,.6 if k==0 else 1,'hand'+suffix,.4 if k==0 else 0)))
        mark(r,(k+1)/4);join(last,r);last=r
    cap(last,[351*s,-158,293],'thumb'+suffix,1)
    # three knuckles and rounded finger tips, fluted grooves
    chart('digits'+str(s),150,44)
    last=mark(arm[-1],0)
    for k,(x,z,ry,rz) in enumerate([(419,291,82,60),(439,270,80,53),(454,254,72,36)]):
        r=[]
        for j in range(14):
            a=[-1.09,-.51,0,.51,1.09,1.57,2.05,2.63,pi,pi+.51,pi+1.09,4.52,4.71,4.91][j]
            valley=j in (1,3,7,9);hh=(rz-(16 if valley else 0))*cos(a);d=(6 if valley else 0)+abs(sin(a))*6
            r.append(v([s*(x-.73*hh+.1*ry*sin(a)-d),-46+ry*sin(a),z-.68*hh-.1*ry*sin(a)+d],tw('hand'+suffix,.21 if k==0 else .03,'fingers'+suffix,.79 if k==0 else .97)))
        mark(r,(k+1)/3);join(last,r);last=r
    chart('ends'+str(s),58,39)
    for j,i in enumerate(last):
        angle=[-1.09,-.51,0,.51,1.09,1.57,2.05,2.63,pi,pi+.51,pi+1.09,4.52,4.71,4.91][j]
        tex(i,.5+.5*sin(angle),.5-.5*cos(angle))
    finish=[]
    for u in range(5):
        valley=u in (1,3);off=(19 if valley else 0)+abs(u-2)*3
        finish.append(tex(v([s*(474-off+(u-2)*3),-46+(u-2)*27,232+off-(u-2)*3],'fingers'+suffix),.5+(u-2)*.19,.5))
    for j in range(4):
        face(last[j],last[j+1],finish[j+1],finish[j])
        face(last[10-j],last[9-j],finish[j+1],finish[j])
    face(last[4],last[5],finish[4]);face(last[5],last[6],finish[4])
    for i in [10,11,12,13]:
        face(last[i],last[(i+1)%14],finish[0],wrap=True)
chart('tail',132,280)
last=mark(blockhole(tr[2:5],9,11),0)
sp=[(0,176,332,53),(-35,218,306,39),(-85,274,275,30),(-160,338,248,28),(-235,379,239,28),(-297,399,254,29),(-350,408,294,31),(-394,410,350,33),(-421,408,396,48),(-448,406,435,66),(-472,402,480,80),(-489,399,523,81),(-505,395,563,71),(-514,391,601,57),(-514,389,641,36),(-500,388,675,18),(-479,388,695,0)]
sp=np.array(sp)
u=np.array([1,0,0])
for k in range(1,len(sp)-1):
    pp=sp[k,:3];d=unit(sp[k+1,:3]-sp[k-1,:3])
    h=unit(np.cross(u,d));u=unit(np.cross(d,h))
    r=[]
    for j in range(8):
        a=2*pi*(j-1)/8;rr=sp[k,3]*(1+(.08*cos(a*4+.5*k) if k>7 else 0))
        t=smooth((k-2)/4);l=smooth((k-10)/5)
        w=tw('tail1',1-t,'tail2',t*(1-l),'tail3',t*l)
        r.append(v(pp+rr*(-sin(a)*u-cos(a)*h),w))
    mark(r,k/16);join(last,r);last=r
cap(last,sp[-1,:3],'tail3',1)
chart('scarf',470,110,1)
last=mark(tr[-1],0,.5);scarf=[last]
for k,(z,rx,ry) in enumerate([(559,151,173),(569,170,186),(584,187,196),(600,188,193),(611,174,178),(624,198,190),(644,206,198),(661,204,192)]):
    r=[]
    for j in range(20):
        a=j*pi/10; zz=z+5*sin(a*2+.37*k)+5*sin(a-.16*k)+11*sin(a)**2*(1-k/7)
        t=smooth((zz-511)/151)
        if k==0 and j==1:r.append(-1);continue
        w=tw('chest',1-t,'neck',t*.92,'head',t*.08)
        r.append(v([rx*sin(a),-ry*cos(a),zz],w))
    mark(r,(k+1)/9,.5);join(last,r,[0,1] if k<2 else []);last=r;scarf.append(r)
mark(neckloop,1,.5);join(last,neckloop)
# tab, eased out of the forward fold
chart('tab',117,90,1)
last=mark(blockhole(scarf[:3],0,2),0)
for k,(x,y,z,radius,d) in enumerate([(61,197,529,65,24),(66,216,486,65,24),(72,231,440,68,24),(73,237,405,68,23),(73,237,388,57,17)]):
    r=[]
    for j,(dx,dy) in enumerate([(-.82,-.72),(0,-1),(.82,-.72),(1,0),(.82,.72),(0,1),(-.82,.72),(-1,0)]):
        r.append(v([x+radius*dx,-y-d*dy+15*dx,z+6*dx],trunk(z)))
    mark(r,(k+1)/6);join(last,r);last=r
cap(last,[73,-237,382],trunk(382),1)
