"""Proof layout. The black study uses the alpha of the same unlit renders."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from layout import W,DETAILS
H=3170
render=Image.open('tmp/proof.png').convert('RGBA')
paper=(208,204,196);gray=(168,165,158);ink=(32,31,29);light=(246,244,238)
page=Image.new('RGB',(W,H),paper)
d=ImageDraw.Draw(page)
def rect(x,y,w,h,color):d.rectangle((x,y,x+w-1,y+h-1),fill=color)
def text(x,y,string,size=15,color=ink,track=2,align=0):
    font=ImageFont.load_default(size)
    widths=[font.getlength(c)+track for c in string]
    x-=align*(sum(widths)-track)
    for c,w in zip(string,widths):
        d.text((int(x+.5),y),c,font=font,anchor='lm',fill=color)
        x+=w
def bar(y,title,note):
    rect(0,y,W,45,ink)
    text(26,y+22,title,16,light,2.3)
    text(1573,y+22,note,14,paper,1.9,1)
def man(x,base,f):
    outline=[(0,1800),(59,1787),(89,1743),(94,1677),(79,1623),(53,1590),(53,1541),(183,1501),(220,1450),(237,1298),(271,1169),(288,1030),(317,955),(312,888),(283,872),(254,938),(236,1011),(188,1160),(144,1285),(131,1126),(168,972),(168,779),(137,538),(138,475),(132,337),(88,88),(129,35),(129,0),(39,0),(26,72),(34,302),(28,445),(0,765)]
    points=outline+[(-u,v) for u,v in outline[-2::-1]]
    img=Image.new('RGBA',(330,840))
    inkdraw=ImageDraw.Draw(img)
    inkdraw.line([(165+3*u*f,830-3*v*f*.87462) for u,v in points],fill=(107,107,107,255) if x>1066 else (176,176,176,255) if x<533 else (74,74,74,255),width=4 if f>.1 else 3,joint='curve')
    im=img.resize((110,280),Image.Resampling.LANCZOS)
    page.paste(im,(x-55,base-277),im)
rect(0,0,W,72,ink)
text(25,35,'HAND OVER HAND',29,light,3.1)
text(401,36,'THE ONE LEFT BEHIND',15,paper,2.5)
text(1573,36,'SW-LINKEDONE    /    1 200 TRIANGLES    /    512 PX',15,light,2,1)
rect(0,72,1600,481,(191,187,179))
rect(0,553,W,352,paper)
for i,label in enumerate(['FRONT','PROFILE','BACK','THREE QUARTERS']):
    text(200+400*i,881,label,14,ink,2.1,.5)
bar(905,'READABILITY    /    3 M   +   10 M','FRONT    /    BACK    /    1.8 M FIGURE')
for i,col in enumerate([(0,0,0),(129,129,129),(249,248,242)]):
    x=i*533
    rect(x,950,534,557,col)
    tc=(174,174,174) if i==0 else (50,50,50) if i==1 else (111,110,105)
    man(x+476,1235,.16);man(x+476,1447,.048)
    text(x+23,981,'3 M',14,tc)
    text(x+23,1357,'10 M',14,tc)
    rect(x+23,1327,484,1,(53,53,53) if i==0 else (110,110,110) if i==1 else (213,211,203))
bar(1507,'SILHOUETTE','0   /   45   /   90   /   180  DEGREES')
rect(0,1552,W,200,light)
rect(0,1752,W,340,gray)
bar(1752,'RANGE OF MOTION','SKIN TESTS')
for i,label in enumerate(['BRACED','LONG REACH','ON BACK','CURLED']):
    text(200+400*i,2067,label,14,ink,2,.5)
bar(2092,'LIES    /    BREATH','3.0 S    /    90 FRAMES    /    30 FPS')
bar(2308,'CRAWLS    /    PULL AND DRAG','1.3 M/S    /    33 FRAMES    /    30 FPS')
for i in range(10):
    text(80+i*160,2282,'%02d'%(9*i),12,ink,2,.5)
    text(80+i*160,2581,'%02d'%round(3.3*i),12,ink,2,.5)
rect(0,2606,W,214,(23,22,21))
# Faint contact on the title plate only. No shadow on the character or the tests.
def ground():
    from garment import create
    from layout import view_mat
    m=create()
    film=Image.new('L',(W,481))
    for x,y,w,h,a,e in [(539,313,1010,429,26,14),(1305,312,516,437,151,58)]:
        q=view_mat(a,e)
        r=m.V@q
        scale=min(w/np.ptp(r[:,0]),h/np.ptp(r[:,1]))
        flat=m.V.copy();flat[:,2]=0
        screen=(flat@q-.5*(r.max(0)+r.min(0)))[:,:2]*[scale,-scale]+[x,y-72]
        for height,amount,blur in [(180,16,19),(85,24,9),(21,37,4),(7,51,1.8)]:
            shadow=Image.new('L',film.size)
            dc=ImageDraw.Draw(shadow)
            for f in m.F:
                if m.V[f,2].mean()<height:dc.polygon([tuple(z) for z in screen[f]],amount)
            mask=shadow.filter(ImageFilter.GaussianBlur(blur))
            page.paste((29,27,25),(0,72,W,553),mask)
ground()
main=render.crop((0,0,W,2820))
page.paste(main,(0,0),main)
bar(2820,'DETAILS','THE CLASP    /    TORN CLOTH    /    THE OTHER HANDS')
rect(0,2865,W,305,(178,175,168))
for j,y in enumerate(DETAILS):
    piece=render.crop((534,y-152,1066,y+153))
    page.paste(piece,(j*534,2865),piece)
for x in [532,1066]:rect(x,2865,2,305,ink)
page.paste((0,0,0),(0,1552,1600,1752),render.getchannel('A').crop((0,1552,1600,1752)))
page.save('out/sheet.png')
page.resize((960,1902),Image.Resampling.LANCZOS).save('tmp/small.png')
