from form import *
def turn(a):
    a=radians(a)
    return V(cos(a),sin(a),0),V(-sin(a),cos(a),0)
def chest(o,w,d,h,angle,seed):
    a,b=turn(angle)
    # octagonal section with only two wide split corners
    outline=V([[-.91,-1],[.97,-1],[1,-.85],[.96,.95],[-1,1],[-1,-.84]])
    def hoop(z,f):return ring(V(o)+Z*z,a,b,(w*f,d*f),outline)
    foot=hoop(0,1);edge=hoop(h-.083,1.02);top=hoop(h,.937)
    # all bases sit flush on the floor or the larger crate
    for i in range(len(top)):
        j=link(i,len(top))
        main=['crate','iron','panel','panel','panel','iron'][i]
        if i==3 and seed==2:main='crate'
        flip=(i+seed)%2
        face([foot[i],foot[j],edge[j],edge[i]],main,rectangle(flip,.031,1-flip,1))
        face([edge[i],edge[j],top[j],top[i]],'ash' if i in (0,3,5,2) else 'lip')
    cap(top,'panel',False,(b,-a))
def bag(o,r,h,lean,angle,seed):
    a,b=turn(angle)
    def line(z,f,stage):
        q=[]
        for i,ang in enumerate(around(6,.24)):
            c,s=cos(ang),sin(ang)
            w=1+.085*sin(23*i+stage*.7+seed)
            height=h*z
            if stage in (3,4,7):height+=.032*sin(i*41+seed)
            if stage==7:w*=.86+.3*cos(i*10)
            q.append(V(o)+lean*(z*z)+Z*height+w*r*f*(a*c+b*s*.87))
        return q
    # off-centre belly narrows into the tied mouth, the rope replaces the cloth
    for k,(z,f,t) in enumerate([(0,.80,None),(.081,.909,'sack'),(.322,1.051,'sack'),(.592,.952,'sack'),(.822,.291,'sack'),(.882,.269,'wrap'),(1,.582,'sack')]):
        stage=7 if k==6 else k
        l=line(z,f,stage)
        if k:
            for i in range(6):
                j=link(i,6);p=[last[i],last[j],l[j],l[i]]
                if k==1:face(p,strip('sack',.086*i,.45,.909,1))
                elif k<=4:
                    f0,f1=[.909,.632,.37,.007][k-2:k]
                    u0,u1=[(.0,.31),(.31,.65),(.65,1),(1,.69),(.69,.35),(.35,0)][i]
                    face(p,t,rectangle(u0,f1,u1,f0))
                elif t=='wrap':face(p,strip('wrap',i*.10,.23,.01,.64))
                else:face(p,strip(t,i*.072,.332,.26,.011))
        last=l
    c=avg(l)-Z*.117
    for i,(a,b) in enumerate(cycle(l)):
        face([a,b,c],strip('sack',.14*(i%4),.4,.37,.87),[(0,0),(1,0),(.53,1)])
def crates():
    chest((-.608,.34,0),1.303,.902,.941,-2,0)
    chest((.696,.281,0),1.131,.947,.754,4,1)
    chest((-.674,.345,.941),.718,.659,.562,-14,2)
    bag((-.839,-.473,0),.387,1.081,V(.112,.124,0),-13,1)
    bag((-.062,-.477,0),.329,.892,V(-.115,.059,0),-2,2)
