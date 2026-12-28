# Flatten orthographic Workbench renders on a common neutral ground.
# Shadows are confined to the backdrop. No relighting of rendered colour.
from bpy_extras.object_utils import world_to_camera_view
def pixels(path):
    im=bpy.data.images.load(str(ROOT/path),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    im.alpha_mode='CHANNEL_PACKED'
    w,h=im.size[:]
    buf=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    return buf.reshape(h,w,4)[::-1]
def place(sheet,name,cx,cy,az,el,span,w,h,showfelt=False):
    cam=scene.camera
    felt=bpy.data.objects.get('felt')
    felt.hide_render=not showfelt
    a=math.radians(az);t=math.radians(el)
    pos=Vector((6*sin(a)*cos(t),-6*cos(a)*cos(t),6*sin(t)))
    view(name,pos,span,(w,h))
    img=pixels('tmp/'+name+'.png')
    dx=cx-w//2;dy=cy-h//2
    dst=sheet[dy:dy+h,dx:dx+w]
    alpha=img[:,:,3:4]
    v,u=np.mgrid[0:h,0:w].astype('f')
    blur=np.zeros((h,w),np.float32)
    def project(x,y,z=-.79):
        v=world_to_camera_view(scene,cam,Vector((x,y,z)))
        return v.x*w,(1-v.y)*h
    scale=w/span
    def pool(x,y,xr,yr,opacity):
        px,py=project(x,y)
        ex=scale*xr;ey=scale*yr
        box=np.s_[max(0,int(py-ey*3)):min(h,int(py+ey*3)+1),max(0,int(px-ex*3)):min(w,int(px+ex*3)+1)]
        blur[box]+=opacity*np.exp(-((v[box]-py)/ey)**2-((u[box]-px)/ex)**2)
    for x in [-1.245,0,1.245]:
        for y in [-.61,.61]:
            pool(x,y,.32,.03+.23*sin(t),.14)
            pool(x,y,.112,.01+.10*sin(t),.31)
            pool(x,y,.066,.006+.055*sin(t),.62)
    if el>0:
        px,py=project(0,0)
        rx=(u-px)/scale
        ry=(py-v)/(scale*sin(t))
        x=rx*cos(a)+ry*sin(a)
        y=ry*cos(a)-rx*sin(a)
        blur+=.16*np.exp(-((x/1.32)**4+(y/.70)**4))
    else:
        pool(0,0,1,.032,.115)
    vignette=fade(0,w*.064,mn(u,w-1-u))*fade(0,h*.066,mn(v,h-1-v))
    blend=(mn(.84,blur)*vignette)[...,None]
    dst[:]=mix(dst,[56,32,36],blend[:,:,0])
    dst[:]=dst*(1-alpha)+255*img[:,:,:3]*alpha
def sheet():
    w,h=1600,1610
    v,u=np.mgrid[:h,:w].astype('f')
    result=mix(np.array([250,244,231]),[226,213,195],.50*((u-800)/860)**2+.18*(v/h))
    place(result,'beauty',800,449,32,22.3,3.53,1600,898,True)
    place(result,'elevA',522,1053,0,0,3.23,1030,356)
    place(result,'elevB',522,1410,180,0,3.23,1030,370)
    place(result,'end',1292,1053,90,0,1.87,594,356)
    place(result,'loft',1292,1411,-30,23,3.74,608,380)
    savepic(result,'out/sheet.png')
sheet()
