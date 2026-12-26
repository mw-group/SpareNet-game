# Optional rebuild of the contact sheet's type image using the system Python bundled Pillow font.
from PIL import Image, ImageDraw, ImageFont
import json
canvas=Image.new('L',(1600,300),0)
draw=ImageDraw.Draw(canvas)
def label(x,y,text,size=14,sp=2,align='left'):
    f=ImageFont.load_default(size=size)
    u=sum(f.getlength(a)+sp for a in text)
    if align=='center':x-=u/2
    if align=='right':x-=u
    for a in text:
        draw.text((round(x),y),a,font=f,fill=255,anchor='lm')
        x+=f.getlength(a)+sp
label(30,34,'THE LETTER WRITER',31,3)
label(1568,34,'AT THE END OF THE CLIFF PATH',16,2,'right')
for x,s in zip((190,595,986,1390),['FRONT','PROFILE','BACK','THREE QUARTERS']):
    label(x,86,s,13,2,'center')
label(27,126,'EYE LEVEL     /     2.5 M',14,2)
label(1568,126,'LISTENING',14,2,'right')
for k,(n,d,f) in enumerate([('STAY','6.0',180),('TALK','4.0',120),('READ','2.6',78),('FLINCH','1.2',36)]):
    label(28,161+k*38,n,16,2)
    label(1570,161+k*38,d+' S      /      '+str(f)+' FRAMES      /      30 FPS',13,1.5,'right')
canvas.save('lettering.png')
