from form import *

def build(n,rows,w,h,caps=(20,20),vs=None):
    strip(tile(n,w,h),rows,vs=vs)
    for i,dim in enumerate(caps):
        if dim:
            cap(n+('A' if not i else 'B'),rows[0 if not i else -1],*((dim,) if isinstance(dim,int) else dim))
def body():
    # raised perimeter and changing section from fuel tank to the split saddle, then a swept tail
    rings=[]
    for j,(y,w,z,b,l,r) in enumerate([
        (-.449,.084,.93,.757,.883,.784),
        (-.355,.137,.989,.609,.913,.724),
        (-.254,.176,1.028,.391,.936,.659),
        (-.118,.182,1.041,.335,.925,.683),
        (-.003,.166,1.012,.327,.897,.682),
        (.115,.135,.951,.337,.842,.645),
        (.174,.112,.891,.418,.794,.699),
        (.239,.112,.865,.622,.789,.714),
        (.346,.121,.853,.744,.805,.777),
        (.476,.137,.867,.793,.84,.815),
        (.558,.132,.923,.817,.875,.839),
        (.615,.127,.958,.832,.917,.865),
        (.759,.124,.986,.857,.947,.89),
        (.909,.107,1.003,.895,.97,.929),
        (.97,.092,.996,.922,.968,.938)]):
        half=[(0,z),(.72,z-(z-l)*.23),(1,l),(.92,r),(.80,b+.19*(r-b)),(.54,b+.02*(r-b)),(0,b)]
        if j<8:
            half[3]=(.79,r)
            half[4]=(.82,b+.28*(r-b))
        if j>=9:
            half[1]=(.62,z-(z-l)*.4);half[3]=(.91,r);half[4]=(.69,b+.22*(r-b))
        pts=half+[(-x,t) for x,t in half[-2:0:-1]]
        rr=[]
        for i,(x,z1) in enumerate(pts):
            yy=y
            if j in (6,7) and i in (4,5,6,7,8): yy+=.06 if j==6 else .049
            if j==14:yy+=.028*(z1-z)/.074-.023*abs(x)
            rr.append(vert((x*w,yy,z1)))
        rings.append(rr[6:]+rr[:6])
    build('body',rings,316,363,((55,44),0),[0,1.1,2.2,3.45,4.55,5.65,6.55,7.55,8.7,10,10.9,11.5,13,14.5,15.2])
    rim=rings[-1]
    inner=[]
    for i in rim:
        x,y,z=V[i]
        inner.append(vert((x*.775,y+.01,.966+(z-.963)*.77)))
    strip(tile('brim',94,12),[rim,inner])
    cap('brake',inner,72,27,[(V[i][0],V[i][2]) for i in inner][::-1])
def panel(s):
    # swept angular fairing with blade ridge
    curve=[(-.592,.85,.172),(-.455,.912,.198),(-.279,.921,.204),(-.113,.875,.187),(.009,.797,.163),(-.098,.73,.186),(-.185,.58,.204),(-.246,.406,.174),(-.333,.532,.202),(-.406,.711,.22)]
    cy=-.313;cz=.763
    rings=[]
    for k,(f,d) in enumerate([(.91,-.054),(1,-.009),(.94,.009)]):
        rings.append([vert((s*(x+d),cy+(y-cy)*f,cz+(z-cz)*f)) for y,z,x in curve])
    strip(tile('fairrim',217,22),rings)
    for k,name,w in [(0,'lining',69),(2,'fair',156)]:
        t=tile(name,w,int(w*.87))
        mid=vert((s*(.157 if not k else .235),cy,cz))
        rr=rings[k]
        for i,j in zip(rr,rr[1:]+rr[:1]):
            tri(t,[i,j,mid],[(V[v][1],V[v][2]) for v in [i,j,mid]])
def cockpit():
    rings=[]
    # opening, lip, shaped nose and dashboard
    for y,w,c,h,taper in [
        (-.821,.079,.948,.038,.81),(-.827,.094,.948,.052,.78),(-.785,.139,.946,.094,.72),
        (-.682,.169,.951,.143,.73),(-.589,.151,.966,.136,.76),(-.549,.11,.968,.099,.83)]:
        rr=[]
        for i in range(12):
            a=i*pi/6;u=sin(a);v=cos(a)
            x=w*np.sign(u)*abs(u)**.66*(1+min(0,v)*(1-taper))
            z=c+h*np.sign(v)*abs(v)**.68
            yy=y+(.009 if w<.10 else .032)*u*u
            if w>.095:yy+=.032*max(0,v)**2
            rr.append(vert((x,yy,z),'fork'))
        rings.append(rr[6:]+rr[:6])
    build('cowl',rings,196,94,(0,59),[0,.32,1.27,2.59,3.51,4.18])
    cap('lamp',rings[0],81,40)
    # faceted curved glass
    rows=[]
    for z,y,w in [(1.049,-.703,.131),(1.124,-.646,.128),(1.209,-.57,.111),(1.23,-.552,.09)]:
        rr=[]
        for i in range(10):
            u=[-1,-.55,0,.55,1,1,.55,0,-.55,-1][i]
            rr.append(vert((u*w,y+.065*u*u+(.017 if i>=5 else 0),z-.026*u*u),'fork'))
        rows.append(rr)
    build('screen',rows,118,53,(13,13))
    # fender
    rows=[]
    for y,z,w in [(-1.033,.631,.051),(-.947,.7,.078),(-.819,.742,.084),(-.705,.745,.089),(-.603,.73,.1),(-.54,.697,.084)]:
        rows.append([vert((x*w,y,z+dz),'fork') for x,dz in [(0,0),(.81,-.012),(1,-.058),(0,-.025),(-1,-.058),(-.81,-.012)]])
    build('guard',rows,82,118,(12,12))
def pipe(s):
    rr=[]
    for x,y,z,r,k in [(.11,-.178,.399,.031,1.25),(.149,-.147,.338,.033,.46),(.157,-.057,.323,.031,0),(.175,.227,.331,.035,-.20),(.202,.432,.389,.043,-.27),(.211,.484,.407,.065,-.27),(.224,.838,.505,.072,-.27),(.225,.89,.519,.069,-.27),(.225,.951,.535,.061,-.27),(.225,.954,.537,.044,-.27),(.225,.89,.519,.04,-.27)]:
        rr.append(ellipse((s*x,y,z),(s*r,0,0),(0,r*sin(k),r*cos(k)),8,'frame',pi/4))
    build('pipe',rr,97,281,(13,22),[0,.67,1.45,4.15,6.32,7,10.58,11.15,11.94,12.2,12.94])
def hardware(s):
    rr=[]
    for z,r in [(.291015625+.432*.026*sin(4*pi/7),.026),(.32,.043),(.372,.032),(.697,.028),(.72,.039),(.961,.042)]:
        y=-.74+(z-.33)*.433
        rr.append(ellipse((s*.113,y,z),(s*r,0,0),(0,r,-.432*r),7,'fork'))
    build('fork',rr,59,174,(13,13),[0,.34,.92,4.24,4.58,7])
    rr=[]
    for x,y,z,w,h in [(.126,.133,.539,.034,.032),(.127,.32,.457,.032,.054),(.129,.66,.338,.026,.044),(.129,.719,.320015625,.023,.029)]:
        rr.append([vert((s*(x+i*w),y,z+k*h)) for i,k in [(-1,1),(1,1),(1,-1),(-1,-1)]])
    build('swing',rr,60,121,(10,19))
    rr=[]
    for x,y,z,r in [(.053,-.47,.955,.028),(.102,-.466,.967,.032),(.226,-.408,1.003,.022),(.298,-.43,.993,.016),(.416,-.452,.977,.017)]:
        rr.append(ellipse((s*x,y,z),(0,r,0),(0,0,r),6,'fork'))
    build('grip',rr,40,96,(12,14))
    # rearview stalks
    rr=[]
    for x,y,z,r in [(.234,-.413,1.006,.016),(.305,-.438,1.099,.012),(.381,-.455,1.15,.014)]:
        rr.append(ellipse((s*x,y,z),(s*r,0,-r),(0,r,0),4,'fork'))
    build('stalk',rr,18,49,(10,10))
    rr=[]
    for k,(y,r) in enumerate([(-.492,.59),(-.468,1),(-.437,.96)]):
        rr.append([vert((s*(.41+x*r),y-x*.2,1.16+z*r),'fork') for x,z in [(-.07,-.021),(-.05,.018),(.042,.044),(.072,.037),(.067,-.004),(.036,-.023),(-.039,-.038)]])
    build('mirror',rr,84,23,((31,17),(42,25)))
    rr=[]
    for x in [.105,.30]:
        rr.append(ellipse((s*x,.237,.402+(.049 if x<.13 else .006)),(0,.023,0),(0,0,.021),5,'frame'))
    build('peg',rr,24,38,(9,11))
def number():
    rr=[]
    for y,z in [(.802,.889),(.96,.715)]:
        rr.append([vert((x,y+d,z+d)) for x,d in [(-.024,-.01),(.024,-.01),(.024,.01),(-.024,.01)]])
    build('rod',rr,22,63,(11,11))
    rr=[]
    for d in (-.012,.009):
        rr.append([vert((x,.999+d-z*.59,.661+z)) for x,z in [(-.088,-.068),(.088,-.068),(.088,.068),(-.088,.068)]])
    build('plate',rr,113,10,(32,(70,55)))
def machine():
    body();cockpit();number()
    rr=[]
    for y,w,z,h in [(-.628,.081,.959,.057),(-.54,.13,.932,.073),(-.469,.133,.93,.08),(-.407,.06,.887,.058)]:
        rr.append(ellipse((0,y,z),(w,0,0),(0,0,h),8,'fork',pi/8,.67))
    build('stem',rr,113,52,(23,22))
    for s in (-1,1):panel(s);pipe(s);hardware(s)
if __name__=='__main__':machine();orient()
