"""Unlit inspection sheet with the production UVs. The comparison row
uses the previous JPEG on a duplicate of the same heavy mesh."""
import bpy,bmesh
import numpy as np
from mathutils import Vector
from display import scene
from moves import *

W=1600
DETAIL=1004
H=3137+DETAIL
def point(x,y,d=0):return ((x-W/2)*.01,d,(H/2-y)*.01)
def material(col):
    key='sheet'+str(col)
    if key in bpy.data.materials:return bpy.data.materials[key]
    mat=bpy.data.materials.new(key)
    rgb=(col+3,col+1,col-2) if isinstance(col,int) else col
    mat.diffuse_color=(*(max(.001,(c+.055*255)/(255*1.055))**2.4 for c in rgb),1.)
    return mat
def card(y,h,color,x=0,w=W,d=8):
    me=bpy.data.meshes.new('ground')
    me.from_pydata([point(i,j,d) for i,j in ((x,y),(x+w,y),(x+w,y+h),(x,y+h))],[],[(0,3,2,1)])
    ob=bpy.data.objects.new('ground',me)
    bpy.context.collection.objects.link(ob);me.materials.append(material(color))
def text(s,x,y,size,color=234,align='LEFT',space=1.17):
    font=bpy.data.curves.new('label','FONT')
    font.body=s;font.align_x=align;font.align_y='CENTER';font.size=size/100
    font.space_character=space
    ob=bpy.data.objects.new('type',font);bpy.context.collection.objects.link(ob)
    ob.rotation_euler=(pi/2,0,0)
    ob.location=point(x,y,-9)
    font.materials.append(material(color))
def human(x,y,scale,col):
    outline=[(0,1.8),(.074,1.787),(.097,1.704),(.087,1.63),(.055,1.582),(.068,1.543),(.178,1.507),(.225,1.464),(.254,1.232),(.294,1.001),(.318,.955),(.302,.877),(.261,.897),(.242,.965),(.189,1.14),(.155,1.269),(.143,1.14),(.172,.968),(.161,.806),(.153,.611),(.177,.392),(.164,.151),(.177,.091),(.225,.047),(.228,0),(.107,0),(.094,.098),(.078,.267),(.078,.508),(.048,.663),(0,.799)]
    poly=outline+[(-a,b) for a,b in outline[-2:0:-1]]
    cu=bpy.data.curves.new('1.8 m','CURVE');cu.dimensions='3D';cu.bevel_depth=.008;cu.bevel_resolution=2
    line=cu.splines.new('POLY');line.points.add(len(poly)-1);line.use_cyclic_u=True
    for vert,(a,b) in zip(line.points,poly):vert.co=(*point(x+a*scale,y-b*scale,-.3),1)
    ob=bpy.data.objects.new('height',cu);bpy.context.collection.objects.link(ob)
    cu.materials.append(material(col))
def sheet(ms,obs,geometry,compare_only=False):
    global H
    H=DETAIL if compare_only else 3137+DETAIL
    for ob in obs:ob.hide_render=True
    s=scene(W,H,max(H,W)*.01,'tmp/belly.png' if compare_only else 'out/sheet.png')
    s.display.render_aa='16'
    geo=[geometry(m,o) for m,o in zip(ms,obs)]
    def model(index,x,base,scale,turn=0,tilt=0,pose=None,bank=0,window=None,floor=False,
              center=None,before=False):
        P,N,F,weights,ids,lab,uv=geo[index]
        q=P if pose is None else skin(P,weights,pose)
        R=roll(bank)@pitch(tilt)@yaw(turn)
        p=q@R.T
        if center is not None:
            p-=R@center
        elif window:
            p[:,0]-=(R@v(0,-.55,3.8))[0]
            p[:,2]-=p[:,2].max()
        else:
            p[:,0]-=(p[:,0].min()+p[:,0].max())/2
            if not floor:p[:,2]-=p[:,2].min()
        p=p*(scale*.01)+np.array(point(x,base))
        me=obs[index].data.copy()
        if before:
            from paint import vellum
            if 'Before' not in bpy.data.materials:vellum('tmp/before.jpg','Before')
            me.materials[0]=bpy.data.materials['Before']
        me.vertices.foreach_set('co',p.astype('f').ravel())
        me.update()
        if window:
            left,right,bottom,*top=window
            zone=[(point(right,0),X),(point(left,0),-X),(point(0,bottom),-Z)]
            if top:zone.append((point(0,top[0]),Z))
            bm=bmesh.new();bm.from_mesh(me)
            for a,n in zone:
                bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],plane_co=a,plane_no=n,clear_outer=True)
            bm.to_mesh(me);bm.free()
        ob=bpy.data.objects.new('inspection',me);bpy.context.collection.objects.link(ob)
    card(0,H,43,d=12)
    # Change only the atlas between rows. The raised-arm lean clears the
    # head from the view down over the top plane.
    start=0 if compare_only else 3083
    for row,caption in enumerate(['BEFORE','AFTER']):
        y=start+row*502
        card(y,45,42)
        text(caption,26,y+22,19,244)
        text('HEAVY    /    BELLY',1573,y+22,16,206,'RIGHT')
        views=[('FRONT',0,0,None,v(0,-1.18,1.47),147),
               ('SIDE',90,0,test_pose('level'),v(0,-.69,1.47),147),
               ('FROM ABOVE',0,68,test_pose('raise'),v(0,-1.06,1.64),147)]
        for j,(name,turn,tilt,pose,mid,scale) in enumerate(views):
            l=round(j*W/3)+(j>0);r=round((j+1)*W/3)-(j<2)
            x=(l+r)/2
            text(name,x,y+22,17,217,'CENTER')
            card(y+45,457,115,l,r-l)
            model(0,x,y+273.5,scale,turn,tilt,pose,window=(l,r,y+502,y+45),
                  center=mid,before=row==0)
    if compare_only:
        bpy.ops.render.render(write_still=True)
        return
    text('THE SWALLOWER OF WEIGHTS',30,40,39,244,space=1.095)
    text('THE WEIGHING GATE     /     KEEPER   01',1570,41,19,208,'RIGHT')
    for index,(top,name,tri) in enumerate([(79,'HEAVY',len(geo[0][2])),(540,'LIGHT',len(geo[1][2]))]):
        card(top,459,116 if index==0 else 107)
        text(name,25,top+25,20,239)
        text(f'{tri:,} TRIANGLES'.replace(',', ' '),1573,top+25,16,217,'RIGHT')
        for x,angle in [(224,0),(609,-90),(978,180),(1390,-39)]:
            model(index,x,top+437,91.8,turn=angle)
    card(1000,44,46)
    text('VALUE STUDY',26,1022,18)
    text('KEEPER    4.2 m        /        TRAVELLER    1.8 m',1572,1022,17,213,'RIGHT')
    for i,c in enumerate([45,131,225]):
        x=i*W/3
        card(1044,267,c,(x),W/3)
        model(0,x+123,1286,51.6)
        model(1,x+408,1286,51.6)
        human(x+266,1286,51.6,185 if i<2 else 109)
    card(1311,46,42)
    text('THE KEEPER',26,1334,18)
    text('FRONT     /     PROFILE     /     BACK',1572,1334,17,213,'RIGHT')
    # Portraits use the game material. Leave room behind the head for the nape.
    for l,r,angle,shade in [(0,511,0,82),(513,1087,-90,99),(1089,1600,180,82)]:
        card(1357,411,shade,l,r-l)
        model(0,(l+r)/2,1390,424,turn=angle,window=(l,r,1768))
    card(1768,46,42)
    text('FROM BELOW',26,1791,18)
    text('BELLY SCALE',519,1791,18)
    card(1814,411,82,0,494)
    card(1814,411,122,496,1104)
    model(1,247,1847,412,turn=31,tilt=-16,window=(0,494,2225))
    for j,t in enumerate([1.,.7,.4]):
        f=Pose();f.gut(scales=(t,t,t))
        x=681+367*j
        model(0,x,2166,77.6,pose=f)
        text('%.1f'%t,x,2197,22,249,'CENTER')
    card(2225,44,42)
    text('RANGE OF MOTION',26,2247,18)
    text('SW-GLUTTON     /     35 JOINTS',1572,2247,17,212,'RIGHT')
    card(2269,421,114)
    for name,label,x,scale,turn in [('raise','OVERHEAD',178,52,-32),('floor','GROUND CONTACT',528,66,-32),('level','FULL REACH',977,57,0),('lift','ONE FOOT',1405,63,-25)]:
        model(0,x,2626,scale,turn,pose=test_pose(name))
        text(label,x,2662,16,236,'CENTER')
    card(2691,392,94)
    model(1,290,2979,74,-21,pose=test_pose('flight'),bank=-90)
    model(1,693,3018,42.6,9,pose=test_pose('spindle'),bank=-11)
    model(0,984,3018,74,48,pose=sample('walk',36))
    model(1,1370,3025,67,-22,pose=sample('float',30),floor=True)
    for lab,x in [('HORIZONTAL',290),('TIGHT ROLL',699),('WALK',984),('FLOAT',1370)]:
        text(lab,x,3052,16,235,'CENTER')
    text('UNLIT     /     ONE 1024 × 1024 ATLAS',26,H-28,17,220)
    text('IDLE    4.0 s       WALK    1.8 s       FLOAT    3.6 s           /           30 FPS',1573,H-28,17,220,'RIGHT')
    bpy.ops.render.render(write_still=True)
