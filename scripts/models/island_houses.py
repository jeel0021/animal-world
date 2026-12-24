"""Buildings of the island. blender -b --factory-startup --python-exit-code 1 -P scripts/models/island_houses.py -- <picture name> [...]
Each is measured from concept/buildings/<name>.webp by hull.py. Metres are its height from the ground to the highest point."""
import sys
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from hull import *

def hideout():
    h = Hull('Hideout', 'hideout', 'hideout', 6, wall=1200, size=2048)
    wood, dark, rock, moss = h.swatch(168, 640, 183, 760), h.swatch(205, 386, 300, 404), h.swatch(1360, 620, 1450, 690, 'side'), h.swatch(500, 520, 570, 531); rust, beam = h.swatch(195, 610, 235, 720), h.swatch(170, 545, 340, 554)
    X = lambda t, pts: float(np.interp(t, *zip(*pts)))
    # Rock: an uneven shell round the shed. Its outline follows both views row by row.
    left = ((180, 440), (190, 330), (215, 245), (262, 215), (300, 152), (350, 130), (400, 97), (450, 83), (500, 82), (550, 86), (600, 69), (650, 66), (725, 74), (750, 51), (800, 39), (848, 31))
    right = ((180, 642), (190, 660), (215, 766), (240, 788), (290, 834), (340, 878), (385, 902), (400, 934), (450, 949), (500, 956), (545, 976), (600, 982), (700, 979), (780, 987), (848, 994))
    fore = ((180, 150), (190, 125), (215, 104), (262, 92), (300, 88), (340, 88), (352, 108), (400, 125), (450, 126), (480, 122), (540, 150), (600, 136), (700, 130), (760, 104), (800, 68), (848, 58)); hind = ((180, 203), (240, 214), (290, 219), (304, 242), (330, 248), (430, 257), (500, 264), (590, 272), (720, 289), (848, 305))
    rows = (848, 800, 750, 705, 650, 592, 545, 500, 440, 400, 345, 300, 262, 215, 190, 180); n = 32; rings = []
    for k, y in enumerate(rows):
        a, b, c, e = (X(y, p) for p in (left, right, fore, hind)); ring_ = []
        for i in range(n):
            t = math.tau*(i+.5)/n; u, v = math.cos(t), math.sin(t); p = 2/4.8; u, v = math.copysign(abs(u)**p, u), math.copysign(abs(v)**p, v); g = 1-.012*(math.sin(i*1.2+k*.78)+1)*(0 < k < len(rows)-1)
            ring_.append(h.at((a+b)/2+u*(b-a)/2*(g if abs(v) > .9 else 1), y, (c+e)/2+v*(e-c)/2*(g if abs(u) < .97 else 1)))
        # The rear face turns into the side at the back of each stone.
        # Put the join on this arris so no strip of the rear mural is seen
        # edge-on from the side.
        for i, p in enumerate(ring_):
            if p.y/h.s > (c+e)/2:
                u = abs(2*(h.cx+p.x/h.s-a)/(b-a)-1)
                if u < .97: p.y = (e-2*u)*h.s
        rings.append(ring_)
    # Extend the top drawing into the hidden part of the crown. Keep its
    # flowers at their original aspect and blend only along bare stone.
    atlas = h.A
    sx, sy, kx, ky, l, t, r, end = atlas.at['top']
    i, j = int(sx+(r-l)*kx)+14, sy
    width = atlas.size-i-5
    assert width >= 700 and j+325 < atlas.size
    d, x = np.mgrid[:320, :width]
    x = x*(1024/width)
    def sample(view, u, v):
        ox, oy, k, m, a, b, *_ = atlas.at[view]
        return atlas.rgb[(oy+(v-b)*m).astype(int), (ox+(u-a)*k).astype(int)]
    cap = sample('back', 112+x*.78, 668-d*.82)
    u = np.clip(39+.68*x, 62, 695)
    v = 218-.68*d
    edge = sample('top', u, 512+np.clip(v, 113, 185))
    mix = np.maximum(np.clip((130-v)/16,0,1), np.clip((v-170)/14,0,1))
    mix = np.maximum(mix, np.clip((np.abs(u-380)-270)/39,0,1))
    atlas.rgb[j:j+320, i:i+width] = edge+(cap-edge)*mix[..., None]
    # At the shed the side pictures hide part of the overhang. Extend the
    # exposed stone into that margin in two spare atlas rectangles, leaving
    # the original timber and tin available to the shed itself.
    strips = [(1694, 5), (1320, 874)]
    yy, dd = np.mgrid[174:851, -10:321]
    for side, (ox, oy) in enumerate(strips):
        source = sample('left' if side else 'side', 1381-dd if side else 1200+dd, yy)
        rockwork = sample('back', 335+dd*.72, 509+(np.clip(yy, 292, 643)-350)*.64)
        limit = np.interp(yy, [180, 262, 317, 337, 425, 495, 550, 650, 720, 790],
                          [0, 10, 77, 118, 137, 143, 133, 123, 100, 18])
        fade = np.clip((limit+19-dd)/19, 0, 1)
        # Dark crevice at the turn into the back wall, with a narrow
        # transition to the rock behind it instead of a cut through a vine.
        rim = np.interp(yy, *zip(*hind))-dd
        fade = np.maximum(fade, np.clip((18-rim)/16, 0, 1))
        if side: fade *= np.clip((608-yy)/28, 0, 1)
        else: fade *= np.clip((647-yy)/40, 0, 1)
        outer = np.clip((17-rim)/15, 0, 1)[..., None]
        atlas.rgb[oy:oy+677, ox:ox+331] = (source+(rockwork-source)*fade[..., None])*(1-.28*outer)
    # Unroll the left turn of the arch into the spare space next to the
    # elevations. Fade at the outer edge of the flower cluster, following
    # the foliage instead of cutting the plant at a vertical mesh edge.
    row, col = np.mgrid[174:470, 15:305]
    stonework = sample('left', 1381-(174-col*.51), row)
    base = sample('back', 261+col*.64, 342+row*.57)
    stonework = base+(stonework-base)*np.clip((135-col)/35,0,1)[...,None]*np.clip((340-row)/32,0,1)[...,None]
    vine = sample('front', col, row)
    margin = np.interp(row, [174,252,289,337,390,438,470], [290,232,148,149,163,173,190])
    weight = np.clip((col-margin+11)/26,0,1)*np.clip((row-np.argmax(h.mask[:,:1024],axis=0)[col])/15,0,1)
    atlas.rgb[880:1176,1660:1950] = stonework+(vine-stonework)*weight[..., None]
    for name, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25))):
        im = bpy.data.images[name]
        pixels = np.ones((h.A.size, h.A.size, 4), np.float32)
        pixels[:, :, :3] = rgb[::-1]
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        im.pack()
    def top(q, n=None, i=i, j=j):
        return [((i+(h.cx+p.x/h.s)*width/1024)/atlas.size, 1-(j+p.y/h.s)/atlas.size) for p in q]
    h.m.edge = 0
    def flank(q, n):
        # The outline in the two side elevations is almost identical. Keep
        # every piece of the cliff on the same projection, including the lip.
        rightward = sum(p.x for p in q) > 0
        def pixel(p):
            y, d = h.g-p.z/h.s, p.y/h.s
            ox, oy = strips[not rightward]
            return ((ox+10+d)/atlas.size, 1-(oy+y-174)/atlas.size)
        return [pixel(p) for p in q]
    def stone(q, n):
        m = sum(q, V())/len(q)/h.s
        if n.z > .58 and m.y < 223: return top(q)
        if abs(n.x) > max(abs(n.y),abs(n.z)): return flank(q, n)
        if m.y > (X(h.g-m.z, fore)+X(h.g-m.z, hind))/2: return h.back(q)
        if h.g-m.z < 370: return top(q) if n.z > .4 else h.A.face('back', [(125+(p.x/h.s+h.cx)*.74, 283+(h.g-p.z/h.s)*.67) for p in q])
        return h.front(q)
    h.m.loft(rings, stone, caps=False)
    h.m.face(rings[0][::-1], h.dark, True)
    h.m.face(rings[-1], top)
    back_start = len(h.m.f)
    h.m.edge = .45
    # The back is a heap of big round boulders: each stands out of the shell where the back picture draws it.
    shell = BVHTree.FromPolygons(h.m.v, h.m.f)
    def skin(x, y): hit = shell.ray_cast(h.at(x, y, 2000), V((0, -1, 0)))[0]; return 200 if hit is None else (hit.y-h.at(x, y, 0).y)/h.s
    for x, y, w, z, t in ((474, 310, 172, 88, -14), (278, 465, 136, 100, -12), (668, 384, 118, 78, -28), (738, 468, 96, 86, -40), (464, 588, 172, 134, -22), (810, 596, 118, 108, -20), (214, 700, 104, 94, 6), (654, 740, 112, 72, 10), (372, 772, 96, 74, -8), (488, 798, 122, 50, 0), (248, 334, 62, 60, 0), (850, 812, 88, 34, 0), (152, 812, 54, 34, 0)):
        x = 1025-x; t = math.radians(-t); loop = []
        for k, o in ((1, -6), (.82, 9), (.5, 17)):
            loop.append([(lambda u, v: h.at(u, v, skin(u, v)+o))(x+k*(w*math.cos(a)*math.cos(t)-z*math.sin(a)*math.sin(t)), min(h.g, max(186, y-k*(w*math.cos(a)*math.sin(t)+z*math.sin(a)*math.cos(t))))) for a in (math.tau*i/10 for i in range(10))])
        for a, b in zip(loop, loop[1:]):
            for i in range(10): j = (i+1) % 10; f = [a[i], b[i], b[j], a[j]]; h.m.face(f if (f[1]-f[0]).cross(f[2]-f[0]).y > 0 else f[::-1], lambda q, n: h.back(q), False)
        put(h, [((p.x/h.s+h.cx), h.g-p.z/h.s, p.y/h.s) for p in loop[0]], h.dark, (0, -1, 0)); f = loop[-1]; h.m.face(f if (f[1]-f[0]).cross(f[2]-f[0]).y > 0 else f[::-1], lambda q, n: h.back(q), False)
    back_end = len(h.m.f)
    h.m.edge = 0
    # Long boulder that hangs over the shed like an arch, and three smaller ones on the right.
    def boulder(spans, near, far, view='front'):   # spans: (column, upper row, lower row)
        loop = []
        for x, y, z in spans:
            m, w = z-y, X(x, near); loop.append([h.at(x, r_, d) for d, r_ in ((far, y+10), (w+60, y+2), (w+34, y), (w+16, y+.07*m), (w+5, y+.21*m), (w, y+.44*m), (w+3, y+.72*m), (w+10, y+.90*m), (w+24, z), (far, z))])
        def wrap(q, n):
            if n.z > .66: return top(q)
            if n.z < -.66 or n.y > .5: return rock(q, n)
            if abs(n.x) > .67: return flank(q, n)
            return h.front(q)
        h.m.loft(loop, wrap)
    boulder([(96, 426, 452), (104, 407, 459), (119, 391, 457), (130, 343, 453), (146, 310, 449), (161, 295, 445), (203, 267, 428), (228, 250, 415), (248, 219, 404), (280, 201, 391), (324, 190, 376), (360, 189, 362), (400, 192, 346), (443, 196, 331), (483, 183, 315), (520, 180, 302), (552, 187, 296), (604, 181, 284), (630, 184, 277), (651, 196, 268), (662, 213, 256)], ((96, 112), (130, 95), (161, 62), (203, 37), (300, 26), (460, 30), (580, 48), (662, 74)), 170)
    boulder([(652, 212, 270), (690, 207, 273), (740, 214, 272), (772, 240, 262)], ((652, 66), (700, 52), (772, 70)), 170)
    boulder([(714, 276, 354), (760, 262, 352), (800, 262, 340), (822, 296, 322)], ((714, 66), (770, 54), (822, 81)), 170)
    boulder([(752, 352, 386), (790, 322, 416), (840, 318, 446), (876, 346, 452)], ((752, 78), (820, 88), (876, 111)), 180)
    h.m.edge = .45
    # Boulders at the foot of both wings.
    def lump(x0, x1, y, d0, d1):
        a, b, c, e = (x0+x1)/2, (x1-x0)/2, (d0+d1)/2, (d1-d0)/2; h.m.loft([[h.at(a+b*r_*math.cos(t), z, c+e*r_*math.sin(t)) for t in (math.tau*(i+.5)/8 for i in range(8))] for z, r_ in ((h.g, 1.05), (y+.55*(h.g-y), 1), (y+.18*(h.g-y), .8), (y, .42))], lambda q, n: rock(q, n) if n.z > .7 or n.y > .5 or abs(n.x) > .7 else h.front(q), flat=False)
    for v in ((36, 112, 742, 20, 110), (64, 132, 812, -6, 60), (98, 170, 768, 4, 70), (892, 948, 742, 18, 100), (905, 986, 768, 30, 140)): lump(*v)
    # Project each rock face along its dominant axis. Fold only
    # the residual obliquity, preserving the uninterrupted side elevations.
    for index, face in enumerate(h.m.f):
        if back_start <= index < back_end: continue
        pts = [h.m.v[k] for k in face]
        n = sum(((p-pts[0]).cross(r-pts[0]) for p,r in zip(pts[1:],pts[2:])), V()).normalized()
        mid = sum(pts,V())/len(pts)/h.s
        if index >= back_end and 98 < mid.x+h.cx < 212 and mid.y < 120 and n.y < -.39 and abs(n.z) < .71 and h.g-mid.z < 465:
            def arch_uv(p):
                x = p.x/h.s+h.cx
                return ((1660+x-15+min(0,x-161)*.39)/atlas.size, 1-(880+h.g-p.z/h.s-174)/atlas.size)
            uv = [arch_uv(p) for p in pts]
        elif index >= back_end and h.g-mid.z > 700 and abs(n.y) < .75: uv = rock(pts,n)
        elif n.z > max(abs(n.x), abs(n.y)): uv = top(pts)
        elif abs(n.x) > max(abs(n.y), abs(n.z)): uv = flank(pts,n)
        else: uv = [h.m.uv[k] for k in face]
        for k, pair in zip(face, fold(pts, uv, n, .83)): h.m.uv[k] = pair
    # Shed: front wall of tin and boards, side walls, stone base. Behind posts and braces the tin goes on.
    clean = [(340, 382, 535, 592, 0, 92), (382, 414, 535, 770, -30, 0), (382, 414, 535, 592, -30, 92), (414, 458, 530, 558, 48, 0), (596, 641, 530, 558, -48, 0), (641, 668, 535, 770, 24, 0), (641, 668, 535, 592, 24, 90), (668, 708, 535, 586, 0, 66)]
    facade(h, 'front', 166, 886, 534, 792, 12, [p for p in clean])
    for x, o, u, v in ((166, -1, 541, 507), (886, 1, 521, 497)):
        for (d, y), (e, z) in (((2, u), (70, v)), ((70, v), (136, 474)), ((136, 474), (185, 474))): put(h, [(x, 800, d), (x, 800, e), (x, z, e), (x, y, d)], h.side, (o, 0, 0))
    put(h, [(166, 800, 185), (886, 800, 185), (886, 474, 185), (166, 474, 185)], dark, (0, 1, 0)); put(h, [(346, 545, 175), (700, 545, 175), (700, 285, 175), (346, 285, 175)], dark, (0, 1, 0))   # inside the rock
    for a, b, y, d, e, z, o in ((166, 886, 536, 12, 136, 474, 1), (166, 886, 474, 136, 185, 474, 1), (346, 700, 545, 11, 175, 545, -1), (346, 700, 344, 5.5, 112, 285, 1), (346, 700, 285, 112, 175, 285, 1)): put(h, [(a, y, d), (b, y, d), (b, z, e), (a, z, e)], dark if a == 166 or o < 0 or d >= 112 else (lambda q, n: h.A.face('top', [(227+(h.cx+p.x/h.s-345)/367*304, 778-min(100, max(0, p.y/h.s+24))/132*74) for p in q])), (0, 0, o))
    put(h, [(346, 358, 6), (700, 358, 6), (700, 344, 6), (346, 344, 6)], dark, (0, -1, 0))
    for a, b, y in ((160, 217, 787), (217, 383, 792), (667, 838, 795), (836, 906, 787)): h.box(a, b, y, h.g, -16 if y == 787 else -8, 130, h.swatch(230, 800, 290, 840), h.front, h.side)
    for x in (176, 876): h.box(x-11, x+11, 536, 788, 0, 21, wood, h.front, h.side)
    h.box(164, 347, 543, 556, -7, 12, beam, h.front); h.box(745, 868, 524, 541, -7, 12, beam, h.front); h.box(665, 866, 721, 735, 3, 13, beam, h.front); h.box(739, 754, 735, 796, 4, 13, wood, h.front)
    # Wing roofs of tin sheets that rise to the rock, with boards above them.
    sheets = lambda l, t, r_, b, x0, x1: aim(h, l, 512+t, r_, 512+b, x0, x1, -12, 134)
    for x0, x1, a, b, paint in ((160, 348, 459, 412, sheets(122, 278, 209, 373, 160, 348)), (700, 890, 440, 474, sheets(533, 282, 630, 374, 700, 890))):
        f = 541 if x0 == 160 else 523; near, far = [(x0, f, -12), (x1, f, -12)], [(x1, b, 134), (x0, a, 134)]; put(h, near+far, paint, (0, -.5, 1)); low = [(x, y+5, d) for x, y, d in near+far]; put(h, low, dark, (0, .5, -1))
        for i, o in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))): put(h, [(near+far)[i], (near+far)[(i+1) % 4], low[(i+1) % 4], low[i]], beam, o)
    h.timber((144, 462, 108), (347, 403, 108), 15, lambda q, n: h.front(q) if n.y < -.5 else beam(q, n)); pane(h, [(164, 483, 121), (346, 425, 121), (346, 320, 121), (200, 392, 121)], (0, 6), h.front, dark, (0, -1, 0))
    pane(h, [(698, 447, 120), (850, 470, 120), (850, 440, 120), (760, 325, 120), (698, 262, 120)], (0, 6), h.front, dark, (0, -1, 0)); h.box(711, 830, 449, 458, 111, 122, beam, h.front)
    # Loft with lattice windows under its own tin roof.
    put(h, [(346, 466, 6), (700, 466, 6), (700, 358, 6), (346, 358, 6)], h.front, (0, -1, 0)); tiled_over(h, [(346, 532, 11), (700, 532, 11), (700, 466, 6), (346, 466, 6)], 3, 1, dark, (0, -1, 0))
    # Run the corrugations down the loft sides at the drawing's scale.
    for x, o in ((346, -1), (700, 1)):
        def tin(q,n):
            return h.A.face('side', [(1203+(p.y/h.s-6)*.59,390+(h.g-p.z/h.s-285)*.58) for p in q])
        put(h, [(x,545,6),(x,545,175),(x,285,175),(x,285,112),(x,344,6)], tin, (o,0,0))
    for a, b, y, z in ((346, 368, 372, 466), (418, 436, 358, 469), (606, 625, 358, 469), (677, 700, 372, 466)): h.box(a, b, y, z, -8, 7, wood, h.front, h.side)
    h.box(346, 712, 359, 376, -5, 7, beam, h.front); h.box(346, 700, 446, 461, -5, 7, beam, h.front); h.box(316, 354, 359, 374, -12, 40, beam, h.front); h.box(640, 715, 346, 360, -26, 0, beam, h.front)
    lid, slope = aim(h, 227, 512+192, 531, 512+266, 345, 712, -24, 108), lambda y: -24+(357-y)*124/70
    line = [(346, 357), (712, 357), (712, 283), (650, 283), (540, 301), (430, 326), (346, 349)]; put(h, [(x, y, slope(y)) for x, y in line], lambda q, n: lid(q), (0, -.4, 1)); put(h, [(x, y+5, slope(y)) for x, y in line], dark, (0, .4, -1))
    for i in range(len(line)): (x, y), (z, w) = line[i-1], line[i]; m = V((536*h.s, 40*h.s, 0)); put(h, [(x, y, slope(y)), (z, w, slope(w)), (z, w+5, slope(w)), (x, y+5, slope(y))], rust, h.at((x+z)/2, 0, (slope(y)+slope(w))/2)-h.at(560, 0, 40))
    # Canopy of three sheets over the door, on two posts with braces and stone feet.
    fall = lambda y: -(y-462)*122/65; roof = aim(h, 222, 848, 518, 921, 318, 742, -122, 0)
    for a, b, c, e, y in ((340, 474, 317, 476, 523), (474, 572, 476, 573, 511), (572, 726, 573, 742, 527)):
        q = [(c, y, fall(y)), (e, y, fall(y)), (b, 462, 0), (a, 462, 0)]; put(h, q, lambda p, n: roof(p), (0, -.4, 1)); u = [(x, z+5, d) for x, z, d in q]; put(h, u, dark, (0, .4, -1))
        for i, o in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))): put(h, [q[i], q[(i+1) % 4], u[(i+1) % 4], u[i]], rust, o)
    h.box(328, 735, 511, 526, -90, -76, beam, h.front); h.box(330, 735, 484, 500, -36, -22, beam)
    for x in (345, 395, 525, 654, 716): h.timber((x, 481, 0), (x, 534, -100) if x != 525 else (x, 521, -78), 9, wood)
    for x, k in ((395, 1), (654, -1)):
        h.box(x-8, x+8, 494, 774, -37, -21, wood, h.front, lambda q, n: h.A.face('side', [(1172+p.y/h.s+29, max(632, h.g-p.z/h.s)) for p in q])); h.box(x-10, x+10, 598, 618, -39, -19, wood, h.front)
        h.box(x-14, x+15, 771, 812, -46, -14, h.swatch(230, 800, 290, 840), h.front, h.side); h.box(x-20, x+20, 810, h.g, -53, -8, h.swatch(230, 800, 290, 840), h.front, h.side)
        for o in (-1, 1): h.timber((x+6*o, 592, -29), (x+58*o, 496, -29), 14, lambda q, n: wood(q, n))
        h.timber((x, 622, -32), (x, 520, -84), 12, wood); h.timber((x, 592, 4), (x, 530, -30), 11, wood)
        h.solid(x-15, x+15, 512, -45, -14, h.g)
    # Close the soffits of the shed, the loft and the narrow lean-to.
    put(h, [(346, 532, 11), (700, 532, 11), (700, 545, 11), (346, 545, 11)], dark, (0, -1, 0))
    for d0, d1 in ((2, 70), (70, 136), (136, 185)):
        put(h, [(166, 800, d0), (886, 800, d0), (886, 800, d1), (166, 800, d1)], h.dark, (0, 0, -1))
    put(h, [(166, 800, 2), (886, 800, 2), (886, 792, 12), (166, 792, 12)], dark, (0, -1, 0))
    put(h, [(112, 592, 24), (166, 566, 24), (166, 592, 160), (112, 592, 160)], beam, (0, 0, 1))
    # Door with its frame and step, two shuttered windows.
    for a, b, y, z in ((405, 428, 574, 828), (622, 645, 574, 828), (405, 645, 556, 576)): h.box(a, b, y, z, 2, 13, wood, h.front)
    h.box(520, 533, 577, 827, 7, 13, wood, h.front); h.box(413, 638, 827, h.g, -12, 14, h.swatch(425, 830, 520, 846), h.front); put(h, [(383, h.g, 12), (667, h.g, 12), (667, 792, 12), (383, 792, 12)], lambda q, n: h.A.face('front', [(min(622, max(430, h.cx+p.x/h.s)), min(824, h.g-p.z/h.s)) for p in q]), (0, -1, 0))
    for y in (604, 687, 774):
        for a, b in ((428, 519), (534, 623)): h.box(a, b, y, y+13, 8, 13, h.swatch(450, 606, 500, 614), h.front)
    for l, r_, y, z in ((237, 350, 581, 671), (697, 810, 585, 673)):
        for a, b, c, e, o in ((l, r_, y, y+9, 0), (l, r_, z, z+9, 0), (l+5, l+16, y+9, z, 4), (r_-17, r_-6, y+9, z, 4)): h.box(a, b, c, e, o, 13, wood, h.front)
        for i in range(7): c = y+15+i*(z-y-14)/7; put(h, [(l+16, c+7, 6), (r_-17, c+7, 6), (r_-17, c, 11), (l+16, c, 11)], h.front, (0, -1, .5)); put(h, [(l+16, c+7, 6), (r_-17, c+7, 6), (r_-17, c+7, 12), (l+16, c+7, 12)], dark, (0, 0, -1))
    # Lean-to on the left: boards, posts, a brace and its sloping plank.
    put(h, [(112, 802, 24), (166, 802, 24), (166, 566, 24), (112, 592, 24)], h.front, (0, -1, 0)); put(h, [(112, 802, 24), (112, 802, 160), (112, 592, 160), (112, 592, 24)], h.side, (-1, 0, 0)); put(h, [(112, 802, 160), (166, 802, 160), (166, 592, 160), (112, 592, 160)], dark, (0, 1, 0)); put(h, [(112, 802, 24), (166, 802, 24), (166, 802, 160), (112, 802, 160)], dark, (0, 0, -1))
    h.box(112, 126, 592, 774, 6, 24, wood, h.front); h.box(126, 166, 627, 641, 12, 24, beam, h.front); h.box(126, 166, 743, 757, 12, 24, beam, h.front); h.timber((127, 736, 16), (166, 654, 16), 11, wood)
    h.push([(102, 594), (172, 559), (172, 570), (104, 606)], 0, 160, back=True, sides=beam, top=lambda q, n: [h.A.uv('front', 668+min(160, max(0, p.y/h.s))*70/160, 740+(p.x/h.s+h.cx-102)*50/72) for p in q] if n.z > .5 else beam(q, n), under=dark)
    # The climbing flowers follow the rock surface itself. Tufts use deep green leaves.
    leaf = h.swatch(390, 245, 399, 254)
    for x, y, d, r_, z in ((303, 806, -10, 26, 34), (140, 838, -8, 30, 24), (98, 782, 16, 24, 32), (697, 838, -12, 24, 20), (827, 798, -10, 18, 16), (912, 812, 14, 26, 50)): leaves(h, x, y, d, 6, r_, z, leaf, .5, x*.37)
    h.solid(166, 886, 460, 0, 120); h.solid(346, 700, 290, 0, 110, 460); h.solid(60, 975, 300, 100, 285); h.solid(200, 800, 180, 100, 240, 300)
    for a, b in ((40, 166), (886, 985)): h.solid(a, b, 620, 20, 110)
    return h

def mahal():
    h = Hull('Mahal', 'mahal', 'mahal', 24, wall=1000, size=2048)
    stone, dark = h.swatch(318, 516, 620, 521), h.swatch(434, 730, 500, 738); X0, X1, D0, D1 = 125, 811, 9, 407; body = (X0, X1, D0, D1); P = (252, 466.5, 679.5) if h.far else (296.5, 639.5)
    def behind(q, n=None):
        """Without a back picture the back wears the side view twice, each time round its window."""
        if h.far: return h.back(q)
        m = sum(h.cx+p.x/h.s for p in q)/len(q); c = P[int(m > 468)]; return h.A.face('side', [(1205-(h.cx+p.x/h.s-c)*(1 if c < 468 else -1), h.g-p.z/h.s) for p in q])
    skin = ledge(h, (338, 347), dark, behind)
    # Walls. Behind the balconies plaster and shutters go on where posts, arches and rails cover them.
    gone = []
    for o in (0, 192):
        gone += [(317, 622, 376+o, 515+o, -47, 0)]
        for a, b in ((351, 415), (436, 501), (522, 587)):
            gone += [(a, b, 395+o, 412+o), (a, a+22, 395+o, 412+o, 22, 0), (b-22, b, 395+o, 412+o, -22, 0), (a, b, 412+o, 467+o), (a, a+6, 412+o, 467+o, 8, 0), (b-6, b, 412+o, 467+o, -8, 0), (a, b, 467+o, 515+o, 0, -50), (a, a+6, 467+o, 515+o, 8, -50), (b-6, b, 467+o, 515+o, -8, -50)]
    gone = [p if len(p) > 4 else (*p, 0, 0) for p in gone]
    gone = [(*p[:4], h.swatch(397, 850, 405, 930)) if p[:2] == (317, 622) else p for p in gone]+[(317, 622, 376+o, 396+o, dark) for o in (0, 192)]   # stone between the balcony doors
    facade(h, 'front', X0, 397, 375, 944, D0, gone); facade(h, 'front', 397, 541, 375, 976, D0, gone); facade(h, 'front', 541, X1, 375, 944, D0, gone)
    for x, o in ((X0, -1), (X1, 1)): put(h, [(x, 944, D0), (x, 944, D1), (x, 375, D1), (x, 375, D0)], h.side, (o, 0, 0))
    for a, b in ((X0, 468), (468, X1)): put(h, [(a, 944, D1), (b, 944, D1), (b, 375, D1), (a, 375, D1)], behind, (0, 1, 0))
    for y in (522, 714): girth(h, body, [(y+22, 0), (y+21, 4), (y+11, 4), (y+9, 10), (y, 10), (y-1, 0)], skin)
    girth(h, body, [(376, 0), (375, 3), (368, 3), (367, 1), (350, 1), (348, 14), (346, 24), (336, 24)], skin)
    coping_ring(h, body, 336, 24, 5, (259, 438, 511, 465))
    # Pilasters on the four corners with their caps and bases, brackets under the cornice.
    for a, b, k in ((122, 144, 1), (792, 814, -1)):
        for c, d in ((6, 26), (390, 410)):
            h.box(a, b, 368, 944, c, d, stone, h.front, h.side, h.front)
            for y, z in ((375, 394), (512, 522), (543, 556), (706, 715), (737, 757), (924, 944)): h.box(a-4, b+4, y, z, c-3, d+3, stone, h.front, h.side, behind)
    for x in (150, 194, 229, 262, 292, 653, 676, 700, 736, 780): wedge(h, x, D0, (0, -1), 349, 366, 9, 13, h.front)
    for x in (150, 185, 220, 255, 290, 326, 362, 397, 433, 468, 503, 539, 574, 610, 646, 681, 716, 751, 786): wedge(h, x, D1, (0, 1), 349, 366, 9, 13, stone)
    for d in (36, 72, 106, 140, 173, 205, 238, 271, 304, 339, 375):
        for x, o in ((X0, -1), (X1, 1)): wedge(h, x, d, (o, 0), 349, 366, 9, 13, lambda q, n: h.side(q) if abs(n.x) > .5 else stone(q, n))
    # Windows: carved frame with a scalloped arch on small columns, and a sill.
    foils = ((0, 0), (.08, .42), (.24, .78), (.5, 1))
    for top, spring, apex, foot, xs in ((380, 425, 387, 501, ((168, 265), (672, 768))), (563, 617, 575, 692, ((168, 265), (672, 768))), (768, 822, 778, 907, ((157, 245), (269, 355), (582, 668), (695, 780)))):
        rows = (top, spring, apex, foot)
        for l, r in xs: casement(h, lambda u, y: (u, y, D0-5), l, r, *rows, h.front, stone, (0, 5), (0, -1, 0), lambda a, b, y, z: h.box(a, b, y, z, D0-11, D0, stone, h.front), foils)
        for c in P:
            if c == 466.5 and top == 768: continue   # a door stands there
            casement(h, lambda u, y: (u, y, D1+5), c-48, c+48, *rows, behind, stone, (0, -5), (0, 1, 0), lambda a, b, y, z: h.box(a, b, y, z, D1, D1+11, stone, None, None, behind), foils)
        for x, o in ((X0, -1), (X1, 1)): casement(h, lambda u, y: (x+5*o, y, u), *((163, 261) if h.far and o < 0 else (156, 253)), *rows, h.side, stone, (-5*o, 0), (o, 0, 0), lambda a, b, y, z: h.box(*sorted((x, x+11*o)), y, z, a, b, stone, None, h.side), foils)
    if h.far:
        for a, b, y, z, o in ((418, 432, 824, 944, 6), (499, 513, 824, 944, 6), (415, 516, 801, 812, 10), (418, 513, 811, 826, 6), (418, 432, 943, 978, 12), (499, 513, 943, 978, 12), (415, 516, 976, h.g, 16)): h.box(a, b, y, z, D1, D1+o+(8 if y > 940 else 0), stone, None, None, h.back)
        put(h, [(432, 978, 416), (499, 978, 416), (499, 943, 416), (432, 943, 416)], h.back, (0, 1, 0))
    # Balconies: slab on four scrolled brackets, six columns, scalloped arches, lattice rails and a moulded roof.
    wear = lambda k: lambda q, n=None: h.A.face('side', [(h.w+p.y/h.s, h.g-p.z/h.s+k) for p in q])
    cover = aim(h, 243, 428, 528, 478, 299, 638, -57, 0)
    for o in (0, 192):
        def deck(q, n, o=o): return cover(q) if n.z > .3 else (dark if n.z < -.75 else h.front if n.y < -.5 else wear(9 if o == 0 else 8))(q, n)
        h.m.loft([[h.at(x, y+o, d) for x, d in ((a, c), (b, c), (b, D0), (a, D0))] for y, a, b, c in ((376, 317, 622, -41), (373, 301, 636, -55), (366, 299, 638, -57), (363, 314, 624, -44), (355, 314, 624, -44))], deck, True, flat=True)
        h.box(313, 625, 515+o, 524+o, -48, D0, stone, h.front, h.side); h.box(317, 621, 523+o, 528+o, -45, D0, stone, h.front, h.side)
        for x in (342, 426, 512, 597): h.section(x-8, x+8, [(D0, 527+o), (-38, 527+o), (-38, 533+o), (-22, 546+o), (-5, 550+o), (D0, 550+o)], h.front, stone)
        for x in (324, 342, 426, 512, 597, 614): column(h, x, -33.5, [(418+o, 7.8), (436+o, 5), (495+o, 5.6), (501+o, 7.3), (516+o, 7.3)], 5, x, caps=False)
        head = [(317, 420)]+arch(351, 415, 420, 394)+arch(436, 501, 420, 394)+arch(522, 587, 420, 394)+[(622, 420), (622, 374), (317, 374)]
        pane(h, [(x, y+o, -40) for x, y in head], (0, 12), h.front, stone, (0, -1, 0), True)
        for x, s in ((317, -1), (622, 1)):
            pane(h, [(x, y+o, d) for d, y in [(-28, 420)]+arch(-25, 1, 420, 396, foils)+[(D0, 420), (D0, 374), (-28, 374)]], (-10*s, 0), wear(6), stone, (s, 0, 0))
            h.box(*sorted((x-1*s, x-8*s)), 469+o, 516+o, -30, D0, stone, None, wear(4), None)
        for a, b in ((347, 422), (430, 508), (516, 593)): h.box(a, b, 469+o, 516+o, -38, -30, stone, h.front, None, h.front)
    # Portal: engaged columns on blocks, scalloped arch, the door behind it, one step.
    pane(h, [(366, 830, -1), (366, 752, -1), (572, 752, -1), (572, 830, -1)]+[(x, y, -1) for x, y in arch(396, 542, 830, 764)[::-1]], (0, 10), h.front, stone, (0, -1, 0), False)
    h.box(361, 577, 737, 753, -5, D0, stone, h.front)
    for x, c in ((380.5, 380.5), (557.5, 557.5)):
        column(h, x, 7, [(828, 15.5), (836, 15), (846, 11), (853, 10.5), (905, 13), (918, 9.5), (926, 13.5), (936, 11), (943, 12)], 8, c, caps=False)
        h.box(x-15.5, x+15.5, 829, 833, -9, D0, stone, h.front); h.box(x-15.5, x+15.5, 942, 970, -9, 23, stone, h.front); h.box(x-20, x+20, 968, h.g, -14, 23, stone, h.front)
    jamb = h.swatch(398, 860, 404, 930)
    for x, o in ((396, 1), (542, -1)): put(h, [(x, 976, -1), (x, 976, D0), (x, 829, D0), (x, 829, -1)], jamb, (o, 0, 0)); put(h, [(x, 976, -1), (x-14*o, 976, -1), (x-14*o, 829, -1), (x, 829, -1)], jamb, (0, -1, 0)); put(h, [(x-14*o, 976, -1), (x-14*o, 976, D0), (x-14*o, 829, D0), (x-14*o, 829, -1)], jamb, (-o, 0, 0))
    h.box(399, 539, 975, h.g, -6, 24, stone, h.front)
    base = h.swatch(1040, 945, 1140, 985, 'side')
    for a, b in ((115, 398), (540, 820)): h.box(a, b, 943, h.g, -2, 60, base, h.front, h.side)
    h.box(115, 820, 943, h.g, 24, 415, base, None, h.side, behind)
    # Terrace: tiled floor, lattice parapet, posts with balls.
    # Take two full courses between joints, avoiding the cupola shadows.
    F = 322
    slabs = lambda q, n: h.A.face('top', [(526, 273), (639, 273), (639, 215), (526, 215)])
    tiled_over(h, [(129, F, 14), (807, F, 14), (807, F, 397), (129, F, 397)], 5, 6, slabs, (0, 0, 1))
    rail = lambda q, n: stone(q, n) if abs(n.z) > .5 else h.front(q) if abs(n.y) > .5 else h.side(q)
    for a, b, c, d in ((X0, X1, 6, 14), (X0, X1, 397, 405), (121, 129, 10, 401), (807, 815, 10, 401)): h.box(a, b, 290, 337, c, d, rail)
    for x, d in [(x, 10) for x in (125.5, 228.5, 363, 574, 710, 811)]+[(x, 401) for x in ((125.5, 228.5, 363, 574, 710, 811) if h.far else (125.5, 320, 607, 811))]+[(x, d) for x in (125.5, 811) for d in (108, 303)]:
        s = x if x in (125.5, 228.5, 363, 574, 710, 811) else 363
        column(h, x, d, [(281, 8.7), (326, 8.7), (326.5, 11), (337, 11)], 4, s); column(h, x, d, [(267, 1), (271, 5.5), (277, 6.5), (282, 3)], 5, s, caps=False)
    # Great dome on its drum.
    X, D = 467.5, 204
    # Carry the carved drum down to the terrace without repeating its arches.
    dome = quarter(h, X, D, X, stone, dark, .96)
    def drum_paint(q, n):
        return dome([h.at(h.cx+p.x/h.s, 252+(h.g-p.z/h.s-252)*30/(F-252), p.y/h.s) for p in q], n) if min(p.z for p in q) < (h.g-282)*h.s else dome(q, n)
    N = 16
    h.m.loft([ring(h, X, D, r, y, N) for y, r in ((F, 139), (252, 138), (250, 148), (246, 148), (238, 141), (237, 133), (219, 133), (216, 136), (207, 131), (195, 131.5), (183, 130), (167, 127), (150, 119), (133, 108), (117, 94), (105, 76), (96, 57), (93, 61), (80, 33), (68, 17))], drum_paint, caps=False)
    column(h, X, D, [(10, .8), (23, 4), (30, 9.5), (37, 4), (41, 6), (52, 16), (61, 9), (68, 17)], 8, X, caps=False)
    # Four open cupolas on eight posts each, with arches, rails and a ribbed dome.
    for x, d, k, tip, foot in ((173, 55, 1, 116, 290), (760, 55, 1, 116, 290), (282, 350, .88, 123, 283), (655.5, 350, .88, 123, 283)):
        Y = lambda y: y+(tip-116)*(1-(y-116)/96) if y < 212 else y
        O = 22.5; face = facet(h, x, d, x, stone, dark); R = 40*k; warm = h.swatch(150, 201, 196, 206)
        h.m.loft([ring(h, x, d, r*k, y, 8, O) for y, r in ((F, 44), (foot, 44))], facet(h, x, d, 363, stone, dark), flat=True)
        for i in range(8): t = math.radians(O+45*i); column(h, x+R*math.cos(t), d+R*math.sin(t), [(235, 5*k), (244, 3.6*k), (foot+1, 4*k)], 4, x-18*k, caps=False)
        u = 13*k; hole = arch(x-u, x+u, 238, 219, ((0, 0), (.16, .6), (.5, 1))); high = R*math.cos(math.radians(22.5)); w = (high+2)*math.tan(math.radians(22.5))
        for i in range(8):
            a = math.radians(45*i); s, c = math.sin(a), math.cos(a); place = lambda v, y, r: (x+s*r+c*(v-x), y, d-c*r+s*(v-x))
            look = lambda q, n, s=s, c=c: h.A.face('front', [(x+(p.x/h.s+h.cx-x)*c+(p.y/h.s-d)*s, h.g-p.z/h.s) for p in q])
            pane(h, [place(v, y, high+2) for v, y in [(x-w, 238)]+hole+[(x+w, 238), (x+w, 212), (x-w, 212)]], (-3*s, 3*c), look, stone, (s, -c, 0), True, (0, len(hole)+1, len(hole)+2, len(hole)+3))
            pane(h, [place(v, y, high+2) for v, y in ((x-w, foot+1), (x-w, 267 if k == 1 else 262), (x+w, 267 if k == 1 else 262), (x+w, foot+1))], (-3*s, 3*c), lambda q, n, look=look: h.A.face('front', [(x+(p.x/h.s+h.cx-x)*c+(p.y/h.s-d)*s, min(287, h.g-p.z/h.s)) for p in q]), stone, (s, -c, 0), True, (0, 1, 3))
        h.m.loft([ring(h, x, d, r*k, Y(y), 8, O) for y, r in ((212, 44), (212, 57), (207, 59), (200, 46), (199, 44), (187, 45))], face, flat=True)
        h.m.loft([ring(h, x, d, r*k, Y(y), 10) for y, r in ((187, 40), (177, 40.5), (165, 36), (156, 28), (149, 16), (141, 5))], quarter(h, x, d, x, stone, dark, .97), caps=False)
        column(h, x, d, [(Y(116), .5), (Y(122), 3.5*k), (Y(127), 2*k), (Y(134), 7.5*k), (Y(142), 4*k)], 5, x, caps=False)
    h.solid(121, 816, 336, 0, 411); h.solid(337, 598, 200, 74, 334, 336)
    for o in (0, 192): h.solid(313, 625, 355+o, -48, 0, 528+o)
    return h

def shaft(h, x, d, profile, count, side_x, side_radius, front_angle=math.pi/4):
    # Only the front sector sees the entry or ladder. Wrap the blank side
    # elevation around the other sectors, with the same courses at each height.
    def paint(q, n):
        if abs(n.z) > .8: return h.flat(q, n)
        if n.y < -math.cos(front_angle) or all(h.g-p.z/h.s <= 133 for p in q): return h.front(q)
        angle = math.atan2(n.y, n.x)
        return [h.A.uv('side', side_x+side_radius*math.sin(math.atan2(p.y/h.s-d,
                p.x/h.s+h.cx-x)-angle), h.g-p.z/h.s) for p in q]
    h.m.loft([[h.at(x+r*math.sin(t), y, d-r*math.cos(t))
               for t in (i*math.tau/count for i in range(count))] for y, r in profile], paint)

def fort_tower():
    h = Hull('FortTower', 'fort_tower', 'fort_tower', 17, wall=866, size=2048)
    X, D, M = 445, 248, 24
    rock, moss, warm = h.swatch(400, 612, 545, 640), h.swatch(400, 551, 540, 562), h.swatch(420, 179, 480, 186)
    # Match each scar to just one elevation. The joints move between storeys,
    # where the projecting courses hide the change of picture. Each column
    # below is one vertex of the drum, starting 60 degrees left of the door.
    upper = (('front', [196, 250, 309, 377, 445, 513, 577, 638]),
             ('side', [939, 991, 1048, 1112, 1176, 1232, 1284, 1330]),
             ('back', [364, 404, 447, 508, 570, 616, 649]),
             ('left', [1030, 1066, 1102, 1140, 1172]))
    middle = (('front', [193, 249, 309, 377, 445, 513, 577, 638, 697]),
              ('side', [984, 1048, 1112, 1176, 1232, 1316]),
              ('back', [260, 318, 379, 445, 511, 577, 647]),
              ('left', [1029, 1079, 1130, 1181, 1233, 1284]))
    lower = (('front', [197, 248, 309, 377, 445, 513, 577, 638, 697]),
             ('side', [984, 1036, 1088, 1142]),
             ('back', [209, 260, 312, 366, 421, 477, 531, 582, 636]),
             ('left', [1002, 1061, 1115, 1169, 1226, 1290]))
    def strip(views):
        return [(view, a, b) for view, xs in views for a, b in zip(xs, xs[1:])]
    # The elevations show the end of each course curving downwards. Follow
    # that curve in UV space so each mortar joint stays level on the drum.
    def course(view, u, y):
        side, rear = view in ('side', 'left'), view in ('back', 'left')
        t = abs(u-(1112 if side else 445))/(240 if side else 260)
        curve = np.interp(y, [341, 373, 407, 548, 570, 728, 748, 905, 958],
                          [14, 16, 13, 11, 10, 6, 6, 2, 0])
        offset = np.interp(y, [341, 407, 548, 748, 875, 958], [1, 2, 2, 2, 4, 0]) if rear else 0
        return u, np.minimum(956, y+offset+curve*t**2.65)
    # Feather matching rows across each join in the colour atlas. Only sample
    # actual stone on both sides of the seam, leaving the source mask intact.
    source = h.A.rgb.copy()
    for views, start, end in ((upper, 341, 554), (middle, 554, 734), (lower, 734, 956)):
        for (left, a), (right, b) in zip(views[-1:]+views[:-1], views):
            for view, edge, neighbour, other, direction in ((left, a[-1], right, b[0], -1), (right, b[0], left, a[-1], 1)):
                x, y, sx, sy, l, t, *_ = h.A.at[view]
                nx, ny, kx, ky, nl, nt, *_ = h.A.at[neighbour]
                u = x+(edge-l)*sx
                j, i = np.mgrid[int(y+(start-t)*sy):int(y+(end+16-t)*sy), int(u-24*sx):int(u+24*sx)]
                delta = (i+.5-u)/sx
                row = t+(j+.5-y)/sy
                v = row-(course(view, edge+delta, row)[1]-row)
                # Both projections extend a few pixels past their boundary.
                # Match their scales across the join, including the atlas downsampling.
                vv = course(neighbour, other+delta, v)[1]
                ii, jj = (nx+(other+delta-nl)*kx).astype(int), (ny+(vv-nt)*ky).astype(int)
                w = np.clip(.5-direction*delta/38, 0, 1)
                w = np.where((v >= start) & (v < end) & ~h.A.ground[jj, ii] & ~h.A.ground[j, i], w*w*(3-2*w), 0)
                h.A.rgb[j, i] = source[j, i]+w[..., None]*(source[jj, ii]-source[j, i])
    for name, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25))):
        im = bpy.data.images[name]
        pixels = np.ones((h.A.size, h.A.size, 4), np.float32)
        pixels[:, :, :3] = rgb[::-1]
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        im.pack()

    # Wall with its three ledges. The two front pieces of the lowest floor are left open for the door.
    rows = [(h.g, 273), (912, 272), (905, 264), (748, 264), (742, 273), (734, 273), (728, 264), (570, 264), (564, 273), (554, 273), (548, 264), (407, 264), (400, 273), (377, 273), (373, 268), (341, 268)]
    rings = [ring(h, X, D, r, y, M) for y, r in rows]
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        spans = strip(lower if k < 5 else middle if k < 9 else upper)
        for i in range(M):
            if k < 3 and i in (17, 18): continue
            view, l, r = spans[(i-14) % M]
            def wall(q, n):
                return h.A.face(view, [course(view, u, h.g-p.z/h.s) for p, u in zip(q, (l, r, r, l))])
            h.m.face([a[i], a[(i+1) % M], b[(i+1) % M], b[i]], wall)
    inner, foot = (ring(h, X, D, 226, y, M) for y in (341, 370))
    # Darker stone between the freestanding caps, sampled clear of the caps.
    coping = [h.swatch(a, b, a+58, b+31, 'top') for a, b in ((310, 620), (387, 625), (232, 717), (482, 755))]
    for i in range(M):
        j = (i+1) % M
        h.m.face([rings[-1][i], rings[-1][j], inner[j], inner[i]], coping[i % 4], True)
    h.m.loft([inner, foot], h.swatch(389, 449, 477, 507), caps=False, flat=True)
    # Keep the paving square. Cut at the mortar joints around the pavilion
    # and continue the courses across its footprint from the front of the plan.
    plan = [(386+.765*(p.x/h.s+h.cx-X), 768-.785*(p.y/h.s-D)) for p in foot]
    def cut(poly, axis, line, sign):
        out = []
        for p, q in zip(poly[-1:]+poly[:-1], poly):
            a, b = sign*(p[axis]-line), sign*(q[axis]-line)
            if a*b < 0: out.append(tuple(x+(y-x)*a/(a-b) for x, y in zip(p, q)))
            if b >= 0: out.append(q)
        return out
    def pave(poly, dy=0):
        pts = [h.at(X+(u-386)/.765, 370, D+(768-v)/.785) for u, v in poly]
        h.m.face(pts, lambda q, n: h.A.face('top', [(u, v+dy) for u, v in poly]), True)
    pave(cut(plan, 1, 657, -1))
    pave(cut(plan, 1, 858, 1))
    band = cut(cut(plan, 1, 657, 1), 1, 858, -1)
    pave(cut(band, 0, 294, -1))
    pave(cut(band, 0, 477, 1))
    centre = cut(cut(band, 0, 294, 1), 0, 477, -1)
    for a, b, start in ((657, 714, 856), (714, 765, 862), (765, 810, 865), (810, 858, 863)):
        pave(cut(cut(centre, 1, a, 1), 1, b, -1), start-a)
    h.m.face(rings[0][::-1], h.dark, True)
    # Door in its stone frame with a dark room behind it.
    room = h.swatch(410, 850, 485, 940)
    for a, o in ((-1, 1), (1, -1)): x, d = X+a*264*math.sin(math.radians(15)), D-264*math.cos(math.radians(15)); put(h, [(x, h.g, d), (x, h.g, 60), (x, 748, 60), (x, 748, d)], rock, (o, 0, 0)); put(h, [(x, 748, d), (X, 748, D-264), (X, 748, 60), (x, 748, 60)], rock, (0, 0, -1))
    put(h, [(377, 770, 60), (513, 770, 60), (513, 748, 60), (377, 748, 60)], rock, (0, 1, 0))
    door = [(402, h.g), (402, 838), (406, 820), (420, 805), (434, 799), (447, 793), (460, 799), (474, 805), (488, 820), (492, 838), (492, h.g)]
    # Wrap each return in its own jamb stone, including the impost and foot.
    def jamb(q, n):
        if abs(n.z) > .55: return rock(q, n)
        x = sum(h.cx+p.x/h.s for p in q)/len(q)
        if 400 < x < 494: return room(q, n)
        near = min(p.y/h.s for p in q)
        scale = 34/(max(p.y/h.s for p in q)-near)
        return h.A.face('front', [((363 if x < X else 532)+(1 if x < X else -1)*(p.y/h.s-near)*scale,
                                   min(956, h.g-p.z/h.s)) for p in q])
    frame = [(357, h.g), (357, 842), (362, 840), (362, 768), (533, 768), (533, 840), (538, 842), (538, h.g)]+door[::-1]
    sides = (1, 3, 5, 7)
    pane(h, [(x, y, -24) for x, y in frame], (0, 84), h.front, jamb, (0, -1, 0), open_=sides)
    for i in sides:
        x, y = frame[i]
        z = frame[i-1][1]
        for a, b in ((-24, 7), (7, 60)):
            put(h, [(x, y, a), (x, z, a), (x, z, b), (x, y, b)], jamb, (x-X, 0, 0))
    put(h, [(402, h.g, 60), (492, h.g, 60), (492, 790, 60), (402, 790, 60)], h.front, (0, -1, 0))
    threshold = h.swatch(291, 862, 349, 912, 'top')
    for y, n in ((h.g-1, 1), (h.g, -1)):
        d = 60 if n > 0 else -12
        put(h, [(402, y, -24), (492, y, -24), (492, y, d), (402, y, d)], threshold, (0, 0, n))
    put(h, [(402, h.g, -24), (492, h.g, -24), (492, h.g-1, -24), (402, h.g-1, -24)], rock, (0, -1, 0))
    for a, b in ((354, 404), (490, 541)):
        h.box(a, b, 840, 851, -30, 20, moss, h.front, jamb)
        h.box(a, b, 931, h.g, -30, 20, rock, h.front, jamb)
    # Thirteen separate blocks. Plan centre, direction of the long edge,
    # width and depth in the top picture, then the surviving height in front.
    caps = [(389, 559, 0, 49, 25, 275), (478, 581, 26, 46, 26, 289),
            (544, 649, 58, 47, 27, 303), (577, 741, 85, 44, 28, 291),
            (563, 834, 111, 45, 29, 307), (506, 915, 142, 47, 26, 278),
            (429, 957, 166, 44, 26, 282), (346, 955, 192, 43, 26, 289),
            (273, 916, 219, 44, 27, 270), (204, 835, 249, 49, 28, 306),
            (193, 740, 275, 44, 28, 293), (228, 649, 303, 46, 28, 302),
            (299, 581, 334, 48, 26, 276)]
    for i, (u, v, angle, width, depth, y) in enumerate(caps):
        t = math.atan2(u-386, v-768)
        c, s = math.cos(t), math.sin(t)
        def at(a, b, row): return h.at(X+s*(247+b)+c*a, row, D-c*(247+b)+s*a)
        def lid(q, n):
            r = math.radians(angle)
            def uv(p):
                dx, dd = h.cx+p.x/h.s-X, p.y/h.s-D
                a, b = (c*dx+s*dd)*.78, (s*dx-c*dd-247)*.78
                return u+math.cos(r)*a+math.sin(r)*b, v+math.sin(r)*a-math.cos(r)*b
            return h.A.face('top', [uv(p) for p in q])
        w, d = width/1.56, depth/1.56
        chip = (4, 8, 11, 5, 9)[i % 5]
        corners = [(-w, -d), (w-chip, -d), (w, -d+chip), (w, d), (-w, d)]
        bottom = [at(a, b, 341.6) for a, b in corners]
        crown = [at(a*.95, b*.97, y+(i % 3-1)*a*.09) for a, b in corners]
        def stones(q, n):
            along = V((-n.y, n.x, 0)).normalized()
            centre = sum(q, V())/len(q)
            return h.A.face('front', [(393+23*(i % 6)+(p-centre).dot(along)/h.s, 512+h.g-p.z/h.s-341) for p in q])
        h.m.loft([bottom[::-1], crown[::-1]], stones, caps=False, flat=True)
        h.m.face(crown[::-1], lid, True)
    # Pavilion: base, eight columns, eight scalloped arches, eave and dome.
    O = 22.5; low = lambda y0, y1, r, s: h.m.loft([ring(h, X, D, r, y, 8, O) for y in (y1, y0)], facet(h, X, D, s, warm, h.dark), flat=True)
    low(312, 371, 92, 487); low(288, 313, 86, 487)
    for i in range(8):
        t = math.radians(O+45*i); x, d = X+79*math.cos(t), D+79*math.sin(t); column(h, x, d, [(230, 11), (241, 10.5), (245, 7.5), (280, 7.5), (289, 10)], 6, 415)
    vault = arch(424, 474, 234, 203, ((0, 0), (.05, .3), (.18, .55), (.33, .8), (.5, 1))); vault += [(479, 236), (479, 191), (416, 191), (416, 236), vault[0]]
    for i in range(8): merlon(h, X, D, 45*i, 77, 8, vault, 448, warm)
    h.m.loft([ring(h, X, D, r, y, 8, O) for y, r in ((192, 78), (194, 107), (187, 108), (176, 90), (156, 91), (153, 84))], facet(h, X, D, 447, warm, warm), caps=False, flat=True); h.m.face(ring(h, X, D, 84, 153, 8, O), warm, True); h.m.face(ring(h, X, D, 80, 192.5, 8, O)[::-1], warm, True)
    crown = aim(h, 313, 683, 461, 837, X-79, X+79, D-79, D+79)
    def dome(q, n):
        if n.z > .75 and q[0].z/h.s < h.g-96: return crown(q)
        off = (lambda p: (p.x/h.s+h.cx-X)*(1 if n.y < 0 else -1)) if abs(n.y) >= abs(n.x) else (lambda p: (p.y/h.s-D)*(-1 if n.x > 0 else 1)); return h.A.face('front', [(447+off(p), h.g-p.z/h.s) for p in q])
    h.m.loft([ring(h, X, D, r, y, 16) for y, r in ((154, 79), (140, 78), (125, 71), (111, 58), (101, 40), (97, 32), (93, 31), (85, 15), (79, 7))], dome, caps=False)
    column(h, X, D, [(41, 1), (50, 4), (55, 4), (59, 6), (67, 10.5), (75, 6), (80, 7)], 8, 447)
    h.solid(199, 691, 370, 2, 494); h.solid(375, 515, 288, 178, 318, 370)
    return h

def area(shape, poly):
    """Group 3. Pixels of a picture inside a polygon of (px, py) points."""
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]]; m = np.zeros(shape[:2], bool)
    for (a, b), (c, d) in zip(poly, poly[1:]+poly[:1]):
        if b != d: m ^= ((ys < b) != (ys < d)) & (xs < (c-a)*(ys-b)/(d-b)+a)
    return m

def heal(rgb, poly, move, src=None, rows=None, soft=4, flip=None):
    """Group 3. Clean wall paint over a part that is now real: the same courses taken from a clean place `move` pixels aside, of the same picture or of the other view.
    poly may be a box (left, top, right, bottom). rows: a function from the rows here to the rows there. flip: mirror about this column first."""
    if not isinstance(poly[0], tuple): l, t, r, b = poly; poly = [(l, t), (r, t), (r, b), (l, b)]
    dx, dy = move if isinstance(move, tuple) else (move, 0); m = area(rgb.shape, poly).astype(np.float32); src = rgb.copy() if src is None else src
    for _ in range(soft): m = (m+np.roll(m, 1, 0)+np.roll(m, -1, 0)+np.roll(m, 1, 1)+np.roll(m, -1, 1))/5
    ys, xs = np.nonzero(m > .01); to = (rows(ys) if rows else ys)+dy; w = np.minimum(m[ys, xs]*1.6, 1)[:, None]; rgb[ys, xs] = rgb[ys, xs]*(1-w)+sample(src, (xs if flip is None else 2*flip-xs)+dx, to)*w

def sample(rgb, x, y):
    """Group 3. Colours between the pixels."""
    x, y = np.clip(x, 0, rgb.shape[1]-1.001), np.clip(y, 0, rgb.shape[0]-1.001); i, j = np.asarray(x).astype(int), np.asarray(y).astype(int); u, v = (x-i)[..., None], (y-j)[..., None]
    return rgb[j, i]*(1-u)*(1-v)+rgb[j, i+1]*u*(1-v)+rgb[j+1, i]*(1-u)*v+rgb[j+1, i+1]*u*v

def sample_strip(rgb, path, width):
    """Group 3. A bent or leaning beam of the picture laid out as a straight strip, left to right."""
    p = np.array(path, float); long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.arange(int(long[-1])); c = np.stack([np.interp(t, long, p[:, i]) for i in (0, 1)], 1)
    g = np.gradient(c, axis=0); g = np.stack([np.convolve(np.pad(g[:, i], 6, 'edge'), np.ones(13)/13, 'valid') for i in (0, 1)], 1); g /= np.linalg.norm(g, axis=1)[:, None]; o = np.arange(int(width))-(width-1)/2
    return sample(rgb, c[None, :, 0]-g[None, :, 1]*o[:, None], c[None, :, 1]+g[None, :, 0]*o[:, None])

def rolled(rgb, views, y0, y1, R, wide, soft=16, start=0):
    """Group 3. The wall of a round tower rolled out flat. views: the middle column of each picture of it, a quarter of the round each, from 45 degrees left of the front. R(rows): its radius. soft: width of the seams, 0 for none. start: degrees to turn the sheet, so its ends fall on an edge of the wall."""
    y = np.arange(y0, y1+1.)[:, None]; q = wide//len(views); out = []
    for x in views: p = np.radians((np.arange(-soft, q+soft)+.5)/q*90-45); out.append(sample(rgb, x+R(y)*np.sin(p)[None], y+0*p))
    if soft:
        for c in out: k = c.mean((0, 2)); k = np.convolve(np.pad(k, 12, 'edge'), np.ones(25)/25, 'valid'); c *= (k.mean()/k)[None, :, None]
        f = np.linspace(0, 1, 2*soft)[None, :, None]; old = [c.copy() for c in out]
        for i, c in enumerate(out): j, k = old[i-1], old[(i+1) % len(out)]; c[:, :2*soft] = old[i][:, :2*soft]*f+j[:, -2*soft:]*(1-f); c[:, -2*soft:] = old[i][:, -2*soft:]*(1-f)+k[:, :2*soft]*f
        out = [c[:, soft:-soft] for c in out]
    return np.roll(np.clip(np.concatenate(out, 1), 0, 1), -round(q*start/90), 1)

def wrap_views(views, y0, y1, wide, soft=20):
    """Group 3. The whole wall of a round tower rolled out from 45 degrees left of the front, a quarter from each view. views: front, right, back and left as (picture, middle column, radius(rows), rows there, how far courses hang at the edge)."""
    y = np.arange(y0, y1+1.)[:, None]; a = (np.arange(wide)+.5)/wide*360-45; out = 0
    for i, (rgb, x, R, rows, sag) in enumerate(views):
        d = (a-i*90+180) % 360-180; w = np.clip((45-np.abs(d))/(soft/wide*360)+.5, 0, 1); p = np.radians(np.clip(d, -60, 60)); out = out+sample(rgb, x+R(y)*np.sin(p)[None], rows(y)+sag(y)*np.sin(p)**2)*w[None, :, None]
    k = np.median(out.mean(2), 0); k = np.convolve(np.pad(k, 12, 'wrap'), np.ones(25)/25, 'valid'); return np.clip(out*(k.mean()/k)[None, :, None], 0, 1)

class Works(Hull):
    """Group 3. A building whose stairs, rails and pipes are real. ready(rgb) gets the picture in memory before it goes on the atlas: it heals the places where such a part was drawn and may return
    more sheets of paint cut out of the same picture, name -> (rows of colour, detail). views: size of the two plain views on the atlas, small when the sheets carry the wall. roof(rgb): the same healing for the top picture, over: its size. rear(rgb): for the back and left picture, behind: its size."""
    def __init__(self, *a, ready=None, roof=None, rear=None, views=1, over=1, behind=1, **k):
        import house; plain = house.Atlas
        def atlas(crops, size):
            rgb = picture(crops['front'][0]); grey = studio(rgb); real = painted(rgb, grey); more = (ready(rgb) if ready else None) or {}; new, masks = {}, {}; far = {}
            for n, (f, l, t, r, b, d) in crops.items():
                if n == 'top':
                    sky = picture(f); g = studio(sky); q = painted(sky, g)[t:b, l:r]; masks[n] = q | object_mask(sky[t:b, l:r], g)
                    if roof: roof(sky)
                    new[n] = (spread(sky[t:b, l:r], 48, q), l, t, r, b, d*over); continue
                if n in ('back', 'left'):
                    if not far: v = picture(f); far.update(rgb=v, grey=studio(v), real=painted(v, studio(v))); rear and rear(v)
                    q = far['real'][t:b, l:r]; masks[n] = object_mask(far['rgb'][t:b, l:r], far['grey']) | q; new[n] = (spread(far['rgb'][t:b, l:r], 48, q), l, t, r, b, d*behind); continue
                q = real[t:b, l:r]; masks[n] = object_mask(rgb[t:b, l:r], grey) | q; new[n] = (spread(rgb[t:b, l:r], 48, q), l, t, r, b, d*views)
            for n, (c, d) in more.items(): masks[n] = np.ones(c.shape[:2], bool); new[n] = (c, 0, 0, c.shape[1], c.shape[0], d)
            return plain(new, size, masks=masks)
        house.Atlas = atlas
        try: super().__init__(*a, **k)
        finally: house.Atlas = plain
    def save(self): self.m.build('Body', self.M, self.root, angle=55); save(self.name, self.folder)   # pipes with few sides still look round
    def quad(self, pts, name, uv):
        """A face with its own place on a sheet of paint."""
        self.m.face(pts, lambda q, n: [self.A.uv(name, *p) for p in uv], True)
    def grain(self, name, box=None, turn=False):
        """Paint for beams, pipes and boards: the strip runs along the longest edge at its own scale, starting anywhere in it."""
        l, t, r, b = box or self.A.at[name][4:]
        def paint(pts, n=None):
            u = max((p-pts[i-1] for i, p in enumerate(pts)), key=lambda e: e.length).normalized(); no = (pts[1]-pts[0]).cross(pts[-1]-pts[0]).normalized(); v = no.cross(u)
            if turn: u, v = v, u
            if u.x+u.y+u.z*.5 < 0: u, v = -u, -v
            q = np.array([(p.dot(u), p.dot(v)) for p in pts])/self.s; q -= q.min(0); w, h = q.max(0); k, j = min(1, (r-l-2)/max(w, .01)), min(1, (b-t-2)/max(h, .01)); j = min(j, 2*k); seed = abs(math.sin(pts[0].x*12.9+pts[0].y*78.2+pts[0].z*37.7)*43758.5) % 1
            x, y = l+1+(r-l-2-w*k)*seed, t+1+(b-t-2-h*j)/2; return [self.A.uv(name, x+a*k, y+c*j) for a, c in q]
        return paint
    def rod(self, a, b, thick, paint, sides=4):
        """A straight round bar without ends."""
        self.pipe([a, b], thick/2, sides, paint)
    def pipe(self, path, r, sides, paint, caps=False): self.m.tube([self.at(*p) for p in path], [q*self.s for q in r] if isinstance(r, list) else r*self.s, sides, paint, caps)
    def skin(self, r, phi, n):
        """Radius of a wall of n flat sides at an angle, so parts end inside it."""
        return r*math.cos(math.pi/n)/math.cos(math.radians((phi % (360/n))-180/n))
    def ring(self, x, d, r, phi, y): return (x+r*math.sin(math.radians(phi)), y, d-r*math.cos(math.radians(phi)))
    def chip(self, x, d, r, phi, w, y0, y1, t, face, edge):
        """A plate or clamp on a round wall. phi: 0 is the front, 90 the right side."""
        q = math.radians(phi); out, along = V((math.sin(q), -math.cos(q), 0)), V((math.cos(q), math.sin(q), 0)); c = self.at(x, 0, d); c.z = 0
        a, b = [[c+(out*k+along*e)*self.s+V((0, 0, (self.g-y)*self.s)) for e, y in ((-w/2, y1), (w/2, y1), (w/2, y0), (-w/2, y0))] for k in (r, r+t)]
        self.m.face(b, face, True)
        for i in range(4): j = (i+1) % 4; self.m.face([a[i], a[j], b[j], b[i]], edge, True)
    def apron(self, x, d, r, w, l, y0, y1, n, top, edge):
        """Group 3. The square walk round the foot of a tower of n sides, cut into stones that meet its wall. w, l: half its width and half its depth."""
        def out(p): u, v = math.sin(math.radians(p)), -math.cos(math.radians(p)); k = min(w/max(abs(u), 1e-9), l/max(abs(v), 1e-9)); return (x+u*k, d+v*k)
        for i in range(n):
            a, b = i*360/n-180, (i+1)*360/n-180; rim = [out(a), out(b)]
            for u, v in ((-w, -l), (w, -l), (w, l), (-w, l)):
                if a+.1 < math.degrees(math.atan2(u, -v)) < b-.1: rim.insert(1, (x+u, d+v))
            f = [self.at(u, y0, v) for u, v in rim]; self.m.face(f+[self.at(*self.ring(x, d, r, b, y0)), self.at(*self.ring(x, d, r, a, y0))], top, True)
            for p, q in zip(rim, rim[1:]): self.m.face([self.at(p[0], y1, p[1]), self.at(q[0], y1, q[1]), self.at(q[0], y0, q[1]), self.at(p[0], y0, p[1])], edge, True)
        self.m.face([self.at(x+u, y1, d+v) for u, v in ((-w, l), (w, l), (w, -l), (-w, -l))], self.dark, True)
    def disc(self, x, d, px, py, zones, squash=1.0):
        """Group 3. The top picture laid on round floors: (px, py) is its centre there, zones: (radius here, radius there) from the middle outwards, squash: how much flatter the picture is than a circle."""
        a, b = zip(*zones)
        def paint(pts, n=None):
            out = []
            for p in pts: u, v = p.x/self.s+self.cx-x, p.y/self.s-d; r = math.hypot(u, v); k = float(np.interp(r, a, b))/max(r, 1e-6); out.append(self.A.uv('top', px+u*k, py-v*k*squash))
            return out
        return paint
    def ribbon(self, path, wide, paint, both=True, upright=False):
        """Group 3. A flat iron band along points, level or upright, seen from both sides."""
        P = [self.at(*p) for p in path]
        for a, b in zip(P, P[1:]):
            o = V((0, 0, 1)) if not upright else (b-a).cross(V((0, 1, 0))).normalized(); o = o*self.s*wide/2; q = [a-o, b-o, b+o, a+o]; self.m.face(q, paint, True)
            k = (q[1]-q[0]).cross(q[3]-q[0]).normalized()*-.004
            if both: self.m.face([p+k for p in q[::-1]], paint, True)
    def gallery(self, x, d, r0, r1, y0, y1, high, sides, posts, floor, edge, strut, rail, wall, top=None, gap=9, drop=26, thick=2.6):
        """Group 3. A walk round a tower: floor and rim, slanting brackets, posts, hand rail and a middle bar, open at the front over `gap` degrees each way for the ladder. wall: radius of the tower below."""
        R = lambda r, p, y: self.at(*self.ring(x, d, r, p, y)); ph = [i*360/sides-180 for i in range(sides+1)]; face = self.m.face
        for a, b in zip(ph, ph[1:]):
            face([R(r1, a, y0), R(r1, b, y0), R(r0, b, y0), R(r0, a, y0)], top or floor, True); face([R(r1, a, y1), R(r1, b, y1), R(r1, b, y0), R(r1, a, y0)], edge); face([R(wall, a, y1), R(wall, b, y1), R(r1, b, y1), R(r1, a, y1)], self.dark, True)
        k = [gap+(360-2*gap)*i/sides for i in range(sides+1)]; q = r1*math.cos(math.pi/sides)
        self.pipe([self.ring(x, d, q, p, y0-high) for p in k], thick*.6, 3, rail); self.ribbon([self.ring(x, d, q, p, y0-high*.5) for p in k], thick*.8, rail)
        for i in range(posts): p = k[round(i*sides/(posts-1))]; self.rod(self.ring(x, d, q, p, y0+1), self.ring(x, d, q, p, y0-high), thick, rail, 3)
        for i in range(8): p = 22.5+45*i; self.rod(self.ring(x, d, r1*.94, p, y1-1), self.ring(x, d, wall-2, p, y1+drop), 4, strut, 3)
    def pierced(self, look, at, a0, a1, y0, y1, holes, paint, edge):
        """Group 3. An upright wall with holes, so windows and doors lie back in it. look: the side it faces, front, back, right or left; at: its plane; a: columns in front, depths at the sides. holes: (a0, a1, y0, y1, how far back, paint of what is in it)."""
        put = {'front': lambda a, y, t: self.at(a, y, at+t), 'back': lambda a, y, t: self.at(a, y, at-t), 'right': lambda a, y, t: self.at(at-t, y, a), 'left': lambda a, y, t: self.at(at+t, y, a)}[look]; turn = 1 if look in ('front', 'right') else -1
        def face(q, p): self.m.face([put(*e) for e in q[::turn]], p, True)
        rows = sorted({y0, y1, *(h[2] for h in holes), *(min(h[3], y1) for h in holes)}); old = None; bands = []
        for a, b in zip(rows, rows[1:]):
            cut = sorted((h[0], h[1]) for h in holes if h[2] <= a and h[3] >= b); free = tuple(zip([a0]+[c[1] for c in cut], [c[0] for c in cut]+[a1]))
            if bands and bands[-1][2] == free: bands[-1][1] = b
            else: bands.append([a, b, free])
        for a, b, free in bands: [face([(l, b, 0), (r, b, 0), (r, a, 0), (l, a, 0)], paint) for l, r in free if r-l > .1]
        for l, r, a, b, t, p in holes:
            face([(l, b, t), (r, b, t), (r, a, t), (l, a, t)], p); ring = [(l, b), (l, a), (r, a), (r, b)]
            for e, f in zip(ring, ring[1:]+([ring[0]] if b < self.g else [])): face([(*f, 0), (*e, 0), (*e, t), (*f, t)], edge)
    def wedge(self, pts):
        """A sloped or round thing you can walk on or against: the convex shape round the points."""
        import bmesh; b = bmesh.new(); [b.verts.new(self.at(*p)) for p in pts]; bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
        c = Mesh(lambda q, n: [(0, 0)]*len(q)); [c.face([v.co.copy() for v in f.verts]) for f in b.faces]; b.free(); self.cols += 1; c.build(f'Solid{self.cols}-convcolonly', self.M, self.root)
    def flight(self, x, d, r0, r1, path, steps, tread, riser, side, rail, high, post, thick=6, band=20, sides=24):
        """Stair round a tower. path: (phi, py) of the treads, phi 0 at the front, 90 at the right side. side: paint of the outer cheek, rail: of the bars."""
        phis, rows = map(np.array, zip(*path)); at = lambda y: float(np.interp(-y, -rows, phis)); R = lambda r, p, y: self.at(*self.ring(x, d, r, p, y)); face = self.m.face; y = [rows[0]+(rows[-1]-rows[0])*i/steps for i in range(steps+1)]
        o = r1-4
        for i in range(steps):
            a, b = at(y[i]), at(y[i+1]); m, k = self.skin(r0, a, sides)-1, self.skin(r0, b, sides)-1
            face([R(m, a, y[i]), R(r1, a, y[i]), R(r1, a, y[i+1]), R(m, a, y[i+1])], riser, True); face([R(m, a, y[i+1]), R(r1, a, y[i+1]), R(r1, b, y[i+1]), R(k, b, y[i+1])], tread, True)
            face([R(k, b, y[i+1]+5), R(o, b, y[i+1]+5), R(o, a, y[i+1]+5), R(m, a, y[i+1]+5)], riser, True); face([R(o, a, y[i]+5), R(m, a, y[i]+5), R(m, a, y[i+1]+5), R(o, a, y[i+1]+5)], riser, True)
        n = max(2, round((phis[-1]-phis[0])/9)); p = np.linspace(phis[0], phis[-1], n+1); q = np.interp(p, phis, rows)
        for (a, u), (b, v) in zip(zip(p, q), zip(p[1:], q[1:])):
            lo, hi = band*.55, -band*.45
            face([R(r1, a, u+lo), R(r1, b, v+lo), R(r1, b, v+hi), R(r1, a, u+hi)], side, True); face([R(o, a, u+hi), R(r1, a, u+hi), R(r1, b, v+hi), R(o, b, v+hi)], side, True)
            face([R(o, b, v+lo), R(o, a, u+lo), R(o, a, u+hi), R(o, b, v+hi)], side, True); face([R(o, a, u+lo), R(o, b, v+lo), R(r1, b, v+lo), R(r1, a, u+lo)], side, True)
            m = (a+b)/2; w = (u+v)/2; self.wedge([(*self.ring(x, d, r, e, z),) for r in (r0-6, r1) for e, z in ((a, u), (b, v), (a, u+26), (b, v+26))])
        self.pipe([self.ring(x, d, r1-3, a, u-high) for a, u in zip(p, q)], thick*.62, 4, rail)
        for a in np.linspace(phis[0]+.5, phis[-1], post): u = float(np.interp(a, phis, rows)); self.rod(self.ring(x, d, r1-3, a, u), self.ring(x, d, r1-3, a, u-high), thick, rail, 3)

def step_tower():
    """Seven storeys. Each has a cornice, a frieze, corner piers with capitals and a wall set back behind them; the lowest also a carved base and the portal."""
    def ready(rgb): raw = rgb.copy(); heal(rgb, (402, 838, 550, 1003), 584, None, None, 2); return dict(stone=(raw[868:905, 300:342], 1), gate=(raw[840:1001, 402:548], 1.4))
    h = Works('StepTower', 'step_tower', 'step_tower', 27, ready=ready)
    X, D = 473.5, 1056-h.w; stone = h.grain('stone'); row = lambda e, y: (e[int(y), 1]-e[int(y), 0])/2; W = lambda y, k=0: (row(h.fx, y)+k, row(h.sx, y)+k)
    side = lambda q, n: h.front(q) if n.y < -.6 else h.back(q) if n.y > .6 else h.side(q, n)
    def tube(rings, close=False):
        """rings: (row, half width, half depth) from below."""
        P = [[h.at(X+a*w, y, D+b*l) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, l in rings]
        for a, b in zip(P, P[1:]):
            for i in range(4): j = (i+1) % 4; h.m.face([a[i], a[j], b[j], b[i]], lambda q, n: h.dark(q) if n.z < -.6 else stone(q) if n.z > .6 else side(q, n), True)
    def corner(w, rings, t, foot=False, head=False):
        """The same block on all four corners, w wide, standing t in front of the wall behind it. rings: (row, half width, half depth, t if it differs)."""
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            put = lambda pts, paint: h.m.face(pts if a*b > 0 else pts[::-1], paint, True)
            P = [[h.at(X+a*u, y, D+b*v) for u, v in ((x-w, l-t), (x-w, l), (x, l), (x, l-w), (x-t, l-w), (x-t, l-t))] for y, x, l, t in [(*q, t)[:4] for q in rings]]
            for p, q in zip(P, P[1:]):
                for i in range(4): put([p[i], q[i], q[i+1], p[i+1]], side)
            for p, on, up in ((P[0], foot, 0), (P[-1], head, 1)):
                if on:
                    for f in ((p[0], p[1], p[2], p[5]), (p[5], p[2], p[3], p[4])): put(f[::-1] if up else f, stone)
    # Ledges in the top picture: middle and the outer half width and half depth of every ring there
    rings = [(57.5, 54.5), (76, 73), (96.5, 92.5), (121, 115.5), (150.5, 139.5), (187.5, 175), (234.5, 218)]; storeys = [(22, 30, 41, 52, 112, 19), (113, 122, 135, 148, 214, 21), (215, 225, 239, 255, 322, 27), (323, 334, 350, 369, 438, 31), (439, 451, 468, 488, 558, 35), (559, 571, 590, 614, 696, 38), (697, 710, 735, 763, 912, 43)]
    foot = (0, 0)
    for i, (a, b, c, d, e, w) in enumerate(storeys):
        S = W(a+4); F = W((b+c)/2); T, U = W(d+4), W(e-6); q, r = rings[i], rings[i-1] if i else (0, 0); B = W(storeys[i-1][4]-2) if i else (0, 0)
        def ledge(pts, n=None): return [h.A.uv('top', *[m+s*g*math.copysign(np.interp(abs(v), [lo, hi], [ro, rq]), v) for m, g, v, lo, hi, ro, rq, s in ((383.5, 1, p.x/h.s+h.cx-X, B[0], S[0], r[0], q[0], 1), (250.5, -1, p.y/h.s-D, B[1], S[1], r[1], q[1], 1))]) for p in pts]
        o, k = [[h.at(X+g*x, a, D+j*l) for g, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, l in (S, foot)]
        if i: [h.m.face([o[j], o[(j+1) % 4], k[(j+1) % 4], k[j]], ledge, True) for j in range(4)]
        else: h.m.face(o, ledge, True)
        e = storeys[i+1][0] if i < 6 else e; foot = (U[0]-5, U[1]-5); z = (d-c)/(e-6-d); tube([(e, *foot), (c, T[0]-5-(U[0]-T[0])*z, T[1]-5-(U[1]-T[1])*z), (c, *F), (b, *F), (b, *S), (a, *S)])
        corner(w, [(e, *U), (d-.4, *T)], 5.4); C = (T[0]+5, T[1]+5); corner(w+9, [(d, *C), (c-.3, *C)], 10.4, True, i in (0, 1))
    U = W(960); V = W(985); M = W(930); tube([(h.g, V[0]-6, V[1]-6), (977, V[0]-6, V[1]-6), (975, U[0]-6, U[1]-6), (918, M[0]-6, M[1]-6), (912, W(906)[0]-5, W(906)[1]-5)])
    corner(92, [(h.g, *V), (978, *V)], 6.4, True, True); corner(60, [(976, U[0]+4, U[1]+4, 10.4), (952, *M, 6.4-(U[0]-M[0])*34/57), (941, M[0]-3, M[1]-3, 3.4-(U[0]-M[0])*23/57), (912.5, *M, 6.4)], 6.4, True, True)
    h.m.face([h.at(X+a*(V[0]-6), h.g, D+b*(V[1]-6)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], h.dark, True)
    # The portal
    f = D-V[1]; gate = lambda q, n: [h.A.uv('gate', h.cx+p.x/h.s-402, h.g-p.z/h.s-840) for p in q]; box = lambda x0, x1, y0, y1, d0, d1: h.box(x0, x1, y0, y1, d0, d1, stone, gate)
    for a, b, c, d in ((414, 433, 404, 440), (516, 535, 510, 546)): box(a, b, 861, 980, f-5, f+40); box(c, d, 978, h.g, f-9, f+20)
    box(406, 544, 843, 853, f-9, f+45); box(409, 541, 853, 863, f-6, f+45); box(440, 510, 994, h.g, f-14, f-1)
    arch = [(446, 995), (446, 912), (454, 893), (474.5, 877), (496, 893), (504, 912), (504, 995)]; A = [h.at(x, y, f-2) for x, y in arch]; B = [h.at(x, y, f+4) for x, y in arch]
    h.m.face([h.at(432.8, 995, f-2), A[0], A[1], A[2], A[3], h.at(474.5, 862.6, f-2), h.at(432.8, 862.6, f-2)], gate, True); h.m.face([A[6], h.at(516.2, 995, f-2), h.at(516.2, 862.6, f-2), h.at(474.5, 862.6, f-2), A[3], A[4], A[5]], gate, True)
    for i in range(6): h.m.face([A[i+1], A[i], B[i], B[i+1]], stone, True)
    h.m.face(B[::-1] if (B[1]-B[0]).cross(B[2]-B[0]).y > 0 else B, gate, True)
    for i, (a, b, c, d, e, w) in enumerate(storeys): x, l = W(d+4); h.solid(X-x, X+x, a, D-l, D+l, e if i < 6 else 999)
    return h

def pane(h, pts, thick, paint, stone, out, back=True, open_=()):
    """Group 2. A flat part of any outline, for example a frame with an arch: pts as (px, py, d), thick as (x, depth) towards its back side, out: where it looks. open_: numbers of the edges that stay without a rim, because something covers them."""
    far = [(x+thick[0], y, d+thick[1]) for x, y, d in pts]; put(h, pts, paint, out)
    if back: put(h, far, paint, tuple(-v for v in out))
    n = len(pts); a = [h.at(*p) for p in pts]; b = [h.at(*p) for p in far]; turn = sum(((a[i]-a[0]).cross(a[i+1]-a[0]) for i in range(1, n-1)), V()).dot(V(out)) > 0
    for i in range(n):
        if i in open_: continue
        q = [a[i-1], b[i-1], b[i], a[i]]; h.m.face(q if turn else q[::-1], stone, True)

def girth(h, body, rows, paint, caps=False, l=1, r=1):
    """Group 2. Ledge round a block. body: (left, right, front, back), rows from the foot up: (row, how far it stands out). l, r: 0 keeps the left or right side flat."""
    a, b, c, e = body; h.m.loft([[h.at(x, y, d) for x, d in ((a-o*l, c-o), (b+o*r, c-o), (b+o*r, e+o), (a-o*l, e+o))] for y, o in rows], paint, caps, flat=True)

def quarter(h, x, d, sample, top, under, level=.85):
    """Group 2. Paint for something round at x, d: each quarter wears the front picture round its middle column sample, mirrored where two quarters meet. Faces flatter than level wear top or under."""
    def paint(q, n):
        if abs(n.z) > level: return (top if n.z > 0 else under)(q, n)
        off = (lambda p: p.x/h.s+h.cx-x) if abs(n.y) >= abs(n.x) else (lambda p: p.y/h.s-d); return h.A.face('front', [(sample+off(p), h.g-p.z/h.s) for p in q])
    return paint

def ledge(h, rows, under, back):
    """Group 2. Paint for a ledge round a building. Seen from above it goes on with rows of its own edge, laid along its length. under, back: paints for below and for the back."""
    def paint(q, n):
        if n.z > .6:
            u, v = [h.cx+p.x/h.s for p in q], [p.y/h.s for p in q]; along = max(u)-min(u) > max(v)-min(v); w, k = (v, u) if along else (u, v)
            return h.A.face('front' if along else 'side', [((0 if along else h.w)+a, rows[0]+(rows[1]-rows[0])*(b-min(w))/(max(w)-min(w))) for a, b in zip(k, w)])
        return under(q, n) if n.z < -.6 else h.front(q) if n.y < -.5 else h.side(q, n) if abs(n.x) > .5 else back(q)
    return paint

def casement(h, place, l, r, top, spring, apex, foot, paint, stone, thick, out, box, foils):
    """Group 2. Window or door frame with a scalloped arch on small columns, and its sill. place: (column, row) to a point. box: builds the sill from left, right, top and foot."""
    a, b = l+11, r-11; pts = [(l, foot), (l, top), (r, top), (r, foot), (b, foot)]+arch(a, b, spring, apex, foils)[::-1]+[(a, foot)]
    pane(h, [place(u, y) for u, y in pts], thick, paint, stone, out, False)
    if box: box(l-4, r+4, foot-.5, foot+9)

def coping_ring(h, body, y, outer, inner, sample):
    """Mitred stone courses. Keep the paving joints at the scale of the plan."""
    a, b, c, d = body
    def corners(w): return [(a-w, y, c-w), (b+w, y, c-w), (b+w, y, d+w), (a-w, y, d+w)]
    outside, inside = corners(outer), corners(-inner)
    l, t, r, z = sample
    for i in range(4):
        q = [outside[i-1], outside[i], inside[i], inside[i-1]]
        count = max(1, round((V(q[1])-V(q[0])).length/(r-l)))
        axis = (V(q[1])-V(q[0])).normalized()
        width = (V(q[1])-V(q[0])).length/count
        for j in range(count):
            # Only the two corner cuts are diagonal. Interior joints are square.
            def at(u, inset):
                delta = min(max(u*width, inset), width*count-inset)
                return V(q[0])+axis*delta+V((-axis.z, 0, axis.x))*inset
            w = outer+inner
            pts = [at(j, 0), at(j+1, 0), at(j+1, w), at(j, w)]
            def paint(points, n):
                return h.A.face('top', [(l+(p-pts[0]).dot(axis)*(r-l)/width, z if i < 2 else t) for i, p in enumerate(pts)])
            put(h, pts, paint, (0, 0, 1))

def lighthouse():
    X, D = 464, 133; r = lambda y: float(np.interp(y, [315, 909], [91.5, 136.5])); base = [(990, 155), (966, 154), (964, 150), (938, 149), (936, 146), (914, 144.5), (909, 136.5)]; R = lambda y: np.interp(y, [315, 909, 914, 936, 938, 964, 966, 990], [91.5, 136.5, 144.5, 146, 149, 150, 154, 155])
    def ready(rgb):
        raw = rgb.copy(); more = dict(stone=(raw[978:989, 428:500], 1), red=(raw[596:650, 370:436], 1), step=(raw[965:976, 432:498], 1), gate=(raw[805:991, 396:534], 1), pane=(raw[318:782, 437:492], 1), cap=(raw[36:320, 380:548], 1.3))
        # Sample the paving between two posts. Repeat the radial joints without the railing.
        plan = picture('buildings/top_6.webp')
        v, u = np.mgrid[-150:150, -150:150]
        theta = np.arctan2(u, v) % (math.pi/12) + math.pi/24
        radius = np.interp(np.hypot(u, v), (84, 146), (121, 143))
        joints = sample(plan, 1153+radius*np.sin(theta), 243-.96*radius*np.cos(theta))
        stone = tiles(raw, 925, 858, 937, 937, 300, 300)
        # Keep the dark mortar lines while using the jamb's finer stone grain across each slab.
        mortar = np.minimum(1., joints.mean(2, keepdims=True)/.48)
        more['paving'] = ((stone*.58+joints*.42)*mortar, 1.4)
        more['jamb'] = (stone[:106, :48], 2)
        more['moulding'] = (raw[117:135, 441:488], 3)
        heal(rgb, (396, 800, 533, 992), 606, raw, None, 2)
        for x in (464, 1070):
            for a, b in ((318, 410), (434, 528), (556, 648), (686, 780)): heal(rgb, (x-28, a, x+28, b), -54, None, None, 3)
        for a, b, k in ((221, 230, 9), (242, 252, 9)): heal(rgb, (440, a, 492, b), (0, k), None, None, 1)
        far = picture('buildings/lighthouse_back.webp')
        for x in (465, 1049):
            for a, b in ((318, 410), (434, 528), (556, 648), (686, 780)): heal(far, (x-28, a, x+28, b), -54, None, None, 3)
        w = round(math.pi*280); c = wrap_views([(p, x, R, lambda y: y, lambda y: 0*y) for p, x in ((rgb, 464), (rgb, 1070), (far, 465), (far, 1049))], 316, 990, w, 16); more['wall'] = (np.roll(c, -round(w/32), 1), .85); more['glass'] = (rolled(raw, (464,), 121, 211, lambda y: 68+0*y, 106, 0), 1.5); more['rim'] = (rolled(raw, (464,), 267, 287, lambda y: 122+0*y, 190, 4, 11.25), 1)
        p = np.radians(np.linspace(-15, 15, 38)); y = np.arange(211, 266.)[:, None]; more['drum'] = (sample(rgb, 464+73*np.sin(p)[None], y+0*p), 1.2); return more
    h = Works('Lighthouse', 'lighthouse', 'lighthouse', 25, wall=937, ready=ready, views=.12, over=.8); n = 16; ph = [i*360/n-180+11.25 for i in range(n+1)]; P = lambda q, p, y: h.at(*h.ring(X, D, q, p, y)); stone, red, step = h.grain('stone'), h.grain('red'), h.grain('step')
    def band(q, y, r1, z, name, y0, per=360, n=n, off=11.25):
        """One course of the round wall, painted from a rolled sheet that repeats every `per` degrees."""
        w, hi = h.A.at[name][6:8]
        for i in range(n): a, b = i*360/n-180+off, (i+1)*360/n-180+off; u = ((a+45-off) % per)/per*w; v = u+w*(360/n)/per; h.quad([P(q, a, y), P(q, b, y), P(r1, b, z), P(r1, a, z)], name, [(u, y-y0), (v, y-y0), (v, z-y0), (u, z-y0)])
    for (y, q), (z, e) in zip(base, base[1:]): band(q, y, e, z, 'wall', 316)
    for y, z in ((909, 618), (618, 316)): band(r(y), y, r(z), z, 'wall', 316)
    h.m.face([P(155, p, 990) for p in ph[:0:-1]], h.dark, True)
    # The gallery on its brackets
    band(r(316), 316, 92, 287, 'wall', 316+0) if False else [h.m.face([P(r(316), a, 316), P(r(316), b, 316), P(92, b, 287), P(92, a, 287)], red) for a, b in zip(ph, ph[1:])]
    under = [h.m.face([P(92, a, 287), P(92, b, 287), P(118, b, 287), P(118, a, 287)], step, True) for a, b in zip(ph, ph[1:])]
    band(118, 287, 119, 281, 'rim', 267, 90); band(119, 281, 122, 280, 'rim', 267, 90); band(122, 280, 122, 267, 'rim', 267, 90)
    def floor(q, n):
        return [h.A.uv('paving', 150+1.2*(p.x/h.s+h.cx-X), 150-1.2*(p.y/h.s-D)) for p in q]
    # Bridge the sixteen rim panels to the twelve faces of the lantern without gaps.
    for quadrant in range(4):
        start = 90*quadrant
        outside = [P(122, start-11.25+22.5*i, 267) for i in range(5)]
        inside = [P(73, start-15+30*i, 267) for i in range(4)]
        for i, j, k, l in ((0, 1, 0, 1), (1, 2, 1, 2), (2, 3, 2, 2), (3, 4, 2, 3)):
            h.m.face([outside[i], outside[j], inside[l]]+([inside[k]] if k != l else []), floor, True)
    for i in range(16):
        p = i*22.5; w = 8; q = math.radians(p); o, t = V((math.sin(q), -math.cos(q), 0)), V((math.cos(q), math.sin(q), 0)); c = h.at(X, 0, D); c.z = 0; pt = lambda e, k, y: c+(o*k+t*e)*h.s+V((0, 0, (h.g-y)*h.s))
        prof = [(116, 286.5), (112, 297), (101, 305), (99, 317)]
        for (k, y), (l, z) in zip(prof, prof[1:]): h.m.face([pt(-w, l, z), pt(w, l, z), pt(w, k, y), pt(-w, k, y)], lambda q, n, y=y, z=z: [h.A.uv('cap', X+e-380, v-38) for e, v in ((-w, z), (w, z), (w, y), (-w, y))], True)
        for e in (-w, w): f = [pt(e, k, y) for k, y in prof]+[pt(e, 89.6, 317), pt(e, 89.6, 286.5)]; h.m.face(f if e > 0 else f[::-1], stone, True)
        h.m.face([pt(-w, 89.6, 317), pt(w, 89.6, 317), pt(w, 99, 317), pt(-w, 99, 317)][::-1], stone, True)
    k = [15+30*i for i in range(13)]
    for i in range(12):
        x, y, d = h.ring(X, D, 114, k[i], 268); h.rod((x, y, d), (x, 221, d), 6, red); h.m.lathe(h.at(x, 223, d), (0, 0, 1), [(0, .02), (6*h.s, 5.5*h.s), (11*h.s, .001)], 4, red)
    for y in (228, 248): h.pipe([h.ring(X, D, 114, p, y) for p in k], 1.9, 3, red)
    # Lantern, dome, ball and spike
    band(73, 267, 73, 217, 'drum', 211, 30, 12, -15); band(73, 217, 75, 215, 'drum', 211, 30, 12, -15); [h.m.face([P(q, a*30-15, y), P(q, a*30+15, y), P(e, a*30+15, z), P(e, a*30-15, z)], red, True) for q, y, e, z in ((75, 215, 75, 209), (75, 209, 68, 209)) for a in range(12)]
    # Project the stepped metal lip from its own narrow strip above the lantern glass.
    for i in range(12):
        a, b = i*30-15, i*30+15
        for q, y, e, z in ((68, 135, 74, 134), (74, 134, 74, 130), (74, 130, 76, 129), (76, 129, 76, 122)):
            h.quad([P(q, a, y), P(q, b, y), P(e, b, z), P(e, a, z)], 'moulding',
                   [(3, y-118), (43, y-118), (43, z-118), (3, z-118)])
    for i in range(12):   # each pane is a 30 degree slice of the picture, the lamp stands in the middle one
        a = i*30-15; j = (i % 3)-1; j = j if i % 3 != 2 else 1; u = [(math.sin(math.radians(v))*68+464) for v in ((-16.5, 17.5) if i % 3 == 0 else (17.5, 48) if i % 3 == 1 else (-47, -16.5))]; h.m.face([P(68, a, 209), P(68, a+30, 209), P(68, a+30, 135), P(68, a, 135)], lambda q, n: [h.A.uv('cap', e[0]-380, e[1]-36) for e in ((u[0], 206), (u[1], 206), (u[1], 134), (u[0], 134))], True)
    dome = h.disc(X, D, 1153, 242, [(0, 0), (15, 28), (38, 62), (56, 92), (68, 110), (76, 114)]); prof = [(76, 122), (68, 121), (62, 108), (49, 93), (31, 82), (15, 77)]
    for (q, y), (e, z) in zip(prof, prof[1:]): [h.m.face([P(q, i*30-15, y), P(q, i*30+15, y), P(e, i*30+15, z), P(e, i*30-15, z)], dome) for i in range(12)]
    h.m.lathe(h.at(X, h.g, D), (0, 0, 1), [((h.g-y)*h.s, q*h.s) for y, q in ((78, 16), (73, 15), (71, 8), (65, 8), (60, 12), (53, 13), (46, 10), (41, 3))], 8, lambda q, n: [h.A.uv('cap', 84+max(-12, min(12, ((p.x/h.s) if abs(n.y) >= abs(n.x) else (p.y/h.s-D)))), h.g-p.z/h.s-36) for p in q]); h.pipe([(X, 42, D), (X, 12, D)], [2.4, .5], 4, red)
    # Windows with their stone frames on all four sides
    for p in (0, 90, 180, 270):
        q = math.radians(p); o, t = V((math.sin(q), -math.cos(q), 0)), V((math.cos(q), math.sin(q), 0)); c = h.at(X, 0, D); c.z = 0
        for top, foot in ((323, 403), (441, 523), (562, 643), (692, 775)):
            if p == 0 and foot > 800: continue
            line = [(-24, foot), (24, foot), (24, foot-10), (22, foot-12), (22, top+17), (11, top+2), (-11, top+2), (-22, top+17), (-22, foot-12), (-24, foot-10)]; line = [line[i] for i in (0, 1, 2, 4, 5, 6, 7, 9)]
            f, b = [[c+(o*(r(foot)*.9808+(4 if a else -.1-max(0, abs(e)-r(y)*.195)*.4))+t*e)*h.s+V((0, 0, (h.g-y)*h.s))-o*h.s*(foot-y)*.0757 for e, y in line] for a in (1, 0)]
            h.m.face(f, lambda q, n: [h.A.uv('pane', 27.5+e*.96, y+(1 if y < foot-30 else -1)-318) for e, y in line], True)
            for i in range(8):
                j = (i+1) % 8
                # On the narrow courses the sill spans three wall facets. Follow the two corners.
                back = [b[i]]
                if i == 0 and 24-r(foot)*.195 > 2:
                    back.extend(h.at(*h.ring(X, D, r(foot)-.1, p+angle, foot)) for angle in (-11.25, 11.25))
                h.m.face(back+[b[j], f[j], f[i]], stone, True)
    jamb = h.swatch(1, 1, 47, 105, 'jamb')
    # The portal: steps, jambs, arch, keystone and the door set back
    face = lambda q, n: [h.A.uv('gate', h.cx+p.x/h.s-396, h.g-p.z/h.s-805) for p in q]; box = lambda x0, x1, y0, y1, d0, d1: h.box(x0, x1, y0, y1, d0, d1, jamb, face)
    box(399, 530, 977, 990, -48, 0); box(405, 523, 964, 978, -35, 0)
    for a, b, s in ((413, 432, 0), (498, 517, 0)): box(a, b, 850, 943, -24, 14); box(a-3, b+2, 942, 965, -27, 14); box(a-(6 if a < 464 else 1), b+(1 if a < 464 else 5), 834, 856, -29, 14)
    outer, inner = [(417, 835), (434, 821), (453, 815), (476, 815), (495, 821), (512, 835)], [(431, 853), (440, 845), (455, 839), (473, 839), (489, 845), (498, 853)]
    for i in range(5): g = [inner[i], inner[i+1], outer[i+1], outer[i]]; f, k = [[h.at(*p, d) for p in g] for d in (-24, 10)]; h.m.face(f, face, True); h.m.face(k[::-1], jamb, True); [h.m.face([f[(j+1) % 4], f[j], k[j], k[(j+1) % 4]], jamb, True) for j in range(4)]
    box(453, 476, 809, 830, -29, 14); h.m.face([h.at(x, y, -18.5) for x, y in [(431.4, 964.5), (498.6, 964.5), (498.6, 852.5), (489.3, 844.4), (473, 838.4), (455, 838.4), (439.7, 844.4), (431.4, 852.5)]], face, True)
    h.solid(354, 574, 291, 20, 242); h.solid(398, 530, 100, 65, 197, 291); h.solid(399, 530, 964, -35, 10); h.solid(399, 530, 977, -48, -35)
    return h

def chimney():
    X, D, r = 495, 104, lambda y: float(np.interp(y, [66, 290, 530, 845], [61, 69, 80, 92])); rows = [0, 66, 148, 243, 357, 458, 605, 717, 1024]; there = [0, 64, 143, 238, 352, 455, 602, 716, 1024]
    back = lambda a, b: lambda y: a+np.abs((y-a+4*(b-a)) % (2*(b-a))-(b-a))   # rows to and fro between two courses
    def ready(rgb):
        # Unroll a clean sector of the outer grating between two stanchions.
        plan = picture('buildings/top_8.webp')
        v, u = np.mgrid[0:22, 0:56]
        angle = (u+13)/214
        mesh = sample(plan, 1152+(221-v)*np.sin(angle), 765-.962*(221-v)*np.cos(angle))
        # Repeat a quarter of the brick lip opposite the ladder.
        v, u = np.mgrid[0:18, 0:148]
        angle = (u-74)*math.pi/294
        lip = sample(plan, 1152+(100-v)*np.sin(angle), 765-.96*(100-v)*np.cos(angle))
        raw_rim = rgb[519:530, 440:478]
        rim = .28*raw_rim + .72*raw_rim.mean(2, keepdims=True)
        raw = rgb.copy(); more = dict(grate=(tiles(mesh, 0, 0, 56, 22, 108, 60), 2.4),
            rim=(tiles(rim, 0, 0, 38, 11, 68, 11), 2),
            lip=(lip, 2), apron=(tiles(raw, 983, 885, 1073, 918, 224, 224), 2), gold=(np.repeat(raw[817:819, 398:480], 4, 0), 1), slab=(raw[841:849, 392:598], 1), iron=(sample_strip(raw, [(433, 853), (439, 876)], 5), 1), stone=(raw[876:960, 1056:1085], 1), red=(raw[894:901, 443:550], 1))
        for x, t, c in ((495, 0, 0), (1031, -4, 1)):   # behind rails, brackets and the ladder: the courses beside them
            for a, b, p, q in ((60, 95, 98, 142), (243, 314, 316, 352), (486, 559, 561, 601), (806, 850, 760, 803)): heal(rgb, (x-100, a+t, x+(92 if c else 100), b+t), 0, None if c else raw, lambda y, p=p+t, q=q+t: back(p, q)(y), 2)
        side = rgb.copy(); heal(rgb, (476, 60, 524, 850), 536, side, lambda y: np.interp(y, rows, there), 3); w = 584
        far = picture('buildings/chimney_back.webp')
        for x in (497, 1032):
            for a, b, p, q in ((56, 90, 95, 138), (236, 310, 312, 348), (482, 555, 557, 597), (802, 846, 756, 799)): heal(far, (x-104, a, x+(104 if x < 600 else 74), b), 0, None, lambda y, p=p, q=q: back(p, q)(y), 2)
        radius = lambda y: np.interp(y, [66, 290, 530, 845], [61, 69, 80, 92]); sag = lambda y: np.interp(y, [66, 300, 600, 720], [4.5, 4, 1.5, 0]); to = lambda *q: lambda y: np.interp(y, rows, q); rear = to(0, 62, 146, 237, 354, 455, 603, 714, 1024)
        c = wrap_views([(rgb, X, radius, lambda y: y, sag), (side, 1031, radius, to(*there), sag), (far, 497, radius, rear, sag), (far, 1032, radius, rear, sag)], 64, 844, w, 14); more['wall'] = (np.roll(c, -round(w*.625), 1), 1); return more
    h = Works('Chimney', 'chimney', 'chimney', 44, wall=924, ready=ready, dark=(458, 940)); n = 12; ph = [i*360/n-180 for i in range(n+1)]; P = lambda q, p, y: h.at(*h.ring(X, D, q, p, y))
    gold, iron, stone = (h.grain(k) for k in ('gold', 'iron', 'stone'))
    # Keep the rolled lip on top, even where the longest edge reverses direction.
    def floor(q, n):
        return [h.A.uv('rim', u, v) for u, v in ((2, 9), (53, 9), (53, 2), (2, 2))]
    for y, z in ((840.3, 690), (690, 530), (530, 290), (290, 67)):
        for i in range(n): a, b = ph[i], ph[i+1]; u, v = (a+180)/360*584, (b+180)/360*584; h.quad([P(r(y), a, y), P(r(y), b, y), P(r(z), b, z), P(r(z), a, z)], 'wall', [(u, y-64), (v, y-64), (v, z-64), (u, z-64)])
    # The mouth of the flue is open and black inside
    soot = h.disc(X, D, 1153, 757, [(0, 0), (900, 30)])
    mesh = h.swatch(2, 2, 106, 58, 'grate')
    for i, (a, b) in enumerate(zip(ph, ph[1:])):
        u = 1+48*(i % 3)
        h.quad([P(53, a, 56), P(53, b, 56), P(42, b, 56), P(42, a, 56)],
               'lip', [(u, 1), (u+48, 1), (u+43, 17), (u+5, 17)])
    for i in range(12): a, b = i*30-180, i*30-150; h.m.face([P(42, b, 125), P(42, a, 125), P(42, a, 56), P(42, b, 56)], soot)
    h.m.face([P(42, i*30, 125) for i in range(12)], soot, True)
    for y, q, inner, high, top in ((56, 71, 53, 27, mesh), (277, 88, r(277), 27, mesh), (520, 98, r(520), 27, mesh)): h.gallery(X, D, inner, q, y, y+11, high, 12, 9, floor, floor, iron, gold, r(y+11), top)
    # The caged ladder on the front
    def pole(p, y, out): q = r(y)+out; return (X+p, y, D-math.sqrt(q*q-p*p))
    for s in (-11, 11): h.pipe([pole(s, y, 6) for y in (840, 530, 290, 28)], 1.6, 3, gold)
    for y in range(828, 34, -15): a, b = pole(-11, y, 6), pole(11, y, 6); h.ribbon([a, b], 2.4, gold)
    for hoops in ((816, 745, 683, 620, 557, 492), (466, 430, 378, 318, 250), (223, 162, 101, 31)):
        lo, hi = hoops[0], hoops[-1]
        arc = lambda y: [(X+15*math.sin(t), y, D-r(y)-3-31*math.cos(t)) for t in (math.pi*k/4 for k in (-2, -1, 0, 1, 2))]
        for y in hoops: h.ribbon([pole(-11, y, 6), *arc(y), pole(11, y, 6)], 4, gold)
        for k in (1, 2, 3): h.rod(arc(lo)[k], arc(hi)[k], 2.6, gold, 3)
    # The house at the foot: piers, plinth, cornice and the hood over the door
    side = lambda q, n: h.side(q, n) if abs(n.x) > .5 else h.back(q)
    def block(x0, x1, y0, y1, d0, d1, front=h.front): h.m.box(h.at(x0, y1, d0), h.at(x1, y0, d1), lambda q, n: stone(q, n) if n.z > .5 else h.dark(q, n) if n.z < -.5 else front(q) if n.y < -.5 else side(q, n))
    block(396, 594, 850, 999, 6, 202); [block(x0, x1, 963, 999, d0, d1) for x0, x1 in ((386, 441), (553, 604)) for d0, d1 in ((0, 90), (128, 208))]
    def walk(q, n):
        return [h.A.uv('apron', 112+p.x/h.s+h.cx-X, 112+p.y/h.s-D) for p in q]
    h.apron(X, D, r(840), 107, 106, 840, 851, n, walk, h.grain('slab'))
    for x0, x1 in ((391, 410), (580, 599)):
        for d0, d1 in ((2, 21), (187, 206)): block(x0, x1, 866, 965, d0, d1); block(x0-3, x1+3, 862, 872, d0-3, d1+3)
    for d0, d1 in ((21, 51), (163, 187)):
        for x0, x1 in ((391, 398), (592, 599)): block(x0, x1, 866, 965, d0, d1)
    red = h.grain('red'); h.box(471, 519, 926, 959, 201, 206, red, None, None, h.back); h.box(392, 397, 926, 959, 77, 125, red, None, h.side)
    for x0, x1 in ((441, 457), (537, 553)): block(x0, x1, 902, 999, -4, 8); block(x0, x1, 980, 999, -6, 8)
    h.box(439, 554, 892, 902, -20, 8, red, h.front)
    for x in (448, 545): h.bar((x, 902, -16), (x, 922, -3), 4, iron)
    for x in (428, 565):
        for d, e in ((-1, 6), (209, 202)): h.bar((x, 851, d), (x, 880, e), 5, iron)
    for d in (61, 156):
        for x, e in ((389, 396), (601, 594)): h.bar((x, 851, d), (e, 880, d), 5, iron)
    h.rail([(390, 840, 0), (600, 840, 0), (600, 840, 208), (390, 840, 208), (390, 840, 0)], 23, 34, 2.6, gold)
    h.solid(388, 601, 840, 0, 205); h.solid(425, 565, 34, 32, 172, 840)
    return h

def storage_tank():
    X, D, R = 409, 296, 299; rows = [0, 156, 291, 455, 625, 844, 880, 1024]; there = [0, 172, 308, 461, 629, 842, 878, 1024]
    def ready(rgb):
        raw = rgb.copy(); more = dict(beam=(sample_strip(raw, [(150, 765), (201, 715), (242, 685), (285, 657), (335, 625), (387, 597), (420, 577), (525, 520)], 19), 1),
            bar=(raw[861:875, 110:164], 1), plate=(raw[646:697, 309:341], 1), pipe=(raw[242:412, 203:217].swapaxes(0, 1), 1), thin=(raw[352:486, 245:256].swapaxes(0, 1), 1),
            clamp=(raw[223:237, 180:232], 1), tread=(raw[616:624, 292:311], 1), riser=(raw[616:624, 292:311]*.72, 1), sill=(raw[859:877, 108:165], 1))
        heal(rgb, [(170, 600), (240, 543), (300, 512), (400, 462), (500, 412), (620, 347), (650, 325), (650, 545), (550, 625), (500, 640), (440, 675), (345, 735), (300, 745), (240, 795), (170, 840)], 700, raw, lambda y: np.interp(y, rows, there), 8)
        heal(rgb, (176, 150, 274, 882), 92)
        heal(rgb, [(870, 310), (905, 270), (975, 222), (1030, 188), (1080, 160), (1120, 135), (1204, 140), (1204, 278), (1150, 290), (1100, 325), (1010, 392), (975, 420), (926, 475), (880, 530)], -651, raw, lambda y: np.interp(y, there, rows), 8); heal(rgb, (1322, 160, 1445, 884), -118)
        far = picture('buildings/storage_tank_back.webp'); heal(far, (90, 138, 218, 414), 122); heal(far, (1262, 140, 1445, 884), -185)
        sag = lambda y: 9*np.clip((455-y)/300, 0, 1); to = lambda *q: lambda y: np.interp(y, rows, q); w = round(math.pi*R)
        c = wrap_views([(rgb, X, lambda y: R, lambda y: y, sag), (rgb, 1137, lambda y: 297, to(*there), sag), (far, 433, lambda y: 304, to(0, 157, 297, 452, 623, 842, 878, 1024), sag), (far, 1115, lambda y: 302, to(0, 154, 311, 463, 629, 842, 878, 1024), sag)], 156, 880, 2*w, 40)
        more.update(wall=(c[:, :w], .8), rear=(c[:, w:], .8)); return more
    h = Works('StorageTank', 'storage_tank', 'storage_tank', 11, wall=842, ready=ready, views=.12, over=.75,
        roof=lambda sky: heal(sky, [(1008, 815), (1050, 850), (1050, 922), (975, 900), (970, 825)], 0, flip=1129.5))
    lid = h.disc(X, D, 1129.5, 742, [(0, 0), (292, 186)], 1.0)
    n = 24; w = round(math.pi*R); ph = [i*360/n-180 for i in range(n+1)]; ring = lambda r, y: [h.at(*h.ring(X, D, r, p, y)) for p in ph]
    def band(r, y, q, z, v0, v1):
        a, b = ring(r, y), ring(q, z)
        for i in range(n): u = ((ph[i]+45) % 180)/180*w; e = u+w/n*2; h.quad([a[i], a[i+1], b[i+1], b[i]], 'wall' if -45 <= ph[i] < 134 else 'rear', [(u, v0-156), (e, v0-156), (e, v1-156), (u, v1-156)])
    band(310, 880, 310, 844, 879, 846); band(310, 844, R, 842, 847, 842); band(R, 842, R, 182, 842, 183); band(R, 182, 304, 180, 184, 181); band(304, 180, 304, 158, 181, 160); band(304, 158, 292, 158, 162, 157); band(292, 158, 292, 170, 157, 168)
    h.m.face(ring(292, 170)[:-1], lid, True); h.m.face(ring(310, 880)[:0:-1], h.dark, True)
    hatch = [[h.at(X+122+47*math.cos(t), y, D+158+47*math.sin(t)) for t in (math.tau*i/10 for i in range(10))] for y in (171, 163)]; h.m.loft(hatch, lambda q, n: lid(q))
    beam, bar, pipe, thin = (h.grain(k) for k in ('beam', 'bar', 'pipe', 'thin')); clamp = h.grain('clamp'); plate = lambda q, n: [h.A.uv('plate', *p) for p in ((1, 50), (31, 50), (31, 1), (1, 1))]
    h.flight(X, D, R, 339, [(-62, 866), (-38, 705), (0, 566), (45, 432), (66, 338), (90, 246), (92, 233)], 34, h.grain('tread'), h.grain('riser'), beam, bar, 90, 18)
    # The landing at the top and the foot plate
    P = lambda r, p, y: h.at(*h.ring(X, D, r, p, y))
    for a, b, y, z, k in ((92, 104, 232, 250, 'beam'), (-68, -62, 858, 880, 'sill')):
        g = h.grain(k); h.m.loft([[P(R-2, a, v), P(339, a, v), P(339, b, v), P(R-2, b, v)] for v in (z, y)], g, True, True, True)
    end = [h.ring(X, D, 336, 92, 142), h.ring(X, D, 336, 103, 142), h.ring(X, D, 303, 103, 142)]; h.pipe(end, 3.7, 4, bar)
    for r, p in ((336, 103), (320, 103), (303, 103), (336, 97)): h.rod(h.ring(X, D, r, p, 233), h.ring(X, D, r, p, 142), 6, bar, 3)
    h.rod(h.ring(X, D, 336, -61.5, 870), h.ring(X, D, 336, -61.5, 776), 7, bar)
    for p, y in ((-16.5, 646), (22, 533), (55, 398), (97, 252)): h.chip(X, D, h.skin(R, p, n)-1.2, p, 32, y, y+50, 6, plate, beam); h.rod(h.ring(X, D, 302, p, y+40), h.ring(X, D, 336, p, y-(18 if p < 90 else 6)), 9, beam)
    # The pipes beside the front, as in the front, top, back and left pictures
    for p, q, e, top, foot, turn in ((-39, -30.5, 0, 165, 832, -9),):
        a = lambda r, v, y: h.ring(X, D, r, v, y)
        over = [a(256, p, 172), a(256, p, 164), a(268, p, 161), a(293, p, 158), a(306, p, 163)] if p < 0 else [a(306, p-turn*.75, top-2), a(308, p-turn*.35, top-1), a(310, p-turn*.08, top+5)]
        h.pipe([*over, a(310, p, top+17), a(310, p, foot-12), a(312, p+turn*.3, foot+3), a(322, p+turn*.8, foot+4), a(328, p+turn, foot+18), a(328, p+turn, 880)], 18, 7, pipe, True); h.pipe([a(306, p-turn*.62, top-2), a(306, p-turn*.76, top-2)] if p > 0 else [a(256, p, 171), a(256, p, 165)], 21, 8, clamp, True)
        low = 632 if p < 0 else foot+4
        h.pipe([a(296, q, top+34), a(304, q, top+34), a(306, q, top+44), a(306, q, low)], 7.5, 5, thin)
        for y in (229+e, 425+e*.8, *((644,) if p > 0 else ())): h.chip(X, D, h.skin(R, p, n)-1.2, p, 52, y-7, y+7, 33, clamp, clamp)
        for y in (340+e*.8, 495+e*.3, *((721,) if p > 0 else ())): h.chip(X, D, h.skin(R, q, n)-1.2, q, 28, y-6, y+6, 18, clamp, clamp)
    h.wedge([h.ring(X, D, r, p, y) for p in ph[:-1:2] for r, y in ((302, 880), (302, 160))])
    return h

def control_tower():
    """A shaft with ledges, hoods and pipes on a low hall; on eight brackets a walk with a rail and a cab whose glass leans outwards, twelve sides so that front and side view both fit."""
    def ready(rgb):
        raw = rgb.copy(); more = dict(cement=(raw[322:374, 438:564], 1), soffit=(raw[303:314, 446:560], 1), red=(np.concatenate([raw[284:298, 452:548], raw[297:283:-1, 452:548]]*2), 1), gold=(raw[244:248, 505:555], 1.5), iron=(raw[455:560, 400:405].transpose(1, 0, 2), 1.5), lamp=(raw[78:106, 360:377], 2), mast=(raw[5:104, 494:510], 1.5), light=(raw[897:933, 417:434], 1.5), rust=(raw[880:905, 437:441].transpose(1, 0, 2), 1.5))
        for l, r, m in ((376, 436, 64), (566, 626, -62), (1003, 1056, 74), (1174, 1216, -44), (1056, 1078, 30)): heal(rgb, (l, 302, r, 379), m, raw, None, 1)
        for l, r, m in ((395, 410, 15), (595, 610, -15), (1057, 1073, -16)): heal(rgb, (l, 355, r, 775), m, None, None, 1)
        for l, r in ((432, 446), (549, 564)): heal(rgb, (l, 874, r, 913), (0, 40), None, None, 1)
        heal(rgb, (328, 239, 672, 262), (0, -23), None, None, 1); heal(rgb, (950, 239, 1275, 262), (0, -23), None, None, 1); return more
    def behind(rgb):
        raw = rgb.copy()
        for b, m in (((384, 302, 434, 383), 48), ((544, 302, 612, 383), -66), ((544, 383, 568, 778), -22), ((536, 776, 577, 828), -30), ((998, 302, 1044, 383), 50), ((1164, 302, 1212, 383), -90), ((1000, 383, 1026, 778), 26), ((1000, 776, 1040, 828), 40), ((470, 390, 522, 405), -55), ((470, 511, 522, 525), -55), ((470, 630, 522, 645), -55), ((470, 749, 522, 763), -55)): heal(rgb, b, m, raw, None, 1)
    def roof(rgb):
        # Feather the patches past the shadows without copying the rail around the edge.
        raw = rgb.copy()
        y, x = np.mgrid[154:345, 965:1340]
        roof = rgb[154:345, 965:1340]
        def patch(cx, cy, w, d, dx, dy):
            dist = np.hypot(np.maximum(0, abs(x-cx)-w), np.maximum(0, abs(y-cy)-d))
            mix = np.clip(1-dist/18, 0, 1)[..., None]
            roof[:] += mix*(raw[y+dy, x+dx]-roof)
        patch(1152, 255, 103, 6, 0, -85)
        # The mast shadow extends below the foot. Fold a clear strip above the mast
        # over the entire footprint, staying inside the octagonal parapet.
        patch(1152, 252, 32, 60, -5, 104+np.abs(y-247)-y)
        for x0, dx in ((994, 76), (1310, -76)):
            patch(x0, 259, 20, 22, dx, -61)
    h = Works('ControlTower', 'control_tower', 'control_tower', 30, wall=968, ready=ready, roof=roof, rear=behind); X, D = 499.5, 143; cement, soffit, red, gold, iron, rust = [h.grain(n) for n in ('cement', 'soffit', 'red', 'gold', 'iron', 'rust')]
    def ring(y, a, b): return [h.at(X+x, y, D+d) for x, d in ((-a[0], -b[2]), (a[0], -b[2]), (a[1], -b[1]), (a[2], -b[0]), (a[2], b[0]), (a[1], b[1]), (a[0], b[2]), (-a[0], b[2]), (-a[1], b[1]), (-a[2], b[0]), (-a[2], -b[0]), (-a[1], -b[1]))]
    def look(i, lean):
        """The view that shows face i. lean: how far its picture hangs down at the outer edge of the head, which is drawn from below."""
        def paint(q, n):
            p = []
            for v in q:
                x, d = v.x/h.s+h.cx-X, v.y/h.s-D; e = abs(x)/177 if i in (11, 0, 1, 5, 6, 7) else abs(d)/166; o = v.copy(); o.z -= h.s*lean*float(np.interp(e, [.36, .81, 1], [0, 2.5, 12]))
                if i == 4: o.y = (D-d)*h.s
                p.append(o)
            return h.front(p) if i in (11, 0, 1) else h.back(p, V((0, 1, 0))) if i in (5, 6, 7) else h.side(p, V((1 if i < 5 else -1, 0, 0)))
        return paint
    def band(lo, hi, paint=None, lean=0):
        for i in range(12): j = (i+1) % 12; h.m.face([lo[i], lo[j], hi[j], hi[i]], paint or look(i, lean), True)
    big, small, step = [((61.5*k, 140*k, 177*k), (57*k, 134*k, 166*k)) for k in (1, .9, .87)]; head, waist, foot = ((52, 131, 167), (54, 126, 156)), ((43, 101, 132), (42, 101, 121)), ((45, 104, 135), (44, 104, 124)); deck = ((56, 134, 186.5), (52, 122, 172))
    # Roof: the red rim, its upper step and the floor
    there = [(-94, -222), (94, -222), (230, -93), (230, 92), (94, 222), (-94, 222), (-230, 92), (-230, -93)]; here = [(p.x/h.s+h.cx-X, p.y/h.s-D) for p in ring(0, *big)]
    def far(shape, u, v):
        for (a, b), (c, d) in zip(shape, shape[1:]+shape[:1]):
            k = a*d-b*c; m = (u*(d-b)-v*(c-a)); s, t = (k/m if m else 0), (a*v-b*u)
            if s > 0 and t <= 1e-6 and (c*v-d*u) >= -1e-6: return s
            if s > 0 and t >= -1e-6 and (c*v-d*u) <= 1e-6 and a*u+b*v > 0: return s
        return 1
    def top(q, n=None):
        out = []
        for p in q: u, v = p.x/h.s+h.cx-X, p.y/h.s-D; k = 1/far(here, u, v); w = float(np.interp(k, [0, .87, .9, 1], [0, .915, .935, .995]))/max(k, 1e-6)*far(there, u, v)/far(here, u, v); out.append(h.A.uv('top', 1152+u*w, 256-v*w))
        return out
    a, b, c, d = ring(144, *big), ring(125, *big), ring(125, *small), ring(104, *small); e = ring(104, *step); band(a, b, None, 1); band(b, c, top); band(c, d, None, 1); band(d, e, top); h.m.face(e, lambda q, n: [h.A.uv('top', 1152+(p.x/h.s+h.cx-X)*.9, 256-(p.y/h.s-D)*.9) for p in q], True)
    plaster = lambda q, n: [h.A.uv('top', 1152+(p.x/h.s+h.cx-X)*.76, 256-(p.y/h.s-D)*.76) for p in q]
    # Cab: beam under the roof, leaning glass between posts, sill
    f, g, w, s = ring(144, *head), ring(154, *head), ring(262, *waist), ring(262, *foot); z = ring(281, *foot); band(f, a, soffit); band(g, f, cement); band(s, w, cement); band(z, s, cement)
    panes = {0: ('front', (456, 157), (549, 157), (541, 260), (461, 260)), 1: ('front', (565, 158), (627, 160), (607, 260), (556, 260)), 11: ('front', (377, 160), (440, 158), (448, 260), (398, 260)), 2: ('side', (1053, 158), (996, 160), (1014, 260), (1064, 260)), 3: ('side', (1069, 157), (1169, 157), (1165, 260), (1077, 260)), 4: ('side', (996, 160), (1053, 158), (1064, 260), (1014, 260))}
    for i in range(12):
        j = (i+1) % 12; v = panes[{5: 11, 6: 0, 7: 1, 8: 2, 9: 3, 10: 4}.get(i, i)]; t = v[1:] if i != 2 else (v[2], v[1], v[4], v[3]); h.quad([w[i], w[j], g[j], g[i]], v[0], [t[3], t[2], t[1], t[0]])
    for i in range(12):   # a post on every corner
        for j, m in ((i-1, -1), ((i+1) % 12, 1)):
            lo, hi = (w[j]-w[i]).normalized()*h.s*5, (g[j]-g[i]).normalized()*h.s*7; o = (w[j]-w[i]).cross(g[i]-w[i]).normalized()*m*h.s*1.15; q = [w[i]+o, w[i]+lo+o, g[i]+hi+o, g[i]+o]; h.m.face(q[::m], cement, True); q = [w[i]+lo+o, w[i]+lo, g[i]+hi, g[i]+hi+o]; h.m.face(q[::m], cement, True)
    # The walk, its rail and the eight brackets
    p, q, r = ring(281, *deck), ring(300, *deck), ring(281, *foot); band(q, p); band(p, r, plaster); h.m.face(q[::-1], cement, True)
    t = [(v.x/h.s+h.cx, v.y/h.s) for v in ring(0, *[[k*.982 for k in v] for v in deck])]; t += t[:1]
    h.pipe([(x, 246, d) for x, d in t], 1.7, 3, gold); h.pipe([(x, 263, d) for x, d in t], 1.2, 3, gold)
    for i in range(12):
        for k in ((0, .5) if i % 3 == 0 else (0,)): x, d = [u+(v-u)*k for u, v in zip(t[i], t[i+1])]; h.rod((x, 282, d), (x, 246, d), 3, gold, 3)
    for u, v, half, reach, at in ((0, -1, 105, 157, 86), (0, 1, 102, 157, 86), (1, 0, 126.5, 173, 71), (-1, 0, 125.5, 173, 71)):
        for m in (-at, at):
            prof = [(half-.5, 299.6), (reach, 299.6), (reach-1, 306), (reach-9, 317), (half+4, 383), (half-.5, 383)]; C = [[h.at(X+u*k+(m+g if v else 0), y, D+v*k+(m+g if u else 0)) for k, y in prof] for g in (-11, 11)]; C = C if u-v > 0 else C[::-1]
            # Seat each bracket against the sloping outer edge of the gallery.
            if v:
                for cheek in C:
                    limit = 172-(abs(cheek[1].x/h.s+h.cx-X)-56)*50/78
                    for vertex in cheek[1:3]:
                        vertex.y = (D+v*min(abs(vertex.y/h.s-D), limit-.5))*h.s
            h.m.face(C[0][::-1], cement, True); h.m.face(C[1], cement, True)
            for i in range(1, 5): h.m.face([C[0][i], C[1][i], C[1][i+1], C[0][i+1]][::-1], cement, True)
    # The shaft with slanting corners, its ledges, hoods, pipes and vents
    rear = lambda q, n: h.back(q, n) if h.far else h.front(q)
    def oct(y, k=0): l, r, f, b, u, v = 374-k, 626+k, 38-k, 245+k, 8, 20; return [h.at(x, y, d) for x, d in ((l+u, f), (r-u, f), (r, f+v), (r, b-v), (r-u, b), (l+u, b), (l, b-v), (l, f+v))]
    wall = lambda q, n: h.front(q) if n.y < -.95 else rear(q, n) if n.y > .95 else red(q) if abs(n.z) > .5 else h.side(q, n)
    def collar(lo, hi, paint=wall): [h.m.face([lo[i], lo[(i+1) % 8], hi[(i+1) % 8], hi[i]], paint, True) for i in range(8)]
    collar(oct(835.5), oct(299.6))
    for a, b in ((380, 388), (493, 505), (612, 625), (731, 743)): collar(oct(b, 3.6), oct(a, 3.6)); collar(oct(a, 3.6), oct(a)); collar(oct(b), oct(b, 3.6))
    for y in (386, 504.5, 624, 743):
        for m in (1, -1):
            if m > 0:
                h.section(430, 573, [(39, y+17), (21, y+17), (21, y+8), (29, y+8), (29, y), (39, y)], lambda q, n: h.front(q, n) if abs(n.y) > .9 else red(q), red)
                for x in (446, 557): h.ribbon([(x, y+16, 23), (x, y+30, 38)], 5, rust)
            else:
                h.box(479, 527, y+7, y+17, 244, 262, red)
                for x in (486, 520): h.ribbon([(x, y+16, 260), (x, y+30, 245)], 5, rust)
            l, r = sorted((X+m*125.5, X+m*143)); h.box(l, r, y+7, y+17, 139, 185, red, red, h.side, red); [h.ribbon([(X+m*141, y+16, d), (X+m*126, y+30, d)], 5, rust) for d in (146, 178)]
    vent = lambda *b: h.box(*b, iron, h.front, h.side, rear); slats = lambda q, n: [h.A.uv('front', a, b) for a, b in ((587, 822), (616, 822), (616, 781), (587, 781))]
    x = 443; h.pipe([(x, 345, 244), (x, 341, 250), (x, 768, 250), (x, 772, 244)], 2.8, 4, iron); [h.pipe([(x, y-3, 250), (x, y+3, 250)], 5, 4, iron) for y in (441, 564, 683)]; h.box(426, 460, 780, 823, 244, 249, iron, None, None, slats)
    k = X-126.5; h.pipe([(k+2, 352, 221), (k-4, 348, 221), (k-4, 768, 221), (k+2, 772, 221)], 2.8, 4, iron); [h.pipe([(k-4, y-3, 221), (k-4, y+3, 221)], 5, 4, iron) for y in (437, 564, 683)]
    for a, b, c, d in ((190, 224, 780, 823), (83, 117, 335, 376)): h.box(k-4, k+1, c, d, a, b, iron, None, lambda q, n: slats(q, n) if n.x < 0 else iron(q))
    for m in (1, -1):
        for x in (402, 602):
            if m > 0: h.pipe([(x, 357, 39), (x, 360, 33), (x, 768, 33), (x, 772, 39)], 2.8, 4, iron); [h.pipe([(x, y-3, 33), (x, y+3, 33)], 5, 4, iron) for y in (445, 566, 684)]; vent(x-15.5, x+14.5, 780, 823, 34, 39)
        if m < 0: break
        k = X+m*126.5; h.pipe([(k-m*2, 345, 101), (k+m*4, 341, 101), (k+m*4, 341, 97), (k+m*4, 768, 97), (k-m*2, 772, 97)], 2.8, 4, iron); [h.pipe([(k+m*4, y-3, 97), (k+m*4, y+3, 97)], 5, 4, iron) for y in (443, 565, 683)]; vent(*sorted((k-m, k+m*4)), 780, 823, 76, 112)
    # The hall: cornice, walls, the bay with its door set back, the canopy and the lamps
    view = lambda name, k, m, l, r: lambda q, n: [h.A.uv(name, min(r, max(l, k+m*p.x/h.s)), min(1001, max(837, h.g-p.z/h.s))) for p in q]; side = lambda q, n: h.side(q, n); hall = view('front', h.cx, 1, 314, 683); end = h.back if h.far else view('side', 1105, -.6, 993, 1216); L, R, F, B = 313, 685, 22, 250
    h.box(L, R, 853.5, h.g, F, B, cement, hall, side, end); h.box(310.5, 686.5, 835, 854, F-3, B+3, lambda q, n: (plaster if n.z > .5 else cement)(q, n), hall, side, end)
    for a, b in ((411, 443), (552, 585)): h.box(a, b, 849, h.g, 0, F+1, cement, h.front, side)
    h.box(443, 552, 849, 902, 5, F+1, cement, h.front); h.box(443, 459, 902, h.g, 5, F+1, cement, h.front); h.box(537, 552, 902, h.g, 5, F+1, cement, h.front); h.box(459, 537, 902, h.g, 13, F+1, cement, h.front); h.box(407, 588, 835, 850, F-6, F, cement, h.front)
    h.section(424, 571, [(6, 875), (-43, 873), (-43, 856), (6, 852)], lambda q, n: h.front(q) if n.y < -.9 else red(q), side)
    for x in (439, 556): h.pipe([(x, 873, -30), (x, 904, 2)], 4, 4, red)
    for x in (425, 570.5): h.box(x-6, x+6, 899, 931, -6, 1, iron, lambda q, n: [h.A.uv('light', 8.5+(p.x/h.s+h.cx-x)*1.2, 18-((p.z/h.s)-(h.g-915))) for p in q])
    h.box(385, 395, 344, 373, 32, 39, iron, h.front)
    # On the roof: two red lamps, the mast and the frame of the aerial, parallel to the front parapet
    cap = lambda name, x, y: lambda q, n: [h.A.uv(name, x+max(-x+1, min(x-1, (v.x/h.s+h.cx-c0) if abs(n.y) >= abs(n.x) else (v.y/h.s-d0))), h.g-v.z/h.s-y) for v in q]
    for c0, d0 in ((X-132, D), (X+132, D)): h.m.lathe(h.at(c0, h.g, d0), (0, 0, 1), [((h.g-y)*h.s, k*h.s) for y, k in ((105, 5), (97, 6.5), (94, 4.5), (85, 4.5), (81, 1.5))], 8, cap('lamp', 8.5, 78), True)
    c0, d0 = X, D; h.m.lathe(h.at(X, h.g, D), (0, 0, 1), [((h.g-y)*h.s, k*h.s) for y, k in ((105, 5), (99, 3.2), (65, 3.2), (62, 6.5), (57, 3), (50, 6.5), (45, 3), (38, 6), (34, 2), (6, 1.2))], 5, cap('mast', 8, 5), True)
    A = lambda u, y: (X-37+101*u, y, D)
    for u, y in ((0, 38), (1, 38), (.6, 83)): h.pipe([A(u, 105), A(u, y)], 1.3, 3, iron, True)
    h.pipe([A(0, 83), A(1, 83)], 1.4, 3, iron, True)
    h.solid(311, 686, 834, 0, 248); h.solid(374, 626, 300, 38, 245, 834); h.solid(X-160, X+160, 104, D-150, D+150, 300); return h

def warehouse():
    """A hall with a sunk tin roof behind a blue rim, two roller doors and two window bands set back in the wall, pilasters, a plinth and three lamps on their pipes."""
    def ready(rgb):
        raw = rgb.copy(); more = dict(blue=(raw[300:343, 90:300], 1), steel=(raw[485:496, 165:450], 1), plaster=(raw[480:570, 1130:1330], 1), stone=(raw[640:722, 1090:1290], 1), lamp=(raw[344:404, 266:326], 1.3), pole=(raw[350:366, 522:528], 1.3))
        for b, m in (((262, 346, 330, 402), (80, 0)), ((500, 346, 552, 403), (0, 62)), ((730, 346, 798, 402), (-80, 0))): heal(rgb, b, m, None, None, 2)
        return more
    h = Works('Warehouse', 'warehouse', 'warehouse', 9, wall=1068, ready=ready); blue, steel, plaster, stone, pole = [h.grain(n) for n in ('blue', 'steel', 'plaster', 'stone', 'pole')]; side = lambda q, n: h.side(q, n); L, R, B = 48.5, 996.5, 421
    pick = lambda p: lambda q, n: h.front(q) if n.y < -.9 else h.back(q, n) if n.y > .9 else h.side(q, n) if abs(n.x) > .9 else p(q, n)
    # Walls: plinth 0, pilasters 1.5 and wall 6 pixels behind the front line
    doors, panes = ((159, 456), (593, 891)), ((128, 479), (571, 922))
    h.pierced('front', 6, L+4, R-4, 345, h.g, [(a, b, 498, h.g, 9, h.front) for a, b in doors]+[(a, b, 404, 468, 7, h.front) for a, b in panes], h.front, plaster)
    for look, x, s in (('right', R-4, 1), ('left', L+4, -1)):
        h.pierced(look, x, 6, B-4, 345, h.g, [], side, plaster)
        for a, b in ((1.5, 33), (B-33, B-1.5))[:1 if s < 0 else 2]: h.box(*sorted((x, x+s*2.5)), 343, 629, a, b, plaster, None, side)
        h.box(*sorted((x, x+s*4)), 628, h.g, 0, B, stone, h.front, side, h.back)
    h.pierced('back', B-4, L+4, R-4, 345, h.g, [(569, 917, 404, 469, 7, h.back), (123, 473, 404, 469, 7, h.back), (228, 321, 517, h.g, 8, h.back)], h.back, plaster)
    for a, b in ((L, 228), (321, R)): h.box(a, b, 628, h.g, B-5, B, stone, None, side, h.back)
    for a, b in ((L+1.5, 87), (501, 536), (956, R-1.5)): h.box(a, b, 343, 629, B-5, B-1.5, plaster, None, plaster, h.back)
    # Meter with its pipes at the back, round vent on the left
    h.box(144, 188, 546, 602, B-5, B+8, steel, None, steel, h.back); h.m.lathe(h.at(166, 568, B+8), (0, 1, 0), [(0, 13*h.s), (4*h.s, 12*h.s), (4*h.s, .001)], 8, h.back)
    for x in (159, 173): h.pipe([(x, 601, B-1), (x, 629, B-1)], 3.5, 4, h.back)
    h.m.lathe(h.at(L+4, 408, 119), (-1, 0, 0), [(0, 23*h.s), (4*h.s, 22*h.s), (4*h.s, 17*h.s), (.6*h.s, 16*h.s), (.6*h.s, .001)], 12, lambda q, n: h.behind('left', q))
    for a, b in ((L+1.5, 89), (508, 543), (957, R-1.5)): h.box(a, b, 343, 629, 1.5, 7, plaster, h.front, side)
    for a, b in ((L, 147), (468, 582), (904, R)): h.box(a, b, 628, h.g, 0, 7, stone, h.front, side)
    for a, b in doors:
        for l, r in ((a-12, a+.5), (b-.5, b+12)): h.box(l, r, 497, h.g, -2, 8, steel, h.front)
        h.box(a-13, b+13, 482, 498.5, -5, 8, steel, h.front)
    # The rim and the sunk roof with its seams, hatch and drains
    ring = lambda y, x0, x1, d0, d1: [h.at(x, y, d) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))]
    def band(a, b, p): [h.m.face([a[i], a[(i+1) % 4], b[(i+1) % 4], b[i]], p, True) for i in range(4)]
    out, lip, inn = (39.5, 1004.5, -10.5, 427.5), (38, 1006, -12, 429), (62, 982, 14, 403); band(ring(345, L+4, R-4, 6, B-4), ring(345, *out), blue); band(ring(345, *out), ring(298, *out), pick(blue)); band(ring(298, *out), ring(298, *lip), blue); band(ring(298, *lip), ring(290, *lip), pick(blue)); band(ring(290, *lip), ring(290, *inn), h.flat); band(ring(290, *inn), ring(303, *inn), blue); h.m.face(ring(303, *inn), h.flat, True)
    for x in (374, 671): h.section(x-3, x+3, [(13, 303), (13, 300.5), (404, 300.5), (404, 303)], lambda q, n: h.flat(q, n) if n.z > .5 else blue(q, n), blue)
    h.section(61, 983, [(196, 303), (197, 300.5), (201, 300.5), (202, 303)], lambda q, n: h.flat(q, n) if n.z > .3 else blue(q, n), blue); h.box(781, 888, 292, 303.5, 255, 357, lambda q, n: h.flat(q, n) if n.z > .5 else blue(q, n))
    for x in (142, 900): h.m.lathe(h.at(x, 303.5, 85), (0, 0, 1), [(0, 19*h.s), (3*h.s, 18*h.s), (3*h.s, 13*h.s), (1.5*h.s, 12*h.s), (1.5*h.s, .001)], 10, lambda q, n: h.overhead(q))
    # Lamps: a pipe out of the wall and a tin shade
    for x in (296, 525, 764):
        shade = lambda q, n, x=x: [h.A.uv('lamp', 30+max(-23, min(23, (p.x/h.s+h.cx-x) if abs(n.y) >= abs(n.x) else p.y/h.s+22)), h.g-p.z/h.s-344) for p in q]
        h.pipe([(x, 351, 6), (x, 349, -16), (x, 353, -22), (x, 368, -22)], 3, 5, pole); h.m.lathe(h.at(x, h.g, -22), (0, 0, 1), [((h.g-y)*h.s, r*h.s) for y, r in ((396, 14), (398, 24.5), (392, 25), (380, 15), (369, 8), (366, 3))], 10, shade); h.m.lathe(h.at(x, h.g, -22), (0, 0, 1), [((h.g-396)*h.s, .001), ((h.g-396)*h.s, 24.5*h.s)], 10, lambda q, n: [h.A.uv('lamp', 30+max(-20, min(20, p.x/h.s+h.cx-x)), 52) for p in q])
    h.solid(48, 995, 339, 0, 418); return h

def factory():
    """Four saw teeth: tin roofs that rise to the right and end in a steep wall of glass. Steel posts and a beam stand in front of the plaster, windows and the gate lie back in it."""
    def ready(rgb): raw = rgb.copy(); return dict(steel=(np.concatenate([raw[457:470, 60:220], raw[469:456:-1, 60:220]]*2), 1), red=(raw[667:688, 252:412], 1), plaster=(raw[474:560, 905:1080], 1), tin=(raw[334:343, 900:1100], 1))
    h = Works('Factory', 'factory', 'factory', 11, wall=880, ready=ready); steel, red, plaster, tin = [h.grain(n) for n in ('steel', 'red', 'plaster', 'tin')]; L, R, B = 31, 829, 631
    def level(pts, a=445, b=464):   # the beam lies a little higher in the side pictures
        out = [p.copy() for p in pts]
        for p in out: p.z = (h.g-float(np.interp(h.g-p.z/h.s, [333, 345, 454, 472, 661, 692], [333, 345, a, b, 661, 692])))*h.s
        return out
    side = lambda q, n: h.side(level(q, 441, 460) if h.far and n.x < 0 else level(q), n); gable = lambda q, n: h.back([p-V((4.5*h.s, 0, 0)) for p in q]); rear = lambda q, n: h.back(q if h.far else level(q), n)
    pick = lambda p: lambda q, n: h.front(q) if n.y < -.9 else rear(q, n) if n.y > .9 else side(q, n) if abs(n.x) > .9 else p(q, n)
    peaks = (237, 431, 625, 820); starts = (27, 230, 424, 618)
    h.pierced('front', 6, L+6, R-6, 453, h.g, [(a, b, 514, 601, 6, h.front) for a, b in ((75, 207), (268, 400), (658, 789))]+[(443, 611, 540, h.g, 9, h.front)], h.front, plaster)
    for look, x in (('right', R-6), ('left', L+6)): h.pierced(look, x, 6, B-6, 454, h.g, [], side, plaster)
    h.pierced('back', B-6, L+6, R-6, 454, h.g, [(449, 586, 514, 602, 6, rear), (64, 203, 514, 602, 6, rear), (287, 357, 559, h.g, 9, rear)], rear, plaster)
    for a, b in ((446, 592), (59, 208)): h.box(a, b, 602, 610, B-7, B-1, plaster, None, plaster, rear)
    h.box(277, 368, 549, 560, B-7, B+5, steel, None, steel, rear)
    for a, b in ((494, 541), (88, 133)): h.box(L+2.5, L+7, 496.5, 532, a, b, steel, None, side)
    for a, b in ((69, 211), (262, 404), (652, 794)): h.box(a, b, 601, 609, 1, 7, plaster, h.front)
    h.box(418, 637, 527, 538, -5, 7, steel, h.front, side)
    h.m.face([h.at(L+6, y, d) for y, d in ((454, B-6), (454, 6), (433.6, 6), (433.6, B-6))], steel, True)
    # Beam all round, posts, their feet and the plinth
    ring = lambda y, k: [h.at(x, y, d) for x, d in ((L+k, k), (R-k, k), (R-k, B-k), (L+k, B-k))]
    def band(a, b, p): [h.m.face([a[i], a[(i+1) % 4], b[(i+1) % 4], b[i]], p, True) for i in range(4)]
    band(ring(472, 6), ring(472, 3), steel); band(ring(472, 3), ring(454, 3), pick(steel)); h.m.face(ring(454, 3), steel, True)
    cols = ((L, 52, 33, 49), (225, 247, 228, 245), (418, 440, 421, 437), (615, 637, 617, 635), (808, R, 810, 827))
    for d0, d1, e0, e1 in ((0, 7, 2, 7), (B-7, B, B-7, B-2)):
        for a, b, l, r in cols if d0 < 9 else ((L, 52, 33, 49), (219, 242, 221, 240), (412, 434, 414, 432), (607, 629, 609, 626), (808, R, 810, 827)): h.box(l, r, 453, 662, e0, e1, steel, h.front if d0 < 9 else None, side, rear if d0 > 9 else None); h.box(a, b, 661, h.g, d0, d1, red, h.front if d0 < 9 else None, side, rear if d0 > 9 else None)
    for x0, x1, s in ((L, L+7, 0), (R-7, R, 0)):
        o = 2 if x0 < 99 else 0
        for a, b in ((2, 18), (207, 224), (407, 424), (613, 629)): h.box(x0+o, x1-2+o, 453, 662, a, b, steel, None, side); h.box(x0, x1, 661, h.g, a-2, b+2, red, None, side)
        h.box(x0+(1.5 if x0 < 99 else 0), x1-(0 if x0 < 99 else 1.5), 663, h.g, 2, B-2, red, None, side)
    for a, b in ((L+2, 441), (613, R-2)): h.box(a, b, 663, h.g, 1.5, 7, red, h.front)
    for a, b in ((L+2, 287), (357, R-2)): h.box(a, b, 663, h.g, B-7, B-1.5, red, None, None, rear)
    # The teeth
    there = ((100, 214), (256, 352), (394, 491), (532, 629))
    for k, (a, p) in enumerate(zip(starts, peaks)):
        t0, t1 = there[k]; top = lambda q, n: [h.A.uv('top', t0+(e.x/h.s+h.cx-a)/(p-a)*(t1-t0), 476-(e.y/h.s+2)/634*439) for e in q]
        low = lambda x: 437+(344.5-437)*(x-a-3)/(p-a-3); slab = [(a+3, 437), (p, 344.5), (p, 332), (a-1, 424)]; F, K = [[h.at(x, y, d) for x, y in slab] for d in (-2, 632)]; h.m.face(F, h.front, True); h.m.face(K[::-1], gable, True)
        for i, paint in enumerate((steel, side, top, tin)): j = (i+1) % 4; h.m.face([F[j], F[i], K[i], K[j]], paint, True)
        l, r = a+(10 if k == 0 else 6.5), p-7; I = [(l+28 if k == 0 else l+22, 447), (p-19, 447), (p-19, 364), (l+28 if k == 0 else l+22, 429)]; O = [(l, 454), (r+7, 454), (r, low(r)), (l, low(l))]
        for look, d, s in ((h.front, 6, 1), (gable, B-6, -1)):
            P = [[h.at(x, y, d+t*s) for x, y in e] for e, t in ((O, 0), (I, 0), (I, 5))]
            for i in range(4): j = (i+1) % 4; h.m.face([P[0][i], P[0][j], P[1][j], P[1][i]][::s], look, True); h.m.face([P[1][i], P[1][j], P[2][j], P[2][i]][::s], plaster, True)
            h.m.face(P[2][::s], look, True)
        # Steep glass behind steel posts
        lean = lambda y, o: p-7+(y-344.5)*.065+o; S = lambda d, y, o: h.at(lean(y, o), y+(3 if y < 400 else 0)-(o*.44 if y < 400 else 0), d); h.m.face([S(6, 454, 0), S(B-6, 454, 0), S(B-6, 344, 0), S(6, 344, 0)], lambda q, n: h.side(level(q)), True)
        for d0, d1 in ((5.5, 20), (208, 224), (408, 424), (611, B-5.5)):
            for q, paint in (([(d0, 454, 5), (d1, 454, 5), (d1, 344, 5), (d0, 344, 5)], lambda q, n: h.side(level(q))), ([(d0, 454, 0), (d0, 454, 5), (d0, 344, 5), (d0, 344, 0)], h.front if d0 < 9 else steel), ([(d1, 454, 5), (d1, 454, 0), (d1, 344, 0), (d1, 344, 5)], steel)): h.m.face([S(*e) for e in q], paint, True)
    h.solid(33, 827, 438, 0, 629); return h

def blue_shed():
    """An open shed: eight steel posts on stone feet, beams, purlins and knee braces that carry a blue tin roof."""
    def ready(rgb): raw = rgb.copy(); return dict(web=(tiles(raw, 145, 410, 322, 421, 956, 34), 1), flange=(tiles(raw, 145, 421, 322, 431, 956, 10), 1), steel=(raw[466:642, 378:398].transpose(1, 0, 2), 1), beam=(raw[391:408, 140:328], 1), blue=(raw[338:383, 90:470], 1), under=(raw[338:383, 90:470]*np.array([.45, .45, .5]), .6), stone=(raw[666:690, 55:99], 1), lip=(raw[331:337, 100:400], 1), knee=(sample_strip(raw, [(92, 451), (130, 412)], 9), 1.3))
    h = Works('BlueShed', 'blue_shed', 'blue_shed', 7.5, wall=1080, ready=ready); steel, beam, blue, stone, lip, knee = [h.grain(n) for n in ('steel', 'beam', 'blue', 'stone', 'lip', 'knee')]; side = lambda q, n: h.side(q, n); L, R, F, B = 43, 1014, -13, 413
    rear = lambda q, n: h.back(q, n) if h.far else h.front(q); pick = lambda p: lambda q, n: h.front(q) if n.y < -.9 else rear(q, n) if n.y > .9 else side(q, n) if abs(n.x) > .9 else p(q, n)
    # Roof: tin with a turned-down skirt, open below, and a raised strip along the front and the back
    ring = lambda y, k: [h.at(x, y, d) for x, d in ((L-k, F-k), (R+k, F-k), (R+k, B+k), (L-k, B+k))]
    def band(a, b, p): [h.m.face([a[i], a[(i+1) % 4], b[(i+1) % 4], b[i]], p, True) for i in range(4)]
    under = lambda q, n: h.A.face('under', [(1+(p.x/h.s+h.cx-L)/(R-L)*377, 1+(p.y/h.s-F)/(B-F)*42) for p in q])
    band(ring(392, 0), ring(337, 0), pick(blue)); band(ring(337, 0), ring(337, 1), lip); band(ring(337, 1), ring(334, 1), pick(lip)); h.m.face(ring(334, 1), h.flat, True); band(ring(392, -4), ring(392, 0), lip); band(ring(341, -4), ring(392, -4), lambda q, n: [h.A.uv('under', 1+(p.y/h.s-F if abs(n.x) > .5 else p.x/h.s+h.cx-L)*.38, 1+(h.g-p.z/h.s-340)*.8) for p in q]); h.m.face(ring(341, -4)[::-1], under, True)
    for a, b in ((F-1, F+20), (B-20, B+1)): h.box(L-1, R+1, 331, 334.6, a, b, lambda q, n: h.flat(q, n) if n.z > .5 else lip(q, n), h.front, side)
    # Posts, feet, beams, purlins and braces
    behind = lambda q, n: h.back([p-V((7*h.s, 0, 0)) for p in q]) if h.far else h.front(q)   # the back picture has its posts 7 pixels aside
    posts, rows = (75.5, 388, 677, 991.5), (13, 387)
    for d in rows:
        look = h.front if d < 99 else None
        h.box(posts[0]-10, posts[3]+10, 391, 408, d-8, d+8, beam, h.front, None, behind)
        for i, x in enumerate(posts):
            h.box(x-12, x+12, 391, 664, d-11.5, d+11.5, steel, h.front, side, behind)
            for y0, y1 in ((390, 407), (443, 463), (645, 663)): h.box(x-13.5, x+13.5, y0, y1, d-13, d+13, steel, h.front, side if i in (0, 3) else lambda q, n: [h.A.uv('front', 388+p.y/h.s-d, h.g-p.z/h.s) for p in q], behind)
            foot = lambda q, n, x=x: [h.A.uv('front', x+(p.x/h.s+h.cx-x)*.9, min(689, max(666, h.g-p.z/h.s))) for p in q]; h.box(x-25.5, x+25.5, 663, h.g, d-25.5, d+25.5, stone, foot, side, behind if h.far else foot); h.solid(x-13, x+13, 391, d-13, d+13)
            for m in (-1, 1):
                if (i or m > 0) and (i < 3 or m < 0): h.rod((x+m*10, 457, d), (x+m*61, 402, d), 13, knee, 4)
            m = 1 if d < 99 else -1; h.rod((x, 457, d+m*10), (x, 402, d+m*61), 13, knee, 4)
    # Long purlins bear on four transverse girders. Their webs reach the roof sheet.
    web, flange = h.grain('web'), h.grain('flange')
    for x in posts:
        h.box(x-4, x+4, 374, 403, rows[0], rows[1], web)
        h.box(x-10, x+10, 403, 407, rows[0]+7, rows[1]-7, flange)
    for d in (13, 106, 200, 294, 387):
        h.box(L+3, R-3, 340.5, 370, d-3, d+3, web)
        h.box(L+3, R-3, 370, 374.5, d-9, d+9, flange)
    return h

def hangar():
    """A hall for aeroplanes under a round tin roof with four steel ribs. Both gates open into the same passage."""
    X, Y, Q = 412, 870, 553; top = lambda x, k=0: Y-math.sqrt((Q-k)**2-(x-X)**2); n = 12; ang = [math.radians(-44.1+88.2*i/n) for i in range(n+1)]
    def ready(rgb):
        # Retain the wear from the plinth, without its red pigment or the wall ribs.
        raw = rgb.copy(); dim = np.array([.30, .33, .40])
        wear = tiles(raw, 1096, 683, 1268, 701, 192, 240).mean(2, keepdims=True)
        slab = np.array([.46, .45, .43]) + .21*(wear-wear.mean())
        return dict(slab=(slab, 1), steel=(raw[476:488, 180:660], 1), post=(raw[492:670, 36:52].transpose(1, 0, 2), 1), tin=(raw[536:600, 1092:1284], 1), inner=(raw[536:600, 1092:1284]*dim, .7), red=(raw[664:704, 1088:1284], 1), cap=(raw[317:321, 900:1200], 1), knee=(sample_strip(raw, [(330, 412), (400, 345)], 7), 1.3))
    h = Works('Hangar', 'hangar', 'hangar', 13, wall=852, ready=ready); steel, post, tin, inner, red, cap, knee = [h.grain(k) for k in ('steel', 'post', 'tin', 'inner', 'red', 'cap', 'knee')]; F, B = -3, 659; P = lambda a, k, d: h.at(X+(Q-k)*math.sin(a), Y-(Q-k)*math.cos(a), d); face = lambda q, p: h.m.face(q, p, True)
    def rear(q, n):
        # The gate is offset from the ridge. Fit the jambs and both outside posts separately.
        cols = (25, 34, 53, 128, 146, 153, 678, 686, 704, 772, 790, 799)
        return h.A.face('back', [(float(np.interp(h.cx+p.x/h.s, cols, cols[::-1])), h.g-p.z/h.s) for p in q])
    def side(q, n):
        # The side drawing flattens the roof. Fit its truss, glazing and plinth below the curved eave.
        rows = (474, 489, 529, 538, 546, 552, 615, 621, 676, h.g)
        def uv(p):
            d = p.y/h.s
            u = float(np.interp(d, (0, 16, 215, 231, 433, 448, 640, 656), (1507, 1491, 1300, 1285, 1083, 1068, 868, 852))) if n.x < 0 else h.w+d
            return u, float(np.interp(h.g-p.z/h.s, rows, (319, 341, 394, 407, 450, 457, 524, 531, 664, 708)))
        return h.A.face('left' if n.x < 0 else 'side', [uv(p) for p in q])
    # The roof: sheet, ribs that stand above it, its edge and the ceiling
    ribs = ((F, 28), (207, 240), (424, 457), (628, B))
    for a, b in zip(ang, ang[1:]):
        for (c, d), (e, f) in zip(ribs, ribs[1:]): face([P(a, 4, d), P(b, 4, d), P(b, 4, e), P(a, 4, e)], h.flat)
        for i, (c, d) in enumerate(ribs):
            face([P(a, 0, c), P(b, 0, c), P(b, 0, d), P(a, 0, d)], h.flat)
            if i: face([P(a, 4.4, c), P(b, 4.4, c), P(b, 0, c), P(a, 0, c)], steel)
            if i < 3: face([P(b, 4.4, d), P(a, 4.4, d), P(a, 0, d), P(b, 0, d)], steel)
        for d, m, look, e in ((F, 1, h.front, 0), (B, -1, rear, B-3)):
            face([P(a, 7, d), P(b, 7, d), P(b, 0, d), P(a, 0, d)][::m], look); face([P(a, 7, e), P(b, 7, e), P(b, 7, d), P(a, 7, d)][::m], cap)
            face([P(a, 27, e), P(b, 27, e), P(b, 7, e), P(a, 7, e)][::m], look); face([P(a, 27, e+5*m), P(b, 27, e+5*m), P(b, 27, e), P(a, 27, e)][::m], steel)
        # the gable behind the frame, down to the lower beam
        xs = [X+(Q-26.5)*math.sin(q) for q in (a, b)]
        for d, m, look in ((5, 1, h.front), (B-8, -1, rear)): face([h.at(xs[0], 489, d), h.at(xs[1], 489, d), P(b, 26.5, d), P(a, 26.5, d)][::m], look)
    for m in (-1, 1): e = [P(m*ang[-1], k, d) for k, d in ((4, F), (4, B), (12, B), (12, F))]; face(e[::-m], cap); [face([P(m*ang[-1], k, d) for k, d in ((0, c), (0, d), (4, d), (4, c))][::-m], steel) for c, d in ribs]; w = 412+m*373; face([e[3], e[2], h.at(w, 481, B), h.at(w, 481, F)][::m], steel)
    # Frame of the gables: beams, struts and corner irons
    def strip(a, b, w, d, m, look, t=4):
        u = ((b[0]-a[0])/math.dist(a, b), (b[1]-a[1])/math.dist(a, b)); o = (-u[1]*w/2, u[0]*w/2); q = [(a[0]+o[0], a[1]+o[1]), (b[0]+o[0], b[1]+o[1]), (b[0]-o[0], b[1]-o[1]), (a[0]-o[0], a[1]-o[1])]
        f, g = [h.at(*p, d) for p in q], [h.at(*p, d+t*m) for p in q]; face(f[::m], look); [face([g[i], g[j], f[j], f[i]][::m], knee) for i, j in ((0, 1), (2, 3))]
    for d, m, look in ((0, 1, h.front), (B-3, -1, rear)):
        for y0, y1, l, r in ((429, 441, 128, 704), (474, 489.5, 34, 790)): h.box(l, r, y0, y1, *sorted((d, d+m*6)), steel, h.front if m > 0 else None, None, rear if m < 0 else None)
        for x in (415.5,): strip((x, 429), (x, 344), 12, d+m, m, look)
        for x in (243, 316, 514, 586): strip((x, 429), (x, top(x, 26)), 8, d+m, m, look)
        for s in (1, -1): x = lambda v: 415.5+s*(v-415.5); strip((x(320), 425), (x(408), 343), 8, d+m*2, m, look, 3); strip((x(313), 425), (x(248), top(x(248), 28)), 8, d+m*2, m, look, 3)
        for l, r in ((53, 128), (704, 772)):
            strip((l, 498), (r, 600), 7, d+2*m, m, look, 3)
            strip((l, 600), (r, 498), 7, d+m, m, look, 4)
            strip((l-2, 604), (r+2, 604), 7, d+m, m, look)
    # Both side trusses stand proud of the cladding. Only the outer web and its two returns show.
    for l, r, s in ((34, 146, -1), (686, 790, 1)):
        x, y = (l+5, r) if s < 0 else (r-5, l); look = 'left' if s < 0 else 'right'
        bays = ((16, 215), (231, 433), (448, 640))
        holes = [(a+3, b-2, 552, 615, 5, side) for a, b in bays]
        for a, b in ((489, 529), (529, 538), (538, 546), (546, 621), (621, 676), (676, h.g)):
            h.pierced(look, x, 5, B-8, a, b, holes if a == 546 else [], side, tin)
        def raised(corners, depth, paint, edge, returns):
            # Each piece sits against the side wall. Its bed and buried ends are inside the cladding.
            f, g = [[h.at(x+t*s, z, d) for d, z in corners] for t in (depth, 0)]
            face(f[::s], paint)
            for i in returns:
                j = (i+1) % 4
                face([g[i], g[j], f[j], f[i]][::s], edge)
        for a, b in bays:
            c = (a+b)/2
            for u, v in ((a, c), (b, c), (c, c)):
                # Offset across the bar in the depth/height plane. Positive winding faces right.
                length = math.hypot(43, v-u)
                dd, dz = 4.4*43/length, 4.4*(v-u)/length
                raised([(u-dd, 531-dz), (u+dd, 531+dz), (v+dd, 488+dz), (v-dd, 488-dz)], 3.5 if u != v else 4, side, steel, (1, 3))
        h.box(*sorted((x, x+5*s)), 474, 489.5, 0, B-3, steel, None, side)
        h.box(*sorted((x, x+6*s)), 676, h.g, 2, B-5, red, None, side)
        for a, b, t in ((529, 538, 4.4), (546, 552, 2.5), (615, 621, 2.5)):
            raised([(2, b), (B-5, b), (B-5, a), (2, a)], t, side, steel, (0, 2))
        for a, b in ((0, 16), (215, 231), (433, 448), (640, 656)):
            # Split at the tie so the riveted joints sit on it, including on the reversed left view.
            for top, foot in ((488, 529), (529, 538), (538, 676)):
                raised([(a, foot), (b, foot), (b, top), (a, top)], 5, side, post, (1,) if a == 0 else (3,) if b == 656 else (1, 3))
            h.box(*sorted((x, x+8*s)), 675, h.g, a-2.7, b+2.7, red, None, side)
        q = 153 if s < 0 else 678
        for d, m, paint in ((0, 1, h.front), (B-3, -1, rear)):
            h.pierced('front' if m > 0 else 'back', d+5*m, min(x, y), max(x, y), 489, h.g, [], paint, tin)
            def jamb(a, b, top, foot, start, end, edge):
                h.box(a, b, top, foot, *sorted((d+m*start, d+m*end)), edge, paint if m > 0 else None, None, paint if m < 0 else None)
            for a, b in ((34, 53), (128, 146)) if s < 0 else ((686, 704), (772, 790)):
                jamb(max(a, 34.2), min(b, 789.8), 488, 676, 0, 6, post)
                jamb(a-2.8, b+2.8, 675, h.g, -3, 6, red)
            jamb(min(x, y), max(x, y), 676, h.g, 0, 6, red)
            jamb(*sorted((y, q)), 488, h.g, 1, 12, post)
            c = [(q, 489), (q-s*52, 489), (q-s*50, 498), (q-s*30, 506), (q-s*14, 524), (q-s*7, 548), (q, 548)]
            f, g = [[h.at(*p, d+t*m) for p in c] for t in (2, 6)]
            k = -s*m; face(f[::-k], paint); face(g[::k], steel)
            for i in range(1, 6): face([f[i], f[i+1], g[i+1], g[i]][::k], steel)
        face([h.at(q, z, d) for d, z in ((12, h.g), (B-15, h.g), (B-15, 489), (12, 489))][::-s], inner)
        h.solid(l if s < 0 else 678, 153 if s < 0 else r, 475, 0, 655)
    def lining(q, n):
        return [h.A.uv('inner', 1+(p.x/h.s+h.cx-153)/525*190, 1+p.y/h.s/B*62) for p in q]
    face([h.at(x, 489, d) for x, d in ((153, B-8), (678, B-8), (678, 5), (153, 5))], lining)
    face([h.at(x, h.g-.6, d) for x, d in ((153, 1), (678, 1), (678, B-4), (153, B-4))], h.swatch(2, 2, 190, 238, 'slab'))
    for d, m in ((1, 1), (B-4, -1)):
        face([h.at(x, z, d) for x, z in ((153, h.g), (678, h.g), (678, h.g-.6), (153, h.g-.6))][::m], steel)
    for d in (223, 440): h.box(150, 681, 488, 500, d-7, d+7, steel)
    h.solid(34, 790, 348, 0, 655, 488); return h

def terminal():
    """A glass hall under a wavy roof slab with standing seams. Columns, mullions, beams and the two door frames stand in front of the glass, lamps hang under the eaves."""
    def ready(rgb): raw = rgb.copy(); a = raw[377:389, 1122:1490]; return dict(soffit=(np.concatenate([a, a[::-1]]*2), .8), shell=(raw[262:300, 1230:1500], 1), stone=(raw[430:560, 66:96].transpose(1, 0, 2), 1), bar=(raw[577:588, 110:490], 1), red=(raw[743:772, 64:99], 1), lamp=(raw[366:376, 1159:1192], 1))
    h = Works('Terminal', 'terminal', 'terminal', 14.5, wall=1078, ready=ready); soffit, shell, stone, bar, red = [h.grain(k) for k in ('soffit', 'shell', 'stone', 'bar', 'red')]; F, B = -28, 433; face = lambda q, p: h.m.face(q, p, True)
    def level(pts):   # the side picture shows its beam a little higher
        out = [p.copy() for p in pts]
        for p in out: p.z = (h.g-float(np.interp(h.g-p.z/h.s, [340, 402, 575, 590, 740, 774], [352, 390, 556, 572, 737, 774])))*h.s
        return out
    side = lambda q, n: h.side(level(q), n); rear = lambda q, n: h.back([p-V((11.5*h.s, 0, 0)) for p in q])   # the walls stand 11 pixels aside in the back picture
    # The roof slab and its seams
    edge = [(x, y+1) for x, y in h.edge_top(26, 999, 1.6)]; edge[0], edge[-1] = (25, edge[0][1]+3), (1000, edge[-1][1]+3); xs, ys = zip(*edge); top = lambda x: float(np.interp(x, xs, ys)); T = 57
    for (a, y), (b, z) in zip(edge, edge[1:]):
        face([h.at(a, y+T, F), h.at(b, z+T, F), h.at(b, z, F), h.at(a, y, F)], h.front); face([h.at(b, z+T, B), h.at(a, y+T, B), h.at(a, y, B), h.at(b, z, B)], h.back if h.far else h.front)
        face([h.at(a, y, F), h.at(b, z, F), h.at(b, z, B), h.at(a, y, B)], h.overhead); face([h.at(b, z+T, F), h.at(a, y+T, F), h.at(a, y+T, B), h.at(b, z+T, B)], soffit)
    for x, m in ((1000, 1), (25, -1)): y = top(x); face([h.at(x, y+T, F), h.at(x, y+T, B), h.at(x, y, B), h.at(x, y, F)][::m], lambda q, n: [h.A.uv('left' if n.x < 0 else 'side', 1482-p.y/h.s if n.x < 0 else 1050+(p.y/h.s-F)/(B-F)*460, 256+(h.g-p.z/h.s-y)/T*90) for p in q])
    for p in (77, 116, 152, 189, 226, 264, 303, 343, 383, 424, 466, 504, 544, 580, 614, 651, 690):
        x = 25+(p-35)/698*975; y, z = top(x-2), top(x+2); a, b, c, d = [[h.at(x+e, v, w) for w in (F+3, B-3)] for e, v in ((-2.2, y+.5), (-1.2, y-2.5), (1.2, z-2.5), (2.2, z+.5))]
        for u, v in ((a, b), (b, c), (c, d)): face([u[0], v[0], v[1], u[1]], h.overhead)
        face([a[0], d[0], c[0], b[0]], shell); face([d[1], a[1], b[1], c[1]], shell)
    lamp = lambda c, u, v: h.quad([c-u-v, c+u-v, c+u+v, c-u+v], 'lamp', [(1, 1), (32, 1), (32, 9), (1, 9)])
    for x in (174, 293, 417, 613, 742, 863):
        for d in (-12,) if not h.far else (-12, 427): y, z = top(x-14)+T+.7, top(x+14)+T+.7; lamp((h.at(x-14, y, d)+h.at(x+14, z, d))/2, (h.at(x-14, y, d)-h.at(x+14, z, d))/2, V((0, 4.5*h.s, 0)))
    for d in (97, 222, 350):
        for x in (984, 45): lamp(h.at(x, top(x)+T+.7, d), V((0, 14*h.s, 0)), V((4.5*h.s, 0, 0)))
    # Glass walls, eight pixels behind the columns
    L, R, D0, D1 = 72, 964, 14, 414; cut = [L]+[x for x in xs if L < x < R]+[R]; low = lambda x: top(x)+T
    for a, b in zip(cut, cut[1:]):
        face([h.at(a, h.g, D0), h.at(b, h.g, D0), h.at(b, low(b), D0), h.at(a, low(a), D0)], h.front); face([h.at(b, h.g, D1), h.at(a, h.g, D1), h.at(a, low(a), D1), h.at(b, low(b), D1)], rear)
    face([h.at(L, h.g, D1), h.at(R, h.g, D1), h.at(R, h.g, D0), h.at(L, h.g, D0)], h.dark)
    for x, m in ((R, 1), (L, -1)):
        for y, z in ((low(x), 575), (575, 590), (590, h.g)): face([h.at(x, z, D0), h.at(x, z, D1), h.at(x, y, D1), h.at(x, y, D0)][::m], side)
    for a, b, l, r in ((65, 99, 61, 102), (500, 533, 497, 538), (941, 971, 934, 975)):
        for d, e, k in ((1, 37, 3),) if a != 500 else ((1, 20, 3),):
            y, z = low(a), low(b); P, Q = [[h.at(x, v, w) for w in (d, e)] for x, v in ((a, y), (b, z))]; p, q = [[h.at(x, 740.4, w) for w in (d, e)] for x in (a, b)]
            face([p[0], q[0], Q[0], P[0]], h.front if d < 9 else stone); face([q[0], q[1], Q[1], Q[0]], side if a != 500 else stone); face([q[1], p[1], P[1], Q[1]], rear if d > 9 else stone); face([p[1], p[0], P[0], P[1]], side if a != 500 else stone)
            h.box(l, r, 740, h.g, d-2, e+3, red, h.front if d < 9 else None, side if a != 500 else None, rear if d > 9 else None)
    for a, b, l, r in ((64, 95, 61, 100), (502.5, 536.5, 499, 540), (938.5, 971, 934.5, 975)):   # columns at the back, slim as both side pictures show them
        y, z = low(a), low(b); P, Q = [[h.at(x, v, w) for w in (D1-6, D1+8)] for x, v in ((a, y), (b, z))]; p, q = [[h.at(x, 740.4, w) for w in (D1-6, D1+8)] for x in (a, b)]
        face([q[1], p[1], P[1], Q[1]], rear); face([p[1], p[0], P[0], P[1]], stone); face([q[0], q[1], Q[1], Q[0]], stone); face([p[0], q[0], Q[0], P[0]], stone); h.box(l, r, 740, h.g, D1-6, D1+11, red, None, None, rear)
    def fin(look, a, y0, y1, w=3, t=5):   # an upright bar in front of the glass
        at = {'front': lambda o, k: (a+o, D0-k), 'back': lambda o, k: (a-o, D1+k), 'right': lambda o, k: (R+k, a+o), 'left': lambda o, k: (L-k, a-o)}[look]; g = [[h.at(at(o, k)[0], y, at(o, k)[1]) for y in (y1, y0)] for o, k in ((-w, 0), (-w, t), (w, t), (w, 0))]; paint = {'front': h.front, 'back': rear, 'left': side, 'right': side}[look]
        for i in range(3): face([g[i][0], g[i+1][0], g[i+1][1], g[i][1]], paint if i == 1 else bar)
    for x in (171, 241, 305, 372, 440, 597, 664, 732, 799, 867): [fin('back', x, y, z) for y, z in ((low(x)-.3, 575.4), (589.6, 765.4))]; fin('front', x, low(x)-.3, 646 if 244 < x < 437 or 599 < x < 796 else h.g)
    for d in (108, 186, 264, 342): [fin(k, d, y, z) for k, x in (('right', R), ('left', L)) for y, z in ((low(x)-.3, 575.4), (589.6, 765.4))]
    for a, b in ((98, 501), (532, 942)): h.box(a, b, 575, 590, D0-8, D0+1, bar, h.front); h.box(a, b, 450, 455, D0-3, D0+1, bar, h.front); [h.box(a, b, y, z, D1-1, D1+k, bar, None, None, rear) for y, z, k in ((575, 590, 6), (451, 456, 3))]
    for a, b in ((98, 245), (436, 501), (532, 600), (795, 942)): h.box(a, b, 765, h.g, D0-6, D0+1, bar, h.front)
    h.box(L, R, 765, h.g, D1-1, D1+6, bar, None, None, rear)
    for a, b in ((R-1, R+6), (L-6, L+1)): h.box(a, b, 575, 590, 36, D1-5, bar, None, side); h.box(a, b, 765, h.g, 36, D1-5, bar, None, side)
    for a, b in ((244, 437), (599, 796)):
        h.box(a, b, 644, 663, -6, D0+1, bar, h.front); [h.box(l, r, 662, h.g, -5, D0+1, bar, h.front) for l, r in ((a, a+9), (b-9, b))]
        for i in range(1, 4): x = a+(b-a)*i/4; h.box(x-(4 if i == 2 else 2), x+(4 if i == 2 else 2), 663, h.g, 5, D0+1, bar, h.front)
    h.solid(65, 971, 306, 0, 422); return h

def dam():
    """A weir between two piers: sloping buttresses, a spillway, a ribbed steel gate in its rails, a bridge with railings, the winch and two gate houses."""
    def ready(rgb): raw = rgb.copy(); return dict(stone=(raw[625:745, 1230:1460], 1), steel=(raw[583:626, 360:436], 1), gold=(raw[238:240, 290:425].repeat(2, 0), 1.3), rust=(raw[238:288, 600:622].transpose(1, 0, 2), 1), red=(raw[292:304, 60:290], 1), wall=(np.concatenate([raw[212:232, 1270:1455], raw[231:211:-1, 1270:1455]]*2), 1), rail=(raw[330:405, 342:350].transpose(1, 0, 2), 1.3), lamp=(raw[158:190, 276:315], 1.3), slab=(raw[292:305, 370:680], 1))
    def roof(rgb): [heal(rgb, b, m, None, None, 3) for b, m in (((1052, 650, 1118, 714), (-68, 0)), ((1114, 650, 1182, 714), (-130, 0)), ((1178, 650, 1248, 714), (78, 0)))]
    def behind(rgb):   # the railing before the houses and the rails that cross the slab are real
        for a, b in ((82, 276), (753, 943), (1081, 1287)): heal(rgb, (a, 235, b, 291), 0, None, lambda y: 215+np.abs((y-235) % 36-18), 1)
        for b, m in (((314, 293, 364, 329), 56), ((672, 293, 718, 329), -50)): heal(rgb, b, m, None, None, 1)
    h = Works('Dam', 'dam', 'dam', 22, wall=1200, ready=ready, roof=roof, rear=behind); stone, steel, gold, rust, red, wall, bar, slab = [h.grain(k) for k in ('stone', 'steel', 'gold', 'rust', 'red', 'wall', 'rail', 'slab')]; face = lambda q, p: h.m.face(q, p, True); side = lambda q, n: h.side(q, n)
    rear = lambda q, n: h.back(q, n) if h.far else stone(q, n); room = lambda q, n: h.back(q, n) if h.far else h.front(q)
    def over(x0, x1, d0, d1, box):   # a place of the top picture laid on a floor
        l, t, r, b = box; return lambda q, n=None: [h.A.uv('top', l+(p.x/h.s+h.cx-x0)/(x1-x0)*(r-l), b-(p.y/h.s-d0)/(d1-d0)*(b-t)) for p in q]
    def loft(rows, back=None):   # rows from the top: (y, left, right, front, back)
        P = [[h.at(x, y, d) for x, d in ((l, f), (r, f), (r, b), (l, b))] for y, l, r, f, b in rows]
        def cheek(q, n):   # sides that lean two ways: level courses, drawn square to the face
            if abs(n.z) < .02 and abs(n.y) < .02: return side(q, n)
            u = V((-n.y, n.x, 0)).normalized()*(1 if n.x > 0 else -1); v = n.cross(u)*(1 if n.x > 0 else -1); return [h.A.uv('side', h.w+p.dot(u)/h.s, h.g-abs(p.dot(v))/h.s) for p in q]
        for u, v in zip(P, P[1:]):
            for i in range(4): j = (i+1) % 4; face([v[i], v[j], u[j], u[i]], (h.front, cheek, back or rear, cheek)[i])
        face(P[0], stone); face(P[-1][::-1], h.dark)
    # Piers and their buttresses, the spillway between them
    for l, r, s in ((80, 296, 1), (738, 944, -1)):
        loft([(306, l, r, 51, 265), (503, l, r, 51, 265), (884, l, r, -116, 265)]); loft([(884, l-6*(s > 0), r+6*(s < 0), -120, 266), (h.g, l-6*(s > 0), r+7*(s < 0), -124, 266)])
        q = lambda *v: v if s > 0 else (v[0], 1029-v[2], 1029-v[1], *v[3:])
        loft([q(306, 218, 290, 39, 60), q(503, 214, 289.5, 39, 60), q(884, 176, 288, -129, 60)], h.front); loft([q(884, 168, 295, -131, 60), q(h.g, 166.5, 295.5, -132.5, 60)], h.front)
        h.solid(l-1, r, 305, 44, 265); h.solid(l-1, r, 706, -55, 44)
    e, f = 296.3, 737.7; face([h.at(e, h.g, -120), h.at(f, h.g, -120), h.at(f, 671, 35), h.at(e, 671, 35)], h.front); face([h.at(e, 671, 35), h.at(f, 671, 35), h.at(f, 671, 265), h.at(e, 671, 265)], stone); face([h.at(f, h.g, 265), h.at(e, h.g, 265), h.at(e, 671, 265), h.at(f, 671, 265)], rear); face([h.at(e, h.g, 265), h.at(f, h.g, 265), h.at(f, h.g, -120), h.at(e, h.g, -120)], h.dark)
    for a, b in ((295, 318), (716, 739)): h.box(a, b, 408, 672, 30, 56, stone, h.front, None, rear)
    # Gate: plate, ribs, rails and clamps
    h.box(317, 717, 409, 672, 28, 45, steel, h.front, None, rear if h.far else steel)
    for y0, y1 in ((409, 417), (484, 497), (567, 580), (628, 640)): h.box(317, 717, y0, y1, 19, 29, bar, h.front)
    for x in (321, 355, 440, 516, 592, 677, 713): h.box(x-2.8, x+2.8, 416, 671, 22.5, 29, bar, h.front)
    for m in (0, 1):
        k = lambda x: 1033-x if m else x
        for x in (326.5, 346): h.box(*sorted((k(x-4.5), k(x+4.5))), 306.5, 636, 7, 19.5, bar, h.front)
        for y0, y1 in ((414, 435), (579, 609)): h.box(*sorted((k(319.5), k(354))), y0, y1, 3, 20, rust, h.front)
        h.pipe([(k(336.5), 306, 14), (k(336.5), 636, 14)], 2, 4, bar)
    for y0, y1 in ((409, 417), (485, 497), (568, 580), (629, 641)): h.box(317, 717, y0, y1, 45, 53, bar, None, None, rear)
    for x in (324.5, 344.5, 689.5, 709.5): h.box(x-4.5, x+4.5, 328, 636, 53, 64, bar, None, None, rear)
    for a, b in ((319.5, 354), (679, 713.5)):
        for y0, y1 in ((415, 437), (581, 610)): h.box(a, b, y0, y1, 53, 68, rust, None, None, rear)
    # Bridge: slab, red ledges, corbels
    def deck(l, r, y0, y1, d0, d1, edge):   # a slab whose tread plate is laid in three strips
        P = [[h.at(x, y, d) for x, d in ((l, d0), (r, d0), (r, d1), (l, d1))] for y in (y1, y0)]; face(P[0][::-1], stone)
        for i in range(4): j = (i+1) % 4; face([P[0][i], P[0][j], P[1][j], P[1][i]], (h.front, side, rear if h.far else edge, side)[i])
        for i in range(3): a, b = d0+(d1-d0)*i/3, d0+(d1-d0)*(i+1)/3; u, v = (711, 652) if i % 2 else (652, 711); h.quad([h.at(l, y0, a), h.at(r, y0, a), h.at(r, y0, b), h.at(l, y0, b)], 'top', [(968, v), (968+(r-l)*.82, v), (968+(r-l)*.82, u), (968, u)])
    deck(294, 739, 290.5, 306, -9, 271, slab); h.box(294, 739, 305.5, 328, 0, 262, stone, h.front, None, rear)
    for l, r in ((51, 295), (737, 973)): deck(l, r, 290, 307, -13, 273, red); h.solid(l, r, 290, -13, 272, 310)
    h.solid(290, 740, 290, -13, 272, 310)
    def corbel(x, w, k=1.0, t0=8): h.section(x-w/2, x+w/2, [(51, 307), (3, 307), (3, 314), (14, 324), (32, 331), (39, 356), (51, 364)], lambda q, n: h.front(q) if n.y < -.4 else red(q, n), side)
    for x in (96, 929): corbel(x, 20)
    for x in (96, 928): h.box(x-10, x+10, 307, 356, 264, 272, red, None, red, rear)
    for x, s in ((80, -1), (944, 1)):
        for d in (75, 240):
            p = [(0, 307), (17, 307), (15, 318), (6, 330), (3, 343), (0, 343)]; f, g = [[h.at(x+s*a, y, d+w) for a, y in p] for w in (-9, 9)]; face(f[::-s], stone); face(g[::s], stone); [face([f[i], f[i+1], g[i+1], g[i]][::s], stone) for i in range(1, 4)]
    for x, s in ((296, 1), (738, -1)): p = [(0, 327), (21, 327), (12, 340), (3, 362), (0, 362)]; f, g = [[h.at(x+s*a, y, w) for a, y in p] for w in (42, 60)]; face(f[::-s], h.front); face(g[::s], stone); [face([f[i], f[i+1], g[i+1], g[i]][::s], stone) for i in (1, 2)]
    for x in (130, 158, 187, 843, 870, 897): h.box(x-4, x+4, 306.5, 330, 38, 52, stone, h.front)
    # Gate houses: walls with door and windows set back, frieze, cornice and a sunk roof
    for l, r, win, door, o in ((80.5, 276, (107, 175), (202, 252), 0), (751, 943.5, (850, 918), (776, 826), 1)):
        F, B = 59, 262; h.pierced('front', F, l, r, 143, 290.5, [(*win, 161, 210, 5, h.front), (*door, 181, 290.5, 6, h.front)], h.front, wall); h.pierced('back', B, l, r, 143, 290.5, [((119, 235) if not o else (791, 905))+(162, 212, 5, room)], room if h.far else wall, wall)
        for look, x in (('right', r), ('left', l)): h.pierced(look, x, F, B, 143, 290.5, [(102, 223, 161, 210, 5, side)], side, wall)
        rows = [(143, 3), (135, 3), (134.9, 0), (104, 0), (103.9, 4), (97, 5), (96, 7), (86.5, 7)]; P = [[h.at(x, y, d) for x, d in ((l-e, F-e), (r+e, F-e), (r+e, B+e), (l-e, B+e))] for y, e in [(143, 0)]+rows]
        for (u, v) in zip(P, P[1:]):
            for i in range(4): j = (i+1) % 4; face([u[i], u[j], v[j], v[i]], (h.front, side, room, side)[i] if abs(u[0].z-v[0].z) > .02 else red)
        cap = over(l-7, r+7, F-7, B+7, (815, 617, 963, 736) if not o else (1343, 617, 1491, 735)); I = [[h.at(x, y, d) for x, d in ((l+8, F+9), (r-8, F+9), (r-8, B-9), (l+8, B-9))] for y in (86.5, 93)]
        for i in range(4): j = (i+1) % 4; face([P[-1][i], P[-1][j], I[0][j], I[0][i]], cap); face([I[0][i], I[0][j], I[1][j], I[1][i]], red)
        face(I[1], cap); h.solid(l-7, r+7, 86, 57, 261, 291); a, b = win; h.box(a-3, b+3, 209, 213, F-3, F+1, wall, h.front)
        light = lambda c, e, ax: lambda q, n: [h.A.uv('lamp', 25+max(-11, min(11, (p.x/h.s+h.cx-c) if abs(n.y) >= abs(n.x) else p.y/h.s-e)), h.g-p.z/h.s-158) for p in q]
        x, s = (r, 1) if not o else (l, -1); dx = (door[0]+door[1])/2
        for path, c, e in (([(x-s, 173, 95), (x+s*10, 164, 95), (x+s*19, 163, 95), (x+s*25, 170, 95), (x+s*25, 177, 95)], x+s*25, 95), ([(dx, 173, 60), (dx, 164, 48), (dx, 163, 39), (dx, 170, 31), (dx, 177, 31)], dx, 31)): h.pipe(path, 1.8, 4, rust); h.m.lathe(h.at(c, h.g, e), (0, 0, 1), [((h.g-y)*h.s, w*h.s) for y, w in ((187, .1), (187, 12.5), (183, 11.5), (178, 6), (174, 2))], 8, light(c, e, 0))
    # Railings along the bridge and round the houses
    def rail(path):
        for y, w in ((240, 1.9), (264, 1.4), (276, 1.2)): h.pipe([(x, y, d) for x, d in path], w, 3, gold)
        for (x, d), (u, e) in zip(path, path[1:]):
            m = max(1, round(math.dist((x, d), (u, e))/88))
            for i in range(m): t = i/m; h.rod((x+(u-x)*t, 291, d+(e-d)*t), (x+(u-x)*t, 239, d+(e-d)*t), 4.4, gold, 4)
        x, d = path[-1]; h.rod((x, 291, d), (x, 239, d), 4.4, gold, 4)
    rail([(60, 269), (60, -4), (965, -4), (965, 269), (60, 269)])
    # The winch: drum with cable between flanges, bearings on pedestals
    def turn(q, n): return [h.A.uv('front', h.cx+p.x/h.s, 226-min(1, max(-1, math.atan2(p.z/h.s-(h.g-224), abs(p.y/h.s-105)+.01)/1.4))*max(3, .92*math.hypot(p.z/h.s-(h.g-224), p.y/h.s-105))) for p in q]
    prof = [(428, .1), (428, 11), (453, 11), (453, 19), (472, 19), (472, 24), (481, 24), (481, 15), (565, 15), (565, 24), (575, 24), (575, 19), (597, 19), (597, 11), (627, 11), (627, .1)]; h.m.lathe(h.at(h.cx, 224, 105), (1, 0, 0), [((x-h.cx)*h.s, w*h.s) for x, w in prof], 8, lambda q, n: turn(q, n) if abs(n.x) < .7 else rust(q, n))
    for a, b in ((430, 452), (598, 624)): h.box(a, b, 234, 291, 92, 118, rust, h.front); h.box(a-4, b+4, 283, 291, 86, 124, rust, h.front)
    h.solid(296, 738, 409, 7, 50, 671); h.solid(295, 739, 671, 43, 265); return h

# Group 1, city: helpers. Things that stand out are built, and their drawing on the wall behind is painted over in the atlas.
def iron_of(h, l, t, r, b):
    """Group 1. The dark iron of a painted rail alone: the darkest paint of this piece, without what shows through between the bars."""
    a = art(h, l, t, r, b).reshape(-1, 3); a = a[np.argsort(a.sum(1))]; q = a[len(a)//20:len(a)//5]; q = q[np.linspace(0, len(q)-1, 576).astype(int)]; rng = np.random.default_rng(1); rng.shuffle(q); spare(h, 'iron', fit(fit(q.reshape(24, 24, 3), 8, 8), 24, 24)); return wear(h, 2, 2, 22, 22, 'iron')
def fit(a, h, w):
    """Group 1. Resize a piece of picture to h rows and w columns, every source pixel counted."""
    def axis(a, n):
        m = a.shape[0]; e = np.linspace(0, m, n+1); c = np.concatenate([np.zeros((1,)+a.shape[1:]), np.cumsum(a, 0, dtype=np.float64)]); i = np.minimum(e.astype(int), m-1); f = (e-i).reshape((-1,)+(1,)*(a.ndim-1))
        return np.diff(c[i]*(1-f)+c[i+1]*f, axis=0)*n/m
    return axis(axis(a, max(1, h)).swapaxes(0, 1), max(1, w)).swapaxes(0, 1)
def art(h, l, t, r, b):
    """Group 1. A piece of the building's own picture, as painted."""
    return picture(f'buildings/{h.folder}.webp')[t:b, l:r].copy()
def cleaned(a):
    """Group 1. A piece of picture with the studio grey in it replaced by the nearest paint."""
    return spread(a, 48, np.abs(a-np.array([128, 128, 128])/255).max(2) > .03)
def place(h, view, ox, oy, axis='d'):
    """Group 1. Lay a view on upright faces by position: ox is the depth or column of its left edge, oy the row of its top."""
    return lambda pts, n=None: [h.A.uv(view, (p.y/h.s if axis == 'd' else h.cx+p.x/h.s)-ox, h.g-p.z/h.s-oy) for p in pts]
def deck(h, l, t, r, b, x0, x1, d0, d1):
    """Group 1. Roof paint: this piece of the top picture laid over the roof itself, without what stands in the street before it."""
    return lambda pts, n=None: [h.A.uv('top', l+(h.cx+p.x/h.s-x0)/(x1-x0)*(r-l), b-(p.y/h.s-d0)/(d1-d0)*(b-t)) for p in pts]
def tiled(a, w):
    """Group 1. A piece of picture repeated to w columns, every second one turned round so the ends meet."""
    return np.concatenate([a, a[:, ::-1]]*(w//a.shape[1]//2+1), 1)[:, :w]
def stacked(a, h):
    """Group 1. A piece of picture repeated downwards to h rows, starting upside down so it carries on from itself."""
    return np.concatenate([a[::-1], a]*(h//a.shape[0]//2+1))[:h]
def frustum(h, x0, x1, d0, d1, y0, y1, grow, paint):
    """Group 1. Capital: as wide as the column at its foot y1, wider by grow at its top y0."""
    a, b = [[h.at(x, y, d) for x, d in ((x0-g, d0-g), (x1+g, d0-g), (x1+g, d1+g), (x0-g, d1+g))] for y, g in ((y0, grow), (y1, 0))]; h.m.loft([b, a], paint, True, True, True)
def fence(h, path, height, every, thick, iron, rows=2):
    """Group 1. Rail along foot points: closed hand rail, flat bars under it and flat posts."""
    handrail(h, [(x, y-height, d) for x, y, d in path], thick*1.5, iron)
    for a, b in zip(path, path[1:]):
        for i in range(rows): k = height*(i+1)/(rows+1); flatbar(h, (a[0], a[1]-k, a[2]), (b[0], b[1]-k, b[2]), thick*.7, iron)
    posts = [path[0]]
    for a, b in zip(path, path[1:]): n = max(1, round(math.dist(a, b)/every)); posts += [tuple(p+(q-p)*i/n for p, q in zip(a, b)) for i in range(1, n+1)]
    for q in posts: flatbar(h, q, (q[0], q[1]-height, q[2]), thick, iron, (1, 0, 0) if abs(path[0][0]-path[-1][0]) > abs(path[0][2]-path[-1][2]) else (0, 1, 0))
def potted(h, x, d, profile, jar, soil, solid=True):
    """Group 1. A turned jar. jar: its view, left to right and top to bottom, wrapped round it."""
    c = h.at(x, h.g, d); w, t = h.A.solid[jar].shape[::-1]; r = max(q[1] for q in profile); y0, y1 = profile[-1][0], profile[0][0]
    basin(h, x, d, profile, 8, lambda pts, n=None: [h.A.uv(jar, w/2+min(1, max(-1, (p-c).dot(V((-n.y, n.x, 0)).normalized())/h.s/r))*(w/2-3), 2+min(1, max(0, (h.g-p.z/h.s-y0)/(y1-y0)))*(t-4)) for p in pts], soil)
    if solid: h.solid(x-r*.9, x+r*.9, y0, d-r*.9, d+r*.9)
def stamp(h, a, l, t, r, b, view='front'):
    """Group 1. Paint a piece of picture over this place of a view, in the atlas."""
    x, y, sx, sy, cl, ct = h.A.at[view][:6]; x0, x1, y0, y1 = (round(q) for q in (x+(l-cl)*sx, x+(r-cl)*sx, y+(t-ct)*sy, y+(b-ct)*sy))
    h.A.rgb[y0:y1, x0:x1] = fit(a, y1-y0, x1-x0); h.A.ground[y0:y1, x0:x1] = False; h.A.solid[view][int(t-ct):int(b-ct), int(l-cl):int(r-cl)] = True
def spare(h, name, a, scale=None, free=None):
    """Group 1. Lay a piece of picture into an empty corner of the atlas as a view of its own, measured in its own pixels."""
    A = h.A; k = scale or A.at['front'][2]; hh, ww = max(2, round(a.shape[0]*k)), max(2, round(a.shape[1]*k)); H, W = hh+2*PAD, ww+2*PAD
    used = getattr(A, 'used', None)
    if used is None:
        used = A.used = np.zeros((A.size, A.size), bool)
        for x, y, sx, sy, l, t, r, b in A.at.values(): used[y-PAD:round(y+(b-t)*sy)+PAD, x-PAD:round(x+(r-l)*sx)+PAD] = True
    c = np.pad(np.cumsum(np.cumsum(used, 0), 1), ((1, 0), (1, 0))); full = c[H:, W:]-c[:-H, W:]-c[H:, :-W]+c[:-H, :-W]; at = np.argwhere(full == 0)
    if not len(at): raise SystemExit(f'no room in the atlas for {name}: {ww} x {hh}')
    y, x = at[0]; used[y:y+H, x:x+W] = True; A.rgb[y:y+H, x:x+W] = np.pad(fit(a, hh, ww), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); A.ground[y:y+H, x:x+W] = False
    A.at[name] = (int(x)+PAD, int(y)+PAD, ww/a.shape[1], hh/a.shape[0], 0, 0, a.shape[1], a.shape[0]); A.solid[name] = np.ones(a.shape[:2], bool)
def repaint(h):
    """Group 1. Write the mended atlas back into the pictures of the material."""
    for n, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25)), (h.name+'_MASK', np.repeat(h.A.ground[..., None], 3, 2))):
        im = bpy.data.images[n]; a = np.ones((h.A.size, h.A.size, 4), np.float32); a[..., :3] = np.clip(rgb, 0, 1)[::-1]; im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
def wear(h, l, t, r, b, view='front'):
    """Group 1. Lay this piece of a view exactly over a face: left to right across it, top to bottom down it. l > r turns it round."""
    def paint(pts, n=None):
        n = n or (pts[1]-pts[0]).cross(pts[-1]-pts[0]).normalized(); u = V((1, 0, 0)) if abs(n.z) > .9 else V((-n.y, n.x, 0)).normalized(); v = V((0, 1, 0)) if abs(n.z) > .9 else V((0, 0, 1))
        q = np.array([(p.dot(u), p.dot(v)) for p in pts]); lo = q.min(0); d = np.maximum(np.ptp(q, 0), 1e-6); lo_, hi_ = min(l, r)+1.2, max(l, r)-1.2
        return [h.A.uv(view, min(max(l+(x-lo[0])/d[0]*(r-l), lo_), hi_), min(max(b-(y-lo[1])/d[1]*(b-t), t+1.2), b-1.2)) for x, y in q]
    return paint
def slab(h, x0, x1, y0, y1, d0, d1, paint, front=None, side=None, back=None, skip='', top=None):
    """Group 1. A box without the faces nobody can see. skip: letters of f front, b back, l left, r right, t top, u under."""
    a, b = h.at(x0, y1, d0), h.at(x1, y0, d1); (x, y, z), (X, Y, Z) = a, b
    for k, q, p in (('f', [(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], front), ('b', [(X, Y, z), (x, Y, z), (x, Y, Z), (X, Y, Z)], back), ('l', [(x, Y, z), (x, y, z), (x, y, Z), (x, Y, Z)], side),
                    ('r', [(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)], side), ('t', [(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], top), ('u', [(x, Y, z), (X, Y, z), (X, y, z), (x, y, z)], None)):
        if k not in skip: h.m.face(q, p or paint, True)
def backing(h, x0, x1, y0, y1, d, pieces, view='side'):
    """Group 1. Back wall from upright strips of a view, each about as wide as in the picture. pieces: (left, right), left > right turns a strip round. Seen from behind, from the building's right end."""
    total = sum(abs(r-l) for l, r in pieces); at = x1
    for l, r in pieces:
        to = at-abs(r-l)/total*(x1-x0); q = [h.at(at, y1, d), h.at(to, y1, d), h.at(to, y0, d), h.at(at, y0, d)]
        h.m.face(q, lambda pts, n, l=l, r=r, a=at, b=to: [h.A.uv(view, l+(r-l)*min(max((a-(h.cx+p.x/h.s))/(a-b), .004), .996), h.g-p.z/h.s) for p in pts], True); at = to
def crown(h, x0, x1, y0, y1, d0, d1, t, floor, front, side, back, top, inner, ground):
    """Group 1. Parapet with thickness and the roof floor behind it. y0 its top, y1 where its outside starts, floor the row of the roof. t: its thickness, or left, right, front and back."""
    l, r, f, b = t if isinstance(t, tuple) else (t,)*4; o = [(x0, d0), (x1, d0), (x1, d1), (x0, d1)]; i = [(x0+l, d0+f), (x1-r, d0+f), (x1-r, d1-b), (x0+l, d1-b)]
    for k in range(4):
        j = (k+1) % 4; P = lambda q, y: h.at(q[0], y, q[1])
        h.m.face([P(o[k], y1), P(o[j], y1), P(o[j], y0), P(o[k], y0)], (front, side, back, side)[k], True) if k != 2 or back else None; h.m.face([P(o[k], y0), P(o[j], y0), P(i[j], y0), P(i[k], y0)], top, True)
        h.m.face([P(i[j], floor), P(i[k], floor), P(i[k], y0), P(i[j], y0)], inner, True)
    h.m.face([h.at(q[0], floor, q[1]) for q in i], ground, True)
def rim(h, outer, inner, y0, y1, floor, paint, top, inside, ground, leave=()):
    """Group 1. The same for any outline: outer and inner hold as many (column, depth) points, anticlockwise from above. paint: its outside, leave: outer faces drawn elsewhere."""
    n = len(outer); P = lambda q, y: h.at(q[0], y, q[1])
    for k in range(n):
        j = (k+1) % n; k in leave or h.m.face([P(outer[k], y1), P(outer[j], y1), P(outer[j], y0), P(outer[k], y0)], paint, True); h.m.face([P(outer[k], y0), P(outer[j], y0), P(inner[j], y0), P(inner[k], y0)], top, True); h.m.face([P(inner[j], floor), P(inner[k], floor), P(inner[k], y0), P(inner[j], y0)], inside, True)
    h.m.face([P(q, floor) for q in inner], ground, True)
def rear(h, x0, x1, y0, y1, d, pieces):
    """Group 1. The back wall: the back picture when it is drawn, until then strips of the side."""
    if h.far: h.m.face([h.at(x1, y1, d), h.at(x0, y1, d), h.at(x0, y0, d), h.at(x1, y0, d)], h.back, True)
    else: backing(h, x0, x1, y0, y1, d, pieces)
def there(h, view='back'):
    """Group 1. Where a column and a row of the back or left picture lie on the building."""
    (l, t, r, b), (x0, x1, d0, d1) = h.far[view == 'left'], h.far[2]; a, c = (d0, d1) if view == 'left' else (x0, x1); k = (r-l)/(c-a); return lambda q: a+(r-q)/k, lambda y: h.g-(b-y)/k
def stuck(h, view, l, t, r, b, wall, out, skip=''):
    """Group 1. A pipe, box, cooler or ledge standing out of the back or left wall where that picture shows it. wall: depth or column of the wall, out: how far it stands out. Its edges carry on its own paint. skip: as for slab."""
    col, row = there(h, view); back = view == 'back'; R, B = h.far[not back][2:]; k = 1/(col(0)-col(1))
    def paint(pts, n):
        uv = []
        for p in pts:
            across, depth = (h.cx+p.x/h.s, p.y/h.s) if back else (p.y/h.s, h.cx+p.x/h.s); x, y = R-(across-col(R))*k, B-p.z/h.s*k; m = 1.5+.35*min(r-l, b-t)*(1-min(1, abs(depth-wall)/out))
            if abs(n.z) > .7: y += m if n.z > 0 else -m
            elif abs(n.x if back else n.y) > .7: x += m if abs(x-l) < abs(x-r) else -m
            uv.append(h.A.uv(view, min(r-1.2, max(l+1.2, x)), min(b-1.2, max(t+1.2, y))))
        return uv
    if back: slab(h, col(r), col(l), row(t), row(b), wall-.3, wall+out, paint, paint, paint, paint, skip='f'+skip, top=paint)
    else: slab(h, wall-out, wall+.3, row(t), row(b), col(r), col(l), paint, paint, paint, paint, skip='r'+skip, top=paint)
def shift(h, l, t, r, b, dx, dy, view='front'):
    """Group 1. Paint this place with what the picture shows dx to the right and dy below."""
    stamp(h, art(h, l+dx, t+dy, r+dx, b+dy), l, t, r, b, view)
def sole(h, x0, x1, d0, d1):
    """Group 1. The underside of a building on the ground."""
    slab(h, x0, x1, h.g-1, h.g, d0, d1, h.dark, skip='fblrt')
def basin(h, x, d, profile, count, paint, soil=None):
    """Group 1. A pot: sides from its foot up, the top closed with soil or left to the leaves."""
    ring = lambda y, r: [h.at(x+r*math.cos(math.tau*(i+.5)/count), y, d+r*math.sin(math.tau*(i+.5)/count)) for i in range(count)]; rs = [ring(*q) for q in profile]; ys = [q[0] for q in profile]
    for a, b in zip(rs, rs[1:]):
        for i in range(count): j = (i+1) % count; h.m.face([a[i], a[j], b[j], b[i]], paint, count < 6)
    if soil: h.m.face(rs[-1], soil, True)
def hedge(h, x0, x1, y0, y1, d0, d1, green, leaf, count):
    """Group 1. Planting in a box: a green body and leaves standing out of it."""
    slab(h, x0, x1, y0+(y1-y0)*.35, y1, d0, d1, green, skip='bu')
    for i in range(count): blades(h, x0+(x1-x0)*(i+.5)/count, y0+(y1-y0)*.75, (d0+d1)/2, (y1-y0)*1.25, 4, leaf, i*1.3, 1.1, .7, 'palm', True)
def both(h, q, paint, paint2=None):
    """Group 1. A thin sheet with its two sides three millimetres apart, so both stay when the points are welded."""
    n = (q[1]-q[0]).cross(q[2]-q[0]).normalized()*.0015; h.m.face([p+n for p in q], paint, True); h.m.face([p-n for p in q][::-1], paint2 or paint, True)
def flatbar(h, a, b, wide, paint, ref=(0, 0, 1)):
    """Group 1. Flat iron between two points, seen from both sides: four triangles. ref: the way its width runs."""
    a, b = h.at(*a), h.at(*b); w = V(ref)*h.s*wide/2; q = [a-w, b-w, b+w, a+w]; both(h, q, paint)
def handrail(h, path, thick, paint):
    """Group 1. Three-sided bar along a path, corners closed."""
    k = thick*h.s/2; pts = [h.at(*p) for p in path]; rings = []
    for i, p in enumerate(pts):
        d = ((pts[min(i+1, len(pts)-1)]-p).normalized()+(p-pts[max(i-1, 0)]).normalized()); m = d.length/2 if 0 < i < len(pts)-1 else 1; d.normalize(); w = d.cross(V((0, 0, 1))).normalized()/max(m, .4)
        rings.append([p-w*k+V((0, 0, k)), p+w*k+V((0, 0, k)), p-V((0, 0, k))])
    h.m.loft(rings, paint, caps=False, flat=True)
def blades(h, x, y, d, long, count, leaf, turn=0, rise=.75, wide=.3, view='front', slim=False):
    """Group 1. Leaves that spring from one place: pointed, seen from both sides, standing up or hanging down (negative rise). leaf: left foot, right foot and tip of one leaf in the picture."""
    c = h.at(x, y, d); uv = [h.A.uv(view, *p) for p in leaf]
    for i in range(count):
        a = turn+math.tau*i/count; up = rise*(1 if i % 2 else 1.35); out = V((math.cos(a), math.sin(a), 0)); w = V((-out.y, out.x, 0))*long*h.s*wide/2; tip = c+(out+V((0, 0, up))).normalized()*long*h.s; mid = c+out*long*h.s*.12+V((0, 0, .3*long*h.s*(1 if up > 0 else -.3)))
        if slim: mid = c
        f = [((uv[0][0]+uv[1][0])/2, (uv[0][1]+uv[1][1])/2), uv[0], uv[2], uv[1]]; k = slice(1, 4) if slim else slice(0, 4); both(h, [c, mid-w, tip, mid+w][k], lambda p, n: f[k], lambda p, n: f[k][::-1])


def tower_flats():
    h = Hull('TowerFlats', 'tower_flats', 'tower_flats', 39, wall=1087)
    plaster, stone, clay = h.swatch(1222, 460, 1242, 520, 'side'), h.swatch(1171, 204, 1233, 225, 'side'), h.swatch(4, 18, 100, 27, 'bed')
    iron, orange = iron_of(h, 330, 108, 515, 131), wear(h, 650, 443, 836, 456)
    # Clean bay: window, cooler and wall without rail and plants, painted into all 22 bays.
    wall = art(h, 641, 83, 686, 103)
    spare(h, 'cooler', art(h, 479, 82, 513, 104)); spare(h, 'pipes', art(h, 1146, 72, 1168, 1005), .8*h.A.at['front'][2])
    pane = np.concatenate([art(h, 379, 154, 470, 183), art(h, 379, 160, 470, 183)[::-1]]); spare(h, 'palm', art(h, 455, 943, 507, 1005)); spare(h, 'bed', art(h, 335, 975, 440, 1004)); spare(h, 'bloom', art(h, 760, 106, 812, 128))
    for y in (72, 146, 221, 295, 369, 455, 529, 603, 688, 762, 836):
        for a in (323, 639):
            stamp(h, np.concatenate([wall, wall[::-1], wall]), a+1, y+5, a+56, y+61); stamp(h, np.concatenate([wall, wall[::-1], wall])[:, ::-1], a+146, y+5, a+(196 if a < 400 else 199), y+61); stamp(h, pane, a+56, y+7, a+147, y+61)
    strip = art(h, 330, 283, 518, 296)
    floors = [(132, 149), (206, 223), (281, 297), (355, 371), (429, 443), (515, 531), (590, 606), (664, 677), (749, 765), (824, 840), (897, 907.3)]
    for t, b in floors:
        for a, c in ((324, 519), (640, 838)): stamp(h, strip, a, t+1, c, b-1)
    column = art(h, 1221, 72, 1242, 1005)
    stamp(h, column, 1146, 72, 1168, 1005, 'side'); stamp(h, art(h, 1094, 72, 1104, 1005), 1076, 72, 1088, 1005, 'side')
    for a, c in ((340, 434), (729, 825)): stamp(h, art(h, a, 934, c, 974), a, 934, c, 990); stamp(h, art(h, a, 926, c, 932), a-9, 990, c+9, 1004); stamp(h, art(h, 296, 940, 304, 1000), a-10, 945, a, 1004); stamp(h, art(h, 296, 940, 304, 1000), c, 945, c+9, 1004)
    for a, c in ((453, 519), (644, 712)): stamp(h, art(h, a, 936, c, 943), a, 943, c, 1000)
    # Body, middle shaft and ground floor stand at three depths, as the side view shows.
    slab(h, 291, 869, 73, 907, -8, 186, stone, h.front, h.side, skip='bt')
    slab(h, 523, 638, 73, 906.6, -35, -7.6, stone, h.front, plaster, skip='btu')
    slab(h, 291, 869, 922, h.g, -55, 186, stone, h.front, h.side, skip='bt')
    rear(h, 291, 869, 73, h.g, 186, [(1170, 1273), (1273, 1170), (1170, 1273), (1273, 1170), (1170, 1273)])
    h.solid(291, 869, 57, 0, 181); h.solid(291, 869, 906, -55, 0)
    for y0, y1 in ((56, 73), (442, 457), (675, 690), (907, 922)):
        slab(h, 286, 874, y0, y1, -59, 191, stone, h.front, h.side, h.back if h.far else orange if y0 != 56 else wear(h, 650, 57, 815, 72))
        slab(h, 520, 640, y0-(0 if y0 == 56 else 3), y1+1, -65, -58, clay, h.front, clay, skip='')
    slab(h, 288, 872, 291, 295, -11, 188, clay, clay, clay, clay, skip='')
    # Roof: parapet with floor behind it, higher blocks on the corners and in the middle.
    # The floor of the top picture fills the floor of the roof; pipes and hatch are built, so clean tiles cover them there: whole tiles from the left, seven and three away.
    sky = picture('buildings/top_1.webp'); lid = sky[227:282, 553:592].copy(); red = sky[111:138, 38:58].copy()
    stamp(h, sky[131:382, 494:518].copy(), 608, 131, 632, 382, 'top'); stamp(h, sky[220:292, 498:549].copy(), 547, 220, 598, 292, 'top'); spare(h, 'lid', lid, 1); spare(h, 'cap', red, 1); spare(h, 'coping', np.concatenate([sky[383:400, 62:326], sky[383:400, 444:708]], 1), .8)
    col, deep = lambda x: 306+(x-53)/663*548, lambda y: 172-(y-133)/247*211
    cap, coping = wear(h, 0, 0, 20, 27, 'cap'), h.swatch(2, 1, 526, 16, 'coping')
    crown(h, 290, 870, 36, 56, -55, 188, 16, 52, h.front, h.side, h.back if h.far else wear(h, 345, 37, 516, 56), coping, coping, deck(h, 53, 133, 716, 380, 306, 854, -39, 172))
    for a, b, d, e in ((288, 342, -57, -8), (818, 872, -57, -8), (288, 334, 150, 190), (826, 872, 150, 190), (520, 640, -63, -20), (560, 634, 151, 191)):
        slab(h, a, b, 29, 56, d, e, coping, h.front if d < 0 else coping, h.side if a not in (520, 560) else plaster, h.back if h.far and d > 0 else coping, skip='u', top=cap if a != 560 else coping)
    slab(h, col(553), col(592), 45, 52.4, deep(282), deep(227), h.dot(20, 25, 'lid'), skip='u', top=wear(h, 0, 0, 39, 55, 'lid'))
    pale = h.dot(15, 45, 'pipes')
    for x in (614.3, 623.7): handrail(h, [(col(x), 49, -39), (col(x), 49, 172)], 5, pale)
    for y in (179, 269): slab(h, col(608), col(630), 46, 52.4, deep(y+3.5), deep(y-3.5), h.dot(5, 45, 'pipes'), skip='u')
    # Balconies: floor, front and ends, iron rail on three sides, a pot or a hanging plant.
    leaf = ((21, 30), (31, 30), (14, 5)); pink = ((14, 15), (34, 17), (24, 3)); hue = {leaf: 'palm', pink: 'bloom'}
    for (t, b) in floors:
        for a, c in ((323, 521), (638, 839)):
            slab(h, a, c, t, b, -58, -8, stone, h.front, h.side, skip='b'); x0, x1, f = a+2, c-2, t-22
            handrail(h, [(x0, f, -8), (x0, f, -56), (x1, f, -56), (x1, f, -8)], 3.6, iron)
            for q in (6, 13): flatbar(h, (x0, t-q, -56), (x1, t-q, -56), 1.8, iron)
            for i in range(4): x = x0+(x1-x0)*i/3; flatbar(h, (x, t, -56), (x, f, -56), 2.6, iron, (1, 0, 0))
            slab(h, a+156, a+190, t-50, t-28, -18, -7.6, stone, wear(h, 0, 0, 34, 22, 'cooler'), wear(h, 25, 2, 33, 18, 'cooler'), skip='b')
    pot = wear(h, 17, 47, 36, 61, 'palm')
    def plant(x, row, long):
        t = floors[row][0]; basin(h, x, -40, [(t, 7), (t-15, 10)], 4, pot, h.dark); blades(h, x, t-13, -40, long*1.15, 5, leaf, x, wide=.62, view='palm', slim=True)
    def hang(x, row, long, paint):
        t = floors[row][0]; blades(h, x, t-19, -57, long, 5, paint, .3, .5, .8, hue[paint], True); blades(h, x, t-19, -59, long*1.7, 3, leaf, -math.pi/2-.7, -2.6, .5, 'palm', True)
    for x, r, l in ((361, 0, 36), (350, 1, 28), (360, 2, 28), (350, 3, 28), (360, 4, 26), (361, 5, 30), (356, 7, 24), (363, 8, 32), (350, 9, 26), (655, 0, 22), (819, 2, 22), (819, 4, 22), (655, 5, 18), (820, 5, 24), (670, 7, 30), (822, 8, 24)): plant(x, r, l)
    for x, r, p in ((377, 6, leaf), (347, 10, leaf), (787, 0, pink), (678, 1, leaf), (678, 3, leaf), (805, 6, pink), (787, 9, leaf)): hang(x, r, 20, p)
    # Sides: two real drain pipes and the coolers.
    for x, s in ((869, 1),) if h.far else ((291, -1), (869, 1)):
        for l, r in ((3, 10), (13, 20)):
            e = sorted((x-s*.4, x+s*4)); slab(h, *e, 72, h.g, 1146+l-1087, 1146+r-1087, wear(h, l, 100, r, 200, 'pipes'), None, wear(h, l, 0, r, 933, 'pipes'), skip='tu'+('r' if s < 0 else 'l'))
    # Back: coolers under the windows and two drain pipes, where the back picture has them.
    if h.far:
        (l, t, r, b), (x0, x1) = h.far[0], h.far[2][:2]; k = (r-l)/(x1-x0); at = lambda q: x0+(r-q)/k; row = lambda q: h.g-(b-q)/k
        for y in (91, 163, 236, 313, 386, 476, 549, 621, 708, 779, 855):
            for q in (504, 754): shell = lambda pts, n, q=q, y=y: [h.A.uv('back', q+16, y+2)]*len(pts); slab(h, at(q+33), at(q), row(y), row(y+25), 185.7, 200, shell, None, None, h.back, skip='f')
        for q in (346, 358): slab(h, at(q+7), at(q), 72, h.g, 185.7, 193, lambda pts, n, q=q: [h.A.uv('back', q+3.5, b-(p.z/h.s)*k) for p in pts], skip='ftu')
    # Street level: entrance frame, step, planters and pots.
    for a, b, y0, y1 in ((523, 541, 922, 1000), (620, 642, 922, 1000), (541, 620, 922, 935)): slab(h, a, b, y0, y1, -61, -54.6, clay, h.front, skip='b')
    slab(h, 498, 664, 1000, h.g, -78, -54.6, stone, stone, skip='')
    for a, b in ((333, 441), (722, 832)):
        slab(h, a, b, 990, h.g, -82, -54.6, clay, wear(h, 4, 17, 104, 28, 'bed'), clay, skip=''); hedge(h, a+3, b-3, 975, 990, -80, -55, wear(h, 4, 3, 100, 13, 'bed'), leaf, 4)
    for x in (481, 680): basin(h, x, -72, [(h.g, 9), (h.g-14, 12), (h.g-18, 12.5)], 6, pot, h.dark); blades(h, x, h.g-16, -72, 42, 8, leaf, .4, 1.2, .42, 'palm')
    repaint(h); return h

def tower_glass():
    h = Hull('TowerGlass', 'tower_glass', 'tower_glass', 66, wall=995); k = .8*h.A.at['front'][2]
    for n, q in (('fern', (282, 940, 346, 990)), ('flower', (246, 252, 300, 272)), ('vine', (258, 270, 276, 304)), ('hedge', (690, 256, 744, 269)), ('tub', (279, 990, 349, 1003))): spare(h, n, art(h, *q))
    # Clean paint: corners and ledges without plants.
    ledges = ((269, 285), (499, 517), (731, 747), (916, 930))
    for y0, y1 in ledges:
        for a, b in ((250, 345), (650, 745)): shift(h, a, y0-19, b, y0, 0, -43); y0 < 900 and shift(h, a, y1+1, b, y1+30, 0, 43)
        for a, b in ((245, 346), (649, 750)): stamp(h, tiled(art(h, 400, y0, 480, y1), b-a), a, y0, b, y1)
        shift(h, 996, y0-19, 1062, y0, 0, -43, 'side'); y0 < 900 and shift(h, 996, y1+1, 1062, y1+30, 0, 43, 'side'); stamp(h, tiled(art(h, 1064, y0, 1124, y1), 84), 978, y0, 1062, y1, 'side')
    stamp(h, tiled(art(h, 254, 934, 276, 1003), 73), 276, 934, 349, 1003); stamp(h, tiled(art(h, 718, 934, 740, 1003), 73), 645, 934, 718, 1003); stamp(h, tiled(art(h, 989, 932, 1014, 1003), 74), 1014, 932, 1088, 1003, 'side')
    if h.far:
        far = picture('buildings/tower_glass_back.webp')
        for y0, y1 in ledges:
            stamp(h, tiled(far[y0-43:y0-1, 1180:1208], 70), 1208, y0-43, 1278, y0-1, 'left') if y0 < 900 else stamp(h, far[y0-65:y0-22, 1200:1278], 1200, y0-43, 1278, y0, 'left')
            stamp(h, tiled(far[y0-1:y1+1, 1130:1206], 74), 1206, y0-1, 1280, y1+1, 'left'); stamp(h, tiled(far[y1+1:y1+34, 1178:1206], 40), 1206, y1+1, 1246, y1+34, 'left')
    stone, band, clay = h.swatch(1050, 300, 1125, 360, 'side'), h.swatch(1070, 736, 1200, 742, 'side'), wear(h, 3, 1, 67, 12, 'tub'); strips = [(1012, 1273), (1273, 1012)]
    # Body, with the glass bay standing before it, bars and mullions before the glass.
    slab(h, 252, 742, 60, 916.3, 15, 280, stone, h.front, h.side, skip='tbu'); slab(h, 250, 744, 929.7, h.g, -10, 280, stone, h.front, h.side, skip='tb'); rear(h, 252, 742, 60, 930, 280, strips); rear(h, 250, 744, 929.7, h.g, 280, strips)
    slab(h, 333, 661, 60, 916.3, 2, 15.3, stone, h.front, h.side, skip='tbu')
    for x in (398, 464, 530, 596): slab(h, x-2, x+2, 60, 916.3, -1, 2.3, stone, h.front, skip='tbu')
    for y in (103, 145, 187, 229, 329, 372, 415, 458, 561, 604, 647, 690, 791, 834, 876): slab(h, 333, 661, y-3, y+3, -3, 2.3, band, h.front, skip='blr')
    for y0, y1 in ledges: slab(h, 246, 748, y0, y1, -15, 282, band, h.front, h.side, skip='b'); rear(h, 246, 748, y0, y1, 282, strips)
    sole(h, 250, 744, -10, 280)
    if h.far:   # drain pipes and window bars on the back, red ribs on the left wall
        for a, b in ((453, 466), (466, 479)): stuck(h, 'back', a, 61, b, 1003, 280, 8, 'tu')
        for y in (103, 145, 187, 229, 329, 372, 415, 458, 561, 604, 647, 690, 791, 834, 876):
            for a, b in ((272, 430), (566, 722)): stuck(h, 'back', a, y-4, b, y+4, 280, 3, 'lr')
        stuck(h, 'left', 999, 61, 1033, 1003, 252, 4.5, 'tu')
    # Roof.
    slab(h, 248, 746, 45, 60, -8, 281.6, band, h.front, h.side, skip='b'); rear(h, 248, 746, 45, 60, 281.6, strips); roof = deck(h, 806, 67, 1500, 402, 248, 746, -8, 282)
    crown(h, 250, 744, 33, 45.3, -5, 280, (32, 32, 20, 38), 43.6, h.front, h.side, None, roof, stone, roof); rear(h, 250, 744, 33, 45.3, 280, strips)
    for a, b, d, e, q in ((248, 342, -7, 41, (810, 346, 866, 400)), (652, 746, -7, 41, (1440, 346, 1496, 400)), (248, 330, 210, 281.7, (810, 54, 866, 108)), (664, 746, 210, 281.7, (1440, 54, 1496, 108))): slab(h, a, b, 25, 45.3, d, e, stone, h.front, h.side, h.back if h.far else h.front, top=wear(h, *q, 'top'), skip='u')
    slab(h, 602, 639, 36, 43.9, 157, 199, stone, top=roof, skip='u')
    for x in (657, 669): handrail(h, [(x, 41, 14), (x, 41, 236)], 5, roof)
    # Entrance frame, planters on the ground and planting on the ledges.
    for a, b, y0, y1 in ((455, 465, 943, h.g), (530, 540, 943, h.g), (465, 530, 943, 952)): slab(h, a, b, y0, y1, -14, -9.7, stone, h.front, stone, skip='b')
    slab(h, 455, 540, h.g-3, h.g, -26, -9.7, stone)
    leaf, pink, vine = ((26, 34), (38, 34), (12, 10)), ((3, 14), (11, 14), (6, 8)), ((4, 4), (14, 4), (9, 32))
    for a, b in ((279, 349), (646, 716)):
        slab(h, a, b, 990, h.g, -34, -9.7, clay, clay, clay, skip='b'); hedge(h, a+2, b-2, 976, 990.3, -32, -9.7, wear(h, 4, 38, 60, 49, 'fern'), leaf, 0); blades(h, (a+b)/2, 990, -21, 46, 8, leaf, .3, 1.2, .5, 'fern', True); h.solid(a, b, 980, -34, -10)
    for x in (744,) if h.far else (250, 744):
        o = (x-22, x+.3) if x == 250 else (x-.3, x+22); slab(h, *o, 990, h.g, 22, 90, clay, clay, clay, skip='r' if x == 250 else 'l'); slab(h, *o, 981, 990.3, 24, 88, wear(h, 4, 38, 60, 49, 'fern'), skip='u'+('r' if x == 250 else 'l')); blades(h, (o[0]+o[1])/2, 990, 56, 46, 8, leaf, .3, 1.2, .5, 'fern', True); h.solid(*o, 980, 22, 90)
    for y0, y1 in ledges:
        for a, b in ((250, 342), (652, 744)):
            slab(h, a, b, y0-6, y0+.3, -12, 15.2, wear(h, 2, 2, 52, 12, 'hedge'), skip='bu')
            for x, paint, view in ((a+14 if a < 400 else b-14, pink, 'flower'), ((a+b)/2, leaf, 'fern'), (b-14 if a < 400 else a+14, leaf, 'fern')): blades(h, x, y0-3, -2, 21, 6, paint, x, .8, .75, view, True)
            blades(h, a+16 if a < 400 else b-16, y0-1, -15.6, 32, 3, vine, -math.pi/2-.3, -3, .5, 'vine', True)
    h.solid(251, 743, 25, 0, 280)
    repaint(h); return h

def tower_round():
    h = Hull('TowerRound', 'tower_round', 'tower_round', 54, wall=992); k = .8*h.A.at['front'][2]
    for n, q in (('fern', (268, 953, 350, 989)), ('tub', (270, 988, 347, 1002)), ('sun', (296, 960, 318, 980))): spare(h, n, art(h, *q))
    for a, b in ((264, 353), (564, 651)): stamp(h, stacked(art(h, a, 921, b, 951), 36), a, 951, b, 987)
    stamp(h, stacked(art(h, 1180, 921, 1276, 951), 38), 1180, 951, 1276, 989, 'side')
    if h.far: far = picture('buildings/tower_round_back.webp'); stamp(h, stacked(far[922:952, 1186:1274], 37), 1186, 952, 1274, 989, 'left'); stamp(h, tiled(far[988:1002, 1140:1180], 88), 1186, 988, 1274, 1002, 'left')
    stone, band, clay = h.swatch(1080, 240, 1130, 275, 'side'), h.swatch(1090, 891, 1170, 896, 'side'), wear(h, 3, 1, 74, 13, 'tub'); strips = [(1075, 1291), (1291, 1075), (1075, 1180)]
    def skin(pts, n):   # the round corner takes the front picture up to its middle, the side picture from there
        return h.front(pts) if -n.y > abs(n.x) else h.side(pts, n)
    def shape(lip, inset=(0, 0, 0, 0)):
        l, r, f, b = inset; q = 80+lip-max(r, f); return [(233-lip+l, -lip+f), (661, -lip+f)]+[(661+(80+lip-r)*math.sin(t), 80-(80+lip-f)*math.cos(t)) for t in (i*math.pi/12 for i in range(1, 7))]+[(741+lip-r, 301+lip-b), (233-lip+l, 301+lip-b)]
    def ends(lip, y0, y1):   # back, and the left side with its square stone corner: the drum of the side picture is only on the right
        rear(h, 233-lip, 741+lip, y0, y1, 301+lip, strips)
        for a, b in ((301+lip, 80), (80, -lip)):
            f = [h.at(233-lip, y, d) for y, d in ((y1, a), (y1, b), (y0, b), (y0, a))]
            h.m.face(f, h.side if h.far else lambda pts, n: [h.A.uv('side', min(1291, 992+(d if (d := p.y/h.s) >= 80 else 164-d)), h.g-p.z/h.s) for p in pts], True)
    # Walls between the ledges: round glass corner, pillars before the windows.
    P = lambda q, y: h.at(q[0], y, q[1]); o = shape(0)
    for k_ in range(1, len(o)):
        a, b = o[k_], o[(k_+1) % len(o)]
        if k_ < len(o)-2: h.m.face([P(a, h.g), P(b, h.g), P(b, 57), P(a, 57)], skin, k_ == len(o)-3)
    ends(0, 57, h.g)
    slab(h, 233, 661, 57, h.g, 4.3, 5, stone, h.front, skip='lrbtu')
    for a, b in ((233, 266), (348, 367), (449, 466), (548, 567), (649, 661)): slab(h, a, b, 57, 889.2, 0, 4.4, stone, h.front, skip='btu'+('l' if a == 233 else ''))
    for a, b in ((233, 266), (348, 367), (392, 413), (499, 520), (548, 567), (649, 661)): slab(h, a, b, 907.6, h.g, 0, 4.4, stone, h.front, skip='btu'+('l' if a == 233 else ''))
    h.m.face([P(e, h.g) for e in o][::-1], h.dark, True)
    def ring(y0, y1, lip, top):
        q = shape(lip); n = len(q)
        for i in range(n-2): h.m.face([P(q[i], y1), P(q[i+1], y1), P(q[i+1], y0), P(q[i], y0)], skin, i in (0, n-3))
        ends(lip, y0, y1)
        h.m.face([P(e, y1) for e in q][::-1], band, True); top and h.m.face([P(e, y0) for e in q], band, True)
    for y0, y1 in ((211, 231), (380, 401), (549, 570), (718, 739), (889, 908)): ring(y0, y1, 11, True)
    ring(37, 57, 11, False)
    # Roof with its rounded wall.
    roof = deck(h, 37, 553, 731, 984, 219, 755, -14, 315)
    rim(h, shape(14), shape(14, (33, 30, 38, 34)), 27, 37, 41, skin, roof, stone, roof, (len(o)-2, len(o)-1)); ends(14, 27, 37); u, v = shape(14), shape(11)
    for i in range(len(u)): j = (i+1) % len(u); h.m.face([P(u[j], 37), P(u[i], 37), P(v[i], 37), P(v[j], 37)], band, True)
    slab(h, 611, 652, 33, 41.3, 199, 240, stone, top=roof, skip='u')
    handrail(h, [(679, 39, 56), (679, 39, 262), (645, 39, 262), (645, 39, 278)], 5, roof)
    # Entrance and planting.
    slab(h, 413, 499, 914, h.g, -5, 4.4, band, h.front, band, skip='b'); slab(h, 408, 504, h.g-3, h.g, -20, .4, band)
    leaf, bloom = ((58, 12), (67, 12), (62, 3)), ((15, 12), (20, 12), (17, 7))
    def bed(x0, x1, d0, d1, skip):
        slab(h, x0, x1, 988, h.g, d0, d1, clay, clay, clay, skip=skip); slab(h, x0+2, x1-2, 981, 988.4, d0+2, d1, wear(h, 6, 24, 76, 35, 'fern'), skip='u'); h.solid(x0, x1, 980, d0, d1)
        for t in (.17, .5, .83):
            x, d = (x0+(x1-x0)*t, (d0+d1)/2) if x1-x0 > d1-d0 else ((x0+x1)/2, d0+(d1-d0)*t); blades(h, x, 986, d, 32, 7, leaf, t*5, 1.1, .5, 'fern', True); blades(h, x+4, 970, d-3, 9, 5, bloom, t, .4, 1, 'sun', True)
    bed(270, 347, -22, 4.4, 'b'); bed(567, 648, -22, 4.4, 'b'); bed(740.6, 763, 196, 278, 'l')
    if h.far:   # planter on the left, pipes and box on the back
        col = there(h, 'left')[0]; bed(212, 233.4, col(1272), col(1190), 'r')
        for a, b in ((361, 374), (375, 389)): stuck(h, 'back', a, 899, b, 1002, 301, 13)
        for q in ((511, 912, 606, 921), (616, 908, 625, 1002)): stuck(h, 'back', *q, 301, 6)
        stuck(h, 'back', 586, 937, 612, 969, 301, 11)
    h.solid(233, 657, 28, 0, 301); h.solid(657, 741, 28, 42, 301); h.solid(657, 717, 28, 14, 42)
    repaint(h); return h

def fort_gate():
    h = Hull('FortGate', 'fort_gate', 'fort_gate', 24, wall=1210, size=2048)
    stone, rubble = h.swatch(268, 236, 330, 250), h.swatch(1160, 335, 1204, 383, 'side'); block = h.swatch(1222, 892, 1470, 955, 'side'); pale = h.swatch(335, 575, 341, 700); plaster = h.swatch(1225, 440, 1300, 560, 'side')
    roof = aim(h, 812, 62, 1492, 449, 42, 918, -226, 273); top = lambda q, n: roof(q)
    # The diagonal between front and flank cuts through the chipped plaster.
    # Fade between the overlapping margins in picture space, before wrapping.
    source = h.A.rgb.copy()
    for flank, edge, col, sign in (('left', 1452, 78, -1), ('side', 1017, 883, 1)):
        for view, u, other, v, direction in ((flank, edge, 'front', col, sign), ('front', col, flank, edge, -sign)):
            x, y, sx, sy, l, t, *_ = h.A.at[view]
            nx, ny, kx, ky, nl, nt, *_ = h.A.at[other]
            c = x+(u-l)*sx
            j, i = np.mgrid[int(y+(127-t)*sy):int(y+(958-t)*sy), int(c-16*sx):int(c+16*sx)]
            off = (i+.5-c)/sx
            ii = (nx+(v+off-nl)*kx).astype(int)
            jj = (ny+(t+(j+.5-y)/sy-nt)*ky).astype(int)
            w = np.clip(.5-direction*off/30, 0, 1)
            w = np.where(h.A.ground[jj, ii] | h.A.ground[j, i], 0, w*w*(3-2*w))
            h.A.rgb[j, i] += w[..., None]*(source[jj, ii]-source[j, i])
    for name, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25))):
        im = bpy.data.images[name]
        pixels = np.ones((h.A.size, h.A.size, 4), np.float32)
        pixels[:, :, :3] = rgb[::-1]
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        im.pack()

    # Long lintels and the balcony have their own runs of sandstone in plan.
    coping = h.swatch(979, 63, 1220, 86, 'top')
    balcony = aim(h, 993, 383, 1311, 423, 329, 641, -222, -160)
    sill = lambda q, n: coping(q, n) if n.z > .5 else stone(q, n)
    # Two round towers, open at the top, with a floor and a ring of battlements, some of them broken.
    whole = [(124, 128.5), (124, 86), (134, 72), (151, 61), (168, 72), (180, 86), (180, 128.5)]; broken = [(124, 128.5), (124, 92), (139, 98), (150, 84), (163, 97), (180, 104), (180, 128.5)]; low = [(124, 128.5), (124, 111), (143, 104), (160, 116), (180, 112), (180, 128.5)]
    for x, first in ((157, 0), (805, 1)):
        deck = (lambda q, n, l=803 if x == 157 else 1326, x=x: aim(h, l, 273, l+175, 449, x-116, x+116, -227, 5)(q))
        drum(h, x, -111, [(h.g, 114), (892, 111), (878, 109), (872, 102), (648, 101), (643, 104), (628, 108), (615, 108), (613, 101), (419, 101), (414, 104), (402, 108), (389, 108), (387, 101), (214, 101), (202, 104), (166, 104), (163, 116), (151, 116), (150, 99), (128, 99)], deck, stone)
        ring = lambda r, y: [h.at(x+r*math.cos(i*math.tau/16), y, -111+r*math.sin(i*math.tau/16)) for i in range(16)]
        h.m.loft([ring(99, 128), ring(83, 128), ring(83, 150)], stone, caps=False, flat=True); h.m.face(ring(83, 150), deck, True)
        for i in range(10): merlon(h, x, -111, 36*i, 98, 13, (whole, broken, whole, low, whole, whole, broken, whole, whole, broken)[(i+4*first) % 10], 152, stone)
        h.solid(x-90, x+90, 128, -200, -20)
    # Curtain wall between the towers, with an open passage behind a scalloped stone arch.
    F, I, B, N, J = -160, -125, 261, -45, -101
    side = [(284, 308, 650, 960, -22, 0), (308, 331, 650, 960, -46, 0), (337, 360, 735, 960, -75, 0), (360, 384, 735, 960, -98, 0)]; other = [(640, 662, 650, 960, 45, 0), (662, 686, 650, 960, 22, 0), (586, 612, 735, 960, 97, 0), (612, 637, 735, 960, 72, 0)]
    facade(h, 'front', 240, 383, 248, h.g, F, side+[(346, 362, 322, 500, -16, 0), (362, 383, 322, 384, 0, 72), (362, 383, 446, 500, 0, -52)])
    facade(h, 'front', 587, 722, 248, h.g, F, other+[(607, 623, 322, 500, -277, 0), (623, 641, 322, 500, -293, 0), (587, 607, 322, 384, 0, 72), (587, 607, 446, 500, 0, -52)])
    facade(h, 'front', 383, 587, 248, 603, F, [(383, 431, 322, 384, 0, 72), (383, 431, 446, 500, 0, -52), (431, 447, 322, 500, -101, 0), (447, 518, 322, 384, 0, 72), (447, 518, 446, 500, 0, -52), (518, 534, 322, 500, -188, 0), (534, 587, 322, 384, 0, 72), (534, 587, 446, 500, 0, -52)])
    half = [(383, 736), (381, 703), (397, 677), (408, 656), (423, 651), (432, 633), (455, 630), (464, 615), (485, 604)]; hole = half+[(970-x, y) for x, y in half[-2::-1]]
    h.push([(329, 736), (329, 555), (642, 555), (642, 736)]+hole[::-1], F-12, I, back='front', sides=block, top=h.swatch(990, 181, 1303, 228, 'top'), under=block)
    for a, b, y, z in ((380, 590, 600, 727), (383, 401, 727, h.g), (564, 587, 727, h.g)): put(h, [(a, z, I), (b, z, I), (b, y, I), (a, y, I)], h.front, (0, -1, 0))
    for x, o in ((383, 1), (587, -1)): put(h, [(x, h.g, F), (x, h.g, I), (x, 735, I), (x, 735, F)], block, (o, 0, 0)); put(h, [(x, 735, F), (x, 735, I), (x, 603, I), (x, 603, F)], block, (o, 0, 0))
    for x, o in ((401, 1), (564, -1)):
        tiled_over(h, [(x, h.g, I), (x, h.g, B), (x, 727, B), (x, 727, I)], 2, 3, block, (o, 0, 0))
        leaf = lambda q, n, x=x, o=o: h.A.face('front', [((484 if o > 0 else 486)-o*(p.y/h.s-I-4), h.g-p.z/h.s+(727-735)*0) for p in q])   # the two doors stand open against the walls
        h.box(*sorted((x, x+5*o)), 737, h.g, I+4, I+84, pale, None, leaf)
    tiled_over(h, [(401, 727, I), (564, 727, I), (564, 727, B), (401, 727, B)], 2, 4, plaster, (0, 0, -1))
    for x, o in ((240, -1), (722, 1)): put(h, [(x, h.g, F), (x, h.g, J), (x, 246, J), (x, 246, F)], h.dark, (o, 0, 0))
    put(h, [(383, 603, F), (587, 603, F), (587, 603, I), (383, 603, I)], coping, (0, 0, -1))
    # One run of paving, with continuous joints through the wider entry.
    def passage(q, n):
        if n.z < .5: return block(q, n)
        return h.A.face('top', [(982+(p.y/h.s-F)*.76, 171+(h.cx+p.x/h.s-484)*.76) for p in q])
    for a, b, d, e in ((383, 587, F, I), (401, 564, I, B)):
        h.box(a, b, h.g-.4, h.g+4, d, e, passage)
    for a, b, d, e in ((240, 402, F, N), (563, 722, F, N), (62, 401, N, B), (564, 899, N, B)): z = h.g+.7; put(h, [(a, z, d), (b, z, d), (b, z, e), (a, z, e)], h.dark, (0, 0, -1))   # closed below the ground
    # Columns beside the arch.
    for x, c in ((307, 307), (663, 663)):
        column(h, x, F-17, [(650, 21), (658, 21), (672, 17), (683, 15), (692, 13), (780, 17), (805, 16), (816, 20), (830, 15), (843, 21), (852, 20)], 8, c)
        for y, z, w in ((850, 886, 21), (884, 907, 24), (905, h.g, 27)): h.box(x-w, x+w, y, z, F-17-w, F, stone, h.front)
    for x in (356, 616):
        column(h, x, F-22, [(736, 19), (746, 19), (764, 15), (772, 14), (845, 16), (860, 13), (876, 18), (889, 14), (902, 19), (908, 19)], 8, x); h.box(x-23, x+23, 906, h.g, F-44, F, stone, h.front)
    # Broken battlement over a cornice on corbels.
    crest = [(240, 252), (240, 166), (275, 167), (303, 170), (304, 204), (319, 217), (336, 214), (338, 183), (364, 183), (367, 176), (390, 173), (400, 180), (415, 167), (430, 160), (447, 163), (457, 173), (472, 167), (489, 158), (510, 171), (526, 183), (529, 201), (547, 209), (566, 219), (590, 224), (606, 214), (613, 189), (627, 177), (648, 168), (671, 173), (690, 167), (722, 167), (722, 252)]
    h.push(crest, F, F+26, back='front', sides=rubble, top=rubble, under=stone)
    h.box(258, 706, 251, 267, F-15, F, sill, h.front)
    for x in (269, 298, 327, 389, 423, 455, 485, 516, 547, 581, 614, 643, 673): wedge(h, x, F, (0, -1), 266, 290, 11, 13, h.front)
    for a, b, y, z in ((258, 338, 506, 521), (632, 706, 506, 521), (250, 328, 615, 630), (643, 712, 615, 630)): h.box(a, b, y, z, F-8, F, stone, h.front)
    # Wrap the balcony mouldings around both ends at the same scale.
    def moulding(q, n):
        return h.A.face('front', [(417+p.y/h.s-F, h.g-p.z/h.s) for p in q])
    h.box(345, 625, 290, 309, F-40, F, lambda q, n: balcony(q) if n.z > .5 else stone(q, n), h.front, moulding)
    h.section(329, 641, [(F, 305), (F-40, 305), (F-62, 311), (F-62, 319), (F-52, 325), (F, 325)], lambda q, n: balcony(q) if n.z > .5 else h.front(q) if n.y < -.3 else coping(q, n), moulding)
    for x in (354, 439, 526, 616):
        column(h, x, F-48, [(323, 7.5), (382, 7.5), (384, 11), (389, 10), (397, 7), (484, 7.5), (486, 9), (498, 9)], sample=x)
        h.section(x-11, x+11, [(F-56, 514), (F, 514), (F, 555), (F-12, 553), (F-26, 535), (F-48, 527)], h.front, stone)
    for a, b in ((361, 432), (446, 519), (533, 609)):
        h.push([(a, 323)]+arch(a, b, 382, 346)+[(b, 323)], F-52, F-44, back='front', sides=stone, top=stone, under=stone); h.box(a, b, 447, 498, F-52, F-45, stone, h.front, None, h.front)
    for x in (354, 616):
        h.box(x-4, x+4, 447, 498, F-41, F, stone, None, lambda q, n: h.A.face('front', [(364+(p.y/h.s-F+41), h.g-p.z/h.s) for p in q])); h.box(x-5, x+5, 323, 345, F-41, F, stone)
    h.box(338, 632, 497, 515, F-60, F, h.swatch(1006, 238, 1300, 294, 'top'), h.front, moulding)
    # Body behind the towers: a terrace, and the ruined part that steps down to the back as rubble.
    # The side returns finish inside the drums. Carry each cornice round to
    # the same joint, instead of leaving a strip of plain plaster in front.
    L, R = 62, 899
    crown = [(J, 158), (32, 158), (36, 178), (52, 190), (58, 203), (80, 208), (93, 213), (120, 215), (122, 248), (131, 257), (149, 263), (170, 266), (188, 278), (217, 280), (219, 298), (238, 306), (251, 330), (253, 357), (B, 392)]
    ruin = [(J, 158), (16, 168), (33, 184), (55, 212), (106, 218), (109, 251), (131, 265), (143, 281), (198, 287), (203, 309), (224, 320), (241, 354), (253, 388), (B, 392)]   # the left wall steps down as the left picture shows it
    for q in ([(240, 246, F+26), (722, 246, F+26), (722, 246, N), (240, 246, N)], [(L, 246, N), (R, 246, N), (R, 246, 122), (L, 246, 122)]): put(h, q, top, (0, 0, 1))
    # The upper storey ends in an upright wall with three windows. Behind it lies a terrace between the ruined side walls.
    put(h, [(L, 392, 122), (R, 392, 122), (R, 246, 122), (L, 246, 122)], h.back, (0, 1, 0)); put(h, [(L, 392, 122), (R, 392, 122), (R, 392, B), (L, 392, B)], top, (0, 0, 1))
    # The upper roof lip covers the sills of the three rear loopholes.
    h.box(L+27, R-27, 246, 253, 122, 132, lambda q, n: top(q, n) if n.z > .5 else h.back(q) if n.y > .5 else coping(q, n))
    def slit(l, r, y, z, at, o):   # loophole in a pointed stone frame with a sill. at: depth of the back wall or column of a side wall
        spot = (lambda u, v: (u, v, at+5)) if o == 0 else (lambda u, v: (at+5*o, v, u)); paint = (lambda q, n: h.back(q)) if o == 0 else (lambda q, n: h.side(q, n)); out = (0, 1, 0) if o == 0 else (o, 0, 0)
        pane(h, [spot(*p) for p in ((l+2, z-7), (l+2, y+12), ((l+r)/2, y), (r-2, y+12), (r-2, z-7))], (0, -5.5) if o == 0 else (-5.5*o, 0), paint, stone, out, False, (0,))
        h.box(l-1, r+1, z-7, z, at-1, at+8, stone, None, None, paint) if o == 0 else h.box(*sorted((at-o, at+8*o)), z-7, z, l-1, r+1, stone, None, paint)
    for x in (207, 461, 712):
        slit(935-x, 961-x, 304, 361, 122, 0); slit(935-x, 961-x, 482, 546, B, 0)
        if x != 461: slit(936-x, 961-x, 691, 736, B, 0)
    (_, _, e, _), (_, _, f, d) = h.far[1], h.far[2]; k = (e-h.far[1][0])/(d-f); there = lambda c: f+(e-c)/k   # column of the left picture to depth
    for y, z, a, c in ((296, 354, 1310, 1156), (484, 546, 1310, 1148), (711, 773, 1310, 1154)): slit(a-1210, a-1184, y, z, R, 1); slit(there(c+25), there(c), y+1, z+1, L, -1)
    def broken_edge(q, n):
        if n.y > .6: return h.back(q)
        if n.z > .5 and max(p.y for p in q)-min(p.y for p in q) > 80*h.s:
            return h.A.face('top', [(1050+p.y/h.s, 68+(p.x-min(v.x for v in q))/h.s) for p in q])
        return rubble(q, n)
    for x, o in ((L, -1), (R, 1)):
        a, b = sorted((x, x-28*o))
        h.section(a, b, (crown if o > 0 else ruin)+[(J, 392)], broken_edge, lambda q, n: h.side(q, n))
        put(h, [(x, h.g, J), (x, 392, J), (x, 392, B), (x, h.g, B)], h.side, (o, 0, 0))
        for y, z, w, e, m in ((392, 419, 7, 7, stone), (615, 645, 7, 7, stone), (878, h.g, 13, 16, block)): h.box(*sorted((x, x+w*o)), y, z, J, B+e, sill if m == stone else block, block, h.side)
        e, f = (L, 240) if o < 0 else (722, R)
        put(h, [(e, h.g, J), (f, h.g, J), (f, 246, J), (e, 246, J)], h.front, (0, -1, 0))
        put(h, [(e, 246, J), (f, 246, J), (f, 246, N), (e, 246, N)], top, (0, 0, 1))
        put(h, [(e, h.g, J), (f, h.g, J), (f, h.g, N), (e, h.g, N)], h.dark, (0, 0, -1))
        e, f = (L, 401) if o < 0 else (564, R); rear_wall(h, e, f, 392, h.g, B, 1, 4, 258); e, f = (L, 366) if o < 0 else (625, R); h.box(e, f, 878, h.g, B-1, B+16, block, None, None, lambda q, n: h.back(q))
        leaf = lambda q, n, o=o: h.A.face('back', [((468+o*2)+o*(B-4-p.y/h.s), h.g-p.z/h.s) for p in q]); x = 401 if o < 0 else 564; h.box(*sorted((x, x-5*o)), 739, h.g, B-86, B-4, pale, None, leaf)   # both leaves of the back door stand open too
    rear_wall(h, 401, 564, 392, 727, B, 1, 30, 193); aside = lambda q, n: h.back([p+V((14*h.s, 0, 0)) for p in q])
    h.box(364, 402, 735, h.g, B-1, B+18, block, None, block, lambda q, n: h.back(q)); h.box(563, 579, 735, h.g, B-1, B+18, block, None, block, aside); h.box(578, 626, 735, h.g, B-1, B+18, block, None, block, lambda q, n: h.back(q)); h.box(360, 630, 719, 737, B-1, B+21, sill, None, None, lambda q, n: h.back(q))
    for y, z in ((392, 419), (615, 645)): h.box(L, R, y, z, B-1, B+6, lambda q, n: top(q, n) if n.z > .5 else h.dark(q, n)); rear_wall(h, L, R, y, z, B+6.4, 3, 4, 258)
    for a, b in ((L, 401), (564, R)): h.solid(a, b, 246, N, 120); h.solid(a, b, 392, 120, B)
    for a, b in ((240, 401), (564, 722)): h.solid(a, b, 246, F, N)
    h.solid(401, 564, 246, F, 120, 727); h.solid(401, 564, 392, 120, B, 727); h.solid(338, 632, 497, F-60, F, 515)
    return h

def city_gate():
    h = Hull('CityGate', 'city_gate', 'city_gate', 24, wall=1054, size=2048)
    stone, dark = h.swatch(275, 431, 700, 450), h.swatch(345, 407, 418, 419); block = h.swatch(1150, 942, 1350, 985, 'side'); X0, X1, D0, D1 = 91, 883, 3, 368; body = (X0, X1, D0, D1); foils = ((0, 0), (.08, .42), (.24, .78), (.5, 1))
    P = ((91, 203), (338, 487), (636, 771)) if h.far else ((91, 210), (338, 487), (636, 764))   # left end and middle of the three fields of the back
    def behind(q, n=None):
        """Without a back picture the back wears the side view three times, each time round its window."""
        if h.far: return h.back(q)
        m = sum(h.cx+p.x/h.s for p in q)/len(q); c = [c for a, c in P if a <= m][-1] if m >= 91 else 210; return h.A.face('side', [(min(1424, max(1056, 1246-(h.cx+p.x/h.s-c)*(1 if c < 700 else -1))), h.g-p.z/h.s) for p in q])
    skin = ledge(h, (134, 142), dark, behind)
    # Walls. Behind balcony and columns clean stone, shutters and plaster go on.
    hall = h.swatch(1066, 460, 1082, 610, 'side'); gone = [(318, 655, 180, 364, hall)]
    for a, b in ((343, 426), (444, 526), (549, 631)): gone += [(a, b, 222, 250, 0, 0), (a, a+26, 222, 250, 24, 0), (b-26, b, 222, 250, -24, 0), (a, b, 250, 309, 0, 0), (a, a+8, 250, 309, 9, 0), (b-8, b, 250, 309, -9, 0), (a, b, 309, 364, 0, -56), (a, a+8, 309, 364, 9, -56), (b-8, b, 309, 364, -9, -56)]
    facade(h, 'front', X0, X1, 179, 465, D0, gone)
    facade(h, 'front', X0, 300, 465, 957.4, D0, [(256, 300, 676, 958, across(h, 256, 60))]); facade(h, 'front', 674, X1, 465, 957.4, D0, [(674, 718, 676, 958, across(h, 674, 60))])
    for x, o in ((X0, -1), (X1, 1)): put(h, [(x, 934.4, D0), (x, 934.4, D1), (x, 179, D1), (x, 179, D0)], h.side, (o, 0, 0))
    for a, b, y, z in ((X0, 338, 179, 466), (338, 636, 179, 466), (636, X1, 179, 466), (X0, 281.5, 466, 700), (692.5, X1, 466, 700), (X0, 338, 700, 934.4), (636, X1, 700, 934.4)): put(h, [(a, z, D1), (b, z, D1), (b, y, D1), (a, y, D1)], behind, (0, 1, 0))
    put(h, [(300, 465, D0), (674, 465, D0), (674, 465, 14), (300, 465, 14)], dark, (0, 0, -1))
    for x, o in ((300, 1), (674, -1)): put(h, [(x, 958, D0), (x, 958, 14), (x, 465, 14), (x, 465, D0)], dark, (o, 0, 0))
    girth(h, body, [(180, 0), (179, 3), (171, 3), (170, 1), (150, 1), (148, 12), (145, 19), (133, 19)], skin)
    coping_ring(h, body, 133, 19, 14, (1010, 918, 1292, 951))
    girth(h, body, [(420, 0), (419, 4), (404, 4), (402, 8), (388, 8), (387, 0)], skin)
    for a, b, l in ((X0, 337.5, 1), (636.5, X1, 0)): girth(h, (a, b, D0, D1), [(675, 0), (674, 4), (659, 4), (657, 8), (643, 8), (642, 0)], skin, l=l, r=1-l)
    # Pilasters on the four corners, brackets under the cornice, base.
    for a, b in ((91, 121), (853, 883)):
        for c, d in ((0, 36), (345, 371)):
            h.box(a, b, 175, 936, c, d, stone, h.front, h.side, behind)
            for y, z in ((180, 204), (372, 389), (419, 438), (626, 644), (673, 701), (911, 936)): h.box(a-3, b+(8 if a == 91 and y == 180 else 3), y, z, c-3, d+3, stone, h.front, h.side, behind)
    for x in (138, 181, 225, 269, 705, 749, 793, 836): wedge(h, x, D0-1, (0, -1), 149, 171, 12, 11, h.front)
    for x in range(135, 850, 44): wedge(h, x, D1+1, (0, 1), 149, 171, 12, 11, h.back if h.far else stone)
    for d in (52, 90, 128, 163, 206, 241, 278, 321):
        for x, o in ((X0, -1), (X1, 1)): wedge(h, x+o, d, (o, 0), 149, 171, 12, 11, lambda q, n: h.side(q, n) if abs(n.x) > .5 else stone(q, n))
    for a, b, c, d in ((83, 135, 135, 337), (839, 889, 637, 839)):
        h.box(a, b, 934, h.g, -5, 50, block, h.front, h.side); h.box(c, d, 957, h.g, -3, 50, block, h.front)
        a, b = (83, 338) if a == 83 else (636, 889); put(h, [(a, h.g, 50), (b, h.g, 50), (b, h.g, 377), (a, h.g, 377)], h.dark, (0, 0, -1)); put(h, [(a, h.g, 377), (b, h.g, 377), (b, 934, 377), (a, 934, 377)], behind, (0, 1, 0)); tiled_over(h, [(a, 934, 377), (b, 934, 377), (b, 934, D1), (a, 934, D1)], 2, 1, block, (0, 0, 1))
        x, o = (a, -1) if a == 83 else (b, 1); put(h, [(x, h.g, 50), (x, h.g, 377), (x, 934, 377), (x, 934, 50)], h.side, (o, 0, 0)); k = X0 if o < 0 else X1; put(h, [(x, 934, 50), (x, 934, 377), (k, 934, 377), (k, 934, 50)], block, (0, 0, 1))
    # Windows, and the two side doors with a carved field above them.
    for rows in ((190, 250, 199, 357), (441, 500, 456, 614)):
        for l, r in ((149, 257), (717, 825)): casement(h, lambda u, y: (u, y, D0-5), l, r, *rows, h.front, stone, (0, 5), (0, -1, 0), lambda a, b, y, z: h.box(a, b, y, z, D0-12, D0, stone, h.front), foils)
    for rows in ((190, 250, 199, 357), (441, 500, 456, 614), (714, 775, 728, 888)):
        for a, c in P:
            if a == 338 and rows[0] > 190 or h.far and rows[0] > 700: continue
            casement(h, lambda u, y: (u, y, D1+5), c-54, c+54, *rows, behind, stone, (0, -5), (0, 1, 0), lambda a, b, y, z: h.box(a, b, y, z, D1, D1+12, stone, None, None, behind), foils)
        for x, o in ((X0, -1), (X1, 1)): casement(h, lambda u, y: (x+5*o, y, u), *((131, 238) if h.far and o < 0 else (140, 245)), *rows, h.side, stone, (-5*o, 0), (o, 0, 0), lambda a, b, y, z: h.box(*sorted((x, x+12*o)), y, z, a, b, stone, None, h.side), foils)
    for l, r in ((148, 250), (724, 826)): casement(h, lambda u, y: (u, y, D0-5), l, r, 695, 806, 759, 957.5, h.front, stone, (0, 5), (0, -1, 0), None, foils); h.box(l+15, r-13, 703, 750, D0-9, D0-5, stone, h.front)
    # Balcony: moulded roof, four columns, three arches, lattice rails, scrolled brackets.
    cover = aim(h, 990, 903, 1310, 963, 303, 671, -75, 3); inside = lambda q, n: h.side(q)
    def deck(q, n): return cover(q) if n.z > .3 else (dark if n.z < -.75 else h.front if n.y < -.5 else h.side)(q, n)
    h.m.loft([[h.at(x, y, d) for x, d in ((a, c), (b, c), (b, D0), (a, D0))] for y, a, b, c in ((194, 318, 655, -60), (190, 304, 669, -73), (182, 303, 671, -75), (176, 318, 655, -62), (161, 318, 655, -62))], deck, True, flat=True)
    h.box(314, 658, 363, 377, -67, D0, stone, h.front, h.side); h.box(319, 653, 376, 384, -61, D0, stone, h.front, h.side)
    for x in (338, 435, 536, 634): h.section(x-11, x+11, [(D0, 383), (-55, 383), (-54, 397), (-42, 405), (-30, 415), (-8, 420), (D0, 420)], h.front, stone)
    for x in (330, 435, 537, 642): column(h, x, -49, [(249, 11.5), (262, 9.5), (270, 8), (343, 8.6), (349, 10.5), (364, 10.5)], 6, x, caps=False)
    A = ((343, 426), (444, 526), (549, 631)); pane(h, [(x, y, -58) for x, y in [(318, 250)]+[p for a, b in A for p in arch(a, b, 250, 205)]+[(655, 250), (655, 192), (318, 192)]], (0, 16), h.front, stone, (0, -1, 0))
    for x, s in ((318, -1), (655, 1)):
        pane(h, [(x, y, d) for d, y in [(-42, 250)]+arch(-39, -1, 250, 219, foils)+[(D0, 250), (D0, 192), (-42, 192)]], (-12*s, 0), h.side, stone, (s, 0, 0)); h.box(*sorted((x-2*s, x-10*s)), 311, 364, -43, D0, stone, None, inside)
    for a, b in ((336, 429), (441, 531), (543, 636)): h.box(a, b, 311, 364, -54, -45, stone, h.front, None, h.front)
    # Portal: hood on two long scrolls, which stand on the great columns, and the carved field with the outer arch.
    hood = aim(h, 991, 903, 1309, 962, 270, 703, -69, D0)
    h.box(270, 703, 429, 452, -69, D0, lambda q, n: hood(q) if n.z > .5 else stone(q, n), h.front, h.side); h.box(277, 697, 451, 466, -62, D0, stone, h.front, h.side)
    for a, b in ((281, 307), (667, 693)): h.section(a, b, [(D0, 465), (-56, 465), (-54, 492), (-43, 508), (-32, 524), (-27, 565), (-26, 681), (D0, 681)], h.front, h.side)
    outer = [(334, 680), (330, 670), (340, 630), (352, 622), (358, 595), (374, 582), (384, 565), (411, 552), (420, 535), (450, 521), (470, 513), (487, 500)]; outer += [(974-x, y) for x, y in outer[-2::-1]]
    inner = [(343, 688), (345, 660), (360, 633), (361, 618), (375, 603), (389, 583), (419, 573), (429, 557), (456, 548), (475, 540), (487, 529)]; inner += [(974-x, y) for x, y in inner[-2::-1]]
    pane(h, [(307, 680, -8), (307, 465, -8), (667, 465, -8), (667, 680, -8)]+[(x, y, -8) for x, y in outer[::-1]], (0, 22), h.front, h.swatch(1066, 460, 1082, 610, 'side'), (0, -1, 0), False)
    # Passage: inner arch, jambs of stone blocks, the same arch on the back in its carved field.
    hole = [(338, h.g), (338, 700)]+inner+[(636, 700), (636, h.g)]
    put(h, [(300, h.g, 14), (300, 465, 14), (674, 465, 14), (674, h.g, 14)]+[(x, y, 14) for x, y in hole[::-1]], h.front, (0, -1, 0))
    for (a, y), (b, z) in zip(hole, hole[1:]):
        mid = h.at(487, 760, 0)-(h.at(a, y, 0)+h.at(b, z, 0))/2
        if abs(z-y) < 200: tiled_over(h, [(a, y, 14), (a, y, D1+12), (b, z, D1+12), (b, z, 14)], 3, 1, block, mid)
        else:
            for t, u, d, n in ((h.g, 934, 377, 1), (934, 700, D1, 5)): tiled_over(h, [(a, t, 14), (a, t, d), (a, u, d), (a, u, 14)], 2, n, block, mid)
    pane(h, [(281, 700, D1+12), (281, 465, D1+12), (693, 465, D1+12), (693, 700, D1+12)]+[(x, y, D1+12) for x, y in hole[-2:0:-1]], (0, -12), behind if h.far else h.front, stone, (0, 1, 0), False); h.box(270, 703, 429, 452, D1, D1+20, lambda q, n: aim(h, 1010, 922, 1292, 941, 270, 703, D1, D1+20)(q) if n.z > .5 else stone(q, n), None, None, behind); h.box(277, 697, 451, 466, D1, D1+16, stone, None, None, behind)
    if h.far:   # the back has no doors: half columns beside the arch, and a framed field with a carved flower on each side
        for x in (298, 676):
            column(h, x, D1-10, [(701.5, 27), (716, 21), (731, 23), (739, 19), (790, 21), (833, 24), (846, 19), (863, 25), (878, 21), (902, 26)], 10, x, caps=False)
            for w, y, z, e in ((31, 680, 702, 17), (29, 901, 950, 17), (31, 949, 959, 19), (35.5, 958, h.g, 22)): h.box(x-w, min(x+w, 700), y, z, D1-38, D1+e, stone, None, None, behind)
        for l, r in ((145, 251), (722, 829)):
            for a, b, y, z in ((l, r, 697, 706), (l, r, 745, 753), (l, r, 919, 928), (l, l+8, 706, 919), (r-8, r, 706, 919)): h.box(a, b, y, z, D1-2, D1+5, stone, None, None, behind)
            h.box(l+8, r-8, 706, 745, D1-2, D1+3, stone, None, None, behind)
    for x in (299, 675):
        column(h, x, -5, [(701.5, 27), (716, 21), (722, 20), (731, 23), (739, 19), (790, 21), (833, 24), (846, 19), (850, 21), (863, 25), (878, 21), (888, 25), (902, 26)], 10, x, caps=False)
        for w, y, z in ((31, 680, 702), (29, 901, 950), (31, 949, 959), (35.5, 958, h.g)): h.box(x-w, x+w, y, z, -5-w, 16, stone, h.front, lambda q, n, x=x: h.A.face('front', [(x+min(24, max(-24, p.y/h.s+5)), h.g-p.z/h.s) for p in q]))
        h.solid(x-35, x+35, 680, -40, 3)
    # Terrace: stone floor with its hatch, lattice parapet, posts with balls.
    floor = aim(h, 837, 620, 1468, 861, 113, 858, 21, 350); put(h, [(113, 122, 20), (859, 122, 20), (859, 122, 351), (113, 122, 351)], floor, (0, 0, 1)); h.box(160, 231, 115, 122.5, 229, 317, lambda q, n: floor(q) if n.z > .5 else h.swatch(884, 651, 930, 656, 'top')(q, n))
    rail = lambda q, n: ledge(h, (64, 69), dark, behind)(q, n) if abs(n.z) > .5 else behind(q) if n.y > .5 else h.front(q) if n.y < -.5 else h.side(q, n)
    for a, b, c, d in ((107, 866, 10, 20), (107, 866, 351, 361), (103, 113, 15, 356), (859, 870, 15, 356)): h.box(a, b, 62, 133.4, c, d, rail)
    for x in (107.5, 304.5, 666, 864):
        for d in (15, 356): column(h, x, d, [(54, 14.5), (61, 14.5), (62, 13), (119, 13), (120, 16), (134, 16)], 4, x); column(h, x, d, [(32, 1), (35, 6), (41, 8.5), (47, 6), (50, 5), (55, 10)], 7, x, caps=False)
    for a, b in ((88, 341), (632, 886)): h.solid(a, b, 506, 0, 368)
    h.solid(88, 886, 133, 0, 368, 506); h.solid(314, 658, 161, -67, 0, 384); h.solid(270, 703, 429, -69, 0, 466)
    return h

def ladder(h, left, right, top, foot, start, end, width, count, wood):
    for x in (left, right):
        h.timber((x, top, start), (x, foot, end), width, wood)
    for i in range(count):
        t = (i+.7)/count
        y, d = top+(foot-top)*t, start+(end-start)*t
        h.timber((left, y, d), (right, y, d), width*.7, wood)

def wall(h, a, b, top, foot, depth, posts, paint, side=None):
    # Split the front where a post obscures it. Continue the nearby wall behind it.
    h.box(a, b, top, foot, 0, depth, paint, paint, side or h.side, h.back)
    last = a
    for l, r in posts+[(b, b)]:
        if l > last: h.cover(last, l, top, foot, h.front, -.4)
        last = r
    h.solid(a, b, top, 0, depth, foot)

def lake_house():
    h = Hull('LakeHouse', 'lake_house', 'lake_house', 7.4, wall=1140)
    wood, plank = h.swatch(87, 670, 112, 772), h.swatch(502, 627, 800, 643)
    gable(h, (31, 846, 214, 167), (31, 846, 346, -115), (31, 846, 334, 366), 14, (aim(h, 848, 734, 1459, 909, 31, 846, -115, 167), aim(h, 848, 547, 1455, 708, 31, 846, 167, 366)), plank, 341, (212, 362, 331), 4, inset=6)
    ridge = aim(h, 866, 707, 1438, 733, 43, 834, 155, 179)
    def clay(q, n):
        if abs(n.x) > .9: return h.side(q, n)
        if n.z > .4: return ridge(q)
        return h.A.face('front', [(124+(h.cx+p.x/h.s-43)*.79, h.g-p.z/h.s) for p in q])
    h.m.tube([h.at(x, 214, 167) for x in (43, 834)], 11*h.s, 6, clay)
    for x, sample in ((43, 112), (834, 767)):
        end = moved(h, sample-x)
        h.box(x-11, x+11, 207, 226, 156, 178, end, end, h.side)
        column(h, x, 167, [(190, 5), (199, 12), (209, 8)], 6, sample)
    for x in (54, 823):
        for y, d in ((353, -100), (343, 352)): h.bar((x, 236, 167), (x, y+6, d), 12, wood)
    for y, d in ((282, 56), (229, 167), (292, 273), (319, 318)): h.box(54, 823, y, y+20, d-7, d+7, wood)
    # Walls of painted boards. Behind posts, rails and baskets the boards of the side view go on.
    # Continue the boards behind the brackets from the neighbouring bay.
    def boards(q, n):
        return h.A.face('back', [(h.cx+p.x/h.s, h.g-p.z/h.s+230) for p in q])
    def corner(q, n):
        return h.A.face('front', [(141+(h.cx+p.x/h.s-104)*.47 if p.x < 0 else 717+(h.cx+p.x/h.s-724)*.47, h.g-p.z/h.s) for p in q])
    lower = lambda q, n: h.A.face('back', [(h.cx+p.x/h.s, 534+(h.g-p.z/h.s-518)*.81) for p in q])
    clean = [(104, 775, 305, 367, boards), (104, 151, 367, 412, corner), (724, 775, 367, 412, corner),
             (104, 168, 412, 518, across(h, 104, 20)), (104, 354, 518, 624, lower), (527, 775, 518, 624, lower), (700, 775, 490, 518, across(h, 700, 232))]
    facade(h, 'front', 104, 775, 305, 624, 0, clean)
    for x in (104, 775): put(h, [(x, 624, 0), (x, 624, 325), (x, 321, 325), (x, 228, 167), (x, 304, 0)], h.side, (x-439, 0, 0))
    rear_wall(h, 104, 775, 321, 624, 325, 2, 14, 311)
    for a, b, y, z, o in ((167, 286, 385, 395, 6), (169, 291, 497, 511, 8), (594, 713, 385, 395, 6), (588, 712, 497, 511, 8), (349, 531, 376, 391, 7)): h.box(a, b, y, z, -o, 1, wood, h.front)
    for a, b, y, z in ((355, 371, 390, 624), (512, 526, 390, 624)): h.box(a, b, y, z, -5, 1, wood, h.front)
    for x, o in ((104, -1), (775, 1)):
        for c, d, y, z in ((102, 222, 386, 397), (97, 227, 503, 514)): h.box(*sorted((x, x+7*o)), y, z, c, d, wood, None, h.side)
    for a, b in ((183, 324), (552, 688)): h.box(a, b, 505, 517, 324, 333, wood, None, None, h.back); h.box(a+4, b-4, 387, 398, 324, 330, wood, None, None, h.back)
    # Deck on piles with braces both ways, each pile in its own paint.
    plinth(h, 66, 808, 622, 646, -117, 333, h.front, h.side, plank, 2, 5, (104, 775, 0, 325), 6)
    xs, ds = (100, 302, 579, 773), (-86, 105, 295)
    for x in xs:
        for d in ds: column(h, x, d, [(644, 17), (h.g, 17)], sample=x, caps=False); h.m.face([h.at(x+a, h.g, d+b) for a, b in ((-17, -17), (-17, 17), (17, 17), (17, -17))], h.dark, True)
        for d in (ds[0], ds[2]): h.solid(x-16, x+16, 647, d-16, d+16)
    for d in (ds[0], ds[2]):
        for x, o in ((100, 1), (302, -1), (302, 1), (579, -1), (579, 1), (773, -1)): h.bar((x+10*o, 706, d), (x+72*o, 642, d), 11, wood)
    for x in (100, 773):
        for d, o in ((-86, 1), (105, -1), (105, 1), (295, -1)): h.bar((x, 706, d+10*o), (x, 642, d+72*o), 11, wood)
    # Porch: posts with carved brackets, rails with crossed bars, the net and the baskets.
    h.box(58, 818, 346, 360, -76, -60, wood, h.front)
    for x, o in ((86, 1), (787, -1)):
        column(h, x, -68, [(350, 10), (404, 10), (406, 12), (414, 12), (416, 10), (622, 10)], sample=x); h.box(x-7, x+7, 362, 378, -68, 2, wood)
        a = [(x+o*p, y) for p, y in ((8, 358), (54, 358), (44, 372), (28, 382), (24, 398), (8, 406))]; h.push(a, -71, -65, back='front', sides=wood, top=wood, under=wood)
        h.section(x-3, x+3, [(-60, 376), (-24, 376), (-33, 388), (-44, 398), (-50, 414), (-60, 420)], wood, wood)
    for x in (82, 338, 548, 657, 792):
        for d in ((-98, 4) if x in (82, 792) else (-98,)): column(h, x, d, [(527, 11), (538, 9), (622, 9)], sample=x)
    for a, b in ((82, 210), (210, 338), (548, 657), (657, 792)): cross(h, (a, -98), (b, -98), 541, 613, 10, wood)
    h.bar((722, 545, -98), (722, 620, -98), 9, wood)
    for x in (82, 792): cross(h, (x, -98), (x, 4), 541, 613, 10, wood)
    # The net is open between cords. The top turns over the handrail and
    # the bottom gathers around two cork floats in front of the deck edge.
    twine, rope = h.dot(214, 563), h.dot(154, 546)
    def knot(i, j):
        u, v = i/6, j/4
        sag = 4*u*(1-u)
        return h.at(228+(u-.5)*(103-17*v)+3*math.sin(i*3+v*4)*v, 538+v*(53+41*sag)+2*v*math.sin(i*4), -107-17*v-5*sag*v)
    def cord(path, r=1.15, paint=twine):
        h.m.tube(path, r*h.s, 3, paint, caps=False)
    for sign in (-1, 1):
        for k in range(-4, 11):
            points = [knot(k+sign*j, j) for j in range(5) if 0 <= k+sign*j <= 6]
            if len(points) > 1: cord(points)
    for j in (0, 4): cord([knot(i, j) for i in range(7)], 1.8, rope)
    for i in range(7):
        x = 228+(i-3)*103/6
        path = [h.at(x, 551, -90), h.at(x, 538, -92), knot(i, 0)]
        if i in (0, 6): path.extend(knot(i, j) for j in range(1, 5))
        cord(path, 1.6, rope)
    # A second loose line curves down from the ties across the mesh.
    cord([knot(i, 3.6*(1-((i-3)/3)**2))-V((0, 2*h.s, 0)) for i in range(7)], 1.4, rope)
    for i, sample in ((1, 203), (4, 242)):
        p = knot(i, 4)
        x, y, d = h.cx+p.x/h.s, h.g-p.z/h.s, p.y/h.s-1
        column(h, x, d, [(y-8, 3), (y, 8), (y+8, 3)], 6, sample, dy=(606 if i == 1 else 619)-y)
    cane, weave, box = h.swatch(118, 500, 168, 534), h.swatch(694, 508, 748, 536), h.swatch(692, 626, 800, 642)
    lath = lambda x, d, rings, paint, n=8: h.m.loft([[h.at(x+r*math.cos(t), y, d+r*math.sin(t)) for t in (math.tau*i/n for i in range(n))] for y, r in rings[::-1]], paint)
    lath(139, -45, [(537, 33), (621, 34)], cane); column(h, 139, -45, [(466, 4), (478, 11), (500, 24), (520, 31), (538, 33)], 8, 139, caps=False)
    lath(207, -45, [(521, 21), (621, 20)], cane)
    column(h, 720, -45, [(497, 19), (504, 19), (516, 29), (538, 34)], 8, 720, caps=False); lath(720, -45, [(537, 34), (585, 33), (621, 24)], weave); h.m.face([h.at(720+18*math.cos(i*math.tau/8), 500, -45+18*math.sin(i*math.tau/8)) for i in range(8)], h.dark, True)
    # Ladder.
    for x in (395, 485):
        h.timber((x, 612, -121), (x, h.g, -199), 15, wood)
    for y in (650, 686, 722, 758, 796): d = -121-78*(y-612)/(h.g-612); h.bar((390, y, d-7), (490, y, d-7), 13, wood)
    h.solid(76, 799, 346, 0, 320, 621); h.solid(66, 808, 621, -120, 332, 647)
    return h

def hip(h, eave, ridge, lip, paints, soffit, rows, tiles, radius=8, cells=(4, 3)):
    """Group 2. Hipped tile roof. eave: (left, right, front, back, row), ridge: (left, right, depth, row). paints from above for front, right, back, left.
    lip: rows of the edge under the tiles, rows: the picture rows it wears in front and side view, tiles: sample for the round tiles on ridge and hips."""
    x0, x1, d0, d1, y = eave; a, b, d, z = ridge; E = [(x0, y, d0), (x1, y, d0), (x1, y, d1), (x0, y, d1)]; A, B = (a, z, d), (b, z, d)
    for q, p in zip(([E[0], E[1], B, A], [E[1], E[2], B], [E[2], E[3], A, B], [E[3], E[0], A]), paints): put(h, q, p, (0, 0, 1))
    for i, o in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        p, q = E[i], E[(i+1) % 4]; put(h, [p, q, (q[0], y+lip, q[2]), (p[0], y+lip, p[2])], moved(h, 0, rows[i % 2]-y-lip, 'side' if i % 2 else 'front'), (*o, 0))
    tiled_over(h, [(p[0], y+lip, p[2]) for p in E], *cells, soffit, (0, 0, -1))
    for p, q in [(A, B)]+[(A if e[0] == x0 else B, e) for e in E]: h.m.tube([h.at(p[0], p[1]-1, p[2]), h.at(q[0], q[1]-1, q[2])], radius*h.s, 5, tiles)

def wedge(h, x, d, o, top, foot, wide, reach, paint):
    """Group 2. Bracket under an eave or a ledge: it stands on the wall at x, d and leans out along o = (x, depth)."""
    s, w = (o[1], o[0]), wide/2; p = lambda k, y, e: (x+s[0]*w*k+o[0]*e, y, d+s[1]*w*k+o[1]*e)
    put(h, [p(-1, top, reach), p(1, top, reach), p(1, foot, .25*reach), p(-1, foot, .25*reach)], paint, (*o, 0)); put(h, [p(-1, foot, .25*reach), p(1, foot, .25*reach), p(1, foot, 0), p(-1, foot, 0)], paint, (0, 0, -1))
    for k in (-1, 1): put(h, [p(k, top, 0), p(k, top, reach), p(k, foot, .25*reach), p(k, foot, 0)], paint, (s[0]*k, s[1]*k, 0))

def leaves(h, x, y, d, count, long, high, paint, droop=.05, turn=0):
    """Group 2. A plant of real leaves round one root. Each leaf is seen from both sides."""
    for i in range(count):
        t = math.tau*(i+turn)/count; k = (.7, 1, .85)[i % 3]; c, s = math.cos(t)*long*k, math.sin(t)*long*k; w = long*.2; u = high*(1.25-.45*k)
        a, m, e = (x, y, d), (x+.5*c, y-.8*u, d+.5*s), (x+c, y-u*(1-droop), d+s); l, r_ = (m[0]-math.sin(t)*w, m[1]+w*.3, m[2]+math.cos(t)*w), (m[0]+math.sin(t)*w, m[1]+w*.3, m[2]-math.cos(t)*w)
        for up in (1, -1):
            if up < 0: m = (m[0], m[1]+3, m[2])   # the lower side lies a little deeper, so both sides stay
            for q in ([a, r_, m], [a, m, l], [r_, e, m], [m, e, l]): put(h, q, paint, (-c*.2*up, -s*.2*up, up))

def arch(l, r, spring, top, foils=((0, 0), (.02, .35), (.16, .52), (.3, .8), (.5, 1))):
    """Group 2. Points of a scalloped arch from left to right: (column, row)."""
    half = [(f, spring+(top-spring)*g) for f, g in foils]; return [(l+(r-l)*f, y) for f, y in half]+[(r-(r-l)*f, y) for f, y in half[-2::-1]]

def watch_hut():
    h = Hull('WatchHut', 'watch_hut', 'watch_hut', 8.5, wall=1072)
    plank, wood = h.swatch(235, 492, 445, 504), h.swatch(270, 364, 438, 373); leaf = h.swatch(486, 713, 555, 724); fore, rear_, ends = aim(h, 805, 716, 1500, 900, 176, 858, -65, 111), aim(h, 805, 560, 1500, 716, 176, 858, 111, 289), aim(h, 805, 560, 1500, 871, 176, 858, -65, 289)
    side, tile = (lambda q, n: ends(q)), (lambda q, n: (fore if sum(p.y for p in q)/len(q) < 111*h.s else rear_)(q))
    hip(h, (178, 856, -63, 287, 205), (352, 698, 111, 99), 7, (fore, side, rear_, side), plank, (212, 212), tile, 9, (3, 3))
    # The top view places the finial on the ridge. Continue the neighbouring
    # four tile pitches underneath its square foot, without a second roof skin.
    x, y, sx, sy, l, t, *_ = h.A.at['top']
    i, j = round(x+(1118-l)*sx), round(y+(680-t)*sy)
    w, v, shift = round(69*sx), round(63*sy), round(113*sx)
    h.A.rgb[j:j+v, i:i+w] = h.A.rgb[j:j+v, i-shift:i-shift+w]
    for name, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25))):
        im = bpy.data.images[name]
        pixels = np.ones((h.A.size, h.A.size, 4), np.float32)
        pixels[:, :, :3] = rgb[::-1]
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        im.pack()
    column(h, 523, 111, [(37, 1), (48, 7), (57, 12), (66, 11), (74, 6)], 8, 523)
    column(h, 523, 111, [(73, 17), (83, 17)], sample=523)
    cap = h.swatch(499, 84, 546, 94)
    # A saddle underneath the foot follows both slopes of the roof.
    h.section(497, 549, [(85, 82), (137, 82), (137, 116), (111, 98), (85, 116)],
              lambda q, n: h.A.face('front', [(h.cx+p.x/h.s, 82+(h.g-p.z/h.s-82)*.42) for p in q]) if abs(n.y) > .8 else cap(q, n), cap)
    X, D = (254, 450, 594.5, 779), (13, 217)
    # Cabin: posts, boarded header, corner brackets, rails with lattice over boards. The door stays open to the ladder.
    for x in X:
        for d in D: w = 12 if x in (254, 779) else 8; column(h, x, d, [(210, w), (492, w)], sample=x, caps=False); h.solid(x-w, x+w, 211, d-w, d+w, 491)
    curl = [(0, 259), (46, 259), (39, 268), (26, 275), (20, 290), (7, 299), (0, 299)]; small = [(0, 259), (12, 259), (8, 270), (0, 275)]
    clean = [(a, b, 210, 230, dx, 0) for a, b, dx in ((324, 346, 24), (418, 440, -24), (505, 527, 24), (590, 608, 0), (659, 683, 26))]
    for d, o in ((6, -1), (224, 1)):
        facade(h, 'front', 266, 767, 210, 260, d, [(266, 767, 210, 260, lambda q, n: h.back(q))] if h.far and o > 0 else clean, (0, o, 0)); facade(h, 'front', 266, 767, 210, 260, d-14*o, clean, (0, -o, 0)); m = d+7 if o < 0 else d-7
        put(h, [(266, 260, m-7), (767, 260, m-7), (767, 260, m+7), (266, 260, m+7)], plank, (0, 0, -1))
        for x, s in ((266, 1), (442, -1), (602, 1), (767, -1)): h.push([(x+s*u, y) for u, y in curl], m-4, m+4, back='front', sides=wood, top=wood, under=wood)
        for x, s, m_ in ((458, 1, -192), (587, -1, 180)) if h.far and o > 0 else ():   # the back has whole brackets here, painted like those of the outer bays
            pane(h, [(x+s*u, y, m+4) for u, y in curl], (0, -8), moved(h, m_), wood, (0, 1, 0))
        for x, s in () if h.far and o > 0 else ((458, 1), (587, -1)): h.push([(x+s*u, y) for u, y in small], m-4, m+4, back='front', sides=wood, top=wood, under=wood)
        for a, b in ((266, 442), (602, 767)) if o < 0 else ((266, 442), (458, 587), (602, 767)):
            for e, k in ((m-5, -1), (m+5, 1)):
                if h.far and o > 0 and k > 0: put(h, [(a, 491, e), (b, 491, e), (b, 364.5, e), (a, 364.5, e)], h.back, (0, 1, 0))
                elif a != 458: put(h, [(a, 491, e), (b, 491, e), (b, 364.5, e), (a, 364.5, e)], h.front, (0, k, 0))
                elif k > 0: tiled_over(h, [(a, 491, e), (b, 491, e), (b, 364.5, e), (a, 364.5, e)], 1, 2, h.swatch(285, 437, 425, 489), (0, k, 0))
                else: facade(h, 'front', a, b, 364.5, 491, e, [(a, b, 468, 491, 0, -34), (a, b, 364, 384, 0, 20)], (0, k, 0))
            for y, z in ((363, 374), (424, 435)) if a != 458 or h.far else ((363, 374),): h.box(a, b, y, z, m-9, m+9, wood)
            h.solid(a, b, 363, m-9, m+9, 491)
    for x, o in ((254, -1), (779, 1)):
        spots = [(100, 122, 210, 232, 24, 0)]
        for e, k in ((x+7*o, o), (x-7*o, -o)):
            facade(h, 'side', 25, 205, 210, 261, e, spots, (k, 0, 0)); put(h, [(x+5*k, 491, 25), (x+5*k, 491, 205), (x+5*k, 367.5, 205), (x+5*k, 367.5, 25)], h.side, (k, 0, 0))
        put(h, [(x-7, 261, 25), (x+7, 261, 25), (x+7, 261, 205), (x-7, 261, 205)], plank, (0, 0, -1))
        for d, s in ((25, 1), (205, -1)): h.section(x-4, x+4, [(d+s*u, y+1) for u, y in curl], wood)
        for y, z in ((366, 377), (424, 435)): h.box(x-9, x+9, y, z, 25, 205, wood, None, h.side)
        h.solid(x-9, x+9, 363, 25, 205, 491)
    # Short exposed tails sit in one course, tucked behind the tiled edge.
    for x in (253, 334, 429, 515, 595, 670, 778):
        for d, e in ((-40, 8), (222, 264)):
            h.box(x-9, x+9, 211, 229, d, e, wood, h.front, None, h.back)
    for d in (13, 111, 217):
        for a, b in ((207, 250), (783, 826)):
            h.box(a, b, 211, 229, d-9, d+9, wood, None, h.side)
    # Deck on a beam frame with beam ends.
    plinth(h, 226, 807, 491, 506, -22, 246, h.front, h.side, plank, 2, 10); h.box(246, 788, 505, 541, -9, 231, plank, h.front, h.side, h.back if h.far else h.front)
    for x, y in ((259, 535), (312, 524), (403, 524), (611, 524), (723, 524), (773, 535)):
        for d, e in ((-19, -8),)+(() if h.far else ((230, 241),)): h.box(x-9, x+9, 506, y, d, e, wood, h.front, None, h.front)
    for x, y in ((775, 535), (719, 526), (629, 526), (558, 526), (469, 526), (393, 526), (308, 526), (258, 535)) if h.far else (): h.box(x-9, x+9, 506, y, 230, 241, wood, None, None, h.back)
    for d in (41, 187):
        for a, b in ((236, 247), (787, 798)): h.box(a, b, 507, 526, d-9, d+9, wood, None, h.side)
    # Leaning legs on stones, tied with rope to their braces.
    for x, foot, stone, s in ((292, 275, 269, 1), (740, 757, 761, -1)):
        for d, low, base, t in ((17, 12, 8, 1), (206, 214, 217, -1)):
            rings = [[h.at(c+a*w, y, e+b*w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c, y, e, w in ((foot, 920, low, 21), (x, 540, d, 16.5))]
            h.m.loft(rings, lambda q, n: h.front(q) if abs(n.y) > abs(n.x) else h.side(q), False, flat=True)
            h.m.loft([[h.at(stone+a*w, y, base+b*w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((h.g, 35), (918, 28))], h.swatch(242, 924, 296, 978), flat=True); k = (648-540)/380; c, e = x+(foot-x)*k, d+(low-d)*k
            column(h, c, e, [(631, 21), (637, 25), (664, 25), (671, 21)], 8, 289 if s > 0 else 743, caps=False)
            for y, u in ((631, 1), (671, -1)): put(h, [(c+21*math.cos(i*math.tau/8), y, e+21*math.sin(i*math.tau/8)) for i in range(8)], h.swatch(275, 640, 305, 648), (0, 0, u))
            h.bar((c+s*4, 652, e), (c+s*126, 530, e), 22, lambda q, n: h.front(q) if abs(n.y) > .8 else wood(q, n)); h.bar((c, 650, e+t*4), (c, 530, e+t*86), 20, lambda q, n: h.side(q) if abs(n.x) > .8 else wood(q, n))
            h.solid(c-22, c+22, 541, e-22, e+22, 918); h.solid(stone-33, stone+33, 918, base-33, base+33)
    # Ladder: round poles, rungs, each joint tied with rope.
    lean = lambda y: -13-108*(y-470)/(h.g-470)
    for x in (473, 569):
        def pole(q, n, x=x): return h.A.face('front', [(x+(p.x/h.s+h.cx-x if abs(n.y) >= abs(n.x) else p.y/h.s-lean(h.g-p.z/h.s)), h.g-p.z/h.s) for p in q])
        rows = (h.g, 860, 740, 600, 470); h.m.loft([[h.at(x+9.5*math.cos(t), y, lean(y)+9.5*math.sin(t)) for t in (i*math.tau/6 for i in range(6))] for y in rows], lambda q, n: pole(q, n) if abs(n.z) < .9 else wood(q, n))
    for y in (518, 566, 618, 669, 719, 773, 828, 884, 937):
        h.bar((478, y, lean(y)), (564, y, lean(y)), 11, lambda q, n: h.front(q) if n.y < -.8 else leaf(q, n))
        for x in (473, 569): h.timber((x, y-9, lean(y-9)), (x, y+9, lean(y+9)), 25, h.swatch(275, 640, 305, 660))
    h.solid(226, 808, 491, -22, 246, 541)
    return h

def drum(h, x, d, profile, top, under):
    """Group 2. Gate tower, using its front, exposed flank and rear elevation in
    order round the wall. Stop short of the next window at the curtain wall."""
    left = x < h.cx
    front = [78, 119, 161, 199, 232] if left else [732, 771, 810, 849, 883]
    flank = [1284, 1325, 1381, 1418, 1452] if left else [1017, 1040, 1085, 1140, 1189]
    # Only the crown rises above the curtain on the inside. Follow the rear
    # elevation all the way around it, clear of the broken middle parapet.
    rear = [716, 736, 758, 781, 805, 829, 851, 874, 896] if left else [64, 86, 109, 132, 155, 178, 201, 224, 247]
    elevations = [('front', front), ('back', rear), ('left', flank)] if left else [
        ('front', front), ('side', flank), ('back', rear)]
    spans = [(view, l, r) for view, cols in elevations for l, r in zip(cols, cols[1:])]
    rings = [ring(h, x, d, r, y, 16, -135) for y, r in profile]
    for a, b in zip(rings, rings[1:]):
        for i, (view, l, r) in enumerate(spans):
            j = (i+1) % 16
            # The inside corner meets the front wall.
            # Use its narrow plaster return, clear of the rear loopholes.
            if i == (4 if left else 15):
                view, l, r = ('front', 232, 253) if left else ('front', 711, 732)
            def paint(q, n):
                if abs(n.z) > .75: return (top if n.z > 0 else under)(q, n)
                return h.A.face(view, [(u, min(956, h.g-p.z/h.s)) for u, p in zip((l, r, r, l), q)])
            h.m.face([a[i], a[j], b[j], b[i]], paint)
    h.m.face(rings[0][::-1], h.dark, True)

def facet(h, x, d, sample, top, under, view='front'):
    """Group 2. Paint for a tower with flat sides or a turned part round x, d: every side wears the picture straight from the front, round its middle column sample."""
    def paint(q, n):
        if abs(n.z) > .8: return (top if n.z > 0 else under)(q, n)
        k = math.hypot(n.x, n.y); return h.A.face(view, [(sample+((p.x/h.s+h.cx-x)*-n.y+(p.y/h.s-d)*n.x)/k, h.g-p.z/h.s) for p in q])
    return paint

def ring(h, x, d, radius, y, count, turn=0.0):
    """Group 2. Corner points of a level ring, turn in degrees."""
    return [h.at(x+radius*math.cos(t), y, d+radius*math.sin(t)) for t in (math.tau*i/count+math.radians(turn) for i in range(count))]

def merlon(h, x, d, angle, radius, thick, outline, centre, stone, back=None):
    """Group 2. Battlement on a round wall. outline: (column, row) as in the front picture round its middle column centre. angle: 0 looks to the front, 90 to the right."""
    s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle)); at = lambda u, y, r: (x+s*r+c*u, y, d-c*r+s*u)
    def paint(q, n): return h.A.face('front', [(centre+((p.x/h.s+h.cx-x)*c+(p.y/h.s-d)*s), h.g-p.z/h.s) for p in q])
    near, far = [at(u-centre, y, radius) for u, y in outline], [at(u-centre, y, radius-thick) for u, y in outline]
    put(h, near, paint, (s, -c, 0)); put(h, far, back or paint, (-s, c, 0))
    for i in range(1, len(near)):
        q = [near[i-1], near[i], far[i], far[i-1]]
        # A recess in a broken stone can face towards its own centre. Follow
        # the edge of the outline, reversing the winding for a closed arch.
        du, dy = (a-b for a, b in zip(outline[i], outline[i-1]))
        put(h, q, stone, V((c*dy, s*dy, du)) * (-1 if outline[0] == outline[-1] else 1))


def steps(h, a, b, top, d, run, count):
    for i in range(count):
        y = top+(h.g-top)*i/count
        h.box(a, b, y, h.g, d-run*(i+1)/count, d-run*i/count, h.flat, h.front)
        h.solid(a, b, y, d-run*(i+1)/count, d-run*i/count)

def porch(h, xs, width, top, foot, d, paint, rails=None):
    for x in xs:
        h.box(x-width, x+width, top, foot, d-width, d+width, paint, h.front, None, h.front)
        h.solid(x-width, x+width, top, d-width, d+width, foot)
    if rails:
        for a, b in zip(xs, xs[1:]):
            h.box(a+width, b-width, rails, foot, d-8, d+8, paint, h.front, None, h.front)

def put(h, pts, paint, out):
    """Group 2. One face from (px, py, d) points, turned so that it looks towards out = (x, y, z)."""
    q = [h.at(*p) for p in pts]
    n = sum(((q[i]-q[0]).cross(q[i+1]-q[0]) for i in range(1, len(q)-1)), V())
    h.m.face(q if n.dot(V(out)) > 0 else q[::-1], paint, True)

def moved(h, dx=0, dy=0, view='front'):
    """Group 2. The paint of a neighbouring spot of the picture, to continue a wall behind a thing that stands in front of it."""
    def paint(q, n=None):
        o = V((dx*h.s, 0, -dy*h.s)) if view == 'front' else V((0, dx*h.s, -dy*h.s))
        return (h.front if view == 'front' else h.side)([p+o for p in q])
    return paint

def facade(h, view, a, b, top, foot, at, patches=(), out=None):
    """Group 2. A wall cut into a grid, so that single cells wear clean paint from beside. patches: (left, right, top, foot, dx, dy) in the
    pixels of the view. view: front at depth at, or side at column at, where a and b are depths."""
    xs = sorted({a, b, *(min(max(v, a), b) for p in patches for v in p[:2])}); ys = sorted({top, foot, *(min(max(v, top), foot) for p in patches for v in p[2:4])})
    for y, z in zip(ys, ys[1:]):
        row = []   # neighbours with the same paint stay one face
        for l, r in zip(xs, xs[1:]):
            use = next((p for p in reversed(patches) if p[0] < (l+r)/2 < p[1] and p[2] < (y+z)/2 < p[3]), None)
            if row and row[-1][2] is use: row[-1][1] = r
            else: row.append([l, r, use])
        for l, r, p in row:
            use = moved(h, view=view) if p is None else moved(h, p[4], p[5], view) if len(p) == 6 else p[4]
            if view == 'front': put(h, [(l, z, at), (r, z, at), (r, y, at), (l, y, at)], use, out or (0, -1, 0))
            else: put(h, [(at, z, l), (at, z, r), (at, y, r), (at, y, l)], use, out or (at-h.cx, 0, 0))

def rear_wall(h, a, b, top, foot, d, count, l, r):
    """Group 2. Back wall in pieces of natural width. Each wears the side view between depths l and r, every second one mirrored. With a back picture it wears that instead."""
    if h.far: return put(h, [(a, foot, d), (b, foot, d), (b, top, d), (a, top, d)], h.back, (0, 1, 0))
    for i in range(count):
        x, z = a+(b-a)*i/count, a+(b-a)*(i+1)/count
        def paint(q, n=None):
            f = lambda p: ((h.cx+p.x/h.s)-x)/(z-x)
            return h.A.face('side', [(h.w+l+(r-l)*(f(p) if i % 2 else 1-f(p)), h.g-p.z/h.s) for p in q])
        put(h, [(x, foot, d), (z, foot, d), (z, top, d), (x, top, d)], paint, (0, 1, 0))

def tiled_over(h, corners, nx, ny, paint, out):
    """Group 2. A wide face in nx by ny pieces that each wear the whole sample, so the paint stays at its natural size."""
    a, b, c, d = (V(p) for p in corners); at = lambda u, v: a.lerp(b, u).lerp(d.lerp(c, u), v)
    for i in range(nx):
        for j in range(ny): put(h, [at(i/nx, j/ny), at((i+1)/nx, j/ny), at((i+1)/nx, (j+1)/ny), at(i/nx, (j+1)/ny)], paint, out)

def column(h, x, d, profile, sides=4, sample=None, view='front', caps=True, dy=0):
    """Group 2. Standing post that wears its own picture all round. profile: (row, half width) from the top down. sample: its column in the view. A square post shows it on each side, a round one from the front and mirrored at the back. dy: rows between its place in the picture and in the model."""
    c = x if sample is None else sample
    def paint(q, n):
        if abs(n.z) > .85:
            y = min(max(h.g-q[0].z/h.s, profile[0][0]), profile[-1][0]); r = max(w for _, w in profile); v = y+r+2 if n.z > 0 else y-r-2
            return [h.A.uv(view, c+p.x/h.s+h.cx-x, v+p.y/h.s-d) for p in q]
        if sides > 4:
            def across(p):
                a, b = p.x/h.s+h.cx-x, d-p.y/h.s; w = math.atan2(a, abs(b))
                return c+math.hypot(a, b)*(.45*math.sin(w)+.45*w/(math.pi/2))
            return h.A.face(view, [(across(p), h.g-p.z/h.s+dy) for p in q])
        off = (lambda p: p.x/h.s+h.cx-x) if abs(n.y) >= abs(n.x) else (lambda p: p.y/h.s-d)
        return h.A.face(view, [(c+off(p), h.g-p.z/h.s+dy) for p in q])
    k, turn = (math.sqrt(2), math.pi/4) if sides == 4 else (1, 0)
    h.m.loft([[h.at(x+r*k*math.cos(t), y, d+r*k*math.sin(t)) for t in (turn+math.tau*i/sides for i in range(sides))] for y, r in reversed(profile)], paint, caps, flat=sides == 4)

def stone_slab(h, outline, thick, top, edge, under=None):
    """Group 2. A roof sheet: its upper outline as (px, py, d) points, its thickness in rows, and the paints."""
    low = [(x, y+thick, d) for x, y, d in outline]; mid = sum((h.at(*p) for p in outline), V())/len(outline)
    put(h, outline, top, (0, 0, 1))
    if under: put(h, low, under, (0, 0, -1))
    if edge:
        for i in range(len(outline)):
            q = [outline[i-1], outline[i], low[i], low[i-1]]; c = sum((h.at(*p) for p in q), V())/4; e = h.at(*q[1])-h.at(*q[0]); o = V((e.y, -e.x, 0))
            put(h, q, edge, o if o.dot(c-mid) > 0 else -o)

def above(h, row, view='front'):
    """Group 2. The picture, but never lower than row, so that the foot of a wall does not touch the background."""
    return lambda q, n=None: h.A.face(view, [((h.cx+p.x/h.s) if view == 'front' else h.w+p.y/h.s, min(row, h.g-p.z/h.s)) for p in q])

def aim(h, l, t, r, b, x0, x1, d0, d1):
    """Group 2. Roof paint: this box of the top sheet lies on this part of the footprint, seen from straight above. t belongs to the far depth d1, b to the near depth d0."""
    return lambda q, n=None: h.A.face('top', [(l+(h.cx+p.x/h.s-x0)/(x1-x0)*(r-l), b-(p.y/h.s-d0)/(d1-d0)*(b-t)) for p in q])

def courses(h, y0, y1, view='front'):
    """Group 2. Paint for a steep slope that front and side show well: rows y0 to y1 of the view, laid once down the face."""
    def paint(q, n):
        lo, hi = min(p.z for p in q), max(p.z for p in q)
        if hi-lo < .001: return h.overhead(q)   # the flat crown
        if view in ('back', 'left'):
            (l, t, r_, b), (x0, x1, d0, d1) = h.far[view == 'left'], h.far[2]; a, k = (d0, (r_-l)/(d1-d0)) if view == 'left' else (x0, (r_-l)/(x1-x0)); return h.A.face(view, [(r_-((p.y/h.s if view == 'left' else h.cx+p.x/h.s)-a)*k, b-(h.g-y1-(y0-y1)*(p.z-lo)/(hi-lo))*k) for p in q])
        across = (lambda p: h.cx+p.x/h.s) if view == 'front' else (lambda p: h.w+p.y/h.s)
        return h.A.face(view, [(across(p), y1+(y0-y1)*(p.z-lo)/(hi-lo)) for p in q])
    return paint

def plinth(h, x0, x1, top, foot, d0, d1, front, side, sample, nx, nd, inner=None, under=0):
    """Group 2. Base block. Its floor, its back and its ledges are laid in pieces of natural size. inner: footprint of the walls (x0, x1, d0, d1), where no floor is needed. under: boards of the underside, when it can be seen."""
    put(h, [(x0, foot, d0), (x1, foot, d0), (x1, top, d0), (x0, top, d0)], front, (0, -1, 0))
    for x, o in ((x0, -1), (x1, 1)): put(h, [(x, foot, d0), (x, foot, d1), (x, top, d1), (x, top, d0)], side, (o, 0, 0))
    tiled_over(h, [(x0, foot, d1), (x1, foot, d1), (x1, top, d1), (x0, top, d1)], nx, 1, sample, (0, 1, 0))
    tiled_over(h, [(x0, foot, d0), (x1, foot, d0), (x1, foot, d1), (x0, foot, d1)], nx if under else 1, under or 1, sample if under else h.dark, (0, 0, -1)); a, b, c, e = inner or (x0, x0, d1, d1); up = (0, 0, 1); q = lambda l, r, n, f: [(l, top, n), (r, top, n), (r, top, f), (l, top, f)]
    if c > d0: tiled_over(h, q(x0, x1, d0, c), nx, nd, sample, up)
    if inner:
        tiled_over(h, q(x0, x1, e, d1), nx, 1, sample, up)
        for l, r in ((x0, a), (b, x1)): tiled_over(h, q(l, r, c, e), 1, 2, sample, up)

def gable(h, ridge, near, far, thick, paints, under, rows, line, count=6, inset=0):
    """Group 2. Two roof slopes with a thick edge. ridge, near, far: (left, right, row, depth) of the upper face. paints from above: near slope, far slope, ridge tiles.
    under: sample for the boards below. rows: picture row of the tile ends at the eave. line: rows of the upper roof edge in the side view at the ridge, the near and the far eave."""
    for e, o, p, l in ((near, -1, paints[0], line[1]), (far, 1, paints[1], line[2])):
        def edge(q, n, e=e, l=l):
            k = lambda v: (v.y/h.s-ridge[3])/(e[3]-ridge[3])
            return h.A.face('side', [(h.w+v.y/h.s-inset*o*k(v), h.g-v.z/h.s+line[0]-ridge[2]+k(v)*(l-line[0]-e[2]+ridge[2])+2) for v in q])
        t = lambda a, i, y=0: (a[i], a[2]+y, a[3])
        put(h, [t(e, 0), t(e, 1), t(ridge, 1), t(ridge, 0)], p, (0, 0, 1))
        tiled_over(h, [t(e, 0, thick), t(e, 1, thick), t(ridge, 1, thick), t(ridge, 0, thick)], count, 1, under, (0, 0, -1))
        put(h, [t(e, 0), t(e, 1), t(e, 1, thick), t(e, 0, thick)], moved(h, 0, rows-e[2]-thick), (0, o, 0))
        for i, s in ((0, -1), (1, 1)): put(h, [t(ridge, i), t(e, i), t(e, i, thick), t(ridge, i, thick)], edge, (s, 0, 0))

def cap(h, a, b, y, d, radius, paint, sides=6):
    """Group 2. Round ridge tiles from column a to b."""
    h.m.tube([h.at(x, y, d) for x in (a, b)], radius*h.s, sides, lambda q, n: h.side(q) if abs(n.x) > .9 else paint(q) if n.z > .4 else h.front(q))

def slats(h, view, a, b, count, top, foot, at, out, wide=6, deep=5):
    """Group 2. Upright rail slats with a front and two sides, standing before something solid. at: their front plane, out: +1 or -1 along x for the side view."""
    for i in range(count):
        c = a+(b-a)*(i+.5)/count
        def paint(q, n, c=c):
            if view == 'front': return h.A.face('front', [(c+(p.x/h.s+h.cx-c if abs(n.y) > .5 else p.y/h.s-at-3), h.g-p.z/h.s) for p in q])
            return h.A.face('side', [(h.w+c+(p.y/h.s-c if abs(n.x) > .5 else p.x/h.s+h.cx-at-3*out), h.g-p.z/h.s) for p in q])
        l, r_ = c-wide/2, c+wide/2
        if view == 'front':
            put(h, [(l, foot, at), (r_, foot, at), (r_, top, at), (l, top, at)], paint, (0, -1, 0))
            for x, o in ((l, -1), (r_, 1)): put(h, [(x, foot, at), (x, foot, at+deep), (x, top, at+deep), (x, top, at)], paint, (o, 0, 0))
        else:
            put(h, [(at, foot, l), (at, foot, r_), (at, top, r_), (at, top, l)], paint, (out, 0, 0))
            for d, o in ((l, -1), (r_, 1)): put(h, [(at, foot, d), (at-out*deep, foot, d), (at-out*deep, top, d), (at, top, d)], paint, (0, o, 0))

def across(h, x, d, dy=0):
    """Group 2. Front wall that wears clean boards of the side view: column x shows depth d, rows stay or move by dy."""
    return lambda q, n=None: h.A.face('side', [(h.w+d+p.x/h.s+h.cx-x, h.g-p.z/h.s+dy) for p in q])

def cross(h, a, b, top, foot, thick, paint):
    """Group 2. Rail field between two posts: a, b as (column, depth). Hand rail, foot rail and crossed bars."""
    (x, d), (z, e) = a, b; t = thick/2
    for y in (top+t, foot-t): h.bar((x, y, d), (z, y, e), thick, paint)
    h.bar((x, top+thick, d), (z, foot-thick, e), thick*.7, paint); h.bar((x, foot-thick, d), (z, top+thick, e), thick*.7, paint)

def village_house():
    h = Hull('VillageHouse', 'village_house', 'village_house', 5.2, wall=1150)
    wood, dark = h.swatch(331, 492, 350, 632), h.swatch(150, 421, 215, 429); stone = h.swatch(76, 684, 304, 746); lime = h.swatch(196, 453, 296, 470); plaster = h.swatch(1246, 378, 1390, 440, 'side'); xs = (105, 338, 586, 820)
    front, far, cap = aim(h, 48, 188, 720, 408, 32, 892, -176, 165), aim(h, 48, 33, 720, 166, 32, 892, 165, 357), aim(h, 44, 163, 726, 191, 32, 892, 152, 180)
    # Roof: parallel gable ends, with a gentler slope over the porch.
    ridge, bend, eave, rear_eave = (32, 892, 282, 165), (32, 892, 366, 28), (32, 892, 431, -176), (32, 892, 398, 357)
    edge = lambda q, n: h.side(q) if abs(n.x) > .3 else moved(h, 0, -43 if n.y < 0 else -10)(q)
    grain = h.swatch(1040, 442, 1149, 461, 'side')
    def boards(q, n):
        return h.A.face('side', [(1040, 442), (1149, 442), (1149, 461), (1040, 461)])
    for a, b in ((ridge, bend), (bend, eave), (ridge, rear_eave)):
        o = (0, -1, 0) if b is not rear_eave else (0, 1, 0)
        put(h, [(b[0], b[2], b[3]), (b[1], b[2], b[3]), (a[1], a[2], a[3]), (a[0], a[2], a[3])], front if o[1] < 0 else far, (0, 0, 1))
        low = [(p[0], p[2]+18, p[3]) for p in (a, b)], [(p[1], p[2]+18, p[3]) for p in (a, b)]
        if b is eave:
            tiled_over(h, [low[0][1], low[1][1], low[1][0], low[0][0]], 6, 5, boards, (0, 0, -1))
        else:
            for l, r in ((32, 112), (806, 892)):
                tiled_over(h, [(l, b[2]+18, b[3]), (r, b[2]+18, b[3]), (r, a[2]+18, a[3]), (l, a[2]+18, a[3])], 1, 7, boards, (0, 0, -1))
            put(h, [(112, b[2]+18, b[3]), (806, b[2]+18, b[3]), (806, a[2]+18, a[3]), (112, a[2]+18, a[3])], wood, (0, 0, -1))
        for i, side in ((0, -1), (1, 1)): put(h, [(a[i], a[2], a[3]), (b[i], b[2], b[3]), (b[i], b[2]+18, b[3]), (a[i], a[2]+18, a[3])], moved(h, 0, 9 if b is eave else 0, 'side'), (side, 0, 0))
        if b is not bend: put(h, [(b[0], b[2], b[3]), (b[1], b[2], b[3]), (b[1], b[2]+18, b[3]), (b[0], b[2]+18, b[3])], (lambda q, n: h.back(q)) if h.far and b is rear_eave else edge, o)
    h.m.tube([h.at(x, 284, 167) for x in (32, 892)], 13*h.s, 6, lambda q, n: h.side(q, n) if abs(n.x) > .9 else cap(q) if n.z > .4 else h.A.face('front', [(112+(h.cx+p.x/h.s-32)*.8, h.g-p.z/h.s) for p in q]))
    # A solid verge rafter on each end follows the change of pitch at the porch.
    path = [(-171, 446), (28, 381), (165, 297), (352, 410)]
    def verge(q, n):
        return h.A.face('side', [(1150+p.y/h.s, h.g-p.z/h.s+(10 if p.y < 28*h.s else 0)) for p in q])
    for x in (53, 871):
        h.section(x-8, x+8, path+[(d, y+16) for d, y in reversed(path)], grain, verge)
    # Walls. The spots behind posts and pots go on with the wall beside them.
    facade(h, 'front', 112, 806, 392, 680, 0, [(112, 125, 441, 680, 14, 0), (112, 212, 600, 680, 100, 0), (314, 338, 441, 680, 47, 0), (338, 362, 441, 680, 23, 0), (560, 586, 441, 680, -19, 0), (586, 612, 441, 680, -45, 0), (672, 732, 592, 680, -60, 0), (732, 806, 592, 680, -121, 0), (792, 806, 441, 592, -14, 0),
        (112, 806, 392, 441, plaster), *((x-26, x+26, 441, 484, plaster) for x in xs)])
    for x in (112, 806):
        facade(h, 'side', 0, 310, 412, 680, x)
        put(h, [(x, 412, 0), (x, 412, 310), (x, 387, 310), (x, 299, 165), (x, 392, 0)], h.side, (x-459, 0, 0))
    rear_wall(h, 112, 806, 387, 680, 310, 2, 6, 306)
    for a, b, y, z, d in ((190, 299, 450, 470, -7), (194, 296, 578, 590, -7), (628, 737, 450, 470, -7), (631, 733, 578, 590, -7), (386, 541, 443, 466, -8)): h.box(a, b, y, z, d, 1, lime, h.front)
    for a, b in ((389, 411), (516, 538)): h.box(a, b, 466, 680, -6, 1, h.swatch(391, 500, 409, 640), h.front)
    for x, o in ((112, -1), (806, 1)):
        for y, z in ((446, 467), (583, 596)): h.box(min(x, x+7*o), max(x, x+7*o), y, z, 90, 208, lime, None, h.side)
    for a, b in ((225, 354), (572, 704)) if h.far else ():
        for y, z in ((444, 463), (567, 580)): h.box(a, b, y, z, 309, 317, lime, None, None, h.back)
    # Beams and purlins reach out under the tiles.
    h.box(46, 878, 426, 447, -132, -108, dark, moved(h, 0, -15))
    for y, d in ((351, 80), (310, 165), (350, 238), (388, 300)): h.box(53, 871, y, y+18, d-8, d+8, grain)
    for x in xs:
        h.box(x-7, x+7, 432, 450, -112, 2, grain)
        column(h, x, -120, [(441, 26), (460, 24), (464, 16), (636, 15), (652, 20), (680, 24)], sample=x)
        h.solid(x-15, x+15, 418, -135, -105, 678)
    # Water jars on the porch.
    for x, d, top, r, neck in ((173, -52, 601, 34, 21), (697, -62, 628, 22, 15), (753, -50, 595, 35, 22)):
        z = 678-top; column(h, x, d, [(top, neck), (top+.08*z, neck), (top+.36*z, r), (top+.62*z, r*.92), (680, r*.55)], 6 if r < 30 else 8, x, caps=False)
        h.m.face([h.at(x+neck*math.cos(t), top+3, d+neck*math.sin(t)) for t in (i*math.tau/6 for i in range(6))], h.dark, True)
    plinth(h, 66, 862, 678, h.g, -162, 322, above(h, 746), h.side, stone, 4, 1, (112, 806, 0, 310))
    h.solid(93, 835, 407, 0, 310, 678); h.solid(66, 862, 678, -162, 322)
    for i in range(3):
        y, a, b = 679+i*24.7, (369, 366, 360)[i], (556, 561, 567)[i]
        h.box(a, b, y, h.g, -162-46*(i+1)/3, -160, stone, h.front)
        h.solid(360, 567, y, -162-46*(i+1)/3, -162-46*i/3)
    return h

def hill_lodge():
    h = Hull('HillLodge', 'hill_lodge', 'hill_lodge', 8.2, wall=1155)
    wood, plank = h.swatch(92, 452, 111, 512), h.swatch(75, 531, 600, 544); tile, stone = h.swatch(124, 176, 800, 183), h.swatch(75, 838, 350, 882); sand = h.swatch(170, 749, 296, 758)
    # Tiles on four slopes, steep to the front and long to the back, on a wooden fascia.
    hip(h, (31, 936, -133, 350, 297), (97, 868, -80, 180), 9, (h.front, h.side, aim(h, 37, 580, 733, 852, 31, 936, -80, 350), h.side), plank, (306, 306), tile, 9, (4, 8))
    for x in (105, 859):
        h.box(x-15, x+15, 172, 190, -94, -66, h.front, h.front, h.side); column(h, x, -80, [(141, 2), (152, 8), (160, 4), (166, 9), (173, 9)], 7, x)
    def tail(c, wide, foot, view):   # end of a rafter under the eave, with its longer corbel at the posts
        w = wide/2; f = h.front if view == 'front' else h.side
        for o in ((0,) if view == 'front' else (1, -1)):
            p = (lambda k, y, e: (c+w*k, y, -128+e)) if view == 'front' else (lambda k, y, e: (483.5+o*(446-e), y, c+w*k)); n = (0, -1, 0) if view == 'front' else (o, 0, 0)
            put(h, [p(-1, 305, 0), p(1, 305, 0), p(1, foot, 0), p(-1, foot, 0)], f, n); put(h, [p(-1, foot, 0), p(1, foot, 0), p(1, foot, 32), p(-1, foot, 32)], wood, (0, 0, -1))
            for k in (-1, 1): put(h, [p(k, 305, 0), p(k, 305, 32), p(k, foot, 32), p(k, foot, 0)], wood, (0, k, 0) if view == 'side' else (k, 0, 0))
    for x in (44, 69, 128, 148, 180, 225, 266, 301, 383, 405, 436, 482, 517, 562, 583, 665, 699, 738, 784, 816, 838, 895, 920): tail(x, 10, 317, 'front')
    for d in (-122, -65, -30, 38, 62, 95, 133, 206, 231, 258): tail(d, 10, 317, 'side')
    # Upper room of painted boards. Boards and shutters go on behind posts, arches and rail.
    up, low = 76, -67
    near = [(90, 876, 304, 378, 0, up), (90, 876, 458, 528, 0, low)]
    for a, b, dx in ((179, 233, -60), (233, 287, -114), (412, 460, -50), (460, 508, -98), (508, 552, -146), (680, 716, -40), (716, 752, -76), (752, 788, -112)): near.append((a, b, 304, 357, dx, up))
    for a, b, dx in ((179, 233, -60), (233, 287, -114), (680, 716, -40), (716, 752, -76), (752, 788, -112)): near.append((a, b, 490, 528, dx, low))
    for a, b in ((179, 287), (680, 788)): near.append((a, b, 458, 490, 0, -32))
    for a, b, dx in ((90, 116, 29), (328, 358, -35), (608, 638, 30), (849, 876, -32)): near += [(a, b, 304, 378, dx, up), (a, b, 378, 458, dx, 0), (a, b, 458, 528, dx, low)]
    facade(h, 'front', 90, 876, 304, 528, 0, near)
    for x in (90, 876): facade(h, 'side', 0, 290, 304, 528, x, [(20, 96, 304, 333, 0, 28), (96, 151, 304, 333, -75, 28), (151, 207, 304, 333, 62, 28), (207, 268, 304, 333, 0, 28), (268, 290, 304, 333, 0, 30)])
    rear_wall(h, 90, 876, 304, 528, 290, 3, 21, 289)
    for a, b in ((174, 292), (675, 793)): h.box(a, b, 489, 497, -8, 1, plank)
    for x, o in ((90, -1), (876, 1)): h.box(*sorted((x, x+8*o)), 476, 486, 93, 210, plank, None, h.side)
    if h.far:   # ledges, brackets, door frame and bushes of the back picture
        for a, b, y, z in ((670, 794, 477, 488), (422, 546, 477, 488), (174, 298, 477, 488)): h.box(a, b, y, z, 289, 298, plank, None, None, h.back)
        for a, b in ((669, 799), (170, 300)): h.box(a, b, 749, 762, 289, 299, sand, None, None, h.back)
        for a, b, y, z, o in ((412, 558, 632, 652, 10), (415, 438, 651, 835, 7), (531, 554, 651, 835, 7)): h.box(a, b, y, z, 289, 290+o, sand, None, None, h.back)
        for x in (105, 865): wedge(h, x, 290, (0, 1), 306, 378, 14, 46, wood)
        for x in (170, 217, 260, 302, 345, 387, 430, 470, 512, 554, 597, 640, 682, 725, 767, 810): wedge(h, x, 290, (0, 1), 306, 318, 10, 40, wood)
        for x in (105, 182, 272, 347, 430, 541, 624, 700, 785, 865): wedge(h, x, 290, (0, 1), 544, 584, 20, 14, wood)
        for spans in ([(752, 826, 842), (775, 792, 859), (800, 752, 865), (836, 732, 867)], [(768, 642, 662), (790, 622, 687), (815, 602, 702), (836, 582, 705)], [(768, 319, 337), (790, 297, 362), (815, 262, 377), (836, 257, 377)], [(775, 127, 192), (800, 105, 232), (836, 101, 257)]): bush(h, 'back', spans, [(700, 290), (900, 290)], 13, 1)
    # Balcony: posts with turned middles, arches, rails with lattice.
    for x in (102, 342, 623, 863):
        column(h, x, -93, [(305, 12), (378, 12)], sample=x, caps=False); column(h, x, -93, [(377, 12), (386, 12), (393, 8), (396, 10), (418, 9), (440, 11), (450, 11)], 6, x, caps=False)
        column(h, x, -93, [(449, 12), (516, 12), (517, 15), (528, 15)], sample=x)
        put(h, [(x-9, 333, -106), (x+9, 333, -106), (x+9, 305, -114), (x-9, 305, -114)], h.front, (0, -1, 0)); put(h, [(x-9, 333, -106), (x+9, 333, -106), (x+9, 333, -95), (x-9, 333, -95)], wood, (0, 0, -1))
        for k in (-9, 9): put(h, [(x+k, 305, -114), (x+k, 305, -95), (x+k, 333, -95), (x+k, 333, -106)], wood, (k, 0, 0))
    foils = ((0, 0), (.06, 0), (.09, .22), (.17, .5), (.27, .62), (.35, .82), (.43, .84), (.5, 1)); curve = lambda l, r_, y, z: [(l, 317)]+arch(l, r_, y, z, foils)+[(r_, 317)]
    h.box(90, 876, 304, 318, -101, -85, plank)
    for a, b in ((113, 332), (354, 612), (634, 852)): h.push(curve(a, b, 374, 329), -97, -89, back='front', sides=wood, top=wood, under=wood)
    for x in (102, 863):
        h.box(x-8, x+8, 304, 318, -86, 0, plank); h.section(x-4, x+4, curve(-82, 0, 374, 330), wood)
        h.box(x-6, x+6, 458, 469, -82, 0, plank, None, h.side); h.box(x-3, x+3, 469, 516, -82, 0, wood, None, h.side); h.box(x-6, x+6, 515, 528, -82, 0, plank, None, h.side)
    for a, b in ((113, 331), (353, 612), (634, 852)):
        h.box(a, b, 458, 469, -99, -87, plank, h.front, None, h.front); h.box(a, b, 469, 516, -96, -90, wood, h.front, None, h.front); h.box(a, b, 515, 528, -99, -87, plank, h.front, None, h.front)
    plinth(h, 72, 892, 527, 546, -113, 306, h.front, h.side, plank, 2, 6, (90, 876, 0, 290), 14)
    # Stone house. Stones go on behind brackets, columns and arch.
    big, small = (104, 343, 621, 859), (181, 267, 427, 538, 697, 784)
    clean = [(x-16, x+16, 544, 611, 34 if x < 800 else -34, 0) for x in big]+[(x-13, x+13, 544, 585, 28, 0) for x in small]+[(369, 410, 666, 828, -42, -28), (558, 598, 666, 828, 42, -28), (369, 598, 576, 600, h.dark)]
    facade(h, 'front', 90, 876, 544, 836, -54, clean)
    for x in (90, 876): facade(h, 'side', -54, 290, 544, 836, x, [(-54, -40, 544, 612, 14, 60)]+[(d-13, d+13, 544, 584, 28 if d < 260 else -28, 0) for d in (8, 85, 174, 266)])
    rear_wall(h, 90, 876, 544, 836, 290, 2, -38, 289); put(h, [(90, 544, -54), (876, 544, -54), (876, 544, 290), (90, 544, 290)], h.dark, (0, 0, 1))
    for x in big: h.section(x-12, x+12, [(-104, 544), (-53, 544), (-53, 608), (-66, 607), (-76, 588), (-92, 571), (-104, 558)], h.front, h.side)
    for x in small: wedge(h, x, -54, (0, -1), 544, 582, 20, 30, h.front)
    for d in (8, 85, 174, 266):
        for x, o in ((90, -1), (876, 1)): wedge(h, x, d, (o, 0), 544, 582, 20, 13, wood)
    for a, b in ((168, 298), (668, 798)): h.box(a, b, 747, 759, -64, -53, sand, h.front)
    for x, o in ((90, -1), (876, 1)): h.box(*sorted((x, x+8*o)), 747, 759, 77, 200, sand, None, h.side)
    # Door with its stone arch on two columns, planters round the house, steps.
    gate = [(375, 668), (375, 586), (593, 586), (593, 668), (560, 668), (555, 658), (549, 640), (533, 624), (516, 615), (499, 608), (484, 596), (469, 608), (452, 615), (435, 624), (419, 640), (413, 658), (408, 668)]
    h.push(gate, -72, -53, back=False, sides=sand, top=sand, under=sand); h.box(371, 595, 578, 587, -77, -53, sand, h.front)
    for x in (389, 577): column(h, x, -69, [(666, 18), (674, 18), (684, 13), (694, 11), (772, 13), (788, 13), (797, 17)], 8, x, caps=False); h.box(x-18, x+18, 796, 827, -86, -53, sand, h.front); h.solid(x-15, x+15, 578, -84, -54, 826)
    for a, b, e, f in ((70, 352, -68, -54), (614, 893, -68, -54)): h.box(a, b, 834, h.g, e, f, stone, h.front, None if a == 70 else None)
    for a, b in ((70, 90), (876, 893)): h.box(a, b, 834, h.g, -68 if a == 0 else -67.9, 306, stone, h.front, h.side, stone)
    h.box(70, 893, 834, h.g, 290, 305, stone); tiled_over(h, [(70, h.g, 306), (893, h.g, 306), (893, 834, 306), (70, 834, 306)], *((1, 1, h.back) if h.far else (3, 1, stone)), (0, 1, 0)); h.solid(70, 893, 834, -68, 306)
    for spans in ([(757, 138, 150), (775, 118, 172), (795, 105, 188), (815, 98, 190), (836, 100, 190)], [(790, 215, 240), (800, 195, 265), (818, 185, 285), (836, 185, 285)], [(773, 312, 320), (790, 293, 340), (810, 282, 352), (836, 283, 352)],
                  [(768, 648, 658), (785, 628, 678), (805, 615, 690), (836, 614, 690)], [(785, 740, 765), (800, 705, 785), (818, 692, 790), (836, 692, 790)], [(757, 818, 832), (775, 800, 855), (800, 788, 862), (836, 785, 868)]): bush(h, 'front', spans, [(700, -54), (900, -54)], 13)
    for spans in ([(778, 43, 51), (795, 20, 75), (815, 0, 90), (836, -15, 95)], [(785, 155, 178), (800, 135, 200), (818, 100, 205), (836, 95, 205)], [(757, 236, 246), (775, 212, 262), (800, 203, 275), (836, 200, 282)]):
        for x, o in ((90, -1), (876, 1)): bush(h, 'side', spans, [(700, x), (900, x)], 13, o)
    for a, b, y, d in ((362, 605, 826, -94), (359, 609, 845, -116), (354, 614, 865, -138)): h.box(a, b, y, h.g, d, d+(40 if y == 826 else 24), stone, h.front, h.side); h.solid(a, b, y, d, -54)
    h.solid(90, 876, 545, -54, 290); h.solid(72, 892, 527, -113, 306, 546); h.solid(90, 876, 304, 0, 290, 527); h.solid(88, 878, 459, -99, -87, 527)
    for a, b in ((88, 116), (849, 878)): h.solid(a, b, 459, -99, 0, 527)
    return h

def beach_house():
    h = Hull('BeachHouse', 'beach_house', 'beach_house', 8.6, wall=1201)
    lime, clay, shade, red = h.swatch(276, 460, 284, 530), h.swatch(1222, 565, 1290, 640, 'side'), h.swatch(1222, 575, 1288, 636, 'side'), h.swatch(1212, 756, 1300, 826, 'side')
    beam, stone, band = h.swatch(391, 299, 404, 327), h.swatch(90, 836, 238, 886), h.swatch(255, 537, 705, 556)
    hip(h, (30, 915, -176, 305, 280), (265, 722, 94, 166), 14, (aim(h, 37, 233, 733, 417, 30, 915, -176, 94), aim(h, 585, 90, 733, 417, 722, 915, -176, 305), aim(h, 37, 57, 733, 233, 30, 915, 94, 305), aim(h, 37, 90, 184, 417, 30, 265, -176, 305)), beam, (294, 294), h.swatch(280, 163, 712, 172), 7, (3, 2))
    for x in (265, 722): column(h, x, 94, [(135, 4), (143, 10), (151, 5), (156, 13), (170, 14)], 6, x)
    # Walls: two wings in front, the recess of porch and balcony between them, two sides and the back.
    for a, b in ((91, 256), (706, 853)):
        for y, z in ((293, 534), (557, 835)): put(h, [(a, z, 0), (b, z, 0), (b, y, 0), (a, y, 0)], h.front, (0, -1, 0))
    tiled_over(h, [(254, 534, 0), (708, 534, 0), (708, 293, 0), (254, 293, 0)], 7, 3, shade, (0, -1, 0)); tiled_over(h, [(254, 750, 0), (708, 750, 0), (708, 557, 0), (254, 557, 0)], 7, 3, shade, (0, -1, 0)); tiled_over(h, [(254, 835, 0), (708, 835, 0), (708, 748, 0), (254, 748, 0)], 4, 1, red, (0, -1, 0))
    for a, b, y in ((305, 376, 364), (434, 520, 359), (585, 655, 364)):
        put(h, [(a, 458, -2), (b, 458, -2), (b, y, -2), (a, y, -2)], h.front, (0, -1, 0)); put(h, [(a, 533, -2), (b, 533, -2), (b, 458, -2), (a, 458, -2)], moved(h, 0, -75), (0, -1, 0))
    h.box(428, 534, 641, 833, -6, 0, h.swatch(430, 650, 434, 820), above(h, 827))
    for x in (91, 853): put(h, [(x, 835, 0), (x, 835, 255), (x, 293, 255), (x, 293, 0)], h.side, (x-472, 0, 0))
    rear_wall(h, 91, 853, 293, 835, 255, 3, 4, 253)
    for a, b, y, z in ((126, 234, 491, 503), (147, 237, 762, 772), (724, 830, 491, 503), (723, 813, 762, 772)): h.box(a, b, y, z, -9, 1, lime, h.front)
    for x, o in ((91, -1), (853, 1)): h.box(*sorted((x, x+8*o)), 491, 503, 80, 188, lime, None, h.side)
    if h.far:   # ledges, door frame and plinth of the back picture
        for a, b, y, z in ((656, 767, 493, 505), (414, 525, 493, 505), (175, 286, 493, 505), (639, 740, 759, 771), (205, 306, 759, 771)): h.box(a, b, y, z, 254, 264, lime, None, None, h.back)
        for a, b, y, z in ((419, 428, 658, 834), (516, 525, 658, 834), (419, 525, 649, 659)): h.box(a, b, y, z, 254, 260, lime, None, None, h.back)
        put(h, [(82, h.g, 262), (861, h.g, 262), (861, 833, 262), (82, 833, 262)], h.back, (0, 1, 0)); put(h, [(82, 833, 261), (861, 833, 261), (861, 833, 262), (82, 833, 262)], stone, (0, 0, 1))
    # Red band round the house and the balcony floor.
    h.box(81, 862, 533, 558, -8, 262, band, h.front, h.side, h.back if h.far else h.front); h.box(248, 711, 533, 558, -134, 2, band, h.front, h.side)
    tiled_over(h, [(268, 558.3, -116), (695, 558.3, -116), (695, 558.3, 0), (268, 558.3, 0)], 4, 1, shade, (0, 0, -1))
    # Porch below and balcony above: scalloped arches on real columns, one more arch at each side.
    for top, spring, d, bays in ((293, 360, -121, ((284, 385, 333), (414, 544, 331), (574, 675, 333))), (556, 636, -127, ((284, 385, 582), (414, 546, 576), (576, 677, 582)))):
        line = [(254, top), (254, spring)]
        for l, r_, y in bays: line += arch(l, r_, spring, y)
        h.push(line+[(708, spring), (708, top)], d, d+14, back='front', sides=h.side, under=clay, top=clay)
        for x in (254, 694): h.section(x, x+14, [(d+13, top), (d+13, spring)]+[(p, y) for p, y in arch(-98, -4, spring, bays[0][2])]+[(1, spring), (1, top)], clay)
    for x in (269, 399, 558, 689):
        column(h, x, -112, [(358, 16), (368, 12), (444, 11), (457, 15)], 6, x, caps=False); column(h, x, -112, [(456, 15), (534, 15)], 4, x, caps=False); h.m.face([h.at(x+a, 456, -112+b) for a, b in ((-15, -15), (15, -15), (15, 15), (-15, 15))], lime, True)
        column(h, x, -112, [(634, 20), (658, 15), (790, 14), (812, 20)], 6, x, caps=False); column(h, x, -112, [(810, 19), (834, 19)], 4, x)
        h.solid(x-16, x+16, 300, -124, -92, 534); h.solid(x-16, x+16, 557, -124, -92, 834)
    def rail(a, b, count):
        (x, d), (z, e) = a, b
        for y, t in ((463, 13), (525, 14)): h.bar((x, y, d), (z, y, e), t, lime)
        for i in range(count): k = (i+.5)/count; h.bar((x+(z-x)*k, 468, d+(e-d)*k), (x+(z-x)*k, 520, d+(e-d)*k), 10, lime)
    for a, b, n in ((283, 385, 5), (413, 544, 6), (572, 675, 5)): rail((a, -112), (b, -112), n)
    for x in (264, 694): rail((x, -98), (x, 0), 5)
    # Brackets under the eaves and the two small ledges of the wings.
    for x in (264, 326, 396, 477, 556, 629, 696): wedge(h, x, -121, (0, -1), 293, 329, 14, 20, beam)
    for x in (101, 177, 239, 725, 781, 844): wedge(h, x, 0, (0, -1), 293, 331, 14, 20, beam)
    for x in (848, 776, 701, 624, 548, 472, 392, 318, 239, 162, 98) if h.far else (101, 177, 239, 725, 781, 844): wedge(h, x, 255, (0, 1), 293, 331, 14, 20, beam)
    for x, o in ((91, -1), (853, 1)):
        for d in (8, 69, 139, 199, 248): wedge(h, x, d, (o, 0), 293, 328, 14, 20, beam)
        for d in (-108, -50): wedge(h, 254 if o < 0 else 708, d, (o, 0), 293, 328, 14, 20, beam)
    for a, b, xs in ((98, 250, (125, 179, 228)), (710, 850, (735, 780, 824))):
        h.box(a, b, 557, 571, -30, 1, h.swatch(102, 561, 246, 570), h.front)
        for x in xs: wedge(h, x, 0, (0, -1), 570, 608, 15, 20, beam)
    # Pots with real leaves.
    green = h.swatch(345, 700, 362, 712)
    for x in (334, 627): column(h, x, -44, [(769, 21), (786, 28), (802, 26), (833, 18)], 8, x, caps=False, dy=-4); h.m.face([h.at(x+20*math.cos(i*math.tau/8), 771, -44+20*math.sin(i*math.tau/8)) for i in range(8)], h.dark, True); leaves(h, x, 774, -44, 9, 50, 72, green)
    plinth(h, 82, 861, 833, h.g, -138, 261, h.front, h.side, stone, 4, 2, (91, 853, 0, 255))
    for i, (a, b, y, d) in enumerate(((376, 584, 833, -156), (366, 592, 850, -181), (351, 607, 869, -203))): h.box(a, b, y, h.g, d, -137, stone, above(h, 886)); h.solid(351, 607, y, d, d+25)
    for y, z in ((534, 557), (834, h.g)): h.solid(81, 862, y, -135, 262, z)
    for y, z in ((300, 534), (557, 834)): h.solid(90, 854, y, 0, 255, z)
    return h

def farm_barn():
    h = Hull('FarmBarn', 'farm_barn', 'farm_barn', 6.4, wall=1115)
    wood, dark = h.swatch(356, 592, 372, 730), h.swatch(428, 398, 588, 438); brick = h.swatch(542, 676, 640, 742); hay = h.swatch(160, 732, 224, 770)
    red, stone = h.swatch(1166, 577, 1420, 618, 'side'), h.swatch(1168, 753, 1412, 788, 'side'); base = above(h, 788)
    gable(h, (60, 962, 247, 178), (30, 997, 384, -36), (30, 997, 384, 391), 16, (aim(h, 40, 768, 728, 917, 30, 997, -36, 178), aim(h, 40, 619, 728, 745, 30, 997, 178, 391)), dark, 387, (249, 391, 391))
    for x, z in ((74, 48), (950, 979)):
        for d in (-26, 382): h.bar((x, 271, 178), (z, 398, d), 15, wood)
    cap(h, 58, 962, 247, 178, 14, aim(h, 35, 742, 733, 771, 58, 962, 164, 192))
    # Four brick pillars, low side walls and a closed back wall.
    for a, b, o in ((69, 118, -1), (906, 955, 1)):
        for c, d in ((3, 43), (315, 354)):
            h.box(a, b, 374, 752, c, d, brick, h.front if c == 3 else brick, h.side, h.front)
            h.box(a-8, b+(13 if o < 0 else 9), 750, h.g, c-8, d+8, stone, base, above(h, 788, 'side'), stone)
        out, inn = (a+6, b-6) if o < 0 else (b-6, a+6)
        put(h, [(out, 752, 43), (out, 752, 315), (out, 566, 315), (out, 566, 43)], h.side, (o, 0, 0)); put(h, [(out+3*o, h.g, 51), (out+3*o, h.g, 307), (out+3*o, 750, 307), (out+3*o, 750, 51)], above(h, 788, 'side'), (o, 0, 0))
        put(h, [(out, 750, 51), (out, 750, 307), (out+3*o, 750, 307), (out+3*o, 750, 51)], stone, (0, 0, 1)); tiled_over(h, [(inn, h.g, 43), (inn, h.g, 326), (inn, 566, 326), (inn, 566, 43)], 3, 3, brick, (-o, 0, 0))
        # Open gable: sill beam, king post, tie beam, braces and a slatted rail before the hay.
        l, m = sorted((out, out-16*o)); side = lambda q, n: h.side(q)
        h.box(l, m, 552, 570, 40, 318, wood, None, side); h.box(l, m, 365, 384, 40, 318, wood, None, side); h.box(l, m, 256, 554, 168, 188, wood, None, side)
        for c, d in ((41, 168), (188, 317)): h.box(l, m, 493, 503, c, d, wood, None, side)
        for c, d in ((44, 112), (314, 246)): h.bar(((l+m)/2, 450, c), ((l+m)/2, 376, d), 11, wood)
        slats(h, 'side', 48, 164, 5, 502, 553, out, o, deep=10); slats(h, 'side', 194, 313, 5, 502, 553, out, o, deep=10)
    if h.far:   # brick panels between the timbers, which stand out in front of them: two posts on stone feet, a rail, braces and the wall plate
        spot = lambda x: lambda q, n=None: h.back([p+V((x*h.s, 0, 0)) for p in q])
        for a, b, m in ((116, 356, 0), (356, 382, 30), (382, 645, 0), (645, 672, -30), (672, 908, 0)):
            for y, z, k in ((374, 402, 30), (402, 543, 0), (543, 567, 26), (567, 751, 0), (751, h.g, 0)): put(h, [(a, z, 346), (b, z, 346), (b, y, 346), (a, y, 346)], lambda q, n, m=m, k=k: h.back([p+V((m*h.s, 0, -k*h.s)) for p in q]), (0, 1, 0))
        for x in (369, 660): h.box(x-11, x+11, 378, 752, 345, 358, wood, None, None, h.back); h.box(x-14, x+14, 734, 752, 345, 361, wood, None, None, h.back); h.box(x-23, x+23, 750, h.g, 345, 366, stone, None, None, h.back)
        h.box(116, 908, 546, 563, 345, 354, wood, None, None, h.back); h.box(66, 958, 376, 402, 345, 360, wood, None, None, h.back)
        for a, b in ((118, 173), (358, 298), (380, 434), (649, 592), (671, 725), (906, 852)): h.bar((a, 458, 350), (b, 398, 350), 12, wood)
    else: rear_wall(h, 116, 908, 568, h.g, 352, 3, 51, 307); tiled_over(h, [(116, 568, 352), (908, 568, 352), (908, 374, 352), (116, 374, 352)], 3, 4, red, (0, 1, 0))
    tiled_over(h, [(112, 746, 326), (912, 746, 326), (912, 577, 326), (112, 577, 326)], 7, 2, brick, (0, -1, 0)); tiled_over(h, [(112, h.g, 326), (912, h.g, 326), (912, 746, 326), (112, 746, 326)], 7, 1, h.swatch(540, 744, 638, 770), (0, -1, 0))
    for a, b in ((204, 314), (451, 580), (713, 826)): h.cover(a, b, 634, 669, h.front, 325)
    tiled_over(h, [(116, 507, 325), (908, 507, 325), (908, 355, 325), (116, 355, 325)], 5, 1, dark, (0, -1, 0))
    tiled_over(h, [(72, h.g-2, 2), (952, h.g-2, 2), (952, h.g-2, 346), (72, h.g-2, 346)], 3, 6, stone, (0, 0, 1)); put(h, [(114, h.g, 2), (912, h.g, 2), (912, h.g-2, 2), (114, h.g-2, 2)], stone, (0, -1, 0))
    # Front frame.
    h.box(113, 911, 549, 577, 6, 328, dark, h.front); h.box(66, 958, 376, 403, 4, 24, wood, h.front, None, h.front)
    for x in (364, 657):
        column(h, x, 14, [(394, 12), (732, 12), (733, 16), (749, 16), (751, 22), (h.g, 22)], sample=x)
    for a, b, n in ((118, 353, 11), (375, 646, 14), (668, 906, 11)):
        h.box(a, b, 493, 503, 4, 15, wood, h.front, None, wood); slats(h, 'front', a+3, b-3, n, 502, 550, 8, 0, deep=14)
        for x, o in ((a, 1), (b, -1)):
            h.bar((x-3*o, 455, 14), (x+56*o, 396, 14), 11, wood); h.bar((x-3*o, 628, 14), (x+50*o, 572, 14), 11, wood)
    # Hay in the loft: a bed that fills it behind the slats, and one heap in each bay.
    front_hay = [(113+794*i/12, 113+794*(i+1)/12) for i in range(12)]
    for a, b in front_hay: put(h, [(a, 549, 22), (b, 549, 22), (b, 506, 22), (a, 506, 22)], hay, (0, -1, 0))
    for x, o in ((85, -1), (939, 1)): tiled_over(h, [(x, 553, 43), (x, 553, 315), (x, 506, 315), (x, 506, 43)], 4, 1, hay, (o, 0, 0))
    tiled_over(h, [(85, 506, 22), (939, 506, 22), (939, 506, 325), (85, 506, 325)], 10, 3, hay, (0, 0, 1))
    for a, b, y in ((160, 312, 462), (392, 634, 449), (733, 872, 467)):
        c, w = (a+b)/2, (b-a)/2; rings = [[h.at(c+w*k*math.cos(t), row, 186+e*math.sin(t)) for t in ((i+.5)*math.tau/10 for i in range(10))] for row, k, e in ((507, 1.25, 145), (490, 1, 116), (y+.32*(490-y), .78, 84), (y+1, .36, 40))]
        def heap(q, n, c=c, y=y): return h.A.face('front', [(c+(p.x/h.s+h.cx-c)*.9, min(491, max(y+5, h.g-p.z/h.s+3))) for p in q]) if n.y < -.35 and n.z < .75 else hay(q, n)
        h.m.loft(rings, heap, caps=False); h.m.face(rings[-1], hay)
    # Bales, baskets, sacks and a crate on the floor.
    for a, b, y, z, d in ((152, 228, 727, 790, 228), (230, 309, 727, 790, 225), (182, 273, 686, 728, 230)): h.box(a, b, y, z, d, d+58, hay, moved(h, 0, -14 if z == 790 else 0), hay)
    for x, d, y, z, t, f in ((429, 235, 701, 774, 38, 30), (498, 215, 722, 774, 32, 25)):
        column(h, x, d, [(y+16, t), (h.g-1, f)], 8, x, caps=False, dy=-17); h.m.face([h.at(x+t*math.cos(i*math.tau/8), y+20, d+t*math.sin(i*math.tau/8)) for i in range(8)], h.dark, True)
    for x, d, y, w in ((723, 230, 713, 22), (767, 238, 698, 23)): column(h, x, d, [(y+14, 10), (y+28, 6), (y+48, w*.85), (h.g-1, w)], 6, x, dy=-15)
    h.box(795, 877, 743, 790, 215, 262, h.swatch(797, 730, 875, 774), moved(h, 0, -14), h.swatch(797, 730, 875, 774))
    for a, b in ((68, 118), (905, 955)): h.solid(a, b, 388, 0, 351)
    h.solid(118, 905, 387, 326, 351); h.solid(118, 905, 549, 0, 326, 577)
    for x in (364, 657): h.solid(x-11, x+11, 383, 3, 25, h.g)
    return h

def stick(h, a, b, thick, paint):
    """Group 2. Thin three-sided bar for rungs, stool legs and crossed rails."""
    h.m.tube([h.at(*a), h.at(*b)], thick*.62*h.s, 3, paint, False)

def straight(paint):
    """Group 2. Paint for rough rock: where a slanted face would lean the picture, the face is laid out along its own level lines round its middle."""
    def lay(q, n):
        t = V((-n.y, n.x, 0)); m = sum(q, V())/len(q)
        if t.length < .3 or abs(n.x*n.y*n.z) < .02: return paint(q, n)
        t.normalize(); a = abs(n.y) >= abs(n.x); k = 1 if (t.x if a else t.y) > 0 else -1; return paint([V((m.x+k*(p-m).dot(t), p.y, p.z)) if a else V((p.x, m.y+k*(p-m).dot(t), p.z)) for p in q], n)
    return lay

def evenly(paint):
    """Group 2. Paint for leaves and rough rock from front or back: every face is laid flat round its middle, so slanted faces are as sharp as straight ones."""
    def lay(q, n):
        if abs(n.y) > .85: return paint(q, n)
        m = sum(q, V())/len(q); t = V((-n.y, n.x, 0)); t = t.normalized() if t.length > .05 else V((1, 0, 0)); u = n.cross(t); t = -t if t.x < 0 else t; u = -u if u.z < 0 or abs(u.z) < .05 and u.y < 0 else u
        r_ = [V((m.x+(p-m).dot(t), p.y, m.z+(p-m).dot(u))) for p in q]; over = max(p.z for p in r_)-max(p.z for p in q)+.12*(1-abs(n.y)); return paint([p-V((0, 0, max(0, over))) for p in r_], n)   # never above the outline
    return lay

def cling(h, view, spans, bulge, sink=1.5):
    """Group 2. Climbing plant that lies on whatever has been built below it. spans: (row, left, right) in model columns. Its rim goes into the surface."""
    leaf = evenly(lambda q, n: h.front(q) if view == 'front' else h.back(q))
    tree = BVHTree.FromPolygons(h.m.v, h.m.f); o = -1 if view == 'front' else 1; rows = []; last = 0
    for k, (y, l, r_) in enumerate(spans):
        row = []
        for x, b in ((l, -sink), (l*.7+r_*.3, bulge), (l*.3+r_*.7, bulge), (r_, -sink)):
            p = h.at(x, y, o*2000); hit = tree.ray_cast(p, V((0, -o, 0)))[0]; row.append([x, y, None if hit is None else (hit.y-h.at(x, y, 0).y)/h.s, -sink if k in (0, len(spans)-1) else b])
        known = [c[2] for c in row if c[2] is not None] or [last]; last = known[len(known)//2]
        near = (max if o > 0 else min)([*known, *([last] if rows else [])]); rows.append([(x, y, (near if d is None else max(d, near-22) if o > 0 else min(d, near+22))+o*b) for x, y, d, b in row])
    for a, b in zip(rows, rows[1:]):
        for i in range(3): put(h, [b[i], b[i+1], a[i+1], a[i]], leaf, (0, o, .1))
        put(h, [b[0], b[3], a[3], a[0]], leaf, (0, -o, 0))
    for q, u in ((rows[0], 1), (rows[-1], -1)): put(h, q, leaf, (0, o*.1, u))

def bush(h, view, spans, face, bulge, out=None):
    """Group 2. Climbing plant as a rounded relief over the place where the picture shows it. spans: (row, left, right), with depths as left and right for the side view.
    face: rows with the place of the surface below, a depth for front and back and a column for the side view. bulge: how far its middle stands out. out: -1 on the left side."""
    at = lambda y: float(np.interp(y, *zip(*face))); out = out or (-1 if view == 'front' else 1)
    def ring(y, l, r):
        q = [(l, 2), (l*.7+r*.3, bulge), (l*.3+r*.7, bulge), (r, 2)]
        return [(c, y, at(y)+out*b) if view != 'side' else (at(y)+out*b, y, c) for c, b in q]
    rows = [ring(*s) for s in spans]; o = (out, 0, .1) if view == 'side' else (0, out, .1)
    for a, b in zip(rows, rows[1:]):
        for i in range(3): put(h, [b[i], b[i+1], a[i+1], a[i]], {'front': h.front, 'back': h.back, 'side': h.side}[view], o)

def stool(h, x, d, top, foot, half, paint):
    """Group 2. Stool with four slanting legs and crossed rungs."""
    h.box(x-half, x+half, top, top+7, d-half*.8, d+half*.8, paint)
    for a in (-1, 1):
        for b in (-1, 1): stick(h, (x+a*half*.6, top+6, d+b*half*.5), (x+a*half*.9, foot, d+b*half*.75), 7, paint)
    y = top+(foot-top)*.68
    for a in (-1, 1): stick(h, (x-a*half*.8, y, d-half*.68), (x+a*half*.8, y, d+half*.68), 5, paint)

def beach_cafe():
    h = Hull('BeachCafe', 'beach_cafe', 'beach_cafe', 5.6, wall=1297, size=2048)
    wood, plank, dark = h.swatch(684, 648, 703, 714), h.swatch(90, 731, 455, 748), h.swatch(622, 442, 643, 490); straw = h.swatch(400, 385, 640, 420)
    plaster, green = h.swatch(1303, 598, 1392, 728, 'side'), h.swatch(784, 498, 828, 580)
    # Fade the plaster behind the pots into the surrounding wall. Preserve the
    # door jambs, shutters and the tendrils in the upper part of each view.
    src = h.A.rgb.copy()
    # Keep the original jar for the three pots in the unused side railing.
    x, y, sx, sy, x0, y0, *_ = h.A.at['side']
    i, j = round(x+(1080-x0)*sx), round(y+(641-y0)*sy)
    w, off = round(74*sx), round(326*sx)
    h.A.rgb[j:j+round(91*sy), i:i+w] = src[j:j+round(91*sy), i+off:i+off+w]
    px, py, k, v, l, t, *_ = h.A.at['back']
    for view, a, b, upper, lower in (('front', 89, 175, 527, 731), ('front', 89, 288, 620, 731),
                                    ('back', 88, 192, 529, 731), ('back', 824, 916, 532, 731),
                                    ('side', 1409, 1464, 556, 731), ('left', 1075, 1131, 550, 731)):
        x, y, sx, sy, x0, y0, *_ = h.A.at[view]
        j, i = np.mgrid[int(y+(upper-y0)*sy):int(y+(lower-y0)*sy), int(x+(a-x0)*sx):int(x+(b-x0)*sx)]
        dx, dy = (i-x)/sx+x0-a, (j-y)/sy+y0-upper
        ii = (px+((403 if a < 800 else 579)-l+56*dx/(b-a))*k).astype(int)
        jj = (py+(459-t+181*dy/(lower-upper))*v).astype(int)
        w = np.clip(np.minimum(dy/16, (b-a-dx)/10 if a < 800 or view == "left" else dx/10), 0, 1)
        if view in ('side', 'left'):
            # Leave the sill and the lattice whole.
            w *= np.clip((dy-44)/9, 0, 1) + np.clip((dx-9 if view == 'side' else 45-dx)/8, 0, 1)*np.clip((53-dy)/9, 0, 1)
        h.A.rgb[j, i] += w[..., None]*(src[jj, ii]-h.A.rgb[j, i])
    for name, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25))):
        im = bpy.data.images[name]
        pixels = np.ones((h.A.size, h.A.size, 4), np.float32)
        pixels[:, :, :3] = rgb[::-1]
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        im.pack()
    # One overhead projection keeps both sprays of flowers continuous across the hips.
    def sky(q, n=None):
        # Align the ridge in the sheet with the real bamboo pole.
        return h.A.face('top', [(806+(h.cx+p.x/h.s-32)*692/934,
                               float(np.interp(p.y/h.s, (-247, -8, 38, 209), (400, 241, 209, 80)))) for p in q])
    thatch(h, [((190, 803, -8, 38, 243), (121, 875, -112, 112, 306), (sky,)*4, 318, 325),
               ((134, 862, -98, 96, 306), (68, 928, -186, 164, 358), (sky,)*4, 371, 376),
               ((78, 918, -176, 153, 358), (33, 965, -246, 208, 414), (sky,)*4, 421, 428)], 13, straw, wrap=sky)
    pole = aim(h, 907, 210, 1387, 238, 187, 805, 0, 30); h.m.tube([h.at(x, 234, 15) for x in (187, 805)], 12*h.s, 8, lambda q, n: h.side(q) if abs(n.x) > .9 else pole(q) if n.z > .5 else h.front(q))
    h.bar((97, 550, -5), (97, 731, -5), 12, wood)
    # Room: plastered walls, a counter towards the porch and shelves behind it.
    facade(h, 'front', 90, 306, 426, 731, 0)
    for x in (90, 910):
        put(h, [(x, 731, 0), (x, 731, 163), (x, 426, 163), (x, 426, 0)], h.side, (x-h.cx, 0, 0))
    if h.far:
        rear_wall(h, 90, 910, 426, 731, 163, 1, 0, 163)
        for a, b in ((420, 538), (173, 289)): h.box(a, b, 611, 624, 162, 172, h.swatch(180, 609, 264, 617), None, None, h.back)
        for a, b, y, z, o in ((664, 803, 503, 524, 9), (669, 683, 523, 731, 6), (781, 795, 523, 731, 6), (599, 617, 426, 731, 6), (339, 357, 426, 731, 6), (597, 619, 480, 502, 9), (337, 359, 480, 502, 9)): h.box(a, b, y, z, 162, 163+o, wood, None, None, h.back)
        for x in (919, 664, 321, 68): column(h, x, 172, [(640, 11), (646, 10), (731, 11)], sample=76); column(h, x, 172, [(621, 4), (628, 9), (640, 5)], 6, 76)
        for a, b in ((321, 664), (68, 321)):
            n = 3 if b == 664 else 2; h.bar((a, 652, 172), (b, 652, 172), 9, wood); h.bar((a, 722, 172), (b, 722, 172), 7, wood)
            for i in range(n):
                p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n; stick(h, (p, 657, 172), (q, 718, 172), 7, wood); stick(h, (p, 718, 172), (q, 657, 172), 7, wood)
                if i: stick(h, (p, 652, 172), (p, 731, 172), 10, wood)
    else: tiled_over(h, [(90, 731, 163), (910, 731, 163), (910, 426, 163), (90, 426, 163)], 5, 2, plaster, (0, 1, 0))
    for x in () if h.far else (300, 700): put(h, [(x+53, 594, 165), (x-53, 594, 165), (x-53, 455, 165), (x+53, 455, 165)], lambda q, n, x=x: h.A.face('side', [(1358-(h.cx+p.x/h.s-x), h.g-p.z/h.s) for p in q]), (0, 1, 0))
    facade(h, 'front', 306, 910, 585, 731, 0, [(306, 494, 592, 731, 188, 0), (494, 500, 592, 731, 12, 0), (682, 910, 592, 731, -180, 0), (680, 714, 592, 731, -40, 0), (890, 910, 585, 731, across(h, 890, 6))])
    h.box(306, 894, 585, 592, -7, 60, plank, h.front)
    facade(h, 'front', 306, 890, 426, 586, 60, [(306, 890, 420, 497, dark), (318, 447, 464, 586, green), (752, 880, 464, 586, green), (476, 492, 497, 586, -17, 0), (698, 714, 497, 586, 18, 0), (660, 698, 545, 586, -60, 0), (738, 752, 545, 586, -20, -30), (500, 650, 512, 557, dark)])
    for x, o in ((306, 1), (890, -1)): put(h, [(x, 586, 0), (x, 586, 60), (x, 426, 60), (x, 426, 0)], dark, (o, 0, 0))
    h.box(306, 890, 426, 441, 0, 12, plank); h.box(500, 652, 556, 563, 38, 60, dark, h.front); h.box(492, 745, 495, 503, 46, 60, dark, h.front); h.box(650, 657, 503, 586, 46, 60, dark, h.front); h.box(890, 910, 420, 731, -19, 0, h.side, dark, h.side)
    for x, w, y in ((518, 13, 526), (545, 12, 528), (573, 13, 517), (606, 13, 520), (635, 12, 523)): column(h, x, 49, [(y+2, w-3), (y+13, w), (556, w-1)], 5, x)
    for x, y, w in ((397, 546, 15), (677, 558, 15), (762, 551, 16)): column(h, x, 26, [(y, 3), (y+5, w), (585, w)], 6, x)
    column(h, 354, 26, [(541, 4), (549, 17), (560, 20), (585, 19)], 7, 354)
    for a, b in (((338, 549), (341, 531)), ((340, 530), (369, 530)), ((368, 531), (370, 549)), ((338, 566), (329, 554))): stick(h, (*a, 26), (*b, 26), 5, h.swatch(340, 550, 370, 575))
    h.box(414, 465, 571, 585, 20, 32, h.swatch(420, 573, 460, 583), h.front); h.box(421, 458, 558, 571, 20, 32, h.swatch(420, 573, 460, 583), h.front)
    column(h, 860, 26, [(550, 8), (566, 26), (568, 30), (585, 19)], 7, 860)
    h.box(175, 269, 608, 618, -9, 1, h.swatch(180, 609, 264, 617), h.front)
    for x, o in ((90, -1), (910, 1)): h.box(*sorted((x, x+8*o)), 581, 591, 42, 113, h.swatch(1342, 582, 1408, 590, 'side'), None, h.side)
    # Porch: posts, beams, brackets, lamps.
    post = [(420, 8), (478, 8), (479, 11.5), (487, 11), (497, 9), (498, 8), (640, 8)]
    for x in (297, 484, 706, 902): column(h, x, -194, post, sample=x, caps=False); column(h, x, -194, [(640, 8), (731, 8)], sample=x, caps=False, dy=-110)
    h.box(287, 913, 420, 439, -202, -186, plank, h.front)
    for x in (297, 902): h.box(x-7, x+7, 420, 440, -186, 0, plank, None, h.side)
    curl = [(0, 438), (42, 438), (36, 447), (25, 451), (20, 463), (8, 468), (4, 478), (0, 478)]
    for x, o in ((305, 1), (476, -1), (492, 1), (698, -1), (714, 1), (894, -1)): h.push([(x+o*u, y) for u, y in curl], -198, -191, back='front', sides=wood, top=wood, under=wood)
    for x in (297, 902):
        for d, o in ((-186, 1), (-19 if x == 902 else 0, -1)): h.section(x-3, x+3, [(d+o*u, y+1) for u, y in curl], wood)
    lamp = [(470, 6), (481, 12), (494, 25)]
    for x in (387, 592, 809): stick(h, (x, 426, -95), (x, 472, -95), 4, h.swatch(383, 471, 391, 476)); column(h, x, -95, lamp, 7, x, caps=False); h.m.face([h.at(x+25*math.cos(-i*math.tau/7), 493, -95+25*math.sin(-i*math.tau/7)) for i in range(7)], h.dot(x, 492), True)
    # Tables with flowers and four stools each.
    for x, sample in ((379, 379), (805, 805)):
        h.box(x-59, x+59, 632, 642, -146, -39, h.swatch(330, 633, 430, 641), h.front, h.side); h.box(x-45, x+45, 642, 652, -130, -55, wood)
        for a in (-37, 37):
            for d in (-122, -63): column(h, x+a, d, [(650, 6), (731, 6)], sample=x-31, caps=False)
        column(h, x, -92, [(608, 9), (623, 10), (633, 6)], 6, x, caps=False); leaves(h, x, 614, -92, 4, 24, 9, h.swatch(80, 563, 88, 575), .6); leaves(h, x, 612, -92, 5, 19, 24, h.swatch(365, 595, 376, 606), .1, .5)
        for a, d in ((-65, -92), (8, -165), (70, -92), (0, -25)): stool(h, x+a, d, 667, 731, 23, wood)
    # Rail with ball posts, open at the steps.
    for x, d in ((76, -224), (274, -224), (487, -224), (692, -224), (934, -224), (76, 8), (934, 8)):
        column(h, x, d, [(640, 11), (646, 10), (731, 11)], sample=76 if x == 274 else x); column(h, x, d, [(621, 4), (628, 9), (640, 5)], 6, 76 if x == 274 else x)
    for a, b in (((76, -224), (274, -224)), ((274, -224), (487, -224)), ((692, -224), (934, -224)), ((76, -224), (76, 8)), ((934, -224), (934, 8))):
        m = ((a[0]+b[0])/2, (a[1]+b[1])/2); stick(h, (m[0], 650, m[1]), (m[0], 732, m[1]), 9, wood)
        for y, t in ((650, 9), (719, 6)): h.bar((a[0], y, a[1]), (b[0], y, b[1]), t, wood)
        for p, q in ((a, m), (m, b)): stick(h, (p[0], 655, p[1]), (q[0], 716, q[1]), 6, wood); stick(h, (p[0], 716, p[1]), (q[0], 655, q[1]), 6, wood)
    # Plants in jars.
    leaf = h.swatch(80, 563, 88, 575)
    for x, d, sample, view, k in ((112, -70, 113, 'front', 1), (936, 140, 146, 'side', .85), *(((66, 140, 146, 'side', .85),) if h.far else ())):
        if view == 'front': column(h, x, d, [(660, 23), (666, 22), (672, 18), (690, 26), (728, 17)][:3]+[(672, 18), (690, 25), (731, 17)], 8, 1117, 'side'); leaves(h, x, 664, d, 7, 62, 112, leaf)
        else: column(h, x, d, [(657, 16), (665, 16), (684, 23), (731, 14)], 8, 1117, 'side'); leaves(h, x, 662, d, 7, 48, 90, leaf, turn=.4)
    # Deck on short posts and stones, dark joists below it, three real steps with cheeks.
    plinth(h, 57, 951, 731, 749, -240, 178, h.front, h.side, plank, 2, 10, (90, 910, 0, 163))
    h.box(66, 944, 748, 767, -232, 171, plank, h.front, h.side, plank); h.box(100, 908, 766, 788, -200, 140, dark, h.front, h.side, dark)
    for x, ds in ((87, (-217, -16)), (274, (-217, -16)), (922, (-217, -16)), (76, (152,)), (323, (152,)), (666, (152,)), (911, (152,))) if h.far else ((87, (-217, -16, 152)), (274, (-217, -16, 152)), (922, (-217, -16, 152))):
        for d in ds:
            column(h, x, d, [(748, 14), (782, 14)], sample=min((87, 274, 922), key=lambda v: abs(v-x)), caps=False); h.box(x-22, x+22, 781, h.g, d-22, d+22, h.swatch(68, 783, 106, 801), h.front if d < 0 else None, h.side if d != -16 else None, h.back if h.far and d > 0 else None)
            h.solid(x-22, x+22, 749, d-22, d+22)
    for a, b, y, d in ((480, 708, 751, -261), (463, 725, 772, -281), (460, 729, 794, -301)): h.box(a, b, y, h.g, d, d+22, plank, above(h, 801), plank); h.solid(a, b, y, d, d+20)
    for a, b in ((467, 481), (707, 720)): h.section(a, b, [(-239, 736), (-239, 774), (-280, 774), (-272, 758)], wood, wood)
    h.solid(57, 951, 731, -240, 178, 749); h.solid(90, 910, 420, 0, 163, 731)
    for x in (297, 484, 706, 902): h.solid(x-9, x+9, 420, -203, -185, 731)
    for x, e in ((76, 487), (692, 934)): h.solid(x, e, 645, -228, -220, 731)
    for x in (76, 934): h.solid(x-4, x+4, 645, -224, 8, 731)
    return h


def office():
    h = Hull('Office', 'office', 'office', 17, wall=1146)
    # Clean paint first: windows, wall and plinth without plants, pots and brackets.
    pier, red = art(h, 62, 704, 103, 846), art(h, 66, 852, 112, 878); long = np.concatenate([red, red[:, ::-1]]*3, 1)
    spare(h, 'fern', art(h, 110, 794, 168, 850)); spare(h, 'palm', art(h, 372, 770, 446, 838)); spare(h, 'jar', art(h, 392, 838, 432, 878)); spare(h, 'plinth', long, .8*h.A.at['front'][2]); spare(h, 'bloom', art(h, 204, 814, 242, 834)); spare(h, 'vine', art(h, 252, 848, 270, 870)); spare(h, 'bracket', cleaned(art(h, 1114, 717, 1146, 752)))
    for a, b in ((118, 384), (699, 962)): stamp(h, art(h, a, 766, b, 792), a, 792, b, 852); stamp(h, fit(long, 28, b-a), a, 851, b, 879)
    stamp(h, art(h, 238, 742, 254, 768), 370, 768, 386, 852); stamp(h, art(h, 829, 742, 846, 768), 697, 768, 713, 852); stamp(h, pier, 60, 720, 118, 851); stamp(h, pier[:, ::-1], 963, 720, 1017, 851)
    for a, b in ((387, 454), (627, 696)): stamp(h, pier, a, 718, b, 851); stamp(h, red, a, 851, b, 879)
    plaster, band, clay = h.swatch(1220, 660, 1250, 675, 'side'), h.swatch(1222, 676, 1410, 694, 'side'), h.swatch(4, 3, 300, 23, 'plinth')
    # Body: the windows lie back, corners, pillars and floor bands stand before them.
    slab(h, 60, 1018, 190, h.g, 7, 335, plaster, h.front, skip='lrbt')
    for x, k in ((60, 'r'), (1018, 'l')): slab(h, *((60, 61) if x == 60 else (1017, 1018)), 190, h.g, 0, 335, plaster, None, h.side, skip='ftub'+k)
    rear(h, 60, 1018, 190, h.g, 335, [(1146, 1481), (1481, 1146), (1146, 1481)])
    for a, b in ((60, 140), (935, 1018)): slab(h, a, b, 190, 700, 0, 7.4, plaster, h.front, skip='bt'+('l' if a == 60 else 'r'))
    for a, b in ((60, 118), (960, 1018)): slab(h, a, b, 700, h.g, 0, 7.4, plaster, h.front, skip='bt'+('l' if a == 60 else 'r'))
    for a, b in ((257, 283), (393, 418), (529, 554), (665, 690), (801, 826)): slab(h, a, b, 190, 672, 2, 7.4, plaster, h.front, skip='btu')
    for y0, y1 in ((293, 318), (419, 443), (545, 570), (672, 700)): slab(h, 57, 1021, y0, y1, -3, 338, band, h.front, h.side, h.back if h.far else wear(h, 1220, y0+1, 1412, y1-1, 'side'))
    for y0, y1 in ((187, 198), (314, 323), (440, 449), (565, 575)): slab(h, 140, 935, y0, y1, -10, 7.4, clay, h.front, skip='b' if y0 > 200 else '')
    for y in (193, 318, 444, 570, 717):
        tile = wear(h, 1254, y+1, 1378, y+10, 'side')
        for x in (60, 1018): slab(h, x-8 if x == 60 else x-.5, x+.5 if x == 60 else x+8, y, y+11, 107, 233, clay, clay, tile, clay)
        for k in () if h.far else (.5, 1.5, 2.5): c = 60+958*(k/3); slab(h, c-60, c+60, y, y+11, 334.5, 343, clay, None, clay, tile, skip='f')
    roof = deck(h, 805, 631, 1501, 855, 57, 1021, -3, 338)
    crown(h, 57, 1021, 148, 191, -3, 338, (50, 53, 51, 46), 172, h.front, h.side, h.back if h.far else wear(h, 240, 150, 830, 184), roof, band, roof); slab(h, 57, 1021, 190, 191, -3, 338, band, skip='flrbt')
    slab(h, 754, 820, 160, 172.4, 186, 248, plaster, top=roof)
    for x in (872, 889): handrail(h, [(x, 168, 48), (x, 168, 292)], 9, roof)
    # Back: red ledges over the windows, pipes, meters and box, on the left wall the cooler with its pipes.
    if h.far:
        for y0, y1 in ((191, 199), (318, 323.5), (443, 449.5), (570, 575)): stuck(h, 'back', 143, y0, 937, y1, 335, 9)
        for q in ((265, 706, 618, 719), (243, 720, 270, 852), (144, 702, 254, 711)): stuck(h, 'back', *q, 335, 6)
        for q in ((602, 757, 643, 815), (519, 756, 546, 796), (554, 756, 580, 796)): stuck(h, 'back', *q, 335, 12)
        stuck(h, 'left', 1313, 484, 1360, 523, 60, 16); stuck(h, 'left', 1348, 204, 1365, 484, 60, 6)
    # Entrance: frame, canopy on four brackets, two jars.
    for a, b in ((387, 456), (624, 696)): slab(h, a, b, 700, h.g, 0, 7.4, plaster, h.front, skip='bt')
    slab(h, 456, 624, 700, 746, 0, 7.4, plaster, h.front, skip='blrt')
    slab(h, 383, 697, 691, 717, -54, .5, clay, h.front, h.side, top=wear(h, 1070, 855, 1235, 902, 'top'))
    for x in (407, 427, 638, 659): h.section(x, x+15, [(.5, 716.5), (-32, 716.5), (-32, 726), (-17, 740), (-9, 752), (.5, 752)], clay, place(h, 'bracket', -32, 717))
    leaf, tall, vine, flower = ((26, 38), (36, 38), (15, 10)), ((33, 58), (41, 58), (24, 14)), ((3, 3), (15, 3), (9, 20)), ((8, 14), (28, 14), (18, 3))
    for x in (412, 669):
        potted(h, x, -42, [(h.g, 11), (864, 17), (846, 14), (838, 16)], 'jar', h.dark); blades(h, x, 842, -42, 52, 6, tall, .2, 1.1, .3, 'palm'); blades(h, x, 842, -42, 66, 5, tall, .6, 2.6, .24, 'palm')
    # Planters: box, planting, leaves, flowers and vines.
    for a, b, q in ((118, 384, (846, 866, 1006, 896)), (699, 962, (1300, 866, 1460, 896))):
        slab(h, a, b, 850, h.g, -57, 7.4, clay, wear(h, 2, 1, 322, 25, 'plinth'), clay, skip='b'); slab(h, a+4, b-4, 842, 850.4, -53, 7.4, wear(h, q[0], 878, q[2], 896, 'top'), None, None, None, skip='bu')
        h.m.face([h.at(x, 841.5, d) for x, d in ((a+4, -53), (b-4, -53), (b-4, 7.4), (a+4, 7.4))], wear(h, *q, 'top'), True)
        for x, l, kind in ((140, 44, 0), (187, 26, 0), (224, 30, 1), (264, 34, 0), (303, 28, 1), (335, 28, 1), (365, 26, 0)):
            x = x if a == 118 else 1080-x
            blades(h, x, 848, -28, l*1.15, 7, leaf, x, 1.0, .45, 'fern', True)
            if kind: blades(h, x, 831, -30, 15, 5, flower, x, .5, .9, 'bloom', True)
        for x in (135, 264, 310, 372): x = x if a == 118 else 1080-x; blades(h, x, 847, -56.5, 26, 3, vine, -math.pi/2-.8, -2.2, .6, 'vine', True)
        h.solid(a, b, 847, -57, 0)
    h.solid(60, 1018, 148, 0, 335)
    repaint(h); return h

def mall():
    h = Hull('Mall', 'mall', 'mall', 13, wall=1186); k = .8*h.A.at['front'][2]
    # Clean paint: glass, wall and plinth without plants, pots and planters.
    red = art(h, 55, 775, 95, 806); cream = art(h, 57, 655, 94, 768); spare(h, 'plinth', tiled(red, 160), k)
    for n, q in (('fern', (84, 404, 134, 470)), ('ruby', (152, 736, 196, 778)), ('palm', (333, 685, 405, 752)), ('jar', (351, 752, 391, 795)), ('box', (128, 780, 311, 806)), ('daisy', (258, 743, 296, 766))): spare(h, n, art(h, *q))
    for a, b in ((100, 332), (768, 997)): stamp(h, art(h, a, 366, b, 402)[::-1], a, 402, b, 438); stamp(h, art(h, a, 510, b, 551)[::-1], a, 551, b, 592); stamp(h, art(h, a, 682, b, 734)[::-1], a, 734, b, 800)
    for l, r, a, b in ((182, 274, 97, 334), (846, 914, 765, 1000)):
        for t, u in ((437, 486), (593, 652)): stamp(h, tiled(art(h, l, t, r, u), b-a), a, t, b, u)
    for l, a in ((58, 84), (341, 332), (1022, 1000), (751, 760)): stamp(h, art(h, l, 395, l+8, 660), a, 395, a+13 if a in (84, 1000) else a+9, 660)
    for a, b in ((336, 411), (690, 767)): stamp(h, tiled(cream, b-a), a, 666, b, 772); stamp(h, tiled(red, b-a), a, 773, b, h.g)
    for a, b in ((106, 331), (770, 992)): stamp(h, art(h, 98, 801, 104, 807), a, 801, b, 808)
    stamp(h, art(h, 1194, 334, 1202, 800), 1184, 334, 1192, 800, 'side'); strips = [(1187, 1493), (1493, 1187), (1187, 1493)]
    if h.far: stamp(h, tiled(picture('buildings/mall_back.webp')[262:809, 1370:1381], 15), 1381, 262, 1396, 809, 'left')   # its wall ends earlier; plants stood on the edge
    for a, b in ((96, 101), (995, 1001)): [stamp(h, stacked(art(h, a, t-24, b, t), u-t), a, t, b, u) for t, u in ((402, 437), (551, 592), (734, 778))]
    plaster, band, clay = h.swatch(1435, 480, 1485, 595, 'side'), h.swatch(1196, 453, 1350, 462, 'side'), h.swatch(3, 3, 156, 28, 'plinth')
    # Peacock Court. Merchandise and the escalator hall show through the glazing.
    details = picture('buildings/mall_retail.webp')
    def shop(l, t, r, b):
        k = details.shape[1]/540
        return details[round(t*k):round(b*k), round(l*k):round(r*k)]
    stamp(h, shop(51, 31, 247, 348), 411, 335, 690, 809)
    stamp(h, shop(302, 142, 525, 235), 99, 652, 332, 779)
    stamp(h, shop(302, 249, 525, 342), 769, 652, 998, 779)
    stamp(h, shop(298, 24, 531, 76), 411, 267, 690, 335)
    spare(h, 'parking', shop(347, 89, 480, 128), .24)
    # Bring the fascia forward. Recess the sliding doors below the canopy.
    slab(h, 410, 691, 267, 335, -31, -24.6, clay, h.front)
    slab(h, 852, 944, 614, 642, -34, -28, clay, wear(h, 1, 1, 376, 109, 'parking'))
    for x in (412, 550, 688):
        slab(h, x-3, x+3, 661, h.g, -20, -8, band)
    for a, b in ((165, 269), (829, 933)):
        slab(h, a, b, 786, 790, -72, -49, clay)
        for x in (a+5, b-12):
            slab(h, x, x+7, 789, h.g, -69, -52, plaster)
        h.solid(a, b, 786, -72, -49)
    # Wings: glass lies back, corner piers, rings and planter bands stand before it.
    for a, b in ((97, 334), (766, 1000)): slab(h, a, b, 322, h.g, 7, 9, plaster, h.front, skip='lrbtu')
    for x, q in ((53, 'r'), (1042, 'l')): slab(h, x, x+1, 322, h.g, 0, 309, plaster, None, h.side, skip='ftub'+q)
    rear(h, 53, 1043, 322, h.g, 309, strips)
    for a, b in ((53, 97), (1000, 1043)): slab(h, a, b, 322, h.g, 0, 7.4, plaster, h.front, skip='bt'+('l' if a == 53 else 'r'))
    for y0, y1 in ((322, 333), (451, 464), (604, 616)): slab(h, 50, 1046, y0, y1, -4, 312, band, h.front, h.side, skip='b'); rear(h, 50, 1046, y0, y1, 312, strips)
    for a, b in ((97, 334.4), (765.6, 1000)):
        for y0, y1 in ((437, 485), (593, 651)): slab(h, a, b, y0, y1, -29, 7.4, plaster, h.front, skip='b')
    # Middle block: pillars, beam and the glass wall between them.
    for a, b in ((334, 411), (690, 767)):
        slab(h, a, b, 267, 773, -25, 7.4, plaster, h.front, skip='tu'); slab(h, a-1, b+1, 772, h.g, -28, 7.4, clay, h.front)
    slab(h, 411, 690, 267, 336, -25, -14.6, plaster, h.front, skip='bltr'); slab(h, 411, 690, 335, 662, -15, -14, plaster, h.front, skip='lrbtu')
    slab(h, 411, 690, 661.8, h.g, -9, -8, plaster, h.front, skip='lrbtu')
    slab(h, 327, 773, 242, 268, -38, 21, band, h.front, place(h, 'side', -h.w, 0), band, top=wear(h, 248, 331, 538, 351, 'top'))
    sole(h, 53, 1043, 0, 309); sole(h, 411, 690, -15, 7)
    # Roofs: low parapets round three roofs, higher corners.
    roof = deck(h, 35, 128, 733, 347, 50, 1046, -2, 311)
    crown(h, 51, 1045, 262, 322, -1, 310, (50, 50, 37, 28), 282, h.front, h.side, None, roof, plaster, roof); rear(h, 51, 1045, 262, 322, 310, strips)
    for a, b in ((345, 366), (756, 773)): slab(h, a, b, 264, 282.4, 36, 282, plaster, top=roof, skip='fbu')
    for a, b in ((49, 100), (997, 1047)): slab(h, a, b, 254, 272, -3, 45, band, h.front, h.side, top=wear(h, 37, 318, 70, 344, 'top'))
    pipe = lambda *q: handrail(h, q, 8, wear(h, 559, 170, 566, 260, 'top'))
    pipe((803, 279, 271), (803, 279, 69), (856, 279, 69))
    # Canopy of glass on two rods.
    slab(h, 358, 743, 645, 662, -97, -14.6, h.swatch(420, 648, 700, 653), h.front, place(h, 'side', -h.w, 0), top=wear(h, 262, 356, 525, 396, 'top'))
    for x, u in ((401, 376), (698, 723)): handrail(h, [(x, 588, -24), (u, 647, -78)], 7, wear(h, 560, 170, 565, 260, 'top'))
    # Back: two piers, band over the ground floor and copper pipes.
    if h.far:
        for a, b in ((337, 376), (726, 764)): stuck(h, 'back', a, 262, b, 809, 309, 5)
        for a, b in ((97, 336), (377, 725), (765, 1001)): stuck(h, 'back', a, 637, b, 649, 309, 3, 'lr')
        for q in ((148, 654, 162, 772), (163, 759, 305, 773), (934, 654, 948, 758), (934, 758, 969, 774)): stuck(h, 'back', *q, 309, 7)
    # Planting.
    leaf, tall, crimson, white = ((22, 34), (32, 34), (8, 8)), ((33, 58), (41, 58), (25, 12)), ((18, 34), (27, 34), (22, 6)), ((14, 12), (26, 12), (19, 4))
    for x in (371, 729): slab(h, x-21, x+21, 795, h.g, -66, -27.6, clay); potted(h, x, -47, [(795, 11), (778, 19), (762, 17), (752, 20)], 'jar', h.dark, False); blades(h, x, 755, -47, 58, 8, tall, .3, 1.5, .5, 'palm'); h.solid(x-21, x+21, 752, -66, -27)
    vine = lambda x, y, d, l: blades(h, x, y, d, l, 3, leaf, -math.pi/2-.8, -2.4, .55, 'fern', True)
    for x, y, red_ in ((109, 437, 0), (148, 437, 1), (308, 437, 0), (117, 593, 0), (157, 593, 1), (298, 593, 0), (791, 437, 0), (823, 437, 1), (934, 437, 0), (975, 437, 0), (793, 593, 0), (824, 593, 0), (934, 593, 0), (975, 593, 0)):
        blades(h, x, y+3, -16, 38, 7, crimson if red_ else leaf, x, 1.1, .6, 'ruby' if red_ else 'fern', True); vine(x, y+2, -28.5, 38)
    for a, b, q in ((127, 311, (82, 351, 238, 388)), (790, 969, (549, 351, 686, 388))):
        slab(h, a, b, 779, h.g, -47, 7.4, plaster, wear(h, 2, 1, 181, 25, 'box'), plaster, skip='b'); slab(h, a+4, b-4, 772, 779.4, -43, 7.4, wear(h, q[0], 372, q[2], 388, 'top'), top=wear(h, *q, 'top'), skip='bu')
        for x, kind in ((140, 0), (175, 1), (207, 0), (237, 0), (275, 2), (303, 0)): x = x if a == 127 else 1096-x; blades(h, x, 776, -22, 42 if kind == 1 else 32, 7, crimson if kind == 1 else leaf, x, 1.0, .5, 'ruby' if kind == 1 else 'fern', True); kind == 2 and blades(h, x, 760, -26, 15, 5, white, x, .4, .9, 'daisy', True)
        h.solid(a, b, 771, -47, 0)
    h.solid(53, 1043, 254, 0, 309); h.solid(334, 411, 242, -25, 0); h.solid(690, 767, 242, -25, 0); h.solid(411, 690, 335, -9, 0)
    repaint(h); return h

def city_shops():
    h = Hull('CityShops', 'city_shops', 'city_shops', 11, wall=1127); k = .8*h.A.at['front'][2]
    # Clean paint: glass, pillars, ledges and side without plants, pots and lamps.
    red = art(h, 598, 902, 642, 926)
    for n, q in (('fern', (106, 344, 190, 405)), ('ruby', (411, 349, 472, 405)), ('sun', (182, 368, 222, 398)), ('vine', (188, 392, 246, 478)), ('palm', (56, 811, 146, 891)), ('pot', (78, 890, 119, 931)), ('rose', (361, 831, 426, 891)), ('lamp', (85, 756, 104, 798)), ('moss', (244, 393, 318, 404))): spare(h, n, art(h, *q))
    spare(h, 'trough', tiled(art(h, 835, 406, 892, 428), 250), k); spare(h, 'plinth', tiled(red, 90), k)
    copy = lambda l, t, r, b, dx: stamp(h, art(h, l+dx, t, r+dx, b), l, t, r, b)
    for l, r, dx in ((196, 246, 58), (440, 492, 90), (765, 803, 60)): copy(l, 429, r, 449, dx)
    for l, r, dx in ((196, 246, 290), (440, 492, -290), (765, 803, -290)): copy(l, 449, r, 486, dx)
    for l, r, dx in ((196, 242, 56), (470, 520, 56), (785, 834, 58)): copy(l, 634, r, 672, dx)
    for a, b in ((119, 369), (411, 658), (698, 948)):
        stamp(h, stacked(art(h, a, 299, b, 343), 62), a, 343, b, 405); stamp(h, stacked(art(h, a, 508, b, 551), 60), a, 551, b, 611)
    stamp(h, stacked(art(h, 100, 296, 119, 342), 86), 100, 342, 119, 428); stamp(h, stacked(art(h, 100, 500, 119, 549), 82), 100, 549, 119, 631)
    for x in (366, 655, 696): stamp(h, stacked(art(h, x, 296, x+6, 342), 86), x, 342, x+6, 428); stamp(h, stacked(art(h, x, 500, x+6, 549), 82), x, 549, x+6, 631)
    for a, b, t, l, r in ((71, 118, 811, 118, 147), (948, 992, 811, 920, 948), (369, 411, 828, 358, 428), (659, 701, 828, 650, 720)):
        stamp(h, stacked(art(h, l, t-26, r, t), 893-t), l, t, r, 893); stamp(h, stacked(art(h, a, 799, b, 811), 885-(t-1)), a, t-1, b, 885); stamp(h, tiled(red, b-a), a, 885, b, 931)
        stamp(h, stacked(art(h, a, 799, b, 811), 46), a, 754, b, 800)
    stamp(h, stacked(art(h, 1139, 262, 1159, 340), 90), 1138, 340, 1159, 430, 'side'); stamp(h, stacked(art(h, 1139, 462, 1159, 545), 92), 1138, 545, 1159, 634, 'side')
    stamp(h, stacked(art(h, 1123, 690, 1159, 752), 118), 1121, 752, 1159, 870, 'side'); stamp(h, tiled(art(h, 1160, 866, 1250, 930), 38), 1121, 866, 1159, 930, 'side')
    plaster, band, clay = h.swatch(1300, 285, 1420, 360, 'side'), h.swatch(1255, 637, 1360, 653, 'side'), h.swatch(3, 3, 87, 21, 'plinth')
    strips = [(1160, 1471), (1471, 1160), (1160, 1471)]
    # Walls: glass lies back, pillars and three ledges run round.
    slab(h, 118, 948, 241, 635, 22, 24, plaster, h.front, skip='lrbtu'); slab(h, 118, 948, 655, h.g, 20, 24, plaster, h.front, skip='lrbtu')
    for x, q in ((71, 'r'), (992, 'l')): slab(h, x, x+1, 241, 634.6, 12, 345, plaster, None, h.side, skip='ftub'+q); slab(h, x, x+1, 654.6, h.g, -5, 345, plaster, None, h.side, skip='ftub'+q)
    if h.far:
        # The back has the same bays: glass lies back behind planters, pillars and door walls stand before it.
        col = there(h)[0]; far = picture('buildings/city_shops_back.webp'); bays = ((112, 369), (406, 662), (700, 958)); lay = lambda a, *q: stamp(h, a, *q, 'back')
        for dy in (0, 207):
            for a, b in bays:
                lay(stacked(far[297+dy:341+dy, a:b], 43), a, 341+dy, b, 384+dy); lay(tiled(fit(far[386:393, 240:300], 22, 60), b-a), a, 385+dy, b, 407+dy)
            for a, b in ((94, 112), (369, 375), (662, 667), (958, 963)): lay(stacked(far[290+dy:340+dy, a:b], 66), a, 342+dy, b, 408+dy)
        for a, b in bays: lay(tiled(far[428:462, 262:362], b-a), a, 428, b, 462); a = max(a, 130); lay(tiled(far[634:674, 131:179], b-a), a, 634, b, 674)
        for t, u, v in ((340, 429, 255), (545, 634, 462)): stamp(h, stacked(tiled(far[v:v+82, 1379:1390], 32), u-t), 1376, t, 1408, u, 'left')
        stamp(h, stacked(tiled(far[680:718, 1380:1406], 48), 205), 1376, 681, 1424, 886, 'left'); stamp(h, tiled(far[888:930, 1330:1372], 48), 1376, 886, 1424, 931, 'left')
        shade, post = wear(h, 374, 242, 402, 330, 'back'), wear(h, 354, 175, 396, 212, 'back')
        for a, dx in ((205, 32), (448, 44), (784, 31)): lay(far[462:484, a+dx:a+dx+30], a, 462, a+30, 484)
        slab(h, col(958), col(112), 241, 635, 330, 331, plaster, None, None, h.back, skip='flrtu'); slab(h, 71, 993, 655, h.g, 341, 342, plaster, None, None, h.back, skip='flrtu')
        for a, b, e in ((1004, 958, 'l'), (700, 662, ''), (406, 369, ''), (112, 60, 'r')): slab(h, max(71, col(a)), min(993, col(b)), 240.6, 634.6, 331, 345, shade, None, None, h.back, skip='ftu'+e)
        for a, b, e in ((1004, 956, 'l'), (706, 659, ''), (410, 366, ''), (112, 60, 'r')): slab(h, max(71, col(a)), min(993, col(b)), 654.6, h.g, 341.7, 345, shade, None, None, h.back, skip='ftu'+e)
        for q in ((113, 657, 128, 930), (129, 704, 366, 713), (453, 704, 659, 713), (706, 704, 955, 713)): stuck(h, 'back', *q, 342, 7)
        for q in ((136, 808, 171, 864), (422, 803, 472, 847), (717, 802, 754, 864)): stuck(h, 'back', *q, 342, 11)
    else: backing(h, 71, 993, 241, h.g, 345, strips)
    sole(h, 71, 993, -5, 342 if h.far else 345); slab(h, 118, 948, h.g-3, h.g, -5, 20.4, band, skip='blr')
    for a, b in ((71, 118), (369, 411), (658, 698), (948, 993)): e = 'l' if a == 71 else 'r' if a == 948 else ''; slab(h, a, b, 241, 634.6, 12, 22.4, plaster, h.front, skip='btu'+e)
    for a, b in ((71, 118), (368, 412), (658, 702), (948, 993)): e = 'l' if a == 71 else 'r' if a == 948 else ''; slab(h, a, b, 654.6, h.g, -5, 20.4, plaster, h.front, skip='btu'+e)
    for y0, y1, d in ((222, 241, 0), (429, 448, -14), (634, 655, -14)): slab(h, 65, 998, y0, y1, d, 350, band, h.front, lambda q, n: h.side([V((p.x, max(p.y, 16*h.s), p.z)) for p in q], n) if h.far and n.x < 0 else place(h, 'side', -h.w, 0)(q, n), skip='b'); rear(h, 65, 998, y0, y1, 350, strips)
    # Roof with its wall, posts and vent.
    roof = deck(h, 811, 116, 1496, 347, 71, 993, 3, 347)
    crown(h, 71, 993, 135, 222.4, 3, 345, (50, 47, 30, 36), 158, h.front, h.side, None, roof, plaster, roof); rear(h, 71, 993, 135, 222.4, 345, strips)
    for a, b, d, e in ((68, 119, 0, 59), (306, 358, 0, 34), (737, 790, 0, 34), (946, 995, 0, 59), *(((68, 106.4, 312, 349), (952.8, 995, 312, 349)) if h.far else ((68, 119, 312, 349), (946, 995, 312, 349)))):
        slab(h, a, b, 129, 222.4, d, e, plaster, h.front, place(h, 'side', -h.w, 0) if e > 40 else plaster, h.back if h.far and d > 300 else wear(h, 72, 129, 118, 222), top=wear(h, 808, 325, 846, 350, 'top'))
    for a, b in ((397.4, 349.6), (712.4, 666.6)) if h.far else (): slab(h, col(a), col(b), 129, 222.4, 312, 349, post, post, post, h.back, top=wear(h, 808, 325, 846, 350, 'top'))
    slab(h, 782, 830, 149, 158.4, 206, 247, plaster, top=wear(h, 1341, 184, 1374, 209, 'top'))
    # Shops: sign boards, awnings with a scalloped edge, lamps and pots.
    for a, b, q in ((118, 368, 116), (412, 658, 412), (702, 948, 702)):
        slab(h, a, b, 660, 720, 5, 20.4, clay, h.front, skip='b')
        cloth = wear(h, *{116: (850, 358, 1046, 388), 412: (1056, 358, 1252, 388), 702: (1262, 358, 1458, 388)}[q], 'top'); l, r = q, q+(252 if q == 116 else 246); hem = h.swatch(l+8, 747, r-8, 756)
        P = lambda x, y, d: h.at(x, y, d); both(h, [P(l, 750, -57), P(r, 750, -57), P(r, 719, 5.4), P(l, 719, 5.4)], cloth, hem); both(h, [P(l, 757, -58), P(r, 757, -58), P(r, 750, -57), P(l, 750, -57)], hem)
        for x in (l, r): both(h, [P(x, 757, -58), P(x, 750, -57), P(x, 719, 5.4), P(x, 728, 5.4)], hem)
        for i in range(8): x = l+(r-l)*i/8; w = (r-l)/8; both(h, [P(x+w*.25, 766, -58), P(x+w*.75, 766, -58), P(x+w, 757, -58), P(x, 757, -58)], hem)
    leaf, crimson, frond, gold, vine, petal, bud = ((38, 58), (50, 58), (17, 14)), ((28, 50), (38, 50), (12, 12)), ((41, 42), (50, 42), (27, 12)), ((12, 14), (30, 14), (20, 4)), ((20, 22), (36, 22), (30, 80)), ((20, 26), (34, 28), (16, 14)), ((22, 48), (44, 48), (10, 30))
    for x in (94, 390, 680, 970):
        slab(h, x-9, x+9, 757, 798, -15, -4.6, clay, wear(h, 1, 1, 18, 41, 'lamp'), wear(h, 1, 1, 18, 41, 'lamp'), skip='b')
    for x, kind in ((97, 0), (391, 1), (681, 1), (966, 0)):
        potted(h, x, -29, [(h.g, 12), (916, 20), (899, 19), (890, 17)], 'pot', h.dark)
        if kind == 0: blades(h, x, 893, -29, 66, 7, frond, x, .8, .34, 'palm'); blades(h, x, 893, -29, 80, 5, frond, x+1, 2.4, .3, 'palm')
        else:
            potted(h, x, -29, [(889, 14), (872, 27), (850, 25), (838, 11)], 'rose', wear(h, 14, 12, 50, 40, 'rose'), False); blades(h, x, 872, -29, 40, 6, bud, x, .7, .7, 'rose', True)
    # Planter troughs under the windows.
    for y, f in ((405, 429.4), (611, 634.4)):
        for a, b in ((118, 369.4), (410.6, 658.4), (697.6, 948.4)):
            slab(h, a, b, y, f, -12, 22.4, plaster, wear(h, 1, 1, 249, 21, 'trough'), plaster, skip='bu', top=None); slab(h, a+3, b-3, y-7, y+.4, -8, 22.4, wear(h, 2, 1, 72, 10, 'moss'), skip='bu')
        for x, kind in ((147, 0), (205, 1), (345, 1), (442, 2), (522, 1), (628, 1), (752, 0), (918, 2)):
            if kind == 0: blades(h, x, y+2, 2, 62, 8, leaf, x, 1.1, .5, 'fern', True)
            if kind == 1: blades(h, x, y+2, 2, 34, 6, leaf, x, .9, .6, 'fern', True); blades(h, x, y-20, 0, 15, 5, gold, x, .4, .9, 'sun', True)
            if kind == 2: blades(h, x, y+2, 2, 50, 8, crimson, x, 1.1, .4, 'ruby', True)
        for (a, b), plants in zip(bays, (((147, 0), (207, 1), (340, 1)), ((440, 2), (503, 1), (630, 1)), ((755, 0), (860, 1), (925, 2)))) if h.far else ():
            l, r = col(b)-.4, col(a)+.4; slab(h, l, r, y, f, 330.6, 345, plaster, None, None, wear(h, 1, 1, 249, 21, 'trough'), skip='flru'); slab(h, l+3, r-3, y-7, y+.4, 330.6, 341, wear(h, 2, 1, 72, 10, 'moss'), skip='fu')
            for q, kind in plants:
                x = col(q)
                if kind == 1: blades(h, x, y+2, 338, 34, 6, leaf, x, .9, .6, 'fern', True); blades(h, x, y-20, 340, 15, 4, gold, x, .4, .9, 'sun', True)
                else: blades(h, x, y+2, 338, 58 if kind == 0 else 46, 7, crimson if kind else leaf, x, 1.1, .5, 'ruby' if kind else 'fern', True)
        for q in (217, 465, 795) if h.far else (): blades(h, col(q), y-2, 346.5, 62, 3, vine, math.pi/2-.35, -3.4, .42, 'vine', True)
        for x in ((217, 465, 787) if y == 405 else (217, 497, 806)): blades(h, x, y-2, -13.5, 62, 3, vine, -math.pi/2-.35, -3.4, .42, 'vine', True); blades(h, x+4, y, -13, 40, 3, vine, -math.pi/2-.9, -1.6, .5, 'vine', True)
    h.solid(71, 993, 133, 0, 345)
    repaint(h); return h

def thatch(h, layers, lip, under, clean=None, wrap=None):
    """Group 2. Thatched hip roof in layers that overlap like steps. layers: upper and lower rectangle as (left, right, front, back, row), then its paints from above for front, right, back and left, then the last picture row of its fringe in the front and in the side view. clean: columns of the front and of the side view whose fringe the back and the left side wear, when flowers cover the rest."""
    for k, (a, b, paints, fr, sr) in enumerate(layers):
        ring = lambda q, y=0: [(q[0], q[4]+y, q[2]), (q[1], q[4]+y, q[2]), (q[1], q[4]+y, q[3]), (q[0], q[4]+y, q[3])]
        a = (*a[:4], layers[k-1][1][4]-2) if k else a; t, u, w = ring(a), ring(b), ring(b, lip); last = k == len(layers)-1; n = w if last else ring((*layers[k+1][0][:4], b[4]-2))
        for i, o in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            j = (i+1) % 4; view, row = ('front', fr) if i % 2 == 0 else ('side', sr)
            put(h, [u[i], u[j], t[j], t[i]], paints[i], (0, 0, 1))
            fringe = moved(h, 0, row-b[4]-lip, view)
            if clean and i > 1 and h.far: fringe = lambda q, n, i=i, row=row, b=b: h.behind('back' if i == 2 else 'left', [p-V((0, 0, (row-b[4]-lip)*h.s)) for p in q])
            elif clean and i > 1:
                l, r_ = clean[i-2]; s0, s1 = (b[0], b[1]) if i == 2 else (b[2], b[3])
                fringe = lambda q, n, view=view, row=row, l=l, r_=r_, s0=s0, s1=s1: h.A.face(view, [(l+((h.cx+p.x/h.s if view == 'front' else p.y/h.s)-s0)/(s1-s0)*(r_-l), h.g-p.z/h.s+row-b[4]-lip) for p in q])
            if wrap:
                # Carry the overhead flowers over each exposed edge of the thatch.
                fringe = lambda q, n: wrap([p-n*(h.g-p.z/h.s-b[4])*.8*h.s for p in q])
            put(h, [w[i], w[j], u[j], u[i]], fringe, (*o, 0))
            if not last: put(h, [w[i], w[j], n[j], n[i]], under, (0, 0, -1))
        if last: tiled_over(h, w, 4, 2, under, (0, 0, -1))
    a = layers[0][0]; put(h, [(a[0], a[4], a[2]), (a[1], a[4], a[2]), (a[1], a[4], a[3]), (a[0], a[4], a[3])], layers[0][2][2], (0, 0, 1))

def village_hut():
    h = Hull('VillageHut', 'village_hut', 'village_hut', 4.6, wall=1056)
    wood, straw, cane = h.swatch(320, 530, 340, 690), h.swatch(330, 385, 560, 425), h.swatch(420, 361, 540, 369); stone = h.swatch(362, 784, 548, 806)
    plaster, ochre, lime = h.swatch(1080, 500, 1185, 625, 'side'), h.swatch(175, 682, 300, 745), h.swatch(170, 632, 282, 641)
    inner, two = aim(h, 882, 100, 1418, 328, 180, 733, 57, 307), lambda f, s: (courses(h, *f), courses(h, *s, 'side'))*2
    thatch(h, [((250, 650, 144, 212, 236), (180, 733, 57, 307, 304), (inner,)*4, 292, 306),
               ((215, 702, 92, 274, 298), (107, 798, -11, 374, 368), two((306, 354), (320, 362)), 354, 361),
               ((143, 762, 22, 342, 361), (32, 872, -98, 449, 466), two((373, 436), (377, 456)), 444, 462)], 14, straw)
    crown = aim(h, 958, 194, 1349, 230, 260, 645, 165, 191); h.m.tube([h.at(x, 227, 178) for x in (260, 645)], 13*h.s, 8, lambda q, n: crown(q) if n.z > .5 else h.front(q))
    for x in (295, 607): h.m.tube([h.at(x+o, 228, 178) for o in (-10, 10)], 18*h.s, 8, aim(h, 1000, 190, 1030, 234, 285, 305, 160, 196) if x == 295 else aim(h, 1278, 190, 1308, 234, 597, 617, 160, 196))
    def rod(view, row, y): return lambda q, n: h.A.face(view, [(h.cx+p.x/h.s if view == 'front' else h.w+p.y/h.s, row+min(3.5, max(-3.5, h.g-p.z/h.s-y))) for p in q])
    for a, b, d, e, y, row in ((262, 652, 56, 308, 311, 298), (144, 762, -12, 375, 374, 365)):   # bamboo rods tied over the fringes
        for v in (d, e): h.timber((a, y, v), (b, y, v), 9, rod('front', row, y))
    for x in (106, 799): h.timber((x, 374, 21), (x, 374, 336), 9, rod('side', 368, 374))
    # Walls. Clean plaster goes on where the posts cover them in the picture.
    near = [(105, 802, 479, 484, 0, 6)]
    for a, b in ((300, 362), (552, 610)): near += [(a, b, 479, 671, plaster), (a, b, 671, 753, ochre)]
    facade(h, 'front', 105, 802, 479, 754, 11, near)
    for x in (105, 802): facade(h, 'side', 11, 388, 479, 754, x, [(11, 388, 479, 492, 0, 14)])
    rear_wall(h, 105, 802, 492, 754, 388, 2, 13, 386); put(h, [(105, 492, 388), (802, 492, 388), (802, 479, 388), (105, 479, 388)], lambda q, n: h.back([p-V((0, 0, 14*h.s)) for p in q]) if h.far else plaster(q, n), (0, 1, 0))
    for a, b in ((164, 287), (624, 747)): h.box(a, b, 630, 644, -2, 12, lime, h.front)
    h.box(375, 536, 497, 512, 3, 12, lime, h.front)
    for a, b in ((375, 390), (521, 536)): h.box(a, b, 512, 754, 4, 12, h.swatch(378, 520, 387, 650), h.front)
    for x, o, a, b in ((105, -1, 133, 260), (802, 1, 139, 265)): h.box(min(x, x+12*o), max(x, x+12*o), 631, 645, a, b, lime, None, h.side)
    for a, b in ((227, 361), (535, 670)): h.box(a, b, 631, 645, 387, 399, lime, None, None, h.back)
    h.box(120, 790, 452, 472, -36, -11, wood)
    for x in (329, 580):
        column(h, x, -23, [(468, 23), (486, 22), (490, 16), (704, 14), (709, 20), (720, 22), (754, 23)], sample=x if x == 329 else 579)
        h.box(x-6, x+6, 456, 474, -14, 14, wood)
    # Base with the porch between two blocks, then one step.
    plinth(h, 93, 814, 753, h.g, 2, 396, above(h, 806), h.side, stone, 4, 1, (105, 802, 11, 388))
    if h.far: put(h, [(93, h.g, 397), (814, h.g, 397), (814, 753, 397), (93, 753, 397)], h.back, (0, 1, 0)); put(h, [(93, 753, 397), (814, 753, 397), (814, 753, 396), (93, 753, 396)], stone, (0, 0, 1))
    h.box(303, 607, 752, h.g, -51, 4, stone, above(h, 806), h.side)
    h.box(358, 552, 779, h.g, -83, -50, stone, above(h, 806), h.side)
    h.solid(105, 802, 465, 0, 390)
    for i in range(2): h.solid(358, 552, 755+28*i, -51-16*(i+1), -51-16*i)
    return h

def stadium():
    h = Hull('Stadium', 'stadium', 'stadium', 17, wall=919); g = h.g
    # Clean paint: walls and gates without the painted hand hoops.
    for a, b in ((124, 257), (360, 492), (596, 729)):
        for l, r in ((a-15, a), (b, b+15)): stamp(h, tiled(art(h, a-31, 740, a-17, 868), 15), l, 740, r, 868)
        stamp(h, stacked(art(h, a, 782, a+8, 822), 46), a, 822, a+8, 868); stamp(h, stacked(art(h, b-8, 782, b, 822), 46), b-8, 822, b, 868)
    stamp(h, tiled(art(h, 950, 780, 964, 868), 27), 964, 780, 991, 868, 'side'); stamp(h, tiled(art(h, 1109, 780, 1120, 868), 25), 1084, 780, 1109, 868, 'side')
    if h.far:
        far = picture('buildings/stadium_back.webp'); stamp(h, tiled(far[780:868, 1434:1446], 28), 1407, 780, 1435, 868, 'left'); stamp(h, tiled(far[780:868, 1280:1290], 27), 1289, 780, 1316, 868, 'left')
        for y in (477, 587, 693): stamp(h, art(h, 969, y-2, 1041, y+51)[:, ::-1], 1358, y-2, 1429, y+51, 'left')   # its glass has the grey of the background
        for a, b in ((82, 288), (320, 529), (561, 767)): stamp(h, stacked(far[358:371, a:b], 14), a, 371, b, 385, 'back')
    stone, dim, steel = h.swatch(96, 440, 250, 484), h.swatch(953, 422, 998, 464, 'side'), h.swatch(63, 240, 72, 316); D = 919
    concrete = far[784:834, 62:198] if h.far else art(h, 92, 545, 284, 625); spare(h, 'floor', stacked(tiled(concrete, 750), 80), .35)
    # Outer wall: panels lie back, pillars with their heads, beam, foot and canopies stand before them.
    slab(h, 51, 800, 335, g, 10, 29, stone, h.front, h.side, h.back if h.far else stone, skip='u'); sole(h, 56, 795, 10, 585)
    for a, b in ((51, 84), (289, 322), (530, 562), (767, 800)):
        slab(h, a, b, 432.7, g, 0, 10.3, stone, h.front, h.side, skip='bt')
        h.section(a, b, [(-2, 334.7), (-2, 411), (0, 433), (10.3, 433), (10.3, 334.7)], lambda p, n: h.front(p) if n.y < -.5 else stone(p, n), h.side)
        slab(h, a-1, b+1, 325, 335, -3, 30, stone, h.front, h.side, stone)
        c = (a+b)/2; slab(h, c-7, c+7, 223, 325.3, 7, 24, steel, h.front, h.side, h.back if h.far else h.front, skip='tu')
        if h.far: slab(h, a+1, b-1, 335, 381.3, 28.7, 34, stone, None, stone, h.back, skip='fu')
    for (a, b), (l, r) in zip(((84, 289), (322, 530), (562, 767)), ((124, 257), (360, 492), (596, 729))):
        slab(h, a-.4, b+.4, 335, 402, 3, 10.3, stone, h.front, skip='blr')
        for u, v, t in ((a-.4, l, g), (r, b+.4, g), (l, r, 736)): slab(h, u, v, 678, t, 3, 10.3, stone, h.front, skip='b')
        slab(h, l-15, r+11, 717, 735, -36, 3.3, stone, h.front, h.side, skip='b'); v = (a+b)/2; slab(h, v-90, v+90, 495, 538, 6, 10.3, stone, h.front, skip='b')
        for c in (l-3, r+3): handrail(h, [(c-9, 827, -6), (c+9, 827, -6)], 4, steel); [flatbar(h, (e, g, -6), (e, 826, -6), 4, steel, (1, 0, 0)) for e in (c-8, c+8)]
    for a, b in ((32, 51.3), (799.7, 818)): slab(h, a, b, 678, g, 0, 29, stone, h.front, h.side, stone, skip='r' if a == 32 else 'l')
    # Stand: every step as in the side picture, on a sloped slab, side walls behind the frame of beams and posts.
    # Nineteen even steps, one for every row of seats; the side picture draws them uneven, up to 8 pixels off.
    steps_ = [(1002+420*k/19, 381+387*k/20) for k in range(20)]+[(1504, 768)]
    # The side of the stairs is plain concrete up to the slope under it, so no painted step shows beside the real ones.
    plain = stacked(tiled(concrete, 460), 440)
    for view in ('side', 'left') if h.far else ('side',):
        X, Y, sx, sy, cl, ct = h.A.at[view][:6]; (l, _, r, _), (d0, d1) = (h.far[1], h.far[2][2:]) if h.far else ((0,)*4, (0, 1))
        for i in range(int(X), int(X+(h.A.solid[view].shape[1])*sx)):
            x = cl+(i+.5-X)/sx; x = x if view == 'side' else D+d0+(r-x)*(d1-d0)/(r-l)
            if 985 < x < 1428:
                y = 397.5+(x-987)*.888; a, b = int(Y+(max(376, y-48)-ct)*sy), Y+(y-ct)*sy; n = int(b)
                h.A.rgb[a:n, i] = plain[((np.arange(a, n)+.5-Y)/sy+ct-376).astype(int).clip(0, 439), int(x-985)]; h.A.rgb[n, i] = h.A.rgb[n-1, i]*(b-n)+h.A.rgb[n, i]*(1-b+n); h.A.ground[a:n+1, i] = False
    outline = [(29, 381)]; last = 29
    for k, (x, y) in enumerate(steps_): outline += ([(last, y)] if k else [])+[(x-D, y)]; last = x-D
    step = tiled(concrete[10:30], 380)*np.interp(np.arange(20), (0, 1.5, 3, 19), (1.12, 1.08, .9, .74))[:, None, None]; spare(h, 'riser', np.clip(step, 0, 1), .5); riser, short = wear(h, 0, 0, 380, 20, 'riser'), wear(h, 72, 0, 124, 20, 'riser')
    def tread(pts, n): z = min(p.y for p in pts); return [h.A.uv('floor', min(max(h.cx+p.x/h.s-51, 1), 749), 79-min((p.y-z)/h.s, 82)*.94) for p in pts]
    h.section(51, 800, outline+[(585, 790), (509, 790), (69, 401), (29, 401)], lambda p, n: tread(p, n) if n.z > .5 else (h.back if h.far and min(q.y for q in p) > 584*h.s else riser)(p, n) if n.y > .9 else dim(p, n), h.side)
    for x, q in ((56, 1), (795, -1)):
        h.m.face([h.at(x, y, d) for d, y in ((29, 401), (69, 401), (509, 790), (585, 790), (585, g), (29, g))][::q], h.side, True)
        a, b, e = (51, 56.3, 'r') if q > 0 else (794.7, 800, 'l')
        for l, r, t, u in ((948, 1121, 540, 560), (948, 1271, 651, 670), (948, 1121, 755, 773), (1145, 1390, 755, 773)): slab(h, a, b, t, u, l-D, r-D, stone, None, h.side, skip='f'+e)
        slab(h, a, b, 519, g, 202, 226, stone, stone, h.side, stone, skip='t'+e); slab(h, a, b, 789.7, g, 569, 585, stone, stone, h.side, stone, skip='t'+e)
    rear(h, 56, 795, 789.7, g, 585, [(1147, 1410), (1410, 1147), (1147, 1410)])
    # One stepped bench per block. Keep the individual seat outlines from the
    # back drawing on the backrests and repeat the plan view on the pans.
    foot = lambda x: next(y for e, y in steps_ if x <= e)
    pic = picture('buildings/stadium_back.webp')
    pan = picture('buildings/top_2.webp')[615:641, 925:949].copy()
    pan[(pan[..., 0] > pan[..., 2]-.03) & (pan.max(2) > .2)] = (.07, .1, .17)
    pan[:, :2] *= .35
    for n, l, r in ((8, 88, 281), (7, 330, 521)):
        spare(h, f'backs{n}', pic[397:414, l:r], 1)
        spare(h, f'pans{n}', np.tile(pan, (1,n,1)), 1)
    for (x, up), (e, y) in zip(steps_, steps_[1:-1]):
        d = x-D
        for a, b in ((276, 329.5), (521.5, 575)):
            slab(h, a, b, (up+y)/2, y+.3, d-.3, d+(e-x)/2, riser, None, dim, short, top=tread, skip='fu')
        for l, r, n in ((82, 276, 8), (329.5, 521.5, 7), (575, 769, 8)):
            back = wear(h, 0, 0, h.A.at[f'backs{n}'][6], 17, f'backs{n}')
            seat = wear(h, 0, 0, 24*n, 26, f'pans{n}')
            # The lower edge meets the concrete tread along its entire length.
            section = [(d+.5,y), (d+.5,y-32), (d+4,y-18), (d+20,y-18), (d+20,y)]
            def point(x,i): return h.at(x,section[i][1],section[i][0])
            for i, paint in enumerate((dim,back,seat,short)):
                h.m.face([point(l,i),point(r,i),point(r,i+1),point(l,i+1)],paint,True)
            for end, order in ((l,1),(r,-1)):
                h.m.face([point(end,i) for i in range(5)][::order],dim,True)
    for x in (54, 797):
        for a, b, y, f in ((957, 995, 332, 381), (1458, 1496, 718, 768)): flatbar(h, (x, y, a-D), (x, y, b-D), 4, steel); [flatbar(h, (x, f, e-D), (x, y, e-D), 4, steel, (0, 1, 0)) for e in (a+2, b-2)]
        for (a, t), (b, u), posts in (((1012, 340), (1165, 468), (1015, 1051, 1083, 1117, 1163)), ((1183, 488), (1442, 712), (1185, 1241, 1297, 1341, 1389, 1440))):
            handrail(h, [(x, t, a-D), (x, u, b-D)], 4, steel); [flatbar(h, (x, foot(e), e-D), (x, t+(u-t)*(e-a)/(b-a), e-D), 3, steel, (0, 1, 0)) for e in posts]
    # Gate rails before the side doors.
    for x in (47, 804):
        for a, b in ((966, 988), (1086, 1107)): handrail(h, [(x, 826, a-D), (x, 826, b-D)], 4, steel); [flatbar(h, (x, g, e-D), (x, 825, e-D), 4, steel, (0, 1, 0)) for e in (a+2, b-2)]
    # Roof: ribbed sheet inside a raised rim, thinner towards the field.
    roof = deck(h, 861, 693, 1443, 992, 29, 821, -18, 592); o = [(29, -18), (821, -18), (821, 592), (29, 592)]; i = [(44, 10), (806, 10), (806, 574), (44, 574)]; low = lambda d: 224-7*(d+18)/610
    P = lambda c, y: h.at(c[0], y, c[1])
    for k in range(4):
        j = (k+1) % 4; h.m.face([P(o[k], low(o[k][1])), P(o[j], low(o[j][1])), P(o[j], 203), P(o[k], 203)], (h.front, h.side, h.back if h.far else h.front, h.side)[k], True)
        h.m.face([P(o[k], 203), P(o[j], 203), P(i[j], 203), P(i[k], 203)], roof, True); h.m.face([P(i[j], 207), P(i[k], 207), P(i[k], 203), P(i[j], 203)], steel, True)
    h.m.face([P(c, 207) for c in i], roof, True); h.m.face([P(c, low(c[1])) for c in o][::-1], wear(h, 861, 693, 1443, 992, 'top'), True)
    # Trusses: four that carry the roof over the stand, three between the posts.
    # Flat steel web braces keep their width perpendicular to each diagonal.
    def bar(a, b, w=5):
        start, end = h.at(*a), h.at(*b)
        normal = V((1,0,0) if a[0]==b[0] else (0,1,0))
        offset = (end-start).cross(normal).normalized()*(w*h.s/2)
        both(h, [start-offset,end-offset,end+offset,start+offset], steel)
    under = 221
    for x in (68, 306, 546, 784):
        bar((x, 303, 24), (x, 224, 577), 8)
        for a, b, c in ((948, 1080, 0), (1085, 1180, 1), (1190, 1262, 1), (1275, 1338, 1), (1345, 1400, 1)):
            z = lambda q: 303-79*(q-943)/553
            bar((x, under if c else 300, a-D), (x, z(b) if c else under, b-D)); flatbar(h, (x, z(b+2), b+2-D), (x, under-1, b+2-D), 5, steel, (0, 1, 0))
    for a, b in ((75, 299), (313, 539), (553, 777)):
        m = (a+b)/2; slab(h, a, b, 303, 311, 12, 19, steel, steel, None, steel, skip='lr'); slab(h, a, b, 221, 236, 13, 18, dim, steel, None, dim, skip='lr'); flatbar(h, (m, 304, 15), (m, 235, 15), 5, steel, (1, 0, 0))
        for u, v in ((a+2, a+50), (a+6, m-3), (b-6, m+3), (b-2, b-50)): bar((u, 301, 15), (v, 234, 15))
    for a, b in ((62, 42), (790, 810)): bar((a, 299, 15), (b, 222, 15))
    for d in (263, 430): slab(h, 60, 792, 219, 227, d-3, d+3, steel)
    h.solid(51, 800, 326, 0, 31); h.solid(51, 800, 381, 31, 83); h.solid(51, 800, 768, 503, 585)
    for k in range(1, 20, 2): h.solid(51, 800, steps_[k][1], steps_[k-1][0]-D, steps_[min(k+1, 19)][0]-D)
    repaint(h); return h


def port_crane():
    """Group 3. Portal, turntable, engine house and a lattice jib, every bar on its own; the drum lies across as the front and the top picture show it."""
    def ready(rgb):
        raw = rgb.copy(); heal(rgb, (226, 519, 250, 590), -20, raw); heal(rgb, (248, 519, 273, 590), 23, raw); heal(rgb, (229, 434, 265, 494), -60, raw, None, 2)
        # Keep a full-detail repeat of the narrow diamond grating outside the machinery.
        plan = picture('buildings/port_crane_top.webp')
        mesh = tiles(plan, 337, 331, 365, 431, 112, 200)
        far = picture('buildings/port_crane_back.webp')
        # Only the narrow plaster strips between the two vents are clear of ladder and louvres.
        far[311:442, 225:268] = tiles(far, 212, 311, 225, 442, 43, 131)
        far[442:474, 144:349] = far[440:408:-1, 144:349]
        p = raw[312:363, 1307:1342]; p = np.concatenate([p, p[:, ::-1]]*4, 1); return dict(steel=(raw[247:259, 640:760], 1.3), plaster=(np.concatenate([p, p[::-1]]*2), .5), stone=(raw[938:965, 85:140], 1), hook=(raw[529:583, 231:268], 1), rope=(sample_strip(raw, [(600, 208), (1100, 85)], 4), 1.6), coil=(raw[166:234, 1242:1306], 1.2), rearwall=(far[311:474, 144:349], 1.72), hood=(plan[146:218, 465:558], 1.8), grate=(mesh, 1.9))
    def roof(rgb):
        a = rgb[235:340, 373:403].copy(); a = np.concatenate([a, a[:, ::-1]], 1); a = np.concatenate([a, a[::-1]], 0); heal(rgb, (405, 234, 620, 436), 0, np.tile(a, (9, 18, 1))[:rgb.shape[0], :rgb.shape[1]])
    def behind(rgb):
        # Continue the cornice, balustrade and ties behind the real ladder.
        raw = rgb.copy()
        for t, b, dx in ((293, 311, 54), (442, 493, 46), (532, 579, 48), (687, 705, 48)):
            heal(rgb, (226, t, 266, b), dx, raw, soft=1)
    h = Works('PortCrane', 'port_crane', 'port_crane', 30, wall=1040, ready=ready, roof=roof, rear=behind, over=.58, behind=1.06)
    h.cx = 248; s, m = h.s, h.m
    gold, wall, stone, cable, coil = [h.grain(k) for k in ('steel', 'plaster', 'stone', 'rope', 'coil')]
    def rear(q, n):
        # Register the different cornice, vent and railing heights on the rear drawing.
        rows = (51, 282, 299, 307, 353, 421, 435, 473, 493, 532, 576, h.g)
        paint = (52, 294, 307, 313, 358, 410, 442, 480, 499, 535, 578, 973)
        return h.A.face('back', [(494-(p.x/s+h.cx), float(np.interp(h.g-p.z/s, rows, paint))) for p in q])
    def wall_back(q, n):
        if min(h.g-p.z/s for p in q) < 307.4: return rear(q, n)
        return h.A.face('rearwall', [(350-(p.x/s+h.cx), 2+160*(h.g-p.z/s-307.5)/165.5) for p in q])
    def elevation(q, n):
        if n.x >= 0: return h.side(q, n)
        # Register the left view at the jib tip, cab, window centres, drum and hood.
        cols = (468, 532, 608, 694, 785, 867, 938, 1015, 1065, 1122, 1168, 1223.5, 1279, 1337, 1406, 1462)
        paint = (1461, 1397, 1321, 1236, 1145, 1063, 993, 915, 866, 808, 753, 698, 643, 594, 524, 468)
        return h.A.face('left', [(float(np.interp(h.w+p.y/s, cols, paint)), h.g-p.z/s) for p in q])
    X, Y = V((1, 0, 0)), V((0, 1, 0))
    def cube(x0, x1, y0, y1, d0, d1, paint, front=None, side=None, back=None, no='u'):   # a box without its hidden faces: u under, t top, f front, b back, l left, r right
        a, b, c, d, e, f = x0, x1, y0, y1, d0, d1; F = dict(f=(((a, d, e), (b, d, e), (b, c, e), (a, c, e)), front), b=(((b, d, f), (a, d, f), (a, c, f), (b, c, f)), back), r=(((b, d, e), (b, d, f), (b, c, f), (b, c, e)), side), l=(((a, d, f), (a, d, e), (a, c, e), (a, c, f)), side), t=(((a, c, e), (b, c, e), (b, c, f), (a, c, f)), None), u=(((a, d, f), (b, d, f), (b, d, e), (a, d, e)), None))
        for k, (q, p) in F.items(): k in no or m.face([h.at(*e) for e in q], p or paint, True)
    def plate(q, paint):   # sheet iron, seen from both sides
        q = [h.at(*e) for e in q]; m.face(q, paint, True); k = (q[1]-q[0]).cross(q[3]-q[0]).normalized()*-.006; m.face([p+k for p in q[::-1]], paint, True)
    def look(q, n): return elevation(q, n) if abs(n.x) > .8 else h.front(q) if n.y < -.8 else gold(q, n)
    def side(q, n): return elevation(q, n) if abs(n.x) > .8 else gold(q, n)
    def skin(q, n): return elevation(q, n) if abs(n.x) > .6 else h.front(q) if n.y < -.4 else rear(q, n) if n.y > .4 else gold(q, n)
    def over(xs, us, ds, vs): return lambda q, n=None: [h.A.uv('top', float(np.interp(p.x/s+h.cx, xs, us)), float(np.interp(p.y/s, ds, vs))) for p in q]
    deck = over((139, 354), (369, 655), (68, 369), (437, 128)); lane = over((213, 228, 279, 294), (461, 479, 546, 564), (-572, -38, 100), (1494, 505, 376))
    def bar(a, b, w, t, paint, o=X, ends=False):
        a, b = h.at(*a), h.at(*b); v = o.cross((b-a).normalized()).normalized()*s*w/2; k = o*s*t/2; m.loft([[p-v-k, p+v-k, p+v+k, p-v+k] for p in (a, b)], paint, ends, flat=True)
    def rings(rows, paint, cap=None, foot=None):   # rows from the top: (y, left, right, front, back)
        R = [[h.at(x, y, d) for x, d in ((l, f), (r, f), (r, b), (l, b))] for y, l, r, f, b in rows]
        for a, b in zip(R, R[1:]): [m.face([b[i], b[(i+1) % 4], a[(i+1) % 4], a[i]], paint, True) for i in range(4)]
        if cap: m.face(R[0], cap, True)
        if foot: m.face(R[-1][::-1], foot, True)
    # the four legs on their stones, leaning inwards
    for x, t, w in ((114, 135, 1), (379, 361, 1)):
        for d, e in ((-2, 25), (318, 310)):
            c = lambda y: x+(t-x)*(885-y)/305 if y < 885 else x; k = lambda y: d+(e-d)*(885-y)/305 if y < 885 else d; z = lambda y: 19.7-4.2*(885-y)/305 if y < 885 else 0
            rows = [(y, c(y)-z(y)-o, c(y)+z(y)+o, k(y)-z(y)-o, k(y)+z(y)+o) for y, o in ((576, 0), (690, 0), (690.5, 3), (710, 3), (710.5, 0), (883, 0))]+[(y, x-q, x+q, d-q, d+q) for y, q in ((890, 22), (911, 31.5), (931, 31.5))]
            rings(rows, skin); rings([(931, x-39.5, x+39.5, d-41, d+41), (h.g, x-39.5, x+39.5, d-41, d+41)], skin, stone, stone)
    for x in (119, 375):
        for d in (11, 310): h.solid(x-27, x+27, 568, d-27, d+27)
    # The diagonal faces need the same scale across and along the worn steel strip.
    strap = h.swatch(1, 1, 119, 11, 'steel')
    # ties, crossed braces and their plates on the four sides of the portal
    for d, o, p in ((14, -1, look), (315, 1, lambda q, n: rear(q, n) if n.y > .8 else gold(q, n))):
        g = lambda q, n, p=p: p(q, n) if abs(n.y) > .8 else gold(q, n)
        bar((138, 696, d), (356, 696, d), 15, 8, g, Y, True); bar((148, 703, d), (350, 872, d), 8, 5, strap, Y); bar((350, 703, d), (148, 872, d), 8, 5, strap, Y)
        for a, b, u, v in ((230, 266, 768, 799), (147, 173, 692, 718), (322, 348, 692, 718), (137, 166, 855, 881), (330, 358, 855, 881)):
            if a == 230: cube(a, b, u, v, d-5, d+5, gold, h.front, None, rear, '')
            else: plate([(a, v, d+4.6*o), (b, v, d+4.6*o), (b, u, d+4.6*o), (a, u, d+4.6*o)][::-o], p)
    for x in (128, 367):
        bar((x, 696, 30), (x, 696, 311), 15, 8, side, X, True); bar((x, 702, 48), (x, 872, 284), 8, 5, strap); bar((x, 702, 284), (x, 872, 48), 8, 5, strap)
        for a, b, u, v in ((146, 186, 770, 801), (38, 66, 690, 714), (264, 292, 690, 714), (24, 59, 856, 880), (265, 295, 856, 880)):
            z = x+(4.6 if x > 200 else -4.6)
            if a == 146: cube(x-5, x+5, u, v, a, b, gold, None, elevation, None, '')
            else: plate([(z, v, a), (z, v, b), (z, u, b), (z, u, a)][::1 if x > 200 else -1], elevation)
    # the scalloped corners under the portal beam
    arch = [(575, 218), (590, 213), (593, 201), (608, 193), (611, 184), (630, 172), (650, 152)]
    for d in (8, 326):
        for turn in (0, 1):
            p = [(150, 575)]+[(150, 650)]+[(x, y) for y, x in arch[::-1]]; p = [(496-x, y) for x, y in p] if turn else p; p = p[:1]+p[2:]
            h.push(p, d, d+9, 'front' if d == 8 else True, top=gold, sides=gold, under=gold)
    for x in (120, 367):
        for turn in (0, 1):
            p = [(1085, 575), (1085, 644), (1099, 632), (1104, 612), (1123, 604), (1127, 593), (1148, 587), (1160, 575)]; p = [((2415-c if turn else c)-1040, y) for c, y in p]
            h.section(x, x+9, p, gold, elevation)
    rings([(532, 124, 371, 15, 316), (540, 117, 377, 9, 323), (566, 118, 376, 11, 321), (567, 114, 380, 4, 326), (576, 114, 380, 4, 326)], skin, wall, wall); h.solid(115, 381, 530, 5, 327, 574)
    # turntable
    def turn(q, n): return [h.A.uv('side', 1206+93*max(-1, min(1, math.atan2(p.x/s, abs(p.y/s-166)+.01)/1.5708)), h.g-p.z/s) for p in q]
    m.lathe(h.at(248, 532.4, 166), (0, 0, 1), [(a*s, b*s) for a, b in ((0, 88), (9, 88), (9.5, 97), (22, 97), (22.5, 92), (39.2, 92))], 12, turn, False)
    # Lay the steel grating in panels around the house. Keep one texel scale along both axes.
    def grating(q, n):
        return [h.A.uv('grate', 2+(p.x/s+h.cx-x0)*.98, 2+(p.y/s-d0)*.98) for p in q]
    for x0, x1, d0, d1 in ((106, 147, -38, 115), (106, 147, 115, 268), (106, 147, 268, 421),
                           (348, 389, -38, 115), (348, 389, 115, 268), (348, 389, 268, 421),
                           (147, 248, -38, 82), (248, 348, -38, 82), (147, 229, 365, 421), (229, 267, 365, 388), (267, 348, 365, 421)):
        m.face([h.at(x, 473, d) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))], grating, True)
    # platform, lattice parapet and its balls
    # Recess the fascia at the rail opening so the continuous ladder clears the walk.
    def platform(y, l, r, f, b):
        outline = ((l, f), (r, f), (r, b), (267, b), (267, 388), (229, 388), (229, b), (l, b))
        return [h.at(x, y, d) for x, d in outline]
    decks = [platform(*row) for row in ((473, 106, 389, -38, 421), (485, 106, 389, -38, 421),
                                       (485.5, 110, 385, -33, 414), (493, 110, 385, -33, 414))]
    for a, b in zip(decks, decks[1:]):
        for i in range(8):
            j = (i+1) % 8
            m.face([b[i], b[j], a[j], a[i]], gold if 3 <= i <= 5 else skin, True)
    m.face(decks[-1][::-1], h.dark, True)
    R = [[h.at(x, y, d) for x, d in ((l, f), (r, f), (r, b), (l, b))] for y, l, r, f, b in ((473, 107, 388, -37, 420), (435, 107, 388, -37, 420), (435, 115, 380, -29, 412), (473, 115, 380, -29, 412))]
    for a, b in zip(R, R[1:]):
        for i in (0, 1, 3):
            j = (i+1) % 4
            m.face([a[i], a[j], b[j], b[i]], skin, True)
        for j, x in ((2, 267), (3, 229)):
            u, v = a[j].copy(), b[j].copy()
            u.x = v.x = (x-h.cx)*s
            m.face([a[j], u, v, b[j]][::1 if j == 2 else -1], skin, True)
    for x, turn in ((229, 1), (267, -1)):
        m.face([h.at(x, y, d) for y, d in ((473, 412), (473, 420), (435, 420), (435, 412))][::turn], gold, True)
    for x, d in [(x, d) for d in (-33, 416) for x in (111, 209, 291, 384)]+[(x, d) for x in (111, 384) for d in (67, 296)]:
        R = [[h.at(x+u*math.cos(t), y, d+u*math.sin(t)) for t in (2*math.pi*(i+.25)/5 for i in range(5))] for y, u in ((436, 3), (428.5, 5.6))]; p = h.front if d < 0 else elevation if d in (67, 296) else gold
        for i in range(5): e = (i+1) % 5; m.face([R[0][i], R[0][e], R[1][e], R[1][i]], p); m.face([R[1][i], R[1][e], h.at(x, 421.5, d)], p)
    h.solid(106, 389, 279, -38, 420, 491)
    # engine house with two glazed bays, raised window arches and sills
    def cabin(q, n):
        if n.y < -.5: return wall(q, n)
        if n.y > .5: return wall_back(q, n)
        # The bottom course is hidden in the drawing by the freestanding parapet.
        if min(h.g-p.z/s for p in q) > 428:
            return h.A.face('rearwall', [(4+(p.y/s-82)*.69, 6+(h.g-p.z/s-429)*.8) for p in q])
        return elevation(q, n)
    rings([(299, 145, 350, 78, 367), (307, 145, 350, 78, 367), (307.5, 147, 348, 82, 365),
           (429, 147, 348, 82, 365), (473, 147, 348, 82, 365)], cabin)
    rings([(282, 139, 354, 68, 369), (299, 139, 354, 68, 369)], skin, deck, h.dark)
    for a, b, u, v in ((147, 208, 163, 200), (293, 348, 298, 334)):
        h.pierced('front', 26, a, b, 341, 473, [(u, v, 353, 421, 4, h.front)], h.front, gold); o = a if a < 200 else b; i = b if a < 200 else a; z = 1 if a < 200 else -1
        for x, p, w in ((o, elevation, -z), (i, wall, z)):
            q = [h.at(x, 473, 26), h.at(x, 473, 82), h.at(x, 308, 82), h.at(x, 341, 26)]; m.face(q if w > 0 else q[::-1], p, True)
        m.face([h.at(a, 341, 26), h.at(b, 341, 26), h.at(b, 308, 82), h.at(a, 308, 82)], h.front, True); cube(a-1, b+1, 340.6, 346, 22, 25.6, gold, h.front, None, None, 'b')
    for x, o in ((348, 1), (147, -1)):
        for c in (1168, 1223.5, 1279):
            e = [(-23, 418), (23, 418), (23, 349), (13, 330), (0, 321), (-13, 330), (-23, 349)]; e = [(c+u-1040, y) for u, y in e][::o]; m.face([h.at(x+3*o, y, d) for d, y in e], elevation, True)
            for a, b in zip(e, e[1:]+e[:1]): m.face([h.at(x, a[1], a[0]), h.at(x, b[1], b[0]), h.at(x+3*o, b[1], b[0]), h.at(x+3*o, a[1], a[0])], gold, True)
            cube(min(x, x+6*o), max(x, x+6*o), 415, 421, c-1065, c-1015, gold, None, elevation, None, 'l' if o > 0 else 'r')
        cube(min(x, x+3*o), max(x, x+3*o), 322, 373, 312, 347, gold, None, elevation, None, 'l' if o > 0 else 'r')
    # things on the roof: motor, drum in its frame, engine hood, rails
    for x0, x1 in ((186, 214), (293, 321)):
        m.lathe(h.at(x0, 215, 135), X, [(0, 26*s), ((x1-x0)*s, 26*s)], 10, side, True); cube(x0+3, x1-3, 228, 282.4, 107, 163, gold, None, elevation)
    m.lathe(h.at(226, 199, 233), X, [(0, 37*s), (55*s, 37*s)], 14, lambda q, n: elevation(q, n) if abs(n.x) > .8 else [h.A.uv('coil', 2+60*(p.x/s+h.cx-226)/55, 2+64*(.5+.5*max(-1, min(1, (p.y/s-233)/37)))) for p in q], True)
    for x in (222, 285): cube(x-4, x+4, 156, 282.4, 193, 201, side, None, elevation); cube(x-4, x+4, 147, 282.4, 272, 282, side, None, elevation); cube(x-4, x+4, 238, 282.4, 201, 272, gold, None, elevation)
    def hood_paint(q, n):
        if n.z < -.98: return h.swatch(1, 1, 92, 71, 'hood')(q, n)
        if n.z > .98: return h.A.face('hood', [(1+(p.x/s+h.cx-206)*.95, 1+(354-p.y/s)*1.52) for p in q])
        if abs(n.y) > .98: return h.A.face('hood', [(1+(p.x/s+h.cx-206)*.95, 1+(h.g-p.z/s-203)*.86) for p in q])
        return gold(q, n)
    hood = [(297, 283), (297, 203), (301, 193), (309, 189), (354, 189), (362, 193), (366, 203), (366, 283)]
    h.section(206, 301, hood, hood_paint, elevation)
    for x in (143, 350):
        for y in (240, 260): h.rod((x, y, 74), (x, y, 299), 3, gold, 3)
        for d in (74, 113, 157, 202, 246, 299): h.rod((x, 282.4, d), (x, 239, d), 3.2, gold, 3)
        o = 195.5 if x < 200 else 310.5
        for y in (252, 271):
            h.pipe([(x, y, 74), (o, y, 74), (o, y, 91)], 1.5, 3, gold)
    # mast, slanting legs, pulleys
    for x, o in ((220.5, -1), (285.5, 1)):
        bar((x, 92, 178), (x, 282.4, 178), 21, 14, look, X, True); cube(x-9, x+9, 183, 222, 165, 191, gold, h.front, elevation, None, ''); bar((x, 230, -14), (x, 86, 166), 19, 14, look, X, True); cube(x-8, x+8, 217, 244, -35, 2, gold, h.front, elevation, None, ''); bar((x, 217, 1), (x, 246, 96), 8, 6, side); bar((x, 160, 96), (x, 282.4, 96), 10, 9, side)
        y = x+o*25; cube(y-4.5, y+4.5, 209, 282.4, 91, 101, gold, h.front, elevation); m.lathe(h.at(x+(-15 if o < 0 else 8), 79.5, 174), X, [(0, 30*s), (7*s, 30*s)], 10, side, True); h.rod((x+o*11, 95, 178), (y, 212, 100), 3, cable, 3)
        h.box(x-8, x+8, 63, 112, 161, 187, gold, h.front, elevation)
    m.lathe(h.at(226, 94, 174), X, [(0, 17*s), (54*s, 17*s)], 8, lambda q, n: [h.A.uv('coil', 2+60*(p.x/s+h.cx-226)/54, 2+64*(.5+.5*max(-1, min(1, (p.y/s-174)/17)))) for p in q])
    for y, w, d in ((65.5, 5, 174), (116, 6, 128), (140, 18, 96), (165, 24, 65)): bar((227, y, d), (279, y, d), w, 6, look, Y)
    h.box(228, 279, 232, 262, -33, -22, gold, h.front)
    # the jib: two girders, bar for bar, tied and braced on top
    for x in (220.5, 285.5):
        for path in ([(498, 262, 13), (590, 258, 15), (880, 251.5, 15), (1097, 250, 15), (1132, 279, 15)], [(526, 305, 13), (672, 320, 13), (866, 337, 15), (1012, 350, 16), (1070, 378, 24), (1124, 398, 24)]):
            R = [[h.at(x+a, y+b*w/2, c-1040) for a, b in ((-7.5, 1), (7.5, 1), (7.5, -1), (-7.5, -1))] for c, y, w in path]
            m.face(R[0], gold, True); m.face(R[-1][::-1], gold, True)
            for a, b in zip(R, R[1:]): [m.face([b[i], b[(i+1) % 4], a[(i+1) % 4], a[i]], lambda q, n: elevation(q, n) if abs(n.x) > .8 else lane(q) if n.z > .7 else h.front(q) if n.y < -.4 else gold(q, n), True) for i in range(4)]
        bar((x, 356, -36), (x, 404, 30), 14, 10, side, X, True)
        for c, a, b in ((608, 264, 310), (694, 262, 314), (785, 260, 325), (867, 258, 331), (938, 257, 336), (1015, 256, 342)): bar((x, a, c-1040), (x, b, c-1040), 13, 7, side)
        for a, b, c, e in ((556, 304, 598, 264), (620, 264, 680, 312), (708, 312, 768, 264), (800, 264, 853, 326), (878, 326, 924, 262), (950, 262, 1002, 342), (1028, 342, 1084, 258)): bar((x, b, a-1040), (x, e, c-1040), 11, 6, side)
        for a, b, u, v in ((589, 629, 250, 269), (763, 809, 246, 271), (918, 956, 246, 267), (672, 716, 306, 330), (847, 884, 316, 344), (994, 1035, 330, 358)):
            z, o = (x+8, 1) if x > 250 else (x-8, -1); plate([(z, v, a-1040), (z, v, b-1040), (z, u, b-1040), (z, u, a-1040)][::o], elevation)
    # Flat straps span the actual sloping chords on both faces of the jib.
    stations = (-507, -432, -346, -255, -173, -102, -25)
    for heights in ((260, 258, 256, 254, 252, 251, 251), (306, 314, 322, 330, 337, 343, 350)):
        for d, y in zip(stations[1:], heights[1:]):
            bar((227, y, d), (279, y, d), 10, 5, gold, V((0, 0, 1)))
        for a, b, u, v in zip(stations, stations[1:], heights, heights[1:]):
            for x0, x1 in ((226, 280), (280, 226)):
                w = 3.5/math.hypot(b-a, x1-x0)
                dx, dd = (b-a)*w, (x0-x1)*w
                lift = -.4 if x0 < x1 else .4
                plate([(x+o*dx, y+lift+o*dd*(v-u)/(b-a), d+o*dd)
                       for x, y, d, o in ((x0, u, a, 1), (x1, v, b, 1), (x1, v, b, -1), (x0, u, a, -1))], gold)
    # The tip block is wider than the pulley in the plan. Fit its riveted cheeks separately.
    def tip(q, n):
        if abs(n.x) > .8: return elevation(q, n)
        return h.A.face('front', [(p.x/s+h.cx, 234+24*(302-(h.g-p.z/s))/42) for p in q])
    rings([(260, 222, 284, -572, -502), (302, 222, 284, -572, -502)], tip,
          over((222, 284), (469, 553), (-572, -502), (1440, 1352)), gold)
    for x in (232, 266): h.section(x-3, x+3, [(-524, 262), (-524, 232), (-518, 222), (-500, 222), (-493, 232), (-493, 262)], gold, elevation)
    m.lathe(h.at(238, 238, -509), X, [(0, 29*s), (22*s, 29*s)], 10, lambda q, n: elevation(q, n) if abs(n.x) > .8 else coil(q, n), True); m.lathe(h.at(238, 301, -536), X, [(0, 21*s), (22*s, 21*s)], 8, side, True)
    # ropes, hook block and hook
    for x, a, b, c, e in ((241, 545, 218, 1210, 80), (251, 551, 227, 1201, 87), (259, 557, 242, 1199, 97), (254, 553, 250, 1209, 106)): h.rod((x, b, a-1040), (x, e, c-1040), 3.6, cable, 3)
    for x, a, b in ((244, 1229, 1262), (262, 1227, 1259)): h.rod((x, 95, a-1040), (x, 171, b-1040), 3.6, cable, 3)
    for x, c in ((238, 488), (248, 496), (248, 511), (258, 521)): h.rod((x, 301, c-1040), (x, 474, c-1040), 3.2, cable, 3)
    block = [(482, 484), (492, 463), (518, 463), (530, 482), (520, 521), (490, 521)]; e = [(c-1040, y) for c, y in block]; m.face([h.at(267, y, d) for d, y in e[::-1]], elevation, True); m.face([h.at(231, y, d) for d, y in e], elevation, True)
    for i, (a, b) in enumerate(zip(e, e[1:]+e[:1])): m.face([h.at(231, a[1], a[0]), h.at(231, b[1], b[0]), h.at(267, b[1], b[0]), h.at(267, a[1], a[0])][::-1], (lambda q, n: [h.A.uv('hook', p.x/s+h.cx-231, min(54, max(0, 54-(521-(h.g-p.z/s))*54/58))) for p in q]) if i in (0, 2, 3, 5) else gold, True)
    h.pipe([(248, y, c-1040) for c, y in ((505, 519), (505, 532), (518, 543), (523, 557), (514, 570), (499, 571), (490, 559), (494, 547))], [4, 5, 5, 6, 6.5, 6, 5, 2], 4, elevation, True)
    # The rotating house carries its own ladder. The fixed ladder runs beside the rear portal.
    for x in (234, 262):
        h.pipe([(x, 282, 368), (x, 251, 368), (x, 251, 399), (x, 481, 399)], 2.8, 4, gold, True)
        for y, d in ((280, 366), (336, 365), (404, 365), (481, 388)):
            h.rod((x, y, d), (x, y, 399), 4, gold, 3)
        h.pipe([(x, 492, 345), (x, h.g, 345)], 2.8, 4, gold, True)
        for y, d in ((569, 326), (696, 319), (783, 320)):
            h.rod((x, y, d), (x, y, 345), 4, gold, 3)
    for d, start, end, count in ((399, 252, 463, 11), (345, 504, h.g-12, 21)):
        for y in np.linspace(start, end, count):
            h.rod((234, y, d), (262, y, d), 4.5, gold, 3)
    for y, support, depth in ((597, 574, 325), (755, 783, 319)):
        # Leave the rung bay clear between the two side strips of each landing.
        for x, sign in ((234, -1), (262, 1)):
            h.box(*sorted((x, x+sign*6)), y-4, y+4, 325, 351, gold)
            h.rod((x, support, depth), (x, y, 337), 5, gold, 3)
            u = x+sign*4
            h.pipe([(u, y-3, 327), (u, y-43, 327), (u, y-43, 378), (u, y-3, 378)], 2.4, 3, gold)
            h.rod((u, y-23, 327), (u, y-23, 378), 3, gold, 3)
        h.box(228, 268, y-4, y+4, 351, 380, gold)
        h.rod((230, y-43, 378), (266, y-43, 378), 3, gold, 3)
        h.solid(340, 376, y-4, 318, 380, y+4)
    return h

def cargo_ship():
    """Group 3. Hull from its water lines, a rim round the deck, containers, two deck cranes and the bridge with all its masts, pipes and rails."""
    def tiled(rgb, l, t, r, b): p = rgb[t:b, l:r].copy(); p = np.concatenate([p, p[:, ::-1]], 1); p = np.concatenate([p, p[::-1]], 0); return np.tile(p, (rgb.shape[0]//p.shape[0]+1, rgb.shape[1]//p.shape[1]+1, 1))[:rgb.shape[0], :rgb.shape[1]]
    def rear(rgb):
        heal(rgb, (1404, 614, 1445, 669), -46)
        # Save the funnel in its own crop before clearing it from the decks behind it.
        for b in ((126, 430, 195, 481), (102, 482, 216, 535)):
            heal(rgb, b, 0, tiled(rgb, 75, 512, 94, 531))
    def ready(rgb):
        raw = rgb.copy(); white = tiled(raw, 1216, 552, 1262, 576); W = np.concatenate([raw[552:576, 1216:1262], raw[575:551:-1, 1216:1262]]*2); W = np.concatenate([W, W[:, ::-1]]*3, 1)
        heal(rgb, (134, 473, 187, 552), 0, white, None, 2); heal(rgb, (1250, 463, 1297, 478), 0, white, None, 1); heal(rgb, (1382, 536, 1404, 604), 0, white, None, 1); heal(rgb, (398, 612, 438, 670), 42, raw, None, 2); heal(rgb, (78, 610, 111, 664), 34, raw, None, 2); heal(rgb, (212, 610, 246, 664), -34, raw, None, 2)
        plate = tiled(picture('buildings/cargo_ship_top.webp'), 464, 727, 560, 784)[:228, :384]
        drums = picture('buildings/cargo_ship_top.webp')
        return dict(stack=(picture('buildings/cargo_ship_back.webp')[380:535, 118:203], 1.2), cable=(drums[1198:1226, 434:467], 1.6), soot=(drums[106:128, 500:522], 1.4), deck=(plate, .7), gold=(raw[455:466, 640:705], 1.3), white=(W, .8), pipe=(raw[412:455, 1323:1333].transpose(1, 0, 2), 1.3), post=(raw[450:505, 719:736].transpose(1, 0, 2), 1), red=(tiles(raw, 510, 678, 1198, 747, 688, 172), .55), rust=(raw[634:654, 413:421].transpose(1, 0, 2), 1.5))
    def roof(rgb):
        deck, white = tiled(rgb, 464, 727, 560, 784), tiled(rgb, 431, 236, 447, 320)
        for b in ((468, 72, 556, 172), (376, 120, 417, 240), (412, 120, 444, 194), (580, 120, 612, 194), (606, 120, 648, 240), (371, 318, 402, 362), (620, 318, 652, 362), (456, 366, 568, 1114), (369, 368, 463, 410), (561, 368, 654, 410), (369, 1090, 463, 1114), (561, 1090, 654, 1114), (388, 1132, 424, 1182), (598, 1132, 634, 1182), (408, 1178, 494, 1250), (530, 1178, 614, 1250), (490, 1236, 532, 1300), (455, 1312, 495, 1360), (527, 1312, 568, 1360)): heal(rgb, b, 0, deck, None, 2)
        heal(rgb, (426, 205, 596, 350), 0, white, None, 2)
    h = Works('CargoShip', 'cargo_ship', 'cargo_ship', 80*479/1169, wall=336, ready=ready, roof=roof, rear=rear); h.cx = 160; s, m = h.s, h.m; gold, white, pipe, post, red, rust = [h.grain(k) for k in ('gold', 'white', 'pipe', 'post', 'red', 'rust')]
    X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
    def top(q, n=None, by=0): return [h.A.uv('top', 512+min(155, max(-155, (p.x/s+h.cx-160)*1.245)), min(1490, max(44, 1494-p.y/s*1.245+by))) for p in q]
    low, soot = h.grain('deck'), h.grain('soot')
    def cube(x0, x1, y0, y1, d0, d1, paint, front=None, side=None, over=None, back=None, no='u'):   # a box without its hidden faces: u under, t top, f front, b back, l left, r right
        a, b, c, d, e, f = x0, x1, y0, y1, d0, d1; F = dict(f=(((a, d, e), (b, d, e), (b, c, e), (a, c, e)), front), b=(((b, d, f), (a, d, f), (a, c, f), (b, c, f)), back), r=(((b, d, e), (b, d, f), (b, c, f), (b, c, e)), side), l=(((a, d, f), (a, d, e), (a, c, e), (a, c, f)), side), t=(((a, c, e), (b, c, e), (b, c, f), (a, c, f)), over), u=(((a, d, f), (b, d, f), (b, d, e), (a, d, e)), h.dark))
        for k, (q, p) in F.items(): k in no or m.face([h.at(*e) for e in q], p or paint, True)
    def bar(a, b, w, t, paint, o=X, ends=False):
        a, b = h.at(*a), h.at(*b); v = o.cross((b-a).normalized()).normalized()*s*w/2; k = o*s*t/2; m.loft([[p-v-k, p+v-k, p+v+k, p-v+k] for p in (a, b)], paint, ends, flat=True)
    def spin(x, y, d, rows, n, paint, caps=True, axis=Z): m.lathe(h.at(x, y, d), axis, [(a*s, b*s) for a, b in rows], n, paint, caps)
    # hull: stations along the rim, four water lines each
    line = lambda d: float(np.interp(d, (0, 81, 166, 186, 874, 891), (577, 588, 597.5, 617.5, 617.5, 601.5))); half = lambda d: float(np.interp(d, (0, 40, 87, 130, 181, 240, 1138, 1160, 1168), (1.5, 40, 76, 101, 119, 126, 126, 115, 98)))
    grid = []
    for d in (0, 40, 87, 130, 166, 186, 240, 874, 891, 1100, 1138, 1160, 1168):
        g = min(1, .62+.38*d/240); u = min(1, d/240); w = half(d); a = max(0, (d-1100)/68); grid.append([(w, line(d), d), (w*g*.965, 640, max(d, 27*(1-u)+d*u) if d < 240 else d), (w*g*.905, 672, 44*(1-u)+d*u-4*a), (w*g*.86, 715, 37*(1-u)+d*u-43*a), (max(1, w*g*(.68-.3*a)), 749.5, 60*(1-u)+d*u-46*a)])
    def stern(q, n=None):
        return [h.A.uv('back', 159-p.x/s*1.04, h.g-p.z/s) for p in q]
    def bow(q, n):
        # Keep the stem's centre seam on the stem and the water line level.
        if min(p.y/s for p in q) > 41 and abs(n.x) > .82: return h.side(q, n)
        return [h.A.uv('front', 160+p.x/s*1.32, float(np.interp(h.g-p.z/s, (577, 640, 672, 715, 750), (576, 633, 668, 711, 744)))) for p in q]
    P = lambda e, k: h.at(160+k*e[0], e[1], e[2])
    for a, b in zip(grid, grid[1:]):
        for i in range(4): m.face([P(a[i+1], 1), P(b[i+1], 1), P(b[i], 1), P(a[i], 1)], bow if a[0][2] < 87 else h.side); m.face([P(b[i+1], -1), P(a[i+1], -1), P(a[i], -1), P(b[i], -1)], bow if a[0][2] < 87 else lambda q, n: h.side(q, V((-1, 0, 0))))
        m.face([P(a[4], -1), P(b[4], -1), P(b[4], 1), P(a[4], 1)], red, True)
    e = grid[-1]; [m.face([P(e[i+1], 1), P(e[i+1], -1), P(e[i], -1), P(e[i], 1)], lambda q, n: stern(q), True) for i in range(4)]
    e = grid[0]; [m.face([P(e[i+1], -1), P(e[i+1], 1), P(e[i], 1), P(e[i], -1)], bow, True) for i in range(4)]
    # deck inside a raised rim
    inner = [(max(.5, w[0][0]-10), w[0][1]+4, min(1158, max(w[0][2], 12)), w[0]) for w in grid]
    for (a, y, d, o), (b, z, e, u) in zip(inner, inner[1:]):
        for l, r, w in ((-1, -.4, 64), (-.4, .4, 0), (.4, 1, -64)) if 186 <= d < 874 else ((-1, 1, 0),):   # under the containers the picture shows no deck, so its middle lane is laid there
            m.face([h.at(160+l*a, y, d), h.at(160+r*a, y, d), h.at(160+r*b, z, e), h.at(160+l*b, z, e)], lambda q, n, w=w: top([p+X*w*1.35*s for p in q]), True)
        for k in (1, -1):
            for q in ([h.at(160+k*o[0], o[1], o[2]), h.at(160+k*u[0], u[1], u[2]), h.at(160+k*b, z-4, e), h.at(160+k*a, y-4, d)], [h.at(160+k*a, y-4, d), h.at(160+k*b, z-4, e), h.at(160+k*b, z, e), h.at(160+k*a, y, d)]): m.face(q[::k], top if abs((q[1]-q[0]).cross(q[2]-q[0]).normalized().z) > .5 else h.side, True)
    a, y, d, o = inner[-1]; m.face([h.at(160-o[0], y-4, 1168), h.at(160-a, y-4, d), h.at(160+a, y-4, d), h.at(160+o[0], y-4, 1168)], top, True); m.face([h.at(160-a, y-4, d), h.at(160+a, y-4, d), h.at(160+a, y, d), h.at(160-a, y, d)][::-1], top, True)
    h.wedge([(160+k*half(d), y, d) for d in (0, 87, 181) for k in (1, -1) for y in (611, 700)]); h.solid(41, 279, 611, 181, 1119); h.solid(60, 260, 611, 1119, 1168)
    # anchors in their hawse rings, bollards and winches on the foredeck
    for k in (1, -1):
        c = h.at(160+k*59, 630, 86); o = V((k*.8, -.6, 0)); m.lathe(c-o*s*3, o, [(0, 14*s), (9*s, 13*s), (9*s, 9*s), (6*s, 9*s)], 8, lambda q, n: soot(q, n) if n.dot(o) > .9 and len(q) > 4 else rust(q, n), True); c = c+o*s*8; w = V((.6, .8*k, 0))*k
        for a, b, t in (((0, 6), (0, -28), 5), ((-15, -19), (0, -29), 5), ((0, -29), (15, -19), 5)):
            p, q = [c+(w*u+Z*v)*s for u, v in (a, b)]; m.tube([p, q], t*s/2*1.3, 4, gold, True)
    for x, y, d, r, t in ((74, 594, 132, 6.5, 30), (246, 594, 132, 6.5, 30), (128, 588, 64, 6, 24), (192, 588, 64, 6, 24), (160, 597, 116, 6, 28), (54, 619, 860, 4.5, 40), (266, 619, 860, 4.5, 40)):
        y = line(d)+4; spin(x, y, d, [(0, r), (t-5, r), (t-5, r+2.5), (t, r+2)], 5, post)
    for x in (112, 208):
        y = line(158)+4
        for u in (-20, 20): cube(x+u-3, x+u+3, y-32, y, 138, 178, post)
        def winding(q, n):
            if abs(n.x) > .6: return post(q, n)
            return [h.A.uv('cable', 16+.85*(p.x/s+160-x), 14+12*n.z+5*(p.y/s-158)/14) for p in q]
        spin(x-17, y-17, 158, [(0, 14), (34, 14)], 8, winding, False, X)
    # Each lane has its own seven lids. The side elevations fix the gaps at the crane posts.
    lids = [(994,1093), (889,988), (785,883), (683,780), (581,679), (480,577), (379,476)]
    bays = [(517,613,552), (617,707,560), (766,854,552), (858,935,560), (941,1027,552), (1082,1135,552), (1135,1191,552)]
    for x0, left in ((203, 565), (51, 375)):
        for index, ((a, b, y), (e, f)) in enumerate(zip(bays, lids)):
            # The yellow and blue pair trades places between elevations and plan.
            u0, u1, v0 = bays[5-index if index in (2, 3) and x0 == 203 else index]
            def wall(q, n):
                return [h.A.uv('left' if x0 == 51 else 'side', 1840-u if x0 == 51 else u, v0+2+(592-v0)*(h.g-p.z/s-y)/(621.5-y)) for p in q
                        for u in [u0+3+(u1-u0-6)*((p.y/s-a+336)/(b-a) if abs(n.x) > .6 else (p.x/s+160-x0)/65)]]
            def hat(q, n):
                return [h.A.uv('top', left+81*(p.x/s+160-x0)/65, f-(f-e)*(p.y/s-a+336)/(b-a)) for p in q]
            cube(x0, x0+65, y, 621.5, a-336, b-336, wall, wall, wall, hat, wall, '' if a == 517 else 'u')
        for a, b in ((181, 371), (429, 688), (746, 854)): h.solid(x0, x0+65, 556, a, b, 618)
    # deck cranes
    for d in (392, 714):
        C = d+336; col = lambda q, n: [h.A.uv('side', C+(p.y/s-d if abs(n.x) > .5 else p.x/s), min(590, h.g-p.z/s)) for p in q]
        spin(160, 621.5, d, [(0, 14.5), (91, 14.5), (91.5, 21), (100, 21), (105, 16), (189, 12)], 7, col); spin(152, 426, d+2, [(0, 8), (16, 8)], 8, lambda q, n: h.side(q, n) if abs(n.x) > .8 else gold(q, n), True, X); h.solid(146, 174, 430, d-14, d+14, 618)
        R = [[h.at(160+a*w, y, d-e) for a, y in ((-1, t), (1, t), (1, z), (-1, z))] for e, w, t, z in ((213, 4, 453, 464), (12, 9, 451.5, 473.5))]; m.loft(R, lambda q, n: h.side(q, n) if abs(n.x) > .7 else [h.A.uv('top', 512+(p.x/s)*1.2, 1040-190*min(1, max(0, (p.y/s-d+213)/200))) for p in q] if n.z > .7 else gold(q, n), True, flat=True)
        bar((160, 471, d-60), (160, 512, d-12), 7, 7, gold); h.rod((160, 424, d-2), (160, 453, d-190), 2, pipe, 3); spin(155, 468, d-207, [(0, 6), (10, 6)], 6, gold, True, X)
        for u in (-210, -203): h.rod((160, 468, d+u), (160, 510, d+u), 1.8, pipe, 3)
        spin(156, 514, d-206.5, [(0, 7), (8, 7)], 6, lambda q, n: h.side(q, n) if abs(n.x) > .8 else pipe(q, n), True, X); h.pipe([(160, 519, d-206), (160, 527, d-205), (160, 533, d-202), (160, 536, d-207), (160, 531, d-212)], [1.6, 2, 2.4, 2.2, 1], 4, pipe, True)
    # deck house
    face = lambda q, n: [h.A.uv('front', min(252, max(67, h.cx+p.x/s)), h.g-p.z/s) for p in q]
    cube(65, 254, 482, 548, 871, 1045, white, face, h.side, low, stern, 'u'); cube(65, 254, 548, 621.5, 871, 1045, white, None, None, None, None, 't')
    for x, o in ((254, 1), (65, -1)): m.face([h.at(x+.3*o, 580, 873), h.at(x+.3*o, 580, 1043), h.at(x+.3*o, 547.5, 1043), h.at(x+.3*o, 547.5, 873)][::o], h.side, True)
    cube(65, 254, 538, 580, 1045, 1119, white, None, h.side, None, stern, 'fu'); cube(65, 254, 580, 605.5, 1045, 1119, white, None, None, None, stern, 'ftu'); cube(58, 261, 532, 539, 1043, 1128, white, None, h.side, low, stern, ''); cube(56, 263, 476, 483, 912, 1050, white, None, lambda q, n: h.side(q, n), low, None, '')
    cube(44, 276, 465, 473, 854, 892, white, lambda q, n: h.front(q), lambda q, n: h.side(q, n), low, None, '')
    for x, y, k in ((66, 45, 1), (253, 275, 1)):
        for d in (872, 890): m.face([h.at(x, 473, d), h.at(y, 473, d), h.at(x, 489, d)][::1 if y < x else -1][::-1], white, True); m.face([h.at(x, 473, d+.3), h.at(y, 473, d+.3), h.at(x, 489, d+.3)][::1 if y < x else -1], white, True)
    B = [[h.at(x, y, d) for x, d in ((l, f), (r, f), (r, 959), (l, 959))] for y, l, r, f in ((431, 99, 221, 855.5), (483, 102, 219, 865.5))]
    for i in range(4): j = (i+1) % 4; m.face([B[1][i], B[1][j], B[0][j], B[0][i]], (lambda q, n: [h.A.uv('front', h.cx+p.x/s, min(463, h.g-p.z/s)) for p in q], h.side, stern, h.side)[i], True)
    m.face(B[1][::-1], white, True); lidd = lambda q, n=None: [h.A.uv('top', 420+182*(p.x/s+160-89)/142, 358-160*(p.y/s-845)/125) for p in q]; cube(89, 231, 418, 431, 845, 970, white, lambda q, n: h.front(q), lambda q, n: h.side(q, n), lidd, None, ''); cube(134, 186, 454, 476.2, 959, 978, white, None, lambda q, n: h.side(q, n))
    h.solid(63, 257, 476, 863, 1042, 604); h.solid(63, 257, 530, 1042, 1125, 604); h.solid(63, 257, 428, 854, 961, 478)
    for x, o in ((254, 1), (65, -1)):   # little balconies at the front corners, and the life rings
        cube(min(x, x+12*o), max(x, x+12*o), 532, 539, 857, 872, white, lambda q, n: h.front(q), None, None, None, ''); h.pipe([(x+11*o, 532, 871), (x+11*o, 513, 871), (x+11*o, 513, 858), (x, 513, 858)], 1.4, 3, gold); h.rod((x+11*o, 532, 858), (x+11*o, 513, 858), 2.6, gold, 3); h.ribbon([(x+11*o, 522, 871), (x+11*o, 522, 858), (x, 522, 858)], 1.8, gold)
        spin(x if o > 0 else x-4, 540.5, 935.5, [(0, 13), (4, 12)], 8, lambda q, n: h.side(q, n) if abs(n.x) > .7 else [h.A.uv('side', 1272, 529.5)]*len(q), True, X); a = 226.5 if o > 0 else 91.5; m.lathe(h.at(a, 530.5, 871.5), -Y, [(0, 13*s), (4*s, 12*s)], 8, lambda q, n: h.front(q) if n.y < -.7 else [h.A.uv('front', a, 519.5)]*len(q), True)
    # funnel, open at the top
    def stack(q, n):
        if abs(n.y) > .7 or h.g-sum(p.z for p in q)/len(q)/s > 475:
            return [h.A.uv('stack', 42-p.x/s, min(132, h.g-p.z/s-380)) for p in q]
        if n.x < 0:
            return [h.A.uv('left', 456-(p.y/s-1050)*.86, min(475, h.g-p.z/s) if h.g-p.z/s < 480 else 454+(h.g-p.z/s-480)*.36) for p in q]
        i = 0 if abs(n.x) > .7071 else 1; return [h.A.uv('side', 1386+max(-1, min(1, ((p.y/s-1050) if i == 0 else p.x/s)/r_(h.g-p.z/s)))*(r_(h.g-p.z/s)-1.5), min(476, h.g-p.z/s) if h.g-p.z/s < 482 else 482+(h.g-p.z/s-482)*.45) for p in q]
    r_ = lambda y: float(np.interp(y, (380, 478, 535), (24.5, 31, 34)))
    spin(160, 532.3, 1050, [(0, 34), (54.3, 31), (127.3, 27), (130.3, 25.8), (152.3, 24.5)], 12, stack, False)
    ring = lambda y, r: [h.at(160+r*math.cos(t), y, 1050+r*math.sin(t)) for t in (2*math.pi*i/12 for i in range(12))]; A, B, C = ring(380, 24.5), ring(380, 21), ring(438, 19)
    for i in range(12): j = (i+1) % 12; m.face([A[i], A[j], B[j], B[i]], pipe, True); m.face([B[i], B[j], C[j], C[i]], soot, True)
    m.face(C, soot, True); m.face(ring(532.3, 34)[::-1], soot, True)
    # vent pipes
    for x in (92, 228): h.pipe([(x, 478, 992), (x, 415, 992), (x, 404, 996), (x, 400, 1006)], 6.6, 6, pipe, True)
    for x in (72, 248): h.pipe([(x, 533, 1108), (x, 498, 1108), (x, 490, 1111), (x, 486, 1119)], 5, 5, pipe, True)
    h.pipe([(160, 606, 1130), (160, 570, 1130), (160, 562, 1125), (160, 562, 1118)], 6, 6, pipe, True)
    for x, d in ((132, 419), (188, 419), (132, 740), (188, 740)): spin(x, 621.5, d, [(0, 5.5), (46, 5.5)], 6, pipe)
    # masts and lamps
    def glass(x, y, d, t, r): return lambda q, n: [h.A.uv('side', 1270+max(-1, min(1, ((p.x/s+160-x)+(p.y/s-d))/r))*5, 288-14.5*min(1, max(0, (y-h.g+p.z/s)/t))) for p in q]
    def light(x, y, d, r, t=16): spin(x, y, d, [(0, r), (t*.55, r), (t*.8, r*.9), (t, .5)], 6, glass(x, y, d, t, r))
    spin(160, 418.5, 933, [(0, 7), (128, 4)], 6, post); light(160, 291, 933, 6.5); bar((142, 302, 929), (178, 302, 929), 5, 5, gold, Z, True); bar((160, 302, 913), (160, 302, 944), 4, 4, gold, X, True); bar((123, 342, 927), (197, 342, 927), 5, 5, gold, Z, True); bar((160, 343, 890), (160, 343, 928), 5, 5, gold, X, True); bar((160, 356, 938), (160, 356, 965), 3, 3, gold, X, True); h.rod((160, 332, 963), (160, 419, 963), 2, pipe, 3)
    for x in (133, 191): light(x, 340, 927, 3.5, 9)
    for x in (107, 213): h.rod((x, 418.5, 884), (x, 374, 884), 4, gold, 4); spin(x, 374, 884, [(0, 8), (1.5, 8)], 5, gold); light(x, 373, 884, 6.5, 17)
    y = line(88)+4; spin(160, y, 88, [(0, 5), (86, 2.8)], 6, post); light(160, y-85, 88, 5); bar((144, 532, 85), (176, 532, 85), 4, 4, gold, Z, True)
    # rails: round the hull, on the bridge, its wings and the upper decks
    def stake(x, y, d, high):   # a flat post, turned half way so it shows from every side
        a, b = h.at(x, y+.4, d), h.at(x, y-high, d); o = V((.7, .7 if x < 160 else -.7, 0))*s*1.5; k = V((-o.y, o.x, 0))*.15; q = [a-o, a+o, b+o, b-o]; m.face([p+k for p in q[::-1]], gold, True); m.face(q, gold, True)
    def rail(path, posts, high=22, w=1.7, mid=True):
        up = [(x, y-high, d) for x, y, d in path]; h.pipe(up, w, 3, gold); mid and h.ribbon([(x, y-high*.52, d) for x, y, d in path], 2, gold, True, abs(path[0][2]-path[-1][2]) < 1)
        L = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(path, path[1:])])])
        for t in np.linspace(0, L[-1], posts): x, y, d = [float(np.interp(t, L, [p[i] for p in path])) for i in range(3)]; stake(x, y, d, high)
    edge = lambda k, ds: [(160+k*max(1, half(d)-4), line(d), d) for d in ds]
    for k in (1, -1):
        rail(edge(k, (6, 40, 87, 130, 166)), 8, 19); rail(edge(k, (188, 240, 868)), 20, 22); rail([(160+k*122, 601.5, 896), (160+k*122, 601.5, 1138), (160+k*101, 601.5, 1164), (160, 601.5, 1164)], 14, 21); h.rod((160+k*122, 595, 868), (160+k*122, 580.5, 896), 3.4, gold, 3)
        for c in (427, 620, 717, 768, 874, 1002, 1082, 1204):
            d = c-336; x = 160+k*(half(d)-5); y = line(d); cube(x-5, x+5, y-24.5, y, d-5, d+5, post)
        rail([(160+k*97, 476, 914), (160+k*97, 476, 1048)], 6, 17); rail([(160+k*97, 532.5, 1052), (160+k*97, 532.5, 1125), (160, 532.5, 1125)], 6, 18)
        rail([(160+k*62, 465, 857), (160+k*113, 465, 857), (160+k*113, 465, 890)], 5, 17); rail([(160, 418.5, 850), (160+k*67, 418.5, 850), (160+k*67, 418.5, 964), (160, 418.5, 964)], 9, 18)
    for d in (1054, 1063): h.rod((257, 604, d), (257, 498, d), 2.6, gold, 3)
    for i in range(10): h.rod((257, 600-10*i, d-9), (257, 600-10*i, d), 2.2, gold, 3)
    return h


def tiles(rgb, l, t, r, b, w, k):
    """Group 3. A clean patch of a picture mirrored into a sheet of w by k pixels."""
    p = rgb[t:b, l:r].copy(); p = np.concatenate([p, p[:, ::-1]], 1); p = np.concatenate([p, p[::-1]], 0); return np.tile(p, (k//p.shape[0]+1, w//p.shape[1]+1, 1))[:k, :w]

def outward(h, rings, paint, first=True, last=True, smooth=False):
    """Group 3. Skin over closed rings, every face turned out of its ring, also where the outline bends inwards."""
    mid = [sum(r, V((0, 0, 0)))/len(r) for r in rings]; n = len(rings[0])
    def face(q, away, flat):
        k = sum(((q[i]-q[0]).cross(q[i+1]-q[0]) for i in range(1, len(q)-1)), V((0, 0, 0)))
        if k.length > 1e-7: h.m.face(q if k.dot(away) > 0 else q[::-1], paint, flat)
    turn = lambda r: sum(((r[i]-r[0]).cross(r[i+1]-r[0]) for i in range(1, n-1)), V((0, 0, 0)))
    for a, b in zip(rings, rings[1:]):
        big = max((a, b), key=lambda r: turn(r).length); no = turn(big)
        for i in range(n): j = (i+1) % n; face([a[i], a[j], b[j], b[i]], (big[j]-big[i]).cross(no), not smooth)
    if first: face(list(rings[0]), mid[0]-mid[1], True)
    if last: face(list(rings[-1]), mid[-1]-mid[-2], True)

def hull_rings(h, stations, n):
    """Group 3. Rings of a fuselage: (column of the side view, top, bottom, half the width, how square)."""
    out = []
    for c, a, b, r, e in stations:
        k = 2/e; f = lambda v: math.copysign(abs(v)**k, v); out.append([h.at(h.cx+r*f(math.cos(t)), (a+b)/2-(b-a)/2*f(math.sin(t)), c-h.w) for t in (math.tau*(i+.5)/n for i in range(n))])
    return out

def roller(h, x, d, r, half, px, py, tread, n=10, size=None):
    """Group 3. A wheel whose sides wear the wheel of the side picture round (px, py)."""
    k = (size or r)/r*.96; y = h.g-r
    h.m.lathe(h.at(x-half, y, d), (1, 0, 0), [(0, r*.86*h.s), (half*.4*h.s, r*h.s), (half*1.6*h.s, r*h.s), (2*half*h.s, r*.86*h.s)], n, lambda q, nn: [h.A.uv('side', px+(p.y/h.s-d)*k, py-(p.z/h.s-h.g+y)*k) for p in q] if abs(nn.x) > .8 else tread(q, nn), True)
    h.solid(x-half, x+half, y-r, d-r, d+r)

def airliner():
    """Group 3. Round fuselage, swept wings with winglets, flap fairings, open engines on pylons, tail and landing gear."""
    def rear(rgb):
        # The projecting wing, nacelle and tailplane have their own surfaces.
        raw = rgb.copy()
        heal(rgb, (902, 523, 992, 547), 147, raw, None, 1)
        heal(rgb, (902, 546, 1238, 606), 0, np.tile(raw[:, 1240:1385], (1, 11, 1)), None, 1)
        heal(rgb, (648, 511, 764, 546), 0, np.repeat(raw[:, 772:773], rgb.shape[1], 1))
    def ready(rgb):
        raw = rgb.copy(); heal(rgb, (1163, 524, 1242, 551), -147, raw, None, 1); clean = rgb.copy(); xs = np.arange(rgb.shape[1]); clean = clean[:, np.where((xs > 767) & (xs < 1260), 767+(xs-767) % 145, xs)]
        heal(rgb, (912, 547, 1246, 606), 0, clean, None, 1); heal(rgb, (1384, 510, 1500, 548), 0, np.repeat(raw[:, 1376:1377], rgb.shape[1], 1), None, 2)
        under = picture('buildings/airliner_bottom.webp')
        mask = painted(under, studio(under))
        heal(under, (753, 139, 783, 202), (0, 72))
        for x in (678, 816):
            heal(under, (x, 437, x+43, 549), (0, 128), np.tile(under[:, 746:789], (1, 36, 1)))
        for x in (622, 859): heal(under, (x, 407, x+55, 463), (0, 68))
        return dict(port=(picture('buildings/airliner_back.webp')[573:635, 1132:1219], 1), under=(spread(under[72:953, 480:1056], 32, mask[72:953, 480:1056]), .64), skin=(tiles(raw, 815, 506, 1000, 523, 370, 136), .6), belly=(tiles(raw, 800, 576, 925, 598, 375, 132), .6), cowl=(raw[573:635, 929:1017], 1), orange=(raw[547:557, 800:900], 1), dark=(raw[626:650, 209:219].transpose(1, 0, 2), 1), metal=(raw[590:618, 1020:1044], 1))
    h = Works('Airliner', 'airliner', 'airliner', 36*284/875, wall=637, ready=ready, rear=rear); h.cx = 307; s, m = h.s, h.m; skin, belly, orange, dark, metal = [h.grain(k) for k in ('skin', 'belly', 'orange', 'dark', 'metal')]; X, Y = V((1, 0, 0)), V((0, 1, 0))
    U = lambda x: 513+(x-307)*.9; W = lambda d: 1494-d*1.662
    def above(q, n=None): return [h.A.uv('top', U(p.x/s+h.cx), min(1488, W(p.y/s))) for p in q]
    def below(q, n=None):
        return [h.A.uv('under', 288+p.x/s*.83, 5+p.y/s*1.01) for p in q]
    def aft(q, n=None):
        return [h.A.uv('back', 305-p.x/s, h.g-p.z/s) for p in q]
    def nose(q): return [h.A.uv('front', h.cx+p.x/s*1.02, float(np.interp(h.g-p.z/s, (499, 546, 558, 605), (477, 543, 556, 601)))) for p in q]
    def body(q, n):
        y = sum(p.y for p in q)/len(q)/s
        if y < 72 and n.y < -.3 and abs(n.x) < .72: return nose(q)
        if n.y > .8: return [h.A.uv('back', 305-p.x/s*.75, 545+(h.g-p.z/s-528)*.67) for p in q]
        if y > 650 and abs(n.x) > .53: return h.side(q, n)
        if y > 740 and n.z < 0:
            return [h.A.uv('under', 288+p.x/s*.6, 5+p.y/s*.956) for p in q]
        if n.z < -.66: return below(q)
        if abs(n.x) > .6 or y < 69: return h.side(q, n)
        return (above(q) if 87 < y < 660 else skin(q, n)) if n.z > 0 else belly(q, n)
    st = [(637.5, 562, 572, 5, 2), (643, 550, 583, 17, 2), (658, 536, 592, 30, 2), (680, 519, 598, 40, 2), (706, 505, 602, 48, 2), (742, 499.5, 604.5, 52, 2), (1236, 499.5, 604.5, 52, 2), (1300, 499.5, 597, 49, 2), (1370, 501, 582, 40, 2), (1440, 507, 562, 26, 2), (1489, 515, 540, 11, 2)]
    outward(h, hull_rings(h, st, 16), body, smooth=True)
    for (a, y, z, r, _), (b, yy, zz, rr, _) in zip(st, st[1:]): h.solid(h.cx-r, h.cx+r, min(y, yy), a-h.w, b-h.w, max(z, zz))
    # the belly fairing between the wings
    arc = [(-49, 562), (-46, 583), (-40, 596), (-27, 604), (0, 608),
           (27, 604), (40, 596), (46, 583), (49, 562)]
    fair = [(258, .28, .68), (302, .85, .94), (366, 1, 1), (473, 1, 1), (532, .48, .67)]
    outward(h, [[h.at(307+x*k, 562+(y-562)*u, d) for x, y in arc] for d, k, u in fair],
            lambda q, n: below(q) if n.z < -.5 else belly(q, n), True, True, True)
    def tyre(x, d, radius, half, px, py):
        # Nine tread facets, with each shoulder meeting the hub on its own side.
        def rubber(q, n):
            if abs(n.x) < .8: return dark(q, n)
            return [h.A.uv('side' if n.x > 0 else 'left', px+(p.y/s-d)*.94 if n.x > 0 else 2148-px-(p.y/s-d)*.94, py-(p.z/s-radius)*.94) for p in q]
        profile = [(-half*s, radius*.86*s), (0, radius*s), (half*s, radius*.86*s)]
        # Start the tread on the ground even with an odd number of facets.
        centre = h.at(x, h.g-radius, d)
        m.loft([[centre+V((dx, r*math.sin(t), -r*math.cos(t))) for t in (i*math.tau/9 for i in range(9))]
                for dx, r in profile], rubber, True)
        h.solid(x-half, x+half, h.g-2*radius, d-radius, d+radius)
    # wings and tail planes, painted by the top picture along their own chord
    def foil(rows, pu, pl, pt, tip=True):
        for o in (1, -1):
            def paint(q, n):
                out = []
                for p in q:
                    x = abs(p.x/s); a, b = [float(np.interp(x, [r[0] for r in rows], [r[i] for r in rows])) for i in (2, 3)]; k = min(.97, max(.03, (p.y/s-a)/(b-a))); u = float(np.interp(x, *pu)); v = float(np.interp(x, *pl)); w = float(np.interp(x, *pt))
                    if n.z >= 0: out.append(h.A.uv('top', 513+u*o, v+(w-v)*k))
                    elif len(rows) == 2:
                        d = (x-16)/101
                        out.append(h.A.uv('under', 288+o*x*1.19, 736+75*d+k*(54-32*d)))
                    else:
                        v = np.interp(x, (40,129,272), (328,385,468))
                        w = np.interp(x, (40,129,272), (450,456,490))
                        out.append(h.A.uv('under', 288+o*x*.985, v+(w-v)*k))
                return out
            outward(h, [[h.at(307+o*x, y-t*e, a+(b-a)*c) for c, e in ((0, 0), (.1, .5), (.4, .6), (1, 0), (.4, -.4), (.1, -.36))] for x, y, a, b, t in rows], paint, True, tip)
            for (x, y, a, b, t), (xx, yy, aa, bb, tt) in zip(rows, rows[1:]): l, r = sorted((307+o*x, 307+o*xx)); h.solid(l, r, min(y, yy)-6, (a+aa)/2, (b+bb)/2, max(y, yy)+6)
    foil([(40, 566, 318, 488, 22), (129, 557, 403, 526, 14), (272, 545.5, 541, 592, 6)], ((40, 51, 272), (84, 88, 440)), ((40, 51, 272), (972, 966, 742)), ((40, 51, 272), (787, 787, 699)))
    foil([(16, 519, 735, 836, 10), (117, 508.5, 840, 874, 4)], ((16, 117), (38, 234)), ((16, 117), (294, 198)), ((16, 117), (189, 149)))
    for o in (1, -1):
        outward(h, [[h.at(307+o*(x+a*w), y, d) for d, a in ((e, 0), ((e+f)/2, 1), (f, 0), ((e+f)/2, -1))] for x, y, e, f, w in ((271, 546, 541, 592, 2.5), (276, 542, 553, 596, 2.4), (279, 532, 572, 599, 1.8), (282, 519, 588, 602, 1.2))], orange)
        # The first ring lies inside the wing and the housings follow the local chord.
        for x, y, d, l in ((177, 553, 481, 78), (232, 549, 528, 64), (92, 561, 456, 71)):
            h.pipe([(307+o*x, y, d), (307+o*x, y+4, d+l*.39), (307+o*x, y+2, d+l)], [2, 4, .6], 4, belly, True)
        # engine: cowl with a lip, fan, core and pylon
        x = 307+o*129.5; c = 600; at = h.at(x, c, 293)
        def cowl(q, n, x=x, o=o):
            out = []
            for p in q: a = math.atan2(p.z/s-(h.g-c), abs(p.x/s+h.cx-x)+.01)/1.5708; out.append(h.A.uv('port', 85-(p.y/s-293), 31-27*a) if n.x < 0 else h.A.uv('cowl', max(2, p.y/s-292), 31-27*a))
            return out
        m.lathe(at, Y, [(0, 26.5*s), (2*s, 29.5*s), (13*s, 31*s), (45*s, 32*s), (82*s, 28*s)], 12, cowl, False)
        fan = lambda q, n, o=o, x=x: [h.A.uv('front', (177.5 if o < 0 else 435)+(p.x/s+h.cx-x), 596.5-(p.z/s-(h.g-c))) for p in q]; ring = lambda r, d: [h.at(x+r*math.sin(t), c-r*math.cos(t), d) for t in (math.tau*i/12 for i in range(12))]
        A, B, C = ring(26.5, 293), ring(22.5, 296), ring(21.5, 306)
        for i in range(12): j = (i+1) % 12; m.face([A[j], A[i], B[i], B[j]], fan, True); m.face([B[j], B[i], C[i], C[j]], metal, True)
        m.face(C[::-1], fan, True); m.lathe(h.at(x, c, 306), -Y, [(0, 6*s), (8*s, .5*s)], 8, fan)
        def exhaust(q, n):
            return [h.A.uv('back', (178 if o > 0 else 434)-(p.x/s+h.cx-x), 600-(p.z/s-(h.g-c))) for p in q]
        E, F, G, H = ring(28, 375), ring(20, 375.5), ring(14, 410), ring(12, 399)
        for ring1, ring2, paint in ((E, F, exhaust), (F, G, metal), (G, H, exhaust)):
            for i in range(12):
                j = (i+1)%12
                m.face([ring2[j], ring2[i], ring1[i], ring1[j]], paint, True)
        m.face(H, exhaust, True)
        h.section(x-4.5, x+4.5, [(312, 570), (330, 565), (400, 552), (440, 554), (455, 566), (418, 580), (376, 580)], belly, belly); h.solid(x-30, x+30, 566, 291, 410, 626)
        # main gear: leg, brace, door and four wheels
        x = 307+o*81; h.pipe([(x, 562, 446), (x, 604, 449), (x, 638, 449)], [5, 4.5, 3], 6, metal); h.rod((x-o*2, 612, 449), (x-o*34, 574, 449), 4, metal, 4); h.box(x-2.2, x+2.2, 636, 641, 431, 466, metal); h.box(x+o*6-1, x+o*6+1, 580, 614, 432, 458, metal)
        for d, px in ((433, 1073.5), (464, 1098)):
            h.rod((x-9, 639, d), (x+9, 639, d), 5, metal, 4)
            for w in (-12, 12): tyre(x+w, d, 14.5, 6.5, px, 639)
    # fin
    F = [(1325, 502), (1365, 484), (1384, 468), (1449, 377), (1458, 371.5), (1493, 371.5), (1458, 522), (1340, 514)]; half = lambda y: float(np.interp(y, (371, 465, 510), (1.6, 5.5, 2.5)))
    outward(h, [[h.at(307+o*half(y), y, c-637) for c, y in F] for o in (-1, 1)], lambda q, n: h.side(q, n) if abs(n.x) > .6 else aft(q) if n.y > .4 else [h.A.uv('front', h.cx+p.x/s*.8, 373+(h.g-p.z/s-371)*.72) for p in q] if n.y < 0 else skin(q, n))
    # nose gear with its two doors
    h.pipe([(307, 598, 109), (307, 642, 109)], [4, 2.6], 6, metal); h.box(299, 315, 640, 644, 107, 111, metal); h.rod((307, 622, 109), (307, 602, 128), 3, metal, 4)
    for o in (1, -1): tyre(307+o*8.5, 109, 11.5, 4.5, 746, 642); h.box(307+o*11-1, 307+o*11+1, 600, 614, 97, 122, skin, None, h.side)
    return h

def small_plane():
    """Group 3. High wing over a square cabin, struts, a turning propeller before the engine, tail and wheels."""
    def rear(rgb):
        heal(rgb, [(1288, 445), (1308, 445), (1366, 587), (1338, 587)], -24)
        heal(rgb, (1328, 567, 1366, 590), -44)
    def ready(rgb):
        raw = rgb.copy()
        for b, u in (((395, 390, 419, 487), 24), ((395, 554, 419, 642), 24), ((396, 484, 418, 510), 17), ((396, 536, 418, 558), 17)): heal(rgb, b, u, raw, None, 1)
        heal(rgb, [(1034, 446), (1062, 446), (1024, 584), (997, 584)], 22, raw, None, 2); heal(rgb, (988, 568, 1028, 596), 42, raw, None, 2)
        under = picture('buildings/small_plane_bottom.webp')
        mask = painted(under, studio(under))
        for l, r in ((557, 702), (831, 978)):
            heal(under, (l, 347, r, 362), (0, 18))
        for x in (713, 819): heal(under, (x-10, 306, x+10, 340), (0, 39))
        return dict(belly=(spread(under[170:855, 380:1156], 32, mask[170:855, 380:1156]), .65), cream=(tiles(raw, 1226, 482, 1290, 506, 256, 96), .7), teal=(tiles(picture('buildings/small_plane_top.webp'), 473, 841, 550, 975, 200, 140), .7), dark=(raw[614:660, 283:301].transpose(1, 0, 2), 1.2), metal=(raw[510:533, 846:862], 1.5), wood=(raw[430:500, 402:412].transpose(1, 0, 2), 1.3), blade=(raw[392:508, 396:418], 1.3), tube=(sample_strip(raw, [(190, 471), (312, 551)], 8), 1.3))
    h = Works('SmallPlane', 'small_plane', 'small_plane', 8*312/675, wall=837, ready=ready, rear=rear); h.cx = 406; s, m = h.s, h.m; cream, teal, dark, metal, wood, tube = [h.grain(k) for k in ('cream', 'teal', 'dark', 'metal', 'wood', 'tube')]; X, Y = V((1, 0, 0)), V((0, 1, 0))
    def below(q, width=1):
        return [h.A.uv('belly', 387+p.x/s*width, 5+p.y/s) for p in q]
    def above(q, n=None, k=1.2): return [h.A.uv('top', 512+p.x/s*k, 1182-p.y/s*1.227) for p in q]
    row = lambda y: float(np.interp(y, (441, 483, 540, 592), (438, 489, 535, 604)))
    def body(q, n):
        y = sum(p.y for p in q)/len(q)/s
        if (y < 48 and n.y < -.38) or (120 < y < 175 and n.y < -.55 and abs(n.x) < .7): return [h.A.uv('front', 406+p.x/s, row(h.g-p.z/s)) for p in q]
        if n.y > .8: return h.back(q)
        if abs(n.x) > .60 or (n.z < 0 and abs(sum(p.x for p in q)) > .001): return h.side(q, n)
        if n.z < 0: return below(q, 1.55)
        if y < 120: return above(q, n, .8)
        if y < 165: return h.front(q)
        return above(q, n, .95) if y > 305 else cream(q, n)
    st = [(868, 489, 556, 37, 2), (878, 487, 567, 50, 2.1), (895, 485, 577, 63, 2.3), (924, 484, 584, 72, 2.5), (957, 482.5, 590, 78, 2.7), (1012, 443, 594, 78, 3.2), (1150, 446, 589, 73, 3), (1220, 457, 580, 60, 2.6), (1300, 469, 569, 45, 2.3), (1400, 479, 555, 27, 2.1), (1491, 492, 534, 11, 2)]
    outward(h, hull_rings(h, st, 16), body, True, True, True)
    for (a, y, z, r, _), (b, yy, zz, rr, _) in zip(st, st[1:]): h.solid(h.cx-r, h.cx+r, min(y, yy), a-h.w, b-h.w, max(z, zz))
    # wing with round tips and the raised roof piece in the middle
    P = [(163, 428), (171, 414), (196, 408.5), (246, 412), (313, 438), (312, 446), (205, 448), (172, 442)]; rows = [(0, 1), (48, 1), (331, 1), (358, .88), (374, .62), (382, .25)]
    for o in (1, -1):
        def wing(q, n, o=o):
            if max(abs(p.x/s) for p in q) < 49: return teal(q, n)
            if min(abs(p.x/s) for p in q) > 330 and abs(n.x) <= .55 and abs(n.z) < .95: return teal(q, n)
            if min(abs(p.x/s) for p in q) > 330 and abs(n.x) > .55:
                return [h.A.uv('side' if o > 0 else 'left', (1004+(p.y/s-174)*1.36 if o > 0 else 1350-(p.y/s-174)*1.36), 407+(h.g-p.z/s-408)*.88) for p in q]
            if n.y < -.55: return [h.A.uv('front', 406+o*float(np.interp(abs(p.x/s), (0, 331, 382), (84, 331, 381))), float(np.interp(h.g-p.z/s, (410, 446), (430, 459)))) for p in q]
            if n.y > .65: return h.back(q)
            if n.z < 0: return [h.A.uv('belly', 387+p.x/s, 192+(p.y/s-175)*.82) for p in q]
            return [h.A.uv('top', 512+min(468, abs(p.x/s)*1.233)*o, 954-115*min(.99, max(.01, (p.y/s-175)/103))) for p in q]
        outward(h, [[h.at(406+o*x, 427+(y-427)*k**.6, 226+(d-238)*.69*k) for d, y in P] for x, k in rows], wing, False, True)
        spans = [rows[0]]+rows[2:]
        for (x, _), (xx, _) in zip(spans, spans[1:]): l, r = sorted((406+o*x, 406+o*xx)); h.solid(l, r, 409, 175, 278, 448)
        # strut, hinges under the wing, leg and wheel
        h.pipe([(406+o*238, 445, 191), (406+o*38, 582, 197)], 5, 6, tube); h.box(406+o*238-9, 406+o*238+9, 440, 449, 184, 199, cream, None, None)
        for x in (168, 280): h.rod((406+o*x, 443, 262), (406+o*x, 455, 262), 4, dark, 4)
        h.pipe([(406+o*60, 574, 192), (406+o*102, 636, 150)], [8.5, 5], 6, tube); h.pipe([(406+o*98, 636, 147), (406+o*118, 636, 147)], 3.5, 6, metal, True); roller(h, 406+o*114, 147, 31, 13, 984, 636.5, dark, 14)
    # Rounded cabin fairing running into the crown of the wing.
    crown = [(178, 425, 430, 22), (182, 417, 436, 39), (193, 404.5, 442, 52),
             (225, 405, 445, 53), (262, 413, 446, 52), (302, 430, 447, 46), (313, 438, 447, 34)]
    def fairing(q, n):
        if n.y < -.35 or abs(n.x) > .65 or n.z < 0: return teal(q, n)
        return [h.A.uv('top', 512+p.x/s*.96, 1000-(p.y/s-173)*1.25) for p in q]
    outward(h, hull_rings(h, [(d+h.w,t,b,r,3.5) for d,t,b,r in crown], 8), fairing, smooth=True)
    # tail plane and fin
    T = [(0, 554, 660), (90, 562, 668), (112, 572, 666), (126, 590, 652), (131, 606, 634)]
    for o in (1, -1):
        paint = lambda q, n, o=o: [h.A.uv('belly', 387+p.x/s*.85, 584+(p.y/s-554)*.56) for p in q] if n.z < 0 else h.back(q) if n.y > .6 else [h.A.uv('top', 512+min(158, abs(p.x/s)*1.233)*o, float(np.interp((p.y/s-554)/114, (0, 1), (504, 397)))) for p in q]
        outward(h, [[h.at(406+o*x, 507-e*(6 if x < 120 else 3), a+(b-a)*c) for c, e in ((0, 0), (.25, 1), (1, .15), (.25, -1))] for x, a, b in T], paint, False, True)
        for (x, a, b), (xx, aa, bb) in zip(T[:2], T[1:3]): l, r = sorted((406+o*x, 406+o*xx)); h.solid(l, r, 500, (a+aa)/2, (b+bb)/2, 514)
    F = [(1300, 472), (1362, 467), (1382, 456), (1418, 371), (1428, 360), (1440, 356.5), (1472, 358.5), (1484, 368), (1493, 500), (1488, 520), (1330, 500)]; half = lambda y: float(np.interp(y, (357, 500), (2.5, 6)))
    outward(h, [[h.at(406+o*half(y), y, c-837) for c, y in F] for o in (-1, 1)], lambda q, n: h.side(q, n) if abs(n.x) > .6 else h.back(q) if n.y > .6 else cream(q, n))
    # propeller: two twisted blades with yellow tips, and the spinner
    m.lathe(h.at(406, 521, 0), Y, [(0, .6*s), (7*s, 9*s), (17*s, 14*s), (29*s, 15.5*s), (29*s, 7*s), (33*s, 7*s)], 10, lambda q, n: [h.A.uv('side', 838+max(1.5, p.y/s*.92), 521.5-math.atan2(p.z/s-(h.g-521), abs(p.x/s)+.01)/1.5708*.8*math.hypot(p.x/s, p.z/s-(h.g-521))) for p in q], True)
    for o in (1, -1):
        B = [[h.at(406+a*w*math.cos(t)-b*2*math.sin(t), 519-o*z, 22+a*w*math.sin(t)*o+b*2*math.cos(t)) for a, b in ((-1, 0), (0, 1), (1, 0), (0, -1))] for z, w, t in ((12, 5, .7), (40, 8.5, .55), (75, 9, .4), (101, 7, .3), (121, 4, .25), (127, 1.5, .2))]
        outward(h, B, lambda q, n, o=o: [h.A.uv('blade', 11.5+max(-8, min(8, p.x/s*.9)), 2+(127-abs(p.z/s-(h.g-519)))*.95) for p in q], False, True)
    # tail wheel
    h.pipe([(406, 548, 575), (406, 590, 606)], 3, 5, tube); h.rod((406, 548, 596), (406, 575, 597), 3, tube, 4)
    for o in (1, -1): h.rod((406+o*6, 586, 604), (406+o*6, 598, 609), 2.5, metal, 4)
    h.pipe([(399, 598, 609), (413, 598, 609)], 2.5, 5, metal, True)
    m.lathe(h.at(401.5, 598, 609), X, [(0, 13*s), (2*s, 15*s), (7*s, 15*s), (9*s, 13*s)], 10, lambda q, n: h.side(q, n) if abs(n.x) > .8 else dark(q, n), True)
    return h

def jet_bridge():
    """Group 3. Glazed passage on hydraulic bogies, folded seal at the aircraft end."""
    def clean_handles(rgb):
        heal(rgb, (135,453,165,490), (0, -39), soft=1)
    def ready(rgb):
        clean_handles(rgb)
        return dict(white=(tiles(rgb, 500, 350, 603, 387, 340, 84), .7),
                    steel=(tiles(rgb, 815, 550, 984, 564, 320, 60), .8),
                    tread=(rgb[708:765, 96:111].transpose(1, 0, 2), 1),
                    hose=(rgb[343:538, 346:355].transpose(1, 0, 2), 1))
    def roof(rgb):
        panel = rgb[367+10:451, 825:889].copy()
        for y in (286, 742):
            for x in (830, 919): rgb[y-50:y+50, x:x+64] = panel[np.arange(100)*74//100]
            heal(rgb, (881, y-34, 931, y+34), (0, -41), rows=lambda yy: yy*0+y)
    h = Works('JetBridge', 'jet_bridge', 'jet_bridge', 6, wall=313, ready=ready, roof=roof, rear=clean_handles)
    h.cx = 149
    white, steel, tread, hose = [h.grain(k) for k in ('white','steel','tread','hose')]
    def plan(q, n):
        if abs(n.z) < .65: return white(q, n)
        return [h.A.uv('top', (629 if n.z > 0 else 907)+p.x/h.s*.79,
                       1003-p.y/h.s*.815 if n.z > 0 else 21+p.y/h.s*.815) for p in q]
    def flank(q, n):
        return [h.A.uv('side' if n.x > 0 else 'left', 313+p.y/h.s if n.x > 0 else 1515-p.y/h.s, h.g-p.z/h.s) for p in q]
    def rear(q, n=None):
        return [h.A.uv('back', 148-p.x/h.s*.97, min(550, max(326, h.g-p.z/h.s))) for p in q]
    # Recess each run of glass behind the seven mullions.
    for look, x in (('right', 270), ('left', 28)):
        edges = [91, 163, 305, 450, 595, 744, 894, 1054, 1138]
        h.pierced(look, x, 88, 1140, 342, 544, [(l+3, r-3, 399, 477, 5, flank) for l,r in zip(edges, edges[1:])], flank, white)
    h.box(25, 273, 324, 343, 74, 1142, plan, white, flank, white)
    h.box(27, 271, 543, 571, 79, 1142, plan, steel, flank, steel)
    h.box(134, 164, 566, 577, 85, 1142, steel)
    h.solid(25, 273, 324, 74, 1142, 571)
    # Terminal surround and recessed double doors.
    for at, look, paint, depth, top, bottom in ((1203,'back',rear,14,313,564), (0,'front',h.front,34,326,551)):
        sign = 1 if at == 0 else -1
        a, b = (34,264) if at == 0 else (23,275)
        h.pierced(look, at, a, b, top, bottom, [(74,224,372,545,depth,paint)], paint, hose if at == 0 else white)
        for x in (140,158):
            h.pipe([(x,456,at+sign*(depth+1)),(x,456,at+sign*(depth-7)),
                    (x,486,at+sign*(depth-7)),(x,486,at+sign*(depth+1))], 2, 3, steel)
    h.box(24, 274, 312, 565, 1140, 1146, white)
    h.box(22, 276, 304, 313, 1127, 1203, plan, white, flank, white)
    h.box(23, 275, 564, 577, 1139, 1203, white, white, flank, steel)
    for x in (23, 265): h.box(x, x+10, 313, 564, 1139, 1202, white, white, flank, white)
    h.box(22, 276, 310, 565, 73, 89, white, h.front, flank, white)
    h.solid(23, 275, 304, 1139, 1203, 577)
    h.solid(33, 265, 326, 0, 74, 551)
    folds = []
    for i in range(11):
        k = (i%2)*4
        folds.append([h.at(x, y, i*7.35) for x,y in ((34-k,326-k),(264+k,326-k),(264+k,551+k),(34-k,551+k))])
    outward(h, folds, lambda q,n: flank(q,n) if abs(n.x) > .5 else plan(q,n), False, False)
    for d in (313, 922):
        h.box(30, 268, 545, 579, d-28, d+28, steel, steel, flank, steel)
        def leg(q, n):
            if h.g-sum(p.z for p in q)/len(q)/h.s > 698: return steel(q, n)
            return [h.A.uv('side', 626+(.88*(p.y/h.s-d) if abs(n.x) > .6 else .88*p.x/h.s), h.g-p.z/h.s) for p in q]
        h.pipe([(149,y,d) for y in (578,608,612,669,671,698,700,739)],
               [18,18,11,11,16,16,12,12], 6, leg)
        h.pipe([(105,739,d),(193,739,d)], 13, 8, steel)
        h.pipe([(165,577,d+19),(168,617,d+23),(177,655,d+37),(171,680,d+29),(157,684,d+10)], 2, 3, hose)
        for x in (104,194):
            def wheel(q, n):
                if abs(n.x) < .8: return tread(q,n)
                centre = (627 if d == 313 else 1235) if n.x > 0 else (1235 if d == 313 else 627)
                return [h.A.uv('side' if n.x > 0 else 'left', centre+math.copysign(1,n.x)*(p.y/h.s-d)*.94, 740-(p.z/h.s-38)*.94) for p in q]
            h.m.lathe(h.at(x, h.g-38, d), (1,0,0), [(u*h.s,r*h.s) for u,r in ((-14,34),(0,38),(14,34))], 10, wheel, True)
            h.solid(x-14,x+14,h.g-76,d-38,d+38)
        h.solid(130,168,575,d-18,d+18,747)
        h.solid(103,195,726,d-14,d+14,752)
    return h


def air_service():
    """Group 3. Twin roller shutters, clerestory windows and a flanged roof duct."""
    def roof(rgb):
        heal(rgb, (296,459,1240,580), (0,-147))
    def ready(rgb):
        return dict(lid=(picture('buildings/air_service_top.webp')[464:575,300:1235], .82),
                    trim=(tiles(rgb, 137, 500, 430, 511, 380, 26), 1),
                    curb=(tiles(rgb, 160, 354, 471, 369, 460, 32), .8),
                    zinc=(tiles(rgb, 287, 302, 392, 331, 185, 64), 1))
    h = Works('AirService', 'air_service', 'air_service', 8, wall=991, ready=ready, roof=roof)
    h.cx = 478
    trim, curb, zinc = [h.grain(k) for k in ('trim', 'curb', 'zinc')]
    def back(q,n=None): return [h.A.uv('back',478-p.x/h.s,h.g-p.z/h.s) for p in q]
    def side(q,n):
        return [h.A.uv('left' if n.x < 0 else 'side',1505-p.y/h.s if n.x < 0 else 991+p.y/h.s,h.g-p.z/h.s) for p in q]
    def flat(q,n):
        return [h.A.uv('top',768+p.x/h.s*1.58, 919-p.y/h.s*1.58) for p in q] if abs(n.z) > .8 else curb(q,n)
    front = []
    for a,b in ((123,446),(516,838)):
        front.extend([(a,b,458,489,7,h.front),(a,b,498,h.g,14,h.front)])
    h.pierced('front',0,34,922,372,h.g,front,h.front,trim)
    h.pierced('back',514,34,922,372,h.g,[(956-b,956-a,458,489,8,back) for a,b in ((123,446),(516,838))],back,trim)
    h.pierced('left',34,0,514,372,h.g,[(a,b,453,485,8,side) for a,b in ((61,184),(320,443))],side,trim)
    h.pierced('right',922,0,514,372,h.g,[(71,195,453,485,8,side),(330,453,453,485,8,side),(367,435,604,h.g,10,side)],side,trim)
    h.box(912,918,681,686,370,385,trim)
    h.m.face([h.at(x,h.g,d) for x,d in ((34,514),(922,514),(922,0),(34,0))], h.dark, True)
    h.solid(34,922,366,0,514)
    h.m.face([h.at(x,366,d) for x,d in ((41,8),(915,8),(915,506),(41,506))],flat,True)
    for a,b,f,g in ((29,927,-4,9),(29,927,505,518),(29,42,9,505),(914,927,9,505)):
        h.box(a,b,351,373,f,g,flat,h.front if f < 0 else curb,side if f == 9 else curb,back if g > 514 else curb)
    # Two quarter turns meet the concrete upstands. Use the same flange stations on top and on both faces.
    profile = [(203,367),(203,343),(207,325),(218,308),(233,298),(249,294),(265,294),(411,294),(547,294),(692,294),(707,294),(723,298),(738,308),(749,325),(753,343),(753,367),
               (707,367),(707,344),(704,338),(698,336),(258,336),(252,338),(249,344),(249,367)]
    def duct(q,n):
        if abs(n.y) > .7: return h.front(q) if n.y < 0 else back(q)
        if n.z > .4:
            return [h.A.uv('lid',float(np.interp(478+p.x/h.s,(203,265,411,547,692,753),(1,187,374,563,750,933))),55-(p.y/h.s-252)*1.78) for p in q]
        if abs(n.x) > .7:
            return [h.A.uv('side' if n.x > 0 else 'left', 1243+(p.y/h.s-252)*(.89 if n.x > 0 else -.89), min(347,h.g-p.z/h.s)) for p in q]
        return zinc(q,n)
    outward(h, [[h.at(x,y,d) for x,y in profile] for d in (222,282)],duct)
    for x in (226,730): h.box(x-26,x+26,344,367,219,285,zinc)
    for x in (265,411,547,692): h.box(x-3,x+3,292,338,220,284,duct,h.front,zinc,back)
    h.solid(203,753,292,222,282,337)
    return h


def air_cargo():
    """Group 3. Three loading bays beneath a continuous clerestory and a standing-seam roof."""
    def ready(rgb):
        return dict(frame=(tiles(rgb, 107, 524, 371, 528, 360, 24), 1.2),
                    reveal=(tiles(rgb, 152, 544, 299, 555, 260, 28), 1),
                    sheet=(tiles(rgb, 241, 421, 321, 473, 180, 72), .9))
    h = Works('AirCargo','air_cargo','air_cargo',11,wall=1123,ready=ready)
    h.cx = 547
    frame, reveal, sheet = [h.grain(k) for k in ('frame','reveal','sheet')]
    def back(q,n=None): return [h.A.uv('back',547-p.x/h.s,h.g-p.z/h.s) for p in q]
    def side(q,n):
        return [h.A.uv('left' if n.x < 0 else 'side',1512-p.y/h.s if n.x < 0 else 1123+p.y/h.s,h.g-p.z/h.s) for p in q]
    def roof(q,n):
        return [h.A.uv('top',768+p.x/h.s*1.367,511+(194.5-p.y/h.s)*1.362) for p in q] if n.z > .6 else frame(q,n)
    glass = [(42,387),(403,707),(723,1053)]
    doors = [(137,314),(468,645),(795,971)]
    front = [(a,b,502,521,4,h.front) for a,b in glass]+[(a,b,542,h.g,10,h.front) for a,b in doors]
    h.pierced('front',0,29,1066,497.5,h.g,front,h.front,reveal)
    h.pierced('back',389,29,1066,497.5,h.g,[(1094-b,1094-a,502,521,4,back) for a,b in glass],back,frame)
    for look,x in (('left',29),('right',1066)):
        holes = [(14,375,502,521,4,side)]
        if look == 'left': holes.append((61,98,575,h.g,5,side))
        h.pierced(look,x,0,389,497.5,h.g,holes,side,frame)
    h.box(31,35,616,620,62,68,reveal)
    h.m.face([h.at(x,h.g,d) for x,d in ((29,389),(1066,389),(1066,0),(971,0),(971,10),(795,10),(795,0),
                                                  (645,0),(645,10),(468,10),(468,0),(314,0),(314,10),(137,10),(137,0),(29,0))],h.dark,True)
    h.solid(29,1066,491,0,389)
    # Facing strips on the jambs and pilasters, with a continuous head flashing.
    for a,b in doors:
        for x in (a-5,b): h.box(x,x+5,537,h.g,-3,1,frame,h.front)
        h.box(a,b,537,542,-3,1,frame,h.front)
    for a,b in ((28,40),(389,401),(709,721),(1055,1067)):
        h.box(a,b,497.5,h.g,-5,1,frame,h.front)
    for x in (28,1059):
        for d in (0,378): h.box(x,x+8,497.5,h.g,d,d+11,frame,h.front,side,back)
    # Gables behind the verge boards. The lip casts a shadow over the glass.
    h.section(28,1067,[(0,492),(194.5,410),(389,492)],sheet,side)
    h.box(22,1073,489,498,-6,395,frame,h.front,side,back)
    for profile in (((-9,487),(194.5,403),(194.5,410),(-9,494)),
                    ((194.5,403),(398,487),(398,494),(194.5,410))):
        h.section(21,1074,profile,roof,side)
        for x in (20,1069): h.section(x,x+6,[(d,y-1) for d,y in profile],frame,frame)
    h.section(20,1075,[(187,404),(194.5,401),(202,404),(202,410),(187,410)],roof,side)
    h.wedge([(x,y,d) for x in (21,1074) for y,d in ((490,0),(403,194.5),(490,389))])
    return h


def plant_block():
    """Group 3. Three adjoining works halls with switchback stairs and a cranked exhaust duct."""
    def ready(rgb):
        raw = rgb.copy()
        # Remove the flight shadows and the duct, keeping the horizontal construction joints.
        for l,r in ((65,123),(365,718)):
            for a,b in ((320 if l>200 else 525,558),(567,720),(729,881),(880,911)):
                if l < 200: rgb[a:b,l:r] = raw[a:b,260:318] if a>=880 else np.tile(raw[a:b,206:230],(1,3,1))[:,:58]
                else: rgb[a:b,l:r] = tiles(raw,518,179,576,313,r-l,b-a) if a<880 else tiles(raw,397,883,503,907,r-l,b-a)
        for y in (361,566,726):
            rgb[y-5:y+5,365:718] = np.tile(raw[y-5:y+5,769:850] if y>370 else raw[y-5:y+5,512:566],(1,7,1))[:,:353]
        for x,y in ((417,446),(583,423),(417,594),(583,606),(417,773),(583,766)):
            rgb[y-2:y+58,x-3:x+95] = raw[239:299,413:511]
        return dict(gold=(raw[328:332,381:413],2), beam=(tiles(raw,382,376,455,384,230,32),1),
                    sill=(tiles(raw,420,296,508,300,130,15),1), duct=(tiles(raw,77,507,113,567,36,428),1.1),
                    rim=(tiles(raw,378,157,605,169,380,33),1), post=(raw[179:345,343:355].transpose(1,0,2),1))
    def roof_clean(rgb):
        for x in (654,882): heal(rgb,(x-14,647,x+14,673),40)
        heal(rgb,(156,638,238,673),97)
    h = Works('PlantBlock','plant_block','plant_block',28,wall=1196,ready=ready,roof=roof_clean)
    h.cx = 530
    gold,beam,sill,duct,rim,post = [h.grain(k) for k in ('gold','beam','sill','duct','rim','post')]
    def back(q,n=None):
        return [h.A.uv('back',float(np.interp(530+p.x/h.s,(40,348,731,1020),(1010,731,346,52))),h.g-p.z/h.s) for p in q]
    def side(q,n):
        return [h.A.uv('left' if n.x<0 else 'side',1438-p.y/h.s*1.12 if n.x<0 else 1196+p.y/h.s,h.g-p.z/h.s) for p in q]
    def roof(q,n):
        if abs(n.z) < .8: return rim(q,n)
        return [h.A.uv('top',float(np.interp(530+p.x/h.s,(37,348,732,1024),(102,493,1049,1435))),669-p.y/h.s*1.15) for p in q]
    def pair(xs,ys,w,k): return [(x,x+w,y,y+k) for x in xs for y in ys]
    front = pair((140,240),(609,772),60,52)+pair((417,583),(242,),90,51)
    front += [(x,x+90,y,y+51) for x,y in ((417,446),(583,423),(417,594),(583,606),(417,773),(583,766))]
    front += pair((784,899),(458,616,776),70,46)
    rear = pair((112,228),(457,615,775),71,47)+pair((415,576),(242,457,615),90,49)+pair((398,611),(775,),73,48)+pair((779,888),(615,775),68,48)
    rev = lambda x: float(np.interp(x,(52,346,731,1010),(1020,731,348,40)))
    rear = [(rev(b),rev(a),y,z) for a,b,y,z in rear]
    def ledge(a,b,y,f,g):
        h.m.loft([[h.at(x,y+w,d) for d,w in ((f,0),(g,0),((g if f<0 else f),5))] for x in (a,b)],sill,True,flat=True)
    for l,r,t in ((40,348,506),(348,731,152),(731,1020,363)):
        for look,d,paint,openings in (('front',0,h.front,front),('back',300,back,rear)):
            holes = [(a,b,y,z,6,paint) for a,b,y,z in openings if l<a<r]
            for a,b,y,z,_,p in holes:
                f,g = (-5,1) if not d else (299,305)
                ledge(a-3,b+3,z,f,g)
            if d and l==348: holes.append((rev(576),rev(508),776,h.g,8,paint))
            h.pierced(look,d,l,r,t+18,h.g,holes,paint,beam)
        h.solid(l,r,t,0,300)
        h.box(l,r,t+11,t+18,0,300,roof)
        for a,b,f,g in ((l-3,r+3,-3,11),(l-3,r+3,289,303),(l-3,l+10,11,289),(r-10,r+3,11,289)):
            h.box(a,b,t+2,t+19,f,g,roof,rim,rim,rim)
        for x in (l+6,r-6):
            for d in (6,294): h.box(x-10,x+10,t,t+19,d-10,d+10,rim)
    for x,look,t,b,ys in ((40,'left',524,h.g,(616,776)),(348,'left',170,524,(242,408)),(731,'right',170,381,(242,)),(1020,'right',381,h.g,(458,616,776))):
        holes = []
        for a,c,y,z in pair((55,176) if look=="right" else (56,193),ys,69 if look=="right" else 75,46):
            if look=='left': a,c = (1438-(1108+c))/1.12,(1438-(1108+a))/1.12
            holes.append((a,c,y,z,6,side))
            h.m.loft([[h.at(x+dx,z+w,d) for dx,w in ((-5,0),(5,0),(0,6))] for d in (a-3,c+3)],sill,True,flat=True)
        h.pierced(look,x,0,300,t,b,holes,side,beam)
    h.m.face([h.at(x,h.g,d) for x,d in ((40,300),(rev(576),300),(rev(576),292),(rev(508),292),(rev(508),300),(1020,300),(1020,0),(40,0))],h.dark,True)
    for x,y in ((48,523),(348,170),(732,170),(1012,381)):
        for d in (-3,296):
            h.box(x-8,x+8,y,h.g,d,d+7,post,h.front,post,back)
            h.box(x-10,x+10,880,h.g,d-1,d+8,beam)
    # The straight stack elbows out over a steel shoe, with four wall straps.
    def zinc(q,n):
        if n.z > .9: return [h.A.uv('top',198+(p.x/h.s+435)*1.3,678-(p.y/h.s+20)*1.3) for p in q]
        return [h.A.uv('duct',18+.86*(p.x/h.s+530-(114 if h.g-p.z/h.s>850 else 95)) if abs(n.y)>.6 else 18+.85*(p.y/h.s+20), h.g-p.z/h.s-484) for p in q]
    h.pipe([(114,906,-20),(114,853,-20),(95,836,-20),(95,486,-20)],18,10,zinc,True)
    for y in (506,571,646,737,795,906):
        x = 114 if y>850 else 95
        h.pipe([(x,y+3,-20),(x,y-3,-20)],21,8,beam,True)
        if y>510: h.box(x-25,x+25,y-3,y+3,-19,1,beam)
    h.box(rev(570),rev(556),841,845,291,296,beam)
    h.solid(76,134,486,-40,0)
    # Treads bear on two continuous stringers. Each run has its own sloping collision hull.
    def tread(q,n):
        if n.z < .7: return beam(q,n)
        return [h.A.uv('top',662-(p.y/h.s+4)*3.8,680+(p.x-min(v.x for v in q))/h.s) for p in q]
    for a,b,y in ((371,470,374),(635,727,522),(371,470,695),(678,727,898)):
        h.box(a,b,y,y+15,-57,1,beam)
        h.solid(a,b,y,-57,0,y+15)
    for x,y,z in ((380,389,907),(704,537,907),(573,798,907),(720,898,907)):
        h.box(x-5,x+5,y,z,-56,-46,beam)
        h.box(x-8,x+8,902,h.g,-59,-43,rim)
    for a,b in (((380,462),(452,387)),((380,790),(456,709)),((704,595),(646,536)),((573,854),(605,823))):
        h.timber((*a,-51),(*b,-51),7,beam)
    path = [(724,898),(683,898),(466,695),(374,695)]
    for a,b,y,z,k in ((683,466,898,695,22),(449,640,695,522,19),(640,466,522,374,17)):
        for d in (-54,-4): h.timber((a,y+7,d),(b,z+7,d),13,beam,6)
        for i in range(k):
            x1,x2 = sorted((a+(b-a)*i/k,a+(b-a)*(i+1)/k))
            v = y+(z-y)*(i+1)/k
            h.m.loft([[h.at(x,v+w,d) for x,w in ((x1,0),(x2,0),(x2 if b>a else x1,3))] for d in (-54,-4)],tread,False,flat=True)
        h.wedge([(x,v+w,d) for x,v in ((a,y),(b,z)) for w in (0,15) for d in (-56,-2)])
    def rail(points):
        for a,b in zip(points,points[1:]):
            for height in (16,31,46):
                h.rod((a[0],a[1]-height,a[2]),(b[0],b[1]-height,b[2]),3.7,gold,3)
            k = max(1,round(math.dist(a,b)/66))
            for j in range(k):
                x,y,d = (u+(v-u)*j/k for u,v in zip(a,b))
                h.rod((x,y+1,d),(x,y-46,d),4,gold,3)
        x,y,d = points[-1]
        h.rod((x,y+1,d),(x,y-46,d),4,gold,3)
    for run in (path,[(449,695),(640,522),(724,522)],[(640,522),(466,374),(374,374)]):
        rail([(x,y,-55) for x,y in run])
    for x,y in ((724,898),(374,695),(724,522),(374,374)):
        rail([(x,y,-55),(x,y,0)])
    return h

def pipe_yard():
    """Group 3. Twin horizontal receivers in saddles, joined above and manifolded below."""
    def ready(rgb):
        return dict(bridge=(picture('buildings/pipe_yard_top.webp')[320:708,736:800],1),
                    bolts=(rgb[648:739,92:115],1.2),iron=(tiles(rgb,295,723,566,735,360,44),1),
                    brass=(tiles(rgb,153,674,247,686,250,28),1),
                    red=(tiles(rgb,495,629,508,632,80,15),1.4),
                    silver=(tiles(rgb,492,329,517,376,64,180),1),
                    band=(rgb[413:561,251:279],1),
                    flange=(rgb[383:394,479:530],1.2))
    h = Works('PipeYard','pipe_yard','pipe_yard',6,wall=1017,ready=ready)
    h.cx = 500
    iron,brass,red,silver,band,flange = [h.grain(k) for k in ('iron','brass','red','silver','band','flange')]
    def face(q,n):
        return [h.A.uv('front' if n.y<0 else 'back',500+(-1 if n.y>0 else 1)*p.x/h.s,h.g-p.z/h.s) for p in q]
    def side(q,n):
        return [h.A.uv('side' if n.x>0 else 'left',1017+p.y/h.s if n.x>0 else 1480-p.y/h.s,h.g-p.z/h.s) for p in q]
    def upright(q,n):
        if abs(n.z) > .8: return iron(q,n)
        return [h.A.uv('bolts',11+(p.x/h.s+500-x if abs(n.y)>.7 else p.y/h.s-d)*.75, 2+(h.g-p.z/h.s-647)*.89) for p in q]
    def crossover(q,n):
        if abs(n.x)>.62:
            return [h.A.uv('side' if n.x>0 else 'left',1017+p.y/h.s if n.x>0 else 1480-p.y/h.s,h.g-p.z/h.s) for p in q]
        if abs(n.z)>.65:
            return [h.A.uv('bridge',31+(p.x/h.s-4)*1.52,365-1.45*(p.y/h.s-113)) for p in q]
        return silver(q,n)
    # Each strap is part of the lathed skin. The seam at the shoulder lies on a separate ring.
    profile = [(48,10),(53,43),(69,76),(94,101),(124,112),
               (246,112),(249,117),(281,117),(284,112),
               (720,112),(723,117),(755,117),(758,112),
               (875,112),(905,101),(930,76),(946,43),(951,10)]
    for d in (113,350):
        def tank(q,n):
            x = 500+sum(p.x for p in q)/len(q)/h.s
            if 246<x<284 or 720<x<758: return band(q,n)
            if abs(n.x) > .63: return side(q,n)
            # Wrap the same brushed sheet from crown to belly on both halves.
            # Use arc length so the last facet never picks up the silhouette shadow.
            def skin(p):
                u = 500+p.x/h.s
                v = 509-h.g+p.z/h.s
                angle = math.atan2(v,abs(p.y/h.s-d))
                return h.A.uv('front',u,509-angle*60)
            return [skin(p) for p in q]
        h.m.lathe(h.at(0,509,d),(1,0,0),[(x*h.s,r*h.s) for x,r in profile],16,tank,True)
        h.solid(95,905,399,d-108,d+108,619)
        for x in (265,739):
            outward(h,[[h.at(x+u,y,d+v) for u,v in ((-w,-r),(w,-r),(w,r),(-w,r))]
                       for y,w,r in ((645,44,91),(578,17,66))],iron)
            h.box(x-47,x+47,641,648,d-92,d+92,iron)
            h.box(x-18,x+18,577,604,d-86,d-61,iron,face)
        h.pipe([(504,399,d),(504,383,d)],25,8,flange,True)
    h.pipe([(504,403,113),(504,355,113),(504,334,122),(504,326,144),
            (504,326,319),(504,334,341),(504,355,350),(504,403,350)],14,10,crossover)
    # Perimeter frame and the closed lower loop, with one take-off into each receiver.
    for x in (103,898):
        for d in (30,433):
            h.box(x-13,x+13,599,648,d-13,d+13,iron)
            h.box(x-13,x+13,647,742,d-13,d+13,upright)
            h.box(x-20,x+20,740,h.g,d-20,d+20,iron)
        for y in (647,719): h.box(x-12,x+12,y,y+18,30,433,iron)
        for d in (150,313): h.box(x-8,x+8,661,721,d-8,d+8,iron)
    for d in (30,433):
        for y in (647,719): h.box(115,886,y,y+18,d-10,d+10,iron)
        for x in (271,730): h.box(x-8,x+8,661,721,d-8,d+8,iron)
    h.solid(88,912,646,16,447)
    loop = [(137,680,52),(864,680,52),(876,680,64),(876,680,399),
            (864,680,411),(137,680,411),(125,680,399),(125,680,64),(137,680,52)]
    h.pipe(loop,10,6,brass,True)
    for d in (113,350):
        h.pipe([(876,680,d),(841,680,d),(831,670,d),(831,614,d)],10,6,brass)
    for x in (137,864):
        for d in (52,411): h.pipe([(x-4,680,d),(x+4,680,d)],15,5,brass,True)
    def valve(x,d,dx,dd):
        def at(u,v,z): return (x+u*dd+v*dx,680-z,d-u*dx+v*dd)
        h.pipe([at(u,0,0) for u in (-23,-18,0,18,23)],[17,13,17,13,17],6,brass,True)
        h.pipe([at(0,0,6),at(0,0,30),at(0,43,30)],5,6,brass,True)
        rim = [at(21*math.sin(t),43,30+21*math.cos(t)) for t in (i*math.tau/12 for i in range(13))]
        h.pipe(rim,3,4,red)
        for k in (0,3,6,9): h.rod(at(0,43,30),rim[k],3,red,4)
    valve(504,52,0,-1)
    valve(876,232,1,0)
    return h


def grey_hall():
    """Group 3. Plastered hall with two louvred vents and a double sliding door."""
    def ready(rgb):
        sky = picture('buildings/grey_hall_top.webp')
        track = rgb[495:539,377:723].copy()
        rgb[495:519,377:723] = np.tile(rgb[492:504,309:372],(2,6,1))[:,:346]
        for x in (459,646): rgb[519:537,x-6:x+6] = rgb[519:537,x+9:x+21]
        return dict(track=(track,1.4), trim=(tiles(rgb, 87, 467, 229, 471, 340, 24), 1),
                    iron=(tiles(track, 95, 12, 261, 17, 220, 22), 1),
                    stone=(tiles(rgb, 190, 584, 286, 616, 240, 44), 1),
                    cap=(sky[510:572,378:437].copy(), 1.3))
    def clean(rgb):
        for x in (407,1127): rgb[495:592,x-45:x+45] = rgb[495:592,x+64:x+154]
    h = Works('GreyHall','grey_hall','grey_hall',10,wall=1107,ready=ready,roof=clean)
    h.cx = 541
    trim, iron, stone = [h.grain(k) for k in ('trim','iron','stone')]
    def back(q,n=None): return [h.A.uv('back',541-p.x/h.s,h.g-p.z/h.s) for p in q]
    def side(q,n):
        return [h.A.uv('left' if n.x < 0 else 'side',min(1490,max(1108,1491-p.y/h.s if n.x < 0 else 1107+p.y/h.s)),h.g-p.z/h.s) for p in q]
    def roof(q,n):
        if n.z < .7: return trim(q,n)
        return [h.A.uv('top',768+1.435*p.x/h.s,545+(192-p.y/h.s)*1.44) for p in q]
    for look,d,paint,windows in (('front',0,h.front,[(85,218),(238,362),(736,859),(879,1002)]),
                                 ('back',384,back,[(1082-b,1082-a) for a,b in ((85,218),(238,364),(399,528),(560,690),(717,845),(873,1001))])):
        holes = [(a,b,508,560,5,paint) for a,b in windows]
        if not d: holes.append((406,698,519,h.g,7,h.front))
        h.pierced(look,d,45,1036,468,h.g,holes,paint,stone)
        lo, hi = (383,390) if d else (-6,1)
        for a,b in windows: h.box(a-2,b+2,560,565,lo,hi,stone,paint,None,paint)
        for x in (55,170,293,417,540,662,785,907,1026):
            h.section(x-3,x+3,[(d,467),(d,489),(d+(19 if d else -19),467)],trim,trim)
    for look,x in (('left',45),('right',1036)):
        holes = [(a,a+132,508,560,5,side) for a in (42,209)]
        if look == 'left': holes.append((158,232,591,h.g,6,side))
        h.pierced(look,x,0,384,468,h.g,holes,side,stone)
        for a in (42,209): h.box(x-6 if x==45 else x-1,x+1 if x==45 else x+6,560,565,a-2,a+134,stone,None,side)
    floor = [(45,384),(1036,384),(1036,0),(698,0),(698,7),(406,7),(406,0),(45,0),(45,158),(51,158),(51,232),(45,232)]
    h.m.face([h.at(x,h.g,d) for x,d in floor],h.dark,True)
    h.solid(45,1036,468,0,384)
    for x in (44,1014):
        for d in (-2,364):
            h.box(x,x+22,464,694,d,d+22,stone,h.front,side,back)
            h.box(x-1,x+23,693,h.g,d-1,d+23,stone,h.front,side,back)
    # Track, roller straps and two stand-off handles.
    def hardware(q,n):
        return [h.A.uv('track',164+p.x/h.s,h.g-p.z/h.s-495) for p in q]
    h.box(380,720,505,513,-7,1,iron,hardware)
    for x in (459,646):
        h.box(x-4,x+4,498,535,-10,-5,iron,hardware)
        h.box(x-3,x+3,523,533,-6,8,iron)
    for x in (544,560):
        h.pipe([(x,643,7),(x,644,1),(x,657,1),(x,658,7)],1.7,4,iron)
    h.section(45,1036,[(0,470),(0,455),(192,371),(384,455),(384,470)],stone,side)
    def verge(q,n):
        return [h.A.uv('side',1298+(p.y/h.s-192)*.984,h.g-p.z/h.s+1) for p in q]
    for profile in (((-21,464),(192,367),(192,375),(-21,472)),
                    ((192,367),(405,464),(405,472),(192,375))):
        h.section(43,1038,profile,roof,verge)
    h.section(43,1038,[(184,370),(192,366),(200,370),(200,374),(184,374)],roof,trim)
    h.wedge([(x,y,d) for x in (43,1038) for y,d in ((-21,466),(367,192),(466,405))])
    for x in (299,789):
        def vent(q,n):
            if n.z > .95: return [h.A.uv('cap',29+(541+p.x/h.s-x)*1.51,31+(192-p.y/h.s)*1.6) for p in q]
            if abs(n.z) > .1: return stone(q,n)
            return [h.A.uv('front',x+(p.y if abs(n.x)>.9 else p.x)/h.s-(192 if abs(n.x)>.9 else x-541),h.g-p.z/h.s) for p in q]
        h.box(x-22,x+22,341,379,170,214,iron,vent,vent,vent)
        h.box(x-24,x+24,375,381,168,216,trim)
        h.m.loft([[h.at(x+i*r,y,192+j*r) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
                  for y,r in ((342,24),(337,24),(331,18))],vent,flat=True)
        h.solid(x-22,x+22,331,170,214,379)
    return h


def metro_station():
    h = Hull('MetroStation', 'metro_station', 'metro_station', 20*543/1080, wall=1242); h.cx = 568; k = .8*h.A.at['front'][2]
    for n, q in (('rose', (44, 719, 123, 768)), ('palm', (352, 692, 430, 768)), ('tub', (339, 768, 436, 805)), ('small', (56, 766, 104, 805))): spare(h, n, art(h, *q))
    spare(h, 'beam', tiled(art(h, 122, 631, 200, 671), 420), k); spare(h, 'steel', fit(art(h, 452, 599, 616, 602), 24, 24)); spare(h, 'steps', cleaned(art(h, 1318, 634, 1382, 804)))
    iron, stone, dark, clay = wear(h, 2, 2, 22, 22, 'steel'), h.swatch(1405, 580, 1455, 770, 'side'), h.swatch(1262, 645, 1294, 660, 'side'), h.swatch(344, 770, 430, 774)
    # Clean paint: glass without rails, columns without plants.
    for a, b in ((118, 393), (438, 737), (782, 1022)): stamp(h, stacked(art(h, a, 406, b, 454), 33), a, 454, b, 487)
    stamp(h, stacked(art(h, 1248, 406, 1469, 453), 34), 1248, 453, 1469, 487, 'side')
    for a, b in ((397, 433), (741, 777)): stamp(h, stacked(art(h, a, 673, b, 691), 116), a, 690, b, 806)
    stamp(h, stacked(art(h, 67, 600, 118, 715), 94), 67, 712, 118, 806); stamp(h, stacked(art(h, 1020, 600, 1072, 715), 94), 1020, 712, 1072, 806)
    stamp(h, art(h, 124, 760, 134, 804), 104, 757, 124, 806); stamp(h, art(h, 1006, 768, 1012, 804), 1012, 757, 1036, 806)
    stamp(h, art(h, 356, 652, 388, 672), 322, 652, 354, 674); stamp(h, art(h, 778, 652, 804, 672), 804, 652, 834, 674)
    if h.far:
        far = picture('buildings/metro_station_back.webp')
        for v, bays in (('back', ((119, 392), (440, 736), (783, 1022))), ('left', ((1209, 1422),))):
            for a, b in bays: stamp(h, stacked(far[406:453, a:b], 34), a, 454, b, 488, v)
    # The top picture draws stairs and plants through the roof; front and side show it closed, so its clean part covers all of it.
    floor = picture('buildings/top_2.webp')[691:794, 52:717]; stamp(h, floor[38:][::-1], 52, 786, 717, 851, 'top')
    top = picture('buildings/top_2.webp')
    for a, b in ((40, 52), (717, 729)): stamp(h, top[729:790, a:b], a, 790, b, 851, 'top')
    if h.far:
        for a, b, c, t, u in ((1174, 1204, 1207, 290, 324), (1426, 1464, 1386, 300, 318)): stamp(h, far[t:u, c:c+b-a], a, t, b, u, 'left')
    stamp(h, tiled(art(h, 1247, 293, 1269, 341), 38), 1209, 293, 1247, 341, 'side'); stamp(h, tiled(art(h, 1444, 283, 1468, 341), 32), 1468, 283, 1500, 341, 'side')   # the roof edge without the caps painted on it
    spare(h, 'cap', top[844:869, 62:86].copy(), 1); cap, clay = wear(h, 0, 0, 24, 25, 'cap'), wear(h, 4, 5, 20, 15, 'cap')   # caps: the framed top of the picture, plain clay on their sides
    # Hall on its platform, columns through both.
    slab(h, 72, 1068, 341.6, 488.4, 4, 229, stone, h.front, h.side, h.back, skip='tu')
    slab(h, 30, 1107, 488, 540, -69, 258, stone, h.front, h.side, h.back)
    for a, b, top, x in ((70, 116, 281, 74), (396, 434, 266, 291), (740, 778, 266, 476), (1024, 1071, 281, 695)):
        slab(h, a, b, top, 324 if top == 281 else 316, -74, -43, clay, h.front, top=cap)
        slab(h, a, b, 316, 488.4, -31, 4.4, stone, h.front, h.side if a in (70, 1024) else stone, stone, skip='u')
        slab(h, a, b, 487, 551, -74, -40, stone, h.front, stone); h.section(a+4, b-4, [(-30.6, 341.5), (-66, 341.5), (-52, 347), (-38, 361), (-30.6, 383)], stone, stone)
    # Behind, the middle pillars stand where the back picture has them.
    for a, b, x in ((67.5, 109.3, 74), (359.2, 394.6, 291), (703.4, 738.6, 476), (1023.4, 1065.5, 695)) if h.far else ((70, 116, 74), (396, 434, 291), (740, 778, 476), (1024, 1071, 695)):
        slab(h, a, b, 317, 488.4, 228.6, 257.8, stone, h.front, (lambda q, n: h.side(q, n) if h.far and n.x < 0 else stone(q, n)) if a in (67.5, 1023.4) else stone, h.back, skip='u'); slab(h, a-2, b+2, 273, 318, 227.6, 259, clay, clay, clay, h.back, top=cap)
    for a, b in ((67, 118), (1020, 1072)):
        for d, e in ((-31, 8), (155, 223)): slab(h, a, b, 559.6, h.g, d, e, stone, h.front, (lambda q, n: wear(h, 1209, 560, 1266, 806, 'left')(q, n) if h.far and n.x < 0 else wear(h, 1405, 560, 1464, 806, 'side')(q, n)) if d > 0 else stone, h.back if h.far and d > 0 else stone, skip='t'); frustum(h, a, b, d, e, 539.6, 560, 15, stone); h.solid(a, b, 540, d, e)
    for a, b in ((397, 433), (741, 777)): slab(h, a, b, 539.6, h.g, -31, 4, stone, h.front, stone, stone, skip='t'); h.solid(a, b, 540, -31, 4)
    for a in (356, 438, 706, 783): slab(h, a, a+28, 539.6, 636.4, 71, 100, wear(h, 358, 549, 384, 596), skip='tu')
    slab(h, 117.6, 1020.4, 630, 672, 172, 206, dark, wear(h, 1, 1, 419, 39, 'beam'), None, h.back if h.far else wear(h, 1, 1, 419, 39, 'beam'), skip='lr'); h.solid(30, 1107, 287, -69, 258, 540)
    # Roof.
    roof = deck(h, 36, 672, 732, 862, 48, 1092, -69, 256)
    crown(h, 48, 1092, 295, 342, -69, 256, (25, 25, 18, 30), 311, h.front, h.side, None, roof, stone, roof)
    for a, b in ((48, 1044), (1044, 1092)): h.m.face([h.at(b, 342, 256), h.at(a, 342, 256), h.at(a, 295, 256), h.at(b, 295, 256)], h.back if a == 48 or not h.far else lambda pts, n: h.back([p-V((76*h.s, 0, 0)) for p in pts]), True)   # in two, met behind the corner pillar: the picture ends before column 1092 and would pull the whole edge along; the short end wears the clean stretch beside it
    slab(h, 48, 1092, 341, 342, -69, 256, dark, skip='flrbt')
    slab(h, 434, 740, 287, 340, -72, -50.6, stone, h.front, stone, top=wear(h, 110, 673, 260, 688, 'top')); slab(h, *((394.6, 703.4) if h.far else (434, 740)), 287, 340, 225.6, 257.2, stone, stone, stone, h.back, top=wear(h, 110, 673, 260, 688, 'top'))
    # Mezzanine, ticket hall under it and the two flights of stairs.
    slab(h, 322, 834, 636, 673, 8, 217, dark, h.front, stone, stone, top=stone); h.solid(322, 834, 636, 8, 217, 673)
    slab(h, 330, 840, 672.6, h.g, 146, 214, stone, None, None, h.back if h.far else None, skip='t')
    for a, b in ((359, 397), (703, 742)) if h.far else (): slab(h, a, b, 539.6, h.g, 205, 223, stone, wear(h, 358, 549, 384, 596), stone, h.back, skip='t'); h.solid(a, b, 540, 205, 223)
    slab(h, 463, 712, 676, h.g, 138, 146.4, stone, h.front, stone, skip='b'); h.solid(330, 840, 672, 138, 217)
    left = [(104, 757), (120, 757), (322.4, 636), (322.4, 680), (289, 699), (289, h.g), (104, h.g)]; right = [(1036, 757), (1018, 757), (833.6, 636), (833.6, 676), (876, 701), (876, h.g), (1036, h.g)]
    for shape, sign in ((left, 1), (right, -1)):
        for d in (54, 142): h.push(shape, d, d+20, back='front', sides=stone, top=stone, under=dark)
        foot, head, n = 120 if sign > 0 else 1018, 322 if sign > 0 else 834, 12; run, rise = (head-foot)/n, (h.g-636)/n
        for i in range(n):
            x, z, y = foot+run*i, foot+run*(i+1), h.g-rise*(i+1); u, v = 170*(n-1-i)/n, 170*(n-i)/n; step, tread = wear(h, 2, u+1, 62, v-1, 'steps'), h.swatch(1262, 645, 1294, 672, 'side')
            q = [h.at(x, y+rise, 73.6), h.at(x, y+rise, 142.4), h.at(x, y, 142.4), h.at(x, y, 73.6)]; h.m.face(q[::-1] if sign > 0 else q, step, True)
            q = [h.at(x, y, 73.6), h.at(x, y, 142.4), h.at(z, y, 142.4), h.at(z, y, 73.6)]; h.m.face(q[::-1] if sign > 0 else q, stone, True)
            h.solid(min(x, z), max(x, z), y, 54, 162)
        a, b = (289, 322.4) if sign > 0 else (876, 833.6); y0, y1 = (699, 680) if sign > 0 else (701, 676); q = [h.at(a, y0, 73.6), h.at(a, y0, 142.4), h.at(b, y1, 142.4), h.at(b, y1, 73.6)]; h.m.face(q if sign > 0 else q[::-1], dark, True)
        q = [h.at(a, h.g, 73.6), h.at(a, h.g, 142.4), h.at(a, y0, 142.4), h.at(a, y0, 73.6)]; h.m.face(q if sign > 0 else q[::-1], stone, True)
        e = 104 if sign > 0 else 1018; h.section(e, e+18, [(4, 767), (4, h.g), (54.4, h.g), (54.4, 740)], stone, h.side)
        for d in (64, 152): fence(h, [(foot-sign*4, 757, d), (head, 636, d)], 37, 34, 3, iron)
        fence(h, [(e+9, 767, 6), (e+9, 741, 56)], 32, 26, 3, iron, 1)
    for a, b in ((104, 289), (876, 1036)): slab(h, a, b, h.g-1, h.g, 73, 143, dark, skip='fblrt')
    fence(h, [(324, 636, 56), (324, 636, 11), (832, 636, 11), (832, 636, 56)], 37, 52, 3, iron); fence(h, [(324, 636, 150), (324, 636, 214), (832, 636, 214), (832, 636, 150)], 37, 86, 3, iron, 1)
    # Rails of the platform.
    for a, b in ((116, 396), (434, 740), (778, 1024)): fence(h, [(a, 488, -28), (b, 488, -28)], 31, 56, 3, iron)
    fence(h, [(70, 488, -31), (70, 488, -64), (34, 488, -64), (34, 488, 253), (1103, 488, 253), (1103, 488, -64), (1070, 488, -64), (1070, 488, -31)], 36, 80, 3, iron)
    # Planters.
    leaf, tall = ((30, 34), (42, 34), (17, 13)), ((44, 48), (54, 48), (30, 12))
    for a, b, v in ((56, 104, 'small'), (338, 436, 'tub'), (740, 836, 'tub'), (1036, 1084, 'small')):
        w = 96 if v == 'tub' else 47; slab(h, a, b, 766, h.g, -78, -31.4 if v == 'tub' else -20, clay, wear(h, 1, 1, w, 36 if v == 'tub' else 38, v), wear(h, 1, 1, 47, 38, 'small'), clay); h.solid(a, b, 766, -78, -31)
        for x in ((a+16, a+34) if v == 'small' else (a+14, a+80)): potted(h, x, -54, [(767, 12), (757, 23), (743, 24), (732, 15), (726, 3)], 'rose', None, False); blades(h, x, 752, -54, 33, 6, leaf, x, .8, .5, 'rose', True)
        if v == 'tub': blades(h, (a+b)/2, 768, -56, 62, 8, tall, .3, 1.1, .3, 'palm'); blades(h, (a+b)/2, 768, -56, 78, 6, tall, .7, 2.6, .24, 'palm')
    repaint(h); return h

def build(n):
    h = globals()[n](); print('SCALE', f'{h.s},{h.cx},{h.g},{h.w}')
    h.save()
    o = bpy.data.objects['Body']; print('HOUSE', n, h.m.tris, 'triangles', tuple(round(v, 1) for v in o.dimensions), 'y from', round(min(v.co.y for v in o.data.vertices), 2), 'metres per pixel', round(h.s, 5))
if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--')+1:]: build(n)
