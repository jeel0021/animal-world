"""blender -b --factory-startup --python-exit-code 1 -P scripts/models/small_life.py
Columns are front, right, back, left, top and underside. Dimensions in metres.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import Atlas, Drawing, Mesh, ROOT, Sheet, V, bpy, material, pivot, start
from kit import IMPORT

BIRDS = {
    'Pigeon': (.66,.33,.255), 'Crow': (.89,.45,.305),
    'Parrot': (.48,.39,.25), 'Seagull': (1.22,.55,.37),
    'Egret': (1.04,.59,.71), 'Kite': (1.48,.64,.47)}
OTHER = {'Butterfly': (.105,.065,.022), 'Dragonfly': (.11,.072,.016),
         'Fish': (.12,.34,.17), 'PaperKite': (.68,.075,1.03),
         'DriftLeaf': (.075,.21,.02)}


def atlas():
    crops, masks = {}, {}
    for sheet, group in [('stand',BIRDS),('fly',BIRDS),('other',OTHER)]:
        src = Sheet('props/small_life_'+sheet+'.webp',rows=6,limit=.035)
        for i,name in enumerate(group):
            keys = ('TU' if sheet=='fly' or name in ('Butterfly','Dragonfly','DriftLeaf')
                    else 'FB' if name=='PaperKite' else 'FRBL')
            for key in keys:
                x = 'FRBLTU'.index(key)*256
                y = round(i*1024/len(group))
                v,u = src.solid[y:round((i+1)*1024/len(group)),x:x+256].nonzero()
                rgb,mask = src.cut((x+u.min(),y+v.min(),x+u.max()+1,y+v.max()+1),True)
                crops[name+key] = (rgb,0,0,*mask.shape[::-1],.65 if key in 'FB' else 1)
                masks[name+key] = mask
    return Atlas(crops,512,masks=masks)


class Life(Drawing):
    def __init__(self,a,name,dims):
        super().__init__(Mesh(None),a,name,*dims,1)
        self.weights = {}

    def point(self,x,y,z,wing=0,action=0):
        p = V((x*self.w,(y-.5)*self.d,z*self.h))
        self.weights[tuple(p)] = (wing,action)
        return p

    def broad(self,pts,q):
        # Underside drawings have the nose at the top of the sheet.
        return [self.uv('T' if q.z>0 else 'U',.5+p.x/self.w,
                        .5+(-1 if q.z>0 else 1)*p.y/self.d) for p in pts]

    def feathers(self,pts,q):
        key = 'T' if q.z>0 else 'U'
        if self.name in BIRDS:
            v = .61 if self.name=='Parrot' else .49
            return [self.uv(key,.5+.86*p.x/self.w,
                            v-.55*p.y/self.d if key=='T' else .49+.5*p.y/self.d)
                    for p in pts]
        # Register each pair to the wing membrane, excluding the antennae.
        front = sum(p.y for p in pts)<-.06*self.d
        if self.name=='Butterfly':
            low,high = (.33,.64) if front else (.59,.89)
        elif key=='T':
            low,high = (.63,.78) if front else (.36,.56)
        else:
            low,high = (.24,.39) if front else (.47,.63)
        start,end = ((.13,.63) if front else (.52,.97)) if self.name=='Butterfly' else (
            (.18,.42) if front else (.44,.71))
        if key=='T' and self.name=='Dragonfly':
            low,high = high,low
        return [self.uv(key,.5+.82*p.x/self.w,
                        low+(high-low)*max(0,min(1,(.5+p.y/self.d-start)/(end-start))))
                for p in pts]

    def flank(self,pts,q):
        return self.project('R' if q.x>0 else 'L',pts)

    def blade(self,edge,high,low,paint):
        # Two pyramids on a common rim give the feathers a thin solid edge.
        for tip in (high,low):
            for i,b in enumerate(edge):
                a = edge[i-1]
                if (b-a).cross(tip-a).dot(high+low-2*tip)>0:
                    a,b = b,a
                self.m.face([a,b,tip],paint)

    def body(self,stations,paint):
        rings = []
        for y,z,r,h,role in stations:
            rings.append([self.point(x,y,z+dz,0,role) for x,dz in
                          ((r,0),(0,h),(-r,0),(0,-h))])
        self.m.loft(rings,paint)

    def finish(self,mat,root):
        ob = self.m.build(self.name,mat,root)
        self.unfold_edges(ob)
        me = ob.data
        uv = me.uv_layers.new(name='Motion')
        for loop in me.loops:
            p = me.vertices[loop.vertex_index].co
            wing,action = self.weights[tuple(p)]
            uv.data[loop.index].uv = (wing,1-action)
        me.uv_layers.active_index = 0
        me.uv_layers[0].active_render = True
        bpy.context.view_layer.update()
        print('LIFE',self.name,self.m.tris,tuple(round(v,4) for v in ob.dimensions))
        assert 8 <= self.m.tris <= 60
        assert abs(min(v.co.z for v in me.vertices)) < .00001


def bird(d):
    p = d.point
    long = d.name=='Egret'
    parrot = d.name=='Parrot'
    neck = .32 if long else .16
    hip = .55 if long else .33 if parrot else .43
    belly = .55 if long else .43
    def plumage(pts,q):
        # The narrow tail is seen edge-on in profile. Take its two broad faces
        # from the fan on the flight sheets to keep the quills distinct.
        if min(v.y for v in pts)>.14*d.d and abs(q.z)>.48:
            key = 'T' if q.z>0 else 'U'
            return [d.uv(key,.5+.80*p.x/d.w,
                         .355-.60*p.y/d.d if q.z>0 else .645+.60*p.y/d.d) for p in pts]
        return d.flank(pts,q)
    d.body([(0,.88,.008,.019,.5),(neck,.886,.049,.114,.5),
            (hip,belly,.103,.17 if long else .27,0),
            (.66,.43 if long else .33,.073,.13,0),
            (1,.16 if d.name!='Seagull' else .32,.046 if not parrot else .009,.025,.75)],plumage)
    for s in (-1,1):
        # Fold only the outer primaries. The roots stay embedded in the breast.
        z = belly+.1
        d.blade([p(s*.021,hip-.045,z),p(s*.30,.25,z+.12,.55),
                 p(s*.5,.63,z+.09,1),p(s*.023,hip+.11,z-.115)],
                p(s*.245,.49,z+.107,.43),p(s*.245,.49,z+.046,.43),d.feathers)
        x = s*.037
        foot = [p(x-.009,hip+.03,0,0,1),p(x+.009,hip+.03,0,0,1),
                p(x,hip-.075,0,0,1)]
        tip = p(x,hip,belly)
        def leg(pts,q):
            return [d.uv('F',.5+s*.18+.4*(v.x/d.w-x),
                         .99-(.32 if long else .12)*v.z/(belly*d.h)) for v in pts]
        d.m.loft([foot,[tip]*3],leg)


def insect(d):
    p = d.point
    moth = d.name=='Butterfly'
    def abdomen(pts,q):
        return [d.uv('T',.5+v.x/d.w*.42,.57-v.y/d.d*(.55 if moth else .78)) for v in pts]
    d.body([(0,.52,.02,.09,0),(.24,.5,.054,.5,0),
            (.47,.51,.029,.34,0),(1,.48,.01,.09,.75)],
           abdomen)
    for s in (-1,1):
        for a,b in ([(.13,.63),(.52,.97)] if moth else [(.18,.42),(.44,.71)]):
            span = .36 if moth and a>.5 else .5
            d.blade([p(.02*s,.34,.53),p(span*s,a,.78,1),
                     p(span*.86*s,b,.75,.9),p(.02*s,.5,.53)],
                    p(span*.53*s,(a+b)/2,.74,.5),p(span*.53*s,(a+b)/2,.61,.5),d.feathers)


def fish(d):
    p = d.point
    d.body([(0,.5,.045,.03,0),(.18,.5,.19,.22,0),(.43,.5,.23,.31,0),
            (.81,.5,.06,.1,.42),(1,.5,.015,.29,.75)],d.flank)
    for s in (-1,1):
        d.blade([p(0,.29,.5),p(0,.51,.5+.5*s),p(0,.64,.5)],
                p(.04,.48,.5+.26*s),p(-.04,.48,.5+.26*s),d.flank)
        tip = p(s*.5,.46,.32)
        d.m.loft([[p(s*.13,.26,.41),p(s*.14,.39,.4),p(s*.14,.33,.33)],[tip]*3],
                 d.strip('R',.24,.54,.32,.59))


def paper(d):
    p = d.point
    paint = lambda pts,q: d.project('F' if q.y<0 else 'B',pts)
    d.blade([p(0,.5,1),p(.5,.5,.7),p(0,.5,.37),p(-.5,.5,.7)],
            p(0,0,.7),p(0,1,.7),paint)
    d.bar((d.w/2,d.d/2,0),(d.w/2,d.d/2,.39*d.h),.005,d.strip('F',.47,.7,.53,.79),3)
    for v in d.m.v:
        if tuple(v) not in d.weights: d.weights[tuple(v)] = (0,.61)
    for z in (.12,.26):
        for s in (-1,1):
            d.m.loft([[p(0,.5,z,0,.61)]*3,[p(s*.105,y,z+t,0,.61)
                      for y,t in ((.48,.035),(.48,-.035),(.6,0))]],paint)


def leaf(d):
    p = d.point
    d.blade([p(0,0,.34),p(.41,.31,.8),p(.5,.56,1),p(.23,.83,.6),
             p(0,1,.52,0,.75),p(-.23,.83,.6),p(-.5,.56,1),p(-.41,.31,.8)],
            p(0,.52,.14),p(0,.52,0),d.broad)


def build():
    start()
    a = atlas()
    mat = material('SmallLife',a,metal=0)
    root = pivot('SmallLife',(0,0,0))
    for name,dims in (BIRDS | OTHER).items():
        d = Life(a,name,dims)
        dict(Butterfly=insect,Dragonfly=insect,Fish=fish,PaperKite=paper,
             DriftLeaf=leaf).get(name,bird)(d)
        d.finish(mat,root)
    out = ROOT/'assets/small_life'
    src = ROOT/'blender/small_life'
    src.mkdir(exist_ok=True,parents=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(src/'SmallLife.blend'),compress=True)
    settings = bpy.context.scene.render.image_settings
    settings.file_format = 'WEBP'
    settings.quality = 100
    bpy.data.images['SmallLife'].save_render(str(out/'SmallLife.webp'))
    imp = out/'SmallLife.webp.import'
    if not imp.exists(): imp.write_text(IMPORT+'process/size_limit=512\n')
    bpy.ops.export_scene.gltf(filepath=str(out/'SmallLife.glb'),export_format='GLB',
                              export_yup=True,export_image_format='NONE',export_animations=False)


if __name__=='__main__':
    build()
