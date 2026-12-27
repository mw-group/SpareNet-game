from forge import *
from math import radians

def flower(m):
    def circle(n,r,z,offset=0,xy=(0,0)):
        return [(xy[0]+r*cos(2*pi*i/n+offset),xy[1]+r*sin(2*pi*i/n+offset),z) for i in range(n)]
    def join(a,b,tile,axes,scale,shift):
        # Stitch two nested or lofted polygon loops of unequal valence.
        n=len(a);l=len(b);i=j=0
        while i<n or j<l:
            ps=[a[i%n],b[j%l]]
            if (i+.5)/n<(j+.5)/l:
                i+=1;ps.append(a[i%n])
            else:
                j+=1;ps.append(b[j%l])
            m.f(ps,tile,[(shift[0]+p[axes[0]]*scale[0],shift[1]+p[axes[1]]*scale[1]) for p in ps])
    n=6
    bottom=circle(4,.129,0,pi/4)
    lip=[(x,y*1.15,z) for x,y,z in circle(n,.13,.233)]
    base=circle(3,.013,.221,0,(-.01,.003))
    m.plane(bottom,'oxide',0,1,-.21,.21,.24,-.24)
    if m.far: wall=soil=lip
    else:
        wall=[(x*.939,y*.939,.198) for x,y,z in lip]
        soil=[(x*.857,y*.857,.224) for x,y,z in lip]
        for i in range(n):
            m.f(band(lip,wall,i),'rail',rect(.143+i*.098,0,.241+i*.098,.84))
            m.strip(band(lip,soil,i),'iron',.16*i,.38,434)
    # Six-sided rolled mouth narrowing into four feet of the old cup.
    for j in range(2):
        A,B,C=[wall[(3*j+i)%6] for i in (-1,0,1)]
        D,E=bottom[2*j-1],bottom[2*j]
        F,G=wall[2+j*3],bottom[1+j*2]
        for ps in [[A,B,D],[D,B,E],[E,B,C]]:
            m.f(ps,'step2',[(.60+.31*y/.26,.19+(.233-z)*3.39) for x,y,z in ps])
        m.f([C,F,G,E],'step2',rect(.281,.175,.421,.989))
    join(soil,base,'oxide',(0,1),(1.4,2.33),(.55,.42))
    if m.far:
        top=circle(3,.016,.385,0,(.019,-.004))
        for i in range(3):
            m.strip(band(base,top,i)[1:]+band(base,top,i)[:1],'leaf',.23,.42,336)
        head=[(.075,-.028,.43),(.014,-.018,.498),(-.035,-.024,.431),(.023,-.051,.479)]
        for ps in [[top[0],top[1],head[0]],[top[1],top[2],head[2]],[top[2],top[0],head[0],head[3]],[top[1],head[0],head[1],head[2]],[top[2],head[3],head[2]],[head[0],head[1],head[3]],[head[1],head[2],head[3]]]:
            m.plane(ps,'petal',0,2,-.064,.094,.50,.37)
        return
    stem=[base]+[circle(3,.012,z,0,(x,y)) for x,y,z in [
        (-.004,.002,.264),(.007,.001,.292),(.013,-.004,.326),(.016,.003,.353)]]
    # A slight nod towards the room, with a small triangular receptacle on the back of the corolla.
    hub=(.02,-.035,.437)
    def bloompt(a,r,y):
        return (hub[0]+r*cos(a),hub[1]+y,hub[2]+r*sin(a))
    end=[bloompt(2*pi*i/3,.012,.011) for i in range(3)]
    stem.append(end)
    branch={(1,0):((.045,.02,.299),(.075,.036,.31),.013),
            (2,1):((-.032,.012,.341),(-.069,.024,.36),.013),
            (3,2):((.048,-.034,.353),(.078,-.063,.36),.012)}
    for level,(a,b) in enumerate(zip(stem,stem[1:])):
        for i in range(3):
            ps=band(a,b,i)
            if (level,i) in branch:
                center,tip,wide=branch[level,i]
                # Extrude the entire leaf from the stem wall. Pair sides to prevent twisting.
                x,y,z=center
                sign=1 if x>0 else -1
                dx,dy=tip[0]-x,tip[1]-y
                ang=math.atan2(dy,dx)
                across=Vector((-sin(ang),cos(ang),0))
                mid=[tuple(Vector(center)+across*(k*.014)+Vector((-sign*l*.009,0,l*wide))) for k,l in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                tip1=tuple(Vector(tip)-across*.01)
                tip2=tuple(Vector(tip)+across*.01)
                for j in range(4):
                    tile='leaf' if j!=2 else 'tear'
                    seq=[ps[j],mid[j],mid[(j+1)%4],ps[(j+1)%4]]
                    m.strip(seq,tile,.28+.17*j,.31,653)
                for j,t in enumerate([tip1,tip2,tip2,tip1]):
                    if j in (0,2):
                        m.f([*rim(mid,j),tip2 if j==0 else tip1, t],'leaf',rect(.12,.2,.31,.74))
                    else:
                        m.f([*rim(mid,j),t],'leaf',[(.38,.18),(.38,.8),(.72,.48)])
            else:m.strip([ps[0],ps[3],ps[2],ps[1]],'leaf',.21*i,.3,538)
    rear=[];front=[]
    for i in range(5):
        for da,r,w in [(-36,.025,0),(-18,.058,.002),(18,.054,.003)]:
            angle=radians(90+i*72+da)
            rear.append(bloompt(angle,r,.011-w))
            front.append(bloompt(angle,r,-.011-w-.006*sin(i*1.9)*int(da!=-36)))
    # Put an extra turn into the four most exposed petal tips.
    tips={i:bloompt(radians(92+i*72),.06304 if i==0 else .063,-.012) for i in [0,1,3,4]}
    for j in range(15):
        if j%3==1 and j//3 in tips:
            v=tips[j//3]
            m.f([front[j],v,front[j+1],rear[j+1],rear[j]],'linen',[(.32,.2),(.41,.11),(.5,.2),(.5,.35),(.32,.35)])
        else:m.strip(band(front,rear,j),'linen',j/16,.18,682)
    for i in range(5):
        idx=[(3*i+j)%15 for j in range(4)]
        for row,t in [(front,'petal'),(rear,'linen')]:
            ps=[row[j] for j in idx]
            uv=rect(.19+i*.087,.087,.504+i*.087,.93)
            if i in tips and row==front:
                ps.insert(2,tips[i])
                uv.insert(2,(.588+i*.087,.486))
            m.f(ps,t,uv)
    middle=front[::3]
    m.plane(middle,'rust',0,2,-.046,.075,.48,.39)
    join(rear[::3][-1:]+rear[::3][:-1],end,'linen',(0,2),(4,8),(.44,-3.0))

