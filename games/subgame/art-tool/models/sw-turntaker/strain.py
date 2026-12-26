"""Additional posed stills. No extra gameplay actions."""
from forms import *
def stress(index):
    if index in (0,2,3):
        f=evaluate('carries2' if index==2 else 'carries',42 if index!=2 else 28,'fly' if index==0 else None)
        if index==0:
            for c in [A,B]:f.apply(c,rz(39)@ry(-13),around=V(0,0,.31))
            for k,s in sides.items():
                f.limb(A,k,True,f.pt('a-arm'+k)+V(s*.784,.223,-.368),Y,rz(36*s)@ry(-s*57),12)
                f.limb(A,k,False,V(s*.19,-.074*s,.095+(s+1)*.049),V(.4*s,-1,0),rz(s*24))
        elif index==2:
            for c in (A,B):f.apply(c,rx(7),V(0,0,1.25),delta=-.253*Z)
            for k,s in sides.items():
                sole(f,B,k,.218*s,-.078-.288*s,0,0,11*s,V(.534*s,-1,0))
            for k,s in sides.items():
                f.limb(B,k,True,f.pt('a-shin'+k)+V(.076*s,-.09,-.069),V(.6*s,-1,-.87),rz(53*s)@rx(54),40)
        else:
            for k,s in sides.items():
                goal=f.pt('a-arm'+k)+V(.493*s,-.727,.237*s)
                f.limb(A,k,True,goal,V(.57*s,.2,-.65),rz(18*s)@rx(-96),-8)
                f.limb(B,k,False,f.pt('b-leg'+k)+V(.356*s,-.964,.202+s*.146),-Y-Z,rx(15))
            for c in (A,B):f.apply(c,rx(-65)@ry(5),V(0,0,.9),V(0,0,.18))
        f.belt(*((B,A) if index==2 else (A,B)))
    else:
        f=Controls()
        for c,s in [(A,-1),(B,1)]:
            kneel=index==1 and c==A
            x=(.54 if index==1 else .61)*s
            h=V(x,0,.602 if kneel else c.h-.032)
            bend=29 if kneel else 3
            f.torso(c,h,rx(1),rx(bend*.54),rx(bend),rx(bend*.9),rz(-22*s)@rx(bend*.63))
            for k,r in sides.items():
                if kneel:
                    f.limb(c,k,False,V(x+r*.201,.44,.2624),V(.1*r,-1,-.29),rx(72))
                else:
                    sole(f,c,k,x+.18*r,.071*s*r,0,0,17*r,V(.12*r,-1,0))
                e=c.n+'arm'+k
                f.joint(e,I)
                if index==4 and r==-s:
                    tip=V(s*.044,-.172,1.014)
                    rot=ry(s*20)@rx(6)
                    wrist=tip+rot@V(0,-.043,c.hand*.94)
                    f.limb(c,k,True,wrist,V(.39*r,.694,.07),rot,5)
                else:
                    goal=f.pt(e)+unit(V(.25*r,-.5 if kneel else -.149,-.88))*(c.uu+c.ff-.015)
                    f.limb(c,k,True,goal,V(.28*r,1,.2),ry(-17*r)@rx(-20 if kneel else 0),18)
            if index==4:f.apply(c,rx(-90),delta=.333*Z)
            elif c==B:f.apply(c,rz(-37),h)
        for j in range(4):f[handles[j]]=(V(-.872 if index==1 else -.22,-.453 if index==1 else -.387,.09),I)
    return f
def still(models,i):
    f=stress(i)
    result=[]
    for m in models:result.append((m.deform(f),m.F,m.UV))
    return result
if __name__=='__main__':
    from look import *
    ms=build()
    q=Image.new('L',(1500,620),150)
    for i in range(5):
        o=still(ms,i)
        print(i,[p[:,2].min() for p,_,_ in o])
        for j in range(2):q.paste(shot(o,setup()[1],300,310,[103,23,60,95,18][i]+j*93,[14,8,5,8,68][i]),(i*300,j*310))
    q.save('tmp/strain.png')
