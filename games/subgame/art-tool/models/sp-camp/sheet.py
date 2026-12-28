# Flat emission catalogue proof. Only the presentation paper receives a ground shadow.
def spot(cx,cy,sx,sy,amount,target,tilt=0):
    left,right=max(0,int(cx-sx*3)),min(W,int(cx+sx*3)+1)
    top,bot=max(0,int(cy-sy*3-sx*abs(tilt)*3)),min(H,int(cy+sy*3+sx*abs(tilt)*3)+1)
    if left>=right or top>=bot:return
    y,x=np.ogrid[top:bot,left:right]
    weight=np.exp(-((x-cx)/sx)**2-((y-cy+tilt*(x-cx))/sy)**2)*amount
    a=paper[top:bot,left:right,:3]
    a[:]=mix(a,vec(target),weight)
def show(k,x,y,w,h,angle,el):
    sc=place(k,x,y,w,h,angle,el)
    first=list(scene.objects)[-len(assets[k].objs)]
    startx=W/2+first.location.x
    starty=H/2-first.location.z
    A=angle*pi/180
    E=el*pi/180
    if k=='bunting':return
    dx,wx,wy={'arch':(1.89,.49,.493),'bench':(.616,.186,.216),'lamp':(0,.252,.236),'flag':(0,.324,.249),'fire':(0,.506,.496),'sledge':(0,.312,.538)}[k]
    for j in [-1,1] if dx else [0]:
        X=startx+j*dx*cos(A)*sc
        Y=starty-j*dx*sin(A)*sc*sin(E)
        pw=sc*sqrt((cos(A)*wx)**2+(sin(A)*wy)**2)
        ph=sc*wx*wy*sin(E)/(pw/sc)
        angle2=(wx*wx-wy*wy)*sin(A)*cos(A)*sin(E)/(pw/sc)**2
        if k in ['fire','sledge']:
            ph*=.769;pw*=.874;Y+=.24*ph
        spot(X+.48*pw,Y-ph*.24,pw*1.37,ph*1.31+6,.38,[.71,.56,.754],angle2*.75)
        spot(X,Y,pw*.884,ph*1.07+2,.67,[.46,.324,.522],angle2)
        spot(X-.13*pw,Y+.67*ph,pw*.74,ph*.37+2,.29,[.621,.429,.53],angle2)
def label(k,x,y):
    text=bpy.data.curves.new(k,'FONT')
    text.body=k.upper()
    text.align_x='CENTER'
    text.align_y='CENTER'
    text.space_character=1.383
    text.size=30
    text.offset=.27
    text.materials.append(ink)
    o=link(text)
    o.location=(x-W*.5,-794,H*.5-y)
    o.rotation_euler.x=pi*.5
    for j in [-1,1]:
        for i in [0,1]:
            X=x+j*(len(k)*13.4+26+i*14)
            gy,gx=np.ogrid[:H,:W]
            a=int(X)
            m=abs(gx[:,a-11:a+11]-X)+abs(gy[y-11:y+11,:]-y)*.76
            paper[y-11:y+11,a-11:a+11,:3]=mix(paper[y-11:y+11,a-11:a+11,:3],[.842,.433,.182],sat(7.7-i*4-m))
def catalogue():
    global paper,ink
    start(1600,1960)
    ink=emission('cacao',(.221,.064,.039))
    paper=np.ones((H,W,4),'f')
    v,u=np.mgrid[0:H,0:W].astype('f')
    paper[:,:,:3]=mix([.979,.906,.818],[1,.963,.889],sat(1.04-((u-W/2)/1060)**2-((v-H/2)/1370)**2))
    for h in [539,1119,1549]:paper[h:h+2,54:-54,:3]=[.92,.791,.68]
    for t,b in [(54,492),(1161,1500),(1591,1904)]:paper[t:b,799:801,:3]=[.92,.791,.68]
    show('flag',249,256,368,432,15,12)
    show('flag',604,284,291,336,151,22)
    show('lamp',1033,254,352,428,-18,12)
    show('lamp',1352,288,263,337,150,24)
    label('flag',405,493);label('lamp',1195,493)
    show('arch',478,807,798,463,12,11)
    show('arch',1222,820,622,412,-139,22)
    label('arch',800,1074)
    show('bench',269,1318,425,300,22,21)
    show('bench',623,1339,268,219,-143,22)
    label('bench',405,1504)
    show('fire',1041,1316,376,310,27,28)
    show('fire',1391,1342,257,231,-127,46)
    label('fire',1195,1504)
    show('sledge',249,1725,382,278,51,22)
    show('sledge',614,1740,275,231,-139,34)
    label('sledge',405,1911)
    show('bunting',1194,1661,656,166,4,8)
    show('bunting',1194,1814,484,123,-161,9)
    label('bunting',1195,1911)
    im=bpy.data.images.new('Honey paper',width=W,height=H,alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(paper[::-1]).ravel())
    paperObj=bpy.data.objects.get('backdrop')
    layer=paperObj.data.uv_layers.new()
    for i,(s,t) in enumerate([(-.5,-.5),(1.5,-.5),(1.5,1.5),(-.5,1.5)]):layer.data[i].uv=(s,t)
    g=paperObj.data.materials[0].node_tree
    tex=g.nodes.new('ShaderNodeTexImage');tex.image=im
    g.links.new(tex.outputs[0],next(n for n in g.nodes if n.type=='EMISSION').inputs[0])
    scene.cycles.samples=12
    scene.render.image_settings.compression=65
    render('tmp/proof.png' if 'proof' in args else 'out/sheet.png')
if not args or 'sheet' in args or 'proof' in args:catalogue()
