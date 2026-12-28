"""Render the exported GLB, then typeset the contact sheet with Blender's built-in font."""
import bpy,math,numpy as np
from mathutils import Vector
import poses,os
def color(s):
    return np.array(list(bytes.fromhex(s)),np.float32)/255
def draw_sheet(sc,rig,c,obs,view,png,count):
    W=1600;H=1220
    pic=np.zeros((H,W,3),'f')
    t=np.arange(H).reshape(H,1,1)
    pic[:]=color('f4f8f8')
    pic[670:]=color('e2efee')+(color('ffffff')-color('e2efee'))*(t[670:]-670)/550
    pic[669:671]=color('b7cdcf')
    pic[H-81:H-79,40:-40]=color('c9deda')
    pic[338:339,40:-40]=color('c8dcdb')
    for x in (537,1063):pic[36:641,x:x+1]=color('cedfdf')
    for i,k in enumerate(('ff6226','119552','05493e')):
        for j in range(30):
            x=40+16*i+round(j*.31)
            pic[H-58+j,x:x+12]=color(k)
    labels=[]
    def label(s,x,y,size,hex,align='CENTER',slant=0,spacing=1.17):
        labels.append((s,x,H-y,size,hex,align,slant,spacing))
    label('OLLE',105,59,55,'112f38','LEFT',.19,1.09)
    label('WINDBEND',262,59,55,'07834d','LEFT',.19,1.09)
    label(f'RIDER    /    {count:,} TRIS',1558,53,22,'365963','RIGHT',0,1.31)
    def stamp(fn,x,y,w,h):
        im=bpy.data.images.load(os.path.abspath('tmp/'+fn+'.png'))
        src=np.array(im.pixels[:],np.float32).reshape(h,2,w,2,4)
        bpy.data.images.remove(im)
        dst=pic[H-y-h//2:H-y+h//2,x-w//2:x+w//2]
        alpha=src[:,:,:,:,3:]
        dst[:]=(src[:,:,:,:,:3]*alpha).mean((1,3))+(1-alpha.mean((1,3)))*dst
    rig.data.pose_position='REST'
    for i,(a,b,x,w,txt) in enumerate([(0,0,149,286,'FRONT'),(90,0,565,540,'PROFILE'),(180,0,981,282,'REAR'),(47,13,1347,482,'THREE QUARTERS')]):
        fn='contact'+str(i)
        poses.fit(view,obs,a,b,w*2,796,fn,1.043)
        stamp(fn,x,292,w,398)
        label(txt,x,522,20,'365561')
    for j,(name,f,ang,el) in enumerate([('wait',24,-46,11),('lean',28,142,17),('air',0,85,3),('stunt',13,62,16),('fall',46,104,32),('cheer',17,-14,4)]):
        fn='act'+str(j)
        poses.setpose(sc,rig,name,f)
        x=[279,800,1321][j%3];y=692+329*(j//3)
        poses.fit(view,obs,ang,el,972,536,fn,1.049)
        stamp(fn,x,y,486,268)
        label(name.upper(),x,y+159,22,'067b50')
    for ob in obs:ob.hide_render=True
    sc.display.shading.color_type='OBJECT'
    c.location=(W/2,H/2,10);c.rotation_euler=(0,0,0);c.data.ortho_scale=W
    sc.render.resolution_x=W*2;sc.render.resolution_y=H*2
    for s,x,y,r,h,align,skew,sp in labels:
        cv=bpy.data.curves.new('type','FONT');cv.body=s;cv.size=r
        cv.align_x=align;cv.shear=skew;cv.space_character=sp
        ob=bpy.data.objects.new(s,cv);sc.collection.objects.link(ob);ob.location=(x,y,0)
        ob.color=(*[v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in color(h)],1)
    sc.render.filepath=os.path.abspath('tmp/type.png')
    bpy.ops.render.render(write_still=True)
    stamp('type',800,H//2,W,H)
    png(pic,'out/sheet.png')
