"""World space controls. Two-link IK for the knees, elbows and ferrule targets.
Evaluate in frame units, bake parent-relative transforms at 30 fps."""
from surface import *
from math import acos
lengths={'stands':120,'walks':36,'writes':96}
def norm(p):return np.linalg.norm(p)
def turn(a,b):
    x=unit(a);y=unit(b);q=np.cross(x,y)
    k=np.array([[0,-q[2],q[1]],[q[2],0,-q[0]],[-q[1],q[0],0]])
    return I+k+k@k/max(.000001,1+x@y)
def aim(n,b):
    return turn(bones[n][2]-head(n),b)
def curve(t,keys):
    k=np.asarray(keys,dtype=float)
    d=k[-1,0]
    t=t%d
    i=k[:,0].searchsorted(t,side='right')-1
    diff=np.diff(k[:,1:],axis=0)/np.diff(k[:,0,None],axis=0)
    def tan(j):
        a=diff[j-1];b=diff[j%len(diff)]
        return np.where(a*b<=0,0,2*a*b/np.where(abs(a+b)<1e-7,1,a+b))
    h=k[i+1,0]-k[i,0]
    x=(t-k[i,0])/h
    return mix(k[i,1:],k[i+1,1:],smooth(x))+x*(1-x)*h*((1-x)*tan(i)-x*tan(i+1))
def ik(a,b,pole,l,r):
    d=np.clip(norm(b-a),abs(l-r)+.0001,l+r-.00001)
    axis=unit(b-a);x=(l*l-r*r+d*d)/(2*d)
    out=unit(pole-axis*(pole@axis))
    return a+axis*x+out*sqrt(max(0,l*l-x*x)),a+axis*d
def orient(y,p,r):return yaw(y)@pitch(p)@roll(r)
def length(n):return norm(bones[n][2]-head(n))
class Rig:
    def __init__(self):
        self.p={'root':O};self.r={'root':I}
        self.error={}
    def attach(self,n,r=None,pos=None):
        par=bones[n][0]
        self.p[n]=self.p[par]+self.r[par]@(head(n)-head(par)) if pos is None else pos
        self.r[n]=self.r[par] if r is None else r
    def body(self,h,hips,sp,ch,nk,st,a,b,hem=0):
        self.attach('hips',hips,h)
        for n,r in zip(('spine','chest','neck','stack'),(sp,ch,nk,st)):self.attach(n,r)
        for n,x in zip(('leafA','leafB'),(a,b)):
            self.attach(n,st@D@pitch(-x)@D.T)
        self.p['leafB']=self.p['leafA']+self.r['leafA']@(head('leafB')-head('leafA'))
        for n in ('hemF','hemB'):
            angle=hem[0 if n=='hemF' else 1] if isinstance(hem,tuple) else (-abs(hem)-1 if n=='hemF' else abs(hem)+1)
            self.attach(n,pitch(angle)@yaw(-2 if n=='hemF' else 3))
        self.attach('sheet')
    def solve(self,n,m,target,pole):
        self.attach(n)
        a=self.p[n]
        c,b=ik(a,target,pole,length(n),length(m))
        self.error[n]=norm(target-b)
        self.r[n]=aim(n,c-a)
        self.attach(m,aim(m,b-c))
    def leg(self,k,t,R=I,pole=None):
        s=sides[k]
        if pole is None:pole=v(.146*s,1,0)
        self.solve('leg'+k,'shin'+k,t,pole)
        self.attach('foot'+k,R)
    def arm(self,k,B,shaft,tip,pole,lift=0,reach=0):
        s=sides[k]
        self.attach('shoulder'+k,self.r['chest']@yaw(-reach*s)@roll(-lift*s))
        W=B-shaft@(head('tip'+k)-head('pen'+k))
        self.solve('arm'+k,'fore'+k,W,pole)
        self.attach('pen'+k,shaft);self.attach('tip'+k,tip)
    def palette(self):
        return np.array([np.column_stack((self.r[n],self.p[n]-self.r[n]@head(n))) for n in bones])
    def skin(self,m):
        return np.einsum('ijk,ik->ij',(m.W@self.palette().reshape(len(bones),12)).reshape(-1,3,4),np.c_[m.verts,np.ones(len(m.verts))])
def idle(t):
    r=Rig()
    def wave(delta):
        return curve(t-delta,[(0,0),(18,-.58),(42,1),(55,.76),(77,-.96),(86,-1),(107,.19),(120,0)])[0]
    h=H+mm(14*wave(0),-6,4*wave(1)-10)
    a,b,c=wave(2),wave(5),wave(8)
    stack=curve(t-10,[(0,-6,1,-4),(21,4,5,4),(43,12,-9,13),(55,10,-7,12),(77,-12,6,-9),(94,-10,4,-8),(111,-5,1,-4),(120,-6,1,-4)])
    A=curve(t,[(0,0),(13,0),(40,83),(53,107),(68,88),(98,1),(106,-1),(120,0)])[0]
    B=curve(t,[(0,0),(4,0),(29,118),(42,124),(67,117),(77,99),(105,1),(112,-1),(120,0)])[0]
    r.body(h,orient(1-2*a,0,1.4*a),orient(2*a,-2+.9*a,1.8*a),orient(3*b,1+2*b,2-2*b),orient(4*c-4,-3*c-3,-2*c),orient(*stack),A,B,2.8*b)
    for k,s in sides.items():
        r.leg(k,head('foot'+k),yaw(4*s))
        delta=wave(8 if s==1 else 10)
        B=head('tip'+k)+mm(16*s+10*delta,65*s+8*wave(11),0)
        r.arm(k,B,orient(-s*4,(-4 if s==1 else 6)+1.7*delta,.8*delta),yaw(s*6+2*wave(14)),v(s*.32,-1,.07),2+1.2*wave(6),s*6)
    return r
def walk(t):
    r=Rig()
    def cycle(delay):
        return curve(t-delay,[(0,0),(4.3,.93),(9,0),(13.4,-1),(18,0),(22.7,1),(27,0),(31.5,-.88),(36,0)])[0]
    def sag(delay):return curve(t-delay,[(0,0),(1.4,-.13),(5,1),(8,.22),(9,0)])[0]
    w,a,b,c=cycle(0),cycle(2),cycle(4),cycle(6)
    h=mm(27*w,0,805+19*sag(0))
    r.body(h,orient(6*a,3,-2*w),orient(-3*b,5,1.4*a),orient(-7*b,4-2*sag(2),3*a),orient(-4*c,2-1.6*sag(4),1.5*b),orient(-3*b,5-3*sag(6),-4+2*c),3+2*cycle(8),6+4*cycle(9),(-34-4*cycle(7),20-2*cycle(6)))
    for k,s in sides.items():
        # four small steps in 36 frames. 0.05 m per frame during support.
        u=(t-(0 if s==1 else 9))%18
        y=.25-.05*u;z=.076;rx=0
        if u>10:
            p=(u-10)/8
            y+=.9*smooth(p)
            z+=.058*sin(pi*p)**2
            rx=10*sin(2*pi*p)*sin(pi*p)
        r.leg(k,v((.111+.01*abs(rx)/16)*s,y,z),yaw(3*s)@pitch(rx))
        # ground controls kept behind the falling shoulder
        d=cycle(5)
        B=head('tip'+k)+mm(29*s+15*a,-156+83*s*d,0)
        r.arm(k,B,orient(4*b,-2*s*d-2,-2*s),yaw(s*9+7*cycle(8)),v(.62*s,-1,0),1+1.4*a,4-6*b*s)
    return r
def writing(t):
    r=Rig()
    def hand(delay):
        return curve(t-delay,[(0,.92,.0),(4,.93,.0),(21,-.96,.0),(23,-1,.0),(28,.04,.053),(32,.92,.0)])
    dx=hand(0)[0]
    u=hand(2)[0];w=hand(5)[0]
    # one held knee, opposite leg folded back along the ground
    r.body(mm(1,-53,163),pitch(-28),orient(-2,-11,1),orient(3*u,-8,-7),orient(-13+3*w,-16,1),orient(-12+6*hand(7)[0],-2,-4),2+2*hand(10)[0],7+3*hand(11)[0],(-101,89))
    r.leg('R',mm(125,388,78),yaw(-52),v(1,.28,.08))
    r.leg('L',mm(-150,592,76),yaw(8),v(-.68,.4,.37))
    sheetrot=yaw(-6)@pitch(13)@roll(-5)
    center=mm(-65,487,302)
    r.attach('sheet',sheetrot,center)
    # repeated same line on the knee, slight lifted return
    line=curve(t,[(0,1),(22,1),(32,0),(54,0),(64,-1),(86,-1),(96,1)])[0]
    x,z=hand(0)
    end=center+sheetrot@v(.098*x,.134*line+.014*sin(x*4),.013+z)
    target=unit(v(-.87+.16*x,.30+.17*line,-.39+.107*line))
    tip=triad(target,-Z+.41*Y)@triad(mm(-98,-178,-417),v(-.9,-.28,-.06)).T
    B=end-tip@mm(-98,-178,-417)
    axis=unit(v(-.68+.22*x,.75+.05*line,.1-.09*u))
    shaft=triad(axis,tip@X)@triad(head('tipR')-head('penR'),X).T
    r.arm('R',B,shaft,tip,v(.69,-1,-.59),-6+3*u,12)
    tipL=aim('tipL',v(.58,.34,-.72))
    B=center+sheetrot@mm(-232,115,72)-tipL@mm(-64,-38,-322)
    r.arm('L',B,aim('penL',v(.185,.964,.179)),tipL,v(-.43,-1,-.86),-9,11)
    return r
def pose(action,t):return {'stands':idle,'walks':walk,'writes':writing}[action](t)
if __name__=='__main__':
    from proof import base,model,draw,Image
    from check import crosses
    m,img=base()
    all=Image.new('L',(1600,3*397))
    for j,(n,d) in enumerate(lengths.items()):
        errors={}
        for t in range(d):
            f=pose(n,t)
            for b,a in f.error.items():errors[b]=max(a,errors.get(b,0))
        print(n,errors,flush=True)
        for i,a in enumerate([0,80,135,-45,-78,36]):
            t=[0,19,45,54,72,98][i]*d/120
            f=pose(n,t)
            p=model(m,img,f,j==2)
            print(n,t,np.round(p[0].min(0),3),np.round(p[0].max(0),3),crosses(m[0],p[0][:len(m[0].verts)]),flush=True)
            if j==2:print({b:np.round(f.p[b],2).tolist() for b in ('shinR','shinL','armR','foreR','penR','tipR','tipL','stack')})
            im=draw(p,(266,397),a,15 if j==2 else 3,bg=192,scale=167 if j<2 else 191,cen=v(0,.18 if j<2 else .29,.956 if j<2 else .56))
            all.paste(im,(266*i,397*j))
        all.save('tmp/poses.png')
def challenge(name):
    # Non-exported range trials. Control targets use the same skinning and IK as the clips.
    r=Rig()
    if name=='kneel':
        r.body(mm(0,-97,456),pitch(-8),pitch(8),pitch(24),pitch(28),orient(4,38,7),-4,10,(-57,63))
        for k,s in sides.items():
            r.leg(k,mm(s*164,-309,86),yaw(-10*s)@pitch(145),v(s*.23,1,-.04))
            r.arm(k,mm(s*492,605,460 if s==1 else 341),aim('pen'+k,v(.15*s,.93,-.43)),pitch(-21 if s==1 else -32),v(s,-1,0))
    elif name=='dry':
        r.body(H,orient(17,-3,0),orient(7,0,4),orient(-12,1,-5),orient(-19,3,-6),orient(-13,3,-8),7,14,-7)
        for k,s in sides.items():r.leg(k,mm(s*115,6+40*s,76),yaw(s*18))
        r.attach('sheet',yaw(-10)@pitch(69),mm(-96,821,1305))
        r.arm('L',mm(-466,588,1117),aim('penL',v(.33,.92,.24)),aim('tipL',v(.5,.73,.42)),v(-1,-.05,-.79),8,38)
        r.arm('R',mm(774,108,775),aim('penR',v(.76,.21,-.68)),roll(-41),v(.6,-1,-.37),5,1)
    elif name=='draw':
        r.body(mm(43,-102,784),orient(22,-5,4),orient(33,-8,12),orient(44,-11,10),orient(29,-8,14),orient(18,-3,5),27,70,-17)
        for k,s in sides.items():r.leg(k,mm(s*213,-87-s*217,76),yaw(25+s*9))
        r.arm('R',mm(539,-628,1659),aim('penR',v(-.16,-.91,.56)),aim('tipR',v(-.25,-.89,.43)),v(.91,.15,-.53),45,-21)
        r.arm('L',mm(-163,701,791),aim('penL',v(.31,1,-.51)),pitch(-48),v(-1,-.4,-.5),-3,39)
    elif name=='sweep':
        r.body(mm(80,612,386),orient(-33,24,4),orient(-52,47,30),orient(-52,71,48),orient(-36,47,18),orient(-29,45,8),13,48,(-69,69))
        r.leg('R',mm(213,938,76),yaw(-9),v(.65,.31,1))
        r.leg('L',mm(-218,-51,76),yaw(-70),v(-.23,.58,1))
        a='shoulderR';r.attach(a,r.r['chest']@yaw(-25)@roll(-18))
        r.attach('armR')
        d=unit(v(.05,1,-.28))
        r.arm('R',r.p['armR']+d*.851,aim('penR',d),triad(Y-.594*Z,-Z)@triad(mm(-98,-178,-417),-X).T,v(.65,-.3,1),18,25)
        r.arm('L',mm(-661,454,819),aim('penL',v(-1,-.29,.53)),aim('tipL',v(-1,-.77,.39)),v(-1,0,1),29,-16)
    else:
        raised=name=='lift'
        r.body(mm(3,-35,798 if raised else 672),pitch(1 if raised else 14),pitch(-11 if raised else 28),pitch(-16 if raised else 36),pitch(-3 if raised else 21),pitch(-1 if raised else 20),10,24,-6)
        for k,s in sides.items():
            r.leg(k,mm(207*s,-58+213*s,76),yaw(s*16))
            if raised:
                r.arm(k,mm(552*s,212,1828 if s==1 else 1772),aim('pen'+k,v(.18*s,-.29,.92)),aim('tip'+k,v(.21*s,-.75,.71)),v(s*.39,1,-.17),46,16)
            else:
                r.arm(k,mm(382*s,871,437 if s==1 else 341),aim('pen'+k,v(-.28*s,.88,-.67)),pitch(-26 if s==1 else -30),v(s,-1,.24),-10,27)
    return r
stress=['draw','sweep','lift','strike','dry','kneel']
