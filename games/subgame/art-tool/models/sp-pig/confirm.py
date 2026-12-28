# Re-evaluate the exported positions, palette, weights and actual sampled data.
run("contact.py")
def validate_file():
    lookup={tuple(np.round(r,2)):i for i,r in enumerate(P)}
    js=np.zeros((len(P),4),int)
    ws=np.zeros((len(P),4))
    xp=np.zeros((len(P),4));xp[:,3]=1
    fsets=[]
    uvarea=0
    for m in dst['meshes']:
        for pr in m['primitives']:
            attr=pr['attributes']
            v,j,w,st=[readacc(dst,db,attr[k]) for k in ['POSITION','JOINTS_0','WEIGHTS_0','TEXCOORD_0']]
            pos=v[:,[0,2,1]]*[1000,-1000,1000]
            ids=[]
            for r in pos:
                idx=lookup.get(tuple(np.round(r,2)))
                if idx is None:idx=int(((P-r)**2).sum(1).argmin())
                ids.append(idx)
            ids=np.array(ids);js[ids]=j;ws[ids]=w;xp[ids,:3]=v
            idx=readacc(dst,db,pr['indices']).reshape(-1,3)
            fsets.extend(ids[idx])
            a,b,c=st[idx].transpose(1,0,2)
            u,v=b-a,c-a
            uvarea+=float(abs(u[:,0]*v[:,1]-v[:,0]*u[:,1]).sum()/2)
    assert np.allclose(ws.sum(1),1)
    assert {tuple(sorted(f)) for f in fsets}=={tuple(sorted(f)) for f in F}
    assert np.max(abs(xp[:,[0,2,1]]*[1000,-1000,1000]-P))<.01
    print('atlas area',uvarea)
    limit=0;viol=[];checked=0
    for name,length in result.items():
        for frame in range(round(length*30)+1):
            mats=check_pose(name,frame,True)
            pts=np.einsum('vk,vkij,vj->vi',ws,mats[js],xp)[:,[0,2,1]]*[1000,-1000,1000]
            _,found=contacts(pts)
            for v,f,d,l in found:
                limit=max(limit,l)
                if l>20:viol.append((name,frame,v,f,round(l,2)))
            checked+=1
    print('file pose test',checked,limit,len(viol),viol[:15])
    return checked,limit,viol,uvarea
checked,limit,viol,uvarea=validate_file()
