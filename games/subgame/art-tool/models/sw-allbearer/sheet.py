"""Typeset the flat textured plates from make.py at two samples per axis."""
from PIL import Image,ImageDraw,ImageFont
from motion import lengths,speeds
import os
os.makedirs('out',exist_ok=True)
W=1600
paper=Image.new('L',(2*W,12000),198)
d=ImageDraw.Draw(paper)
def words(x,y,s,size=13,spacing=1.45,c=37,anchor='center'):
    fnt=ImageFont.load_default(size=int(size*2))
    w=sum(fnt.getlength(t)+spacing*2 for t in s)-spacing*2
    x=x*2-(w*.5 if anchor=='center' else w if anchor=='right' else 0)
    for ch in s:
        d.text((round(x),round(2*y)),ch,fill=c,font=fnt,anchor='lm')
        x+=fnt.getlength(ch)+2*spacing
def start(title,right,h=48):
    global y
    box(0,y,W,h,32)
    words(30,y+h/2,title,15,2,237,'left');words(1570,y+h/2,right,13,1.9,203,'right')
    y+=h
def box(x,y,w,h,c):d.rectangle((2*x,2*y,2*(x+w)-1,2*(y+h)-1),fill=c)
def get(name):return Image.open('tmp/'+name+'.png').convert('RGBA')
def place(a,x,y):paper.paste(a.convert('L'),(int(2*x),int(2*y)),a.getchannel('A'))
def row(name,bg,caps=None,bar=33):
    global y
    a=get(name);h=a.height//2
    box(0,y,W,h,bg)
    place(a,0,y)
    y+=h
    if caps:
        box(0,y,W,bar,bg)
        for i,s in enumerate(caps):words(W*(i+.5)/len(caps),y+bar*.37,s,13,2,46)
        y+=bar
def man(x,y,tone):
    # 1.8 m high when the plates are printed at 55 px per metre.
    contour=[(0,0),(3,.6),(5,3),(5,8),(3.5,11),(3.5,14),(10.7,16),(12.5,19),(14,30),(16,37),(17,46),(19,52),(18,54),(15.4,51),(13.6,46),(10,36),(8.4,27),(7,36),(8,42),(9.6,48),(9.1,53),(8.7,70),(9.5,77),(8.4,90),(8.4,94),(11,98),(10.5,99),(4,99),(4.4,94),(4.7,88),(3.7,79),(3.8,72),(2.4,64),(.7,53),(0,53)]
    pts=contour+[(-a,b) for a,b in contour[::-1]]
    d.line([(2*(x+a),2*(y-99+b)) for a,b in pts],fill=tone,width=3,joint='curve')
y=0
box(0,y,W,78,28)
words(28,39,'THE BEARER OF ALL',32,3.8,247,'left')
words(1570,39,'THE LOW PAN      /      CHARACTER STUDY      /      6 214 TRIANGLES',14,1.6,213,'right')
y+=78
row('turn',203,['FRONT','PROFILE','BACK','THREE QUARTERS'])
row('reverse',163,['RIGHT FRONT','FAR PROFILE','LEFT REAR','RIGHT REAR'])
start('VALUE AND SCALE','TRAVELLER    1.8 m     /     BEARER    4.4 m UPRIGHT')
a=get('values')
for j,bg in enumerate([4,127,239]):box([0,533,1066][j],y,[533,533,534][j],1096,bg)
for i,desc in enumerate(['I     STOOP','II     LEAN','III     CRAWL','IV     RELEASE']):
    cell=a.crop((780*i,0,780*(i+1),548))
    bounds=cell.getchannel('A').getbbox()
    lo=y+258
    for j,bg in enumerate([4,127,239]):
        x=533*j
        tone=[169,222,100][j]
        if i>0:box(x,y,534,1,[39,143,220][j])
        place(cell,x+238-.25*(bounds[0]+bounds[2]),lo-bounds[3]*.5)
        man(x+423,lo,tone)
        if j==0:words(20,y+22,desc,12,1.4,191,'left')
    y+=274
start('THE MAN','UNLIT    /    WORN SURFACES')
box(0,y,W,477,171)
for j,(key,cap) in enumerate(zip(['face','hand','hollow'],['THE BEARER','THE OPEN HAND','THE HOLLOW'])):
    x=j*535;box(x,y,530,477,[160,185,160][j])
    a=get(key);place(a,x,y)
    words(x+265,y+459,cap,13,1.8,35)
y+=477
start('THE LOAD','LEAD    /    DETAIL VIEWS')
row('lead',155,['KETTLE','UMBRELLA','WINDOW','FALLING INGOT    /    0.8 m'])
start('RANGE OF MOTION','FREE BACK    /    SKIN TESTS')
row('hard0',200,['BRACE','KNEEL','LIFT','STRIKE'])
row('hard1',185,['OFFER','SIT','REACH','RELEASE'])
start('MOTION STUDIES','30 FPS    /    10 SAMPLES PER LOOP')
for i,(k,L) in enumerate(lengths.items()):
    bg=[210,191][i%2]
    box(0,y,W,30,bg)
    words(22,y+18,k,16,1.1,35,'left')
    words(1575,y+18,('%0.1f m/s     /     '%speeds[k] if k in speeds else '')+'%0.1f s    /    %d FRAMES'%(L/30,L),13,1.25,54,'right')
    y+=30
    row(k,bg)
box(0,y,1600,9,32);y+=9
sheet=paper.crop((0,0,3200,y*2)).resize((1600,y),Image.Resampling.LANCZOS)
sheet.save('out/sheet.png',optimize=True)
print('plate dimensions',sheet.size)
sheet.resize((768,round(y*768/1600)),Image.Resampling.LANCZOS).save('tmp/layout.png')
