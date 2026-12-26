from form import *
# x,y,width,height and vertical pattern limits. Texture row zero is bottom.
layout={'coat':(6,6,490,332,841,1445),'face':(6,350,410,210,1445,1695),
 'legR':(508,6,248,532,0,841),'legL':(768,6,250,532,0,841),
 'armR':(6,572,216,446,0,768),'armL':(234,572,216,446,0,768),
 'iron':(462,550,556,60,-250,1250),'tab':(462,622,165,201),
 'lensR':(639,622,96,96),'lensL':(747,622,96,96),
 'fistR':(639,730,85,93),'fistL':(736,730,85,93),
 'rope':(855,622,47,396,0,6000),'end':(914,622,56,200,0,391),
 'tie0':(982,622,36,146),'tie1':(982,780,36,146),
 'maul':(462,835,275,90,-96,97),'strike':(462,937,80,81),'butt':(554,937,80,81),
 'wood':(749,835,94,183,-123,156),'soleR':(646,937,39,81),'soleL':(697,937,39,81),
 'crown':(914,834,56,60),'fray':(914,906,40,40),'poll':(914,958,40,40),
 'edge':(966,947,52,23),'heel':(966,982,52,36)}
# The helix runs along JPEG rows to keep each strand pure across its full
# width. Shear the UVs by one turn around the circumference. Match the
# texel density along and across the rope to preserve contrast in mipmaps.
pitch_mm=6000/64
turn_px={'rope':6,'end':32}
offset_px={'rope':3,'end':18}
def cord_uv(tag,u,z):
    x,y,w,h,*_=layout[tag]
    step=turn_px[tag]
    return (x+w/2+(u-.5)*step*1.15)/1024, (y+offset_px[tag]+step*(1-u+z/pitch_mm))/1024
def uv(tag,p):
    x,y,w,h,*lim=layout[tag]
    u,z=p
    if tag in turn_px:return cord_uv(tag,u,z)
    t=(z-lim[0])/(lim[1]-lim[0]) if lim else z
    if tag=='iron':u,t=t,u
    return (x+u*w)/1024,(y+t*h)/1024
from layers import paint
def sample(x,y):
    return ref[np.clip(y.astype(int),0,ref.shape[0]-1),np.clip(x.astype(int),0,ref.shape[1]-1)]
def bake():
    import bpy
    img=bpy.data.images.load(os.path.abspath('concept.png'))
    global ref
    ref=np.array(img.pixels[:],dtype='f').reshape(img.size[1],img.size[0],4)[::-1,:,:3].mean(-1)*255.
    canvas=paint_atlas(ref)
    return finish(canvas)
def paint_atlas(source):
    global ref
    ref=source
    a=np.full((1024,1024),69.)
    for tag,(x,y,w,h,*lim) in layout.items():
        j,i=np.mgrid[-5:h+5,-5:w+5]
        u=(i+.5)/w;t=(j+.5)/h
        if tag=='iron':u,t=t,u
        if tag in ['tab','tie0','tie1'] or not lim:u=np.clip(u,0,1)
        else:u%=1
        z=np.clip(t,0,1)
        if lim:z=lim[0]+z*(lim[1]-lim[0])
        if tag in turn_px:
            # The cut mesh runs down from the eyelet, reversing both axes.
            phase=(j+.5-offset_px[tag])/turn_px[tag]+(.5 if tag=='end' else 0)
            tone=np.where(phase%1<.5,9.,240.)
        elif tag=='fray':
            phase=.5+391/pitch_mm-np.arctan2(z-.5,u-.5)/(2*pi)
            tone=np.where(phase%1<.5,9.,240.)
        else:tone=paint(tag,u,z,sample)
        a[y-5:y+h+5,x-5:x+w+5]=tone
    value=np.clip(a/255,.009,1)
    canvas=np.stack((value*1.024,value*.996,value*.957,np.ones_like(value)),axis=-1).astype('f')
    return canvas
def finish(canvas):
    import bpy
    img=bpy.data.images.new('Scree',width=1024,height=1024,alpha=False)
    img.pixels.foreach_set(canvas.ravel())
    img.filepath_raw=os.path.abspath('tmp/scree.jpg');img.file_format='JPEG'
    for quality in [95,94,93,92,90]:
        img.save(quality=quality)
        if os.path.getsize(img.filepath_raw)<455000:break
    print('Scree JPEG',quality,os.path.getsize(img.filepath_raw))
    return bpy.data.images.load(img.filepath_raw)
