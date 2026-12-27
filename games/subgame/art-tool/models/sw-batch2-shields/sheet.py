"""The orthographic lineup on the three grounds uses 208 px/m throughout."""
from proof import *

ink='#272622'
paper='#ede9df'

def line(d,xy,content,size,color,anchor='lm',spacing=0,font='Avenir Next.ttc',index=2):
    try:f=ImageFont.truetype(font,size,index=index)
    except OSError:f=ImageFont.load_default(size=size)
    x,y=xy
    if spacing<=0:
        d.text((x,y),content,font=f,anchor=anchor,fill=color)
        return
    adv=[d.textlength(c,font=f) for c in content]
    width=sum(adv)+spacing*(len(content)-1)
    x-=width*{'l':0,'m':.5,'r':1}[anchor[0]]
    for c,a in zip(content,adv):
        d.text((round(x),y),c,font=f,anchor='lm',fill=color)
        x+=a+spacing

def sheet(sets):
    im=Image.new('RGB',(1600,2080),paper)
    d=ImageDraw.Draw(im)
    hero=GLB('refs/sw-hero.glb')
    lid=gltfparts(GLB('refs/sw-lid.glb'))
    for j,parts in enumerate(sets):
        top=574*j
        d.rectangle((0,top,1599,top+573),fill=('#b7b2aa','#c8c4bc')[j])
        d.rectangle((0,top,1599,top+74),fill=ink)
        line(d,(40,top+35),['sw-mold','sw-slab'][j],48,paper,font='Baskerville.ttc',index=0)
        line(d,(285,top+41),['CAST IRON    /    LEAD','PAVING STONE'][j],17,paper,spacing=3)
        line(d,(1558,top+41),['392 + 27 TRIANGLES     /     512 × 512','360 TRIANGLES     /     512 × 512'][j],16,paper,'rm',spacing=2)
        ppm=[717,522][j]
        draw(im,parts,(16,top+83,478,436),ppm,23 if not j else 16,14 if not j else 10,ss=3)
        draw(im,parts[:1],(500,top+83,190,436),ppm,90,0,ss=3)
        draw(im,parts[:1],(694,top+83,440,436),ppm,144 if not j else 151,14,ss=3)
        clip,t,az,el=[('parry',.755,25,2),('guard',.53,-48,6)][j]
        figures=hero_with(hero,parts[:1],clip,t)
        draw(im,figures,(1152,top+85,436,436),240,az,el,ss=3,fit=True)
        for x,caption in zip((255,595,914,1370),
            (('FRONT   /   WITH PRINT','PROFILE','BACK','PARRY'),('ROAD FACE','PROFILE','BACK','GUARD'))[j]):
            line(d,(x,top+541),caption,15,ink,'mm',spacing=3)
    y=1148
    d.rectangle((0,y,1599,y+64),fill=ink)
    line(d,(39,y+34),'SAME SCALE',18,paper,spacing=3)
    line(d,(1558,y+34),'UNLIT     /     LEFT HAND     /     HERO  1.80 M',16,paper,'rm',spacing=2)
    y+=65
    for i,(bg,fg) in enumerate([('#000000','#dcd8d1'),('#827f7b','#fcf8f1'),('#edeae2',ink)]):
        x=round(i*1600/3)
        d.rectangle((x,y,round((i+1)*1600/3)-1,2079),fill=bg)
        for k,(mid,tag,parts) in enumerate(zip((94,259,433),('sw-mold','sw-lid','sw-slab'),[sets[0][:1],lid,sets[1]])):
            line(d,(x+mid,y+39),tag,19,fg,'mm',spacing=1.4,index=5)
            for row in range(2):
                draw(im,parts,(x+mid-84,y+67+row*190,168,168),208,180*row,0,ss=4)
        for j,parts in enumerate(sets):
            poses=[[('ready',.37,9,2),('guard',.65,-36,6)],
                   [('guard',.49,131,4),('guard',.48,134,6)],
                   [('guard',.51,-43,6),('ready',.49,9,0)]]
            clip,t,az,el=poses[i][j]
            figures=hero_with(hero,parts[:1],clip,t)
            draw(im,figures,(x+3+263*j,y+428,264,410),208,az,el,ss=3)
    im.save('out/sheet.png')

if __name__=='__main__':sheet(exported())
