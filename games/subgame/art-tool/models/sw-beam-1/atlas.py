"""Bake the four original paintings into the shared trims. Pixel coordinates from top left."""
import bpy, numpy as np
from pathlib import Path

def load(file):
    im=bpy.data.images.load(str(Path(file).resolve()),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    a=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(a)
    a=a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255
    bpy.data.images.remove(im)
    return a
def save(file,a,q=96):
    h,w,_=a.shape
    im=bpy.data.images.new('proof',width=w,height=h,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    pixels=np.ones((h,w,4),'f')
    pixels[:,:,:3]=np.clip(a[::-1]/255,0,1)
    im.pixels.foreach_set(pixels.ravel())
    im.filepath_raw=str(Path(file).resolve())
    im.file_format='JPEG' if str(file).endswith('.jpg') else 'PNG'
    im.save(quality=q)
    bpy.data.images.remove(im)

def sample(a,w,h,box=None,ns=4):
    # Area sampling, with fractional crop support
    l,t,r,b=box or (0,0,a.shape[1],a.shape[0])
    def rescale(data,lo,hi,count):
        k=max(1,min(9,int(abs(hi-lo)/count+.8)))
        x=lo+(np.arange(count*k)+.5)*(hi-lo)/(count*k)-.5
        i=np.floor(x).astype(int)
        f=(x-i).astype('f')
        u=data.take(i.clip(0,len(data)-1),axis=0)
        v=data.take((i+1).clip(0,len(data)-1),axis=0)
        m=u+(v-u)*f.reshape((-1,)+(1,)*(data.ndim-1))
        return m.reshape(count,k,*data.shape[1:]).mean(1)
    return rescale(rescale(a,t,b,h).swapaxes(0,1),l,r,w).swapaxes(0,1)

def tone(a,avg,sd,lo=31,hi=170):
    return np.clip((a-a.mean())*(sd/max(1,a.std()))+avg,lo,hi)

def bake():
    def src(n):return load('paint/'+n+'.png').mean(2)
    f=src('forging')
    steel=f[5:625,2:1252]
    planks=[f[631:770],f[760:898],f[887:1031]]
    stack=src('stacks')
    blank=src('blank')
    stone=src('stone')
    atlas=np.zeros((1024,1024),'f')
    pad=8
    def put(x,y,data):
        h,w=data.shape
        atlas[y-pad:y+h+pad,x-pad:x+w+pad]=np.pad(data,pad,mode='edge')
    # Broken polished edge from the upper edge of the forging painting.
    def lip(w,h,light=160):
        return tone(sample(f[1032:1047],w,h),light*.65,light*.31,36,light+16)
    def bolt(surface,x,y,r,index):
        cx=[144,466,788,1103][index]
        n=int(r*1.29+.5)
        p=tone(sample(f,2*n,2*n,(cx-74,1061,cx+74,1209)),68,44,29,195)
        Y,X=np.mgrid[-n:n,-n:n]
        m=(1.26-np.hypot(X+.5,Y+.5)/r).clip(0,.18)/.18
        l=min(n,x);t=min(n,y);w=min(n,surface.shape[1]-x);h=min(n,surface.shape[0]-y)
        surface[y-t:y+h,x-l:x+w]+=((p[n-t:n+h,n-l:n+w]-surface[y-t:y+h,x-l:x+w])*m[n-t:n+h,n-l:n+w])
    def board(w,h,i,avg):
        d=planks[i%3]
        l=[.02,.30,.08,.12,.18,.07,.23][i]
        q=sample(d,w,h,(l*1254,0,min(1253,l*1254+w*1.65),len(d)))
        if i in (0,2,5):q=q[:,::-1]
        q=.76*q+.24*sample(planks[(i+2)%3],w,h,(1204-47*i,130,23+44*i,6))
        if i==5:q=sample(planks[1],w,h,(1248,135,30,2))
        if i==3:q=sample(planks[2],w,h,(24,132,891,3))
        return tone(q,avg,21,32,133)
    deck=tone(sample(steel,648,432),59,16,33,105)
    for i in range(7):
        a,b=round(32.4+367.2*i/7),round(32.4+367.2*(i+1)/7)
        deck[a:b]=board(648,b-a,i,[75,87,89,95,84,89,76][i])
        deck[a:a+3]*=.66
    deck[398:401]*=.6
    for flip in [deck,deck[::-1]]:
        flip[:6]=lip(648,6,180)
        flip[27:30]=lip(648,3,103)
        flip[30:33]*=.57
    deck[:,307:341]*=.54
    strap=tone(sample(steel,432,28,(40,103,1190,185)),87,20,40,144)
    strap[:5]=lip(432,5,162)
    strap[-4:]=lip(432,4,126)[::-1]
    for x,i in [(75,0),(357,2)]:bolt(strap,x,14,9,i)
    deck[:,310:338]=strap.T
    put(8,8,deck)
    wood=np.vstack([board(344,b-a,i,74+6*(i%3)) for i,(a,b) in enumerate(zip([0,56,115,173,229,288],[56,115,173,229,288,344]))])
    heel=tone(sample(steel,344,34,(0,234,1240,335)),66,17,32,113)
    heel[:6]=lip(344,6,156)
    heel[-6:]=lip(344,6,113)[::-1]
    for i in range(5):bolt(heel,30+71*i,17,10,i%4)
    wood[:,:34]=heel[::-1].T
    put(672,8,wood[:,:154])
    # Alternative development of the same half-shell for the distant journals.
    journal=tone(sample(steel,182,344,(0,18,571,621)),73,14,39,107)
    for z in [114]:
        strip=tone(sample(steel,182,60,(183,215,690,397)),78,15,46,114)
        strip[:7]=lip(182,7,196)
        strip[6:12]=tone(strip[6:12],106,14)
        strip[12:15]*=.63
        strip[-15:-12]*=.65
        strip[-12:-6]=tone(strip[-12:-6],106,14)
        strip[-7:]=lip(182,7,196)[::-1]
        for i in (0,1):bolt(strip,41+100*i,30,10,i)
        journal[z-30:z+30]=strip
    # Eight pixel internal gutter.
    atlas[:360,830:]=np.pad(journal,((8,8),(4,8)),mode='edge')
    # The half panel is bookmatched through the central rivet.
    flank=tone(sample(steel,648,328),62,12,35,102)
    # Wide overlapping passes of the forge brush suppress the reflected chevron.
    for j in range(3):
        brush=tone(sample(steel[:,::-1] if j%2==0 else steel,648,328,(j*90,0,1130+j*32,603)),64,14,35,101)
        blend=.5+.32*np.sin(np.linspace(0,np.pi*3,648)+j*1.23)
        flank=flank*(1-blend)+brush*blend
    long=tone(np.vstack([sample(steel,648,82,(34,120*i,1252,120*i+120)) for i in (0,2,3,1)]),64,9)
    flank=tone(flank*.67+long*.33,63,11,36,102)
    fade=np.minimum(1,np.abs(np.sin(np.linspace(0,np.pi,648)))*5)[None,:]
    neutral=tone(sample(steel,648,328,(350,4,562,622)),63,7)
    flank=flank*fade+neutral*(1-fade)
    # Retain quieter long marks within the broad expanse of each plate.
    rolled=tone(sample(steel,648,328,(411,0,670,625)),64,12)
    flank=tone(.59*flank+.41*rolled,63,8,38,93)
    for j,side in enumerate([flank,flank[::-1]]):
        side[:40]=tone(side[:40],76,20,38,122)
        side[:5]=lip(648,5,141-j*23)
        side[36:40]=lip(648,4,115)
        side[40:44]*=.51
        for i in range(5):bolt(side,72+144*i,20,14,(i+j)%4)
    put(8,456,flank)
    papers=sample(stack,312,416)
    # Denser horizontal bundles from two crops of the same archive.
    for k in range(4):
        stock=stack[:,k*313+20:k*313+293]
        lines=np.vstack([sample(stock,78,h) for h in (209+k*8,207-k*8)])
        sl=slice(78*k,78*(k+1))
        col=papers[:,sl]
        edge=lines-lines.mean(1,keepdims=True)
        col[:]=.48*col+.27*col.mean(1,keepdims=True)+.38*lines.mean(1,keepdims=True)+.12*edge
        col[:]+= .62*(col-(np.roll(col,2,0)+np.roll(col,-2,0))*.5)
    papers=tone(papers,191,22,96,230)
    # reinforce the occlusion in the creases and the articulating corners
    for i in range(5):
        x=i*78
        for k,c in enumerate([.74,.89,.97]):
            if x>0:papers[:,x-1-k]*=c
            if x<312:papers[:,x+k]*=c
    put(672,368,np.hstack([papers,tone(papers[:,159:191],157,21,100,204)]))
    put(306,800,tone(sample(blank,148,216),217,10,177,236))
    side=np.hstack([sample(stack,100,48,(j*313+25,y,j*313+285,y+174)) for j,y in [(1,705),(2,165)]])
    side[:,91:111]=sample(stack,20,48,(50,490,100,654))
    put(470,800,tone(side,182,29,96,232))
    # Stone, including diffuse wear at the three depressions in the mesh
    Y,X=np.mgrid[:216,:282]
    x=(X-140.5)/200
    y=(107.5-Y)/200
    rock=tone(sample(stone,282,216),178,16,112,216)
    for cx,cy,rx,ry,w in [(-.17,-.112,.11,.122,1),(.17,-.112,.11,.122,1),(0,.243,.125,.082,.48)]:
        r=np.hypot((x-cx)/rx,(y-cy)/ry)+(rock-178)*.002
        d=np.interp(r,[0,.46,.76,.96,1.10,1.5],[-17,-25,-30,-17,12,0])
        rock=rock+(d+(182-rock)*.47)*w*np.clip((1.55-r)*3,0,1)
    put(8,800,rock)
    cliff=tone(sample(stone,330,48,(0,541,1650,875)),105,31,44,161)
    cliff[:12]=tone(cliff[:12],152,28,72,207)
    cliff[-8:]*=.6
    put(686,800,cliff)
    # Long strips for rolled edges, worn seams and quiet iron
    band=tone(sample(steel,546,46,(0,300,1240,423)),77,14,45,115)
    band[:7]=lip(546,7,135)
    band[7:17]=tone(band[7:17],105,12,70,120)
    band[19:36]=tone(band[19:36],80,6,58,100)
    band[37:]=tone(band[37:],50,8,32,72)
    put(470,864,band)
    band=tone(sample(steel,546,35,(0,0,1240,104)),106,18,65,151)
    band[:12]=lip(546,12,209)
    band[12:21]=tone(band[12:21],166,23,99,203)
    band[-9:]=tone(band[-9:],55,10,33,88)
    put(470,926,band)
    
    # avoid distortion of fasteners
    band=tone(sample(steel,546,39,(0,321,1240,435)),72,16,35,133)
    band[:5]=lip(546,5,146)
    band[-5:]=lip(546,5,99)[::-1]
    for i in range(7):bolt(band,39+i*78,19,12,i%4)
    put(470,977,band)
    # restrained warm palette 
    k=np.interp(atlas,[0,30,88,149,204,240],[0,2,3.6,5.5,7.4,6])
    rgb=np.stack([atlas+k,atlas,atlas-k*.96],axis=-1)
    save('tmp/trim.jpg',rgb,97)
    check=load('tmp/trim.jpg')
    print('trim check',check.mean((0,1)),np.abs(check-rgb).mean())
