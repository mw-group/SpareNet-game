"""Publication plate, using the skinned release asset and the bundled JPEG."""
from review import *
INK='#1e272b';TYPE='#233037';MID='#566064';RED='#a43722';IVORY='#f4f1e9'
GOLD='#f4af85'
def compose(src):
    sheet=Image.new('RGB',(1600,3460),IVORY)
    pen=ImageDraw.Draw(sheet)
    def text(*a,**kw):write(sheet,*a,**kw)
    def block(x,y,w,h,c):pen.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def label(t,x,y,sz=15,col=TYPE,anchor='ls',sp=1.7,weight=0):text(t,x,y,sz,col,anchor,weight,'GillSans',sp)
    def title(t,x,y,sz,col=IVORY):text(t,x,y,sz,col,'ls',0,'Baskerville',.4)
    def picture(x,y,w,h,act,t,cam,ppm=None,black=False,baseline=False):
        a=project(src,act,t,*cam);lo=a[:,:2].min(0);hi=a[:,:2].max(0)
        ppm=ppm or min((w-8)/(hi[0]-lo[0]),(h-8)/(hi[1]-lo[1]))
        center=np.array([w,h])*.5-ppm*(lo+hi)*.5
        if baseline:center[1]=h-3-ppm*hi[1]
        im=proof(src,a,(w,h),ppm,center,ss=4)
        stamp(sheet,im,x,y,'#000000' if black else None)
    block(0,0,1600,122,INK)
    title('The Sweeper',34,88,77)
    label('MOTION STUDY     /     09 ACTIONS',1560,54,21,IVORY,'rs',3)
    label('30 FPS    •    UNLIT    •    2.60 m',1560,89,16,'#c3c9c5','rs',2)
    block(0,122,1600,550,'#bac1c0')
    for (x,w,az,n) in [(10,384,0,'FRONT'),(400,247,90,'SIDE'),(655,379,180,'BACK'),(1040,344,-43,'THREE QUARTERS')]:
        picture(x,136,w,482,'bow',0,(az,4),ppm=179,baseline=True)
        label(n,x+w/2,649,15,TYPE,'ms',2.3)
    block(1397,122,203,550,'#455357')
    label('GAME VIEW',1499,166,15,IVORY,'ms',2)
    picture(1407,182,183,172,'bow',0,(0,0,6),ppm=49)
    picture(1407,365,183,172,'sweep',28,hero,ppm=49)
    label('6 m',1499,615,24,IVORY,'ms',.4)
    label('DISTANCE',1499,644,13,'#d2dad9','ms',2)
    block(0,672,1600,53,INK)
    label('ATTACK WARNINGS',32,705,18,IVORY,'ls',2.5,4)
    label('OVER THE HERO’S SHOULDER     /     6 m',1568,705,15,'#e9e7dc','rs',1.6)
    for j,(a,t,title0) in enumerate(warnings):
        x=j*400
        picture(x,739,400,292,a,t,hero,ppm=89,black=True,baseline=True)
        label(['STANDING','SWEEP    /    LIFT','SWEEP    /    SET','NUDGE    /    TURN'][j],x+200,1061,17,INK,'ms',1.6,4)
        label(['WAITS    0.00 s','0.40 s','0.97 s','0.53 s'][j],x+200,1089,16,RED,'ms',1.2)
    info=[
        ((71,7),'BOARD ASIDE    0.35 s       /       60° BOW       /       CLAPPER    1.05 s'),
        ((68,8),'HIT    1.05 – 1.95 s       /       FOUR STEPS    4.60 m'),
        ((-10,10),'HIT    0.70 – 0.82 s       /       EDGE PUSH    1.50 m'),
        ((54,6),'COLLAR RECOIL       /       SINGLE BELL STRIKE'),
        ((84,3),'BOARD RECOIL    0.115 m'),
        ((28,8),'KNEEL       /       BREAST HEIGHT    1.30 m'),
        ((55,8),'THRUST    0.60 s       /       RELEASE    1.05 s'),
        ((49,7),'KILLED    TO    WAITS'),
        ((69,15),'BOARD DOWN    1.80 s       /       STILL    2.60 s')]
    for j,((act,n),(cam,caption)) in enumerate(zip(durations.items(),info)):
        y=1112+j*255
        block(0,y,1600,255,'#c6cbca' if j%2==0 else '#b5bdbc')
        block(0,y,1600,47,INK)
        label('%02d'%(j+1),25,y+31,17,GOLD,'ls',1.5,4)
        label(act.upper(),78,y+32,22,IVORY,'ls',2.5,4)
        label('%.2f s'%(n/30),298,y+31,19,IVORY,'ls',1.2)
        label(caption,1570,y+30,16,'#e8edea','rs',1.5)
        row(src,sheet,y+53,act,cam,176,131,margin=14,ss=4)
        block(79,y+238,1442,1,'#839090')
        for i in range(12):block(78+i*131,y+235,3,7,TYPE)
        if act in ('sweep','nudge','killed'):
            a,b={'sweep':(1.05,1.95),'nudge':(.7,.82),'killed':(.6,1.05)}[act]
            block(round(79+1441*a*30/n),y+236,round(1441*(b-a)*30/n),5,RED)
    block(0,3407,1600,53,INK)
    label('12 EVEN SAMPLES PER ACTION',28,3440,15,IVORY,'ls',1.7)
    block(1223,3421,58,24,IVORY)
    block(1231,3431,42,4,RED)
    label('CONTACT INTERVAL',1573,3440,15,IVORY,'rs',2)
    sheet.save('out/sheet.png',optimize=True)
    sheet.resize((960,2076),Image.Resampling.LANCZOS).save('tmp/print.png')
if __name__=='__main__':compose(prepare(File(DEST)))
