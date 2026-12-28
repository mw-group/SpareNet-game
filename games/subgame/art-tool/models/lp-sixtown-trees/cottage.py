"""The post cottage. All four walls, their reveals, soffits and chimney share edges."""
from forms import *

def timber(x,y,b):
    u=x*27+.059*sin(y*21)+.14*noise(x*33,y*4)
    d=.052*sin(u*13)+.11*noise(u*3,y*14)+.08*noise(u*6,y*18,2)
    return ramp(b+d,[61,27,33],[103,44,29],[155,76,33],[209,128,61],[255,192,94])
def brass(x,y):
    d=sqrt(x*x+y*y)
    return ramp(.49+.21*y-.153*x+.32*spot((x+.31)/.36,(y-.4)/.42)+.3*ga((d-.82)/.092)-.4*smooth(.84,1,d),
          [110,47,21],[195,90,23],[255,179,43],[255,224,115],[255,255,211])
def rivet(c,x,y,r):
    d=np.hypot(x,y)
    c=mix(c,[65,31,21],.87*ga(d/r*.82))
    return mix(c,brass(x/r,y/r),smooth(1.03,.74,d/r))
def house_wall(u,v,side,back,openings):
    half=.274 if side else .304
    x=(u-.5)*half*2;z=.056+v*(.375 if side else .653)
    # Cream lime wash under a deep overhang
    head=(.431 if side else .702-.896*abs(x))-z
    pl=.76-.26*ga(head/.107)-.21*ga((z-.042)/.063)-.086*ga((abs(x)-half+.044)/.03)
    pl+=.038*noise(x*14,z*15)+.033*noise(x*78,z*67)
    c=ramp(pl,[94,53,44],[166,93,53],[221,154,92],[255,222,166],[255,246,209])
    for i in range(4):
        cx=[-.091,.106,-.208,.165][i]
        h=[.19,.087,.388,.544][i]
        c=mix(c,[188,87,55],.26*smooth(1.1,.86,(abs(x-cx)/.022)**5+(abs(z-h)/.01)**5))
    for h,w in [(.07,.013),(.41,.021)]:
        c=mix(c,[120,58,24],.6*ga((z-h+.016)/.024))
        tone=.4+.17*(z-h)/w+.29*ga((z-h-.012)/.0038)-.17*ga((z-h+.015)/.003)
        c=mix(c,timber(z,x,tone),smooth(w+.002,w-.003,abs(z-h)))
    dist=half-abs(x)
    post=timber(x,z,.41+.16*ga((dist-.035)/.013)+.19*ga((dist-.005)/.004)-.28*ga((dist-.044)/.005)-.23*ga(head/.084))
    c=mix(c,post,smooth(.049,.043,dist))
    if not side:
        # Carved braces and gilded winged letter in the gable
        d=(z-.423)-(.21-abs(x))*1.14
        c=mix(c,[101,38,15],.45*ga((d+.016)/.03)*smooth(.411,.437,z))
        c=mix(c,timber(d,x,.36+.2*ga((d+.012)/.006)),smooth(.026,.021,abs(d))*smooth(.424,.433,z))
        c=mix(c,timber(x,z,.38-.17*ga(head/.066)+.21*ga((abs(x)-.017)/.005)),smooth(.027,.022,abs(x))*smooth(.416,.43,z))
        bx=x/.069;by=(z-.51)/.044
        for k in range(3):
            f=abs(bx)-.79
            mask=(f/(1-.13*k))**4+((by-(.26-.33*k)-.48*f*f)/.205)**2
            c=mix(c,[117,56,16],smooth(2.5,1.2,mask))
            c=mix(c,brass(f,by+.2*k),smooth(1,.43,mask))
        edge=np.maximum(abs(bx),abs(by))
        c=mix(c,[114,46,19],.94*smooth(1.25,1,edge))
        gold=brass(bx*.62,by*.86)+C(32*ga((by-.63*abs(bx)+.33)/.11)-80*ga((by-.81*abs(bx)+.53)/.096))
        c=mix(c,gold,smooth(1.05,.95,edge))
    for h in [.102,.372]:
        c=rivet(c,dist-.023,z-h,.0085)
    for cx,w,z0,z1,door in openings:
        # Elliptical head with a rounded jamb; decorative inlay follows the arch
        dx=x-cx
        spring=z1-w*.87
        f=np.sqrt(dx**2+(np.maximum(0,z-spring)/.87)**2)
        sd=np.maximum(f-w,z0-z)
        c=mix(c,[89,34,17],.72*ga((sd-.017)/.023))
        outer=.033 if door else .026
        t=sd/outer
        l=.39+.25*ga((t-.69)/.17)-.18*ga((t-.95)/.069)-.24*ga((t-.098)/.147)+.12*(dx/w)
        arch=timber(f,z,l)
        arch=mix(arch,[255,188,81],.86*ga((t-.41)/.085))
        c=mix(c,arch,smooth(1.06,.97,t))
        if door:
            # Oak planks, dark forged strap hinges, a mail slot and brass knob
            s=(dx/w+1)*2.5
            groove=abs(wrap(s))
            d=.46+.094*cos(np.floor(s)*17)+.21*ga((wrap(s)-.12)/.07)-.34*ga(groove/.063)
            d-=.24*ga(sd/.019)+.13*ga((z-z0)/.024)
            slab=timber(dx,z,d)
            for h in [.124,.244]:
                a=dx+.058;b=z-h
                mask=np.maximum(abs(b)/.011,abs(a)/.034)
                slab=mix(slab,[65,38,38],smooth(1.13,.76,mask))
                slab=rivet(slab,a-.019,b,.005)
            q=dx/.040;h=(z-.271)/.013
            mask=np.maximum(abs(q),abs(h))
            slab=mix(slab,[84,38,17],smooth(1.32,1.06,mask))
            slab=mix(slab,brass(q,h),smooth(1,.71,mask))
            slab=mix(slab,[78,31,20],smooth(.82,.57,np.maximum(abs(q),abs(h)*3)))
            slab=rivet(slab,dx-.044,z-.176,.017)
            c=mix(c,slab,smooth(.002,-.004,sd))
        else:
            edge=abs(dx)/w
            sill=np.maximum((abs(z-z0+.018)/.012),abs(dx)/(w+.036))
            c=mix(c,timber(z,dx,.45+.25*ga((z-z0+.012)/.004)),smooth(1.19,.91,sill))
    # Flowers climbing up from the stone course
    for j in [-1,1]:
        dx=x-(.187 if side else .178)*j
        h=z-.059
        c=mix(c,[74,42,25],.69*spot(dx/.078,h/.058))
        for k in range(7):
            c=leaf(c,dx*295,h*295,.37+.4*k,18+6*sin(2*k+j),5.5,[26,57,36],[27,91,50],[196,210,52])
        for k in range(3 if back else 2):
            c=flowers(c,dx-.036*cos(k*3.8),h-.041-.015*sin(k*2.6+j),.019,1,k)
    return c+C(speck(u,v))
def panes(u,v):
    x=(u-.5)*2;y=v*2-1
    d=np.maximum(abs(x),abs(y))
    c=ramp(.504+.205*y-.18*d+.52*spot(x/1.04,(y-.037)/.87),
            [196,72,22],[248,139,33],[255,190,66],[255,225,128],[255,255,219])
    c+=C(25*ga((x-y+.538)/.126))
    c=mix(c,[255,225,121],.53*ga((abs(x)-.86)/.069))
    cross=np.minimum(abs(x),abs(y-.095))
    c=mix(c,[122,57,26],smooth(.115,.042,cross))
    return c
def tiles(u,v,chim):
    # u runs along the eaves. Five staggered courses of curled shingle ends
    c=ramp(v,[95,24,30],[211,53,36])
    for i in range(5):
        x=u*7+.5*(i%2)+.048*sin(v*9+i)
        s=wrap(x)
        d=v*5.58-.06-i-.22*(2*abs(s))**2.7-.043*sin(np.round(x)*18+i*3)
        base=.59+.067*cos(np.round(x)*1.84+i*3.7)+.063*sin(x*P)
        base-=.217*ga((d-1)/.355)+.24*ga((abs(s)-.5)/.045)+.33*ga(d/.071)
        base+=.15*ga((d-.142)/.067)+.134*ga((s+.409)/.061)+.062*ga((s+.296)/.19)
        base+=.102*noise(x*4,d*5)+.051*noise(x*14,d*9)
        t=ramp(base,[76,19,38],[144,32,39],[198,46,32],[233,73,43],[255,121,69],[255,173,95])
        c=mix(c,[72,21,28],.76*ga((d+.023)/.142))
        c=mix(c,t,smooth(-.022,.03,d))
    # ridge roll
    r=(v-.889)*9
    c=mix(c,[84,19,30],.73*ga((r+.064)/.203))
    g=u*6+.14
    seam=abs(wrap(g))
    top=ramp(.32+.48*r+.165*ga((r-.64)/.156)-.314*ga(seam/.051)+.076*ga((seam-.13)/.074),
             [98,24,34],[164,41,35],[220,56,35],[255,125,58],[255,182,100])
    c=mix(c,top,smooth(-.037,.032,r))
    c+=C(32*ga((abs(u-.5)-.481)/.011)-24*ga((abs(u-.5)-.498)/.009))
    if chim:c=mix(c,[83,21,26],.77*exp(-((u-.281)/.157)**4-((v-.568)/.24)**4))
    return c+C(speck(u,v))
def stone(u,v):
    x=u*29
    t=.525-.27*ga(v/.16)+.26*ga((v-.704)/.09)+.083*cos(np.floor(x)*8.14)
    t-=.29*smooth(.374,.52,abs(wrap(x+.036*sin(6*v)-.5))+.085*(v-.373)**2)
    return ramp(t,[74,41,40],[117,74,66],[171,120,92],[210,165,123],[255,223,172])+C(speck(u,v)*1.85)
def stack(u,v):
    x=u*8+.5*(np.floor(v*4)%2)
    d=np.minimum(abs(wrap(x))*1.12,abs(wrap(v*4)))
    tone=.44+.09*sin(np.round(v*4-.5)*.8+np.floor(x)*3.9)+.18*ga(d/.062)
    tone+=.112*ga((wrap(u*4)-.314)/.31)-.35*ga((v-.72)/.142)-.28*ga(v/.238)
    c=ramp(tone,[73,39,44],[133,76,62],[192,125,92],[239,192,154])
    rim=ramp(sat((v-.73)*5),[87,52,55],[164,91,70],[234,157,103],[255,196,140])
    c=mix(c,rim,smooth(.709,.775,v))
    c=mix(c,[73,37,42],smooth(.93,.98,v))
    return c+C(speck(u,v))
def fascia(u,v):
    t=.274+.115*ga((v-.135)/.12)+.18*ga((v-.425)/.166)-.11*ga((v-.28)/.065)
    c=timber(v*.15,u,t)
    c=mix(c,[255,181,83],.92*ga((v-.301)/.03))
    c=mix(c,ramp((v-.6)*2.5,[77,21,23],[176,39,37],[246,70,38],[255,140,69]),smooth(.58,.66,v))
    return c

def cottage(m):
    # Spatial welding keeps the L-shaped soffits and gable wall boundaries stitched
    cache={}
    def V(p):
        k=tuple(np.round(p,7))
        if k not in cache:cache[k]=m.put(p)
        return cache[k]
    def quad(p,k,uv):m.add([V(t) for t in p],k,uv)
    def strip(a,b,k,ta,tb,U):
        for j in range(len(a)-1):
            quad([a[j],a[j+1],b[j+1],b[j]],k,[(U[j],ta),(U[j+1],ta),(U[j+1],tb),(U[j],tb)])
    xs=A([-.39075,-.37,-.304,-.224,-.102,-.042,0,.042,.102,.224,.304,.37,.39075])
    zs=A([.39,.392,.431,.489,.596,.66,.709,.66,.596,.489,.431,.392,.39])
    ys=A([-.344,-.324,-.274,-.218,-.078,0,.14,.274,.334,.35885])
    L=0
    base=[]
    for k in range(4):
        side=k%2;rev=1 if k<2 else -1
        half=.274 if side else .304
        def wall(x,z,d=0):
            return ((.304+d)*rev,rev*x,z) if side else (rev*x,-(.274+d)*rev,z)
        def chart(x,z):return (.5+x/(2*half),(z-.056)/(.375 if side else .653))
        openings=[(0,.068,.224,.352,False)] if side else [(-.201,.05,.222,.338,False),(0,.06,.102,.323,True),(.201,.05,.222,.338,False)]
        key='wall'+str(k)
        rect=(368+140*(k//2),772,140,132) if side else (184*(k//2),772,184,212)
        paint(key,rect,lambda u,v:house_wall(u,v,side,k>=2,openings))
        grid=[-half,half] if side else [-half,-.107,.107,half]
        for l,(cx,w,z0,z1,door) in enumerate(openings):
            a,b=grid[l:l+2]
            outer=[(a,.056),(b,.056),(b,.431),(a,.431)]
            base.append(wall(a,.056))
            def loop(margin):
                width=w+margin
                spring=z1-w*.87
                angles=np.linspace(0,pi,9)
                return [(cx-width,z0-margin),(cx+width,z0-margin)]+[(cx+width*cos(ang),spring+.87*width*sin(ang)) for ang in angles]
            ids=[0,1,2,2,2,2,2,3,3,3,3]
            prev=[outer[id] for id in ids]
            d=0
            ext=.033 if door else .026
            for j,(f,depth) in enumerate([(1,0),(.79,.021),(.35,.032),(0,.292*1.017-.274 if not side else .318*.39075*1.017/.3907497823238373-.304)]):
                nxt=loop(f*ext)
                for h in range(11):
                    i=(h+1)%11
                    verts=[(*prev[h],d),(*prev[i],d),(*nxt[i],depth),(*nxt[h],depth)]
                    if prev[i]==prev[h]:verts.pop(1)
                    quad([wall(*p) for p in verts],key,[chart(x,z) for x,z,_ in verts])
                prev=nxt;d=depth
            points=[V(wall(x,z,d)) for x,z in prev]
            if door:
                panelkey=key
                coords=[chart(x,z) for x,z in prev]
                ctr=chart(cx,(z0+z1)/2)
            else:
                panelkey='light'+str(L)
                paint(panelkey,(368+46*L,904,46,51),panes)
                coords=[(.5+(x-cx)/(2*w),(z-z0)/(z1-z0)) for x,z in prev]
                ctr=(.5,.5)
                L+=1
            hub=V(wall(cx,(z0+z1)/2,d))
            for j,pt in enumerate(points):
                m.add([hub,points[j-1],pt],panelkey,[ctr,coords[j-1],coords[j]],int(not door))
        if not side:
            # Shell between the wall head and curved bargeboards
            top=[(x,.431) for x in grid]+list(zip(xs[3:-3][::-1],zs[3:-3][::-1]))
            center=(0,.527)
            for t,f in enumerate(top):
                tri=[center,top[t-1],f]
                quad([wall(*p) for p in tri],key,[chart(*p) for p in tri])
    paint('under',(368,955,64,69),lambda u,v:timber(u,v,.27))
    paint('footing',(0,984,368,40),stone)
    base=A(base+[base[0]])
    run=np.r_[0,np.cumsum(np.linalg.norm(np.diff(base,axis=0),axis=1))]
    for j,(f,z,t) in enumerate([(1.075,0,0),(1.11,.014,.22),(1.11,.044,.56),(1.074,.059,.74),(1,.056,1)]):
        row=base*[f,f,0]+[0,0,z]
        if j:strip(prev,row,'footing',h,t,run/run[-1])
        else:
            for l in range(len(row)-1):
                quad([row[l],row[l+1],(0,0,0)],'under',[(.5+p[0],.5+p[1]) for p in (row[l],row[l+1],(0,0,0))])
        prev=row;h=t
    # Roof deck. Leave a true opening where the brick flue begins.
    roof=A([.44,.456,.501,.555,.663,.742,.796,.742,.663,.555,.501,.456,.44])
    ry=(ys-ys[0])/(ys[-1]-ys[0])
    deck=A([[(x,y,h+.014*(abs(t-.5)*2)**2-.009*sin(pi*t)+.003*cos(9*t+4*x)) for y,t in zip(ys,ry)] for x,h in zip(xs,roof)])
    for k in range(2):
        key='shingles'+str(k)
        paint(key,(648+188*k,772,188,166),lambda u,v:tiles(u,v,k))
        for i in range(k*6,(k+1)*6):
            for j in range(len(ys)-1):
                if i==8 and j==3:continue
                ids=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                quad([deck[r,t] for r,t in ids],key,[(ry[t],1-abs(xs[r])/.39075) for r,t in ids])
    # Front and back verge. Join the shorter inner ring to the longer one.
    for k in range(4):
        key='barge'+str(k)
        side=k%2;sgn=1 if k<2 else -1
        if side:
            low=[(.39075*sgn,y,.39) for y in ys]
            high=deck[-1 if k==1 else 0]
            start=[(.304*sgn,y,.431) for y in [-.274,.274]]
            ids=[0]*5+[1]*5
            tex=ry
            rect=(432,955+34*(k//2),216,34)
        else:
            end=0 if k==0 else -1
            low=[(x,ys[end],z) for x,z in zip(xs,zs)]
            high=deck[:,end]
            start=[(x,-.274*sgn,z) for x,z in zip(xs[2:-2],zs[2:-2])]
            ids=[0,0,0,1,2,3,4,5,6,7,8,8,8]
            tex=.5+xs/.7815
            rect=(648,938+43*(k//2),188,43)
        paint(key,rect,fascia)
        for j in range(len(ids)-1):
            a,b=ids[j:j+2]
            q=[low[j],low[j+1],start[b],start[a]]
            coords=[(tex[j],.255),(tex[j+1],.255),((b+.2)/(len(start)-.6),0),((a+.2)/(len(start)-.6),0)]
            if a==b:q.pop();coords.pop()
            quad(q,key,coords)
        middle=A(low)*.34+.66*high
        middle[:,:2]*=1.017
        strip(low,middle,key,.255,.645,tex)
        strip(middle,high,key,.645,1,tex)
    # Hollow chimney grows out of the roof opening
    key='flue'
    paint(key,(836,938,158,86),stack)
    corners=A([deck[i,j] for i,j in [(8,3),(9,3),(9,4),(8,4),(8,3)]])
    h=0
    for j,(r,z,t) in enumerate([(.057,.703,.368),(.054,.813,.728),(.071,.823,.77),(.074,.865,.847),(.064,.884,.893),(.038,.884,.952),(.036,.845,1)]):
        shift=.015*sin(j*.4)
        ring=A([(.163+shift+x*r,-.148+y*r,z) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]])
        strip(corners,ring,key,h,t,np.linspace(0,1,5))
        corners=ring;h=t
    # Inset soot
    paint('soot',(994,938,30,86),lambda u,v:A([38,24,26]))
    quad(ring[:-1],'soot',[(0,0),(1,0),(1,1),(0,1)])
