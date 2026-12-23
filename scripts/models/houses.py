"""The Old City buildings. blender -b --factory-startup --python-exit-code 1 -P scripts/models/houses.py -- <name>
Names: shop_house, sweet_shop, garage, apartment, haveli, chai_tapri. Numbers are pixels in concept/buildings/<name>.webp."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from island_houses import *


class Old(Hull):
    """A house measured by hand, with the building tools of the island houses."""
    def __init__(self, *a, **k): House.__init__(self, *a, **k)
    def save(self): repaint(self); print('SCALE', f'{self.s},{self.cx},{self.g},{self.w}'); House.save(self)
def evened(a, keep=.35):
    """Group 1. A piece of picture without broad light and dark stripes, so repeating it shows no pattern."""
    m = a.mean((0, 1)); a = m+(a-a.mean(0, keepdims=True)*(1-keep)-m*keep); return np.clip(m+(a-a.mean(1, keepdims=True)*(1-keep)-m*keep), 0, 1)
def snug(view):
    """Group 1. A view drawn slightly inwards on small faces, so their rim never shows the studio behind the picture."""
    def paint(q, n=None): c = sum(q, V((0, 0, 0)))/len(q); return view([c+(p-c)*.86 for p in q], n)
    return paint
def ledge(h, outer, inner, y, paint):
    """Group 1. The top of a cornice round the wall that stands on it, in four strips, so stone runs along each side. outer, inner: left, right, front, back."""
    o, i = [[(l, f), (r, f), (r, b), (l, b)] for l, r, f, b in (outer, inner)]
    for k in range(4): j = (k+1) % 4; h.m.face([h.at(q[0], y, q[1]) for q in (o[k], o[j], i[j], i[k])], paint, True)
def along(h, view, a, y):
    """Group 1. A strip laid over upright walls by position, whichever way they face: a is where it starts, y its top row."""
    return lambda pts, n: place(h, view, a, y, 'd' if abs(n.x) > .7 else 'x')(pts, n)
def awning(h, top, hem, count, cloth, lining):
    """Cloth of an awning: top edge and hem as (left, right, row, depth), scallops hanging under the hem to the row hem[4]."""
    a, b, y, d = top; l, r, z, e, low = hem; P = h.at; w = (r-l)/count; m = z+(low-z)*.55
    both(h, [P(l, z, e), P(r, z, e), P(b, y, d), P(a, y, d)], cloth, lining); both(h, [P(l, m, e-3), P(r, m, e-3), P(r, z, e), P(l, z, e)], cloth, lining)
    for i in range(count): x = l+w*i; both(h, [P(x+w*.22, low, e-4), P(x+w*.78, low, e-4), P(x+w, m, e-3), P(x, m, e-3)], cloth, lining)

def shop_house():
    h = Old('ShopHouse', 'shop_house', 'buildings/shop_house.webp', .0088, (108, 44, 722, 980), (818, 44, 1422, 980), 415, 978, 928, (950, 540, 1190, 840), (300, 235), (121, 711, 480), reach=(111, 720, -107, 492)); g = h.g
    # Clean paint: the wall behind balcony and awning, poles off the pillars.
    room = np.zeros((330, 415, 3)); panel = art(h, 223, 300, 246, 388); room[:] = stacked(tiled(panel, 415), 330)
    for a, b in ((247, 383), (450, 593)): room[70:212, a-209:b-209] = art(h, a, 250, b, 392); room[212:, a-209:b-209] = stacked(art(h, a, 330, b, 392), 118)
    spare(h, 'room', room, .5); spare(h, 'plain', tiled(evened(art(h, 935, 540, 1224, 665), .6), 578), .6); spare(h, 'band', tiled(art(h, 128, 508, 186, 530), 592), .5)
    for a, b, q in ((150, 174, 128), (664, 688, 688)): stamp(h, tiled(art(h, q, 655, q+16, 722), 24), a, 655, b, 722)
    plaster, stone, wood, iron = h.swatch(960, 200, 1140, 280, 'side'), h.swatch(930, 951, 1400, 970, 'side'), h.swatch(200, 487, 632, 499), h.swatch(180, 585, 660, 592); strips = [(930, 1405), (1405, 1302)]
    # The left elevation ends its plaster at column 1303. The pole and balcony belong to the projecting parts.
    far = picture('buildings/shop_house_back.webp')
    def left_wall(q, n):
        if n.x > 0: return h.side(q, n)
        return wear(h, 836, 127, 1302, 944, 'left')(q, n)
    def reveal(q, n):
        if n.x > 0: return h.side(q, n)
        return [h.A.uv('left', 1250-p.y/h.s, g+1-p.z/h.s) for p in q]
    # The raised belt uses the continuous stone strip, without the end of the balcony.
    spare(h, 'belt', far[510:531, 121:712], .6)
    stamp(h, far[477:501, 129:703], 129, 508, 703, 532, 'back')
    stamp(h, far[477:501, 836:1302], 836, 508, 1302, 532, 'left')
    def belt(q, n):
        return h.side(q, n) if n.x > 0 else wear(h, 0, 0, 591, 21, 'belt')(q, n)
    # Keep the original joinery separate from the plaster behind it.
    col, row = there(h)
    for name, l, t, r, b in (('door', 496, 642, 638, 945), ('shutter1', 222, 268, 355, 432),
                             ('shutter2', 484, 268, 615, 432), ('grille', 216, 862, 265, 911)):
        spare(h, name, far[t:b, l:r], .70)
        stamp(h, far[t:b, 323:465] if name == 'door' else far[t:b, 360:480], l, t, r, b, 'back')
    spare(h, 'eaves', far[147:189, 149:683], .72)
    brackets = (167, 229, 289, 355, 418, 483, 546, 606, 665)
    for x in brackets:
        stamp(h, far[193:215, x-9:x+9], x-9, 167, x+9, 189, 'back')
    stamp(h, far[189:206, 149:683], 149, 150, 683, 167, 'back')
    # Four courses of boards, each sampled at its own depth from the strip visible in plan.
    plan = picture('buildings/top_10.webp')
    boards = np.concatenate([plan[433:459, 191:377], plan[433:459, 392:568]], 1)
    spare(h, 'boards', np.concatenate([np.roll(boards, k, 1) for k in (0, 87, 195, 52)]), .95)
    # Walls, ground floor standing out, ledges and plinth.
    slab(h, 127, 705, 126, 943.3, 0, 479, plaster, h.front, left_wall, skip='tbu'); rear(h, 127, 705, 126, 943.3, 479, strips)
    slab(h, 127, 705, 529.7, 655, -11, .3, plaster, place(h, 'plain', 127, 530, 'x'), reveal, skip='b')
    for a, b in ((127, 196), (523, 546), (643, 705)): slab(h, a, b, 654.7, 943.3, -11, .3, plaster, h.front, reveal if a == 127 else h.side if b != 546 else plaster, skip='btu')
    slab(h, 120, 712, 508, 530, -14, 486, stone, place(h, 'band', 120, 508, 'x'), belt, wear(h, 0, 0, 591, 21, 'belt'))
    slab(h, 121, 711, 943, g, -20, 485, stone, h.front, h.side, skip='b'); rear(h, 121, 711, 943, g, 485, strips)
    # Rear joinery. The shutters and door sit behind the inner edges of the stone frames.
    for name, l, r, t, b, inset in (('shutter1', 222, 355, 268, 432, 14), ('shutter2', 484, 615, 268, 432, 14),
                                    ('door', 496, 638, 642, 945, 15)):
        base = 0 if name == 'door' else inset
        def frame(u, v, w, z, depth, skip=''):
            slab(h, col(w), col(u), row(v), row(z), 478.7, depth, stone,
                 back=wear(h, u-l, v-t, w-l, z-t, name), skip='f'+skip)
        frame(l+inset, t+inset, r-inset, b-base, 481, 'lrtu')
        frame(l, t, r, t+inset, 488)
        for a in (l, r-inset): frame(a, t+inset, a+inset, b-base, 488, 'tu' if base else 't')
        if base: frame(l, b-base, r, b, 489)
    # The round vent has a metal return and a grating facing the yard.
    vent = h.swatch(2, 17, 6, 32, 'grille')
    rings = [[h.at(col(240.5+24*math.cos(i*math.tau/16)), row(886.5+24*math.sin(i*math.tau/16)), d)
              for i in range(16)] for d in (478.7, 485)]
    h.m.loft(rings, lambda q, n: wear(h, 0, 0, 49, 49, 'grille')(q, n) if n.y > .9 else vent(q, n))
    # Back ledge and its nine short timber brackets under the cornice.
    slab(h, col(683), col(149), 149.7, row(167), 478.7, 491, wood, back=wear(h, 0, 0, 534, 20, 'eaves'), skip='ft')
    for x in brackets:
        slab(h, col(x+7), col(x-7), row(166), row(189), 478.7, 490, wood,
             back=wear(h, x-156, 20, x-142, 42, 'eaves'), skip='ft')
    # Roof with its wall, cornice and hatch.
    roof = deck(h, 162, 38, 606, 429, 111, 720, -26, 492); slab(h, 111, 720, 126, 150, -26, 492, stone, h.front, h.side, skip='b', top=roof); rear(h, 111, 720, 126, 150, 492, strips)
    crown(h, 128, 703, 48, 126.3, -8, 484, (26, 27, 29, 30), 118, h.front, h.side, None, roof, plaster, roof); rear(h, 128, 703, 48, 126.3, 484, strips); slab(h, 497, 637, 109, 118.3, 267, 408, stone, top=roof, skip='u')
    # Wooden balcony: floor, posts, rails, arches, roof and three brackets.
    slab(h, 209, 624, 180, 480.3, -1.5, .3, wood, place(h, 'room', 209, 180, 'x'), wood, skip='b'); slab(h, 188, 645, 480, 507, -84, .3, wood, h.front, h.side, skip='b')
    lattice = wear(h, 222, 393, 300, 479)
    for a, b in ((198, 220), (405, 428), (613, 636)): slab(h, a, b, 188, 480.3, -72, -52, wood, h.front, wear(h, a, 190, b, 480), wear(h, b, 190, a, 480), skip='tu')
    for a, b in ((220, 405), (428, 613)):
        slab(h, a, b, 392, 480.3, -69, -58, wood, h.front, None, h.front, skip='lru'); c = (a+b)/2; k = [(-92.5, 190), (92.5, 190), (92.5, 290), (88, 282), (76, 254), (57, 237), (32, 225), (0, 209), (-32, 225), (-57, 237), (-76, 254), (-88, 282), (-92.5, 290)]
        both(h, [h.at(c+x, y, -64) for x, y in k][::-1], h.front)
    for x, n in ((203, 1), (631, -1)):
        slab(h, x-5, x+5, 392, 480.3, -52.3, .3, wood, None, lattice, skip='fbu'); both(h, [h.at(x, y, d) for d, y in ((-52, 190), (0, 190), (0, 276), (-10, 262), (-25, 252), (-38, 262), (-46, 286), (-52, 300))], wear(h, 312, 192, 404, 290))
    h.section(148, 684, [(.3, 146), (-98, 165), (-98, 184), (-74, 190), (.3, 190)], lambda q, n: wear(h, 0, 0, 362, 104, 'boards')(q, n) if n.z > .5 else h.front(q) if n.y < -.8 else wood(q, n), h.side)
    for a, b in ((210, 242), (402, 432), (590, 622)): h.section(a, b, [(.3, 506.7), (-68, 506.7), (-62, 532), (-34, 548), (-14, 576), (.3, 576)], lambda q, n: h.front(q) if n.y < -.35 else wood(q, n), h.side)
    # Awning on its frame.
    awning(h, (168, 669, 592, -18), (168, 669, 632, -98, 656), 11, h.front, h.swatch(180, 600, 660, 618))
    for x in (168, 669): both(h, [h.at(x, y, d) for d, y in ((-18, 592), (-98, 632), (-101.4, 645), (-96, 657), (-87, 650), (-78, 656), (-70, 640), (-18, 624))], wear(h, 200, 606, 300, 654), wear(h, 200, 606, 300, 654))   # its end hangs over the bar and is open to the wall behind
    handrail(h, [(154, 589, -15), (684, 589, -15)], 8, iron); handrail(h, [(160, 633, -90), (676, 633, -90)], 5, iron)
    for x in (161, 675): handrail(h, [(x, 710, -13), (x, 632, -90)], 6, iron); slab(h, x-4, x+4, 584, 716, -17, -10.7, iron, skip='b')
    h.solid(121, 711, 48, -14, 484); h.solid(188, 645, 392, -84, 0, 507); h.save()

def sweet_shop():
    h = Old('SweetShop', 'sweet_shop', 'buildings/sweet_shop.webp', .0092, (52, 292, 822, 760), (884, 292, 1484, 760), 436, 757, 1022, (1060, 360, 1300, 600), (560, 480), (58, 812, 453), detail=.85, reach=(54, 820, -134, 459)); g = h.g
    # Paint of the room: back wall without counter and side shelf, floor, wall over the opening.
    wall = evened(np.maximum(art(h, 550, 470, 584, 636), np.median(art(h, 550, 470, 584, 636), (0, 1))-.03)); room = art(h, 150, 440, 715, 737); room[:, 385:] = tiled(wall, 180)[np.r_[np.arange(166), np.arange(166)[::-1]][:297]]; room[104:, :385] = tiled(stacked(wall[60:], 193), 385); room[:104, :46] = tiled(stacked(wall[60:], 104), 46); room[:10] = room[10:20][::-1]
    spare(h, 'room', room, .7); spare(h, 'dark', tiled(stacked(wall, 170), 565), .4); spare(h, 'floor', stacked(tiled(art(h, 566, 690, 690, 733), 565), 190), .4); spare(h, 'plain', tiled(art(h, 1080, 420, 1360, 540), 754), .5)
    plaster, stone, wood = h.swatch(1060, 440, 1360, 600, 'side'), h.swatch(1030, 728, 1470, 752, 'side'), h.swatch(170, 641, 530, 647); strips = [(1024, 1474), (1474, 1172)]
    # The rear threshold interrupts the plinth. Keep the leaf behind the two stone jambs.
    far = picture('buildings/sweet_shop_back.webp')
    spare(h, 'entry', far[452:758, 575:714], .78)
    spare(h, 'vent', far[365:413, 134:181], 1)
    stamp(h, far[452:758, 331:474], 574, 452, 716, 758, 'back')
    for x in (157.5, 717.5):
        stamp(h, far[362:418, int(x)+34:int(x)+88], int(x)-26, 362, int(x)+27, 418, 'back')
        rings = [[h.at(874-x-22.5*math.cos(i*math.tau/16), 389+23.5*math.sin(i*math.tau/16), d)
                  for i in range(16)] for d in (452.7, 459)]
        vent = h.swatch(2, 16, 6, 32, 'vent')
        h.m.loft(rings, lambda q, n: wear(h, 0, 0, 47, 48, 'vent')(q, n) if n.y > .9 else vent(q, n))
    def entry(l, t, r, b, depth):
        slab(h, 874-r, 874-l, t, b, 452.7, depth, stone, back=wear(h, l-575, t-452, r-575, b-452, 'entry'), skip='f')
    entry(575, 452, 714, 472, 459)
    entry(591, 472, 698, 737, 455)
    for x in (581, 698): entry(x, 472, x+10, 737, 458)
    entry(581, 737, 708, g, 459)
    # Piers, wall over the opening, back wall, plinth.
    for a, b in ((58, 150), (715, 812)): slab(h, a, b, 320, 722.3, 0, 453, plaster, h.front, lambda q, n, a=a: wear(h, 896, 322, 1334, 722, 'left')(q, n) if a == 58 and n.x < 0 else h.side(q, n) if a == 715 and n.x > 0 else plaster(q, n), skip='tbu'); slab(h, a-4 if a == 58 else 704, 158 if a == 58 else b+5, 722, g, -33, 30, stone, h.front, h.side); slab(h, a-4 if a == 58 else a, b if a == 58 else b+5, 722, g, 30, 458, stone, None, h.side, skip='bf')
    slab(h, 150, 715, 320, 440, .5, 170, wear(h, 2, 2, 563, 168, 'dark'), plaster, skip='lrbt'); slab(h, 150, 715, 722, g, 170, 453, stone, skip='lrf'); slab(h, 58, 812, 320, 440, -1, .8, plaster, place(h, 'plain', 58, 320, 'x'), plaster, skip='bt'); slab(h, 150, 715, 737, g, -22, 170, stone, h.front, skip='b', top=place_floor(h, 'floor', 150, -22))
    h.m.face([h.at(x, y, 453) for x, y in ((812, 722.3), (58, 722.3), (58, 320), (812, 320))], wear(h, 62, 323, 811, 724, 'back'), True); rear(h, 54, 150, 722, g, 458, strips); rear(h, 715, 817, 722, g, 458, strips)
    for l, r in ((150, 166), (293, 715)): slab(h, l, r, 722, g, 452.7, 458, stone, back=h.back, skip='f')
    P = h.at; h.m.face([P(150, 737, 170), P(715, 737, 170), P(715, 440, 170), P(150, 440, 170)], place(h, 'room', 150, 440, 'x'), True)
    # The side shelf stands on the right inner wall, taken out of its perspective; the left one is plain.
    h.m.face([P(150.4, 737, 0), P(150.4, 737, 170), P(150.4, 440, 170), P(150.4, 440, 0)], wear(h, 2, 2, 168, 168, 'dark'), True)
    for x, s in ((714.6, 1),):
        for i in range(8):
            u, v = i/8, (i+1)/8; q = lambda t: (697-104*(k := t/(.775+.225*t)), 452+6*k, 728-56*k); (a, t0, b0), (c, t1, b1) = q(u), q(v)
            f = [(P(x, 737, 170*u), (a, b0)), (P(x, 737, 170*v), (c, b1)), (P(x, 440, 170*v), (c, t1)), (P(x, 440, 170*u), (a, t0))][::-s]; uv = [e[1] for e in f]; h.m.face([e[0] for e in f], lambda pts, n, uv=uv: [h.A.uv('front', *e) for e in uv], True)
    # Roof with a low rim.
    roof = deck(h, 864, 32, 1440, 385, 54, 820, -16, 459); crown(h, 54, 820, 296, 320, -16, 459, (30, 29, 43, 43), 306, h.front, h.side, None, roof, stone, roof); rear(h, 54, 820, 296, 320, 459, [(1010, 1480), (1480, 1200)]); slab(h, 54, 820, 319, 320, -16, 459, stone, skip='flrbt')
    # Counter with its glass case.
    slab(h, 158, 546, 640, 737.3, 12, 72, wood, h.front, wear(h, 170, 645, 345, 733), wood, skip='u'); case = [(18, 640.3), (18, 600), (32, 547), (64, 545), (64, 640.3)]
    h.section(167, 537, case, lambda q, n: h.front(q) if n.y < -.3 else wear(h, 170, 548, 530, 636)(q, n) if n.y > .5 else wood(q, n), wear(h, 455, 590, 528, 636))
    # Posts, brackets and awning.
    for a, b in ((122, 152), (712, 740)):
        slab(h, a, b, 440, 722.3, -20, .3, wood, h.front, wear(h, 1003, 450, 1020, 720, 'side'), skip='bu'); h.section(a+5, b-5, [(-19.7, 440), (-96, 440), (-84, 452), (-62, 460), (-46, 478), (-36, 500), (-26, 522), (-19.7, 522)], h.swatch(96, 445, 130, 460), h.side)
        o = [(152, 440), (216, 440), (200, 452), (178, 463), (165, 482), (158, 499), (152, 499)] if a == 122 else [(712, 440), (712, 499), (706, 499), (698, 482), (686, 463), (668, 452), (652, 440)]; both(h, [P(x, y, -8) for x, y in (o[::-1] if a == 122 else o[::-1])], h.front)
    awning(h, (90, 782, 324, -1), (58, 812, 404, -118, 440), 18, h.front, h.swatch(104, 340, 128, 398))
    for x, t in ((58, 90), (812, 782)): both(h, [P(x, 440, -122), P(x, 404, -118), P(t, 324, -1), P(x, 440, -1)], h.side)
    h.solid(54, 150, 296, -30, 458); h.solid(715, 820, 296, -30, 458); h.solid(150, 715, 296, 170, 458); h.solid(150, 715, 296, 0, 170, 440); h.solid(158, 545, 545, 12, 72); h.solid(150, 715, 737, -22, 170); h.save()
def place_floor(h, view, x0, d0):
    """Lay a view flat on a floor by position, its lower edge at depth d0."""
    b = h.A.solid[view].shape[0]; return lambda pts, n=None: [h.A.uv(view, h.cx+p.x/h.s-x0, max(1, b-(p.y/h.s-d0))) for p in pts]

def garage():
    h = Old('Garage', 'garage', 'buildings/garage.webp', .0105, (18, 262, 840, 802), (876, 262, 1516, 802), 430, 799, 942, (1180, 420, 1300, 500), (560, 560), (42, 820, 548), detail=.88, reach=(22, 836, -63, 572)); g = h.g; P = h.at
    # Paint: room without lamp and corner boards, tyres kept apart, wall and plinth without them.
    room = art(h, 217, 518, 653, 795); dirt = evened(art(h, 320, 556, 415, 582)); room[:52, 200:252] = art(h, 470, 518, 522, 570); room[:62, :54] = tiled(stacked(dirt, 62), 54); room[:62, -54:] = tiled(stacked(dirt, 62), 54); room[:32] = room[32:64][::-1]
    spare(h, 'room', room, .8); spare(h, 'dirt', stacked(tiled(dirt, 420), 277), .35); spare(h, 'floor', stacked(tiled(evened(fit(art(h, 240, 770, 640, 794), 24, 130), .15), 440), 200), .4); spare(h, 'stack', art(h, 113, 699, 189, 799)); spare(h, 'tyre', art(h, 63, 720, 121, 800))
    for a in (62, 682): stamp(h, art(h, 976, 693, 1104, 757)[:, ::1 if a == 62 else -1], a, 693, a+128, 757); stamp(h, tiled(art(h, 980, 757, 1100, 799), 128), a, 757, a+128, 799)
    for a in (164, 692): stamp(h, art(h, *((150, 484, 164, 526) if a == 164 else (706, 484, 720, 526)))[:, ::-1], a, 484, a+14, 526)
    plaster, stone, beam = h.swatch(1180, 420, 1290, 490, 'side'), h.swatch(980, 764, 1480, 794, 'side'), h.swatch(200, 492, 680, 502); strips = [(974, 1488), (1488, 1224)]
    far = picture('buildings/garage_back.webp')
    spare(h, 'entry', far[560:800, 358:506], .81)
    spare(h, 'support', far[405:465, 291:311], .95)
    spare(h, 'sill', far[655:668, 144:253], .88)
    stamp(h, far[553:800, 1115:1222], 355, 553, 509, 800, 'back')
    # The wall views end at the corners, short of the projecting fascia and tyres.
    def side(q, n):
        if n.x > 0: return h.side(q, n)
        return wear(h, 904, 405, 1453, 757, 'left')(q, n)
    def entry(l, t, r, b, depth):
        slab(h, 859-r, 859-l, t, b, 547.7, depth, iron, back=wear(h, l-358, t-560, r-358, b-560, 'entry'), skip='f')
    iron = h.swatch(11, 24, 21, 216, 'entry')
    entry(358, 560, 506, 575, 562)
    entry(382, 575, 482, g, 554)
    for x in (367, 482): entry(x, 575, x+15, g, 558)
    for x in (198, 660):
        stamp(h, far[686:700, x-56:x+56], x-56, 656, x+56, 669, 'back')
        slab(h, 859-x-54, 859-x+54, 655, 667, 547.7, 559, stone, back=wear(h, 0, 0, 109, 13, 'sill'), skip='f')
    for x in (1044, 1290):
        stamp(h, far[683:697, x-52:x+52], x-52, 656, x+52, 669, 'left')
        slab(h, 36, 42.3, 655, 667, 1453-x-51, 1453-x+51, stone, side=wear(h, 0, 0, 109, 13, 'sill'), skip='r')
    for x in (61, 301, 559, 798):
        src = x+28 if x < 700 else x-53
        stamp(h, far[405:470, src:src+26], x-13, 405, x+13, 470, 'back')
        h.section(859-x-9, 859-x+9, [(547.7, 401.7), (570, 401.7), (568, 416), (557, 440), (555, 464), (547.7, 464)],
                  lambda q, n: [h.A.uv('support', 10-(h.cx+p.x/h.s-(859-x)), min(58, max(2, g-p.z/h.s-405))) for p in q] if n.y > .4 else iron(q, n), iron)
    for a, b in ((42, 215), (655, 820)):
        slab(h, a, b, 401.8, 757.3, 0, 548, plaster, h.front, lambda q, n, a=a: side(q, n) if (n.x < 0) == (a == 42) else wear(h, 2, 2, 418, 275, 'dirt')(q, n), skip='tbu'); slab(h, a-4 if a == 42 else a, b if a == 42 else b+3, 757, g, -5, 552, stone, h.front, lambda q, n, a=a: h.side(q, n) if (n.x < 0) == (a == 42) else wear(h, 2, 230, 418, 275, 'dirt')(q, n), skip='b')
    slab(h, 215, 655, 757, g, 420, 552, stone, skip='lrbf'); slab(h, 215, 655, 401.8, 518, 0, 420, wear(h, 2, 2, 418, 275, 'dirt'), h.front, skip='lrbt'); h.m.face([P(x, y, 548) for x, y in ((820, 757.3), (42, 757.3), (42, 401.8), (820, 401.8))], wear(h, 42, 406, 817, 757, 'back'), True); rear(h, 38, 823, 757, g, 552, strips)
    h.m.face([P(215, 795, 420), P(655, 795, 420), P(655, 518, 420), P(215, 518, 420)], place(h, 'room', 216, 518, 'x'), True); slab(h, 215, 655, 795, g, -5, 420, stone, stone, skip='lrb', top=lambda q, n: [h.A.uv('floor', h.cx+p.x/h.s-215, 199-(p.y/h.s+5)*.46) for p in q])
    # Door frame with corner boards, sign, window sills, lamp.
    for a, b in ((190, 217), (653, 682)): slab(h, a, b, 504.7, 795.3, -9, .3, beam, h.front, wear(h, a, 520, b, 790))
    slab(h, 178, 692, 490, 518.3, -12, .3, beam, h.front, skip='b'); slab(h, 265, 613, 412, 481, -7, .3, beam, h.front, skip='b')
    for s in (1, -1): o = [(217, 518), (272, 518), (262, 530), (240, 540), (230, 556), (226, 577), (217, 577)]; o = [(x if s > 0 else 870-x, y) for x, y in o]; both(h, [P(x, y, -2) for x, y in o][::-s], h.front)
    for a, b in ((78, 167), (702, 789)): slab(h, a, b, 655, 666, -8, .3, stone, h.front, skip='b')
    for a, b in ((121, 223), (362, 463)): slab(h, 819.7, 826, 655, 666, a, b, stone, stone, h.side, stone, skip='l')
    h.m.lathe(P(441, g, 60), (0, 0, 1), [((g-y)*h.s, r*h.s) for y, r in ((566, 25), (552, 20), (540, 7), (533, 4))], 8, lambda q, n: beam(q, n) if abs(n.z) > .95 else h.front(q), caps=True); flatbar(h, (441, 518, 60), (441, 535, 60), 3, h.dark, (1, 0, 0))
    # Roof: sheet falling to the back, narrower at its high front edge as in the front view, board under the eaves.
    a, b, c, d = (62, 266, -60), (802, 266, -60), (836, 392, 572), (22, 392, 572); e, f = (22, 392, -60), (836, 392, -60); q = lambda *k: [P(*v) for v in k]
    h.m.face(q(a, b, c, d), wear(h, 97, 556, 671, 990, 'top'), True); h.m.face(q(e, f, b, a), h.front, True); h.m.face(q(d, e, a), h.side, True); h.m.face(q(f, c, b), h.side, True); slab(h, 22, 836, 391.7, 402, -60, 572, beam, h.front, h.side, wear(h, 23, 392, 836, 405, 'back'), skip='t')
    for x in (52, 224, 636, 794): h.section(x, x+15, [(.3, 401.7), (-48, 401.7), (-40, 414), (-14, 434), (-6, 458), (.3, 458)], h.swatch(228, 405, 234, 450), h.swatch(225, 404, 235, 454))
    # Tyres: a stack and one leaning on each side.
    sides = 16
    for x, lean in ((151, 92), (722, 780)):
        prof = [(g, 34)]
        for i in range(4): prof += [(g-12.5-25*i, 39), (g-25-25*i, 34)]
        c = P(x, g, -46); tread = lambda pts, n=None, c=c: [h.A.uv('stack', 38+35*max(-1, min(1, (p-c).dot(V((-n.y, n.x, 0)).normalized())/h.s/39)), min(98, max(2, 100-p.z/h.s))) for p in pts]; h.round(x, -46, prof, sides, tread)
        r0, r1, r2 = [[P(x+r*math.cos(math.tau*i/sides), y, -46+r*math.sin(math.tau*i/sides)) for i in range(sides)] for r, y in ((34, g-100), (18, g-100), (18, g-84))]; flat = h.swatch(3, 2, 30, 8, 'stack')
        for i in range(sides): j = (i+1) % sides; h.m.face([r0[i], r0[j], r1[j], r1[i]], flat, True); h.m.face([r1[i], r1[j], r2[j], r2[i]], flat, True)
        h.m.face(r2, flat, True)
        t = lambda r, z, i: P(lean+r*.72*math.cos(math.tau*i/sides), g-39-r*math.sin(math.tau*i/sides), -14+z+(r*math.sin(math.tau*i/sides))*.18); face = lambda pts, n=None, l=lean: [h.A.uv('tyre', 29+.74*v.x*(26+(v.length-23)*.62)/v.length, 40-v.y*(26+(v.length-23)*.62)/v.length) for v in (V(((h.cx+p.x/h.s-l)*(1 if l < 400 else -1)/.72, p.z/h.s-40)) for p in pts)]
        for i in range(sides):
            j = i+1
            for r, z, R, Z, paint in ((39, -9, 23, -9, face), (23, -9, 23, 9, flat),
                                      (23, 9, 39, 9, flat), (39, 9, 39, -9, flat)):
                h.m.face([t(r, z, i), t(r, z, j), t(R, Z, j), t(R, Z, i)], paint, True)
        h.m.face([P(x+34*math.cos(i*math.tau/sides), g, -46+34*math.sin(i*math.tau/sides)) for i in reversed(range(sides))], flat, True)
    h.solid(38, 215, 266, -5, 552); h.solid(655, 823, 266, -5, 552); h.solid(215, 655, 266, 420, 552); h.solid(215, 655, 266, -60, 420, 518)
    for x in (150, 722): h.solid(x-38, x+38, 697, -84, -5)
    h.save()
def apartment():
    h = Old('Apartment', 'apartment', 'buildings/apartment.webp', .0145, (112, 14, 730, 1000), (872, 14, 1424, 1000), 419, 998, 950, (1150, 360, 1230, 510), (430, 640), (126, 713, 458), reach=(114, 726, -74, 471)); g = h.g; P = h.at; levels = (0, 190, 381)
    # Paint kept apart: iron, laundry, plants, jars. Then clean bays, wall and pillars behind them.
    iron = iron_of(h, 332, 274, 388, 324)
    for n, r in (('bush', (322, 222, 378, 268)), ('jar', (291, 919, 329, 980)), ('rose', (282, 742, 344, 812)), *((f'wash{k}', (388, 266+dy, 490, 330+dy)) for k, dy in enumerate(levels))): spare(h, n, art(h, *r))
    spare(h, 'lid', picture('buildings/top_10.webp')[582:669, 1270:1356].copy())
    stamp(h, picture('buildings/top_10.webp')[572:712, 1052:1206].copy(), 1228, 572, 1382, 712, 'top')
    ribs = np.repeat(art(h, 598, 45, 616, 75).mean(1, keepdims=True), 24, 1); spare(h, 'tank', np.concatenate([ribs, ribs, ribs]), .8); spare(h, 'lattice', tiled(art(h, 172, 79, 331, 124), 636), .55)
    spare(h, 'stone', stacked(tiled(evened(picture('buildings/top_10.webp')[956:969, 935:1050], .5), 690), 39), .5)
    half = art(h, 425, 153, 528, 332); half[115:] = stacked(art(h, 425, 224, 528, 266), 64); plain = art(h, 532, 380, 560, 500)
    for dy in levels:
        stamp(h, half[:, ::-1], 322, 153+dy, 425, 332+dy); stamp(h, half, 425, 153+dy, 528, 332+dy)
        y = 160 if not dy else 153+dy; stamp(h, stacked(plain, 332+dy-y), 298, y, 322, 332+dy); stamp(h, tiled(art(h, 532, 333+dy, 600, 350+dy), 236), 296, 333+dy, 532, 350+dy)
    for a, b in ((276, 331), (527, 566)): stamp(h, stacked(tiled(plain, b-a), 194), a, 756, b, 950); stamp(h, stacked(tiled(plain, 74), 27), *((257, 738, 331, 765) if a < 400 else (526, 738, 600, 765)))
    for a, b in ((331, 357), (492, 526)): stamp(h, stacked(art(h, a if a < 400 else 494, 850, b if a < 400 else 510, 945), 70), a, 745, b, 815)
    stamp(h, stacked(tiled(plain, 15), 205), 511, 745, 526, 950); stamp(h, art(h, 348, 745, 357, 880)[:, ::-1], 331, 745, 340, 880)
    stamp(h, tiled(art(h, 200, 955, 288, 997), 268), 290, 955, 558, 997)
    plaster, stone = h.swatch(1070, 910, 1110, 950, 'side'), h.swatch(1010, 960, 1400, 992, 'side')
    # Rear and left elevations. Register the wall to the floor lines, leaving the tank out of the height fit.
    far = picture('buildings/apartment_back.webp')
    rail = h.swatch(1, 1, 689, 38, 'stone')
    back_x, _ = there(h)
    left_d = lambda x: (1348-x)*458/454
    def wall(q, n):
        if n.x > .9: return h.side(q, n)
        if n.x < -.9: return [h.A.uv('left', 1348-p.y/h.s*454/458, g+2-p.z/h.s) for p in q]
        return [h.A.uv('back', 729-(h.cx+p.x/h.s-114)*616/612, g+2-p.z/h.s) for p in q]
    # Each row keeps its four distinct shutters. Remove the drawn openings from the plaster.
    windows = (('back', 263), ('back', 574), ('left', 1026), ('left', 1203))
    for i, (t, sill) in enumerate(((182, 296), (372, 485), (564, 677), (765, 897))):
        name = 'windows'+str(i)
        spare(h, name, np.concatenate([far[t:sill+7, x-46:x+46] for _, x in windows], 1), .68)
        for j, (view, x) in enumerate(windows):
            back = view == 'back'
            col = back_x if back else left_d
            # Continue the plaster at both jambs. Blend over the opening so no rectangular patch crosses a crack.
            wall_rows = far[t-3:sill+12]
            fade = np.linspace(0, 1, 96)[None, :, None]
            fill = (1-fade)*wall_rows[:, x-56:x-48].mean(1, keepdims=True) + fade*wall_rows[:, x+48:x+56].mean(1, keepdims=True)
            grain = wall_rows[:, x-82:x-50]
            fill += np.tile(grain-grain.mean(1, keepdims=True), (1, 3, 1))*.5
            v, u = np.ogrid[-3:sill+12-t, -48:48]
            margin = np.where(v < 34, 47, np.where(v >= sill-t-2, 43, 39))
            alpha = np.clip(np.minimum(margin+2-abs(u), v+5-.007*u*u)/3, 0, 1)[..., None]
            stamp(h, fill*alpha + wall_rows[:, x-48:x+48]*(1-alpha), x-48, t-3, x+48, sill+12, view)
            # A shallow arch with stone returns. The projecting sill closes the bottom.
            def point(u, v, out):
                return P(col(x+u), v-2, 458+out) if back else P(128-out, v-2, col(x+u))
            edge = ((-38, sill), (38, sill), (38, t+16), (21, t+6), (0, t+1), (-21, t+6), (-38, t+16))
            face = [point(u, v, 4) for u, v in edge]
            uv = [h.A.uv(name, 92*j+46+u, v-t) for u, v in edge]
            h.m.face(face, lambda q, n: uv, True)
            for k in range(1, len(edge)):
                m = (k+1) % len(edge)
                h.m.face([face[m], face[k], point(*edge[k], -1), point(*edge[m], -1)], rail, True)
            sill_face = wear(h, 92*j+5, sill-t, 92*j+87, sill-t+7, name)
            if back: slab(h, col(x+41), col(x-41), sill-2, sill+5, 457, 468, rail, back=sill_face, skip='f')
            else: slab(h, 118, 129, sill-2, sill+5, col(x+41), col(x-41), rail, side=sill_face, skip='r')
    # Three louvred vents and the service door with a stone surround and two step levels.
    spare(h, 'service', far[803:999, 375:467], .74)
    stamp(h, far[803:956, 313:369], 375, 803, 467, 956, 'back')
    stamp(h, far[956:999, 277:369], 375, 956, 467, 999, 'back')
    for i, t in enumerate((216, 402, 591)):
        name = 'vent'+str(i)
        spare(h, name, far[t:t+54, 396:450], .7)
        stamp(h, far[t:t+54, 334:388], 396, t, 450, t+54, 'back')
        slab(h, back_x(450), back_x(396), t-2, t+52, 457, 464, rail, back=wear(h, 0, 0, 54, 54, name), skip='f')
    def service(l, t, r, b, d, skip=''):
        slab(h, back_x(r), back_x(l), t-2, b-2, 461 if t >= 978 else 457, d, rail,
             back=wear(h, l-375, t-803, r-375, b-803, 'service'), skip='f'+skip)
    service(390, 820, 453, 978, 463, 'lrtu')
    service(375, 803, 467, 820, 468)
    for l in (382, 453): service(l, 820, l+8, 978, 466, 'tu')
    service(380, 978, 462, 987, 468)
    service(378, 987, 464, 1000, 471)
    # Walls, plinth and three bands. Keep the front and right UVs on their original views.
    slab(h, 128, 708, 150, 953.3, 0, 458, plaster, h.front, wall, wall, skip='tu')
    slab(h, 126, 713, 953, g, -8, 462, stone, h.front, h.side, wear(h, 126, 955, 715, 999, 'back'))
    for y in (332, 522, 713):
        slab(h, 120, 718, y, y+18, -12, 466, stone, h.front, h.side, wear(h, 133, y+2, 708, y+20, 'back'))
    # Roof: cornice, wall with posts and finials, tiled floor, tank with its pipe.
    roof = deck(h, 926, 570, 1380, 948, 144, 697, -4, 442)
    slab(h, 114, 726, 134, 151, -55, 471, stone, h.front, h.side, wear(h, 124, 137, 718, 152, 'back'), skip='t')
    ledge(h, (114, 726, -55, 471), (132, 708, -18, 460), 134, rail)
    # The tank starts just above the coping in both pictures. Fit the lattice between its own edges.
    def parapet_side(q, n):
        if n.x > 0: return h.side(q, n)
        return [h.A.uv('left', 1348-p.y/h.s*454/458, 81+(g-p.z/h.s-76)*54/58.3) for p in q]
    def parapet_back(q, n):
        return [h.A.uv('back', 729-(h.cx+p.x/h.s-114)*616/612, 81+(g-p.z/h.s-76)*54/58.3) for p in q]
    crown(h, 132, 708, 76, 134.3, -18, 460, (12, 11, 14, 18), 124, h.front, parapet_side,
          parapet_back, rail, along(h, 'lattice', -10, 79), roof)
    for a, b, d, e in ((130, 166, -20, 14), (674, 710, -20, 14), (130, 166, 428, 462), (674, 710, 428, 462), (331, 358.6, -20, 0), (501.6, 528.6, -20, 0)):
        f = wear(h, 133, 64, 165, 132); slab(h, a, b, 62 if a in (130, 674) else 66.5, 134.3, d, e, stone, h.front if d < 0 else f, f, f)
        if a in (130, 674): h.round((a+b)/2, (d+e)/2, [(62, 6), (52, 5), (44, 10), (30, 1)], 6, lambda pts, n=None, c=(a+b)/2: [h.A.uv('front', 149+(h.cx+p.x/h.s-c)*.9, h.g-p.z/h.s) for p in pts])
    # Rear and left parapet piers sit on the cornice. Remove their painted copies from the lattice.
    for view, x, sample in (('back', 331, 281), ('back', 504, 455), ('left', 1086, 1036)):
        name = view+str(x)
        spare(h, name, far[69:136, x:x+27], .8)
        stamp(h, far[80:136, sample:sample+27], x, 80, x+27, 136, view)
        face = wear(h, 0, 0, 27, 67, name)
        if view == 'back': slab(h, back_x(x+27), back_x(x), 67, 134.3, 440, 462, rail, face, face, face)
        else: slab(h, 130, 146, 67, 134.3, left_d(x+27), left_d(x), rail, face, face, face)
    # Tank: smooth and ribbed, its shoulder and lid from the top picture.
    def tank(pts, n):
        if n.z > .25: return [h.A.uv('lid', 43+(h.cx+p.x/h.s-605)*1.07, 43.5-(p.y/h.s-362)*1.07) for p in pts]
        return [h.A.uv('tank', 12+10*max(-1, min(1, (p-P(605, h.g, 362)).dot(V((-n.y, n.x, 0)).normalized())/h.s/8)), 89-min(88, (124.3-h.g+p.z/h.s))) for p in pts]
    h.round(605, 362, [(124.3, 38.5), (38, 38.5), (35, 38), (27, 21), (26, 16), (19, 15.5)], 16, tank); h.m.face([P(605+15.5*math.cos(math.tau*i/16), 19, 362+15.5*math.sin(math.tau*i/16)) for i in range(16)], tank, True); black = h.swatch(575, 60, 635, 70)
    # One continuous pipe, with a return towards the tank as seen in plan.
    h.m.tube([P(553, 125, 362), P(553, 27, 362), P(556, 23, 365), P(562, 23, 367),
              P(588, 23, 367), P(594, 26, 366)], 2.5*h.s, 5, black)
    corbel = h.swatch(1330, 336, 1400, 346, 'side')
    # Middle bay: pillars, scalloped arches, corbels, balconies with iron rails, laundry and plants.
    arch = [(357, 153), (492, 153), (492, 222), (486, 206), (470, 191), (450, 181), (425, 172), (400, 181), (380, 191), (364, 206), (357, 222)]
    for k, dy in enumerate((*levels, 592)):
        foot = (332, 522, 713, 953.3)[k]
        for a, b in ((331, 357), (492, 526)): slab(h, a, b, 151+dy-(1 if dy else 0), foot, -13, .3, plaster, h.front, wear(h, 938, 560, 949, 608, 'side'), skip='bu')
        h.push([(x, y+dy-(3 if dy else 2)) if y == 153 else (x, y+dy) for x, y in arch], -12, .3, back='front', sides=corbel, under=corbel, top=corbel)
    for y in (151, 350, 540, 731):
        for a in ((130, 332, 511, 692) if y == 151 else (332, 511)): h.section(a, a+14, [(.3, y-.3), (-46, y-.3), (-40, y+12), (-22, y+22), (-14, y+44), (.3, y+44)], corbel, h.side)
    leaf, pink = ((20, 34), (30, 36), (22, 20)), ((20, 13), (29, 13), (24, 6)); wash = (((391, 444, 326), (450, 483, 315)), ((403, 445, 317), (452, 486, 321)), ((401, 440, 316), (447, 483, 317)))
    for k, dy in enumerate(levels):
        y = 332+dy; slab(h, 324, 532, y-4, y+11, -51, .3, stone, h.front, h.side, skip='b'); fence(h, [(328, y-4, -2), (328, y-4, -48), (528, y-4, -48), (528, y-4, -2)], 58, 22, 2.6, iron)
        for a, b, low in wash[k]: both(h, [P(a, low+dy, -53), P(b, low+dy, -53), P(b, 269+dy, -51), P(a, 269+dy, -51)], place(h, f'wash{k}', 388, 266+dy, 'x')); both(h, [P(a, 269+dy, -50), P(b, 269+dy, -50), P(b, 269+dy, -45), P(a, 269+dy, -45)], place(h, f'wash{k}', 388, 266+dy, 'x'))
        potted(h, 350, -26, [(y-4, 8), (y-20, 12), (y-26, 10)], 'jar', None, False); [blades(h, x, z+dy, d, l, 8, leaf, x, r, .6, 'bush', True) for x, z, d, l, r in ((350, 302, -26, 46, 1.3), (346, 276, -28, 34, .7), (358, 262, -22, 30, .9))]
    # Climbing plants: one from the top balcony, two out of jars beside the door.
    for x, y, l in ((316, 200, 26), (314, 238, 30), (312, 290, 26), (314, 345, 26), (312, 392, 24)): blades(h, x, y, -14 if y > 330 else -4, l, 7, leaf, y, -.6, .7, 'bush', True)
    handrail(h, [(316, 150, -4), (313, 330, -14), (312, 410, -5)], 3, iron)
    slab(h, 290, 557, 982, g, -74, -7.7, stone, h.front, stone, skip='b'); slab(h, 330, 516, 967, 982.3, -50, -7.7, stone, h.front, stone, skip='b'); slab(h, 338, 508, 953, 967.3, -28, -7.7, stone, h.front, stone, skip='b')
    for x, m in ((310, 1), (536, -1)):
        potted(h, x, -44, [(982, 12), (958, 19), (938, 18), (926, 12), (919, 14)], 'jar', iron, False); handrail(h, [(x, 922, -40), (x+m*6, 860, -12), (x-m*4, 800, -8), (x, 750, -8)], 4, iron)
        for i, (dx, y, l) in enumerate(((0, 908, 38), (4, 884, 32), (4, 858, 30), (0, 832, 32), (-4, 808, 38), (2, 786, 42), (-14, 766, 40), (14, 760, 36))): blades(h, x+m*dx, y, -36 if y > 900 else -14, l, 7, leaf, i, .7, .8, 'bush', True)
        for i, (dx, y) in enumerate(((-20, 758), (4, 750), (24, 756), (-8, 776), (16, 780), (-2, 802), (12, 850))): blades(h, x+m*dx, y, -34, 21, 6, pink, i, .4, 1, 'rose', True)
    # The left elevation has no coolers.
    for y in (231, 422, 613):
        for a in (160, 639):
            metal = h.swatch(a+1, y+1, a+44, y+5)
            def cooler_end(q, n):
                return metal(q, n) if n.x < 0 else wear(h, a+1, y+2, a+5, y+40)(q, n)
            slab(h, a, a+45, y, y+43, -26, .3, wear(h, a+1, y+1, a+44, y+6), h.front, cooler_end, skip='b')
        slab(h, 707.7, 720, y, y+42, 58, 104, h.swatch(161, y+1, 204, y+6), wear(h, 161, y+2, 165, y+40), h.side, wear(h, 161, y+2, 165, y+40), skip='l')
    h.solid(126, 713, 76, -8, 462); h.solid(290, 557, 982, -74, 0); h.solid(327, 530, 268, -52, 0, 726); h.save()

def haveli():
    h = Old('Haveli', 'haveli', 'buildings/haveli.webp', .0125, (76, 30, 820, 990), (894, 30, 1460, 990), 447, 988, 985, (1010, 440, 1140, 620), (430, 270), (92, 803, 455), detail=.83, reach=(78, 818, -88, 472)); g = h.g; P = h.at
    far = picture('buildings/haveli_back.webp')
    spare(h, 'shutter', far[188:370, 166:290], .75)
    spare(h, 'entry', far[739:988, 398:501], .72)
    # Paint kept apart: corbel, back wall of the balconies. Then band and wall without corbels.
    spare(h, 'corbel', art(h, 322, 385, 346, 425)); niche = tiled(stacked(art(h, 332, 262, 342, 310), 172), 270); door = art(h, 420, 240, 479, 311)
    for x in (22, 104, 186): niche[34:105, x:x+59] = door; niche[105:, x:x+59] = stacked(door[20:], 67)
    spare(h, 'niche', niche, .6); spare(h, 'lattice', tiled(art(h, 130, 66, 292, 122), 972), .5); spare(h, 'stone', stacked(tiled(evened(picture('buildings/top_11.webp')[381:396, 126:264], .5), 828), 30), .5)
    for y in (386, 643): stamp(h, tiled(art(h, 236, y, 312, y+29), 268), 314, y, 582, y+29)
    stamp(h, tiled(art(h, 424, 416, 476, 429), 258), 320, 416, 578, 429)
    for a in (268, 470): stamp(h, picture('buildings/top_11.webp')[352:378, a+40:a+76].copy(), a, 352, a+36, 378, 'top')
    plaster, stone, wood = h.swatch(1010, 440, 1140, 520, 'side'), h.swatch(1000, 940, 1430, 984, 'side'), h.swatch(312, 368, 584, 379); strips = [(987, 1438), (1438, 1194)]
    # Walls, plinth, bands, corner pillars, window sills.
    slab(h, 98, 795, 153, 933.3, 0, 455, plaster, h.front, h.side, skip='tbu'); rear(h, 98, 795, 153, 933.3, 455, strips); slab(h, 92, 360.3, 933, g, -28, 458, stone, h.front, lambda q, n: h.side(q, n) if n.x < 0 else stone(q, n), skip='b'); slab(h, 540.7, 803, 933, g, -28, 458, stone, h.front, lambda q, n: h.side(q, n) if n.x > 0 else stone(q, n), skip='b'); slab(h, 360, 541, 933, g, 0, 458, stone, h.front, skip='blr'); rear(h, 92, 803, 933, g, 458, strips)
    for y in (386, 643): slab(h, 93, 802, y, y+29, -17, 460, wood, h.front, h.side, skip='b'); rear(h, 92, 803, y, y+29, 460, strips)
    for a in (98, 766): slab(h, a, a+31, 671.7, 933.3, -20, .3, wood, h.front, h.side, skip='u')
    for y in (357, 614, 888):
        for a in (147, 629): slab(h, a, a+121, y, y+14, -13, .3, wood, h.front, skip='b')
        slab(h, 794.7, 807, y, y+14, 172, 292, wood, wood, h.side, wood, skip='l')
    # Jambs stand proud of the shutters. The projecting sills have two short feet.
    def frame(view, x, y, sill, door=False):
        back = view == 'back'
        w, opening, head, end = (51, 37, 57, 232) if door else (56, 44, 67, 169)
        def part(l, t, r, b, depth, paint):
            if back: slab(h, 897-x-r, 897-x-l, y+t, y+b, 454.7, 455+depth, rail, back=paint, skip='' if door else 'f')
            else: slab(h, 98-depth, 98.3, y+t, y+b, 1368-x-r, 1368-x-l, rail, side=paint, skip='r')
        def panel(l, t, r, b, depth, u, v):
            off = 51 if door else 62
            part(l, t, r, b, depth, wear(h, off+l, u, off+r, v, 'entry' if door else 'shutter'))
        base = sill-y
        panel(-w, 0, w, head, 9, 0, head)
        panel(-opening, head, opening, base, 6 if door else 3, head, end)
        for l, r in ((-w, -opening), (opening, w)): panel(l, head, r, base, 8, head, end)
        if door:
            panel(-51, base, 51, base+17, 17, end, 249)
            stamp(h, far[y:933, 292:392], x-53, y-2, x+53, 933, view)
            stamp(h, far[933:988, 292:392], x-53, 933, x+53, 988, view)
        else:
            panel(-62, base, 62, base+13, 14, 169, 182)
            for l in (-54, 44): part(l, base+13, l+10, base+21, 8, rail)
            src = 304 if x < 400 else 512 if back else 1210
            stamp(h, far[y:sill+22, src:src+80], x-66, y-2, x+66, sill+24, view)
    rail = h.swatch(3, 2, 179, 27, 'stone')
    for y, sill in ((188, 357), (439, 614), (715, 888)):
        for x in (228, 668): frame('back', x, y, sill)
        frame('left', 1138, y, sill)
    frame('back', 449, 739, 971, True)
    for x in (98, 766):
        slab(h, x-2, x+31, 671.7, 933.3, 426, 462, rail, side=wear(h, 910, 672, 943, 933, 'left'), back=wear(h, 96, 672, 129, 933, 'back'))
    # Roof: cornice, frieze, lattice wall with posts and balls, floor with hatch.
    roof, rail = deck(h, 116, 82, 651, 375, 113, 783, 12, 431), h.swatch(1, 1, 827, 29, 'stone'); slab(h, 78, 818, 135, 153.3, -32, 472, wood, h.front, h.side, skip='bt'); ledge(h, (78, 818, -32, 472), (100, 797, -18, 455), 135, rail); rear(h, 78, 818, 135, 153.3, 472, strips)
    slab(h, 95, 800, 153, 182, -14, 458, wood, h.front, h.side, skip='tb'); rear(h, 95, 800, 153, 182, 458, strips)
    crown(h, 100, 797, 62, 135.3, -18, 455, (13, 14, 30, 24), 124, h.front, h.side, None, rail, along(h, 'lattice', -60, 66), roof); rear(h, 100, 797, 62, 135.3, 455, strips); slab(h, 594, 697, 113, 124.3, 230, 388, wood, top=roof, skip='u')
    # Rear posts share the front spacing. Keep the two side finials aligned across the roof.
    for x in (306, 593): stamp(h, far[62:135, 193:225], x-16, 62, x+16, 135, 'back')
    stamp(h, far[62:135, 1130:1164], 1273, 62, 1307, 135, 'left')
    f = wear(h, 295, 54, 318, 133); k = wear(h, 90, 64, 119, 86, 'top')
    for a, b, d, e in [(a, b, d, e) for a, b in ((99, 127), (293, 320), (579, 606), (770, 798)) for d, e in ((-20, 10), (428, 457))]+[(99, 127, 326, 352), (770, 798, 326, 352)]:
        slab(h, a, b, 52, 135.3, d, e, wood, f, f, f, top=k); h.round((a+b)/2, (d+e)/2, [(52, 5), (46, 9), (38, 9), (31, 1)], 6, lambda pts, n=None, c=(a+b)/2: [h.A.uv('front', 306+(h.cx+p.x/h.s-c)*.85, max(33, h.g-p.z/h.s)) for p in pts])
    # Two balconies: floor, corbels, posts, lattice, arches and roof.
    lattice = wear(h, 332, 313, 399, 366)
    for y in (0, 257):
        slab(h, 314, 584, 194+y, 366.3+y, -1.5, .3, wood, lambda pts, n, y=y: [h.A.uv('niche', h.cx+p.x/h.s-314, min(171, h.g-p.z/h.s-194-y)) for p in pts], wood, skip='b'); slab(h, 310, 586, 366+y, 384+y, -74, .3, wood, h.front, h.side, skip='b')
        h.section(294, 604, [(.3, 168+y), (-70, 176+y), (-86, 196+y), (-86, 204+y), (.3, 206+y)], lambda q, n: wear(h, 266, 418, 504, 474, 'top')(q, n) if n.z > .5 else h.front(q) if n.y < -.3 else wood(q, n), snug(h.side))
        for a, b in ((316, 331), (400, 413), (484, 497), (567, 582)): slab(h, a, b, 205.7+y, 366.3+y, -70, -56, wood, h.front, wear(h, a, 206+y, b, 366+y), h.front, skip='tu')
        for a, b in ((331, 400), (413, 484), (497, 567)):
            slab(h, a, b, 312+y, 366.3+y, -67, -59, wood, h.front, None, h.front, skip='lru'); c, w = (a+b)/2, (b-a)/2
            both(h, [P(c+t*w, z+y, -63) for t, z in ((-1, 205.7), (1, 205.7), (1, 262), (.9, 248), (.62, 234), (.3, 226), (0, 217), (-.3, 226), (-.62, 234), (-.9, 248), (-1, 262))][::-1], h.front)
        for x, v in ((323, 1), (575, -1)):
            slab(h, x-4, x+4, 312+y, 366.3+y, -56.3, .3, wood, None, lattice, skip='fbu'); both(h, [P(x, z+y, -28+t*28) for t, z in ((-1, 205.7), (1, 205.7), (1, 262), (.62, 244), (0, 232), (-.62, 244), (-1, 262))], wear(h, 413, 206+y, 484, 262+y))
        for a in (322, 398, 481, 552): h.section(a, a+22, [(.3, 383.7+y), (-66, 383.7+y), (-62, 396+y), (-44, 408+y), (-22, 425+y), (.3, 425+y)], wear(h, 1, 1, 23, 39, 'corbel'), snug(h.side))
    # Gate: arch and pillars before the door, step.
    h.push([(331, 684), (570, 684), (570, 796), (541, 796), (540, 770), (526, 746), (506, 728), (478, 716), (449, 700), (420, 716), (392, 728), (372, 746), (359, 770), (360, 796), (331, 796)], -17, .3, back='front', sides=wood, under=wood, top=wood)
    for a, b in ((328, 360), (541, 573)): slab(h, a, b, 795.7, 975, -23, .3, wood, h.front, wear(h, a, 796, b, 974))
    slab(h, 328, 573, 972, g, -44, .3, stone, h.front, stone)
    h.solid(92, 803, 62, -26, 458); [h.solid(310, 586, y+168, -76, 0, y+384) for y in (0, 257)]; h.solid(328, 572, 972, -40, 0); h.save()

def chai_tapri():
    h = Old('ChaiTapri', 'chai_tapri', 'buildings/chai_tapri.webp', .0042, (146, 210, 800, 814), (984, 210, 1380, 814), 474, 810, 1023, (1090, 660, 1280, 700), (460, 400), (180, 768, 329), .8, reach=(149, 795, -36, 353)); g = h.g; P = h.at
    spare(h, 'plank', stacked(tiled(art(h, 214, 597, 730, 605), 598), 96), .6); spare(h, 'rope', stacked(cleaned(art(h, 170, 246, 183, 260)), 80)); spare(h, 'cup', art(h, 431, 563, 454, 591))
    wood, shaft, cloth, lining = h.swatch(280, 379, 680, 384), wear(h, 182, 380, 206, 586), h.front, h.swatch(240, 300, 560, 335)
    # Posts with heads and rope, counter, table of boards.
    for x, v in ((180, -12), (740, 14)):
        for d, w in ((0, -6), (301, 8)):
            slab(h, x+v-1, x+v+30, 236, 262, d+w-2, d+w+30, wear(h, 166, 238, 197, 260), skip=''); slab(h, x+v, x+v+28, 215, 236.3, d+w, d+w+28, wear(h, 169, 217, 194, 234), top=wear(h, 822, 50, 852, 88, 'top'), skip='u')
            slab(h, x, x+28, 261.7, 593.3, d, d+28, shaft, skip='u'); slab(h, x, x+28, 608, g, d, d+28, wear(h, 181, 610, 207, 768), skip='t', back=wear(h, 181, 610, 206, 810, 'back'))
            s = -1 if v < 0 else 1; flatbar(h, (x+14+s*36, 330, d+14+(-22 if d == 0 else 22)), (x+14+s*22, 252, d+14+(-14 if d == 0 else 14)), 10, wear(h, 1, 1, 12, 79, 'rope'), (1, 0, 0))
    # Each red panel ends at a real stile. Keep the rear open above the counter.
    def counter_side(q, n):
        return wear(h, 1021, 608, 1341, 770, 'left')(q, n) if n.x < 0 else h.side(q, n)
    slab(h, 186, 762, 607.7, 770, 5, 324, wood, h.front, counter_side, skip='tb')
    def rear_board(l, t, r, b, d):
        slab(h, 948-r, 948-l, t, b, 323.7, d, wood, back=wear(h, l, t, r, b, 'back'), skip='f')
    for l, r in ((208, 466), (482, 740)): rear_board(l, 620, r, 756, 325)
    rear_board(466, 620, 482, 756, 330)
    rear_board(208, 608, 740, 620, 329)
    rear_board(180, 756, 768, 771, 330)
    slab(h, 175, 773, 593, 608, -6, 334, wood, h.front, h.side, wear(h, 174, 593, 773, 608, 'back'), top=wear(h, 2, 2, 596, 94, 'plank'))
    # Beams under the cloth and scalloped corner boards.
    for d in (6, 311): slab(h, 207.7, 740.3, 366, 386, d, d+12, wood, skip='lr'); [both(h, [P(474+m*(474-x), y, d+6) for x, y in ((208, 385.7), (262, 385.7), (250, 393), (237, 402), (230, 416), (221, 428), (208, 430))][::-m], h.front) for m in (1, -1)]
    for x in (186, 750): slab(h, x, x+12, 366, 386, 27.7, 301.3, wood, skip='fb'); [both(h, [P(x+6, y, 164.5+m*(e-164.5)) for e, y in ((28, 385.7), (72, 385.7), (58, 396), (48, 410), (40, 424), (28, 428))], h.side) for m in (1, -1)]
    # Cloth: sagging roof tied to the four posts, falling in folds on all sides.
    sheet = deck(h, 862, 93, 1440, 384, 178, 770, -3, 332); xs = (200, 290, 382, 474, 566, 658, 748); ds = (27, 96, 164, 233, 302); X, D = (178, 290, 382, 474, 566, 658, 770), (-3, 96, 164, 233, 332)
    sag = lambda i, j: 241+(9 if i in (0, 6) or j in (0, 4) else 22)*math.sin(math.pi*i/6 if j in (0, 4) else math.pi*j/4 if i in (0, 6) else math.pi*min(i/6, 1-i/6))*(1 if i in (0, 6) or j in (0, 4) else math.sin(math.pi*j/4))
    def top(i, j): x = xs[i] if j in (0, 4) else X[i]; d = ds[j] if i in (0, 6) else D[j]; return (x if not (i in (0, 6) and j not in (0, 4)) else X[i], sag(i, j), d)
    grid = [[top(i, j) for j in range(5)] for i in range(7)]; corner = {(0, 0): (177, 243, -4), (6, 0): (771, 243, -4), (0, 4): (177, 243, 333), (6, 4): (771, 243, 333)}   # inside the rope
    for (i, j), v in corner.items(): grid[i][j] = v
    def fabric(q, paint, lining):
        # Sew the exposed edges between the cloth and lining, including along the hem.
        step = (q[1]-q[0]).cross(q[2]-q[0]).normalized()*.0015
        outside, inside = [p+step for p in q], [p-step for p in q]
        h.m.face(outside, paint, True)
        h.m.face(inside[::-1], lining, True)
        for i in range(len(q)):
            h.m.face([outside[i], outside[i-1], inside[i-1], inside[i]], lining, True)
    for i in range(6):
        for j in range(4): fabric([P(*grid[i][j]), P(*grid[i+1][j]), P(*grid[i+1][j+1]), P(*grid[i][j+1])], sheet, lining)
    hem = ((164, 371), (222, 358), (300, 373), (380, 376), (474, 375), (570, 377), (650, 373), (728, 358), (783, 371)); up = (0, 212, 290, 382, 474, 566, 658, 736, 0)
    # The paint keeps inside the painted cloth, whose rim curves a little otherwise than the built one.
    def foldy(pts, n=None):
        out = []
        for p in pts:
            x, y = h.cx+p.x/h.s, h.g-p.z/h.s; y = max(y, 246+9*math.sin(math.pi*min(1, max(0, (x-200)/548)))); e = .29*(y-247); x = min(745+e, max(206-e, x))
            out.append(h.A.uv('back', 946-x, min(370, y)) if n.y > 0 else h.A.uv('front', x, y))
        return out
    def foldx(pts, n=None):
        out = []; left = n is not None and n.x < 0 and h.far
        for p in pts:
            d, y = p.y/h.s, h.g-p.z/h.s; y = max(y, 246+8*math.sin(math.pi*min(1, max(0, (d-27)/278)))); y = min(y, 349+8*min(1, max(0, (d+9)/41)), 349+8*min(1, max(0, (337-d)/41))) if d < 32 or d > 296 else y; e = .34*(y-245); d = min(302+e, max(30-e, d))
            if y < 270 and 28 < d < 301: d = 55+(d-30)*219/269
            out.append(h.side([h.at(0, y, d)], n)[0] if left else h.A.uv('side', h.w+d, y))
        return out
    knot = lambda x, d: (176 if x < 400 else 772, 256, -8 if d < 100 else 337)   # the cloth passes the outer corner of each post just under its rope
    along = lambda t, nodes, axis: tuple(float(np.interp(t, [e[axis] for e in nodes], [e[c] for e in nodes])) for c in range(3))
    for j, e, m in ((0, -14, 1), (4, 343, -1)):
        nodes = [grid[i][j] for i in range(7)]; line = [knot(0, e)]+[along(x, nodes, 0) for x in up[1:-1]]+[knot(900, e)]
        for (a, b), (c, f) in zip(zip(line, line[1:]), zip(hem, hem[1:])): fabric([P(c[0], c[1], e), P(f[0], f[1], e), P(*b), P(*a)][::m], foldy, lining)
    hs = ((-14, 371), (32, 357), (100, 371), (164, 373), (229, 371), (297, 357), (343, 371))
    for i, e, m in ((0, 164, -1), (6, 783, 1)):
        nodes = grid[i]; line = [knot(e, 0)]+[along(t, nodes, 2) for t in (30, 96, 164, 233, 299)]+[knot(e, 300)]
        for (a, b), (c, f) in zip(zip(line, line[1:]), zip(hs, hs[1:])): fabric([P(e, c[1], c[0]), P(e, f[1], f[0]), P(*b), P(*a)][::m], foldx, lining)
    # Each vessel has a single footprint. From the yard its painted centre is on the opposite side.
    def vessel(x, d, centre, radius, profile, count):
        def paint(q, n):
            if n.y < -.35: return h.front(q)
            if abs(n.z) > .92: return h.swatch(311, 514, 343, 518)(q, n) if x == 326 else h.swatch(545, 498, 575, 502)(q, n)
            # Wrap the rear half in angle order so a facet never restarts the centre of the picture.
            def uv(p):
                dx, dy = p.x/h.s+h.cx-x, p.y/h.s-d
                angle = math.atan2(-dx, dy)
                offset = angle*min(radius, math.hypot(dx, dy))/(math.pi/2)
                return h.A.uv('back', centre+max(-radius, min(radius, offset)), min(589, g-p.z/h.s))
            return [uv(p) for p in q]
        h.m.lathe(P(x, g, d), (0, 0, 1), [((g-y)*h.s, r*h.s) for y, r in profile], count, paint, caps=True)

    copper = h.swatch(296, 528, 356, 545); vessel(326, 150, 618, 42, [(593, 40), (578, 45), (540, 44), (524, 34), (512, 22), (506, 10), (500, 7), (498, 1)], 12)
    handle = [(295, 533, 150), (288, 502, 150)]
    handle += [(326-40*math.cos(a), 492-25*math.sin(a), 150) for a in np.linspace(0, math.pi, 17)]
    h.tube(handle+[(364, 502, 150), (357, 533, 150)], .014, h.swatch(304, 548, 318, 572))
    h.m.tube([P(364, 562, 150), P(384, 545, 150), P(396, 518, 150)], [.03, .018, .012], 6, copper)
    for x, r, t, d in ((560, 33, 485, 110), (628, 27, 497, 120), (687, 24, 513, 110), (250, 21, 540, 120)): vessel(x, d, {560:374, 628:308, 687:255, 250:692}[x], r-2, [(593, r-1), (584, r), (t+34, r), (t+24, r*.82), (t+22, r*.9), (t+10, r*.88), (t+6, r*.3), (t, r*.2), (t, .1)], 10)
    # Inverted glasses. Each upper rim bridges two adjacent bases.
    glass = wear(h, 1, 1, 22, 27, 'cup')
    for row, count in enumerate((4, 3)):
        bottom = 593-28*row
        for i in range(count):
            base = P(456+(i-(count-1)/2)*27, bottom, 115)
            h.m.lathe(base, (0, 0, 1), [(y*h.s, r*h.s) for y, r in ((24, 7), (0, 10), (0, 13), (28, 10))], 10, glass, caps=True)
    h.solid(175, 773, 593, -6, 334); h.solid(170, 778, 243, -10, 340, 366); h.save()
globals()[sys.argv[-1]]()
