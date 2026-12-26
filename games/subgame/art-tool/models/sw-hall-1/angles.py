"""Compare the actual GLB silhouettes, including the buried parts, on a 5 degree grid."""
from assess import read, Image, ImageDraw, np, math
def scan(name):
    t1=read(name)
    t2=read(name+'-far')
    def iou(a,e,n):
        sa,ca=math.sin(math.radians(a)),math.cos(math.radians(a))
        se,ce=math.sin(math.radians(e)),math.cos(math.radians(e))
        rot=np.array([[ca,-se*sa],[0,ce],[-sa,-se*ca]])*n
        A,B=t1@rot,t2@rot
        lo=np.minimum(A.min((0,1)),B.min((0,1)))-2
        size=tuple(np.ceil(np.maximum(A.max((0,1)),B.max((0,1)))-lo+3).astype(int))
        def mask(t):
            x=Image.new('1',size)
            d=ImageDraw.Draw(x)
            for tri in t-lo:
                d.polygon(tri.ravel().tolist(),fill=1)
            return np.asarray(x)
        a,b=mask(A),mask(B)
        return float(np.count_nonzero(a&b)/np.count_nonzero(a|b))
    angles=[(a,e) for e in range(-90,90,5) for a in range(0,180,5)]
    data=sorted((iou(a,e,86),a,e) for a,e in angles)
    data += [(iou(a,e,110),a,e) for e in [0,*range(-89,-68),*range(69,90)] for a in range(0,180,2)]
    data.sort()
    check=min((iou(a,e,220),a,e) for _,a,e in data[:8])
    print(name,len(data),'minimum',data[0], 'min at level',min(s for s,a,e in data if e==0),'recheck',check,flush=True)
    assert data[0][0]>=.85
if __name__=='__main__':
    for name in ['sw-buttress','sw-buttress-high']:scan(name)
