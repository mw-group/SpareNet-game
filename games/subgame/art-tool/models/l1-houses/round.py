def coords_hut(x,z,d):
    return (2.2766+.258819*x,-.6261+.965926*x,z)
def hut():
    start('hut',-1)
    def pos(i,r,z):
        return (sin(pi*i/18)*r,-cos(pi*i/18)*r,z)
    def w(i,j):
        u=pi*i/18
        uneven=.024*sin(u*3.0+.27)+.027*cos(u*7.0)
        r=[2.378,2.389,2.372,2.30,2.314,2.338][j]+uneven
        h=[-1,-.12,.35,.48,1.21,1.875+.237*exp((cos(u)-1)*11)+.041*sin(u*4)][j]
        if i in (2,34) and j<=3:return ((1 if i==2 else -1)*.889*.91,-2.2,h)
        return pos(i,r,h)
    def doorpt(x,z,d):return (x,-2.2-d,z)
    door=frontdoor(3,doorpt,0,lambda x:doorpt(x,-.12,0))
    for i in range(2,34):
        def col(t):
            seq=[w(t,k) for k in range(4)]
            if t in (2,34):seq[2]=doorpt(seq[0][0],.12,0)
            return [tex(p,'stone',.02+.12*((i-2)%8+t-i),(.48-p[2])*.675) for p in seq]
        bridge(col(i),col(i+1))
    # the curved cheek panels close around a planar arch
    def wallpoint(i,j,x):return tex(w(i%36,j),'wall',x,(w(i%36,5)[2]-w(i%36,j)[2])*.598)
    ring=[wallpoint(-3,3,.02)]+[tex(p,'wall',.5+p[0]*.4,(2.125-p[2])*.59) for p in door[2:-2]]+[wallpoint(3,3,.98),wallpoint(3,4,.98)]
    ring.extend(wallpoint(i,5,.5+i*.16) for i in range(3,-4,-1));ring.append(wallpoint(-3,4,.02))
    fill(ring)
    def winpt(x,z,d):
        return ((2.269+d)*.965926+.258819*x,-(2.269+d)*.258819+.965926*x,z)
    hole=window3(winpt,0,1.1,small=True)
    def chart(p,t=None):return (p[0]*.258819+p[1]*.965926,p[2])
    def pl(p):
        x,z=chart(p)
        return tex(p,'wall',.5+x/3.3,(1.936-z)/1.48)
    fill([pl(p) for p in [*[w(i,3) for i in range(5,11)],w(10,4),*[w(i,5) for i in range(10,4,-1)],w(5,4)]],[[pl(p) for p in hole]],project=chart)
    for i in [3,4,*range(10,33)]:
        ix=i-10 if i>=10 else i-3
        ivy=i in range(14,20) or 27<=i<=32
        def edge(ii):
            t=(ix%7+ii-i)/7
            n='wall'
            if ivy:
                t=abs(ii-(17 if i<20 else 30))*.32
                n='ivy'
            return [tex(w(ii,j),n,t,[1,.53,0][j-3]) for j in [3,4,5]]
        bridge(edge(i),edge(i+1))
    # Wide rolled brim. Reeds splay at the bottom and gather into a tied tuft.
    prev=[w(i,5) for i in range(36)]
    def crown(i,k):
        a=i*pi/18
        bob=.56*sin(3*a)+.26*cos(7*a)+.15*sin(13*a)
        dr=[.027,.055,.063,.068,.072,.081,.072,.063,.04,.029,.016,.01,.023,.052,.057][k]*bob
        rad=[2.594,2.763,2.878,2.922,2.861,2.685,2.358,1.848,1.257,.736,.402,.307,.31,.404,.278][k]
        z=[1.785,1.712,1.768,1.923,2.17,2.459,2.737,3.077,3.343,3.552,3.774,3.85,3.97,4.132,4.205][k]
        z+=(.338*exp((cos(a)-1)*10)+.066*sin(a*5)+.027*cos(a*8))*min(1,rad/2.56)**2
        z+=.037*sin(11*a+.6)*min(1,rad/.9)
        if k in [1,2,3]:z+=.048*cos(a*12)
        x,y,_=pos(i,rad+dr,z)
        return (x-.18*(1-min(1,rad/2))+.31*max(0,z-3.94),y+.087*(1-rad/3),z)
    for j in [0,1,2,3,5,6,7,8,9,10,11,12,13,14]:
        skip=1 if j<10 else 3
        new=[crown(i,j) for i in range(0,36,skip)]
        if j==0:band(prev,new,'dark',loop=True)
        elif j==10:
            for i in range(12):
                a=prev[3*i:3*i+3]+[prev[(3*i+3)%36]]
                face([tex(p,'thatch',.04+.28*l,.185) for l,p in enumerate(a)]+[tex(new[(i+1)%12],'thatch',.73,.061),tex(new[i],'thatch',.21,.061)])
        elif j in (11,12):band(prev,new,'weave',.012,.32,True,1)
        else:
            for i in range(len(new)):
                # alternate 5-lock bundles
                t=[1,.96,.91,.856,.79,.697,.583,.433,.257,.185,.061,1,1,.672,.539]
                a=(i%4)/4 if skip==1 else (i%3)/3
                quad([prev[i],prev[(i+1)%len(new)],new[(i+1)%len(new)],new[i]],'thatch',a,t[3 if j==5 else j-1],.25 if skip==1 else 1/3,t[j]-t[3 if j==5 else j-1])
        prev=new
    capxy(prev,'thatch')
    finish()
hut()
