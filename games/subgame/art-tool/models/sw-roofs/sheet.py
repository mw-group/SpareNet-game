"""python3 sheet.py     Decode, validate and present the files in out/."""
from house import *
from metrics import stats,ratios
from check import collisions
from PIL import ImageDraw,ImageFont
import sys

rule=(168,156,138)
umber=(102,84,65)
pale=(215,208,196)
def line(x,y,x2,y2,fill=rule,width=1):
    draw.line((x,y,x2,y2),fill,width)
def label(x,y,txt,px=18,col=ink,tracking=0,anchor='left'):
    f=font(px)
    w=sum(f.getlength(i) for i in txt)+tracking*(len(txt)-1)
    if anchor=='center':x-=w/2
    if anchor=='right':x-=w
    for i in txt:
        draw.text((round(x),y),i,font=f,fill=col,anchor='lm')
        x+=f.getlength(i)+tracking
def caption(x,y,w,t):
    label(x+w/2,y,t,17,ink,1.23,'center')
def photos():
    s=exterior()
    label(34,39,'THE WEIGHING GATE',18,umber,3.4)
    label(800,39,'Stone slate roofs',35,ink,.35,'center')
    label(1566,39,'8 m  x  6 m     /     32°',18,umber,1.7,'right')
    line(34,77,1566,77)
    sheet.paste(shot(s,(1042,633),'street'),(0,84))
    sheet.paste(shot(exterior(old=True),(546,328),'street'),(1052,89))
    caption(1054,426,546,'Original board')
    line(1076,450,1566,450)
    for i,far in enumerate([False,True]):
        test=exterior(far=far)
        eye=norm(np.array([.44,-.86,.37]))*45+[0,0,2.46]
        shot45=render(test,(270,194),eye,[0,0,2.46],fov=16.8)
        sheet.paste(shot45,(1053+270*i,466))
        caption(1053+270*i,681,270,['Near  /  45 m','Far  /  45 m'][i])
    caption(0,723,1042,'Street level     /     3.2 m wall     /     1.8 m figure')
    line(1049,105,1049,711)
    line(34,751,1566,751)
    sheet.paste(shot(s,(635,489),'above'),(0,769))
    sheet.paste(shot(s,(444,489),'under'),(637,769))
    sheet.paste(shot(inside(),(517,489),'room'),(1083,769))
    caption(0,1286,635,'High ground  /  25 m')
    caption(637,1286,444,'Below the eave')
    caption(1083,1286,517,'Inside the gable')
    line(34,1315,1566,1315)
    if 'test' in sys.argv:
        compare(sheet.crop((0,0,1600,1320)),'layout')
        return
    # A close, high oblique view of installed slates, without studio lighting.
    aim=np.array([0,-1.50,4.23]);eye=aim+np.array([1.26,-3.26,3.05])
    pic=render(s,(1600,496),eye,aim,fov=72,ss=2)
    sheet.paste(pic,(0,1334))
    line(0,1830,1599,1830,umber,2)

def models():
    y=1832
    draw.rectangle((0,y,1599,y+69),fill=pale)
    label(34,y+34,'INDIVIDUAL PARTS',20,ink,2.4)
    label(987,y+34,'NEAR',16,umber,2.4,'right')
    label(1565,y+34,'FAR',16,umber,2.4,'right')
    y+=70
    for i,n in enumerate(limits):
        height=[242,242,246,222,236,307,355,207][i]
        for far,(xx,w) in enumerate([(12,986),(1010,578)]):
            k=n+('-far' if far else '')
            a=parts(k)
            views=[(-10,54),(166,31)]
            if n=='ridge':views=[(-17,27),(147,21)]
            if n=='eave':views=[(-10,26),(21,-39)]
            if n=='verge':views=[(57,32),(124,-26)]
            if n=='weight':views=[(-12,58),(152,25)]
            if n=='beam':views=[(-11,-21),(163,-16)]
            for j,view in enumerate(views):
                pic=render(a,(w//2,height-53),localview(*view),ss=3,fit=.938)
                sheet.paste(pic,(xx+j*w//2,y+6))
            t='sw-roof-'+k
            line(xx+16,y+height-25,xx+w//2-135,y+height-25)
            line(xx+w//2+135,y+height-25,xx+w-16,y+height-25)
            label(xx+w/2,y+height-25,t,19,ink,.65,'center')
        y+=height
    line(1004,1902,1004,y-11)
    line(34,y+10,1566,y+10)
    label(34,y+42,'GATE.JPG     /     1024 x 1024',16,umber,1.85)
    label(1566,y+42,'UNLIT     /     16 GLB FILES',16,umber,1.85,'right')
    return y+76

def notes():
    lines=['# Stone slate roofs','',
        'All 16 GLBs use one unmodified 1024 x 1024 JPEG. I extracted each image buffer view and compared it byte for byte with `refs/gate.jpg`. The SHA-256 of the original and all 16 copies is','',
        '`'+digest+'`','',
        'Each file contains one mesh named `hard` and one material named `set`. Shell counts use shared geometric edges after welding UV and normal splits. Tone is the area-weighted mean of the RGB channels, including undersides.','',
        '| Part | Triangles, near / far | Shells, near / far | Tone, near / far |',
        '| --- | ---: | ---: | ---: |']
    for key in limits:
        for suffix in ('','-far'):
            x,u=read(key+suffix)
            assert not collisions(x), (key,suffix,collisions(x))
        a=stats(key);b=stats(key+'-far')
        assert max(a[-1],b[-1])<=1.5
        lines.append('| sw-roof-'+key+' | '+' | '.join(f'{round(x)} / {round(y)}' for x,y in zip(a[:3],b[:3]))+' |')
    for suf in ['','-far']:
        for name,step in [('ridge',[4,0,0]),('verge',[0,1,0])]:
            x=read(name+suf)[0]
            assert not collisions(x,x+step)
        profile=None
        for key in list(limits)[:3]:
            panel=read(key+suf)[0]
            for side in [-2,2]:
                cut=np.unique(panel[panel[:,:,0]==side][:,1:],axis=0)
                if profile is None:profile=cut
                assert np.array_equal(cut,profile)
            for other in list(limits)[:3]:
                assert not collisions(panel,read(other+suf)[0]+[0,1,0])
            for side in [-1,1]:
                edge=(read('verge'+suf)[0]+[2,0,0])*[side,1,1]
                assert not collisions(panel,edge)
            assert not collisions(panel+[0,.256,0],read('eave'+suf)[0])
    lines.extend(['','The slate side profiles match exactly at both detail levels. I checked all nine 1 m stacking combinations for triangle crossings. The preview fits the ridge and verge ends to the gable, with a 12 cm centre sag. The walls, lining, figure and original board are presentation geometry. The sheet renderer reads the finished GLBs and uses their embedded atlas.','',
    '## Limitations','',
    'The distant net loses individual cords. Overhead, its projected area overlaps the near mesh by about '+str(ratios('weight')[0])+'% by intersection over union. The 85% target also fails at some end-on and grazing angles on other parts. The far eave, beam and net retain separate surfaces. The far damaged panel loses the distinct opening. The fixed atlas uses shared samples, so separate 8 px gutters are not universal.','',
    'Rebuild with `node blender.mjs make.py`, then run `python3 sheet.py` in this folder.'])
    (out/'notes.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
    sheet=Image.new('RGB',(1600,4200),paper)
    draw=ImageDraw.Draw(sheet)
    notes()
    photos()
    if 'test' not in sys.argv:
        y=models()
        sheet=sheet.crop((0,0,1600,y))
        sheet.save(out/'sheet.png')
        for i,(top,end) in enumerate([(0,1320),(1320,2680),(2680,y)]):
            compare(sheet.crop((0,top,1600,end)),f'proof{i}')
        print(sheet.size)
