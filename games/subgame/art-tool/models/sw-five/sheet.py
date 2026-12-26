"""Print the 1600-pixel plate from the deliveries and the two reference GLBs."""
from proof import *
from PIL import ImageFont,ImageDraw
from functools import lru_cache

ink=(26,24,23);black=(0,0,0);paper=(230,226,215);white=(251,247,236)
mid=(128,125,119);charcoal=(41,39,37)
def font(sz,idx=5):
    try:return ImageFont.truetype('Avenir Next.ttc',sz,index=idx)
    except OSError:return ImageFont.load_default(size=sz)
def label(bg,x,y,s,size,colour,spacing=1,index=5,anchor='c'):
    f=font(size,index)
    g=ImageDraw.Draw(bg)
    w=sum(f.getlength(c)+spacing for c in s)-spacing
    x-={'c':w/2,'l':0,'r':w}[anchor]
    for c in s:
        g.text((x,y),c,fill=colour,font=f,anchor='lm')
        x+=f.getlength(c)+spacing
def line(bg,x,y,X,Y,c):ImageDraw.Draw(bg).line((x,y,X,Y),fill=c)
def ground(bg,y,y1,c,grain=0,x=0,x1=1600):
    if not grain:bg.paste(c,(x,y,x1,y1));return
    rng=np.random.default_rng(39+x+y)
    tint=(rng.normal(size=(y1-y,x1-x,1))*grain+np.array(c)).clip(0,255)
    bg.paste(Image.fromarray(tint.astype('uint8')),(x,y))
def plate():
    hero=Glb('refs/sw-hero.glb')
    weapons=loadset()
    height=[1.86,1.76,.79,.57,1.093]
    names=['GREAT RULE','MINUTE HAND','HOOK AXE','ROPE KNIFE','SWORD']
    @lru_cache(None)
    def weapon(i,angle,scale,el=0,black=False):
        return render(pieces(weapons[i]),scale,angle,el,ss=4 if scale<320 else 3,black=black)
    sheet=Image.new('RGB',(1600,2400),charcoal)
    middle=906
    # Facing pages. The broad silhouettes of the short tools need the same
    # visual weight as the two swords for this close study.
    for side,(groundcol,fg) in enumerate([(paper,ink),(black,paper)]):
        x=side*800
        ground(sheet,0,middle,groundcol,1.46 if not side else 0,x,x+800)
        for i,cx in enumerate([87,239,449,702]):
            q=weapon(i,90 if side==0 else -72,798/height[i],0 if not side else 5)
            paste(sheet,q,x+cx,436)
            label(sheet,x+cx,870,names[i],14,fg,1.55)
    # In-game comparison. Each trio is face, reverse and the supplied sword.
    y=middle
    for i,k in enumerate(keys):
        if i:line(sheet,i*400,y+16,i*400,y+46,(95,91,84))
        label(sheet,i*400+28,y+32,'SW-'+k.upper(),16,paper,2.1,5,'l')
        label(sheet,i*400+372,y+32,'%.2f m'%height[i],16,paper,1,7,'r')
    y+=63
    poses=[[(0,-19),(1,100),(2,84),(2,107)],
           [(0,118),(0,-16),(8,115),(9,52)],
           [(1,-11),(0,104),(8,-45),(7,-45)]]
    # Fit all actors and comparisons with exactly the same pixels per metre.
    scale=130;rh=306
    for row,(base,fg) in enumerate([(mid,white),(black,paper),(paper,ink)]):
        ground(sheet,y,y+rh,base,0 if base==black else 1.23)
        for i in range(4):
            x=i*400
            pose,az=poses[row][i]
            player=render(wield(hero,weapons[i],pose),scale,az,[4,10,3][row],ss=3)
            print('figure',row,i,player[0].size,flush=True)
            paste(sheet,player,x+(137 if i<2 else 119),y+rh-29,'base')
            for c,n,angle in [(283 if i<2 else 258,i,90),(326 if i<2 else 317,i,-90),(371,4,0)]:
                q=weapon(n,angle,scale)
                paste(sheet,q,x+c,y+rh-29,'base')
        y+=rh
    ground(sheet,y,y+57,charcoal)
    label(sheet,28,y+29,'SW-HERO    /    1.80 m',15,paper,1.8,5,'l')
    label(sheet,1572,y+29,'FRONT    /    BACK    /    SW-SWORD',15,paper,1.8,5,'r')
    y+=57
    ground(sheet,y,sheet.height,(206,202,192),1.5)
    for n,i in enumerate([0,1,4,2,3]):
        x=160+n*320
        q=weapon(i,0 if i==4 else 90,191,black=True)
        paste(sheet,q,x,2331,'base')
        label(sheet,x,2368,'SW-'+(keys+['sword'])[i].upper(),15,ink,1.7)
    sheet.save('out/sheet.png',compress_level=6)

def deliver():
    from validate import verify,spec
    from pathlib import Path
    lines=['# Weapons','',
        '| File | Mesh | Length | Triangles | Embedded JPEG | Connected shells |',
        '| --- | --- | --- | --- | --- | --- |']
    for key,(name,limit,low,high) in spec.items():
        filename='sw-'+key+'.glb'
        obj=Glb('out/'+filename)
        verify(key,obj)
        count=len(obj.mesh[0][1])
        w,h=obj.tex.size
        lines.append(f'| {filename} | {name} | {(high-low)/1000:.2f} m | {count} / {limit} | {w} × {h} | 1 |')
    plate()
    with Image.open('out/sheet.png') as sheet:
        assert sheet.size==(1600,2400)
        sheet.verify()
    notes='\n\nEach GLB has its own unlit texture with 10 px between UV islands. All four surfaces are closed, with no loose parts. The origin is the right grip. The blade points up +Y and the leading edge faces +Z.\n\nThe clock boss could not be round at 15 cm across within the stated 8 cm height. I flattened the underside and placed the 4 cm bore at +10 cm to clear the fingers. The outer rim spans roughly +5.4 to +17.1 cm.\n\nThe knife’s pinhole nearly disappears at play size. The loose cloth on the clock hand still looks a little stiff from the side.\n\nThe upper views are enlarged individually. The three ground tests use one scale for the hero, both faces and the reference sword. The silhouettes share a second common scale.\n'
    Path('out/notes.md').write_text('\n'.join(lines)+notes,encoding='utf-8')

if __name__=='__main__':deliver()
