def sheet(objects,vis,draw,ortho):
    import blf,imbuf
    W,H=1600,1440
    sc.cycles.samples=6
    def shrink(a):
        h,w=a.shape[:2]
        mask=a[:,:,3]
        rgb=a[:,:,:3]*mask[:,:,None]
        def half(p):return p.reshape(h//2,2,w//2,2,-1).mean(axis=(1,3))
        return half(rgb)*255,half(mask)
    def place(bg,layer):
        fg,m=shrink(layer)
        return bg*(1-m)+fg
    # Plain paper under the three pairs of unlit turnarounds.
    y,x=np.mgrid[:H,:W]
    paper=mix([228,237,249],[249,239,234],.46+.43*np.cos((y-326)/172))
    paper=mix(paper,[254,245,234],.47*np.exp(-((x-50)/910)**2))
    # A meadow view. A short strip of the same powder painting continues
    # below the model bases as the neutral ground for the review.
    hero=452
    sy=y[:hero];sx=x[:hero]
    sky=mix([99,145,201],[255,205,191],smooth(sy/337))
    sky=mix(sky,[255,225,184],.22*np.exp(-((sx-60)/581)**2-((sy-215)/172)**2))
    rng=np.random.default_rng(504)
    def glint(pic,cx,cy,r,tint,alpha=1):
        ix=int(r*2+1)
        sl=np.s_[max(0,cy-ix):cy+ix,max(0,cx-ix):cx+ix]
        dx,dy=x[sl]-cx,y[sl]-cy
        q=np.sqrt(abs(dx)/(r*.77))+np.sqrt(abs(dy)/r)
        pic[sl]=mix(pic[sl],tint,alpha*(1-smooth((q-.84)/.27)))
    ivory=[255,241,205]
    for k in range(65):
        xp=int(rng.integers(20,1580));yp=int(rng.integers(20,221))
        if abs(xp-800)<300 and yp<110:continue
        glint(sky,xp,yp,int(rng.integers(2,8)),ivory,rng.uniform(.3,.9))
    scene=draw('panorama',vis,W*2,hero*2,(0,0,2.15),(0,100,17.7),lens=23)
    bed=scale(paint('snow'),1600,500)[:hero]
    bed=mix(bed,[252,215,214],.52)
    sky=mix(sky,bed,smooth((sy-295)/65))
    paper[:hero]=place(sky,scene)
    for i in range(7):glint(paper,int(rng.integers(70,1530)),int(rng.integers(417,446)),int(rng.integers(3,8)),ivory)
    # Make a BLF mask at two times output resolution.
    font=0
    fonts=imbuf.new((W*2,H*2))
    ink=np.zeros((H,W,3),dtype=np.float32)+[60,66,103]
    def text(string,px,py,size,center=False,right=False,spacing=0,bold=0):
        blf.size(font,size*2)
        widths=[blf.dimensions(font,c)[0] for c in string]
        width=sum(widths)+2*spacing*(len(string)-1)
        xx=px*2-(width/2 if center else width if right else 0)
        for letter,adv in zip(string,widths):
            for q in range(bold+1):
                blf.position(font,round(xx+q),2*(H-py),0)
                blf.draw_buffer(font,letter)
            xx+=adv+2*spacing
        return width*.5
    with blf.bind_imbuf(font,fonts):
        blf.color(font,1,1,1,1)
        ink[:hero]=[255,246,219]
        ww=text('Hearthvale',800,84,68,center=True,spacing=1.7,bold=4)
        for side in [-1,1]:
            glint(paper,int(800+side*(ww/2+42)),58,23,ivory)
            glint(paper,int(800+side*(ww/2+71)),52,8,ivory)
        for i,(name,stats,yy,hh,ang,tilt) in enumerate([
                ('peaks','160 m radius     /     45 m high     /     496 triangles',506,220,166,17),
                ('hills','80 m radius     /     14 m high     /     496 triangles',781,177,160,20),
                ('hamlet','24 m wide     /     8 m high     /     694 triangles',1019,329,157,14)]):
            glint(paper,71,yy-11,17,[203,101,67])
            left=round(text(name,100,yy,35,spacing=.55,bold=3)+126)
            right=round(1510-text(stats,1538,yy-4,21,right=True,spacing=.28))
            paper[yy-12:yy-10,left:right]=[203,198,206]
            ink[yy-41:yy+12,900:]=[91,94,125]
            for col,(az,el) in enumerate([((0 if i!=2 else -5),[4,5,9][i]),(ang,tilt)]):
                section=ortho(objects[i],az,el,1500,2*hh,.95,'sheet'+str(col))
                sl=np.s_[yy+14:yy+14+hh,35+col*780:785+col*780]
                paper[sl]=place(paper[sl],section)
        for j,label in enumerate(['FRONT','REVERSE']):
            text(label,410+j*780,1403,17,center=True,spacing=4,bold=1)
    fp=str(TMP/'lettering.png')
    imbuf.write(fonts,filepath=fp)
    # The alpha channel holds the antialiasing on the lettering plate.
    buf=bpy.data.images.load(fp,check_existing=False)
    tmp=np.empty((H*2,W*2,4),np.float32)
    buf.pixels.foreach_get(tmp.ravel());bpy.data.images.remove(buf)
    mask=tmp[::-1,:,3].reshape(H,2,W,2).mean(axis=(1,3))
    paper[:hero]=mix(paper[:hero],[50,66,107],.28*np.roll(mask[:hero],3,axis=0))
    paper=mix(paper,ink,mask)
    save(paper,OUT/'sheet.png')
