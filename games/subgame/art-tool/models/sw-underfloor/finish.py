"""Set the Blender contact print with captions, scale outlines and value grounds."""
import json,os
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from checkfile import verify
S=2
fontname='Helvetica.ttc'
@lru_cache(None)
def face(font,px):
    try:return ImageFont.truetype(font,px*S)
    except OSError:return ImageFont.load_default(size=px*S)
def label(x,y,txt,size=14,fill=52,anchor='mm',track=1.6,font=fontname):
    f=face(font,size)
    length=sum(f.getlength(c) for c in txt)+S*track*(len(txt)-1)
    x=x*S-{'mm':.5,'rm':1,'lm':0}[anchor]*length
    for c in txt:
        paint.text((x,y*S),c,fill,font=f,anchor='lm')
        x+=f.getlength(c)+track*S
def rect(x,y,w,h,g):paint.rectangle((int(S*x),int(S*y),int(S*(x+w))-1,int(S*(y+h))-1),g)
def tile(n,x,y,fill=None,sil=None):
    a,b,w,h=frames[n]
    if fill!=None:rect(x,y,w,h,fill)
    t=contact.crop((a*S,b*S,(a+w)*S,(b+h)*S))
    sheet.paste(t.convert('L') if sil==None else Image.new('L',t.size,sil),(int(x*S),int(y*S)),t.getchannel('A'))
def person(x,ground,d,color):
    # 1.80 m adult with relaxed arms. Distances use the same focal length as the model.
    half=[(0,180), (6,179),(8,176),(8,170),(7,165),(5,161),(5,157),(10,155),(19,152),
          (23,148),(26,137),(27,128),(31,118),(32,108),(35,99),(34,94),(32,90),(30,91),
          (29,99),(27,98),(26,103),(25,108),(20,119),(19,128),(17,133),(15,123),(15,114),
          (17,104),(18,95),(18,83),(16,72),(15,59),(14,52),(15,43),(15,32),(13,20),
          (13,8),(17,3),(17,0),(8,0),(7,5),(7,15),(5,31),(5,47),(4,57),(2,78),(0,84)]
    fac=439*S/(d*100.)
    points=[(round(x*S+u*fac),round(ground*S-v*fac)) for u,v in half+ [(-u,v) for u,v in half[::-1]]]
    paint.line(points,color,width=3 if d==3 else 2,joint='curve')
def strip(y,title,descrip):
    rect(0,y,1600,41,36)
    label(24,y+20,title,16,239,'lm',2.0)
    label(1576,y+20,descrip,14,202,'rm',1.4)
def compose():
    rect(0,0,1600,75,29)
    label(24,39,'The Underfloor',46,243,'lm',.6,'Baskerville.ttc')
    label(1576,39,'2.10 M    /    2,192 TRIANGLES    /    UNLIT',16,225,'rm',1.9)
    x=0
    for n,title in [('front','FRONT'),('profile','PROFILE'),('back','BACK'),('turn','45°'),('return','135°')]:
        w=frames[n][2]
        tile(n,x,83)
        label(x+w*.5,714,title,14,42,track=2.3)
        x+=w
    y=741
    for n,x,col in [('portrait',0,117),('nails',545,77),('detail',995,15)]:tile(n,x,y,col)
    rect(544,y,2,300,40);rect(994,y,2,300,40)
    strip(1041,'DISTANCE','1.80 M REFERENCE    /    REAR SILHOUETTE AT 15 M')
    for x,g,h in [(0,2,215),(533,130,242),(1066,239,54)]:
        rect(x,1082,534,370,g)
        tile('m3',x+15,1090)
        tile('m10',x+363,1349-63)
        person(x+303,1408,3,{2:152,130:68,239:122}[g])
        person(x+477,1395,10,{2:152,130:68,239:122}[g])
        label(x+193,1430,'3 M',15,h)
        label(x+439,1419,'10 M',14,h)
        tile('m15',x+405,1123,sil=245 if g==2 else 18)
        label(x+437,1218,'15 M',13,h)
    strip(1452,'RANGE OF MOTION','FLOOR LEVEL    /    0.00 M')
    x=0
    for n,title,g in [('warning','LIFT   +0.25 M',148),('grasp','GRASP   0.35 M',32),('press','PALMS DOWN',26),('prone','PRONE',158)]:
        w=frames[n][2]
        tile(n,x,1493,g)
        rect(x,1775,w,38,210)
        label(x+w*.5,1794,title,14,40,track=1.7)
        x+=w
    strip(1813,'listens','4.0 S LOOP    /    30 FPS')
    strip(1993,'drags','1.2 S LOOP    /    30 FPS')
    for i in range(10):
        tile('l'+str(i),1+i*160,1854,13)
        tile('d'+str(i),1+i*160,2034,30)
    sheet.resize((1600,2156),Image.Resampling.LANCZOS).save('out/sheet.png')
if __name__=='__main__':
    frames=json.load(open('tmp/frames.json'));contact=Image.open('tmp/proofs.png').convert('RGBA')
    sheet=Image.new('L',(1600*S,2156*S),203);paint=ImageDraw.Draw(sheet)
    compose()
    verify()
    with open('out/notes.md','w') as f:
        f.write("""# The Underfloor

- 2,192 triangles in four closed shells. The body is one connected surface with 2,124 triangles. The three planks use 68 together.
- One embedded grayscale 1024 × 1024 JPEG. The lower 1024 × 512 holds the boards. UV islands have at least 9 px clearance.
- 2.10 m tall, 0.138 m deep, 1.00 m per arm before the hand. The soles clear the centre board by 0.5 mm in the bind pose.
- The plank widths and two 10 mm joints total 1.26 m. A worn recess widens the right joint locally to 44 mm for the fingers.
- 34 bones, at most two weights per vertex. Both loops are baked at 30 fps. The four stress poses are tests only.

The hair still looks angular in close-up. The painted eyes stay open in both underground loops.
""")
