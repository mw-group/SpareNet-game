"""Bake the cut patterns to colour in chart space. UV origin is the image top left."""
import io
from atlas import *
from PIL import Image
orig=np.asarray(Image.open(io.BytesIO(hero.block(hero.g['images'][0]['bufferView']))).convert('RGB')).astype(float)
concept=np.asarray(Image.open('turnaround.png').convert('L')).astype(float)
def sat(z):return np.clip(z,0,1)
def sample(tex,x,y):
    x=np.clip(x-.5,0,tex.shape[1]-1.001);y=np.clip(y-.5,0,tex.shape[0]-1.001)
    a=x.astype(int);b=y.astype(int);f=x-a;g=y-b
    if tex.ndim==3:f=f[...,None];g=g[...,None]
    return mix(mix(tex[b,a],tex[b,a+1],f),mix(tex[b+1,a],tex[b+1,a+1],f),g)
def bell(x):return np.exp(-x*x)
def ink(n,w,h,k,copies):
    rng=np.random.default_rng(sum((i+1)*ord(z)for i,z in enumerate(n))*19+87)
    y,x=np.mgrid[0:h*3,0:w*3]/3+1/6
    u=x/w;v=y/h
    if n in copies:
        (a,b),(c,d)=copies[n]
        col=sample(orig,a+c*u,b+d*v)
        if n=='fringe':
            col+=np.maximum(0,sample(concept,283+50*u,65+23*v)-49)[...,None]*.28
        return col
    def field(x,y):
        table=rng.standard_normal((205,203))
        return sample(table,x%201+.5,y%202+.5)
    def layer(q,a):
        return field(x/q,y/a)
    I=layer(1,1);small=layer(2,3);med=layer(5,7);wide=layer(12,18)
    cut=field((x+.14*y+.6*med)/3,y/14)
    stroke=field(x*.8+y*.086,y*.16)
    brush=(3.4*I+3*small+6*med+5*wide+5*cut+4*stroke)
    wear=sat(.65+.46*field(.34*x,.11*y)+.36*I+.35*stroke+.32*wide)
    # overlapping directional brush marks, torn edges and corner skips
    def marks(amp,dx,dy,strokes):
        accum=x*0
        for j in range(strokes):
            x0,y0=rng.uniform(0,w),rng.uniform(0,h)
            r=rng.uniform(-.64,.64)
            X=(x-x0+r*(y-y0)+.33*small+.1*I)/dx
            Y=(y-y0-r*(x-x0)*.5+.56*med)/dy
            blot=sat((1-np.maximum(abs(X)+.26*abs(Y),abs(Y)+.15*abs(X)))*3)
            accum+=np.clip(rng.standard_normal(),-1.8,1.8)*amp*blot*(.76+.19*stroke+.12*I)
        return accum
    s=1 if n.endswith('L') else -1
    def rim(col,d,strength=1):
        r=d+1.38*med+.48*stroke+.36*I
        amount=(sat(2.6-r)*(.6+.43*wear)+sat(7-r)*.69*wear+sat(11-r)*.2*wear)*strength
        return mix(col,248+brush*.4,sat(amount))
    def line(x,hw=1):return sat(hw+.53-abs(x))
    def tape(col,d):
        r=d+.38*small+.18*I
        out=mix(col*.45,8,sat(2-r)*.64)
        c=mix(col,out,sat(6-r))
        c=mix(c,61+1.0*brush+9*med+6*cut,sat(.45-r))
        c=mix(c,150+brush+50*wear,line(r+1,.65)*(.24+.59*wear))
        return c+line(r+3,.6)*25
    def dry(c,d,strength=1):
        # Bristles leave big skips as well as fine chips. Keep most of the
        # light drag within two texels; a few dry flecks can travel further.
        a=d+.48*small+.28*stroke+.29*I+.23*med
        bristle=sat(.39+.65*med+.44*wide+.43*stroke+.34*I)
        q=(sat(1.88-a)*(.086+.96*bristle)+sat(4-a)*.30*bristle*wear+sat(6-a)*.22*bristle*sat(1.2*cut-.4))
        return mix(c,242+3*I,sat(q*strength))
    def slash(ax,ay,bx,by,width,dx=0):
        A=(u-ax)*w;B=(v-ay)*h;C=(bx-ax)*w;D=(by-ay)*h
        t=(A*C+B*D)/(C*C+D*D)
        r=(B*C-A*D)/np.hypot(C,D)+med*.6+small*.36+I*.22
        rad=width*sat(1-abs(t-.38)*1.62)
        return sat(rad+.65-abs(r-dx))*sat(12*t)*sat(14*(1-t))
    if n in ('front','back') or n.startswith('lap'):
        lower=n.startswith('lap')
        front='front' in n
        z=(370+612*v) if lower else v*370
        X=s*(205*u-30) if lower else (u-.5)*2*(151+16*v)
        q=X/168
        a=z/977
        d=(w-x if lower else np.minimum(x,w-x))
        # Sample the uninterrupted leather and lay in long rubbed areas,
        # then return with a nearly dry brush to pick out a few chips.
        raw=sample(concept,(308 if front else 1228)+q*(64+11*a),
                   (344+439*a) if front else (268+515*a))
        c=32+(raw-41)*.81+brush*.45+4*field(x*.045+y*.003,y*.013)
        c+=4*q*q+9*sat(a-.55)-6*bell((a-.29)*6)
        for i in range(12 if lower else 9):
            x0=rng.uniform(.02,.98)*w;y0=rng.uniform(0,1)*h
            dx=x-x0+(y-y0)*rng.uniform(.015,.22)
            c+=rng.uniform(14,49)*sat(.76+stroke+I*.6+med*.58)*bell(dx/rng.uniform(.5,3.7))*bell((y-y0)/rng.uniform(10,57))
        if lower:
            # Chamfered hem and darkening of the turn-in
            edge=np.minimum(d-.8,((175-abs(X))-.21*sat((z-899)/73)*8)*w/205)
            edge=np.minimum(edge, (.73*(174-s*X+975-z)-11)*w/205)
            r=np.minimum(edge,h-y-1.0)
            c+=19*bell((h-y)/32)*wear
            if s<0:
                c+=line(x-1.2+.38*small,.63)*(35+95*wear)*(.32+.61*wear)
                c-=line(x-3.35+.5*small,.55)*18
                c+=38*bell((x-4.5)/5)*wear**2
            else:
                c=mix(c,17+brush*.24,.46*sat((42-X)/29))
                c+=line(x-.8)*wear*39
        else:
            r=np.minimum(d,y-1)
        # Abraded mostly at corners where hands lift the leather. Keep the
        # leather in the middle quiet, with a few stray cuts catching light.
        if lower:
            if s>0:
                c+=slash(.25,.53,.80,.48,1.05)*wear*61
                c-=slash(.25,.53,.80,.48,.85,1.4)*18
                c+=slash(.9,.66,.54,.84,2.9)*wear*34
            else:
                c+=slash(.45,.31,.91,.19,.8)*wear*54
                c+=slash(.55,.84,.77,.84,1.1)*wear*40
                c+=slash(.68,.905,.83,.88,.7)*wear*56
            c+=17*sat(1.2-r/17)*sat(1.14-(h-y)/34)
        c+=18*bell((r-4)/5)*wear
        c=dry(c,r,.98)
        c-=line(r-5+.48*small,.74)*18
        c+=line(r-6.4+.38*small,.61)*wear*34
        if not lower:
            if False:
                for i in range(7):
                    dd=z-76-i*8;V=(X*.948-40*i+120)/10
                    shadow=sat(1.45-abs(V-.42)*.8)*sat((dd+1)/10)*sat((129-70*i/6-dd)/14)
                    c=mix(c,6,sat(shadow*1.43))
            a=abs(X)-98-.026*z
            D=np.maximum(abs(a)-15,z-53+np.sign(X)*a*.065)*.46
            c=tape(c,D)
            # Tied on, no iron: a thong through two holes, knotted, both ends hanging.
            def thong(c,ax,az,bx,bz,r):
                t=np.clip(((a-ax)*(bx-ax)+(z-az)*(bz-az))/((bx-ax)**2+(bz-az)**2),0,1);q=np.hypot(a-ax-t*(bx-ax),z-az-t*(bz-az))+.5*small
                c=mix(c,10,sat((r+3.4-q)/2.2));return mix(c,128+brush*1.3+small*9-9*(q-r*.4),sat((r-q)/1.6+.5))
            c=thong(c,-5,30,-13,60,3);c=thong(c,4,31,9,54,3)
            c=thong(c,-13,12,12,33,3.6);c=thong(c,13,12,-12,33,3.6);c=thong(c,-4,23,4,24,6.5)
            for pos in [295,366]:
                b=(d-6)**2+((z-pos)*.45)**2
                c=mix(c,12+brush*.25,sat(6-np.sqrt(b)))
                c+=line(np.sqrt(b)-6,.8)*104*wear
                C=(z-pos)*.46-.3*(d-5)
                c=mix(c,13,sat(6-abs(C))*sat(12-d))
                c=mix(c,159+brush*1.5-22*C,sat(3.5-abs(C))*sat(9-d))
    elif n.startswith('loop'):
        # The cord, and the iron weight worn bright at its edges.
        if n=='loopcord':
            c=118+brush+34*np.sin((y+x*.8)*1.5)
            c=np.clip(c,7,251);return np.stack([c+3,c,c-3],-1)
        if n!='loopweight':
            c=(74 if n=='loopfoot' else 150)+brush
            c=np.clip(c,7,251);return np.stack([c+3,c,c-3],-1)
        l=np.cos((u-.0)*2*pi+pi/8)
        c=84+brush*.9+38*l+marks(12,5,7,16)
        c-=52*bell((v-.24)*13);c+=95*line(y-h*.43+.4*small,.9)*wear+80*line(y-h*.93+.4*small,.8)*wear
        c-=62*line(abs(y-h*.66)-5+.2*small,.8)*sat(l*3)
        c=np.clip(c,7,251);return np.stack([c+3,c,c-3],-1)
        d=np.minimum(y,h-y)
        c=101+brush*.87+10*cut+marks(12,4,7,10)
        c-=28*sat(1.5-d/6)+18*sat(1.95-(w-x))
        c+=line(x-1.1,.65)*(25+65*wear)
        c+=line(w-x-1.8,.54)*45*wear
        f=abs((u+.015*np.sin(y))% .5 - .25)*w
        c=mix(c,17+5*I,sat(2.7-abs(d-3.3)))
        c=mix(c,207+brush,sat(1.38-abs(d-3+.13*small))*sat(2.55-f))
        c+=33*line(d-5.6,.7)*wear
        if n=='loop6':c=dry(c,abs(y-h*.5),.81)+9*wear
    elif n.startswith('edge'):
        c=31+brush+34*line(y-2)*wear+11*(v<.6)
    elif n.startswith('yoke'):
        X=(u-.5)*2
        c=106+brush*.57+6*cut+marks(9,7,9,38)
        c-=41*sat((abs(X)-.24)*6)*sat((.59-abs(X))*9)
        c-=22*slash(.32,.84,.48,.05,5)+16*slash(.68,.74,.56,.1,5)
        c+=13*slash(.34,.82,.49,.02,4,5)
        c-=36*sat((v-.57)*4)*sat(6*(.58-abs(X)))
        r=(1-v)*h+.28*small
        c=mix(c,76+brush*.63,sat(10-r)*sat((.56-abs(X))*32))
        c-=line(r-10.4,.91)*sat((.57-abs(X))*40)*50
        c+=line(r-8.6,.9)*sat((.57-abs(X))*40)*(20+35*wear)
        c+=line(r-1.7)*sat((.56-abs(X))*40)*18
        d=(abs(abs(X)-(.65-v*.034))-.104)*w*.5
        c=tape(c,d)
        c+=v*23*sat(-d)+marks(8,5,7,38)
        c-=line(r-1.9)*sat((abs(X)-.54)*20)*23
        c=dry(c,(1-v)*h+4*sat((.66-abs(X))*10),sat((abs(X)-.44)*7)*.7)
    elif n.startswith('sleeve'):
        # The raglan sits in the shoulder seam. Use angular planes, creases
        # that fan from inside the armpit, and a bound top seam.
        X=np.minimum(u,1-u)
        c=87+brush*.62+5*cut+marks(10,6,9,58)
        c+=25*sat((X-.19)*10+.13*wide)-38*sat((.26-X)*9)
        c-=31*sat((v-.43)*5)+13*sat((.21-v)*5)
        for a,b,A,B,W in [(.06,.08,.36,.57,5),(.18,.04,.30,.4,2.5),
                            (.97,.14,.67,.52,6),(.95,.18,.74,.62,4),(.44,.13,.37,.66,3),(.57,.21,.62,.65,3)]:
            c-=29*slash(a,b,A,B,W)
            c+=17*slash(a,b,A,B,W*.75,W*1.24)
        seam=(u-.5+.022*np.sin(v*5))*w+.3*small
        c-=line(seam,1.15)*41+line(seam-3,.55)*20
        c+=line(seam+1.8,.67)*(19+53*wear)
        c+=line(seam-3.2,.49)*wear*28*sat(2-abs((y%5)-2.5))
        c-=line(y-1.2+.17*I)*27
        c+=line(y-3.1+.32*I)*20*wear
        c+=56*sat((.118-v)*21)*sat(1.2-abs(X-.5)*6)*wear
        r=(v-.653)*h+.85*med+.45*small
        blk=33+brush*.68+6*med+11*np.cos(2*pi*(u-.5))+marks(9,4,6,44)
        c=mix(c,blk,sat(.65*r+1.4))
        c+=line(r-1,.86)*(41+89*wear)
        c+=line(r-4,.84)*31*wear
        c-=bell((r+3)*.27)*29
        c=dry(c,abs(x-w*.48+med),sat((v-.72)*7)*.6)
    elif n.startswith('side'):
        c=49+brush+13*cut+wide*17
        c-=25*bell((u-.5)*4)*bell(v*3)
        for pos in (206,275):
            a=(v*280-pos-14*np.sin(u*pi))*.39
            c=mix(c,13,sat(7-abs(a)))
            c=mix(c,143-16*a+brush,sat(3.7-abs(a)))
    elif n.startswith('cuff'):
        # scalloped scarf seams and individually slanted, waxed thread
        U=(u-.5)*2*pi
        vv=y+.8*med+.3*small+.6*wide
        c=np.choose((vv>.314*h).astype(int)+(vv>.543*h)+(vv>.771*h),[39.,174.,100.,213.])
        c+=brush*1.05+10*cut+5*wide+marks(17,5,8,170)
        c+=np.cos(U+.22)*24-19*sat((-np.cos(U)-.5)*2)
        c-=9*bell(v*5)
        c=dry(c,abs((u-.5)*w+5*np.sin(v*7)+2*med)-1,.34+.51*sat((v-.19)*7))
        for i,val in enumerate([.314,.543,.771,.99]):
            r=vv-h*val
            c-=bell((r-3.5)/4)*47+bell((r+1)/4)*29
            c+=line(r+3.2,.9)*42
            c=mix(c,22+brush,sat(2.2-abs(r))*.98)
            if i==3:continue
            q=16-i
            f=u*q+i*.32+s*.07+wide*.06
            dx=(f-np.round(f))*w/q+.24*r
            d=np.hypot(dx,np.maximum(0,abs(r)-3))
            c=mix(c,14+I*9,sat(3.35-d)*.93)
            c=mix(c,188-27*dx-7*r+brush,sat(1.95-d))
    elif n.startswith('lining') or n.startswith('gusset'):
        c=24+brush*.42+5*cut+12*bell((v-.5)*5)
    elif n.startswith('lip'):c=27+brush+33*bell(y/2.5)
    elif n=='hat':
        c=41+brush*.57+4*wide+14*v+marks(10,8,3,115)+9*field(x/9,y/3+x/10)
        c-=22*bell((v-.28)*8)
        c+=44*line(y-h*.34)*wear
        c=dry(c,(1-v)*h,.85)
        c+=19*line(y-h*.71,.65)*wear
        for a in [.1,.24,.37,.72,.9]:
            c+=45*slash(a,.38,a+.062,.45,.8)*wear
    elif n=='crown':
        r=np.hypot((u-.5)*2,(v-.5)*2)
        c=72+brush*.69+13*field(2*u,15*v+3*u)+8*wide+41*u+marks(17,9,4,54)
        c=dry(c,(1-r)*w/2,.86)
    elif n.startswith('flap'):
        c=54+brush*.67+3*cut+2*wide+marks(12,5,6,43)
        c+=12*sat((x-y*.23-32)/5)+26*wear*bell((x+.85*y-w)/2)
        c-=39*bell(y/17)
        c+=36*slash(.13,.71,.64,.36,.85)*wear+22*slash(.19,.7,.3,.46,.6)*wear
        c+=41*slash(.67,.76,.95,.65,1.3)*wear
        d=np.minimum.reduce([x,w-x,h-y])
        c=dry(c,d,.84)
        c-=line(d-6)*19
        c+=line(d-7.5)*38*wear
    elif n.startswith('chin')or n.startswith('tail'):
        c=29+brush+63*line(x-2)*wear
        c+=60*line((v-.5)*h+.15*small,1.2)*sat(4-abs(x-w/2))
    elif n.startswith('trews') or n=='seat':
        l=(u-.33)*2*pi
        c=81+brush*.59+7*cut+marks(10,7,10,70)
        c+=14*sat((np.cos(l)+.2)*1.7)-23*sat((-np.cos(l)+.21)*3)
        c-=24*sat((.38-v)*5)
        c-=30*sat((.54-v)*6)*sat((.7-np.cos(l))*2)
        for a,b,A,B,W in [(.08,.46,.46,.72,6),(.61,.38,.36,.65,7),(.57,.64,.28,.79,6),(.09,.68,.43,.88,4),(.15,.87,.62,.95,5),(.95,.59,.71,.83,5),(.83,.87,.41,.995,6)]:
            c-=37*slash(a,b,A,B,W)
            c+=21*slash(a,b,A,B,W*.75,W)
        c-=line(x-w*.33-1+med*.44,.93)*21
        c+=line(x-w*.33+.48+med*.33,.75)*21*wear
        c-=32*sat((v-.95)*20)
    elif n.startswith('puttee'):
        l=(u-.33)*2*pi
        c=90+brush*.73+15*np.cos(l)+marks(11,8,4,42)
        f=v*4.98+.34*np.sin(l+.85*np.floor(v*5))+.025*med
        r=f%1
        c+=28*r-56*bell(r*7)+38*line(r*16-14,.8)
        c=dry(c,abs((u-.33)*w+2*wide),.64)
    elif n.startswith('clog'):
        a=y-.69*h
        c=41+brush+6*cut+marks(14,6,5,64)
        c+=35*bell((v-.44)/.21)*bell((np.minimum(u,1-u))/.09)
        c-=21*bell((v-.22+np.cos(u*19)*.025)/.035)
        c+=15*bell((v-.26+np.cos(u*19)*.025)/.025)
        c=rim(c,abs(v-.493)*h,.48*sat(1.3-5*np.minimum(u,1-u)))
        c=mix(c,145+brush*.8+18*field(x/16,y*.92+np.sin(x/13)*.4),sat(a))
        c-=line(a+1,1.2)*48
        c+=line(a-2)*wear*91
        c-=39*sat(y-h+3)
        # three short burnt strokes on the outside of the wood
        for j in range(3):
            c=mix(c,19,sat(1.78-abs(x-22-j*4+(a-8)*.45))*sat(5-abs(a-9+j*1.55)))
    elif n.startswith('knot'):
        c=116+brush-29*np.sin(u*5)-81*bell((v-.31)*15)-71*bell((v-.67)*18)+30*bell((v-.16)*16)
        c=dry(c,w-x,.56)
    else:c=23+brush*.65
    c=np.clip(c,7,251)
    warmth=np.sin(c/255*pi)
    return np.stack([c+4*warmth,c+warmth,c-4*warmth],-1)
def bake():
    M=build();rects=pack(M)
    base=np.full((768,768,3),30,dtype='uint8')
    for k,(n,(x,y,w,h,r)) in enumerate(rects.items()):
        a=ink(n,h if r else w,w if r else h,k,copies)
        if r:a=np.rot90(a,-1)
        a=a.reshape(h,3,w,3,3).mean((1,3))
        base[y-4:y+h+4,x-4:x+w+4]=np.pad(a,((4,4),(4,4),(0,0)),mode='edge').clip(0,255).astype('u1')
    Image.fromarray(base).save('tmp/ink.jpg',quality=94,subsampling=0,optimize=True)
if __name__=='__main__':bake()
