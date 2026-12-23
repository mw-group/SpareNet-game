# Cycles emission, photographed without lights. Trim the presentation copies at grade.
def crop_models():
    for name,me in list(models.items()):
        if name.startswith('sails') or name=='hall-roof':continue
        work=bmesh.new();work.from_mesh(me)
        bmesh.ops.bisect_plane(work,geom=list(work.verts)+list(work.edges)+list(work.faces),plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True,dist=.00001)
        copy=me.copy();work.to_mesh(copy);work.free();copy.update()
        models[name]=copy
def textobj(body,x,y,size,colour,w,h,align='CENTER'):
    font=bpy.data.curves.new('Print','FONT');font.body=body
    font.align_x=align;font.align_y='CENTER';font.space_character=1.064
    font.size=size/w;font.resolution_u=6
    txt=bpy.data.objects.new(body,font);sc.collection.objects.link(txt)
    txt.location=(x/w-.5,(h/2-y)/w,5.)
    ma=bpy.data.materials.new('Print');ma.use_nodes=True
    t=ma.node_tree;t.nodes.clear()
    e=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value=(*[(a/255)**2.2 for a in colour],1)
    t.links.new(e.outputs[0],o.inputs[0]);font.materials.append(ma)
    return txt
def composite(path,shades,sections,savepath):
    im=bpy.data.images.load(os.path.abspath('tmp/'+path+'.png'))
    w,h=im.size[:];data=np.empty(w*h*4,'f');im.pixels.foreach_get(data)
    fg=data.reshape(h,w,4)[::-1];bpy.data.images.remove(im)
    bg=np.empty((h,w,3),'f');bg[:]=[251,242,225]
    for l,r,col in sections:bg[l:r]=col
    for sx,sy,rx,ry in shades:
        a,b=max(0,int(sx-1.55*rx)),min(w,int(sx+1.55*rx))
        c,d=max(0,int(sy-1.55*ry)),min(h,int(sy+1.55*ry))
        y,x=np.ogrid[c:d,a:b]
        v=np.exp(-((x-sx)/rx)**4*1.66-((y-sy)/ry)**2*2.1)
        bg[c:d,a:b]=mix(bg[c:d,a:b],np.array([98,61,44]),.247*v)
    out=mix(bg,fg[:,:,:3]*255,fg[:,:,3])
    sc.render.image_settings.color_mode='RGB'
    writepic(savepath,out)
    sc.render.image_settings.color_mode='RGBA'
def sheet():
    w,h=1600,2480
    items=[];prints=[];shades=[]
    rust=(145,64,34);ink=(60,39,36);warm=(255,241,199)
    def letter(t,x,y,size=28,colour=ink,align='CENTER'):
        prints.append(textobj(t,x,y,size,colour,w,h,align))
    letter('The Valley Post',58,56,61,warm,'LEFT')
    letter('LANDMARKS    /    ONE  1024 × 1024  ATLAS',1542,56,24,warm,'RIGHT')
    def place(name,x,y,w0,h0,az,el,attach=[],shadow=True):
        pack=[(name,(0,0,0))]+attach
        V=np.concatenate([soup[n][0].reshape(-1,3)+np.array(t) for n,t in pack])
        if 'sails' not in name:V[:,2]=np.maximum(0,V[:,2])
        a=radians(az);e=radians(el)
        Q=np.stack([V[:,0]*cos(a)+V[:,1]*sin(a),V[:,2]*cos(e)+sin(e)*(-V[:,0]*sin(a)+V[:,1]*cos(a))],axis=-1)
        low=Q.min(0);high=Q.max(0);dx,dy=high-low
        scale=min(w0/dx,h0/dy)
        xx=x-scale*(high[0]+low[0])*.5
        yy=y+scale*(high[1]+low[1])*.5
        for n,t in pack:items.append((n,xx,yy,scale,az,el,(0,0,0),t))
        if shadow:
            depth=(0 if name=='hall-roof' else abs(low[1])*scale)
            shades.append((x+5,y+scale*dy*.5-.8*depth,scale*dx*.505,max(10,depth*1.68)))
    place('hall',396,365,715,438,197,11)
    place('hall',1180,365,708,472,157,43)
    letter('hall',800,618,34,rust)
    place('hall-roof',309,830,521,270,202,25)
    place('hall-roof',836,830,462,318,90,-60,shadow=False)
    letter('hall-roof',563,1007,30,rust)
    for i in range(2):place('door-hall',1207+i*222,830,183,301,183 if not i else 28,6)
    letter('door-hall',1318,1007,30,rust)
    for name,cx,sep,width,height,angles in [('tower',317,284,262,488,[(6,5),(127,18)]),('mill',870,259,251,443,[(26,7),(216,17)]),('light',1350,209,200,475,[(9,6),(207,14)])]:
        for i,(a,b) in enumerate(angles):place(name,cx+(i-.5)*sep,1320,width,height,a,b)
        letter(name,cx,1590,31,rust)
    place('sails',217,1866,369,387,2,4,shadow=False)
    place('sails',598,1866,344,356,146,14,shadow=False)
    letter('sails',404,2071,30,rust)
    place('mill',972,1854,372,396,19,5,[('sails',(0,-3.55,8.6))])
    place('hall',1360,1879,383,333,200,15,[('door-hall',(0,5,0)),('hall-roof',(0,0,0))])
    letter('Assembled',1190,2071,29,rust)
    letter('DISTANCE MODELS',800,2158,22,rust)
    for i,(n,w0,height) in enumerate([('tower',129,199),('hall',144,143),('mill',132,181),('sails',134,147),('light',124,191)]):
        cx=159+i*320
        for j in range(2):
            el=1 if n=='hall' and j else 10+9*j
            place(n+'-far',cx+(j-.5)*154,2293,w0,height,(188 if n=='hall' else 14)+j*161,el,shadow=n!='sails')
        letter(n+'-far',cx,2433,24)
    sc.cycles.samples=8
    show('page',items,w,h)
    for ob in prints:bpy.data.objects.remove(ob,do_unlink=True)
    composite('page',shades,[(0,106,[53,49,61]),(657,1048,[244,229,203]),(1634,2110,[244,229,203])],'out/sheet.png')
def comparison():
    items=[]
    for i,(n,x,cz) in enumerate([('tower',126,10.2),('hall',444,3.46),('mill',775,5.56),('sails',1079,0),('light',1379,7.1)]):
        for j in (0,1):
            for k in (0,1):
                az=(180 if n=='hall' else 0)+k*142
                items.append((n+'-far'*j,x+k*149,160+j*300,10.1,az,4+9*k,(0,0,cz),(0,0,0)))
    sc.cycles.samples=8
    show('swap',items,1600,613)
    composite('swap',[],[],'tmp/60m.png')
crop_models()
comparison()
sheet()
