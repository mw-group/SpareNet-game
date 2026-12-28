cs=np.cos;sn=np.sin;e=np.exp;rt=np.sqrt
def sat(x):return np.clip(x,0,1)
def soft(x):return sat(x)**2*(3-2*sat(x))
def g(x):return e(-x*x)
def blend(c,d,f):return np.array(c)+(np.array(d)-c)*sat(f)[...,None]
def lay(c,f):
    global C
    C=blend(C,c,f)
def light(b):
    global C
    C+=np.array(b)[...,None]
def dot(dx,dy,r=1,s=.05):
    return sat(.5+(r-rt(dx*dx+dy*dy))/s)
# Continuous multiscale noise in the direction of the nap, plus fine
# tapered flecks. mm coordinates keep the fur flowing over the UV seams.
def field(x,y):
    def hash(i,j):
        return ((sn(i*492.39+j*138.05+15.01)*23497.05)%1)*2-1
    i=np.floor(x); j=np.floor(y)
    s=soft(x-i);t=soft(y-j)
    return (1-t)*((1-s)*hash(i,j)+s*hash(i+1,j))+t*((1-s)*hash(i,j+1)+s*hash(i+1,j+1))
def nap(i,j):
    p=i+field(i/34,j/35)*6+1.6*sn(i/10+j/11)
    h=field(p/15,j/24)
    f=field(p/3.6,j/13)
    d=field((p+.85*sn(j/8))/1.85,j/9)
    return 6*h+10*f+14*d+4*noise
def AO(power):
    global C
    C=blend(C,C*[.54,.28,.47]+[3,0,0],power*(1-occ))
def fur():
    global C
    j=z
    i=x-.24*y+z*.13+9*sn(z/44)
    L2=sat(.48+.45*sun+.21*nz+.065*sn(x/60+z/46))
    C=blend([188,70,86],[255,153,125],L2*1.6)
    lay([255,207,166],L2**2*.97)
    lay([255,168,161],.36*sat(nx*.65+ny*.4-nz*.5))
    warm=sat((nz+.2)*.8-.5*nx+.18*ny)
    light(8*warm)
    AO(1.18)
def facial():
    global C
    m=soft((-y-75)/80)
    # chin light, peach muzzle, cap shadow
    lay([255,213,169],m*g(x/155)*g((z-790)/99)*.67)
    lay([173,39,63],m*g(x/105)*g((z-827)/41)*.46)
    lay([255,146,136],sat((z-1000)/150)*.20)
    lay([164,44,39],g((z-1153)/22)*soft((185-a)/60)*.38)
    lay([252,99,99],m*g((a-204)/102)*g((z-816)/66)*.91)
    lay([235,57,73],m*g((a-216)/48)*g((z-817)/31)*.40)
    lay([251,124,114],m*g((a-162)/74)*g((z-966)/58)*.55)
    # comb the pile around the cheeks and towards the back seam
    arc=np.arctan2(x,-y)*297
    comb=arc+np.sign(x)*((z-835)*.66*g((a-188)/141)*g((z-826)/115)+g((z-965)/72)*-20)*m+sn(z/38)*7
    light((nap(comb,z+y*.15)*.93)*(1-soft((y-95)/85))+nap(x+.25*z,z)*.78*soft((y-95)/85))
    lay([131,42,48],g((z-679)/36)*.24)
    for i,j,r in [(174,837,6),(199,845,7.5),(219,825,5.8),(182,812,5)]:
        dx=a-i;dy=z-j
        lay([179,46,47],m*dot(dx,dy+3,r+1,4)*.52)
        lay([255,224,176],m*dot(dx-.25*dy,dy,r,2))
    # eye socket, ink line and lower-lid lift
    d=(a-147)/55
    f=(z-920+4*d)/38
    lower=(z-891+3*d*d)
    sclera=dot(d,f,1,.047)*m*sat((lower+1)/2)
    lay([156,49,42],m*dot(d,f-.03,1.28,.44)*.68)
    lay([255,207,159],m*dot(d,f+.20,1.18,.16)*sat(-f*1.5))
    lay([99,36,22],m*dot(d,f-.055,1.10,.078))
    lay([55,16,24],m*dot(d,f-.09,1.075,.068)*soft((f+.8)))
    lay(blend([255,237,207],[190,115,87],sat(f*.69+.14)**2),sclera)
    # amber depth, wavy rim, pupil and two window reflections
    q=(a-135)/42;s=(z-919)/43; r=rt(q*q+s*s)
    iris=sclera*sat((1.03-r)*18)
    lay([62,22,22],iris)
    rays=sn(np.arctan2(q,s)*25+.4*sn(r*42))
    lay(blend([194,86,27],[68,21,19],.64+s*.81+.072*rays),iris*sat((.92-r)*17))
    lay([255,165,61],iris*g((r-.80)/.10)*sat(-1.3*s)*.6)
    lay(blend([57,18,22],[36,12,19],.6+s),iris*sat((.74-rt((q+.025)**2+(s-.03)**2))*18))
    lay([246,168,149],iris*dot(q+.18,s-.49,.74,.2)*.15)
    dx=x-np.sign(x)*135
    lay([254,251,228],iris*dot(dx+12,z-934,9,2))
    lay([255,241,193],iris*dot(dx-13,z-906,4.5,2))
    lay([255,209,169],m*sat((1.03-abs(d))*6)*sat((1-lower)/3)*g(lower/10))
    lay([195,86,63],m*sat((1-abs(d))*7)*g((lower-.7)/2.2)*.55)
    # brushy, high brows tapering outward
    b=(a-144)/55; j=(z-1011+20*b*b+12*b+x*.044)/14
    d=rt(b*b+(j*(1+.29*b))**2)
    lay([174,61,40],m*g((d-.8)/.62)*.3)
    lay(blend([79,24,24],[149,60,33],j*.65),m*sat((1-d+.05*noise)*13))
    light(m*g(d)*4*sn(j*16+b*7))
    for s in [-1,1]:
        lay([157,37,43],m*g((x-s*105)/11)*g((z-829)/9)*.81)
    lay([160,42,50],m*sat((121-a)/38)*g((z-777-x*x*.0043)/6)*.38)
def snoutpaint():
    k=soft((v-.018)/.44)
    lay(blend([196,64,60],[255,157,129],L),k)
    lay([255,173,144],g((v-.52)/.14)*.71)
    lay([255,199,156],g((v-.57)/.045)*(.42+.51*sat((z-871)/33)))
    lay(blend([235,80,86],[255,143,127],(z-815)/114),soft((v-.54)/.14))
    d=(a-36+(z-877)*.20)/16
    j=(z-878)/25;r=rt(d*d+j*j);mask=soft((v-.47)*8)
    lay([255,199,163],mask*dot(d,j+.16,1.2,.28))
    lay([190,49,54],mask*dot(d,j-.05,1.23,.27))
    lay(blend([162,43,47],[79,16,32],.65+.60*j),mask*sat((1.07-r)*9))
    light(noise*2.7)
    lay([255,220,188],mask*dot((x+7)/14,(z-911)/4,1,.6)*.6)
def mouthpaint():
    global C
    C=blend([136,31,45],[57,12,28],.42+.72*v)
    d=(u-.5)*2
    lay([46,10,22],.7*sat((abs(d)-.5)*2+v**3))
    r=rt((d/.60)**2+((v-.04)/.57)**2)
    lay(blend([248,81,93],[200,33,54],v*1.37),sat((1-r)*20))
    light(28*g((d-.22)/.2)*g((v-.37)/.13)-23*g(d/.04)*g((v-.5)/.14))
    lay([149,34,38],sat((.10-v)*13)*.66)
    corner=abs(d)+.115*((v-.53)*2)**2
    lay([157,46,44],sat((corner-.947)*22))
    lay([234,121,103],sat((corner-.99)*23))
def knit(i,j):
    # interlocking stockinette, rounds of yarn and twisted plies 
    p=i%1-.5
    a=(j+.70*abs(p)+.085*sn(i*2*pi))%1-.5
    b=abs(p)-.247
    k=rt((b/.315)**2+(a/.58)**2)
    return 16*cs(6.2*b)-44*soft((k-.68)*2.5)+9*sn((a+1.3*b)*19)+10*cs(a*5)+3*noise
def wool(t):
    global C
    if t=='hat':
        rib=cs(2*pi*40*u+.4*sn(v*13))
        band=soft((v-.33)*30)
        C=blend([16,41,58],[20,122,123],L)
        lt=knit(u*54,v*13)
        d=abs(((u*14+.5)%1)-.5)*2.15+abs(v-.55)*5.8
        d2=abs(((u*14)%1)-.5)*2.2+abs(v-.55)*6
        gold=sat((1-d+lt*.0024)*15)+sat((.24-d2)*12)
        gold+=sat((.013-abs(v-.77))*115)
        lay(blend([199,90,20],[255,199,52],L),gold)
        lay([255,226,131],sat((.34-d)*15))
        light(lt*(.41+.35*gold)+rib*(3+7*sat((.36-v)*48))-25*g((v-.37)/.036)+9*g((v-.26)/.05))
        AO(1.3)
        return
    if t=='pom':
        k=field(u*22,v*10)*27+field(u*53,v*29)*15+nap(x+y*.4,z)*.75
    else:
        if t=='scarf':
            i=u*31
            j=v*4.55+.36*sn(5*pi*u)+.15*sn(14*pi*u)
            k=knit(i,j)*.84-31*g((v-.57)/.044)-22*g((v-.14)/.061)
        else:
            i=u*13;j=v*7.6
            k=knit(i,j)*.84+10*sn(i*pi)-25*g((v-.78)/.047)
        k+=4*noise
    val=np.clip(225+29*(L-.38)-66*(1-occ)+k,146,255)
    C=np.stack((val,val,val),axis=-1)
def seam(d,r=1):
    d=d/r
    lay([124,38,16],.37*g(d/6)+.26*g(d/2))
    light(17*g((d+9)/4)-14*g((d-5)/6))
def coatpaint(t):
    global C
    base=C.copy()
    broad=field(x/44+z/64,y/58-z/40)
    lit=sat(.40+.40*sun+.28*nz-.05*nx+.12*broad)
    C=blend([171,50,14],[246,118,9],lit*1.85)
    lay([255,200,45],lit**1.57)
    if t=='coat':
        k=(u-.5)*1240
        r=abs(k)
        h=v*421+2.2*sn(u*31)+sn(u*96)
        for j in [160,255,352]:
            seam(h-j)
            light(15*g((h-j-55)/20))
            light((8*sn(u*195)+6*sn(u*417))*g((h-j-10)/15))
        light(-28*g((h-411)/36)-26*g((r-206)/33)*g((h-337)/79))
        # elasticated hem and topstitching
        seam(h-133)
        lay([154,47,10],sat((155-h)/3)*.42)
        light(sat((153-h)/3)*(8*cs(u*185*pi)+15*g((h-145)/5)))
        # curved pockets with orange piping
        i=r-160;j=h-192
        d=rt((i/64)**2+((j-34)/63)**2)
        pk=soft((34-j-i*.25)/7)
        lay([147,38,10],g((d-1)/.151)*pk*.94)
        lay([255,144,12],sat((1-d)*20)*pk*.18)
        lay([253,209,85],g((d-.91)/.035)*pk*soft(sn(np.arctan2(j-34,i)*38)*5)*.8)
        h1=j-8-.005*i**2-.29*i
        line=soft((66-abs(i))/8)
        lay([121,37,16],g((h1+3)/11)*line)
        lay([226,64,13],sat((9-abs(h1))*1.35)*line)
        lay([255,178,46],g((h1-4)/3)*line)
        # front placket; buttons set into a pinched fold
        seam(k-32,.8);seam(k+35,.75)
        light(-14*sat((32-r)/6))
        lay([255,215,94],sat((2-abs(r-25))*1.3)*sat(sn(h*.52)*6)*.78)
        for j in [195,287,369]:
            b=k+1;w=h-j
            d=rt(b*b+w*w)
            lay([121,38,13],dot(b-2,w+5,23,13)*.95)
            lay(blend([92,33,17],[182,77,18],(w+18)/35),dot(b,w,21,2))
            lay([255,183,59],g((d-17)/2.1)*.97)
            lay([94,25,16],g((d-13.5)/1.65)*.63)
            lay([69,17,15],dot(abs(b)-5,abs(w)-5,3,1.8))
            lay([255,212,131],sat((1.4-abs(abs(b)-abs(w)))*1.5)*sat((6.7-d)*3))
        # small embroidered snow star centred high on back
        b=(620-r);w=h-302
        R=rt(b*b+w*w)
        lay([194,54,12],sat((43-R)/3)*.62)
        lay([255,210,89],g((R-38)/2.1))
        lay([31,93,93],sat((35-R)/2))
        alpha=np.arctan2(b,w)
        t6=alpha%(pi/3)-pi/6
        q=abs(R*sn(t6));p=R*cs(t6)
        lay([255,220,146],np.maximum(sat((2.4-q))*sat(29-R),sat(2.8-abs(p-15-q))*sat(8-q)*sat(p-12)))
        mask=soft((v-.304)*95)
    else:
        h=v*365+2*sn(u*9*pi)
        for j in [16,117,208,234]:
            seam(h-j,.95)
        light(12*g((h-78)/26)+17*g((h-180)/28))
        lay([120,37,22],.49*sat((h-208)*.25))
        light(g((h-221)/11)*(13*cs(u*2*pi*32)+18))
        mask=soft((.663-v)*84)
    light(nap(x+y*.3,z)*.55+noise*2)
    AO(1.3)
    C=blend(base,C,mask)
def pigment(t):
    global C
    fur()
    if t in teamtags or t=='hat':wool(t);return
    if t=='keeper':
        C=blend([11,43,62],[48,145,138],L)
        light(knit(u*6,v*9)*.52)
        lay([255,186,53],sat((.035-abs(abs(u-.5)-.39))*60)*soft(5*sn(65*v)))
        lay([255,179,38],sat((1-abs((u-.5)*3.4)-abs((v-.47)*5))*22))
        AO(1)
        return
    if t=='face':facial();return
    if t=='mouth':mouthpaint();return
    if t=='snout':snoutpaint();return
    if t.startswith('ear'):
        # shadow under the fold, luminous rolled edges
        d=abs(u-.5)
        h=soft((v-.13)*3)
        lay(blend([154,39,47],[255,122,112],L),h*.64)
        lay([152,36,41],g((d-.059)/.18)*g((v-.4)/.42)*.6)
        lay([255,186,153],g((d-.278)/.05)*h*.58)
        lay([255,193,145],g((d-.25)/.047)*h*.5)
        lay([233,84,89],g((d-.40)/.14)*g((v-.72)/.4)*.37)
        light(nap(u*530+sn(v*8)*5,v*321)*.94)
        return
    light(nap(x+.33*y,z)*.67)
    if t.startswith(('thumb','digit','arm')):
        lay([241,108,96],soft((a-356)/68)*.38)
        light(-12*soft((a-364)/50)*g(v/.19))
    if t=='coat':
        # Round underbelly with reflected light on the edge of the jacket
        lay([255,203,164],g(x/116)*g((z-255)/69)*soft((-y-50)/61)*.43)
        lay([157,47,49],g((v-.316)/.043)*.44)
    if t.startswith('leg'):
        c=(u-.5)*2
        b=abs(c)
        mask=soft((-y-59)/28)*sat((64-z-10*((b-.17)*6)**2+noise*1.7)/5)
        shadow=g((z-55)/7)*soft((-y-78)/44)
        lay([172,64,49],shadow*.54)
        m=blend([129,43,50],[217,104,79],L)
        lay(m,mask)
        light(mask*(-49*g(c/.027)+22*g((b-.161)/.07)*g((z-42)/10)+noise*2))
        lay([95,27,39],sat((.023-b)*95)*mask)
        # suede on the soles
        sole=soft((.197-v)*9)
        lay(blend([171,67,71],[217,115,95],L),sole*.88)
        light(sole*(noise*3+g((v-.105)/.02)*-19))
    if t=='coat' or t.startswith('arm'):coatpaint(t)
    if t=='curl':
        light(12*sn(u*6.28+.35))
        lay([236,97,101],v*v*.45)
