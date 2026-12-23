"""Open arcade and the two surviving returns of the fort courtyard."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fort_wall_broken import Masonry


def fort_ruin():
    h = Masonry('FortRuin', 'fort_ruin', (37, 250, 1084, 773), 18, 9, {
        'front': ('', (36, 249, 1085, 774), 1),
        'side': ('', (1150, 248, 1500, 774), .84),
        'back': ('_back', (36, 249, 1086, 774), .91),
        'left': ('_back', (1150, 249, 1499, 774), .84),
        'top': ('_top', (244, 340, 1293, 687), .75)})

    def crown(q, n=None):
        return h.A.face('top', [(208+max(40, min(1080, x)), 682-min(329, max(0, d))*.99)
                                for x, y, d in map(h.coords, q)])

    def elevation(q, n):
        back = n.y > 0
        # The back picture includes both return walls. Align its arch centres
        # (886, 570, 246) to the openings before sampling either jamb.
        def fit(x, y):
            if back:
                u = 1140-x
                if x < 121: u = 1019+(121-x)*.79
                if x > 1024: u = 116-(x-1024)*.76
                if y < 446 and 455 < u < 480: u = 482
                return h.A.uv('back', u, y)
            return h.A.uv('front', x, y)
        return [fit(x, y) for x, y, d in map(h.coords, q)]

    h.m.edge = .18

    def pier(q, n):
        if abs(n.y) > .65:
            if n.y > 0 and min(p.z for p in q) < 0.72:
                start = min(h.coords(p)[0] for p in q)
                return h.A.face('side', [(1240+(x-start)*.9, y) for x, y, d in map(h.coords, q)])
            return elevation(q, n)
        if abs(n.z) > .65: return crown(q)
        return h.A.face('side', [(1161+(d+7)*.76, 563+(y-587)*1.12)
                                 for x, y, d in map(h.coords, q)])

    def block(a, b, top, bottom, d, e, paint, bevel=0):
        h.m.box(h.at(a, bottom, d), h.at(b, top, e), paint, bevel*h.s)

    # The impost, shaft and projecting base all leave the same walking route clear.
    for a, b, left, right in ((46, 142, 37, 151), (361, 460, 353, 469),
                              (683, 783, 674, 791), (1000, 1074, 990, 1084)):
        for y, z, l, r, depth in ((587, 599, left, right, 7), (599, 611, a-3, b+3, 4),
                                   (611, 615, a-1, b+1, 2), (615, 733, a, b, 0),
                                   (733, 748, a-4, b+4, 3), (748, 773, left, right, 7)):
            block(l, r, y, z, -depth, 58+depth, pier, 2 if z-y > 6 else 0)
        h.solid(left, right, 587, -4, 62)

    def fascia(q, n):
        if abs(n.y) > .62:
            if n.y > 0 and len(q) > 10:
                return h.A.face('back', [(1140-x, y) for x, y, d in map(h.coords, q)])
            return elevation(q, n)
        if abs(n.z) > .7: return crown(q)
        return h.A.face('side', [(1169+d*.7, y) for x, y, d in map(h.coords, q)])

    # The masonry above the three arches follows the outer curve of their trim.
    # Inner and outer curves meet at a sharp point above the centre of each bay.
    boundary = [(121, 448)]
    for cx in (251, 571, 894):
        outer = [(130, 587), (129, 569), (124, 549), (115, 532), (102, 516),
                 (85, 503), (65, 492), (43, 483), (23, 475), (9, 466), (0, 454)]
        inner = [(100, 587), (99, 573), (95, 558), (88, 544), (78, 532),
                 (65, 523), (48, 515), (32, 508), (18, 502), (7, 497), (0, 492)]
        def arch(half):
            return [(cx-x, y) for x, y in half]+[(cx+x, y) for x, y in half[-2::-1]]
        outside, inside = arch(outer), arch(inner)
        boundary += outside
        for k, ((x, y), (u, v)) in enumerate(zip(outside, inside)):
            if not k: continue
            a, b = outside[k-1]
            c, e = inside[k-1]

            def trim(q, n):
                if abs(n.y) > .75: return elevation(q, n)
                # Unroll the gold return around the underside, one voussoir at a time.
                return h.A.face('front', [(172+(d+5)*.7+(i > 1)*4.57, 512-(d+5)*.32+(i > 1)*10)
                                          for i, (_, _, d) in enumerate(map(h.coords, q))])

            def ring(p, r, u, v):
                return [h.at(p, r, -5), h.at(u, v, -5), h.at(u, v, 63), h.at(p, r, 63)]
            h.m.loft([ring(a, b, c, e), ring(x, y, u, v)], trim, caps=False)
        for k, sign in ((0, -1), (-1, 1)):
            a, b = outside[k]
            c, e = inside[k]
            cap = [h.at(a, b, -5), h.at(c, e, -5), h.at(c, e, 63), h.at(a, b, 63)]
            h.m.face(cap if sign == 1 else cap[::-1], crown)
        h.solid(cx-101, cx+101, 440, 0, 58, 492)
    boundary.extend([(1024, 455), (925, 455), (925, 448)])
    block(44, 121, 448, 587, 0, 58, fascia)
    block(1024, 1074, 455, 587, 0, 58, fascia)
    h.m.loft([[h.at(x, y, d) for x, y in boundary] for d in (0, 58)], fascia)
    for a, b in ((44, 150), (352, 470), (672, 793), (995, 1074)):
        h.solid(a, b, 448, 0, 58, 587)

    # Wall above the string course, in interrupted rows capped by individual stones.
    def masonry(q, n):
        if abs(n.z) > .75: return crown(q)
        if abs(n.y) > .65: return elevation(q, n)
        return h.A.face('side', [(1169+d*.68, max(276, y)) for x, y, d in map(h.coords, q)])

    block(44, 925, 440, 448, -2, 60, masonry, 1.5)
    block(925, 1074, 448, 455, 0, 58, masonry, 2)
    for y, z, edges in ((415, 440, [44, 112, 263, 380, 503, 612, 664]),
                        (390, 415, [44, 112, 235, 368, 447, 491, 540, 578, 611, 664]),
                        (366, 390, [44, 112, 260, 367, 398, 422, 461]),
                        (343, 366, [44, 112, 215, 290, 344, 376]),
                        (331, 343, [44, 112, 215, 290, 328, 362]),
                        (318, 331, [44, 112, 198, 240, 261]),
                        (294, 318, [44, 112, 172, 223]),
                        (271, 294, [44, 79, 112, 141, 174, 199])):
        for k, (a, b) in enumerate(zip(edges, edges[1:])):
            broken = k >= len(edges)-3 or y == 271
            drop = (2*k+3*y)%5 if y == 271 or (k == len(edges)-2 and y != 415) else 0
            block(a, b, y+drop, z, 0, 58, masonry, 3 if broken else 0)
    for a, b, y, z in ((664, 718, 429, 440), (799, 830, 419, 440), (830, 848, 422, 440),
                        (925, 977, 445, 448), (977, 1021, 446, 448), (1021, 1072, 447, 448)):
        block(a, b, y, z, 0, 58, masonry, 2)
    h.solid(44, 664, 391, 0, 58, 448)
    h.solid(44, 376, 344, 0, 58, 391)
    h.solid(44, 199, 272, 0, 58, 344)

    # The two return walls have separate outside and courtyard elevations.
    for left, right, side in ((44, 87, 'left'), (1032, 1075, 'side')):
        def flank(q, n):
            if abs(n.z) > .7:
                return h.A.face('top', [(249+(x-left)*.83 if side == 'left' else 1250+(x-left)*.85,
                                         629-(d-58)*.98) for x, y, d in map(h.coords, q)])
            if abs(n.x) > .6:
                view = side if (n.x < 0) == (side == 'left') else ('side' if side == 'left' else 'left')
                # Lay the shorter courses in the intact rows below the grassy outline.
                shift = 159 if max(h.coords(p)[1] for p in q) < 520 else 0
                return h.A.face(view, [(1487-d if view == 'left' else 1161+d, y+shift)
                                       for x, y, d in map(h.coords, q)])
            if min(h.coords(p)[1] for p in q) > 510:
                return h.A.face('back', [(1040+x-left if side == 'left' else 42+x-left, max(531, y))
                                         for x, y, d in map(h.coords, q)])
            return h.A.face('side', [(1405+x-left, 565+(y-388)) for x, y, d in map(h.coords, q)])

        start = 58
        block(left, right, 519, 773, start, 335, flank, 2)
        h.solid(left, right, 519, start, 335)
        for y, z, end in ((489, 519, 253), (462, 489, 173), (435, 462, 146),
                          (410, 435, 119), (388, 410, 80)):
            if side == 'left': end += 11
            elif y < 435: continue
            elif y == 435: y = 451
            block(left, right, y, z, start, end, flank, 3)
            h.solid(left, right, y, start, end, z)

    blade = lambda q, n: [h.A.uv('top', 305+4*(i%2), 636-i*3) for i in range(len(q))]
    for x, y, d, height in ((96, 271, 27, 22/.95), (144, 275, 26, 22),
                            (325, 331, 18, 21), (418, 368, 23, 19), (693, 429, 18, 21),
                            (1002, 447, 34, 25), (65, 519, 309, 21), (66, 489, 211, 24),
                            (1053, 519, 316, 21), (1052, 462, 132, 24), (1054, 489, 191, 17)):
        h.grass(x, d, y+1, height, 9, blade)
    return h


if __name__ == '__main__':
    fort_ruin().save()
