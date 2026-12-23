# Presentation plate. These are Cycles emission renders with no lighting
# or post-lighting on the model. Composite a paper ground and grounding shadow.
def rgba(file):
    im=bpy.data.images.load(str(root/'tmp'/file)+'.png',check_existing=False)
    a=np.empty(4*im.size[0]*im.size[1],np.float32)
    im.pixels.foreach_get(a)
    r=a.reshape(im.size[1],im.size[0],4)[::-1].copy()
    bpy.data.images.remove(im)
    return r
def plate():
    h,w=1632,1600
    sy,sx=np.mgrid[:h,:w].astype(np.float32)
    backdrop=np.zeros((h,w,3),np.float32)
    backdrop[:]=[47,61,63]
    pool=np.exp(-((sx-800)/1100)**2)
    L=ga(sy-454,451)*25+ga(sy-810,153)*14+ga(sy-1220,270)*12+ga(sy-1464,135)*13
    grain=np.random.default_rng(50).normal(0,1.17,(h,w))
    backdrop+=((L*pool-5*(sy>972)+grain)[:,:,None])*[1.1,1.,.88]
    for j in range(4):
        backdrop+=(ga(sx-215-j*390,182)*(ga(sy-313,312)*10+ga(sy-1235,196)*7))[:,:,None]
    brass=[191,162,120]
    parchment=[231,219,199]
    def rule(x1,x2,y,alpha=.55):
        backdrop[y,x1:x2]=lerp(backdrop[y,x1:x2],np.array(brass),alpha)
    def gem(x,y,r):
        a=limit((1-abs(sx-x)/r-abs(sy-y)/(r*1.45))*r+.5)
        backdrop[:]=mix(backdrop,np.array(brass),a*.87)
    rule(42,651,42);rule(949,1558,42)
    gem(664,42,3.6);gem(936,42,3.6)
    rule(42,780,971);rule(820,1558,971)
    gem(800,971,5);gem(787,971,2);gem(813,971,2)
    # first row 4 orthographic views; second row at the exact midpoint of
    # each clip, including the bow half sample.
    scene.cycles.samples=8
    levels=[(78,830,0,0),(1001,532,1,0)]
    for j,(name,fr,angle) in enumerate([('stand',0,0),('stand',0,90),('stand',0,180),('stand',0,-38),
                  ('stand',60,-19),('walk',18,64),('turn',45,0),('bow',37.5,-48)]):
        activate(name,fr)
        i=j%4;k=j//4
        top,tall,_,_=levels[k]
        wid=386;ht=tall+42
        xp=215+390*i;yp=top+tall
        filename='plate'+str(j)
        render(filename,angle,1.72*ht/tall,.86,wid*2,ht*2,.022 if k else .012)
        A=rgba(filename)
        # Position the shadow under the actual train in profile.
        alpha=A[...,3]
        bottom=alpha[-106:]
        lx=np.nonzero(bottom>.5)[1]
        ca=(lx.min()+lx.max())*.25-wid/2 if len(lx) else 0
        rw=(lx.max()-lx.min())*.25 if len(lx) else 132
        X=(sx-xp-ca)/rw;Y=(sy-yp+4)/(tall/830)
        shading=.42*np.exp(-((X/1.02)**4+(Y/6)**2))+.28*np.exp(-((X/.98)**2+(Y/15)**2))
        backdrop[:]=mix(backdrop,np.array([25.,23.,27.]),shading)
        x0=xp-wid//2;y0=top-21
        block=backdrop[y0:y0+ht,x0:x0+wid]
        sm=(A[:,:,:3]*alpha[:,:,None]).reshape(ht,2,wid,2,3).mean(axis=(1,3))
        opacity=alpha.reshape(ht,2,wid,2).mean(axis=(1,3))
        block[:]=sm*255+block*(1-opacity[:,:,None])
    # Set labels in the embedded Blender typeface. No system fonts.
    body.hide_render=True
    lettering=bpy.data.materials.new('Plate')
    lettering.use_nodes=True
    nt=lettering.node_tree
    sh=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(sh.outputs[0],nt.nodes.get('Material Output').inputs[0])
    def label(x,y,text,size,spacing):
        curve=bpy.data.curves.new('Inscription','FONT')
        curve.body=text;curve.size=size/1000;curve.align_x='CENTER';curve.align_y='CENTER'
        curve.space_character=spacing
        ob=bpy.data.objects.new('Caption',curve)
        scene.collection.objects.link(ob)
        ob.rotation_euler=(pi/2,0,0)
        ob.location=((x-800)/1000,0,.86+(h/2-y)/1000)
        curve.materials.append(lettering)
    label(800,42,'THE SINGER',24,1.47)
    for i,(view,act,ts) in enumerate(zip(['FRONT','PROFILE','BACK','THREE QUARTERS'],['STAND','WALK','TURN','BOW'],['2.00 s','0.60 s','1.50 s','1.25 s'])):
        cx=215+i*390
        label(cx,937,view,16,1.38)
        label(cx,1566,act,20,1.37)
        label(cx,1594,ts,15,1.14)
    scene.cycles.samples=3
    render('captions',0,h/1000,.86,w*2,h*2)
    alpha=rgba('captions')[...,3].reshape(h,2,w,2).mean(axis=(1,3))
    colour=np.tile(np.array(parchment,dtype=np.float32),(h,w,1))
    colour[1580:]=[209,183,146]
    backdrop=mix(backdrop,colour,alpha)
    savepix('out/sheet.png',backdrop)
plate()
