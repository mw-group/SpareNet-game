"""The turntable and action contact sheet. All models rendered from the GLB."""
import bpy,blf,imbuf,os
from mathutils import Matrix,Vector
import numpy as np
from paint import linear,srgb,gauss,mix,ramp,rounded,inside
import deliver
from math import radians
# metres become screen units through the orthographic camera
views=[(175,545,'',0,0,0,264),(559,545,'',0,-90,0,261),
       (945,545,'',0,180,0,264),(1333,554,'',0,-36,20,239)]
for j,(a,f,v,h) in enumerate([('idle',21,159,17),('lean',2,-27,16),('air',4,43,18),('hit',9,-8,12),('lean',31,-150,22),('cheer',17,-39,15)]):
    views.append((147+261*j,894,a,f,v,h,135))
def proof(arm,body,camera,render):
    sc=camera(3200,2048,16,(0,0,0))
    sc.display.shading.color_type='TEXTURE'
    sc.display.render_aa='16'
    tr=[]
    for mat in body.data.materials:
        if mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type=='TEX_IMAGE':mat.node_tree.nodes.active=node
    subjects=deliver.views(arm,body,sc,[(0,0,a,f,v,h,1) for _,_,a,f,v,h,_ in views])
    for j,o in enumerate(subjects):
        x,y,_,_,_,_,scale=views[j]
        p=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])
        w=np.ptp(p[:,0]);h=np.ptp(p[:,2])
        if j>=4:scale=min(144,230/w,210/h)
        else:scale=min(scale,463/w,430/h)
        dx=x-scale*(p[:,0].max()+p[:,0].min())/2
        dz=512-y-scale*p[:,2].min()
        tr.append((x,y,scale*w))
        o.matrix_world=Matrix.Translation(((dx-800)/100,0,dz/100))@Matrix.Scale(scale/100,4)@o.matrix_world
    render(sc,'tmp/poses.png')
    layout(tr)
def layout(tr):
    # Warm paper, dark blue action strip and printed title.
    h,w=1024,1600
    y,x=np.mgrid[0:h,0:w].astype('f')
    y=h-1-y
    paper=mix('eee9df','e0dacc',ramp(357,654,y))
    paper=mix(paper,'faf7ed',.38*ramp(188,0,y))
    dark=mix('22394a','101d30',ramp(603,1030,y))
    bg=np.where((y>=646)[...,None],dark,paper)
    for j,(cx,cy,wide) in enumerate(tr):
        extent=(x-cx)/(wide*.49)
        shadow=gauss(extent**2)*gauss(y-cy,17 if j<4 else 12)
        core=gauss(extent**2)*gauss(y-cy,(6 if j<3 else 10))
        bg=mix(bg,'241509' if j<4 else '020919',shadow*.132+core*(.18 if j<4 else .3))
    bg=mix(bg,'ffb929',(y>=641)&(y<647))
    bg=mix(bg,'ed4a31',(y>=641)&(y<647)&(x>211))
    bg=mix(bg,'3986c9',(y>=641)&(y<647)&(x>238))
    ink='162b3d'
    # Race number-style logotype drawn as outlines with a forward lean
    bx=x-93;by=y-71
    for idx in range(3):
        bg=mix(bg,'eb4b2a',inside(rounded(bx+35-idx*5,by+10-10*idx,23,2.65,2.5),.6))
    bg=mix(bg,ink,inside(np.hypot(bx,by)-33,.7))
    bg=mix(bg,'ffb82c',inside(np.hypot(bx,by)-27.5,.7))
    paw=np.minimum(np.hypot(bx,by-6)-10,np.hypot(abs(bx)-7,by-10)-6.8)
    paw=np.minimum(paw,np.minimum(np.hypot(abs(bx)-5.5,(by+10)*.8)-4.2,np.hypot(abs(bx)-15,(by+4)*.88)-3.8))
    bg=mix(bg,ink,inside(paw,.72))
    for j,letter in enumerate('GOMU'):
        u=x+by*.22-(171+j*58+(6 if j>1 else 0))
        v=by
        outer=rounded(u,v,26,23,10)
        if letter=='U':
            glyph=np.maximum(outer,-rounded(u,v+9,10,18,4))
        elif letter=='M':
            glyph=rounded(u,v,30,23,3)
            glyph=np.maximum(glyph,-rounded(u,v-14,15,14,1))
            glyph=np.minimum(glyph,np.maximum(abs(u)-6-(14-v)*.48,abs(v+4)-18))
            glyph=np.maximum(glyph,(1-v)*.53-abs(u))
        else:
            glyph=np.maximum(outer,-rounded(u,v,10,10,3))
            if letter=='G':
                glyph=np.maximum(glyph,-rounded(u-19,v+8,16,5,1))
                glyph=np.minimum(glyph,rounded(u-12,v+1,13,4,1))
        bg=mix(bg,ink,inside(glyph,.69))
    bg=mix(bg,'b1aa98',(y==71)&(x>=399)&(x<=944))
    image=bpy.data.images.load(os.path.abspath('tmp/poses.png'),check_existing=False)
    data=np.empty((2*h,2*w,4),dtype='f')
    image.pixels.foreach_get(data.ravel())
    pic=255*data[:,:,:3]
    alpha=data[:,:,3:]
    rgb=(pic*alpha).reshape(h,2,w,2,3).mean((1,3))+bg*(1-alpha.reshape(h,2,w,2,1).mean((1,3)))
    out=bpy.data.images.new('Typeset',w,h,float_buffer=True)
    buf=np.ones((h,w,4),dtype='f');buf[:,:,:3]=linear(rgb)
    out.pixels.foreach_set(buf.ravel());out.update()
    sc=bpy.context.scene
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    out.save_render(os.path.abspath('tmp/layout.png'),scene=sc)
    ib=imbuf.load(os.path.abspath('tmp/layout.png'))
    def text(s,cx,yy,size,colour,space):
        blf.size(0,size)
        widths=[blf.dimensions(0,a)[0] if a!=' ' else size*.41 for a in s]
        u=cx-(sum(widths)+(len(s)-1)*space)/2
        with blf.bind_imbuf(0,ib):
            blf.color(0,*[v/255 for v in bytes.fromhex(colour)],1.)
            for c,width in zip(s,widths):
                blf.position(0,round(u),h-yy,0);blf.draw_buffer(0,c)
                u+=width+space
    text('3,466 TRIANGLES     /     1024 × 1024 RGB     /     UNLIT',1264,77,17,'233b50',1.22)
    for (cx,*_),s in zip(views,['FRONT','SIDE','BACK','THREE QUARTERS']):
        text(s,cx,605,17,'293e51',2.9)
    for cx,cy,s,f,*_ in views[4:]:
        text(s.upper(),cx,943,22,'fff5da',1.85)
        text('%.2f s'%(f/24),cx,972,16,'ffbe50',.88)
    imbuf.write(ib,filepath=os.path.abspath('out/sheet.png'))
def distance(arm,ob,camera,render):
    sc=camera(1350,480,4,(0,0,0))
    sc.display.shading.color_type='TEXTURE'
    sc.world=bpy.data.worlds.new('Desk')
    sc.world.color=(.17,.114,.102);sc.render.film_transparent=False
    sc.camera.data.type='PERSP'
    sc.camera.data.lens=21.5
    sc.camera.location=(0,0,0)
    drivers=deliver.views(arm,ob,sc,[(0,0,'idle',12,180,21,1),(0,0,'lean',28,168,19,1),(0,0,'air',4,201,20,1)])
    for j,o in enumerate(drivers):
        o.matrix_world=Matrix.Translation(((j-1)*.458*(j+3),3+j,-.12))@o.matrix_world
    render(sc,'distance.png')
