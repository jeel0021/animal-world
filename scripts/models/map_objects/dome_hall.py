"""Cream dome above an open gallery and a paved entrance court.
Drawing coordinates run right, down and into the building from the gate."""
from pathlib import Path
import math
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, pivot, start
from house import House
from hull import Hull


class Palace(House):
    name, folder = 'DomeHall', 'dome_hall'
    s, g = 26/696, 859
    swatch = Hull.swatch

    def __init__(self):
        start()
        self.A = Atlas({key: ('buildings/dome_hall'+suffix+'.webp', *bounds, 1)
                        for key,suffix,bounds in (
                            ('front','',(33,315,738,861)), ('side','',(779,315,1514,861)),
                            ('back','_back',(33,315,738,861)), ('left','_back',(777,315,1514,861)),
                            ('top','_top',(323,47,1214,971)))}, 2048)
        # Remove the painted ball and its shadow below the separate finial.
        ox,oy,k,m,l,t,*_ = self.A.at['top']
        x,y = round(ox+(768-l)*k), round(oy+(299-t)*m)
        j,i = np.mgrid[-30:31,-30:31]
        w = np.clip((29-np.hypot(i,j))/7,0,1)[...,None]
        rgb = self.A.rgb
        rgb[y+j,x+i] += w*(rgb[y+j,x+i+65]-rgb[y+j,x+i])
        self.M = material(self.name,self.A,metal=.06)
        self.root, self.cols = pivot(self.name,(0,0,0)), 0
        self.m = Mesh(None)
        self.m.edge = 0

    def at(self,x,y,d):
        return V(((x-385)*self.s,d*self.s,(859-y)*20/539))


def dome_hall():
    h = Palace()
    m, A, at = h.m,h.A,h.at

    def coords(p): return 385+p.x/h.s, 859-p.z*539/20, p.y/h.s
    def box(a,b,y,z,d,e,paint): m.box(at(a,z,d),at(b,y,e),paint)

    ashlar = h.swatch(370,94,532,467,'top')
    soffit = h.swatch(449,575,664,874,'top')
    shade = h.swatch(337,767,434,842)
    reveal = h.swatch(972,110,1136,458,'top')
    column_stone = h.swatch(42,745,69,842)
    def paving(q,n):
        if n.z < .7: return ashlar(q,n)
        return A.face('top',[(443+(x-43)*.94,886-d*.96) for x,y,d in map(coords,q)])
    def plan(q,n):
        return A.face('top',[(329+(x-37)*1.262,965-1.26*d) for x,y,d in map(coords,q)])
    def outside(q,n):
        if abs(n.z) > .6: return plan(q,n) if n.z > 0 else soffit(q,n)
        if abs(n.y) > .6:
            return A.face('front' if n.y < 0 else 'back',
                          [(x if n.y < 0 else 770-x,y) for x,y,d in map(coords,q)])
        return A.face('side' if n.x > 0 else 'left',
                      [(784+d if n.x > 0 else min(1161,1505-d) if y < 710 else 1505-d,y) for x,y,d in map(coords,q)])
    def hall(q,n):
        # The gate masks the lower storey in the front elevation. Continue
        # the five blind niches of the back wall around the court.
        if abs(n.y) > .7:
            return A.face('back',[(385+(x-385)*(.89 if n.y < 0 else -.89),y) for x,y,d in map(coords,q)])
        if abs(n.x) > .7:
            return A.face('side' if n.x > 0 else 'left',
                          [(1194+(d-333)*.79 if n.x > 0 else 1164-(d-333)*.948,y)
                           for x,y,d in map(coords,q)])
        return outside(q,n)
    box(42,728,857,859,0,334,paving)
    h.solid(42,728,857,0,334)
    box(48,722,660,859,333,711,hall)
    h.solid(48,722,554,333,711)
    box(44,726,844,859,329,715,hall)
    def storey_band(q,n):
        if abs(n.z) > .7: return ashlar(q,n)
        if n.x < -.7: return A.face('left',[(1162-(d-329)*.938,y) for x,y,d in map(coords,q)])
        return outside(q,n)
    box(44,726,653,663,329,715,storey_band)
    box(48,722,638,654,333,711,storey_band)
    box(80,690,576,639,361,683,shade)

    # An arch is one extruded, concave spandrel between two real jambs.
    # Coordinates along a side are depths, those along a facade are columns.
    def arcade(side,wall,thick,openings,top,spring,crown,foot,ends,upper=False,gate=False):
        across = side in ('side','left')
        def pt(u,y,v): return at(v,y,u) if across else at(u,y,v)
        def paint(q,n):
            if abs(n.x if across else n.y) < .8:
                return soffit(q,n) if n.z < -.25 else reveal(q,n)
            def column(x,d):
                if not across: return x if side == 'front' else 770-x
                if upper: return 784+d if side == 'side' else 1505-d
                return np.interp(d,[29,54,122,147,215,240,308,333],
                                 [828,859,929,964,1034,1070,1139,1168] if side == 'side'
                                 else [1460,1437,1366,1335,1263,1231,1159,1130])
            return A.face(side,[(column(x,d),y) for x,y,d in map(coords,q)])
        if upper:
            half = [(1,0),(.94,.46),(.70,.72),(.38,.87),(0,1)]
        elif gate:
            half = [(1,0),(.94,.12),(1.01,.25),(1.025,.34),(.97,.41),(.90,.42),
                    (.94,.51),(.91,.57),(.84,.61),(.74,.61),(.75,.67),
                    (.71,.73),(.62,.76),(.50,.76),(.47,.84),(.38,.88),(.21,.90),(0,1)]
        else:
            half = [(1,0),(.92,.16),(1.02,.34),(.97,.46),(.85,.52),
                    (.85,.63),(.72,.71),(.57,.71),(.51,.85),(.27,.90),(0,1)]
        for a,b in openings:
            c,r = (a+b)/2,(b-a)/2
            arc = [(c-r*u,spring-(spring-crown)*v) for u,v in half]
            arc += [(2*c-u,y) for u,y in arc[-2::-1]]
            profile = [(a,top)]+arc+[(b,top)]
            m.loft([[pt(u,y,v) for u,y in profile] for v in (wall,wall+thick)],paint,flat=True)
        for a,b in zip([ends[0]]+[r for l,r in openings],[l for l,r in openings]+[ends[1]]):
            if b-a < .1: continue
            def pier(l,r,y,z,d,e):
                if across: box(d,e,y,z,l,r,paint)
                else: box(l,r,y,z,d,e,paint)
            pier(a,b,top,foot,wall,wall+thick)
            if upper and a > ends[0] and b < ends[1]:
                pier(a-2,b+2,592,601,wall-2,wall+thick+2)
            if not upper:
                pier(a-2,b+2,843,858,wall-2,wall+thick+2)
                if across: h.solid(wall,wall+thick,top,a,b)
                else: h.solid(a,b,top,wall,wall+thick)
        if not upper:
            if across: h.solid(wall,wall+thick,top,*ends,spring)
            else: h.solid(*ends,top,wall,wall+thick,spring)

    arcade('front',10,19,[(85,157),(185,255)],742,802,768,857,(42,279))
    arcade('front',10,19,[(516,585),(613,685)],742,802,768,857,(491,728))
    arcade('front',2,49,[(323,446)],695,775,715,857,(279,491),gate=True)
    def portal(q,n):
        if abs(n.x) > .7: return reveal(q,n)
        if n.z < -.7: return soffit(q,n)
        return outside(q,n)
    for a,b in ((279,307),(463,491)):
        box(a,b,689,855,0,53,portal)
        box(a-4,b+4,831,858,0,55,portal)
    box(277,493,671,696,1,55,portal)
    box(273,497,682,688,0,58,portal)
    box(280,490,667,676,4,53,portal)
    for a,b in ((40,279),(491,730)):
        box(a,b,723,743,8,32,outside)
        box(a-2,b+2,735,739,6,34,outside)
    for side,x in (('side',705),('left',45)):
        arcade(side,x,20,[(54,122),(147,215),(240,308)],743,802,768,857,(29,333))
        a,b = (650,729) if side == 'side' else (41,120)
        box(a,b,722,744,28,333,outside)
        box(a-3,b+3,735,740,28,333,outside)
        for d in (39,134,228,325):
            u = a+7 if side == 'side' else b-7
            box(u-7,u+7,743,857,d-7,d+7,column_stone)
            box(u-9,u+9,843,858,d-9,d+9,ashlar)
            h.solid(u-7,u+7,743,d-7,d+7)

    # The upper loggia continues around all four walls above the carved rail.
    for side,d in (('front',334),('back',696)):
        bays = [(81,137),(153,208),(222,277),(290,337),(351,418),
                (432,476),(492,546),(562,616),(632,689)]
        if side == 'back': bays = [(770-b,770-a) for a,b in bays[::-1]]
        arcade(side,d,14,bays,577,604,585,640,(49,721),upper=True)
    for side,x in (('side',707),('left',49)):
        bays = [(365,425),(444,510),(527,594),(612,675)]
        if side == 'left': bays = [(1044-b,1044-a) for a,b in bays[::-1]]
        arcade(side,x,14,bays,577,604,585,640,(348,696),upper=True)

    # Stepped cornice, roof terrace and stone coping.
    def rim(q,n):
        if abs(n.z) > .7: return ashlar(q,n)
        return outside(q,n)
    box(45,725,566,579,330,714,rim)
    box(37,733,566,571,322,722,rim)
    box(47,723,554,567,332,712,outside)
    for a,b in ((47,61),(709,723)): box(a,b,548,557,332,712,outside)
    for d,e in ((332,346),(698,712)): box(61,709,548,557,d,e,outside)

    # Lay out the whole hemisphere in one disk. Along a meridian the
    # distance in the top drawing is proportional to arc length.
    def dome(q,n):
        if max(859-p.z*539/20 for p in q) < 514.1:
            def crown(x,y,d):
                r = math.hypot(x-385,d-522)
                scale = 105*math.atan2(r,499-y)/r
                return 768+(x-385)*scale,299-(d-522)*scale
            return A.face('top',[crown(*coords(p)) for p in q])
        if abs(n.z) > .7: return ashlar(q,n)
        # Join adjacent quarters at the same carving and stone tone.
        angle = math.atan2(sum(p.y/h.s-522 for p in q),sum(p.x/h.s for p in q))
        middle = round(angle/(math.pi/2))*(math.pi/2)
        def band(x,y,d):
            a = math.atan2(d-522,x-385)
            return 384+(-1 if round(middle/(math.pi/2))%2 else 1)*136*math.remainder(a-middle,math.tau),y
        return A.face('front',[band(*coords(p)) for p in q])
    def turn(profile,count,paint):
        m.loft([[at(385+r*math.cos(i*math.tau/count),y,522+r*math.sin(i*math.tau/count))
                 for i in range(count)] for y,r in profile],paint)
    profile = [(556,158),(546,158),(543,155),(540,155),(539,153),(522,153),
               (520,159),(517,159),(514,155),(499,155)]
    profile += [(499-155*math.sin(i*math.pi/20),155*math.cos(i*math.pi/20)) for i in range(1,10)]
    profile.append((344,10))
    turn(profile,32,dome)
    turn([(345,12),(341,10),(338,6),(333,9),(328,9),(323,7),(320,3)],8,
         h.swatch(646,274,687,318,'top'))
    return h


if __name__ == '__main__':
    dome_hall().save()
