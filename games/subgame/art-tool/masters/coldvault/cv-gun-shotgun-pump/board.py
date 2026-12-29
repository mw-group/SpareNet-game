# Keep the same field plate typography as the rest of the equipment set.
def station(w,h):
    # The courtyard is only used on the contact sheet. It is outside the GLBs.
    im=bpy.data.images.load(os.path.abspath('art/courtyard.png'))
    im.colorspace_settings.name='Non-Color'
    im.scale(w,h)
    ar=np.empty((h,w,4),'f')
    im.pixels.foreach_get(ar.ravel())
    bpy.data.images.remove(im)
    frame=ar[::-1,:,:3]*255
    for i in range(3):
        for ax in (0,1):
            a=frame.swapaxes(0,ax)
            t=np.cumsum(np.pad(a,((3,2),(0,0),(0,0)),mode='edge'),axis=0)
            frame=((t[5:]-t[:-5])*.2).swapaxes(0,ax)
    return mix(frame,[171,165,151],.22)
def resolve(pic):
    h,w,_=pic.shape
    pix=pic.copy()
    pix[:,:,:3]*=pic[:,:,3:]
    v=pix.reshape(h//2,2,w//2,2,4).mean((1,3))
    v[:,:,:3]/=np.maximum(.0001,v[:,:,3:])
    return v
def sheet():
    for ob,*_ in arms:ob.hide_render=True
    W,H=1600,3640
    scn.cycles.samples=7
    dark=[28,34,35];light=[227,223,211];accent=[228,147,66];gray=[83,90,87]
    board=np.full((H,W,3),dark,dtype='float32')
    labels=[]
    def tag(x,y,s,label,color=light,align='left',bold=False):
        labels.append((x,y,s,label,color,align,bold))
    def rect(x,y,w,h,c):board[y:y+h,x:x+w]=c
    rect(40,29,6,82,accent)
    tag(65,78,60,'CANYON STATION',bold=True)
    tag(70,111,16,'E Q U I P M E N T     /     P U M P   S H O T G U N',accent)
    tag(1555,61,25,'FIELD STUDIES    02',align='right')
    tag(1555,103,16,'2 MODELS      /      1 ATLAS      /      4096 PX',[179,181,168],'right')
    for k,(objects,title,sub) in enumerate([(vm,'vm-shotgun-pump','FIRST PERSON'),(wm,'w-shotgun-pump','WORLD')]):
        top=141+511*k
        bg=[226,223,213]
        rect(0,top,W,511,bg)
        rect(42,top+20,39,26,dark)
        tag(61,top+40,16,'0'+str(k+1),light,'center')
        tag(95,top+41,30,title,dark,bold=True)
        n=sum(len(p.me.polygons) for p in objects)
        tag(1554,top+40,16,sub+'     /     '+format(n,',')+' TRIANGLES',gray,'right')
        rect(41,top+62,1517,1,[161,161,150])
        for x in [45,800,1554]:
            rect(x,top+56,1,13,gray);rect(x-6,top+62,13,1,gray)
        angles=[(-1,-.065,.016),(1,.34,.17)] if not k else [(-1,-.35,.072),(1,.045,.018)]
        for row in range(2):
            studio(row==0,17 if not row else 6)
            yy=top+89+row*222
            bg=[226,223,213] if row==0 else [207,206,196]
            if row:rect(0,yy-29,W,229,bg)
            tag(45,yy-5,13,'BASE COLOUR ONLY' if row else 'SOFT LIGHT     /     ALL MAPS',gray)
            for j,ang in enumerate(angles):
                x=40+768*j
                v=resolve(ortho(objects,1504,384,ang,1.047 if j==k else 1.008,(0,.179,-.019)))
                board[yy:yy+192,x:x+752]=comp(v,bg)
    studio(True,20)
    tag(40,1222,31,'DETAILS',bold=True)
    tag(1554,1220,16,'BREECH      /      WALNUT      /      CANVAS & BRASS',light,'right')
    for j,(ang,sz,tar) in enumerate([((-.84,-.7,.40),.214,(0,.096,.035)),((-1,.46,.21),.226,(0,.397,.028)),((1,-.56,-.36),.165,(.012,-.187,-.017))]):
        x=40+512*j
        board[1254:1606,x:x+496]=comp(resolve(ortho(vm,992,704,ang,sz,tar)),[125,129,127])
    tag(40,1675,34,'PLAYER VIEW',bold=True)
    tag(1555,1673,16,'POLICE      /      65° VERTICAL      /      16:9      /      30 FPS',light,'right')
    studio(True,12)
    backdrop=station(752,423)
    scenes=[('idle',38,'Idle'),('run',8,'Run'),('fire',2,'Fire   /   Recoil'),('aim-idle',30,'Aim'),
            ('reload-start',7,'Reload   /   Release'),('reload-shell',5,'Reload   /   Feed'),('reload-end',9,'Reload   /   Return'),('look',65,'Look')]
    for i,(act,f,label) in enumerate(scenes):
        x=40+768*(i%2);y=1711+479*(i//2)
        animate(act,f)
        pic=resolve(firstperson(1504,846))
        board[y:y+423,x:x+752]=comp(pic,backdrop)
        tag(x,y+449,16,format(i+1,'02d'),accent)
        tag(x+36,y+450,21,label)
        tag(x+751,y+448,15,'F  '+format(f,'02d'),[171,176,165],'right')
    saveimage('tmp/layout.png',board)
    buf=imbuf.load(os.path.abspath('tmp/layout.png'))
    with blf.bind_imbuf(0,buf):
        for x,y,s,label,color,align,bold in labels:
            blf.size(0,s)
            width=blf.dimensions(0,label)[0]
            if align=='right':x-=width
            if align=='center':x-=width*.5
            blf.color(0,*[ch/255 for ch in color],1)
            for xx,yy in ([(0,0),(1,0),(0,1),(1,1)] if bold else [(0,0)]):
                blf.position(0,round(x)+xx,H-y+yy,0);blf.draw_buffer(0,label)
    imbuf.write(buf,filepath=os.path.abspath('out/sheet.png'))
    buf.free()
