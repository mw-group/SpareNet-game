# (name, horizontal bounds, row, view angles from the original coordinate axes)
plates=[
    ('head',8,540,0,[(165,5),(52,16)]),
    ('bell',555,1113,0,[(172,4),(39,23)]),
    ('goldBell',1132,1591,0,[(189,4),(-31,19)]),
    ('pine',9,504,1,[(148,12),(-12,20)]),
    ('twig',515,767,1,[(176,8),(-29,17)]),
    ('rock',779,1176,1,[(130,13),(-49,26)]),
    ('ball',1184,1591,1,[(185,17),(-33,25)]),
    ('house0',5,795,2,[(166,9),(36,21)]),
    ('house1',804,1597,2,[(203,12),(-28,16)])]
rows=[(0,427),(427,790),(790,1262)]
def slots(name,l,r,row,angles):
    h,b=rows[row];w=(r-l)/2
    for j,(a,e) in enumerate(angles):
        yield l+(j+.5)*w,(b+h)*.5-14,w-(32 if name in ("bell","house0","house1","ball","rock") else 14),b-h-102,a,e
def finish(boxes):
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    im=Image.open('tmp/studio.png').convert('RGBA')
    bg=Image.new('RGB',(1600,1262))
    for top,bottom in rows:
        y,x=np.mgrid[0:bottom-top,0:1600].astype('f')
        t=np.clip(y/((bottom-top)*.85)+.074*np.sin(x*.009+y*.002),0,1)**1.22
        C=np.array([174,208,235]);B=np.array([243,251,255])
        c=C+(B-C)*t[:,:,None]
        for cx,cy,w,h,name in boxes:
            if not top<cy<bottom:continue
            foot=cy+h*.5-top
            scale=.31
            if name=='twig':scale=.18
            if name=='pine':scale=.28
            if name=='head' or name.endswith('ell'):scale=.312
            if 'house' in name:scale=.36;foot-=18
            a=np.exp(-((x-cx)/(w*scale*1.5))**2-((y-foot)/(h*.069))**2)
            a2=np.exp(-((x-cx)/(w*scale))**2-((y-foot)/(h*.025))**2)
            c-=np.array([136,104,62])*((a*.39+a2*.36)[:,:,None])
        bg.paste(Image.fromarray(np.clip(c,0,255).astype('B')),(0,top))
    canvas=bg.convert('RGBA')
    canvas.alpha_composite(im.resize(canvas.size,Image.Resampling.LANCZOS))
    draw=ImageDraw.Draw(canvas)
    font=ImageFont.load_default(24)
    for name,l,r,row,angles in plates:
        x,y=(l+r)//2,rows[row][1]-32
        draw.text((x,y),name,fill=(29,61,94),anchor='mm',font=font,stroke_width=0)
    canvas.convert('RGB').save('out/sheet.png')
    # The same render without lighting at two representative play distances
    scene=Image.open('tmp/distance.png').convert('RGBA')
    paper=Image.new('RGB',scene.size,'#bad6ea');paper.paste(scene,mask=scene.getchannel('A'));paper.save('tmp/game.png')
if __name__=='__main__':
    import json
    finish(json.load(open('tmp/boxes.json')))
