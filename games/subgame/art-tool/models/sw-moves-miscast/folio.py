"""One print sheet from the same unlit material and decoded tracks as the checks."""
from gallery import *
W=1600
PAPER=(222,224,217);BLACK=(21,31,32);COAL=(29,42,44);FADE=(162,191,184)
GOLD=(245,170,91);TEAL=(39,93,91);RUST=(164,66,26)
LIGHT=(238,239,233);MIST=(202,211,207)
@lru_cache(None)
def font(size):return ImageFont.load_default(size=size)
class Sheet:
    def __init__(self,work):
        self.page=Image.new('RGB',(W,8000),PAPER);self.d=ImageDraw.Draw(self.page);self.work=work
    def text(self,x,y,word,size=16,ink=BLACK,space=1,align='l'):
        f=font(size)
        if not space:
            self.d.text((x,y),word,font=f,anchor=align+'m',fill=ink);return
        span=[f.getlength(c)+space for c in word]
        w=sum(span)-space
        x-=dict(l=0,m=.5,r=1)[align]*w
        for ch,dx in zip(word,span):
            self.d.text((round(x),y),ch,font=f,anchor='lm',fill=ink)
            x+=dx
    def rect(self,x,y,w,h,c):
        self.d.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def put(self,x,y,pic,mask,black=False):
        # Remove the neutral matte along the antialiased edge.
        outside=1-mask.astype(float)/255
        rgb=np.maximum(0,pic.astype(float)-192*outside)/np.maximum(1-outside,.000001)
        fore=Image.new('L',pic.shape[::-1],0) if black else Image.fromarray(rgb.clip(0,255).round().astype('uint8'))
        self.page.paste(fore,(x,y),Image.fromarray(mask))
    def render(self,x,y,w,h,P,a,e,sz=3,black=False,ppm=None):
        rgb,mask=flat(P,*data[2:],book.tex,(w,h),a,e,bg=192,aa=sz,return_mask=True,ppm=ppm)
        self.put(x,y,rgb,mask,black)
    def title(self):
        self.rect(0,0,W,114,BLACK)
        self.text(35,56,'THE MISCAST',54,LIGHT,5)
        self.rect(516,32,1,50,(82,106,104))
        self.text(559,41,'LEAD THAT REMEMBERS',19,GOLD,3)
        self.text(559,76,'20 MOTIONS    /    3 FORMS    /    30 FPS',15,FADE,2)
        self.render(1103,6,457,101,self.work.points('die',90),0,80,3)
        return 114
    def band(self,y,word,subtitle):
        self.rect(0,y,W,48,COAL)
        self.text(26,y+24,word,19,LIGHT,3)
        self.text(1575,y+24,subtitle,14,FADE,2,'r')
        return y+48
    def turn(self,y):
        cols=[(50,360),(410,215),(625,357),(982,343)]
        for label,(x,w) in zip(['FRONT','SIDE','BACK','THREE QUARTERS'],cols):
            self.text(x+w//2,y+25,label,14,TEAL,2,'m')
        self.text(1462,y+25,'GAME  /  6 M',14,TEAL,2,'m')
        y+=49
        for i,(n,h) in enumerate([('stamp',408),('notice',209),('sweep',191)]):
            self.rect(0,y,W,h,[MIST,PAPER,MIST][i])
            self.text(23,y+22,['TALL','LOW','LONG'][i],14,TEAL,2)
            P=self.work.points(n)
            for j,(x,w) in enumerate(cols):
                angle=[0,90,180,-37][j]
                elev=[5,13,8][i]
                self.render(x,y+16,w,h-30,P,angle,elev,3)
            self.rect(1338,y,262,h,[(165,183,181),(177,192,190),(165,183,181)][i])
            proj=eyeview(P);rate=51
            self.render(1414,y+h//2-83,181,166,proj,0,0,4,ppm=rate)
            half=[(0,1.8),(.074,1.78),(.093,1.675),(.061,1.566),(.204,1.49),(.267,.984),(.212,.866),(.183,1.17),(.157,1.1),(.171,.852),(.134,.54),(.151,.078),(.181,0),(.06,0),(.057,.318),(0,.817)]
            # 1.8 metre scale outline at the traveller's mark.
            outline=eyeview(np.array([[x-.72,-2.5,z] for x,z in half+[(-x,z) for x,z in half[::-1]]]))
            outline=outline[:,[0,2]]*v(rate,-rate)
            outline-=np.mean([outline.max(0),outline.min(0)],axis=0)
            mark=Image.new('L',(320,640),0)
            ImageDraw.Draw(mark).line([tuple(4*(pt+v(40,80))) for pt in outline],fill=255,width=5,joint='curve')
            self.page.paste((58,92,89),(1339,y+h//2-80,1419,y+h//2+80),mark.resize((80,160),Image.Resampling.LANCZOS))
            y+=h
        return y
    def warnings(self,y):
        y=self.band(y,'HELD WARNINGS','BEHIND THE TRAVELLER    /    SILHOUETTES FITTED TO VIEW')
        self.rect(0,y,W,296,LIGHT)
        for j,(n,(a,b,lo,hi)) in enumerate(WINDOWS.items()):
            x=16+j*224
            P=eyeview(self.work.points(n,15*(a+b)))
            self.render(x,y+8,224,225,P,0,0,4,True)
            self.text(x+112,y+249,n,20,BLACK,1,'m')
            self.text(x+112,y+275,f'{a:.2f} - {b:.2f} s',14,TEAL,1,'m')
        y+=296
        y=self.band(y,'CONTACT','EXTENSION AT IMPACT    /    METRES')
        self.rect(0,y,W,208,(173,188,187))
        for j,(n,t,a,e,label) in enumerate([
          ('pounce',.949,61,13,'3.80  STEP'),('snap',.563,-34,42,'1.50  FORWARD'),
          ('snap-long',.563,0,59,'1.50  FORWARD'),('topple',1.251,50,51,'3.30  FORWARD'),
          ('stamp',.944,15,16,'SOLE  /  0.00'),('sweep',1.045,0,51,'3.90  RADIUS'),('lash',.848,72,14,'4.30  FORWARD')]):
            x=16+j*224
            self.render(x,y+3,224,169,self.work.points(n,t*30),a,e,4)
            self.text(x+112,y+186,label,13,BLACK,2,'m')
        return y+208
    def film(self,y):
        units=[(22,18,130),(33,23,131),(-29,23,137),(21,27,123),(34,26,208),(-18,9,159),
                (0,42,129),(39,21,130),(42,21,121),(-34,8,181),(23,12,97),
                (-8,47,157),(9,41,176),(12,42,132),(13,40,154),(-16,30,189),(8,41,132),
                (1,49,152),(-13,46,153),(0,31,158)]
        for i,(n,end) in enumerate(TIMES.items()):
            if i in [0,8,11,14,17]:
                title,sub={0:('NOTICE & ATTACKS','12 EVEN SAMPLES    /    TEAL  HOLD    /    AMBER  HIT'),
                  8:('RECOIL','ONE DISPLACED BAR    /    13.5 FRAMES'),
                  11:('COLLAPSE','SEED EXPOSED    /    0.35 - 1.55 S'),
                  14:('REFORMATION','COMMON HEAP TO STANDING POSE'),
                  17:('THE SEED','THRUST    /    RETURN    /    FINAL REST')}[i]
                y=self.band(y,title,sub)
            a,e,h=units[i]
            self.rect(0,y,W,h+58,LIGHT if i%2==0 else PAPER)
            self.text(26,y+20,f'{i+1:02}',16,TEAL,2)
            self.text(72,y+19,n,22,BLACK,1)
            if n in WINDOWS:
                p,q,u,vv=WINDOWS[n]
                self.text(1181,y+21,f'HOLD   {p:.2f} - {q:.2f}',14,TEAL,1,'r')
                self.text(1412,y+21,f'HIT   {u:.2f} - {vv:.2f}',14,RUST,1,'r')
            self.text(1575,y+20,f'{end:.2f} s',17,BLACK,1,'r')
            w=130
            poses=[self.work.points(n,t*30) for t in np.linspace(0,end,12)]
            pictures=clipset(poses,a,e,w,h,192,aa=4,auto=n in ('sweep','lash','die','pounce'))
            for j,(pic,mask) in enumerate(pictures):
                x=20+w*j
                self.put(x,y+37,pic,mask)
                if j:self.rect(x,y+51,1,h-28,(193,201,194))
            yy=y+h+45
            self.rect(85,yy,1431,2,(177,187,182))
            if n in WINDOWS:
                for begin,finish,c in ((p,q,TEAL),(u,vv,(207,109,45))):
                    self.rect(round(85+1430*begin/end),yy-1,max(1,round(1430*(finish-begin)/end)),4,c)
            for j in range(12):self.rect(84+j*w,yy-2,2,6,(91,111,109))
            y+=h+58
        y=self.band(y,'THE LAST ARRANGEMENT','OPEN     /     HEAP     /     FINAL REST')
        self.rect(0,y,W,241,MIST)
        for x,w,n,t,e in [(16,330,'open-low',1,71),(350,343,'open-tall',2.30,40),(700,881,'die',3,76)]:
            self.render(x,y+6,w,226,self.work.points(n,t*30),0,e,4)
        y+=241
        return self.band(y,'SW     /     THE MISCAST','UNLIT    /    2 994 TRIANGLES    /    19 JOINTS    /    1 ATLAS')
    def save(self):
        y=self.film(self.warnings(self.turn(self.title())))
        page=self.page.crop((0,0,W,y))
        page.save('out/sheet.png')
        print('Sheet',page.size)
        page.resize((800,y//2),Image.Resampling.LANCZOS).save('tmp/index.png')
        page.crop((0,0,W,1575)).save('tmp/top.png')
if __name__=='__main__':Sheet(playback()).save()
