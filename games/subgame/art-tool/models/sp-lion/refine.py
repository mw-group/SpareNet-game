# soften inner hips and adjust kick clearance
for i,(pt,groups) in enumerate(zip(P,tags)):
    x,y,z=pt; a=abs(x);s=np.sign(x)
    def has(k):return any(t.startswith(k) for t in groups)
    if has('leg') and not has('body'):
        heel=smooth((129-z)/63)
        inner=smooth((129-a)/96)
        t=.012*heel+.045*inner*smooth((185-z)/45)*smooth(z/92)
        W[i]=tw('hips',t,W[i],1-t)
        pt[0]+=s*(inner*2*heel)
        pt[1]+=heel*4
    if has('tongue') and not has('inside'):
        t=smooth((-y-278)/43)
        pt[2]+=2*t
    if has('arm') or has('thumb') or has('digits') or has('ends'):
        pt[0]+=s*smooth((a-155)/116)*2
        pt[1]-=smooth((a-201)/132)*2
    if has('puff'):
        t=smooth((-y-164)/117)
        pt[0]+=s*t*9
    if has('mane') or has('puff'):
        # free a little more room down by the ruff
        t=smooth((a-184)/104)*smooth((1006-z)/260)
        pt[2]+=18*t
        pt[0]-=s*3*t
        pt[1]+=5*t
    if has('scarf') or has('tab'):
        pt[1]*=1-.03*smooth((z-460)/114)
# A woven keeper, like the one on the cat, bridges the neck at the back.
sizes['keeper']=(69,75)
for i,(tg,t) in enumerate(zip(C,T)):
    if tg!='scarf':continue
    if t[:,0].mean()<.05 or t[:,0].mean()>.95:
        C[i]='keeper';G[i]=0
        t[:,0]=np.where(t[:,0]>.5,t[:,0]-1,t[:,0])*np.where(t[:,1]>.99,8,10)+.5
    else:
        t[:,0]=np.where(t[:,1]>.99,(t[:,0]-.0625)/.875,(t[:,0]-.05)/.9)
