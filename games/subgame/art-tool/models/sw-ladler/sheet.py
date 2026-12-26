"""Typeset contact sheet. Cycles renders all 67 exposures on one clear plate."""
from PIL import Image,ImageDraw,ImageFont
from plate import *
def letter(draw,x,y,st,size,fill,gap=1.6,align='left'):
    font=ImageFont.load_default(size*2)
    tw=sum(font.getlength(c)+2*gap for c in st)-2*gap
    x=x*2-({'left':0,'center':.5,'right':1}[align])*tw
    for c in st:
        draw.text((round(x),y*2),c,font=font,fill=fill,anchor='lm')
        x+=font.getlength(c)+2*gap
def man(d,x,baseline,height,c):
    pts=[(0,0),(.021,.005),(.036,.021),(.039,.06),(.028,.089),(.023,.104),(.030,.12),(.092,.15),(.115,.196),(.133,.327),(.163,.487),(.16,.526),(.144,.547),(.132,.504),(.126,.469),(.091,.358),(.073,.266),(.062,.382),(.077,.476),(.077,.582),(.068,.719),(.076,.802),(.068,.938),(.089,.986),(.088,1),(.041,1),(.039,.935),(.027,.81),(.032,.722),(.012,.602),(0,.534)]
    points=pts+[(-a,b) for a,b in pts[::-1]]
    d.line([((x+a*height)*2,(baseline+(b-1)*height)*2) for a,b in points],c,width=3 if height>100 else 2,joint='curve')
def compose():
    canvas=Image.new('L',(W*2,Height*2),185);d=ImageDraw.Draw(canvas)
    def band(y,b,fill,x=0,width=W):d.rectangle((2*x,2*y,2*(x+width),2*b-1),fill)
    def label(*args):letter(d,*args)
    def cap(x,y,s,col):label(x,y,s,12,col,1.6,'center')
    band(0,77,21)
    label(28,38,'THE LADLER',31,243,5)
    label(1574,38,'COLD FOUNDRY     /     CASTER      01',15,207,2.4,'right')
    band(77,598,193)
    for x,s in [(157,'FRONT'),(614,'PROFILE'),(1068,'BACK'),(1402,'THREE QUARTERS')]:cap(x,572,s,46)
    band(598,942,0)
    for i,s in enumerate(['45°     /     LOADED','135°     /     SPILL','270°     /     PROFILE','RETURN     /     EMPTY']):cap(200+i*400,919,s,176)
    for i,b in enumerate([0,122,235]):
        x=i*534
        band(942,1342,b,x,534)
        c=[153,52,114][i]
        man(d,x+273,1281,297,c);man(d,x+460,1270,89.1,c)
        cap(x+191,1314,'3 m    /    1.80 m',c)
        cap(x+418,1314,'10 m',c)
        band(942,943,[83,155,200][i],x,534)
    band(1342,1640,172)
    for x,t in zip([154,475,753,1033,1401],['BACKSWING    45°','REACH    2.30 m','OVERHEAD','LEDGE    -0.30 m','PRONE']):cap(x,1620,t,34)
    for i,(name,t) in enumerate(clips.items()):
        y=1640+i*158
        band(y,y+34,29)
        label(20,y+17,name.upper(),14,237,2.4)
        label(1580,y+17,['FULL     /     3.0 s','FULL     /     1.0 m/s     /     1.6 s','EMPTY     /     2.0 s','EMPTY     /     2.4 m/s     /     1.0 s'][i],13,210,1.3,'right')
        band(y+34,y+158,[190,167,138,182][i])
    for j,txt in enumerate(['FRONT','45°','PROFILE','BACK']):
        band(2272,2444,229 if j%2==0 else 203,j*400,400)
        cap(200+j*400,2422,'FULL     /     '+txt+'     /     EMPTY',51)
    band(2444,2482,21)
    label(20,2463,'SILHOUETTES    /    10 m',12,185,2)
    label(1580,2463,'2 800 TRIANGLES      /      1 024 PX      /      30 FPS',12,182,1.8,'right')
    plate=Image.open('tmp/exposures.png').convert('RGBA')
    if plate.size!=canvas.size:plate=plate.resize(canvas.size,Image.Resampling.LANCZOS)
    values=plate.convert('L')
    values.paste(0,(0,4544,W*2,Height*2))
    canvas.paste(values,mask=plate.getchannel('A'))
    canvas.resize((W,Height),Image.Resampling.LANCZOS).save('out/sheet.png')
if __name__=='__main__':compose()
