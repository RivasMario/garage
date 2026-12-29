"""Side glass of the driver's door, window closed. Car coordinates in cm (x driver's side, y rearward, z up). The passenger's glass is the mirror image."""
import math
R,CX,CZ=125.0,-46.50,-32.69        # one arc in x and z, the same for every y; it is also the way the glass travels
def glass_x(z):return CX+.2+math.sqrt(R*R-(z-CZ)**2)        # outer face; the glass is .4 thick
OUTLINE=[(137.7, 32.8), (131.6, 4.1), (130.8, 0.1), (133.9, -7.9), (174.4, -6.8), (185.2, 5.8), (186.7, 12.8), (188.3, 20.3), (189.2, 25.4), (188.8, 29.9), (186.0, 33.7), (180.4, 35.9), (164.3, 36.7), (146.1, 35.9)]        # (y, z) of the edge, from the front top corner down, round the bottom and up the rear edge
if __name__=='__main__':
    for z in(5.3,9,14,20,27,33,35):print(z,round(glass_x(z),1))
