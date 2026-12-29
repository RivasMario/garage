import sys;sys.path.insert(0,'/root/pl/z4/r3')
from v import *
F=('battery','rear','wires');H=['speaker_','lock_trunk_lid','lock_trunk_panel','soft','trunk_lid','rear_spoiler','spoiler','badge','trunk_emb','rear_fender','rain','rear_deck','fuel_lid','fuel_cap','hood','front','cowl','wind','side','antenna']
def S(f,view,c,w,res=(1200,900),lo=(-999,)*3,hi=(999,)*3,hide=(),only=None):shot(f,nb(only,H+list(hide),lo,hi,.55)+mine(F),view,c,w,res)

def V(f,d,c,w,res=(1000,900),**k):
    d=np.array(d,float);d/=np.linalg.norm(d);r=np.cross((0,0,1),d);S(f,(r,np.cross(d,r)),c,w,res,**k)
def grid_(f,n):
    a=[Image.open(f'/root/pl/z4/r3/w/q{i}.png') for i in range(1,n+1)];I=Image.new('RGB',(2000,900*((n+1)//2)));[I.paste(a[i],(i%2*1000,i//2*900)) for i in range(n)];I.save(f'/root/pl/z4/r3/w/{f}.png')
