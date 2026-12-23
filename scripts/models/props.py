"""Every street prop from the original sheets and their additional views in concept/props, on one atlas. blender -b --factory-startup --python-exit-code 1 -P scripts/models/props.py
A prop is a height in metres and a few shapes. Places are parts of its picture: u left to right and v top to bottom in the front view, w front to back in the side view."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import *

def cart_wheel(left,right):
    """Separate iron tyre, ten painted spokes and a bronze hub."""
    def wheel(m,at,front,side,paint,pick,W,D,H,fm,sm,A,n):
        centre = at((left+right)/2,.6,.386)
        rings = []
        for i in range(20):
            angle = math.pi*i/10
            radial = V((0,math.sin(angle),math.cos(angle)))
            rings.append([at(x,.6,.386)+radial*(r*H) for x,r in
                          ((left,.4),(right,.4),(right,.344),(left,.344))])
        m.loft(rings+[rings[0]],paint,caps=False)
        for i in range(10):
            angle = i*math.pi/5
            tip = centre+V((0,math.sin(angle),math.cos(angle)))*(.36*H)
            m.tube([centre,tip],.021*H,5,paint)
        m.tube([at(left-.012,.6,.386),at(right+.012,.6,.386)],.074*H,12,paint)
    return wheel


glass = lambda i: turn((13+49.7*i)/317, (57+49.7*i)/317, 0, .76, .5, 8)
SHEETS = {
 'props_chai': [('Kettle', .5, [box(.001086952,.116,.365,.41,.465,.535),box(.637,.739,.365,.41,.465,.535),loft(0, .77, .745, 1), turn(.08, .66, .216, .42), turn(0, .76, .42, .745), tube(.012, (.36, .012), (.105, .435, .5), (.082, .285, .5), (.037, .172, .5), (.055, .11, .5), (.12, .055, .5), (.237, .022, .5), (.36, .00999976, .5), (.505, .022, .5), (.62, .055, .5), (.68, .107, .5), (.70, .18, .5), (.665, .285, .5), (.655, .435, .5)), tube(.028, (.86, .5), (.73, .62, .5), (.84, .52, .5), (.9, .39, .5), (.98, .34, .5))]),
   ('GlassTray', .16, [loft(0, 1, .74, 1)]+[glass(i) for i in range(6)]), ('BiscuitJar', .36, [turn()]), ('Bench', .5, [box(0, 1, 0, .17), box(.1, .9, .17, .28, .2, .8), box(.12, .88, .66, .75, .42, .58)]+legs(.03, .17, .02))],
 'props_road': [('Bin', 1.0, [turn()]), ('Barrier', .95, [slab()]), ('Cone', .8, [turn(.1, .9, 0, .92), box(0, 1, .92, 1)]), ('Barricade', 1.2, [box(.07, .93, .22, .71, .42, .58), tube(.028, (.3, .02), (.05, .95, .5), (.05, .12, .5), (.09, .03, .5), (.91, .03, .5), (.95, .12, .5), (.95, .95, .5)), box(0, .1, .94, 1), box(.9, 1, .94, 1)]+[box(q-.012, q+.012, .03, .22, .46, .54) for q in (.24, .5, .76)])],
 'props_power': [('PowerPole', 8.0, [turn(.38, .64, 0, 1, .5, 8), box(0, 1, .07, .095, .3, .7), box(0, 1, .175, .2, .3, .7)]+[turn(a, a+.24, b, b+.045, .5, 6) for a in (.02, .76) for b in (.027, .13)]),
   ('Transformer', 1.3, [loft(.1, .9, .25, .93, 0, .81)]+[turn(a-.08, a+.08, 0, .25, .42, 8) for a in (.234, .5, .76)]+[box(a, a+.1, .56, 1, .85, 1) for a in (0, .9)]+[box(0, 1, .81, .85, .4, .9)]), ('MeterBox', .7, [loft(.02, .98, .06, .6, .08, .85), tube(.018, (.42, .8), (.4, .6, .5), (.4, .82, .5), (.25, .98, .6)), tube(.018, (.7, .8), (.66, .6, .5), (.66, .82, .5), (.5, .98, .6))]),
   ('StreetLamp', 6.0, [turn(0, 1, .13, 1, .87, 8), tube(.045, (.5, .3), (.5, .14, .87), (.5, .05, .85), (.5, .02, .76), (.5, .017, .2), (.5, .04, .16)), ('cone', .5, .16, ((.035, .02), (.05, .07), (.07, .20), (.082, .22), (.084, .1), (.105, .08), (.11, .01)), (.2, .04))])],
 'props_water': [('Drum', 1.0, [turn()]), ('Bucket', .5, [turn(.08, .92, .36, 1), tube(.008, (.5, .012), (.05, .37, .5), (.1, .18, .5), (.28, .04, .5), (.5, .01, .5), (.72, .04, .5), (.9, .18, .5), (.95, .37, .5))]),
   ('HandPump', 1.35, [turn(.33, .6, .2, .94, .5, 8), box(.26, .66, .93, 1, .05, .95), tube(.05, (.2, .37), (.36, .37, .5), (.12, .37, .5), (.05, .42, .5), (.05, .47, .5)), tube(.024, (.75, .3), (.45, .2, .5), (.45, .03, .5), (.56, .03, .5), (.68, .15, .5), (.8, .45, .5), (.97, .58, .5))]), ('WaterPot', 1.1, [turn(0, 1, 0, .615), box(.12, .88, .615, .665, .12, .88), box(.26, .74, .84, .89, .2, .3), box(.26, .74, .84, .89, .7, .8)]+legs(.12, .665, .14, .11, .13))],
 'props_roof': [('RoofTank', 1.5, [turn(0, 1, .12, 1, .5, 14), turn(.3, .7, 0, .16)]), ('Dish', .95, [cut(0, 1, 0, .77, .52, .66), tube(.018, (.5, .8), (.5, .8, .6), (.5, .7, .2), (.5, .52, .1)), ('cone', .5, .1, ((.44, .03), (.46, .05), (.53, .05), (.54, .01)), (.48, .48)), box(.38, .62, .77, 1, .88, 1)]),
   ('ClothesLine', .85, [cut(.045, .39, .12, 1, .3, .45), cut(.4, .635, .12, 1, .4, .5), cut(.66, .91, .12, 1, .45, .6), tube(.009, (.5, .13), (.03, .1, .45), (.5, .135, .45), (.97, .1, .45)), box(0, .055, 0, .23, .75, 1), box(.945, 1, 0, .23, .75, 1)]), ('AirCooler', 1.05, [loft(0, 1, 0, .95, .12, 1)]+legs(.05, .94, .15, .1, .12))],
 'props_seats': [('PlasticChair', .95, [cut(.08, .92, 0, .56, .82, .87), box(.1, .9, .52, .6, .05, .88), box(0, .12, .29, .34, .2, .88), box(.88, 1, .29, .34, .2, .88), box(.01, .1, .34, .55, .2, .3), box(.9, .99, .34, .55, .2, .3)]+legs(.02, .56, .03, .1, .13)), ('Stool', .5, [box(.1, .9, 0, .15, .1, .9), box(.1, .9, .72, .8, .1, .2), box(.1, .9, .72, .8, .8, .9)]+legs(.03, .14, .05, .14, .16)),
   ('Charpoy', .55, [box(.05, .95, .14, .37, .06, .94)]+[turn(a, a+.09, 0, 1, z, 8) for a in (0, .91) for z in (.08, .92)]), ('FoldingTable', .8, [box(0, 1, 0, .07), tube(.02, (.5, .53), (.303, .796, .16), (.303, .796, .84)), tube(.02, (.5, .53), (.697, .796, .20), (.697, .796, .80))]+[tube(.024, (.42, .42), (a, 0.985757802, w), (1-a, .07, w)) for a, w in ((.17, .16), (.83, .2), (.17, .84), (.83, .8))])],
 'props_shop': [('FruitStand', 1.7, [slab(.04, .96), box(0, .09, 0, 1, .74, 1), box(.91, 1, 0, 1, .74, 1)]), ('Garlands', 1.1, [turn(q-.1, q+.1, .15, 1, .3, 8) for q in (.236, .5, .764)]+[tube(.012, (.5, .07), (.03, .07, .3), (.97, .07, .3)), box(.03, .09, 0, .16, .3, 1), box(.91, .97, 0, .16, .3, 1)]), ('SignBoard', .9, [box(0, 1, .18, 1, .1, .9), box(.1, .14, 0, .22, .3, .7), box(.86, .9, 0, .22, .3, .7)]), ('Scales', .45, [turn(0, 1, 0, .24), loft(.1, .92, .24, 1)])],
 'props_garage': [('TyreStack', .8, [turn(segs=16)]), ('ToolBox', .5, [box(0, 1, .68, 1, 0, .88), box(.05, .95, .43, .68, .6, .86), box(.03, .97, .04, .42, .87, .99)]), ('Jack', .4, [cut(0, 1, 0, 1, .32, .68), box(.18, .74, .95, 1)]), ('OilDrum', 1.05, [turn(segs=16)])],
 'props_tools': [('Wrench', .36, [cut()]), ('CricketBat', .95, [cut(0, 1, .28, 1, .1, .9), turn(.2, .8, 0, .32, .5, 8)]), ('JerryCan', .52, [cut()]), ('OldPhone', .19, [loft()])],
 'props_carry': [('HandCart', .95, [box(0, 1, 0, .24, 0, .74), box(.18, .26, .24, .62, .12, .6), box(.74, .82, .24, .62, .12, .6), tube(.022, (.5, .59), (.03, .6, .386), (.97, .6, .386)), cart_wheel(.1,.17), cart_wheel(.83,.9), tube(.026, (.3, .1), (.1, .1, .7), (.1, .06, .99)), tube(.026, (.3, .1), (.9, .1, .7), (.9, .06, .99))]), ('VegCrate', .62, [loft(0, 1, .35, 1), loft(.02, .98, 0, .37)]), ('Sacks', .8, [loft()]), ('GasCylinder', .9, [turn(0, 1, .2, 1), turn(.08, .92, 0, .05), box(.12, .24, .03, .24, .4, .6), box(.76, .88, .03, .24, .4, .6), turn(.36, .64, .07, .24, .5, 6)])],
 'props_breakable': [('ClayPots', .8, [turn(0, .555, 0, 1, .4), turn(.53, 1, .455, 1, .55)]), ('Boxes', .85, [loft()]), ('WoodCrate', .8, [box(.02, .98, .03, .98, .02, .98)]+[box(a, a+.17, 0, 1, z, z+.2) for a in (0, .83) for z in (0, .8)]), ('BambooFrame', 2.4, [turn(0, .13, 0, 1, .5, 6), turn(.87, 1, 0, 1, .5, 6), tube(.04, (.5, .115), (.05, .115, .5), (.95, .115, .5)), tube(.04, (.5, .565), (.05, .565, .5), (.95, .565, .5))])],
 'props_pickups': [('Coins', .3, [turn()]), ('Cash', .24, [loft()]), ('ChaiGlass', .3, [turn()]), ('MedicBox', .42, [loft(0, 1, .25, 1, .08, 1), tube(.022, (.5, .03), (.3, .26, .55), (.3, .06, .55), (.36, .03, .55), (.64, .03, .55), (.7, .06, .55), (.7, .26, .55))])]}
OPEN = {'Barricade', 'FoldingTable', 'BambooFrame', 'Jack', 'Bench', 'Stool', 'HandCart', 'WaterPot', 'ClothesLine', 'PlasticChair', 'Garlands', 'Kettle', 'WoodCrate', 'GasCylinder', 'Charpoy', 'Bucket', 'HandPump', 'PowerPole'}   # the background shows through these
DEEP = {'WoodCrate', 'HandCart', 'PlasticChair', 'FruitStand', 'Jack', 'Transformer'}   # gaps in these are dark inside
# the clean patch of the front view that a flat top wears: left, right, top, bottom
TOPS = dict(ClayPots=(.12, .42, .3, .6), WaterPot=(.2, .8, .2, .45), Bench=(.05, .95, .02, .14), Boxes=(.08, .45, .55, .95), OilDrum=(.12, .5, .3, .5), Coins=(.1, .9, .01, .06), FoldingTable=(.05, .95, .005, .055), PlasticChair=(.15, .85, .56, .62), Charpoy=(.1, .9, .16, .32), HandCart=(.1, .9, .01, .12), WoodCrate=(.12, .88, .02, .15), Sacks=(.12, .42, .06, .24),
            Scales=(.2, .8, .06, .18), MedicBox=(.1, .9, .62, .92), ToolBox=(.1, .4, .72, .92), VegCrate=(.1, .9, .05, .33), RoofTank=(.15, .85, .42, .56), SignBoard=(.1, .9, .3, .5), GlassTray=(.1, .9, .8, .95), ChaiGlass=(.2, .8, .3, .5), Bin=(.15, .85, .12, .2), Barrier=(.05, .95, .1, .5), AirCooler=(.1, .9, .02, .08), Stool=(.1, .9, .02, .12))

# Supplement the original two-view sheets without changing their silhouettes.
FRAME_NAMES = ('FoldingTable','HandPump','BambooFrame','Barricade')
EQUIPMENT_NAMES = ('Kettle','MeterBox','HandCart')


def supplements(name):
    group,names = ('frames',FRAME_NAMES) if name in FRAME_NAMES else ('equipment',EQUIPMENT_NAMES)
    for suffix,keys in [('back','BL'),('top','T')]:
        sheet = Sheet(f'props/props_{group}_{suffix}.webp',rows=1,limit=.045)
        h,w = sheet.solid.shape
        w //= len(names)
        x = names.index(name)*w
        for row,key in enumerate(keys):
            y = row*h//2
            v,u = np.where(sheet.solid[y:y+h//2,x:x+w])
            bounds = (x+u.min(),y+v.min(),x+u.max()+1,y+v.max()+1)
            yield key,sheet.cut(bounds,name not in ('MeterBox','HandCart'))


def street_paint(d,shape,pts,q):
    axis = max(range(3),key=lambda i:abs(q[i]))
    key = ('LR','FB','UT')[axis][q[axis]>0]
    # The bottom of a closed piece uses the edge material of the same piece.
    if key=='U': key='T'
    def strip(*window):
        return d.strip(key,*window)(pts,q)
    if d.name=='FoldingTable' and shape[0]=='tube':
        a,v,w = shape[3][0]
        if shape[1]==.02:
            return d.strip('L' if q.x<0 else 'R',.20,.782,.80,.807)(pts,q)
        if key in 'RL':
            u = (.826 if w>.5 else .17) if key=='R' else (.21 if w>.5 else .785)
            return strip(u-.028,.12,u+.028,.982)
        if key=='T': return strip(.12,.31,.88,.44)
        # The two crossing legs overlap only at the hinge. Follow the centre
        # of the corresponding diagonal from the foot up to its mounting bolt.
        start = (a<.5) != (key=='B')
        u0,u1 = (.17,.794) if start else (.83,.206)
        def wood(p):
            height = p.z/d.k/d.h
            t = (height-.02)/.91
            offset = p.x/d.k/d.w+.5-(a+(1-2*a)*t)
            return d.uv(key,u0+(u1-u0)*t+offset*(.74 if key=='F' else -.74),.976-.878*t)
        return [wood(p) for p in pts]
    if d.name=='BambooFrame' and shape[0]=='tube':
        if key in 'RL': return strip(.27,.22,.73,.50)
        if key=='T': return strip(.17,.38,.83,.62)
        row = (.111 if key=='F' else .147) if shape[3][0][1]<.3 else (.574 if key=='F' else .626)
        return strip(.145,row-.017,.855,row+.017)
    if d.name=='Barricade' and shape[0]=='tube':
        if key in 'RL': return strip(.453,.10,.547,.80)
        if key=='T': return strip(.13,.452,.87,.548)
        if max(p.z for p in pts)-min(p.z for p in pts)>.4:
            left = (sum(p.x for p in pts)<0) != (key=='B')
            u = .049 if left else .951
            return strip(u-.014,.15,u+.014,.89)
        return strip(.13,.013,.87,.04)
    if d.name=='HandPump' and shape[0]=='box' and key=='T':
        return strip(.34,.21,.47,.33)
    if d.name=='HandPump' and shape[0]=='tube':
        if key=='T': return strip(.047,.455,.245,.57) if shape[1]>.03 else strip(.52,.445,.96,.53)
        if shape[1]>.03:
            if key in 'FB': return strip(.09,.339,.29,.404) if key=='F' else strip(.65,.361,.87,.418)
            return strip(.28,.43,.65,.47)
        if key in 'LR': return strip(.478,.10,.532,.48)
        return strip(.61,.065,.645,.13) if key=='F' else strip(.312,.058,.361,.105)
    if d.name=='MeterBox' and shape[0]=='tube':
        left = shape[3][0][0]<.5
        if key=='T': return strip(.34,.22,.66,.56)
        u = {'F':(.381,.62),'B':(.64,.36),'L':(.454,.535),'R':(.47,.55)}[key][not left]
        return strip(u-.023,.70,u+.023,.847)
    if d.name=='Kettle' and shape[0]=='tube':
        if shape[1]>.02:
            if key=='T': return strip(.81,.468,.935,.535)
            if key=='L': return strip(.22,.46,.78,.61)
            if key=='R': return strip(.46,.43,.538,.567)
            return strip(.797,.471,.852,.538) if key=='F' else strip(.155,.45,.205,.54)
        if key=='T': return strip(.17,.466,.72,.511)
        if key in 'RL': return strip(.455,.033,.51,.201)
        return strip(.32,.011,.43,.03) if key=='F' else strip(.51,.01,.67,.031)
    if d.name=='Kettle' and shape[0]=='loft' and key!='T' and min(p.z for p in pts)<.045:
        if key=='F': return [d.uv('F',.5+p.x/d.k/d.w,min(.935,1-p.z/d.k/d.h)) for p in pts]
        if key=='B': return strip(.30,.856,.91,.932)
        return strip(.20,.87,.81,.93)
    if d.name=='Kettle' and key=='T':
        if max(p.z for p in pts)/d.k<216:
            return strip(.15,.56,.55,.73) if shape[0]=='turn' else d.strip('F',.13,.851,.62,.94)(pts,q)
        return [d.uv('T',.45+.86*(p.x/d.k/d.w+.12),.5-.87*p.y/d.k/d.d) for p in pts]
    if d.name=='HandCart':
        if callable(shape):
            if key in 'LR':
                # Each side picture has its own hub centre and tyre diameter.
                u,v,r = (.386,.60,.40) if key=='R' else (.626,.60,.39)
                def wheel_uv(p):
                    y = (p.y/d.k+.114*d.d)/d.h
                    z = p.z/d.k/d.h-.4
                    return d.uv(key,u+(.55 if key=='R' else -.55)*y,v-r*z/.4)
                return [wheel_uv(p) for p in pts]
            if key=='T': return strip(.062,.5,.095,.81)
            return strip(.11,.42,.148,.81)
        if shape[0]=='tube':
            if shape[1]<.025:
                return d.strip('F' if q.y<0 else 'B',.32,.593 if q.y<0 else .736,.68,.619 if q.y<0 else .754)(pts,q)
            if key in 'RL': return strip(.76,.063,.94,.098) if key=='R' else strip(.05,.056,.20,.09)
            if key=='T': return strip(.12,.04,.16,.27)
            return strip(.18,.08,.208,.31) if key=='B' else strip(.18,.05,.77,.115)
        if key=='T':
            if q.z<0: return strip(.20,.40,.80,.86)
            return [d.uv('T',.5+.77*p.x/d.k/d.w,.99-.92*(.5+p.y/d.k/d.d)) for p in pts]
        if key=='B':
            return [d.uv('B',.5-p.x/d.k/d.w,.34+.66*(1-p.z/d.k/d.h)) for p in pts]
    return d.project(key,pts)


build_set('Props', 'props', SHEETS, OPEN, DEEP, TOPS,
          repaint=dict.fromkeys(FRAME_NAMES+EQUIPMENT_NAMES,street_paint), supplements=supplements,
          fix_box=lambda n, f, d: ((f[0], f[1]+134, f[2], f[3]), d) if n == 'HandCart' else (f, d),   # the handles stand up in the front view
          crop_detail=lambda n, k: .5 if n in ('Wrench', 'OldPhone', 'Jack', 'Coins', 'Cash') else .75 if k == 'S' else 1,
          show='show' in sys.argv)
