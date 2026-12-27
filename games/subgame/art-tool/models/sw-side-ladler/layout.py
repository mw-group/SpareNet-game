"""Exposure plan for the unlit Blender camera, and type for a 1600 px print."""
from steps import *
WIDTH,HEIGHT=1600,2160
START=616
BAND=290
BOTTOM=START+4*BAND
PHOTO=1170
def camera(az,el):
    a=radians(az);b=radians(el)
    front=v(sin(a),cos(a),0)
    return np.array([v(cos(a),-sin(a),0),Z*cos(b)-front*sin(b),front*cos(b)+Z*sin(b)]).T

def layout(fetch):
    # Blender space on the film gate, in pixels relative to its bottom left.
    def register(frames,box,scale=None):
        allframes=np.vstack(frames)
        low=allframes[:,:2].min(0);hi=allframes[:,:2].max(0)
        x,y,w,h=box
        if scale is None:scale=min(v(w-3,h-3)/(hi-low))
        for j,q in enumerate(frames):
            screen=q.copy()
            screen[:,:2]=(q[:,:2]-(low+hi)*.5)*scale+v(x+w*.5+j*130,HEIGHT-y-h*.5)
            screen[:,2]*=90
            yield screen
    def exposure(name,t,az,el,box):
        yield from register([fetch(name,t)@camera(az,el)],box)
    # Turn views. Show the loaded silhouette on three sides and the carry at 3/4.
    yield from exposure('shuffle-left',0,0,8,(16,131,268,425))
    yield from exposure('shuffle-left',0,90,8,(300,131,632,425))
    yield from exposure('shuffle-left',0,180,7,(947,131,260,425))
    yield from exposure('hurries-left',0,-37,9,(1220,125,365,436))
    for i,(name,T) in enumerate(lengths.items()):
        shots=[fetch(name,k*T/12)@camera(0,6) for k in range(12)]
        yield from register(shots,(24,START+i*BAND+60,122,177))
    for i,(name,t,az,box) in enumerate([
        ('shuffle-left',5.2,0,(29,1840,191,214)),('shuffle-right',8,62,(241,1840,312,214)),
        ('hurries-left',5,0,(599,1840,221,214)),('hurries-right',22,-58,(855,1840,260,214))]):
        yield from exposure(name,t,az,4,box)
    # Perspective samples, same lens and image plane for both distances.
    for i,(name,t,d,x) in enumerate([('shuffle-left',1.2,4,1195),('hurries-left',3.6,4,1294),
                                  ('shuffle-left',6,8,1410),('hurries-left',0,8,1494)]):
        eye=v(-.16,d,2.23)
        axis=unit(eye-v(0,0,1.0));right=unit(np.cross(axis,Z))
        up=unit(np.cross(right,axis))
        q=(fetch(name,t)-eye)@np.array([right,up,axis]).T
        q[:,:2]*=-238/q[:,2,None]
        q[:,:2]+=v(x+43,HEIGHT-1911)
        q[:,2]*=60
        yield q

def typeset():
    from PIL import Image,ImageDraw,ImageFont
    paper='#ebe7dd';ink='#192324';faint='#bcc6c3'
    ember='#ec9f62';white='#fbf7ec'
    cam=Image.new('RGB',(WIDTH*2,HEIGHT*2),paper)
    d=ImageDraw.Draw(cam)
    def band(x,y,w,h,color):
        d.rectangle((round(2*x),round(2*y),round(2*(x+w))-1,round(2*(y+h))-1),fill=color)
    def text(x,y,string,size,color=ink,tracking=1.0,align=0,bold=0):
        font=ImageFont.load_default(size*2)
        widths=[font.getlength(c) for c in string]
        x=x*2-(sum(widths)+(len(widths)-1)*tracking*2)*align
        for c,width in zip(string,widths):
            d.text((round(x),y*2),c,font=font,anchor='lm',fill=color,stroke_width=bold)
            x+=width+tracking*2
    def caption(x,y,string,color=ink):
        text(x,y,string,13,color,2,.5)
    band(0,0,1600,104,ink)
    band(32,31,5,42,ember)
    text(59,53,'THE LADLER',42,white,4.2,bold=1)
    text(440,55,'SIDE STEPS',19,ember,3)
    text(1566,54,'04 LOOPS    /    30 FPS    /    UNLIT',15,white,2.1,1)
    band(0,104,1600,START-104,'#c4cbc6')
    for x,label in [(150,'FRONT'),(616,'PROFILE'),(1077,'BACK'),(1403,'THREE QUARTERS')]:
        caption(x,585,label)
    for i,(name,T) in enumerate(lengths.items()):
        route=Walk(name)
        y=START+i*BAND;fast=route.fast
        bg='#c8ceca' if not fast else '#d7d2c7'
        band(0,y,WIDTH,BAND,bg)
        band(0,y,WIDTH,49,ink)
        text(31,y+24,'%02d'%(i+1),15,ember,1)
        text(81,y+23,name,24,white,.8,bold=1)
        sign='+' if route.dir>0 else '-'
        text(396,y+24,('EMPTY' if fast else 'FULL')+'     /     '+sign+'X',14,ember,1.9)
        text(1566,y+24,('0.90 s      /      1.8 m/s      /      1.62 m' if fast else
                           '1.60 s      /      0.8 m/s      /      1.28 m'),16,white,1.1,1)
        # Marks are exposure centres. Timelines start exactly under sample zero.
        origin=85
        for k in range(12):band(origin+130*k-.5,y+239,1,7,'#84918a')
        for j,key in enumerate('LR'):
            line=y+254+14*j
            text(31,line+1,key,11,ink,0,0,1)
            # Wrap the end of the last interval onto the space left of the first tick.
            band(51,line-1,1498,2,'#a5ada6')
            bars=[];last=0
            for _,_,a,b,_,_ in route.route[key]:
                bars.append((last,a));last=b
            bars.append((last,T))
            for a,b in bars:
                for off in (-T,0):
                    start=max(51,origin+(a+off)*1560/T);end=min(1549,origin+(b+off)*1560/T)
                    if end>start:band(start,line-2,end-start,4,ink if j==0 else '#a4522a')
    band(0,BOTTOM,1600,1,ink)
    band(PHOTO,BOTTOM,WIDTH-PHOTO,2100-BOTTOM,'#3c5153')
    text(32,1811,'GAIT SILHOUETTES',16,ink,2.3,bold=1)
    text(1135,1811,'NO HELD WARNINGS',13,ink,1.8,1)
    text(1199,1811,'GAME VIEW',15,white,2.2,bold=1)
    for x,label in [(125,'01'),(397,'02'),(708,'03'),(985,'04')]:caption(x,2076,label)
    for x,label in [(1286,'4 m'),(1495,'8 m')]:caption(x,2076,label,white)
    band(0,2100,1600,60,ink)
    text(31,2130,'SOLE CONTACT',13,white,2.1)
    for x,label,c in [(235,'LEFT','#bfcbc4'),(377,'RIGHT',ember)]:
        band(x,2128,26,4,c)
        text(x+40,2130,label,13,white,1.2)
    text(1566,2130,'12 SAMPLES PER LOOP     /     LOCAL SPACE',13,white,1.9,1)
    plate=Image.open('tmp/film.png').convert('RGBA')
    if plate.size!=cam.size:plate=plate.resize(cam.size,Image.Resampling.LANCZOS)
    result=plate.convert('RGB')
    result.paste((0,0,0),(0,2*BOTTOM,2*PHOTO,4200))
    cam.paste(result,mask=plate.getchannel('A'))
    cam.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS).save('out/sheet.png')

if __name__=='__main__':typeset()
