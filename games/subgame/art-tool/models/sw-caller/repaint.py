"""Texture-only revision of the seated Caller. Run with plain python3.
The accepted GLB supplies the triangle map. No re-export or UV generation.
"""
from pathlib import Path
import hashlib
import sys
import numpy as np
from PIL import Image,ImageDraw
from numpy import clip, sin, cos, pi, maximum as mx, minimum as mn, abs
import audit, jpeg_patch
from ink import smooth as S, mix, sample, map1 as ramp, sat

MODEL=Path('out/sw-caller.glb')
SOURCE=Path('tmp/accepted.glb')
HASH='8f53587f76c114b61c51e7321d130423752a14cdcdd30c5a4d61824a2d78f8ae'
# Use pigment from the existing concept in addition to the flat brush.
pigment=np.asarray(Image.open('concept.png'))[:,:,:3]@[.30,.57,.13]
noise=np.random.default_rng(4053).normal(0,1,(256,256))
def g(x,y):
    return sample(noise,np.asarray(x),np.asarray(y))
def wash(x,y):
    return sample(pigment,x,y)
def band(x,a,b,r=1.):
    return S(a-r,a+r,x)*S(b+r,b-r,x)
def grain(u,v,k):
    return (.43*g(u/5+k,v/12)+.44*g(.41*u+18,v/6+k)
            +.55*g(1.04*u+k*.37,v*.31)+.34*g(1.4*u,v+k))
def shape(x,y,xy):
    # Coverage mask for a flat brush mark. Coordinates can be in the UV
    # chart, or a projection continuous over several UV cuts.
    a,b=min(xy[::2])-3,min(xy[1::2])-3
    w,h=max(xy[::2])-a+4,max(xy[1::2])-b+4
    scale=min(6,800/max(w,h))
    w,h=int(w*scale),int(h*scale)
    m=Image.new('L',(w,h))
    p=[(round((i-a)*scale),round((j-b)*scale)) for i,j in zip(xy[::2],xy[1::2])]
    ImageDraw.Draw(m).polygon(p,fill=1)
    return sample(np.asarray(m,dtype=float),clip((x-a)*scale,0,w-1.01),clip((y-b)*scale,0,h-1.01))

class Brush:
    def __init__(self,val,u,v,k,distort=.56):
        self.v=val
        self.x=u+distort*(.59*g(u*.18+k,v*.16)+.35*g(u*.55,v*.34+k)+.19*g(u*.94,v))
        self.y=v+distort*(.8*g(u*.32,v*.11+k*.7)+.54*g(u*.93+k,v*.36)+.14*g(u,v))
    def load(self,*marks):
        for a,amount,*xy in marks:
            self.v=mix(self.v,a,amount*shape(self.x,self.y,xy))
        return self.v

def shoulder(x,y,z,k):
    # A loaded stroke laid across only the outward-facing shoulder ridge.
    t=abs(x)
    dry=grain((z+.67*t)*.31,t*.28,12+k)
    # Depth below the upper outline in millimetres. Break the light at
    # the dart. The small gaps between strokes differ on the two sides.
    d=ramp(t,0,824,61,824,152,766,205,720)-z
    h=t+1.9*g(y/13,k+14)+S(0,80,x)*6
    weight=ramp(h,42,0,59,.12,69,.88,84,.89,96,.9,109,.65,125,.42,133,.2,
                     142,.12,151,.05,158,.65,170,1,182,.92,187,.72,200,.98,208,.6,212,0)
    light=weight*S(21,9,d-3.3*dry)*S(695,730,z+S(135,180,t)*15)
    light*=1-.51*S(-38,6,y)*S(28,-4,y)*S(151,113,t)
    # A single interrupted crest on the lit side. Let the shoulder seam
    # recede, then pick up with the sleeve, away from the seam itself.
    light*=1-.5*band(t,55,137,12)*S(-44,5,y)*S(40,18,y)
    light*=1-.31*band(t,50,142,8)*S(47,15,abs(y+12))
    light=mx(light,S(20,10,d-3*dry)*band(t,161,203,5)*S(712,726,z))
    light*=1-.45*S(10,48,y)*S(153,134,t)
    return light*(1-.09*sat(dry)),209+11*dry-9*S(-40,100,x)

def vent(x,y,z,val):
    # The V-shaped vent and long pleats are painted in the same coordinates
    # on the waist and both tails, even where the charts turn ninety degrees.
    t=abs(x)
    k=14*np.sign(x)
    a=t*.24
    b=(502-z)*.24
    grain1=grain(a-.5*b,b,k)
    brush=Brush(44+grain1*4,a,b,k,.46)
    skirt=brush.load(
        (23,.96, -2,40, 2,27, 21,46, 35,59, 9,62, -1,56),
        (33,.97, 1,3, 7,-1, 13,1, 23,21, 20,31, 11,31, 3,12),
        (62,.87, 1,0, 9,2, 10,11, 17,26, 22,37, 17,32, 11,31, 3,23),
        (74,.95, 1,12, 5,21, 8,21, 12,26, 17,33, 23,38, 21,41, 3,30),
        (91,.87, 1,30, 3,27, 10,33, 19,37, 24,42, 37,48, 32,51, 17,42),
        (22,.9, 0,31, 5,36, 14,39, 19,46, 21,50, 12,45, 1,38),
        (23,.98, 10,1, 18,0, 26,12, 43,19, 46,26, 34,36, 26,31, 21,35, 17,24),
        (43,.78, 13,0, 23,13, 31,18, 38,31, 20,23, 23,28),
        (89,.91, 14,1, 17,0, 21,5, 31,10, 39,13, 41,19, 35,17, 24,13, 24,15, 20,11),
        (64,.93, 13,0, 15,1, 21,13, 37,22, 34,25, 19,15),
        (110,.84, 18,3, 22,5, 27,9, 36,12, 36,15, 23,10),
        (71,.9, 34,18, 40,18, 45,16, 44,26, 42,34, 34,40, 38,32),
        (49,.95, 39,21, 48,27, 45,36, 34,48, 28,40, 29,35, 36,33),
        (60,.82, 14,29, 29,39, 38,40, 47,49, 36,49, 22,42),
        (86,.9, 22,40, 31,43, 46,52, 38,53, 28,45),
        (23,.81, 21,43, 35,53, 35,57, 22,55))
    skirt=mix(skirt,42+6*grain1,band(b-.59*a,29,35,3)*S(25,12,a)*.23)
    skirt=mix(skirt,25,S(1.05,0,a))
    skirt+=grain1*6.4
    return mix(val,skirt,S(507,486,z)*S(269,305,z)*S(34,76,y)*S(211,164,t))

def torso(u,v,p,orig):
    x,y,z=p.T
    t=abs(x); side=np.sign(x)
    br=grain(u-(v-66)*side*.11,v,12)
    # Lapels and the waist strap reuse the original tailoring, without the
    # reflected white line below the standing collar or the false cuffs on the hips.
    front=wash(282.6+x*.605,ramp(z,450,579,542,493,650,424,744,364,794,322,824,304))
    front=mn(119,front)*.94
    val=mix(front,29+5*br,S(97,134,t)*S(788,683,z))
    val=mix(val,23+4*br,S(570,469,z)*S(5,-43,y))
    keep=S(-34,-76,y)*S(827,797,z)*mx(S(20,9,t),S(522,605,z))
    val=mix(val,mn(orig,167),keep)
    # Spine seam and a broad yoke turning away into two dark folds.
    h=ramp(z,288,685,376,609,453,565,514,524,578,478,650,424,744,364,794,321,824,292)
    back=wash(1381-x*ramp(z,453,.602,540,.598,730,.59,806,.623),h)
    back=mn(back,130)
    back*=1-.39*S(95,150,t)*S(775,694,z)
    back+=5*br
    back=mix(back,back*.68,S(6,1,abs(x-1))*S(358,460,z))
    val=mix(val,back,S(-9,31,y))
    # Top plane. The badge itself is protected in the coefficient mask.
    k=side*36
    top=S(770,815,z+.32*(t-64))
    cover=68+24*S(42,-10,x)+14*S(20,115,t)+7*br
    val=mix(val,cover,S(62,17,abs(y+11))*top)
    val=mix(val,109+8*br,top*S(112,143,t)*S(46,23,abs(y+14))*.7)
    lit,paper=shoulder(x,y,z,k)
    val=mix(val,paper,lit*(1-.46*S(-55,-37,y)*S(130,100,t)))

    # Standing collar, in shadow from the neck. Keep the old button faces.
    a=42-13*S(-80,-20,y)+8*S(0,54,-x)+7*S(-61,-21,y)+4*br
    a=mix(a,65+6*br,S(23,20,v)*S(16,20,v))
    a=mix(a,22+3*br,S(19,21,v))
    a=mix(a,94+9*br+34*S(0,-46,x),band(v,7,9.4,.6)*(.84+.11*br))
    a=mix(a,21+br*3,S(7,5,v))
    a=mix(a,mn(182,orig),S(-50,-66,y)*S(13,7,t)*S(869,859,z))
    val=mix(val,a,S(22.4,20.3,v))
    # A soft grey at the collar tips and along the upper fold of the lapel.
    val=mix(val,137+14*br,band(v,7,9.8,.9)*S(36,47,t)*S(0,-45,x))
    val=mix(val,90+6*br,S(830,828,z)*S(795,823,z)*S(-15,7,y)*S(20,49,t)*.44)
    # Tiny reflected pins on the belt, with the original central dart.
    pin=np.hypot(t-57,z-510)
    val=mix(val,169-42*S(-4,6,510-z),S(7,3,pin)*S(40,71,y))
    val=mix(val,46+7*br,S(123,151,t)*S(773,728,z)*S(601,659,z))
    val=mix(val,34+6*br,S(7,1,t)*S(0,42,y)*S(823,800,z)*S(525,578,z))
    return vent(x,y,z,val+br*2)

def sleeve(u,v,p,s):
    x,y,z=p.T
    k=s*36
    light=1 if s<0 else .84
    w=-cos(u*pi/42)
    # An angular shadow runs up from the crook of the elbow. The lighter
    # side is a whole plane of cloth, never a pair of lengthwise stripes.
    skew=u+.18*(v-165)*S(212,173,v)
    dry=grain(skew,v,k)
    val=ramp(u,0,22,11,24,22,44,31,53,39,66,48,45,61,35,73,26,84,22)
    val-=12*S(186,215,v)
    b=Brush(val,u,v,k,.68)
    val=b.load(
      (20,.74, 5,148, 32,146, 18,157, 25,194, 17,186, 15,198),
      (29,.94, 17,153, 23,154, 31,172, 34,196, 27,185, 26,177),
      (75,.78, 23,152, 31,155, 38,171, 37,191, 29,167),
      (85,.9, 31,146, 51,146, 41,169, 34,181, 36,163),
      (37,.72, 36,185, 47,155, 63,151, 58,165, 54,170, 51,193, 42,203, 44,184, 40,192),
      (27,.9, 69,151, 54,177, 56,199, 65,191, 77,160),
      (50,.9, 53,175, 63,156, 64,165, 57,193, 52,199),
      (80,.85, 46,164, 46,176, 37,203, 23,209, 29,200, 33,198, 40,178),
      (101,.62, 42,175, 41,185, 32,198, 34,190),
      (60,.92, 11,201, 19,176, 19,189, 29,197, 26,195, 35,199, 20,198),
      (97,.72, 12,202, 19,192, 29,199, 35,207, 26,201, 19,198),
      (20,.97, 9,207, 19,199, 29,204, 38,212, 24,207, 18,205, 11,211),
      (19,.91, 53,178, 48,204, 57,212, 62,201, 73,187, 67,210, 55,229, 42,216, 43,198),
      (64,.87, 42,188, 46,201, 54,212, 41,206, 35,218, 35,210),
      (87,.93, 12,215, 24,206, 33,211, 44,226, 29,219, 22,215, 16,216, 9,222),
      (57,.9, 16,213, 29,211, 31,215, 42,222, 46,227, 58,231, 51,239, 46,234, 34,222),
      (23,.9, 8,224, 19,215, 29,220, 42,228, 50,234, 42,237, 21,221),
      (80,.9, 5,232, 22,220, 29,226, 37,230, 34,233, 27,230, 20,228, 17,232, 14,229),
      (45,.88, 10,239, 15,227, 32,230, 43,239),
      (120,.93, 14,213, 20,206, 32,210, 36,216, 28,212, 21,211),
      (183,.86, 12,213, 20,207, 26,209, 25,210, 20,210),
      (102,.9, 34,192, 42,182, 45,193, 40,190),
      (142,.82, 37,156, 42,150, 46,153, 44,162, 41,168, 42,160))
    # Cap and adjoining torso have one light stroke between them.
    cap=band(u,26,58,6)*S(162,148,v+abs(u-42)*.31)
    val=mix(val,101+14*light+dry*7,cap)
    val=mix(val,57+dry*4,band(u,18,65,5)*band(v,144,145.6,.65)*.82)
    lit,paper=shoulder(x,y,z,k)
    val=mix(val,paper,lit*S(166,153,v))

    # Carry cloth grain and a few lighter sweeps around the turn of the elbow.
    h=sin(pi*u/42)
    sy=ramp(v,143,340,163,377,187,447,199,484,211,512,224,531,237,529)
    sx=ramp(v,143,359,163,362,187,363,199,363,211,373,224,358,237,330)
    fore=wash(282+(sx-282+18*w)*s,sy)
    back=wash(1381-(sx-282+18*w)*s,sy-2)
    profile=wash(944-31*h,ramp(v,143,345,163,377,187,448,199,482,211,515,224,530))
    brushwork=mix(mix(back,fore,S(-.25,.3,h)),profile,S(.42,.97,w))
    val=mix(val,mn(brushwork,118),.32*S(148,161,v)*S(237,214,v))
    val+=12*S(163,183,v)*S(232,204,v)*S(15,39,u)*S(64,47,u)
    val=mix(val,32+5*dry,S(16,1,u)+S(71,84,u))
    # Rear elbow plane and the outward crest of the bunched-up forearm.
    bb=Brush(val,u,v,k,.73)
    val=bb.load(
      (75,.8, 43,177, 52,157, 48,181, 42,200),
      (93,.75, 46,192, 51,205, 48,217, 42,207),
      (58,.68, 52,170, 59,183, 55,199, 47,204, 55,185),
      (51,.86, 50,211, 64,200, 62,213, 57,220, 51,225),
      (105,.75, 39,195, 42,186, 47,199, 45,209, 43,202, 41,209),
      (128,.73, 40,209, 41,202, 44,202, 46,207, 44,216),
      (103,.8, 26,215, 33,213, 43,218, 36,218, 28,219),
      (109,.82, 38,167, 46,155, 45,159, 42,175, 41,172))
    # Light falls on the tops of the caps, then on the bent edges.
    fall=ramp(z,475,228,511,243,547,226,600,210,720,205)-abs(x)
    tip=band(v,192,216,3)*band(u,39,47,1)*S(15,3,fall-2*dry)
    val=mix(val,115+dry*10,tip*.81)
    b=Brush(val,u,v,k+4,.62)
    val=b.load(
        (105,.9, 28,171, 33,175, 34,188, 31,182, 28,189),
        (88,.87, 43,159, 49,152, 49,177, 48,168, 44,182),
        (144,.78, 39,151, 42,160, 40,170, 39,165, 37,169, 37,159),
        (125,.82, 38,209, 46,209, 54,202, 48,211, 44,215),
        (83,.76, 36,216, 45,224, 47,227, 41,229, 30,216),
        (116,.9, 15,226, 21,222, 24,222, 34,231, 28,228, 22,226, 18,228),
        (84,.8, 29,228, 36,230, 42,235, 39,236, 36,234),
        (68,.77, 61,164, 65,167, 62,178, 61,182, 56,187),
        (104,.71, 46,195, 45,182, 45,172, 41,189))
    # Light on the silhouette where the upper sleeve ends, then a break.
    dry2=grain(u+.12*v,v,k+45)
    cap=band(u,37,47,2)*band(v,154,170,2)*S(23,9,fall-2*dry2)
    cap*=ramp(v,150,.34,158,1.,162,1,166,.7,170,.25)
    val=mix(val,146+dry2*10,cap*S(173,158,v))
    val=mix(val,79+dry*9,band(u,35,50,3)*S(151,167,v)*S(177,166,v)*.6)
    val=mix(val,169+dry*10,band(v+.21*(u-37),150,155,2.4)*band(u,30,42,3)*.9)
    val=mix(val,76+dry*7,band(u,32,53,3)*band(v,143,146,2)*.7)
    val=mix(val,58+dry*7,band(u,59,70,3)*S(151,143,v)*.69)
    # The silhouette of the elbow is turned halfway to the rear.
    lip=band(u,40,48,1.2)*band(v,204,211,1.2)*S(23,7,fall-3*dry)
    val=mix(val,108+dry2*13,lip)
    val=mix(val,147+dry2*10,band(u,43,48,2.1)*band(v+.78*(u-45),204,210,1.4)*.86)
    val=mix(val,111+dry2*8,band(u,22,31,2)*band(v-.38*(u-26),219,226,2)*.7)
    val*=1-(1-light)*S(38,124,val)*.66
    # Padded turn-back, angled to the forearm, with two small dull metal studs.
    c=v-236+1.6*w
    cuff=ramp(u,0,39,9,63,15,98,22,119,33,96,39,82,51,65,66,40,76,33,84,39)
    fold=grain(u+.21*c,v,k+72)
    bb=Brush(cuff,u,c,k+8,.41)
    cuff=bb.load(
      (59,.8, 32,-1, 42,1, 39,2, 32,21, 29,21, 33,9),
      (91,.7, 33,21, 39,6, 43,11, 39,17, 43,23),
      (131,.86, 12,12, 19,0, 32,0, 28,4, 21,6, 14,19),
      (150,.71, 19,12, 24,4, 29,3, 23,10, 19,20, 15,20),
      (195,.96, 16,9, 18,2, 22,1, 21,5, 17,14),
      (182,.93, 14,18, 22,13, 19,21, 14,21),
      (43,.87, 53,1, 56,7, 55,20, 52,20, 52,11))
    cuff=mix(cuff,104+37*S(0,1,sin(u*pi/42)),S(1.5,.1,c)*.65)
    cuff=mix(cuff,100+32*sin(u*pi/42),S(254.9,256,v)*.7)
    cuff+=fold*9+9*S(-.2,.8,h)
    # Light skims the turned top of the cuff. It runs out long before
    # the two little stud heads on the darker side.
    cuff=mix(cuff,121+9*fold,band(u,25,36,4)*S(232,245,v)*.82)
    cuff=mix(cuff,157+11*fold,band(u,22,32,2)*S(250,254,v))
    cuff=mix(cuff,133+11*fold,band(u,28,36,2)*S(245,237,v)*.8)
    cuff=mix(cuff,75+7*fold,S(40,47,u)*S(58,54,u)*band(v-.4*(u-42),239,245,2)*.6)
    cuff=mix(cuff,mn(176,wash(838-c*3.2,555-h*34+(c-10)*.55)),.27*S(-.36,.73,h))
    cuff=mix(cuff,181+dry*9,band(u,17,23,1.8)*band(c,6,16,2))
    cuff=mix(cuff,183+8*fold,band(u,23,29,2)*band(c,2,11,1.5)*.97)
    cuff*=1-(1-light)*S(65,173,cuff)
    for h in (242.1,250.9):
        d=np.hypot(u-47.5,v-h)
        cuff=mix(cuff,18,S(3,1.9,d-.29*(u-47.5)))
        cuff=mix(cuff,121+64*sat(.6+(h-v+47.5-u)*.4),S(2,1.1,d))
    val=mix(val,18+2*dry,S(-3,-1,c))
    val=mix(val,cuff,S(-.42,.51,c))
    val=mix(val,24+2*dry,S(256.1,257.7,v))
    return val+9*dry

def leg(u,v,p,s,orig):
    x,y,z=p.T
    k=s*62
    light=1 if s<0 else .87
    dry=grain(u-.11*v,v,k)
    base=ramp(u,0,23,15,25,22,33,32,65,42,72,51,61,60,49,70,29,82,22,88,23)
    b=Brush(base,u,v,k,.63)
    val=b.load(
      (41,.87, 18,140, 46,143, 62,160, 54,175, 44,167, 35,167, 36,181, 25,173),
      (24,.9, 40,149, 58,148, 69,168, 67,182, 56,167),
      (72,.85, 48,140, 61,143, 61,153, 56,151),
      (78,.77, 53,152, 69,161, 65,162, 70,175, 57,166, 61,166),
      (21,.94, 42,163, 56,171, 65,179, 68,185, 56,176, 52,176),
      (30,.91, 65,153, 74,163, 80,175, 72,185, 53,190, 64,186, 71,176),
      (81,.86, 49,170, 58,172, 71,180, 68,181, 55,177),
      (78,.9, 36,181, 46,173, 57,181, 61,182, 74,192, 60,191, 55,187, 52,187),
      (27,1, 48,186, 54,185, 65,193, 77,189, 80,200, 70,200, 65,196, 60,197, 57,193),
      (20,.91, 6,171, 28,178, 32,191, 36,196, 30,208, 26,224, 18,205),
      (18,.93, 23,184, 33,178, 44,178, 49,185, 46,200, 45,210, 39,208, 35,204, 31,206),
      (119,.94, 44,188, 48,180, 54,183, 61,191, 56,190, 51,186, 48,194),
      (154,.9, 46,186, 47,181, 52,183, 54,185, 50,184, 48,187),
      (73,.93, 49,190, 53,191, 62,198, 74,202, 73,207, 60,201, 55,197, 56,202),
      (28,.97, 55,196, 65,203, 72,205, 73,220, 69,210, 65,210, 59,205),
      (40,.8, 21,242, 27,204, 38,191, 32,216, 36,238, 35,245),
      (71,.82, 33,193, 38,203, 44,201, 49,185, 50,190, 47,210, 40,236, 38,245, 32,247, 35,227, 34,211),
      (96,.84, 42,208, 47,193, 47,222, 42,242, 36,240, 39,228),
      (56,.9, 50,196, 57,209, 50,230, 51,236, 42,247, 49,220),
      (30,.91, 54,220, 59,205, 60,211, 67,224, 66,241, 59,243, 58,234, 60,236),
      (80,.73, 52,190, 55,200, 55,219, 49,234, 52,220),
      (100,.7, 59,202, 62,204, 61,217, 57,226, 56,216),
      (25,.84, 11,209, 23,198, 17,218, 20,240, 22,247, 14,245),
      (22,.9, 25,231, 33,243, 45,236, 52,239, 61,225, 56,243, 43,252, 24,255),
      (95,.7, 28,243, 40,234, 48,240, 39,238, 36,242, 30,245),
      (67,.89, 34,251, 48,238, 60,243, 65,249, 56,247, 48,244, 42,247, 38,252),
      (35,.95, 49,243, 60,247, 57,251, 49,252, 44,248, 37,248),
      (91,.85, 34,248, 43,244, 41,246, 47,247, 49,250, 41,248),
      (87,.77, 58,234, 63,242, 60,247, 54,241),
      (108,.8, 56,203, 59,204, 57,210))
    # A single catch outside the contact shadow of the hand.
    val=mix(val,184+7*dry,band(u,47,52,.94)*band(v-.46*(u-49),181.5,185,1)*.87)
    # Cool the thigh shadows and fold them down around the knee.
    a=((u/88)+.55)*2*pi
    w=sin(a)
    side=wash(clip(902+y*.54,683,875),clip(920-z*.77,593,681))
    val=mix(val,mn(98,side)*(.84+.14*w),.6*S(43,57,u)*S(209,193,v))
    fy=ramp(v,191,621,204,656,220,707,230,746,245,797,252,819)
    fx=ramp(v,190,324,211,322,252,309)+ramp(v,190,36,230,27,252,21)*w
    front=wash(clip(284+(fx-284)*s,228,344),fy)
    val=mix(val,mn(front,105),.58*band(u,27,51,9)*S(202,216,v))
    val=mix(val,mn(118,side),S(186,181,v)*S(31,47,u)*S(70,59,u)*.25)
    val=mix(val,27+4*dry,S(161,143,v)*.9)
    val=mix(val,95+dry*6,band(u,50,56,1.3)*band(v,187,197,2)*.72)
    val=mix(val,136+dry*9,band(u,49,53,1.5)*band(v,184,189,1.7))
    val*=1-(1-light)*S(55,118,val)
    # The fold just outside the hand and a worn knee. Let the rest
    # of each shin sit in middle tone.
    b=Brush(val,u,v,k+1,.72)
    val=b.load(
        (104,.82, 47,203, 51,190, 54,191, 53,197, 51,195, 49,205),
        (115,.9, 54,204, 56,198, 61,205, 60,214, 58,208),
        (94,.78, 61,184, 64,186, 68,189, 62,188, 56,183),
        (73,.77, 37,232, 38,224, 36,218, 39,214, 42,221, 40,230),
        (51,.84, 51,223, 58,209, 58,222, 56,227, 54,224),
        (100,.67, 44,240, 40,236, 45,231, 44,235, 47,239),
        (91,.77, 29,246, 34,245, 38,247, 44,249, 41,250, 34,248),
        (167,.87, 49,185, 54,185, 58,190, 55,189, 54,190))
    val=mix(val,24+8*dry+.47*val,S(41,59,u)*S(192,184,v)*.45)
    val=mix(val,137+dry*8,band(u,47,53,1)*band(v,178,191,3)*.55)
    # Small stroke across the top outside of the shin.
    val=mix(val,108+dry*11,band(u,54,63,1.8)*band(v-.6*(u-60),193,198,2.2))
    val=mix(val,81+dry*9,band(u,49,64,3)*band(v-.5*(u-51),183,190,1.4)*.78)
    # Light is broken by the hand shadow. Leave the side of the thigh matte.
    val=mix(val,93+dry*7,band(u,47,55,1.2)*band(v-.4*(u-52),177,185,2)*.87)
    val=mix(val,152+dry*10,band(u,43,48,1.3)*band(v-.4*(u-48),182,188,1.6))
    val=mix(val,64+dry*6,band(u,60,70,2)*band(v,154,186,3)*.16)
    val+=8.4*dry
    val=mix(val,24+3*dry,S(250,255,v))
    # Keep the boot uppers and lacing. Remove the repeated white ripple
    # crossing the toe and heel by continuing the ink on either side.
    old=orig
    toe=wash(clip(283+s*(32+28*sin((u/88+.55)*2*pi)),223,342),ramp(v,267,855,283,885,289,895,300,911))
    edge=wash(clip(924+.614*y,626,766),clip(911-z*.77,834,910))
    shoe=mix(mn(110,toe),mn(edge,84),S(9,20,abs(u-40)))
    shoe=mix(shoe,30+4*dry,S(66,78,u)+S(11,3,u))
    shoe*=.65+.35*S(299,283,v)
    shoe+=5*dry
    shoe=mix(mn(137,old),shoe,S(283,288,v))
    shoe=mix(shoe,mn(128,toe),band(u,29,51,5)*band(v,283,296,2)*.75)
    shoe+=14*S(267,286,v)*S(300,289,v)*S(25,11,abs(u-40))
    shoe=mix(shoe,22+3*dry,S(298,300,v))
    shoe=mix(shoe,58+7*dry,band(v,299,300,.77)*band(u,26,58,6))
    shoe=mix(shoe,15+2*dry,S(303,305,v))
    return mix(val,shoe,S(254,261,v))

def tail(u,v,p,s):
    x,y,z=p.T
    t=abs(x); k=s*11
    light=.84 if s>0 else 1
    # Project the central vents across the UV cut at the seat. Warp the
    # painted pattern with the flare of the back panels.
    yy=ramp(z,0,890,120,783,214,716,288,685,376,609,453,565,514,524)
    xx=ramp(z,0,1,204,.89,288,.85,394,.97,440,1)*t*.602
    velvet=wash(1381-s*mn(xx,165),yy)
    g1=grain(.77*u-.12*v,v,k)
    velvet=mn(velvet,106)+5*g1
    b=Brush(ramp(u,0,24,18,19,25,24,30,45,38,41,44,59,50,47,54,31,63,37,69,73,76,35,82,18,85,24),u,v,k,.36)
    val=b.load(
      # back, lit plane above a long inverted pleat
      (29,.95, 31,318, 43,321, 42,345, 39,396, 31,416, 37,384, 35,363),
      (72,.93, 28,327, 33,322, 35,357, 39,374, 35,400, 34,386, 28,406, 33,373),
      (84,.9, 28,384, 34,371, 34,404, 29,430, 27,431, 31,410),
      (31,.94, 24,404, 34,395, 34,408, 29,438, 32,448, 24,479),
      (57,.95, 28,425, 32,411, 33,430, 38,447, 33,470, 31,460, 30,469, 29,444),
      (71,.88, 29,455, 33,440, 32,465, 35,479, 31,480),
      (20,.96, 36,418, 42,365, 43,409, 41,446, 44,481, 37,464),
      (46,.92, 43,343, 50,346, 46,379, 48,405, 42,428, 43,391, 41,389),
      (86,.93, 42,333, 51,340, 53,367, 49,382, 48,373, 43,388, 47,365),
      (95,.81, 48,362, 50,383, 46,405, 46,416, 41,425, 45,399),
      (70,.95, 45,421, 49,411, 51,431, 46,450, 43,478, 41,449),
      (47,.94, 48,436, 49,447, 46,472, 49,484, 42,484),
      # side plane, with the deep fold dropping behind the elbow.
      (27,.98, 50,368, 58,361, 57,400, 55,427, 51,437, 52,416),
      (67,.88, 50,334, 61,338, 59,364, 52,399, 54,370, 51,377),
      (91,.85, 46,345, 51,344, 53,374, 48,381, 49,366, 47,366),
      (53,.9, 52,422, 57,390, 59,395, 65,374, 61,411, 57,425, 54,450),
      (24,.95, 53,401, 59,394, 66,373, 66,387, 59,410, 56,411),
      (71,.88, 59,397, 64,381, 69,375, 69,387, 66,397, 63,393),
      (27,.97, 59,398, 65,415, 68,449, 67,478, 61,457, 57,446, 55,416),
      (55,.95, 55,435, 58,410, 60,440, 67,471, 62,465, 59,462, 54,446),
      (34,.91, 49,441, 52,414, 54,437, 61,466, 57,462, 54,459, 53,468),
      (64,.94, 53,446, 58,458, 64,471, 66,483, 60,476, 58,477, 49,462, 54,466),
      (43,.95, 43,458, 53,467, 61,490, 49,486),
      # turned front of the hanging panel
      (28,.86, 68,325, 78,333, 75,396, 72,414, 69,401),
      (91,.93, 66,343, 72,349, 69,383, 64,417, 62,428, 65,393),
      (58,.86, 67,370, 70,393, 68,415, 63,430),
      (80,.85, 62,407, 70,417, 73,449, 67,467, 68,446, 65,428),
      (106,.82, 67,393, 71,380, 69,402, 70,422, 66,409),
      (31,.94, 71,403, 77,381, 75,444, 68,463, 72,432),
      (62,.94, 73,400, 77,403, 78,438, 74,464, 73,452, 76,430),
      (92,.84, 71,441, 69,462, 64,483, 69,478, 74,457),
      (72,.75, 68,468, 74,453, 75,472, 73,486, 69,483),
      (33,.78, 77,453, 81,444, 79,477, 76,484))
    val=mix(val,velvet,S(387,329,v)*S(53,37,u)*S(21,27,u))
    val=mix(val,velvet,S(337,325,v)*band(u,26,50,5))
    # The folded return is in deep shade and does not carry an edge light.
    val=mix(val,21+4*g1,S(483,487,v))
    val=mix(val,22+2*g1,S(323,341,v)*S(27,22,u))
    # Top skin foreshortens considerably on this pattern.
    val=mix(val,78+6*g1,S(417,456,z)*S(139,188,t)*S(43,49,u))
    val=mix(val,106+5*g1,band(u,48,67,2)*band(v,364,379,4)*.73)
    b=Brush(val,u,v,k+30,.43)
    val=b.load(
      (131,.92, 49,362, 56,358, 53,371, 48,385, 50,373),
      (112,.93, 62,355, 68,350, 71,365, 65,386, 66,374, 61,375),
      (190,.88, 48,373, 52,365, 54,371, 51,377, 49,385),
      (185,.93, 55,372, 58,365, 61,369, 60,374, 56,377),
      (181,.87, 64,373, 67,368, 69,369, 68,379, 65,383))
    # Fold large, quiet planes down from the waist. The tails turn
    # two corners in this area, so lay the brushwork in profile space.
    qx=(y+124)*.139
    qy=(461-z)*.18
    td=grain(qx-qy*.21,qy,k+76)
    b=Brush(41+6*td,qx,qy,k,.4)
    new=b.load(
      (23,.93, -4,9, 20,4, 25,17, 16,13, 23,23, 12,14, 17,21),
      (65,.85, 14,7, 24,-4, 38,-4, 39,17, 33,13, 28,17),
      (36,.86, 24,1, 30,3, 34,12, 36,9, 38,20, 35,28, 24,12, 28,13),
      (77,.9, 8,8, 21,6, 33,16, 27,15, 29,18, 24,17, 24,19),
      (28,.96, 4,11, 27,21, 30,17, 36,8, 34,27, 30,35, 20,25, 22,26),
      (38,.96, 6,18, 19,24, 29,38, 35,47, 25,41),
      (84,.93, 1,9, 13,21, 21,28, 17,27, 20,33, 14,46, 10,35, 8,39),
      (101,.74, 3,13, 7,14, 13,25, 14,37, 13,34, 12,41, 10,35, 9,23),
      (56,.96, -7,7, 7,23, 11,44, 4,55, -5,55),
      (65,.96, 20,30, 32,40, 39,56, 31,52),
      (62,.92, 33,34, 39,12, 47,42, 44,48, 41,39, 39,44),
      (26,.95, 19,34, 38,65, 42,84, 22,57, 16,45),
      (48,.86, 13,53, 17,37, 20,52, 28,64, 23,60),
      (73,.91, 3,45, 18,54, 23,62, 28,62, 39,77, 30,75, 25,70, 18,66),
      (101,.74, 4,51, 18,58, 36,78, 26,72),
      (51,.85, 26,52, 35,54, 41,75))
    val=mix(val,new,.94*band(u,49,71,3.5)*S(378,393,v)*S(486,482,v))
    # A few large sweeps read down the length of the side at grazing angles.
    b=Brush(val,u,v,k+55,.29)
    val=b.load(
        (32,.90, 55,383, 62,396, 67,384, 63,399, 57,425, 54,418),
        (62,.89, 50,382, 55,392, 55,398, 52,422, 54,442, 49,422),
        (75,.92, 65,385, 60,396, 58,407, 63,400),
        (98,.9, 68,388, 63,414, 64,422, 65,418, 66,434, 69,420),
        (64,.96, 62,406, 64,432, 63,447, 61,436, 59,441, 60,425),
        (24,.86, 60,419, 62,448, 58,437, 53,416, 57,427),
        (54,.9, 56,419, 55,438, 51,453, 50,433, 53,438),
        (76,.83, 60,452, 62,449, 66,461, 63,465, 57,476),
        (31,.82, 51,446, 55,433, 56,449, 58,460, 53,477, 51,468),
        (89,.84, 67,457, 63,474, 59,481, 57,478))

    val=mix(val,19+2*g1,S(482,489,v))
    # The shared edge with the waist gets the very same wash.
    join=mn(130,wash(1381-x*.602,ramp(z,288,685,376,609,453,565)))
    join*=1-.39*S(95,150,t)
    join=mix(25+g1*3,join,S(-9,31,y))
    val=mix(val,join,S(349,327,v)*band(u,27,68,5))
    # Catch the upper turn only. Never run a light down the hem.
    rim=ramp(y,-132,328,-95,407,7,453,55,458,131,445,155,370)-z
    edge=S(25,6,rim+td*2)*S(136,173,t)*S(25,46,u)*S(80,68,u)
    val=mix(val,176+10*td,edge*ramp(y,-130,0,-105,.6,-87,1,-58,.84,-35,.14,24,.27,48,.9,67,1,89,.06,105,.19,124,1,152,.0))
    val=vent(x,y,z,val)
    # Bring the forward turn of the skirt out of the dark. It is broad
    # cool grey cloth, with black inside the fold and under the hem.
    bb=Brush(val,u,v,k+3,.41)
    val=bb.load(
        (87,.89, 67,390, 71,384, 76,384, 73,409, 74,418, 71,440, 69,424),
        (124,.84, 68,389, 71,381, 73,400, 71,408, 69,403),
        (74,.88, 67,430, 73,408, 73,425, 70,451, 71,455, 69,467),
        (94,.94, 68,447, 71,440, 73,462, 71,475, 69,480, 70,460),
        (60,.89, 73,459, 77,447, 79,458, 76,470, 75,483, 71,483),
        (29,.94, 75,393, 81,437, 79,437, 76,432, 73,445),
        (45,.89, 72,416, 76,394, 77,420, 74,425, 72,453),
        (45,.83, 70,468, 74,454, 73,474, 67,483),
        (97,.93, 41,420, 46,413, 47,426, 44,438, 44,448, 41,462),
        (61,.86, 43,435, 48,419, 49,446, 46,454, 47,478, 41,471))
    # Upper edge of the drape. The visible edge changes direction here.
    stroke=band(u,46,55,1.1)*band(v,368,378,3)*S(23,6,rim-2*g1)
    stroke=mx(stroke,band(u,65,70,1.3)*band(v,370,382,3)*S(27,9,rim-2*g1))
    val=mix(val,115+10*g1,stroke)
    # The back lip slopes steeply past this turn. Keep the marking there
    # shallow in Z even in the narrow, compressed part of the UV chart.
    lip=S(18,7,rim-1.5*td)*S(151,170,t)*S(137,122,y)*S(-105,-79,y)
    val=mix(val,178+10*g1,lip*ramp(y,-100,0,-72,1,-40,.85,-22,.24,14,.16,
                                  40,.81,68,1,84,.76,97,.16,118,.84,138,0))
    val=mix(val,177+7*g1,band(u,65,69,1.1)*band(v,370,379,1.6))
    # Keep the outside of the long fall in four large facet-following planes.
    b=Brush(val,u,v,k+40,.3)
    val=b.load(
        (24,.91, 51,392, 56,411, 64,395, 60,414, 54,431),
        (54,.83, 51,391, 58,392, 62,399, 56,400, 54,405),
        (33,.95, 52,408, 56,430, 55,441, 58,451, 51,442),
        (52,.93, 54,420, 56,434, 59,442, 56,431, 54,409),
        (94,.86, 68,392, 62,420, 64,443, 67,419),
        (61,.93, 64,425, 68,416, 66,448, 63,456, 59,452),
        (33,.93, 60,423, 62,448, 59,442, 56,434),
        (80,.84, 56,439, 63,461, 65,467, 62,465, 59,473, 57,465),
        (48,.83, 50,427, 54,430, 52,448, 54,466, 52,473, 50,445),
        (32,.9, 50,458, 55,447, 54,460, 58,482))

    val*=1-(1-light)*S(51,117,val)*.69
    # The lower pleat bends across the fall. Keep a shadow between
    # the turned cloth and the black lining, with no trim on the hem.
    val=mix(val,34+g1*3,band(u,54,63,1.1)*band(v+2*(u-58),445,456,2)*.7)
    return val+5.2*g1+3*td

def surface(mesh,box,factor):
    # Interpolate in the accepted triangles at the true sample positions.
    P,_,F,UV,_=mesh
    left,top,right,bottom=box
    size=((bottom-top)*factor,(right-left)*factor)
    pos=np.full((*size,3),np.nan)
    for tri,uv in zip(F,UV):
        if (uv[:,0].min()<left or uv[:,0].max()>right or
            uv[:,1].min()<top or uv[:,1].max()>bottom):continue
        q=(uv-[left,top])*factor-.5
        x,y=np.ceil(q.min(0)).astype(int)
        X,Y=np.floor(q.max(0)).astype(int)
        j,i=np.mgrid[y:Y+1,x:X+1].reshape(2,-1)
        bary=np.linalg.solve((q[:2]-q[2]).T,np.array([i,j])-q[2,:,None])
        bary=np.array([*bary,1-bary.sum(0)]).T
        take=bary.min(1)>=-1e-6
        pos[j[take],i[take]]=bary[take]@P[tri]
    j,i=np.nonzero(np.isfinite(pos[:,:,0]))
    return i,j,pos[j,i]

def panel(original,image,mesh,box,fn,aa=3,pad=4):
    left,top,right,bottom=box
    H,W=bottom-top,right-left
    i,j,p=surface(mesh,box,aa)
    u=(i+.5)/aa+left
    v=(j+.5)/aa+top
    orig=original[(j//aa)+top,(i//aa)+left]@[.3,.57,.13]
    val=fn(u,v,p,orig)
    flat=i//aa+W*(j//aa)
    count=np.bincount(flat,minlength=W*H).reshape(H,W)
    a=np.bincount(flat,weights=val,minlength=W*H).reshape(H,W)/mx(count,1)
    a=np.pad(a,pad)
    mask=np.pad(count>0,pad)
    # Extend panel colour over gutters for the lower mip levels.
    for _ in range(pad):
        old=mask.copy()
        for axis in (0,1):
            for s in (1,-1):
                add=np.roll(old,s,axis)&~mask
                a[add]=np.roll(a,s,axis)[add]
                mask|=add
    low=a.copy()
    for axis in (0,1):
        low=.5*low+.25*np.roll(low,-1,axis)+.25*np.roll(low,1,axis)
    a=clip(a+.65*(a-low),11,203)
    j,i=np.nonzero(mask)
    image[top+j-pad,left+i-pad]=clip(a[j,i,None]*[1.022,.998,.963]+.5,0,255).astype(np.uint8)

def repaint(asset,aa=3):
    # Ink in unused space between the padded panels. Residual white from
    # the original gutters would bleed into the small mip levels.
    original=np.asarray(asset.texture)
    im=np.empty_like(original)
    im[:]=[36,35,34]
    mesh=asset.data()[0]
    panel(original,im,mesh,(5,5,211,133),torso,aa)
    for off,s in ((5,-1),(99,1)):
        panel(original,im,mesh,(off,143,off+84,262),lambda u,v,p,o:sleeve(u-off,v,p,s),aa)
    for off,s in ((193,-1),(291,1)):
        panel(original,im,mesh,(off,143,off+88,316),lambda u,v,p,o:leg(u-off,v,p,s,o),aa)
    for off,s in ((326,1),(421,-1)):
        panel(original,im,mesh,(off,326,off+85,507),lambda u,v,p,o:tail(u-off,v,p,s),aa)
    # Select full JPEG 8 x 8 blocks and preserve the original coefficients
    # for everything else. Include room around the badge and the fingertips.
    blocks=np.zeros((64,64),bool)
    def area(x,y,w,h,value=True):
        blocks[y//8:(y+h)//8,x//8:(x+w)//8]=value
    area(0,0,216,136)
    area(112,40,32,32,False)
    area(0,136,192,120)
    area(192,136,192,184)
    area(320,320,192,192)
    return jpeg_patch.replace(asset.jpeg,im,blocks)

def patch(path,aa=4):
    path=Path(path)
    assert path.resolve()!=SOURCE.resolve()
    path.parent.mkdir(parents=True,exist_ok=True)
    if not SOURCE.exists():
        orig=MODEL.read_bytes()
        assert hashlib.sha256(orig).hexdigest()==HASH
        SOURCE.write_bytes(orig)
    src=SOURCE.read_bytes()
    assert hashlib.sha256(src).hexdigest()==HASH
    asset=audit.GLB(SOURCE)
    jpg=repaint(asset,aa)
    start=len(src)-len(asset.buf)+asset.g['bufferViews'][asset.g['images'][0]['bufferView']]['byteOffset']
    end=start+len(jpg)
    assert src[start:end]==asset.jpeg
    out=src[:start]+jpg+src[end:]
    if path==MODEL:
        prev=path.read_bytes() if path.exists() else src
        assert prev[:start]==src[:start] and prev[end:]==src[end:]
    test=Path('tmp/repaint.glb')
    test.write_bytes(out)
    check=audit.GLB(test)
    assert check.jpeg==jpg
    assert check.g==asset.g
    before,after=np.asarray(asset.texture),np.asarray(check.texture)
    for name,(l,t,r,b) in {
        'face and neck':(216,0,512,136), 'badge':(112,40,144,72),
        'hands':(0,260,192,320), 'horn':(0,326,320,455),
        'stool and ears':(384,136,512,320), 'stool legs and wedge':(0,455,320,512)
    }.items():
        assert np.array_equal(before[t:b,l:r],after[t:b,l:r]),name
        print(name,'pixels identical')
    for i in range(1,len(asset.g['bufferViews'])):
        assert check.raw(i)==asset.raw(i)
    print('Verified bytes outside JPEG unchanged, image offset and size',start,len(jpg))
    if test!=path:
        test.replace(path)
    check.texture.save('tmp/repaint.png')

def deliver():
    import sheet
    patch(MODEL)
    sheet.make(MODEL,'out/sheet.png',aa=3)
    Path('out/notes.md').write_text("""# The Caller

- 2,194 triangles across three closed shells. The body has 2,084 triangles in one shell. The stool and wedge have 110 triangles across two shells.
- One embedded 512 × 512 JPEG, quality 99, 4:4:4.
- Only the JPEG changed. The face, neck, hands, badge, horn and stool retain their original pixels.

The folds on the broad sides of the coat tails still look a little soft up close. Those panels have few texture pixels across their width.

Run `python3 make.py --repaint` to rebuild this pass from `tmp/accepted.glb`.
""",encoding='utf-8')

if __name__=='__main__':
    if len(sys.argv)>1:
        patch(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
    else:
        deliver()
