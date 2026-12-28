def getpose():
    bpy.context.view_layer.update()
    obj=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return np.array([obj.matrix_world@v.co for v in obj.data.vertices])
def movetest():
    print('modifiers',body.modifiers[:])
    base=getpose()
    ts=co.tolist()
    for action in bpy.data.actions:
        tally=Counter(); maxcount=(0,0)
        out=[]
        for k in range(1,int(action.frame_range[1])+1):
            pose(action.name,k)
            pp=getpose()
            bvh=BVHTree.FromPolygons(pp.tolist(),ts,all_triangles=True)
            found=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(ts[i])&set(ts[j])]
            tally.update(tuple(sorted((str(lname[i]),str(lname[j])))) for i,j in found)
            maxcount=max(maxcount,(len(found),k))
            if 'details' in args:
                for i,j in found:
                    if i>j:continue
                    def pinfo(i):return '%s%s'%(lname[i],tuple(int(t) for t in np.array([verts[old[l]] for l in ts[i]]).mean(0)))
                    out.append((k,pinfo(i),pinfo(j)))
        print(action.name,maxcount,tally.most_common(12))
        if out:open('tmp/'+action.name+'.txt','w').writelines(str(l)+'\n' for l in out)
def writepic(pix,filename):
    h,w,_=pix.shape
    raw=bpy.data.images.new(filename,width=w,height=h,alpha=False)
    raw.pixels.foreach_set(np.concatenate((np.clip(pix[::-1]/255,0,1),np.ones((h,w,1))),axis=-1).astype('f').ravel())
    raw.filepath_raw=path(filename)
    raw.file_format='PNG';raw.save()
    bpy.data.images.remove(raw)
def renderframe(name,k,az,el,w,h,margin=1.12,size=None):
    if name:
        pose(name,k)
    else:arm.data.pose_position='REST'
    pp=getpose()
    a=radians(az);e=radians(el)
    D=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    R=np.array((-D).to_track_quat('-Z','Y').to_matrix())
    xp,yp,zp=(pp@R).T
    height=size or max(np.ptp(xp)*h/w,np.ptp(yp))*margin
    center=R@np.array([(xp.min()+xp.max())/2,(yp.max()+yp.min())/2,zp.mean()])
    view(c,az,el,center,height,w,h,'one')
    im=bpy.data.images.load(path('tmp/one.png'),check_existing=False)
    buf=np.empty(w*h*4,'f');im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    return buf.reshape(h,w,4)[::-1]
def add(pic,f,x,y):
    h,w=f.shape[:2]
    dest=pic[y:y+h,x:x+w]
    alpha=f[:,:,3:4]
    dest[:]=dest*(1-alpha)+alpha*f[:,:,:3]*255
if 'movescan' in args:movetest()
if 'actions' in args:
    pic=np.zeros((4*354,5*300,3),'f')+[227,225,214]
    for i,(act,k,az,el) in enumerate([('run',5,18,6),('pass',5,-28,7),('kick',5,33,4),('slide',11,33,11),('sprint',3,-48,5),('cheer',13,-12,10),('cheer',22,51,10),('idle',1,0,0),('sad',20,12,20),('draw',7,-50,4),('kick',5,-80,0),('kick',6,158,2),('slide',9,-73,5),('fall',11,40,37),('sprint',11,18,25),('run',12,145,32),('pass',6,-25,29),('sprint',12,-35,39),('cheer',18,-8,33),('idle',39,38,34)]):
        add(pic,renderframe(act,k,az,el,300,354),i%5*300,i//5*354)
    writepic(pic,'tmp/motion.png')
if 'bend' in args:
    for a,f in [('cheer',17),('sad',14),('kick',5),('slide',9),('sprint',3)]:
        pose(a,f)
        b=arm.pose.bones
        def mat(n):return b[n].matrix@b[n].bone.matrix_local.inverted()
        print(a)
        def printbone(n,p):
            m=mat(p).inverted()@mat(n)
            q=m.to_quaternion()
            print(n, round(math.degrees(q.angle)),tuple(round(i,2) for i in q.axis))
        for n,p in [('armR','chest'),('foreR','armR'),('legR','hips'),('shinR','legR'),('legL','hips'),('shinL','legL'),('head','chest')]:printbone(n,p)
if 'cross' in args:
    for name,n in [('kick',5),('sad',1),('fall',21),('slide',15)]:
        pose(name,n)
        pp=getpose()
        ts=co.tolist()
        bvh=BVHTree.FromPolygons(pp.tolist(),ts,all_triangles=True)
        found=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(ts[i])&set(ts[j])]
        print(name,len(found))
        for pair in found[:2]:
            for t in pair:
                print(lname[t])
                for j in ts[t]:
                    idx=old[j]
                    print(idx,tuple(round(float(e)) for e in verts[idx]),tuple(round(e) for e in pp[j]/unit),weights[idx])
if 'twist' in args:
    pose('cheer',17)
    points=getpose()
    chest=arm.pose.bones['chest'].matrix@arm.data.bones['chest'].matrix_local.inverted()
    rel=np.array(chest.inverted())
    trform=(np.column_stack((points,np.ones(len(points))))@rel.T)[:,:3]/unit
    for i in range(1117,1145):
        k=rev[i]
        x,y,v=verts[i]
        print(i,tuple(round(j) for j in (x,y,v)),round(weights[i].get('armR',0),2), tuple(round(j) for j in trform[k]-[78,0,496]))
if 'detail' in args:
    pic=np.zeros((600,1536,3),'f')+[226,223,217]
    for j,(a,k,az,el) in enumerate([('sad',16,8,-1),('fall',23,-40,38),('slide',15,18,28)]):
        im=renderframe(a,k,az,el,512,600)
        add(pic,im,j*512,0)
    writepic(pic,'tmp/edgecases.png')
