"""Assemble the two emission renders. No relighting or colour grade."""
from PIL import Image, ImageDraw
from math import sin,cos,pi
def sheet():
    height=820
    a=Image.new('RGB',(1600,height*2+74),(22,47,46))
    for i,y in enumerate([0,height+74]):
        b=Image.open('tmp/plate%d.png'%i).convert('RGB')
        a.paste(b.resize((1600,height),Image.Resampling.LANCZOS),(0,y))
    # Small, hand-lettered name cartouche drawn on the separator.
    s=4
    b=Image.new('RGB',(1600*s,74*s),(22,43,39))
    d=ImageDraw.Draw(b)
    gold=(214,166,97);bone=(252,229,176)
    def ellipse(l,t,r,bot,col):
        d.ellipse(tuple(round(c*s) for c in (l,t,r,bot)),fill=col)
    def line(pts,col,width=1):
        d.line([(round(s*x),round(s*y)) for x,y in pts],fill=col,width=round(width*s),joint='curve')
    def shape(pts,col):
        d.polygon([(round(s*x),round(s*y)) for x,y in pts],fill=col)
    for y in (4,69):line([(0,y),(1600,y)],gold,1)
    for sign in (-1,1):
        line([(800+sign*81,37),(800+sign*685,37)],gold,1)
        for x in [75,695]:
            u=800+sign*x
            shape([(u-5,37),(u,33),(u+5,37),(u,41)],gold)
    def upright(x):
        shape([(x,50),(x,28),(x-4,27),(x-4,26),(x+5,23),(x+5,49),(x+10,51),(x+10,52),(x-4,52),(x-4,51)],bone)
    def arch(x):
        line([(x+3,36),(x+6,29),(x+10,26),(x+14,25),(x+17,26),(x+20,30)],bone,2.4)
        shape([(x+12,25),(x+16,28),(x+17,32),(x+17,49),(x+14,51),(x+14,52),(x+26,52),(x+26,51),(x+22,49),(x+22,31),(x+21,28),(x+18,25),(x+14,24)],bone)
    upright(742)
    line([(745,36),(747,31),(751,26),(755,25)],bone,2.4)
    ellipse(752,24,759,31,bone)
    for x in [774,805]:
        ellipse(x-13.4,23.5,x+13.4,52.5,bone)
        shape([(x+7.9*cos(t)+1.1*sin(t),38+12.6*sin(t)) for i in range(128) for t in [i*pi/64]],(22,43,39))
    upright(826);arch(826);arch(843)
    a.paste(b.resize((1600,74),Image.Resampling.LANCZOS),(0,height))
    a.save('out/sheet.png')
if __name__=='__main__':sheet()
