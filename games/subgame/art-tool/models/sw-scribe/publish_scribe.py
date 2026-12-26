from meshwork import *
def render(ms,frame,atlas,w,h,az=0,el=0,center=(0,-140,625),span=1400,bg=187,dist=0,ss=1):
    w*=ss;h*=ss
    A=rx(el)@rz(-az)
    pix=np.full((h,w,3),bg,dtype=float)
    depth=np.full((h,w),1e8)
    for m in ms:
        v=(m.posed(frame)-center)@A.T
        d=v[:,1]
        q=1/(1+d/dist) if dist else np.ones_like(d)
        xy=v[:,[0,2]]*[1,-1]*(h/span)*q[:,None]+[w*.5-.5,h*.5-.5]
        for tri,st in zip(m.T,m.UV):
            res=bary(xy[tri],w,h)
            if res is None:continue
            j,i,weight=res
            if len(i)==0:continue
            if dist:
                weight*=q[tri]
                weight/=weight.sum(1)[:,None]
            z=weight@d[tri]
            keep=z<depth[j,i]
            if not keep.any():continue
            j=j[keep];i=i[keep]
            depth[j,i]=z[keep]
            uv=weight[keep]@st-.5
            x,y=uv.astype(int).T
            u,v=(uv-np.floor(uv)).T[:,:,None]
            pix[j,i]=(1-v)*((1-u)*atlas[y,x]+u*atlas[y,x+1])+v*((1-u)*atlas[y+1,x]+u*atlas[y+1,x+1])
    return pix.reshape(h//ss,ss,w//ss,ss,3).mean((1,3))
def deliver(ms,atlas,save,args):
    from glb import write_glb,decode
    write_glb(ms); gm,anim=decode()
    for name,t in [("talk",0),("stay",83),("read",39),("flinch",10)]:
        pal=anim(name,t);p=pose(name,t);print("reimport",name,np.max(abs(pal-np.array([p[n] for n in names]))))
    from test_geo import examine
    if "test" in args:
        from checks import verify
        verify(ms,gm,anim);return
    if "rest" in args:
        save("tmp/rest.png",np.hstack([render(gm,np.tile(np.eye(4),(len(names),1,1)),atlas,620,810,a,0,center=(0,-50,911),span=2030,ss=2) for a in [0,68]]));return
    if "preview" not in args and "sweep" not in args:
        from sheet import compose
        compose(gm,anim,save);return
    if "sweep" in args:
        from test_geo import sweep,tight
        tight(ms);tight(ms,False)
        from test_geo import contact_detail
        contact_detail(ms)
        sweep(ms);return
    for name,t in [("talk",0),("stay",0),("read",40),("flinch",9),("rest",0)]:examine(ms,name,pose(name,t) if name!="rest" else None)
    q=[render(ms,pose('stay'),atlas,420,720,a,6,ss=2) for a in [0,90,180,-41]]
    q2=[render(ms,pose(n,t),atlas,390,440,a,18,center=(0,-226,773),span=805,bg=12,ss=2) for n,t,a in [("stay",69,0),("talk",52,-15),("read",41,0),("read",46,75),("flinch",10,5),("talk",0,25),("stay",0,-18),("read",13,50)]]
    save("tmp/arms.png",np.vstack([np.hstack(q2[:4]),np.hstack(q2[4:])]))
    save('tmp/look.png',np.hstack(q))
    save('tmp/close.png',np.hstack([render(ms,base,atlas,560,640,a,6,center=(-20,-50,951),span=675,ss=2) for a in (0,-65)]))
