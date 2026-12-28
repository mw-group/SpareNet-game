# Correct locally after the curved edges have been evaluated. Keep the
# correction small and average it with the adjacent rings to prevent creases.
def contacts():
    order=[b.name for b in rig.data.bones]
    focus={'carry':[17,19,20,21,49,52,54,56,59],'up':range(9,16),'dizzy':[16,18,19,20,21,44,46,48,49,50,51],'glad':list(range(15,20))+list(range(26,32))+[39,40,41],'dodge':range(5,14),'hit':[1,2,9,10],'knead':range(5,20),'run':range(3,16),'walk':range(5,23),'sad':range(64,73),'sad-2':[45,48,52,58,60,62,64,65],'idle':[30,31,32,33,34],'fall-back':[14,15,16,17],'slide':[19,22,23,24,25,26]}
    focus.update({'fall-back':range(2,19),'glad':range(14,46),'dizzy':range(8,55),'up':range(7,21)})
    matrices=[]
    for n,fs in focus.items():
        for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
        rig.animation_data.action=acts[n]
        for f in fs:
            sc.frame_set(f)
            m=np.array([(b.matrix@b.bone.matrix_local.inverted()) for b in rig.pose.bones])[:,:3,:];m[:,:,3]*=1000
            matrices.append(m)
    ma=np.array(matrices)
    base=np.array([[w.get(n,0.) for n in order] for w in W]);modified=base.copy()
    mask=base>0
    link=np.vstack((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]))
    degree=np.bincount(link[:,0])
    tags=[set() for i in P]
    for f,t in zip(F,labels):
        for i in f:tags[i].add(t)
    def smooth(q):
        v=np.zeros_like(q);np.add.at(v,link[:,0],q[link[:,1]])
        return v/degree[:,None]
    geo=np.column_stack((P,np.ones(len(P))))
    mobile=np.array([0 if 'face' in g else .3 if g&{'tongue','scarf','mane'} else 1. for g in tags])
    counts={}
    for it in range(23):
        M=(modified@ma.reshape(len(ma),len(order),12)).reshape(len(ma),len(P),3,4)
        mesh=np.einsum('fvij,vj->fvi',M,geo)
        updates=[]
        for fr in range(len(ma)):
            if it%4!=0 and not counts.get(fr):continue
            result=depth(mesh[fr],13,True)
            counts[fr]=len(result)
            for dist,i,j,v in result:
                wt=mobile[i]+np.mean(mobile[F[j]])
                if wt<.01:continue
                correction=v*min(19,dist-8)/wt
                updates.append((fr,i,correction))
                for k in F[j]:updates.append((fr,k,-correction))
        if not updates:break
        print('Contact pass',it,len(updates))
        fr,k,d=zip(*updates);fr=np.array(fr);k=np.array(k);d=np.array(d)*mobile[k,None]
        cnt=np.maximum(1,np.bincount(k,minlength=len(P)))[:,None]
        # local linearisation of each bone's influence
        a=np.einsum('vbij,vj->vbi',ma[fr],geo[k])-mesh[fr,k][:,None,:]
        a=a*mask[k,:,None]
        grad=np.einsum('vbi,vi->vb',a,d)/((a*a).sum((1,2))+24000)[:,None]
        delta=np.zeros_like(base);np.add.at(delta,k,grad);delta/=cnt
        delta=.67*delta+.33*smooth(delta)
        q=modified-base+delta
        q=(q*.77+.21*smooth(q))*mask
        q-=q.sum(axis=1)[:,None]*base
        modified=np.clip(base+q,np.maximum(base-.055,0),base+.055)
        modified/=modified.sum(axis=1)[:,None]
        r=np.einsum('vij,vi->vj',M[fr,k,:,:3],d)
        strain=np.zeros_like(P);np.add.at(strain,k,r);strain/=cnt
        dp=geo[:,:3]-P+.41*strain
        dp=.65*dp+.34*smooth(dp)
        dp[:,2]*=np.clip(P[:,2]/33,0,1)
        dp*=np.minimum(1,9*mobile/np.maximum(np.linalg.norm(dp,axis=1),.01))[:,None]
        geo[:,:3]=P+dp
    P[:]=geo[:,:3]
    for i,b in enumerate(modified):
        W[i]=tw(dict(zip(order,b)),1)
contacts()
bm=bmesh.new()
vlist=[bm.verts.new(p*.001) for p in P]
for f in F:bm.faces.new(tuple(vlist[i] for i in f))
bm.normal_update()
N=np.array([p.normal[:] for p in vlist]);bm.free()
