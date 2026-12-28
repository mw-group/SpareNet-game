def panels(args,s,setup,look,action,rig,bpy,root):
    setup()
    s.cycles.samples=4
    def pic(name,w,h,az,el,cen,width,dist=0):
        s.render.resolution_x=w;s.render.resolution_y=h
        look(az,el,cen,width,dist)
        s.render.filepath=str(root/f'tmp/{name}.png')
        bpy.ops.render.render(write_still=True)
    pic('hand',420,480,64,-8,(.417,-.018,.507),.29)
    pic('face',890,675,19,0,(0,-.12,1.186),1.,2.5)
    pic('over',750,675,148,45,(0,.035,1.39),1.26,3)
    pic('game',530,370,194,32,(0,0,.79),3.25,7)
    for name,number,az,el,h in [('stand',20,0,0,.83),('wave',45,0,4,.83),('cheer',11,22,-2,.87),('work',20,64,5,.84),('pick',7,52,7,.62),('sit',11,39,7,.71),('walk',5,132,14,.86),('talk',48,0,3,.83)]:
        action(name,number)
        pic(name,447,534,az,el,(0,-.11 if name in ('pick','sit') else 0,h),1.87)
    for name,number in [('cheer',13),('wave',19)]:
        action(name,number)
        for i,az in enumerate([90,160,31]):
            pic(f'{name}{i}',430,438,az,4,(0,0,1.0),1.31)
