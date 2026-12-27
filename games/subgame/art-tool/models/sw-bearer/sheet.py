"""Unlit proofs of the delivered asset, using the reference game's software rasterizer."""
from proof import *
from details import draw_details
INK=(42,39,36);RICE=(236,233,225);SOOT=(32,31,29)
W=1600
def show(aa=3):
    page=Image.new('RGB',(W,3386),paper(201))
    def ground(x,y,w,h,color):
        page.paste(color,(x,y,x+w,y+h))
    def title(t,x,y,fg=INK,size=14,align='center',spacing=2):
        text(page,t,x,y,size,fg,spacing,align)
    def bar(y,main,sub):
        ground(0,y,W,48,SOOT)
        title(main,35,y+25,RICE,16,'left',3)
        title(sub,W-35,y+25,RICE,13,'right')
    ground(0,0,W,76,SOOT)
    title('THE BEARER',37,38,RICE,32,'left',5)
    title('CARRYING CLOTH     /     14 LB',1562,39,RICE,17,'right',3)
    scene()
    for i,(a,t) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(-137,'THREE QUARTER')]):
        x=200+i*400
        im=studio.view(400,767,a,4,1.958,aa=aa)
        place(page,im,x,78,True)
        title(t,x,852)
    # Three eye-height portraits
    for i,(a,bg) in enumerate([(0,148),(-90,137),(172,126)]):
        x=int(i*W/3);w=int((i+1)*W/3)-x
        ground(x,878,w,393,paper(bg))
        im=studio.view(w,393,a,7 if i==2 else 2,.382,(0,1.65,.007),aa=aa)
        place(page,im,x+w//2,878)
    bar(1271,'FIVE METRES     /     20° DOWN','HERO     /     BEARER     /     PLATE')
    # Identical size, projection and pose in the six value studies.
    figures=[]
    for model in (h,g,P):
        studio.scene=st.meshdata([(model,j) for j in range(4)],studio.stand)
        figures.append(studio.view(176,284,180,20,2.47,(0,.924,0),distance=5,aa=aa))
    for j,bg in enumerate([(131,129,126),(0,0,0),(241,238,231)]):
        x=int(j*W/3);w=int((j+1)*W/3)-x
        ground(x,1319,w,554,bg)
        if j==1:ground(x,1596,w,277,(38,37,35))
        for c,im in enumerate(figures):
            place(page,im,x+round((c+.5)*w/3),1319)
            black=Image.new('RGBA',im.size,(0,0,0,255));black.putalpha(im.getchannel('A'))
            place(page,black,x+round((c+.5)*w/3),1590)
    bar(1873,'IN MOTION','SW-HUMAN     /     GAME CLIPS')
    ground(0,1921,W,662,paper(178))
    acts=[('ready',2,-24),('run',4,-67),('roll',3,53),('heavy',4,-54),
          ('climb',3,151),('drink',4,22),('great-heavy',4,-96),('sit-down',7,-70)]
    for i,(k,t,a) in enumerate(acts):
        scene(k,t);x=i%4*400+200;y=1921+i//4*331
        im=studio.view(378,292,a,8,margin=1.105,aa=aa)
        place(page,im,x,y+5)
        title(k.upper().replace('-',' '),x,y+307)
    bar(2583,'ON THE HERO','SINGLE PIECE SWAPS')
    ground(0,2631,W,396,paper(206))
    for j,(k,a) in enumerate(zip(['HEAD','BODY','ARMS','LEGS'],[10,166,-39,155])):
        x=200+400*j
        scene(bits=1<<j)
        place(page,studio.view(390,351,a,4,1.98,aa=aa),x,2636,True)
        title('HERO   +   '+k,x,3000)
    ground(0,3027,W,359,paper(99))
    for j,(k,a) in enumerate(zip(['HEAD','BODY','ARMS','LEGS'],[-29,-159,63,153])):
        x=200+400*j
        scene(solo=j)
        im=studio.view(376,292,a,8,margin=1.13,aa=aa)
        place(page,im,x,3041)
        title('BEARER-'+k,x,3350,RICE)
    full=Image.new('RGB',(1600,3730))
    full.paste(page.crop((0,0,1600,1873)),(0,0))
    full.paste(page.crop((0,1873,1600,3386)),(0,2217))
    draw_details(full,1873,aa=aa)
    # One cycle, omitting the duplicate closing frame. The game camera
    # stays in place as the feet come forward or disappear under the hem.
    page=Image.new('RGB',(1600,4116),(0,0,0))
    page.paste(full.crop((0,0,1600,1873)),(0,0))
    page.paste(full.crop((0,1873,1600,3730)),(0,2259))
    bar(1873,'RUN     /     FIVE METRES','REAR     /     20° DOWN')
    for i in range(7):
        scene('run',i)
        im=studio.view(228,322,180,20,2.32,(0,.86,0),distance=5,aa=aa)
        place(page,im,round((i+.5)*1600/7),1927)
    page.save('out/sheet.png')
    print('Sheet',page.size)
if __name__=='__main__':show()
