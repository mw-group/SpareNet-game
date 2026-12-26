from export import *
charcoal=(40,39,37);paper=(231,227,219);ink=(37,34,31);slate=(179,174,166)
width,height=1600,2712
def design(p):
    def label(x,y,t,size=14,c=ink,anchor='mm'):
        p.labels.append((x,y,t,size,c,anchor))
    def bar(y,a,b,h=36):
        p.rect(0,y,width,h,charcoal)
        label(30,y+h*.5,a,16,paper,'lm')
        label(1570,y+h*.5,b,14,paper,'rm')
    def bounds(f,a,e,cut):
        R=pitch(-e)@yaw(a)
        pts=np.concatenate([m.pose(f) for m in p.ms if m.name not in (('rope',) if cut else ('rope','end'))])@R.T
        left,bot=pts[:,[0,2]].min(0);right,top=pts[:,[0,2]].max(0)
        return left,bot,right,top
    def fit(f,x,y,w,h,a,e=0,cut=True,S=None,pad=14):
        l,b,r,t=bounds(f,a,e,cut)
        s=S or min((w-2*pad)/(r-l),(h-2*pad)/(t-b))
        p.view(f,x+w/2+(r+l)*s*.5,y+h/2+(t+b)*s*.5,s,a,e,cut=cut,box=(x,y if cut else 68,x+w,y+h))
    p.rect(0,0,width,height,paper)
    p.rect(0,0,width,68,charcoal)
    label(30,35,'THE RECARVER',32,paper,'lm')
    label(1571,35,'OFFICE OF MEASURES       /       HANGING STONEMASON                1.70 m',16,paper,'rm')
    p.rect(0,68,width,628,(207,202,193))
    f=idle(0)
    for x,w,a,txt in [(0,378,0,'F R O N T'),(378,472,90,'P R O F I L E'),(850,384,180,'B A C K'),(1234,366,-38,'T H R E E   Q U A R T E R S')]:
        fit(f,x,84,w,569,a,0,False,323)
        label(x+w*.5,669,txt,14)
    # The top of the full 6 m line is outside the frame. Clip its
    # rendered triangles only, keeping a fixed repeat length on the line.
    bar(696,'HANGING     /     BLACK WALL','HANGING     /     PALE WALL')
    label(800,714,'AFTER THE CUT',15,paper)
    black=(0,0,0)
    pale=(244,242,236)
    for x0,ground,txt in [(0,black,paper),(1000,pale,ink)]:
        p.rect(x0,732,600,504,ground)
        for offset,dist in [(190,5),(458,9)]:
            x=x0+offset
            p.view(f,x,995,900/dist,origin=(0,.24,.545),box=(x0,732,x0+600,1198),persp=dist)
            label(x,1207,str(dist)+' m',18,txt)
    p.rect(600,732,400,504,slate)
    p.view(idle2(26),800,984,821,173,0,origin=(0,-.1,.705),cut=True,box=(600,732,1000,1236))
    bar(1236,'FRONT     /     VALUE STUDY','3 m     +     10 m                 44% OF THE SCALE ABOVE')
    for i,color in enumerate([black,(124,123,121),pale]):
        x0=[0,533,1067][i]
        p.rect(x0,1272,534,345,color)
        for j,dist in enumerate((3,10)):
            x=x0+([193,411][j])
            p.view(f,x,1411,396/dist,origin=(0,.24,.545),box=(x0,1272,x0+533,1570),persp=dist)
            label(x,1591,str(dist)+' m',16,paper if i<2 else ink)
    bar(1617,'RANGE OF MOTION','TOOL REACH     /     BODY CONTACT')
    p.rect(0,1653,width,365,slate)
    for i,(a,e,title) in enumerate([(-39,3,'OVERHEAD'),(68,4,'REACH BELOW'),(-64,21,'PRONE'),(43,4,'KNEEL')]):
        fit(trial(i),i*400,1653,400,325,a,e)
        label(i*400+200,1991,title,15)
    for i,(name,fn,txt,a,e) in enumerate([('idle',idle,'HANGING',-18,7),('idle2',idle2,'ON THE FLOOR',-23,4),('walk2',walk2,'LIMP     /     2 m/s',-47,4)]):
        y=2018+i*231
        bar(y,name+'       /       '+txt,str(lengths[name])+' FRAMES       /       30 FPS')
        p.rect(0,y+36,width,195,[(218,214,205),(185,181,173),(218,214,205)][i])
        poses=[fn(round(j*lengths[name]/10)) for j in range(10)]
        sizes=np.array([bounds(f,a,e,i>0) for f in poses])
        s=min(151/(sizes[:,2]-sizes[:,0]).max(),173/(sizes[:,3]-sizes[:,1]).max())
        for j,(f,dim) in enumerate(zip(poses,sizes)):
            x=j*160
            left,bottom,right,top=dim
            base=y+211 if i>0 else y+211+s*sizes[:,1].min()
            p.view(f,x+80+(right+left)*.5*s,base,s,a,e,cut=i>0,box=(x,y+36,x+160,y+220))
            label(x+15,y+218,'%.2d'%round(j*lengths[name]/10),11,(87,83,75))
    p.rect(0,height-2,1600,2,charcoal)
if __name__=='__main__':
    from proof import Proof,prepare,authored_pose
    if '--final' in sys.argv:
        from verify_repaint import verify
        from inspect_asset import check
        ms=authored_pose()
        path='out/sw-recarver.glb'
        verify(path)
        check(ms,path)
        target='out/sheet.png'
    else:
        ms=prepare()
        path='tmp/repaint.glb'
        write(ms,path)
        target='tmp/sheet.png'
    p=Proof(ms,width,height,3,asset=path)
    design(p)
    p.save(target)
