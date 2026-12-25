"""Pack the three painted originals. Pixel coordinates in trims.json are shared by all meshes."""
import numpy as np,json
from PIL import Image,ImageOps
def source(name):
    return Image.open('paint/'+name+'.png').convert('RGB')
wood,stone,metal=[source(n) for n in ['wood','stone','metal']]
def tone(im,gain=1,offset=0,warm=1):
    a=np.asarray(im.convert('L'),dtype=float)
    v=np.clip((a-24)*gain+24+offset,21,224)
    w=warm*(.35+v/190)
    return Image.fromarray(np.stack((v+5*w,v+1*w,v-6*w),2).clip(0,255).astype('uint8'))
img=Image.new('RGB',(1024,1024),(51,46,43))
trims={}
L=Image.Resampling.LANCZOS
def put(tag,x,y,w,h,im,margin=4):
    a=im.resize((w,h),L)
    m=margin
    img.paste(Image.fromarray(np.pad(np.asarray(a),((m,m),(m,m),(0,0)),mode='edge')),(x-m,y-m))
    trims[tag]=[x+.5,y+.5,w-1,h-1]
    return a
def shade(im,*,u=None,v=None):
    # Multipliers for contact, skimming light and self-shadow. Preserve the paper and ink extrema.
    p=np.array(im,dtype=float)-20
    for axis,levels in enumerate([v,u]):
        if levels is None:continue
        x=np.linspace(0,1,im.size[1-axis])
        p*=np.interp(x,*zip(*levels)).reshape([-1,1,1] if axis==0 else [1,-1,1])
    return Image.fromarray(np.clip(p+20,20,228).astype('uint8'))
planks=wood.crop((0,549,1536,1024))
# Re-board the sloping roof across the grain. Wider boards followed by a shorter run.
roof=Image.new('RGB',(772,914))
roof.paste(planks.crop((0,0,772,475)))
roof.paste(planks.crop((764,1,1536,440)).transpose(Image.Transpose.FLIP_LEFT_RIGHT),(0,475))
put('roof',5,5,496,215,shade(tone(roof.transpose(Image.Transpose.ROTATE_90),1.27,6,.72),v=[(0,.93),(.28,1),(.93,1.12),(1,.77)]))
# Weathered stiles with old water marks at the shoes, shade under the cap.
for j,(tag,src) in enumerate([('leg',wood.crop((4,1,1532,183))),('post',wood.crop((0,370,1535,540)))]):
    p=tone(src,1.12 if not j else .72,3,.86)
    put(tag,5,230+74*j,496,64,shade(p,u=[(0,.26),(.024,.49),(.11,.85),(.31,1),(.63,1.09),(.85,.89),(.98,.47),(1,.23)]))
# Two quarter-turns of the hammered bowl, bright at the turned lip, pooled ink in the dish.
plain=metal.crop((0,420,1252,612))
for j,n in enumerate(['bowl','well']):
    p=tone(plain,.85 if not j else .68,-3,.59)
    put(n,5,378+63*j,305,54,shade(p,v=[(0,1),(.17,.7),(.48,1.1),(.75,.79),(1,.33)] if not j else [(0,1),(.03,1),(.19,.77),(.8,.39),(1,.27)]))
# Wooden sheave fitted with a keyed boss and edge of worn iron.
wheel=tone(wood.crop((153,545,711,1023)),1.22,9,.9).resize((348,348),L)
from PIL import ImageDraw
mask=Image.new('L',wheel.size);pen=ImageDraw.Draw(mask)
pen.ellipse((0,0,347,347),fill=255);pen.ellipse((56,56,291,291),fill=0)
pen.ellipse((109,109,238,238),fill=255)
wheel.paste(tone(metal.crop((640,626,1237,1229)),.94).resize(wheel.size,L),(0,0),mask)
put('wheel',320,378,181,117,wheel)
for n,y,h,top,bt,g in [('oak',5,63,1,182,.92),('shade',78,55,190,365,.84),('ash',143,54,371,542,.83),('tar',458,39,203,366,.47)]:
    put(n,512,y,507,h,tone(wood.crop((0,top,1536,bt)),g,0,.73))
put('deck',512,207,249,243,shade(tone(planks.crop((13,0,754,475)),1.06,4,.78),v=[(0,.72),(.19,1),(.91,1),(1,.83)]))
put('soffit',770,207,249,243,tone(planks.crop((684,0,1535,475)),.41,-1,.79))
put('stone',5,505,496,161,tone(stone.crop((0,0,1536,557)),1.05,3,.54))
stonecap=tone(stone.crop((6,585,711,974)),.92,0,.58)
# Reserve a darker skirt at each socket position on the great scale stone.
x,y=np.meshgrid(np.linspace(-1.32,1.32,705),np.linspace(-.73,.73,389))
h=np.maximum(np.abs(np.abs(x)-.805)-.284,np.abs(y)-.318)
occlusion=(1-.78*np.exp(-np.maximum(0,h)*15))[:,:,None]
put('top',5,676,341,123,Image.fromarray(np.uint8((np.asarray(stonecap)-22)*occlusion+22)))
x,y=np.meshgrid(np.linspace(-.49,.49,705),np.linspace(-.439,.439,389))
occ=1-.72*np.exp(-np.maximum(0,np.hypot(x,y)-.16)*18)
put('table',356,676,145,123,Image.fromarray(np.uint8((np.asarray(stonecap)-22)*occ[:,:,None]+22)))
sack=put('sack',512,505,168,181,shade(tone(metal.crop((4,699,310,1250)),1.02,0,1.11),u=[(0,.62),(.2,.92),(.42,1.04),(.68,1),(.88,.79),(1,.61)],v=[(0,.63),(.18,1),(.53,1),(.84,.86),(1,.39)]))
plate=tone(metal.crop((10,413,588,606)),.8).resize((343,409),L)
pin=tone(metal.crop((641,626,1237,1229)),1.02).resize((267,267),L)
mask=Image.new('L',pin.size)
ImageDraw.Draw(mask).ellipse((1,1,266,266),fill=255)
plate.paste(pin,(38,71),mask)
for x in [18,286]:
    for y in [17,352]:plate.paste(tone(metal.crop((55,247,165,351)),.91).resize((39,39),L),(x,y))
put('plate',690,505,182,181,plate)
put('rag',882,505,137,181,shade(tone(metal.crop((261,698,620,1137)),1,13,1.1),v=[(0,.58),(.18,.94),(.32,1.13),(.45,1),(.95,.79),(1,.65)]))
rivet=put('band',512,696,301,46,tone(metal.crop((0,200,1254,404)),.83,-1))
iron=put('iron',823,696,196,46,tone(metal.crop((186,414,1053,608)),.82,-2,.57))
rope=put('rope',512,752,507,22,tone(metal.crop((1,13,1253,76)),0.89,10,.86))
put('lip',512,784,507,15,tone(metal.crop((0,411,1254,467)),1.03,3,.46))
# Bindings, cleats and crate braces are baked onto the timber using cuttings from the same trims.
def crate(side=False):
    s=448
    box=tone(wood.crop((121,550,1280,1024)).transpose(Image.Transpose.ROTATE_90),1.1 if not side else .86).resize((s,s),L)
    box=shade(box,u=[(0,.53),(.19,1),(.77,1),(1,.65)],v=[(0,.52),(.19,1),(.67,1),(1,.32)])
    def beam(x,y,w,h,yr,angle,light=1,hooks=True):
        tex=tone(wood.crop((75,yr,1460,yr+179)),light).resize((w,h),L)
        strip=Image.new('RGBA',(w,h+18),(31,25,24,130))
        strip.paste(tex,(0,0))
        if hooks:
            for i,left in enumerate([0,w-53]):
                strip.paste(tone(metal.crop((0 if not i else 249,201,231 if not i else 492,405)),1.05).resize((53,h),L),(left,0))
        strip=strip.rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
        box.paste(strip,(x-strip.width//2,y-strip.height//2),strip)
    if not side:
        beam(224,224,572,44,193,-45,1.17,False)
        beam(224,224,572,45,0,45,1.09,False)
    for k in [21,427]:beam(k,224,449,37,190 if side else 3,90,1.13,False)
    for k in [35,426]:beam(224,k,448,49,2,0,1.12)
    return box
put('crate',5,809,210,210,crate())
put('panel',225,809,210,210,crate(True))
# Scraps with dry smudges, no characters
paper=tone(stone.crop((100,624,625,988)),.74,72,1.65).resize((120,154),L)
for x,y,w,h,box in [(6,12,78,14,(24,3,742,131)),(81,97,31,35,(655,470,1089,601)),(12,105,35,7,(371,420,889,495)),(28,118,54,6,(301,438,938,511))]:
    patch=tone(wood.crop(box),.72,25).resize((w,h))
    a=np.array(patch.convert('L'))
    z,k=np.indices(a.shape)
    alpha=Image.fromarray(np.uint8(np.clip(190-a,0,160)*((z>np.sin(k*.31)+1)&(z<h-1.1+np.cos(k*1.3)))))
    paper.paste(patch,(x,y),alpha)
put('paper',445,809,112,119,paper)
put('wrap',445,938,112,81,Image.fromarray(np.tile(np.asarray(rope)[:,40:153],(3,1,1))))
# Dedicated LOD palette with separate gutters in lower right corner.
def small(name,x,y,w,h,tag=None,im=None):
    if im is None:
        a,b,c,d=trims[name]
        im=img.crop((int(a),int(b),int(a+c)+1,int(b+d)+1))
    value={'roof':-3,'gallery':-10,'leg':2,'girder':4,'deck':7,'oak':9,'shade':7,'iron':6,'rope':6,'stone':6,'crate':4,'panel':5,'sack':6,'tar':6}.get(name,0)
    if value:im=Image.fromarray(np.clip(np.asarray(im,dtype=np.int16)+value,21,223).astype('uint8'))
    put('f'+(tag or name),x,y,w,h,im)
small('roof',567,809,129,61)
leg=img.crop((5,230,501,294))
leg.paste(img.crop((512,696,627,742)).transpose(Image.Transpose.ROTATE_90).resize((54,64),L),(0,0))
small('leg',567,880,129,23,im=leg)
girder=img.crop((512,5,1019,68)).resize((258,46),L)
girder.paste(plate.resize((42,46),L),(108,0))
for x in (21,225):girder.paste(rope.crop((1,1,53,21)).transpose(Image.Transpose.ROTATE_90).resize((12,46),L),(x,0))
small('girder',567,913,129,23,im=girder)
small('stone',706,809,127,49)
small('top',706,868,127,36,im=stonecap)
g=Image.new('RGB',(400,128),(145,139,130))
for x in [9,88,155,228,355]:
    g.paste(img.crop((540,81,720,127)).transpose(Image.Transpose.ROTATE_90).resize((16,106),L),(x,0))
for y,h in [(0,18),(54,11),(96,32)]:
    g.paste(img.crop((512,5,1019,68)).resize((400,h),L),(0,y))
g.paste(img.crop((882,505,1019,686)).resize((119,65),L),(64,0))
small('gallery',843,809,176,54,im=g)
small('deck',843,872,176,8)
small('oak',843,889,176,22)
small('shade',843,921,176,21)
small('rope',706,914,127,12)
small('crate',567,946,75,73)
bags=Image.new('RGB',(300,180))
bags.paste(sack,(0,0));bags.paste(sack.transpose(Image.Transpose.FLIP_LEFT_RIGHT).resize((132,180),L),(168,0))
small('sack',652,946,65,73,im=bags)
small('panel',727,936,83,83)
small('iron',820,952,87,32)
small('tar',820,994,87,25)
block=img.crop((823,696,1019,742)).resize((210,72),L)
block.paste(wheel.resize((72,72),L),(70,0))
small('block',917,952,102,18,im=block)
small('band',917,980,102,39)
img.save('tmp/set.jpg',quality=96,subsampling=0)
json.dump(trims,open('tmp/trims.json','w'))
