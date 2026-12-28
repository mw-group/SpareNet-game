"""The review board, rendered together with the unlit model in Workbench."""
import bpy
import math
import numpy as np
def views():
    return [(0,0,None,148,294,(252,374)),(90,0,None,530,294,(528,374)),
            (180,0,None,938,294,(252,374)),(40,7,None,1325,294,(480,382)),
            (49,5,None,270,701,(473,265),'wait',43),
            (-136,17,None,800,701,(478,265),'lean',23),
            (73,3,None,1330,701,(472,265),'air',6),
            (69,12,None,270,1031,(476,264),'stunt',12),
            (0,74,None,800,1031,(462,264),'fall',45),
            (16,5,None,1330,1031,(460,266),'cheer',19)]
def srgb(rgb):
    return [((v/255+.055)/1.055)**2.4 for v in rgb]
def add(sc,copies):
    mats={}
    def create(objname,me,c,z=0):
        obj=bpy.data.objects.new(objname,me)
        sc.collection.objects.link(obj)
        copies.append(obj)
        obj.location=(0,0,z-5)
        if c not in mats:
            m=bpy.data.materials.new(objname)
            m.diffuse_color=(*srgb(c),1)
            mats[c]=m
        me.materials.append(mats[c])
        return obj
    def xy(x,y):return ((x-800)/200,(608-y)/200,0)
    def box(x,y,w,h,c,offset=0,z=0):
        me=bpy.data.meshes.new('header')
        me.from_pydata([xy(x,y+h),xy(x+w,y+h),xy(x+w+offset,y),xy(x+offset,y)],[],[(0,1,2,3)])
        ob=create('paint',me,c,z)
        return ob
    def type_at(text,x,y,size,c,align='CENTER',spacing=1.18,slant=0):
        me=bpy.data.curves.new('type','FONT')
        me.body=text;me.align_x=align;me.align_y='CENTER'
        me.size=size/200
        me.space_character=spacing
        me.shear=slant
        ob=create('Type',me,c,.45)
        ob.location=(*xy(x,y)[:2],-4.55)
    coral=(236,68,44);salmon=(255,125,70);ink=(26,37,74);slate=(73,89,124)
    pale=(246,248,252);line=(189,200,221)
    # Background wash and ruled guides
    for k in range(0,546,7):
        d=k/545
        color=tuple(round(255*(1-d)+b*d) for b in [232,237,245])
        box(-1,k,1602,7,color,z=-.5)
    box(-1,545,1602,672,pale,z=-.2)
    for y in (78,545,876):box(34 if y!=545 else 0,y,1532 if y!=545 else 1600,1.5,line,z=.2)
    for x in (535,1065):
        for y in (565,897):box(x,y,1,297,line,z=.2)
    for k,c in enumerate([salmon,coral,coral]):box(39+18*k,29,12,30,c,9,.3)
    type_at('PEPA',107,43,49,ink,'LEFT',1.04,.21)
    type_at('WINDBEND',255,43,49,coral,'LEFT',1.04,.21)
    type_at('RIDER   /   02',1559,46,21,slate,'RIGHT',1.26)
    for name,x in zip(['FRONT','PROFILE','REAR','THREE QUARTER'],[148,530,938,1325]):
        type_at(name,x,511,18,slate)
    for k,name in enumerate(['WAIT','LEAN','AIR','STUNT','FALL','CHEER']):
        type_at(name,[270,800,1330][k%3],[850,1181][k//3],18,coral)
