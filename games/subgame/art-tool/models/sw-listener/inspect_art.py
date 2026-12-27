from atlas import *
from draw import capture
from PIL import Image
def board(atlas,P=P,F=F,UV=UV):
 result=Image.new('RGB',(1860,1520),(171,167,160))
 for i,(x,y,w,h,z,a,b,c) in enumerate([(0,0,814,963,.434,0,0,(0,450,1050)),(814,0,584,554,.637,-20,7,(60,477,1323)),(1398,0,462,963,.418,-90,0,(0,488,1050)),(814,554,584,409,.45,-41,15,(-306,545,668)),(0,963,465,557,.248,-47,0,(0,450,1050)),(465,963,465,557,.248,50,0,(0,450,1050)),(930,963,465,557,.248,-138,0,(0,450,1050)),(1395,963,465,557,.248,180,0,(0,450,1050))]):
  im=Image.fromarray(capture(P,F,UV,atlas,w*2,h*2,z*2,a,b,c)).resize((w,h),Image.Resampling.LANCZOS)
  result.paste(im,(x,y),im)
 return result
if __name__=='__main__':board(np.asarray(Image.open('tmp/paper.jpg'))).save('tmp/art.jpg',quality=95)
