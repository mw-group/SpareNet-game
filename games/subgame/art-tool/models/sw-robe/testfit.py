def checkgap():
    m=models.get('body',Model('dummy'))
    for a,b in [(m,n) for k,n in models.items() if k!='body']+[(m,n) for k,n in old.items() if k!='body']+[(old['body'],n) for k,n in models.items() if k!='body']:
        if not len(a.f) or not len(b.f):continue
        tree=BVHTree.FromPolygons(a.p,a.f,all_triangles=True)
        tt=BVHTree.FromPolygons(b.p,b.f,all_triangles=True)
        hits=tree.overlap(tt)
        r=[]
        for i,p in enumerate(b.p):
            co,no,j,d=tree.find_nearest(p)
            if d<10:r.append((round(d,1),a.group[j],i,p.round().astype(int).tolist()))
        for i,p in enumerate(a.p):
            co,no,j,d=tt.find_nearest(p)
            if d<10:r.append((round(d,1),b.group[j],i,p.round().astype(int).tolist()))
        print(a.name,b.name,'overlap',len(hits),Counter((a.group[i],b.group[j]) for i,j in hits),'gap',len(r),sorted(r)[:4])
checkgap()
if 'debug' in args:
    m=models['head']
    for i,p in enumerate(m.p[:249]):
        if i>=190 or (i>=56 and (i-56)%11 in [5,6]):print(i,p.round())
    edge=Counter(tuple(sorted([a,b])) for f in m.f for a,b in zip(f,f[1:]+f[:1]))
    print([e for e,k in edge.items() if k==1])
if 'fall' in args:
    m=models['body']
    for j in range(29):
        h=min(j,28-j)
        row=(524+j if j<=7 else 524+j-12 if j>=21 else 556+j-8)
        print(j,' '.join(str(m.p[q].round().astype(int).tolist()) for q in [row]+[806+j+i*56 for i in range(5)]+[1086+round(j*4/7)]))

def motionCheck():
    m=models['body']
    for key,(ts,ds) in clips.items():
        if key=='idle':continue
        high=Counter();fail=Counter();worst={};pair={}
        for l in range(0,len(ts),1 if 'full' in args else 4):
            pose=coords(key,ts[l])
            pts=deformed(m,pose)
            tree=BVHTree.FromPolygons(pts.tolist(),m.f,all_triangles=True)
            samples=Counter()
            for name,n in list(models.items())+[('old',old['legs'])]:
                if name=='body':continue
                p=deformed(n,pose)
                hit=tree.overlap(BVHTree.FromPolygons(p.tolist(),n.f,all_triangles=True))
                for i,j in hit:
                    a=m.group[i]
                    if a not in ('chalk','habit'):a='shoulder' if a in ('fall','collar') else 'sleeve'
                    if name in ('legs','old') and a in ('chalk','habit'):
                        inds=m.f[i]
                        a+='-'+name
                        if 'areas' in args:pair.setdefault(a,Counter()).update([(v0//34,v0%34) for v0 in inds])
                    else:a+='-'+name
                    samples[a]+=1
            for k,c in samples.items():
                fail[k]+=1
                if c>high[k]:high[k]=c;worst[k]=round(float(ts[l]),1)
        print(key,len(ts),{k:(fail[k],high[k],worst[k]) for k in high})
        for k,v0 in pair.items():print(k,v0.most_common(10))
if 'audit' in args:motionCheck()
if 'grid' in args:
    for b in [old['body'],models['body']]:
        tr=BVHTree.FromPolygons(b.p,b.f,all_triangles=True)
        for y in range(150,-201,-25):
            print(y,[round(2000-(tr.ray_cast((x,y,2000),(0,0,-1))[-1] or 2000)) for x in range(0,201,20)])
if 'near' in args:
    n=models['head']
    for a in (models['body'],old['body']):
        ta=BVHTree.FromPolygons(a.p,a.f,all_triangles=True)
        tn=BVHTree.FromPolygons(n.p,n.f,all_triangles=True)
        print('hood',[(i,tuple(np.int32(n.p[i])),round(d,1)) for i,p in enumerate(n.p) if (d:=ta.find_nearest(p)[-1])<12][:50])
        print('collar',[(i,tuple(p.round().tolist()),round(d,1)) for i,p in enumerate(a.p) if (d:=tn.find_nearest(p)[-1])<10][:32])
        hit=ta.overlap(tn)
        print('cross',np.unique([n.f[j] for i,j in hit]))
if 'knees' in args:
    for name,t in [('run',1.5),('sit-down',37),('heavy',23),('roll',12),('climb',10)]:
        ds=coords(name,t)
        R=GL.T@ds['hips'][:3,:3]@GL
        m=models['body'];n=models['legs']
        P=deformed(m,ds)@R;Q=deformed(n,ds)@R
        hit=BVHTree.FromPolygons(P,m.f,all_triangles=True).overlap(BVHTree.FromPolygons(Q,n.f,all_triangles=True))
        print(name,t)
        print('hits',[(key, sorted(set([h for i,j in hit if m.group[i]==key for h in m.f[i]])),sorted(set([h for i,j in hit if m.group[i]==key for h in n.f[j]]))) for key in ('chalk','habit')])
        H=(ds['hips']@np.r_[GL@home['hips'],1])[:3]@GL*1000@R
        def yz(pt):return str(np.rint(pt-H).astype(int).tolist())
        for j in (2,14,18,30):
            print(j,' '.join(yz(P[row*34+j]) for row in range(8)))
        for off in (41,269):
            print('pant',' '.join(yz(Q[off+row*12:off+(row+1)*12].mean(0)) for row in [0,1,2,3,4,6,8,10]))
if 'solver' in args:
    for name,t in [('run',8),('roll',3),('roll',4),('heavy',22),('sit-down',32)]:
        ds=coords(name,t)
        R=GL.T@ds['hips'][:3,:3]@GL
        H=(ds['hips']@np.r_[GL@home['hips'],1])[:3]@GL*1000@R
        print(name)
        for z in (275,515,661,811):
            p=np.r_[GL@v(103,-172,z)*.001,1]
            print(z,{k:(np.round((ds[k]@p)[:3]@GL*1000@R-H)).astype(int).tolist() for k in ('skirtB','cape2','legR','shinR','footR','cape1','chest','head')})
if 'max' in args:
    n=models['legs']
    for name,(ts,_) in clips.items():
        if name=='idle':continue
        for t in ts[::(4 if name in ('run','roll') else 10)]:
            ds=coords(name,t)
            R=GL.T@ds['hips'][:3,:3]@GL
            B=GL.T@ds['skirtB'][:3,:3]@GL
            H=(ds['hips']@np.r_[GL@home['hips'],1])[:3]@GL*1000@R
            P=deformed(n,ds)@R-H
            id=P[:,1].argmin()
            print(name,round(t,1),P[id].round().astype(int).tolist(), 'skirtB needed',(*(np.ceil((P+v(0,120,20))@R.T@B-v(0,120,20)).min(0).astype(int).tolist()),))
if 'needed' in args:
    for key,(ts,_) in clips.items():
        if key=='idle':continue
        n=models['legs']
        P=[]
        for t in ts[::3]:
            ds=coords(key,t)
            H=np.linalg.inv(ds['skirtB'])
            P.append(deformed(n,{k:H@M for k,M in ds.items()}))
        P=np.concatenate(P)
        print(key)
        for z in (280,390,510,650,770,875):
            print(z,*[round(-P[(abs(P[:,2]-z)<70)&(abs(P[:,0]-x)<48),1].min(initial=0)) for x in range(-240,241,40)])
if 'detail' in args:
    for name,t in [('ready',10),('sit-down',37),('heavy',22),('roll',13),('run',3),('roll',4)]:
        ds=coords(name,t)
        m=models['body']
        for tag in ('legs','arms','head','old'):
            n=old['legs'] if tag=='old' else models[tag]
            P=deformed(m,ds);Q=deformed(n,ds)
            hit=BVHTree.FromPolygons(P,m.f,all_triangles=True).overlap(BVHTree.FromPolygons(Q,n.f,all_triangles=True))
            if hit:
                print(name,t,tag,len(hit),sorted(set(h for i,j in hit for h in m.f[i]))[:45], sorted(set(n.group[j] for i,j in hit)))
                if tag=='legs':
                    print(sorted(set(h for i,j in hit for h in n.f[j]))[:40])
if 'rear' in args:
    for i in range(6):
        print('rear',i,*[np.round(models['body'].p[j+i*34]).astype(int).tolist() for j in [32,9,10,11,21,22,23,33]])
if 'hits' in args:
    for name,t in [('run',8),('roll',2.5),('heavy',4),('heavy',22),('sit-down',21),('sit-down',32)]:
        ds=coords(name,t)
        m=models['body'];n=models['legs']
        P=deformed(m,ds);Q=deformed(n,ds)
        hit=BVHTree.FromPolygons(P,m.f,all_triangles=True).overlap(BVHTree.FromPolygons(Q,n.f,all_triangles=True))
        print(name,t)
        print([(tag,sorted(set(h for i,j in hit if m.group[i]==tag for h in m.f[i])),sorted(set(n.group[j] for i,j in hit if m.group[i]==tag))) for tag in set(m.group[i] for i,j in hit)])
        if name=='heavy' and t==22:
            H=np.linalg.inv(ds['hips'])
            D={b:H@U for b,U in ds.items()}
            for a in (m,n):
                pts=deformed(a,D)
                sel=sorted(set(h for i,j in hit for h in (m.f[i] if a==m else n.f[j])))
                print(a.name,[(i,np.rint(pts[i]).astype(int).tolist()) for i in sel])
if 'rim' in args:
    for q in (models['head'],models['body']):
        print(q.name)
        if q==models['head']:
            for j in range(4): print(j, ' '.join(str(q.p[230+i*29+j].round().astype(int).tolist()) for i in range(8)))
        else:
            for j in range(7):
                print(j, ' '.join(str(q.p[1122+32*j+i].round().astype(int).tolist()) for i in range(9)))
if 'neckline' in args:
    m=models['body']
    for i in range(0,6):
        print(i,*[m.p[1122+i*32+j].round().tolist() for j in range(21,28)])
    print([m.p[i].round().tolist() for i in range(1104,1115)])
if 'fit' in args:run('fit.py')
if 'inspectjoin' in args:
    for name,t in [('ready',26),('run',2),('roll',6.5),('heavy',2),('climb',10),('sit-down',20),('sit-down',38)]:
        ds=coords(name,t)
        m=models['body']
        P=deformed(m,ds)
        tree=BVHTree.FromPolygons(P,m.f,all_triangles=True)
        for k in ('head','arms'):
            n=models[k];Q=deformed(n,ds)
            hit=tree.overlap(BVHTree.FromPolygons(Q,n.f,all_triangles=True))
            if hit:
                print(name,t,Counter((m.group[i],n.group[j]) for i,j in hit))
                print('ids',sorted(set(idx for i,j in hit for idx in m.f[i]))[:75])
                print('p',sorted(set(idx for i,j in hit for idx in n.f[j]))[:75])
if 'drape' in args:run('relax.py')
