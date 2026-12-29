"""Oil change parts that are not in Codex's group 8c: the threaded pipe of the oil filter and the blade of the dipstick."""
import csg,anchors as A
from mathutils import Vector as V
from csg import X,thread
def stud():
    """threaded pipe that carries the oil cooler and the filter, page 6304"""
    c=A.at('oil_cooler.oil_filter');return thread((c.x+1.5,c.y,c.z),(c.x-1.6,c.y,c.z),.8,.15,'steel',28)-X(c.x+1.6,c.x-1.7,c.y,c.z,.52,24)
def blade():
    """upper 7 cm of the dipstick blade, inside its tube, so the tube isn't empty when the dipstick is pulled. Follows the line from the mouth down"""
    c=A.at('dipstick_tube.dipstick');d=V((-.16,.49,-.85)).normalized();return csg.prism([(0,-.22),(0,.22),(7.6,.22),(7.6,-.22)],.1,c-d*.6,d.cross(V((1,0,0))).normalized(),d)
