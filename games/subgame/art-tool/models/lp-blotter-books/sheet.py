"""Press sheet of the reimported GLBs, composited over paper after render."""
from math import pi
import json
W,H=1600,1756
S=2
# height and width of the image area in each row are independent of its legend.
ROWS=[
(112,287,[('bookpile',770,[(17,28),(-155,34)]),('bookrow',770,[(-20,14),(145,24)])]),
(476,313,[('globe',540,[(-11,12),(148,13)]),('calc',500,[(12,59),(-146,34)]),('phone',500,[(19,59),(-142,33)])]),
(864,238,[('keyboard',876,[(-11,54),(153,28)]),('envelope',664,[(19,51),(-154,30)])]),
(1176,258,[('notes',770,[(18,43),(-150,20)]),('notes2',770,[(-21,46),(146,24)])])]
FOOT=1510
def arrange(read,clear):
    import bpy
    from mathutils import Vector, Matrix
    import math,os
    clear();s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.device='CPU'
    s.cycles.samples=7;s.cycles.use_denoising=False;s.cycles.max_bounces=0
    s.view_settings.view_transform='Standard'
    s.render.film_transparent=True
    cam=bpy.data.cameras.new('Proof')
    cam.type='ORTHO';cam.ortho_scale=H/10
    co=bpy.data.objects.new('Proof',cam);s.collection.objects.link(co)
    co.location=(0,-80,0);co.rotation_euler=(pi/2,0,0)
    cam.clip_end=200;s.camera=co
    s.render.resolution_x=W*S;s.render.resolution_y=H*S;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    s.render.filepath=os.path.abspath('tmp/pairs.png')
    items={};proof=[]
    def get(n,a,b):
        if n in items:
            o=items[n].copy();s.collection.objects.link(o)
        else:
            o=read('out/'+n+'.glb');items[n]=o
        Q=Matrix.Rotation(b*pi/180,4,'X')@Matrix.Rotation(-a*pi/180,4,'Z')
        v=[Q@v.co for v in o.data.vertices]
        l=Vector(map(min,zip(*v)));r=Vector(map(max,zip(*v)))
        return n,o,Q,r-l,(l+r)*.5
    def pos(X,Y,bundle,scale):
        name,o,Q,size,c=bundle
        o.matrix_world=Matrix.Translation((Vector((X-W/2,0,H/2-Y))-scale*c)*.10)@Q@Matrix.Scale(scale/10,4)
        # Ground the product views on their actual bottom contours.
        z0=min(v.co.z for v in o.data.vertices)
        ground=[Q@v.co for v in o.data.vertices if v.co.z<z0+.03]
        contour=[(X+(v.x-c.x)*scale,Y-(v.z-c.z)*scale) for v in ground]
        proof.append((name,X,Y,size.x*scale,size.z*scale,contour))
    for y,height,row in ROWS:
        x=30
        for name,w,views in row:
            for i,(a,b) in enumerate(views):
                it=get(name,a,b)
                fit=min((height-13)/it[3].z,(w*.5-24)/it[3].x)
                pos(x+w*(.25+.50*i),y+height*.52,it,fit)
            x+=w
    order=['bookpile','bookrow','notes','notes2','globe','envelope','phone','calc','keyboard']
    group=[get(name,a,b) for name,a,b in zip(order,[12,-14,26,-28,-17,17,31,19,-12],[12,11,22,22,10,24,30,27,23])]
    step=5.16
    gap=(W-72-sum(it[3].x*step for it in group))/(len(group)-1)
    x=36
    for it in group:
        w=it[3].x*step
        pos(x+w/2,H-33-it[3].z*step/2,it,step)
        x+=w+gap
    print('Distance strip interval',gap)
    json.dump(proof,open('tmp/proof.json','w'))
    bpy.ops.render.render(write_still=True)

def compose():
    from PIL import Image,ImageDraw,ImageFilter,ImageFont
    bg=Image.new('RGB',(W*S,H*S),'#fbf9f1')
    ink='#1a3443';teal='#079991';gold='#ffb920'
    def draw():return ImageDraw.Draw(bg)
    def rect(x,y,X,Y,c):draw().rectangle((round(x*S),round(y*S),round(X*S),round(Y*S)),c)
    def line(x,y,X,Y,c,w=1):draw().line((round(x*S),round(y*S),round(X*S),round(Y*S)),c,round(w*S))
    def caption(x,y,text,sz=19,col=ink,track=1.4,bold=.3,align='center'):
        f=ImageFont.load_default(round(sz*S))
        lens=[f.getlength(c)+S*track for c in text]
        start=x*S-(sum(lens)-track*S)*{'center':.5,'left':0,'right':1}[align]
        for c,dx in zip(text,lens):
            draw().text((start,y*S),c,fill=col,font=f,anchor='ls',stroke_width=round(bold*S),stroke_fill=col)
            start+=dx
    # Warm stock with a very slight value change from one shelf to the next.
    for y,h,_ in ROWS:
        for i in range((h+64)*S):
            q=(i/S/(h+64))**2
            line(0,y-5+i/S,W,y-5+i/S,(round(251-q*9),round(249-q*10),round(241-q*11)),.5)
    for i in range((H-FOOT)*S):
        q=(i/S)/(H-FOOT)
        line(0,FOOT+i/S,W,FOOT+i/S,(round(32-q*12),round(59-q*22),round(73-q*21)),.5)
    rect(0,FOOT,230,FOOT+5,gold);rect(230,FOOT,255,FOOT+5,'#ed714d');rect(255,FOOT,1600,FOOT+5,teal)
    # Speed-wing badge
    def circ(x,y,r,c):draw().ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=c)
    for j in range(3):
        x=38+9*j
        line(x,43+8*j,80,43+8*j,teal,5);circ(x,43+8*j,2.5,teal)
    circ(87,53,34,ink);circ(87,53,28,gold)
    draw().polygon([((87+u)*S,(53+v)*S) for u,v in [(-2,-20),(12,-20),(1,-4),(14,-4),(-11,21),(-4,4),(-14,4)]],fill=ink)
    logo=Image.new('L',(246*S,74*S));ld=ImageDraw.Draw(logo)
    ld.text((13*S,54*S),'BLOTTER',font=ImageFont.load_default(49*S),anchor='ls',fill=255,stroke_width=2*S)
    logo=logo.transform(logo.size,Image.Transform.AFFINE,(1,.225,-.225*40*S,0,1,0),Image.Resampling.BICUBIC)
    bg.paste(ink,(126*S,17*S,372*S,91*S),logo)
    line(383,36,383,70,'#c5beac',1.5)
    caption(414,62,'WRITING DESK',23,ink,3,.5,'left')
    line(667,53,958,53,'#b9b39f',1)
    caption(1556,60,'6,140 TRIANGLES     /     1024 x 1024 RGB     /     UNLIT',16,ink,1.8,.25,'right')
    for y,h,row in ROWS:
        x=30
        for n,w,views in row:
            caption(x+w*.5,y+h+37,n,22,ink,1.8,.6)
            x+=w
    # Slot silhouettes only ground the proof. There is no shadow plane in the GLB.
    def hull(points):
        pts=sorted(set(tuple(p) for p in points))
        def turn(p,q,r):return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
        def half(it):
            hull=[]
            for pt in it:
                while len(hull)>1 and turn(hull[-2],hull[-1],pt)<=0:hull.pop()
                hull.append(pt)
            return hull[:-1]
        return half(pts)+half(pts[::-1])
    for name,x,y,w,h,contour in json.load(open('tmp/proof.json')):
        dark=y>FOOT
        for off,b,strength in [(5,.044,47),(1.4,.013,80)]:
            ww=int((w+145)*S);hh=int((h+145)*S)
            q=Image.new('L',(ww,hh))
            ox=int(x*S-q.width*.5);oy=int(y*S-q.height*.5)
            outline=hull(contour)
            ImageDraw.Draw(q).polygon([(u*S-ox+off*S*.56,v*S-oy+off*S) for u,v in outline],fill=2*strength if dark else strength)
            q=q.filter(ImageFilter.GaussianBlur(max(1,b*w*S)))
            bg.paste('#010c15' if dark else '#583d24',(ox,oy,ox+ww,oy+hh),q)
    layer=Image.open('tmp/pairs.png').convert('RGBA')
    bg.paste(layer,(0,0),layer.getchannel('A'))
    caption(43,FOOT+51,'AT SCALE',17,'#a2efe4',2.4,.47,'left')
    line(44,FOOT+66,139,FOOT+66,'#458184',1)
    bg.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
if __name__=='__main__':compose()
