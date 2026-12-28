tiles={
'face':(392,136),'dress':(336,154),'sleeve':(120,86),'hay':(112,64),'scarf':(214,58),'straw':(386,139),'crown':(86,86),
'blue':(218,71),'red':(218,71),'yellow':(218,71),'back':(122,42),'cap':(90,54),
'pole':(108,310),'post':(130,295),'beam':(324,84),'rope':(40,205),'seat':(203,81),'rail':(186,22),'rings':(47,47),
'scope':(189,258),'lens':(80,80),'leg':(72,165),'mount':(94,48),
'stone0':(85,137),'stone1':(94,141),'stone2':(93,142),'stone3':(82,135),
'pond':(281,225),'pad':(99,99),'petal':(64,61),'reed':(62,126),'pollen':(34,34),'leaf':(46,79),
'bamboo':(40,187),'hub':(52,52),
**{'fan'+str(i):(68,85) for i in range(6)},**{'flower'+str(i):(53,53) for i in range(3)}
}
def pack(scale,method,gap=10):
    free=[(0,0,1024,1024)]
    rects={}
    sizes={k:(int(w*scale)+gap,int(h*scale)+gap) for k,(w,h) in tiles.items()}
    for key in sorted(sizes,key=lambda k:-method(*sizes[k])):
        options=[]
        for x,y,w,h in free:
            for r,(a,b) in enumerate([sizes[key],sizes[key][::-1]]):
                if a<=w and b<=h:
                    options.append((min(w-a,h-b),max(w-a,h-b),y,x,a,b,r))
        if not options:return
        _,__,y,x,a,b,r=min(options)
        rects[key]=(x+gap/2,y+gap/2,a-gap,b-gap,r)
        new=[]
        for X,Y,W,H in free:
            if X+W<=x or X>=x+a or Y+H<=y or Y>=y+b:new.append((X,Y,W,H))
            else:
                if x>X:new.append((X,Y,x-X,H))
                if x+a<X+W:new.append((x+a,Y,X+W-x-a,H))
                if y>Y:new.append((X,Y,W,y-Y))
                if y+b<Y+H:new.append((X,y+b,W,Y+H-y-b))
        free=[(X,Y,W,H) for X,Y,W,H in set(new) if not any(x0<=X and y0<=Y and X+W<=x0+w0 and Y+H<=y0+h0 and (X,Y,W,H)!=(x0,y0,w0,h0) for x0,y0,w0,h0 in new)]
    return rects
def get():
    for i in range(125,50,-1):
        for m in [max,lambda x,y:x*y,lambda x,y:x+y,min]:
            p=pack(i/100,m)
            if p:return p
atlas=get()
if __name__=='__main__':print(sum(w*h for w,h in tiles.values()),sum(w*h for x,y,w,h,r in atlas.values()),atlas)
