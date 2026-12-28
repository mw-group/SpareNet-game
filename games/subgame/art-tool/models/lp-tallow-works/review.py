from inspectset import *
# Contact sheet with distance scaled for a 900px high viewport, 55 degree vertical FOV.
def check_views():
    W,H=245,358
    sheet=Image.new('RGB',(W*7,2*H+256),(50,61,75))
    for i,tag in enumerate(names):
        obs,tex,_=load('out/p-'+tag+'.glb')
        for j,(a,e) in enumerate([(-math.pi/2,.06),(-.78,-.24)]):
            im=turn(obs,tex,a,e,W*2,H*2)
            sheet.paste(im.resize((W,H),Image.Resampling.LANCZOS),(W*i,j*H))
        size=900/(2*math.tan(math.radians(27.5))*20)
        im=turn(obs,tex,.365,.015,W*3,210*3,s=size*3)
        sheet.paste(im.resize((W,210),Image.Resampling.LANCZOS),(W*i,2*H))
    sheet.save('tmp/review.png')
if __name__=='__main__':check_views()
