"""Eight azimuths, two cuts and a binding study, unlit from the atlas."""
from proof import *
def fit(p,f,box,a,cut=False,pad=9,above=4):
    R=yaw(a)
    P=np.concatenate([m.pose(f) for m in p.ms if m.name not in ('rope','end')])@R.T
    l,b=P[:,[0,2]].min(0);r,t=P[:,[0,2]].max(0)
    x,y,u,v=box;scale=min((u-x-2*pad)/(r-l),(v-y-2*pad-above)/(t-b))
    p.view(f,(x+u+(l+r)*scale)*.5,(v+y+above+(b+t)*scale)*.5,scale,a,box=box,cut=cut)
def views(ms):
    p=Proof(ms,2048,1580,2)
    for i,a in enumerate([0,45,90,135,180,225,270,315]):
        x=512*(i%4);y=630*(i//4)
        p.rect(x,y,512,630,(186,181,173) if i<4 else (45,44,43))
        fit(p,idle(0),(x,y,x+512,y+630),a,pad=14,above=22)
    for i,(f,a,c,r,cut) in enumerate([(idle(0),9,(.0,.33,1.06),699,False),
        (idle(0),-73,(.04,.24,1.1),715,False),
        (idle(0),174,(0,0,.93),652,False),(idle2(26),165,(0,-.1,.747),576,True)]):
        x=i*512
        p.view(f,x+256,1420,r,a,0,origin=c,cut=cut,box=(x,1260,x+512,1580))
    p.save('tmp/turn.png')
if __name__=='__main__':
    ms=prepare()
    views(ms)
