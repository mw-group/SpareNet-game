# Carry the cap over the shoulder while keeping the neck side of the seam still.
for s in ['L','R']:
    group=(np.array(tag)==('arm'+s))
    done=set()
    for f,row in zip(np.array(F)[group],np.array(UV)[group]):
        for i,(u,v) in zip(f,row):
            if i in done:continue
            done.add(i)
            w=W[i]
            k=cos((u-.5)*2*pi)
            r=smooth(k,-.1,.94)
            if v==0:P[i,0]-=math.copysign(22*r,P[i,0])
            a=np.interp(v,[0,42,89,133,181],[-.093,.255,.11,.02,0])*r
            if "fore"+s in w and v<=133:
                delta=w["fore"+s]*r*np.interp(v,[0,42,89,133],[.54,.74,.63,.29])
                w["fore"+s]-=delta;w["arm"+s]+=delta
            if a<0:
                w['chest']-=a;w['arm'+s]+=a
                continue
            t=min(a,(1-w.get('arm'+s,0)-w.get('fore'+s,0))*.91)
            if t<.0001:continue
            q=sum(m for bone,m in w.items() if bone not in ('arm'+s,'fore'+s))
            for bone in w:
                if bone not in ('arm'+s,'fore'+s):w[bone]*=1-t/q
            w['arm'+s]=w.get('arm'+s,0)+t
# A small amount of pull across the yoke as the other sleeve lifts.
for s in ['L','R']:
    done=set()
    group=(np.array(tag)==('arm'+s))
    for f,row in zip(np.array(F)[group],np.array(UV)[group]):
        for i,(u,v) in zip(f,row):
            if i in done:continue
            done.add(i)
            w=W[i]
            k=cos((u-.5)*2*pi)
            t=smooth(k,-.24,.9)*np.interp(v,[0,42,89,133,181],[.017,.039,.026,.007,0])
            if t>.002:
                pair='arm'+('R' if s=='L' else 'L')
                w[pair]=t
                if len(w)>4:
                    ls=min((key for key in w if key!=pair),key=w.get)
                    del w[ls]
                den=sum(w.values())
                W[i]={k:v/den for k,v in w.items()}
