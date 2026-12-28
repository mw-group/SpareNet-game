"""Render the asset through the embedded colour image, neutral emission, and
the two game multipliers. Presentation ground and contact shadows only on paper."""
scene.cycles.samples=5
sn=np.sin;c=np.cos
def ink(rgb):
    tree=objs['team'].active_material.node_tree
    mixnode=next((node for node in tree.nodes if node.type=='MIX_RGB'),None)
    if mixnode:mixnode.inputs[2].default_value=(*rgb,1)
red=(.81,.027,.029)
teal=(.014,.34,.36)
snow=(1,1,1)
def down(arr,k=2):
    h,w,d=arr.shape
    return arr.reshape(h//k,k,w//k,k,d).mean(axis=(1,3))
def resize(pic,w):
    h=round(pic.shape[0]*w/pic.shape[1])
    y,x=np.mgrid[:h,:w]
    return sample((x+.5)*(pic.shape[1]-1)/w,(y+.5)*(pic.shape[0]-1)/h,pic)
def place(bg,rgba,x,y):
    j=max(0,y);k=max(0,x)
    j1=min(len(bg),y+len(rgba));k1=min(bg.shape[1],x+rgba.shape[1])
    src=rgba[j-y:j1-y,k-x:k1-x]
    bg[j:j1,k:k1]=mix(bg[j:j1,k:k1],src[:,:,:3],src[:,:,3]/255)
def ellipse(bg,cx,cy,w,h,color,alpha):
    l=max(0,int(cx-w*2.5));r=min(bg.shape[1],int(cx+w*2.5))
    b=max(0,int(cy-h*2.5));t=min(bg.shape[0],int(cy+h*2.5))
    y,x=np.mgrid[b:t,l:r]
    bg[b:t,l:r]=mix(bg[b:t,l:r],color,alpha*G((x-cx)/w)*G((y-cy)/h))
def grain_bg(w,h,tint):
    y,x=np.mgrid[:h,:w]
    return C(tint)[None,None,:]+col(noise(x,y)*5+noise(x//3,y//3)*1.7+sn(x/39+y/46)*.48)
def crystal(bg,X,Y,rgb,r):
    y,x=np.mgrid[-r:r+1,-r:r+1];d=np.hypot(x,y)
    mask=sm(1.2,.0,abs(x)*abs(y)/r*3.1)*sm(r,r*.6,d)
    fg=np.tile(C(rgb),(r*2+1,r*2+1,1))
    place(bg,np.concatenate([fg,col(mask)*255],axis=2),int(X)-r,int(Y)-r)
def snowfield(width,height,seed):
    rng=np.random.default_rng(seed)
    Y,X=np.mgrid[:height,:width]
    light=(sn(X*.009+Y*.023)+.5*c(Y*.084+X*.013)+.24*sn(X*.038-Y*.06))*.38+.38
    ground=mix([211,204,235],[255,230,209],sm(-.25,.94,light))
    for i in range(150):
        x,y=rng.random(2)*[width,height]
        w=rng.uniform(2,24);h=w*rng.uniform(.22,.65)
        ellipse(ground,x,y,w,h,[165,152,206],.08)
        ellipse(ground,x,y+h*.9,w,h*.54,[255,248,226],.46)
    for i in range(98):
        x,y=rng.random(2)*[width,height]
        crystal(ground,x,y,[255,252,236],int(rng.uniform(1.5,4.5)))
    for x,y,r in [(.06,.15,8),(.45,.44,8),(.83,.88,6),(.95,.38,10),(.28,.10,6),(.098,.78,5)]:
        crystal(ground,x*width,y*height,[255,253,232],r)
    return ground+col(noise(X,Y)*5)
# Four equal-scale studio views.
Wsheet=1600
board=grain_bg(Wsheet,1634,[255,241,220])
Y,X=np.mgrid[:560,:Wsheet]
cloud=sm(408,541,Y+8*sn(X/120))*G((Y-497)/48)
board[:560]=mix(board[:560],[255,216,194],cloud*.52)
scene.frame_set(1)
for n,(cx,angle,tilt) in enumerate([(236,0,0),(552,90,0),(909,180,0),(1415,-36,7)]):
    ink(red)
    view=down(render('studio'+str(n),angle,tilt,1100,1080,1.57,(0,0,.68)))
    Y,X=np.where(view[:,:,3]>30)
    top=513-Y.max()+[0,0,0,3][n]
    left=cx-275
    ellipse(board,cx,516,137,15,[230,148,140],.36)
    ellipse(board,cx+4,514,110,9,[137,98,147],.54)
    ellipse(board,cx+4,512,81,5,[108,63,87],.41)
    place(board,view,left,top)
# Test the game distance on an illustrated patch of afternoon snow.
field=snowfield(596,357,16)
for i,(frame,color,direction,dist,cx,cy) in enumerate([(13,teal,38,6.8,425,137),(3,red,147,5.7,145,207)]):
    ink(color);scene.frame_set(frame)
    view=down(render('game'+str(i),direction,31,640,640,dist*.97,(0,0,.68),dist))
    savepic('tmp/gamescale'+str(i)+'.png',flat(view))
    # at a 900 px display height
    large=down(render('distance'+str(i),direction,31,620,620,dist*.97*310/900,(0,0,.68),dist))
    ellipse(field,cx+17,cy+int(495/dist),82,24,[128,106,173],.47)
    ellipse(field,cx,cy+int(528/dist),47,14,[120,81,122],.42)
    place(field,large,cx-155,cy-155)
board[558:915,976:1572]=field
# Photograph six poses at the 2 m selection distance. Unlink the action
# temporarily so the sampled blink cannot overwrite a wink or widened eyes.
scene.frame_set(1)
idle=rig.animation_data.action
rig.animation_data.action=None
portraits=[
    ('open', snow, -6, 2, 0, 28,558,458,357,1.015,[247,219,190]),
    ('blink',snow,  8, 4, 1,502,558,458,357,1.015,[242,210,188]),
    ('grin',red,    9, 1,-4, 28,932,374,357,.854,[246,215,183]),
    ('pout',teal,  -5, 4, 3,418,932,374,357,.854,[230,212,216]),
    ('scream',red,  4,-4,-2,808,932,374,357,.854,[249,212,180]),
    ('tongue',teal,-21,4, 0,1198,932,374,357,.854,[241,212,193]),
]
for name,color,direction,elev,tilt,x0,y0,w,h,framing,tint in portraits:
    expression(name)
    rotate('head',(0,1,0),tilt)
    if y0==932:rotate('tail1',(0,1,0),-35)
    bpy.context.view_layer.update()
    checks()
    ink(color)
    poseview=down(render('portrait_'+name,direction,elev,w*2,h*2,framing,(tilt*.004,-.055,1.001),2.0))
    layer=grain_bg(w,h,tint)
    ellipse(layer,w*.42,h*.57,w*.48,h*.70,[255,235,199],.52)
    place(layer,poseview,0,0)
    board[y0:y0+h,x0:x0+w]=layer
expression('open')
rig.animation_data.action=idle
scene.frame_set(1)
# The painted roster, full width including both outermost tails.
line=resize(readpic('out/lineup.png')[:,:,:3],1600)[83:428]
fade=sm(0,35,np.arange(len(line)))[:,None]
board[1289:]=mix(board[1289:],line,fade)
savepic('out/sheet.png',board)

