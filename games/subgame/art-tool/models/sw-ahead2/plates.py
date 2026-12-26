"""Single-run comparison and motion plates, from the on-disk GLB files."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from raster import Model,ortho,detail,perspective,draw
from exchange import DELIVERY,REFERENCE

ink=(33,32,30)
typegrey=(65,62,58)
paper=(221,217,208)
pale=(242,240,234)
ash=(180,177,171)
fog=(196,193,187)
white=(244,242,236)
spec=[('stay',[0,18,32,50,76,102,136,161],-21,13),
      ('talk',[0,22,35,46,61,78,91,108],7,13),
      ('stand',[0,10,16,23,30,37,46,60],-32,6),
      ('flinch',[0,5,8,14,19,24,29,36],18,8),
      ('count',[0,17,27,35,42,50,70,88],5,11)]

def lettering(im,x,y,copy,pt=14,tracking=2,fill=white,align=0):
    font=ImageFont.load_default(pt*4)
    adv=[font.getlength(c)+tracking*4 for c in copy]
    layer=Image.new('L',(int(sum(adv))+16,pt*7))
    g=ImageDraw.Draw(layer)
    start=4
    for c,d in zip(copy,adv):
        g.text((round(start),0),c,font=font,fill=255)
        start+=d
    layer=layer.crop(layer.getbbox())
    layer=layer.resize((round(layer.width/4),round(layer.height/4)),Image.Resampling.LANCZOS)
    im.paste(fill,(round(x-align*layer.width),round(y-.5*layer.height),
                   round(x-align*layer.width)+layer.width,round(y-.5*layer.height)+layer.height),layer)

def plate():
    current=Model(DELIVERY)
    earlier=Model(REFERENCE)
    out=Image.new('RGB',(1600,5500),paper)
    def band(y,height,color):
        out.paste(color,(0,y,1600,y+height))
    def rule(y,left,right=''):
        band(y,40,ink)
        lettering(out,24,y+20,left,15)
        if right:lettering(out,1575,y+20,right,13,2,paper,1)
        return y+40
    def place(layer,x,y,bg=None):
        if bg is not None:out.paste(bg,(x,y,x+layer.width,y+layer.height))
        out.paste(layer,(x,y),layer)
    # Heading, with the same five-cut sign as the lid.
    band(0,80,ink)
    rune=Image.new('RGB',(244,206),ink)
    g=ImageDraw.Draw(rune)
    for row in [(44,181,30,36,7),(88,167,80,24,10),(130,174,127,30,9),
                (179,168,174,21,7),(8,157,221,46,8)]:
        x,y,r,t,w=row
        d=np.array([r-x,t-y],float)
        normal=np.array([-d[1],d[0]])*(w/np.linalg.norm(d))
        g.polygon([tuple(np.array([x,y])+d*u+normal*v)
                   for u,v in [(0.,0.),(.18,.75),(.68,1.1),(1.,0.),(.73,-.63),(.26,-.94)]],
                  fill=white)
    out.paste(rune.resize((53,45),Image.Resampling.LANCZOS),(22,17))
    lettering(out,99,40,'ONE STEP AHEAD  II',30,4)
    lettering(out,1574,41,'3,498 TRIANGLES      /      1024 PX      /      UNLIT',14,2,paper,1)
    y=80
    standing=current.pose('study',parts=(0,1))
    seated=current.pose('talk',0)
    for j,(label,az) in enumerate(zip(('FRONT','PROFILE','BACK','THREE QUARTERS'),(0,90,180,26))):
        wh=(400,706)
        cam=ortho(standing[0],wh,az,padding=1.074)
        place(draw(current,standing,wh,cam,3),400*j,y+9)
        lettering(out,400*j+200,y+723,label,14,2,typegrey,.5)
    y+=752
    band(y,388,ash)
    for j,az in enumerate((0,90,180,32)):
        wh=(400,362)
        cam=ortho(seated[0],wh,az,8,padding=1.074)
        place(draw(current,seated,wh,cam,3),400*j,y+13)
    y+=388
    print('Turnarounds rendered.',flush=True)
    # Reuse the very same projection and alpha mask for all three grounds.
    y=rule(y,'EYE LEVEL     /     2.5 M','BLACK      /      GREY      /      PAPER')
    game=current.pose('talk',22)
    wh=(534,462)
    cam=perspective([0,1.63,2.5],[.13,.34,.25],724)
    hero=draw(current,game,wh,cam,4)
    for i,bg in enumerate([(0,0,0),(128,128,128),pale]):
        place(hero,(0,533,1066)[i],y,bg)
    y+=462
    # Same eye height, focal length in pixels, framing and clip for each
    # pair. No auto-fit or independent enlargement of the distant views.
    for metres,h in ((2.5,459),(6,193)):
        band(y,42,ink)
        lettering(out,23,y+21,f'{metres} M',15)
        for j,caption in enumerate(('FRONT    /    SW-AHEAD','FRONT    /    SW-AHEAD2',
                                    'BACK    /    SW-AHEAD','BACK    /    SW-AHEAD2')):
            lettering(out,200+400*j,y+21,caption,13,1.68,white,.5)
        y+=42
        band(y,h,fog)
        out.paste(ash,(800,y,1600,y+h))
        for i,side in enumerate([1,-1]):
            cam=perspective([0,1.63,side*metres],[.13,.34,.25],724)
            for j,model in enumerate((earlier,current)):
                obj=draw(model,model.pose('talk',22),(400,h),cam,4 if metres==2.5 else 6)
                place(obj,i*800+j*400,y)
        y+=h
    print('Value and distance comparisons rendered.',flush=True)
    y=rule(y,'PORTRAIT')
    lettering(out,506,y-20,'BREAST     /     HOOD',15)
    lettering(out,1065,y-20,'BACK     /     HOOD',15)
    for p,x,w,bg,az,el,c,width in [
            (game,0,480,(133,130,125),9,12,[.008,.827,.02],.419),
            (standing,480,560,ash,3,4,[.00,1.321,.04],.645),
            (standing,1040,560,fog,179,7,[.00,1.311,-.06],.656)]:
        wh=(w,440)
        place(draw(current,p,wh,detail(wh,az,el,c,width),3,True),x,y,bg)
    # A fine ink rule keeps the two armour points from joining at the edge.
    for edge in (480,1040):out.paste(ink,(edge-1,y,edge+1,y+440))
    y+=440
    y=rule(y,'COUNT     /     FRAME 47')
    lettering(out,523,y-20,'SECOND GROUP',15)
    lettering(out,1053,y-20,'CASE     /     50 x 34 x 18 CM',15)
    event=current.pose('count',47)
    wh=(498,414)
    place(draw(current,event,wh,ortho(event[0],wh,30,14),3),0,y,paper)
    wh=(530,414)
    cam=detail(wh,27,13,[.488,.31,.155],.923)
    place(draw(current,event,wh,cam,3,True),498,y,ash)
    wh=(572,414)
    luggage=current.pose('talk',0,parts=(2,))
    place(draw(current,luggage,wh,ortho(luggage[0],wh,18,14,padding=1.167),3),1028,y,paper)
    for edge in (498,1028):out.paste(ink,(edge-1,y,edge+1,y+414))
    y+=414
    for i,(clip,frames,az,el) in enumerate(spec):
        duration=current.durations[clip]
        y=rule(y,clip.upper(),f'{duration:.1f} S     /     30 FPS')
        h=263 if clip=='stand' else 186
        wh=(200,h)
        band(y,h+45,(fog,paper)[i%2])
        poses=[current.pose(clip,t) for t in frames]
        cam=ortho(np.concatenate([p[0] for p in poses]),wh,az,el,padding=1.063)
        for j,(p,t) in enumerate(zip(poses,frames)):
            place(draw(current,p,wh,cam,4),200*j,y+9)
            lettering(out,100+j*200,y+h+22,f'{t:03}',12,1.4,typegrey,.5)
        y+=h+45
        print(clip,frames,flush=True)
    out=out.crop((0,0,1600,y))
    out.save('out/sheet.png')
    print('Sheet',out.size)
    return out

if __name__=='__main__': plate()
