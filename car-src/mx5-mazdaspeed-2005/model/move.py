"""Moves a part and all that hangs on it: joints and meshes, on both sides of the car. Run it on a copy of model-src, then ./check_all.sh.
  python3 model/move.py PART[,PART..] x,y,z [--stay PART,..]     cm, car axes: x driver's side, y rearward, z up.
  python3 model/graph.py move PART x,y,z                         only says what would happen
What comes along: the parts that nothing else holds to the body. Name more parts to take them along (a console with its tunnel), or --stay for one that shall not.
A joint goes with the part that carries (a). What stays and touches a moved part is listed: it has to fit again.
Hoses and wires are routed again by the build (bay) or by their job. Cameras and labels of the app follow by themselves (`was`)."""
import glob,json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,graph
from mathutils import Matrix,Vector as V
ROOT=graph.ROOT
def blends():
    """every file that holds finished meshes, and the last build, so that the checks can run right away"""
    return sorted(glob.glob(ROOT+'/parts/*.blend')+glob.glob(ROOT+'/jobs/*/x_*.blend')+glob.glob(ROOT+'/work/solids.blend')+glob.glob(ROOT+'/work/sys_*.blend'))
def names(f):
    with bpy.data.libraries.load(f) as(a,b):return [o.split('.')[0] for o in a.objects]
def shift(f,D):
    """moves the objects of file f that are in D -> their names"""
    packed=open(f,'rb').read(4)==b'\x28\xb5\x2f\xfd';bpy.ops.wm.open_mainfile(filepath=f);n=[]
    for o in bpy.data.objects:
        k=o.name.split('.')[0]
        if k in D and not(o.parent and o.parent.name.split('.')[0] in D):o.matrix_basis=Matrix.Translation(V(D[k]))@o.matrix_basis;n.append(k)     # matrix_world is empty in a file without a scene
    bpy.ops.wm.save_mainfile(compress=packed);return n
def joints(at):
    """writes the new places into the files of the joints, in the layout they have"""
    for f in graph.files():
        t=open(f).read();d=json.loads(t);hit=[i for i in at if i in d]
        if not hit:continue
        way=next((w for w in WAYS if w(d).strip()==t.strip()),WAYS[0])
        for i in hit:d[i]['at']=at[i]
        open(f,'w').write(way(d)+'\n'*t.endswith('\n'))
WAYS=[lambda d,e=e:'{\n'+',\n'.join(f' {json.dumps(i)}: {json.dumps(j,ensure_ascii=e)}' for i,j in d.items())+'\n}' for e in(False,True)]+[lambda d,n=n,e=e:json.dumps(d,indent=n,ensure_ascii=e) for n in(1,2,0,None) for e in(False,True)]
def main():
    a=sys.argv[1:];stay=a[a.index('--stay')+1].split(',') if '--stay' in a else []
    if len(a)<2:raise SystemExit(__doc__)
    F={f:names(f) for f in blends()};c=graph.Car(names={n for L in F.values() for n in L});D,at=graph.told(c,a[0].split(','),[float(x) for x in a[1].split(',')],stay)
    done={}
    for f,L in F.items():
        if set(L)&set(D):done[f]=shift(f,D)
    joints(at);kept={n for f,L in done.items() if '/work/' not in f for n in L};drawn=sorted(set(D)-kept)
    for f,L in done.items():print('moved in',os.path.relpath(f,ROOT),'|',len(L))
    if drawn:print('drawn by a script of model/, look there whether it takes its place from the joint:',', '.join(drawn))
if __name__=='__main__':main();sys.stdout.flush();os._exit(0)
