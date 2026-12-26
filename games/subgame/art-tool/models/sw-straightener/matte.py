"""The Straightener, dry ink pass. Coordinates in the accepted 1024 atlas.
The painter is deliberately independent of the Blender geometry/export steps.
"""
from pathlib import Path
import io
import numpy as np
from PIL import Image
from ink import noise, lerp, gauss, sat, band, smooth

def between(x,a,b,f=1):
    return sat((x-a)/f+.5)*sat((b-x)/f+.5)

class Ground:
    def __init__(self, original):
        self.orig = np.asarray(Image.open(io.BytesIO(original)).convert('RGB'))
        self.rgb = self.orig.copy()
        self.change = np.zeros((1024,1024),bool)

    def area(self, left, top, width, height, seed, pad=4, scale=2):
        x0,x1 = max(0,left-pad),min(1024,left+width+pad)
        y0,y1 = max(0,top-pad),min(1024,top+height+pad)
        self.rows = np.s_[y0:y1,x0:x1]
        self.scale = scale
        y,x = (np.mgrid[y0*scale:y1*scale,x0*scale:x1*scale]+.5)/scale
        self.x,self.y = x-left,y
        self.orig_l = self.orig[y.astype(int),x.astype(int),1].astype(float)
        self.seed = seed
        # Clouded ink and a faint dragged tooth, with larger rough flat brush marks.
        self.fleck = noise(x,y,1.15,1.23,seed+11)
        self.wash = noise(x-.13*y,y,16,36,seed+12)
        self.tooth = noise(x+.11*y,y,2.7,7,seed+13)*.7 + self.fleck*.37
        self.tip = noise(x,y,6,11,seed+14)*.68 + self.tooth*.64
        self.dye = self.wash*5 + self.tip*4.6 + noise(x+.06*y,y,6,19,seed+15)*3.5
        self.drag = noise(.88*x-.47*y,.47*x+.88*y,12,3.6,seed+25)
        self.ink = np.zeros_like(x)+55
        return self.x, y

    def finish(self):
        # A restrained warm carbon black like the original atlas.
        c = self.ink+self.fleck
        c += self.drag*2.3 + sat(2*(self.drag-1.01))*3
        rgb = np.stack([c*1.019+1.65,c,c*.968-1.5],axis=-1)
        h,w = self.change[self.rows].shape
        self.rgb[self.rows] = np.clip(rgb.reshape(h,self.scale,w,self.scale,3).mean((1,3))+.5,5,252).astype(np.uint8)
        self.change[self.rows] = True

    def glaze(self, coverage, value, flow=1.):
        self.ink += (value-self.ink)*sat(coverage*flow)

    def brush(self, start, end, width, toe, tone, opacity=.8, dry=1.1):
        # One sloped chisel stroke. Work only in its bounding box.
        a,b = start
        c,d = end
        l = (width+toe)*.55+4
        xs = self.x[0].searchsorted([min(a,c)-l,max(a,c)+l])
        ys = self.y[:,0].searchsorted([min(b,d)-l,max(b,d)+l])
        sl = np.s_[ys[0]:ys[1],xs[0]:xs[1]]
        x = self.x[sl]-a
        y = self.y[sl]-b
        u,v = c-a,d-b
        length = np.hypot(u,v)
        t = (x*u+y*v)/length
        across = (x*v-y*u)/length
        edge = self.tip[sl]*dry
        half = .5*lerp(width,toe,sat(t/length))
        along = t + across*.31
        mask = sat(.56+(.5+edge*.8+half-abs(across))*.82)*sat(.48+(np.minimum(along,length-along)+edge*2)*.63)
        view = self.ink[sl]
        view += (tone+self.dye[sl]*.74-view)*mask*opacity

    def load(self, base, slope):
        self.ink[:] = base+self.dye
        rng = np.random.default_rng(self.seed*3)
        x,y = self.x,self.y
        for _ in range(round(x.size/self.scale**2/770)):
            a = rng.uniform(x.min(),x.max())
            b = rng.uniform(y.min()-35,y.max())
            h,w = rng.uniform(16,79),rng.uniform(7,24)
            drift = rng.uniform(-.17,.11)+slope
            self.brush((a,b),(a+h*drift,b+h),w,w*rng.uniform(.07,.89),
                       rng.choice((24,33,88,99)),rng.uniform(.08,.235),1.85)
        # Skims of a second, wider brush, lightly crossing the underpainting.
        for _ in range(round(x.size/self.scale**2/1110)):
            a = rng.uniform(x.min(),x.max())
            b = rng.uniform(y.min()-20,y.max())
            h,w = rng.uniform(11,33),rng.uniform(7,19)
            self.brush((a,b),(a+rng.uniform(-28,19),b+h),w,w*.32,
                       rng.choice((19,107)),rng.uniform(.06,.17),1.68)

    def wear(self, inward, along, width, spans, strength, seed):
        # Broken passes of dirty paper on physical edges. At most one side of
        # the edge is painted. 'width' is measured in local texels.
        deck = np.zeros_like(inward)
        for a,b in spans:
            # Ragged, tapered end to the stroke, one heavier load at the start.
            q = along+1.42*self.tip + 2.6*inward/width
            deck = np.maximum(deck,between(q,a,b,4.1)*(.94-.27*sat((q-a)/(b-a))))
        rag = noise(along,inward,5.3,3.3,seed)+.48*self.tooth
        bristle = noise(along,inward,2.1,1.1,seed+100)
        k = inward/width
        cut = sat((1.14-k+.185*rag+.15*bristle)*2.25)
        dry = sat(.88+.35*rag+.31*bristle+.11*self.fleck)
        self.glaze(deck*sat(1.4-k+.13*rag),118+self.dye,.6)
        self.glaze(deck*dry*cut,211+8*self.wash+9*bristle,strength)

    def metal(self, x,y,r):
        # Retain the old hand-painted metal within its contact shadow.
        d = np.hypot(x,y)
        self.glaze(gauss(np.hypot(x-.8,y-1.4),r*1.12),17,.89)
        self.glaze(sat(r+1.7-d),self.orig_l)

    def coat(self):
        x,y = self.area(224,6,444,272,139)
        u = x-222
        a = abs(u)
        side = np.sign(u)
        # The two broad front planes, darker darts, ink beneath the arms.
        j = a+.72*self.tip
        base = np.interp(j,[0,8,28,46,52,58,68,81,96,111,127,141,154,162,173,197,209,222],
                            [54,65,70,67,55,42,51,48,41,46,47,38,51,45,62,68,49,37])
        light = np.interp(j,[0,10,36,77,121,161,188,222],[0,8,7,5,2,4,8,0])
        base += -side*light+12*gauss(y-43,33)-10*gauss(y-252,35)-9*gauss(a-114,40)*gauss(y-100,32)
        self.load(base,.028)
        # Diagonal pulls from the high, squared armscye and the low waist.
        for s in (-1,1):
            def mark(a,b,c,d,w,toe,v,op=.8,dry=1.1):
                self.brush((222+s*a,b),(222+s*c,d),w,toe,v,op,dry)
            light = 4-4*s
            mark(13,43,34,98,12,2,39,.61)
            mark(43,54,12,128,20,1,78+light,.57,2)
            mark(64,42,27,138,12,1,82+light,.54,1.8)
            mark(65,45,53,111,11,3,36,.65)
            mark(70,49,64,90,5,1,28,.71)
            mark(72,91,40,163,17,1,35,.67)
            mark(72,86,52,114,10,1,24)
            mark(68,82,44,132,6,1,73+light,.77)
            mark(58,105,64,164,6,2,40,.59)
            mark(42,157,51,117,8,1,77+light,.52)
            mark(56,138,36,237,8,2,33,.75)
            mark(61,145,39,225,7,1,76,.47)
            mark(83,99,99,151,13,2,28,.76)
            mark(74,95,72,179,8,1,34,.83)
            mark(119,90,131,188,18,5,33,.58)
            mark(130,101,149,145,9,2,27,.59)
            mark(78,255,67,174,16,3,44,.63)
            mark(44,263,61,194,10,2,28,.71)
            mark(30,266,40,198,11,2,71+light,.62)
            mark(35,269,45,217,4,1,32,.59)
            mark(16,268,23,156,7,1,75+light,.46,2.5)
            # Dyed-in shadow under the stone, raised back yoke, two knife darts.
            mark(165,42,199,154,20,4,80+light,.54)
            mark(169,60,194,114,9,1,83,.57)
            mark(151,48,165,181,12,2,36,.68)
            mark(150,86,181,144,11,1,29,.68)
            mark(149,89,168,116,4,1,21,.79)
            mark(156,102,169,181,7,2,65+light,.59)
            mark(182,263,165,160,15,2,38,.57)
            mark(191,253,174,164,13,2,74+light,.56)
            mark(201,241,208,116,12,2,34,.76)
            mark(184,179,195,107,13,1,81,.44,2)
            mark(151,256,156,160,8,2,33,.74)
            mark(133,124,151,200,10,4,58,.73)
        # Overlocked shoulder seam casting a soft ink shadow on the chest.
        seam = np.interp(a,[0,14,52,75,140,167,204,222],[50,52,45,43,43,51,59,59])
        d = y-seam+.46*self.tooth
        self.glaze(sat(-d*.45),53+self.dye-side*6,.82)
        self.glaze(gauss(d,1.6),23,.73)
        self.glaze(band(d+2.3,.59),79+self.dye,.61)
        self.glaze((y<39),87+self.dye-.42*(39-y)-6*side)
        self.glaze(gauss(y-30,4.6),34+self.dye,.84)
        # Stiff raised collar.
        self.glaze(y<28, np.interp(a,[0,23,62,106,164,222],[39,54,67,58,51,36])+self.dye-.8*side)
        self.glaze(band(y-25,1.2),21,.88)
        self.glaze(band(y-23,.65),81,.63)
        self.wear(y-6,u,3.65,[(-220,-165),(-154,-143),(-130,-91),(-69,-29),(-24,-8),
                                (4,16),(39,78),(84,93),(121,158),(181,211)],.87,75)
        # The neckline above exposed front and back trapezius, stopping at each sleeve.
        self.wear(np.where(y<39,(39-y)*2.9,y-39),u,4.3,[(-199,-164),(-159,-147),(-73,-55),(-51,-18),
                                      (20,37),(47,77),(148,176),(189,199)],.73,129)
        # Placket, waist and a single uninterrupted row of small pale buttons.
        self.glaze(gauss(u-2,4),27,.84)
        self.glaze(between(u,-6,1),45+self.dye,.61)
        self.glaze(band(u-1.8,1.14),17,.94)
        self.glaze(band(u+5.6,.86),30,.74)
        self.glaze(band(u+4.1,.59)*(np.sin(y*1.56)>0),91,.63)
        self.glaze(gauss(y-277,1.55),26,.43)
        for by in range(37,277,21):
            self.metal(u,y-by,3.1)
        self.metal(.88*(u-34),1.14*(y-72),13.1)
        # Preserve the chain and pin right down to the top of the plumb line.
        line = np.minimum(abs(y-8-(u+30)*.2)+(u>20)*32,abs(y-18+(u-20)*10/36)+(u<20)*32)
        self.glaze(between(u,-30,56)*sat(1.95-line)*sat((self.orig_l-62)*.026),self.orig_l)
        self.metal(u-20,y-18,2.6)
        self.finish()

    def tails(self,s):
        left = 224 if s<0 else 451
        x,y = self.area(left,288,217,374,343+s)
        t = sat((y-288)/372)
        # Plane changes are tied to the sewn pleats, with the darkest ink caught
        # in the return. No light pickup along the long vertical edges.
        u = x + self.tip*.57 + self.wash*.77
        plane = np.interp(u,[0,6,16,24,36,49,54,67,73,86,91,97,108,116,127,136,145,151,162,173,181,193,201,206,217],
                           [54,67,63,70,74,58,48,64,68,42,34,51,69,56,38,61,67,52,41,63,72,69,50,62,59])
        shade = np.interp(u,[0,37,88,116,153,190,217],[8,7,-1,5,2,7,2])
        base = plane-s*shade + 8*t - 10*gauss(y-298,34)
        self.load(base,-.015)
        for a,b,c,d,w,f,tone,m in [
            (7,295,19,386,10,2,81,.43),(16,292,24,441,14,2,39,.57),
            (22,344,12,582,13,4,78,.55),(38,296,30,421,17,3,86,.48),
            (50,295,31,464,10,1,30,.71),(58,301,69,390,13,3,44,.65),
            (54,360,43,546,11,2,35,.67),(46,380,30,564,12,3,86,.5),
            (69,328,60,509,14,5,74,.63),(82,289,89,442,25,2,34,.52),
            (79,306,67,394,8,3,76,.57),(91,528,96,330,10,4,28,.64),
            (116,289,109,431,28,4,70,.46),(134,301,129,459,9,2,32,.59),
            (148,295,139,457,12,2,65,.51),(162,299,155,491,15,2,35,.76),
            (171,320,177,465,11,3,78,.51),(189,322,170,492,13,5,77,.48),
            (211,285,211,418,31,9,31,.83),(202,329,196,482,9,3,36,.64),
            (10,631,13,421,12,2,69,.45),(16,582,31,410,8,2,49,.64),
            (35,651,34,498,26,3,83,.58),(52,647,51,476,16,5,39,.66),
            (63,604,75,468,12,4,80,.64),(70,655,79,503,11,1,83,.48),
            (89,640,89,447,9,2,30,.73),(107,633,109,476,20,2,72,.58),
            (122,639,120,403,9,3,41,.54),(143,614,140,455,21,4,77,.62),
            (161,650,165,437,13,1,34,.68),(186,590,178,455,20,3,79,.62),
            (189,655,197,459,17,2,78,.56),(203,649,204,476,11,4,37,.69),
            (212,519,216,380,12,3,46,.64)]:
            self.brush((a,b),(c+s*2,d+11*s),w,f,tone-3*s,m,1.9)
        # Broad passages of lifted ink over the exposed planes, shade falling
        # across the returns. Break the rhythm at the two back corners.
        self.glaze(sat((y-545+x*.29+self.tip*8)/96)*gauss(x-190,26),73+self.dye,.47)
        self.glaze(sat((435-y-x*.1+self.tip*14)/71)*gauss(x-151,32),50+self.dye,.65)
        self.glaze(gauss(x-102,32)*gauss(y-505,67),65+self.dye,.37)
        self.glaze(gauss(x-55,14)*gauss(y-440,34),62+self.dye,.47)
        self.brush((6,597),(19,363+28*s),9,1,47,.64)
        self.brush((3,641),(6,359),4,3,39,.67,.5)
        self.brush((17,590),(39,494),10,1,83,.55)
        self.brush((213,621),(204,481),14,1,73,.62)
        self.brush((206,634),(216,481),7,1,44,.61)
        self.brush((206,462),(211,351),11,5,75,.5)
        # Irregular pressed-in dark channels rather than outlined pleat edges.
        for a,w,start,deep in [(18,2,359,.42),(54,3.1,323,.55),(90,4.4,308,.69),
                               (127,2.9,372,.45),(163,2.7,348,.52),(199,2.4,309,.54)]:
            k = smooth((y-start)/120)
            dist = x-a+self.tip*.36+1.7*(1-t)
            self.glaze(gauss(dist,w*(.6+k*.45)),23+self.dye*.65,deep*k)
        self.glaze(gauss(x-1,1.2),19,.97)
        self.glaze(band(x-4.8,.56)*(np.sin(y*1.56)>.15),99,.48)
        self.glaze(gauss(x-215.6,1.7),34,.82)
        self.glaze(gauss(y-288,1.5),26,.55)
        # Low, subdued hem facings. Light only touches some exposed turns.
        self.glaze(gauss(y-637+self.tooth,1.5),34,.69)
        self.glaze(sat((y-638)/6),60+self.dye*1.23,.46)
        self.glaze(band(y-641,.8)*(np.sin(x*1.53)>.22),95,.37)
        spans = [(-6,28),(36,44),(66,87),(96,125),(140,149),(152,191),(209,213)] if s<0 else [(-2,15),(23,37),(49,79),(85,95),(106,133),(139,170),(181,187),(194,222)]
        edge = 660-y
        self.glaze(sat((20-edge+self.tip*2)*.075),91+self.dye,.41)
        self.wear(edge,x,13.3,spans,.67,121+s)
        self.glaze(y>660,59+self.dye,.63)
        for by in [298,319,340]:
            self.metal(s*x,y-by,3.28)
        self.finish()
        # Lining stays a full step darker to separate the legs from the vent.
        x,y = self.area(left,670,217,135,213+s)
        self.load(np.interp(x,[0,18,46,76,134,173,217],[42,34,27,33,31,27,40])-10*sat((y-670)/110),.01)
        self.glaze((y<674),46+self.dye,.72)
        self.finish()

    def sleeve(self,s):
        x,y = self.area(678 if s<0 else 854,682,164,333,625+s)
        u = x+self.tip*.8
        base = np.interp(u,[0,19,34,44,64,82,94,110,125,141,164],
                         [33,40,56,64,74,78,69,64,55,42,33])
        base += 9*gauss(y-719,22)-13*gauss(y-850,24)-6*gauss(y-947,25)-4*s
        self.load(base,.046*s)
        # Two main sleeve faces, their change of direction clear in profile.
        self.glaze(gauss(u-93,9),53+self.dye,.63)
        self.glaze(gauss(u-57,7),56+self.dye,.54)
        # Sloped faces of the cap and the great flat planes of the sleeve.
        for a,b,c,d,w,f,v,op in [
            (5,688,17,778,16,4,25,.62),(32,689,12,754,13,6,22,.73),
            (44,688,28,750,7,2,30,.68),(53,714,33,798,12,1,45,.79),
            (54,699,66,751,7,2,70,.58),(70,720,42,810,19,3,87,.56),
            (82,718,70,822,19,4,77,.53),(100,713,122,787,17,1,51,.61),
            (115,697,128,748,9,2,39,.78),(144,683,129,759,15,3,28,.86),
            (117,729,106,814,16,3,75,.6),(148,704,150,817,19,3,29,.72),
            (129,745,124,822,10,1,36,.66),(21,829,32,770,21,1,39,.61),
            (58,829,77,757,8,1,50,.57),(81,823,93,748,21,2,85,.6),
            (102,831,98,775,12,2,58,.6),
            (10,849,28,941,24,3,31,.72),(45,872,37,924,15,4,77,.54),
            (40,869,49,926,11,2,39,.65),(54,878,68,937,14,1,78,.64),
            (70,860,82,927,13,3,87,.52),(103,874,86,943,19,2,61,.51),
            (112,880,124,937,13,2,75,.59),(137,882,134,924,10,3,37,.74),
            (157,866,137,941,15,4,36,.68),(115,932,93,889,14,1,41,.55)]:
            self.brush((a,b),(c+4*s,d+6*s),w,f,v-3*s,op,1.6)
        self.brush((92,723),(101,811),12,1,44,.58)
        self.brush((84,734),(54,808),13,4,64,.61)
        self.brush((64,807),(78,750),15,4,86,.57)
        self.brush((106,798),(104,741),11,5,87,.56)
        self.brush((40,749),(24,785),8,1,31,.69)
        self.brush((119,809),(136,764),8,1,39,.63)
        self.brush((54,818),(21,806),11,1,38,.67)
        self.brush((80,889),(59,910),9,2,66,.81)
        self.brush((17,932),(21,884),13,5,64,.63)
        self.brush((123,923),(142,883),16,5,71,.65)
        # A restrained grouping at the folding joint. Overhang, then ink
        # in the valley. Don't stripe the entire circumference.
        def fold(a,b,c,d,w,top):
            self.brush((a,b-w*.58),(c,d-2),w*.88,2,top,.66,1.3)
            self.brush((a,b),(c,d),w,1.2,27,.76,1.05)
        fold(25,817,66,835,14,65)
        fold(47,840,88,824,8,81)
        fold(17,856,73,841,12,52)
        fold(27,856,82,872,9,73)
        fold(139,817,91,838,12,65)
        fold(116,839,145,853,13,58)
        fold(106,859,147,842,10,71)
        fold(119,874,151,862,9,62)
        fold(46,939,75,916,9,71)
        fold(142,927,106,944,6,66)
        # Convex shoulder ridge, never the longitudinal sleeve seam.
        cap = sat((y-683)/32)
        p = 55.12+cap*1.55
        self.wear(abs(x-p)+(p-x).clip(0)*.77+np.maximum(0,y-714)*1.5,y,2.6,[(676,689),(691,707)],.63,671+s)
        self.wear(abs(x-(164-p))+(x-164+p).clip(0)*.77+np.maximum(0,y-714)*1.5,y,2.6,[(680,693),(699,710)],.59,677+s)
        self.wear(abs((y-715)*np.where(y>715,3.15,.68)),x,4.8,
                  [(61,80),(84,96)] if s<0 else [(58,70),(79,101)],.76,669+s)
        # The cap UV chart narrows nearly tenfold at the armhole. Limit
        # the scuff to the short outer edge in the stretched corner triangles.
        margin = np.minimum(x,164-x)-54.7
        taper = sat((margin+1.2)/2.45)*sat((717-y)/1.65)
        over = np.maximum(self.ink-91,0)
        self.ink -= over*(1-taper)
        # Light still reaches around the crook of the staff arm.
        self.glaze(gauss(y-905,48)*gauss(x-4,42),57+self.dye,.62)
        self.glaze(gauss(y-904,49)*gauss(x-159,37),57+self.dye,.62)
        # The upper turned lip juts out from the wrist. Reserve pigment on
        # the outside only. The lower binding and turn to the hand stay dark.
        self.glaze(between(y,951,967),28+self.dye*.72)
        self.glaze((y>967),np.interp(x,[0,28,49,72,101,118,146,164],[35,47,57,71,66,48,39,35])+self.dye)
        self.glaze(band(y-999,1.63),23,.96)
        self.glaze(band(y-997,.89),83,.61)
        self.glaze(band(y-994,.52)*(np.sin(x*1.73)>.1),99,.54)
        self.glaze(band(x-106,.85)*(y>967),25,.78)
        self.glaze((y>1004),23+self.dye)
        self.metal(x-115,y-977,3.3)
        self.metal(x-115,y-990,3.3)
        self.wear(np.where(y>967,y-967,(967-y)*2.15),x,4.3,
                  [(20,39),(43,49),(53,79),(88,104),(122,137)] if s<0 else
                  [(27,51),(61,70),(73,103),(119,126),(130,139)],.78,826+s)
        self.finish()

    def legs(self,s):
        x,y = self.area(678 if s<0 else 854,274,164,396,207+s)
        u = x+self.tip*.5
        base = np.interp(u,[0,18,30,44,63,82,99,114,136,152,164],
                         [36,47,57,66,62,71,59,49,60,43,36])
        self.load(base-12*sat((549-y)/94)-6*gauss(y-470,17)-4*s,.009)
        self.glaze(gauss(y-500,19),36+self.dye,.57)
        self.glaze(gauss(y-539,28),74+self.dye,.24)
        self.brush((48,566),(54,503),18,4,81,.72)
        self.brush((62,514),(42,531),10,1,42,.54)
        self.brush((60,579),(92,524),18,2,73,.49)
        self.brush((124,569),(134,507),23,4,75,.58)
        for a,b,c,d,w,f,v in [
            (31,295,43,441,12,2,29),(57,310,66,425,21,3,75),
            (108,300,117,440,13,6,25),(147,300,142,426,19,4,30),
            (88,332,77,453,13,1,61),(15,429,51,452,15,1,28),
            (44,459,88,440,11,2,34),(103,446,134,430,10,3,30),
            (132,454,90,468,9,1,23),(97,468,139,487,15,1,28),
            (111,469,162,460,13,1,21),(47,468,17,485,10,2,23),
            (15,487,19,567,17,3,36),(52,492,39,558,14,1,79),
            (72,486,76,590,18,4,76),(102,479,111,556,14,2,37),
            (142,492,120,577,18,2,72),(151,553,119,591,10,1,36),
            (118,584,100,532,13,1,36),(48,561,13,579,8,1,31),
            (35,576,66,589,10,2,38),(105,588,136,571,11,1,22)]:
            self.brush((a,b),(c,d+4*s),w,f,v,.73,1.4)
        # Squared boots. Dark binding, stitched uppers, worn toe and heel
        # in distinct broad ink tones. No reserves in the leather.
        self.glaze((y>597),31+self.dye,.89)
        tone = np.interp(x,[0,18,32,42,57,72,87,114,128,150,164],
                            [43,57,68,72,64,52,60,48,58,50,43])
        self.glaze((y>601),tone+3+self.dye-3*s)
        self.glaze(between(y,602,610),39+self.dye*.72,.63)
        self.glaze(between(y,610,613),70+self.dye,.62)
        self.glaze(gauss(y-638,2),23,.82)
        self.glaze(band(y-602,1.2),19,.79)
        self.glaze(band(y-609,1.3),23,.85)
        self.glaze(band(y-612,.57)*(np.sin(x*1.26)>.1),84,.78)
        for side in (-1,1):
            self.brush((41+side*26,610),(41+side*19,644),5,3,29,.95,.34)
            self.brush((41+side*20,611),(41+side*14,639),7,3,79,.57,.91)
            self.brush((41+side*19,631),(41+side*2,637),6,2,36,.9,.5)
        self.brush((90,613),(79,642),15,2,73,.66)
        self.brush((115,612),(112,649),4,3,25,.87)
        self.brush((116,631),(135,643),11,3,37,.69)
        self.glaze(gauss(y-647,4)*gauss(x-43,25),83+self.dye*.75,.89)
        self.glaze(band(y-649,1.15),29,.73)
        self.brush((48,616),(43,631),20,2,78,.57,.6)
        self.brush((45,641),(58,644),6,2,40,.53)
        self.brush((65,646),(78,640),6,4,80,.86)
        self.brush((121,646),(158,639),11,2,69,.83)
        self.brush((105,646),(114,624),15,1,77,.68)
        self.glaze(between(y,648,654)*gauss(x-45,29),79+self.dye,.62)
        self.glaze((y>654),37+self.dye*.78,.89)
        self.glaze(band(y-656,1.32),61+self.dye,.88)
        self.glaze(band(y-658,.57)*(np.sin(.8*x)>0),86,.69)
        self.glaze(band(y-666,1.6),54+self.dye,.85)
        self.finish()

    def hair(self):
        # Retain the brush drawing of the locks. Lower the value of the
        # white flashes by the temples and lift the back of the head a little.
        sl = np.s_[8:248,672:1024]
        y,x = np.mgrid[8:248,672:1024]
        a = abs(x-848)
        exposed = (y<40) | ((a>=120)&(y<96)) | ((a>=128)&(y>=96)) | (((x<760)|(x>=936))&(y<80))
        protected = ((x>=800)&(x<896)&(y>=40)) | ((y>=80)&(x>=720)&(x<976))
        edit = exposed & ~protected
        old = self.orig[sl].astype(float)
        mono = old[:,:,1]
        valley = np.interp(mono,[0,20,34,48,66,87,115,140,186,255],
                                [16,36,48,59,68,79,86,89,76,69])
        v = valley + 3.7*noise(a,y,19,6,800) + 2.4*noise(x+.46*y,y,4,10,991)
        # Feather the transition inside the locks, always outside the portrait.
        amount = np.maximum.reduce([sat((40-y)/10),sat((a-128)/21),sat((a-88)/17)*sat((80-y)/10)])
        amount = np.maximum(amount,edit*sat((mono-165)/55))
        col = np.clip(old+(v-mono)[:,:,None],0,255)
        self.rgb[sl][edit] = lerp(old,col,amount[:,:,None])[edit].astype(np.uint8)
        self.change[sl][edit] = True

    def paint(self):
        self.coat()
        for side in (-1,1):
            self.tails(side)
            self.sleeve(side)
            self.legs(side)
        self.hair()
        # Do not enter even one row of the 8x8 JPEG blocks for fingers.
        self.change[808:,216:672] = False
        self.change[248:272,672:] = False
        return self.rgb, self.change

def repaint(original):
    from atlas_jpeg import pack
    rgb,mask = Ground(original).paint()
    return pack(original,rgb,mask)

if __name__=='__main__':
    jpg = repaint(Path('tmp/ink.jpg').read_bytes())
    Path('tmp/matte/paint.jpg').write_bytes(jpg)
