# sections across pillar: planes normal to the post direction
import bpy,numpy as np,sys,cv2
FS={'/tmp/w/del3/x_exterior.blend':['windshield_frame','windshield_molding','windshield_glass','front_fender','soft_top','cowl_grille'],'/tmp/w/s2/nb/x_door.blend':['door_shell','door_quarter_glass','door_quarter_glass_weatherstrip','door_weatherstrip','door_glass','door_front_guide','door_front_guide_run','door_trim']}
def load():
    bpy.ops.wm.read_factory_settings(use_empty=True);R={}
    for f,n in FS.items():
        with bpy.data.libraries.load(f) as (a,b): b.objects=[x for x in a.objects if x in n]
        for o in b.objects: bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update()
        for o in b.objects:
            m=o.data;m.calc_loop_triangles();v=np.array([o.matrix_world@x.co for x in m.vertices]);R[o.name]=(v,np.array([t.vertices for t in m.loop_triangles]))
    return R
def cut(v,t,p,n):
    d=(v-p)@n;S=[]
    a=d[t];k=(a.min(1)<0)&(a.max(1)>=0)
    for tr,da in zip(t[k],a[k]):
        q=[]
        for i,j in((0,1),(1,2),(2,0)):
            if (da[i]<0)!=(da[j]<0): q.append(v[tr[i]]+(v[tr[j]]-v[tr[i]])*da[i]/(da[i]-da[j]))
        if len(q)==2:S.append(q)
    return np.array(S)
COL={'windshield_frame':(150,80,60),'windshield_molding':(0,160,0),'windshield_glass':(200,200,0),'front_fender':(255,100,0),'soft_top':(0,0,0),'cowl_grille':(120,120,120),'door_shell':(0,0,230),'door_quarter_glass':(230,200,0),'door_quarter_glass_weatherstrip':(200,0,200),'door_weatherstrip':(0,140,255),'door_glass':(180,220,0),'door_front_guide':(100,100,255),'door_front_guide_run':(150,150,150),'door_trim':(130,160,200),'windshield_side_seal':(20,120,20)}
def draw(R,p,n,ex,ey,half=8,W=640,lab=''):
    im=np.full((W,W,3),255,np.uint8);s=W/2/half
    for g in range(-int(half),int(half)+1):
        cv2.line(im,(int(W/2+g*s),0),(int(W/2+g*s),W),(225,225,225),1);cv2.line(im,(0,int(W/2+g*s)),(W,int(W/2+g*s)),(225,225,225),1)
    for k,(v,t) in R.items():
        S=cut(v,t,p,n)
        for a,b in S:
            f=lambda q:(int((W/2+(q-p)@ex*s)*8),int((W/2-(q-p)@ey*s)*8))
            cv2.line(im,f(a),f(b),COL.get(k,(0,0,0)),2 if 'seal' not in k else 2,cv2.LINE_AA,3)
    cv2.circle(im,(W//2,W//2),3,(0,0,0),-1);cv2.putText(im,lab+str(p.round(1)),(5,18),0,.5,(0,0,0),1);return im
