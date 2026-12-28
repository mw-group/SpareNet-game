tiles={
'ruler':(556,82), 'blue':(226,86),'red':(226,86),'yellow':(380,95),'wood':(130,92),'ferrule':(76,92),'pink':(50,92),
'greenfoot':(112,94),'goldfoot':(112,94),
'side':(118,90),'pages':(232,76),
'arrow':(160,160),'pin':(60,60),'sticky':(146,146),'star':(160,154),'stamp':(184,222),
'gold':(180,62),'cream':(178,36),'edge':(100,32),'key':(124,124),
'parcel':(144,140),'parcelTop':(132,132),'ribbon':(120,46),
'axle':(144,144),'tire':(200,74),'rod':(100,46),
'plane':(108,186),'fold':(120,74),'crane':(156,122),'neck':(86,100),
'glass':(206,206),'handle':(178,96),'rim':(204,66),
'ceramic':(220,82),'redpan':(138,138),'bluepan':(138,138),'goldpan':(138,138)
}
for i in range(5):tiles['book'+str(i)]=(184,60);tiles['cover'+str(i)]=(84,92)
def pack(scale=1):
    space=[(0,0,1024,1024)]
    placed={}
    for key,(w,h) in sorted(tiles.items(),key=lambda a:-max(a[1])):
        w,h=round(w*scale)+10,round(h*scale)+10
        cand=[(min(a-u,b-v),max(a-u,b-v),x,y,u,v) for x,y,a,b in space for u,v in [(w,h),(h,w)] if u<=a and v<=b]
        if not cand:return
        _,_,x,y,u,v=min(cand)
        placed[key]=(x+5,y+5,w-10,h-10,u!=w)
        avail=[]
        for i,j,a,b in space:
            if x+u<=i or y+v<=j or i+a<=x or j+b<=y:avail.append((i,j,a,b))
            else:
                if x>i:avail.append((i,j,x-i,b))
                if y>j:avail.append((i,j,a,y-j))
                if x+u<i+a:avail.append((x+u,j,i+a-x-u,b))
                if y+v<j+b:avail.append((i,y+v,a,j+b-y-v))
        space=[s for s in set(avail) if not any(t!=s and t[0]<=s[0] and t[1]<=s[1] and t[0]+t[2]>=s[0]+s[2] and t[1]+t[3]>=s[1]+s[3] for t in avail)]
    return placed
for i in range(115,50,-1):
    table=pack(i/100)
    if table:break
def at(k,u,v):
    x,y,w,h,r=table[k]
    a,b=(w-1)*max(min(u,1),0),(h-1)*max(min(v,1),0)
    if r:a,b=b,a
    return ((x+.5+a)/1024,1-(y+.5+b)/1024)
if __name__=='__main__':print(i, sum(w*h for x,y,w,h,r in table.values())/1048576,table)
