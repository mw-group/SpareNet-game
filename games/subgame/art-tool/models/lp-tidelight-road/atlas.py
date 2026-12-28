"""Bake the painted source swatches and the light falloffs into the shared UV layout."""
import numpy as np
from PIL import Image
from layout import slots
W,H=1024,1024
atlas=Image.new('RGB',(W,H))
paint={n:Image.open('paint/'+n+'.png').convert('RGB') for n in ('stone','wall','post')}
def put(slot,arr):
    a,b,w,h=slots[slot]
    i=Image.fromarray(np.uint8(np.clip(arr,0,255))).resize((w-12,h-12),Image.Resampling.LANCZOS)
    atlas.paste(Image.fromarray(np.pad(np.asarray(i),((6,6),(6,6),(0,0)),mode='edge')),(a,b))
def src(n,coords):
    return np.float32(paint[n].crop(coords))
def grid(a):
    h,w=a.shape[:2]
    return np.linspace(0,1,w)[None,:,None],np.linspace(0,1,h)[:,None,None]
def gauss(t):return np.exp(-t*t)
def sat(t):return np.clip(t,0,1)
def mix(a,b,k):return (1-k)*a+k*b
def dark(a,k):return a*(1-k)+k*np.array([43,28,42])
def shade(a,f):return np.float32(a)*np.array(f)
def edges(a,m):
    x,y=grid(a)
    r=np.minimum(np.minimum(x,1-x)*a.shape[1],np.minimum(y,1-y)*a.shape[0])
    return dark(a,m*gauss(r/7.5))
# Vary the limestone from pale sand to pearl in sunlight and cooler tones at the curb.
for i in range(6):
    x0=418*(i%3)
    for t in ['p','s']:
        y0=418*(i//3) if t=='p' else [838,1042][i//3]
        y1=y0+418 if t=='p' else [1042,1254][i//3]
        a=src('stone',(x0,y0,x0+418,y1))
        x,y=grid(a)
        a=shade(a,[(1.05,1.085,1.125),(1.02,1.04,1.08),(.96,1.01,1.075),(1.05,1.07,1.11),(.94,.936,.97),(1.04,1.065,1.12)][i])
        a=edges(a,.205)
        a=a+[3,7,5]
        if i in [2,4] or (t=='p' and i==5):
            a=mix(a,np.array([63,55,61]),.48*gauss(x/.082)+.135*gauss(x/.235))
        if t=='s' and i in [3,5]:
            a=mix(a,np.array([63,55,61]),.48*gauss((1-y)/.16)+.135*gauss((1-y)/.43))
        put(t+str(i),a)
wall=src('wall',(0,13,1254,572))
x,y=grid(wall)
wall=dark(shade(wall,[.88,.965,1.16]),.06+.18*y+.1*gauss(y/.075))
put('wall',wall)
a=src('wall',(0,576,1254,759))
x,y=grid(a)
put('wave',dark(shade(a,[.94,1.01,1.23]),.08+.42*y**2))
for k,x0,x1 in [('c0',0,315),('star',315,625),('c1',625,940)]:
    a=src('wall',(x0,764,x1,954))
    x,y=grid(a)
    a=shade(a,[.98,1.04,1.21] if k!='star' else [1.05,1.10,1.18])
    put(k,edges(a,.2))
a=src('wall',(0,955,1254,1254))
x,y=grid(a)
put('moss',dark(shade(a,[.88,1.17,1.56]),.50*(abs(y-.5)*2)**3))
a=src('wall',(0,34,996,224))
put('rubble',shade(a,[.96,1,1.17]))
a=src('post',(635,994,1253,1250))
a[:,:15]=a[:,-15:]*(np.linspace(.5,0,15)[None,:,None])+a[:,:15]*(np.linspace(.5,1,15)[None,:,None])
x,y=grid(a)
put('foot',shade(dark(a,.11*y),[.96,1.07,1.26]))
a=src('post',(4,0,623,625))
x,y=grid(a)
# Two pools of amber light facing the lanterns, shadow from the binding and brass ferrule.
a=shade(a,[1,1.08,1.15])
a=mix(a,a[:,83:185].mean(1,keepdims=True),.92*(gauss(x/.16)+gauss((1-x)/.15))*gauss(y/.49))
a=mix(a,np.flip(a,axis=1),.48*gauss((x-1)/.1))
a=dark(a,.34*gauss((y-.545)/.044)+.32*gauss((y-1)/.04)+.44*gauss(y/.07)+.29*gauss((x-.5)/.17))
a=dark(a,.32*gauss(x/.12)*gauss((y-.22)/.34)+.32*gauss((x-1)/.12)*gauss((y-.22)/.34))
a+=gauss((y-.235)/.127)*(gauss((x-.312)/.12)+gauss((x-.812)/.12))*[133,88,30]
# Twin pendant cords in the extended grain chart. The top of each cord tucks under
# the rope wrap. Distances here are in metres on the tapered timber.
def cordshade(b,x,y,dx,dy,r):
    L=np.sqrt(dx*dx+dy*dy)
    glow=gauss((L/r-.45)/.45)
    b=dark(b,.68*gauss(np.maximum(0,L-r)*120))
    body=np.array([142,29,17])+glow*[69,32,11]-sat(dy/r)*[52,12,3]
    return mix(b,body,sat((r-L)*1050))
for c in (.3125,.8125):
    Y=(y-.566)*1.25
    for sign in (-1,1):
        X=(x-c)*.72*sign
        v=Y-(.104 if sign>0 else .077)
        dx=X-.016-.21*Y
        # Ambient shadow taper and cast shadow on the wood.
        a=dark(a,.64*gauss(np.maximum(0,np.abs(dx-.007)-.007-.012*(v>0))/.011)*sat((.138-v)*55)*sat(Y*130))
        silk=gauss((dx+.002)/.004)+.18*np.sin(dx*145+Y*955)
        a=mix(a,np.array([172,37,19])+silk*[65,40,16],sat((.006-abs(dx))*800)*sat((.018-v)*600)*sat((Y+.01)*400))
        h=sat(v/.106)
        w=.009+.011*np.sqrt(h)
        T=dx/w
        stripe=np.cos(14*T+1.4*h)*.24+.65*gauss((T+.36)/.6)
        tint=np.array([180,36,16])+(stripe+.49*gauss((h-.55)/.3))*[77,45,21]-gauss((v-.008)/.026)*[100,18,6]
        a=mix(a,tint,sat((w-abs(dx))*850)*sat(v*600)*sat((.105+.005*stripe-v)*490))
        a=cordshade(a,x,y,dx,v-.003,.013)
        a=mix(a,np.array([189,98,26])+gauss((dx+.004)/.007)*[70,96,43],sat((.011-abs(dx))*800)*sat((.0045-abs(v-.020))*800))
put('wood',a)
for k,r in [('stud',(636,631,1245,784)),('rope',(632,788,1252,989)),('gold',(629,0,1252,624))]:
    a=src('post',r)
    x,y=grid(a)
    a=shade(a,[1.1,1.14,1.26])
    if k=='gold':a=dark(a,.37*(y**2))+(gauss((x-.35)/.068)+gauss((x-.80)/.04))*[80,75,45]
    if k=='rope':a+=gauss((y-.20)/.30)*[12,26,29]
    if k=='rope':
        # Vermilion clover knot and a single brass stud.
        dx=(x-.625)*.422
        dy=(y-.534)*.128
        for sign in [-1,1]:
            X=dx-sign*(.008+dy*.22)
            a=dark(a,.48*gauss((X-.005)/.011)*sat(dy*950))
            a=mix(a,np.array([136,26,14])+gauss((X+.002)/.0036)*[93,44,25],sat((.0065-abs(X))*1200)*sat(dy*800))
        a=dark(a,.82*gauss((dx-.002)/.044)*gauss((dy-.006)/.038))
        for j in range(4):
            xx=dx-.020*np.sin(j*np.pi*.5)
            yy=dy-.019*np.cos(j*np.pi*.5)
            d=np.sqrt(xx*xx+yy*yy)
            a=dark(a,.62*gauss((d-.01)/.010))
            shadeK=gauss((d-.011+(.18*xx+.15*yy))/.0047)-.43*sat(yy/.011)
            a=mix(a,np.array([146,25,13])+shadeK*[101,52,19],sat((.0075-abs(d-.011))*1400))
        a=cordshade(a,x,y,dx,dy,.015)
        a=mix(a,np.array([226,124,12])+gauss((dx+.003)/.005)*gauss((dy+.003)/.005)*[84,135,75],sat((.008-abs(dx)-abs(dy))*1150))
    put(k,a)
put('deep',dark(wall[420:],.45))
put('gull',src('post',(12,685,620,1164))*[1.05,1.04,1.01])
# Direct paint in UV space for the silk, scalloped brass and enamels.
B=np.zeros((420,640,3))
x,y=grid(B)
rng=np.random.default_rng(45)
def tooth():
    return rng.normal(size=x.shape[:2]+(1,))*.9+rng.normal(size=y.shape)*1.1+rng.normal(size=(420,640,1))*1.0
def line(u):
    return np.abs((u+.5)%1-.5)
def grad(t,stops):
    return np.concatenate([np.interp(t,[p for p,c in stops],[c[i] for p,c in stops]) for i in range(3)],axis=-1)
def brass(t):
    return grad(t,[(0,[139,61,18]),(.14,[255,196,58]),(.27,[255,246,158]),(.42,[255,196,57]),(.85,[203,105,19]),(1,[97,48,20])])
# One semicircle around a lantern. Upper and lower shadow of the metal case.
l=line(x*4)
p=grad(y,[(0,[228,122,34]),(.11,[255,193,74]),(.24,[255,229,122]),(.47,[255,255,209]),(.63,[255,245,165]),(.85,[255,194,78]),(1,[237,122,24])])
p=p+gauss((x-.5)/.32)*[12,27,39]+tooth()
p-=gauss(line(8*y+.024*np.cos(x*43))/.065)*[8,30,29]
p+=gauss(line(8*y-.09)/.04)*[3,12,20]
p=mix(p,np.array([197,96,26])+gauss((y-.5)/.3)*[56,98,32],.84*gauss(l/.052))
p+=gauss((l-.06)/.021)*[17,22,19]
put('paper',p)
for name in ('roof','fin'):
    u=x*2
    l=line(u)
    h=y if name=='roof' else 1-y
    p=grad(h,[(0,[16,49,59]),(.2,[10,89,94]),(.51,[15,138,141]),(.73,[20,164,160]),(.78,[20,116,123]),(.89,[8,75,84]),(1,[6,35,43])])
    p=p+(np.cos(l*2*np.pi)*(-.15)+.06)*p+tooth()*1.7
    p+=gauss((l-.405)/.087)*gauss((h-.55)/.3)*[96,95,75]
    p+=gauss((l-.395)/.018)*gauss((h-.6)/.17)*[61,60,35]
    if name=='roof':
        p=mix(p,brass(sat(.14+9*l)),sat((.071-l)*95))
        p+=gauss((abs(l-.5)+abs(h-.52)*.56)/.052)*[155,113,53]
        p=mix(p,brass(sat((y-.72)/.16)),sat((y-.72)*170))
    else:
        p=mix(p,brass(sat((y-.17)/.26)),sat(np.minimum(y-.17,.43-y)*180))
        p=mix(p,brass(sat((y-.79)/.21)),sat((y-.79)*200))
    put(name,p)
# Jewel, four cut faces on each half. Hot internal reflections, and narrow edge caustics.
u=x*4
k=u%1
d=line(u)
l=abs(y-.515)
c=grad(y,[(0,[255,255,192]),(.12,[255,197,43]),(.40,[251,124,9]),(.495,[255,207,46]),(.52,[255,242,118]),(.565,[255,135,7]),(.67,[242,87,6]),(.93,[255,184,16]),(1,[255,249,155])])
c=c+np.array([[28,23,13],[18,47,21],[-5,-33,4],[8,-12,2]])[np.int32(u%4)[:,:,0]]
c+=tooth()*.52+sat((k-.56)*1.8)*[8,43,10]
c+=sat((k-(l*2.03)) * 64)*[8,26,8]
c+=gauss(d/.026)*[63,139,106]+gauss(d/.08)*[48,42,13]
c+=gauss((l-.087*k)/.009)*[33,32,18]
c+=gauss((y-.515)/.013)*[55,104,92]
for xx,yy,r in [(1.4,.32,.09),(3.65,.38,.034),(2.82,.62,.055),(.35,.71,.04),(.64,.42,.038)]:
    t=abs(u-xx)
    s=abs(y-yy)
    c+=gauss(t/(2.1*r))*gauss(s/r)*[60,55,24]
    c+=sat((1-np.sqrt(t/(2.4*r))-np.sqrt(s/(1.55*r)))*12)*[140,171,235]
put('fire',c)
a=grad(y,[(0,[255,191,46]),(.33,[255,246,121]),(.6,[255,255,232]),(.89,[255,247,155]),(1,[255,214,59])])
put('halo',a+gauss((x-.4)/.2)*[0,21,48])
atlas.save('tmp/Tidelight.jpg',quality=97,subsampling=0,optimize=True)
