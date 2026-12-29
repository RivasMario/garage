"""Where the moving parts of the clutch pedal are when it is pressed by deg."""
import math
SWING=['clutch','pad','pad_screws','pad_nuts','stopper','bushings','clevis_pin','clevis_spacer','clevis_washer','clevis_clip'];SLIDE=['clevis','push_rod','push_rod_locknut'];PUSH=['master_piston']
PIV=(63.90,-8.31);PIN=(64.73,-12.20)
def turn(y,z,deg):
    t=math.radians(deg);a,b=y-PIV[0],z-PIV[1];return PIV[0]+a*math.cos(t)+b*math.sin(t),PIV[1]-a*math.sin(t)+b*math.cos(t)
def slide(deg):y,z=turn(*PIN,deg);return y-PIN[0],z-PIN[1]
def pose(deg):
    import bpy
    dy,dz=slide(deg)
    for n in SWING:
        o=bpy.data.objects['pedal_'+n];o.location.y,o.location.z=turn(o.location.y,o.location.z,deg);o.rotation_euler.x=-math.radians(deg)
    for n in SLIDE:o=bpy.data.objects['pedal_'+n];o.location.y+=dy;o.location.z+=dz
    for n in PUSH:bpy.data.objects['pedal_'+n].location.y+=dy
