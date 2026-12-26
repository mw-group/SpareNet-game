# A single plate of actual flat, unlit renders. The small views use a camera
# five metres from the waist. The larger studies are orthographic.
sourcepart('presentation',None,'def stamp')
sourcepart('presentation','def shadow','stand()')
def caption(txt,x,y,tone=61,size=15,spacing=1.25):
    for m in whole:m.obj.hide_render=True
    font=bpy.data.curves.new('caption','FONT')
    font.body=txt;font.align_x='CENTER';font.align_y='CENTER';font.space_character=spacing
    font.size=size/100
    ob=bpy.data.objects.new('caption',font);bpy.context.collection.objects.link(ob)
    ob.rotation_euler.x=pi/2
    width=int(len(txt)*size*1.5+20);h=round(1.54*size)
    ar=render(width,h,0,0,h/100,(0,0,0))
    bpy.data.objects.remove(ob,do_unlink=True)
    ar[:,:,:3]=tone/255
    align(canvas,ar,x,y-h//2)
def rule(y,value):canvas[y:y+1,:]=value
canvas=field(1600,2710,(205,202,196))
canvas[0:60]=field(1600,60,(43,42,40))
caption('THE READER',168,31,239,32,1.31)
caption('SW   /   ROBE',1440,31,214,18,1.38)
pose()
for i,ang in enumerate((0,90,180,-38)):
    x=(212,564,956,1380)[i]
    im=render(414,722,ang,3,1.958,(0,0,.896))
    shadow(canvas,im,x,60);align(canvas,im,x,60)
for j,s in enumerate(('FRONT','PROFILE','BACK','THREE QUARTER')):
    caption(s,(212,564,956,1380)[j],789,68,15)
# Full size portrait and the tonal comparison
pose()
for j,bg in enumerate(((0,0,0),(130,129,127),(239,237,231))):
    x=j*349;w=349;h=373;y=814
    canvas[y:y+h,x:x+w]=field(w,h,bg) if j else 0
    cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=27;cam.data.lens=46
    im=render(w,h,180,20,2.5,(0,0,.92))
    cam.data.type='ORTHO';cam.data.sensor_fit='AUTO'
    paste(canvas,im,x,y)
canvas[814:1187,1047:]=field(553,373,(152,149,145))
paste(canvas,render(553,373,-12,4,.482,(0,0,1.599)),1047,814)
for i,word in enumerate(('BLACK    /    5 m','GREY    /    5 m','PAPER    /    5 m')):caption(word,174+i*349,1161,219 if not i else 49,14)
canvas[1187:1919]=field(1600,732,(180,177,172))
for j,(name,t,ang,el) in enumerate([('ready',18,-36,7),('run',6.5,-106,7),('roll',11.4,-51,17),
                                ('heavy',24,-64,9),('climb',9,145,8),('sit-down',39,50,6)]):
    y=1187+366*(j//3);x=266+534*(j%3)
    pose(name,t)
    im=fitpose(498,321,ang,el,1.14)
    align(canvas,im,x,y+3)
    caption(name.replace('-',' ').upper(),x,y+337,55,15)
canvas[1919:2330]=field(1600,411,(216,212,204))
for j,(k,ang) in enumerate(zip(models,(15,156,-19,40))):
    x=200+400*j
    pose(active=[(models if key==k else old)[key] for key in models])
    im=render(392,363,ang,3,1.98,(0,0,.89))
    shadow(canvas,im,x,1926);align(canvas,im,x,1926)
    caption('HERO   +   '+k.upper(),x,2305,64,15)
canvas[2330:]=field(1600,380,(123,121,118))
for j,(k,ang,el) in enumerate([('head',-20,6),('body',161,6),('arms',63,7),('legs',152,6)]):
    x=200+400*j
    pose(active=[models[k]])
    im=fitpose(374,320,ang,el,1.16)
    align(canvas,im,x,2341)
    caption('ROBE-'+k.upper(),x,2675,235,16)
output(canvas,'out/sheet.png')
