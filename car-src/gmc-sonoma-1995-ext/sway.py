"""Rear sway bar mockup for Kinger: a 4-door Blazer bar behind the axle, hung from ZQ8/Xtreme style frame brackets. Not on the truck yet.

    python3 car-src/gmc-sonoma-1995-ext/build.py sway               # builds model/sway.glb.txt

One U-bolt per side around the axle, clamp behind it, arms that rise to an eye at the end, links with an eye at both ends: GM drawings of the
4-door bar (Chilton Blazer 8-29, GM 2001-02 rear suspension), looked at only. Layout: photos of a reproduction bracket kit on a frame and of rear bars on trucks, looked at only. The ends and links sit outboard of the
shocks and inboard of the leaf springs, behind the top of the shock: video of a Blazer bar on a 1995 S10 (youtube.com/watch?v=ih3ZN3W4uH8), looked at only. Link length: 170 mm between
the eyes, read from one catalog listing. No manual gives the width of the bar. Everything else is an estimate until the real bar and frame are measured: SPAN, ARM and the brackets.
"""
import math

from chassis import paints, rail
from engine import bolt, hose, lathe, soft

L, END = -31.2, -41.0                                                           # rear axle, back end of the frame
R = .115                                                                        # 23 mm bar
SPAN = 4.02                                                                     # middle of the truck to the hole at the end of the bar
CLAMP = 2.15
ARM = 3.60                                                                      # axle to the end holes
LINK = 1.70
Y = 3.40
UP = 3.15                                                                       # the eye sits lower than the clamps
EYE = 3.72                                                                      # the link hangs on the inner side of the bar's end
Z = L - ARM


def bar(p, m, k):
    half = [(CLAMP + .3, Y, L - .56), (CLAMP, Y, L - .50), (CLAMP - .30, Y, L - .52), (1.60, Y, L - .85), (1.15, Y, L - 1.42)]
    arm = [(SPAN, UP - .02, Z + .16), (SPAN, UP - .08, Z + .5), (SPAN, 2.98, L - 2.0), (3.80, 2.92, L - 1.45), (3.35, 2.92, L - 1.25), (2.85, 3.08, L - .95)]   # dips under the shock
    left = arm + half
    hose(p, left + [(0, Y, L - 1.5)] + [(-x, y, z) for x, y, z in left[::-1]], R, k['frame'], 18, 160)
    for s in (1, -1):                                                           # flattened ends with a hole
        lathe(p, (s * (SPAN - .06), UP, Z), (s, 0, 0), [(.075, 0), (.21, 0), (.21, .12), (.075, .12), (.075, 0)], k['frame'], 28)


def clamps(p, m, k):
    for s in (1, -1):
        x = s * CLAMP
        lathe(p, (x - .17, Y, L - .50), 'x', [(R, 0), (.20, 0), (.20, .34), (R, .34)], k['rubber'], 24)
        soft(p, (x - .16, Y - .30, L - .75), (x + .16, Y + .30, L - .70), .02, k['frame'])
        for t in (1, -1):
            soft(p, (x - .16, Y + t * .24 - .025, L - .74), (x + .16, Y + t * .24 + .025, L - .30), .02, k['frame'])
        for q in (0,):                                                          # the U-bolt around the axle tube
            a = [(x + q, 3.44 + .345 * math.sin(t), L + .345 * math.cos(t)) for t in [math.pi * (i / 10 - .5) for i in range(11)]]
            hose(p, [(x + q, a[0][1], L - .62)] + a + [(x + q, a[-1][1], L - .62)], .045, m['steel'], 10, 60)
            soft(p, (x + q - .07, Y - .36, L - .66), (x + q + .07, Y + .44, L - .61), .02, k['frame'])
            for y in (a[0][1], a[-1][1]):
                bolt(p, (x + q, y, L - .66), (0, 0, -1), .07, m)


def links(p, m, k):
    for s in (1, -1):
        for y in (UP, UP + LINK):
            lathe(p, (s * EYE, y, Z), 'x', [(.07, -.17), (.20, -.17), (.20, .17), (.07, .17)], k['rubber'], 26)
            lathe(p, (s * EYE, y, Z), 'x', [(.20, -.14), (.235, -.14), (.235, .14), (.20, .14)], k['frame'], 26)
        lathe(p, (s * EYE, UP + .22, Z), 'y', [(.075, 0), (.075, LINK - .44)], k['frame'], 18)
        for y, a, b in ((UP, EYE - .24, SPAN + .10), (UP + LINK, EYE - .24, EYE + .26)):
            lathe(p, (s * a, y, Z), (s, 0, 0), [(0, 0), (.06, 0), (.06, b - a), (0, b - a)], m['steel'], 14)
            bolt(p, (s * a, y, Z), (-s, 0, 0), .10, m)
            bolt(p, (s * b, y, Z), (s, 0, 0), .10, m)


def brackets(p, m, k):
    x, y, h = rail(L, END)
    top = UP + LINK
    floor = lambda z: y(z) - h(z) / 2                                           # bottom of the frame rail
    for s in (1, -1):
        box = lambda a, b, r=.02: soft(p, tuple(min(u, v) for u, v in zip(a, b)), tuple(max(u, v) for u, v in zip(a, b)), r, k['tank'])
        for e in (EYE - .22, EYE + .19):                                        # ears of the cradle
            box((s * e, top - .24, Z - .30), (s * (e + .04), top + .30, Z + .24))
        box((s * (EYE - .22), top + .27, Z - .30), (s * (EYE + .23), top + .31, Z + .24))
        box((s * (EYE - .22), top - .10, Z - .34), (s * (EYE + .23), top + .31, Z - .30))
        fl = floor(Z) + .07
        box((s * (EYE + .19), fl, Z - .26), (s * (EYE + .23), top, Z + .20))     # down to the lip of the frame, and out over it
        box((s * (EYE + .19), fl, Z), (s * (x(Z) + .28), fl + .04, Z + .75))
        box((s * (EYE - .46), top + .06, Z - .34), (s * (EYE - .18), top + .62, Z - .30))                       # two tabs on the crossmember
        box((s * (EYE - .64), top - .22, Z - .34), (s * (EYE - .22), top + .06, Z - .30))
        for a, b in ((EYE - .32, top + .46), (EYE - .44, top - .08)):
            bolt(p, (s * a, b, Z - .42), (0, 0, -1), .09, m)
        bolt(p, (s * (x(Z) + .05), floor(Z + .4) - .01, Z + .4), (0, -1, 0), .09, m)


def gusset(p, m, k):
    """End of the crossmember that the kit's photos show at the bracket. Not seen on Kinger yet."""
    top = UP + LINK
    for s in (1, -1):
        a, b = sorted((s * 2.7, s * 4.0))
        soft(p, (a, top - .35, Z - .42), (b, top + .66, Z - .345), .02, k['frame'])


def build(out_path):
    import sonoma_model as sm
    sc = sm.GlbScene()
    sc.outward = True
    m = sm._make_materials(sc, sm.SPECS['ext']['paint'])
    k = paints(sc)
    for name, make in (('rear_sway_bar', bar), ('rear_sway_clamps', clamps), ('rear_sway_links', links), ('rear_sway_brackets', brackets), ('rear_sway_crossmember', gusset)):
        make(sc.part(name), m, k)
    used = sorted({q for p in sc.parts for q in p.prims})
    sc.materials = [sc.materials[i] for i in used]
    for p in sc.parts:
        p.prims = {used.index(q): v for q, v in p.prims.items()}
    sc.export_glb(out_path)
