import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
rng=np.random.default_rng(3);N=512
def noise(s,n=N):
    f=np.fft.fft2(rng.normal(size=(n,n)));k=np.hypot(*np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n)));f*=np.exp(-(k*s)**2*20);a=np.fft.ifft2(f).real;return (a-a.mean())/a.std()
def nm(h,s,name):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s;n=np.stack([-dx,dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(f'tex/{name}.png')
w=np.abs(noise(2.2));nm(np.minimum(w,1.2)+.25*noise(1),1.1,'crinkle')
nm(noise(1.6)+.7*noise(3),.45,'cast');nm(noise(.9)*.6+noise(6)*2,.16,'rubber')
y,x=np.mgrid[0:N,0:N]/N
def weave(k,kk=1):
    u=(x+y)*k;v=(x-y)*k;a=np.abs(np.sin(np.pi*u));b=np.abs(np.sin(np.pi*v));c=((np.floor(u)+np.floor(v))%2)
    return np.where(c>0,a**.6*(.75+.25*np.abs(np.sin(3*np.pi*v))),b**.6*(.75+.25*np.abs(np.sin(3*np.pi*u))))
nm(weave(8)*2,1.6,'weave');nm(weave(16)*.6+noise(4)*.05,1.0,'braid')
f=np.abs(np.sin(np.pi*x*32))**.4;nm(f*2+np.abs(np.sin(np.pi*(y*8+.35*np.sin(np.pi*x*32)))),1.5,'fins')
# brushed / scuffed aluminium colour
a=noise(3)*3+noise(25)*5+noise(1)*3;spots=(noise(3)>2.6)*-28
im=np.clip(np.stack([168+a+spots,166+a+spots,160+a+spots*1.2],-1),0,255);Image.fromarray(im.astype('uint8')).save('tex/tank.png')
# mottled stained aluminium
a=noise(14);b=noise(4);c=noise(2);base=np.array([138,136,127.]);t=np.clip(.5+.3*a+.18*b,0,1)[...,None];im=base*(.86+.22*t)+np.array([6,14,12])*np.clip(b,0,2)[...,None]
im=np.where((c>2.7)[...,None],np.array([138,148,140]),im);im+=noise(1)[...,None]*4;Image.fromarray(np.clip(im,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(.6)).save('tex/stain.png')
# belt back, 1024 tall = 11.36cm repeat
B=Image.new('RGB',(128,1024),(84,90,92));d=np.array(B).astype(float);yy,xx=np.mgrid[0:1024,0:128];tw=((xx+yy)//3%2)*((xx-yy)//3%2);n2=np.resize(noise(6),(1024,128));d+=tw[...,None]*26+n2[...,None]*13;d[:, :5]*=.6;d[:,-5:]*=.6;B=Image.fromarray(np.clip(d,0,255).astype('uint8'))
t=Image.new('RGBA',(1024,128),(0,0,0,0));g=ImageDraw.Draw(t);F=ImageFont.truetype('fonts/michroma.ttf',30);g.text((40,24),"MICRO-V",font=F,fill=(215,222,220,235));g.text((330,24),"4PK950",font=F,fill=(215,222,220,235));g.text((600,24),"K040372",font=F,fill=(215,222,220,235));g.text((40,72),"MICRO-V  4PK950  K040372",font=ImageFont.truetype('fonts/michroma.ttf',20),fill=(200,206,206,190))
al=np.array(t);al[...,3]=(al[...,3]*np.clip(.75+.35*np.resize(noise(3),(128,1024)),0,1)).astype('uint8');t=Image.fromarray(al).rotate(90,expand=True);B.paste(t,(0,0),t);B.save('tex/belt.png')
# radiator cap
s=512;C=Image.new('RGB',(s,s),(24,25,27));g=ImageDraw.Draw(C);g.ellipse((62,62,450,450),outline=(224,72,30),width=16);g.ellipse((88,88,424,424),fill=(30,31,34))
g.polygon([(150,350),(178,190),(228,190),(262,250),(312,160),(372,160),(338,350),(284,350),(300,262),(262,322),(236,322),(212,268),(200,350)],fill=(228,78,34))
cF=ImageFont.truetype('fonts/michroma.ttf',21)
import math
def arc(txt,r,a0,st,col,flip=False):
    for i,ch in enumerate(txt):
        a=a0+i*st;q=Image.new('L',(40,40));ImageDraw.Draw(q).text((20,20),ch,font=cF,anchor='mm',fill=255);q=q.rotate(-(a+90) if not flip else -(a-90),resample=3);px=int(256+r*math.cos(math.radians(a)))-20;py=int(256+r*math.sin(math.radians(a)))-20;C.paste(col,(px,py),q)
arc('1.3BAR',146,-112,9,(224,72,30));arc('WWW.MISHIMOTO.COM',214,-160,8.7,(225,225,220));arc('LIFETIME WARRANTY',214,160,-8.7,(225,225,220),True);C.save('tex/cap.png')
# sticker + tape + oilcap
K=Image.new('RGB',(512,96),(28,28,30));g=ImageDraw.Draw(K);g.text((250,14),'MISHIMOTO',font=ImageFont.truetype('fonts/orbitron.ttf',30),fill=(215,215,215));g.text((40,20),'LIFETIME',font=ImageFont.truetype('fonts/michroma.ttf',17),fill=(200,200,200));g.text((40,46),'WARRANTY',font=ImageFont.truetype('fonts/michroma.ttf',17),fill=(200,200,200));K.save('tex/sticker.png')
nm(np.abs(noise(5,N))*1.5+.12*noise(1.4),.9,'tape')
def dust(name,base,sp=5,sc=1.0):
    a=noise(26)*2.2*sc+noise(8)*1.2*sc+noise(1.2)*.9;im=np.array(base,float)[None,None]+a[...,None]*np.array([1,.97,.9]);s=noise(1.0);im=np.where((s>3.35)[...,None],im+26,im);im+=np.clip(noise(12),0,3)[...,None]*sp*.35
    Image.fromarray(np.clip(im,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(.5)).save(f'tex/{name}.png')
dust('d_rub',(38,39,40));dust('d_sh',(27,28,29),4,.7);dust('d_pl',(28,29,30),4);dust('d_br',(60,61,63),4);dust('d_pul',(66,65,62),6,1.2);dust('d_cast',(130,126,119),6,1.6)
