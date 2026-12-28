height=1995.42902
# Wick, dished crown and taper share one skin
patch('wick',726,194,934,232)
wick=[]
for i,(z,x,d,r) in enumerate([(height-6,14,16,7),(1979,4,19,6.5),(1950,5,20,7.8),(1947,5,20,19),(1951,2,20,40),(1959,0,20,51)]):
    loop=ring(4 if i<3 else 6 if i in (3,4) else 12,lambda a:v(x+sin(a)*r,d+cos(a)*r,z+(sin(a)*min(i/5,1)**3*8+cos(3*a)*2 if i>=3 else 0),'head'))
    if not i:cap(loop,v(15,15,height,'head'),.07,0)
    else:strip(wick,loop,cur,[.07,.20,.39,.53,.8,1][i])
    wick=loop;cur=[.07,.20,.39,.53,.8,1][i]
patch('candle',726,6,1018,182)
cur=0
for z,r,ht in [(1947,56,.08),(1900,53,.35),(1824,60,.77),(1794,81,1)]:
    loop=ring(12,lambda a:v(sin(a)*r+3*sin(z*.03)+2*cos(a*4),20+cos(a)*(r+4+4*sin(a*3)),z+sin(a)*7+cos(a*3)*4,'head'))
    strip(wick,loop,cur,ht)
    wick=loop;cur=ht
patch('head',6,6,714,300)
# Portrait ordinate, line of nose/eye/temple/cheek and outer contour of waves
profiles=[
# y  x for 1..6        d centre..6                    x7,x8   d7,d8   back

(48, [24,49,66,83,94,100],[154,157,139,123,112,93,85],115,123,72,25,-90),
(111,[24,47,68,80,90,103],[177,174,149,134,119,111,106],119,132,85,28,-102),
(160,[17,42,67,80,88,99],[154,155,142,129,112,109,115],120,136,88,29,-107),
(205,[15,41,66,79,88,99],[154,162,154,143,116,107,112],115,133,84,28,-112),
(239,[15,41,66,80,86,96],[158,150,135,132,112,108,115],120,137,87,29,-116),
(274,[15,40,66,82,88,99],[169,138,124,122,109,103,111],127,154,92,30,-114),
(311,[16,40,66,86,91,102],[185,144,135,131,116,96,102],134,164,83,26,-118),
(336,[20,39,66,85,90,101],[195,155,149,143,119,87,84],134,155,72,23,-121),
(374,[22,39,63,76,81,98],[199,172,146,136,110,69,62],122,137,59,10,-125),
(399,[17,34,58,74,79,99],[162,154,144,128,100,67,58],121,129,48,1,-143),
(433,[17,33,53,68,75,94],[164,161,145,127,93,62,51],119,132,35,-8,-159),
(459,[15,30,49,62,71,87],[149,150,141,121,90,61,47],113,125,30,-18,-171),
(482,[16,28,47,58,69,80],[157,154,139,112,82,56,46],105,131,30,-12,-176),
(523,[16,28,42,55,63,79],[153,150,132,105,80,66,56],116,149,38,-9,-168),
(553,[14,25,39,51,64,83],[140,139,118,100,83,75,69],125,153,55,0,-159),
(588,[14,27,42,55,69,92],[91,90,91,95,90,88,83],123,139,68,11,-137)]
loops=[]
def huv(i):return .5+i/26
def hv(y):return (y+76)/664
prev=wick;cur=0
for ri,(yp,xx,dd,x7,x8,d7,d8,back) in enumerate(profiles):
    loop=[]
    for j in range(-13,13):
        i=abs(j);side=-1 if j<0 else 1
        if i==2 and yp==274:loop.append(None);continue
        if i<=8:
            x=([0]+xx+[x7,x8])[i]*side
            d=(dd+[d7,d8])[i]
        else:
            a=(i-8)*pi/10
            x=(x8+5*sin(ri*.75+i*.7)*sin(a*2))*cos(a)*side
            d=mix(d8,back,sin(a))+(cos(3*a+ri*.54+side)*8 if i<13 else 0)
        z=1770-yp*.555
        if yp<160:
            t=math.exp(-((yp-98)/74)**2)
            x+=t*(6+6*math.sin(j*.78))
            d+=t*5*math.cos(j*1.7)
            z+=t*6*math.sin(j*.76)
        if i>=5:
            t=clip((i-5)/3)
            z+=7*t*sin(j*.8+ri*.61)
            x+=t*6*sin(ri*.58+j)
        if yp in [205,239] and i<5:
            z+=[4,6,0,-9,-12][i]
        if yp>=433 and i<=5:
            t=math.sin((yp-433)/155*pi)
            z+=t*[0,0,2,5,14,10][i]
        if yp>=433 and i<=5:
            z+=clip((yp-433)/95)*[12,12,13,11,7,3][i]
        if yp==553 and i<=2:z-=7-i*2
        if yp==588:
            z+=2*cos(j)+2
            d-=21*clip((6-i)*.32)
            if i>=3:
                ph=(i-3)*pi/10
                x=side*(46+81*sin(ph*.89)+23*sin(ph*2)) if i<10 else side*118*cos((i-8)*pi/10)
                d=92*cos(ph)-max(0,i-8)*3
                if i==13:x=0
        if i>4 and yp>=399:
            f=clip((yp-399)/150)*clip((i-4)*.32)
            x*=1-.09*f
            d*=1-.13*f
        if ri==15:w={'chest':.38,'neck':.53,'head':.09}
        else:w=blend({'head':1},'neck',clip((yp-410)/175)*.68*clip((i-3)/4))
        if 433<=yp<=553 and i<6:
            w=blend(w,'jaw',clip((yp-439)/46)*[.55,.55,.47,.36,.19,.06][i])
        loop.append(v(x,d,z,w))
    if yp==274 or yp==311:
        strip(prev,loop,cur,hv(yp),skip=[10,11,14,15])
    else:strip(prev,loop,cur,hv(yp))
    prev=loop;cur=hv(yp);loops.append(loop)
# Inlay two octagonal lights in the dark hollows. Both rims are shared.
for side in [-1,1]:
    brim=[];pupil=[];uv=[];pu=[]
    for k,(dx,dy) in enumerate([(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]):
        col=2*side+dx
        brim.append(loops[5+dy][13+col]);uv.append((huv(col),hv([239,274,311][1+dy])))
        a=k*pi/4
        pupil.append(v(40*side+11.4*cos(a),132-2*side*cos(a),1618-11.5*sin(a),'head'))
        pu.append((huv(2*side+.51*cos(a)),hv(274+21*sin(a))))
    tip=v(40*side,139,1618,'head')
    for k in range(8):
        l=(k+1)%8
        poly([brim[k],brim[l],pupil[l],pupil[k]],[uv[k],uv[l],pu[l],pu[k]])
    slot=946 if side<0 else 988
    patch('light'+str(side),slot,194,slot+30,232)
    for k in range(8):
        def rim(a):return (.50+.5*cos(pi*a/4),.5+.5*sin(pi*a/4))
        poly([pupil[k],pupil[(k+1)%8],tip],[rim(k),rim(k+1),(.5,.5)],True)
    patch('head',6,6,714,300)
neck=prev
