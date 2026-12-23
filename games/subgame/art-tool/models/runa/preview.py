def views():
    cam=camera()
    rows=[]
    for poses in [[('idle',1,a) for a in [0,-90,180,34]],[(None,1,0),('talk',9,-23),('wave',8,0),('wave',22,134)]]:
        pp=[]
        for act,f,a in poses:
            rig.action(arm,act,f)
            pp.append(still(cam,440,655,(0,0,.741),-5,1.66 if act else 1.82,a,.063))
        rows.append(np.concatenate(pp,1))
    paint.savepic(np.concatenate(rows),'tmp/views.png')
    rig.action(arm,None,1)
def animationtest(o,arm):
    deps=bpy.context.evaluated_depsgraph_get()
    for act in bpy.data.actions:
        total=Counter()
        for f in range(1,round(act.frame_range[1])+1):
            rig.action(arm,act.name,f)
            v=[v.co.copy() for v in o.evaluated_get(deps).data.vertices]
            hits=hit(v)
            for i,j in hits:total[s.T[i],s.T[j]]+=1
        print(act.name,total)
        assert not total
    rig.action(arm,None,1)
def posecloud():
    deps=bpy.context.evaluated_depsgraph_get()
    poses=[]
    for a,seq in [(None,[1]),("idle",[23,74]),("talk",range(1,67,3)),("wave",[6])]:
        for f in seq:
            rig.action(arm,a,f)
            v=np.array([v.co[:] for v in o.evaluated_get(deps).data.vertices])
            poses.append(v*1000)
    np.savez('tmp/poses.npz',pose=poses,f=s.F,t=s.T)
    rig.action(arm,None,1)
def stresses():
    deps=bpy.context.evaluated_depsgraph_get()
    a,b=np.array([e.vertices[:] for e in o.data.edges]).T
    p=np.array(s.P)
    length=np.linalg.norm(p[a]-p[b],axis=1)
    for act in bpy.data.actions:
        mn=np.full(len(a),1e6);mx=np.zeros_like(mn)
        bad=set();n=0
        for f in range(1,round(act.frame_range[1])+1):
            rig.action(arm,act.name,f)
            v=np.array([v.co[:] for v in o.evaluated_get(deps).data.vertices])*1000
            r=np.linalg.norm(v[a]-v[b],axis=1)/length
            m=r*length
            mn=np.minimum(r,mn);mx=np.maximum(r,mx)
            hits=hit(v)
            n+=len(hits);bad.update(hits)
        print(act.name,'hits',n,len(bad))
        for i,j in sorted(bad)[:10]:print(s.T[i],s.F[i],s.T[j],s.F[j])
        for q in list(np.argsort(mn)[:5])+list(np.argsort(-mx)[:5]):
            print(a[q],b[q],p[a[q]].round(),p[b[q]].round(),round(mn[q],2),round(mx[q],2))
    rig.action(arm,None,1)
def detail():
    cam=camera()
    pp=[]
    for k,(mid,angles) in enumerate([((.29,-.135,.519),[0,70,145]),((-.3,-.135,.506),[0,-70,-140]),((0,-.069,1.201),[0,45,90])]):
        rig.action(arm,'idle',15)
        pp.append(np.concatenate([still(cam,478,425,mid,1.7 if k==2 else -.9,.72 if k==2 else .28,a,.14 if k!=2 else 0) for a in angles],1))
    paint.savepic(np.concatenate(pp),'tmp/close.png')
    rig.action(arm,None,1)
def distance():
    cam=camera()
    rig.action(arm,'idle',14)
    mat=o.data.materials[0]
    tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    im=tex.image
    pp=[np.concatenate([still(cam,570,508,(0,-.146,1.17),1.7,.702,a) for a in [0,-45,-90]],1)]
    small=im.copy();small.scale(512,512);tex.image=small
    pp.append(np.concatenate([still(cam,570,585,(0,-.05,.815),d,d*1.009,a,.093) for d,a in [(2,5),(3,-50),(20,0)]],1))
    paint.savepic(np.concatenate(pp),'tmp/distance.png')
    tex.image=im
    rig.action(arm,None,1)
