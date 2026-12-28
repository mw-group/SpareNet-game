# fine sculpt pass
for i,(pt,tags_i) in enumerate(zip(P,tags)):
    x,y,z=pt;a=abs(x);s=1 if x>0 else -1;end='.L' if s==1 else '.R'
    def has(k):return any(t.startswith(k) for t in tags_i)
    if has('mane') or has('back') or has('puff'):
        near=smooth((a-204)/178)*smooth((1170-z)/429)
        pt[2]+=near*52
        pt[0]-=near*12*s
        pt[1]+=near*26
        # make band fairer, swept crest higher
        hi=smooth((z-991)/180)
        pt[2]+=hi*(26+23*math.cos(x*.013))
        if has('puff'):
            pt[2]+=1
            pt[1]-=9
    if has('face') and not has('mane') and a>150:
        pt[2]+=smooth((a-150)/127)*smooth((1008-z)/196)*6
    if has('leg'):
        # round foot, clear ankle
        amt=smooth((142-z)/49)
        pt[1]+=amt*.197*max(0,-y-53)
        pt[0]+=s*(5*amt-.105*(a-125)*amt)
        pt[2]+=10*math.exp(-((z-84)/25)**2)*smooth((-y-68)/82)
        h=smooth((z-62)/74)*smooth((256-z)/80)*.33
        W[i]=tw('hips',h,W[i],1-h)
        if y<-84:
            k=smooth((-y-84)/67)
            q=(a-135)/24
            valley=math.exp(-((abs(q)-1.08)/.41)**2)
            pt[1]+=k*(valley*2-5)
            pt[2]+=k*smooth(z/37)*(7-11*valley)

    if has('body') and not has('arm'):
        pt[0]*=1-.06*smooth((522-z)/102)
        pt[1]*=1-.058*smooth((524-z)/110)
    if has('tail'):
        t=smooth((-x-205)/284)
        pt[2]-=t*85
        pt[1]+=t*52
        pt[0]-=t*21
        if z>420:
            W[i]=tw(W[i],.56,'tail2',.44)
    if has('tab') and not has('scarf'):
        t=smooth((554-z)/125)
        pt[2]+=t*16;pt[1]+=t*20;pt[0]-=20*t
    if has('arm') or has('digits') or has('ends') or has('thumb'):
        d=smooth((a-196)/141)
        w=(.274-.086*smooth((a-z+14)/190))*smooth((a-166)/104)
        W[i]=tw('chest',w,W[i],1-w)
        pt[0]+=s*d*4
        pt[1]-=d*15
    if has('tongue') and not has('inside'):
        W[i]=tw('jaw',.23,W[i],.77)
# sweep the central lock toward the left, above brow
for i,(pt,tg) in enumerate(zip(P,tags)):
    x,y,z=pt
    if ('face' in tg or 'mane' in tg) and z>1024 and y<-125:
        w=exp(-((x-11)/68)**2-((z-1090)/58)**2-((y+215)/98)**2)
        k=smooth((z-1024)/55)
        pt[2]-=w*18*k
        pt[1]-=w*32*k
        pt[0]-=w*33*k
    if 'mane' in tg or 'back' in tg:
        if y>-121 and z>830:
            pt[0]*=1+.045*smooth((y+121)/118)*smooth((z-830)/119)
    if any(t.startswith('puff') for t in tg) and 'mane' not in tg:
        s=np.sign(x)
        pt[2]=952+(z-950)*1.12
        pt[1]-=6
        pt[0]+=s*3
    if any(t.startswith(('digits','arm','thumb','ends')) for t in tg):
        # thicken mitten across palm
        a=abs(x);d=smooth((a-225)/123)
        pt[1]+=(y+47)*.12*d
        k=math.exp(-((a+z-729)/104)**2)
        r=(a+z-729)*.08*d*k
        pt[0]+=np.sign(x)*r;pt[2]+=r
