from forge import *

def pack(m,style):
    name=['rag','coat','quilt'][style]
    if m.far:
        curve=[(-.039,.3),(-.114,.24),(-.025,0),(.161,0),(.18,.3)] if style!=2 else [(-.065,.3),(-.12,.155),(-.06,0),(.144,0),(.18,.283)]
        if style==1:curve=[(-.046,.3),(-.12,.197),(-.082,0),(.154,0),(.18,.3)]
        sections=[(-.289,1),(.289,1)]
    else:
        curve=[(-.043,.3),(-.065,.25),(-.057,.126),(-.052,.041),(-.016,0),(.131,0),(.18,.069),(.161,.3)]
        sections=([(-.294,.89),(-.224,1),(.04,1),(.291,.92)], [(-.292,.91),(.025,1),(.206,.97),(.292,.9)])[style] if style<2 else [(-.294,.85),(-.235,1),(-.064,.97),(.216,1),(.293,.88)]
        if style==2:curve=[(-.046,.30),(-.109,.242),(-.12,.121),(-.077,.024),(-.008,0),(.127,0),(.175,.068),(.18,.241)]
    rings=[]
    for j,(x,amount) in enumerate(sections):
        r=[]
        for i,(y,z) in enumerate(curve):
            if m.far:
                r.append((x,y,z))
                continue
            yy=.04+(y-.04)*amount
            if style!=2 and i in (1,2,3):yy-=.014 if i==1 else .005
            if style==1 and i in (2,3): yy=-.075 if i==2 else -.07
            zz=.15+(z-.15)*amount
            if style==1 and i==5:yy+=.015
            if style==1 and i==4:yy-=.017
            xx=x+.008*sin(i*2.43+j*4.21)
            if i in (0,1,2,3) and style!=2:xx=x+.004*sin(i*1.9+j*1.8)
            if i==1 and style==0:zz-=.036 if j==1 else .006
            if i==2 and style==1:zz+=.022 if j==2 else 0
            if i==7 and style!=2:yy=.18 if j in [1,2] else yy
            if i==7 and style==2:zz+=.033 if j in [1,3] else .006
            r.append((xx,yy,zz))
        rings.append(r)
    def tex(i,j):
        s=(sections[j][0]+.30)/.60
        return s
    if m.far:vs=[0,.48,1,1,0]
    else:vs=[0,.19,.57,.875,1,1,.79,0]
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(len(a)):
            ps=[a[i],b[i],b[(i+1)%len(a)],a[(i+1)%len(a)]]
            u,v=tex(i,j),tex(i,j+1)
            if i==0 and j==1 and not m.far and style<2:
                hanging(m,a,b,style)
            elif i==len(a)-1 or i==(2 if m.far else 4):
                t='linen' if style<2 else 'quilt'
                m.f(ps,t,rect(u,.025,v,.815) if i==len(a)-1 else rect(u,.72,v,.165))
            else:
                t=name
                if not m.far and i>=5 and style==1:t='coat'
                m.f(ps,t,rect(u,vs[i],v,vs[(i+1)%len(a)]))
    for i in [0,-1]:
        if style==1:
            m.f(rings[i],'coat',[(.029+(p[1]+.12)*1.54,.035+(.3-p[2])*3.09) for p in rings[i]])
        else:m.plane(rings[i],'fold' if style==0 else 'roll',1,2,-.12,.18,.3,0)

def hanging(m,a,b,style):
    first=[a[0],b[0],b[1],a[1]]
    if style==0:
        mid=[(-.231,-.117,.248),(.042,-.113,.263),(.028,-.093,.221),(-.219,-.096,.207)]
        tip=[(-.196,-.12,.111),(-.112,-.114,.077),(-.116,-.079,.092),(-.194,-.083,.125)]
        tile='linen'
    else:
        mid=[(.018,-.12,.242),(.204,-.116,.218),(.21,-.091,.207),(.023,-.091,.22)]
        tip=[(-.009,-.12,.034),(.175,-.117,.018),(.179,-.079,.027),(-.004,-.08,.038)]
        tile='sleeve'
    for i in range(4):
        m.strip(band(first,mid,i),'linen' if i==0 else 'fold',.39,.25,333)
        if i==0:
            m.f(band(mid,tip,0),tile,rect(.025,.0,.97,.993 if not style else .863))
        else:
            m.strip([mid[i],tip[i],tip[(i+1)%4],mid[(i+1)%4]],'fold',.4,.38,310)
    m.f(tip,tile,rect(.05,.87,.94,1))

