def audit():
    from collections import defaultdict
    m=allm[0]
    def group(i):
        w=m.W[i]
        return max(w,key=w.get)
    for name,d in [("rest",0),*lengths.items()]:
        collisions=Counter()
        counts=[]
        limits=defaultdict(list)
        close=[]
        for t in range(0,d+1):
            f=anim(name,t) if d else None
            p=moving(m,f) if d else m.rest[:,:3]@publish.per*1000
            tr=BVHTree.FromPolygons(p.tolist(),m.faces.tolist(),all_triangles=True)
            hits=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(m.faces[i])&set(m.faces[j])]
            for i,j in hits:
                tag=tuple(sorted((m.tris[i],m.tris[j])))
                collisions[tag]+=1
                limits[tag].append(t)
            counts.append(len(hits))
            if t==0:
                nn=np.zeros_like(p);q=p[m.faces]
                face_normals=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
                face_normals/=np.maximum(1e-10,np.linalg.norm(face_normals,axis=1)[:,None])
                for j in range(3):np.add.at(nn,m.faces[:,j],face_normals)
                nn/=np.maximum(1e-10,np.linalg.norm(nn,axis=1)[:,None])
                near=[set() for _ in p]
                for a,b,c in m.faces:
                    near[a].update([b,c]);near[b].update([a,c]);near[c].update([a,b])
                for ii,co in enumerate(p):
                    for a,n,i,dist in tr.find_nearest_range(co,6):
                        if ii in m.faces[i] or nn[ii]@n<.65 or near[ii]&set(m.faces[i]):continue
                        close.append((ii,m.faces[i].tolist(),round(dist,1)))
                print(name,'tight',len(close),close[:12])
            if name=='rest' or name=='pull' and t in (19,30) or name=='flinch' and t==7:
                print(name,t,'hits',[(m.faces[i].tolist(),m.faces[j].tolist()) for i,j in hits][:18])
            if name=='talk' and t==0:
                for j in (1,2):
                    r=allm[j];pp=moving(r,f)
                    hit=tr.overlap(BVHTree.FromPolygons(pp.tolist(),r.faces.tolist(),all_triangles=True))
                    print(r.name,'contact',[(i,p[i].astype(int).tolist()) for i in sorted(set(v for a,b in hit for v in m.faces[a]))])
                    if j==1:
                        for s in [-1,1]:
                            print(s,sorted([(round(tr.find_nearest(vv)[3],1),i,vv.round().astype(int).tolist()) for i,vv in enumerate(pp[:320]) if vv[2]>550 and s*vv[0]>0])[:5])
        print(name,'frames',sum(x>0 for x in counts),'max',max(counts),[(k,min(v),max(v),len(v)) for k,v in limits.items()])
audit()
def grip_test():
    m,c,l=allm[:3]
    for name,d in lengths.items():
        rows=[]
        for t in range(d+1):
            f=anim(name,t)
            pm=moving(m,f)
            pc=moving(c,f)
            pl=moving(l,f)
            di=[]
            for side in 'LR':
                hand=[i for i,n in enumerate(m.tris) if n in ['hand'+side,'fingers'+side]]
                pp=pc if (side=='R' or name=='pull') else pl
                ff=c.faces[((c.faces>=320)&(c.faces<356)).all(1)] if pp is pc else l.faces
                tr=BVHTree.FromPolygons(pp.tolist(),ff.tolist(),all_triangles=True)
                h=BVHTree.FromPolygons(pm.tolist(),m.faces[hand].tolist(),all_triangles=True)
                distance=min(tr.find_nearest(pm[i])[3] for i in set(m.faces[hand].flatten()))
                di.append(-len(h.overlap(tr)) if h.overlap(tr) else round(distance,1))
            rows.append(di)
            if min(di)<0:print('overlap',name,t,di,corrections.get((name,t),{}))
        vals=np.array(rows)
        print(name,'grips',vals.min(0),vals.max(0),vals[::6].tolist())
grip_test()
m=allm[0];c=allm[1]
f=anim('talk',0)
geo=moving(m,f)
tr=BVHTree.FromPolygons(geo.tolist(),m.faces.tolist(),all_triangles=True)
coilgeo=moving(c,f)
coiltr=BVHTree.FromPolygons(coilgeo.tolist(),[list(face) for face in c.faces.tolist() if max(face)<320],all_triangles=True)
for i in range(356,380):
    tree=coiltr if (i-356)%12<4 else tr
    a,n,j,d=tree.find_nearest(coilgeo[i])
    print(i,'gap',round(d,2),coilgeo[i].round().astype(int),np.array(a).round().astype(int))
for n in lengths:
    poses=[anim(n,t) for t in range(lengths[n]+1)]
    for bone in ('gripR','gripL','foreL','handR','handL','head'):
        vec=np.stack([pose[bone][0] for pose in poses])
        acc=np.linalg.norm(np.diff(vec,n=2,axis=0),axis=1)
        i=acc.argmax()
        print('acc',n,bone,i,round(acc[i],2),vec[i:i+3].round().astype(int).tolist())
    contact=Counter()
    for i,f in enumerate(poses):
        trs=[BVHTree.FromPolygons(moving(mm,f).tolist(),mm.faces.tolist(),all_triangles=True) for mm in allm[:3]]
        selfhits=[(a,b) for a,b in trs[1].overlap(trs[1]) if a<b and not set(c.faces[a])&set(c.faces[b])]
        if selfhits:print('cord',n,i,len(selfhits),c.faces[selfhits[0][0]],c.faces[selfhits[0][1]])
        contact['coil_cross']+=len(selfhits)
        if trs[0].overlap(trs[1]) or trs[0].overlap(trs[2]) or n=='pull' and trs[1].overlap(trs[2]):
            print('errors',n,i,[(m.tris[a],m.faces[a].tolist(),c.faces[b].tolist()) for a,b in trs[0].overlap(trs[1])][:1],len(trs[0].overlap(trs[2])),len(trs[1].overlap(trs[2])))
        for a,b in trs[0].overlap(trs[1]):contact[(m.tris[a],c.tris[b])]+=1
        for a,b in trs[0].overlap(trs[2]):contact[(m.tris[a],'line')]+=1
        contact['end_join']+=len(trs[1].overlap(trs[2]))
    print(n,'all contacts',contact)
        # placeholder
# Closest contact in either direction. A knuckle can touch the middle of a rope face.
for t in range(9,59):
    f=anim('pull',t)
    pm=moving(m,f);pc=moving(c,f)
    hand=[i for i,n in enumerate(m.tris) if n in ('handL','fingersL')]
    tr=BVHTree.FromPolygons(pm.tolist(),m.faces[hand].tolist(),all_triangles=True)
    cord=BVHTree.FromPolygons(pc.tolist(),c.faces[((c.faces>=320)&(c.faces<356)).all(1)].tolist(),all_triangles=True)
    d=min(min(tr.find_nearest(v)[3] for v in pc[320:356]),min(cord.find_nearest(pm[j])[3] for j in set(m.faces[hand].flatten())))
    if d>3:print('grip distance',t,round(d,2),corrections['pull',t]['gripL'])
