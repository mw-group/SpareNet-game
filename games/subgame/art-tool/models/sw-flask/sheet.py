from PIL import Image,ImageDraw,ImageFont
plate=Image.open('tmp/proof.png').convert('RGBA')
both=Image.open('tmp/figures.png').convert('RGBA')
def bg(p,col=(133,130,126)):
    i=Image.new('RGB',p.size,col);i.paste(p,mask=p.getchannel('A'));return i
if __name__=='__main__':
    bg(plate.crop((0,0,2880,2670))).resize((1728,1602),Image.Resampling.LANCZOS).save('tmp/turns.png')
    bg(plate.crop((0,2670,2880,4280))).resize((1728,966),Image.Resampling.LANCZOS).save('tmp/grips.png')
    bg(both).resize((840,480),Image.Resampling.LANCZOS).save('tmp/full.png')
if __name__=='__main__':
    bg(Image.open('tmp/fit.png')).resize((1440,990),Image.Resampling.LANCZOS).save('tmp/options.png')

def compose():
    # The six hand insets, presentation turns and two actors are all crops of
    # the Cycles camera plates. Keep the unlit RGB and the original actor palettes.
    dark=(30,29,28); pale=(231,227,219); grey=(135,131,125); white=(244,241,235)
    black=(5,5,5)
    page=Image.new('RGB',(1600,2432),dark)
    d=ImageDraw.Draw(page)
    def typ(x,y,txt,sz,color=white,tracking=0,face='book',align='left'):
        f={'book':('Avenir.ttc',0),'heavy':('Avenir.ttc',4),'serif':('Baskerville.ttc',0),'ital':('Baskerville.ttc',2)}
        family,ix=f[face]
        try:font=ImageFont.truetype(family,sz,index=ix)
        except OSError:font=ImageFont.load_default(sz)
        width=font.getlength(txt) if tracking==0 else sum(font.getlength(c)+tracking for c in txt)-tracking
        if align=='right':x-=width
        if align=='center':x-=width/2
        if tracking==0:d.text((x,y),txt,font=font,fill=color,anchor='ls');return
        for c in txt:
            d.text((x,y),c,font=font,fill=color,anchor='ls')
            x+=font.getlength(c)+tracking
    def tile(x,y,w,h,col):d.rectangle((x,y,x+w-1,y+h-1),fill=col)
    def stamp(photo,x,y,w,h,fit=True):
        if fit:photo=photo.crop(photo.getbbox())
        factor=min(w/photo.width,h/photo.height)
        p=photo.resize((round(photo.width*factor),round(photo.height*factor)),Image.Resampling.LANCZOS)
        page.paste(p,(round(x-p.width/2),round(y-p.height/2)),mask=p.getchannel('A'))
    def flask(i):
        a=i%6*480;b=i//6*940
        return plate.crop((a,b,a+480,b+940))
    def small(i,p):
        a=i*480;b=1880 if p==1 else 2266
        return plate.crop((a,b,a+480,b+(380 if p==1 else 391)))
    typ(46,72,'The Dew Bottle',60,white,0,'serif')
    typ(1554,64,'SW-FLASK     /     160 MM',18,pale,3,'heavy','right')
    for i,(k,col,txt) in enumerate([(0,black,'NO KNOTS   /   FRONT'),(8,grey,'4 KNOTS   /   THREE-QUARTER'),(4,pale,'10 KNOTS   /   BACK')]):
        a=round(i*1600/3);b=round((i+1)*1600/3)
        tile(a,106,b-a,836,col)
        stamp(flask(k),(a+b)/2,507,416,730)
        typ((a+b)/2,916,txt,17,white if i<2 else dark,2,'heavy','center')
    typ(36,998,'Hemp cord',38,white,0,'serif')
    typ(765,994,'SW-FLASK-CORD   /   140 MM',15,pale,2,'heavy','right')
    typ(836,998,'Salt crystal',38,white,0,'serif')
    typ(1565,994,'SW-FLASK-SALT   /   30 MM',15,pale,2,'heavy','right')
    d.line((800,962,800,1008),fill=(98,95,90),width=1)
    for i,(kind,idx,col) in enumerate([(1,0,pale),(1,4,grey),(2,0,black),(2,3,grey)]):
        tile(i*400,1026,400,388,col)
        stamp(small(idx,kind),200+i*400,1220,348 if kind==1 else 325,315)
    # Three grounds at reduced size. The same camera angle in each for comparison.
    for j,col in enumerate([black,grey,pale]):
        a=round(j*1600/3);b=round((j+1)*1600/3)
        tile(a,1414,b-a,226,col)
        stamp(flask(9),a+101,1527,110,189)
        stamp(small(2,1),a+269,1527,155,130)
        stamp(small(1,2),a+436,1527,99,105)
    typ(38,1696,'At the first lamp',39,white,0,'serif')
    typ(1563,1692,'IN HAND     /     UNLIT',16,pale,3,'heavy','right')
    for row in [0,1]:
        y=1720+row*356
        tile(0,y,400,356,(181,177,169) if not row else (151,147,141))
        stamp(both.crop((840*row,0,840*(row+1),960)),205,y+163,321,293)
        typ(200,y+339,['HERO','GUIDE'][row],15,dark,3,'heavy','center')
        for j in range(3):
            x=400*(j+1)
            col=[(94,92,89),(204,201,192),(112,110,106)][j] if not row else [(42,41,40),(103,101,96),(54,53,51)][j]
            tile(x,y,400,356,col)
            cx=450+960*j
            cy=3080+790*row
            shot=plate.crop((cx-406,cy-360,cx+406,cy+362))
            stamp(shot,x+200,y+178,400,356,False)
    page.save('out/sheet.png')
    page.resize((960,1459),Image.Resampling.LANCZOS).save('tmp/layout.png')
if __name__=='__main__':compose()
