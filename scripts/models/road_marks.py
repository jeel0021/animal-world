"""blender -b --factory-startup --python-exit-code 1 -P scripts/models/road_marks.py

Place at the surface datum, aligned to the road normal. Local +Y is
forward along the lane. Zebra and TactilePath repeat along local X.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from prop_kit import (Atlas, Mesh, PAD, ROOT, bpy, material, np, picture, pivot,
                      save, start, studio, _alpha_px, _apply_alpha)

NAME = 'RoadMarks'
FOLDER = 'road_marks'
# Width, length, height above pavement (metres). Separate the common
# overlaps geometrically. Render sorting cannot separate coplanar pixels.
MARKS = {
    'Zebra': (4, 3, .016),
    'StopLine': (4, .35, .016),
    'ArrowAhead': (1.05, 3, .016),
    'ArrowTurn': (2.1, 2.5, .016),
    'LaneDash': (.15, 3, .016),
    'RoadPatch': (1.65, 1.35, .010),
    'CrackLong': (4, .68, .013),
    'OilStain': (1.6, .8, .018),
    'TyreMarks': (1.65, 5, .019),
    'SandDrift': (3, .72, .020),
    'TactilePath': (1, .31, .020),
    'DrainGrate': (1, .305, .020),
}

# Source bounds, including half a gap at either end of the zebra.
SHEETS = {
    'paint': {
        'Zebra': (27,82,486,434),
        'StopLine': (538,233,997,281),
        'ArrowAhead': (1192,28,1364,486),
        'ArrowTurn': (98,569,453,977),
        'LaneDash': (758,548,781,988),
        'RoadPatch': (1056,585,1500,950),
    },
    'wear': {
        'CrackLong': (27,233,766,357),
        'OilStain': (864,126,1464,430),
        'TyreMarks': (16,683,758,839),
        'SandDrift': (783,666,1512,844),
    },
    'kerb': {
        'TactilePath': (41,202,741,418),
        'TactilePathF': (41,622,741,635),
        'TactilePathR': (268,832,516,845),
        'DrainGrate': (800,202,1501,415),
        'DrainGrateF': (800,622,1501,637),
        'DrainGrateR': (1029,830,1278,849),
    },
}


class SurfaceAtlas(Atlas):
    def mask(self):
        result = super().mask(metal=0)
        for key,(x,y,sx,sy,_,_,w,h) in self.at.items():
            rough, metal = (.88,0)
            if key == 'OilStain':
                rough = .11
            elif key.startswith('DrainGrate'):
                rough, metal = .58,.62
            elif key.startswith('TactilePath'):
                rough = .68
            result[y-4:y+round(h*sy)+4,x-4:x+round(w*sx)+4,:2] = rough,metal
        return result


def atlas():
    crops, masks = {}, {}
    for sheet, entries in SHEETS.items():
        source = picture(f'props/road_marks_{sheet}.webp')
        grey = studio(source)
        for key,(l,t,r,b) in entries.items():
            rgb = source[t:b,l:r].copy()
            mask = abs(rgb-grey).max(2) > .068
            if key == 'DrainGrate':
                # Keep the dark iron, cut out the neutral studio in the slots.
                mask = (rgb.max(2)-rgb.min(2) > .045) | (rgb.mean(2) < .35)
            if key == 'CrackLong':
                # Preserve the fine hairline branches through downsampling.
                mask[1:] |= mask[:-1].copy()
            if key == 'TyreMarks':
                rgb, mask = np.rot90(rgb,-1), np.rot90(mask,-1)
            # Extend the adjacent pigment under transparent texels for filtering.
            solid = mask.copy()
            for _ in range(4):
                for axis in (0,1):
                    for step in (-1,1):
                        take = ~solid & np.roll(solid,step,axis)
                        rgb[take] = np.roll(rgb,step,axis)[take]
                        solid |= take
            rgb[~solid] = rgb[mask].mean(0)
            h,w = mask.shape
            detail = {'CrackLong':1.45,'TyreMarks':1.2,'Zebra':1.15}.get(key,1)
            crops[key+'T'] = (rgb,0,0,w,h,detail)
            masks[key+'T'] = mask
    a = SurfaceAtlas(crops,1024,masks=masks)
    _apply_alpha(a,masks,set(k[:-1] for k in crops),1024)
    # Continue opaque edges through the mip gutter at tile joints.
    for key in ('TactilePathT','TactilePathFT','StopLineT'):
        x,y,sx,sy,_,_,w,h = a.at[key]
        end = x+round(w*sx)
        rows = slice(y,y+round(h*sy))
        a.clear[rows,x-PAD:x] = a.clear[rows,x:x+1]
        a.clear[rows,end:end+PAD] = a.clear[rows,end-1:end]
    return a


def build():
    start()
    a = atlas()
    mat = material(NAME,a)
    root = pivot(NAME,(0,0,0))
    for name,(w,d,z) in MARKS.items():
        mesh = Mesh(None)
        mesh.edge = 0

        def quad(points, key, left=0, right=1):
            uv = [_alpha_px(a,key+'T',left+u*(right-left),v) for u,v in ((0,1),(1,1),(1,0),(0,0))]
            mesh.face(points,lambda pts,q: uv,True)

        top = [(i*w/2,j*d/2,z) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        if name == 'TyreMarks':
            # Split the two prints along the clear gap. Keep a 1.33 m
            # track and a 32 cm envelope per curved print.
            for i,x in enumerate((-.665,.665)):
                quad([(x+i0*.16,j*d/2,z) for i0,j in
                      ((-1,-1),(1,-1),(1,1),(-1,1))],name,i/2,(i+1)/2)
        else:
            quad(top,name)
        if name+'F' in SHEETS['kerb']:
            for i,p in enumerate(top):
                q = top[(i+1)%4]
                quad([(*p[:2],.01),(*q[:2],.01),q,p],name+'FR'[i%2])
        mesh.build(name,mat,root)
        print('PROP',name,mesh.tris,w,d,z)
        assert 2 <= mesh.tris <= 24
    bpy.data.images[NAME+'_RMA'].scale(512,512)
    save(NAME,FOLDER)
    folder = ROOT/'assets'/FOLDER
    for suffix,limit in (('',1024),('_RMA',512)):
        path = folder/f'{NAME}{suffix}.webp.import'
        if 'process/size_limit=' not in path.read_text():
            with path.open('a') as f:
                print('process/size_limit='+str(limit),file=f)
    with (folder/f'{NAME}.tres').open('a') as f:
        print('render_priority = 0',file=f)


if __name__ == '__main__':
    build()
