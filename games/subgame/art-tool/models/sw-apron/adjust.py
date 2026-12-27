import numpy as np
from engine import allbones

def shoulders(b):
    # Carry the back of each armhole with the raised arm, leaving room
    # for the shoulder blade to roll forward during a two-handed swing.
    for i in np.unique(b.f[np.char.startswith(b.tags,'sleeve')]):
        x,y,z=b.p[i];s='L' if x>0 else 'R'
        delta=(.138 if x<0 else .106)*np.exp(-((abs(x)-208)/39)**2-((y-69)/34)**2-((z-1370)/37)**2)
        j=allbones.index('arm'+s);k=allbones.index('chest')
        delta=min(delta,b.w[i,k])
        b.w[i,j]+=delta;b.w[i,k]-=delta
    # Small front bias on the left bound edge when it passes the ear.
    for i in np.unique(b.f[np.isin(b.tags,['sleeveL','weltL'])]):
        x,y,z=b.p[i]
        gain=.061*np.exp(-((x-379)/80)**2-((y+50)/60)**2-((z-1326)/85)**2)
        b.w[i]*=1-gain
        b.w[i,allbones.index('shoulderL')]+=gain
    # The lower left leaf has a little give where the resting wrist crosses.
    ids=np.unique(b.f[np.isin(b.tags,['lapfrontL','edgefrontL','liningfront','gussetfront','facingL-1'])])
    for i in ids:
        x,y,z=b.p[i]
        if z>929:continue
        delta=np.interp(z,[410,460,517,573,675,778],[.006,.033,.057,.042,.014,0])
        delta+=np.clip((96-x)/101,0,1)*np.interp(z,[410,517,575,673,780,870],[0,.012,.044,.108,.07,0])
        b.w[i]*=1-delta
        b.w[i,allbones.index('skirtF')]+=delta
    for i in range(len(b.w)):
        b.w[i,np.argsort(-b.w[i])[4:]]=0
        b.w[i]/=b.w[i].sum()

def finish(b):
    """Roll the sleeve clear of the ear and the inside leaf under a bent knee."""
    J=allbones.index
    for i in np.unique(b.f[np.isin(b.tags,['sleeveL','weltL'])]):
        x,y,z=b.p[i]
        tilt=.048*np.exp(-((x-380)/80)**2-((y+42)/60)**2-((z-1329)/100)**2)
        b.w[i]*=1-tilt
        b.w[i,J('shoulderL')]+=tilt
    for i in np.unique(b.f[np.isin(b.tags,['lapfrontL','edgefrontL','liningfront','gussetfront','facingL-1'])]):
        x,y,z=b.p[i]
        lap=.1*np.exp(-((x+10)/65)**2-((z-780)/110)**2)
        b.w[i]*=1-lap
        b.w[i,J('skirtF')]+=lap
        knee=np.exp(-((x-51)/87)**2-((z-517)/73)**2)
        b.w[i,J('skirtF')]-=.028*knee
        b.w[i,J('legL')]+=.21*knee
        b.w[i,J('shinL')]-=.182*knee
    b.w[:]=np.maximum(b.w,0)
    np.put_along_axis(b.w,np.argsort(b.w,axis=1)[:,:-4],0,axis=1)
    b.w[:]/=b.w.sum(1)[:,None]
