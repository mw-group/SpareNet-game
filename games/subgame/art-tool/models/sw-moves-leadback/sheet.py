"""Assemble Blender's transparent contact prints using the host Pillow."""
from PIL import Image,ImageDraw,ImageFont
import json
info=json.load(open('tmp/cuts.json'))
D,hit,holds,steps=[info[k] for k in ('clips','hits','warn','steps')]
paper='#f4f1ea';ink='#242321';muted='#635f57';rule='#c5bfb3'
red='#a33820';light='#e7e2d7';accent='#b84c2a'
S=2;W=1600;start=838;line=192;H=start+line*len(D)+26
sheet=Image.new('RGB',(W*S,H*S),paper)
draw=ImageDraw.Draw(sheet)
def box(x,y,w,h,color):
    draw.rectangle((int(x*S),int(y*S),int((x+w)*S)-1,int((y+h)*S)-1),fill=color)
def text(x,y,label,size=17,color=ink,weight=0,spacing=0,align='left'):
    font=ImageFont.load_default(size=S*size)
    length=font.getlength(label)+spacing*S*(len(label)-1)
    xx=x*S-{'left':0,'center':.5,'right':1}[align]*length
    for ch in label:
        draw.text((xx,y*S),ch,fill=color,stroke_width=round(weight*S),font=font,anchor='ls')
        xx+=font.getlength(ch)+spacing*S
def stamp(p,x,y,w,h,black=False):
    p=p.resize((round(w*S),round(h*S)),Image.Resampling.LANCZOS)
    if black:
        b=Image.new('RGBA',p.size,(0,0,0,255))
        b.putalpha(p.getchannel('A'));p=b
    sheet.paste(p,(round(x*S),round(y*S)),p)
def item(img,x,y=0):
    size=img.width//(4 if img.width==1640 else 5)
    return img.crop((size*x,size*y,size*(x+1),size*(y+1)))
# Header and turntable
box(0,0,W,7,ink)
box(40,38,9,45,accent)
text(69,83,'Lead carrier',61,ink,1,-.8)
text(1560,54,'MOTION STUDY   /   11 CLIPS',18,ink,.5,2,'right')
text(1560,82,'30 FPS    +    UNLIT',15,muted,.5,2.2,'right')
box(40,108,1520,1.5,ink)
turn=Image.open('tmp/turn.png')
for i,s in enumerate(['FRONT','SIDE','BACK','THREE QUARTERS']):
    x=34+335*i
    stamp(item(turn,i),x,109,330,330)
    text(x+165,462,s,14,muted,.5,2,'center')
box(1387,151,1,296,rule)
stamp(item(turn,4),1413,276,137,137)
text(1482,462,'HERO VIEW',14,muted,.5,2,'center')
text(1482,180,'2.5 m',25,ink,.5,0,'center')
text(1482,207,'DISTANCE',13,muted,.5,2,'center')
# Black profiles, taken from the exact midpoint of each hold
box(0,490,W,323,light)
text(40,527,'HELD WARNINGS',18,ink,.5,2.5)
text(1560,527,'FRONT',14,muted,.5,2.5,'right')
sil=Image.open('tmp/warning.png')
for i,(n,ts) in enumerate(holds.items()):
    cx=230+380*i
    stamp(item(sil,i),cx-120,538,240,240,True)
    text(cx,796,n,23,ink,.5,.5,'center')
    if i:box(cx-190,568,1,205,rule)
for i,(n,d) in enumerate(D.items()):
    y=start+i*line;sec=d/30
    if i:box(40,y-3,1520,1,rule)
    text(41,y+30,str(i+1).zfill(2),16,red,.5,1)
    text(87,y+31,n,29,ink,.5)
    text(1559,y+29,f'{sec:.2f} s',21,ink,.5,0,'right')
    label=''
    if n in steps:label+='STEP   '+str(steps[n][2])+' m'
    if n in hit:
        if label:label+='       /       '
        label+='HIT   %.2f - %.2f s'%(hit[n][0]/30,hit[n][1]/30)
    if label:text(1395,y+28,label,16,red,.5,.6,'right')
    film=Image.open('tmp/film-'+n+'.png')
    crop=film.crop((0,film.height*3//4,film.width,film.height))
    stamp(crop,38,y+36,1524,127)
    # Key ticks correspond to the exact sample times. Red marks the HIT interval.
    y+=171
    step=127;x=38+step/2
    box(x,y,step*11,1,rule)
    for j in range(12):box(x+step*j-1,y-3,2,7,muted)
    if n in hit:
        a,b=hit[n]
        box(x+step*11*a/d,y-1.5,step*11*(b-a)/d,4,accent)
box(40,H-20,1520,2,ink)
sheet.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
