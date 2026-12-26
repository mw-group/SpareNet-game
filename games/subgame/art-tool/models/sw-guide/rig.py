"""Named controls and world-space poses. Units here are millimetres and degrees.
Each entry of Pose.d contains the posed bone head and rotation relative to bind.
Children inherit their parent's frame unless a world orientation is supplied.
"""
from atelier import *
from portrait import eyec
bones={}
def bone(name,parent,start,end):
    bones[name]=(parent,start,end)
def attached(pole,D):
    return unit(pole-D*(D@pole))
def ik(A,W,pole):
    F=unit(W-A); dist=np.linalg.norm(W-A)
    q=(282**2-236**2+dist**2)/(2*dist)
    return A+F*q+sqrt(max(0,282**2-q*q))*attached(pole,F)
def hand_frame(s):
    return basis(v(.642788*s,0,-.766044),v(.766044*s,0,.642788))
def palm(k,d,h,p):
    return bones['hand'+k][1]+hand_frame(sides[k])@v(d,h,p*sides[k])
lamp=v(0,-348,1142)
foot_scale=.88
ank=v(0,0,173.29921227*foot_scale)
def ankle(s):
    # Let the second foot trail slightly above and behind the first.
    return ank+v(37*s,9*s,21 if s>0 else 0)
ankle_rot=rot(X,66)
hairbase={'L':v(80,46,1512),'R':v(-80,46,1512),'Back':v(0,102,1512)}
skirtbase={'L':X,'R':-X,'Front':-Y,'Back':Y}
def setup():
    bone('root',None,O,-120*Y)
    for n,p,z,t in [('hips','root',915,1065),('spine','hips',1065,1250),('chest','spine',1250,1438),('neck','chest',1438,1555),('head','neck',1555,1715)]:
        bone(n,p,z*Z,t*Z)
    for k,s in sides.items():
        H=v(s*68,0,920);K=v(s*55,-6,545);B=ankle(s)
        bone('leg'+k,'hips',H,K);bone('shin'+k,'leg'+k,K,B)
        bone('foot'+k,'shin'+k,B,B+foot_scale*ankle_rot@v(0,-155,-47))
        D=hand_frame(s)[:,0]
        A=v(s*119,0,1388);E=A+282*D;W=E+236*D
        bone('shoulder'+k,'chest',v(35*s,0,1405),A)
        bone('arm'+k,'shoulder'+k,A,E)
        bone('fore'+k,'arm'+k,E,W)
        bone('hand'+k,'fore'+k,W,W+76*D)
        for n,h in [('index',24),('fingers',-9),('thumb',31)]:
            a,b=((32,5),(77,34)) if n=='thumb' else ((77,-3),(134,15))
            bone(n+k,'hand'+k,palm(k,a[0],h,a[1]),palm(k,b[0],h,b[1]))
        b=E+142*D
        bone('sleeve'+k+'1','fore'+k,b,b-204*Z)
        bone('sleeve'+k+'2','sleeve'+k+'1',b-204*Z,b-427*Z)
        for n,d in [('eye',O),('lid',5*Z-13*Y),('brow',16*Z-22*Y)]:
            b=eyec[k]+d
            bone(n+k,'head',b,b-12*Y)
    bone('jaw','head',v(0,-17,1540),v(0,-74,1522))
    bone('smile','head',v(0,-84,1540),v(0,-94,1545))
    for k,start in hairbase.items():
        parent='head'
        for j in range(3):
            n='hair'+k+str(j+1)
            bone(n,parent,start,start-244*Z)
            parent=n
            start=start-244*Z
    # Branch at the knees and just beyond the common tie. Each skirt path
    # has two pivots, each sash path three. Both sides can flutter independently.
    bone('skirt1','hips',1010*Z,682*Z)
    for k,d in skirtbase.items():
        bone('skirt'+k+'2','skirt1',d*175+682*Z,d*264+249*Z)
    bone('sash1','hips',v(107,52,1066),v(107,52,790))
    for k,y in [('A',60),('B',125)]:
        bone('sash'+k+'2','sash1',v(145,y,790),v(145,y,544))
        bone('sash'+k+'3','sash'+k+'2',v(145,y,544),v(145,y,220))
    bone('knot','hips',v(-56,-110,1067),v(-96,-110,1067))
    bone('lamp','root',lamp,lamp+170*Z)
    bone('flame','lamp',lamp+64*Z,lamp+94*Z)
setup()
class Pose:
    def __init__(self):
        self.d={n:(a,I) for n,(p,a,b) in bones.items()}
    def delta(self,n):
        a,R=self.d[n];return a-R@bones[n][1]
    def transform(self,n,p):return self.delta(n)+self.d[n][1]@p
    def child(self,n,R=None,offset=O):
        p,a,b=bones[n]
        self.d[n]=self.transform(p,a)+offset,self.d[p][1] if R is None else R
    def skin(self,m):
        return np.array([sum(self.transform(n,p)*w for n,w in ws.items()) for p,ws in zip(m.p,m.w)])
    def arm(self,k,give=False,stand=False):
        s=sides[k]
        self.child('shoulder'+k)
        A=self.transform('shoulder'+k,bones['arm'+k][1])
        W=(v(-183,-516,1240) if give else v(102*s,-303.8,1163))+self.delta('hips')
        E=ik(A,W,v(.43*s,.5,-1))
        U=unit(E-A);F=unit(W-E)
        D=hand_frame(s)[:,0];out=unit(v(.766*s,0,.643))
        # Upper arm keeps a forward crease, forearm turns thumb up
        AR=basis(U,-Y)@basis(D,-Y).T
        FR=basis(F,Z)@basis(D,out).T
        self.d['arm'+k]=(A,AR)
        self.d['fore'+k]=(E,FR)
        self.d['hand'+k]=(W,basis(v(.15,-1,.10),-X)@hand_frame(s).T if give else basis(v(-.54*s,-.842,0),Z)@hand_frame(s).T)
        for n in ['thumb','index','fingers']:
            self.child(n+k)
            if give:
                a,R=self.d[n+k]
                self.d[n+k]=a,(rot(Y,-35)@rot(X,38) if n=='thumb' else rot(X,12))@R
        # Suspend a cloth control from the fold between wrist and elbow.
        a=E+142*F
        base=rot(Z,s*(-81 if give else -108))
        self.d['sleeve'+k+'1']=a,rot(Y,-s*(4 if stand else 18))@base
        self.child('sleeve'+k+'2',rot(Y,-s*(1 if stand else 28 if s<0 else 10))@base)
    def face(self,bow,lid,gaze,smile):
        self.child('neck',rot(X,bow*.28))
        self.child('head',rot(X,bow))
        H=self.d['head'][1]
        for k,s in sides.items():
            self.child('eye'+k,H@rot(Z,gaze[0]-s*abs(gaze[1])*.16)@rot(X,gaze[1]))
            self.child('lid'+k,offset=H@v(0,-1.04*lid,-8.445*lid))
            self.child('brow'+k,H@rot(Y,s*4.2*bow/20),H@v(0,0,.28*smile+.46*bow/20))
        self.child('jaw')
        self.child('smile',offset=H@v(0,.12*smile,1.32*smile))
actions=['lamp','you','give','stand','closed']
def pose(name):
    p=Pose()
    if name=='rest':return p
    stand=name=='stand';give=name=='give';bow=name=='lamp'
    shift=(56*foot_scale-ank[2])*Z if stand else O
    p.d['hips']=bones['hips'][1]+shift,I
    for n in ['spine','chest']:p.child(n)
    p.face(20 if bow else 12 if give else -3 if stand else 0,
        .56 if bow else 1 if name=='closed' else .26 if give else 0,
        (0,8.5) if bow else (-10,9) if give else (0,-1.2),.8 if name in ('you','closed','stand') else 0)
    for k,s in sides.items():
        p.arm(k,give and k=='R',stand)
        for n in ['leg','shin','foot']:p.child(n+k)
        if stand:
            b=p.d['foot'+k][0].copy()
            # Settle both soles on the floor with a little space between heels.
            b[0]=s*46
            b[2]=56*foot_scale
            p.d['foot'+k]=b,rot(Z,6*s)@ankle_rot.T
    for k in hairbase:
        for i in range(3):
            a={'Back':[9,8,3],'L':[9,6,0],'R':[17,11,-1]}[k][i]
            b={'Back':[16,23,14],'R':[29,35,19],'L':[4,13,16]}[k][i]
            p.child('hair'+k+str(i+1),rot(Y,0 if stand else b)@rot(X,0 if stand else a))
    p.child('skirt1',rot(Y,0 if stand else 4))
    for k in skirtbase:
        p.child('skirt'+k+'2',rot(Y,0 if stand else {'L':-4,'R':18,'Front':9,'Back':9}[k])@rot(X,0 if stand else 6))
    p.child('sash1',rot(Y,-7 if stand else -96)@rot(X,1 if stand else -5))
    for k in 'AB':
        for j,angle in enumerate([105,139] if k=='A' else [92,123]):
            p.child('sash'+k+str(j+2),rot(Y,(-9 if not j else 5) if stand else -angle)@rot(X,(-7 if not j else -11) if stand else -15))
    p.child('knot')
    p.d['lamp']=lamp+shift,I
    p.child('flame')
    return p
