"""Repaint the existing cloth UVs. Units below are the tailor's mm, x to
wearer's right, y forward, z up. No changes to the surfaces or UVs."""
import numpy as np
from PIL import Image
from robe_glb import GLB,ACCEPTED,OUTPUT,replace,check
from studio import fragments,standing
from keep_jpeg import encode,protected

# Atlas rectangles from the accepted file, in pixels from the upper left.
# Last field is true on islands packed through a quarter turn.
panels={
    'cowl': (254,145,131,218,1),'bight':(711,97,50,39,0),
    'chalk':(5,373,286,390,0),'habit':(5,22,239,341,0),
    'goreR':(395,185,154,80,1),'goreL':(559,203,154,62,1),
    'sleeveR':(568,333,155,87,0),'sleeveL':(395,275,155,87,0),
    'fall':(301,684,427,79,0),'collar':(301,384,89,290,1),
    'pantsR':(254,21,174,114,1),'pantsL':(571,560,174,114,1),
    'shoeR':(438,46,80,129,1),'shoeL':(528,46,80,129,1),
}
art=np.asarray(Image.open('concept.png').convert('L'),np.float32)
random=np.random.default_rng(6172).standard_normal((512,512)).astype('f')
def clamp(t):return np.clip(t,0,1)
def smooth(a,b,t):
    s=clamp((t-a)/(b-a))
    return s*s*(3-2*s)
def tent(a,r):
    return smooth(1,0,abs(a)/r)
def mix(a,b,t):return a+(b-a)*t
def curve(t,*points):
    a,b=np.array(points).T
    return np.interp(t,a,b)
def read(src,x,y):
    i=np.floor(x).astype(int)
    j=np.floor(y).astype(int)
    a=x-i
    b=y-j
    return mix(mix(src[j,i],src[j,i+1],a),mix(src[j+1,i],src[j+1,i+1],a),b)
def noise(x,y):
    return read(random,x%510,y%510)
def strokes(x,y):
    # Broken planes from overlapping veils of wash. Keep the bristle ends soft.
    wide=noise(x/17,y/29)
    flat=noise((x+.28*y)/8,y/13)
    drag=noise((x+wide*.8)/3.4,y/15)
    tooth=noise(x/1.3,y/2.1)
    wash=wide*.63+flat*.46+drag*.38+tooth*.14
    cut=smooth(-.39,-.12,flat+.41*wide)-smooth(.57,.82,drag-.23*tooth)
    return wash+.23*(cut-.54),flat*.55+drag*.57+tooth*.32,tooth


def daubs(x,y,offset=0):
    # Overlapping chisel-ended wash marks. Stagger the strokes and break up
    # their boundaries, retaining the large quiet faces of each mark.
    X=x+.31*noise(x/6,y/13)+.20*noise(x/2,y/7)+.084*noise(x/.7,y/3)
    Y=y+.15*noise(x/3.5,y/6)+.06*noise(x/1.31,y/2.8)
    opacity=np.zeros_like(x)
    marks=np.zeros_like(x)
    for i in range(3):
        xx=X+i*.44+offset
        yy=Y+i*.32+offset*2
        j=np.floor(xx).astype(int)%500
        k=np.floor(yy).astype(int)%500
        p=xx%1-.51
        lean=.16*random[k+7,j]
        q=yy%1-.5-.24*p*lean
        h=abs(p+q*lean)-.427
        h=np.maximum(h,abs(q+.26*lean*p)-.397)
        sharp=smooth(.055,-.026,h)
        marks+=sharp*random[j,k]
        opacity+=sharp
    return marks/(opacity+.22)

def rake(a,b,br,tooth):
    return daubs((a+br*.44+tooth*.27)/7.6,(b+.87*br+tooth*.56+.37*a)/15,12)*.80+daubs((a+tooth*.13)/3.2,(b-.23*a)/10,103)*.36
def paint(key,u,t,p,normal):
    x,y,z=p.T
    nx,ny,nz=normal.T
    r=abs(x)
    _,_,sw,sh,turned=panels[key]
    a=u*(sh if turned else sw)
    b=t*(sw if turned else sh)
    wash,br,tooth=strokes(a,b)
    torn=br+.33*tooth
    if key in ('cowl','bight'):
        side=smooth(-100,-156,y)
        cut=rake(mix(y*.45+.17*z,x*.39,side),z*.48-.21*r,br,tooth)
    elif key in ('fall','collar'):
        cut=rake(b*.91,a*.9,br,tooth)
    elif key.startswith('shoe'):
        cut=rake(z*.46,a,br,tooth)
    else:
        cut=rake(a+.11*b,b,br,tooth)
    def edge(v,mask,strength=1):
        # A short, dry pass of paper on selected exposed edges only.
        k=clamp(mask*strength*(.82+.21*wash+.12*br+.10*tooth+.13*cut))
        return mix(v,239+4*tooth,k)
    if key in ('cowl','bight'):
        # A dark wool bias cut. Two soft planes meet at the stitching. The
        # rear fold lifts towards each ear and sinks into the stand collar.
        bkw=smooth(-58,-150,y)
        # The broad plane is lighter near the top. Map both sides of
        # the tiny nape chart in body coordinates, never in atlas space.
        hood=read(art,np.clip(767-.367*y,743,803),np.clip(19+(1800-z)*.408,38,118))
        rear=read(art,1213+np.clip(x*.44,-55,55),np.clip(23+(1800-z)*.48,39,154))
        wool=mix(hood,rear,bkw)
        q=z+wash*3+.1*x+.1*y
        val=37+.55*(np.clip(wool,31,76)-39)+2.9*wash+1.75*br+6.2*cut
        val+=9*smooth(1640,1800,q)+13*smooth(.29,.94,nz)+4*nx
        val-=13*smooth(1644,1573,z)+6*smooth(-40,-164,y)
        # A kink on either side of the drawn seam. At the nape two planes
        # overlap and turn up towards the outer edge of the hood.
        hip=z-.54*r+.063*x-7*np.sin(.036*x)+2*br+.96*cut
        gather=r+.267*(z-1630)+2*wash+.75*br
        val+=bkw*(19*smooth(1537,1547,hip)*smooth(1607,1552,hip)-12*tent(hip-1535,17))
        val-=bkw*12*tent(gather-94,31)*smooth(1530,1647,z)
        val+=bkw*9*tent(gather-112,18)
        diagonal=z+.26*y-.044*x+2*br+cut
        val+=smooth(71,127,r)*(14*tent(diagonal-1592,32)-11*tent(diagonal-1568,18))
        sweep=y+.49*(z-1652)+2*br+cut-27
        val+=smooth(41,100,r)*smooth(1779,1656,z)*(-11*smooth(32,15,sweep)*smooth(-63,23,sweep)+8*tent(sweep-34,29))
        # The pale face of a long knife-fold stays subdued even at its peak.
        sail=r+.42*(z-1670)-13*bkw+2*br+2*cut
        val+=smooth(1586,1721,z)*(-11*smooth(91,98,sail)*smooth(134,98,sail)+11*tent(sail-82,24))
        inside=z+.26*y-.55*r+2.1*br-.065*x+cut
        val+=bkw*(13*smooth(1498,1506,inside)*smooth(1538,1508,inside)-10*tent(inside-1490,12))
        sidefold=z-.21*y-28*abs(np.clip((y+63)*.015,-1,1))+2*br+2*cut
        val+=smooth(73,120,r)*(13*tent(sidefold-1617,23)-13*tent(sidefold-1597,16))
        # A darker overlapping turn at the side, following the hood diagonally.
        face=z+.54*y+2*br+cut
        val+=smooth(57,128,r)*(-13*smooth(1663,1631,face)*smooth(1573,1630,face)+10*tent(face-1668,34))
        val+=bkw*(10*tent(hip-1548,22)-10*tent(hip-1559,9))*smooth(57,81,r)
        # Folds pulled back from the lip leave wide facets on the side.
        panel=z-.59*y+1.8*br+1.32*cut
        pull=y-.39*(z-1680)-21+1.9*br+cut*.8
        peak=smooth(40,87,r)*smooth(1597,1688,z)
        val+=peak*(12*smooth(-1,7,pull)*smooth(90,25,pull)-13*smooth(-61,-8,pull)*smooth(5,-4,pull))
        val+=smooth(73,124,r)*smooth(-134,-64,y)*smooth(141,96,y)*(
             10*smooth(1611,1619,panel)*smooth(1656,1621,panel)-10*tent(panel-1609,9))
        val+=12*tent(hip-1550,27)*bkw*smooth(18,57,r)*smooth(106,74,r)
        seam=x-.14054*y+3+.75*br
        val+=smooth(1586,1658,z)*(14*tent(seam-9,9)-27*tent(seam+1,6)-7*tent(seam+8,21)+7*tent(seam-5,3.8))
        if key=='bight':return val
        fold=t+.005*br+.011*np.sin(11*u)
        val-=13*tent(fold-.162,.05)+9*smooth(.1,.04,t)
        val+=15*tent(fold-.099,.05)
        val=mix(15+2*br,val,smooth(.015,.077,t))
        # A broken, tapering cap on the crest. Shorter on the shadow side.
        arc=y+50+.06*x+3.0*br+2.4*cut
        cap=smooth(15,8,abs(arc))*smooth(75,54,r)*smooth(1703,1747,z)
        m=cap*curve(x,(-100,0),(-76,.54),(-58,.61),(-42,.16),(-34,.22),(-20,.95),(-3,.78),(16,.1),(32,.62),(76,.42))
        val+=13*tent(arc-7,38)*smooth(93,74,r)*smooth(1673,1710,z)
        # A few broad facets adjoin the frayed, sunlit crest.
        side=tent(arc+10,68)*smooth(85,118,r)*smooth(1610,1703,z)
        val+=side*(12+5*cut)
        val+=tent(arc+16,49)*smooth(-19,24,sweep)*4
        lip=smooth(.063,.091,t)*smooth(.136,.115,t+.004*br)
        lip*=smooth(1600,1697,z)*smooth(-38,61,x+br*15)*.69
        m=np.maximum(m,lip*curve(r,(0,.6),(29,.87),(47,.22),(82,.87),(119,.52)))
        return edge(val,m)
    if key in ('habit','chalk'):
        # The skirt is a continuation of the two robe panels. Pleats are
        # placed on the sewn verticals and widen as the cloth hangs away.
        back=key=='chalk'
        q=(u-.5)*16
        h=abs(q)
        # Light falls from high left. The cloth drinks the wash at the foot.
        d=q+.035*wash+.026*br+.018*cut
        val=121+3.6*wash+1.93*br+1.48*tooth+8.7*cut
        c=read(art,332+np.clip(q*17.1,-84,85),np.clip(844-664*t,419,819))
        val+=.34*(np.clip(c,77,166)-119)*smooth(5.65,4.27,h)*smooth(.76,.56,t)
        val+=curve(q,(-8,-28),(-6,-9),(-4,8),(-2,9),(0,6),(3,0),(5,-8),(8,-29))
        val+=curve(t+.011*wash,(0,-37),(.09,-31),(.28,-13),(.51,3),(.58,1),(.69,-9),(.77,-11),(.87,4),(.945,0),(1,-28))
        val-=9*smooth(5.7,7.72,abs(d))
        # At the outer return turn the plane in, towards the unlit slit.
        lit=abs(d)-.21*np.sin(9*t)
        val-=smooth(6.33,6.55,lit)*smooth(7.12,6.7,lit)*15
        val+=12*tent(lit-6.17,.43)
        val-=16*smooth(7.51,7.92,h)*smooth(.512,.34,t)
        val+=7*tent(h-7.21,.41)*smooth(.57,.33,t)
        val+=2.7*(nx-ny)
        torso=smooth(.706,.768,t)
        if back:
            # The print of a resting back. Soft, overlapping shoulder blades,
            # a gap at the spine and a worn, lower crescent below the sash.
            w=x+.043*(z-1075)
            rub=noise((x-.64*z)/37,z/42)+.43*noise((x-.5*z)/12,z/23)
            pr=z+11*wash+8*rub
            lobe=1-((abs(w+4)-75)/90)**2-((pr-1208+15*np.sign(w))/96)**2
            upper=np.maximum(lobe,1-((w+6)/89)**2-((pr-1138)/111)**2)
            lower=1-((w+9)/141)**2-((pr-963+abs(w)*.35)/196)**2
            relief=np.maximum(upper,lower)+.13*wash+.1*rub+.05*br
            mark=smooth(-.45,.72,relief+.073*cut)*smooth(5.85,4.03,h)
            worn=read(art,1213+np.clip(x*.46,-75,75),np.clip(830-655*t,244,606))
            chalk=178+5.6*wash+8*rub+3*br+1.9*tooth+7.8*cut+.29*(np.clip(worn,114,207)-157)
            chalk+=7*smooth(.18,.96,relief)-9*tent(pr-1095,77)
            palm=daubs((x+z*.88)/18,z/33,37)
            chalk+=9.2*palm
            mark=clamp(mark+.114*palm*mark)
            val=mix(val,chalk,mark)
            # two pressed-in valleys, two broad side tucks. The darks break
            # just before the shoulder blades and slowly pool below the belt.
            seams=[(-4.92,-.25,.89,43),(-2.0,.15,.69,61),(1.93,-.22,.68,59),(4.59,.34,.88,42)]
        else:
            seams=[(-5.21,-.22,.83,39),(-2.86,.22,.55,45),(-.53,.18,.66,34),(1.7,-.12,.81,49),(4.35,.42,.68,40)]
            # Broad crossed and cinched planes in the front above the sash.
            chest=read(art,333+np.clip(q*18.5,-74,74),np.clip(379-320*(t-.754),309,369))
            val+=torso*(.41*(np.clip(chest,60,155)-101)+9)
        for j,(loc,lean,width,power) in enumerate(seams):
            kink=lean*(smooth(.61,.11,t)-.21)+.12*np.sin(8*t+j*2.3)
            if not back:kink+=torso*((t-.82)*4.25+.33*np.sin(1.7*j))
            s=d-loc-kink
            broad=width*(.76+.39*tent(t-.48,.43)+.32*tent(t-.04,.16)+.068*wash)
            angle=.16*(t-.55)-.14*np.sin(j*7.4)
            if back and j in (1,2):
                broad*=curve(t,(0,1.1),(.31,.97),(.49,.86),(.609,.84),(.765,1.54),(.817,1.19),(.966,.37))
                s-=angle
            stroke=smooth(-.49,-.32,s/broad)*smooth(.99,.18,s/broad)
            plane=.46*tent(s-.11,broad*1.62)+.54*stroke
            ridge=tent(s+.72*broad,broad*.57)
            dip=tent(s-.08,broad*.61)
            bolus=curve(t,(0,.59),(.18,.72),(.49,.95),(.63,1),(.78,1.04),(.855,.91),(.982,.28),(1,.2))
            if back and j in (1,2):
                # Wedge-shaped ink drawn through powdered chalk.
                core=smooth(.465,.18,abs(s-.03)/broad)*smooth(.12,.54,t)*smooth(.978,.876,t)
                val-=power*bolus*(.58*plane+.38*dip)
                val=mix(val,40+5*wash+4*br,.88*core)
                val+=8*ridge*bolus
            else:
                val-=power*(.77*plane+.28*dip)*bolus
                val+=9.1*ridge*bolus
            # Short, softer darts pulled into the belt.
            val-=20*tent(s+width*.62-(t-.672)*1.8,.24)*tent(t-.673,.13)
            # Exposed plane beside each fold, cut with the edge of a flat brush.
            fleck=smooth(.04,.095,t)*smooth(.613,.44,t)*smooth(.96,.79,abs(s/broad+1.04))
            val+=fleck*(7+1.8*cut)
            # Gathering tucks end at staggered heights above the hem.
            cuff=t-.115*(j%3)-.034*br-.013*cut
            offset=s-.28*(t-.5)
            mark=smooth(.64,.579,t)*smooth(-.18,.08,cuff)
            val-=mark*10*smooth(.49,.18,abs(offset/broad+.16))
            val+=mark*5.8*tent(offset/broad+.83,.49)
            if not back:
                val-=torso*18*tent(s+.18-1.9*(t-.791),.25)
                val+=torso*10*tent(s+.45,.31)
        val-=57*smooth(.895,.985,t+.011*br+.004*cut)+11*tent(t-.667,.044)
        val-=24*tent(t-.669,.016)+29*tent(t-.762,.018)
        val-=12*tent(t-.022+.0018*br,.0042)
        val+=6*tent(t-.013,.01)
        val+=8*smooth(.11,.0,t)*smooth(-.3,.39,cut)
        val-=6*smooth(.16,.01,t)*smooth(.37,.13,wash)
        if not back:
            placket=q-.016*br-.045*np.sin(8*t)
            val+=torso*(-29*tent(placket,.11)+10*tent(placket-.16,.14))
        # Flat double turn of unbleached linen. Wrap the shadow over the lap.
        c=(t-.681)/.064
        depth=c-.46-.82*np.sin(q*.227+.16)+.014*torn
        belt=193+4*wash+1.8*br+4*cut-32*smooth(4,8,h)-1.3*q
        belt+=11*tent(depth-.125,.16)-32*tent(depth,.069)-8*tent(depth+.1,.25)
        belt+=7*tent(c-.88,.09)-19*tent(c-.05,.16)-13*tent(c-.99,.13)
        belt-=10*tent(c-.62+.097*q+.012*br,.069)*smooth(-.12,-.27,depth)
        belt-=7*tent(c-.52+.16*q+.013*br,.058)*smooth(.14,.31,depth)
        belt+=6*tent(depth-.221,.061)
        val=mix(val,belt,smooth(-.025,.011,c)*smooth(1.033,.99,c))
        # A single exposed edge catches the light, not two piping stripes.
        # Only short places on the hip above the split, biased to one side.
        if not back:
            return val
        hip=smooth(.548,.599,t)*smooth(.674,.64,t)
        glint=smooth(.62,.23,8-h+.09*br)*hip*smooth(-.78,.16,br+wash*.37+.52)
        return edge(val,glint,.78)
    if key.startswith('gore'):
        # The deep return at the running slit turns away from the sky.
        val=curve(u+.017*br,(0,77),(.16,88),(.39,85),(.62,68),(.86,54),(1,39))
        val+=curve(t,(0,-25),(.64,0),(.92,5),(1,-4))+5*wash+2*br
        val-=11*tent(u+.08*t+.024*br-.57,.17)
        val+=5.75*cut
        val+=12*tent(u-.34+.014*br+.031*cut,.113)
        val-=7*tent(u-.51,.095)
        return val
    if key=='fall':
        # The dark shoulder shawl, cut in an uneven chevron. The lower
        # part of this island is its turned-under face against the coat.
        away=smooth(0,-80,y)
        X=mix(-x,x,away)
        notch=t+.049*np.sin(2*np.pi*u*5+.3)+.086*smooth(70,0,r)+.013*br
        outer=smooth(131,303,r)
        edgefold=curve(notch,(0,17),(.31,15),(.394,20),(.446,24),(.48,43),(.568,51),(.66,60),(.711,40),(.8,31),(.93,18),(1,17))
        val=edgefold+3.5*wash+1.65*br+2*nx+6.1*cut
        val+=outer*(5*smooth(.42,.7,t)+10*nz)
        val+=smooth(.49,.56,notch)*smooth(.796,.68,notch)*4
        val-=15*tent(notch-.47,.047)
        val+=8*tent(notch-.51,.029)
        val-=12*tent(notch-.79,.075)*smooth(270,100,r)
        val+=8*tent(notch-.568-.051*np.sin(.03*X),.082)
        val+=6*tent(notch-.898,.086)
        val-=10*tent(r-176+38*(t-.5)+7*br,32)
        # sample a strip of the original gouache to break the two planes
        backpaint=read(art,1213+np.clip(X*.414,-111,111),np.clip(250-r*.18-88*(t-.45),179,248))
        val+=.39*(np.clip(backpaint,30,77)-44)
        # Folded corners entering the turn of the shawl
        turn=t+.084*tent(r-35,126)-.076*tent(r-220,68)+.008*br+.008*cut+.022*np.sin(.04*X)
        val+=smooth(300,201,r)*(14*smooth(.545,.569,turn)*smooth(.693,.58,turn)-14*tent(turn-.532,.046))
        val-=14*tent(r-221+129*(t-.67)+2*br,19)*smooth(.38,.58,t)
        val+=12*tent(r-239+108*(t-.67)+3*cut,22)
        notch2=t-.113*tent(y-10,124)+.027*br+.01*cut
        val+=outer*(-13*tent(notch2-.64,.061)+11*tent(notch2-.565,.067))
        val+=7*tent(notch2-.821,.051)*smooth(131,234,r)
        # Swept shadow and the lighter turn above the under-arm.
        flap=r+.51*(z-1440)-.24*y+2*br+2*cut
        val+=smooth(178,239,r)*(-17*smooth(301,309,flap)*smooth(351,312,flap)+12*tent(flap-290,23))
        val-=10*tent(t-.437+.009*br,.012)
        # A brushed helix at the edge of the shawl. Change direction at
        # the points so the dark turn sits underneath the shoulder.
        twist=t+.0019*y-.076*tent(y+3,73)+.014*br+.006*cut
        val+=smooth(199,272,r)*(-14*tent(twist-.48,.047)+9*smooth(.49,.54,twist)*smooth(.68,.54,twist))
        val+=smooth(208,92,r)*(-11*tent(turn-.68,.046)+10*tent(turn-.625,.029))
        val=mix(24+3*wash+3*cut,val,smooth(.24,.45,t))
        # One patch on the rise of each shoulder. Leave the facing dark.
        crest=t+.019*br-.012*cut-.018*np.sin(.068*y)
        m=smooth(.891,.938,crest)*smooth(1.014,.976,t)
        m*=smooth(-88,-47,y)*smooth(48,16,y)*smooth(187,244,r)
        m*=curve(y,(-90,.1),(-56,.55),(-38,.94),(-12,.68),(0,.55),(15,.12),(36,.67),(60,0))
        val+=14*tent(y+12,78)*smooth(.53,.85,t)
        val+=16*smooth(256,310,r)*tent(y+13,51)*smooth(.52,.76,t)
        return edge(val,m,1.04)
    if key=='collar':
        # Cloth rising out of the shawl. Keep the shadow under its turn solid.
        back=smooth(26,-50,y)
        d=t+.017*br+.045*np.sin(6.28*3*u+.7)+.014*np.cos(6.28*9*u)
        val=curve(d,(0,19),(.126,21),(.24,32),(.30,47),(.39,49),(.43,54),(.55,64),(.60,43),(.71,24),(.87,15),(1,14))
        val+=4.5*wash+2*br+5*nx+6*smooth(91,162,r)+5.6*cut
        fold=d-.043*np.sin(.029*x+1)
        val+=back*(10*tent(fold-.401,.095)-18*tent(fold-.476,.057)+5*tent(fold-.55,.04))
        val+=smooth(32,119,y)*(-11*tent(fold-.293,.04)+7*tent(fold-.344,.06))
        val-=14*tent(d-.17,.089)*smooth(45,132,r)
        val+=13*tent(t-.57,.028)
        val+=back*(12*tent(d-.518,.079)-7*tent(d-.285,.051))
        val+=smooth(66,143,y)*(8*tent(d-.427,.045)-13*tent(t-.421+.006*br,.018)+9*tent(t-.41,.012))
        val+=smooth(98,147,y)*(8*tent(x-10,7)-21*tent(x-2,5))*smooth(.11,.29,t)
        # Flipped, upper edge of the collar, on the high corners alone.
        scarf=t-.07*np.sin(x*.024)+.019*cut+.012*br
        val+=back*(14*tent(scarf-.378,.069)-13*tent(scarf-.29,.04))
        val+=11*tent(t-.558+.005*br,.017)
        val-=12*tent(t-.608,.052)
        val+=11*tent(r-151+40*(t-.43),17)
        val+=13*back*tent(t-.409+.018*br,.041)
        val+=smooth(48,134,y)*(-12*tent(x-.15*(z-1460),6)+13*tent(x-6,4))
        spread=t+.08*np.sin(x*.018)+.013*br+.006*cut
        val+=smooth(131,165,y)*(-13*tent(spread-.213,.057)+10*smooth(.24,.277,spread)*smooth(.37,.27,spread))
        val+=back*(9*tent(spread-.486,.044)-13*tent(spread-.439,.028))
        m=smooth(133,174,r)*smooth(1506,1548,z)*tent(t-.56+.009*br,.067)
        return edge(val,m,.89)
    if key.startswith('sleeve'):
        # Shoulder seam all the way into the shadow. The opening is a soft
        # turned hem, dark on the inside and cut from the same bolt.
        side=key[-1]=='R'
        q=(u-.6875+.5)%1-.5
        q+=.018*(t-.43)+.0065*br
        val=99+15*smooth(.37,.03,abs(q))+11*smooth(.18,.73,t)
        val+=4.5*wash+1.8*br+1.4*tooth+7.1*cut
        val-=56*smooth(.456,.045,t)+34*smooth(.21,.46,abs(q))
        for ctr,width,amt in [(-.266,.072,31),(-.075,.096,23),(.161,.077,40),(.365,.062,17)]:
            v=q-ctr-.032*np.sin(ctr*11+t*3+.54*side)+.004*wash
            val-=amt*(.72*tent(v,width)+.39*smooth(-.31,-.2,v/width)*smooth(1,.14,v/width))
            val+=9*tent(v-width*.95,width*.63)
        val+=4*tent(t-.72,.139)-14*tent(t-.758,.019)-12*tent(t-.815,.016)
        val=mix(val,23+4*wash+6*smooth(.97,.79,t),smooth(.815,.854,t))
        val+=9*tent(t-.8,.024)
        # A stubby stroke across the outer corner at the turn of the hem.
        m=smooth(.076,.045,abs(q-.028))*tent(t-.736+.22*q+.019*cut,.070)*smooth(-.9,.26,wash+.6*br)
        val-=9*tent(t-.789,.018)
        val+=14*tent(q-.08,.089)*smooth(.48,.655,t)
        val-=19*tent(q+.26-.077*t,.048)*tent(t-.53,.43)
        val+=14*tent(q+.189-.063*t,.064)*tent(t-.29,.45)
        val-=24*tent(q-.275+.06*t,.038)
        val-=9*tent(q+.48+.027*t,.056)
        val-=11*smooth(.39,.41,q+.08*t)*smooth(.48,.44,q+.08*t)
        val+=11*smooth(.288,.622,t)*smooth(.18,.136,q)*smooth(.034,.071,q)
        return edge(val,m,.51)
    if key.startswith('pants'):
        # Soft carbon drapery. Compressed ankle creases bend round the calf.
        side=key[-1]=='R'
        q=(u-.5)*np.pi*2
        v=z+7*br*.3+12*np.cos(2*q+z*.017+side)+6*np.sin(q*3+1.2)
        val=38+3.6*wash+1.7*br+6*cut+7*np.cos(q)+4*np.sin(q*3-.012*z)
        val+=5*nz-7*smooth(476,180,z)
        val+=3*nx
        val+=curve(v,(118,-7),(138,-12),(162,11),(183,1),(195,-11),(208,4),(220,9),(235,-4),(253,-8),(295,7),(335,-1))
        val-=13*tent(v-137,7)+11*tent(v-190,9)
        val+=7*tent(v-148,13)+6*tent(v-210,11)
        val+=4*smooth(160,257,z)
        val+=10*smooth(208,218,v)*smooth(242,218,v)-9*tent(v-234,12)
        val-=8*tent(z-204+16*np.sin(q*2+side),10)
        val+=7*tent(z-171-11*np.sin(q-1)+1.3*br,9)
        m=smooth(.34,.14,abs(q-.60+.041*br))*tent(v-224,13)
        m*=smooth(-.7,.62,br*.41+wash*.53+.22)
        val+=9*tent(q-.56,.71)*tent(v-210,25)
        val+=9*tent(v-154,9)*smooth(.4,.93,np.cos(q))
        return edge(val,m,.30)
    if key.startswith('shoe'):
        s=key[-1]=='R'
        # Low cloth shoes. Dry toe caps and an inked sole.
        q=(u-.5)*np.pi*2
        val=41+4.1*wash+1.7*br+6.5*cut+3*nx+5*nz+5*np.cos(q)
        val+=11*smooth(88,143,y)*smooth(25,62,z)
        val+=7*tent(z+.29*y+.95*br-107,13)*smooth(88,127,y)
        val-=7*tent(z-33+.027*y,3)
        val+=6*tent(z-29,2.7)
        val+=7*tent(z-34+.009*y,3)
        val+=7*tent(t-.135,.074)*smooth(0,.72,-np.sin(q))
        val+=7*tent(z-41-.11*y+1.3*br,12)
        val-=10*tent(z-.045*y-49+.53*br,6)
        val+=10*tent(z+.5*y-81+1.1*br,9)*smooth(5,54,y)
        val+=6*tent(z+.38*y-107+.93*br,13)*smooth(-12,51,y)
        val-=11*tent(z-.17*y-20+2*br,3.7)*smooth(104,174,y)
        val+=13*tent(z-.17*y-25+2*br,5.2)*smooth(104,174,y)
        val-=15*tent(t-.052+.011*br,.078)
        val+=8*tent(t-.15+.016*br,.042)
        crossed=z+.30*y+.032*x+1.6*br
        val+=smooth(20,71,y)*(-9*tent(crossed-96,6)+6*tent(crossed-89,13))
        val-=12*tent(z-.06*y-41+br,2.9)*smooth(65,22,y)
        val=mix(val,22+1.7*br+4*wash,smooth(.692,.74,t))
        val+=8*tent(t-.8,.047)-7*tent(t-.945,.055)
        if not s:
            # Three thin layers pressed under the left heel only.
            h=z+.38*br
            cork=157+5*wash+4*br+5*np.cos(q)
            for cut in (2,11,21,31):
                cork-=82*tent(h-cut,2.27)+14*tent(h-cut-1,3.36)
                cork+=20*tent(h-cut-3,2.24)
            val=mix(val,cork,smooth(32,29,h)*smooth(43,30,y-z*.6))
        return val
    raise KeyError(key)

def dye(src):
    # Interpolate on the accepted triangles, antialiasing the paint in UV
    # space. No repacking. Extend the pigment through the original gutters.
    w=768
    ss=2
    stand=standing(src)
    result=np.zeros((w,w),'f')
    hit=np.zeros((w,w),bool)
    for m in src.models:
        if m['name']=='robe-arms':continue
        idx=m['f']
        uv=m['TEXCOORD_0'].astype(float)*w
        baryuv=uv[idx].mean(1)
        pose=(stand[m['JOINTS_0']]*m['WEIGHTS_0'][:,:,None,None]).sum(1)
        basis=pose[:,:3,:3]
        P=((basis@m['POSITION'][:,:,None])[:,:,0]+pose[:,:3,3])[:,[0,2,1]]*[-1000,1000,1000]
        N=(basis@m['NORMAL'][:,:,None])[:,:,0][:,[0,2,1]]*[-1,1,1]
        for name,(x,y,dx,dy,rot) in panels.items():
            tri=idx[((baryuv>[x,y])&(baryuv<[x+dx,y+dy])).all(1)]
            if not len(tri): continue
            pixels=[]
            bary=[]
            verts=[]
            for pix,f,b in fragments(dx*ss,dy*ss,(uv[tri]-[x,y])*ss):
                pixels.append(pix)
                bary.append(b)
                verts.append(tri[f])
            pix=np.concatenate(pixels)
            faces=np.vstack(verts)
            bary=np.vstack(bary)[:,:,None]
            coords=(uv[faces]*bary).sum(1)
            a,b=((coords-[x,y])/[dx,dy]).T
            u,t=(b,a) if rot else (a,1-b)
            P0=(P[faces]*bary).sum(1)
            N0=(N[faces]*bary).sum(1)
            v=paint(name,u,t,P0,N0)
            if name in ('cowl','bight','fall','collar','sleeveL','sleeveR','pantsR','pantsL','shoeR','shoeL'):
                # Mild terracing in the dark washes, leaving the rim alone.
                v+=np.sin((v-38)*.32)*1.8*smooth(134,90,v)
            cell=(pix//(dx*ss)//ss)*dx+pix%(dx*ss)//ss
            count=np.bincount(cell,minlength=dx*dy)
            mean=np.bincount(cell,v,minlength=dx*dy)/np.maximum(count,1)
            result[y:y+dy,x:x+dx]=mean.reshape(dy,dx)
            hit[y:y+dy,x:x+dx]=count.reshape(dy,dx)>0
    for i in range(5):
        # Propagate the edge colour, one pixel at a time.
        total=np.zeros_like(result)
        weight=np.zeros_like(result)
        for offset in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)]:
            total+=np.roll(result,offset,(0,1))
            weight+=np.roll(hit,offset,(0,1))
        new=(weight>0)&~hit
        result[new]=total[new]/weight[new]
        hit|=new
    out=src.tex.copy()
    val=np.clip(result[hit],12,241)
    # Warm lampblack and grey. Retain the hue of the old hero.
    heat=1.67*np.minimum(1,val/54)
    out[hit]=np.round(val[:,None]+heat[:,None]*[1.85,.14,-2.7])
    assert not (hit&protected(src)).any()
    return Image.fromarray(out)

def repaint():
    src=GLB(ACCEPTED)
    image=dye(src)
    data=encode(image)
    print('atlas',len(data))
    assert len(data)<230000
    replace(data)
    return check()

if __name__=='__main__':
    repaint()
