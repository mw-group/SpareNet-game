"""IK controls. All transforms here are world-space rotations relative to bind."""
from form import *
from math import acos
def rot(ax,angle):
    x,y,z=unit(ax)
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+sin(radians(angle))*K+(1-cos(radians(angle)))*(K@K)
def curve(t,keys,T):
    t=t%T
    keys=[(keys[-2][0]-T,keys[-2][1])]+keys+[(keys[1][0]+T,keys[1][1])]
    j=next(j for j in range(1,len(keys)) if keys[j][0]>t)-1
    def slope(i):
        d,f=keys[i];g,h=keys[i+1]
        return (h-f)/(g-d)
    def velocity(i):
        a,b=slope(i-1),slope(i)
        return 2*a*b/(a+b) if a*b>0 else 0.
    x,y=keys[j];h=keys[j+1][0]-x;u=(t-x)/h
    return mix(y,keys[j+1][1],smooth(u))+h*u*(1-u)*((1-u)*velocity(j)-u*velocity(j+1))
def ik(A,C,pole,l,h):
    # elbow on the intersection circle of two fixed length links
    d=length(C-A);line=unit(C-A);d=np.clip(d,abs(l-h)+1.e-6,l+h-1.e-6)
    along=(l*l-h*h+d*d)/2/d
    u=pole-A;u=unit(u-line*(line@u))
    return A+along*line+sqrt(max(0,l*l-along*along))*u,A+line*d
I=np.eye(3)
class Frame:
    def __init__(self):
        self.x={'root':(O,I)}
    def at(self,n):return self.x[n][0]
    def R(self,n):return self.x[n][1]
    def attached(self,n,r=None,delta=O):
        parent,b,e=bones[n];Q=self.R(parent)
        self.x[n]=(self.at(parent)+Q@(b-bones[parent][1])+delta,Q if r is None else r)
    def place(self,n,v,up=Z):
        b,e=bones[n][1:]
        self.attached(n,axis(v,up)@axis(e-b,Z).T)
    def skin(self,m):
        p=np.array(m.p);P=np.zeros_like(p)
        for n,(c,r) in self.x.items():
            w=np.array([wt.get(n,0) for wt in m.w])
            P+=((p-bones[n][1])@r.T+c)*w[:,None]
        return P
    def bindlinks(self,k,E,B,W,H,R=None):
        A=self.at('arm'+k)
        for label,v in zip(['arm','mid','fore','hand'],[E-A,B-E,W-B,H]):self.place(label+k,v)
        self.attached('fingers'+k,R)
    def seek(self,k,target,first,roll,bank,curl):
        # steer humerus, solve for both the second elbow and the wrist
        A,E,B,W,G,H=arms[k];s=sides[k]
        self.attached('arm'+k)
        X1=self.at('arm'+k);E1=X1+rot(Z,first*s)@(E-A)
        B1,W1=ik(E1,target,B,links[1],links[2])
        self.bindlinks(k,E1,B1,W1,G-W)
        self.attached('hand'+k,rot(Z,s*bank)@rot(G-W,s*roll))
        self.attached('fingers'+k,self.R('hand'+k)@rot(unit(cross(G-W,Z)),curl))
lengths={'stands':150,'aware':90}
def pose(action,t):
    T=lengths[action];aware=action=='aware'
    def lift(delay):
        return curve((t-delay)*150/T,[(0,-.65),(21,-.85),(68,1.05),(83,.95),(135,-.51),(150,-.65)],150)
    def wind(delay):
        return curve((t-delay)*150/T,[(0,.2),(34,.97),(64,.46),(105,-1),(130,-.52),(150,.2)],150)
    def explore(delay):
        return curve(t-delay,[(0,-.42),(13,-.59),(49,1.04),(59,.96),(90,-.42)],90)
    f=Frame()
    f.attached('trunk',rot(Y,.4*lift(0)),Z*.0065*lift(0))
    f.attached('spine',rot(X,-.8*lift(2)))
    chest=rot(X,-1.46*lift(4))@rot(Y,.56*wind(4))
    f.attached('chest',chest)
    f.attached('neck',rot(X,-1.7*lift(6)-(6 if aware else 0)))
    f.attached('head',rot(X,-1.87*lift(9)-(15 if aware else 0))@rot(Z,wind(9)*(2.1 if aware else .58)))
    for j,g in enumerate('ABC'):
        name='grass'+g
        R=rot(Y,wind(10+j)*(3.35 if j!=2 else 1.9))@rot(X,-1.3*lift(11+j))
        f.attached(name,R)
        # maintain drape and wind independently of head pitch
        h=bones[name][1]
        anch='chest' if j==2 else 'neck'
        origin=f.at(anch)+f.R(anch)@(h-bones[anch][1])
        if j!=2:origin[1]-=.047*aware
        f.x[name]=(origin,R)
    for k,s in sides.items():
        offset=0 if s<0 else 13
        A,E,B,W,G,H=arms[k]
        f.attached('shoulder'+k,chest@rot(Y,-s*.68*lift(6)))
        if aware:
            search=explore(11+offset)
            target=W+search*a(-s*.05,-.147,.025)+.021*Z
            f.seek(k,target,-2.9*explore(8+offset),-6*explore(14+offset),-8*explore(14+offset),8*explore(17+offset))
        else:
            q=lift(13+offset)
            f.seek(k,W+Z*(.004+.003*q),.34*lift(8),(-14 if s<0 else -2.4)*q,.97*q,2.1*lift(16+offset))
    return f
def test(k='R',angle=None,hug=False,sink=False):
    f=Frame()
    turn=sides[k]*(angle or 0)*.72
    f.attached('trunk',rot(Z,turn*.60),-.9*Z if sink else (.008*Z if angle is not None else O))
    f.attached('spine',rot(Z,turn*.94)@rot(X,10*int(hug)))
    chest=rot(Z,turn)@rot(X,12*int(hug))
    f.attached('chest',chest)
    f.attached('neck',chest@rot(X,1*int(hug)),-Y*.036*int(hug))
    f.attached('head',chest@rot(X,4*int(hug)))
    for j,g in enumerate('ABC'):
        n='grass'+g;f.attached(n,chest)
        f.x[n]=(f.at('chest')+chest@(bones[n][1]-bones['chest'][1]),chest@rot(X,(-10 if j!=2 else 0)*int(hug))@rot(Y,[11,-19,0][j]*int(hug)))
        if angle is not None and j==0:
            # The rush through the grass picks up the long tips in the slipstream.
            f.x[n]=(f.at(n)+.037*Z,chest@rot(X,-7))
    for cur,s in sides.items():
        A,E,B,W,G,H=arms[cur]
        moving=cur==k and angle is not None
        f.attached('shoulder'+cur,chest@rot(Z,(angle*s-turn)*.23 if moving else 0)@rot(Y,s*(1.0 if moving else 0)))
        f.attached('arm'+cur)
        a0=f.at('arm'+cur)
        if moving:
            D=rot(Z,s*angle)@(s*X)
            ht=.214 if angle>=70 else .25
            e=a0+unit(D+(ht-a0[2])*Z/links[0])*links[0]
            b=e+unit(D+Z*(ht-e[2])/links[1])*links[1]
            w=b+D*links[2]
            f.bindlinks(cur,e,b,w,D)
            f.place('fingers'+cur,D)
        elif hug:
            wrist=a(.44*s,-1.047 if s==1 else -1.087,.334)
            B1=wrist+links[2]*unit(a(.918*s,.28,-.13))
            e,b=ik(a0,B1,a(1.46*s,-.34,.18),links[0],links[1])
            f.bindlinks(cur,e,b,wrist,a(-s*.86,-.18,.42))
            f.place('fingers'+cur,a(-s,-.2,.75))
            for part in ["hand","fingers"]:
                n=part+cur
                f.attached(n,rot(f.R(n)@(bones[n][2]-bones[n][1]),s*48)@f.R(n))
        elif sink:
            b=a(1.50*s,-.318,.076)
            e,b=ik(a0,b,a(1.06*s,.34,-.27),links[0],links[1])
            w=b+W-B+.035*Z
            f.bindlinks(cur,e,b,w,G-W)
        else:
            # Counterbalance with the free elbow and let the other palm fall behind.
            f.attached('arm'+cur,chest@rot(Z,-.23*turn))
            f.attached('mid'+cur,chest@rot(Z,-.50*turn))
            for n in ['fore','hand','fingers']:f.attached(n+cur,chest@rot(Z,-.64*turn))
    return f
if __name__=='__main__':
    from audit import contacts
    m=build()
    for name,T in lengths.items():
        for t in [0,T*.3,T*.6,T*.87]:
            f=pose(name,t);print(name,t);contacts(m,f.skin(m))
    for k in sides:
        for v in [80,-10,-100]:
            f=test(k,v);print(k,v);contacts(m,f.skin(m))
    for mode in [test(hug=True),test(sink=True)]:contacts(m,mode.skin(m))
