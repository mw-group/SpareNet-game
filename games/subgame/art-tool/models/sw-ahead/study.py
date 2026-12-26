from preview import *
def heads():
 sequence([render(size=(464,416),az=a,el=e,height=.308,aim=(0,.014,1.686),bg=bg,aa=3) for a,e,bg in [(0,0,(139,136,130)),(-47,0,(40,38,36)),(-90,0,(205,201,193)),(90,0,(0,0,0)),(172,3,(139,136,130)),(10,49,(139,136,130))]],'tmp/p-head.png',3)
def robes():
 sequence([render(size=(530,490),az=a,el=e,height=.756,aim=(0,0,1.29),bg=bg,aa=3) for a,e,bg in [(0,0,(139,136,130)),(-39,0,(40,38,36)),(-90,0,(205,201,193)),(90,0,(0,0,0)),(180,3,(139,136,130)),(135,10,(139,136,130))]],'tmp/p-cloth.png',3)
def test():
 sequence([render(size=(445,736),az=a) for a in [0,90,180,-36]],'tmp/p-test.png',4)
def seat():
 sequence([render(sample(clips,n,t/30),size=(530,556),az=a,el=e,height=1.25,aim=(0,.17,.5),bg=bg,aa=3) for n,t,a,e,bg in [('talk',10,0,26,(0,0,0)),('talk',54,-34,20,(139,136,130)),('stay',29,18,17,(205,201,193))]],'tmp/p-seat.png',3)
if __name__=='__main__':
 for n in sys.argv[1:]:globals()[n]()
