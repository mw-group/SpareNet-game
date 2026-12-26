"""Lighter Than the Dead / the Low Pan. Run with Python and NumPy only."""
import json
import sys
import wave
from pathlib import Path
import numpy as np

SR = 44100
TAU = 2*np.pi
DEST = Path(sys.argv[1] if len(sys.argv) > 1 else 'out')
DEST.mkdir(parents=True, exist_ok=True)
seed = 714052
rng = np.random.default_rng(seed)
U = lambda a,b: rng.uniform(a,b)
S = lambda t: round(t*SR)
db = lambda d: 10.**(np.asarray(d)/20)
clock = lambda d: np.arange(S(d))/SR
rms = lambda x: np.sqrt(np.mean(x*x)+1.e-24)
def unit(x):
    return x/rms(x)

def curve(t,*pairs):
    return np.interp(t,pairs[::2],pairs[1::2])

def ramp(x):
    a = np.clip(x,0,1)
    return a*a*(3-2*a)

def edge(t,a=.002,r=.008):
    return ramp(t/a)*ramp((len(t)/SR-t)/r)

def drift(t,rate):
    k = int(len(t)*rate/SR)+2
    return np.interp(t*rate,np.arange(k),rng.normal(size=k))

def grid(n):
    # Smooth FFT length.
    return min(m << max(0, int(np.ceil(np.log2(n/m)))) for m in (1,3,5,9,15))

def spectrum(n):
    return np.fft.rfftfreq(n,1/SR)

def band(f,lo,hi):
    return 1/np.sqrt((1+(lo/np.maximum(f,.1))**6)*(1+(f/hi)**6))

def noise(t,lo,hi,color=0,periodic=False):
    n=len(t) if periodic else grid(len(t)+4)
    f=spectrum(n)
    v=band(f,lo,hi)
    if color:
        v*= (f+lo)**(-color)
    return unit(np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*v,n)[:len(t)])

def filt(x,fn,loop=False):
    n=len(x) if loop else grid(len(x)+S(.14))
    return np.fft.irfft(np.fft.rfft(x,n)*fn(spectrum(n)),n)[:len(x)]

def begin(name,d,loop=False):
    global buf,dur,cycle,rng,title
    title,dur,cycle=name,d,loop
    rng=np.random.default_rng([seed,*name.encode()])
    buf=np.zeros((S(d),2))

def put(at,x,g=1,p=0):
    # Constant centre level in a mono fold, small interaural time on the flanks.
    a=S(at)
    for i,side in enumerate((-1,1)):
        b=a+(round(max(0,-side*p)*21) if np.isscalar(p) else 0)
        y=x*(g*(1+.62*side*p))
        if cycle:
            b%=len(buf)
            k=min(len(y),len(buf)-b)
            buf[b:b+k,i]+=y[:k]
            if k<len(y): buf[:len(y)-k,i]+=y[k:]
        else:
            l=max(0,-b)
            h=min(len(y),len(buf)-b)
            if h>l: buf[b+l:b+h,i]+=y[l:h]

def hall(amount,rt):
    # A stone vault. Early off-axis returns give way to progressively darker dust.
    mono=buf.mean(axis=1)
    t=clock(min(rt*1.05,dur) if cycle else rt*1.05)
    n=len(buf) if cycle else grid(len(buf)+len(t))
    src=np.fft.rfft(mono,n)
    for i in range(2):
        ir=np.zeros(len(t))
        for j,delay in enumerate([.014,.022,.029,.041,.053,.075,.089]):
            ir[S(delay+U(-.003,.003))]=U(.24,.42)*(-1)**(i+j)*np.exp(-delay*9)
        late=0
        for lo,hi,time,level in [(95,650,1,.55),(520,2500,.74,.82),(2100,6600,.43,.51)]:
            late+=noise(t,lo,hi)*np.exp(-6.91*t/(time*rt))*level*np.sqrt((hi-lo)/3000)
        late*=ramp((t-.018)/.045)
        ir+=late/np.linalg.norm(late)
        response=np.fft.rfft(ir,n)
        f=spectrum(n)
        response*=band(f,68,4800)
        buf[:,i]+=amount*np.fft.irfft(src*response,n)[:len(buf)]

def kcurve(f):
    # BS.1770 pre-filter and RLB weighting at 44100 Hz.
    z=np.exp(-1j*TAU*f/SR)
    return np.abs((1.53084123-2.650979995*z+1.16907908*z*z)/
                  (1-1.663655113*z+.712595428*z*z) *
                  (1-z)**2/(1-1.98916967363*z+.98919903579*z*z))

def lufs(x):
    n=S(.1)
    power=sum(filt(y,kcurve)**2 for y in x.T)
    blocks=power[:len(x)//n*n].reshape(-1,n).mean(axis=1)
    energy=np.convolve(blocks,np.ones(4)/4,'valid')
    active=energy[energy>1.17e-7]
    return -.691+10*np.log10(active[active>active.mean()*.1].mean())

def master(level):
    # Linked soft knee, linear for all but the tallest peaks.
    scale=db(level-lufs(buf))
    def sat(a):
        b=np.abs(a)
        return np.sign(a)*(np.minimum(b,.53)+.244*np.tanh(np.maximum(0,b-.53)/.244))
    x=buf*scale
    if np.max(abs(x))>.53:
        for _ in range(2):
            y=sat(x)
            err=level-lufs(y)
            if abs(err)<.025: return y
            x*=db(err)
        return sat(x)
    return x

def finish(level,room=.16,rt=.84,stop=None,tail=.045,hit=False,guide=None):
    if room: hall(room,rt)
    for y in buf.T: y[:]=filt(y,lambda f:band(f,29,14700),cycle)
    if guide: ride(guide)
    if not cycle:
        end=dur if stop is None else stop
        t=clock(dur)
        buf[:]*=(ramp(t/.00065)*ramp((end-t)/tail))[:,None]
    if hit and title!='bear-sways':
        # The body follows the collision. Bring the contact forward even on
        # soft leather, where the pressure builds more slowly than on stone.
        front={'bear-lump':.012,'bear-presses':.016,'bear-crushes':.031}.get(title,.019)
        gain={'bear-lump':1.53,'bear-presses':1.37,'bear-crushes':1.36}.get(title,1.16)
        buf[:]*=(1+(gain-1)*ramp((front+.009-t)/.011))[:,None]
    if title=='bear-falls':
        buf[S(4.4):S(6.4)]=0
        buf[S(6.4):S(6.41)]*=ramp(clock(.01)/.002)[:,None]
    y=master(level)
    # Preserve deliberate digital black, including every sample after a hard stop.
    q=np.rint(32767*y).astype('<i2')
    with wave.open(str(DEST/(title+'.wav')),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed'))
        w.writeframes(q.tobytes())
    print(title,flush=True)

# Contact surfaces. Each row describes frequency ratios, mode strengths and
# amplitude decay times in seconds. A separate exciter makes the surface audible
# even when the fundamental cannot be reproduced.
modes={
 'oak': ([1,1.62,2.48,3.71,5.21,7.49,10.3],[1,.66,.8,.52,.28,.19,.12],[.056,.07,.042,.033,.026,.021,.013]),
 'lead':([1,1.25,1.84,2.67,3.86,5.53,7.62],[1,.72,.64,.42,.41,.31,.18],[.088,.061,.062,.052,.041,.03,.018]),
 'slab':([1,1.43,1.96,2.81,3.25,4.92,6.17,8.3],[1,.8,.57,.85,.55,.36,.31,.19],[.11,.08,.069,.046,.052,.055,.04,.021]),
 'bowl':([1,1.018,2.65,4.71,7.2],[1,.44,.52,.22,.09],[.37,.33,.18,.12,.085]),
 'link':([1,1.35,2.18,3.07,4.9,6.2],[1,.7,.63,.48,.31,.14],[.11,.12,.083,.06,.04,.025]),
 'pad': ([1,1.52,2.14,2.83,4.31,6.12],[1,.44,.41,.27,.17,.12],[.096,.08,.06,.046,.043,.027])}
def knock(at,mat,f,g,p=0,size=1,hard=.6):
    ratios,amps,times=modes[mat]
    d=max(.044,4.7*max(times)*size)
    t=clock(d)
    a=max(.00032,min(.013,1.6/f)*(.98-hard*.88))
    x=0
    for i,(ratio,v,tau) in enumerate(zip(ratios,amps,times)):
        freq=f*ratio*U(.981,1.019)
        if freq>13000: continue
        q=tau*size*U(.83,1.18)
        phi=TAU*freq*(t + .00046*(1-np.exp(-t/.009)))
        x+=v*np.exp(-t/q)*np.sin(phi+U(-.7,.7))*(1 if i==0 else (.42+hard))
    x*=edge(t,a,.01)
    put(at,x,g,p)
    k=clock(min(.11,d))
    dry=(noise(k,max(140,f*.8),min(10500,800+hard*4300+f))*
         np.exp(-k/(.005+.013*(1-hard)))*edge(k,a*.42,.012))
    put(at,dry,g*(.21+.64*hard),p)

def cloth(at,d,g,p=0,lo=250,hi=2200,shape=(0,.4,.36,1,1,0),rough=.33):
    t=clock(d)
    pos=curve(t/d,*p) if isinstance(p,tuple) else p
    a=curve(t/d,*shape)
    dust=noise(t,lo,hi,.68)
    dust+=.22*noise(t,hi*.7,hi*2)
    fray=np.exp(np.clip(rough*(drift(t,36)+.55*drift(t,167)),-1.2,.92))
    put(at,dust*fray*a*edge(t,min(.006,d*.13),min(.018,d*.3)),g,pos)

def strain(at,d,f,g,p=0,bend=1.25,kind='wood',speed=57):
    # Stick/slip. Splinters release in clusters, driving a shared short resonator.
    t=clock(d)
    u=t/d
    pressure=np.clip(1+.19*drift(t,14)+.15*drift(t,77),.33,1.53)
    pos=curve(u,*p) if isinstance(p,tuple) else p
    cyc=np.cumsum(speed*pressure*(.66+.48*u+.23*np.sin(10*u))/SR)
    idx=np.where(np.diff(np.floor(cyc))>0)[0]+1
    train=np.zeros(len(t))
    train[0]=1
    train[idx]=rng.uniform(.28,1.3,len(idx))*rng.choice([-1,1],len(idx),p=[.18,.82])
    k=clock(min(.08,d))
    ir=0
    ratios={'wood':[1,1.58,2.32,3.73,5.19,7.7],'twine':[1,2.03,3.09,4.17,5.43],
            'grit':[1,1.25,1.49,1.86,2.31,3.28,5.8,8.4]}[kind]
    for i,r in enumerate(ratios):
        if f*r>13000: continue
        ir+=np.sin(TAU*f*r*k+U(-.45,.45))*np.exp(-k*(90+i*29))/(1+.31*i)
    n=grid(len(t)+len(k))
    x=np.fft.irfft(np.fft.rfft(train,n)*np.fft.rfft(ir,n),n)[:len(t)]
    idx=np.cumsum(bend**u*np.clip(1+.049*drift(t,32),.84,1.15))
    x=np.interp(idx/idx[-1]*(len(t)-1),np.arange(len(t)),x)
    x=unit(x)+noise(t,f*.86,f*5,.7)*(.88 if kind=='grit' else .33)
    a=edge(t,min(d*.18,.013),min(d*.32,.046))*pressure
    put(at,x*a,g,pos)

def rope(at,d,f,g,p=0,pull=1.5):
    # Fibres part under tension, then the loose end vibrates against the lash.
    strain(at,d*.86,f,g*.73,p,pull,'twine',116)
    t=clock(d)
    phase=TAU/SR*np.cumsum(f*(1+(pull-1)*ramp(t/d*1.42))*(1+.012*drift(t,68)))
    x=sum(np.sin(m*phase+.0025*m*m*TAU*f*t)*np.exp(-m*t/d*.61)/m**.69 for m in range(1,7))
    put(at,x*edge(t,.007,.04)*(.7+.36*ramp(t/d*2)),g,p)
    cloth(at,d,.44*g,p,610,3700,(0,1,.6,.36,1,.03))

def scatter(at,d,count,g,p=0,mat='oak',pitch=240,width=.55,slope=-1):
    for j in range(count):
        u=(j+U(.04,.93))/count
        q=p(u) if callable(p) else p
        knock(at+d*u,mat,pitch*U(.61,1.97),g*U(.39,1)*(1+u*slope*.83),
              np.clip(q+U(-width,width),-1,1),U(.27,.68),U(.32,.87))

def mass(at,g,f=57,length=1,p=0,soft=.5):
    # Sudden compression and relaxation of the ground. Couple the low end
    # to a turbulent chest of sound an octave or two above a phone's cutoff.
    t=clock(.78*length)
    q=t/length
    a=.0035+soft*.012
    phase=TAU*f*(t+.014*(1-np.exp(-q/.023))*length)
    x=(np.sin(phase)+.43*np.sin(1.52*phase+.2)+.31*np.sin(2.17*phase))*np.exp(-q*6.4)
    x+=.55*noise(t,58,226)*np.exp(-q*6.9)
    put(at,x*edge(t,a,.08),g,p)
    for lo,hi,v,fall in [(180,580,.6,9),(390,1080,.44,13),(750,4100,.36*(1-soft),29)]:
        put(at,noise(t,lo,hi,.47)*np.exp(-q*fall)*edge(t,a*.54,.03),g*v,p)

def burden(at,g,p=0,d=.4):
    # Inertia: the near crate, its neighbour, then the small articles inside.
    knock(at,'oak',U(119,182),.66*g,p,1.24)
    strain(at+.019,d*.76,196,.26*g,p, .71)
    knock(at+d*.24,'lead',102,.5*g,p-.14,.86,.38)
    scatter(at+d*.14,d*.81,9,g*.42,p)
    scatter(at+d*.21,d*.73,5,g*.23,p,'link',559)

# Telegraphs. The control points are relative dB on a small speaker. Follow the
# large movement of the sound, leaving individual fibres and impacts intact.
def ride(points):
    attack=title not in ('bear-offers','bear-sheds')
    if attack or title=="bear-offers":
        # Keep the information in the centre. Far-side movement still has an
        # audible image, but the stereo difference mustn't eat the headroom.
        centre=buf.mean(axis=1)
        buf[:]=centre[:,None]+.53*(buf-centre[:,None])
        for channel in buf.T:
            channel[:]=filt(channel,lambda f:.56+.44*band(f,316,16000))
    mono=filt(buf.mean(axis=1),lambda f:band(f,300,15000))
    t=clock(dur)
    c=np.cumsum(np.r_[0,mono*mono])
    i=np.arange(0,len(t)+220,220)
    a,b=np.maximum(i-S(.018),0),np.minimum(i+S(.018),len(t))
    power=(c[b]-c[a])/(b-a)
    goal=curve(i/SR,*points)
    if attack:
        onset=ramp((i/SR-.092)/.036)
        body=goal*(1.09 if title=="bear-twists" else 1.24)-3.25
        last=curve(i/SR-dur,-.191,-5,-.136,-2,-.096,4.9,-.039,8.56,0,9.73)
        w=ramp((i/SR-dur+.202)/.067)
        goal=(1-onset)*np.maximum(goal,-.28)+onset*((1-w)*body+w*last)
    gain=goal-10*np.log10(power+1.e-8)
    gain=np.convolve(np.pad(gain,3,mode='edge'),np.hanning(7)/3,'valid')
    buf[:]*=db(np.interp(t*SR,i,gain))[:,None]

def rush(start,lo,hi,p,weight=.36):
    # Extend the gesture beyond the edit point. The next file owns the contact.
    d=dur-start+.08
    cloth(start,d,.48,p,lo,hi,(0,.22,.48,.7,.92,1,1,.95),.18)
    cloth(start,d,weight,p,86,430,(0,.04,.62,.58,1,1),.15)

def warn(points,level=-20.2):
    finish(level,.105,.61,tail=.003,guide=points)

def warnings():
    begin('bear-dips',1.1)
    # A stack of thin-lidded boxes. First the chatter of the lids,
    # then the heavy skids, finally their catches vibrating on the run.
    strain(0,.29,178,.54,-.18,.64,speed=36)
    for b,k in [(0,416),(.038,547),(.079,398)]:
        knock(b,'oak',k,.83,-.29,.47,.77)
    knock(0,'oak',142,.76,-.22,1.4)
    cloth(0,.87,.23,-.26,245,1320)
    for i,b in enumerate([.202,.33,.449,.544,.626]):
        p=.37-i*.26
        strain(b,.157,244-i*19,.61,p,.72,'grit',85)
        knock(b+.064,'oak',192-i*17,.84,p,.73)
        knock(b+.042,'link',533-i*24,.32,p,.41,.54)
    rush(.676,275,1470,(0,-.66,1,.06),.48)
    strain(.84,.35,224,.42,-.1,.63,'wood',111)
    scatter(.883,.222,12,.62,0,'oak',519,.43,.57)
    warn([0,0,.084,0,.172,-7,.242,1.4,.304,-7,.37,1.7,.416,-7,.48,2,.536,-6,
          .584,2,.621,-6,.691,2,.761,-7,.85,-3,.99,5,1.09,8.5])

    begin('bear-twists',1.2)
    cloth(0,1,.19,(0,-.35,1,.5),320,1470)
    points=[]
    for j,b in enumerate([0,.19,.367,.526,.674,.806]):
        rope(b,.16,279*1.185**j,.68,-.6+.223*j,1.28)
        points.extend([b,-6 if j else 0,b+.041,j*.4,b+.092,j*.38-.5,b+.148,-7+j*.3])
    rush(.931,315,2500,(0,.67,1,-.52))
    cloth(.985,.29,.48,0,532,1180,(0,.07,1,1))
    warn(points+[.984,-5,1.086,5.8,1.19,8.4])

    begin('bear-kneels',1.3)
    # Two flexing beams, the lower one struggling to move at all.
    strain(0,.473,138,.74,-.26,1.52,'wood',23)
    knock(0,'slab',168,.71,.23,1.34,.26)
    strain(0,.48,166,.57,0,1.23,'wood',32)
    for j in range(3):
        strain(.13+j*.088,.82-j*.07,135+68*j,.5,(0,.38-j*.41,1,0),1.61,'wood',34+j*15)
    rope(.641,.343,304,.56,.25,1.49)
    cloth(0,1.35,.22,0,205,898)
    rush(.967,196,1030,0,.5)
    strain(.997,.404,164,.63,.04,.55,'wood',31)
    strain(1.021,.362,215,.44,-.24,.56,'wood',42)
    warn([0,0,.09,0,.203,-7,.32,.4,.49,-6,.643,1,.735,-5,.864,2.5,.91,2,.979,-8,
          1.043,-4,1.19,5.5,1.293,8.5])

    begin('bear-hand',1.1)
    cloth(0,.81,.62,(0,.61,1,.29),775,4400,(0,.8,.28,.55,.74,1,1,.1))
    rope(.041,.33,589,.32,.53,1.22)
    strain(.4,.39,747,.25,.27,1.68,'twine',178)
    cloth(.6,.45,.18,.24,1230,3350)
    rush(.808,700,5170,(0,.37,1,.04),.12)
    warn([0,0,.082,0,.201,-7,.317,.7,.443,-6,.56,1,.689,-4,.742,.2,.822,-8,
          .875,-4,.99,5.5,1.099,8.2],-20.1)

    begin('bear-leans',.95)
    knock(0,'oak',265,.94,-.15,1.12)
    # A loose pewter cup rolls away and strikes the opposite rail.
    for b,p,g in [(.004,-.17,.47),(.127,-.47,.24),(.235,-.66,.15),(.597,.45,.52),(.711,.31,.24)]:
        knock(b,'bowl',612,g,p,.42,.49)
    strain(0,.49,276,.47,(0,-.16,1,-.79),.57,'wood',82)
    cloth(0,.81,.46,(0,-.08,.59,-.82,1,.21),281,1049)
    scatter(.021,.34,7,.44,lambda x:-.7*x)
    rope(.4,.26,227,.49,-.61,1.52)
    knock(.591,'oak',158,1.36,.48,.93)
    scatter(.598,.26,12,.59,lambda x:.67-.53*x,'oak',363)
    rush(.649,294,1940,(0,.69,1,-.21),.42)
    warn([0,.3,.071,0,.2,-6,.29,-1,.45,-9,.539,-6,.612,2,.68,-5,.761,-2,
          .849,5.4,.946,8.5],-21.1)

    begin('bear-raises',1.2)
    for p in [-.63,.63]:
        strain(0,.36,318,.44,p,1.3,'grit',108)
        cloth(.1,.91,.33,p,455,1820)
        scatter(.016,.82,21,.7,p,'slab',905,.33,-.4)
    scatter(.26,.64,11,.64,0,'slab',412,.51,.12)
    rush(.926,475,2870,0,.25)
    strain(.983,.278,418,.31,0,.72,'grit',149)
    warn([0,0,.097,0,.169,-7,.269,.5,.383,-6,.465,1,.59,-6,.7,.9,.76,-5,
          .842,1.3,.9,-2,.96,-8,1.092,5.4,1.198,8.6])

    begin('bear-looks',1.4)
    # A short leather rasp in the collar, then two separated paving knocks.
    strain(0,.236,632,.52,0,1.39,'grit',149)
    cloth(.011,.174,.24,.15,957,3290)
    cloth(0,1.39,.34,0,240,851,(0,.8,.46,.71,.88,1,1,.4))
    for b,p in [(.397,-.57),(.697,.57)]:
        knock(b,'slab',267,1.97,p,.74,.78)
        knock(b+.018,'pad',307,1,p,.65)
        mass(b,.68,85,.51,p)
    strain(.627,.52,197,.51,.17,1.36,'wood',68)
    scatter(.81,.32,8,.57,0,'lead',205)
    rush(1.062,214,960,0,.61)
    strain(1.15,.36,146,.58,0,.68,'grit',94)
    warn([0,0,.089,0,.195,-7,.287,-2,.37,-7,.421,1,.554,-6,.665,-7,
          .732,1.4,.845,-6,.954,1,1.051,-6,1.14,-3,1.289,5.5,1.394,8.6])

    begin('bear-sheds',1)
    rope(0,.098,551,1.24,.3,.51)
    knock(.001,'link',523,.72,.39,.32)
    strain(.053,.412,289,.66,(0,.42,1,-.22),.58,'grit',97)
    cloth(.043,.45,.47,.13,379,2300,(0,.61,.33,.48,.94,1,1,.92))
    scatter(.112,.275,6,.52,.13,'lead',225)
    finish(-21.6,.105,.4,stop=.45,tail=.008,
           guide=[0,1,.078,1,.15,-8,.23,.2,.314,-8,.37,-3,.446,6])

def gait():
    for j,side in enumerate([-.31,.31],1):
        begin('bear-walks'+str(j),1)
        mass(0,1.03,54+j*3,1,side)
        knock(.009,'pad',121,.79,side,1.1,.32)
        scatter(.013,.192,8,.27,side,'slab',320)
        cloth(.081,.36,.21,side,138,1102)
        burden(.146+.025*j,.74,-side,.47)
        rope(.333+.034*j,.25,256,.13,-side,1.18)
        scatter(.47,.33,11,.13,0,'oak',302)
        finish(-24.1)
        begin('bear-props'+str(j),1.1)
        mass(0,.84,83,.82,side,.72)
        knock(0,'pad',169,.62,side,1,.32)
        cloth(0,.22,.42,side,303,1330,(0,1,.29,.52,1,.01))
        b=.221+.033*j
        mass(b,.95,65,.78,-side)
        strain(.1,.36,211,.24,side,.62,'wood',52)
        rope(b+.06,.263,258,.26,side,1.62)
        scatter(b,.375,12,.34,lambda u:side*(4*u-1),'oak',188)
        burden(b+.27,.82,side,.31)
        finish(-23.8)
        begin('bear-drags'+str(j),1.3)
        for b,p in [(0,side),(.155+j*.024,-side),(.459+j*.028,side)]:
            mass(b,.69,79,.67,p)
            knock(b,'slab',158,.57,p,.8,.41)
        strain(.022,.31,192,.23,side,.68,'grit',60)
        strain(.345,.84,129,.34,-side,.59,'grit',86)
        cloth(.389,.79,.34,(0,-side,1,side),145,960,(0,.27,.28,1,.46,.52,.78,.88,1,0))
        scatter(.51,.54,23,.24,0,'slab',260)
        knock(.896,'lead',102,.53,side,1.3,.3)
        finish(-23.9)

def ring(at,d,amount,variant=0):
    # Receding wave front. Pitch and brightness rise at closest approach.
    for i in range(19):
        u=i/19
        b=at+u*d+U(-.005,.006)
        near=np.exp(-((u-.51)/.27)**2)
        p=(1 if variant else -1)*(.87-1.73*u)
        g=amount*(.23+.77*near)
        knock(b,'slab',U(96,172)*(1+near*.6),g,p,.92,.14+.42*near)
        mass(b,g*.59,78,.53,p,.56)
        scatter(b,.064,3,g*.56,p,'slab',467,.19)
    cloth(at,d,.37*amount,(0,.81,1,-.82),115,1033,(0,.29,.56,1,1,.03))

def impacts():
    begin('bear-rams',1.2)
    mass(0,1.62,51,1.47,0,.22)
    for f,p in [(187,-.35),(103,.25),(311,.12)]:
        knock(U(0,.006),'oak',f,1,p,1.41,.74)
    knock(.009,'lead',128,.91,-.13,1.3,.72)
    scatter(.014,.35,22,.54,0,'oak',193)
    burden(.104,1.07,.19,.53)
    strain(.12,.53,153,.29,-.22,.56,'wood',42)
    scatter(.24,.62,23,.21,0,'link',443)
    finish(-15,.22,1.15,hit=True)
    begin('bear-lump',.9)
    mass(0,1.46,47,1.1,0,.39)
    knock(0,'lead',116,1.42,0,1,.57)
    knock(.002,'slab',226,.53,.21,.78,.69)
    scatter(.014,.274,13,.29,0,'slab',421)
    finish(-16,.13,.65,hit=True)
    begin('bear-presses',.9)
    mass(0,1.4,66,.96,0,.83)
    for j in range(5):
        knock(.003*j,'pad',U(108,176),.45,j*.22-.51,.72,.26)
    cloth(0,.26,.64,0,265,1307,(0,.96,.1,1,.37,.29,1,0))
    scatter(.032,.22,7,.16,0,'slab',318)
    finish(-18.6,.16,.79,hit=True)
    begin('bear-sits',1.2)
    mass(0,1.36,52,1.39,0,.62)
    for j in range(8):
        knock(.0028*j,'oak',U(112,283),.9-j*.052,U(-.78,.78),1.38,.4)
    scatter(.021,.35,24,.64,0,'oak',201,.93)
    strain(.048,.51,157,.32,.22,.55,'wood',47)
    scatter(.19,.61,18,.27,0,'lead',182)
    knock(.44,'bowl',511,.081,-.5,.31,.33)
    finish(-16.6,.18,1,hit=True)
    begin('bear-sways',1.1)
    for lo,hi,g in [(72,337,.72),(212,1160,.58),(786,3411,.38)]:
        cloth(0,.81,g,(0,-.83,.27,-.03,1,.94),lo,hi,(0,.13,.147,1,.28,.68,.58,.18,1,0),.12)
    mass(.098,1.1,86,.8,-.21,.44)
    scatter(.018,.51,23,.48,lambda u:u*1.82-.92,'oak',223,.18)
    rope(.11,.37,218,.31,.39,.57)
    burden(.336,.43,.56,.4)
    finish(-18.3,.16,.83,hit=True)
    begin('bear-knee',1.6)
    mass(0,1.98,48,1.68,0,.32)
    knock(0,'slab',144,1.43,0,1.34,.77)
    knock(.01,'oak',183,.84,.23,1.09,.44)
    scatter(.008,.43,23,.59,0,'slab',323,.75)
    # The knee sends broken flags out in forks. Reserve a single continuous
    # advancing front for the two-handed quakes.
    for i in range(11):
        b=.104+.052*i+.0024*i*i
        p=.07+.079*i
        near=np.exp(-((i-6)/3.35)**2)
        power=.23+.36*near
        knock(b,'slab',U(134,234),power,p,1.14,.62)
        cloth(b,.159,power*.42,p,162,1041)
        mass(b,power*.76,61,.77,p,.45)
        scatter(b+.049,.13,4,power*.58,-p,'slab',472,.15)
    strain(.132,.472,123,.224,-.23,.69,'grit',71)
    scatter(.41,.83,16,.14,0,'slab',524)
    finish(-14,.22,1.12,hit=True)
    for j in [1,2]:
        begin('bear-quakes'+str(j),1.5)
        for p in [-.47,.47]:
            mass(.005*(p>0),1.16,50+j*3,1.18,p,.6)
            knock(.007,'pad',116+j*9,.82,p,.93,.31)
            knock(.003,'slab',193,.74,p,1,.58)
        scatter(.015,.2,11,.47,0,'slab',292)
        ring(.197,1.04-.036*j,.79,j-1)
        finish(-14,.19,1.04,hit=True)
    begin('bear-crushes',1.4)
    mass(0,1.8,47,1.74,0,.81)
    knock(.008,'pad',106,1.32,.26,1.4,.33)
    cloth(0,.56,.71,0,174,961,(0,1,.16,.72,.45,.24,1,0))
    scatter(.02,.37,15,.52,0,'slab',211)
    burden(.127,1.29,-.37,.43)
    burden(.264,.93,.41,.5)
    mass(.236,.84,52,1.12)
    scatter(.39,.58,17,.34,0,'oak',244)
    finish(-15.9,.18,1.19,hit=True)

def kindness():
    begin('bear-stubs',2)
    mass(0,1,76,.75,-.32,.34)
    knock(0,'lead',188,1.18,-.32,1.26,.77)
    knock(.068,'slab',255,.66,-.29,.91)
    strain(.081,.64,189,.42,(0,-.41,1,.4),.68,'grit',108)
    cloth(.1,.91,.39,0,104,1503,(0,.27,.27,.62,.69,1,1,.01))
    scatter(.167,.59,24,.49,lambda x:x-.47,'oak',204,.52,.38)
    for j in range(3):
        rope(.51+j*.105,.336,202+j*64,.27,j*.4-.5,1.73)
    for b,p in [(.843,-.41),(.946,.44)]:
        knock(b,'oak',138,.87,p,1.44,.48)
        mass(b,.96,62,.79,p,.74)
    knock(1.105,'bowl',433,.21,.49,.62,.36)
    knock(1.277,'oak',245,.23,.43,.81,.32)
    cloth(1.02,.51,.11,0,322,1270)
    finish(-18,.18,.91)

    begin('bear-offers',1.6)
    # The opening interval, hidden in a cord moving over a wooden toggle.
    cloth(0,1.63,.36,(0,.36,1,-.09),187,1212,
          (0,.76,.23,.56,.54,.97,.83,.57,1,.82),.19)
    cloth(.1,1.5,.124,-.17,630,2450,(0,.5,.41,.93,.76,.4,1,.83),.18)
    rope(0,.535,317,.29,.27,.696)
    strain(.244,.71,167,.172,.16,1.22,'wood',47)
    for b,f,p in [(.057,220,.27),(.703,293.66,-.14)]:
        knock(b,'bowl',f,.321,p,1.06,.13)
        knock(b+.021,'bowl',f*2,.16,p,.93,.08)
    rope(.924,.498,322,.215,-.1,.92)
    cloth(1.257,.37,.29,-.04,281,1505,(0,.16,.61,1,1,.7))
    knock(1.508,'pad',232,.49,0,.41,.14)
    finish(-20.3,.17,1.1,tail=.019,guide=[0,1.9,.1,1.6,.32,-3,.59,0,.87,2.1,
           1.11,-2.3,1.32,-1,1.49,2.7,1.59,2.1])

    begin('bear-takes',1.5)
    knock(0,'lead',116,.69,.18,.94,.36)
    cloth(0,.49,.55,(0,.09,1,-.81),218,2126,(0,.74,.25,1,.83,.17,1,0))
    rope(.011,.32,224,.29,.11,1.82)
    for b,p in [(.324,.6),(.532,-.57)]:
        cloth(b,.19,.27,p,367,2506)
        knock(b+.027,'pad',217,.54,p,.83,.41)
        scatter(b,.119,5,.21,p,'slab',466)
    strain(.635,.46,174,.26,-.49,.63,'wood',54)
    mass(.9,1.23,49,1,-.26,.74)
    burden(.913,.79,-.29,.295)
    finish(-18.8,.19,1.04)

    begin('bear-hoists',2.4)
    cloth(0,.731,.37,(0,-.32,1,.19),159,1588)
    strain(.01,.56,175,.24,.07,1.52)
    rope(.095,.49,243,.17,.26,1.21)
    for b,f,p in [(.57,181,.32),(1.001,129,-.17)]:
        strain(b,.31,f,.36,p,.82,'grit',63)
        knock(b+.204,'oak',f,.59,p,.96,.32)
        scatter(b+.227,.11,4,.23,p)
    knock(1.416,'lead',109,.77,.24,1.13,.26)
    mass(1.417,.61,68,.6,.23,.86)
    cloth(1.52,.56,.25,(0,.52,1,-.41),327,1852)
    rope(1.643,.476,204,.35,-.17,1.63)
    strain(2.042,.195,364,.26,-.22,.81,'twine',93)
    knock(2.153,'oak',246,.25,-.23,.59,.27)
    finish(-21.6)

    begin('bear-empty',2.4)
    cloth(0,.41,.51,.04,279,1707,(0,.63,.33,1,.66,.24,1,0))
    knock(.147,'pad',193,.32,.09,.47,.12)
    for b,p,g in [(.24,-.49,.31),(.645,.37,.19),(1.018,-.23,.087)]:
        cloth(b,.283,g,(0,-p,1,p),391,2063)
        strain(b+.049,.24,270,g*.56,p,.71,'twine',53)
    finish(-24,.129,.59,stop=1.47,tail=.17)

    begin('bear-stoops',3)
    strain(0,1.08,185,.31,(0,.49,1,.12),.58,'wood',42)
    rope(.082,.829,319,.18,-.26,.69)
    cloth(0,1.23,.29,.18,147,1186)
    scatter(.16,.86,14,.23,.19,'oak',179)
    knock(.938,'pad',134,.51,.26,1,.2)
    for b,p,f in [(1.139,-.51,192),(1.682,.19,154),(2.277,.5,128)]:
        cloth(b,.491,.24,p,301,1241)
        strain(b+.05,.185,f,.18,p,1.24,'grit',67)
        knock(b+.16,'lead',f,.54,p,.96,.37)
        knock(b+.21,'slab',f*2,.21,p,.65,.29)
        rope(b+.22,.221,f*1.7,.11,p,1.18)
    finish(-21.4,.18,1.02)

    begin('bear-spares',2.6)
    mass(0,.67,63,.86,-.56,.94)
    knock(.012,'pad',149,.34,-.6,.87,.09)
    cloth(0,.41,.31,-.64,231,1527,(0,.98,.27,.76,1,0))
    scatter(.044,.236,6,.14,-.49,'slab',412)
    cloth(1,.523,.24,(0,-.37,1,.31),291,1698)
    rope(1.112,.359,274,.148,.12,.86)
    strain(1.132,.364,197,.1,.28,.87)
    cloth(1.729,.26,.072,.45,511,2409)
    knock(1.9,'oak',236,.26,.46,.84,.23)
    knock(1.902,'bowl',439,.116,.42,.76,.12)
    finish(-21,.21,1.19)

def stillness():
    for j in range(1,5):
        begin('bear-shifts'+str(j),2)
        p=U(-.56,.56)
        cloth(0,.67,.19,p,257,1670)
        if j==1:
            strain(0,.63,176,.27,p,.76)
            knock(.38,'oak',151,.51,p,1.09,.48)
            scatter(.44,.51,8,.24,p)
        elif j==2:
            strain(0,.34,258,.21,p,.79,'grit')
            for b,g in [(.213,.39),(.426,.24),(.565,.13),(.657,.073)]:
                knock(b,'bowl',481,g,p,.69,.31)
                knock(b,'oak',262,.64*g,p,.48,.33)
        elif j==3:
            rope(0,.41,203,.31,p,1.41)
            strain(.34,.55,303,.16,-p,.73,'twine',87)
            cloth(.557,.68,.16,-p,460,1960)
        else:
            strain(0,.52,141,.32,p,.64,'grit',77)
            knock(.489,'lead',101,.61,p,1.23,.37)
            mass(.495,.36,66,.81,p,.74)
            scatter(.56,.513,6,.21,p,'lead',203)
        cloth(.826,.83,.063,-p,292,1192)
        knock(1.23+U(-.18,.13),'oak',203,.107,-p,.77,.28)
        finish(-28.5,.23,1.04)

def collapse():
    begin('bear-sinks',1.7)
    for p in [-.52,.52]:
        cloth(0,.853,.22,p,211,1354)
        rope(.11+.11*p,.49,231+74*p,.151,p,1.29)
    rush_end=(0,.13,.71,1,1,.01)
    cloth(.657,.313,.52,0,128,938,rush_end)
    mass(.9,1.66,52,1.23,0,.29)
    knock(.902,'slab',167,1.34,.24,1.26,.78)
    for j in range(27):
        u=j/27
        p=.85-1.69*u
        near=np.exp(-((u-.56)/.25)**2)
        knock(.951+u*.52,'slab',U(275,719),.19+.4*near,p,.47,.78)
        if j%3==0: knock(.95+u*.52,'oak',135,.41,p,.49,.77)
    finish(-15.4,.18,.82,stop=1.5,tail=.026)

    begin('floor-goes',3)
    mass(0,1.31,46,1.57,0,.31)
    for p in [-.61,.53]:
        strain(0,.714,123,.42,p,.54,'wood',42)
        scatter(0,.42,18,.51,p,'oak',192)
        cloth(.093,1.35,.45,(0,0,1,p),45,571,(0,.13,.48,.68,.91,1,1,.17))
        cloth(.17,1.33,.23,(0,-p,1,p),463,2762)
    for i in range(10):
        p=U(-.88,.88)
        b=.088+.104*i
        strain(b,.292,U(149,441),.24,(0,p,1,-.4*p),.54,'grit',132)
        scatter(b,.243,7,.36,p,'slab',326)
    mass(1.5,2.31,43,2.23,0,.94)
    for p in [-.55,.61]:
        mass(1.54,.82,68,1.48,p,.77)
        scatter(1.51,.603,21,.53,p,'slab',172)
        scatter(1.57,.54,17,.4,p,'oak',203)
        cloth(1.62,1.37,.185,p,389,2791,(0,.94,.36,.37,1,0))
    scatter(1.93,.872,37,.13,0,'slab',611)
    finish(-14.5,.28,1.53)

    begin('bear-falls',7)
    for j,b in enumerate([0,.19,.361,.536,.65,.741,.833]):
        p=U(-.56,.56)
        rope(b,.207,401-j*27,.49,p,.54)
        knock(b+.077,'oak',U(189,324),.53,p,.51,.81)
    for j in range(12):
        b=.452+.234*j
        p=U(-.72,.72)
        g=.33+.061*j
        strain(b,.584,172+U(-53,87),g*.36,p,.63,'grit',78)
        cloth(b,.689,g*.36,p,99,1052)
        scatter(b,.52,11,.52*g,p,'oak',218)
        scatter(b+.061,.516,8,.44*g,p,'lead',132)
        mass(b+.3,g,53,.96,p,.68)
        if j%3==2: knock(b+.08,'bowl',U(357,552),.18*g,p,.58,.58)
    burden(3.384,.86,-.39,.42)
    knock(3.832,'oak',188,.55,.37,.81,.48)
    knock(4.023,'lead',134,.54,.49,.64,.34)
    cloth(4.071,.319,.145,-.05,213,1346)
    # Print the vault return before closing the gate on the final two seconds.
    hall(.188,1.07)
    buf[:]*=ramp((4.4-clock(dur))/.109)[:,None]
    mass(6.4,.25,76,.58,0,.89)
    knock(6.407,'pad',146,.19,0,.64,.17)
    cloth(6.402,.38,.157,.08,203,1290,(0,.86,.24,1,1,0))
    finish(-15.9,0,tail=.091)

    begin('scale-greater',9)
    # Very low stresses shared by the axle and the buildings. Their partials
    # gradually move together by a whole tone and lock on D.
    t=clock(8.85)
    for j in range(6):
        p=U(-.85,.85)
        freq=32.7032*[1,2,3,4,6,9][j]
        ph=TAU/SR*np.cumsum(freq*2**(ramp((t-.7)/5.8)/6)*(1+.002*drift(t,4)))
        pressure=curve(t,0,.42,1,.76,2.7,.51,4.83,.91,6.3,1,7.34,.25,8.8,0)
        x=np.sin(ph+U(0,TAU))+.28*np.sin(2.01*ph)+.15*np.sin(3.03*ph)
        put(0,x*edge(t,.013,.1)*pressure*(1+.18*drift(t,6)),.45/(1+j*.31),p)
    for j in range(7):
        p=(-1)**j*.54
        b=j*.827
        strain(b,1.81,102+U(-24,45),.26,p,1.23,'wood',24+j*3)
        cloth(b,1.91,.194,p,68,783)
        mass(b,.47,43,1.87,p,.69)
    for i in range(18):
        b=.293+i*.324+.106*np.sin(i*.54)
        p=(-1)**i*.64
        f=U(123,194)
        knock(b,'link',f,.52,p,1.78,.38)
        knock(b+.073,'lead',f*.78,.37,p,1.35,.29)
        scatter(b+.037,.181,4,.153,p,'link',316)
    for b in [1.743,2.636,3.81,5.12,5.92,6.762,7.312]:
        p=U(-.93,.93)
        knock(b,'oak',216,.2,p,1.37,.21)
        scatter(b+.018,.406,9,.096,p,'bowl',575,.21)
    mass(6.593,1.29,49,1.96,0,.72)
    knock(6.636,'lead',109,.86,0,2.41,.26)
    knock(6.681,'link',146.83,.39,.36,3.48,.21)
    finish(-15.4,.34,2.27,tail=.36)

    begin('air-old',12,True)
    t=clock(12)
    for p in [-.8,.8,0]:
        for lo,hi,g in [(37,147,.57),(123,458,.36),(369,1163,.116),(1360,5332,.042)]:
            # Circular excitation and circular modulation for a stationary loop.
            x=noise(t,lo,hi,1,periodic=True)
            a=.86+.14*np.sin(TAU*(t/12+U(0,1)))+.072*np.sin(TAU*(t/4+U(0,1)))
            put(0,x*a,g,p)
    for f in [73.42,109.95,146.83,219.8,293.66]:
        x=noise(t,f-3,f+3,periodic=True)
        x=unit(filt(x,lambda bins:np.exp(-.5*((bins-f)/2.1)**2),True))
        put(0,x,.18,U(-.46,.46))
    for b in [.99,5.14,8.76]:
        cloth(b,2.4,.064,U(-.74,.74),607,3311,(0,0,.5,1,1,0))
    finish(-36.5,.18,1.94)

# Score ----------------------------------------------------------------------
def hz(note):
    return 440*2**((note-69)/12)

def piano(b,note,hold,v,p=0,solo=False):
    # Felt hammer, two slightly mistuned strings with a slow transfer between
    # the two polarisations. Upper modes die before the speaking length does.
    f=hz(note)
    t=clock(hold+1.27)
    wire=.000126+.000041*(f/294)**2
    x=np.zeros(len(t))
    for m in range(1,18):
        freq=f*m*np.sqrt((1+m*m*wire)/(1+wire))
        if freq>9700:break
        w=2*np.pi*freq
        amp=(np.sin(.121*np.pi*m)/m**1.56)*np.exp(-m*(.13-.057*v))
        amp*=1+.29*np.exp(-((freq-495)/129)**2)+.16*np.sin(freq*.042)
        phi=w*(t+.00012*(1-np.exp(-28*t)))+U(-.26,.26)
        release=.56+.062*m**1.35+.29*f/300
        s=np.sin(phi)+.62*np.sin(phi+w*t*.00118)+.23*np.sin(phi-w*t*.00079)
        x+=amp*s*(.68*np.exp(-t*release)+.32*np.exp(-t*release*.48))
    x*=edge(t,.005+.004/(v+.4),.24)
    x*=np.exp(-np.maximum(0,t-hold)*(4.1 if solo else 5.36))
    if solo:
        # Bridge admittance. A short cloud of overlapping wood modes colours
        # the hammer attack and lingers after the damper touches the strings.
        k=clock(.214)
        response=0
        for m in range(22):
            frequency=92*1.175**m
            response+=np.exp(-k*(25+.028*frequency))*np.sin(TAU*k*frequency+.3*m)
        n=grid(len(x)+len(k))
        echo=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(response,n),n)[:len(x)]
        x+=unit(echo)*.127*rms(x)
    put(b,x,v,p)
    # Hammer cushion, key and damper motion from the same instrument.
    k=clock(.184)
    hit=noise(k,188,1460,.63)+.34*noise(k,1030,4480)
    put(b,hit*edge(k,.002,.04)*np.exp(-k*41),v*.062,p)
    knock(b+.001,'pad',124+note*.54,v*.079,p,.69,.13)
    if solo:
        knock(b+hold,'pad',186,v*.027,p,.47,.13)

def bow(b,note,d,v,p,attack=.38,fall=.56,slide=0,bright=1,early=0):
    # A bowed string is a train of rounded releases. Bow speed and bridge
    # pressure wander independently, with a small delay before vibrato starts.
    t=clock(d+fall)
    f=hz(note)
    stress=drift(t,5.9)
    trem=np.sin(TAU*U(4.36,5.14)*t+.46*stress)*ramp((t-.14)/.42)
    cents=2.7*drift(t,3)+.95*drift(t,41)+(4.6 if note>47 else 2.9)*trem
    cents+=slide*(1-ramp(t/(attack+.13)))
    ph=np.cumsum(TAU*f/SR*2**(cents/1200))+U(0,TAU)
    x=0
    for m in range(1,min(25,int(5500/f)+1)):
        freq=f*m
        body=.78+.46*np.exp(-((freq-204)/69)**2)+.18*np.cos(freq*.043)
        amp=body*m**(-1.05)*np.exp(-freq/(1520*bright))
        flutter=drift(t,13)*.087
        x+=amp*np.sin(m*ph+U(-2,2)+flutter*m**.41)*(1+flutter+.023*m**.62*stress)
    x+=noise(t,440,3340,.91)*.026*bright+noise(t,91,557,.6)*.044
    x*=edge(t,attack,fall)*(1+.059*stress+.038*trem)
    # Shortening the generated string itself would change the sequence of
    # bow fluctuations and cancel part of the sound in a phase transition.
    if early:x*=ramp((d+fall-early-t)/fall)
    put(b,x,v,p)

def bass_stroke(b,note,v,deep):
    # The last count of each bar carries the weight, just ahead of the bow.
    t=clock(2.52)
    f=hz(note)
    a=TAU*f*(t+.007*(1-np.exp(-t*18)))
    y=np.sin(a)+.55*np.sin(2*a+.27)+.31*np.sin(3*a+.04)+.15*np.sin(4*a)
    put(b,y*edge(t,.021,.42)*np.exp(-t*(1.89-.47*deep)),v)
    knock(b,'oak',f*2.05,v*.38,-.17,1.94,.14)
    mass(b,v*.62,56-6*deep,1.69,0,.82)

# Three turns of one four-bar song. The passing third in bar 7 is lowered.
# (time in quarter notes, key number, time until damping, weight).
tune=[(0,57,.96,.79),(1,62,1.54,1),(2.5,64,.51,.66),(3,65,2.33,1.12),
      (5.5,60,1,.79),(6.5,57,.49,.68),(7,55,1.94,.96),(9,59,.74,.72),
      (9.75,62,1.27,.88),(11,64,1.39,1),(12.5,57,.5,.58),(13,62,2.18,.94)]
# bass, inner voice, upper voice. Dm9 F/C G6/B Dm/A | Bbmaj7 F/A Gm6 Dm/F |
# Dm9 C6 G6/B Dm/A. The harmonic changes anticipate the downbeat by one beat.
chords=[(38,45,53),(36,45,53),(35,43,52),(33,41,50),
        (34,41,50),(33,41,48),(31,46,52),(29,45,50),
        (38,45,53),(36,43,52),(35,43,50),(33,41,50)]

def score(part):
    global rng
    begin('bear'+str(part),48,True)
    for i,(root,inside,top) in enumerate(chords):
        b=4*i-1
        accent=[1,.88,.94,.8,1,.87,1.04,.79,1.1,.93,.94,.85][i]
        # Shared players keep their phase in a mid-bar crossfade.
        rng=np.random.default_rng([seed,92,i])
        space=1.04 if part==3 else 0
        bow(b-.084,root,3.87,.72*accent,-.06,.319,.61,-26,.73,early=space)
        bow(b+.037,inside,3.68,.35,.31,.55,.7,13,.79,early=space)
        bow(b+.169,top,3.32,.32,-.39,.73,.93,-18,.73,early=space)
        # A loose string on the other side of the bridge.
        bow(b+.043,root+.074,3.33,.31,.19,.58,.81,28,.62,early=space)
        if part==3:
            piano(b+.062,root+12,2.41,1.07*accent,-.18)
            bow(b-.32,root,2.24,.52,-.14,.73,1.06,41,.55)
            if i in (1,4,6,10):
                strain(b-.397,.71,138,.043,.42,.74,'wood',32)
            continue
        rng=np.random.default_rng([seed,93,i])
        drive=1.21 if i!=11 else 1.58
        bass_stroke(b,root,accent*(.94 if part==1 else drive),part-1)
        # A late, quiet foot on two, then loose articles on the uphill beats.
        knock(b+.027,'pad',96,.31,.11,2.3,.38)
        knock(b+1.996,'pad',119,.223,-.16,1.97,.23)
        mass(b+2.007,.277,72,1.23,-.13,.79)
        if part==1:
            cloth(b+3.316,.619,.051,.37,405,2461,(0,0,.83,1,1,.4))
            knock(b+3.522,'oak',177,.127,.32,.95,.22)
            piano(b+2.493,inside+12,1.11,.32,.34)
            if i%4 in (1,3):
                piano(b+3.232,top+12,.68,.213,.41)
        else:
            strain(b-.466,.582,137,.078,-.36,.59,'wood',37)
            bow(b-.134,root,2.96,.58,-.12,.3,1.1,35,.54)
            knock(b+.178,'lead',126,.21,.29,1.66,.22)
        # High sustained bow pushes down through the tune.
        bow(b-.22,top+12,3.05,.165 if part==1 else .102,.46,.98,1.24,22,.81)
    for phrase in range(3):
        for j,(b,key,hold,v) in enumerate(tune):
            if part==3 and (j>=2 or phrase==1):continue
            if part==2 and j not in [[0,1,3,6,8,9],[0,2,3,5,6,11],[1,3,4,6,9,10]][phrase]:continue
            # Leave a gap even in the first fight. Save the whole song for the end.
            if part==1 and j==(7 if phrase==1 else 11):continue
            rng=np.random.default_rng([seed,96,phrase,j])
            if phrase==1 and key==59:key=58
            at=b+16*phrase+U(-.019,.021)+(.018 if j in [1,3,6,9] else 0)
            amp=v*[1,.94,1.04][phrase]
            piano(at,key,hold,amp*[1.06,.98,.58][part-1],-.12)
            if part==1:
                bow(at-.068,key-12,hold*.84,.323*amp,.09,.144,.33,-24,.91)
    # A tiny anticipatory lift into the fourth beat, then let the bow sag.
    beat=clock(dur)%4
    bow_level=curve(beat,0,0,1.35,-.6,2.32,-1.4,2.81,.15,3.04,1.31,3.52,.91,4,0)
    if part==2:
        bow_level+=curve(clock(dur),42.66,0,43.02,1.88,43.57,1.52,44.16,0)
    if part!=3:buf[:]*=db(bow_level)[:,None]
    finish(-18,.236,2.23)

def ending():
    begin('bear-end',16)
    for (b,k,hold,v),rubato in zip(tune,[0,.033,.02,.082,.013,.037,.107,.016,.02,.119,.149,.175]):
        piano(b+rubato,k,hold,v,(k-60)*.023,True)
    finish(-18,.184,1.82,tail=.73)

def music():
    meta={}
    for part in [1,2,3,4]:
        if part<4: score(part)
        else: ending()
        meta[title]=dict(bpm=60,beats_per_bar=4,bars=dur//4,seconds=dur,loop=cycle)
    (DEST/'music.json').write_text(json.dumps(meta,indent=2)+'\n')

if __name__=='__main__':
    music()
    warnings()
    gait()
    impacts()
    kindness()
    stillness()
    collapse()
