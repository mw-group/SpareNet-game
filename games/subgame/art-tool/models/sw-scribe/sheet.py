from publish_scribe import *
def compose(ms,anim,save):
    import bpy
    def src(path):
        im=bpy.data.images.load(os.path.abspath(path))
        im.colorspace_settings.name='Non-Color'
        pixels=np.empty(im.size[0]*im.size[1]*4,dtype='f')
        im.pixels.foreach_get(pixels)
        return pixels.reshape(im.size[1],im.size[0],4)[::-1,:,:3].astype(float)*255
    atlas=src('tmp/atlas.jpg')
    typeimg=src('lettering.png')
    blocks=[]
    def strip(a,b,bg,fg):
        blocks.append(bg+typeimg[a:b]/255*(np.array(fg)-bg))
    pale=[207,202,192];slate=[43,41,39];white=[236,234,227]
    strip(0,66,slate,white)
    def view(w,h,angle,el,center,span,bg,t=0,n='stay',d=0,ss=2):
        return render(ms,anim(n,t),atlas,w,h,angle,el,center,span,bg,d,ss)
    row=[]
    for a,w in zip([0,90,180,42],[380,430,352,438]):
        center=(0,-181 if a in (90,42) else -135,639)
        row.append(view(w,604,a,7,center,1455,pale,ss=3))
    blocks.append(np.hstack(row));strip(66,106,pale,slate)
    strip(106,144,slate,white)
    # Eye height 1.6m, horizontal distance 2.5m to the box origin.
    el=math.degrees(math.atan2(1600-629,2500-170))
    player=[view(340,466,0,el,(0,-170,629),1810,bg,d=math.hypot(2330,971)) for bg in [[0,0,0],[127,126,124],[243,240,230]]]
    face=view(580,466,8,5,(-29,-47,1057),466,[162,157,151],0,'talk',ss=3)
    blocks.append(np.hstack([*player,face]))
    poses={'stay':[0,39,56,70,90,113,133,155],'talk':[0,22,38,46,57,74,88,105],'read':[0,12,20,31,39,51,62,71],'flinch':[0,5,8,12,17,21,26,30]}
    for i,(n,ts) in enumerate(poses.items()):
        strip(144+i*38,182+i*38,[66,64,60],white)
        print('Sheet',n)
        angle=[-27,-17,-55,-42][i]
        blocks.append(np.hstack([view(200,292,angle,13,(0,-194,630),1475,[199,195,187],t,n,ss=3) for t in ts]))
    final=np.vstack(blocks)
    print('sheet',final.shape)
    save('out/sheet.png',final)
