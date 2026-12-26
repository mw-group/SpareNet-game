from asset import C,Pub,File,output
from motion import pose,lengths
import numpy as np

paths=['translation','rotation','scale']
joins=[('call',33,'choke',0),('open',66,'killed',0),('killed',48,'rise',0)]
starts=['notice','call','hurt','open','die']
ends=['notice','call','choke','hurt','rise']
def tracks():
    src=File();idle=src.channels()
    data={}
    for name,n in lengths.items():
        frames=[pose(name,i) for i in range(n+1)]
        chan=data[name]={}
        for j,b in enumerate(C.bones,1):
            for path,track in zip(paths,zip(*(Pub.local(b,p) for p in frames))):
                key=(j,path)
                a=np.array(track)
                # Match the idle seam tangent, including the little finger beat.
                if name in starts:
                    a[0]=idle[key][0]
                    a[1]=idle[key][1]
                if name in ends:
                    a[-1]=idle[key][0]
                    a[-2]=idle[key][-2]
                if path=='rotation':
                    for i in range(1,len(a)):
                        if a[i]@a[i-1]<0:a[i]*=-1
                if j==1:a[:]=idle[key][0]
                chan[key]=a
    for a,i,b,j in joins:
        for key in data[b]:
            v=data[a][key][i]
            if key[1]=='rotation' and v@data[b][key][j]<0:data[b][key]*=-1
            data[b][key][j]=v
    return data
if __name__=='__main__':File().write(tracks())
