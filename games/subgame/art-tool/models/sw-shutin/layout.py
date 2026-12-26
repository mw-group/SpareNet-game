# Upper-left pixel coordinates, maps in reading order. Each rectangle
# is one chart. Long, narrow cabinet returns occupy the gutters.
charts={}
def rect(n,x,y,w,h):
    charts[n]=(x,y,w,h)
for i,k in enumerate('RL'):
    rect('door'+k,5+155*i,5,145,516)
    rect('side'+k,541+114*i,5,104,436)
    rect('inside'+k,769+113*i,5,103,436)
    rect('edge'+k,995+i*17,5,7,436)
    rect('coat'+k,865+i*82,530,72,256)
    rect('sock'+k,521+i*97,530,87,245)
    rect('arm'+k,715+i*75,530,65,337)
    rect('palm'+k,522+i*96,785,86,82)
    rect('pull'+k,864+i*81,796,71,26)
    rect('sole'+k,864+i*80,832,70,35)
    for j in range(5):
        rect(k+str(j),521+50*j,877+i*73,40,63)
rect('board',315,5,216,436)
rect('cornice',315,451,349,31)
rect('base',315,492,349,29)
rect('reveal',674,451,344,24)
rect('lining',674,485,344,35)
rect('face',5,531,250,231)
rect('gown',265,531,246,488)
rect('dark',5,772,143,160)
rect('lid',5,942,143,77)
rect('returns',158,772,97,247)
rect('under',772,877,113,40)
rect('rimR',772,927,113,17)
rect('rimL',772,954,113,17)
rect('roof',895,877,123,94)
rect('threshold',772,981,90,38)
rect('rebate',872,981,146,38)
