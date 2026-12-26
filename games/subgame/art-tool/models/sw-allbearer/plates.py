from motion import *
# (name, pose, mesh ids, yaw, elevation, width, height, pixels/metre, pivot)
def plates():
    both=(0,1);body=(0,);main=pose('stoops',54)
    yield 'turn',[(main,both,angle,1,400,460,94,None) for angle in [0,90,180,-45]]
    yield 'reverse',[(main,both,angle,3,400,405,83,None) for angle in [45,-90,135,-135]]
    yield 'values',[(p,both,a,0,390,274,55,None) for p,a in [(main,0),(pose('leans',24),0),(pose('crawls',49),0),(None,0)]]
    yield 'face',[(main,body,-14,-13,530,441,248,main.at('head')+v(-.04,-.484,-.32))]
    offer=stress('offer')
    yield 'hand',[(offer,body,20,63,530,441,348,offer.at('handL')+v(-.012,-.489,0))]
    yield 'hollow',[(None,body,139,9,530,441,222,v(0,.415,3.028))]
    yield 'lead',[(None,(1,),-52,15,400,270,112,None),(None,(1,),0,8,400,270,112,None),(None,(1,),157,15,400,270,112,None),(None,(2,),42,25,400,270,318,None)]
    for j in (0,1):
        yield 'hard'+str(j),[(stress(t),body,a,el,400,345,0,None) for t,a,el in list(zip(tests,[49,-58,13,-34,62,42,-64,28],[1,6,5,9,6,9,10,3]))[4*j:4*j+4]]
    for i,n in enumerate(lengths):
        yield n,[(pose(n,t),both,[35,69,35,63,28,62][i],3,160,165,[31,30,32,30,27,22][i],None) for t in np.arange(10)*lengths[n]/10]
