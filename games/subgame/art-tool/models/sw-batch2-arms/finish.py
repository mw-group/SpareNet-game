"""Typeset the unlit Blender render at its supersampled resolution and make the delivery sheet."""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import verify
def sheet():
    s=2
    art=Image.open('tmp/exhibits.png').convert('RGB')
    assert art.size==(3200,7592)
    W=1600
    charcoal=(37,35,34); pale=(240,237,230)
    book=Image.new('RGB',(s*W,s*3876),charcoal)
    book.paste(art.crop((0,0,3200,2480)),(0,0))
    book.paste(art.crop((0,2480,3200,7592)),(0,s*1320))
    d=ImageDraw.Draw(book)
    def rule(x0,x1,y,color): d.line((x0*s,y*s,x1*s,y*s),color,width=2)
    def text(x,y,label,size,space,color,align=0):
        f=ImageFont.load_default(size*s)
        length=sum(f.getlength(ch)+space*s for ch in label)-space*s
        xx=x*s-length*align
        for ch in label:
            d.text((round(xx),round(y*s+size*.36*s)),ch,font=f,fill=color,anchor='ls')
            xx+=f.getlength(ch)+space*s
    d.rectangle((0,0,3200,s*90),fill=charcoal)
    text(39,44,'THE WEIGHT OF WORK',33,3.3,pale)
    text(1560,46,'FIVE HAND TOOLS    /    UNLIT',16,2.1,pale,1)
    def caption(x,y,n,label):
        text(x,y,n+'   /   '+label,17,2,charcoal,.5)
    caption(214,141,'01','LONG LADLE')
    caption(829,141,'02','SPRUE SPIKE')
    caption(1421,141,'05','HOUSE PROP')
    caption(829,412,'04','SMOOTHING IRON')
    caption(829,736,'03','HAND SCALE')
    text(41,1280,'AT SCALE',24,2.5,pale)
    text(1559,1281,'SWORD   1.093 M     /     HERO   1.80 M     /     160 PX PER METRE',15,1.8,pale,1)
    for k,(ink,line) in enumerate([(pale,(51,49,49)),(pale,(149,146,141)),(charcoal,(198,194,187))]):
        top=1320+852*k
        for j,item in enumerate(['LADLE','SPIKE','SCALE','IRON','PROP']):
            text(160+j*320,top+28,'SW-'+item,14,2,ink,.5)
            rule(28+j*320,292+j*320,top+422,line)
        text(800,top+453,['BLACK','GREY','PAPER'][k],12,2.1,ink,.5)
    book=book.resize((W,3876),Image.Resampling.LANCZOS)
    book.save('out/sheet.png',compress_level=7)
def notes():
    output=Path('out/notes.md')
    if output.exists():return
    output.write_text("""# The weight of work

Each GLB has its own 512 × 512 JPEG, embedded once as unlit base colour. Shell counts are per mesh, with UV seams joined.

| File | Triangles | Shells |
| --- | ---: | ---: |
| sw-ladle.glb | 554 / 560 | 2 |
| sw-spike.glb | 260 / 260 | 1 |
| sw-scale.glb | 584 / 600 | 10 |
| sw-iron.glb | 474 / 480 | 2 |
| sw-prop.glb | 404 / 420 | 1 |

Hide `lead` (38 triangles) after pouring. The 18-triangle `sole` uses `Washi_button_glow`. Show only one of `still` and `swung`. Each has 292 triangles and five shells comprising the beam and hook, three chains and the pan.

The sheet uses the hero’s `gripR` socket. The grey row shows the empty ladle, throw wind-up and extended pan. The sword comparisons and hero rows use 160 pixels per metre.

**What still bothers me**  
The pan’s twelve sides show at menu distance. The rag binding reads clearly up close, but the thread and the ladle’s finger hollows disappear first at game distance.
""",encoding='utf8')
if __name__=='__main__':
    for path in sorted(Path('out').glob('*.glb')):verify.read(path,False)
    sheet()
    notes()
