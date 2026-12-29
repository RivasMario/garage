"""window switch and mirror switch at their final places: work/n_wsw.blend, work/n_mirror.blend (from the live, 9 cm shifted files)"""
import bpy,sys,json,mathutils;sys.path.insert(0,'/root/w/src2/model');import place
W='/root/w/src2/work/';I=json.load(open('/root/w/src2/spec/interface.json'))
place.G['mirror']=__import__('numpy').array(I['mirror_switch']['move_from_first'])
def go(src,pre,g,dst,back):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(src) as(s,d):d.objects=[n for n in s.objects if n.startswith(pre)]
    k=set()
    for o in d.objects:o.parent=None;o.matrix_basis=mathutils.Matrix.Translation((0,back,0))@o.matrix_basis;place.move(o,g);k.add(o)
    bpy.data.libraries.write(W+dst,k,fake_user=True);print(dst,[(o.name,[round(x,1) for x in o.matrix_basis.translation]) for o in k])
go('/root/w/fin2/src/jobs/windows/x_door.blend','door_window_switch','switch','n_wsw.blend',-9)
go(W+'n_mirrors_first.blend','mirror_switch','mirror','n_mirror.blend',0)
