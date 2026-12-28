import bpy,math,numpy as np
from mathutils import Vector
def frame(path,scene,rig,cam,shoot,action,savepic,tris):
    cam()
    scene.display.shading.color_type='TEXTURE'
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    w,h=1600,1210
    Y,X=np.mgrid[0:h,0:w].astype('f')
    def haze(x,y,dx,dy):return np.exp(-((X-x)/dx)**2-((Y-y)/dy)**2)
    bg=np.zeros((h,w,3),'f')+[31,41,56]
    bg+=haze(800,425,1275,594)[:,:,None]*[34,40,46]
    bg+=haze(830,1014,1007,341)[:,:,None]*[14,17,21]
    def picture(name):
        im=bpy.data.images.load(path(name+'.png'))
        data=np.empty(len(im.pixels),'f')
        im.pixels.foreach_get(data)
        data=data.reshape(im.size[1],im.size[0],4)[::-1,:,:].copy()
        bpy.data.images.remove(im)
        return data
    def view(name,angle,x,base,zoom,span,el=0):
        deps=bpy.context.evaluated_depsgraph_get()
        p=[]
        for n in ('body','glow'):
            ob=bpy.data.objects[n].evaluated_get(deps)
            p.extend(ob.matrix_world@v.co for v in ob.data.vertices)
        t=math.radians(angle)
        delta=Vector((math.sin(t),-math.cos(t),el))
        rot=(-delta).to_track_quat('-Z','Y').to_matrix()
        q=np.array(p)@np.array(rot)
        center=rot@Vector((q.max(0)+q.min(0))/2)
        width,height,_=np.ptp(q,axis=0)
        scale=min(zoom,(span-3)/width)
        sw,sh=[math.ceil(dim*scale)+6 for dim in (width,height)]
        shoot(angle,'tmp/'+name,2*sw,2*sh,max(sw,sh)/scale,center,el)
        tile=picture('tmp/'+name).reshape(sh,2,sw,2,4)
        tile[:,:,:,:,:3]*=tile[:,:,:,:,3:]
        tile=tile.mean((1,3))
        a=tile[:,:,3:]
        print('picture',name,'pixels',sw,sh)
        start=round(x-sw/2)
        y=round(base-sh+3)
        assert start>=0 and y>=0 and start+sw<=w and y+sh<h
        rad=scale*.29
        bg[:]*=1-(.45*haze(x,base-1,rad,scale*.025)+.21*haze(x,base,rad*1.53,scale*.04))[:,:,None]
        patch=bg[y:y+sh,start:start+sw]
        patch[:]=patch*(1-a)+tile[:,:,:3]*255
    for name,ang,cx,sw in [('front',0,255,474),('profile',90,590,186),('reverse',180,920,472),('three',-37,1370,426)]:
        view(name,ang,cx,727,363,sw)
    moments=[('idle',29,12),('walk',6,55),('help',27,-53),('fall',12,38),('down',44,-25),('up',20,-53)]
    for k,(name,t,ang) in enumerate(moments):
        action(name,t)
        view(name,ang,140+k*264,1139,194,250,.085 if k not in [2,4] else .18)
    # Typeset with Blender's built-in vector font on an orthographic overlay
    for o in list(scene.objects):
        if o.type=='MESH':o.hide_render=True
    scene.display.shading.color_type='OBJECT'
    gold=(1.,.58,.18,1.)
    silver=(.54,.64,.72,1.)
    def label(s,x,y,size,space,color=gold,align='LEFT'):
        data=bpy.data.curves.new(s,'FONT')
        data.body=s;data.align_x=align;data.align_y='CENTER'
        data.size=size;data.space_character=space
        o=bpy.data.objects.new(s,data);scene.collection.objects.link(o)
        o.rotation_euler[0]=math.pi/2
        o.location=(x-w/2,0,h/2-y);o.scale=(1,1,1)
        o.color=color
    label('TALLOW',46,31,30,1.36)
    label('LANTERN COURIER',259,31,17,1.18,silver)
    label(f'{tris:,} TRIANGLES     /     1024²     /     UNLIT',1554,31,15.1,1.15,silver,'RIGHT')
    for k,(name,t,ang) in enumerate(moments):
        label(name.upper(),140+k*264,1175,18,1.29,gold,'CENTER')
    for o in scene.objects:
        if o.type=='FONT':
            o.location*=.001
            o.scale=(.001,.001,.001)
    shoot(0,'tmp/titles',2*w,2*h,1.6,(0,0,0))
    letters=picture('tmp/titles').reshape(h,2,w,2,4)
    letters[...,:3]*=letters[...,3:]
    letters=letters.mean((1,3))
    bg[31,510:1114]=bg[31,510:1114]*.54+np.array([219,184,126])*.46
    bg[763,40:1560]=bg[763,40:1560]*.61+np.array([219,184,126])*.39
    savepic("out/sheet.png",bg*(1-letters[:,:,3:])+255*letters[:,:,:3])
def proof(path,scene,rig,cam,shoot,action,savepic):
    for o in scene.objects:o.hide_render=o.type=='FONT'
    cam()
    scene.display.shading.color_type='TEXTURE'
    grid=[]
    for k,(motion,t,h) in enumerate([('idle',13,.88),('walk',17,.85),('help',28,.61),('fall',18,.44),('down',28,.25),('up',15,.49)]):
        action(motion,t)
        aa=[]
        for i,ang in enumerate([0,70,180,-110,-30]):
            name='tmp/cell'
            shoot(ang,name,300,380,1.92 if k<2 else 1.58,(0,-.14,h),.06)
            im=bpy.data.images.load(path(name+'.png'))
            arr=np.empty(len(im.pixels),'f')
            im.pixels.foreach_get(arr)
            arr=arr.reshape(380,300,4)[::-1]
            aa.append(arr[:,:,:3]*arr[:,:,3:]*255.+(1-arr[:,:,3:])*[52,63,79])
            bpy.data.images.remove(im)
        grid.append(np.hstack(aa))
    savepic('tmp/proof.png',np.vstack(grid))
