"""Takes the door's skin and edge from the car's outer surface (exterior/model/shell.py) -> model/door_skin.npz.   python3 model/door_skin_make.py [SHELL_FOLDER]
Everything is stored on the first door's coordinates (the parts are built there and moved by door_fit.py)."""
import sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,sys.argv[1] if len(sys.argv)>1 else '/mnt/project-files/garage-app/incoming/exterior/model');sys.dont_write_bytecode=True
import numpy as np,shell
GAP=.2                                                       # from the middle of the panel gap to the door
new=lambda y,z:(77.5+1.072*(y-86),z+3.4+.014*(y-86))
old=lambda y,z:(lambda o:np.c_[o,z-3.4-.014*(o-86)])(86+(y-77.5)/1.072)
Y=np.arange(80,200.1,1.);Z=np.r_[np.arange(-55,-6,1.),np.arange(-6,4.01,.25)]
yy,zz=np.meshgrid(Y,Z,indexing='ij');b,c=new(yy,zz);X=shell.body_x(b,np.maximum(c,-55.9))
D=shell.C['door'][:,1:];t=np.gradient(D,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.c_[-t[:,1],t[:,0]]
if ((D-D.mean(0))*n).sum()>0:n=-n
E=old(*(D+n*GAP).T);E=E[E[:,1]<1.0]
np.savez(os.path.join(H,'door_skin.npz'),Y=Y,Z=Z,X=X,E=E);print('skin',X.shape,X.min().round(1),X.max().round(1),'edge',len(E),E.min(0).round(1),E.max(0).round(1),E[0].round(1),E[-1].round(1))
