"""Turn the approved map picture into the island: ground height, surfaces, roads, water, trees and places for buildings.
/Applications/Blender.app/Contents/Resources/*/python/bin/python3* scripts/world/island.py     (it only needs numpy and ffmpeg)
Writes assets/island/ground.bin, cover.bin, things.bin and island.json for world/island.gd, and tmp/island.png to look at.
Places are written in pixels of concept/map/island_map.webp. One pixel is METRES_PER_PIXEL metres, the crossroads (491, 684.5) is (40, -20) m, north is -z."""
import base64, json, math, subprocess, zlib
import numpy as np
from pathlib import Path
from collections import Counter
from lanes import lanes
import markets, reuse, industry, skyline
from wayfinding import fixtures
from airfield import furnish
from details import decorate, walks, PLANTS
from roadside import dress, markings, RANGES, district, TOWNS
from layout import METRES_PER_PIXEL, world, pixels
SCALE = METRES_PER_PIXEL/3  # relief was painted for the original 3 m grid
ROOT = Path.cwd(); OUT = ROOT/'assets/island'; STEP = 5; GAP = 4; X0, Z0, NX, NZ = -1000, -1500, 451, 651; SEA, LAKE, BLOCK = -3.0, 14.0, 150
rnd = np.random.default_rng(7)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ROOT/'concept/map/island_map.webp'), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
pic = np.frombuffer(raw, np.uint8).reshape(1536, 1024, 3).astype(np.float32)
gx, gz = np.meshgrid(X0+STEP*np.arange(NX), Z0+STEP*np.arange(NZ)); PX, PZ = pixels(gx, gz)

def blur(a, metres):
    s = metres/STEP; h, w = a.shape; p = int(4*s)+1; q = np.pad(a, p, 'edge'); fy, fx = np.fft.fftfreq(q.shape[0])[:, None], np.fft.rfftfreq(q.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(q)*np.exp(-2*(math.pi*s)**2*(fx**2+fy**2)), q.shape)[p:p+h, p:p+w]
def noise(metres, seed):   # smooth bumps, about -1 to 1
    n = blur(np.random.default_rng(seed).standard_normal((NZ, NX)), metres); return n/n.std()/2
def step(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def sample(img):   # mean of 3 x 3 picture pixels at every grid point
    x, y = np.clip(np.rint(PX).astype(int), 1, 1022), np.clip(np.rint(PZ).astype(int), 1, 1534); return sum(img[y+j, x+i] for i in (-1, 0, 1) for j in (-1, 0, 1))/9
def inside(poly, x=None, y=None):
    x, y = (PX, PZ) if x is None else (x, y); r = np.zeros(np.shape(x), bool); n = len(poly)
    for i in range(n): (ax, ay), (bx, by) = poly[i], poly[i-1]; r ^= ((ay > y) != (by > y)) & (x < (bx-ax)*(y-ay)/((by-ay) or 1e-9)+ax)
    return r
def flood(open_, seeds):
    seen = np.zeros_like(open_); todo = [s for s in seeds if open_[s]]
    for s in todo: seen[s] = True
    while todo:
        j, i = todo.pop()
        for b, a in ((j+1, i), (j-1, i), (j, i+1), (j, i-1)):
            if 0 <= b < NZ and 0 <= a < NX and open_[b, a] and not seen[b, a]: seen[b, a] = True; todo.append((b, a))
    return seen
def cell(px, py): x, z = world((px, py)); return int(round((z-Z0)/STEP)), int(round((x-X0)/STEP))
def far_from(mask):   # metres to the nearest True cell
    pts = np.argwhere(mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1))).astype(np.float32); out = np.empty((NZ, NX), np.float32); ii = np.arange(NX, dtype=np.float32)
    for j in range(NZ): out[j] = np.sqrt((((pts[:, 0]-j)**2)[:, None]+(pts[:, 1][:, None]-ii)**2).min(0))*STEP
    out[mask] = 0; return out
def curve(points, gap=GAP, closed=False):
    """A smooth line through picture points, one place every few metres."""
    p = world(points); q = np.concatenate([p[-1:], p, p[:2]]) if closed else np.concatenate([2*p[:1]-p[1:2], p, 2*p[-1:]-p[-2:-1]]); out = []
    for i in range(1, len(q)-2):
        a, b, c, d = q[i-1:i+3]; k = [0]; [k.append(k[-1]+max(np.linalg.norm(v-u), .01)**.5) for u, v in ((a, b), (b, c), (c, d))]; t = np.linspace(k[1], k[2], max(2, int(np.linalg.norm(c-b)/1.5)), endpoint=False)[:, None]
        m = [(k[1]-t)/(k[1]-k[0])*a+(t-k[0])/(k[1]-k[0])*b, (k[2]-t)/(k[2]-k[1])*b+(t-k[1])/(k[2]-k[1])*c, (k[3]-t)/(k[3]-k[2])*c+(t-k[2])/(k[3]-k[2])*d]
        n = [(k[2]-t)/(k[2]-k[0])*m[0]+(t-k[0])/(k[2]-k[0])*m[1], (k[3]-t)/(k[3]-k[1])*m[1]+(t-k[1])/(k[3]-k[1])*m[2]]; out.append((k[2]-t)/(k[2]-k[1])*n[0]+(t-k[1])/(k[2]-k[1])*n[1])
    out = np.concatenate(out+[q[-2:-1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]); at = np.linspace(0, s[-1], max(2, round(s[-1]/gap))+1); return np.stack([np.interp(at, s, out[:, i]) for i in (0, 1)], 1)

# ---------- what the map shows, in picture pixels
AREAS = dict(
    farms=[(185, 520), (345, 560), (345, 775), (262, 828), (130, 792), (118, 745), (150, 690), (185, 600)], city=[(622, 590), (690, 512), (780, 508), (832, 570), (826, 835), (700, 846), (612, 790)],
    industry=[(690, 855), (815, 838), (868, 900), (858, 950), (828, 1035), (742, 1052), (702, 1010), (655, 930)], airport=[(330, 895), (470, 885), (640, 900), (690, 1010), (690, 1070), (290, 1070), (300, 1000)],
    port=[(98, 447), (143, 457), (163, 490), (170, 560), (132, 628), (124, 700), (98, 735), (84, 690), (97, 600), (99, 520)], wetland=[(66, 800), (230, 792), (300, 835), (400, 815), (390, 870), (300, 955), (278, 1075), (190, 1050), (128, 985), (100, 895)],
    jungle=[(112, 330), (250, 262), (330, 228), (400, 275), (484, 285), (472, 500), (350, 535), (185, 505), (158, 440), (106, 400)], tea=[(545, 215), (612, 226), (602, 262), (520, 262)])
OLD = (487, 683, 128)   # the Old City: middle and radius
ROADS = [   # name, metres wide, points. An earlier road decides the height where two meet
    ('ring', 12, [(495, 273), (550, 279), (575, 281), (605, 272), (650, 251), (700, 233), (740, 231), (780, 245), (815, 270), (845, 302), (857, 330), (861, 365), (862, 400), (850, 435), (806, 473), (787, 505), (790, 535), (820, 562), (837, 600), (836, 667), (832, 730), (820, 795), (815, 830), (837, 865), (870, 900), (876, 930), (865, 952), (837, 977), (832, 1000), (827, 1032), (805, 1052), (750, 1060), (690, 1087), (640, 1095), (580, 1090), (520, 1112), (471, 1115), (410, 1106), (370, 1107), (300, 1131), (275, 1122), (250, 1091), (205, 1065), (175, 1036), (145, 1027), (125, 1005), (126, 970), (120, 940), (90, 895), (57, 860), (57, 835), (105, 800), (111, 775), (105, 745), (136, 673), (140, 625), (172, 575), (178, 525), (170, 482), (151, 455), (140, 435), (100, 412), (97, 385), (109, 350), (110, 322), (145, 300), (195, 287), (245, 250), (290, 220), (330, 215), (370, 230), (410, 265), (450, 273)]),
    ('north_south', 8, [(495, 273), (490, 340), (477, 390), (479, 450), (482, 490), (480, 545), (491, 600), (491, 615), (491, 684.5), (491, 775), (491, 784), (487, 796), (484, 812), (477, 852), (481, 895), (480, 926)]),
    ('west_east', 8, [(136, 673), (190, 672), (230, 672), (285, 683), (321, 687), (351, 684), (385, 684.5), (410, 684.5), (491, 684.5), (555, 684.5), (568, 684.5), (618, 681), (680, 680), (750, 672), (836, 667)]), ('beach_bridge', 10, [(836, 667), (864, 666), (900, 660), (940, 664), (962, 665)]),
    ('beach_road', 8, [(962, 450), (950, 480), (940, 525), (937, 575), (950, 615), (957, 640), (962, 665), (962, 690), (957, 740), (952, 790), (965, 838)]),
    ('fort_road', 8, [(495, 273), (488, 254), (451, 248), (425, 243), (421, 235), (429, 228), (459, 229), (469, 221), (462, 213), (435, 210), (428, 202), (435, 194), (474, 195), (489, 186), (480, 178), (455, 176), (448, 168), (457, 160), (495, 163), (504, 155), (497, 147), (473, 145), (468, 138), (477, 130), (496, 126), (516, 116)]),
    ('old_city_north', 8, [(351, 684), (355, 630), (377, 572), (420, 535), (450, 522), (481, 518), (520, 527), (555, 537), (590, 572), (613, 615), (618, 681)]), ('old_city_south', 8, [(618, 681), (612, 720), (595, 760), (535, 797), (484, 812), (450, 810), (420, 795), (385, 772), (362, 775), (350, 730), (351, 684)]),
    ('industry_north', 8, [(552, 788), (564, 817), (605, 834), (665, 842), (710, 851), (764, 838), (815, 830)]), ('industry_west', 8, [(695, 849), (680, 880), (668, 904), (645, 940), (643, 983), (681, 1012), (695, 1040), (690, 1087)]),
    ('farm_north', 6, [(178, 525), (230, 515), (285, 522), (336, 536), (377, 572)]), ('farm_south', 6, [(250, 677), (235, 706), (242, 744), (258, 774), (262, 822), (298, 808), (328, 776), (354, 753)]), ('port_road', 8, [(170, 482), (141, 493), (137, 542), (114, 584), (115, 607), (140, 625)]),
    ('city_1', 8, [(616, 603), (667, 601), (718, 588), (762, 606), (800, 614), (837, 600)]), ('city_2', 8, [(667, 601), (660, 636), (662, 686), (682, 738), (668, 792), (665, 842)]), ('city_5', 8, [(668, 792), (720, 812), (778, 811), (820, 797)]), ('city_6', 8, [(612, 726), (646, 734), (682, 738)]),
    ('industry_1', 8, [(668, 904), (696, 917), (740, 912), (798, 898), (870, 905)]), ('industry_2', 8, [(740, 912), (751, 960), (732, 1005), (742, 1060)]), ('south_bridge', 10, [(471, 1115), (475, 1160), (469, 1210), (466, 1236), (452, 1256), (445, 1280), (452, 1303), (478, 1309), (507, 1315), (535, 1308), (562, 1325), (595, 1336), (622, 1348), (645, 1357), (685, 1357), (702, 1365), (735, 1380), (765, 1392), (800, 1400), (832, 1392)]),
    ('runway', 48, [(308, 1039), (488, 1039), (668, 1039)]), ('taxiway', 16, [(400, 1039), (402, 1008), (420, 1002), (560, 1002), (572, 1010), (574, 1039)])]
# Keep the passenger approach separate from the airside taxi lanes.
ROADS += [
    ('terminal_access', 8, [(480, 926), (490, 926), (507, 947), (540, 950), (560, 944)]),
    ('taxiway_west', 15, [(328,1039), (329,1011), (340,1002), (420,1002)]),
    ('taxiway_east', 15, [(560,1002), (627,1002), (640,1012), (641,1039)]),
    ('taxiway_mid', 15, [(480,1039), (480,1002), (480,987)]),
    ('taxiway_cargo', 14, [(372,1002), (372,979)]),
    ('taxiway_service', 14, [(603,1002), (603,977)])]
ROUND = [((491, 684.5), 16), ((491, 636), 12), ((481, 518), 13), ((495, 273), 15), ((836, 667), 18), ((471, 1115), 17), ((136, 673), 17), ((351, 684), 15), ((618, 681), 15), ((484, 812), 13), ((480, 926), 15), ((962, 665), 12)]
SEA_RIVERS = [(9, [(118, 790), (145, 820), (180, 835), (180, 852), (155, 880), (200, 905), (222, 930), (215, 947), (175, 970), (185, 995), (152, 1025), (137, 1080), (134, 1095)]), (9, [(365, 812), (335, 825), (300, 840), (260, 870), (275, 910), (245, 937), (215, 947)]), (7, [(400, 870), (370, 890), (355, 920), (310, 940), (310, 985), (300, 1005), (275, 1050), (272, 1073), (299, 1087), (326, 1091)])]
STREAMS = [(7, [(622, 92), (636, 105), (640, 135), (644, 151), (644, 164), (634, 182), (637, 198), (632, 215), (624, 226), (621, 240), (627, 270), (632, 292)]), (6, [(240, 357), (247, 376), (281, 389), (278, 396), (251, 406), (255, 416), (283, 421), (308, 427), (343, 422), (364, 428), (378, 445), (353, 466), (351, 479), (379, 489)]), (12, [(688, 445), (682, 467), (671, 486), (656, 492), (650, 503), (621, 521), (617, 535), (615, 547), (607, 551), (602, 565), (594, 571)])]
TALL = ([0, .13, .22, .31, .40, .50, .60, .72, .83, 1], [-.5, 0, 3, 8, 16, 29, 46, 76, 114, 170])   # grey of the height picture and its metres
GROUND = 13.0*SCALE   # height of the cricket ground
LILIES = [(120, 850, 40, 17), (142, 915, 27, 14), (240, 975, 48, 19), (245, 1033, 30, 12), (355, 822, 24, 11), (350, 855, 24, 9), (285, 890, 20, 12), (160, 965, 14, 11), (300, 945, 20, 9)]
VILLAGES = [(250, 513, 26, 'village'), (160, 578, 14, 'village'), (312, 600, 32, 'village'), (232, 708, 30, 'village'), (236, 798, 26, 'village'), (555, 332, 24, 'lake'), (822, 325, 24, 'lake'), (765, 470, 24, 'village'), (826, 492, 16, 'lake'), (516, 520, 26, 'village'), (600, 822, 24, 'village'), (875, 372, 10, 'lake'), (340, 1137, 26, 'village'), (432, 1262, 14, 'beach'), (462, 1262, 10, 'beach'), (555, 1307, 18, 'beach'), (930, 540, 12, 'beach'), (947, 700, 14, 'beach'), (944, 790, 10, 'beach')]
SURFACES = ['grass', 'sand', 'jungle', 'mud', 'rock', 'moss', 'gravel', 'soil', 'asphalt', 'concrete', 'paving', 'stone', 'ripe', 'green', 'tea', 'lily']; S = {n: i for i, n in enumerate(SURFACES)}

# ---------- land and water
r, g, b = (sample(pic[..., i]) for i in range(3)); blue = (b-r > 38) & (b > 80)
open_sea = blur(blue.astype(float), 60) > .55
for name, w, p in ROADS:   # bridges and boats are not land
    if 'bridge' in name: q = world(p); [blue.__ior__((np.hypot(gx-x, gz-z) < 26) & open_sea) for x, z in curve(p, 12)]
blue |= inside([(0, 440), (62, 440), (98, 470), (97, 520), (92, 600), (84, 690), (0, 690)]) | inside([(868, 330), (930, 330), (930, 510), (850, 510), (846, 470), (870, 440)]) & (PX > 876)
port = inside(AREAS['port']); blue &= ~port
sea = flood(blur(blue.astype(float), 9) > .5, [(0, 0), (NZ-1, 0), (0, NX-1), (NZ-1, NX-1)]); sea = blur(sea.astype(float), 14) > .5; land = ~sea; keep = np.zeros_like(land)
for p in ((491, 684), (960, 600), (450, 1290), (560, 1318), (665, 1360), (840, 1410)): keep |= flood(land, [cell(*p)])
land = keep; d = np.where(land, far_from(~land), -far_from(land)); lake = flood(blur(blue.astype(float), 6) > .5, [cell(700, 350)])
dam_axis = (PZ-436-(PX-638)*16/99)*METRES_PER_PIXEL
lake = (blur(lake.astype(float), 7) > .5) & (dam_axis < -7)
to_lake = far_from(lake)

# ---------- height
area = {n: inside(p) for n, p in AREAS.items()}; old = np.hypot(PX-OLD[0], PZ-OLD[1]) < OLD[2]; built = old | area['city'] | area['industry'] | area['airport'] | area['port'] | area['farms']; grey = (np.abs(r-g) < 22) & (np.abs(g-b) < 34) & (r < 185) & land & ~built & ~lake
stony = blur(grey.astype(float), 18); rough = noise(90, 1)+.5*noise(40, 2)
relief = ROOT/'concept/map/height.png'   # the depth of the map picture as grey: black sea, white the highest top
grey_h = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(relief), '-f', 'rawvideo', '-pix_fmt', 'gray16le', '-'], capture_output=True, check=True).stdout, '<u2').reshape(1536, 1024).astype(np.float32)/65535
G = blur(sample(np.repeat(grey_h[..., None], 1, 2)[..., 0]), 11)
h = np.interp(G, *TALL); h = h+rough*np.clip(h*.12, .8, 5)+noise(110, 8)*np.clip(h*.5, 0, 3.5); ridge = lambda m, n: 1-2*np.abs(noise(m, n)); h = h+(ridge(75, 9)*.17+ridge(32, 10)*.10+noise(16, 4)*.035)*np.clip(h-22, 0, 90)   # small hollows and humps the picture is too coarse for
# Break the northern skyline into spurs separated by saddles. The painted
# stream is almost black, so reconstruct the watershed before cutting its bed.
def hill(x, z, rx, rz, lean=0):
    return np.exp(-(((PX-x+lean*(PZ-z))/rx)**2+((PZ-z)/rz)**2))

def channel(points):
    line = np.zeros_like(land)
    for x, z in curve(points, 2):
        line[round((z-Z0)/STEP), round((x-X0)/STEP)] = True
    return far_from(line)

crags = step(303, 182, PZ)*step(9, 70, d)
spurs = (30*hill(375, 98, 19, 54, .52)+37*hill(399, 138, 39, 16, .6)
         +23*hill(643, 41, 13, 39, .4)-30*hill(656, 49, 9, 41, -.24)
         +39*hill(552, 211, 25, 57, .56)+20*hill(321, 233, 54, 19)
         +22*hill(710, 126, 25, 52, -.36)+26*hill(572, 62, 17, 40, -.4))
h += crags*(spurs+9*ridge(21, 90)+4*ridge(10, 91)+15*stony)
falls = channel(STREAMS[0][1])
def cascade(z):
    return LAKE+SCALE*(.04*np.maximum(286-z, 0)+35*step(150, 144, z)+29*step(213, 207, z)+13*step(280, 276, z))

# The channel descends in steps, but the two cliffs belong to different
# ridge systems. Offset their shelves and let the intervening saddles show.
fracture = 9*ridge(16, 97)+4*noise(9, 93)
ravine = (55*hill(609, 113, 46, 59, -.46)+73*hill(680, 103, 39, 68, -.3)
          +39*hill(593, 193, 50, 28, .6)+42*hill(666, 185, 37, 25, -.65)
          +22*hill(657, 236, 45, 23, .6)+24*hill(614, 247, 34, 17))
ravine += (fracture+10*ridge(32, 94))*step(25, 72, ravine)
h = np.maximum(h, ravine)
# Keep a narrow lip above each pool without copying the steps up the cliffs.
h += np.maximum(0, LAKE+(cascade(PZ)-LAKE)/SCALE+4-h)*step(68, 12, falls)*step(299, 263, PZ)
pools = [(150, 169, 42), (213, 233, 38), (280, 291, 32)]
def flat(where, level, metres):   # flat ground that runs out into the land around it
    global h
    t = step(metres, 0, far_from(where)); h = h*(1-t)+level*t
# The reserve descends from the western bluffs into a winding valley.
# Use a smooth margin so its outline never becomes a polygonal escarpment.
forest = blur(area['jungle'].astype(float), 53)
stream = channel(STREAMS[1][1])
def brook(z):
    return SCALE*(1.7+12*step(498, 344, z))

foothills = (21*hill(162, 347, 63, 73)+16*hill(318, 334, 90, 47, .5)
             +16*hill(206, 438, 45, 54, -.6)+14*hill(425, 401, 38, 72, .4)
             +11*hill(314, 462, 34, 35)+5*noise(42, 83)+3*ridge(29, 84))
h += forest*np.maximum(0, foothills+5)
banks = step(98+12*rough, 9, stream)
h += banks*(brook(PZ)/SCALE+.155*stream-h)
# Rice plots follow the rising ground east of the quay. The integer
# part is the terrace, the fraction gives the bank along its lower edge.
fields = step(.04, .93, blur(area['farms'].astype(float), 40))
contour = (PX-130+.18*(PZ-675)+9*np.sin(PZ/31)+6*noise(66, 53))/34
course = (PZ-512-.11*(PX-210)+4*np.sin(PX/33)+4*noise(41, 54))/26
bench = 1.85*(np.floor(contour)+step(.76, 1, contour%1))
borders = np.minimum(np.abs(contour-np.rint(contour))*102, np.abs(course-np.rint(course))*78)
bund = step(8, 1, borders)
h += fields*(1.0+.16*contour+bench+.87*bund-h)
hamlet = np.zeros_like(h)
for x, z, radius, style in VILLAGES:
    if style == 'village' and x < 350 and z < 815:
        hamlet += hill(x, z, radius*1.18, radius)
h += 3.8*hamlet
# Round shoulders under the two skylines. Keep the city wall low and
# let the main streets climb from the hand-built central neighbourhood.
radius = np.hypot(PX-487, PZ-683)
town = step(158, 109, radius)
crest = (4+8*hill(490, 677, 121, 125)+13*hill(505, 588, 63, 54)
         +8*hill(451, 573, 47, 46)+9*hill(448, 743, 49, 50))
h += town*(crest-h)
city = blur(area['city'].astype(float), 48)
h += city*(5+17*hill(733, 584, 87, 91)+10*hill(712, 743, 110, 92)-h)
works = step(.04, .94, blur(area['industry'].astype(float), 53))
grade = PZ+8*np.sin((PX-717)/33)+4*rough
h += works*(4+4*step(996, 974, grade)+5*step(914, 892, grade)-h)

# Blue-green patches identify side channels and shallow flooded meadows.
# Broaden the dark banks into hummocks and keep the deep channels connected.
marsh = step(.03, .82, blur(area['wetland'].astype(float), 45))
inlet = blur(((b > r+17) & (g > r+14) & (b > 60)).astype(float), 7)
ripple = noise(13, 31)+.6*noise(29, 32)
# Low silt islands separate the main channel from shallow lily ponds.
# Keep the larger ponds to the outside of the bends in the painted map.
pond = np.maximum.reduce([hill(x,z,w,d_,lean) for x,z,w,d_,lean in
    [(140,857,23,15,-.35),(213,875,17,11,.4),(259,916,23,15,.35),
     (244,982,21,17,-.6),(161,948,14,12,.45),(285,845,20,10,.4)]])
shoal = -.85+1.12*ripple
shoal += 2.6*blur(((g > r+21) & (b < 62)).astype(float), 11)
shoal -= 2.5*step(.28,.90,inlet)
shoal += step(.16,.64,pond)*(SEA-.64+.32*ripple-shoal)
h += marsh*(shoal-h)
h = blur(h, 6)
flat(area['airport'], 1., 122)
flat(area['port'], -.4, 70)
flat(np.hypot(PX-748, PZ-742)*METRES_PER_PIXEL < 122, 13.0, 82)
from_block = np.hypot(np.maximum(np.abs(gx)-BLOCK, 0), np.maximum(np.abs(gz)-BLOCK, 0))
h *= step(0, 125, from_block)
fort = np.hypot(PX-535, PZ-107)*METRES_PER_PIXEL; rim = (fort-46*hill(491, 85, 25, 16)-72*hill(572, 66, 20, 31, .55)
       -37*hill(556, 150, 17, 24)-28*hill(583, 119, 19, 22)+17*noise(27, 11))
t = step(132, 190, rim)*step(130, 156, fort)
h = h*t+106*(1-t)
# Give the hairpins a continuous shoulder up to the gate.
approach = channel(next(points for name, _, points in ROADS if name == 'fort_road'))
ramp = 22+84*step(277, 134, PZ)
h += (ramp-h)*step(125, 24, approach)*step(282, 247, PZ)*step(125, 155, fort)
# Stone points rise above shallow sand coves. Each small island has a
# separate crest, offset towards the cliffs in the reference.
sandbar = (PX > 902) & (PZ > 407) & (PZ < 889) & (PX > 923-16*step(465, 528, PZ))
dune = (3.6+1.7*np.sin(PZ/26)+1.5*rough)*step(0, 76, d)
h = np.where(sandbar, 1.5+dune, h)
islets = (23*hill(400, 1307, 47, 27, .65)+14*hill(463, 1260, 38, 31)
          +15*hill(559, 1312, 42, 26)+21*hill(656, 1382, 42, 28)
          +33*hill(852, 1400, 54, 40)+13*hill(873, 1431, 29, 24))
h += step(1210, 1235, PZ)*(2+islets+2*rough-h)
h += (1-step(20, 88, np.hypot(PX-857, PZ-1385)*METRES_PER_PIXEL))*(34-h)
cliff = step(.07, .39, stony)*~sandbar
coast = step(0, 1, d/(80-62*cliff))
h += step(773, 856, PZ)*step(151, 28, d)*cliff*(8+5*ridge(19, 64))
# A beach runs down into the water in one gentle slope. Distances to a mask go in steps of a square, so smooth them first.
beach = d+(blur(d, 9)-d)*step(70, 30, np.abs(d))
strand = SEA+.06*np.minimum(beach, 16)
h = np.where(beach > 0, strand+(h-strand)*coast, SEA+np.maximum(beach*.066, -14))
h = np.where(port, np.maximum(h, -.4), h)
# The reservoir widens into the side bays of the reference. Bring its
# wooded headlands up from the water without a uniform raised rim.
below_dam = channel(STREAMS[2][1])
shoulders = (34*hill(568, 426, 25, 39, .5)+24*hill(611, 465, 21, 27, -.32)
             +12*hill(609, 308, 50, 18)+15*hill(697, 260, 39, 20)
             +12*hill(783, 397, 24, 25)+13*hill(789, 319, 24, 16))
h += shoulders*step(0, 45, to_lake)*(1+.23*ridge(25, 24))
shore = step(185, 65, to_lake)*step(480, 445, PZ)*step(0, 46, d)
bank = LAKE+.35+to_lake*(.047+.026*rough+.05*stony)
h += np.maximum(bank-h, 0)*shore
# The runtime fixes both water levels. Scale coastal depths about sea
# level so the shallows stay submerged, and the reservoir about its lake.
datum = LAKE*shore + SEA*step(0, SEA, h)
h = datum+(h-datum)*SCALE
h[port] = -.4
h[area['airport']] = 1.
h = np.where(lake, LAKE-.25-np.minimum(far_from(~lake)*.13, 10), h)

def outflow(z):
    return 3.4-4.1*step(445, 574, z)

# A notch across the downstream face exposes the dam foot. The deeper
# winding channel, not a straight groove, determines the valley floor.
valley = step(94+12*np.clip(rough, -2, 2), 12, below_dam)*step(-5, 12, dam_axis)
h += valley*(outflow(PZ)+.11*below_dam-h)
pool_weight = np.zeros_like(h)
for x, y, a, c in LILIES:
    hollow = np.hypot((PX-x)/a, (PZ-y)/c)+.24*ripple
    h += step(1.22, .48, hollow)*(np.minimum(h, SEA-.38+.32*ripple)-h)
    pool_weight = np.maximum(pool_weight,step(1.05,.49,hollow))
# Keep the north approach gentle enough for a level shop floor across
# the full street frontage. Fade back into the hill outside the rows.
north_rows = step(-100, -150, gz)*step(-510, -380, gz)*step(270, 105, abs(gx-28))
h += north_rows*np.minimum(.045*np.maximum(-gz-BLOCK, 0)-h, 0)
block = (np.abs(gx) <= BLOCK) & (np.abs(gz) <= BLOCK); h[block] = 0
# ---------- mountains: sharp ridges, gullies that run downhill and rock benches
def ridged(metres, seed, octaves=4):   # 0 to 1, thin crests with finer crests on them
    total = 0; weight = 1; amount = 1; most = 0
    for o in range(octaves):
        n = (1-np.abs(noise(metres/2.1**o, seed+o)))**2*weight
        total = total+n*amount; most += amount; amount *= .52; weight = np.clip(n*1.7, 0, 1)
    return total/most
# Steep hills are pushed in and out sideways: on a wall, raising or lowering the ground shows nothing.
wild = step(14, 40, h)*step(-4, 22, d)*(1-area['city'])*(1-area['industry'])*(1-area['airport'])*(1-area['port'])*(1-area['farms'])
wild *= step(140, 165, np.hypot(PX-535, PZ-107)*METRES_PER_PIXEL)
# Streams and the lake lie where they were carved for: reshaped ground beside them leaves the water in the air.
dry = step(18, 60, np.minimum(falls, stream))*step(12, 45, to_lake)
wild *= dry
side_x = (24*noise(62, 141)+13*noise(29, 142)+7*noise(14, 143))*wild/STEP
side_z = (24*noise(62, 144)+13*noise(29, 145)+7*noise(14, 146))*wild/STEP
row, col = np.indices(h.shape); rows = np.clip(row+side_z, 0, h.shape[0]-1.001); cols = np.clip(col+side_x, 0, h.shape[1]-1.001)
r0, c0 = rows.astype(int), cols.astype(int); rf, cf = rows-r0, cols-c0
h = (h[r0, c0]*(1-cf)+h[r0, c0+1]*cf)*(1-rf)+(h[r0+1, c0]*(1-cf)+h[r0+1, c0+1]*cf)*rf
h = h+wild*(26*(ridged(85, 150)-.5)+7*(ridged(38, 160, 2)-.45))
# Round tops become mountains: from each summit, sharp ribs run down with deep gullies between them.
tops = []
for k in np.argsort(np.where(wild > .5, h, -1e9), axis=None)[::-1]:
    j, i = np.unravel_index(k, h.shape)
    if wild[j, i] <= .5 or h[j, i] < 34: break
    if all(np.hypot(gx[j, i]-x, gz[j, i]-z) > 190 for x, z in tops): tops.append((gx[j, i], gz[j, i]))
bend = 1.1*noise(64, 163)+.5*noise(27, 164); cut = np.zeros_like(h); wide_ = np.full(h.shape, 1e9)
for k, (x, z) in enumerate(tops):
    r = np.hypot(gx-x, gz-z); near_ = r < np.minimum(wide_, 185); spin = np.arctan2(gx-x, gz-z)+bend+k
    rib_ = (1.08-np.sqrt(np.sin((4+k % 2)*spin)**2+.08)); fine_ = (1.1-np.sqrt(np.sin(9*spin+.009*r)**2+.1))**1.4
    shape = step(6, 45, r)*step(185, 110, r)*(28*(rib_-.45)+7*(fine_-.3))
    cut = np.where(near_, shape, cut); wide_ = np.where(near_, r, wide_)
h = h+wild*cut*step(8, 30, h)
bench_w = 19+4*noise(90, 165); at_w = (h+9*noise(50, 166))/bench_w
h = h+wild*np.clip(.45+.5*noise(44, 167), 0, .8)*((np.floor(at_w)+step(.3, .72, at_w % 1))*bench_w-9*noise(50, 166)-h)
# The sea face of the fort hill: from the walls down to the water in rock benches, with ribs that
# run out into the sea and deep gullies between them. The court and the southern road stay as they were.
fort_x, fort_z = 90., -1157.
out = np.hypot(gx-fort_x, gz-fort_z); turn = np.arctan2(gx-fort_x, fort_z-gz)   # 0 faces north, to the sea
face = step(2.0, 1.35, np.abs(turn))*step(135, 148, out)*step(330, 285, out)*dry
warp = 1.3*noise(75, 171)+.55*noise(31, 172)
rib = (1.06-np.sqrt(np.sin(4.5*turn+warp)**2+.06))**1.2
rib2 = (1.1-np.sqrt(np.sin(9*turn+1.5*warp+.006*out)**2+.1))**1.4
reach = out-36*(rib-.36)-11*(rib2-.3)-9*noise(34, 173)
down = np.clip((reach-146)/92, 0, 1)
top = 70.5+9*(ridged(48, 175, 3)-.45)*step(150, 175, out)
wall = -5+(top+5)*(1-down**.9)+10*(ridged(36, 180)-.42)*step(.04, .2, down)*step(1., .75, down)
bench = 15+4*noise(95, 190); at = (wall+8*noise(52, 191))/bench
wall = wall+np.clip(.62+.5*noise(46, 192), .1, .9)*((np.floor(at)+step(.3, .72, at % 1))*bench-8*noise(52, 191)-wall)
h = h+face*(np.where(down < .995, np.maximum(wall, -6), h)-h)
lifted = (face > .2) | (wild > .2)   # hills reshaped here: their ribs may stand where the beach or the sea was
# Weather the crests and notches round: no spikes on the skyline.
soft = np.clip(blur(lifted.astype(float), 14)*1.4, 0, 1)*step(3, 16, h)
h = h+soft*(blur(h, 9)-h)

def height(x, z, a=None):   # the drawn triangles, so nothing floats or sinks
    a = h if a is None else a; u, v = np.clip((np.asarray(x)-X0)/STEP, 0, NX-1.001), np.clip((np.asarray(z)-Z0)/STEP, 0, NZ-1.001); i, j = u.astype(int), v.astype(int); u, v = u-i, v-j; p, q, s, t = a[j, i], a[j, i+1], a[j+1, i], a[j+1, i+1]
    return np.where(u+v < 1, p+(q-p)*u+(s-p)*v, t+(s-t)*(1-u)+(q-t)*(1-v))
def smooth(y, k):
    w = np.exp(-.5*(np.arange(-3*k, 3*k+1)/k)**2); w /= w.sum(); return np.convolve(np.pad(y, 3*k, 'edge'), w, 'valid')

# ---------- roads: smooth in height, pinned where they meet, on bridges over deep water
from network import plan,tie,outline
paths = plan(ROADS,curve)
roads, laid = [], []
for name, wide, points in ROADS:
    p = paths[name]
    y = height(p[:, 0], p[:, 1]); wet = y < SEA+.6; y = np.maximum(y, SEA+2.4); y[(np.abs(p[:, 0]) <= BLOCK) & (np.abs(p[:, 1]) <= BLOCK)] = 0
    if name == 'runway' or name.startswith('taxiway'): y[:] = 1.15
    pin = np.zeros(len(p), bool); goal = np.zeros(len(p))
    for q, qy in laid:   # every place close to an earlier road takes its height
        far = np.hypot(p[:, None, 0]-q[None, :, 0], p[:, None, 1]-q[None, :, 1]); n = far.argmin(1); hit = far.min(1) < 8; pin |= hit; goal[hit] = qy[n[hit]]
    on_block = (np.abs(p[:, 0]) <= BLOCK+6) & (np.abs(p[:, 1]) <= BLOCK+6); pin |= on_block; goal[on_block] = 0; span = wet.copy()
    if name == 'ring': k = 21; pad = 90; y = np.tile(smooth(np.concatenate([y[-pad:], y, y[:pad]]), k)[pad:-pad], 1); y[-1] = y[0] = (y[0]+y[-2]+y[1])/3
    else:
        y = smooth(y, 15 if name != 'fort_road' else 18)
    for _ in range(800):   # no steeper than one in nine, then back to the pins
        y[pin] = goal[pin]; m = .11*np.linalg.norm(p[1]-p[0]); up = np.diff(y); e = np.clip(np.abs(up)-m, 0, None)*np.sign(up)*.5; y[:-1] += e; y[1:] -= e; y[1:-1] = .25*y[:-2]+.5*y[1:-1]+.25*y[2:]
    y[pin] = goal[pin]; y = np.where(on_block, 0, y)
    if span.any():   # the deck rises in the middle
        i = np.flatnonzero(span); cut = np.split(i, np.flatnonzero(np.diff(i) > 1)+1)
        for c in cut:
            if len(c) < 5: span[c] = False; continue
            t = np.linspace(0, 1, len(c)); y[c] += 5*np.sin(math.pi*t)*min(1, len(c)/45)
    if name == 'fort_road':
        run = np.r_[0., np.linalg.norm(np.diff(p, axis=0), axis=1).cumsum()]
        gate = np.flatnonzero(np.hypot(p[:, 0]-world((535, 107))[0], p[:, 1]-world((535, 107))[1]) < 145)[0]
        y = y[0]+(106*SCALE-y[0])*step(12, run[gate], run)
    if name == 'ring':
        cross = np.hypot(p[:, 0]-world((624, 262))[0], p[:, 1]-world((624, 262))[1])
        span |= cross < 25
        y = np.maximum(y, LAKE+20*SCALE-.085*np.maximum(cross-25, 0))
        y[-1] = y[0]
    # Limit the final deck, including bridge crowns. Propagate a high
    # point's minimum approach height in both directions along the curve.
    run = np.r_[0., np.linalg.norm(np.diff(p, axis=0), axis=1).cumsum()]
    rise = run*.116
    y = np.maximum(np.maximum.accumulate(y+rise)-rise, np.maximum.accumulate((y-rise)[::-1])[::-1]+rise)
    laid.append((p, y)); roads.append(dict(name=name, wide=wide, p=p, y=y, bridge=span, block=(np.abs(p[:, 0]) < BLOCK-.5) & (np.abs(p[:, 1]) < BLOCK-.5)))
# Match the circular deck at every entry. Transition out over the approach,
# keeping the same connected centre lines for routing.
for centre, radius in ROUND:
    origin = world(centre)
    distances = [np.linalg.norm(p-origin, axis=1) for p, y in laid]
    closest = np.argmin([q.min() for q in distances])
    deck = laid[closest][1][distances[closest].argmin()]
    for (_, y), distance in zip(laid, distances):
        y += (deck-y)*step(radius+48, radius+1, distance)
# A road beside the lake lies above the water, or it pulls the shore down
# and the lake ends in the air. Behind the dam the valley stays low.
for p, y in laid:
    i, j = np.clip(((p[:, 0]-X0)/STEP).astype(int), 0, NX-1), np.clip(((p[:, 1]-Z0)/STEP).astype(int), 0, NZ-1)
    beside = (to_lake[j, i] < 60) & (dam_axis[j, i] < -20)
    y[beside] = np.maximum(y[beside], LAKE+.8)
# Roundabout transitions can themselves steepen a short approach.
for p, y in laid:
    rise = .116*np.r_[0., np.linalg.norm(np.diff(p, axis=0), axis=1).cumsum()]
    y[:] = np.maximum(np.maximum.accumulate(y+rise)-rise, np.maximum.accumulate((y-rise)[::-1])[::-1]+rise)
junctions = tie(roads, ROUND)
# Round the change in grade at each bridge abutment. The first and
# last samples belong to both the approach and the bridge deck.
for road in roads:
    y,span = road['y'],road['bridge']
    ends = np.flatnonzero(np.diff(span))
    if not len(ends): continue
    knots = np.unique(np.concatenate([np.arange(i-3,i+5) for i in ends]))
    assert min(knots)>0 and max(knots)<len(y)-1
    for _ in range(10):
        y[knots] = (y[knots-1]+2*y[knots]+y[knots+1])*.25
near = np.full((NZ, NX), 1e9); level = np.zeros((NZ, NX)); any_road = np.full((NZ, NX), 1e9)
for q in roads:
    for (x, z), y, br in zip(q['p'], q['y'], q['bridge']):
        R = int(70/STEP); i0, i1, j0, j1 = int((x-X0)/STEP)-R, int((x-X0)/STEP)+R+2, int((z-Z0)/STEP)-R, int((z-Z0)/STEP)+R+2; c = np.s_[max(j0, 0):j1, max(i0, 0):i1]; far = np.maximum(np.hypot(gx[c]-x, gz[c]-z)-q['wide']/2, 0); any_road[c] = np.minimum(any_road[c], far)
        if not br:
            # Choose the closest centreline sample even within the deck.
            offset = np.hypot(gx[c]-x, gz[c]-z)-q['wide']/2
            hit = offset < near[c]
            near[c] = np.minimum(near[c], offset)
            level[c][hit] = y
near = np.maximum(near, 0)
for node in junctions:
    x,z = node['pos']
    dist = np.hypot(gx-x,gz-z)
    radius = max(10,node['radius'])
    area_dist = np.maximum(0,dist-radius)
    level[dist<radius+3] = node['y']
    near = np.minimum(near,area_dist)
    any_road = np.minimum(any_road,area_dist)
for (x, y), rad in ROUND:   # flat ground under every roundabout
    wx, wz = world((x, y)); far = np.maximum(np.hypot(gx-wx, gz-wz)-rad, 0); lv = min(((np.hypot(p[:, 0]-wx, p[:, 1]-wz).min(), v[np.hypot(p[:, 0]-wx, p[:, 1]-wz).argmin()]) for p, v in laid))[1]; hit = far < near; near = np.where(hit, far, near); level = np.where(hit, lv, level); any_road = np.minimum(any_road, far)
w = step(8, 40, near); h = np.where(near < 60, (level-.35)*(1-w)+h*w, h); h[block] = 0
# Blend the earth between neighbouring bends. A nearest-road assignment
# alone leaves a vertical seam half-way between upper and lower hairpins.
shoulder = (step(126, 143, fort)*step(4, 13, near)*step(62, 34, near)*step(96, 45, approach))
crop = np.s_[cell(350, 45)[0]:cell(595, 320)[0],cell(350, 45)[1]:cell(595, 320)[1]]
for _ in range(24):
    bank = h[crop]
    average = sum(np.roll(bank, direction, axis) for axis in (0,1) for direction in (-1,1))/4
    bank += shoulder[crop]*(average-bank)
# ---------- rivers
def carve(points, wide, deep, floor=None, profile=None):
    global h
    p = curve(points, 5); y = height(p[:, 0], p[:, 1]); y = np.minimum.accumulate(smooth(y, 3)) if floor is None else np.full(len(p), floor)
    if profile:
        y = profile((p[:, 1]+20)/METRES_PER_PIXEL+684.5)+.45
    for (x, z), v in zip(p, y):
        i, j = int((x-X0)/STEP), int((z-Z0)/STEP); R = int(30/STEP); c = np.s_[max(j-R, 0):j+R+2, max(i-R, 0):i+R+2]; far = np.hypot(gx[c]-x, gz[c]-z); t = step(wide*.5+9, wide*.5-2, far)*(near[c] > 5)
        if profile:
            bed = profile(PZ[c])-deep
            h[c] += t*(bed-h[c])
        else:
            h[c] = np.minimum(h[c], h[c]*(1-t)+(v-deep)*t)
    return p, y
rivers = []
for width, points in SEA_RIVERS:
    carve(points, width*2, 1.6, SEA)
for (w, p), profile in zip(STREAMS, (cascade, brook, outflow), strict=True):
    q, y = carve(p, w*2, 1.4, profile=profile)
    if profile is not cascade:
        rivers.append(dict(wide=w*2+5, p=q, y=y-.45, spill=profile is outflow))
        continue
    # Share endpoints of adjacent water strips. The pool widens only
    # below its drop, so there are no overlapping water surfaces.
    z = (q[:, 1]+20)/METRES_PER_PIXEL+684.5
    widths = np.full(len(z)-1, 14)
    for lip,foot in [(144,150),(207,213),(276,280)]:
        widths[(z[:-1]>=lip-4)&(z[:-1]<foot)] = 10
    for lo, hi, width in pools:
        t = np.clip((z[:-1]-lo)/(hi-lo),0,1)
        widths = np.maximum(widths,np.where((t>0)&(t<1),
                            14+2*np.rint((width-14)*np.sqrt(t*(1-t))),0).astype(int))
        t = np.clip((PZ-lo)/(hi-lo),0,1)
        radius = 6+(width-14)*np.sqrt(t*(1-t))
        pool = step(lo-2,lo+1,PZ)*step(hi+3,hi,PZ)*step(radius+4,radius-3,falls)
        h += pool*(cascade(PZ)-2.5-h)
    cuts = np.r_[0, np.flatnonzero(np.diff(widths))+1, len(widths)]
    for start, end in zip(cuts, cuts[1:]):
        rivers.append(dict(wide=int(widths[start]), p=q[start:end+1], y=y[start:end+1]-.45))
# Every stream gets banks: ground a little over the water beside it, so no edge ever hangs in the air.
bank = np.full(h.shape, np.inf); wet_bed = np.zeros(h.shape, bool); room = np.full(h.shape, np.inf)
for q in rivers:
    half = q['wide']/2
    for (ax, az), (bx, bz), ya, yb in zip(q['p'][:-1], q['p'][1:], q['y'][:-1], q['y'][1:]):
        for t in np.linspace(0, 1, max(2, int(np.hypot(bx-ax, bz-az)/2))):
            x, z, v = ax+(bx-ax)*t, az+(bz-az)*t, ya+(yb-ya)*t
            i, j = int((x-X0)/STEP), int((z-Z0)/STEP); R = int((half+30)/STEP)+1; c = np.s_[max(j-R, 0):j+R+1, max(i-R, 0):i+R+1]
            far = np.hypot(gx[c]-x, gz[c]-z); wet_bed[c] |= far < half-1.5
            lower = (far < half+26) & (far-half < room[c]); bank[c] = np.where(lower, v, bank[c]); room[c] = np.where(lower, far-half, room[c])
rise = bank+.5-np.maximum(room-8, 0)*.7
h = np.where(np.isfinite(bank) & ~wet_bed & ~lake & (near > 5), np.maximum(h, rise), h)
for _ in range(6):   # the ground never shows through a road
    for q in roads:
        t = np.gradient(q['p'], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; off = np.linspace(-1, 1, 5)*(q['wide']/2+.5); ok = ~q['bridge'] & ~q['block']
        for o in off:
            x, z = q['p'][ok, 0]-t[ok, 1]*o, q['p'][ok, 1]+t[ok, 0]*o; over = height(x, z)-(q['y'][ok]-.12)
            for a, c, e in zip(x[over > 0], z[over > 0], over[over > 0]):
                i, j = int((a-X0)/STEP), int((c-Z0)/STEP); s = h[j:j+2, i:i+2]; m = ~block[j:j+2, i:i+2]; s[m] -= e
# Water is drawn only across quads with four lake vertices. The outer
# vertices of those quads must reach the water surface after road and river
# carving, or the sheet ends in mid-air against a submerged bank.
lake_cover = blur(lake.astype(float), 14) > .06
lake_quads = lake_cover[:-1, :-1] & lake_cover[1:, :-1] & lake_cover[:-1, 1:] & lake_cover[1:, 1:]
rim_quads = lake_quads.copy()
rim_quads[1:] &= lake_quads[:-1]
rim_quads[:-1] &= lake_quads[1:]
rim_quads[:, 1:] &= lake_quads[:, :-1]
rim_quads[:, :-1] &= lake_quads[:, 1:]
rim_quads = lake_quads & ~rim_quads
lake_rim = np.zeros_like(lake)
lake_rim[:-1, :-1] |= rim_quads; lake_rim[1:, :-1] |= rim_quads
lake_rim[:-1, 1:] |= rim_quads; lake_rim[1:, 1:] |= rim_quads
lake_rim &= falls > 4  # the cascade begins inside the lake and its centre bed stays submerged
h[lake_rim] = np.maximum(h[lake_rim], LAKE+.35)
# A flat apron meets the runway at grade. Keep the narrow verge below
# the road mesh, leaving a continuous surface for the aircraft.
h[area['airport'] & (near > 9)] = 1.
h[block] = 0; slope = np.hypot(*np.gradient(h, STEP))

# ---------- surfaces
# Let the reserve break into fingers and glades before it meets the foothills.
# The broad fringe follows the painted greens, with isolated trees beyond it.
# Open clearings along the eastern curve and bays under the northern
# bluffs. Interior glades follow the stream and the two hill saddles.
glade = np.maximum.reduce([hill(x,z,a,b_,tilt) for x,z,a,b_,tilt in [
    (464,485,56,36,.6),(471,356,43,29,-.6),(404,280,46,29,.6),
    (224,283,35,42,-.7),(175,454,46,20,.2),(293,490,27,30,.7),
    (337,398,25,13,-.5),(207,365,18,24,.45),(384,332,30,16,.25)]])
canopy = forest+.37*noise(46,207)+.19*ripple+.1*(g>r+15)-.93*glade
reserve = (forest>.015)&(canopy>.51)&~built
s = np.full((NZ, NX), S['grass'], np.uint8)
s[reserve] = S['jungle']
pale = (r > 188) & (g > 160) & (b < 205) & (r-b > 28); s[(blur(pale.astype(float), 12) > .35) & (np.abs(d) < 95) & (PZ > 0) & ~built] = S['sand']; s[(d < 14) & (stony < .3) & ~area['wetland']] = S['sand']
s[area['wetland'] & (h < -1.9)] = S['mud']; s[(stony > .42) | (slope > .62)] = S['rock']; s[((stony > .25) & (stony <= .42) | (slope > .45) & (slope <= .62)) & (PZ < 480)] = S['moss']; s[(d < 0)] = S['sand']; s[(d < 6) & (stony > .3)] = S['rock']; s[lake] = S['mud']; s[area['tea'] & (slope < .5)] = S['tea']
# Cover follows exposure and drainage, with irregular bands instead of one
# map-wide rock patch. The shader softens these five-metre cell boundaries.
mountain = (h > 17) & (d > 25) & ~built & ~lake
smoothed = blur(h, 11)
rise_z, rise_x = np.gradient(smoothed, STEP)
curvature = (blur(h, 27)-smoothed)/12.0  # positive in sheltered hollows
flow = np.clip(curvature + .12*blur((slope > .42).astype(float), 22), -.6, .6)
exposure = np.clip(.55*rise_x-.35*rise_z-curvature, -.8, .8)
band = .72*noise(39, 125) + .24*noise(18, 126) + .18*np.sin(h*.16)
bare = slope*.85 + exposure*.38 - flow*.42 - band*.32
moist = flow*.8 - exposure*.45 + band*.28
s[mountain & (slope < .43) & (bare < .50)] = S['grass']
s[mountain & (slope < .72) & (bare > .42) & (bare < .82) & (band < .26)] = S['soil']
s[mountain & (slope > .27) & (bare > .68)] = S['gravel']
s[mountain & (slope < .69) & (moist > .20)] = S['moss']
s[mountain & (slope > .85)] = S['rock']
fort_ledges = (fort > 155) & (fort < 290) & (d > 23) & (approach > 22) & (slope < .48)
s[fort_ledges & (bare < .57)] = S['grass']
s[fort_ledges & (bare >= .57) & (band < .18)] = S['soil']
# Ground that now stands above the shore is rock and scrub, never beach.
risen = lifted & (h > 1.0) & np.isin(s, [S['sand'], S['mud']]) & ~lake
s[risen] = S['rock']; s[risen & (slope < .7) & (noise(26, 193) > 0)] = S['moss']; s[risen & (slope < .35)] = S['grass']
# Take crop colours from the reference averaged over each curved plot.
field = (fields > .46) & (hamlet < .64) & ~port
plot = (np.floor(contour)*100+np.floor(course)).astype(int)
yellow = (r > g-14) & (r > 140) & (b < 120)
for index in np.unique(plot[field]):
    cells = field & (plot == index)
    s[cells] = S['ripe'] if yellow[cells].mean() > .32 else S['green']
s[field & (bund > .46)] = S['grass']
s[(hamlet > .64) & ~port] = S['grass']
s[old] = S['paving']; s[area['city']] = np.where((g > r+12), S['grass'], S['concrete'])[area['city']]; s[area['industry']] = S['concrete']; s[area['port']] = S['concrete']
# Passenger stands, freight apron, maintenance hardstand and forecourt.
apron = inside([(343,952),(395,952),(412,959),(558,959),(580,940),(633,940),
                (633,991),(614,1005),(353,1005),(343,991)])
forecourt = inside([(397,936),(465,936),(485,943),(572,932),(579,955),(550,965),(414,963)])
s[apron | forecourt | inside([(504,890),(558,890),(558,912),(504,912)])] = S['concrete']
s[area['airport'] & (abs(PZ-1039)<10) & (PX>305) & (PX<671)] = S['asphalt']
s[area['wetland'] & (pool_weight>.42) & (h<SEA-.16)] = S['lily']
# The long beach has a narrow wooded spine between two strips of sand.
s[sandbar & (d > 17)] = S['grass']
s[sandbar & (d <= 17)] = S['sand']
s[(stream < 13)] = S['mud']; s[(below_dam < 19) & ~lake] = S['gravel']; s[(falls < 44) & ~lake] = np.where((slope > .5) | (falls < 18), S['rock'], S['moss'])[(falls < 44) & ~lake]; s[(fort < 110) & (ripple < -.18)] = S['moss']
court = np.hypot(PX-516, PZ-116)*METRES_PER_PIXEL
s[(court < 17) | ((fort < 86) & (ripple > .64))] = S['stone']; s[(near < 4) & (s != S['concrete']) & (s != S['paving'])] = S['gravel']

# ---------- buildings: kind, x, z, yaw (0 looks south), turned to the nearest road where that makes sense
kinds, houses, taken = [], [], np.zeros((NZ*2, NX*2), bool)
# Signed distance from the model origin to the foot of the stairs.
FRONT = {'red_temple': 12.765, 'round_dome': 11}
SIZE = dict(dome_hall=(26, 27, 20), red_temple=(26, 20.44, 32), round_dome=(22, 22, 16),
    shop_house=(5.4, 5.3, 8.2), haveli=(9.4, 7, 12), apartment=(9, 8, 14), sweet_shop=(7.2, 5.4, 4.2), garage=(8.8, 7, 5.6), village_house=(9.3, 5.7, 5.2), village_hut=(6.5, 4.2, 4.6), farm_barn=(11, 4.9, 6.4), lake_house=(9.4, 6.6, 7.4), beach_house=(10.1, 5.8, 8.6), beach_cafe=(9, 4.4, 5.5), hill_lodge=(10, 5.4, 8.2), watch_hut=(6.1, 3, 8.5), hideout=(9, 5, 6),
    tower_glass=(36, 22.5, 66), tower_round=(31.3, 19, 54), tower_flats=(23.5, 11.8, 39), office=(22.3, 9.3, 17), mall=markets.MALL, city_shops=(13, 5.6, 11), stadium=(20, 15.5, 17), factory=(24.2, 19, 11), blue_shed=(20, 9.3, 7.5), storage_tank=(9.3, 9.2, 10.8), chimney=(10, 10, 44), warehouse=(19.6, 8.9, 9), port_crane=(11.1, 13.7, 30), cargo_ship=(17.4, 80, 32.7), containers=(6, 5, 5),
    terminal=(26.7, 12.7, 14.5), hangar=(25.5, 21.7, 13), control_tower=(11.3, 10.9, 30), airliner=(23, 36, 11.6), small_plane=(9.1, 8, 3.7), fort_gate=(23.3, 13, 24), fort_tower=(10, 10, 17), fort_wall=(12, 2.6, 7), city_gate=(21, 12, 24), mahal=(18, 12, 24), step_tower=(11.3, 10.8, 27), dam=(24, 10.5, 22), lighthouse=(8, 8.5, 25), tile_house_a=(6, 6, 8), tile_house_b=(9, 8, 9), tile_house_low=(8, 6, 5), keeper_house=(9, 5.1, 5), plant_tower=(7.1, 7.4, 32),
    tower_spire=(28.1, 25.7, 95), tower_slant=(22, 17.1, 68), tower_fins=(20, 20, 55), tower_slab=(29.6, 17.6, 48), office_wing=(36.5, 15.5, 30), office_small=(12.7, 12.4, 15), civic_hall=(43.5, 24.1, 11), jet_bridge=(3.2, 15.2, 6), air_service=(15.2, 8.8, 8), air_cargo=(44.5, 17.2, 11), fort_wall_broken=(12, 2.7, 7), fort_ruin=(18, 5.9, 9),
    cricket_ground=(174, 174, .8), sea_wall=(6, .5, 1.2), city_wall=(12, 4.2, 8), city_wall_tower=(9, 9, 11), temple_tower=(24, 24, 34), tile_house_c=(10, 8.5, 12), plant_block=(36.4, 13.4, 28), pipe_yard=(12.4, 6.5, 6), grey_hall=(26.1, 11.1, 10), tug_boat=(4.9, 14, 10), fish_pier=(4.6, 16, 8))   # metres wide, deep and high, as built by scripts/models
def claim(x, z, w, dep, yaw, test=True):
    m = max(w, dep)/2; a = np.arange(-w/2, w/2+2.5, 2.5); c = np.arange(-dep/2, dep/2+2.5, 2.5); u, v = np.meshgrid(a, c); X, Z = x+u*math.cos(yaw)+v*math.sin(yaw), z-u*math.sin(yaw)+v*math.cos(yaw); i, j = ((X-X0)/5).astype(int), ((Z-Z0)/5).astype(int)
    if test and reservations[j, i].any(): return False
    if not test: taken[j, i] = True
    return True
reservations = taken
natural = h.copy()
levelled = np.zeros_like(land)
def level_plot(x, z, w, dep, yaw, fit=False):
    """Flat ground under a building, so no side of it sinks in or hangs in the air. Gives its height."""
    c, r = (int((x-X0)/STEP), int((z-Z0)/STEP)), int(max(w, dep)/STEP)+3; part = np.s_[c[1]-r:c[1]+r+1, c[0]-r:c[0]+r+1]
    X, Z = gx[part]-x, gz[part]-z; u, v = np.abs(X*math.cos(yaw)-Z*math.sin(yaw)), np.abs(X*math.sin(yaw)+Z*math.cos(yaw)); under = (u < w/2+STEP) & (v < dep/2+STEP)
    y = float(np.median(h[part][under]))
    free = under & ~levelled[part] & (any_road[part] > 7)
    fixed = h[part][under & ~free]
    if fit and fixed.size:
        # Adjacent pads share mesh vertices. Match an existing floor where
        # possible and try the next site when the two levels cannot agree.
        if np.ptp(fixed) > .25 or abs(fixed.mean()-y) > 1.5: return False
        y = fixed.mean()
    h[part][free] = y
    levelled[part] |= free
    return True
def put(kind, x, z, yaw=0, y=None, force=False, road=3.0):
    w, dep, _ = SIZE[kind]; mx, mz = x-math.sin(yaw)*dep/2, z-math.cos(yaw)*dep/2   # the origin is the middle of the front wall
    if not force:
        i, j = int((mx-X0)/STEP), int((mz-Z0)/STEP)
        if not (0 < i < NX-1 and 0 < j < NZ-1) or d[j, i] < 12 or to_lake[j, i] < max(w, dep)/2+32 or stream[j, i] < max(w, dep)/2+11 or below_dam[j, i] < max(w, dep)/2+17 or any_road[j-1:j+3, i-1:i+3].min() < max(w, dep)/2+road or h[j:j+2, i:i+2].min() < SEA+.7 or np.ptp(h[j:j+2, i:i+2]) > 3 or not claim(mx, mz, w, dep, yaw): return False
        fit = kind in ('village_house', 'village_hut', 'farm_barn', 'lake_house', 'hill_lodge', 'watch_hut')
        if y is None and not level_plot(mx, mz, w, dep, yaw, fit): return False
    claim(mx, mz, w, dep, yaw, False)
    if y is None: u, v = np.array([-w/2, w/2, w/2, -w/2]), np.array([0, 0, -dep, -dep]); y = float(height(x+u*math.cos(yaw)+v*math.sin(yaw), z-u*math.sin(yaw)+v*math.cos(yaw)).min())-.05
    if kind not in kinds: kinds.append(kind)
    shift = FRONT.get(kind, 0)
    houses.append((kinds.index(kind), x-shift*math.sin(yaw), y, z-shift*math.cos(yaw), yaw))
    return True
W = lambda x, y: tuple(float(v) for v in world((x, y)))
for x0, x1, z0, z1 in ((-36, 60, -32, 46), (-18, 60, -132, -32), (30, 50, -BLOCK, BLOCK), (-BLOCK, BLOCK, -27, -13)):   # what world/old_city.gd builds itself, and its two roads
    taken[int((z0-Z0)/5):int((z1-Z0)/5)+1, int((x0-X0)/5):int((x1-X0)/5)+1] = True
# Reserve level gardens and connect each stair to its road along the entrance axis.
# Raised shoulders outside the hand-built square. Keep their edges
# gradual at roads and between the lower well courts.
rim = np.hypot(gx-32,gz+23)
rise = (8.3*hill(407,599,53,53,.31)+7.3*hill(553,601,49,54,-.52)
        +8.8*hill(416,757,56,43,-.44)+6.65*hill(567,740,45,55,.47))
h += rise*step(5,36,from_block)*step(4,27,near)*step(264,207,rim)
gardens = np.zeros_like(block)
garden_props = []
for name, px, pz, yaw, street in [
        ('dome_hall', 566, 671, 0, 'west_east'),
        ('dome_hall', 520, 587, -math.pi/2, 'north_south'),
        ('round_dome', 464, 579, math.pi/2, 'north_south'),
        ('red_temple', 468, 786, math.pi/2, 'north_south')]:
    x, z = W(px, pz)
    face = np.array([math.sin(yaw), math.cos(yaw)])
    road = next(q for q in roads if q['name'] == street)
    delta = road['p']-[x, z]
    i = np.argmin(abs(delta @ [face[1], -face[0]]) + .001*np.linalg.norm(delta, axis=1))
    length = delta[i] @ face-road['wide']/2
    assert 16 < length < 175
    depth = SIZE[name][1]
    u = (gx-x)*face[1]-(gz-z)*face[0]
    v = (gx-x)*face[0]+(gz-z)*face[1]
    distance = np.hypot(np.maximum(abs(u)-24, 0), np.maximum(abs(v+depth/2)-depth/2-11, 0))
    lawn = distance == 0
    path = (abs(u)<4)&(v>=-2)&(v<=length+2)
    grade = 0 if lawn[block].any() else road['y'][i]-.35
    mix = step(29, 0, distance)*step(3, 10, near)*~block
    mix = np.maximum(mix, step(11, 3, abs(u))*(v>0)*(v<=length)*step(2, 9, near))
    h += (grade-h)*mix*~block
    s[lawn] = S['grass']
    s[path] = S['stone']
    gardens |= lawn | path
    if name == 'red_temple':
        # Leave room at the stair for its carved lions and at the kerb for pedestrians.
        for sign in (-1, 1):
            for along in np.arange(5, length-11, 3.6):
                garden_props.append(('RoundBush', x+along, z+sign*5.5, 0))
            for along in (-22, -14, -6, 2, 9):
                garden_props.append(('RoundBush', x+along, z+sign*19, 0))
            garden_props.append(('StoneLion', x+length-7, z+sign*5.5, yaw))
    claim(*([x,z]-face*depth/2), 48, depth+22, yaw, False)
    claim(*([x,z]+face*length/2), 15, length, yaw, False)
    put(name, x, z, yaw, y=grade-.035, force=True)
natural[:] = h
cx, cz = W(748, 742)
claim(cx, cz, 224, 224, 0, False)
claim(*W(480, 967), 570, 140, 0, False)
claim(*W(535, 107), 196, 196, 0, False)
for kind, x, y, yaw in [('temple_tower', 430, 754, 0), ('mahal', 588, 655, 0)]: put(kind, *W(x, y), yaw, force=True)
ox, oz = W(*OLD[:2])
WALL_RADIUS = OLD[2]*METRES_PER_PIXEL-30
for q, r_ in zip(laid, ROADS):   # a gate where the two main roads cross the wall of the Old City
    if r_[0] not in ('west_east', 'north_south'): continue
    far = np.hypot(q[0][:, 0]-ox, q[0][:, 1]-oz)-(WALL_RADIUS)
    for k in np.flatnonzero(np.sign(far[1:]) != np.sign(far[:-1])): p = q[0][k]; t = q[0][min(k+3, len(far)-1)]-q[0][max(k-3, 0)]; t = t*np.sign(t @ (p-np.array([ox, oz])))/np.linalg.norm(t); put('city_gate', *(p+t*5), math.atan2(*t), force=True)
# Keep detailed street houses on the southern extension.
for side in (-1,1):
    for row,z in enumerate(range(48,148,10)):
        if (side<0 and row==4) or (side>0 and row==2): continue  # openings to the foot lanes
        curve = 1.8 + 1.5*math.sin(z*.153+side)
        name = ('shop_house','tile_house_a','tile_house_low')[(row+(side>0))%3]
        put(name,40+(12+curve)*side,z+.6*math.sin(row*2.3),-side*math.pi/2+.11*math.sin(row*1.7),force=True)
claim(-103,104,13,13,0,False)
def terraces():
    # Reserve the actual street line before infill consumes corner sites.
    # Keep full depth behind each shop and the same door setback on bends.
    placed = 0
    for q in roads:
        line = q['p']
        if not q['name'].startswith(('city_', 'west_east', 'industry_', 'ring','farm_','port_')): continue
        for side in (-1,1):
            for i in range(4,len(line)-4,3):
                if q['bridge'][i] or q['block'][i] or i in q['cuts']: continue
                px,pz = line[i]
                j,k = round((pz-Z0)/STEP), round((px-X0)/STEP)
                zone = district(q['name'],PX[j,k],PZ[j,k])
                if zone=='City': name = ('office','city_shops','tower_round','city_shops')[i%4]
                elif zone=='Industry': name = ('warehouse','blue_shed','factory')[i//3%3]
                elif zone=='Farms' and hamlet[j,k]>.34: name='village_house'
                elif zone=='Port': name='warehouse'
                else: continue
                tx,tz = line[i+1]-line[i-1]
                yaw = math.atan2(-tz*side,tx*side)
                face = np.array([math.sin(yaw),math.cos(yaw)])
                w,d_,_ = SIZE[name]
                door = line[i]-face*(q['wide']/2+6.6)
                mx,mz = door-face*d_/2
                row,col = round((mz-Z0)/STEP),round((mx-X0)/STEP)
                if not area[zone.lower()][row,col] or d[row,col]<14 or h[row,col]<SEA+1: continue
                if not claim(mx,mz,w+2,d_+1,yaw): continue
                if any(np.linalg.norm(door-node['pos'])<w/2+19 for node in junctions): continue
                a,b = gx[row-8:row+9,col-8:col+9]-mx,gz[row-8:row+9,col-8:col+9]-mz
                pad = (abs(a*face[1]-b*face[0])<w/2+3)&(abs(a*face[0]+b*face[1])<d_/2+3)
                if any_road[row-8:row+9,col-8:col+9][pad].min()<2: continue
                put(name,*door,yaw,force=True)
                placed+=1
    print('Street-facing plots',placed)
# Quayside crane bases take priority over warehouses.
for z in (505,560,612): claim(*W(107.5,z),16,15,-math.pi/2,False)
terraces()
rural_walks, village_courts = [], []
village_roads = np.vstack([q['p'] for q in roads if q['name'] in ('ring','farm_north','farm_south','north_south')])
for x, y, rad, style in VILLAGES:
    compact = style=='lake' or (style=='village' and x<358 and y<820)
    if compact:
        centre = np.array(W(x,y))
        col,row = np.rint((centre-[X0,Z0])/STEP).astype(int)
        reach = math.ceil((rad*METRES_PER_PIXEL+54)/STEP)
        region = np.s_[row-reach:row+reach+1,col-reach:col+reach+1]
        before = [grid[region].copy() for grid in (h,taken,levelled)]
        start = len(houses)
    want = int((rad*METRES_PER_PIXEL)**2*math.pi/225)
    names = {'village': ['village_house','village_house','village_hut','farm_barn'],
             'lake': ['lake_house','village_house'],'beach': ['beach_house','village_hut']}[style]
    done = 0
    for _ in range(want*3):
        # A short lane and a small open yard shared by two facing rows.
        a, q = rnd.random()*math.tau, math.sqrt(rnd.random())*rad
        vx, vz = W(x+q*math.cos(a), y+q*math.sin(a))
        turn = rnd.integers(4)*math.pi/2+rnd.uniform(-.25,.25)
        c, t = math.cos(turn), math.sin(turn)
        for side in (1,-1):
            for u in (-14, 0, 14):
                if done >= want: break
                done += put('beach_cafe' if style=='beach' and not done else str(rnd.choice(names)), vx+c*u-t*side*4, vz-t*u-c*side*4, turn+(0 if side==1 else math.pi))
        if done >= want: break
    if not compact or len(houses)-start<3:
        continue
    previous = houses[start:]
    previous_grid = [grid[region].copy() for grid in (h,taken,levelled)]
    nearest = village_roads[np.linalg.norm(village_roads-centre,axis=1).argmin()]
    direction = math.atan2(*(nearest-centre)[::-1])
    choices = [kinds[k] for k,*_ in previous]
    village_rng = np.random.default_rng(round(x*2081+y))
    village_rng.shuffle(choices)
    complete = []
    radius = rad*METRES_PER_PIXEL
    for attempt in range(5):
        for grid,base in zip((h,taken,levelled),before):
            grid[region] = base
        del houses[start:]
        origin = centre + attempt*3*np.array([math.cos(direction+attempt*2.4),math.sin(direction+attempt*2.4)])
        paths = []
        active_centres = []
        for layer,spread in enumerate(np.arange(12,radius+10,16)):
            opening = direction + .24*math.sin(layer*1.9+attempt)
            span = np.linspace(opening+.28,opening+math.tau-.31,math.ceil(spread*3))
            wobble = spread+2.9*np.sin(span*2.1+layer+attempt)+1.7*np.cos(span*3.4)
            curve = origin + wobble[:,None]*np.column_stack((np.cos(span),np.sin(span)))
            run = np.r_[0,np.linalg.norm(np.diff(curve,axis=0),axis=1).cumsum()]
            placed = []
            count = len(houses)-start
            for side in (1,-1):
                along = (6 if side>0 else 12)+3*(layer%2)
                while count<len(choices) and along<run[-1]-9:
                    spot = np.array([np.interp(along,run,p) for p in curve.T])
                    delta = np.array([np.interp(along+1,run,p)-np.interp(along-1,run,p) for p in curve.T])
                    normal = delta[::-1]*[-side,side]/np.linalg.norm(delta)
                    yaw = math.atan2(*-normal)
                    house = choices[count]
                    pitch = SIZE[house][0]+2.75
                    front = spot + normal*(3.6+.9*math.sin(along*.076+layer))
                    if put(house,*front,yaw,road=3.5):
                        placed.append(along)
                        count += 1
                    along += pitch
            if len(placed)>=2:
                ends = np.clip([min(placed)-3,max(placed)+3],0,run[-1])
                path = [np.interp(np.linspace(*ends,max(3,math.ceil(np.diff(ends)[0]/4))),run,p) for p in curve.T]
                paths.append(np.column_stack(path))
                middle = np.mean(ends)
                active_centres.append(tuple(np.interp(middle,run,p) for p in curve.T))
            if count==len(choices):
                break
        if paths and len(houses)-start<len(choices):
            # Keep sound plots when slopes or shore setbacks block
            # part of a new lane. The settlement keeps every house.
            remaining = Counter(choices[len(houses)-start:])
            for k,a,_,b,yaw in previous:
                name = kinds[k]
                if remaining[name] and put(name,a,b,yaw):
                    remaining[name] -= 1
        if len(houses)-start==len(choices):
            complete = paths
            village_courts.extend(active_centres)
            break
    if not complete:
        for grid,base in zip((h,taken,levelled),previous_grid):
            grid[region] = base
        houses[start:] = previous
    else:
        rural_walks.extend(complete)
    print('Village',x,y,style,'homes',len(previous),'curved lanes',len(complete))
# Winding walking lanes through the Suryanagar blocks, laid before the
# buildings so nothing stands on them. Four of them meet at a round court.
round_court = W(728, 636)
for lane in industry.LANES + [
        [(676,604),(687,622),(705,620),(717,632),(728,636)],
        [(728,636),(743,626),(757,637),(772,624),(786,628),(797,616)],
        [(728,636),(735,649),(724,660),(733,669),(730,680)],
        [(664,664),(677,655),(692,662),(706,646),(728,636)],
        [(757,637),(770,650),(786,646),(800,660),(822,656),(836,646)],
        [(646,736),(638,752),(651,767),(640,786),(652,805),(645,822),(652,842)],
        [(600,770),(613,778),(626,770),(640,786)]]:
    knots = np.array([W(*q) for q in lane], float)
    ends = np.vstack([2*knots[0]-knots[1], knots, 2*knots[-1]-knots[-2]])
    curve = []
    for a,b,c,e in zip(ends,ends[1:],ends[2:],ends[3:]):
        t = np.linspace(0,1,max(2,round(np.linalg.norm(c-b)/3)),endpoint=False)[:,None]
        curve.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3))
    curve = np.vstack([*curve,knots[-1:]])
    gap = any_road[np.rint((curve[:,1]-Z0)/STEP).astype(int),np.rint((curve[:,0]-X0)/STEP).astype(int)]
    curve = curve[gap>2.5]   # the lane ends at the footpath of the street
    rural_walks.append(curve)
    for x,z in curve: claim(x,z,5,5,0,False)
rural_walks[-1] = np.vstack([np.linspace(W(582,768),rural_walks[-1][0],8,endpoint=False),rural_walks[-1]])   # over the open verge to the street
claim(*round_court,22,22,0,False)
village_courts.append(round_court)
for kind, spots in dict(keeper_house=[(842, 1398)], air_cargo=[(530, 903)], air_service=[(448, 908), (393, 943), (597, 942), (378, 1078), (418, 1085), (502, 856)],
        mall=[(760, 652)], city_shops=[(690, 612), (712, 612), (752, 612), (770, 612), (810, 655), (650, 742), (682, 744), (690, 688), (800, 688), (650, 692), (632, 692), (725, 826), (745, 826)],         control_tower=[(566, 938)], lighthouse=[(857, 1385)], hill_lodge=[(505, 292), (560, 262), (640, 240), (590, 145)], watch_hut=[(300, 330), (200, 400), (420, 400), (330, 460), (240, 300)], hideout=[(870, 1395)]).items():
    for x, y in spots:
        for t in range(95):   # step aside until it fits
            a = t*2.4; q = 1.1*math.sqrt(t)*2
            if put(kind, *W(x+q*math.cos(a), y+q*math.sin(a)), road=5): break
        else: print('NO ROOM', kind, x, y)
cx, cz = W(748, 742)
claim(cx, cz, 215, 215, 0, False)   # the stadium keeps its place
def fill(name, tries, names, road, turn=True):
    """More buildings between the roads of a region, facing the nearest road."""
    where = np.argwhere(area[name] & (any_road > road) & (any_road < 90)); gz_r, gx_r = np.gradient(any_road, STEP); names = names.split()
    for _ in range(tries): j, i = where[rnd.integers(len(where))]; put(names[rnd.integers(len(names))], gx[j, i], gz[j, i], math.atan2(-gx_r[j,i],-gz_r[j,i]), road=road)
# Real tower blocks occupy the broad plots north of the cross street,
# placed organically and turned to face the nearest street.
skyline.place(W, cell, area, any_road, STEP, SIZE, claim, put)
fill('city', 1900, 'tower_round tower_glass tower_flats office office city_shops', 3)
del houses[-6:]   # open plots between the towers
industry.place(put, claim, W, SIZE, any_road, cell)
# Infill the spaces around tall buildings with lower offices. Keep the
# service streets, the river margin and the stadium approaches open.
towers = [(x,z) for k,x,_,z,_ in houses if kinds[k].startswith('tower_')]
for x,z in towers:
    for angle in (0, math.pi, math.pi/2, -math.pi/2):
        dx, dz = math.sin(angle), math.cos(angle)
        px, pz = x+dx*31, z+dz*31
        j, i = round((pz-Z0)/STEP), round((px-X0)/STEP)
        if area['city'][j,i] and put('office_small', px, pz, angle, road=5): break
# Concrete blocks with paved frontages, narrow green verges and an open pitch.
city = area['city'] & ~old
pitch = np.hypot(PX-748,PZ-742)*METRES_PER_PIXEL
s[city] = S['concrete']
s[city & (any_road<16)] = S['paving']
s[city & (((any_road>7)&(any_road<11)&(ripple>.12)) | (pitch<100) |
          ((any_road>64)&(g>r+16)&(ripple>.1)))] = S['grass']
# Keep the two original foundation strips, including the entrance apron.
# The rest of the ring sits on the already level cricket platform.
stadium_start = len(houses)
for i in (*range(-3,4), *range(13,20)):
    a = i*math.tau/32
    put('stadium', cx+math.sin(a)*102, cz+math.cos(a)*102, a, force=True, y=GROUND)
stadium_end = len(houses)
put('cricket_ground', cx, cz, force=True, y=GROUND)
cx_air = W(484,968)[0]
for i in range(9): put('terminal', cx_air+(i-4)*26.7, W(441, 968)[1], 0, force=True, y=1.0)
for x in (434, 460, 497, 533):   # nose to the terminal, two bridges round the corner to the front door on the left
    px, pz = W(x, 968); put('airliner', px, pz+9.2, math.pi, force=True, y=1.0); put('jet_bridge', px-18.8, pz+15.2, 0, force=True, y=1.0); put('jet_bridge', px-2, pz+13.6, math.pi/2, force=True, y=1.0)
for x in (354, 371, 390, 582, 599, 616):
    put('hangar', *W(x,965), force=True, y=1)
for x in (366, 609):
    put('air_cargo', *W(x,945), force=True, y=1)
for x in (410, 424, 565):
    put('air_service', *W(x,939), force=True, y=1)
for x in (390, 560):
    put('airliner', *W(x,974), math.pi, force=True, y=1)
for x in (350,357,364,404,411,582,589,612,619,626):
    put('small_plane', *W(x, 985), math.pi, force=True, y=1)
for y in (505, 560, 612): put('port_crane', *W(104, y), -math.pi/2, force=True, y=-.4)
for x, y in ((128, 470), (112, 655), (112, 690)): put('warehouse', *W(x, y), 0)
for i in range(6):
    for j in range(24):
        if rnd.random() < .8: put('containers', W(108+i*4.5, 0)[0], W(0, 492+j*5)[1], 0, road=3)
put('cargo_ship', *W(62, 600), 0, y=SEA-2, force=True)
for x, y, yaw in ((74, 512, .3), (72, 690, -.5)): put('tug_boat', *W(x, y), yaw, y=SEA, force=True)
dz_, dx_ = np.gradient(blur(d, 10), STEP)
for x, y in ((884, 352), (888, 392), (862, 488), (905, 545), (930, 700), (445, 1287)):   # piers begin on the shore and look back at it
    wx, wz = W(x, y); far = np.where(np.abs(d+3) < 3, np.hypot(gx-wx, gz-wz), 1e9); j, i = np.unravel_index(far.argmin(), far.shape); n = np.array([dx_[j, i], dz_[j, i]]); n /= np.linalg.norm(n); put('fish_pier', gx[j, i]-n[0]*7, gz[j, i]-n[1]*7, math.atan2(*n), y=SEA, force=True)
p, y = next(q for q, r_ in zip(laid, ROADS) if r_[0] == 'ring'); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); px, py = pixels(p[:, 0], p[:, 1]); on = (px > 780) & (py > 520) & (py < 800)
for at in np.arange(run[on][0], run[on][-1], 30.0):   # the low wall of the sea promenade, on the outer side of the ring road
    k = [np.interp(at, run, v) for v in (p[:, 0], p[:, 1], y, t[:, 0], t[:, 1])]; n = np.array([-k[4], k[3]]); n = n if n[0] < 0 else -n
    if min(math.hypot(k[0]-a, k[1]-b) for a, b in (W(836, 667), W(806, 473))) > 34: claim(k[0]-n[0]*8.2,k[1]-n[1]*8.2,6,.5,math.atan2(*n),False)
fx, fz = W(535, 107)
def walls(cx, cz, R, gates, towers, y=None, ruin=False, look='fort_wall', tower='fort_tower'):
    """A round wall of short pieces, open at the gates: (x, z, half the opening)."""
    n = round(math.tau*R/12)
    for i in range(n):
        a = (i+.5)*math.tau/n
        if ruin:
            if i in (0,n-1): continue
            a += math.atan2(gates[0][0]-cx,gates[0][1]-cz)
            put(look, cx+math.sin(a)*R, cz+math.cos(a)*R, a, force=True)
            continue
        x, z = cx+math.sin(a)*R, cz+math.cos(a)*R
        if not gardens[round((z-Z0)/STEP),round((x-X0)/STEP)] and any_road[round((z-Z0)/STEP),round((x-X0)/STEP)] > 11 and min(math.hypot(x-p, z-q)-m for p, q, m in gates) > 5.5: put(look, x, z, a, y=y, force=True)
    for i in range(towers):
        a = (i+.5)*math.tau/towers; x, z = cx+math.sin(a)*(R+3), cz+math.cos(a)*(R+3)
        if not gardens[round((z-Z0)/STEP),round((x-X0)/STEP)] and any_road[round((z-Z0)/STEP),round((x-X0)/STEP)] > 13 and min(math.hypot(x-p, z-q)-m for p, q, m in gates) > 8: put(tower, x, z, a, y=y, force=True)
p, y = next(q for q, r_ in zip(laid, ROADS) if r_[0] == 'fort_road'); k = int(np.argmax(np.hypot(p[:, 0]-fx, p[:, 1]-fz) < 79)); t = p[k-3]-p[k+3]; yaw = math.atan2(*t); gx_, gz_ = p[k]+t/np.linalg.norm(t)*6; put('fort_gate', gx_, gz_, yaw, y=float(y[k])-.05, force=True); walls(fx, fz, 80, [(p[k][0], p[k][1], 11)], 6, ruin=True)
# Flagstone walks from the turning head to the inner ramparts.
fort_paths = np.zeros_like(s,dtype=bool)
for u,v in [(-38,-36),(39,-23),(7,-57),(29,39),(-17,46)]:
    dx,dz = fx+u-90,fz+v+1157
    t = np.clip(((gx-90)*dx+(gz+1157)*dz)/(dx*dx+dz*dz),0,1)
    bend = 5*np.sin(np.pi*t)*(1 if u<0 else -1)
    length = max(math.hypot(dx,dz),1)
    path_distance = np.hypot(gx-90-t*dx+bend*dz/length,gz+1157-t*dz-bend*dx/length)
    fort_paths |= path_distance<3.2
    s[path_distance<2.5] = S['stone']
    s[(path_distance>=2.5)&(path_distance<4.2)&(s==S['stone'])] = S['moss']
# Short surviving inner ramparts flank the open approach court.
for u, v, yaw in [(-38,-36,.4),(39,-23,-1.1),(7,-57,0),(29,39,.3),(-17,46,-.3),(8,13,-.25),(-10,-16,.3)]:
    put('fort_ruin',fx+u,fz+v,yaw,force=True)
cross = [(float(x), float(z)) for q, r_ in zip(laid, ROADS) if r_[0] in ('west_east', 'north_south') for x, z in q[0] if abs(math.hypot(x-ox, z-oz)-WALL_RADIUS) < 6]; walls(ox, oz, WALL_RADIUS, [(x, z, 11) for x, z in cross], 16, look='city_wall', tower='city_wall_tower')
a, c = np.array(W(638, 436)), np.array(W(737, 452)); n = round(np.linalg.norm(c-a)/24); yaw = math.atan2(-(c-a)[1], (c-a)[0])
for i in range(n): m = a+(c-a)*(i+.5)/n; put('dam', m[0], m[1], yaw, y=LAKE+2.5-20, force=True)

def blend_plots():
    """Level the vertices supporting each footprint, sharing a level
    wherever two foundations use the same triangle of the terrain."""
    h[:] = natural
    pad = np.zeros_like(block)
    owner, plots, span, gone = {}, {}, {}, []
    # Named places and shops first. An ordinary building gives way when its
    # row would share one floor over a hill, so rows step with the street.
    ordinary = ('city_shops','office','office_small','warehouse','factory','blue_shed','storage_tank','containers')
    for index, (k, x, y, z, angle) in sorted(enumerate(houses), key=lambda q: kinds[q[1][0]] in ordinary):
        name = kinds[k]
        if name.startswith('terrace_') or name in ('tug_boat','cargo_ship','fish_pier','dam','cricket_ground'): continue
        width, depth, _ = SIZE[name]
        c, t = math.cos(angle), math.sin(angle)
        i, j = int((x-X0)/STEP), int((z-Z0)/STEP)
        n = int(math.hypot(width/2, depth)/STEP)+4
        part = np.s_[j-n:j+n+1, i-n:i+n+1]
        dx, dz = gx[part]-x, gz[part]-z
        u, v = dx*c-dz*t, dx*t+dz*c+depth/2-FRONT.get(name,0)
        # Include the supporting vertices up to a cell beyond the footprint.
        margin = STEP*(abs(c)+abs(t))
        rows, cols = np.nonzero((abs(u)<=width/2+margin)&(abs(v)<=depth/2+margin))
        cells = set((rows+j-n)*NX+cols+i-n)
        ids = [index]
        spots = np.fromiter(cells,int)
        by_road = near.flat[spots]<12
        wish = float(np.median(level.flat[spots][by_road])-.2 if by_road.any() else np.median(h.flat[spots]))
        touching = {owner[v] for v in cells if v in owner}
        lo, hi = min([wish]+[span[q][0] for q in touching]), max([wish]+[span[q][1] for q in touching])
        if touching and hi-lo>1.5 and name in ordinary:
            gone.append(index)
            continue
        span[index] = lo, hi
        for prev in touching:
            old_ids, old_cells = plots.pop(prev)
            ids.extend(old_ids)
            cells.update(old_cells)
        plots[index] = ids, cells
        owner.update(dict.fromkeys(cells,index))
    for ids, cells in plots.values():
        cells = list(cells)
        names = {kinds[houses[i][0]] for i in ids}
        floor = np.median(h.flat[cells])
        if 'stadium' in names: floor = GROUND
        elif block.flat[cells].any(): floor = 0.
        elif (near.flat[cells]<4).any():
            floor = min(floor, level.flat[cells][near.flat[cells]<4].min()-.2)
        pad.flat[cells] = True
        h.flat[cells] = floor
        for i in ids:
            k,x,_,z,angle = houses[i]
            houses[i] = (k,x,float(floor),z,angle)
    print('Buildings left out where a row met a hill',len(gone),Counter(kinds[houses[i][0]] for i in gone).most_common(8))
    for i in sorted(gone,reverse=True): del houses[i]
    edge = step(.001,.16,blur(pad.astype(float),12))*~pad*~block*~gardens*~lake*(d>5)*step(7,13,near)
    edge *= (pitch>114)&(stream>10)&(below_dam>16)&(falls>16)&~port
    for _ in range(25):
        average = sum(np.roll(h,n,axis) for n in (-1,1) for axis in (0,1))/4
        h[:] += edge*(average-h)

f = lambda a, n=2: [round(float(v), n) for v in np.ravel(a)]
def on_road(x, y): x, z = W(x, y); p = np.concatenate([p for p, _ in laid]); return p[np.hypot(p[:, 0]-x, p[:, 1]-z).argmin()]
PLACES = [[n, *f(W(*c)), r*METRES_PER_PIXEL, *f(on_road(*t))] for n, c, r, t in (('Hill fort', (535, 107), 70, (516, 116)), ('Pahadi Hills', (430, 160), 190, (462, 257)), ('Waterfall', (636, 190), 50, (606, 271)), ('Lake', (700, 350), 90, (858, 400)), ('Dam', (690, 445), 45, (800, 480)), ('Jungle reserve', (300, 400), 150, (170, 482)), ('Port Bandar', (125, 580), 75, (140, 540)), ('Farmland', (250, 670), 110, (250, 690)), ('Old City', (487, 684), 130, (491, 740)),
    ('Suryanagar', (735, 660), 120, (720, 675)), ('Stadium', (748, 742), 50, (735, 812)), ('Beach island', (957, 640), 80, (957, 640)), ('Beach island', (957, 780), 80, (957, 740)), ('Industrial area', (770, 940), 100, (739, 960)), ('Airport', (485, 985), 130, (480, 915)), ('Runway', (488, 1039), 30, (330, 1039)), ('Wetlands', (210, 930), 130, (90, 895)), ('Fishing village', (822, 330), 45, (856, 330)), ('Southern islands', (460, 1265), 70, (447, 1275)), ('Southern islands', (600, 1335), 90, (562, 1325)), ('Lighthouse', (850, 1395), 70, (815, 1398)))]
reuse.buildings(houses,kinds,SIZE)
FRONT.update(markets.FRONTS)
markets.place(roads,junctions,houses,kinds,SIZE,(gx,gz),h,np.where(lake,LAKE,SEA),PLACES)
from quarters import (blocks, walkways, walk_widths, pack_walk, pack_widths, COURTS, COURT_ENDS,
                      lane_clearance, TREE_TRUNK_RADIUS)
city_walks, plot_paths = walkways(houses,kinds,SIZE,FRONT)
street_by_name = {road['name']:road for road in roads}
city_rounds = [(node['pos'],np.vstack([np.asarray(row).reshape(-1,4)[:,:2]
                                      for row in outline(node,street_by_name)]))
               for node in junctions if math.dist(node['pos'],(ox,oz))<WALL_RADIUS]
for x,z,w,depth,yaw in blocks((ox,oz),WALL_RADIUS,roads,houses,kinds,SIZE,FRONT,plot_paths,city_rounds):
    name = f'terrace_{w}_{depth}'
    SIZE[name] = (int(w),int(depth),5.0)
    put(name,x,z,yaw,force=True)
blend_plots()
stadium_start = min(i for i,q in enumerate(houses) if kinds[q[0]]=='stadium')
stadium_end = 1+max(i for i,q in enumerate(houses) if kinds[q[0]]=='stadium')
# Low inner terraces fit around the original square, park, bazaar and
# the two streets. The same height grid now supplies all ground.
protected = ((abs(gx-40)<23)|(abs(gz+20)<10)|
             ((gx>-73)&(gx<28)&(gz>-18)&(gz<74))|
             ((gx>-23)&(gx<35)&(gz>-132)&(gz<40)))
inner = (3.9*hill(431,624,31,33,.47)+4.8*hill(538,626,27,35,-.22)
         +3.7*hill(427,726,36,25,-.38)+4.4*hill(536,732,26,32,.64))
inner += (1.4*hill(450,658,19,17,.3)+1.6*hill(521,658,19,19,-.3)
          +1.3*hill(420,704,22,23,-.2)+1.6*hill(517,709,22,18,.4))
relief = inner*step(2,23,far_from(protected))*step(5,22,near)*step(151,130,np.maximum(abs(gx),abs(gz)))
for k,x,_,z,yaw in houses:
    name = kinds[k]
    if name.startswith('terrace_') or max(abs(x),abs(z))>180: continue
    w,depth,_ = SIZE[name]
    u = (gx-x)*math.cos(yaw)-(gz-z)*math.sin(yaw)
    v = (gx-x)*math.sin(yaw)+(gz-z)*math.cos(yaw)-FRONT.get(name,0)
    reach = np.hypot(np.maximum(abs(u)-w/2-6,0),np.maximum(np.maximum(v-6,-v-depth-6),0))
    relief *= step(0,9,reach)
# A short landing connects the lower south-east lane to its court.
landing = 1.6*np.exp(-((gx-107)/18)**2-((gz-104)/10)**2)
h += relief + landing*step(3,17,near)*~protected
for i,(k,x,_,z,yaw) in enumerate(houses):
    name = kinds[k]
    if not name.startswith('terrace_'): continue
    w,dep,_ = SIZE[name]
    u,v = np.meshgrid(np.linspace(-w/2,w/2,int(w)+1),np.linspace(-dep,0,int(dep)+1))
    c,t = math.cos(yaw),math.sin(yaw)
    floor = height(x+c*u+t*v,z-t*u+c*v).max()
    houses[i] = (k,x,float(floor)+.02,z,yaw)
# Keep the service stands level between the individual aircraft pads.
h[apron & (near>9) & (gx>-70) & (gx<109)] = 1.
# Complete the ring around the pitch, leaving the south entrance open.
pitch_x, pitch_z = W(748,742)
stands = [
    (kinds.index('stadium'), pitch_x+math.sin(a)*102, GROUND, pitch_z+math.cos(a)*102, a)
    for a in (i*math.tau/32 for i in range(1,32))]
houses[stadium_start:stadium_end] = stands
# Keep the stadium stands and cricket ground on their flat pad after road levelling.
pad_dist = np.maximum(0., np.hypot(gx-pitch_x, gz-pitch_z) - (87. + STEP*1.5))
for _, sx, _, sz, _ in stands:
    # Stand origin is on the outer edge; centre sits inward toward pitch by depth/2.
    vx, vz = pitch_x - sx, pitch_z - sz
    vl = max(1e-6, math.hypot(vx, vz))
    cx_s, cz_s = sx + vx/vl*7.75, sz + vz/vl*7.75
    cs, sn = vx/vl, vz/vl
    dx, dz = gx - cx_s, gz - cz_s
    lx = dx*cs + dz*sn
    lz = -dx*sn + dz*cs
    d_stand = np.hypot(np.maximum(0., np.abs(lx) - 7.75), np.maximum(0., np.abs(lz) - 10.))
    pad_dist = np.minimum(pad_dist, np.maximum(0., d_stand - STEP*1.5))
pad_fade = np.clip(1. - pad_dist/10., 0., 1.)
pad_fade = np.where(any_road < 9., 0., pad_fade*pad_fade*(3. - 2.*pad_fade))
# The slope stops at the level plots of the neighbouring buildings.
for i,(k,x,_,z,yaw) in enumerate(houses):
    if kinds[k] in ('stadium','cricket_ground') or math.hypot(x-pitch_x,z-pitch_z)>190: continue
    w,depth,_ = SIZE[kinds[k]]
    u = (gx-x)*math.cos(yaw)-(gz-z)*math.sin(yaw)
    v = (gx-x)*math.sin(yaw)+(gz-z)*math.cos(yaw)-FRONT.get(kinds[k],0)
    plot = np.hypot(np.maximum(abs(u)-w/2,0),np.maximum(np.maximum(v,-v-depth),0))
    pad_fade = np.where(pad_dist>0, pad_fade*step(STEP*1.5,STEP*1.5+6,plot), pad_fade)
h[:] = h*(1. - pad_fade) + GROUND*pad_fade
# Plot and landing levelling can lower the same narrow rim again. Enforce
# the water contact on the final terrain before placing shoreline props.
h[lake_rim] = np.maximum(h[lake_rim], LAKE+.35)
lake_corner = lake_rim.copy()
lake_corner[1:] |= lake_rim[:-1]; lake_corner[:-1] |= lake_rim[1:]
lake_corner[:, 1:] |= lake_rim[:, :-1]; lake_corner[:, :-1] |= lake_rim[:, 1:]
lake_corner &= (dam_axis < -20) & (falls > 4)  # keep the dam and connected river bed below their water
h[lake_corner] = np.maximum(h[lake_corner], LAKE+.35)
# Later plot levelling can cut through a stream bank. Restore contact at
# the actual ribbon edge, including the first grid vertex inside the bank.
# Leave the centre of each fall below its water sheet.
# Keep the channel bed below the actual strips after all terrain edits.
# The former edge mask also raised the *middle* of 10-14 m channels, which
# put rock through their surface. A narrow transition lets the rock bank
# overlap the ribbon edge while the sampled centre remains wet.
river_bed = np.isfinite(bank) & (room < 2.5) & ~lake & (near > 5)
h[river_bed] = np.minimum(h[river_bed], bank[river_bed]-.38)
river_edge = np.isfinite(bank) & (room >= 2.5) & (room < 12.0) & ~lake & (near > 5)
h[river_edge] = np.maximum(h[river_edge], bank[river_edge]+.35)
print('Stadium pad fade slope max', round(float(np.hypot(*np.gradient(np.where(pad_fade>0, h, GROUND), STEP))[pad_fade>0].max()), 3))
plaza_sites = markets.plazas(roads,(gx,gz),h,s)
assert not h[block & protected].any()
slope = np.hypot(*np.gradient(h, STEP))
# ---------- rocks: on the grey places of the picture, wide side downhill
sorts, things = ['Banyan', 'Neem', 'Palm', 'Gulmohar', 'JungleTree', 'Pine', 'Mangrove', 'Coconut', 'Boulder', 'CliffTall', 'CliffWide', 'SeaRock', 'Banana', 'Hibiscus', 'Reed', 'Bracken', 'Fern', 'Grass', 'RoundBush', 'StoneLion'], []
N = {n: i for i, n in enumerate(sorts)}; FOOT = dict(CliffTall=4.5, CliffWide=5, SeaRock=3.2, Boulder=1.4); down = np.arctan2(-np.gradient(h, axis=1), -np.gradient(h, axis=0)); full = taken.copy(); shore = (d < 30) & (stony > .2)
def rock(kind, j, i, size, sink):
    size = round(size*4)/4; x, z = gx[j, i]+rnd.uniform(-2, 2), gz[j, i]+rnd.uniform(-2, 2); r = FOOT[kind]*size; a, b = int((x-X0)/5), int((z-Z0)/5); q = max(1, round(r*1.05/5))
    if any_road[j, i] < r+3.5 or full[max(b-q, 0):b+q+1, max(a-q, 0):a+q+1].any(): return False
    full[max(b-q, 0):b+q+1, max(a-q, 0):a+q+1] = True; ang = np.arange(8)*.785; y = float(height(x+r*.6*np.cos(ang), z+r*.6*np.sin(ang)).min()); things.append((N[kind], x, y-sink*size, z, down[j, i]+rnd.normal()*.35, size)); return True
for j,i in np.argwhere((fort < 74) & (court > 19) & (rnd.random(h.shape) < .14)):
    rock('Boulder',j,i,rnd.uniform(.65,1.6),.4)
# Place exposed stone at each lip before scattering the upland crags.
for lo,hi,width in pools:
    for side in (-1,1):
        for z,offset,kind in [(lo-6,13,'CliffTall'),(lo+5,width/2+4,'CliffWide'),
                              (hi-3,width/2+2,'Boulder')]:
            path = STREAMS[0][1]
            x = np.interp(z,*np.array(path).T[::-1])
            j,i = cell(x+side*offset/METRES_PER_PIXEL,z)
            rock(kind,j,i,1.75 if kind!='Boulder' else 2.25,1.1 if kind!='Boulder' else .4)
spots = np.argwhere((stream > 17) & (below_dam > 23) & (falls > 19) & ((falls < 61) | (stony > .34) | (slope > .95)) & (d > -10) & ~lake & ~block & ~built & (fort > 140)); rnd.shuffle(spots); heads = []
for j, i in spots:   # crags: a broad rock in the middle and smaller ones leaning on it
    high = PZ[j, i] < 300; near_sea = d[j, i] < 12; gap = 57 if high else 30
    if any((j-a)**2+(i-c)**2 < (gap/STEP)**2 for a, c in heads[-900:]): continue
    size = rnd.uniform(2.2, 3.6) if high else rnd.uniform(1.2, 2.2); kind = 'SeaRock' if near_sea or (not high and rnd.random() < .35) else 'CliffWide'; size *= 1.5 if kind == 'SeaRock' else 1
    if not rock(kind, j, i, size, 2.45 if high else 1.6): continue
    heads.append((j, i)); mine = full.copy()
    for k in range(rnd.integers(2 if high else 3, 5 if high else 6)):
        a = rnd.random()*6.283; q = FOOT[kind]*size*rnd.uniform(.75, 1.15)/STEP; b, c = int(j+q*math.sin(a)), int(i+q*math.cos(a))
        if not (0 < b < NZ-1 and 0 < c < NX-1) or d[b, c] < -12: continue
        full[max(2*0, int((gz[b, c]-Z0)/5)-9):int((gz[b, c]-Z0)/5)+10, max(0, int((gx[b, c]-X0)/5)-9):int((gx[b, c]-X0)/5)+10] = taken[max(0, int((gz[b, c]-Z0)/5)-9):int((gz[b, c]-Z0)/5)+10, max(0, int((gx[b, c]-X0)/5)-9):int((gx[b, c]-X0)/5)+10]
        rock(('CliffTall', 'CliffWide', 'SeaRock')[rnd.choice(3, p=(.03, .84, .13) if high else (.35, .45, .2))], b, c, size*rnd.uniform(.45, .85)/(1.5 if kind == 'SeaRock' else 1), 2.15 if high else 1.3)
    full |= mine
for j, i in np.argwhere((d < -9) & (d > -45) & (stony > .12) & (rnd.random((NZ, NX)) < .012)): rock('SeaRock', j, i, rnd.uniform(.7, 1.5), .8)
# ---------- trees and plants: thick where the picture is dark green
dark = blur(((g > r+12) & (r < 105)).astype(float), 8); free = ~gardens & (stream > 11) & (below_dam > 16) & (falls > 12) & (d > 4) & ~lake & ~block & (h > SEA-.4); green = np.isin(s, [S['grass'], S['moss']]); north = PZ < 480; wet = area['wetland']; done = np.zeros((NZ, NX), bool)
def grow(where, density, names, road=6.0, sizes=(.8, 1.25), low=False):
    pick = where & free & ~done & (any_road > road) & (rnd.random((NZ, NX)) < density*(.64 if low else .92)); names = names.split()
    for j, i in np.argwhere(pick):
        x, z = gx[j, i]+rnd.uniform(-2.4, 2.4), gz[j, i]+rnd.uniform(-2.4, 2.4)
        if full[int((z-Z0)/5), int((x-X0)/5)] or (not low and taken[int((z-Z0)/5)-1:int((z-Z0)/5)+2, int((x-X0)/5)-1:int((x-X0)/5)+2].any()): continue
        done[j, i] = True; things.append((N[names[rnd.integers(len(names))]], x, float(height(x, z))-.06, z, rnd.random()*6.28, rnd.uniform(*sizes)))
# The well sits at the foot of the reused sandstone court steps.
sorts.append('StoneWell')
things.append((sorts.index('StoneWell'),-103,0,104,0,1))
# Break the paving into shaded courts between the gates and houses.
wall_edge = abs(np.hypot(gx-ox, gz-oz)-WALL_RADIUS)<9
courtyard = old & free & (any_road>8) & (from_block<65) & ~taken[:NZ,:NX]
courtyard &= ((gx+12)%48<29)&((gz+9)%43<26)
s[courtyard] = S['grass']
# Small courts and a planted strip at the foot of the wall.
ring_green = old & wall_edge & free & (any_road>7) & ~taken[:NZ,:NX]
s[ring_green] = S['grass']
yards = (np.hypot(gx-ox,gz-oz)<WALL_RADIUS-3)&~gardens&~courtyard&~ring_green
s[yards] = np.where(.55*ripple[yards]+.45*rough[yards]>.25,S['paving'],S['stone'])
walk,walk_radii = lane_clearance(city_walks)
plots = []
terrace_sills = {}
for k,x,y,z,yaw in houses:
    if math.hypot(x-ox,z-oz)>WALL_RADIUS+35: continue
    kind = kinds[k]
    w,depth,_ = SIZE[kind]
    if kind.startswith('terrace_'):
        terrace_sills[len(plots)] = y
    plots.append((x,z,math.cos(yaw),math.sin(yaw),w/2,depth,FRONT.get(kind,0)))
bx,bz,bc,bt,bw,bd,bf = np.array(plots).T
lane_courts = [tuple(np.array(city_walks[index][-2:])/10) for index in COURT_ENDS]
for a,b in lane_courts:
    paving = (np.hypot(gx-a,(gz-b)*.9)+.45*ripple<4.3)&~taken[:NZ,:NX]&(any_road>5.5)
    s[paving] = S['stone']
trees = []
for court_id,(a,b) in enumerate(COURTS):
    radius = 4+court_id%4
    turf = (np.hypot(gx-a,(gz-b)*.90)+.65*ripple<radius)&(any_road>5.5)&~taken[:NZ,:NX]
    s[turf] = np.where(ripple[turf]>.55,S['grass'],S['moss'])
    dz,dx = np.mgrid[-24:25:2,-24:25:2]
    positions = np.column_stack((a+dx.ravel(),b+dz.ravel()))
    done_ = 0
    for x,z in positions[np.argsort(np.hypot(dx,dz).ravel(),kind='stable')]:
        j,i = round((z-Z0)/STEP),round((x-X0)/STEP)
        if not old[j,i] or any_road[j,i]<6.0 or math.hypot(x-a,z-b)>24: continue
        if np.any(np.linalg.norm(walk-[x,z],axis=1)<walk_radii+1.25): continue
        xoff,zoff = x-bx,z-bz
        u,v = xoff*bc-zoff*bt,xoff*bt+zoff*bc-bf
        if np.any((abs(u)<bw+1.65)&(v>-bd-1.65)&(v<1.65)): continue
        if any(math.hypot(x-u,z-v)<4.75 for u,v in trees): continue
        name = ('Neem','Banyan','Palm','Banyan')[len(trees)%4] if court_id<4 else ('Neem','Banyan','Palm','Gulmohar')[len(trees)%4]
        things.append((N[name],x,float(height(x,z))-.05,z,0,1.24 if court_id<4 else 1.04))
        trees.append((x,z))
        done_ += 1
        if done_==(3 if court_id<12 else 2): break
for number,lane in enumerate(city_walks):
    path = np.asarray(lane).reshape(-1,2)/10
    distance = np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
    for at in np.arange(24+number%7,distance[-1]-10,54):
        j = int(np.clip(distance.searchsorted(at),1,len(path)-2))
        forward = path[j+1]-path[j-1]
        normal = forward[::-1]*[-1,1]/np.linalg.norm(forward)
        for reach in (4.5,-4.5,7,-7):
            x,z = path[j]+normal*reach
            row,col = round((z-Z0)/STEP),round((x-X0)/STEP)
            if not old[row,col] or any_road[row,col]<8 or math.hypot(x-ox,z-oz)>WALL_RADIUS-7: continue
            if -73<x<28 and -18<z<74: continue
            if any(math.hypot(x-a,z-b)<12 for a,b in trees): continue
            if np.any(np.linalg.norm(walk-[x,z],axis=1)<walk_radii+1.3): continue
            u,v = (x-bx)*bc-(z-bz)*bt,(x-bx)*bt+(z-bz)*bc-bf
            if np.any((abs(u)<bw+1.65)&(v>-bd-1.65)&(v<1.65)): continue
            name = ('Banyan','Neem','Palm')[number%3]
            things.append((N[name],x,float(height(x,z))-.05,z,.4*number,1.04))
            trees.append((x,z))
            pocket = (np.hypot(gx-x,gz-z)<3.4)&(any_road>6)&~taken[:NZ,:NX]
            s[pocket] = S['moss']
            break
def court_prop(name,x,z,yaw=0,scale=1,at_y=None):
    if name not in sorts: sorts.append(name)
    RANGES.setdefault(name,26)
    if at_y is not None:
        RANGES[name] = min(RANGES[name],22)
    things.append((sorts.index(name),float(x),float(height(x,z) if at_y is None else at_y),float(z),yaw,scale))

# A market and shaded paved pockets outside the authored stunt circuit.
court_centres = [(-103,104),(-77,79),(-79,121),(-135,129),(-167,60),(-171,-75),
                 (-104,-38),(-96,-146),(-64,-203),(-9,-194),(66,-194),(101,-156),
                 (155,-176),(209,-137),(218,-88),(205,-46),(214,37),(195,82),
                 (177,126),(133,164),(70,173),(9,175),(-48,166),(-124,137),(-141,66)]
for number,(a,b) in enumerate(court_centres):
    room = (np.hypot((gx-a)*.88,gz-b)<7+number%4)&~taken[:NZ,:NX]&(any_road>6)
    s[room] = S['moss']
market = (np.hypot((gx+92)*.83,gz-90)<15)&(gz>72)&~taken[:NZ,:NX]
s[market] = S['stone']
print('Old City court and street trees',len(trees))
grow(courtyard,.18,'Hibiscus Grass',5,low=True)
grow(sandbar & (d>15),.16,'Coconut Coconut Palm Neem',6,(.86,1.18))
garden_edge = (blur(gardens.astype(float), 10)>.12)&~gardens
grow((wall_edge|garden_edge)&old,.21,'Neem Palm Gulmohar',7,(.72,1.05))
wild = green & ~built; J = s == S['jungle']
grow((falls > 20) & (falls < 52) & (slope < 1), .38, 'Bracken Fern Hibiscus Boulder', 4, low=True)
yard = (fort < 113) & (court > 18) & green
grow(yard,.085,'Neem Gulmohar Banyan',8)
grow(yard,.46,'Bracken Grass Hibiscus Fern Grass',4,low=True)
meadow = (approach < 165) & (fort > 145) & (PZ < 276) & (PZ > 143)
grow(meadow & green, .24, 'Neem Banyan Pine JungleTree', 9)
grow(meadow, .33, 'Bracken Hibiscus Fern Boulder Bracken', 3, low=True)
density = step(.21,.86,canopy)*step(.03,.37,forest)
grow(J, (.36+.24*dark)*density, 'JungleTree Neem JungleTree Banyan Neem Banyan Neem JungleTree Gulmohar Neem Gulmohar JungleTree', 7, (.8, 1.35)); grow(J, .31*density, 'Bracken Bracken Fern Banana Bracken Hibiscus', 3, low=True)
fringe = wild & ~J & (forest>.002) & (slope<.66)
grow(fringe, .012+.14*step(.03,.56,canopy), 'Neem JungleTree Banyan Coconut Gulmohar', 7)
grow(wild & north & ~J & ~fringe, .24*dark, 'Pine Neem JungleTree Pine Banyan Neem JungleTree Gulmohar'); grow(wild & north & ~J, .07, 'Bracken Fern Hibiscus Grass Boulder Fern', 3, low=True)
tufts = step(-.28,.58,noise(15,211)+.46*ripple)
bank = wet & (h>SEA+.22) & (h<SEA+2.7)
grow(bank, .035+.44*tufts, 'Mangrove Mangrove Mangrove Coconut JungleTree', 6, (.84,1.34))
grow(wild & wet & ~bank, .12*tufts, 'Mangrove Coconut JungleTree')
grow(((s == S['mud']) | wild) & wet, .11+.22*tufts, 'Reed Reed Reed Banana Bracken', 3, low=True)
grow(wild & ~north & ~wet, .20*dark, 'Neem Coconut Coconut Gulmohar JungleTree Neem Palm Coconut Banyan'); grow(wild & ~north, .06, 'Hibiscus Fern Grass Banana Bracken', 3, low=True)
grow((s == S['sand']) & (d > 16), .05, 'Coconut', 5, (.75, 1.15)); grow(np.isin(s, [S['ripe'], S['green']]), .004, 'Coconut'); grow(area['farms'] & (s == S['grass']), .09, 'Coconut Neem Banana Palm'); grow(area['city'] & (s == S['grass']), .05, 'Neem Palm Gulmohar Palm', 4); grow(area['city'] & (s == S['grass']), .05, 'Hibiscus Grass', 3, low=True)
grow((s == S['rock']) & north & (h > 8), .05, 'Pine Fern Bracken Boulder', 6, low=True)
grow(fort_ledges, .28, 'Pine RoundBush Bracken Fern', 7, (.75, 1.15), low=True)
grow((fort > 155) & (fort < 300) & (approach > 25) & (slope > .42) & (slope < 1.1), .10, 'Boulder RoundBush Bracken', 7, (.75, 1.2), low=True)
# The raised centre in the road mesh rises from .25 to .55 m above its kerb datum.
# Follow the local road tangent so the trees stay in rows on bends.
for road in roads:
    if not (road['name'].startswith('city_') or road['name'] in ('west_east','north_south','ring','old_city_north','old_city_south')): continue
    line = road['p']
    for i in range(2,len(line)-2,3 if road['name'] in ('north_south','west_east') else 4):
        tangent = line[i+1]-line[i-1]
        normal = np.array([-tangent[1],tangent[0]])/np.linalg.norm(tangent)
        for sign in (-1,1):
            x,z = line[i]+normal*sign*(road['wide']/2+7)
            row,col = round((z-Z0)/STEP),round((x-X0)/STEP)
            if not ((city[row,col] or old[row,col] or green[row,col] or J[row,col]) and free[row,col] and 3<any_road[row,col]<12): continue
            if not claim(x,z,6,6,0) or done[row,col]: continue
            species = 'Palm' if road['name'] in ('ring','west_east') else 'Neem'
            things.append((N[species], x, float(height(x,z))-.05, z, i%6, .8))
            done[row,col] = True
# Plant the perimeter away from the runway and the clear approach at either end.
fence = area['airport'] & (far_from(~area['airport'])<16) & (abs(PZ-1039)>19) & green
grow(fence, .21, 'Palm Neem Coconut', 10, (.78,1.05))
grow(fence, .33, 'Hibiscus Bracken', 7, low=True)
for centre, radius in ROUND:
    x, z = min((j['pos'] for j in junctions),key=lambda p: np.linalg.norm(np.array(p)-W(*centre)))
    deck = min((np.hypot(p[:,0]-x,p[:,1]-z).min(), y[np.hypot(p[:,0]-x,p[:,1]-z).argmin()]) for p,y in laid)[1]
    things.append((N['Palm'], x, deck+.64, z, 0, .85))
    for angle in np.arange(8)*math.pi/4:
        radius_ = (radius*.4-.4)*.66
        things.append((N['Hibiscus'], x+radius_*math.sin(angle), deck+.44, z+radius_*math.cos(angle), angle, .92))
for name, x, z, yaw in garden_props:
    things.append((N[name], x, float(height(x, z))-.025, z, yaw, 1))
# Reuse undergrowth hidden under the densest canopy before adding plants.
# Exclude rocks, garden ornaments and aquatic reeds from the movable pool.
shade = blur((done & J).astype(float), 15)
move = []
for index, (kind, x, _, z, _, _) in enumerate(things):
    if sorts[kind] not in ('Bracken','Fern','Hibiscus','Banana'): continue
    j, i = round((z-Z0)/STEP), round((x-X0)/STEP)
    if shade[j,i]>.48 and any_road[j,i]>85: move.append(index)
# Select broad patches of roadside and sloping grass, leaving open gaps
# around junctions and field entrances. Prefer green areas in the drawing.
verge = (any_road>9)&(any_road<36)
hillside = (slope>.085)&(slope<.68)&(any_road<160)
patch = noise(26, 280)+.6*noise(67, 282)
candidates = free & wild & ~done & (verge|hillside) & (any_road>9) & (patch>-.24)
candidates &= (fort>125) & ~wet & (d>16) & (slope<.7)
weights = (.32+.68*dark+.43*verge)*np.clip(1+patch,.1,2)
score = rnd.exponential(size=h.shape)/weights
budget = 21700-len(things)
sites = np.flatnonzero(candidates)
added = moved = 0
for index in sites[np.argsort(score.flat[sites])]:
    if not move and added>=budget: break
    j,i = divmod(index,NX)
    x,z = gx[j,i]+rnd.uniform(-2,2), gz[j,i]+rnd.uniform(-2,2)
    row,col = int((z-Z0)/5),int((x-X0)/5)
    if full[row,col] or taken[row-1:row+2,col-1:col+2].any(): continue
    slot = move.pop() if move else None
    if slot is not None:
        kind = things[slot][0]
    else:
        names = ('Neem','Gulmohar','Banyan','Hibiscus','Bracken','Fern') if h[j,i]<45 else ('Pine','Neem','Fern','Bracken')
        kind = N[rnd.choice(names)]
    obj = (kind,x,float(height(x,z))-.06,z,rnd.uniform(0,math.tau),rnd.uniform(.76,1.16))
    if slot is not None:
        things[slot] = obj
        moved += 1
    else:
        things.append(obj)
        added += 1
print('Road and slope planting', moved, 'moved,', added, 'added')
# Keep the taller jungle crowns along the roads and thin the interior.
things = [item for i,item in enumerate(things) if not (i%5==0 and item[0]<8 and
          reserve[round((item[3]-Z0)/STEP),round((item[1]-X0)/STEP)])]
dress(roads, [(*node['pos'],max(node['radius'],8)) for node in junctions], [p[-2:] for p in PLACES],
      houses,kinds,SIZE,FRONT,things,sorts,height,gx,gz,s,np.where(lake,LAKE,SEA),(fx,fz))
# Hand-place the fort's reused props. The roadside scatter rejects most
# positions inside a ruin's footprint and applies 25 m spacing to furniture.
# These small props share the island's existing batched meshes and materials.
fort_rng = np.random.default_rng(701)
fort_centres = [(-33,12),(-18,4),(2,-32),(20,-6),(35,15),(9,31)]
fort_kinds = ['Grass','Fern','Bracken','Hibiscus','StoneCairn','RuinedPillar',
              'StoneWall','TeaBasket','WaterPot','WoodCrate','Boulder','ViewBench',
              'HandCart','PaanStall','Neem']
assert all(kind in sorts for kind in fort_kinds), [kind for kind in fort_kinds if kind not in sorts]
fort_taken = [(x,z,2.1 if sorts[k] in ('ViewBench','HandCart','PaanStall','Neem') else .8)
              for k,x,_,z,_,_ in things if math.hypot(x-fx,z-fz)<77]
fort_buildings = [(x,z,14 if kinds[k]=='fort_gate' else 10 if kinds[k]=='fort_ruin' else 7)
                  for k,x,_,z,_ in houses if math.hypot(x-fx,z-fz)<90]
fort_added = Counter()
for group,(u,v) in enumerate(fort_centres):
    for slot in range(36):
        kind = fort_kinds[(slot*7+group*3)%len(fort_kinds)]
        if kind=='Neem' and slot%5: kind='Hibiscus'
        radius = 3.7 if kind=='Neem' else 2.1 if kind in ('PaanStall','HandCart','ViewBench') else .95 if kind in ('StoneWall','Boulder') else .55
        for attempt in range(80):
            angle = float(fort_rng.uniform(-math.pi,math.pi))
            distance = float(fort_rng.uniform(2,15))
            x,z = fx+u+math.sin(angle)*distance, fz+v+math.cos(angle)*distance
            if math.hypot(x-(fx+27),z-(fz-13))>59 or math.hypot(x-fx,z-fz)>70: continue
            j,i = round((z-Z0)/STEP),round((x-X0)/STEP)
            if any_road[j,i]<5 or fort_paths[j,i] or h[j,i]<SEA+1: continue
            if any(math.hypot(x-a,z-b)<r+radius+1 for a,b,r in fort_buildings): continue
            if any(math.hypot(x-a,z-b)<r+radius+.4 for a,b,r in fort_taken): continue
            things.append((sorts.index(kind),x,float(height(x,z)),z,angle,1.))
            fort_taken.append((x,z,radius))
            fort_added[kind]+=1
            break
print('Fort forced furniture',sum(fort_added.values()),dict(fort_added))
slopes = decorate(roads,things,sorts,houses,kinds,SIZE,height,(gx,gz),field,area['wetland'],pool_weight>.42,
                  np.where(to_lake<20,LAKE,SEA),any_road,RANGES)
# Save space first on undergrowth away from streets. Keep all the
# crowns in the reserve, coastal rock silhouettes and garden plantings.
leaves = {N[k] for k in ('Banana','Bracken','Fern','Hibiscus','Grass')}
extra_lilies = sum(sorts[t[0]]=='LotusPads' for t in things)-150
if extra_lilies>0:
    understory = [i for i,(k,x,_,z,*_) in enumerate(things) if k in leaves and
                  wet[round((z-Z0)/STEP),round((x-X0)/STEP)]]
    spent = set(understory[::max(1,len(understory)//extra_lilies)][:extra_lilies])
    things = [item for i,item in enumerate(things) if i not in spent]
candidates = []
for index,(k,x,_,z,*_) in enumerate(things):
    j,i = round((z-Z0)/STEP),round((x-X0)/STEP)
    if any_road[j,i]<16 or gardens[j,i] or fort[j,i]<120: continue
    if k in leaves or (k<8 and not J[j,i] and not reserve[j,i] and green[j,i]):
        candidates.append((index,1 if k in leaves else .24))
plants = sum(t[0]<N['StoneLion'] or sorts[t[0]] in PLANTS for t in things)
if plants>24000:
    ids,weights = np.array(candidates).T
    drop = set(rnd.choice(ids,plants-24000,replace=False,p=weights/weights.sum()))
    things = [item for i,item in enumerate(things) if i not in drop]
by_name = {q['name']: q for q in roads}
for node in junctions:
    node['arcs'] = outline(node,by_name)
    town = district('',*pixels(*node['pos'])) in TOWNS or len(node['arms'])>1
    node['town'] = town
    for name,i,sign in node['arms']:
        road = by_name[name]
        if town:
            for j in range(i,i+sign*3,sign): road['edges'][j] |= 32
            if [i,sign] not in road['marks']: road['marks'].append([i,sign])
        else:
            road['edges'][i] &= ~32
paths = walks(roads,things,sorts,slopes,RANGES)
road_pitch = markings(roads,junctions,[p[-2:] for p in PLACES],things,sorts)
furnish(things,sorts,RANGES,roads,houses,kinds,SIZE,height)
# Carry changes in soil and vegetation across the long views. Use the
# original colour samples to break the hard outlines of district masks.
open_ground = (any_road>3)&~block&~gardens&(h>SEA+.1)&~lake
grassland = open_ground & np.isin(s,[S['grass'],S['moss'],S['jungle']])
# Preserve the flagstone paths while breaking up bare hilltops.
court = open_ground & (fort<66) & ~fort_paths & (any_road>5)
s[court & (ripple>-.3)] = S['moss']
s[court & (ripple>.48) & (tufts<.46)] = S['soil']
s[open_ground & (fort<83) & (s==S['rock']) & (ripple<.35)] = S['moss']
s[grassland & (fort<78) & (r>g-8)] = S['stone']
s[open_ground & (PZ<280) & (s==S['rock']) & (slope<.32) & (ripple<.42)] = S['moss']
s[open_ground & (PZ>1090) & (s==S['rock']) & (slope<.36) & (d>28)] = S['grass']
s[open_ground & (PZ>1090) & (s==S['sand']) & (d>14) & (stony>.08)] = S['moss']
s[grassland & (PZ<265) & (slope>.39) & (stony>.14)] = S['rock']
s[grassland & (falls<55) & (slope<.45)] = S['moss']
# Round hilltops wear moss and low jungle in broken patches, or they look like bare domes.
hilltop = open_ground & (PZ<330) & (s==S['rock']) & (any_road>8)
clothed = .6*ripple+.4*(2*tufts-1)
s[hilltop & (clothed>-.12) & (slope<1.1)] = S['moss']
s[hilltop & (clothed>.3) & (slope<.8)] = S['jungle']
s[grassland & (to_lake<60) & (slope<.4) & (r>g-15)] = S['gravel']
s[grassland & (below_dam<32) & (dam_axis>0)] = S['stone']
s[grassland & (forest>.08) & (stream<25)] = S['moss']
s[grassland & reserve & (canopy>.63) & (stream>25)] = S['jungle']
s[grassland & area['tea'] & (slope<.4)] = S['tea']
s[open_ground & field & (bund>.54)] = S['soil']
s[open_ground & field & (bund<.4) & (course%3<1) & (s==S['green'])] = S['tea']
s[open_ground & old & (s==S['paving']) & (ripple<-.35)] = S['stone']
s[open_ground & city & (pitch>110) & (s==S['concrete']) & (g>r+8)] = S['grass']
s[open_ground & (pitch<85)] = S['green']
s[open_ground & area['port'] & (s==S['concrete']) & (d<24)] = S['stone']
s[open_ground & area['industry'] & (s==S['concrete']) & (ripple>.26)] = S['gravel']
s[grassland & wet & (h<-.85)] = S['mud']
s[grassland & wet & (h>=-.85)] = S['moss']
s[grassland & (PZ>1130) & (d<24) & (stony>.18)] = S['rock']
s[grassland & (PZ>1190) & (d<21) & (stony<.1)] = S['sand']
s[open_ground & sandbar & (d<21+4*ripple)] = S['sand']
s[open_ground & sandbar & (d>27) & (dark>.36)] = S['jungle']
# Keep the grass strips between taxiways, including the narrow infield.
s[area['airport'] & (PZ>1006) & (PZ<1026) & (any_road>3)] = S['grass']
s[area['airport'] & (PZ>1053) & (any_road>3)] = S['grass']

bank_wet = blur((wet & (h<SEA+.18)).astype(float),18)
marsh_verge = wet & (any_road>8)&~taken[:NZ,:NX]&(h>SEA+.12)&(bank_wet>.05)
fringe_marsh = blur(wet.astype(float),42)+.17*ripple
open_marsh = (fringe_marsh>.36)&(any_road>8)&~taken[:NZ,:NX]&(h>SEA+.12)&(h<SEA+5.3)
s[open_marsh & (tufts>.56)] = S['moss']
s[open_marsh & (tufts<.31) & (bank_wet<.2)] = S['grass']
s[open_marsh & (tufts>.31) & (tufts<.44) & (bank_wet>.09)] = S['mud']
s[marsh_verge & (tufts>.52)] = S['moss']
s[marsh_verge & (bank_wet>.28)&(tufts<.28)] = S['mud']

# Loose rock collects at the feet of the placed cliffs. Each apron widens
# downhill and fades into soil; the curved mask avoids a square footprint.
noise_fan = noise(10, 731)
for kind,x,_,z,_,size in things:
    if int(kind) not in (N['CliffTall'], N['CliffWide']): continue
    j, i = int(round((z-Z0)/STEP)), int(round((x-X0)/STEP))
    if not (4 <= j < NZ-4 and 4 <= i < NX-4): continue
    dz, dx = -rise_z[j,i], -rise_x[j,i]
    length = math.hypot(dx,dz)
    if length < .04: continue
    dx, dz = dx/length, dz/length
    radius = min(8, max(4, int(2.4*size+3)))
    part = np.s_[max(0,j-radius):min(NZ,j+radius+1), max(0,i-radius):min(NX,i+radius+1)]
    zz, xx = np.mgrid[part]
    along = ((xx-i)*dx+(zz-j)*dz)*STEP
    across = ((xx-i)*dz-(zz-j)*dx)*STEP
    width = 5.0+2.8*size+.25*np.maximum(along,0)
    fan = (along > 1) & (along < 11+5*size) & (np.abs(across) < width)
    fan &= (along/(11+5*size))**2+(across/width)**2 < 1.15
    fan &= (any_road[part]>8) & ~built[part] & ~lake[part] & (d[part]>12)
    fan &= np.isin(s[part], [S['grass'],S['moss'],S['soil'],S['gravel'],S['rock']])
    edge = noise_fan[part]
    fan &= edge+.45 > .23*np.maximum(along,0)/(11+5*size)
    patch = s[part]
    patch[fan & (along < 4+2*size)] = S['gravel']
    patch[fan & (along >= 4+2*size) & (edge < .25)] = S['soil']
    patch[fan & (along >= 4+2*size) & (edge >= .25)] = S['gravel']

# Let bare stone, loose sand and crop headlands break into nearby
# ground over an irregular band. The authored yards and road pads
# keep their existing surfaces. Grid tiles and deck levels are intact.
surface = s.copy()
band = 10 + 10*step(-.38,.51,noise(21,673)+.24*ripple)
can_blend = ~old & ~gardens & ~apron & ~forecourt & ~taken[:NZ,:NX] & (any_road>6) & (h>SEA+.16) & ~lake
falloff = np.zeros_like(h)
for soft,hard,middle in [
        (('grass','jungle'),('rock','stone'),'moss'),
        (('grass','moss'),('sand',),'ripe'),   # dry beach grass
        (('ripe','green'),('stone','concrete','paving'),'grass'),
        (('grass','moss'),('concrete','paving'),'gravel')]:
    touches = np.isin(surface,[S[name] for name in hard])
    soft_side = can_blend & np.isin(surface,[S[name] for name in soft])
    distance = np.full_like(h,21.)
    for dz in range(-4,5):
        for dx in range(-4,5):
            reach = math.hypot(dx,dz)*STEP
            if 0<reach<=20:
                neighbour = np.roll(touches,(dz,dx),axis=(0,1))
                distance[neighbour & soft_side] = np.minimum(distance[neighbour & soft_side],reach)
    fade = np.where(soft_side,step(band,0,distance),0)
    falloff = np.maximum(falloff,fade)
    # Lawns of the new city meet the paving directly. A strip there would join up into bare fields.
    if middle=='gravel': soft_side = soft_side & ~area['city']
    s[soft_side & (fade>(.12 if middle in ('moss','grass') else .5))] = S[middle]

# Shape existing crowns rather than adding more objects to a busy cell.
for index,(k,x,y,z,yaw,scale) in enumerate(things):
    if k>=19 or (abs(x)<=150 and abs(z)<=150): continue
    j,i = round((z-Z0)/STEP),round((x-X0)/STEP)
    u,v = pixels(x,z)
    if any_road[j,i]<7: continue
    if wet[j,i] and marsh_verge[j,i]:
        pick = ((index*1597334677)&65535)/65536
        if k<8 or k==N['Reed'] or k in leaves:
            if k<8 and h[j,i]>SEA+1.6 and tufts[j,i]>.58 and pick>.92:
                k,scale = N['Banyan'], min(1.22,scale*1.13)
            elif k<8 and (h[j,i]<SEA+1.15 or pick<.76):
                k,scale = N['Mangrove'], min(1.55,scale*(1.15+.24*tufts[j,i]))
            elif k<8:
                k,scale = N['Coconut' if pick<.87 else 'Palm'], min(1.45,scale*1.22)
            elif k in leaves and tufts[j,i]>.65 and pick<.44 and not taken[j-1:j+2,i-1:i+2].any():
                k = N['Mangrove' if h[j,i]<SEA+1.4 or pick<.29 else 'Palm']
                scale = 1.08+.42*pick
            elif bank_wet[j,i]>.10:
                k,scale = N['Reed'], 1.12+.42*pick
            things[index]=(k,x,y,z,yaw,scale)
            continue
    # Thicken the wooded skylines from existing low planting. Keep
    # approaches open, leave cliffs bare and stay off the level pads.
    if k>=8:
        if k not in leaves or slope[j,i]>.5 or any_road[j,i]<13: continue
        if taken[j-1:j+2,i-1:i+2].any() or not free[j,i]: continue
        if v>1130 and d[j,i]>14:
            k = N['Coconut']
        elif v<260 and fort[j,i]>85 and falls[j,i]>19 and dark[j,i]>.28:
            pick = ((index*2654435761)&65535)/65536
            clump = .5+.5*ripple[j,i]
            if clump<.28 or pick>.62: continue
            if h[j,i]>72:
                k = N['Pine'] if pick<.52 else N['JungleTree']
            elif h[j,i]>42:
                k = N['Pine'] if pick<.34 else N['Neem'] if pick<.68 else N['JungleTree']
            else:
                k = N['Banyan'] if pick<.24 else N['Neem'] if pick<.66 else N['JungleTree']
            fade = max(0.,min(1.,(any_road[j,i]-11)/14.))
            scale = (.92+.68*clump+.28*pick)*(.78+.22*fade)
            yaw = (pick*math.tau)
        elif wet[j,i] and index%3==0:
            k = N['Mangrove']
        elif to_lake[j,i]<80 and index%3==0:
            k = N['Neem']
        else: continue
        if not (v<260 and fort[j,i]>85 and falls[j,i]>19 and dark[j,i]>.28):
            scale = .9
    if forest[j,i]>.05:
        # Palms show above the broadleaf canopy in pockets and along
        # the winding stream. Flowering crowns are occasional accents.
        pick = ((index*2654435761)&65535)/65536
        if k==N['Gulmohar'] and pick>.13:
            k = N[('Neem','Banyan','JungleTree')[index%3]]
        if k!=N['Gulmohar'] and pick<(.14+.12*(stream[j,i]<32)+.08*(ripple[j,i]>.35)):
            k = N['Palm'] if index%4 else N['Coconut']
        if k in (N['Palm'],N['Coconut']):
            scale *= (1.44+.55*pick) if ripple[j,i]>.42 and index%5<2 else (1.19+.30*pick)
        else:
            scale *= (.97+.27*pick) if canopy[j,i]>.66 else (.80+.23*pick)
    elif sandbar[j,i]:
        k = N['Coconut'] if v<690 else N['Palm']
        scale *= 1.12 if d[j,i]>24 else .85
    elif wet[j,i] and h[j,i]<.55:
        k = N['Mangrove']
        scale *= .89
    elif v>1190:
        k = N['Coconut'] if u<520 else N['Palm'] if u<750 else N['Neem']
        scale *= .82 if u>750 else 1.09
    elif to_lake[j,i]<65:
        k = N['Coconut'] if u>790 else N['Neem']
        scale *= .89
    elif v<260:
        if fort[j,i]<92 or stony[j,i]>.32:
            scale *= .75
        else:
            pick = ((index*1597334677)&65535)/65536
            clump = .5+.5*ripple[j,i]
            fade = max(0.,min(1.,(any_road[j,i]-7)/18.))
            if k<8:
                if h[j,i]>72:
                    k = N['Pine'] if pick<.55 else N['JungleTree']
                elif h[j,i]>42:
                    k = N['Pine'] if pick<.30 else N['Neem'] if pick<.68 else N['JungleTree']
                else:
                    k = N['Banyan'] if pick<.22 else N['Neem'] if pick<.65 else N['JungleTree']
                scale *= (1.06+.48*clump+.26*pick)*(.76+.24*fade)
                yaw = (pick*math.tau)
            else:
                scale *= (.90+.22*clump)*(.72+.28*fade)
    elif area['farms'][j,i] or area['industry'][j,i] or area['port'][j,i]:
        scale *= .84
    things[index]=(k,x,y,z,yaw,scale)

things = [obj for i,obj in enumerate(things) if not (
    obj[0] in leaves | {N['Reed']} and abs(obj[1])>150 and
    ((i*2654435761)&65535)/65536 < .56*falloff[round((obj[3]-Z0)/STEP),round((obj[1]-X0)/STEP)])]
things = [obj for i,obj in enumerate(things) if not (
    obj[0] in leaves and pixels(obj[1],obj[3])[1]<260 and
    fort[round((obj[3]-Z0)/STEP),round((obj[1]-X0)/STEP)]>88 and
    any_road[round((obj[3]-Z0)/STEP),round((obj[1]-X0)/STEP)]<24 and
    ((i*2246822519)&65535)/65536 < .45*max(0.,1.-(any_road[round((obj[3]-Z0)/STEP),round((obj[1]-X0)/STEP)]-7)/17.))]

markets.clear(roads,things,houses,kinds)
# Keep rocks clear of the ring-road burger shop customer counter.
things[:] = [obj for obj in things if not (
    sorts[obj[0]] in FOOT and any(
        kinds[k] in markets.SHOPS and math.hypot(obj[1]-hx, obj[3]-hz) < 10+FOOT[sorts[obj[0]]]*obj[5]
        for k, hx, _, hz, _ in houses))]
fittings,tolls = markets.furnish(plaza_sites,roads,houses,kinds,SIZE,things,sorts,height)
reuse.furnish(dict(kinds=kinds,sorts=sorts,sizes=SIZE,roads=roads,prop_ranges=RANGES,
                   rounds=[[*q['pos'],q['y'],q['radius']] for q in junctions if q['radius']>=12]),
              things,height,houses,(gx,gz),h,np.where(to_lake<20,LAKE,SEA),any_road)
industry.furnish(sorts, things, W, height, houses, kinds, any_road, X0, Z0, STEP)
# Furnish the courts after roadside fixtures so they never choose the
# same prop position. Leave clear approaches to the surrounding doors.
decoration = ('Bench','TulsiPot','LeafPot','MarketStall','BushPot','PaanStall','NoticeWall','CattleTrough')
court_objects = 0
for number,(a,b) in enumerate([*court_centres,*lane_courts]):
    near_objects = [(sorts[k],px,pz,scale) for k,px,_,pz,_,scale in things
                    if math.hypot(px-a,pz-b)<53]
    offsets = [(x,z) for x in range(-12,13,2) for z in range(-12,13,2)]
    options = sorted(offsets,key=lambda p: math.hypot(*p))
    for dx,dz in options:
        x,z = a+dx,b+dz
        j,i = round((z-Z0)/STEP),round((x-X0)/STEP)
        if any_road[j,i]<6 or not old[j,i] or math.dist((x,z),(40,0))<27: continue
        if np.min(np.linalg.norm(walk-[x,z],axis=1))<3.45: continue
        u,v = (x-bx)*bc-(z-bz)*bt,(x-bx)*bt+(z-bz)*bc-bf
        if np.any((abs(u)<bw+1.25)&(v>-bd-1.25)&(v<2.75)): continue
        if any(math.dist((x,z),(px,pz))<max(1.8,1.3*scale) for _,px,pz,scale in near_objects): continue
        if np.ptp(height(np.array([x-1,x+1]),np.array([z-1,z+1])))>.32: continue
        for offset in range(len(decoration)):
            name = decoration[(number+offset)%len(decoration)]
            if not any(other==name and math.dist((x,z),(px,pz))<26 for other,px,pz,_ in near_objects):
                court_prop(name,x,z,number*.58)
                court_objects += 1
                break
        else:
            continue
        break
from quarters import furnish_lanes
group_count, object_count = furnish_lanes(city_walks,things,sorts,plots,trees,height,
                                          (X0,Z0),STEP,any_road,old,court_prop,terrace_sills)
print('Old City lane groups',group_count,'objects',object_count)
print('Old City courtyard furnishings',court_objects)
blocked = set()
for index,(k,x,_,z,_,size) in enumerate(things):
    if math.hypot(x-ox,z-oz)>WALL_RADIUS+5:
        continue
    radius = TREE_TRUNK_RADIUS.get(sorts[k],1.5 if sorts[k]=='CycleRickshaw' else 0)
    if radius and np.any(np.linalg.norm(walk-[x,z],axis=1)<walk_radii+size*radius+.18):
        blocked.add(index)
things = [item for i,item in enumerate(things) if i not in blocked]
print('Old City trunks and rickshaws cleared from paths',len(blocked))
# ---------- write
OUT.mkdir(parents=True, exist_ok=True); hi = h.astype('<f4'); (OUT/'ground.bin').write_bytes(hi.tobytes()+(s | np.where(blur(lake.astype(float), 14) > .06, 128, 0).astype(np.uint8)).tobytes()); order = sorted(things, key=lambda t: (int((t[1]-X0)//250), int((t[3]-Z0)//250)))
# The land that hides things behind it (world/cover.gd): a point every 25 m, never above the ground the game shows, near (5 m) or far (50 m)
far = hi[::10, ::10]; J, I = np.mgrid[:NZ, :NX]; j, i = np.minimum(J//10, far.shape[0]-2), np.minimum(I//10, far.shape[1]-2); v, u = J/10-j, I/10-i; a, b, c, e = far[j, i], far[j, i+1], far[j+1, i], far[j+1, i+1]
low = np.pad(np.minimum(hi, np.where(u+v <= 1, a+(b-a)*u+(c-a)*v, e+(c-e)*(1-u)+(b-e)*(1-v))), 5, 'edge'); low = np.lib.stride_tricks.sliding_window_view(low, (11, 11))[::5, ::5].min((2, 3))-1; (OUT/'cover.bin').write_bytes(low.astype('<f4').tobytes())
# Runtime group reach includes the distance from the first instance
# to its furthest neighbour. Start each group near its centre.
def centre_first(items):
    groups = {}
    for item in items:
        groups.setdefault((item[0],item[1]//62.5,item[3]//62.5),[]).append(item)
    for group in groups.values():
        if len(group)>2:
            xyz = np.array(group)[:,1:4]
            first = np.linalg.norm(xyz[:,None]-xyz,axis=2).max(1).argmin()
            group[0],group[first] = group[first],group[0]
        yield from group
order = list(centre_first(order))
houses = list(centre_first(houses))
def skirt(q):   # how deep the bank of a road must reach on both sides
    t = np.gradient(q['p'], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; o = q['wide']/2+2.6; return [np.minimum(height(q['p'][:, 0]+n*t[:, 1]*o, q['p'][:, 1]-n*t[:, 0]*o)-.25, q['y']-.5) for n in (1, -1)]
def pack(q): a, c = skirt(q); return dict(name=q['name'],toll=q.get('toll',-100),trucks=q.get('trucks',[]),markets=q.get('markets',[]),steps=q.get('steps',[]),cuts=q['cuts'],marks=q['marks'], edges=q['edges'], wide=q['wide'], line=f(np.column_stack([q['p'][:, 0], q['y'], q['p'][:, 1], a, c]),3), bridge=[int(v) for v in np.flatnonzero(q['bridge'])], skip=[int(v) for v in np.flatnonzero(q['block'])])
lv = lambda x, y: min((np.hypot(p[:, 0]-W(x, y)[0], p[:, 1]-W(x, y)[1]).min(), float(v[np.hypot(p[:, 0]-W(x, y)[0], p[:, 1]-W(x, y)[1]).argmin()])) for p, v in laid)[1]
# Face down the carriageway towards the district. At a dead end look
# back along the route, except for the fort courtyard and lighthouse.
def arrival_yaw(place):
    name,x,z,_,a,b = place
    if name in ('Hill fort','Lighthouse'): return math.atan2(a-x,b-z)
    line = min((q['p'] for q in roads),key=lambda p: np.linalg.norm(p-[a,b],axis=1).min())
    i = np.linalg.norm(line-[a,b],axis=1).argmin()
    direction = line[min(i+2,len(line)-1)]-line[max(i-2,0)]
    if i>=len(line)-3 or (i>2 and direction@[x-a,z-b]<0): direction = -direction
    return round(math.atan2(*(-direction)),6)
# Encode the columns needed by each water row. Keep both triangles of
# every shoreline cell, sample the light shelf every 20 m and span the
# rest with long triangles. Include the map boundary and the centre so
# even the longest gap fits in a byte. A zero terminates each row.
def water_rows():
    import base64
    wet = h<SEA
    crossing = (wet[:-1,:-1]!=wet[:-1,1:]) | (wet[:-1,:-1]!=wet[1:,:-1]) | (wet[:-1,:-1]!=wet[1:,1:])
    # The same shelf samples must occur on adjacent rows. Keep one
    # deep sample past both ends so a long triangle never fades across
    # the open sea all the way to the map boundary.
    shelf = wet & (h>SEA-5.3)
    band = np.lib.stride_tricks.sliding_window_view(np.pad(shelf,((1,1),(4,4))), (3,9)).any((2,3))
    use = (band & (I%4==0)) | (wet & (h>SEA-.38))
    for i in (0,1):
        for j in (0,1):
            use[j:j+NZ-1,i:i+NX-1] |= crossing
    use[:,::225] = True
    use[:,-1] = True
    rows = bytearray()
    for row in use:
        offsets = np.diff(np.flatnonzero(row),prepend=-1)
        assert offsets.max()<=255
        rows.extend(offsets.astype('u1').tobytes())
        rows.append(0)
    return base64.b64encode(rows).decode()
bounds = np.argwhere(blur(lake.astype(float),14)>.06)
street_data = dict(roads=[pack(q) for q in roads],places=PLACES,junctions=junctions,
                   kinds=kinds,sizes=SIZE,sorts=sorts)
fixtures(street_data,order,height,houses)
order = list(centre_first(order))
T = np.array(order, np.float32); H = np.array(houses, np.float32); (OUT/'things.bin').write_bytes(T.astype('<f4').tobytes()+H.astype('<f4').tobytes())
data = dict(old_city_terrain=True,village_walks=[pack_walk(np.rint(path*10).astype(int).ravel())
                                               for path in rural_walks],
            city_walks=[pack_walk(lane) for lane in city_walks],city_widths=[pack_widths(row) for row in walk_widths(city_walks,plots,SIZE)],fittings={i:fittings[q] for i,q in enumerate(order) if q in fittings},wires=street_data['wires'],boards=tolls+street_data['boards'],water_rows=water_rows(),lake_bounds=[*bounds.min(0).tolist(),*bounds.max(0).tolist()],lanes=lanes(roads,junctions),footpaths=paths,tilt={i:slopes[t] for i,t in enumerate(order) if t in slopes},mark_pitch={i:road_pitch[t] for i,t in enumerate(order) if t in road_pitch},arrival_yaw=list(map(arrival_yaw,PLACES)),junctions=junctions,prop_ranges=RANGES,origin=[X0, Z0], step=STEP, gap=GAP, size=[NX, NZ], sea=SEA, lake=LAKE, surfaces=SURFACES, roads=street_data['roads'], rounds=[[*node['pos'],node['y'],node['radius']] for node in junctions if node['radius']>=12], rivers=[dict(wide=q['wide'], spill=q.get('spill',False), line=f(np.column_stack([q['p'][:, 0], q['y'], q['p'][:, 1]]))) for q in rivers], places=PLACES, kinds=kinds, sizes={k: SIZE[k] for k in [*kinds,'haveli','garage','sweet_shop','apartment']}, houses=len(H), sorts=sorts, things=len(T))
(ROOT/'app/src/places.json').write_text(json.dumps(dict(metresPerPixel=METRES_PER_PIXEL, places=[[p[0], *map(round, pixels(p[4], p[5]))] for p in PLACES])))   # for the map in the app, in picture pixels
(OUT/'island.json').write_text(json.dumps(data, separators=(',', ':')))
COLOR = np.array([(88, 128, 48), (214, 178, 114), (38, 91, 39), (84, 56, 34), (104, 98, 92), (96, 104, 60), (120, 106, 92), (118, 74, 46), (48, 48, 52), (158, 150, 136), (160, 92, 68), (112, 104, 92), (170, 146, 44), (66, 96, 60), (92, 138, 44), (40, 84, 72)], float)
img = COLOR[s]*np.clip(1+(np.gradient(h, axis=1)*.05+np.gradient(h, axis=0)*.05), .5, 1.5)[..., None]; img = np.where((h < SEA)[..., None], np.array([20, 90, 150])+np.clip(h, -14, 0)[..., None]*3, img); img[lake] = (30, 100, 150); big = np.repeat(np.repeat(np.clip(img, 0, 255), 2, 0), 2, 1).astype(np.uint8)
def dot(x, z, c, k=1): i, j = int((x-X0)/STEP*2), int((z-Z0)/STEP*2); big[max(j-k, 0):j+k+1, max(i-k, 0):i+k+1] = c
for river in rivers:
    for x, z in river['p']:
        dot(x, z, (48, 144, 184), round(river['wide']/STEP))
for t in order: dot(t[1], t[3], (30, 70, 24) if t[0] not in (8, 9, 10, 11) else (90, 84, 80), 0)
for q in roads: [dot(x, z, (235, 200, 140) if not v else (255, 90, 90), 1) for (x, z), v in zip(q['p'], q['bridge'])]
# Show model footprints at the preview scale, including the centre-pivot pitch.
for k,x,y,z,yaw in houses:
    name = kinds[k]
    w,depth,high = SIZE[name]
    c,t = math.cos(yaw),math.sin(yaw)
    radius = int(math.hypot(w,depth)*2/STEP)+2
    i,j = int((x-X0)*2/STEP),int((z-Z0)*2/STEP)
    part = np.s_[max(0,j-radius):j+radius+1,max(0,i-radius):i+radius+1]
    rows,cols = np.mgrid[part]
    dx,dz = cols*STEP/2+X0-x,rows*STEP/2+Z0-z
    if name=='cricket_ground':
        big[part][dx*dx+dz*dz<87**2] = (85,143,53)
        big[part][(abs(dx)<11)&(abs(dz)<3)] = (214,178,114)
        continue
    mask = (abs(dx*c-dz*t)<=w/2)&(abs(dx*t+dz*c+depth/2-FRONT.get(name,0))<=depth/2)
    big[part][mask] = (220,100,60) if high<15 else (240,240,250)
raw = b''.join(b'\0'+row.tobytes() for row in big); chunk = lambda n, c: len(c).to_bytes(4, 'big')+n+c+zlib.crc32(n+c).to_bytes(4, 'big')
(ROOT/'tmp/island.png').write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', big.shape[1].to_bytes(4, 'big')+big.shape[0].to_bytes(4, 'big')+b'\x08\x02\0\0\0')+chunk(b'IDAT', zlib.compress(raw, 6))+chunk(b'IEND', b''))
print('ISLAND', f'{land.sum()*STEP*STEP*1e-6:.2f} km2 land, height {h.min():.0f} to {h.max():.0f} m,', len(T), 'objects including', sum(t[0]<N['StoneLion'] or sorts[t[0]] in PLANTS for t in things), 'plants and rocks,', len(H), 'buildings,', f"{sum(len(q['p']) for q in roads)*GAP/1000:.1f} km road"); print(Counter(sorts[int(t[0])] for t in things)); print(Counter(kinds[int(k)] for k in H[:, 0])); print({q['name']: (round(float(q['y'].min())), round(float(q['y'].max())), round(float(np.abs(np.diff(q['y'])).max()/GAP), 2), int(q['bridge'].sum())) for q in roads})
