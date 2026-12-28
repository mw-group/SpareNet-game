import math,json
width=1600
height=2310
layouts={
    'hut':(40,112,926,402,(157,7),(-20,11)),
    'palm':(992,112,568,402,(22,7),(-144,19)),
    'arch':(40,578,926,357,(12,7),(144,17)),
    'palm2':(992,578,568,357,(7,6),(135,25)),
    'canoe':(40,998,1520,232,(-9,9),(150,21)),
    'canoe2':(40,1292,1520,232,(10,9),(-150,21)),
    'wreck':(40,1586,1520,328,(10,9),(-153,17)),
    'pier':(40,1976,1520,267,(-22,9),(147,21))
}
def pictures():
    return {name:[(x+(j*.5+.25)*w,y+h/2,w*.5-31,h-16,*angle) for j,angle in enumerate(angles)] for name,(x,y,w,h,*angles) in layouts.items()}
def far():
    # 60 degree horizontal FOV on a 1440 px display
    scale=720/math.tan(math.pi/6)
    def shot(x,y,dist,a,e):
        return (x,y,scale/dist,a,e)
    p={}
    for i,(name,dist,angle,el) in enumerate([('palm',25,12,2),('palm2',23,14,4),('hut',21,157,2),('canoe',9,12,11),('canoe2',9,151,12),('pier',60,16,5),('wreck',62,10,3),('arch',62,12,3)]):
        loc=[(158,204),(478,204),(990,204),(380,526),(1080,526),(237,751),(725,751),(1195,751)][i]
        p[name]=[shot(*loc,dist,angle,el),shot(i*180+90,980,80,angle,el)]
    # pack wide silhouettes across the last two rows separately
    for j,n in enumerate(('pier','wreck','arch')):
        p[n][1]=shot(240+485*j,1167,80,175,5)
    return p
if __name__=='__main__':
    import numpy as np
    from PIL import Image,ImageDraw,ImageFilter,ImageFont
    W,H=width,height
    y,x=np.mgrid[0:H,0:W]
    bg=np.zeros((H,W,3),dtype=np.float32)
    bg[:]=[248,246,235]
    glow=1-np.exp(-((x-W*.53)/1111)**2-((y-H*.41)/1600)**2)
    bg+=glow[:,:,None]*[-34,-7,0]
    sheet=Image.fromarray(np.uint8(bg)).convert('RGBA')
    # blurs below each model are only part of the studio backdrop
    for rad,alpha in [(16,25),(6,15)]:
        mask=Image.new('L',(W,H));brush=ImageDraw.Draw(mask)
        for key,spots in json.load(open('tmp/projection.json')).items():
            for triangles in spots:
                for tri in triangles:
                    brush.polygon([tuple(t) for t in tri],fill=alpha)
        sheet.paste('#462e28',mask=mask.filter(ImageFilter.GaussianBlur(rad)))
    sheet.alpha_composite(Image.open('tmp/exhibit.png').resize(sheet.size,Image.Resampling.LANCZOS))
    labels=Image.new('RGBA',(W*2,H*2))
    draw=ImageDraw.Draw(labels)
    ink='#17414a';accent='#d85d3b';cool='#638b86'
    def write(x,y,s,size,weight=.4,color=ink,anchor='mm',track=0):
        font=ImageFont.load_default(size=2*size)
        if track:
            for c in s:
                draw.text((2*x,2*y),c,fill=color,font=font,anchor='lm',stroke_width=round(2*weight))
                x+=font.getlength(c)/2+track
        else:draw.text((2*x,2*y),s,fill=color,font=font,anchor=anchor,stroke_width=round(2*weight))
    def line(x1,y1,x2,y2):
        draw.line([(2*x1,2*y1),(2*x2,2*y2)],fill='#a3bdb1',width=2)
    # painted sun mark
    draw.pieslice((108,63,207,162),180,360,fill=accent)
    for off in [126,141]:
        draw.line([(99+i,off+5*math.sin(i*.081)) for i in range(117)],fill=accent,width=7)
    write(126,53,'Ebbcourt',42,1.25,anchor='lm')
    write(1334,54,'LOW TIDE',23,.51,color=cool,track=4)
    line(342,55,1296,55)
    for key,(x,y,w,h,*_) in layouts.items():
        cy=y+h+15
        space=27+len(key)*7.3
        write(x+w/2,cy,key,25,.63)
        line(x+25,cy,x+w/2-space,cy)
        line(x+w/2+space,cy,x+w-25,cy)
    sheet.alpha_composite(labels.resize((W,H),Image.Resampling.LANCZOS))
    sheet.convert('RGB').save('out/sheet.png')
