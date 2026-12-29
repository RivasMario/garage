"""Camshaft position sensor: solids.py builds it from this shape, drive.py cuts the room for it in the timing cover."""
import numpy as np
from csg import rod,union,pipe
from cams import W
def _c(u,v,z):S=1500/2576;return np.array(W((u/1.5+600)*S,(v/1.5+650)*S,z=z))                                                  # seen in photo 0223
_q=_c(650,300,-7.4);CAMS=((np.array([_c(640,290,-6.5),_c(690,320,-6.8)]),1.0),(np.array([_c(650,300,-6.7),_q+(1.4,3,-1.0),_q+(3.4,6.5,-1.8)]),.8))
def cam_sensor(gap=0):
    """body of the cam position sensor and its foot in the head; gap = that much wider all round, as the hole for it"""
    return union([pipe(p,r+gap,24) for p,r in CAMS]+([rod(p[-1]-(p[-1]-p[-2])*.05,p[-1]+(p[-1]-p[-2])*.03,r+gap,24) for p,r in CAMS[1:]] if gap else []))

