"""Small plants: pots, grass, ferns, reed, hibiscus and what hangs on walls. Used by nature.py and wild.py.
A low plant is made of bent panels that lean out from its foot all round, so it is full from every side and from above."""
import math
import numpy as np
from mathutils import Vector as V
from flora import px, pic
from plant import Plant
TAU = 2*math.pi

def wide(picture, height, box=(0, 1, 0, 1)):
    """Width in metres of a window of a picture that stands `height` tall."""
    h, w = pic[picture].shape; return height*(w*(box[1]-box[0]))/(h*(box[3]-box[2]))

def ring(p, pictures, count, path, height, turn=0, box=(0, 1, 0, 1), k=1, light=(0, 0, 0), start=1, fold=0):
    """Panels all round. path: as in Plant.petal. Every panel is a branch of its own, in uneven steps and sizes."""
    for i in range(count):
        a = turn+TAU*(i+.16*math.sin(i*2.7+turn))/count; g = 1+.07*math.sin(i*4.1+turn*3); n = pictures[i % len(pictures)]; p.branch(start+i, (0, 0, path[0][1]), height)
        p.petal(n, a, [(r*g, path[0][1]+(z-path[0][1])*g, v) for r, z, v in path], wide(n, height, box)*k, box, light, i % 2 == 1, fold)

def fern_like(name, H, pictures, low, mid):
    p = Plant(name, H, 5); L = (0, 0, -.1*H)
    ring(p, pictures, 4 if mid else 6, [(-.03*H, -.02, 1), (.34*H, .42*H, .45), (.80*H, .50*H, 0)], H*1.05, 0, k=.9, light=L)
    if not mid: ring(p, pictures, 5, [(-.03*H, -.02, 1), (.12*H, .55*H, .5), (.42*H, .97*H, 0)], H*1.1, .5, k=.85, light=L, start=7)
    else: ring(p, pictures, 3, [(-.02*H, -.02, 1), (.25*H, .95*H, 0)], H, .5, k=.9, light=L, start=7)
    p.build()
def fern(): [fern_like('Fern'+n, .6, ['Fern'], 0, bool(n)) for n in ('', '_Mid')]
def bracken(): fern_like('Bracken', 1.0, ['Bracken', 'Bracken_s'], 0, False)

def grass():
    for n in ('', '_Mid'):
        H = .75; p = Plant('Grass'+n, H, 11)
        if n: ring(p, ['Grass'], 3, [(-.02, -.02, 1), (.10, H*.5, .5), (.30, H*.93, 0)], H, 0, k=.95)
        else: ring(p, ['Grass'], 4, [(-.02, -.02, 1), (.09, H*.42, .55), (.36, H*.80, 0)], H, 0, k=.9); ring(p, ['Grass'], 4, [(0, -.02, 1), (.10, H, 0)], H, .6, k=.8, start=6)
        p.build()

def reed():
    H = 2.3; p = Plant('Reed', H, 9)
    ring(p, ['Reed', 'Reed_s'], 6, [(.05, -.03, 1), (.16, H*.5, .5), (.46, H*.93, 0)], H*.95, .2, k=.85)
    ring(p, ['Reed'], 3, [(0, -.03, 1), (.08, H, 0)], H, .7, k=.8, start=8); p.build()

def ball(p, pictures, count, foot, top, R, box, start=1, turn=0, cap=None, k=1):
    """A round bush of panels bent over it like the peel of an orange. foot, top: heights. R: widest radius."""
    h = top-foot; path = [(R*.18, foot, 1), (R*.80, foot+h*.32, .68), (R*.86, foot+h*.66, .34), (R*.30, top-h*.02, 0)]; L = (0, 0, foot+h*.35)
    ring(p, pictures, count, path, h*1.12, turn, box, k, L, start)
    if cap: n, b, size = cap; p.branch(start+count, (0, 0, foot), h); z = top-h*.10; q = [V((size*x, size*y, z-h*.07*(x+y > .5))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; p.face(q, [px(n, b[0], b[3]), px(n, b[1], b[3]), px(n, b[1], b[2]), px(n, b[0], b[2])], [.8]*4, [V((o.x, o.y, .9)) for o in q])

def hibiscus():
    H = 1.8; p = Plant('Hibiscus', H, 7); L = (0, 0, .5)
    ring(p, ['Hibiscus', 'Hibiscus_s'], 6, [(.02, -.03, 1), (.26, H*.42, .56), (.52, H*.80, .16), (.44, H*.90, 0)], H*.95, .1, k=.72, light=L)
    ring(p, ['Hibiscus'], 3, [(0, -.03, 1), (.16, H*.62, .38), (.02, H, 0)], H, .5, k=.75, light=L, start=8); p.build()

def pot(n, H, rim):
    """The pot is turned from the outline of its own picture and wears that picture from both sides."""
    p = Plant(n, H, 3); f = pic[n]; h, w = f.shape; k = H/h; prof = []; mid = np.flatnonzero(f[int(h*.8)]); c0 = (mid[0]+mid[-1])/2; S = 12
    for y in np.linspace(h*rim, h-1, 8).astype(int)[::-1]: q = np.flatnonzero(f[y]); prof.append(((h-1-y)*k, (q[-1]-q[0]+1)/2*k*.985))
    at = lambda i, j: V((math.cos(TAU*j/S)*prof[i][1], math.sin(TAU*j/S)*prof[i][1], prof[i][0])); turn = lambda j: 1-abs((j % S)/S*2-1)*2   # the front half shows the picture, the back half shows it again, evenly all round
    uv = lambda i, j: px(n, (c0+turn(j)*prof[i][1]/k*.97)/w, 1-max(prof[i][0], .004)/k/h)
    for i in range(len(prof)-1):
        for j in range(S): q = [at(i, j), at(i, j+1), at(i+1, j+1), at(i+1, j)]; p.face(q, [uv(i, j), uv(i, j+1), uv(i+1, j+1), uv(i+1, j)], None, [V((o.x, o.y, (prof[i][1]-prof[i+1][1])*.8)) for o in q])
    z, r = prof[-1]; c = V((0, 0, z-.035)); dark = [px(n, c0/w, rim-.012)]
    for j in range(S):
        a, b = at(-1, j), at(-1, j+1); lo = [V((o.x*.86, o.y*.86, z-.035)) for o in (a, b)]; hi = [V((o.x*.88, o.y*.88, z)) for o in (a, b)]
        p.face([a, b, hi[1], hi[0]], [px(n, c0/w, rim+.015)]*4); p.face([hi[0], hi[1], lo[1], lo[0]], [px(n, c0/w, rim+.03)]*4); p.face([lo[0], lo[1], c], dark*3, None, [V((0, 0, 1))]*3)
    p.foot = z-.04; return p, z-.045, r, (0, 1, 0, 1-(z-.05)/H)
def tulsi_pot():
    p, z, r, b = pot('TulsiPot', .95, .59); h = .95-z; ring(p, ['TulsiPot', 'TulsiPot_s'], 5, [(r*.15, z, 1), (r*.55, z+h*.55, .45), (r*1.05, z+h*.93, 0)], h, .1, b, .85, (0, 0, z)); ring(p, ['TulsiPot_s'], 2, [(0, z, 1), (.02, .95, 0)], h, .8, b, .9, (0, 0, z), 7); p.build()
def marigold_pot():
    p, z, r, b = pot('MarigoldPot', .7, .555); h = .7-z; ring(p, ['MarigoldPot', 'MarigoldPot_s'], 5, [(r*.2, z, 1), (r*.75, z+h*.5, .5), (r*1.0, z+h*.93, 0)], h, .2, b, .85, (0, 0, z)); ring(p, ['MarigoldPot'], 2, [(0, z, 1), (.03, .7, 0)], h, .9, b, .8, (0, 0, z), 7); p.build()
def leaf_pot():
    p, z, r, b = pot('LeafPot', 1.05, .60); h = 1.05-z; ring(p, ['LeafPot', 'LeafPot_s'], 5, [(r*.1, z, 1), (r*.6, z+h*.6, .45), (r*1.5, z+h*.85, 0)], h, .1, b, .8, (0, 0, z)); ring(p, ['LeafPot'], 3, [(0, z, 1), (r*.35, 1.05, 0)], h, .6, b, .8, (0, 0, z), 7); p.build()
def bush_pot():
    p, z, r, b = pot('BushPot', 1.05, .60); ball(p, ['BushPot', 'BushPot_s'], 6, z, 1.05, .30, b, cap=('BushPot', (.25, .75, .08, .40), .20), k=.72); p.build()

def hanging(n, W, picture, xs):
    """Hangs on a wall: the wall is at y = 0, the top at z = 0. Every piece bulges away from the wall, its middle most, and falls back towards it."""
    h, w = pic[picture].shape; H = W*h/w; p = Plant(n, -H*1.1, 3)
    for i, (x, g, turn) in enumerate(xs):
        p.branch(i+1, (x, 0, 0), H); d = V((math.cos(turn), math.sin(turn), 0)); rows = []
        for v, y in ((0, .03), (.16, .16), (.55, .22), (1, .12)): rows.append([(V((x, 0, 0))+d*W*g*(c-.5)+V((0, -y*W/1.5-(.10 if c in (.35, .7) else 0)*min(1, v*5+.2)-.03*i, -v*H*g)), px(picture, 1-c if i % 2 else c, v), v) for c in (0, .35, .7, 1)])
        for a, b in zip(rows, rows[1:]):
            for j in range(3):
                q = [b[j], b[j+1], a[j+1], a[j]]; pts = [V((o.x, min(o.y, -.015), o.z)) for o, _, _ in q]; p.face(pts, [t for _, t, _ in q], [v for _, _, v in q], [V(((c-1.2)*.35, -1, .45)) for c in (j, j+1, j+1, j)])
    p.build()
def bougainvillea(): hanging('Bougainvillea', 1.8, 'bBougain', ((0, 1, 0), (-.55, .8, .16), (.6, .78, -.14)))
def vine(): hanging('Vine', 1.3, 'Vine', ((0, 1, 0), (-.42, .85, .16), (.44, .8, -.14)))
