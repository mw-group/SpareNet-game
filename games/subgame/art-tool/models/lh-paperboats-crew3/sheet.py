import blf,imbuf
ink=np.array([34,49,69])/255.
sea=np.array([68,103,101])/255.
def placetext(pic,txt,font,x,y,color,spacing=0,align='center'):
    blf.size(0,font)
    blf.color(0,*color,1)
    size=sum(blf.dimensions(0,c)[0] for c in txt)+(len(txt)-1)*spacing
    x-=size*{'left':0,'center':.5,'right':1}[align]
    with blf.bind_imbuf(0,pic):
        for letter in txt:
            blf.position(0,round(x),pic.size[1]-y,0)
            blf.draw_buffer(0,letter)
            x+=blf.dimensions(0,letter)[0]+spacing
def badge(im,x,y):
    Y,X=np.mgrid[:42,:78]
    reg=im[y:y+42,x:x+78]
    for coords,rgb in [([(12,24),(40,1),(34,24)],'ffbd58'), ([(34,24),(40,1),(53,24)],'f27b3f'), ([(2,23),(74,23),(58,40),(18,40)],'d6422a')]:
        mask=np.zeros(X.shape)
        for dx in (.125,.375,.625,.875):
            for dy in (.125,.375,.625,.875):
                ok=True
                for j,(x0,y0) in enumerate(coords):
                    x1,y1=coords[j-1]
                    ok=ok&((X+dx-x0)*(y1-y0)-(Y+dy-y0)*(x1-x0)>=0)
                mask+=ok*.0625
        reg[:]=reg[:]*(1-mask[:,:,None])+(np.array(list(bytes.fromhex(rgb)))/255.)*mask[:,:,None]
def sheet():
    h,w=1730,1600
    page=np.ones((h,w,3),dtype='f')*(np.array([250,246,236])/255)
    page[1120:]=np.array([220,236,232])/255
    page[728:730,48:-48]=np.array([226,221,210])/255
    badge(page,46,25)
    def draw(x,y,w,h,az,el,pose=None,fit=.94):
        im=shoot(w,h,az,el,pose=pose,margin=fit)
        area=page[y:y+h,x:x+w]
        area[:]=area*(1-im[:,:,3:])+im[:,:,:3]*im[:,:,3:]
    draw(41,60,1518,651,45,13,('wait',22),fit=.972)
    draw(32,762,626,282,0,0,fit=.975)
    draw(668,747,264,301,90,0,fit=.977)
    draw(942,762,626,282,180,14,fit=.975)
    poses=[('row',10,148,39),('glanceL',17,-34,16),('left',9,196,37),
           ('cheer',13,-25,6),('hit',12,41,21),('wait',69,-21,7)]
    for j,(clip,frame,az,el) in enumerate(poses):
        draw(30+j%3*520,1133+j//3*295,500,238,az,el,(clip,frame),.93)
    savepic(page,'tmp/mount.png')
    sheet=imbuf.load(os.path.abspath('tmp/mount.png'))
    placetext(sheet,'PAPERBOATS',26,141,56,ink,3.5,'left')
    placetext(sheet,'INCHWORM   /   CREW 3',20,1548,55,sea,2.8,'right')
    for txt,x in [('FRONT',345),('PROFILE',800),('BACK',1255)]:
        placetext(sheet,txt,18,x,1074,sea,2.8)
    for j,(clip,_,_,_) in enumerate(poses):
        placetext(sheet,clip,21,280+520*(j%3),1399+(j//3)*295,ink,1)
    imbuf.write(sheet,filepath=os.path.abspath('out/sheet.png'))
def distance():
    cam.data.type='PERSP'
    cam.data.lens=42
    # 16:9 camera, 60, 45 and 30 degree elevations relative to deck
    im=[]
    for az,el,d,pose in [(160,40,4,('row',10)),(204,46,6,('row',25)),(178,32,8,('wait',32))]:
        view=shoot(896,504,az,el,1,(0,-.4,.43),pose,distance=d)
        im.append(view[:,:,:3]*view[:,:,3:]+np.array((.27,.60,.61))*(1-view[:,:,3:]))
    savepic(np.vstack(im),'distance.png')
    cam.data.type='ORTHO'
sheet()
distance()
