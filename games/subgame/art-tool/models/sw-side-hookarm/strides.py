"""A long leading stride and a shorter gathering shuffle. Time in 30 Hz frames."""
from moves import body,beat
from rig import *
clips={'walk-left':1,'walk-right':-1}

def swing(t,d,k):
    # 960 mm first step, 840 mm second step. Longer contact on the iron side.
    lead=k==d
    alpha=.25-.125*k
    off=(0 if lead else 8)+alpha
    interval=16 if lead else 15
    second=(t-off)%30>=interval
    u=(t-off-(interval if second else 0))%30
    half=7 if second else 8
    return u,half-2*alpha,(0 if lead else half)+alpha,120*half

def shoe(f,t,d,s):
    k=sides[s]
    lead=k==d
    u,span,off,travel=swing(t,d,k)
    q=min(1,u/span)
    progress=smooth(q)-.012*sin(2*pi*q)*sin(pi*q)**2
    lift=sin(pi*q)**1.2
    x=106*k+d*(travel*progress-60*(u+off))
    y=-27*k+lift*(-24 if lead else 47)
    h=lift*((101 if k>0 else 78)+56*(1-lift))
    # The trailing boot peels away from its outer edge.
    c=lift*(1.0-2*q)
    r=lean(d*((4 if lead else 12)*lift+13*c))@nod((2 if lead else 5)*lift+4*c)@yaw(6*k+d*5*lift)
    f.leg(s,v(x,y,93+h),r,pole=v(.43*k+.11*d*lift,-1,0))

def pose(name,t):
    t=float(t%30)
    d=clips[name]
    f=Pose()
    def stride(a):
        return beat(t-a,30,[(0,-.25),(4,-1),(6.8,-.6),(10.6,.87),(12.4,1),(16,.07),
                            (19.2,-.86),(21.4,-.63),(24.2,.54),(26.5,.77),(30,-.25)])[0]
    def weight(a):
        return beat(t-a,30,[(0,0),(2,.19),(5.5,.76),(10,1),(16,.91),(21,.95),(26,.60),(30,0)])[0]
    def wide(a):
        return beat(t-a,30,[(0,0),(3.2,.25),(6.9,.96),(8.3,1),(12,.41),(16,.09),
                            (18.2,.28),(22,.79),(23.5,.83),(27,.36),(30,0)])[0]
    a=stride(0)
    b=weight(0)
    spread=wide(0)
    z=beat(t,30,[(0,1034),(2,1017),(5,931),(7.7,868),(9.5,861),(14,929),(16.3,938),
                  (19.1,926),(23.6,902),(26,956),(29,1026),(30,1034)])[0]
    h=v(d*(50*a+6*b),7+42*spread,z)
    body(f,h,[1.5*d*a,1+b,2.8*d*stride(.4)],
         [-2+1.6*d*stride(2),1.1+7.5*weight(1.5),-1+3.4*d*stride(1.7)],
         [.35*d*stride(4),1.8-2.4*weight(4),-.8+.8*d*stride(4)])
    for s in sides:shoe(f,t,d,s)
    # Lift the free hand as a counterweight, keeping the long finger down.
    w=beat(t,30,[(0,.02),(2.1,.08),(7,.55),(13,1),(18,.94),(23,.87),(27,.33),(30,.02)])[0]
    x=345+(89+29*d)*w+20*d*stride(3.5)
    y=-119-164*w-29*d*stride(3.8)
    f.arm('L',v(x,y,z+20+(157-15*d)*w+23*d*stride(3)),
          v(.28+.58*w,1,0),1+5*weight(2),2-5*d*stride(2.7))
    f.r['handL']=f.r['foreL']@yaw(-18-10*weight(4))@nod(8+7*d*stride(5))
    f.attach('fingerL',f.r['handL']@lean(-7-7*weight(6))@nod(6+5*weight(6)))
    f.attach('fingersL',f.r['handL']@lean(3+7*weight(7)))
    # Let the hook pull wide first, then let its mass swing aft on a longer arc.
    out,back,lift=beat(t,30,[(0,0,.04,.17),(2,.21,0,0),(5,.78,.19,.14),
         (8,.96,.56,.6),(12,1,.89,1),(16,.9,1,.85),(21,.96,.81,.68),
         (24,.84,.53,.83),(27,.41,.25,.59),(30,0,.04,.17)])
    x=-294-509*out+d*(10+35*out)*stride(3.2) - (37 if d<0 else 0)*wide(0)
    y=-455+584*back-22*d*stride(3.8)
    f.arm('R',v(x,y,539+92*lift),v(-1.11+.60*weight(3),1,0),1+5*weight(2),-4-8*weight(2))
    f.r['hook']=yaw(1+6*weight(4))@lean(7+12*weight(3)-10*d*stride(5.5))@nod(-18+19*back-4*wide(5))
    f.r['weights']=f.r['chest']@nod(-2-2.7*weight(5))@lean(4*d*stride(5))
    for i,(s,k) in enumerate(sides.items()):
        lead=k==d
        timing= [(0,0),(1,.23),(3.9,1),(8,.83),(11,.95),(15.4,.59),(19.5,1.06),
                  (22.7,.81),(25,.84),(28,.28),(30,0)] if lead else [
                  (0,0),(2,.24),(5.6,.88),(8,.84),(12,1),(16,.55),(21,.89),
                  (23.6,.76),(26.5,.94),(29,.18),(30,0)]
        sweep=beat(t,30,timing)[0]
        f.r['apron'+str(i+1)]=lean(-k*(5+3*spread)+1.2*d*stride(3+i))@nod(-11-(28+2*k)*sweep)@yaw(-k*(13+32*sweep))
    return f.swivel()
