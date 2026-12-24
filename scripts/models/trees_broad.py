"""Round-headed trees: each branch forks from the trunk and carries its own leaf mass with twigs. Name is the near model, Name_Mid the light one for the middle distance."""
import math
from mathutils import Vector as V
from plant import Plant

def broad(name, height, trunk, bark, wood, heads, inside, twigs, count, length, seed, sides=8, more=None):
    """trunk: (x, y, z, radius). heads: (height of the fork on the trunk, leaf mass middle, its size). inside: window of dense leaves in the tree picture. wood: branch radius at the fork."""
    for mid in (False, True):
        p = Plant(name+('_Mid' if mid else ''), height, seed); path = [trunk[0], trunk[len(trunk)//2], trunk[-1]] if mid else trunk; p.limb(path, name, bark, 4 if mid else sides)
        n = sum(s[0]*s[1]*s[2] for _, _, s in heads); c = sum((V(a)*(s[0]*s[1]*s[2]) for _, a, s in heads), V())/n; c.z -= max(s[2] for _, _, s in heads)*.7
        for i, (z, at, size) in enumerate(heads):
            k = next(j for j in range(len(trunk)-1) if trunk[j+1][2] >= z or j == len(trunk)-2); a, b = trunk[k], trunk[k+1]; t = min(max((z-a[2])/(b[2]-a[2]), 0), 1); f = V([a[j]+(b[j]-a[j])*t for j in range(3)]); e = V(at)-V((0, 0, size[2]*.35)); g = e-f
            p.branch(i+1, f, g.length+max(size)); m = f+g*.5+V((g.x*.10, g.y*.10, -g.length*.07))
            p.limb([(*f, wood), (*m, wood*.68), (*e, wood*.36)] if not mid else [(*f, wood), (*(f+g*.72), wood*.5)], name, bark, 3 if mid else 5)
            if not mid: p.mass(at, [q*.72 for q in size], name, inside, c, 5)
            share = size[0]*size[1]/(sum(s[0]*s[1] for _, _, s in heads)/len(heads))
            p.leafy(at, size, twigs, max(3, round((6 if mid else count)*share)), length*(1.35 if mid else 1), c, steps=1 if mid else 2)
        if mid: p.wood(); lo = [min(a[j]-s[j]*.4 for _, a, s in heads) for j in range(3)]; hi = [max(a[j]+s[j]*.4 for _, a, s in heads) for j in range(3)]; p.mass([(a+b)/2 for a, b in zip(lo, hi)], [(b-a)/2*.8 for a, b in zip(lo, hi)], name, inside, c, 5)
        if more: p.wood(); more(p, mid)
        p.build()

def neem():
    broad('Neem', 8.5, [(0, 0, 0, .44), (.01, 0, .35, .30), (.05, .02, 1.5, .25), (-.02, .04, 2.8, .23), (.03, 0, 4.0, .17), (.05, 0, 5.2, .10)], (.472, .508, .72, .85), .15,
          [(2.5, (2.5, .5, 4.7), (1.75, 1.6, 1.2)), (3.2, (-2.3, 1.2, 5.3), (1.75, 1.65, 1.25)), (3.4, (.5, -2.4, 5.3), (1.7, 1.6, 1.25)), (3.8, (.8, 2.3, 5.9), (1.6, 1.6, 1.2)), (4.1, (-1.4, -1.1, 6.5), (1.7, 1.6, 1.2)), (4.7, (.5, .2, 7.2), (1.75, 1.7, 1.25))],
          (.22, .78, .14, .45), [('bNeem', (0, 1, 0, 1), .42)], 13, 1.75, 5)
