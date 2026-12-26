"""Texture loom. Warp strips of the painted turnaround into the garment's
pattern pieces. Reinforce the lighting and the bits of ink lost at mip 2."""
import numpy as np
from finish import portrait,top,inkline,boots
from numpy import sin,cos,pi,abs,where,maximum as mx,minimum as mn,interp
def cut(t):return np.clip(t,0.,1.)
def soft(t):
    t=cut(t);return t*t*(3-2*t)
def mix(a,b,f):return a+(b-a)*cut(f)
def line(z,width,aa=1.5):
    return cut(.5+(width-abs(z))/aa)
def brush(t):return np.sign(t)*abs(t)**.83
def pick(art,x,y):
    i=x.astype(int);j=y.astype(int)
    return mix(mix(art[j,i],art[j,i+1],x-i),mix(art[j+1,i],art[j+1,i+1],x-i),y-j)
def sample(x,y):return pick(art,x,y)
def study(x,y):return pick(hood,x,y)
def paint(name,u,v,w,h):
    x=u*w;y=v*h
    # coarse broken bristles and pools
    def field(s,t):
        i=np.floor(s).astype(int);j=np.floor(t).astype(int)
        return mix(mix(noise[i%128,j%128],noise[(i+1)%128,j%128],s-i),
                   mix(noise[i%128,(j+1)%128],noise[(i+1)%128,(j+1)%128],s-i),t-j)
    g=field(x/2.1,y/6)+.52*field(x/.88,y/2)+.24*field(x,y)
    dry=field(x/5,y/16)+g*.49
    chalk=245+9*g
    def light(c,t,strength=1):
        return mix(c,mx(c,chalk),cut(t+g*.23)*cut(.84+dry*.66)*strength*cut(t*2.5))
    def streak(d,phase,span,power=1):
        bias=.19*sin(phase*.068)+.09*cos(phase*.191)+.16*dry
        k=d/span+bias
        hair=.69*line(k-1.19,.06,.23)+.53*line(k-1.46,.05,.28)
        wet=cut(.5+.44*sin(phase*.094)+.49*cos(phase*.037)+.38*dry)
        return (cut(2.7-2.45*k)+hair)*wet*power
    t=u*2*pi
    out=-cos(t);front=sin(t)
    rim=0
    if name=='coat':
        d=cos((u-.25)*pi*2)
        q=sin((u-.25)*pi*2)
        b=v*942
        ay=interp(b,[0,65,130,200,275,398,520,595,655,715,785,826,882,899,942],[532,478,411,363,333,282,255,222,197,169,148,139,127,127,104])
        half=interp(b,[0,65,130,200,275,398,520,595,655,715,785,826,882,899,942],[85,81,77,77,74,75,74,72,81,87,35,28,26,23,20])
        ax=brush(q)*half
        # Replace the painted weights with cast shadows under real hanging bells.
        apron=sample(327+ax,ay)
        clean=sample(327+ax*.9,343+(312-ay)*.14+4*dry)
        apron=mix(apron,clean,cut((ay-222)*.45)*cut((350-ay)*.16))
        apron=mix(apron,sample(327+ax*.7,365+(ay-355)*.61)*.47,cut((ay-354)/10))
        # strap shadows on the bib
        px=brush(q)*interp(b,[0,398,520,595,655,715,785,826,942],[160,175,179,183,183,182,93,64,48])
        pz=interp(b,[0,65,130,200,275,398,520,595,655,715,785,826,942],[965,1050,1126,1190,1270,1410,1500,1570,1628,1666,1692,1708,1804])
        t1=pz-(1558-.19*px)
        strap=cut((139-abs(px))/3)*cut((pz-1450)/12)
        apron=mix(apron,11,line(t1+7,22,5)*strap)
        apron=mix(apron,62+g*11,line(t1,16)*strap)
        apron=mix(apron,175+g*28,line(t1-14,2.2,4)*strap)
        for a,z,r in [(-109,1540,44),(-18,1521,34),(55,1511,26),(107,1503,18),(142,1494,0)]:
            dx=px-a;dz=pz-z
            apron*=1-.68*soft((r+17-abs(dx-9))/19)*cut((dz+r*3.6)/32)*cut(-dz/22)
            l=12+r*.21
            apron=mix(apron,17,line(dx,l+5)*line(dz-16,32))
            apron=mix(apron,81+g*12,line(dx,l)*line(dz-16,29))
            apron=mix(apron,185+g*28,line(dx+l-1,2.3,4)*line(dz-19,27))
            apron=mix(apron,201+g*22,line(np.hypot(dx,dz-29),5.7,3))
            hoop=np.hypot(dx*.8,dz+13)
            apron=mix(apron,18,line(hoop,14)*cut((8-dz)/4))
            apron=mix(apron,163-dx*3+g*17,line(hoop-12,3.4,4)*cut((3-dz)/3))
        back=sample(1212+ax,ay-3)
        bottom=sample(1211+ax*.96,618-b*.68-52*line(ax,26,6))
        back=mix(back,bottom,cut((87-b)/67))
        back=mix(back,26+g*6,cut((76-b)/69)*.67)
        c=mix(back,apron,soft(.5+2.25*d))
        c=mix(c,31+g*6,line(b-888,8)*.66)
        c=mix(c,23+dry*9,line(b-200,13,7)*cut(4*d))
        side=mn(mn(x,w-x),abs(x-w/2))
        c=inkline(c,side,y,19,3.38,.87*cut((b-122)/40)*cut((538-b)/24),g)
        rim=mx(line(b-741,26,19)*.95,line(b-877,7,7)*.82)
        # Coif tucked into the open top of the shirt collar.
        mask=cut((b-894)/9)
        rear=abs(u-.75)
        neck=study(1295+np.sign(.75-u)*mn(123,rear*835),744-.99*mx(0,b-893))
        neck=mix(neck,study(677+104*d,730-.98*mx(0,b-893)),cut((rear-.129)*10))
        neck=mix(neck,study(260+91*q,781-.98*mx(0,b-893)),cut((d-.47)*4))
        # The lower edge is in the collar shadow.
        c=mix(c,neck*(.73+.26*cut((b-896)/43)),mask)
    elif name=='apron':
        a=(u-.5)*pi
        q=sin(a)
        ay=interp(v,[0,.076,.19,.352,.5,.679,.832,.93,1],[360,390,436,507,570,647,708,739,777])
        half=interp(ay,[360,400,470,523,625,694,778],[72,77,90,96,105,113,123])
        ax=327+q*half+4*sin(v*12)*cos(a)
        ay+=9*sin(a*4+v*9)
        # arcs cut across the grain of the hanging leather
        c=sample(ax,ay)
        c=mn(c,97+14*dry)
        c*=.77+.18*cos(a*3+v*5)+.07*sin(27*a+v*4)
        c+=g*6+dry*6
        side=mn(x,w-x)
        c=mix(c,16+g*6,line(side-10,2,3)*.66)
        c=inkline(c,side-5.2,y,where(u<.5,1,42),3.12,.89,g)
        rim=cut((y-h+4+3*dry)/4)*.48
    elif name=='head':
        c=portrait(u,v,study,lambda x,y:pick(flaps,x,y),g,dry)
    elif name=='sleeveR':
        # Match both halves of each numbered extension.
        H=v*1707-98
        b=interp(H,[-98,0,100,243,358,465,532,750,965,1050,1230,1466,1531,1587,1609],[177,201,234,273,309,335,369,428,489,510,571,652,684,702,711])
        p=interp(b,[177,201,234,273,309,335,369,428,489,510,571,652,684,702,711],[231,222,205,181,166,160,154,142,127,124,116,106,106,106,106])
        width=interp(b,[177,201,234,273,309,335,369,428,489,510,571,652,684,702,711],[7,15,25,34,35,35,33,32,33,32,28,27,24,19,10])
        q=brush(out)
        ax=p-q*width
        bp=b-q*interp(b,[177,306,370,446,510,563,702],[0,4,21,0,-17,1,0])
        c=sample(ax,bp)
        rear=sample(1428-(p-106)*.94+q*width*.91,bp-1)
        c=mix(rear,c,soft(.5+front*2))
        c=where(H<519,mn(c,99+12*dry),where(H<1055,mx(c,130+11*dry),mn(c,134+g*16)))
        c+=dry*6+g*4
        c+=out*10+front*7-14*cut((530-H)/16)
        for i,z in enumerate([519,1055]):
            dd=H-z+dry*2
            st=(u*17-.5+.0045*dd+i*.31+.052*sin(7*t)+.022*g)%1-.5
            c=mix(c,22+g*5,line(dd,15,8))
            c=mix(c,7,line(dd,6,4))
            c=mix(c,172+g*17,line(dd-10,2,4)*.8)
            c=mix(c,9+g*6,line(st,.235,.06)*line(dd,31,7))
            c=mix(c,194+g*24,line(st,.13,.072)*line(dd,26,5))
            c=mix(c,233,line(st+.079,.036,.06)*line(dd+4,19,5))
        c=where(H>1544,35+dry*10+g*9+front*18+line(H-1552,3,4)*103+line(H-1581,3,6)*130,c)
        c=where(H>1588,14+g*6,c)
        c*=1-.31*cut((out-.74)*3)*line(H-750,89,97)
        c*=1-.29*cut((.05-front)*3)*line(H-740,168,93)
        # Lift at the seams and elbow bend. More pigment on the shoulder.
        load=cut((abs(H-519)-23)/43)
        load*=1-.46*line(H-750,96,76)
        axis=(u-.46)*w+2.16*cos(H*.016)
        # Keep the original lower sleeve and iron cuff below the elbow.
        fore=soft((H-743)/78)
        c=inkline(c,axis,y,27,3.43,load*(1-fore),g)
        rim=mx(soft((out-.972+g*.014)*29),soft((-out-.985)*59)*.37)
        rim*=.77+.21*sin(v*47)+.15*sin(v*85)+.15*dry
        rim=mx(rim,streak((1-out)*74,y*1.38,10+6*front,.74)*cut((1550-H)/50))
        rim=mx(rim,streak((out+1)*73,y*1.26+7,8,.68))*fore
    elif name=='sleeveL':
        H=v*744-98
        yy=interp(H,[-98,0,61,121,224,279,316,352,384,398,456,467,534,604,646],[181,203,231,255,293,312,329,339,347,352,377,386,421,464,493])
        cx=interp(yy,[181,210,258,302,335,366,383,434,493],[410,418,422,430,434,436,441,453,465])
        r=interp(yy,[181,210,258,302,335,366,383,434,493],[6,14,17,24,24,28,19,14,11])
        py=yy-8*out
        c=sample(cx+out*r,py)
        c=mix(c,sample(1074+(465-cx)*.77-out*r*.85,yy-7-7*out),cut(.5-front*2))
        c+=front*10+out*14+dry*4
        c=mix(c,55+g*8,line(H-469,6,6)*.82)
        # Keep the rounded shoulder inside the painted shirt silhouette.
        cloth=sample(422+out*9,221+mx(H,-30)*.31-7*out)
        c=mix(c,cloth+g*4+out*12,cut((out-.37)*2.7)*cut((212-H)/61))
        fore=soft((H-350)/32)
        c=inkline(c,(u-.457)*w,y,5,3.77,.97*(1-fore),g)
        rim=mx(soft((out-.975)*35)*.66,line(H-401,8,8)*.72)
        rim=mx(rim,streak((1-out)*65,y*1.4,14,.67))*fore
    elif name in ('hand','thumb','index','fingers'):
        if name=='hand':c=sample(464+19*out,487+46*v)
        if name=='index':c=sample(469+3.4*out,532+84*v)+line(v-.5,.019,.03)*(-52)
        if name=='thumb':c=sample(447+4*out,523+41*v)
        if name=='fingers':
            c=sample(462+14*out,535+39*v)
            c=mn(c,174)
            c-=line((u*5)%1-.5,.05,.12)*76*cut(v*6)
        c+=g*6+front*21+out*13
        if name=='fingers':
            c=mx(c,78+g*6)
            c-=line(front-.77,.075,.16)*36+29*line(v-.51,.039,.1)
            c+=38*line(v-.82,.09,.17)
        if name=='thumb':
            c-=24*line(v-.49,.036,.085)
            c=mix(c,200+g*5,line(u-.50,.09,.045)*line(v-.78,.117,.08))
        if name=='index':
            c-=line(v-.78,.016,.03)*41
        rim=soft((out-.86)*9)*.77
    elif name.startswith('leg'):
        c=boots(u,v,1 if name=='legL' else -1,sample,lambda a,b:pick(revision,a,b),g,dry)
    elif name.startswith('mass'):
        p=v
        c=sample(272+cos(t)*23,interp(p,[0,.15,.25,.327,.937,1],[264,278,285,294,326,334]))
        c+=g*10+dry*5+front*10-13+13*cos(t*2+1.7)
        c=mix(c,20+6*g,line(p-.94,.017,.023))
        c=mix(c,221+8*g,line(p-.903,.012,.023)*.72)
        c=mix(c,232+g*8,line(p-.268,.024,.029))
        rim=mx(line(u-.37,.035,.045),line(p-.04,.043,.049))*.83
    elif name=='iron':
        # Forged facets. Outside bevel, two polished faces, deep return.
        a=mn(u,1-u)+g*.006
        c=interp(a,[0,.06,.105,.12,.19,.23,.275,.312,.353,.38,.46,.5],
                    [83,91,97,249,241,219,173,90,46,21,10,25])
        c+=g*10+dry*10+sin(v*27+u*26)*8
        c=mix(c,242+g*8,line(a-.128,.013,.012))
        c=mix(c,247+g*6,soft((v-.80)*5.2))
        c*=.5+.5*cut(v*9)
    elif name=='socket':
        c=39+31*sin(3*t)+g*7+112*line(v-.52,.09,.15)
    elif name=='cord':
        c=21+9*sin(6*t+v*.72)+19*line(u-.42,.036,.05)+9*cos(10*t+.4*v)
    elif name=='eye':
        c=57-35*cos(t*2)+46*sin(v*17)+12*g
        c=mix(c,228+g*13,line(mn(u,1-u)-.33,.047,.05))
    elif name.startswith('end'): c=124+g*9
    elif name=='crown':c=top(u,v,g,dry)
    else:c=23+g*6
    return np.clip(light((c-26)*1.065+22,rim),6,252)

def bake(box,source,portrait_art,turnaround,patch):
    global art,noise,hood,revision,flaps
    flaps=patch
    art,hood,revision=source,portrait_art,turnaround
    noise=np.random.default_rng(410).normal(0,.78,(128,128))
    canvas=np.full((1024,1024),29.)
    cover=0
    for name,((l,b),(w,h),transpose) in box.items():
        W,H=(h,w) if transpose else (w,h)
        v,u=np.mgrid[:H,:W]+.5
        value=paint(name,u/W,v/H,W,H)
        canvas[b-5:b+h+5,l-5:l+w+5]=np.pad(value.T if transpose else value,5,mode='edge')
        cover+=w*h
    print('chart area',round(cover/1024**2,3))
    return np.stack([canvas*1.016,canvas*.997,canvas*.961],axis=2).clip(0,255)
