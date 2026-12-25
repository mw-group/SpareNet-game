from motion import *
def sample(n,t):
 f=pose(n,t)
 g=f.pos('gripR')
 U,Y1,Z1=rest['gripR'][1].T
 D,Q=f.rot('handR')@U,f.rot('handR')@Y1
 pole=f.pos('foreR')-f.pos('armR')
 clav=f.rot('shoulderR')
 k=f.pos('armR')
 # Retrieve authored IK pole by wrapping call for analysis
 old=Frame.arm
 info=[]
 def record(self,side,*args,**kwargs):
    if side=='R':info.append(args)
    return old(self,side,*args,**kwargs)
 Frame.arm=record
 pose(n,t);Frame.arm=old
 if not info:return
 g,D,Q,pole,rc,up=info[0];g+=game(n,t)*(-1 if n=='climb-off' else 0)+(.36 if n=='climb' else 0)*Z
 m=yaw(degrees(atan2(D[0],D[1])))@pitch(-degrees(atan2(D[2],norm(D[:2]))))
 bank=degrees(atan2((m.T@Q)[0],-(m.T@Q)[2]))
 def get(x):
    f.arm('R',g,D,m@lean(-x)@-Z,pole,rc,up)
    return round(degrees(acos(np.clip(unit(f.pos('gripR')-f.pos('handR'))@unit(f.pos('handR')-f.pos('foreR')),-1,1))))
 result=min((get(bank+j)+.08*abs(j)+500*f.errors['armR'],j,get(bank+j)) for j in range(-95,100,5))
 print('%4.1f %4d %3d  -> %4d   %2d'%(t,round(bank),get(bank),round(bank+result[1]),result[2]))
for n in sys.argv[1:]:
 print(n)
 for t in np.arange(0,lengths[n],3 if lengths[n]>30 else 2):sample(n,t)
