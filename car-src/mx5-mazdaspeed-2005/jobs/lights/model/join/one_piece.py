"""which objects are more than one piece:  python3 one_piece.py FOLDER"""
import bpy,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from lib_i import *
F=sys.argv[1]
for k in('power','lights','grommet'):
    with bpy.data.libraries.load(f'{F}/x_{k}.blend') as(a,b):b.objects=list(a.objects)
    for o in b.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in sorted(b.objects,key=lambda o:o.name):
        n,L=pieces(o)
        if n>1:print(k,o.name,n,L[:7],flush=True)
