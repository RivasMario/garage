"""put the photo (left) beside a render from the same camera (right)"""
import sys,os
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));out,cam=sys.argv[1:3]
m=Image.open(out).convert('RGB');p=Image.open(f'{R}/ref/photos/{cam}.jpg').convert('RGB');s=p.width/1500
if len(sys.argv)>3:u0,v0,u1,v1=[float(x)*s for x in sys.argv[3].split(',')];p=p.crop([int(x) for x in(u0,v0,u1,v1)])
p=p.resize(m.size,Image.LANCZOS);S=Image.new('RGB',(m.width*2+8,m.height),'white');S.paste(p,(0,0));S.paste(m,(m.width+8,0));S.save(out,quality=88)
