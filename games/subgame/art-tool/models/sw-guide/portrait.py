from atelier import *
S=.302
def point(x,d,h):return v(x*S,(d-1140)*S,1506+(662-h)*S)
def unpoint(p):
    x,y,z=p
    return v(x/S,1140+y/S,662-(z-1506)/S)
eyec={k:point(s*92,932,346) for k,s in sides.items()}
# horizontal contour studies. first ordinate at glabella / nasal spine / chin.
# x stations below 500: 0,12,24,34,46,62,82,104,125,144,161,178,193,201,205
sections=[
(120,885,886,887,889,891,895,901,909,921,936,954,975,1002,1040,1085),
(148,868,868,869,871,874,879,885,894,906,922,940,962,992,1034,1087),
(188,851,851,852,853,856,860,867,877,889,905,922,944,978,1023,1087),
(232,840,840,841,842,844,847,853,863,877,894,913,935,967,1016,1091),
(269,838,839,840,841,842,844,848,858,873,892,912,937,966,1014,1092),
(293,842,843,845,848,850,851,853,864,879,899,919,941,968,1010,1095),
(312,848,851,858,866,871,868,867,876,890,909,927,946,971,1008,1098),
(330,850,854,868,879,885,884,880,887,893,911,933,946,970,1007,1101),
(350,845,852,869,885,891,884,878,884,896,917,933,945,966,1005,1105),
(364,838,847,867,883,891,878,877,882,894,911,924,939,961,1004,1109),
(384,826,836,863,879,882,877,874,878,887,897,911,929,958,1005,1113),
(406,812,823,857,872,873,869,867,871,880,893,907,928,958,1005,1116),
(427,799,808,843,857,863,862,864,869,881,896,912,933,963,1007,1118),
(441,794,800,821,839,855,860,863,870,883,898,917,938,966,1009,1118),
(453,794,798,814,829,855,857,863,871,886,902,922,943,971,1013,1116),
(465,801,805,818,833,856,857,862,872,888,905,926,946,975,1015,1114),
(474,811,823,836,841,858,858,861,874,891,910,929,949,978,1018,1114),
(482,826,836,843,853,860,858,861,874,893,914,933,953,981,1019,1112),
(489,834,833,843,850,855,857,862,875,895,916,936,956,984,1021,1110),
(504,836,834,837,842,849,855,865,879,898,918,939,959,986,1022,1109),
(525,829,829,834,842,852,864,874,887,904,924,944,963,989,1025,1107),
(546,843,843,847,855,865,874,885,899,918,940,960,978,1000,1035,1105),
(568,843,845,852,862,874,882,893,911,931,953,974,993,1014,1046,1101),
(588,861,861,863,870,881,893,906,922,944,967,989,1010,1032,1057,1097),
(604,861,861,864,873,886,900,918,938,960,982,1004,1024,1044,1066,1093),
(623,860,861,865,876,893,911,931,952,977,1003,1026,1044,1060,1076,1090),
(642,867,868,873,884,904,923,947,970,996,1021,1045,1061,1075,1086,1094),
(655,880,883,889,901,919,940,964,987,1012,1038,1060,1078,1090,1099,1106),
(662,905,906,912,926,942,965,989,1014,1037,1059,1080,1096,1108,1118,1128)]
def portrait(m,e):
    line=[];center={};end={};temple={}
    m.tag='face';m.hairline={}
    for k,s in sides.items():
        def add(x,d,h,w='head',c=None):
            if x==0 and (d,h) in center:return center[d,h]
            # unwrap outer margin by arc length, avoid projecting across jaw silhouette
            u=x if c==None else c
            a=m.add(point(s*x,d,h),w,(256+s*u*.985,6+(h-120)*.896))
            if x==0:center[d,h]=a
            return a
        rows={}
        active=[row for row in sections if row[0] not in (269,406,489,604)]
        for i,(h,*ds) in enumerate(active):
            row=[]
            for j,d in enumerate(ds):
                if 312<h<384 and 3<j<10 or 504<h<588 and j<6:continue
                x=[0,12,24,34,46,62,82,104,125,144,161,178,193,201,205][j]
                x=x*np.interp(h,[120,230,310,390,440,504,546,588,623,642,655,662],[.90,.985,1,.992,.964,.86,.775,.705,.67,.657,.64,.625])
                if h>=406:
                    x=np.interp(h,[406,440,489,504,546,568,588,604,623,642,655,662],
                         np.array([[0,12,24,34,46,62,82,104,125,144,161,177,191,198,202],
                         [0,11,23,34,45,62,82,103,124,143,160,176,188,195,198],
                         [0,11,23,34,45,62,82,102,121,141,157,171,181,185,187],
                         [0,11,23,34,45,62,82,102,121,140,155,169,178,181,182],
                         [0,11,23,34,45,62,82,101,119,135,150,161,166,167,166],
                         [0,11,23,34,45,62,82,100,117,132,145,156,160,159,157],
                         [0,11,23,34,45,62,82,99,115,129,140,149,153,152,150],
                         [0,11,22,34,45,61,79,95,111,125,136,144,148,146,143],
                         [0,11,22,34,45,60,76,91,106,119,130,138,141,140,136],
                         [0,10,21,32,43,57,71,85,99,113,124,132,135,133,130],
                         [0,10,20,30,41,54,67,81,95,108,119,126,130,128,124],
                         [0,10,20,30,40,51,63,76,89,102,114,121,125,124,121]])[:,j])
                if h<=232:
                    d-= np.interp(h,[120,148,188,232],[24,14,5,0])*smooth((190-x)/80)
                    x+= np.interp(h,[120,148,188,232],[19,20,19,13])*smooth((x-95)/90)
                if 232<h<=350:
                    x+=np.interp(h,[232,293,330,350],[13,9,5,0])*smooth((x-156)/49)
                if 427<=h<=474:
                    d+=gauss((h-450)/20)*(1.6*gauss((x-13)/6)-1.3*gauss(x/6))
                hh=h
                if h>440:
                    hh-=((h-440)/222)**1.34*[0,0,0,1,5,10,18,27,37,48,61,75,90,104,118][j]
                    d+=max(0,(h-504)/158)*max(0,(j-10)/4)*15
                w='head'
                if 232<=h<=330:w=pair('head','brow'+k,smooth((x-18)/41)*smooth((187-x)/44)*np.interp(h,[232,269,293,312,330],[0,.57,1,.45,0]))
                if h>=546:w=pair('head','jaw',smooth((hh-543)/65))
                u=mix(x,[0,12,24,34,46,62,82,104,125,144,161,181,202,224,247][j],smooth((h-490)/160)*smooth(j/9))
                if j>=11:u=max(u,[181,202,224,247][j-11])
                a=add(x,d,hh,w,u)
                if h>440:a=uv(a,a[1],6+(h-120)*.896)
                row.append(a)
            if i:
                ph=active[i-1][0];prev=rows[ph]
                if ph>=312 and h<=384:
                    m.band(prev[:4],row[:4]);m.band(prev[-5:],row[-5:])
                elif ph>=504 and h<=588:m.band(prev[-9:],row[-9:])
                else:m.band(prev,row)
            rows[h]=row
        m.hairline[k]=rows[120]+[rows[h][-1] for h in (148,188,232,293,312,330,350,364)]
        # Four concentric orbital loops. Upper lid slides over a rotating globe.
        outer=rows[312][3:11]+[rows[h][-5] for h in [330,350,364]]+rows[384][10:2:-1]+[rows[h][3] for h in [364,350,330]]
        xx=[49,53,62,74,87,100,113,122,130,136,140,143]
        top=[357,352,345,339,335,334,335,337,340,343,346,349]
        low=[357,358,358,359,361,362,362,360,358,355,352,349]
        def globe(x,h):
            return 932-sqrt(max(12,54**2-(x-92)**2-(h-346)**2))
        prev=outer
        # map orbital rectangle to medial canthus on left and lateral canthus on right
        outer=outer[-2:]+outer[:-2]
        prev=outer
        for layer in [0,1,2,3]:
            loop=[]
            for i,a in enumerate(outer):
                j=min(i,22-i)
                x=xx[j];h=(top if i<=10 else low)[j]
                dx,dy,dz=unpoint(m.pos(a))*[s,1,1]
                dep=globe(x,h)
                isup=i<=11
                spread=sin(j*pi/11)
                f=(low[j]-top[j])/28. if isup else 0
                if layer==0:
                    x=mix(x,dx,.61);h=mix(h,dz,.59)
                    d=mix(dep,dy,.63)-6*spread
                    w=pair('head','lid'+k,f*.13)
                elif layer==1:
                    x=mix(x,dx,.22)
                    h=mix(h,dz,.28)
                    d=mix(dep,dy,.25)-(8 if isup else 2)-4*spread
                    w=pair('head','lid'+k,f*.53)
                else:
                    d=dep- (7 if isup else 2) if layer==2 else dep+(1.15 if isup else 3)
                    w=pair('head','lid'+k,f)
                if j==0:
                    d=[881,885,888,901][layer]
                    x=[39,44,49,49][layer];h=[355,356,357,357][layer]
                if j==11:
                    d=[923,921,918,927][layer]
                    x=[154,148,143,143][layer];h=[348,348,349,349][layer]
                a=add(x,d,h,w)
                if layer==3:a=uv(a,a[1],a[2]+(1.7 if isup else -1.3))
                loop.append(a)
            m.band(prev,loop,True)
            prev=loop
        e.tag='eyes'
        # spherical cap following the limbus. Back of each eye is culled.
        prev=None
        for j in range(5):
            row=[]
            for i in range(11):
                dx=(i-5)*10.65
                dh=(j-2)*13.5*sqrt(1-(dx/54)**2)
                a=e.add(point(s*(92+dx),globe(92+dx,346+dh),346+dh),'eye'+k,(588+dx*1.17,42+dh*1.17))
                row.append(a)
            if j:e.band(prev,row)
            prev=row
        # cupid's bow, tubercle, vermilion rolls and the closed lip line
        outer=rows[504][:7]+[rows[h][0] for h in (525,546,568)]+rows[588][6::-1]
        prev=outer
        for n,(xs,up,dn,du,dd) in enumerate([
        ([0,11,21,31,42,53,63,71,75],[516,514,513,516,521,526,532,538,546],[582,582,579,576,572,567,561,554,546],[832,829,832,838,846,854,864,869,872],[858,858,859,862,864,867,869,871,872]),
        ([0,10,18,28,39,48,56,63,68],[529,526,524,527,533,537,540,543,546],[574,574,572,569,565,561,556,551,546],[828,827,830,837,846,852,860,866,869],[846,846,848,852,856,861,864,867,869]),
        ([0,9,18,27,37,46,53,59,63],[540,539,536,537,540,542,544,545,546],[560,560,559,558,555,553,551,549,546],[834,834,836,840,848,855,861,865,867],[842,842,844,848,853,858,862,866,867])]):
            loop=[]
            for i in range(17):
                j=min(i,16-i)
                x=xs[j];h=(up if i<=8 else dn)[j];d=(du if i<=8 else dd)[j]
                w=lerpw(pair('head','jaw',.52 if i>8 else 0),'smile',smooth((x-23)/36)*[.53,.84,1][n])
                loop.append(add(x,d,h,w))
            m.band(prev,loop);prev=loop
        line=[add(x,d,h,pair('head','smile',smooth((x-24)/33))) for x,d,h in zip([0,9,18,27,37,46,53,59],[845,845,846,849,855,860,864,866],[547,546,544,544,545,546,547,547])]+[prev[8]]
        m.band(prev[:9],line);m.band(line,prev[:7:-1])
        end[k]=rows[662];temple[k]=[row[-1] for row in rows.values()]
    m.snapshot('mask')
    return end,temple


def paint_face(img,m):
    plate=xyz_img('plates.png')
    chosen=xyz_img('refs/guide-face.jpg')
    def skin(x,y,z,i,j):
        h=662-(z-1506)/S;d=1140+y/S;x=x/S
        a=np.abs(x)
        # Keep the moving lash line distinct. Don't project the iris onto the eyelid.
        top=np.interp(a,[49,53,62,74,87,100,113,124,133,139,143,153],[357,352,345,339,335,334,335,338,341,345,349,349])
        low=np.interp(a,[49,53,62,74,87,100,113,122,130,136,140,143],[357,358,358,359,361,362,362,360,358,355,352,349])
        reg=smooth((a-44)/7)*smooth((148-a)/7)
        dh=np.where(h<=(top+low)*.5,np.minimum(h,top-1.1),np.maximum(h,low+1.5))
        H=mix(h,dh,reg)
        # Gently re-arc the outside corner with its lashes, keeping the iris fixed.
        H-=smooth((a-118)/26)*6*gauss((h-349)/18)
        H+=(9.1*gauss((a-48)/54)-4.9*gauss((a-150)/48))*gauss((h-292)/25)
        # never sample outside the painted jaw or across the hairline
        bound=np.interp(h,[120,160,205,266,332,405,490,543,575,615,645,662],[30,85,142,169,188,189,164,138,117,80,39,12])
        hairline=np.interp(a,[0,40,85,120,150,172,190],[158,153,166,187,220,262,312])
        A=np.minimum(a,bound-15*smooth((320-h)/35))
        face=sample(plate,368+np.sign(x)*A,np.minimum(654,np.maximum(H,hairline+17)))
        side_d=np.minimum(1012,955+.56*(d-951))
        side_d=np.minimum(side_d,978+.24*np.maximum(0,h-338))
        side=sample(plate,np.maximum(side_d,911),np.minimum(np.maximum(252,h-9),627-(d-924)*.24))
        side=blend(side,sample(plate,945+0.18*(d-1010),np.maximum(245,h-9)),
                   smooth((d-972)/32)*smooth((428-h)/52))
        side-=v(29,27,21)*(smooth((d-972)/125)*smooth((506-h)/133))[:,None]
        f=smooth((a-125)/54)*smooth((d-913)/96)
        f=np.maximum(f,smooth((d-898)/90)*smooth((h-555)/65))
        face=blend(face,side,f)
        # ink wash at temples, reflected cream on lower planes
        face=(face-v(175,146,126))*1.08+v(172,146,128)
        face-=v(27,24,19)*smooth((193-h)/54)[:,None]
        face-=v(26,24,21)*(smooth((a-137)/85)*smooth((440-h)/140)+.48*smooth((d-990)/111))[:,None]
        face-=v(31,29,24)*smooth((h-527)/120)[:,None]*smooth((d-910)/98)[:,None]
        face+=v(5,4,3)*gauss((a-97)/72)[:,None]*gauss((h-437)/47)[:,None]
        bounce=gauss((x+96)/124)*gauss((h-560)/107)
        face+=v(63,35,10)*bounce[:,None]+v(23,15,7)*(gauss((x+9)/54)*gauss((h-629)/84))[:,None]
        face+=v(19,11,4)*(gauss((x+8)/29)*gauss((h-471)/16))[:,None]
        # darken just the lash root, reinforce the outer flick
        shadow=gauss((h-top+6)/5)*reg
        face=blend(face,v(129,99,82),shadow*.27)
        line=gauss((h-top+.8)/2.25)*reg
        face=blend(face,v(47,35,31),line*.78)
        face=blend(face,v(65,42,32),.32*gauss((h-(348-.016*(a-140)))/1.55)*gauss((a-143)/10))
        face=blend(face,v(62,39,32),.38*gauss((h-546)/1.7)*gauss((a-51)/13))
        # Fine hairs end inside the shadow of the parting. Use the same
        # source and coordinates for the corresponding edge on the crown.
        face-=v(34,29,24)*(smooth((a-114)/55)*smooth((505-h)/147))[:,None]
        face-=v(21,18,14)*(gauss((h-354)/27)*gauss((a-93)/57))[:,None]
        face-=v(8,6,4)*gauss((h-561)/31)[:,None]*gauss((a-4)/63)[:,None]
        # bone-white rim dies away before it reaches the cheek
        face+=v(14,9,3)*(gauss((a-57)/27)*gauss((h-645)/8))[:,None]
        # Gradual sideburn shadow. The same reflected ink value runs past
        # the front of the ear, fading high before the cheekbone.
        face=blend(face,v(89,68,54),.5*smooth((d-982)/79)*smooth((453-h)/77))
        fade=smooth((d-1018)/121)*smooth((1573-z)/38)
        face=blend(face,v(133,109,93),.88*fade)
        return blend(face,fringe(chosen,a,h,d),roots_mask(a,h,d))
    bake_faces(m,'face',skin,img)
    u,w=pixels(520,6,136,72);dx=(u-.5)*136/1.17;dh=(w-.5)*72/1.17
    r=np.hypot(dx,dh+1)
    q=sample(plate,460+dx*.96,345+np.clip(dh,-7,10))
    sclera=v(134,112,99)-v(49,49,45)*(sat((np.abs(dx)-21)/30)+.63*smooth((-dh+1)/22))[...,None]
    iris=blend(q,v(44,34,30),.62*smooth((r-13)/6))
    iris=blend(iris,v(40,32,29),smooth((6.7-r)/1.3))
    col=blend(sclera,iris,sat((19-r)/1.3))
    col+=v(19,10,3)*gauss((dh-8)/5)[...,None]*gauss(dx/12)[...,None]
    for px,py,rad,c in [(-4,2.7,1.98,v(255,179,53)),(3,-4,1.12,v(255,238,203))]:
        col=blend(col,c,smooth((rad+.6-np.hypot(dx-px,dh-py))/1.1))
    img[6:78,520:656]=col
    u,w=pixels(667,6,68,98)
    img[6:104,667:735]=sample(plate,1120+112*u,303+167*w)*.86
    u,w=pixels(523,86,132,20)
    img[86:106,523:655]=blend(v(57,46,40),v(156,127,108),smooth((u+.16*w)/.69))
    u,w=pixels(258,731,48,45)
    fade=.29*u+.58*w+.17*gauss((w-.65-.28*u)/.29)
    img[731:776,258:306]=blend(v(165,137,119),v(124,98,82),fade)
    u,w=pixels(521,115,216,59)
    shade=gauss((u-.5)/.206)*(.4+.6*smooth((w-.06)/.72))
    neck=v(123,98,82)+v(73,65,55)*shade[...,None]+v(54,39,19)*(gauss((u-.36-.08*w)/.077)*w)[...,None]


    source=sample(chosen,345+118*(u-.45),605+w*51)
    img[115:174,521:737]=neck+(source-source.mean(axis=(0,1)))*.48
    u,w=pixels(780,707,51,25)
    for j in (0,32):
        x=u if j else 1-u
        # Soft occlusion behind each lobe and below the line of hair.
        fade=gauss((x-.03)/.27)*gauss(w/.69)
        colour=v(124,99,83)+v(21,20,17)*fade[...,None]
        colour-=v(24,21,19)*(gauss((x-.74)/.36)*gauss(w/.68))[...,None]
        img[707+j:732+j,780:831]=colour

def roots_mask(a,h,d):
    line=np.interp(a,[0,37,75,110,130,150,169,186,205],[163,160,172,199,225,253,289,312,353])
    return np.maximum(smooth((line+37-h)/48),smooth((d-989)/111)*smooth((398-h+.25*(d-1080))/59))
def fringe(picture,a,h,d):
    # A continuous hairline with a short, warm part.
    line=np.interp(a,[0,37,75,110,130,150,169,186,205],[163,160,172,199,225,253,289,312,353])
    y=np.interp(a,[0,37,75,110,130,150,169,186,205],[149,143,153,182,212,245,304,351,378])
    x=1.095*a
    at=sample(picture,256+x,np.maximum(1,y+h-line))
    shade=smooth((a-105)/90)
    at=blend(at,np.minimum(at,v(120,97,80)),shade)
    col=v(40,35,32)+(at-v(40,35,32))*.83
    alpha=smooth((line+8-h+2.6*np.sin(.44*a-.19*h)+1.5*np.sin(a*1.8-.55*h))/30)
    tone=v(181,151,129)-v(62,53,47)*shade[...,None]
    col=blend(tone,col,np.maximum(alpha,1-smooth((at[...,0]-56)/94)))
    # Merge the nap into the ink above and behind the ear.
    strand=h+.072*(1140-d)+.00091*(d-1000)**2
    deep=38+1.6*np.sin(.22*strand-.15*a)+1.9*np.sin(.39*strand-.21*a)
    deep+=.39*(sample(picture,377+.297*(d-876)+.22*h,29+.24*h)[...,0]-45)
    return blend(col,np.maximum(25,deep)[...,None]*v(1.05,.961,.914),.91*smooth((d-962)/121))
