from preview import *
def proof():
 bg=Image.new('RGB',(1200,1280),'#e9e4d6')
 for n,(k,h) in enumerate([('house-a',245),('house-b',245),('winder',359),('wheel',200),('pump',222)]):
  for j in range(2):
   a=26 if k!='wheel' else 13
   im=draw(k+('-far' if j else ''),a,12,400,h,ss=3)
   y=[0,245,490,849,1049][n]
   bg.paste(im,(j*400,y),im)
   im=draw(k+('-far' if j else ''),a,4,195,h,scale=13.5,ss=4)
   bg.paste(im,(802+j*195,y),im)
 bg.save('tmp/proof.png')
proof()
