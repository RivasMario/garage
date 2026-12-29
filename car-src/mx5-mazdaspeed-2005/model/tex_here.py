"""Pictures of materials belong to model/tex. A .blend built elsewhere still names the folder of that copy, so point them here."""
import os,bpy
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex')
def tex_here():
    for i in bpy.data.images:
        f=os.path.join(T,os.path.basename(i.filepath.replace('\\','/')))
        if i.filepath and not i.packed_file and os.path.isfile(f):i.filepath=f;i.reload()
        elif i.filepath and not i.packed_file and not os.path.isfile(bpy.path.abspath(i.filepath)):print('PICTURE MISSING',i.name,i.filepath)
