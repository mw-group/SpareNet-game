"""Texture-space layout. Top-left pixel rectangles include bleed on all sides.
All source paintings are retained at original resolution for rebuilding."""
import numpy as np
import os, math
# u right, v up. Everything is sampled in sRGB.
tiles={}
def tile(name,X,Y,W,H,source=None,box=None,shade=None):
    tiles[name]=(X,Y,W,H,source,box,shade)
tile('wall',0,0,284,220,0,(4,2,415,379),'wall')
tile('deck',284,0,270,220,0,(839,3,1250,378),'deck')
tile('rock',554,0,254,220,0,(837,418,1253,835),'rock')
tile('moss',808,0,216,220,0,(0,836,417,1254),'rock')
tile('reed',0,220,278,276,0,(2,420,416,834),'reed')
tile('slate',278,220,284,276,0,(421,420,833,830),'slate')
tile('sand',562,220,192,196,0,(840,838,1250,1252),'sand')
tile('wood',754,220,138,276,0,(419,4,629,415),'wood')
tile('weed',892,220,132,276,2,(3,419,413,833),'weed')
tile('rope',562,416,192,80,2,(420,419,833,577),'rope')
tile('door',0,496,154,229,1,(56,8,359,401),'door')
tile('red',154,496,132,174,1,(474,8,776,401),'door')
tile('pane',286,496,150,110,1,(850,80,1238,345),'pane')
tile('shell',286,606,118,119,1,(857,429,1228,797))
tile('tide',436,496,211,211,2,(5,837,415,1249),'tide')
tile('gold',647,496,208,160,2,(3,4,414,413),'gold')
tile('iron',855,496,169,140,2,(840,3,1250,413))
tile('fish',154,670,46,116,2,(988,422,1106,830))
tile('glass',200,670,86,87,1,(482,497,767,779))
tile('ring',0,725,95,96,1,(52,468,361,781))
tile('shellfish',95,725,59,61,2,(850,859,1095,1073))
tile('port',286,725,96,96,2,(462,846,841,1225))
tile('post',382,725,76,92,1,(853,838,1232,1214))
tile('coral',458,707,224,128,0,(419,838,833,1057),'rock')
tile('boat',0,821,123,124,1,(20,839,392,1213))
tile('horn',123,821,121,124,1,(437,839,814,1211))
tile('shade',244,821,204,203,0,(838,419,1253,835),'shadow')
tile('ink',682,656,173,94,0,(524,5,734,415),'ink')
tile('brick',855,636,169,114,0,(969,421,1199,515),'brick')
tile('rim',0,945,244,79,0,(840,839,1249,993),'rim')
tile('ridge',448,835,234,80,0,(4,422,414,549),'ridge')
tile('bar',448,915,234,109,0,(839,2,1251,148),'bar')
# small fields used for distance bakes
for n,x,y,w,h in [('fa',682,750,92,65),('ba',774,750,92,65),('sa',866,750,75,65),('ra',941,750,83,65),
   ('fb',682,815,100,65),('bb',782,815,100,65),('sb',882,815,72,65),('rb',954,815,70,65),
   ('ft',682,880,75,144),('st',757,880,75,144),('fg',832,880,96,86),('bg',928,880,96,86),
   ('flat',832,966,70,58),('dark',902,966,63,58),('base',965,966,59,58)]:
    tile(n,x,y,w,h)
def uv(name,u,v):
    X,Y,W,H=tiles[name][:4]
    return ((X+5.5+u*(W-11))/1024,(Y+5.5+(1-v)*(H-11))/1024)
def load_image(fn):
    try:
        import bpy
    except ImportError:
        from PIL import Image
        return np.asarray(Image.open(fn).convert('RGB')).astype('f')
    im=bpy.data.images.load(os.path.abspath(fn))
    im.colorspace_settings.name='Non-Color'
    a=np.empty(im.size[0]*im.size[1]*4,dtype='f')
    im.pixels.foreach_get(a)
    a=a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255.
    bpy.data.images.remove(im)
    return a
def sample(pic,rect,x,y):
    x0,y0,x1,y1=rect
    u=x0+(x1-x0-1)*x.clip(0,1)
    v=y0+(y1-y0-1)*y.clip(0,1)
    i=u.astype(int); j=v.astype(int)
    f=(u-i)[...,None]; g=(v-j)[...,None]
    return (pic[j,i]*(1-f)+pic[j,i+1]*f)*(1-g)+(pic[j+1,i]*(1-f)+pic[j+1,i+1]*f)*g
def tint(p,f,colors=(1.,1.,1.)):
    # colored bounce in painted shadows
    return p*np.asarray(f)[...,None]*colors+(1.-np.asarray(f)[...,None])*np.array([23,11,32])
def soften(p,s):
    gray=np.sum(p*(.32,.54,.14),axis=-1,keepdims=True)
    return gray+(p-gray)*s
def pack(at,name,p):
    X,Y,W,H=tiles[name][:4]
    at[Y:Y+H,X:X+W]=np.pad(p,((5,5),(5,5),(0,0)),mode='edge')
def create():
    pics=[load_image(f+'.png') for f in ('materials','carvings','tide')]
    at=np.full((1024,1024,3),[99,59,39],dtype='f')
    for name,(X,Y,W,H,src,box,shade) in tiles.items():
        if src is None:continue
        # integrate at texel centers
        def plane(w,h):
            yy,xx=np.mgrid[:h,:w]
            return (xx+.5)/w,(yy+.5)/h
        x,y=plane(2*(W-10),2*(H-10))
        p=sample(pics[src],box,x,y)
        if shade in ('rock','shadow'):
            # individual cut stones. Mortar belongs to both sides of a join.
            bounds={'coral':[(548,794,837,939),(418,656,941,1058)],
              'moss':[(138,361,837,936),(14,233,940,1057),(122,353,1061,1168),(4,211,1171,1252)],
              'rock':[(969,1200,419,514),(868,1106,518,615),(988,1213,618,717),(914,1149,722,832)]}
            parts=bounds.get(name,bounds['rock'])
            f=x*2%1; g=y*2%1
            row=np.floor(x*2)+np.floor(y*2)*2
            for j in range(4):
                x0,x1,y0,y1=parts[j%len(parts)]
                q=sample(pics[src],(x0,y0,x1,y1),f,g)
                p[row==j]=q[row==j]
            t=np.minimum(f,1-f)*1.7; b=np.minimum(g,1-g)
            edge=np.minimum(t,b)+.013*np.sin(18*f+19*g)+.008*np.cos(37*f-16*g)
            fac=1-.42*np.exp(-np.maximum(edge,0)*25)-.14*g**4+.05*np.sin(f*4+g*2)
            if name=='moss':p=soften(p,1.03)*(.85,1.035,1.23)
            elif name=='coral':p=soften(p,.81)*(1.,.94,.92)
            else:p=soften(p,.75)*(1.06,1.015,1.0)
            if shade=='shadow':fac*=.44+.356*np.sin(y*np.pi)**.5
            p=tint(p,fac)
        if shade=='wall':
            p=soften(p,.71)
            p=tint(p,.99-.62*np.exp(-y*6)-.26*np.exp(-(1-y)*13)-.13*(2*x-1)**8,(1.08,1.045,1.035))
        if shade=='deck':p=tint(p,.99-.4*np.exp(-y*7)-.12*(2*x-1)**8,(1.05,1.02,.98))
        if shade=='door':
            p=tint(p,.98-.16*y**7-.16*np.exp(-y*6))
            # copper hardware
            if name=='door':
                mask=(p[:,:,0]>p[:,:,1]*1.12)&(x>.28)&(x<.86)&(y>.39)
                p[mask]*=(.88,.68,.74)
        if shade=='reed':
            q=sample(pics[2],(418,1,835,389),x,np.minimum(y/.84,1))
            mix=(.5+(y-.749)*9).clip(0,1)[...,None]
            p=(q*.77+p*.23)*(1-mix)+p*mix
            p=tint(soften(p,.79),.99-.25*np.exp(-10*y)-.22*y**10,(1.02,1.015,1.0))
        if shade=='slate':p=tint(p,1.05-.28*np.exp(-y*13)-.17*y**7,(.94,1.04,1.09))
        if shade=='wood':p=tint(soften(p,.73),.96-.42*y**9-.2*(1-y)**6,(.95,.97,1.0))
        if shade=='weed':p=tint(p,.96-.24*y,(.84,1.,1.18))
        if shade=='ink':p=tint(soften(p,.72),.54,(.9,.84,1.1))
        if shade=='sand':p=tint(soften(p,.61),1.04-.16*(2*x-1)**10-.1*(2*y-1)**8)
        if shade=='rim':p=tint(soften(p,.69),1.03-.38*y**4-.1*(1-y)**15+.09*np.sin(y*7.4))
        if shade=='brick':p=tint(soften(p,.68),1-.34*y**4-.13*(1-y)**11-.18*(2*x-1)**14)
        if shade=='bar':p=tint(p,1-.23*y**3-.12*(1-y)**6)
        if shade=='ridge':p=tint(soften(p,.81),1.05-.44*y**3)
        if shade=='tide':p=tint(p,1-.58*np.maximum(0,(x-.5)**2+(y-.5)**2)*3.2)
        if shade=='gold':p=tint(p,1-.25*y**2-.22*(1-x)**14,(1.02,1.06,1.1))
        p=p.reshape(H-10,2,W-10,2,3).mean((1,3))
        pack(at,name,p)
    return np.clip(at,0,255)
