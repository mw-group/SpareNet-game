# Coordinates are in pixels from upper left. UV islands get 4+ pixels of
# edge bleed all the way round, including the edges of the sheet.
def readrgb(f,alpha=False):
    im=bpy.data.images.load(str(root/f),check_existing=False)
    w,h=im.size
    a=np.empty(w*h*4,'f')
    im.pixels.foreach_get(a)
    a=a.reshape(h,w,4)[::-1,:,:4 if alpha else 3].copy()*255.
    bpy.data.images.remove(im)
    return a
def saveimg(a,f):
    h,w=a.shape[:2]
    im=bpy.data.images.new('print',width=w,height=h,alpha=False)
    t=np.ones((h,w,4),'f')
    t[:,:,:3]=a[::-1,:,:3]/255.
    im.pixels.foreach_set(t.ravel())
    im.file_format='JPEG' if f.endswith('.jpg') else 'PNG'
    im.filepath_raw=str(root/f)
    im.save(quality=97)
    bpy.data.images.remove(im)
def scale(a,w,h):
    # antialias, then sample at pixel centres
    while a.shape[0]>=h*2:
        l=a.shape[0]//2*2
        a=(a[:l:2]+a[1:l:2])*.5
    while a.shape[1]>=w*2:
        l=a.shape[1]//2*2
        a=(a[:,:l:2]+a[:,1:l:2])*.5
    for n in (w,h):
        q=np.maximum(0,(np.arange(n)+.5)*a.shape[1]/n-.5)
        i=q.astype(int)
        a=(a[:,i]+(q-i)[None,:,None]*(a[:,np.minimum(i+1,a.shape[1]-1)]-a[:,i])).transpose(1,0,2).astype('f')
    return a
def tone(a,bias=0,gain=1):
    v=(a.mean(2)-118)*gain+118+bias
    return (np.clip(v,27,217)[:,:,None]*[1.027,1,.963]).astype('f')
def crop(a,box,w,h,bias=0,gain=1):
    x,y,r,b=box
    return tone(scale(a[y:b,x:r],w,h),bias,gain)
atlas=np.full((1024,1024,3),78,'f')
used=np.zeros((1024,1024),bool)
trims={}
def put(name,x,y,a):
    h,w=a.shape[:2]
    s=np.s_[y-4:y+h+4,x-4:x+w+4]
    assert not used[s].any(),name
    atlas[s]=np.pad(a,((4,4),(4,4),(0,0)),mode='edge')
    used[s]=True
    trims[name]=[x+.5,y+.5,x+w-.5,y+h-.5]
def grade(a,k):
    return 26+(a-26)*np.asarray(k)[...,None]
def strips(a,wh,src,dst,bias=0,gain=1):
    return np.concatenate([crop(a,(l,t,r,b),wh,h,bias,gain) for (l,t,r,b),h in zip(src,dst)])
def assemble():
    C,W,F,I,S=[readrgb('paint/'+k+'.png') for k in ('concept','timber','fibre','metal','stone')]
    # continuous warp of the turnaround to put the balance axle exactly at z=4
    gy=[38,113,159,235,545,569,610,736,782,909,958,993]
    hy=[0,112,145,207,393,407,432,491,518,574,601,624]
    door=strips(C,312,[(107,a,611,b) for a,b in zip(gy,gy[1:])],np.diff(hy),31,1.025)
    first=(door[:66].mean(2)<180).argmax(0)
    door[:66]=door[np.maximum(np.arange(66)[:,None],first),np.arange(312)]
    # preserve the black hinge shadows
    door=grade(door,np.interp(np.arange(624),[0,110,150,300,424,550,623],[1.09,1.02,1,1.05,1.00,.96,.7])[:,None])
    put('front',4,4,door)
    back=crop(C,(957,159,1454,550),312,248,33,1.025)
    put('back',4,638,back)
    # floor: a quadrant. A field of slabs with alternating joints, an
    # annulus of brush-worn lead in the corner. Frame uses separate trims.
    x,y=np.meshgrid(np.arange(400)+.5,np.arange(400)+.5)
    def slab(clip,w,h,b):return crop(S,clip,w,h,b,1.13)
    flag=np.vstack([slab((0,0,1536,694),400,180,-20),
                    slab((0,685,1536,1024),400,94,-25)[:,::-1],
                    slab((0,345,1536,690),400,126,-15)])
    r=np.hypot(x,y)
    flag=grade(flag,np.clip((353-np.maximum(x,y)+3)/24,.54,1)*np.clip((r-145)/22,.42,1))
    med=crop(I,(11,590,615,1212),300,300,5,1.15)
    # Choose the quarter with the higher worn lip. Turn and mirror in UVs
    coin=med[:150,150:][::-1]
    flag[:150,:150]=np.where((r[:150,:150]<150)[...,None],coin,flag[:150,:150])
    # Blend out the reflection seams at the centre, keep the engraved lip
    rr=r[:150,:150]
    inside=flag[:150,:150]
    inside[:]=inside*(1-np.clip((68-rr)/44,0,1)[...,None])+np.array([125,122,117])*np.clip((68-rr)/44,0,1)[...,None]
    put('pan',326,4,flag)
    # long light and dark beams. Multiple contiguous boards share the
    # same trim for decking, bevels, fascias and field planking.
    wood=crop(W,(1,0,1253,1254),432,328,0,1.12)
    for k,mean in enumerate([155,133,146,126,108,95,78,61]):
        stripe=wood[k*41:k*41+41]
        stripe[:]=tone(stripe,mean-stripe.mean(),1)
    put('wood',326,414,wood)
    # Metal strips, binding, slim lashings
    iron=crop(I,(6,5,1247,189),432,66,0,1.10)
    put('iron',326,752,iron)
    chain=crop(I,(5,412,1249,580),208,32,4,1.14)
    put('chain',326,828,chain)
    rope=crop(F,(0,6,1254,126),132,14,-6,1.18)
    long=np.hstack([rope]*3+[rope[:,:36]])
    put('rope',326,894,long)
    put('shade',326,870,grade(long[:,:342],.69))
    put('red',546,828,scale(rope,124,32)*[.95,.368,.241])
    put('seal',682,828,crop(I,(620,587,1241,1220),56,56,9,1.12))
    # Woven panels. Stitched top and bottom selvedges
    willow=crop(F,(16,263,1235,632),252,68,-7,1.09)
    put('weave',768,414,np.vstack([scale(long[:,:253],252,9),willow,grade(scale(long[:,:253],252,9),.72)]))
    sack=crop(F,(0,640,623,1251),132,144,0,1.1)
    put('sack',768,510,sack)
    paper=crop(F,(639,646,1238,1242),110,115,-3,1.09)
    notice=paper.copy()
    for j,(l,r) in enumerate([(18,81),(23,94),(20,78),(21,64)]):
        t=36+13*j
        stroke=scale(wood[198:229,27:212],r-l,6)
        wav=np.arange(r-l)
        dy=(np.sin(.15*wav+j)*1.4+.055*wav-.3*j).astype(int)
        rows=t+np.arange(6)[:,None]+dy
        alpha=(np.clip((stroke-72)*.007,0,.55)*np.clip(np.sin(wav*.17+j)+1.1,.04,1)[None,:,None])
        notice[rows,l+wav]=notice[rows,l+wav]*(1-alpha)+52*alpha
    put('notice',910,510,notice)
    # amber at the bottom of the opening, warm rim on the sack
    yy,xx=np.mgrid[-1:1:18j,-1:1:110j]
    k=np.clip(1.-np.hypot(xx,yy)*.86,.08,1)[...,None]
    put('amber',910,636,np.minimum(255,np.array([61,32,16])+k*[262,188,64]))
    # short rolled lashing for a pole segment, 5 knots at regular intervals
    pole=scale(wood[117:159],252,18)
    for i in range(5):
        j=25+50*i
        pole[:,j-10:j+10]=np.hstack([scale(rope[:,0:41],18,5).transpose(1,0,2)]*4)
    put('pole',768,664,pole)
    # two plank lap with a wound knot over the joint
    bound=scale(wood[80:123],252,50)
    for j in range(4):
        bound[:,99+j*14:113+j*14]=rope[:,12:62].transpose(1,0,2)
    put('bound',768,692,bound)
    # chest: one continuous banded barrel wrap and the crock of the end
    # boards. Layout runs back, lid, front. Purely painted ironwork.
    chest=np.vstack([scale(wood[156:315],156,69)[::-1],scale(wood[:161],156,101),scale(wood[113:310],156,68)])
    for l in (18,118):
        chest[:,l-3:l+23]=grade(chest[:,l-3:l+23],.53)
        chest[:,l:l+20]=scale(np.vstack([iron.transpose(1,0,2)]*2),20,238)
    for j in [56,183]:
        chest[j:j+4]=grade(chest[j:j+4],.29)
        chest[j+4:j+6]=grade(chest[j+4:j+6],1.3)
    chest[177:209,68:88]=scale(iron[:,230:375],20,32)
    chest=grade(chest,np.interp(np.arange(238),[0,57,72,115,160,185,237],[.47,1,1,1.1,1,.96,.5])[:,None])
    smallseal=crop(I,(620,587,1241,1220),33,33,8,1.1)
    dx,dy=np.mgrid[-16:17,-16:17]
    chest[171:204,61:94]=np.where((dx*dx+dy*dy<231)[:,:,None],smallseal,chest[171:204,61:94])
    put('chest',4,896,scale(chest.transpose(1,0,2),238,124))
    rear=door.copy()
    rear[145:393]=back
    put('gateback',252,896,scale(rear,64,122))
    # raked awning and counter. The scale of a hand print stays constant.
    slates=[]
    for j in range(11):
        q=[13,206,102,75,250,284,53,75,150,40,157][j]
        tile=scale(wood[(2+j%4)*41:(3+j%4)*41,q:q+116],100,[36,42,40,38,38,41,42,36,43,40,36][j]).transpose(1,0,2)
        if j%2:tile=tile[::-1]
        tile=grade(tile,np.interp(np.arange(100),[0,30,53,80,99],[.73,1.02,1,.9,.68])[:,None])
        tile[95:97]=grade(tile[95:97],1.62)
        slates.append(tile)
    put('roof',326,918,tone(scale(np.hstack(slates),432,102),12,1.04))
    # universal close packed rectangular field of pale deck planks
    deck=scale(wood[:164],252,128)
    deck=np.vstack([deck,scale(wood[32:198,::-1],252,124)])
    deck=grade(deck,np.interp(np.arange(252),[0,14,34,217,239,252],[.54,.89,1,1,.9,.54])[:,None])
    put('deck',736,4,deck)
    # front counter and uprights
    wainscot=scale(np.vstack([wood[51:260,:178],wood[73:297,77:255]]),130,284).transpose(1,0,2)
    wainscot=grade(wainscot,np.interp(np.arange(130),[0,10,30,80,120,129],[.31,.79,1,.95,.52,.35])[:,None])
    put('planks',736,268,wainscot)
    put('edge',998,4,scale(wood[86:127,80:332],252,22).transpose(1,0,2))
    # A sash of rough linen and two criss-cross ties over folded receipts
    cloth=crop(F,(82,803,560,1200),120,151,29,.98)
    cloth[122:129]=grade(cloth[122:129],.51)
    cloth[132:136]=grade(cloth[132:136],.62)
    put('cloth',768,752,cloth)
    note=scale(paper[27:,9:-8],122,88)
    note[:,58:68]=scale(rope[:,:113],88,10).transpose(1,0,2)
    note[47:57]=scale(rope,122,10)
    put('bundle',898,752,note)
    leaves=scale(paper[35:109,10:94],122,53)
    for j in [5,15,20,33,45]: leaves[j:j+3]=grade(leaves[j:j+3],.66)
    leaves[:,58:68]=scale(rope[:,:71],53,10).transpose(1,0,2)
    put('leaves',898,850,leaves)
    # corner for the distant stand-ins
    flag=flag.copy()
    flag[351:]=scale(iron,400,49)
    flag[:,351:]=scale(iron,400,49).transpose(1,0,2)
    put('smallpan',768,913,scale(np.vstack([np.hstack([flag[::-1,::-1],flag[::-1]]),np.hstack([flag[:,::-1],flag])]),108,107))
    little=scale(wood[118:206],134,107);little[12:94,34:104]=scale(notice,70,82)
    little[0:65,116:123]=scale(rope,65,7).transpose(1,0,2)*[.95,.368,.241]
    put('farnotice',886,913,scale(little,96,62))
    # tiny front for the simplified counter
    face=scale(wainscot,130,34)
    face[:6]=scale(wood[89:130],130,6)
    face[-5:]=scale(wood[212:249],130,5)
    face[1:26,16:41]=scale(cloth,25,25)
    put('farstall',886,986,face)
    spot=scale(sack[:40],26,26)
    spot[7:21,6:20]=scale(atlas[636:654,919:1010],14,14)
    put('farspot',994,913,spot)
    log('Atlas covered incl. padding',round(used.mean()*100,1))
assemble()
if job in ('atlas','build','all'):
    saveimg(atlas,'tmp/set.jpg')
    log('Baked')
atlas=readrgb('tmp/set.jpg')
