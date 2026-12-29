# Flat playtest paints. Each swatch is a reusable tiling UV island.
palette={
'jade':'478c82','sage':'95bba6','rust':'b45138','clay':'d48054','sand':'d39949',
'jadefloor':'779590','rustfloor':'987269','sandfloor':'b79d7d','asphalt':'606f78','clayfloor':'bd8b69',
'steel':'354955','rail':'efac37','signal':'ffad19','crate':'445664','barrier':'e4bf76',
'slope':'a7b1ac','mesh':'384450','safe':'293943','vault':'253843','turbine':'bf4430',
'glass':'61b6c5','head':'3e4950','stone':'b9b2a2','rock':'a5553a','window':'97c2b9',
'jade2':'2b625f','rust2':'843b32','sand2':'986236','pipe':'773930','basalt':'693c36'}
def slot(c):
    n=list(palette).index(c)
    return (n%5*204+12,n//5*170+10)
def paint():
    import numpy as np
    from PIL import Image,ImageDraw
    import math
    out=Image.new('RGB',(1024,1024))
    for key,col in palette.items():
        w,h=204,170
        x,y=np.meshgrid(np.arange(w)-12,h-10-np.arange(h))
        rgb=np.array([int(col[k:k+2],16) for k in (0,2,4)],float)
        a=np.full((h,w,3),rgb)
        def setc(cond,c):a[cond]=c
        def scale(cond,t):a[cond]*=t
        if key in ('jade','sage','rust','clay','sand','stone','rust2','jade2','sand2'):
            scale(y<34,.74)
            scale(y<6,.69)
            setc((y>=35)&(y<38),[233,222,188] if key!='jade' else [182,226,207])
            scale((y>=38)&(y<=40),.72)
            scale((y>=92)&(y<96),.85)
            scale((x%80<3)&(y>40),.9)
        if key in ('crate','barrier','rail','head','signal','steel','glass'):
            scale((y%20<3),.74)
        if key=='glass':
            scale((x+y//2)%40<8,1.17)
            scale((x%40<3),.43)
        if key in ('crate','barrier'):
            setc((y>=(28 if key=='crate' else 11))&(y<(35 if key=='crate' else 17)),[230,168,67])
            scale((x%20<3),.68)
            scale(y<3,.64)
        if key in ('rail','head','barrier','signal'):
            k={'head':0,'barrier':11,'signal':3,'rail':0}[key]
            f=(y>=k)&(y<k+6)
            setc(f,[247,177,51])
            setc(f&((x+y)%12<6),[52,51,44])
        if key in ('rock','basalt'):
            for n in range(5):
                scale(((y+2*x//23+8*int(n%2))%60>=n*12)&((y+2*x//23+8*int(n%2))%60<(n+1)*12),[.85,.98,1.05,1.15,1.0][n])
        if key=='window':
            setc(y<20,[62,106,102])
            setc((y>=20)&(y<58),[45,74,79])
            setc((y>23)&(y<55)&(x%20>2),[96,156,157])
            setc((y>23)&(y<55)&(x%20>2)&((x+y//3)%20<6),[144,188,179])
            setc((y>61)&(y<65),[207,240,208])
        if key=='mesh':
            setc(((x+y)%8==0)|((x-y)%8==0),[133,144,137])
            setc((x%20<2)|(y%30<2),[37,45,53])
            setc((y>=54)&(y<59),[226,140,52])
        if key=='slope':
            setc((y<3)|(y>=53)&(y<=56),[246,183,65])
            scale(x%10<2,.7)
        if key=='pipe':
            for n,r in ((13,6),(40,7),(54,4)):
                setc(abs(y-n)<r,[49,44,49])
                setc(abs(y-n)<r-2,[159,80,56] if n!=40 else [219,143,66])
                setc(y==n+2,[243,183,119])
            scale(x%40<3,.6)
        # grid and 4 m survey crosses
        grid=(x%20==0)|(y%20==0)
        scale(grid,.81 if 'floor' in key or key=='asphalt' else .84)
        scale(((x%20==1)|(y%20==1))&(~grid),1.04)
        scale(((x%80==0)&((y+3)%80<=6))|((y%80==0)&((x+3)%80<=6)),1.36)
        im=Image.fromarray(np.uint8(a.clip(0,255)))
        g=ImageDraw.Draw(im)
        if key in ('vault','safe'):
            dark='#1e2b35';rim='#839594';light='#cbdbcb';gold='#edac40'
            def disc(r,col):g.ellipse((102-r,85-r,102+r,85+r),fill=col)
            if key=='safe':
                g.rectangle((32,15,172,155),fill=dark,outline=rim,width=6)
                g.rectangle((40,23,164,147),fill='#455963',outline=gold,width=3)
                for i in (30,119):g.rectangle((33,i,48,i+19),fill=light)
                g.rectangle((142,63,159,107),fill=dark)
                g.rectangle((146,67,155,81),fill=gold)
                for r,c in [(36,dark),(32,rim),(29,dark),(20,rim),(13,dark),(10,gold)]:disc(r,c)
            else:
                for r,c in [(74,dark),(71,rim),(69,dark),(63,gold),(61,dark),(58,light),(56,'#51656b'),(46,'#465a63'),(37,rim),(35,'#495f65')]:disc(r,c)
                for i in range(32):
                    t=math.pi*i/16
                    def pt(r):return (102+round(r*math.cos(t)),85+round(r*math.sin(t)))
                    g.line([pt(65),pt(68)],fill=light,width=2)
                    if i%4==0:
                        g.line([pt(23),pt(57)],fill=dark,width=9)
                        g.line([pt(26),pt(55)],fill=rim,width=5)
                        g.line([pt(45),pt(57)],fill=gold,width=5)
                for r,c in [(25,dark),(23,light),(20,'#667779'),(15,dark),(11,rim),(8,dark),(6,gold)]:disc(r,c)
        if key=='turbine':
            for i in range(5):
                u=14+i*39
                g.rectangle((u,9,u+7,162),fill='#77382e')
                g.rectangle((u,9,u+2,162),fill='#e08358')
        ox,oy=slot(key)
        out.paste(im,(ox-12,oy-10))
    out.save('tmp/grid.jpg',quality=98,subsampling=0)
if __name__=='__main__':paint()
