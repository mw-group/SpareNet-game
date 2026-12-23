import sys,glob,json
from PIL import Image,ImageDraw,ImageFilter,ImageFont
import numpy as np
def flatten(im,bg=(253,242,222)):
    base=Image.new('RGB',im.size,bg);base.paste(im,(0,0),im.getchannel('A'));return base
if sys.argv[1]=='bake':
    im=Image.open('tmp/far.png')
    for name,box,bg in [('dfront',(0,0,420,429),(105,51,38)),('dback',(420,0,840,429),(115,56,38)),('dside',(840,0,944,429),(113,58,37)),('dtop',(0,430,420,534),(125,65,37)),('dheap',(444,436,952,936),(150,99,72))]:
        from PIL import ImageFilter
        bake=flatten(im.crop(box),bg)
        if name=='dtop':bake=bake.transpose(Image.Transpose.ROTATE_90)
        bake=bake.filter(ImageFilter.UnsharpMask(radius=3.6,percent=82 if name=='dheap' else 60,threshold=4))
        bake.save('tmp/'+name+'.png')
if sys.argv[1]=='turn':
    for file in glob.glob('tmp/turn*.png'):flatten(Image.open(file)).save(file[:-3]+'jpg',quality=94)
if sys.argv[1]=='sheet':
    from layout import WIDTH, HEIGHT, cells,frames
    from pathlib import Path
    import forms
    from math import cos,sin,pi
    bg=(253,246,230);ink='#472535';red='#8d3239';dull='#815941';line='#CEB392'
    def typeface(px,num=5,face='Avenir Next'):
        return ImageFont.truetype('/System/Library/Fonts/'+face+'.ttc',px,index=num)
    def spaced(x,y,txt,px=16,spacing=3,color=red):
        font=typeface(px,2)
        for letter in txt:
            draw.text((x,y),letter,font=font,anchor='ls',fill=color)
            x+=font.getlength(letter)+spacing
    im=Image.new('RGB',(WIDTH,HEIGHT),bg)
    draw=ImageDraw.Draw(im)
    art=Image.open('tmp/catalogue.png').resize(im.size,Image.Resampling.LANCZOS)
    sw=flatten(Image.open('tmp/switch.png'),bg).resize((632,432),Image.Resampling.LANCZOS)
    sw.save('tmp/distance.png')
    stats=json.load(open('tmp/stats.json'))
    spaced(65,52,'V    /    HEART OF THE BRAMBLES',17,3)
    draw.text((60,132),'The Great Head Post Office',font=typeface(66,0,'Palatino'),fill=ink,anchor='ls')
    draw.text((1535,84),'UNLIT    /    GAME VIEW',font=typeface(19,2),fill=red,anchor='rs')
    draw.text((1535,127),'Shared 1024 px texture shown at 512 px',font=typeface(20),fill=dull,anchor='rs')
    for i,(name,x,y,w,h,*_) in enumerate(cells,1):
        draw.line((x,y,x+w,y),fill=line,width=2)
        draw.line((x,y,x+40,y),fill=red,width=4)
        draw.text((x+1,y+45),str(i).zfill(2),font=typeface(20,2),fill=red,anchor='ls')
        draw.text((x+56,y+46),'m5-'+name,font=typeface(26,2),fill=ink,anchor='ls')
        draw.text((x+w-2,y+45),str(stats[name][0])+' tris',font=typeface(19,5),fill=dull,anchor='rs')
    # Soft grounding outside the silhouettes only. All RGB on the objects comes from emission.
    for layer in (0,1):
        shadow=Image.new('L',im.size)
        sd=ImageDraw.Draw(shadow)
        for group in json.load(open('tmp/grounds.json')):
            for lo,mid,pts in group:
                if layer and mid>.15:continue
                shade=85 if layer else 42
                dx,dy=(1,2) if layer else (6,5)
                sd.polygon([(u+dx,v+dy) for u,v in pts],fill=shade)
                if lo<.02:
                    for u,v in pts:sd.ellipse((u-2,v-1,u+5,v+4),fill=shade)
        shadow=shadow.filter(ImageFilter.GaussianBlur(4 if layer else 14))
        im.paste((92,36,29),(0,0,WIDTH,HEIGHT),shadow)
    im.paste(art,(0,0),art.getchannel('A'))
    draw.line((64,3292,1536,3292),fill=line,width=2)
    spaced(64,3332,'VALLEY POST',16,3)
    draw.text((1536,3332),'Props shown at independent scales',font=typeface(18,5),anchor='rs',fill=dull)
    im.save('out/sheet.png')
    im.resize((900,1890),Image.Resampling.LANCZOS).save('tmp/overview.jpg',quality=95)
    notes=['# The Great Head Post Office','','One 1024 × 1024 JPEG is embedded byte-for-byte in all twelve files. The sheet uses the 512 × 512 reduction, with ground clipping and soft presentation shadows. Each view is scaled to fit.','','| Asset | Triangles | Limit | Connected shells |','| --- | ---: | ---: | ---: |']
    for name in forms.limits:
        n,count=stats[name][:2]
        notes.append(f'| m5-{name} | {n} | {forms.limits[name]} | {count} |')
    notes+=['','Shells count surfaces joined at mesh vertices before UV and normal splits. The desk includes its stool. The chute has four falling letters. Both far shells are closed.','','Most pigeonholes rely on painted depth. The rose and wax show facets up close, and the loose mail tapers into the floor at a few corners. At the 60 m switch the far drift loses some parcel edges and the rear shelf badge softens.','','Rebuild with `node blender.mjs make.py` from the project folder. Add `-- review` for six views per model in `tmp/`.']
    Path('out/notes.md').write_text('\n'.join(notes)+'\n')
