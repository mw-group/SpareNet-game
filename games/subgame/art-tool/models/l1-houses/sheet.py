# Flat colour contact sheet from the exported image and mesh data. The only
# shadow outside the artwork is a soft contact tone on the paper underfoot.
def paperpic(k,n,a,e,w,h,width,spp=6):
    scale=width
    mid=[3.59,2.653,3.19,1.987,1.394][k]
    row=view(n,n+'-proof'+str(a),a,e,w*2,h*2,scale,(0,0,mid),True,spp)
    v,u=np.mgrid[:h*2,:w*2].astype('f')
    paper=np.full((h*2,w*2,3),[254.,247.,231.],'f')
    # Invert the orthographic projection on z=0
    t=(u+.5-w)*scale/(w*2)
    b=((h-v-.5)*scale/(w*2)+mid*cos(radians(e)))/sin(radians(e))
    X=t*cos(radians(a))-b*sin(radians(a))
    Y=t*sin(radians(a))+b*cos(radians(a))
    if k==3:dist=np.hypot(X,Y)-2.31
    else:
        ax,ay=[(2.8,2.5),(4.4,2.6),(4,2.8),(2.3,2.3),(1.5,.74)][k]
        dist=np.hypot(np.maximum(0,abs(X)-ax+.156),np.maximum(0,abs(Y)-ay+.156))-.192
        if k==2:dist=np.minimum(dist,np.hypot(abs(X)-4.6,Y+3.6)-.116)
        if k<3 and not n.endswith('-far'):dist=np.minimum(dist,np.hypot(np.maximum(0,abs(X+ax*.42)-.745),np.maximum(0,abs(Y+ay+.3)-.365))-.048)
    shadow=.30*fall(dist*6.2)+.105*fall(dist*2.41)
    shadow*=sat(np.minimum(np.minimum(u,w*2-u),np.minimum(v,h*2-v))/32)
    paper=mix(paper,[82,40,29],shadow)
    pix=mix(paper,row[:,:,:3],row[:,:,3]/255)
    return pix.reshape(h,2,w,2,3).mean((1,3))
def typeset(W,H,labels):
    # Blender's built-in typeface, rendered as one alpha plate
    texts=[]
    for body,x,y,size,spacing in labels:
        txt=bpy.data.curves.new('Caption','FONT')
        txt.body=body;txt.size=size;txt.space_character=spacing;txt.align_x='LEFT'
        ob=bpy.data.objects.new('Caption',txt);sc.collection.objects.link(ob)
        ob.location=(x,H-y,0)
        texts.append(ob)
    cam.location=(W/2,H/2,25);cam.rotation_euler=(0,0,0)
    cam.data.ortho_scale=H;cam.data.clip_end=5000
    sc.render.resolution_x=W;sc.render.resolution_y=H
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.cycles.samples=12
    sc.render.filepath=os.path.abspath('tmp/captions.png')
    bpy.ops.render.render(write_still=True)
    for q in texts:bpy.data.objects.remove(q,do_unlink=True)
    return load('tmp/captions.png',True)[:,:,3:4]/255
def sheet():
    W,H=1600,2384
    paper=np.full((H,W,3),[254.,247.,231.],'f')
    ink=np.full_like(paper,[61,46,47])
    blue=[41,75,107];rust=[157,63,34];rule=[216,191,153]
    labels=[('Valley Post',53,77,62,1.01),('VILLAGE BUILDINGS',414,74,24,1.27),('UNLIT    /    SHARED 1024 PX ATLAS',1063,74,20,1.09)]
    ink[:109]=blue
    for k,n in enumerate(names):
        y=112+k*449
        paper[y:y+2,50:1550]=rule
        paper[y:y+4,50:113]=rust
        labels+=[(f'0{k+1}',52,y+43,21,1.05),(n,115,y+44,34,1.04)]
        ink[y:y+52,:98]=rust
        title=['The miller’s house','The farmhouse','The post station','The gardener’s hut','The fruit stall'][k]
        labels.append((title,348,y+41,24,1.01))
        ink[y:y+55,323:800]=blue
        ang=[(21,212),(-22,206),(19,216),(34,207),(14,207)][k]
        for j,a in enumerate(ang):
            if k!=4:
                width=[13.85,12.68,14.28,8.45,5.8][k]
                pic=paperpic(k,n,a,10 if not j else 15,586,388,width)
                x=30+590*j
            else:
                pic=paperpic(k,n,a,14 if not j else 19,738,388,7.68)
                x=50+748*j
            paper[y+54:y+442,x:x+pic.shape[1]]=pic
        if k!=4:
            labels.append((n+'-far',1250,y+42,26,1.01))
            ink[y:y+52,1200:]=blue
            paper[y+22:y+421,1214:1216]=rule
            for j,a in enumerate(ang):
                pic=paperpic(k,n+'-far',a,10 if not j else 15,320,185,[16.22,13.65,15.32,9.35][k],4)
                paper[y+54+j*190:y+239+j*190,1230:1550]=pic
    a=typeset(W,H,labels)
    save('out/sheet.png',(1-a)*paper+ink*a)
sheet()
