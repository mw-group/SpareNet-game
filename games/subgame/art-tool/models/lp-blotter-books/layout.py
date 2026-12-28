# Pixel slots include five pixels of paint bleed on all four edges.
slots={'world':(0,0,504,274),'keys':(504,0,520,198),
'kside':(504,198,520,38),'pside':(504,236,520,38),
'calc':(0,274,224,334),'phone':(224,274,174,334),
'letter':(398,274,270,180),'pad0':(398,454,135,154),'pad1':(533,454,135,154),
'leaf0':(668,530,178,78),'leaf1':(846,530,178,78),
'wood':(448,608,328,112),'brass':(776,608,248,66),'stud':(776,674,98,46),'wax':(874,674,76,76),'plate':(950,674,74,76),
'page':(448,720,268,58),'page2':(716,720,158,58),
'cside':(448,778,426,46),'edge':(874,750,150,74),
'occlude2':(300,816,148,104),'occlude0':(300,920,148,104),
'back':(448,824,112,200),'backenv':(560,824,192,130),
'backcalc':(752,824,127,200),'backkeys':(560,954,192,70),
'page3':(879,824,145,44),'under0':(879,868,72,78),'under1':(951,868,73,78),'occlude1':(879,946,145,78)}
for i in range(8):
    slots['spine'+str(i)]=(224*(i%2),608+52*(i//2),224,52)
for index,k in enumerate([3,7,0,2,1,4,5,6]):
    slots['cover'+str(k)]=(668+178*(index%2),274+128*(index//2),178,128) if index<4 else (150*(index%2),816+104*((index-4)//2),150,104)
for a,(x,y,w,h) in slots.items():
    assert x+w<=1024 and y+h<=1024
    for b,(X,Y,W,H) in slots.items():
        assert a==b or x+w<=X or X+W<=x or y+h<=Y or Y+H<=y,(a,b)

def uv(key,u,v):
    x,y,w,h=slots[key]
    return ((x+5+u*(w-10))/1024,1-(y+5+v*(h-10))/1024)
S=3
# Desk layouts in top-down coordinates, in metres
def keyboard():
    rows=[('esc 1 2 3 4 5 6 7 8 9 0 - + del',1,1.8),
          ('tab Q W E R T Y U I O P [ ]',1.48,1.55),
          ('caps A S D F G H J K L : enter',1.92,2.22),
          ('shift Z X C V B N M , . shift',2.33,2.47),
          ('fn ctrl alt space alt < ^ >',1.24,1.24)]
    for j,(row,a,b) in enumerate(rows):
        ll=row.split()
        widths=[a]+[1.]*(len(ll)-2)+[b]
        if j==4:widths[3]=7.10
        x=1.02;y=1.13+2.94*j
        for label,width in zip(ll,widths):
            w=width*43.96/sum(widths)
            col=int(len(label)>1 and label!='space')
            if label in '<^>':col=1
            if label=='esc':col=2
            if label=='enter':col=3
            yield x+w*.5,y+1.47,w,2.94,label,col
            x+=w
def calculator():
    for j,row in enumerate(['AC +/- % /','7 8 9 x','4 5 6 -','1 2 3 +','0 . C =']):
        for i,label in enumerate(row.split()):
            yield 2.15+i*2.90,7.05+j*2.60,2.90,2.60,label,3 if label=='=' else 2 if i==3 or label=='AC' else 1 if j==0 else 0

pile=[(2,27.25,19.45,3.60,4,0,0),(0,24.6,17.35,2.6,-6.5,.5,0),(1,22.25,16.25,3.2,9.5,-.6,-.4),(3,17.6,13.4,2.2,-13,.4,0)]
