"""Original line art for the atlas. Coordinates are given in local texels."""
from PIL import Image,ImageDraw,ImageFont
from math import pi,cos,sin,hypot
from layout import *
import random,sys
random.seed(5)
def start(key):
    global W,H,im,d
    _,_,W,H=slots[key];W-=10;H-=10
    im=Image.new('RGBA',(W*S,H*S))
    d=ImageDraw.Draw(im)
def end(key):
    open('tmp/'+key+'.rgba','wb').write(im.tobytes())
def xy(u,v):return (round(S*u),round(S*v))
def line(points,color='white',w=1):
    d.line([xy(*p) for p in points],color,max(1,round(S*w)),joint='curve')
def poly(points,col='white'):
    d.polygon([xy(*p) for p in points],col)
def dot(x,y,r,c='white',w=0,r2=None):
    b=r if r2 is None else r2
    d.ellipse([xy(x-r,y-b),xy(x+r,y+b)],fill=None if w else c,outline=c,width=max(1,round(w*S)))
def box(x,y,a,b,r,c,w=0):
    d.rounded_rectangle([xy(x-a/2,y-b/2),xy(x+a/2,y+b/2)],round(r*S),fill=None if w else c,outline=c,width=max(1,round(S*w)))
def label(x,y,t,size,c,weight=.0):
    font=ImageFont.load_default(round(size*S))
    a,b,f,g=d.textbbox((0,0),t,font=font)
    d.text((int(S*x-(f+a)/2),int(S*y-(g+b)/2)),t,c,font=font,stroke_width=round(weight*S),stroke_fill=c)
def curve(p,col='white',w=1):
    pts=[]
    for i in range(0,len(p)-1,3):
        for j in range(31):
            a=j/30
            pts.append(tuple(sum(x*y for x,y in zip(( (1-a)**3,3*(1-a)**2*a,3*(1-a)*a*a,a**3),q)) for q in zip(*p[i:i+4])))
    line(pts,col,w)
def spark(x,y,r,c='white',n=4,k=.29,a=0):
    poly([(x+sin(a+i*pi/n)*r*(k if i%2 else 1),y-cos(a+i*pi/n)*r*(k if i%2 else 1)) for i in range(n*2)],c)
def bolt(x,y,r,c='white'):
    poly([(x+i*r,y+j*r) for i,j in [(-.09,-1),(.6,-1),(.13,-.19),(.68,-.19),(-.49,1),(-.13,.17),(-.57,.17)]],c)
def compass(x,y,r):
    for f,w in ((1,.8),(.91,1.6),(.72,.8),(.25,1)):
        dot(x,y,r*f,'white',w)
    for j in range(32):
        a=j*pi/16;sn=sin(a);cs=cos(a)
        line([(x+r*t*sn,y+r*t*cs) for t in [.93,.79 if j%2==0 else .86]],w=.75)
    for j in range(8):
        a=j*pi/4;sn=sin(a);cs=cos(a)
        def p(u,v):return (x+r*(sn*u+cs*v),y+r*(-cs*u+sn*v))
        t=1.22 if j%2==0 else .84
        poly([p(.10,0),p(t,0),p(.28,-.147),p(0,0)])
        line([p(.27,.145),p(t,0)],w=1)
    dot(x,y,.16*r,'white')
def wings(x,y,r,c='white'):
    for s in (-1,1):
        for i in range(3):
            a=r*(1.04-.086*i);b=r*(2.3-.42*i);v=y+r*(-.45+.35*i)
            poly([(x+a*s,v),(x+b*s,v-.15*r),(x+(b-.18)*s,v+.08*r),(x+a*s,v+.17*r)])
    dot(x,y,r,c,r*.13);bolt(x,y,r*.72,c)
def artbook():
    for i in range(8):
        key='cover'+str(i);start(key)
        x=W/2;y=H/2
        for ox in [9,12]:
            box(x,y-2,W-ox*2,H-ox*2-5,4,'white',.85 if ox==9 else 1.3)
        for sx in [-1,1]:
            for sy in [-1,1]:
                a=x+(x-12)*sx;b=y-2+(y-14.5)*sy
                dot(a,b,7,'white',1.5);spark(a,b,4)
                for q in [15,20]:
                    spark(a-q*sx,b+3*-sy,2)
        r=H*.264
        if i in [3,7,5,2]:compass(x,y-2,r)
        else:
            dot(x,y-2,r,'white',1.75);dot(x,y-2,r+3,'white',.8)
            if i==0:
                bolt(x,y-2,r*.68)
                dot(x,y-2,r*.83,'white',.95)
                z=round(r*.78*S)
                mid=xy(x,y-2)
                cut=(mid[0]-z,mid[1]-z,mid[0]+z,mid[1]+z)
                im.paste(im.crop(cut).transpose(Image.Transpose.ROTATE_270),cut)
            else:wings(x,y-2,r*.64)
        for s in [-1,1]:
            for j in range(3):spark(x+s*(r*1.35+j*6),y-2,3.4-j*.9)
        end(key)
        key='spine'+str(i);start(key)
        for u in [7,11,W-11,W-7]:
            line([(u,6),(u,H-6)],w=.86)
        x,y=W*.5,H*.5
        for s in [-1,1]:
            a=x+s*(32 if i%2 else 36)
            spark(a,y,4);line([(a+6*s,y),(a+s*19,y)],w=1.1)
            for v in [-1,1]:
                line([(x+14*s,y+v*8),(a-6*s,y+v*8),(a,y+v*5),(a+18*s,y+v*5)],w=.8)
        if i in (3,7):compass(x,y,9.3)
        elif i in (1,6):wings(x,y,8.7)
        elif i in (4,0):
            for a in [0,pi*2/3,pi*4/3]:spark(x+6*cos(a),y+6*sin(a),5.6,'white',5,.53)
            dot(x,y,13,'white',.85)
        else:
            bolt(x,y,8);dot(x,y,11,'white',1.2)
        label(44,21,['I','II','III','IV','V','VI','VII','VIII'][i],9.4,'white',.25)
        if i>=4:
            cut=(34*S,11*S,54*S,31*S)
            im.paste(im.crop(cut).transpose(Image.Transpose.ROTATE_270),cut)
        if i==5:
            cut=tuple(round(q*S) for q in (x-11,y-11,x+11,y+11))
            im.paste(im.crop(cut).transpose(Image.Transpose.ROTATE_270),cut)
        dot(166,21,5.7,'white',.9);spark(166,21,4)
        end(key)

def land():
    start('world')
    def shore(points,c='#f00000'):
        # Degrees east and north. Break the coast with pen-sized capes.
        L=[]
        for (x,y),(u,v) in zip(points,points[1:]+points[:1]):
            n=max(1,int(hypot(x-u,y-v)/1.1))
            for j in range(n):
                a=j/n
                L.append((x+(u-x)*a+random.uniform(-.76,.76),y+(v-y)*a+random.uniform(-.63,.63)))
        for delta in (0,360,-360):
            poly([((x+180+delta)*W/360,(90-y)*H/180) for x,y in L],c)
    # America, Arctic archipelago
    shore([(-168,65),(-163,70),(-149,71),(-141,69),(-132,70),(-120,68),(-115,69),(-107,67),(-99,68),(-94,65),(-90,62),(-95,58),(-89,54),(-84,55),(-80,51),(-77,56),(-76,63),(-69,58),(-65,60),(-56,52),(-65,50),(-68,47),(-59,47),(-65,44),(-70,45),(-70,42),(-76,39),(-74,35),(-80,31),(-80,26),(-82,25),(-84,30),(-90,29),(-93,30),(-97,27),(-98,22),(-95,19),(-91,19),(-89,22),(-86,21),(-88,17),(-83,15),(-83,11),(-78,9),(-78,7),(-83,8),(-88,13),(-93,16),(-99,16),(-106,21),(-111,28),(-114,31),(-111,24),(-115,27),(-118,33),(-123,37),(-125,43),(-124,49),(-130,54),(-141,59),(-146,61),(-157,57),(-164,55),(-157,61),(-165,61)],'#00ff00')
    shore([(-81,9),(-75,12),(-72,11),(-71,13),(-62,10),(-59,7),(-52,4),(-49,0),(-43,-2),(-35,-6),(-39,-16),(-42,-22),(-47,-25),(-53,-33),(-58,-37),(-63,-39),(-66,-47),(-69,-52),(-65,-55),(-73,-54),(-75,-46),(-73,-36),(-71,-28),(-70,-19),(-77,-13),(-81,-6),(-79,1)],'#ff0000')
    shore([(-73,77),(-56,81),(-28,83),(-15,81),(-19,76),(-22,71),(-28,69),(-35,64),(-43,59),(-49,63),(-53,68),(-53,72),(-60,75)],'#00ff00')
    shore([(-88,73),(-77,74),(-65,69),(-63,65),(-69,66),(-72,63),(-77,68),(-84,69)])
    for x,y,a,b in [(-111,72,5,3),(-99,74,5,2),(-93,79,6,2),(-77,80,7,2.4),(-55,48,2.7,2.1),(-19,65,4,2.2),(-78,21,5,1.1),(-71,19,2.7,1),(-125,50,1.5,2),(-115,77,3,2),(-86,65,2,1.7)]:dot((x+180)*W/360,(90-y)*H/180,a*W/360,'#00ff00',0,b*H/180)
    # Africa
    shore([(-16,13),(-17,21),(-12,27),(-9,32),(-5,36),(6,37),(12,36),(10,33),(18,30),(23,32),(33,31),(36,24),(42,13),(50,11),(48,5),(42,-1),(40,-9),(35,-15),(34,-23),(28,-32),(19,-35),(16,-28),(12,-17),(13,-10),(8,0),(10,5),(2,6),(-6,4),(-10,5)],'#00ff00')
    shore([(49,-12),(50,-17),(46,-25),(44,-23),(44,-17)])
    # Europe and Asia
    shore([(-10,37),(-9,43),(-1,44),(-5,48),(2,50),(8,54),(12,55),(13,52),(21,55),(23,59),(30,61),(24,62),(20,66),(16,64),(17,59),(13,55),(10,59),(6,58),(5,62),(12,67),(23,71),(31,70),(42,67),(34,64),(44,64),(49,68),(60,68),(69,72),(72,67),(79,72),(96,77),(110,75),(113,71),(127,73),(139,71),(150,72),(163,69),(178,69),(190,66),(181,63),(169,60),(163,59),(156,51),(154,55),(158,61),(147,59),(140,55),(141,49),(136,43),(130,42),(129,35),(125,37),(125,41),(120,39),(122,35),(120,32),(122,29),(117,23),(108,21),(106,17),(109,12),(105,8),(99,14),(100,7),(104,2),(101,1),(95,12),(93,19),(89,22),(81,16),(78,8),(73,14),(70,21),(63,25),(56,27),(49,30),(53,24),(58,22),(51,17),(43,13),(35,28),(33,34),(26,36),(29,41),(35,41),(40,44),(36,46),(28,44),(26,40),(20,39),(23,36),(18,38),(14,44),(11,44),(17,40),(15,38),(8,43),(3,42),(-1,38)],'#ff0000')
    for points in [[(-8,50),(1,51),(0,54),(-4,58),(-7,57),(-4,53)],[(-10,51),(-7,52),(-7,55),(-11,54)],[(130,31),(136,35),(140,42),(141,39),(139,35),(134,33)],[(49,72),(57,77),(63,76),(54,71)],[(94,5),(102,0),(106,-7),(102,-6)],[(109,-3),(108,1),(116,7),(119,4),(116,-3)],[(104,-7),(115,-8),(114,-9)],[(131,-2),(141,-3),(151,-9),(147,-10),(140,-6),(136,-8)],[(164,-46),(172,-41),(174,-35),(179,-38),(168,-47)],[(120,18),(123,14),(126,6),(122,8)]]:shore(points,'#00ff00')
    shore([(113,-22),(119,-19),(124,-14),(130,-15),(132,-11),(138,-12),(140,-17),(143,-11),(148,-20),(154,-26),(150,-34),(146,-38),(140,-38),(135,-33),(130,-32),(115,-35)],'#00ff00')
    for x,y in [(144,-42),(141,43),(100,77),(15,77),(81,7),(120,23),(122,0),(125,-3),(127,2),(179,-16),(-156,20)]:dot((x+180)*W/360,(90-y)*H/180,2.2,'#ff0000',0,2.7)
    poly([(0,H),(W,H)]+[(x,(161+3*sin(.15*x)+2*sin(x*.53)+6*cos(x*.057))*H/180) for x in reversed(range(W+1))],'#00ff00')
    end('world')
    start('world')
    for x,y,r in [(66,94,1),(151,123,.66),(218,89,.72),(237,164,1.2),(323,202,.7),(381,121,.84),(454,121,1.2),(90,189,.72),(437,60,.55),(179,192,.75)]:
        for i in range(3):
            a=x+r*[-10,7,0][i];b=y+3*i
            dot(a,b,[9,8,17][i]*r,'white',0,[2.4,3.5,2][i]*r)
        line([(x-16*r,y+9),(x-4*r,y+9)],w=1.25)
    for j in range(42):
        x=random.randrange(W);y=random.randrange(32,H-18)
        line([(x,y),(x+3,y-.8),(x+6,y)],w=.85)
    end('cloud')

def devices():
    n='#38445b';white='#fffdf2'
    for key,layout,w,h in [('calc',calculator,13,20),('keys',keyboard,46,17)]:
        start(key)
        for x,y,ww,hh,txt,col in layout():
            x*=W/w;y=y*H/h-.72
            if txt=='space':
                line([(x-7,y+2),(x+7,y+2)],'#83a1b2',1.7);continue
            if key=='calc':
                if txt=='/':
                    dot(x,y-6,1.6);dot(x,y+6,1.6);line([(x-6,y),(x+6,y)],w=2.6)
                elif txt=='x':
                    for s in [-1,1]:line([(x-5,y-5*s),(x+5,y+5*s)],w=2.4)
                elif txt=='-':line([(x-6,y),(x+6,y)],w=2.8)
                else:label(x,y,txt,15 if len(txt)>1 else 20,n if col==3 else white,.36)
            else:
                label(x,y,txt.upper(),7.6 if len(txt)>1 else 11,white if col in (1,2) else n,.22)
        if key=='calc':
            label(49,84,'SUM   20',7.7,'#3e5265',.26)
            wings(17,84,4.8,'#198f8e')
            for i,ch in enumerate('00182450'):
                x=27+22.6*i;y=44
                for j,(px,py,vert) in enumerate([(0,-15,0),(8,-7.5,1),(8,7.5,1),(0,15,0),(-8,7.5,1),(-8,-7.5,1),(0,0,0)]):
                    c='#294545' if i>=2 and j in [[0,1,2,3,4,5],[1,2],[0,1,3,4,6],[],[5,1,2,6],[0,5,6,2,3],[],[],range(7)][int(ch)] else (62,92,83,23)
                    poly([(x+px+a+(py+b)*-.073,y+py+b) for u,v in [(-7,0),(-5.15,-1.85),(5.15,-1.85),(7,0),(5.15,1.85),(-5.15,1.85)] for a,b in ([(v,u)] if vert else [(u,v)])],c)
            dot(172,59,1.65,'#294545')
        end(key)

def apps():
    start('phone')
    label(31,15,'9:41',8,'white',.26)
    for j in range(3):box(115+j*3.3,17-j,2.3,3+j*2,.5,'white')
    box(138,15,14,7,2,'white',1);box(137,15,9,4,1,'#73ffda')
    dot(146,15,1)
    for j in range(12):
        x=26.7+36.9*(j%4);y=50+40*(j//4)
        if j==0:poly([(x-4,y-7),(x+7,y),(x-4,y+7)])
        if j==1:
            line([(x-4,y+4),(x-4,y-5),(x+6,y-7),(x+6,y+3)],w=2.7)
            dot(x-6,y+5,3);dot(x+4,y+3,3)
        if j==2:
            for a in (-1,1):dot(x+a*3.4,y-2.5,4.4)
            poly([(x-7.2,y-1),(x,y+7),(x+7.2,y-1)])
        if j==3:
            c='#1a4772';box(x,y,17,12,2,c,2);line([(x-7,y-4),(x,y+1),(x+7,y-4)],c,1.8)
        if j==4:
            dot(x,y-1,8,'white',0,6.6);poly([(x-5,y+2),(x-6,y+8),(x+1,y+3)])
        if j==5:spark(x,y,9,'white',5,.51)
        if j==6:bolt(x,y,9)
        if j==7:
            box(x,y,17,12,2,'white');box(x,y-6,8,4,1,'white');dot(x,y,5,'#484583');dot(x-1,y-1,1.5)
        if j==8:
            dot(x,y,8,'#33619f',1.6);line([(x,y-5),(x,y),(x+4,y+1)],'#294976',1.65)
        if j==9:
            poly([(x,y+8),(x-6,y-1),(x+6,y-1)]);dot(x,y-2,6);dot(x,y-2,3,'#25aa88')
        if j==10:
            poly([(x-8,y+6),(x-1,y-6),(x+3,y),(x+5,y-3),(x+9,y+6)]);dot(x+5,y-6,2)
        if j==11:box(x,y,13,16,1,'#fffdfa');line([(x-3,y),(x+3,y)],'#f5902d',1.5);line([(x-3,y-4),(x+3,y-4)],'#f5902d',1.5)
    dot(71,157,1.7);dot(82,157,1.6,'#9bbce4');dot(93,157,1.6,'#9bbce4')
    for i in range(5):spark([24,43,139,119,63][i],[236,205,193,244,216][i],[2,4,3,2,2][i],(192,249,255,180))
    dot(32,280,5.7,'#326094',2.2);line([(36,284),(41,289)],'#326094',2.2)
    for i,h in enumerate([6,12,16,9]):box(124+4*i,281,2.6,h,1,['#4f81fc','#ff6044','#ffb026','#17bb9b'][i])
    end('phone')
    start('back');wings(W*.5,H*.47,13,'#d6dfee');end('back')

def notesart():
    for k in range(2):
        start('pad'+str(k))
        c=['#493139','#532d55'][k]
        def l(pts,w=2.4):line(pts,c,w)
        if k==0:
            # felt tip race map
            l([(22,66),(25,27)],3.6)
            for i in range(5):
                for j in range(3):
                    if (i+j)%2:continue
                    def pt(m,n):return (25+6*m-.8*n,28+6*n-2.2*sin(m*1.35))
                    poly([pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)],c)
            l([pt(i,0) for i in range(6)]+[pt(5,3)]+[pt(i,3) for i in range(4,-1,-1)],1.6)
            curve([(39,59),(119,41),(96,76),(61,84),(28,92),(34,106),(64,107)],c,2.6)
            curve([(52,49),(128,36),(114,77),(68,94),(56,98),(66,97),(69,98)],c,1.9)
            for a,b in [((66,51),(74,51)),((87,52),(94,55)),((99,64),(94,69)),((83,73),(76,77)),((66,86),(59,89)),((52,93),(50,96)),((54,102),(61,102))]:l([a,b],1.7)
            for x,y,r in [(83,107,6),(104,101,5)]:
                dot(x,y,r,c);dot(x,y,r*.43,'#fff092')
            poly([(76,104),(74,99),(81,98),(85,89),(95,86),(101,92),(108,92),(110,98),(103,98),(82,105)],c)
            poly([(84,97),(88,91),(93,90),(97,94)],'#fff092')
            for a,b in [((85,35),(82,25)),((91,37),(97,26)),((96,41),(106,36)),((70,105),(75,104)),((71,111),(77,109))]:l([a,b])
        else:
            # Racing rocket and orbit
            curve([(35,77),(45,51),(71,36),(95,31),(95,51),(78,82),(55,91),(49,87),(41,83),(35,77)],c,3)
            l([(44,62),(30,64),(17,81),(36,76)],3);l([(56,91),(52,108),(69,96),(71,80)],3)
            curve([(70,41),(75,51),(81,55),(89,57)],c,3)
            dot(64,62,9,c,3.4);dot(61,60,2,c)
            l([(32,81),(25,94),(41,86)],2.6);l([(43,90),(38,99),(48,94)],2.5)
            l([(34,95),(15,111)],2.5);l([(41,101),(32,110)],2.4)
            for x,y,r in [(31,41,10),(52,29,4),(97,80,7),(85,96,4),(17,57,3)]:spark(x,y,r,c,4,.33,.21)
            l([(105,50),(100,63)]);l([(108,62),(104,67)])
        end('pad'+str(k))
    start('wax');bolt(W/2,H/2,15);dot(W/2,H/2,18,'white',1.65);end('wax')
    start('backenv')
    for i in range(3):line([(41,62+i*11),(119,62+i*11)],'#ac805c',1.1)
    box(152,27,26,32,2,'#b95140');box(152,27,22,28,1,'#f9b142',1.4)
    spark(152,27,10,'#fff1ad',5,.54)
    dot(137,38,16,'#705b4f',1.5);dot(137,38,13,'#705b4f',.85);wings(137,38,5,'#705b4f')
    for y in (34,39,44):curve([(85,y),(103,y-6),(106,y+6),(122,y)],'#705b4f',1.3)
    end('backenv')

if __name__=='__main__':
    if 'compress' in sys.argv:
        img=Image.frombytes('RGB',(1024*S,1024*S),open('tmp/desk.rgb','rb').read())
        img.resize((1024,1024),Image.Resampling.LANCZOS).save('tmp/Desk.jpg',quality=98,subsampling=0,optimize=True)
    else:
        artbook();land();devices();apps();notesart()
